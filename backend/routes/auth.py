from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List
from datetime import datetime, timezone, timedelta
import secrets
import string

from models import (
    UserCreate, UserResponse, UserInDB, UserInvite, UserUpdate,
    PasswordChange, Token, LoginRequest, UserRole
)
from utils.auth import (
    verify_password, get_password_hash, create_access_token, decode_token
)

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()

# This will be set by the main server
db = None


def set_db(database):
    global db
    db = database


def generate_temp_password(length=12):
    """Generate a secure temporary password"""
    alphabet = string.ascii_letters + string.digits + "!@#$%"
    return ''.join(secrets.choice(alphabet) for _ in range(length))


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> UserInDB:
    """Get current authenticated user from JWT token"""
    token = credentials.credentials
    payload = decode_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    email = payload.get("sub")
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )
    
    user = await db.users.find_one({"email": email}, {"_id": 0})
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    # Convert datetime strings back to datetime objects
    if isinstance(user.get('created_at'), str):
        user['created_at'] = datetime.fromisoformat(user['created_at'])
    
    return UserInDB(**user)


async def get_admin_user(current_user: UserInDB = Depends(get_current_user)) -> UserInDB:
    """Require admin role"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


@router.post("/login", response_model=Token)
async def login(login_data: LoginRequest):
    """Login with email and password"""
    user = await db.users.find_one({"email": login_data.email}, {"_id": 0})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if not verify_password(login_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated"
        )
    
    access_token = create_access_token(data={"sub": user["email"]})
    return Token(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: UserInDB = Depends(get_current_user)):
    """Get current user profile"""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        name=current_user.name,
        role=current_user.role,
        is_active=current_user.is_active,
        created_at=current_user.created_at
    )


@router.put("/me/password")
async def change_password(
    password_data: PasswordChange,
    current_user: UserInDB = Depends(get_current_user)
):
    """Change current user's password"""
    if not verify_password(password_data.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    new_hashed = get_password_hash(password_data.new_password)
    await db.users.update_one(
        {"email": current_user.email},
        {"$set": {"hashed_password": new_hashed}}
    )
    
    return {"message": "Password changed successfully"}


@router.post("/invite", response_model=dict)
async def invite_user(
    invite_data: UserInvite,
    current_user: UserInDB = Depends(get_admin_user)
):
    """Invite a new team member (admin only)"""
    # Check if user already exists
    existing = await db.users.find_one({"email": invite_data.email})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Generate temporary password
    temp_password = generate_temp_password()
    
    # Create user
    user = UserInDB(
        email=invite_data.email,
        name=invite_data.name,
        role=invite_data.role,
        hashed_password=get_password_hash(temp_password),
        invited_by=current_user.id
    )
    
    user_dict = user.model_dump()
    user_dict['created_at'] = user_dict['created_at'].isoformat()
    
    await db.users.insert_one(user_dict)
    
    return {
        "message": f"User invited successfully",
        "email": invite_data.email,
        "temporary_password": temp_password,
        "note": "Please share this password securely with the new team member"
    }


@router.get("/users", response_model=List[UserResponse])
async def list_users(current_user: UserInDB = Depends(get_admin_user)):
    """List all users (admin only)"""
    users = await db.users.find({}, {"_id": 0, "hashed_password": 0}).to_list(100)
    
    result = []
    for user in users:
        if isinstance(user.get('created_at'), str):
            user['created_at'] = datetime.fromisoformat(user['created_at'])
        result.append(UserResponse(**user))
    
    return result


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    current_user: UserInDB = Depends(get_admin_user)
):
    """Update a user (admin only)"""
    user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    update_data = {k: v for k, v in user_data.model_dump().items() if v is not None}
    
    if update_data:
        await db.users.update_one(
            {"id": user_id},
            {"$set": update_data}
        )
    
    updated_user = await db.users.find_one({"id": user_id}, {"_id": 0, "hashed_password": 0})
    if isinstance(updated_user.get('created_at'), str):
        updated_user['created_at'] = datetime.fromisoformat(updated_user['created_at'])
    
    return UserResponse(**updated_user)


@router.delete("/users/{user_id}")
async def deactivate_user(
    user_id: str,
    current_user: UserInDB = Depends(get_admin_user)
):
    """Deactivate a user (admin only)"""
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate your own account"
        )
    
    user = await db.users.find_one({"id": user_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    await db.users.update_one(
        {"id": user_id},
        {"$set": {"is_active": False}}
    )
    
    return {"message": "User deactivated successfully"}


@router.post("/users/{user_id}/reset-password", response_model=dict)
async def reset_user_password(
    user_id: str,
    current_user: UserInDB = Depends(get_admin_user)
):
    """Reset a user's password (admin only)"""
    user = await db.users.find_one({"id": user_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    temp_password = generate_temp_password()
    await db.users.update_one(
        {"id": user_id},
        {"$set": {"hashed_password": get_password_hash(temp_password)}}
    )
    
    return {
        "message": "Password reset successfully",
        "temporary_password": temp_password,
        "note": "Please share this password securely with the user"
    }
