"""
User Service

Handles user management business logic.
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from models.user import User, UserRole
from schemas.user import UserCreate, UserUpdate, UserResponse
from utils.security import hash_password


def create_user(db: Session, user_data: UserCreate) -> UserResponse:
    """
    Create a new user with hashed password.
    
    Args:
        db: Database session
        user_data: User creation data
        
    Returns:
        Created user response
        
    Raises:
        HTTPException: If username or email already exists
    """
    # Check if username already exists
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)
    ).first()
    
    if existing_user:
        if existing_user.username == user_data.username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )
    
    # Hash password
    hashed_password = hash_password(user_data.password)
    
    # Create user
    db_user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hashed_password,
        full_name=user_data.full_name,
        role=user_data.role
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return UserResponse.model_validate(db_user)


def get_user_by_id(db: Session, user_id: int) -> Optional[UserResponse]:
    """
    Get user by ID.
    
    Args:
        db: Database session
        user_id: User ID
        
    Returns:
        User response or None if not found
    """
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        return UserResponse.model_validate(user)
    return None


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[UserResponse]:
    """
    Get list of users with pagination.
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of user responses
    """
    users = db.query(User).offset(skip).limit(limit).all()
    return [UserResponse.model_validate(user) for user in users]


def update_user(db: Session, user_id: int, user_data: UserUpdate) -> UserResponse:
    """
    Update user information.
    
    Args:
        db: Database session
        user_id: User ID
        user_data: Update data
        
    Returns:
        Updated user response
        
    Raises:
        HTTPException: If user not found or email conflict
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check email uniqueness if email is being updated
    if user_data.email and user_data.email != user.email:
        existing_email = db.query(User).filter(User.email == user_data.email).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )
    
    # Update user fields
    update_data = user_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    return UserResponse.model_validate(user)
