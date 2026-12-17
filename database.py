"""Backward-compatible import for scripts that used database.get_connection."""
from db_connection import get_connection

__all__ = ["get_connection"]
