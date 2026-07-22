"""
Diet Recommendation Agent
Generates personalized weekly meal plans from the user's health profile.
"""
from backend.rag import retrieve as rag
from backend.rag import prompts
from backend.services import watsonx_client
from backend.db.models import HealthProfile
from backend.config import get_settings

settings = get_settings()

_PLAN_QUERY = (
    "balanced meal plan macros protein carbs fat micronutrients "
    "daily calorie requirements dietary guidelines"
)


class DietRecommendationAgent:
    name = "diet_recommendation"

    async def run(
        self,
        profile: HealthProfile,
        days: int = 7,
    ) -> dict:
        # Enrich RAG query with disease context
        disease_str = " ".join(profile.diseases or [])
        query = f"{_PLAN_QUERY} {disease_str} {profile.diet_type} diet"
        hits = rag.retrieve(query, top_k=6, disease_filter=disease_str or None)
        context, sources = rag.build_context_block(hits)

        prompt = prompts.meal_plan(profile, context, days=days)
        try:
            plan = watsonx_client.generate_json(prompt, model_id=settings.GRANITE_MAIN_MODEL, max_tokens=3000)
        except Exception:
            plan = []

        return {
            "plan": plan if isinstance(plan, list) else [],
            "sources": sources,
            "weekly_notes": (
                f"Plan tailored for {profile.diet_type} diet"
                + (f" with {', '.join(profile.diseases)} management" if profile.diseases else "")
            ),
        }


diet_recommendation_agent = DietRecommendationAgent()
