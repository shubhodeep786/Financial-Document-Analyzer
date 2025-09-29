from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from app.schemas.models import User, UserCreate, Token
from app.services.auth_service import AuthService
from app.api.v1.deps import get_current_user, get_current_admin_user

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

@router.post("/register", response_model=User)
async def register_user(user: UserCreate):
    """Register a new user"""
    return await AuthService.register_user(user)

@router.post("/login", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """Login and get access token"""
    return await AuthService.authenticate_user(form_data)

@router.get("/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user

@router.get("/users", response_model=list[User])
async def get_users(current_user: User = Depends(get_current_admin_user)):
    """Get all users (admin only)"""
    return await AuthService.get_all_users()