# backend/models/__init__.py

"""
Models package initializer.
Imports models and database instance for easier access.
"""

from .database import db
from .user import User, create_admin_user
from .parking import ParkingLot, ParkingSpot, Reservation

__all__ = [
    "db",
    "User",
    "create_admin_user",
    "ParkingLot",
    "ParkingSpot",
    "Reservation"
]
