"""
API Routers Package

Contains all API endpoint routers for the Finance Dashboard API.
"""

from .auth import auth_router
from .users import users_router
from .records import records_router
from .dashboard import dashboard_router
from .docs import docs_router

__all__ = [
    "auth_router",
    "users_router", 
    "records_router",
    "dashboard_router",
    "docs_router"
]
