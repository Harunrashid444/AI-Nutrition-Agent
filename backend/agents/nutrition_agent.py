"""
Nutrition Knowledge Agent
Answers nutrition questions using RAG over USDA/WHO/NIH/IFCT data.
"""
from backend.rag import retrieve as rag
from backend.rag import prompts
from backend.services import watsonx_client
from backend.db.models import HealthProfile
from backend.config import get_settings

settings = get_settings()


class NutritionKnowledgeAgent:
    name = "nutrition_knowledge"

    async def run(
        self,
        query: str,
        profile: HealthProfile | None = None,
    ) -> dict:
        hits = rag.retrieve(query)
        context, sources = rag.build_context_block(hits)

        if not hits:
            return {
                "answer": "I don't have reliable data on this topic right now. Please consult a nutritionist.",
                "key_nutrients": [],
                "sources_used": [],
                "disclaimer": "⚠ Please consult a qualified healthcare provider.",
            }

        prompt = prompts.nutrition_qa(query, context, profile)
        try:
            result = watsonx_client.generate_json(prompt, model_id=settings.GRANITE_MAIN_MODEL)
        except Exception:
            result = {"answer": "Unable to process request.", "sources_used": sources}

        result["sources"] = sources
        return result


# Singleton
nutrition_knowledge_agent = NutritionKnowledgeAgent()
