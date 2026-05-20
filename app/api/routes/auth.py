from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta
from typing import List
from uuid import UUID

from app.repositories import user_repository as crud
from app import models
from app.auth.login import get_current_user, require_roles
from app.auth.hashing import verify_password, hash_password
from app.auth.jwt import create_access_token
from app.db import get_db
from app.schemas.user import UserCreate, UserRead, UserUpdate
from app.services.audit_service import AuditService


router = APIRouter(prefix="/auth", tags=["auth"])


# ✅ Register new user
@router.post("/register", response_model=UserRead)
def register(user: UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    new_user = crud.create_user(db, user)
    return new_user


# ✅ Login (returns JWT token)
@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = crud.get_user_by_email(db, email=form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Log successful login
    audit_service = AuditService(db)
    audit_service.log_login(user.email)

    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(user.email, getattr(user, "role", "user"))
    return {"access_token": access_token, "token_type": "bearer"}


# ✅ Protected route (get current user)
@router.get("/me", response_model=UserRead)
def read_users_me(current_user: models.User = Depends(get_current_user)):
    return current_user


# ✅ User management routes (admin only)
@router.get("/users", response_model=List[UserRead])
def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles('admin'))
):
    users = crud.get_users(db, skip=skip, limit=limit)
    return users


@router.get("/users/{user_id}", response_model=UserRead)
def get_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles('admin'))
):
    user = crud.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/users/{user_id}", response_model=UserRead)
def update_user(
    user_id: UUID,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles('admin'))
):
    user = crud.update_user(db, user_id, user_update)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.delete("/users/{user_id}")
def delete_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles('admin'))
):
    if current_user.id == user_id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    
    success = crud.delete_user(db, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}
