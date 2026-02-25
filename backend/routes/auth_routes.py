from flask import Blueprint, request, jsonify, session
from flask_login import login_user, logout_user, current_user, login_required
from backend.models.database import db
from backend.models.user import User, EmailOTP
from backend.extensions import limiter
from backend.utils.email_utils import send_email
from werkzeug.security import check_password_hash
import re
import bleach

auth_bp = Blueprint('auth', __name__)

# ── Helpers ────────────────────────────────────────────────────────────

EMAIL_RE = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

def _validate_password(password: str) -> str | None:
    """Return an error string if password is weak, else None."""
    if len(password) < 8:
        return "Password must be at least 8 characters"
    if not re.search(r"[A-Z]", password):
        return "Password must contain at least one uppercase letter"
    if not re.search(r"[a-z]", password):
        return "Password must contain at least one lowercase letter"
    if not re.search(r"\d", password):
        return "Password must contain at least one digit"
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return "Password must contain at least one special character"
    return None

def _sanitise(value: str) -> str:
    return bleach.clean(value.strip()) if value else ""

def _otp_email_html(otp, name="there"):
    """Build a clean HTML email for OTP delivery."""
    return f"""
    <div style="font-family:'Segoe UI',Arial,sans-serif;max-width:480px;margin:auto;padding:32px;background:#fff;border-radius:12px;border:1px solid #e9ecef">
      <h2 style="color:#667eea;margin:0 0 8px">ParkEasy B2B</h2>
      <p style="color:#555;margin:0 0 24px">Email Verification</p>
      <p>Hi <strong>{name}</strong>,</p>
      <p>Use the code below to verify your email address. It expires in <strong>10 minutes</strong>.</p>
      <div style="text-align:center;margin:24px 0">
        <span style="display:inline-block;font-size:32px;font-weight:700;letter-spacing:8px;color:#667eea;background:#f0f2ff;padding:16px 32px;border-radius:8px">{otp}</span>
      </div>
      <p style="color:#888;font-size:13px">If you didn't request this, you can safely ignore this email.</p>
    </div>
    """

# ── Routes ─────────────────────────────────────────────────────────────

@auth_bp.route('/login', methods=['POST'])
@limiter.limit("10 per minute")
def login():
    data = request.get_json()

    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password required'}), 400

    email = _sanitise(data['email']).lower()
    if not EMAIL_RE.match(email):
        return jsonify({'error': 'Invalid email format'}), 400

    user = User.query.filter_by(email=email).first()

    if user and user.check_password(data['password']):
        # Block login if email not verified (except admin)
        if not user.email_verified and user.role != 'admin':
            return jsonify({'error': 'Please verify your email before logging in', 'email_unverified': True}), 403

        login_user(user, remember=data.get('remember', False))
        return jsonify({'message': 'Login successful', 'user': user.to_dict()}), 200

    return jsonify({'error': 'Invalid email or password'}), 401


@auth_bp.route('/register', methods=['POST'])
@limiter.limit("5 per minute")
def register():
    data = request.get_json()

    required_fields = ['name', 'email', 'password', 'address', 'pin_code']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'All fields are required'}), 400

    email = _sanitise(data['email']).lower()
    name = _sanitise(data['name'])
    address = _sanitise(data['address'])
    pin_code = _sanitise(data['pin_code'])

    if not EMAIL_RE.match(email):
        return jsonify({'error': 'Invalid email format'}), 400

    pw_err = _validate_password(data['password'])
    if pw_err:
        return jsonify({'error': pw_err}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered'}), 400

    role = data.get('role', 'user')
    if role not in ('user', 'provider'):
        role = 'user'

    user = User(
        name=name,
        email=email,
        address=address,
        pin_code=pin_code,
        role=role,
        email_verified=False,
    )

    if role == 'provider':
        bname = _sanitise(data.get('business_name', ''))
        btype = data.get('business_type', 'commercial')
        phone = _sanitise(data.get('contact_phone', ''))
        if not bname or not phone:
            return jsonify({'error': 'Business name and phone are required for providers'}), 400
        if btype not in ('commercial', 'residential'):
            btype = 'commercial'
        user.business_name = bname
        user.business_type = btype
        user.contact_phone = phone
        user.is_verified = False

    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()

    # Generate and send OTP
    otp = EmailOTP.generate(email, purpose='registration')
    send_email(
        to=email,
        subject=f"Your ParkEasy verification code: {otp}",
        body=_otp_email_html(otp, name),
        html=True,
    )

    return jsonify({
        'message': 'Registration successful! Check your email for a verification code.',
        'require_otp': True,
        'email': email,
    }), 201


@auth_bp.route('/send-otp', methods=['POST'])
@limiter.limit("3 per minute")
def send_otp():
    """Resend OTP for an unverified email."""
    data = request.get_json()
    email = _sanitise(data.get('email', '')).lower()

    if not email or not EMAIL_RE.match(email):
        return jsonify({'error': 'Valid email required'}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'error': 'No account found with this email'}), 404
    if user.email_verified:
        return jsonify({'error': 'Email already verified'}), 400

    otp = EmailOTP.generate(email, purpose='registration')
    send_email(
        to=email,
        subject=f"Your ParkEasy verification code: {otp}",
        body=_otp_email_html(otp, user.name),
        html=True,
    )

    return jsonify({'message': 'Verification code sent to your email'}), 200


@auth_bp.route('/verify-otp', methods=['POST'])
@limiter.limit("10 per minute")
def verify_otp():
    """Verify a 6-digit OTP and mark email as verified."""
    data = request.get_json()
    email = _sanitise(data.get('email', '')).lower()
    otp_plain = _sanitise(data.get('otp', ''))

    if not email or not otp_plain:
        return jsonify({'error': 'Email and OTP required'}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'error': 'No account found'}), 404
    if user.email_verified:
        return jsonify({'message': 'Email already verified'}), 200

    entry = EmailOTP.query.filter_by(
        email=email, purpose='registration', used=False
    ).order_by(EmailOTP.created_at.desc()).first()

    if not entry:
        return jsonify({'error': 'No active OTP found. Please request a new one.'}), 400

    if entry.verify(otp_plain):
        user.email_verified = True
        db.session.commit()
        return jsonify({'message': 'Email verified successfully! You can now log in.'}), 200

    return jsonify({'error': 'Invalid or expired OTP'}), 400


@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'message': 'Logout successful'}), 200

@auth_bp.route('/me', methods=['GET'])
@login_required
def get_current_user():
    return jsonify({'user': current_user.to_dict()}), 200