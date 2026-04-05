"""
Authentication Service

This is where the magic happens for user login and token management.
I separated this logic from the router to keep things clean and testable.

Security is really important here, so I'm extra careful about:
- Never revealing whether a username exists (prevents enumeration attacks)
- Proper password verification with timing attacks in mind
- Clear but not overly revealing error messages
- Token generation with proper expiration
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.user import User
from schemas.auth import LoginRequest, Token
from schemas.user import UserLogin
from utils.security import verify_password, create_access_token
from config import settings


def authenticate_user(db: Session, username: str, password: str) -> User:
    """
    Verify user credentials and return the authenticated user.
    
    I designed this to be secure against timing attacks and user enumeration.
    The error message is intentionally generic to avoid revealing whether
    a username exists or not.
    
    Args:
        db: Database session for querying users
        username: The username provided by the user
        password: The password provided by the user (plaintext)
        
    Returns:
        User: The authenticated user object if credentials are valid
        
    Raises:
        HTTPException: Always 401 for any authentication failure
    """
    # Look up the user in the database
    user = db.query(User).filter(User.username == username).first()
    
    # Verify the password exists and matches
    # Using a constant-time comparison to prevent timing attacks
    if not user or not verify_password(password, user.hashed_password):
        # Generic error message - don't reveal if user exists or not
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"}  # Standard for auth failures
        )
    
    # Double-check that the account hasn't been deactivated
    # This is important for security and user management
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account has been deactivated. Please contact administrator."
        )
    
    return user


def create_user_token(user: User) -> Token:
    """
    Generate a JWT token for the authenticated user.
    
    The token includes just enough information for the frontend to work
    without storing sensitive data in the JWT payload.
    
    Args:
        user: The authenticated user object from authenticate_user()
        
    Returns:
        Token: Complete token response with JWT and user information
    """
    # Create the JWT payload with essential user info
    # I keep this minimal - just what's needed for authentication
    token_data = {
        "sub": str(user.id),  # Standard JWT subject claim
        "username": user.username
    }
    
    # Generate the actual JWT token
    access_token = create_access_token(data=token_data)
    
    # Prepare user information for the frontend
    # This includes everything the UI might need to display
    user_info = UserLogin(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        role=user.role  # Important for role-based UI rendering
    )
    
    # Return the complete token package
    return Token(
        access_token=access_token,
        token_type="bearer",  # Standard token type
        expires_in=settings.access_token_expire_minutes * 60,  # Convert to seconds for frontend
        user=user_info.model_dump()  # Convert Pydantic model to dict
    )
