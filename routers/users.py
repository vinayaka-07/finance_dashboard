"""
Users Router

Handles user management endpoints with role-based access control.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from schemas.user import UserCreate, UserUpdate, UserResponse
from services.user_service import create_user, get_user_by_id, get_users, update_user
from middleware.auth import get_current_user, require_admin
from models.user import User, UserRole

users_router = APIRouter(prefix="/users", tags=["User Management"])


@users_router.get("/me", response_model=UserResponse, summary="Get current user")
def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """
    Get information about the currently authenticated user.
    
    This endpoint is accessible to all authenticated users.
    """
    return UserResponse.model_validate(current_user)


@users_router.get("/", response_model=List[UserResponse], summary="List all users")
def list_users(
    skip: int = Query(0, ge=0, description="Number of users to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of users to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Get a list of all users with pagination.
    
    This endpoint is only accessible to administrators.
    """
    return get_users(db, skip=skip, limit=limit)


@users_router.post("/", response_model=UserResponse, summary="Create user")
def create_new_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Create a new user account.
    
    This endpoint is only accessible to administrators.
    
    - **email**: User's email address (must be unique)
    - **username**: Unique username (3-100 characters)
    - **password**: User password (6-100 characters)
    - **full_name**: User's full name (optional)
    - **role**: User role (viewer/analyst/admin)
    """
    return create_user(db, user_data)


@users_router.get("/{user_id}", response_model=UserResponse, summary="Get user by ID")
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Get user information by ID.
    
    This endpoint is only accessible to administrators.
    """
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@users_router.patch("/{user_id}", response_model=UserResponse, summary="Update user")
def update_user_info(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Update user information.
    
    This endpoint is only accessible to administrators.
    
    - **email**: New email address (optional)
    - **full_name**: New full name (optional)
    - **role**: New role (optional)
    - **is_active**: Account status (optional)
    """
    return update_user(db, user_id, user_data)
