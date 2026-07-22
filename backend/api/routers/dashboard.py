"""
Dashboard router — /api/v1/dashboard
"""
from datetime import date, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, cast, Date, and_

from backend.db.session import get_db
from backend.db.models import User, HealthProfile, Meal, NutritionLog, Goal, Progress
from backend.models.schemas import DailySummary, WeeklyTrend
from backend.services.auth import get_current_user
from backend.services.redis_client import cache_get, cache_set

router = APIRouter()

RDA_TARGETS = {
    "iron": 18.0, "calcium": 1000.0, "zinc": 11.0,
    "B12": 2.4, "D": 15.0, "C": 90.0, "A": 900.0,
}


@router.get("/summary", response_model=DailySummary)
async def daily_summary(
    summary_date: date | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    target_date = summary_date or date.today()
    cache_key = f"dashboard_summary:{current_user.user_id}:{target_date}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    # Fetch user goal for calorie target
    goal_result = await db.execute(
        select(Goal).where(Goal.user_id == current_user.user_id, Goal.is_active == True)
    )
    goal = goal_result.scalars().first()
    prof_result = await db.execute(
        select(HealthProfile).where(HealthProfile.user_id == current_user.user_id)
    )
    profile = prof_result.scalar_one_or_none()
    calorie_target = goal.target_calories if goal and goal.target_calories else (profile.tdee if profile else 2000)

    # Aggregate nutrition for the day
    meals_result = await db.execute(
        select(Meal.meal_id).where(
            Meal.user_id == current_user.user_id,
            cast(Meal.logged_at, Date) == target_date,
        )
    )
    meal_ids = [r[0] for r in meals_result.all()]

    if not meal_ids:
        summary = DailySummary(
            date=target_date, calories_consumed=0, calories_target=calorie_target or 2000,
            protein_g=0, carbs_g=0, fat_g=0, fiber_g=0, water_ml=0, meals_logged=0, deficiencies=[],
        )
        await cache_set(cache_key, summary.model_dump(mode="json"), ttl=120)
        return summary

    agg = await db.execute(
        select(
            func.coalesce(func.sum(NutritionLog.calories), 0).label("calories"),
            func.coalesce(func.sum(NutritionLog.protein_g), 0).label("protein_g"),
            func.coalesce(func.sum(NutritionLog.carbs_g), 0).label("carbs_g"),
            func.coalesce(func.sum(NutritionLog.fat_g), 0).label("fat_g"),
            func.coalesce(func.sum(NutritionLog.fiber_g), 0).label("fiber_g"),
        ).where(NutritionLog.meal_id.in_(meal_ids))
    )
    row = agg.one()

    # Simple deficiency check: check if vitamins are below 70% RDA across all logs
    deficiencies = []
    prog_result = await db.execute(
        select(Progress).where(
            Progress.user_id == current_user.user_id,
            Progress.recorded_on == target_date,
        )
    )
    progress = prog_result.scalar_one_or_none()
    water_ml = progress.water_ml if progress else 0

    # Check last 3 days for persistent deficiency (simplified)
    if row.protein_g < 40:
        deficiencies.append("Protein")
    if row.fiber_g < 15:
        deficiencies.append("Fiber")

    summary = DailySummary(
        date=target_date,
        calories_consumed=round(row.calories, 1),
        calories_target=calorie_target or 2000,
        protein_g=round(row.protein_g, 1),
        carbs_g=round(row.carbs_g, 1),
        fat_g=round(row.fat_g, 1),
        fiber_g=round(row.fiber_g, 1),
        water_ml=water_ml,
        meals_logged=len(meal_ids),
        deficiencies=deficiencies,
    )
    await cache_set(cache_key, summary.model_dump(mode="json"), ttl=120)
    return summary


@router.get("/trends", response_model=WeeklyTrend)
async def weekly_trends(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    today = date.today()
    last_7 = [today - timedelta(days=i) for i in range(6, -1, -1)]

    progress_result = await db.execute(
        select(Progress).where(
            Progress.user_id == current_user.user_id,
            Progress.recorded_on.in_(last_7),
        )
    )
    prog_by_date = {p.recorded_on: p for p in progress_result.scalars().all()}

    goal_result = await db.execute(
        select(Goal).where(Goal.user_id == current_user.user_id, Goal.is_active == True)
    )
    goal = goal_result.scalars().first()
    target_weight = goal.target_weight if goal else None

    weights = []
    bmis = []
    calories = []
    for d in last_7:
        p = prog_by_date.get(d)
        weights.append(p.weight_kg if p else None)
        bmis.append(p.bmi if p else None)
        calories.append(p.avg_calories if p else 0.0)

    # Goal progress %
    latest_weight = next((w for w in reversed(weights) if w is not None), None)
    goal_pct = 0.0
    if latest_weight and target_weight:
        prof_res = await db.execute(
            select(HealthProfile).where(HealthProfile.user_id == current_user.user_id)
        )
        profile = prof_res.scalar_one_or_none()
        start_w = profile.weight_kg if profile else latest_weight
        if start_w != target_weight:
            goal_pct = min(100.0, abs(start_w - latest_weight) / abs(start_w - target_weight) * 100)

    return WeeklyTrend(
        dates=last_7, weights=weights, calories=calories, bmis=bmis,
        goal_progress_pct=round(goal_pct, 1),
    )


@router.post("/water")
async def log_water(
    amount_ml: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    today = date.today()
    result = await db.execute(
        select(Progress).where(
            Progress.user_id == current_user.user_id,
            Progress.recorded_on == today,
        )
    )
    progress = result.scalar_one_or_none()
    if not progress:
        progress = Progress(user_id=current_user.user_id, recorded_on=today, water_ml=0)
        db.add(progress)
    progress.water_ml = (progress.water_ml or 0) + amount_ml
    await db.commit()
    return {"water_ml": progress.water_ml, "date": today}


@router.post("/weight")
async def log_weight(
    weight_kg: float,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    today = date.today()
    result = await db.execute(
        select(Progress).where(
            Progress.user_id == current_user.user_id,
            Progress.recorded_on == today,
        )
    )
    progress = result.scalar_one_or_none()
    if not progress:
        progress = Progress(user_id=current_user.user_id, recorded_on=today)
        db.add(progress)

    prof_res = await db.execute(
        select(HealthProfile).where(HealthProfile.user_id == current_user.user_id)
    )
    profile = prof_res.scalar_one_or_none()
    if profile:
        profile.weight_kg = weight_kg
    progress.weight_kg = weight_kg
    if profile and profile.height_cm:
        progress.bmi = round(weight_kg / ((profile.height_cm / 100) ** 2), 1)
    await db.commit()
    return {"weight_kg": weight_kg, "bmi": progress.bmi, "date": today}
