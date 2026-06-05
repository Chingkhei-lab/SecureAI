import os
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional
from uuid import UUID

import asyncpg
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.database import execute, fetch_one
from app.models.schemas import Token, TokenData, UserBase, UserCreate, UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])
bearer_scheme = HTTPBearer(auto_error=True)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
SECRET_KEY = os.getenv("JWT_SECRET_KEY", os.getenv("SECRET_KEY", "change-me-in-production"))
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))


def _hash_password(password: str) -> str:
    return pwd_context.hash(password)


def _verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def _create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def _row_to_user_response(row: Any) -> UserResponse:
    return UserResponse.model_validate(dict(row))


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreate) -> UserResponse:
    hashed_password = _hash_password(user.password)
    try:
        await execute(
            """
            INSERT INTO users (email, name, password, role)
            VALUES ($1, $2, $3, $4)
            """,
            user.email,
            user.name,
            hashed_password,
            user.role,
        )
    except asyncpg.exceptions.UniqueViolationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered.") from exc

    created_user = await fetch_one(
        """
        SELECT id, email, name, role, created_at
        FROM users
        WHERE email = $1
        """,
        user.email,
    )
    if created_user is None:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="User registration failed.")
    return _row_to_user_response(created_user)


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
    existing_user = await fetch_one(
        """
        SELECT id, email, name, password, role, created_at
        FROM users
        WHERE email = $1
        """,
        form_data.username,
    )
    if existing_user is None or not _verify_password(form_data.password, existing_user["password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials.")

    access_token = _create_access_token(
        {
            "sub": str(existing_user["email"]),
            "user_id": str(existing_user["id"]),
            "role": existing_user["role"],
        }
    )
    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse)
async def me(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> UserResponse:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        token_data = TokenData(
            email=payload.get("sub"),
            user_id=UUID(payload["user_id"]) if payload.get("user_id") else None,
            role=payload.get("role"),
        )
    except (JWTError, KeyError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token.")

    if token_data.email is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload.")

    current_user = await fetch_one(
        """
        SELECT id, email, name, role, created_at
        FROM users
        WHERE email = $1
        """,
        token_data.email,
    )
    if current_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    return _row_to_user_response(current_user)
