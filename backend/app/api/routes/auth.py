from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.user import UserCreate, UserLogin, Token, UserResponse
from app.services.auth_service import auth_service
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """Register a new campus canteen administrator account."""
    return auth_service.register_user(db, user_in)


@router.post("/signup", response_model=Token, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def signup_alias(user_in: UserCreate, db: Session = Depends(get_db)):
    """Frontend compatibility alias for user registration."""
    return auth_service.register_user(db, user_in)


@router.post("/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Authenticate campus administrator and receive JWT token."""
    return auth_service.authenticate_user(db, credentials)


@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """Retrieve profile of currently authenticated administrator."""
    return current_user


@router.post("/logout")
def logout():
    """Stateless JWT logout acknowledgment (client discards session token)."""
    return {"message": "Logged out successfully."}

