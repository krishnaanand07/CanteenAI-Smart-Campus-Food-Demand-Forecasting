from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, Token, UserResponse
from app.core.security import hash_password, verify_password, create_access_token


class AuthService:
    @staticmethod
    def register_user(db: Session, user_in: UserCreate) -> Token:
        # Check if email is already registered
        existing = db.query(User).filter(User.email == user_in.email.lower().strip()).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An account with this email address already exists.",
            )

        new_user = User(
            email=user_in.email.lower().strip(),
            full_name=user_in.full_name.strip(),
            hashed_password=hash_password(user_in.password),
            role=user_in.role or "canteen_admin",
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        token = create_access_token(subject=new_user.id)
        return Token(
            token=token,
            user=UserResponse.model_validate(new_user),
        )

    @staticmethod
    def authenticate_user(db: Session, credentials: UserLogin) -> Token:
        # Accept either email or username field
        lookup_email = credentials.email or credentials.username
        if not lookup_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is required for authentication.",
            )

        user = db.query(User).filter(User.email == lookup_email.lower().strip()).first()
        if not user or not verify_password(credentials.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token = create_access_token(subject=user.id)
        return Token(
            token=token,
            user=UserResponse.model_validate(user),
        )


auth_service = AuthService()

