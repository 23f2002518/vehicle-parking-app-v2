from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from backend.models.database import db
from backend.models.parking import ParkingLot, ParkingSpot, Reservation
from datetime import datetime
from sqlalchemy import func
import bleach
from backend.utils.timezone_utils import get_ist_now
from backend.utils.cache_utils import (
    clear_parking_spots_cache,
    get_cached_user_dashboard,
    cache_user_dashboard,
    clear_user_dashboard_cache,
    get_cached_user_history,
    cache_user_history,
    clear_user_history_cache,
    get_cached_user_summary,
    cache_user_summary,
    clear_user_summary_cache,
    clear_all_user_cache
)

user_bp = Blueprint('user', __name__)

def regular_user_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({'error': 'Authentication required'}), 401
        if current_user.is_admin:
            return jsonify({'error': 'User access only'}), 403
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return login_required(decorated_function)

@user_bp.route('/dashboard', methods=['GET'])
@regular_user_required
def dashboard():
    # Try cache first
    cached_data = get_cached_user_dashboard(current_user.id)
    if cached_data:
        return jsonify(cached_data), 200
    
    # Get user's active reservation
    active_reservation = Reservation.query.filter_by(
        user_id=current_user.id, is_active=True
    ).first()
    
    active_reservation_data = None
    if active_reservation:
        spot = ParkingSpot.query.get(active_reservation.spot_id)
        lot = ParkingLot.query.get(spot.lot_id)
        active_reservation_data = {
            'reservation': active_reservation.to_dict(),
            'spot': spot.to_dict(),
            'lot': lot.to_dict()
        }
    
    # Get available lots
    available_lots = ParkingLot.query.filter(
        ParkingLot.id.in_(
            db.session.query(ParkingSpot.lot_id)
            .filter_by(status='A')
            .group_by(ParkingSpot.lot_id)
        )
    ).all()
    
    # Get recent reservations
    recent_reservations = Reservation.query.filter_by(
        user_id=current_user.id, is_active=False
    ).order_by(Reservation.parking_timestamp.desc()).limit(5).all()
    
    recent_data = []
    for res in recent_reservations:
        spot = ParkingSpot.query.get(res.spot_id)
        lot = ParkingLot.query.get(spot.lot_id)
        recent_data.append({
            'reservation': res.to_dict(),
            'spot': spot.to_dict(),
            'lot': lot.to_dict()
        })
    
    result = {
        'active_reservation': active_reservation_data,
        'available_lots': [lot.to_dict() for lot in available_lots],
        'recent_reservations': recent_data
    }
    
    # Cache the result
    cache_user_dashboard(current_user.id, result)
    
    return jsonify(result), 200

@user_bp.route('/reserve', methods=['POST'])
@regular_user_required
def reserve_spot():
    data = request.get_json()
    
    if not data or not data.get('lot_id') or not data.get('vehicle_number'):
        return jsonify({'error': 'Lot ID and vehicle number required'}), 400

    # Sanitise vehicle number input
    data['vehicle_number'] = bleach.clean(str(data['vehicle_number']).strip())
    if len(data['vehicle_number']) > 20 or len(data['vehicle_number']) < 2:
        return jsonify({'error': 'Invalid vehicle number'}), 400
    
    # Check if user already has an active reservation
    # active_reservation = Reservation.query.filter_by(
    #     user_id=current_user.id, is_active=True
    # ).first()

    # if active_reservation:
    #     return jsonify({'error': 'You already have an active reservation'}), 400
    
    spot_id = data.get('spot_id')
    # Find first available spot in the selected lot
    available_spot = ParkingSpot.query.filter_by(
        id=spot_id if spot_id else None, lot_id=data['lot_id'], status='A'
    ).first() if spot_id else ParkingSpot.query.filter_by(
        lot_id=data['lot_id'], status='A'
    ).first()
    
    if not available_spot:
        return jsonify({'error': 'No spots available in this lot'}), 400
    
    # Mark spot as occupied
    available_spot.status = 'O'
    
    # Create reservation
    reservation = Reservation(
        spot_id=available_spot.id,
        user_id=current_user.id,
        vehicle_number=data['vehicle_number'],
        parking_timestamp=get_ist_now()
    )
    
    db.session.add(reservation)
    db.session.commit()


    
    # Invalidate caches
    clear_parking_spots_cache(data['lot_id'])
    clear_all_user_cache(current_user.id)
    
    return jsonify({
        'message': 'Parking spot reserved successfully',
        'reservation': reservation.to_dict(),
        'spot': available_spot.to_dict()
    }), 201

@user_bp.route('/release', methods=['POST'])
@regular_user_required
def release_spot():
    # Get user's active reservation
    active_reservation = Reservation.query.filter_by(
        user_id=current_user.id, is_active=True
    ).first()
    
    if not active_reservation:
        return jsonify({'error': 'No active reservation to release'}), 400
    
    # Mark reservation as inactive
    active_reservation.is_active = False
    active_reservation.leaving_timestamp = get_ist_now()
    
    # Calculate parking cost
    spot = ParkingSpot.query.get(active_reservation.spot_id)
    lot = ParkingLot.query.get(spot.lot_id)
    
    time_diff = active_reservation.leaving_timestamp - active_reservation.parking_timestamp
    hours = time_diff.total_seconds() / 3600
    active_reservation.parking_cost = round(hours * lot.price, 2)
    
    # Mark spot as available
    spot.status = 'A'
    
    db.session.commit()
    
    # Invalidate caches
    clear_parking_spots_cache(spot.lot_id)
    clear_all_user_cache(current_user.id)
    
    return jsonify({
        'message': 'Parking spot released successfully',
        'cost': active_reservation.parking_cost,
        'reservation': active_reservation.to_dict()
    }), 200

