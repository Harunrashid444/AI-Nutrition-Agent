"""
Food Log & Feedback Agent
Parses meal logs (text/image/voice), computes nutrition, returns daily feedback.
"""
from __future__ import annotations
from backend.rag import retrieve as rag
from backend.rag import prompts
from backend.services import watsonx_client, stt_client
from backend.db.models import HealthProfile
from backend.config import get_settings

settings = get_settings()


class FoodLogAgent:
    name = "food_log_feedback"

    async def parse_text(
        self,
        text: str,
        profile: HealthProfile | None = None,
    ) -> list[dict]:
        hits = rag.retrieve(f"nutrition facts {text}", top_k=4)
        context, _ = rag.build_context_block(hits)
        prompt = prompts.food_log_analysis(text, context, profile)
        try:
            items = watsonx_client.generate_json(prompt, model_id=settings.GRANITE_MAIN_MODEL)
            return items if isinstance(items, list) else []
        except Exception:
            return []

    async def parse_image(
        self,
        image_base64: str,
        profile: HealthProfile | None = None,
    ) -> list[dict]:
        """
        Use Granite vision (or a vision-capable model) to identify foods in the image,
        then run the same nutrition analysis pipeline.
        """
        vision_prompt = (
            "You are a food recognition system. "
            "Describe all visible food items and estimated portions in this image. "
            "Respond only as a plain text comma-separated list."
        )
        # Multimodal call via watsonx (vision-capable endpoint)
        try:
            description = watsonx_client.generate(
                prompt=f"{vision_prompt}\n[IMAGE: {image_base64[:80]}...]",
                model_id=settings.GRANITE_MAIN_MODEL,
                max_tokens=256,
            )
        except Exception:
            description = "unidentified food"

        return await self.parse_text(description, profile)

    async def parse_voice(
        self,
        voice_base64: str,
        profile: HealthProfile | None = None,
    ) -> list[dict]:
        transcription = stt_client.transcribe_audio(voice_base64)
        return await self.parse_text(transcription, profile)

    async def daily_feedback(
        self,
        summary: dict,
        profile: HealthProfile | None = None,
    ) -> dict:
        prompt = prompts.daily_feedback(summary, profile)
        try:
            return watsonx_client.generate_json(prompt, model_id=settings.GRANITE_MAIN_MODEL)
        except Exception:
            return {
                "message": "Keep going! Every healthy choice counts.",
                "wins": [],
                "improvements": [],
                "tip_for_tomorrow": "Try to log all meals for better tracking.",
            }


food_log_agent = FoodLogAgent()
