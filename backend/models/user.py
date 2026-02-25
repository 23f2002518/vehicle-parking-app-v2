from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from backend.models.database import db
from backend.utils.timezone_utils import get_ist_now
import secrets


class User(db.Model, UserMixin):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    address = db.Column(db.String(200), nullable=True)
    pin_code = db.Column(db.String(20), nullable=True)

    # -- Role: 'admin' | 'provider' | 'user'
    role = db.Column(db.String(20), default='user', nullable=False)

    # -- Email verification
    email_verified = db.Column(db.Boolean, default=False)

    # -- Provider-specific fields
    business_name = db.Column(db.String(150), nullable=True)
    business_type = db.Column(db.String(50), nullable=True)   # commercial / residential
    contact_phone = db.Column(db.String(20), nullable=True)
    is_verified = db.Column(db.Boolean, default=False)         # admin-approved

    created_at = db.Column(db.DateTime, default=get_ist_now)

    # -- Backward-compatible helpers
    @property
    def is_admin(self):
        return self.role == 'admin'

    @property
    def is_provider(self):
        return self.role == 'provider'

    @is_admin.setter
    def is_admin(self, value):
        if value:
            self.role = 'admin'

    # Relationship with reservations
    reservations = db.relationship('Reservation', backref='user', lazy=True)
    # Relationship with provider-owned parking lots
    parking_lots = db.relationship(
        'ParkingLot', backref='provider', lazy=True,
        foreign_keys='ParkingLot.provider_id'
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(
            password, method='scrypt', salt_length=16
        )

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        data = {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'address': self.address,
            'pin_code': self.pin_code,
            'role': self.role,
            'is_admin': self.is_admin,
            'is_provider': self.is_provider,
            'email_verified': self.email_verified,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
        if self.is_provider:
            data.update({
                'business_name': self.business_name,
                'business_type': self.business_type,
                'contact_phone': self.contact_phone,
                'is_verified': self.is_verified,
            })
        return data

    def __repr__(self):
        return f'<User {self.email} ({self.role})>'


def create_admin_user():
    """Create admin user only if it doesn't exist."""
    existing_admin = User.query.filter_by(email='admin@parking.com').first()
    if existing_admin:
        print("Admin user already exists.")
        return existing_admin

    admin = User(
        name='Admin',
        email='admin@parking.com',
        address='Admin Office',
        pin_code='000000',
        role='admin',
        email_verified=True,
    )
    admin.set_password('Admin@Parking#2026')
    db.session.add(admin)
    db.session.commit()
    print("Admin user created successfully.")
    return admin


class EmailOTP(db.Model):
    """Stores 6-digit OTPs for email verification."""
    __tablename__ = 'email_otps'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False, index=True)
    otp_hash = db.Column(db.String(256), nullable=False)
    purpose = db.Column(db.String(30), default='registration')  # registration | login
    attempts = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=get_ist_now)
    expires_at = db.Column(db.DateTime, nullable=False)
    used = db.Column(db.Boolean, default=False)

    @staticmethod
    def generate(email, purpose='registration', ttl_minutes=10):
        """Create a new OTP, invalidate old ones, return plain OTP."""
        # Invalidate old OTPs for this email + purpose
        EmailOTP.query.filter_by(email=email.lower(), purpose=purpose, used=False).delete()
        db.session.flush()

        otp = f"{secrets.randbelow(900000) + 100000}"  # 6-digit
        entry = EmailOTP(
            email=email.lower(),
            otp_hash=generate_password_hash(otp, method='scrypt', salt_length=16),
            purpose=purpose,
            expires_at=get_ist_now() + timedelta(minutes=ttl_minutes),
        )
        db.session.add(entry)
        db.session.commit()
        return otp

    def verify(self, otp_plain):
        """Check OTP and mark used. Returns True/False."""
        if self.used or self.attempts >= 5:
            return False
        if self.expires_at < get_ist_now():
            return False
        self.attempts += 1
        if check_password_hash(self.otp_hash, otp_plain):
            self.used = True
            db.session.commit()
            return True
        db.session.commit()
        return False