@user_bp.route('/pay/<int:reservation_id>', methods=['POST'])
@regular_user_required
def pay_reservation(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    
    if reservation.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
        
    if reservation.is_active:
        return jsonify({'error': 'Cannot pay for active reservation. Release spot first.'}), 400
        
    if reservation.is_paid:
        return jsonify({'error': 'Reservation already paid'}), 400
        
    # Mark as paid
    reservation.is_paid = True
    db.session.commit()
    
    # Invalidate user caches
    clear_user_history_cache(current_user.id)
    clear_user_summary_cache(current_user.id)
    
    return jsonify({
        'message': 'Payment successful',
        'reservation': reservation.to_dict()
    }), 200

@user_bp.route('/history', methods=['GET'])
@regular_user_required
def get_history():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    # Try cache first
    cached_data = get_cached_user_history(current_user.id, page)
    if cached_data:
        return jsonify(cached_data), 200
    
    reservations = Reservation.query.filter_by(
        user_id=current_user.id
    ).order_by(Reservation.parking_timestamp.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    history_data = []
    for res in reservations.items:
        spot = ParkingSpot.query.get(res.spot_id)
        lot = ParkingLot.query.get(spot.lot_id)
        history_data.append({
            'reservation': res.to_dict(),
            'spot': spot.to_dict(),
            'lot': lot.to_dict(),
            'ticket_count':1
        })
    
    result = {
        'history': history_data,
        'pagination': {
            'page': reservations.page,
            'pages': reservations.pages,
            'per_page': reservations.per_page,
            'total': reservations.total,
            'has_next': reservations.has_next,
            'has_prev': reservations.has_prev
        }
    }
    
    # Cache the result
    cache_user_history(current_user.id, page, result)
    
    return jsonify(result), 200

@user_bp.route('/summary', methods=['GET'])
@regular_user_required
def get_summary():
    # Try cache first
    cached_data = get_cached_user_summary(current_user.id)
    if cached_data:
        return jsonify(cached_data), 200
    
    # Get user's total reservations
    total_reservations = Reservation.query.filter_by(user_id=current_user.id).count()
    
    # Get user's total spending
    total_spending = db.session.query(func.sum(Reservation.parking_cost)).filter(
        Reservation.user_id == current_user.id,
        Reservation.is_active == False
    ).scalar() or 0
    
    # Get monthly data
    monthly_data = db.session.query(
        func.strftime('%Y-%m', Reservation.parking_timestamp).label('month'),
        func.count().label('count'),
        func.sum(Reservation.parking_cost).label('cost')
    ).filter(
        Reservation.user_id == current_user.id,
        Reservation.is_active == False
    ).group_by(
        func.strftime('%Y-%m', Reservation.parking_timestamp)
    ).order_by(
        func.strftime('%Y-%m', Reservation.parking_timestamp)
    ).limit(6).all()
    
    # Get favorite parking lots
    favorite_lots = db.session.query(
        ParkingLot.prime_location_name,
        func.count().label('count')
    ).join(
        ParkingSpot, ParkingLot.id == ParkingSpot.lot_id
    ).join(
        Reservation, ParkingSpot.id == Reservation.spot_id
    ).filter(
        Reservation.user_id == current_user.id
    ).group_by(
        ParkingLot.id
    ).order_by(
        func.count().desc()
    ).limit(5).all()
    
    result = {
        'total_reservations': total_reservations,
        'total_spending': float(total_spending),
        'monthly_data': [
            {
                'month': data.month,
                'count': data.count,
                'cost': float(data.cost or 0)
            } for data in monthly_data
        ],
        'favorite_lots': [
            {
                'name': lot.prime_location_name,
                'count': lot.count
            } for lot in favorite_lots
        ]
    }
    
    # Cache the result
    cache_user_summary(current_user.id, result)
    
    return jsonify(result), 200

@user_bp.route('/export', methods=['POST'])
@regular_user_required
def export_history():
    from backend.tasks import export_user_parking_history
    task = export_user_parking_history.delay(current_user.id)
    return jsonify({'message': 'Export started', 'task_id': task.id}), 202

@user_bp.route('/export/status/<task_id>', methods=['GET'])
@regular_user_required
def export_status(task_id):
    from backend.tasks import export_user_parking_history
    task = export_user_parking_history.AsyncResult(task_id)
    if task.state == 'PENDING':
        response = {
            'state': task.state,
            'status': 'Pending...'
        }
    elif task.state != 'FAILURE':
        response = {
            'state': task.state,
            'result': task.result  # This will be the filepath
        }
    else:
        response = {
            'state': task.state,
            'error': str(task.info)
        }
    return jsonify(response)

@user_bp.route('/export/download', methods=['GET'])
@regular_user_required
def download_export():
    from flask import send_file
    import os
    
    filename = request.args.get('filename')
    if not filename:
        return jsonify({'error': 'Filename required'}), 400
        
    # Security: Ensure we only look in the exports directory
    # Strip any path components provided by the user
    safe_filename = os.path.basename(filename)
    
    # Construct the absolute path to the file in the exports directory
    exports_dir = os.path.abspath(os.path.join(os.getcwd(), "exports"))
    filepath = os.path.join(exports_dir, safe_filename)
    
    # Verify the file exists
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found'}), 404
        
    return send_file(filepath, as_attachment=True)