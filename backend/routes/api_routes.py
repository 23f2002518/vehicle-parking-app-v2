from flask import Blueprint, jsonify, request, send_file
from flask_login import login_required, current_user
from backend.models.database import db
from backend.models.parking import ParkingLot, ParkingSpot, Reservation
from backend.models.user import User
from backend.extensions import cache, redis_client
from sqlalchemy import func
from datetime import datetime, timedelta
import json

api_bp = Blueprint('api', __name__)

@api_bp.route('/parking-lots', methods=['GET'])
def get_parking_lots():
    """Get all parking lots with availability (Cached)"""
    # Check cache first
    cached = redis_client.get("parking_lots_cache")
    
    if cached:
        return jsonify(json.loads(cached)), 200

    # Fetch from DB
    lots = ParkingLot.query.all()
    result = []
    for lot in lots:
        lot_data = lot.to_dict()
        # ADDED: Include spots for dropdown
        lot_data['spots'] = [spot.to_dict() for spot in lot.spots]
        result.append(lot_data)

    # Cache for 60 seconds
    redis_client.setex("parking_lots_cache", 60, json.dumps(result))

    return jsonify(result), 200

@api_bp.route('/parking-spots/<int:lot_id>', methods=['GET'])
def get_spots(lot_id):
    """Get spots for a lot (Direct API)"""
    key = f"spots_cache_{lot_id}"

    cached = redis_client.get(key)
    if cached:
        return jsonify(json.loads(cached)), 200

    spots = ParkingSpot.query.filter_by(lot_id=lot_id).all()
    result = [spot.to_dict() for spot in spots]

    redis_client.setex(key, 60, json.dumps(result))
    return jsonify(result), 200

@api_bp.route('/parking-lots/<int:lot_id>/spots', methods=['GET'])
def get_lot_spots(lot_id):
    """Get all spots for a specific lot (Cached, App Compatible)"""
    # Try to get spots from cache (reusing the same key as get_spots)
    key = f"spots_cache_{lot_id}"
    cached_spots = redis_client.get(key)
    
    if cached_spots:
        spots_data = json.loads(cached_spots)
    else:
        spots = ParkingSpot.query.filter_by(lot_id=lot_id).all()
        spots_data = [spot.to_dict() for spot in spots]
        redis_client.setex(key, 60, json.dumps(spots_data))
        
    lot = ParkingLot.query.get_or_404(lot_id)
    return jsonify({
        'lot': lot.to_dict(),
        'spots': spots_data
    }), 200

@api_bp.route('/search', methods=['GET'])
def search():
    """Search parking lots by location, address, or pin code"""
    query = request.args.get('q', '')
    
    if not query:
        return jsonify({'error': 'Search query required'}), 400
    
    lots = ParkingLot.query.filter(
        (ParkingLot.prime_location_name.contains(query)) |
        (ParkingLot.address.contains(query)) |
        (ParkingLot.pin_code.contains(query))
    ).all()
    
    return jsonify([lot.to_dict() for lot in lots]), 200

@api_bp.route('/stats', methods=['GET'])
@login_required
def get_stats():
    """Get general statistics"""
    if current_user.is_admin:
        # Admin stats
        total_spots = ParkingSpot.query.count()
        available_spots = ParkingSpot.query.filter_by(status='A').count()
        occupied_spots = ParkingSpot.query.filter_by(status='O').count()
        total_users = User.query.filter_by(is_admin=False).count()
        
        return jsonify({
            'total_spots': total_spots,
            'available_spots': available_spots,
            'occupied_spots': occupied_spots,
            'total_users': total_users
        }), 200
    else:
        # User stats
        total_reservations = Reservation.query.filter_by(user_id=current_user.id).count()
        active_reservations = Reservation.query.filter_by(
            user_id=current_user.id, is_active=True
        ).count()
        
        return jsonify({
            'total_reservations': total_reservations,
            'active_reservations': active_reservations
        }), 200