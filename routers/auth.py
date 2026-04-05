"""
Authentication Router

This router handles the public-facing authentication endpoints.
I kept it simple - just login for now, but it's structured to easily
add features like password reset, refresh tokens, etc.

The router is thin - it just handles HTTP concerns and delegates
the actual business logic to the auth service.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from schemas.auth import LoginRequest, Token
from services.auth_service import authenticate_user, create_user_token

auth_router = APIRouter(
    prefix="/auth", 
    tags=["Authentication"],
    responses={
        401: {"description": "Invalid credentials or account deactivated"},
        500: {"description": "Internal server error during authentication"}
    }
)


@auth_router.post(
    "/login", 
    response_model=Token, 
    summary="Authenticate and get access token",
    description="""
    Login to the application using your username and password.
    
    This endpoint validates your credentials and returns a JWT token
    that you'll need for accessing protected endpoints.
    
    The token expires after 24 hours for security reasons.
    
    **Example Request:**
    ```json
    {
        "username": "admin",
        "password": "Admin123!"
    }
    ```
    
    **Example Response:**
    ```json
    {
        "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
        "token_type": "bearer",
        "expires_in": 86400,
        "user": {
            "id": 1,
            "username": "admin",
            "email": "admin@example.com",
            "full_name": "System Administrator",
            "role": "admin"
        }
    }
    ```
    """,
    response_description="JWT token and user information for successful authentication"
)
def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    User authentication endpoint.
    
    This is the main entry point for users to get access to the API.
    The flow is:
    1. Validate the request format (handled by Pydantic)
    2. Check credentials against the database
    3. Generate a JWT token if valid
    4. Return token and user info
    
    Args:
        login_data: LoginRequest containing username and password
        db: Database session dependency
        
    Returns:
        Token: JWT access token and user information
        
    Raises:
        HTTPException: 401 for invalid credentials, 500 for server errors
    """
    try:
        # Step 1: Authenticate the user with provided credentials
        user = authenticate_user(db, login_data.username, login_data.password)
        
        # Step 2: Generate JWT token for the authenticated user
        return create_user_token(user)
        
    except HTTPException:
        # Let authentication-related HTTP exceptions bubble up
        # These have proper status codes and error messages already
        raise
    except Exception as e:
        # Catch any unexpected errors to prevent stack traces leaking
        # Log the actual error for debugging (in production, use proper logging)
        print(f"Unexpected login error: {e}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication service temporarily unavailable. Please try again later."
        )
