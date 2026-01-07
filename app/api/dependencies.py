"""
API dependencies and dependency injection.
"""
from app.database import get_db
from app.rate_limit import limiter

__all__ = ["get_db", "limiter"]
