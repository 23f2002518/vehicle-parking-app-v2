"""
Cache utility functions for Redis-based caching with expiry.
Comprehensive caching system for the Vehicle Parking App.
"""
import json
from backend.extensions import redis_client

CACHE_EXPIRY = 60  # seconds

# ============================================================================
# CACHE SETTERS (Store data with TTL)
# ============================================================================

def cache_parking_lots(lots_data):
    """Cache parking lots list for 60 seconds."""
    redis_client.setex("parking_lots_cache", CACHE_EXPIRY, json.dumps(lots_data))


def cache_parking_spots(lot_id, spots_data):
    """Cache parking spots for a specific lot for 60 seconds."""
    key = f"spots_cache_{lot_id}"
    redis_client.setex(key, CACHE_EXPIRY, json.dumps(spots_data))


def cache_user_dashboard(user_id, dashboard_data):
    """Cache user dashboard data for 60 seconds."""
    key = f"user_dashboard_cache_{user_id}"
    redis_client.setex(key, CACHE_EXPIRY, json.dumps(dashboard_data))


def cache_user_history(user_id, page, history_data):
    """Cache user history for a specific page for 60 seconds."""
    key = f"user_history_cache_{user_id}_page_{page}"
    redis_client.setex(key, CACHE_EXPIRY, json.dumps(history_data))


def cache_user_summary(user_id, summary_data):
    """Cache user summary statistics for 60 seconds."""
    key = f"user_summary_cache_{user_id}"
    redis_client.setex(key, CACHE_EXPIRY, json.dumps(summary_data))


def cache_admin_dashboard(dashboard_data):
    """Cache admin dashboard data for 60 seconds."""
    redis_client.setex("admin_dashboard_cache", CACHE_EXPIRY, json.dumps(dashboard_data))


def cache_admin_lots(lots_data):
    """Cache admin parking lots view for 60 seconds."""
    redis_client.setex("admin_lots_cache", CACHE_EXPIRY, json.dumps(lots_data))


def cache_admin_users(users_data):
    """Cache admin users list for 60 seconds."""
    redis_client.setex("admin_users_cache", CACHE_EXPIRY, json.dumps(users_data))


def cache_admin_spots(lot_id, spots_data):
    """Cache admin spots view for a lot for 60 seconds."""
    key = f"admin_spots_cache_{lot_id}"
    redis_client.setex(key, CACHE_EXPIRY, json.dumps(spots_data))


# ============================================================================
# CACHE GETTERS (Retrieve cached data)
# ============================================================================

def get_cached_parking_lots():
    """Retrieve cached parking lots if available."""
    cached = redis_client.get("parking_lots_cache")
    if cached:
        return json.loads(cached)
    return None


def get_cached_parking_spots(lot_id):
    """Retrieve cached parking spots for a lot if available."""
    key = f"spots_cache_{lot_id}"
    cached = redis_client.get(key)
    if cached:
        return json.loads(cached)
    return None


def get_cached_user_dashboard(user_id):
    """Retrieve cached user dashboard if available."""
    key = f"user_dashboard_cache_{user_id}"
    cached = redis_client.get(key)
    if cached:
        return json.loads(cached)
    return None


def get_cached_user_history(user_id, page):
    """Retrieve cached user history for a specific page if available."""
    key = f"user_history_cache_{user_id}_page_{page}"
    cached = redis_client.get(key)
    if cached:
        return json.loads(cached)
    return None


def get_cached_user_summary(user_id):
    """Retrieve cached user summary if available."""
    key = f"user_summary_cache_{user_id}"
    cached = redis_client.get(key)
    if cached:
        return json.loads(cached)
    return None


def get_cached_admin_dashboard():
    """Retrieve cached admin dashboard if available."""
    cached = redis_client.get("admin_dashboard_cache")
    if cached:
        return json.loads(cached)
    return None


def get_cached_admin_lots():
    """Retrieve cached admin parking lots view if available."""
    cached = redis_client.get("admin_lots_cache")
    if cached:
        return json.loads(cached)
    return None


def get_cached_admin_users():
    """Retrieve cached admin users list if available."""
    cached = redis_client.get("admin_users_cache")
    if cached:
        return json.loads(cached)
    return None


def get_cached_admin_spots(lot_id):
    """Retrieve cached admin spots view for a lot if available."""
    key = f"admin_spots_cache_{lot_id}"
    cached = redis_client.get(key)
    if cached:
        return json.loads(cached)
    return None


# ============================================================================
# CACHE INVALIDATION (Clear caches when data changes)
# ============================================================================

def clear_parking_lots_cache():
    """Invalidate parking lots cache (call after admin creates/edits/deletes lots)."""
    redis_client.delete("parking_lots_cache")
    redis_client.delete("admin_lots_cache")


def clear_parking_spots_cache(lot_id):
    """Invalidate parking spots cache for a specific lot (call after booking/releasing)."""
    key = f"spots_cache_{lot_id}"
    admin_key = f"admin_spots_cache_{lot_id}"
    redis_client.delete(key)
    redis_client.delete(admin_key)


def clear_all_spots_cache():
    """Invalidate all parking spots caches."""
    # Get all keys matching pattern
    keys = redis_client.keys("spots_cache_*")
    admin_keys = redis_client.keys("admin_spots_cache_*")
    all_keys = keys + admin_keys
    if all_keys:
        redis_client.delete(*all_keys)


def clear_user_dashboard_cache(user_id):
    """Invalidate user dashboard cache."""
    key = f"user_dashboard_cache_{user_id}"
    redis_client.delete(key)


def clear_user_history_cache(user_id):
    """Invalidate all cached history pages for a user."""
    # Clear all pages for this user
    keys = redis_client.keys(f"user_history_cache_{user_id}_page_*")
    if keys:
        redis_client.delete(*keys)


def clear_user_summary_cache(user_id):
    """Invalidate user summary cache."""
    key = f"user_summary_cache_{user_id}"
    redis_client.delete(key)


def clear_all_user_cache(user_id):
    """Invalidate all cached data for a specific user."""
    clear_user_dashboard_cache(user_id)
    clear_user_history_cache(user_id)
    clear_user_summary_cache(user_id)


def clear_admin_dashboard_cache():
    """Invalidate admin dashboard cache."""
    redis_client.delete("admin_dashboard_cache")


def clear_admin_users_cache():
    """Invalidate admin users list cache."""
    redis_client.delete("admin_users_cache")


def clear_all_admin_cache():
    """Invalidate all admin-related caches."""
    clear_admin_dashboard_cache()
    clear_parking_lots_cache()
    clear_admin_users_cache()
    clear_all_spots_cache()
