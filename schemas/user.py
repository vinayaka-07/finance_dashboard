"""
User Schemas

Defines schemas for user creation, update, and response operations.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from models.user import UserRole


class UserCreate(BaseModel):
    """Schema for creating a new user."""
    email: str = Field(..., description="User email address")
    username: str = Field(..., min_length=3, max_length=100, description="Unique username")
    password: str = Field(..., min_length=6, max_length=100, description="User password")
    full_name: Optional[str] = Field(None, max_length=255, description="User's full name")
    role: UserRole = Field(default=UserRole.VIEWER, description="User role")


class UserUpdate(BaseModel):
    """Schema for updating user information."""
    email: Optional[str] = Field(None, description="User email address")
    full_name: Optional[str] = Field(None, max_length=255, description="User's full name")
    role: Optional[UserRole] = Field(None, description="User role")
    is_active: Optional[bool] = Field(None, description="User account status")


class UserResponse(BaseModel):
    """Schema for user response (without sensitive data)."""
    id: int
    email: str
    username: str
    full_name: Optional[str]
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    """Schema for user login response."""
    id: int
    email: str
    username: str
    full_name: Optional[str]
    role: UserRole

    class Config:
        from_attributes = True
