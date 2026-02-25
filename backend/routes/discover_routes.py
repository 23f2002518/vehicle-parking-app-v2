"""
Discovery Routes — pincode-based parking lot search for end-users.
"""
from flask import Blueprint, request, jsonify
from backend.models.parking import ParkingLot, ParkingSpot
from backend.extensions import redis_client
import json

discover_bp = Blueprint('discover', __name__)


@discover_bp.route('/search', methods=['GET'])
def search_lots():
    """
    Search parking lots by pincode or keyword.
    Query params:
        pin_code  — exact pincode match
        q         — keyword search in name / address
        page      — pagination (default 1)
        per_page  — results per page (default 20)
    """
    pin_code = request.args.get('pin_code', '').strip()
    keyword = request.args.get('q', '').strip()
    page = max(int(request.args.get('page', 1)), 1)
    per_page = min(int(request.args.get('per_page', 20)), 50)

    # Build cache key
    cache_key = f"discover:{pin_code}:{keyword}:{page}:{per_page}"
    cached = redis_client.get(cache_key)
    if cached:
        return jsonify(json.loads(cached)), 200

    query = ParkingLot.query.filter_by(is_active=True)

    if pin_code:
        query = query.filter(ParkingLot.pin_code == pin_code)
    if keyword:
        like = f'%{keyword}%'
        query = query.filter(
            (ParkingLot.prime_location_name.ilike(like)) |
            (ParkingLot.address.ilike(like))
        )

    total = query.count()
    lots = query.order_by(ParkingLot.created_at.desc()) \
                .offset((page - 1) * per_page) \
                .limit(per_page) \
                .all()

    result = {
        'lots': [lot.to_dict() for lot in lots],
        'total': total,
        'page': page,
        'per_page': per_page,
        'pages': (total + per_page - 1) // per_page,
    }

    redis_client.setex(cache_key, 30, json.dumps(result))
    return jsonify(result), 200


@discover_bp.route('/lot/<int:lot_id>', methods=['GET'])
def lot_detail(lot_id):
    """Public lot detail with live spot availability."""
    lot = ParkingLot.query.get_or_404(lot_id)
    lot_data = lot.to_dict()
    lot_data['spots'] = [s.to_dict() for s in lot.spots]
    return jsonify(lot_data), 200


@discover_bp.route('/pincodes', methods=['GET'])
def available_pincodes():
    """Return distinct pincodes that have active lots — useful for autocomplete."""
    rows = (
        ParkingLot.query
        .filter_by(is_active=True)
        .with_entities(ParkingLot.pin_code)
        .distinct()
        .order_by(ParkingLot.pin_code)
        .all()
    )
    return jsonify([r.pin_code for r in rows]), 200
