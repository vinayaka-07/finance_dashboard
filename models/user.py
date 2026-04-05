"""
User Model

Defines the User entity with role-based access control.
Supports the three roles: Viewer, Analyst, Admin as per requirements.
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum as SAEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from database import Base


class UserRole(str, enum.Enum):
    """User roles with hierarchical permissions."""
    VIEWER = "viewer"    # Can only view dashboard data
    ANALYST = "analyst"  # Can view records and access insights
    ADMIN = "admin"      # Full management access


class User(Base):
    """
    User model representing system users with role-based permissions.
    
    Attributes:
        id: Primary key
        email: Unique email address
        username: Unique username for login
        hashed_password: Bcrypt hashed password
        full_name: User's full name (optional)
        role: User role (Viewer/Analyst/Admin)
        is_active: Whether user account is active
        created_at: Account creation timestamp
        updated_at: Last update timestamp
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    role = Column(SAEnum(UserRole), default=UserRole.VIEWER, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    financial_records = relationship("FinancialRecord", back_populates="created_by_user")

    def __repr__(self):
        return f"<User(username='{self.username}', role='{self.role.value}')>"
