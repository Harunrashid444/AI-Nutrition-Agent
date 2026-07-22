"""
Pydantic v2 schemas for request/response validation.
"""
from __future__ import annotations
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date
import uuid


# ── Auth ──────────────────────────────────────────────────────────────────────
class UserCreate(BaseModel):
    email: EmailStr
    name: str
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    user_id: str
    email: str
    name: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Health Profile ────────────────────────────────────────────────────────────
class HealthProfileIn(BaseModel):
    age: int = Field(ge=1, le=120)
    gender: str = Field(pattern="^(male|female|other)$")
    height_cm: float = Field(gt=50, lt=300)
    weight_kg: float = Field(gt=10, lt=500)
    activity_lvl: str = Field(pattern="^(sedentary|lightly_active|active|very_active)$")
    diseases: List[str] = []
    allergies: List[str] = []
    diet_type: str = Field(pattern="^(veg|vegan|non-veg|eggetarian)$")
    goal: str = Field(pattern="^(lose|gain|maintain)$")


class HealthProfileOut(HealthProfileIn):
    profile_id: str
    bmi: Optional[float]
    tdee: Optional[float]
    updated_at: Optional[datetime]

    model_config = {"from_attributes": True}


# ── Onboarding ────────────────────────────────────────────────────────────────
class OnboardRequest(BaseModel):
    user: UserCreate
    profile: HealthProfileIn


class OnboardResponse(BaseModel):
    user: UserOut
    profile: HealthProfileOut
    access_token: str


# ── Diet / Meal Plan ──────────────────────────────────────────────────────────
class MealItem(BaseModel):
    name: str
    quantity: str
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    notes: Optional[str] = None


class DayPlan(BaseModel):
    day: str
    breakfast: List[MealItem]
    lunch: List[MealItem]
    dinner: List[MealItem]
    snacks: List[MealItem]
    total_calories: float
    total_protein_g: float
    total_carbs_g: float
    total_fat_g: float


class MealPlanResponse(BaseModel):
    plan: List[DayPlan]
    generated_at: datetime
    sources: List[str] = []
    weekly_notes: Optional[str] = None


# ── Food Logging ──────────────────────────────────────────────────────────────
class FoodLogRequest(BaseModel):
    meal_type: str = Field(pattern="^(breakfast|lunch|dinner|snack)$")
    log_method: str = Field(pattern="^(text|image|voice)$")
    text_input: Optional[str] = None
    image_base64: Optional[str] = None
    voice_base64: Optional[str] = None


class NutrientBreakdown(BaseModel):
    food_item: str
    quantity_g: float
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float
    sugar_g: float
    vitamins: Dict[str, float] = {}
    minerals: Dict[str, float] = {}


class FoodLogResponse(BaseModel):
    meal_id: str
    logged_at: datetime
    meal_type: str
    items: List[NutrientBreakdown]
    total_calories: float
    total_protein_g: float
    total_carbs_g: float
    total_fat_g: float
    feedback: Optional[str] = None


# ── Nutrition Search / Analyze ────────────────────────────────────────────────
class NutritionSearchResponse(BaseModel):
    query: str
    results: List[Dict[str, Any]]
    sources: List[str]


class NutritionAnalyzeRequest(BaseModel):
    foods: List[str]  # ["100g rice", "2 chapatis", "1 cup dal"]


# ── Dashboard ─────────────────────────────────────────────────────────────────
class DailySummary(BaseModel):
    date: date
    calories_consumed: float
    calories_target: int
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float
    water_ml: int
    meals_logged: int
    deficiencies: List[str]


class WeeklyTrend(BaseModel):
    dates: List[date]
    weights: List[Optional[float]]
    calories: List[float]
    bmis: List[Optional[float]]
    goal_progress_pct: float


# ── Agent Chat ────────────────────────────────────────────────────────────────
class AgentChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class AgentChatResponse(BaseModel):
    response: str
    agent_used: str
    sources: List[str] = []
    conversation_id: str
    follow_up_suggestions: List[str] = []


# ── Goals ─────────────────────────────────────────────────────────────────────
class GoalCreate(BaseModel):
    type: str = Field(pattern="^(lose|gain|maintain)$")
    target_weight: Optional[float] = None
    target_calories: Optional[int] = None
    target_macros: Optional[Dict[str, float]] = None
    end_date: Optional[date] = None
