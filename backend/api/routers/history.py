"""
History router — /api/v1/history
"""
from datetime import date, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, cast, Date

from backend.db.session import get_db
from backend.db.models import User, Meal, NutritionLog, Progress
from backend.services.auth import get_current_user

router = APIRouter()


@router.get("/meals")
async def meal_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, le=100),
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    q = select(Meal).where(Meal.user_id == current_user.user_id)
    if start_date:
        q = q.where(cast(Meal.logged_at, Date) >= start_date)
    if end_date:
        q = q.where(cast(Meal.logged_at, Date) <= end_date)
    q = q.order_by(Meal.logged_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    meals = result.scalars().all()
    return {"page": page, "page_size": page_size, "meals": meals}


@router.get("/reports")
async def weekly_report(
    week_start: Optional[date] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Returns a structured weekly summary report."""
    start = week_start or (date.today() - timedelta(days=6))
    end = start + timedelta(days=6)

    result = await db.execute(
        select(Progress).where(
            Progress.user_id == current_user.user_id,
            and_(Progress.recorded_on >= start, Progress.recorded_on <= end),
        ).order_by(Progress.recorded_on)
    )
    records = result.scalars().all()

    if not records:
        return {"detail": "No progress data found for this week."}

    avg_cal = sum(r.avg_calories or 0 for r in records) / len(records)
    avg_protein = sum(r.avg_protein or 0 for r in records) / len(records)
    weights = [r.weight_kg for r in records if r.weight_kg]
    weight_change = round(weights[-1] - weights[0], 2) if len(weights) >= 2 else 0

    return {
        "week_start": start,
        "week_end": end,
        "days_logged": len(records),
        "avg_daily_calories": round(avg_cal, 1),
        "avg_daily_protein_g": round(avg_protein, 1),
        "weight_change_kg": weight_change,
        "streak_days": records[-1].streak_days if records else 0,
        "records": [
            {
                "date": str(r.recorded_on),
                "weight_kg": r.weight_kg,
                "avg_calories": r.avg_calories,
                "water_ml": r.water_ml,
            }
            for r in records
        ],
    }
