"""
Agents router — /api/v1/agents
Chat, feedback, and WebSocket live dashboard.
"""
import uuid
import json
import asyncio
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.db.session import get_db
from backend.db.models import User, HealthProfile
from backend.models.schemas import AgentChatRequest, AgentChatResponse
from backend.services.auth import get_current_user
from backend.services.redis_client import get_redis
from backend.agents import router as agent_router

router = APIRouter()


@router.post("/chat", response_model=AgentChatResponse)
async def chat(
    payload: AgentChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    prof_result = await db.execute(
        select(HealthProfile).where(HealthProfile.user_id == current_user.user_id)
    )
    profile = prof_result.scalar_one_or_none()
    conv_id = payload.conversation_id or str(uuid.uuid4())

    result = await agent_router.route(payload.message, profile)

    # Build a clean response
    answer = (
        result.get("answer")
        or result.get("advice")
        or result.get("message")
        or str(result.get("plan", ""))[:500]
        or "Here's what I found."
    )
    return AgentChatResponse(
        response=answer,
        agent_used=result.get("agent_used", "nutrition_knowledge"),
        sources=result.get("sources", []),
        conversation_id=conv_id,
        follow_up_suggestions=[
            "What should I eat for lunch today?",
            "Show me my macro breakdown",
            "Log my dinner",
        ],
    )


@router.get("/feedback")
async def daily_feedback(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from backend.api.routers.dashboard import daily_summary
    from datetime import date
    summary = await daily_summary(date.today(), current_user, db)
    prof_result = await db.execute(
        select(HealthProfile).where(HealthProfile.user_id == current_user.user_id)
    )
    profile = prof_result.scalar_one_or_none()
    from backend.agents.log_agent import food_log_agent
    return await food_log_agent.daily_feedback(summary.model_dump(), profile)


@router.websocket("/ws/dashboard/{user_id}")
async def dashboard_ws(websocket: WebSocket, user_id: str):
    """WebSocket endpoint for live dashboard updates via Redis pub/sub."""
    await websocket.accept()
    redis = get_redis()
    pubsub = redis.pubsub()
    await pubsub.subscribe(f"dashboard:{user_id}")
    try:
        while True:
            message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if message and message["type"] == "message":
                await websocket.send_text(message["data"])
            await asyncio.sleep(0.1)
    except WebSocketDisconnect:
        await pubsub.unsubscribe(f"dashboard:{user_id}")
