"""
Agent Router — detects intent and dispatches to the appropriate agent.
"""
from __future__ import annotations
from backend.services import watsonx_client
from backend.rag import prompts
from backend.db.models import HealthProfile
from backend.config import get_settings
from backend.agents.nutrition_agent import nutrition_knowledge_agent
from backend.agents.diet_agent import diet_recommendation_agent
from backend.agents.health_agent import health_advisory_agent
from backend.agents.log_agent import food_log_agent

settings = get_settings()

INTENT_MAP = {
    "nutrition_qa":    "nutrition_knowledge",
    "meal_plan":       "diet_recommendation",
    "food_log":        "food_log_feedback",
    "health_advisory": "health_advisory",
    "daily_feedback":  "food_log_feedback",
    "general":         "nutrition_knowledge",
}


async def detect_intent(message: str) -> str:
    prompt = prompts.detect_intent(message)
    try:
        intent = watsonx_client.generate(
            prompt, model_id=settings.GRANITE_FAST_MODEL, max_tokens=20, temperature=0.0
        ).strip().lower()
        return intent if intent in INTENT_MAP else "general"
    except Exception:
        return "general"


async def route(
    message: str,
    profile: HealthProfile | None = None,
    summary: dict | None = None,
) -> dict:
    intent = await detect_intent(message)
    agent_name = INTENT_MAP[intent]

    if intent == "meal_plan" and profile:
        result = await diet_recommendation_agent.run(profile)
        result["agent_used"] = agent_name
        result["intent"] = intent
        return result

    if intent == "health_advisory":
        result = await health_advisory_agent.run(message, profile)
        result["agent_used"] = agent_name
        result["intent"] = intent
        return result

    if intent == "daily_feedback" and summary:
        result = await food_log_agent.daily_feedback(summary, profile)
        result["agent_used"] = agent_name
        result["intent"] = intent
        return result

    # Default: nutrition Q&A
    result = await nutrition_knowledge_agent.run(message, profile)
    result["agent_used"] = agent_name
    result["intent"] = intent
    return result
