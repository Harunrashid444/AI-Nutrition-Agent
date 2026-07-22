"""
Nutrition search & analysis router — /api/v1/nutrition
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.db.session import get_db
from backend.db.models import User, HealthProfile
from backend.models.schemas import NutritionSearchResponse, NutritionAnalyzeRequest
from backend.services.auth import get_current_user
from backend.agents.nutrition_agent import nutrition_knowledge_agent
from backend.rag import retrieve as rag

router = APIRouter()


@router.get("/search", response_model=NutritionSearchResponse)
async def search_nutrition(
    q: str = Query(..., min_length=2),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    prof_result = await db.execute(
        select(HealthProfile).where(HealthProfile.user_id == current_user.user_id)
    )
    profile = prof_result.scalar_one_or_none()
    result = await nutrition_knowledge_agent.run(q, profile)
    hits = rag.retrieve(q)
    return NutritionSearchResponse(
        query=q,
        results=[{"answer": result.get("answer"), "nutrients": result.get("key_nutrients", [])}],
        sources=result.get("sources", []),
    )


@router.post("/analyze")
async def analyze_nutrition(
    payload: NutritionAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    prof_result = await db.execute(
        select(HealthProfile).where(HealthProfile.user_id == current_user.user_id)
    )
    profile = prof_result.scalar_one_or_none()
    combined_query = ", ".join(payload.foods)
    result = await nutrition_knowledge_agent.run(
        f"Analyze nutrition for: {combined_query}", profile
    )
    return result
