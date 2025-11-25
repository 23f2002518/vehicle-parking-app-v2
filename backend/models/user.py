from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from backend.models.database import db
from backend.utils.timezone_utils import get_ist_now

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    address = db.Column(db.String(200), nullable=True)
    pin_code = db.Column(db.String(20), nullable=True)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=get_ist_now)
    
    # Relationship with reservations
    reservations = db.relationship('Reservation', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'address': self.address,
            'pin_code': self.pin_code,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        
    def __repr__(self):
        return f'<User {self.email}>'

def create_admin_user():
    """Create admin user only if it doesn’t exist"""
    from backend.models.database import db

    # Check if an admin already exists
    existing_admin = User.query.filter_by(email='admin@parking.com').first()
    if existing_admin:
        print("✅ Admin user already exists.")
        return existing_admin

    # Otherwise, create a new one
    admin = User(
        name='Admin',
        email='admin@parking.com',
        address='Admin Office',
        pin_code='000000',
        is_admin=True
    )
    admin.set_password('admin123')
    db.session.add(admin)
    db.session.commit()
    print("🆕 Admin user created successfully.")
    return admin