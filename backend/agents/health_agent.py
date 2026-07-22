"""
Health Advisory Agent
Disease-aware dietary guidance with clinical safety guardrails.
"""
from backend.rag import retrieve as rag
from backend.rag import prompts
from backend.services import watsonx_client
from backend.db.models import HealthProfile
from backend.config import get_settings

settings = get_settings()

MEDICAL_KEYWORDS = {
    "diabetes", "hypertension", "pcos", "thyroid", "cholesterol",
    "kidney", "liver", "heart", "celiac", "anaemia", "anemia",
    "obesity", "ibs", "crohn", "gout", "arthritis",
}


class HealthAdvisoryAgent:
    name = "health_advisory"

    async def run(
        self,
        query: str,
        profile: HealthProfile | None = None,
    ) -> dict:
        # Build a focused disease-aware retrieval query
        diseases = profile.diseases if profile and profile.diseases else []
        disease_str = " ".join(diseases)
        retrieval_query = f"{query} {disease_str} dietary guidelines safe foods avoid"

        hits = rag.retrieve(retrieval_query, top_k=6, disease_filter=disease_str or None)
        context, sources = rag.build_context_block(hits)

        if not hits:
            return {
                "advice": "Insufficient evidence retrieved. Please consult a healthcare professional.",
                "safe_foods": [],
                "foods_to_avoid": [],
                "reason": "No matching guidelines found in knowledge base.",
                "clinical_review_needed": True,
                "sources_used": [],
                "disclaimer": "⚠ Always consult a qualified healthcare provider for medical dietary advice.",
            }

        prompt = prompts.health_advisory(query, context, profile)
        try:
            result = watsonx_client.generate_json(prompt, model_id=settings.GRANITE_DEEP_MODEL)
        except Exception:
            result = {
                "advice": "Unable to generate advisory at this time.",
                "clinical_review_needed": True,
            }

        result["sources"] = sources
        # Always flag clinical review for disease-related queries
        if any(kw in query.lower() for kw in MEDICAL_KEYWORDS):
            result["clinical_review_needed"] = True
        return result


health_advisory_agent = HealthAdvisoryAgent()
