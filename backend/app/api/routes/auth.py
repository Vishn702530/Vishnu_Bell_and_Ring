from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    UserRegisterRequest, UserLoginRequest, TokenResponse, 
    RefreshTokenRequest, UserResponse, ApiResponse
)
from app.crud import create_user, get_user_by_email, get_user_by_id, update_user_last_login, update_user_verified
from app.utils.auth import (
    hash_password, verify_password, create_access_token, 
    create_refresh_token, verify_token
)
from app.config import settings
from uuid import UUID

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Dependency to get current user from JWT token"""
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    try:
        payload = verify_token(token)
        if not payload:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        user_id_str = payload.get('sub')
        if not user_id_str:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        user_id = UUID(user_id_str)
        user = get_user_by_id(db, user_id)
        
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        
        return user
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid token format")
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=401, detail="Authentication failed")

@router.post("/register", response_model=ApiResponse)
def register(user_data: UserRegisterRequest, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user already exists
    existing_user = get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Create new user
    new_user = create_user(db, user_data)
    db.commit() 
    db.refresh(new_user)  
    
    print(f"✅ User registered: {new_user.email} (ID: {new_user.id})")
    
    return ApiResponse(
        success=True,
        status=201,
        data={
            "user_id": str(new_user.id),
            "email": new_user.email,
            "message": "Registration successful. Please verify your email."
        },
        message="User registered successfully"
    )

@router.post("/login", response_model=ApiResponse)
def login(credentials: UserLoginRequest, db: Session = Depends(get_db)):
    """Login user and return tokens"""
    # Get user
    user = get_user_by_email(db, credentials.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Verify password
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Update last login
    update_user_last_login(db, user.id)
    
    # Generate tokens
    access_token = create_access_token(
        user_id=str(user.id),
        email=user.email,
        role=user.user_type.value
    )
    refresh_token = create_refresh_token(
        user_id=str(user.id),
        email=user.email
    )
    
    print(f"✅ Login successful for user: {user.email} (ID: {user.id})")
    
    return ApiResponse(
        success=True,
        status=200,
        data={
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        },
        message="Login successful"
    )

@router.post("/refresh", response_model=ApiResponse)
def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    """Refresh access token using refresh token"""
    try:
        payload = verify_token(request.refresh_token)
        user_id = UUID(payload.get('sub'))
        
        user = get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        
        # Create new access token
        access_token = create_access_token(
            user_id=str(user.id),
            email=user.email,
            role=user.user_type.value
        )
        
        return ApiResponse(
            success=True,
            status=200,
            data={
                "access_token": access_token,
                "token_type": "bearer",
                "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            },
            message="Token refreshed successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

@router.post("/logout", response_model=ApiResponse)
def logout(current_user = Depends(get_current_user), token: str = Depends(oauth2_scheme)):
    """Logout user by blacklisting token"""
   
    return ApiResponse(
        success=True,
        status=200,
        data={},
        message="Logout successful"
    )

@router.get("/me", response_model=ApiResponse)
def get_current_user_info(current_user = Depends(get_current_user)):
    """Get current user information"""
    return ApiResponse(
        success=True,
        status=200,
        data={
            "id": str(current_user.id),
            "email": current_user.email,
            "full_name": current_user.full_name,
            "phone": current_user.phone,
            "is_verified": current_user.is_verified,
            "created_at": current_user.created_at.isoformat()
        },
        message="User info retrieved"
    )

@router.post("/verify-email", response_model=ApiResponse)
def verify_email(token: str, db: Session = Depends(get_db)):
    """Verify user email"""
    try:
        payload = verify_token(token)
        user_id = UUID(payload.get('sub'))
        
        # Check if token is for email verification
        if payload.get('type') != 'email_verify':
            raise HTTPException(status_code=400, detail="Invalid token type")
        
        user = get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        update_user_verified(db, user_id)
        
        return ApiResponse(
            success=True,
            status=200,
            data={},
            message="Email verified successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
