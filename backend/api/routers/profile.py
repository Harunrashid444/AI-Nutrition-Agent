"""
Profile & Auth router — /api/v1/users
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.db.session import get_db
from backend.db.models import User, HealthProfile
from backend.models.schemas import (
    UserCreate, UserLogin, TokenResponse, UserOut,
    HealthProfileIn, HealthProfileOut, OnboardRequest, OnboardResponse,
)
from backend.services.auth import hash_password, verify_password, create_token, get_current_user

router = APIRouter()


@router.post("/register", response_model=UserOut, status_code=201)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == payload.email))
    if existing.scalar_one_or_none():
        raise HTTPException(400, "Email already registered")
    user = User(email=payload.email, name=payload.name, hashed_pw=hash_password(payload.password))
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
async def login(payload: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(payload.password, user.hashed_pw):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"access_token": create_token(user.user_id)}


@router.post("/onboard", response_model=OnboardResponse, status_code=201)
async def onboard(payload: OnboardRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == payload.user.email))
    if existing.scalar_one_or_none():
        raise HTTPException(400, "Email already registered")
    user = User(
        email=payload.user.email,
        name=payload.user.name,
        hashed_pw=hash_password(payload.user.password),
    )
    db.add(user)
    await db.flush()
    profile = HealthProfile(user_id=user.user_id, **payload.profile.model_dump())
    db.add(profile)
    await db.commit()
    await db.refresh(user)
    await db.refresh(profile)
    token = create_token(user.user_id)
    return {"user": user, "profile": profile, "access_token": token}


@router.get("/profile", response_model=HealthProfileOut)
async def get_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(HealthProfile).where(HealthProfile.user_id == current_user.user_id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(404, "Profile not found")
    return profile


@router.put("/profile", response_model=HealthProfileOut)
async def update_profile(
    payload: HealthProfileIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(HealthProfile).where(HealthProfile.user_id == current_user.user_id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        profile = HealthProfile(user_id=current_user.user_id)
        db.add(profile)
    for k, v in payload.model_dump().items():
        setattr(profile, k, v)
    await db.commit()
    await db.refresh(profile)
    return profile


@router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user
