import logging
from datetime import timedelta

from fastapi.security import OAuth2PasswordRequestForm

from app.db.session import get_database
from app.schemas.models import User, UserCreate, Token
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.config import settings
from app.core.exceptions import ConflictError, AuthenticationError

logger = logging.getLogger(__name__)

class AuthService:
    """Service for handling authentication operations"""

    @staticmethod
    async def register_user(user: UserCreate) -> User:
        """Register a new user"""
        db = get_database()

        # Check if user already exists
        existing_user = await db.users.find_one({"email": user.email})
        if existing_user:
            raise ConflictError("Email already registered")

        existing_username = await db.users.find_one({"username": user.username})
        if existing_username:
            raise ConflictError("Username already taken")

        # Hash password
        hashed_password = get_password_hash(user.password)

        # Create user document
        user_doc = {
            "email": user.email,
            "username": user.username,
            "hashed_password": hashed_password,
            "role": user.role,
            "is_active": True
        }

        result = await db.users.insert_one(user_doc)
        user_doc["id"] = str(result.inserted_id)

        logger.info(f"User registered: {user.email}")
        return User(**user_doc)

    @staticmethod
    async def authenticate_user(form_data: OAuth2PasswordRequestForm) -> Token:
        """Authenticate user and return access token"""
        db = get_database()
        user = await db.users.find_one({"email": form_data.username})  # OAuth2 uses username field for email

        if not user or not verify_password(form_data.password, user["hashed_password"]):
            raise AuthenticationError("Incorrect email or password")

        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        access_token = create_access_token(
            data={"sub": user["email"], "role": user["role"]}, expires_delta=access_token_expires
        )

        logger.info(f"User logged in: {user['email']}")
        return Token(access_token=access_token, token_type="bearer")

    @staticmethod
    async def get_all_users() -> list[User]:
        """Get all users (admin only)"""
        db = get_database()
        users = []
        async for user_doc in db.users.find():
            users.append(User(**user_doc))
        return users