"""
Prompt templates for all Granite model calls.
Each function returns a fully constructed prompt string.
"""
from __future__ import annotations
from backend.db.models import HealthProfile


SYSTEM_BASE = """You are NutriBot, an AI nutrition advisor powered by IBM watsonx and Granite.
Rules:
- Base all nutrient facts strictly on the provided Retrieved Evidence. Never fabricate values.
- Cite evidence inline as [SOURCE N].
- For disease-related queries, append: "⚠ Please consult a qualified healthcare provider."
- Respond only in valid JSON unless explicitly told otherwise.
- Be concise and actionable."""


def _profile_block(profile: HealthProfile | None) -> str:
    if not profile:
        return "User profile: Not available."
    diseases = ", ".join(profile.diseases or []) or "None"
    allergies = ", ".join(profile.allergies or []) or "None"
    return (
        f"User Profile — Age: {profile.age}, Gender: {profile.gender}, "
        f"BMI: {profile.bmi}, Goal: {profile.goal}, "
        f"Diet: {profile.diet_type}, Diseases: {diseases}, Allergies: {allergies}, "
        f"TDEE: {profile.tdee} kcal/day"
    )


# ── Nutrition Q&A ─────────────────────────────────────────────────────────────
def nutrition_qa(
    query: str,
    context: str,
    profile: HealthProfile | None = None,
) -> str:
    return f"""{SYSTEM_BASE}

{_profile_block(profile)}

Retrieved Evidence:
{context or "No evidence retrieved."}

User Question: {query}

Respond as JSON:
{{
  "answer": "<clear, evidence-based answer>",
  "key_nutrients": [{{"name": "...", "value": "...", "unit": "..."}}],
  "sources_used": ["SOURCE N", ...],
  "disclaimer": "<optional medical disclaimer>"
}}"""


# ── Meal Plan Generation ──────────────────────────────────────────────────────
def meal_plan(
    profile: HealthProfile,
    context: str,
    days: int = 7,
) -> str:
    diseases = ", ".join(profile.diseases or []) or "None"
    allergies = ", ".join(profile.allergies or []) or "None"
    return f"""{SYSTEM_BASE}

{_profile_block(profile)}

Retrieved Evidence:
{context}

Task: Generate a {days}-day personalized meal plan.
Constraints: {profile.diet_type} diet, avoid allergens [{allergies}], suitable for [{diseases}].
Target calories: {profile.tdee} kcal/day.

Respond as JSON array of {days} day objects:
[{{
  "day": "Monday",
  "breakfast": [{{"name":"...","quantity":"...","calories":0,"protein_g":0,"carbs_g":0,"fat_g":0}}],
  "lunch": [...],
  "dinner": [...],
  "snacks": [...],
  "total_calories": 0,
  "total_protein_g": 0,
  "total_carbs_g": 0,
  "total_fat_g": 0
}}, ...]"""


# ── Food Log Analysis ─────────────────────────────────────────────────────────
def food_log_analysis(
    food_description: str,
    context: str,
    profile: HealthProfile | None = None,
) -> str:
    return f"""{SYSTEM_BASE}

{_profile_block(profile)}

Retrieved Evidence:
{context}

Food Description: {food_description}

Analyze all food items. Respond as JSON array:
[{{
  "food_item": "...",
  "quantity_g": 0,
  "calories": 0,
  "protein_g": 0,
  "carbs_g": 0,
  "fat_g": 0,
  "fiber_g": 0,
  "sugar_g": 0,
  "vitamins": {{"B12": 0, "D": 0, "C": 0, "A": 0}},
  "minerals": {{"iron": 0, "calcium": 0, "zinc": 0}}
}}]"""


# ── Health Advisory ───────────────────────────────────────────────────────────
def health_advisory(
    query: str,
    context: str,
    profile: HealthProfile | None = None,
) -> str:
    return f"""{SYSTEM_BASE}

{_profile_block(profile)}

Retrieved Evidence:
{context}

Health Query: {query}

Respond as JSON:
{{
  "advice": "...",
  "safe_foods": ["..."],
  "foods_to_avoid": ["..."],
  "reason": "...",
  "sources_used": ["SOURCE N"],
  "clinical_review_needed": true/false,
  "disclaimer": "..."
}}"""


# ── Daily Feedback ────────────────────────────────────────────────────────────
def daily_feedback(
    summary: dict,
    profile: HealthProfile | None = None,
) -> str:
    return f"""{SYSTEM_BASE}

{_profile_block(profile)}

Today's Nutrition Summary:
Calories: {summary.get('calories_consumed', 0)}/{summary.get('calories_target', 2000)} kcal
Protein: {summary.get('protein_g', 0)}g, Carbs: {summary.get('carbs_g', 0)}g, Fat: {summary.get('fat_g', 0)}g
Water: {summary.get('water_ml', 0)} mL

Task: Provide a motivating, personalized daily feedback message.
Respond as JSON:
{{
  "message": "...",
  "wins": ["..."],
  "improvements": ["..."],
  "tip_for_tomorrow": "..."
}}"""


# ── Intent Detection (fast model) ─────────────────────────────────────────────
def detect_intent(message: str) -> str:
    return f"""Classify the user message into one of these intents:
- nutrition_qa
- meal_plan
- food_log
- health_advisory
- daily_feedback
- general

User message: "{message}"

Respond ONLY with the intent label, nothing else."""


# ── Image Food Recognition ────────────────────────────────────────────────────
def image_food_recognition(image_description: str) -> str:
    """Used when vision output is a text description of image contents."""
    return f"""{SYSTEM_BASE}

An image was analyzed and contains: {image_description}

Identify all visible food items and estimate portions. Respond as JSON array:
[{{"food_item":"...","estimated_quantity":"...","quantity_g":0}}]"""
