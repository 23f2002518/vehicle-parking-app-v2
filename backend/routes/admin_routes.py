from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from backend.models.database import db
from backend.models.user import User
from backend.models.parking import ParkingLot, ParkingSpot, Reservation
from datetime import datetime
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return login_required(decorated_function)

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard():
    # Get overall stats
    total_lots = ParkingLot.query.count()
    total_spots = ParkingSpot.query.count()
    available_spots = ParkingSpot.query.filter_by(status='A').count()
    occupied_spots = ParkingSpot.query.filter_by(status='O').count()
    total_users = User.query.filter_by(is_admin=False).count()
    
    # Get recent reservations
    recent_reservations = db.session.query(Reservation, User, ParkingSpot, ParkingLot)\
        .join(User, Reservation.user_id == User.id)\
        .join(ParkingSpot, Reservation.spot_id == ParkingSpot.id)\
        .join(ParkingLot, ParkingSpot.lot_id == ParkingLot.id)\
        .order_by(Reservation.parking_timestamp.desc())\
        .limit(10).all()
    
    reservations_data = []
    for res, user, spot, lot in recent_reservations:
        reservations_data.append({
            'reservation': res.to_dict(),
            'user': user.to_dict(),
            'spot': spot.to_dict(),
            'lot': lot.to_dict()
        })
    
    return jsonify({
        'stats': {
            'total_lots': total_lots,
            'total_spots': total_spots,
            'available_spots': available_spots,
            'occupied_spots': occupied_spots,
            'total_users': total_users
        },
        'recent_reservations': reservations_data
    }), 200

@admin_bp.route('/parking-lots', methods=['GET'])
@admin_required
def get_parking_lots():
    lots = ParkingLot.query.all()
    return jsonify([lot.to_dict() for lot in lots]), 200

@admin_bp.route('/parking-lots', methods=['POST'])
@admin_required
def create_parking_lot():
    data = request.get_json()
    
    required_fields = ['prime_location_name', 'price', 'address', 'pin_code', 'number_of_spots']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'All fields are required'}), 400
    
    lot = ParkingLot(
        prime_location_name=data['prime_location_name'],
        price=data['price'],
        address=data['address'],
        pin_code=data['pin_code'],
        number_of_spots=data['number_of_spots']
    )
    
    db.session.add(lot)
    db.session.flush()  # To get the lot id
    
    # Create parking spots
    for i in range(1, data['number_of_spots'] + 1):
        spot = ParkingSpot(lot_id=lot.id, spot_number=i)
        db.session.add(spot)
    
    db.session.commit()
    
    return jsonify({'message': 'Parking lot created successfully', 'lot': lot.to_dict()}), 201

@admin_bp.route('/parking-lots/<int:lot_id>', methods=['PUT'])
@admin_required
def update_parking_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    data = request.get_json()
    
    # Update basic lot info
    lot.prime_location_name = data.get('prime_location_name', lot.prime_location_name)
    lot.price = data.get('price', lot.price)
    lot.address = data.get('address', lot.address)
    lot.pin_code = data.get('pin_code', lot.pin_code)
    
    # Handle spot count changes
    if 'number_of_spots' in data:
        current_spots = ParkingSpot.query.filter_by(lot_id=lot_id).count()
        new_spots = data['number_of_spots']
        
        if new_spots > current_spots:
            # Add new spots
            for i in range(current_spots + 1, new_spots + 1):
                spot = ParkingSpot(lot_id=lot_id, spot_number=i)
                db.session.add(spot)
        elif new_spots < current_spots:
            # Remove excess spots if they're not occupied
            spots_to_remove = ParkingSpot.query.filter_by(
                lot_id=lot_id, status='A'
            ).order_by(ParkingSpot.spot_number.desc()).limit(current_spots - new_spots).all()
            
            if len(spots_to_remove) < (current_spots - new_spots):
                return jsonify({'error': 'Cannot reduce spots as some are currently occupied'}), 400
            
            for spot in spots_to_remove:
                db.session.delete(spot)
        
        lot.number_of_spots = new_spots
    
    db.session.commit()
    return jsonify({'message': 'Parking lot updated successfully', 'lot': lot.to_dict()}), 200

@admin_bp.route('/parking-lots/<int:lot_id>', methods=['DELETE'])
@admin_required
def delete_parking_lot(lot_id):
    """Delete a parking lot and all its spots"""
    lot = ParkingLot.query.get_or_404(lot_id)
    
    # Get all spots for this lot
    spots = ParkingSpot.query.filter_by(lot_id=lot_id).all()
    spot_ids = [spot.id for spot in spots]
    
    # Check if any spots have active reservations
    active_reservations = Reservation.query.filter(
        Reservation.spot_id.in_(spot_ids),
        Reservation.is_active == True
    ).count()
    
    if active_reservations > 0:
        return jsonify({'error': 'Cannot delete parking lot - it has active reservations'}), 400
    
    # Check if any spots are currently occupied
    occupied_spots = ParkingSpot.query.filter_by(lot_id=lot_id, status='O').count()
    if occupied_spots > 0:
        return jsonify({'error': 'Cannot delete parking lot - some spots are occupied'}), 400
    
    # Safe to delete - cascade will handle spots
    db.session.delete(lot)
    db.session.commit()
    
    return jsonify({'message': 'Parking lot deleted successfully'}), 200

@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_users():
    users = User.query.filter_by(is_admin=False).all()
    return jsonify([user.to_dict() for user in users]), 200

@admin_bp.route('/parking-spots/<int:lot_id>', methods=['GET'])
@admin_required
def get_parking_spots(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    spots = ParkingSpot.query.filter_by(lot_id=lot_id).order_by(ParkingSpot.spot_number).all()
    
    # Get active reservations for occupied spots
    active_reservations = {}
    for spot in spots:
        if spot.status == 'O':
            reservation = Reservation.query.filter_by(spot_id=spot.id, is_active=True).first()
            if reservation:
                active_reservations[spot.id] = reservation.to_dict()
    
    return jsonify({
        'lot': lot.to_dict(),
        'spots': [spot.to_dict() for spot in spots],
        'active_reservations': active_reservations
    }), 200