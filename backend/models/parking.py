from datetime import datetime
from backend.models.database import db
from backend.utils.timezone_utils import get_ist_now

class ParkingLot(db.Model):
    __tablename__ = 'parking_lots'
    
    id = db.Column(db.Integer, primary_key=True)
    prime_location_name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    address = db.Column(db.String(200), nullable=False)
    pin_code = db.Column(db.String(20), nullable=False)
    number_of_spots = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=get_ist_now)

    # ── Provider ownership (nullable = admin-created legacy lots) ──────
    provider_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    description = db.Column(db.Text, nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    
    # Relationship with parking spots
    spots = db.relationship('ParkingSpot', backref='parking_lot', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        data = {
            'id': self.id,
            'prime_location_name': self.prime_location_name,
            'price': self.price,
            'address': self.address,
            'pin_code': self.pin_code,
            'number_of_spots': self.number_of_spots,
            'available_spots': self.count_available_spots(),
            'occupied_spots': self.count_occupied_spots(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'provider_id': self.provider_id,
            'is_active': self.is_active,
            'description': self.description,
            'latitude': self.latitude,
            'longitude': self.longitude,
        }
        if self.provider:
            data['provider_name'] = self.provider.business_name or self.provider.name
        return data
    
    def count_available_spots(self):
        """Count available parking spots"""
        return ParkingSpot.query.filter_by(lot_id=self.id, status='A').count()
    
    def count_occupied_spots(self):
        """Count occupied parking spots"""
        return ParkingSpot.query.filter_by(lot_id=self.id, status='O').count()
    
    def __repr__(self):
        return f'<ParkingLot {self.prime_location_name}>'

class ParkingSpot(db.Model):
    __tablename__ = 'parking_spots'
    
    id = db.Column(db.Integer, primary_key=True)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lots.id'), nullable=False)
    spot_number = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(1), default='A')  # 'A' for Available, 'O' for Occupied
    created_at = db.Column(db.DateTime, default=get_ist_now)
    
    # Relationship with reservations
    reservations = db.relationship('Reservation', backref='parking_spot', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'lot_id': self.lot_id,
            'spot_number': self.spot_number,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<ParkingSpot {self.id} - Lot {self.lot_id}>'

class Reservation(db.Model):
    __tablename__ = 'reservations'
    
    id = db.Column(db.Integer, primary_key=True)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spots.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    vehicle_number = db.Column(db.String(20), nullable=False)
    parking_timestamp = db.Column(db.DateTime, default=get_ist_now)
    leaving_timestamp = db.Column(db.DateTime, nullable=True)
    parking_cost = db.Column(db.Float, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    is_paid = db.Column(db.Boolean, default=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'spot_id': self.spot_id,
            'user_id': self.user_id,
            'vehicle_number': self.vehicle_number,
            'parking_timestamp': self.parking_timestamp.isoformat() if self.parking_timestamp else None,
            'leaving_timestamp': self.leaving_timestamp.isoformat() if self.leaving_timestamp else None,
            'parking_cost': self.parking_cost,
            'is_active': self.is_active,
            'is_paid': self.is_paid
        }
    
    def calculate_cost(self):
        """Calculate parking cost based on time spent"""
        if self.leaving_timestamp and self.parking_timestamp:
            # Get hours spent
            time_diff = self.leaving_timestamp - self.parking_timestamp
            hours_spent = time_diff.total_seconds() / 3600
            
            # Minimum 1 hour charge
            if hours_spent < 1:
                hours_spent = 1
            
            # Get hourly rate from parking lot
            spot = ParkingSpot.query.get(self.spot_id)
            if spot:
                lot = ParkingLot.query.get(spot.lot_id)
                if lot:
                    # Calculate and return cost
                    return round(hours_spent * lot.price, 2)
        return 0
    
    def __repr__(self):
        return f'<Reservation {self.id} - Spot {self.spot_id}>'