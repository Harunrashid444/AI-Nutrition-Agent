"""
Food Log router — /api/v1/food
"""
from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, cast, Date

from backend.db.session import get_db
from backend.db.models import User, HealthProfile, Meal, NutritionLog
from backend.models.schemas import FoodLogRequest, FoodLogResponse, NutrientBreakdown
from backend.services.auth import get_current_user
from backend.services import cos_client
from backend.services.redis_client import publish_dashboard_update
from backend.agents.log_agent import food_log_agent

router = APIRouter()


@router.post("/log", response_model=FoodLogResponse, status_code=201)
async def log_meal(
    payload: FoodLogRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Fetch user profile for context
    prof_result = await db.execute(
        select(HealthProfile).where(HealthProfile.user_id == current_user.user_id)
    )
    profile = prof_result.scalar_one_or_none()

    # Resolve image URL if present
    image_url = None
    if payload.image_base64:
        image_url = cos_client.upload_image(payload.image_base64)

    # Parse food items from appropriate modality
    if payload.log_method == "text" and payload.text_input:
        items_raw = await food_log_agent.parse_text(payload.text_input, profile)
    elif payload.log_method == "image" and payload.image_base64:
        items_raw = await food_log_agent.parse_image(payload.image_base64, profile)
    elif payload.log_method == "voice" and payload.voice_base64:
        items_raw = await food_log_agent.parse_voice(payload.voice_base64, profile)
    else:
        raise HTTPException(400, "Provide text_input, image_base64, or voice_base64 matching log_method")

    # Persist meal
    meal = Meal(
        user_id=current_user.user_id,
        meal_type=payload.meal_type,
        log_method=payload.log_method,
        raw_input=payload.text_input,
        image_url=image_url,
    )
    db.add(meal)
    await db.flush()

    # Persist nutrition items
    total = {"calories": 0.0, "protein_g": 0.0, "carbs_g": 0.0, "fat_g": 0.0}
    db_items: list[NutritionLog] = []
    for item in items_raw:
        log = NutritionLog(
            meal_id=meal.meal_id,
            food_item=item.get("food_item", "Unknown"),
            quantity_g=item.get("quantity_g", 0),
            calories=item.get("calories", 0),
            protein_g=item.get("protein_g", 0),
            carbs_g=item.get("carbs_g", 0),
            fat_g=item.get("fat_g", 0),
            fiber_g=item.get("fiber_g", 0),
            sugar_g=item.get("sugar_g", 0),
            vitamins=item.get("vitamins", {}),
            minerals=item.get("minerals", {}),
        )
        db.add(log)
        db_items.append(log)
        for k in total:
            total[k] += item.get(k, 0)

    await db.commit()
    await db.refresh(meal)

    # Publish live dashboard event
    await publish_dashboard_update(current_user.user_id, {
        "event": "meal_logged",
        "meal_type": payload.meal_type,
        **total,
    })

    return FoodLogResponse(
        meal_id=meal.meal_id,
        logged_at=meal.logged_at,
        meal_type=meal.meal_type,
        items=[NutrientBreakdown(**{
            "food_item": i.food_item,
            "quantity_g": i.quantity_g or 0,
            "calories": i.calories or 0,
            "protein_g": i.protein_g or 0,
            "carbs_g": i.carbs_g or 0,
            "fat_g": i.fat_g or 0,
            "fiber_g": i.fiber_g or 0,
            "sugar_g": i.sugar_g or 0,
            "vitamins": i.vitamins or {},
            "minerals": i.minerals or {},
        }) for i in db_items],
        **total,
    )


@router.get("/log/{log_date}")
async def get_meals_for_date(
    log_date: date,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Meal).where(
            Meal.user_id == current_user.user_id,
            cast(Meal.logged_at, Date) == log_date,
        )
    )
    meals = result.scalars().all()
    return meals
