from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from backend.models.database import db
from backend.models.user import User
from backend.models.parking import ParkingLot, ParkingSpot, Reservation
from datetime import datetime
from sqlalchemy import func
import bleach
from backend.utils.cache_utils import (
    clear_parking_lots_cache,
    clear_parking_spots_cache,
    clear_all_spots_cache,
    get_cached_admin_dashboard,
    cache_admin_dashboard,
    clear_admin_dashboard_cache,
    get_cached_admin_lots,
    cache_admin_lots,
    get_cached_admin_users,
    cache_admin_users,
    clear_admin_users_cache,
    get_cached_admin_spots,
    cache_admin_spots,
    clear_all_admin_cache
)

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
    # Try cache first
    cached_data = get_cached_admin_dashboard()
    if cached_data:
        return jsonify(cached_data), 200
    
    # Get overall stats
    total_lots = ParkingLot.query.count()
    total_spots = ParkingSpot.query.count()
    available_spots = ParkingSpot.query.filter_by(status='A').count()
    occupied_spots = ParkingSpot.query.filter_by(status='O').count()
    total_users = User.query.filter(User.role != 'admin').count()
    total_providers = User.query.filter_by(role='provider').count()
    pending_providers = User.query.filter_by(role='provider', is_verified=False).count()
    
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
    
    result = {
        'stats': {
            'total_lots': total_lots,
            'total_spots': total_spots,
            'available_spots': available_spots,
            'occupied_spots': occupied_spots,
            'total_users': total_users,
            'total_providers': total_providers,
            'pending_providers': pending_providers
        },
        'recent_reservations': reservations_data
    }
    
    # Cache the result
    cache_admin_dashboard(result)
    
    return jsonify(result), 200

@admin_bp.route('/parking-lots', methods=['GET'])
@admin_required
def get_parking_lots():
    # Try cache first
    cached_data = get_cached_admin_lots()
    if cached_data:
        return jsonify(cached_data), 200
    
    lots = ParkingLot.query.all()
    result = [lot.to_dict() for lot in lots]
    
    # Cache the result
    cache_admin_lots(result)
    
    return jsonify(result), 200

@admin_bp.route('/parking-lots', methods=['POST'])
@admin_required
def create_parking_lot():
    data = request.get_json()
    
    required_fields = ['prime_location_name', 'price', 'address', 'pin_code', 'number_of_spots']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'All fields are required'}), 400
    
    lot = ParkingLot(
        prime_location_name=bleach.clean(str(data['prime_location_name']).strip()),
        price=float(data['price']),
        address=bleach.clean(str(data['address']).strip()),
        pin_code=bleach.clean(str(data['pin_code']).strip()),
        number_of_spots=int(data['number_of_spots'])
    )
    
    db.session.add(lot)
    db.session.flush()  # To get the lot id
    
    # Create parking spots
    for i in range(1, data['number_of_spots'] + 1):
        spot = ParkingSpot(lot_id=lot.id, spot_number=i)
        db.session.add(spot)
    
    db.session.commit()
    
    # Invalidate all relevant caches
    clear_parking_lots_cache()
    clear_admin_dashboard_cache()
    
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
    
    # Invalidate all relevant caches
    clear_parking_lots_cache()
    clear_parking_spots_cache(lot_id)
    clear_admin_dashboard_cache()
    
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
    
    # Invalidate all relevant caches
    clear_parking_lots_cache()
    clear_parking_spots_cache(lot_id)
    clear_admin_dashboard_cache()
    
    return jsonify({'message': 'Parking lot deleted successfully'}), 200

@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_users():
    # Try cache first
    cached_data = get_cached_admin_users()
    if cached_data:
        return jsonify(cached_data), 200
    
    users = User.query.filter(User.role != 'admin').all()
    result = [user.to_dict() for user in users]
    
    # Cache the result
    cache_admin_users(result)
    
    return jsonify(result), 200

@admin_bp.route('/parking-spots/<int:lot_id>', methods=['GET'])
@admin_required
def get_parking_spots(lot_id):
    # Try cache first
    cached_data = get_cached_admin_spots(lot_id)
    if cached_data:
        return jsonify(cached_data), 200
    
    lot = ParkingLot.query.get_or_404(lot_id)
    spots = ParkingSpot.query.filter_by(lot_id=lot_id).order_by(ParkingSpot.spot_number).all()
    
    # Get active reservations for occupied spots
    active_reservations = {}
    for spot in spots:
        if spot.status == 'O':
            reservation = Reservation.query.filter_by(spot_id=spot.id, is_active=True).first()
            if reservation:
                active_reservations[spot.id] = reservation.to_dict()
    
    result = {
        'lot': lot.to_dict(),
        'spots': [spot.to_dict() for spot in spots],
        'active_reservations': active_reservations
    }
    
    # Cache the result
    cache_admin_spots(lot_id, result)
    
    return jsonify(result), 200


# ── Provider Management ────────────────────────────────────────────────
@admin_bp.route('/providers', methods=['GET'])
@admin_required
def list_providers():
    status = request.args.get('status')  # 'pending' | 'verified' | None
    q = User.query.filter_by(role='provider')
    if status == 'pending':
        q = q.filter_by(is_verified=False)
    elif status == 'verified':
        q = q.filter_by(is_verified=True)
    providers = q.order_by(User.created_at.desc()).all()
    return jsonify([p.to_dict() for p in providers]), 200


@admin_bp.route('/providers/<int:user_id>/verify', methods=['POST'])
@admin_required
def verify_provider(user_id):
    provider = User.query.get_or_404(user_id)
    if provider.role != 'provider':
        return jsonify({'error': 'User is not a provider'}), 400
    provider.is_verified = True
    db.session.commit()
    clear_admin_users_cache()
    return jsonify({'message': f'{provider.name} verified', 'user': provider.to_dict()}), 200


@admin_bp.route('/providers/<int:user_id>/reject', methods=['POST'])
@admin_required
def reject_provider(user_id):
    provider = User.query.get_or_404(user_id)
    if provider.role != 'provider':
        return jsonify({'error': 'User is not a provider'}), 400
    provider.is_verified = False
    db.session.commit()
    clear_admin_users_cache()
    return jsonify({'message': f'{provider.name} rejected'}), 200