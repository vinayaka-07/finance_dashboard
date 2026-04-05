"""
Pydantic Schemas Package

Contains all data validation and serialization schemas.
"""

from .user import UserCreate, UserUpdate, UserResponse, UserLogin
from .financial_record import FinancialRecordCreate, FinancialRecordUpdate, FinancialRecordResponse
from .auth import Token, TokenData, LoginRequest
from .dashboard import DashboardSummary, CategorySummary, TrendData, FinancialSummary

__all__ = [
    "UserCreate", "UserUpdate", "UserResponse", "UserLogin",
    "FinancialRecordCreate", "FinancialRecordUpdate", "FinancialRecordResponse",
    "Token", "TokenData", "LoginRequest",
    "DashboardSummary", "CategorySummary", "TrendData"
]
