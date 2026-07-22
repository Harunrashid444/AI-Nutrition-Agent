"""
Diet router — /api/v1/diet
"""
from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.db.session import get_db
from backend.db.models import User, HealthProfile
from backend.models.schemas import MealPlanResponse
from backend.services.auth import get_current_user
from backend.agents.diet_agent import diet_recommendation_agent
from backend.services.redis_client import cache_get, cache_set
import json
from datetime import datetime

router = APIRouter()


@router.post("/recommend", response_model=MealPlanResponse)
async def recommend_diet(
    days: int = Query(default=7, ge=1, le=14),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    cache_key = f"meal_plan:{current_user.user_id}:{days}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    result = await db.execute(
        select(HealthProfile).where(HealthProfile.user_id == current_user.user_id)
    )
    profile = result.scalar_one_or_none()

    response = await diet_recommendation_agent.run(profile, days=days)
    output = {
        "plan": response.get("plan", []),
        "generated_at": datetime.utcnow().isoformat(),
        "sources": response.get("sources", []),
        "weekly_notes": response.get("weekly_notes"),
    }
    await cache_set(cache_key, output, ttl=3600)
    return output


@router.get("/plan/{plan_date}")
async def get_plan_for_date(
    plan_date: date,
    current_user: User = Depends(get_current_user),
):
    cache_key = f"meal_plan:{current_user.user_id}:7"
    cached = await cache_get(cache_key)
    if not cached:
        return {"detail": "No plan found for this date. Generate one first via POST /recommend"}
    day_name = plan_date.strftime("%A")
    for day in cached.get("plan", []):
        if day.get("day", "").lower() == day_name.lower():
            return day
    return {"detail": f"No plan entry for {day_name}"}
