"""
Provider Routes - dashboard, lot CRUD, earnings for verified providers.
"""
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from backend.models.database import db
from backend.models.user import User
from backend.models.parking import ParkingLot, ParkingSpot, Reservation
from backend.utils.timezone_utils import get_ist_now
from backend.utils.cache_utils import clear_parking_lots_cache, clear_parking_spots_cache
from sqlalchemy import func
from datetime import datetime
import bleach

provider_bp = Blueprint('provider', __name__)


def provider_required(f):
    """Allow only verified providers."""
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({'error': 'Authentication required'}), 401
        if not current_user.is_provider:
            return jsonify({'error': 'Provider access only'}), 403
        if not current_user.is_verified:
            return jsonify({'error': 'Your provider account is pending verification'}), 403
        return f(*args, **kwargs)
    decorated.__name__ = f.__name__
    return login_required(decorated)


def _own_lot_or_404(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    if lot.provider_id != current_user.id:
        return None
    return lot


@provider_bp.route('/profile', methods=['GET'])
@login_required
def profile():
    if not current_user.is_provider:
        return jsonify({'error': 'Not a provider'}), 403
    return jsonify({'user': current_user.to_dict()}), 200


@provider_bp.route('/dashboard', methods=['GET'])
@provider_required
def dashboard():
    lots = ParkingLot.query.filter_by(provider_id=current_user.id).all()
    lot_ids = [l.id for l in lots]

    total_spots = ParkingSpot.query.filter(ParkingSpot.lot_id.in_(lot_ids)).count() if lot_ids else 0
    available = ParkingSpot.query.filter(ParkingSpot.lot_id.in_(lot_ids), ParkingSpot.status == 'A').count() if lot_ids else 0
    occupied = ParkingSpot.query.filter(ParkingSpot.lot_id.in_(lot_ids), ParkingSpot.status == 'O').count() if lot_ids else 0

    spot_ids = [s.id for s in ParkingSpot.query.filter(ParkingSpot.lot_id.in_(lot_ids)).all()] if lot_ids else []
    total_rev = db.session.query(func.coalesce(func.sum(Reservation.parking_cost), 0)).filter(
        Reservation.spot_id.in_(spot_ids), Reservation.is_paid == True
    ).scalar() if spot_ids else 0
    total_res = Reservation.query.filter(Reservation.spot_id.in_(spot_ids)).count() if spot_ids else 0

    recent = (
        db.session.query(Reservation, User, ParkingSpot, ParkingLot)
        .join(User, Reservation.user_id == User.id)
        .join(ParkingSpot, Reservation.spot_id == ParkingSpot.id)
        .join(ParkingLot, ParkingSpot.lot_id == ParkingLot.id)
        .filter(ParkingLot.provider_id == current_user.id)
        .order_by(Reservation.parking_timestamp.desc())
        .limit(20)
        .all()
    )
    recent_data = [{
        'reservation': r.to_dict(), 'user': u.to_dict(),
        'spot': s.to_dict(), 'lot': l.to_dict()
    } for r, u, s, l in recent]

    return jsonify({
        'stats': {
            'total_lots': len(lots),
            'total_spots': total_spots,
            'available_spots': available,
            'occupied_spots': occupied,
            'total_revenue': float(total_rev),
            'total_reservations': total_res,
        },
        'lots': [l.to_dict() for l in lots],
        'recent_reservations': recent_data,
    }), 200


@provider_bp.route('/parking-lots', methods=['POST'])
@provider_required
def create_lot():
    data = request.get_json()
    required = ['prime_location_name', 'price', 'address', 'pin_code', 'number_of_spots']
    if not all(data.get(f) for f in required):
        return jsonify({'error': 'All fields are required'}), 400

    lot = ParkingLot(
        prime_location_name=bleach.clean(str(data['prime_location_name']).strip()),
        price=float(data['price']),
        address=bleach.clean(str(data['address']).strip()),
        pin_code=bleach.clean(str(data['pin_code']).strip()),
        number_of_spots=int(data['number_of_spots']),
        description=bleach.clean(str(data.get('description', '')).strip()) or None,
        provider_id=current_user.id,
        is_active=True,
    )
    db.session.add(lot)
    db.session.flush()

    for i in range(1, int(data['number_of_spots']) + 1):
        db.session.add(ParkingSpot(lot_id=lot.id, spot_number=i))

    db.session.commit()
    clear_parking_lots_cache()
    return jsonify({'message': 'Lot created', 'lot': lot.to_dict()}), 201


@provider_bp.route('/parking-lots/<int:lot_id>', methods=['PUT'])
@provider_required
def update_lot(lot_id):
    lot = _own_lot_or_404(lot_id)
    if lot is None:
        return jsonify({'error': 'Not your lot'}), 403
    data = request.get_json()

    lot.prime_location_name = bleach.clean(data.get('prime_location_name', lot.prime_location_name))
    lot.price = float(data.get('price', lot.price))
    lot.address = bleach.clean(data.get('address', lot.address))
    lot.pin_code = bleach.clean(data.get('pin_code', lot.pin_code))
    lot.description = bleach.clean(data.get('description', lot.description or '')) or None

    if 'number_of_spots' in data:
        new_count = int(data['number_of_spots'])
        current_count = ParkingSpot.query.filter_by(lot_id=lot.id).count()
        if new_count > current_count:
            for i in range(current_count + 1, new_count + 1):
                db.session.add(ParkingSpot(lot_id=lot.id, spot_number=i))
        elif new_count < current_count:
            removable = ParkingSpot.query.filter_by(lot_id=lot.id, status='A') \
                .order_by(ParkingSpot.spot_number.desc()) \
                .limit(current_count - new_count).all()
            if len(removable) < (current_count - new_count):
                return jsonify({'error': 'Cannot reduce - some spots occupied'}), 400
            for s in removable:
                db.session.delete(s)
        lot.number_of_spots = new_count

    db.session.commit()
    clear_parking_lots_cache()
    clear_parking_spots_cache(lot.id)
    return jsonify({'message': 'Lot updated', 'lot': lot.to_dict()}), 200


@provider_bp.route('/parking-lots/<int:lot_id>', methods=['DELETE'])
@provider_required
def delete_lot(lot_id):
    lot = _own_lot_or_404(lot_id)
    if lot is None:
        return jsonify({'error': 'Not your lot'}), 403

    occupied = ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count()
    if occupied:
        return jsonify({'error': 'Cannot delete - spots currently occupied'}), 400

    db.session.delete(lot)
    db.session.commit()
    clear_parking_lots_cache()
    return jsonify({'message': 'Lot deleted'}), 200


@provider_bp.route('/earnings', methods=['GET'])
@provider_required
def earnings():
    lot_ids = [l.id for l in ParkingLot.query.filter_by(provider_id=current_user.id).all()]
    if not lot_ids:
        return jsonify({'monthly': [], 'total': 0}), 200

    spot_ids = [s.id for s in ParkingSpot.query.filter(ParkingSpot.lot_id.in_(lot_ids)).all()]
    if not spot_ids:
        return jsonify({'monthly': [], 'total': 0}), 200

    rows = (
        db.session.query(
            func.strftime('%Y-%m', Reservation.parking_timestamp).label('month'),
            func.count(Reservation.id).label('bookings'),
            func.coalesce(func.sum(Reservation.parking_cost), 0).label('revenue'),
        )
        .filter(Reservation.spot_id.in_(spot_ids), Reservation.is_paid == True)
        .group_by('month')
        .order_by(func.strftime('%Y-%m', Reservation.parking_timestamp).desc())
        .all()
    )

    total = sum(r.revenue for r in rows)
    return jsonify({
        'monthly': [{'month': r.month, 'bookings': r.bookings, 'revenue': float(r.revenue)} for r in rows],
        'total': float(total),
    }), 200