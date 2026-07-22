"""
SQLAlchemy ORM models for the Nutrition Agent database.
"""
import uuid
from datetime import datetime, date
from sqlalchemy import (
    Column, String, Float, Integer, Boolean, Date, DateTime,
    ForeignKey, Text, ARRAY, UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


def new_uuid():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    user_id    = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    email      = Column(String(255), unique=True, nullable=False, index=True)
    name       = Column(String(100))
    hashed_pw  = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active  = Column(Boolean, default=True)

    profile    = relationship("HealthProfile", back_populates="user", uselist=False, cascade="all, delete")
    meals      = relationship("Meal", back_populates="user", cascade="all, delete")
    goals      = relationship("Goal", back_populates="user", cascade="all, delete")
    progress   = relationship("Progress", back_populates="user", cascade="all, delete")


class HealthProfile(Base):
    __tablename__ = "health_profiles"

    profile_id   = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    user_id      = Column(UUID(as_uuid=False), ForeignKey("users.user_id", ondelete="CASCADE"), unique=True)
    age          = Column(Integer)
    gender       = Column(String(10))     # male | female | other
    height_cm    = Column(Float)
    weight_kg    = Column(Float)
    activity_lvl = Column(String(20))     # sedentary | lightly_active | active | very_active
    diseases     = Column(ARRAY(String))  # ['diabetes', 'hypertension']
    allergies    = Column(ARRAY(String))  # ['gluten', 'lactose']
    diet_type    = Column(String(20))     # veg | vegan | non-veg | eggetarian
    goal         = Column(String(20))     # lose | gain | maintain
    updated_at   = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    user = relationship("User", back_populates="profile")

    @property
    def bmi(self) -> float | None:
        if self.height_cm and self.weight_kg:
            return round(self.weight_kg / ((self.height_cm / 100) ** 2), 1)
        return None

    @property
    def tdee(self) -> float | None:
        """Harris-Benedict + activity multiplier."""
        if not all([self.age, self.gender, self.height_cm, self.weight_kg]):
            return None
        if self.gender == "male":
            bmr = 88.36 + (13.4 * self.weight_kg) + (4.8 * self.height_cm) - (5.7 * self.age)
        else:
            bmr = 447.6 + (9.2 * self.weight_kg) + (3.1 * self.height_cm) - (4.3 * self.age)
        multipliers = {
            "sedentary": 1.2, "lightly_active": 1.375,
            "active": 1.55, "very_active": 1.725,
        }
        return round(bmr * multipliers.get(self.activity_lvl or "sedentary", 1.2))


class Meal(Base):
    __tablename__ = "meals"

    meal_id    = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    user_id    = Column(UUID(as_uuid=False), ForeignKey("users.user_id", ondelete="CASCADE"))
    logged_at  = Column(DateTime(timezone=True), server_default=func.now())
    meal_type  = Column(String(20))   # breakfast | lunch | dinner | snack
    log_method = Column(String(10))   # text | image | voice
    raw_input  = Column(Text)
    image_url  = Column(Text)

    user             = relationship("User", back_populates="meals")
    nutrition_items  = relationship("NutritionLog", back_populates="meal", cascade="all, delete")


class NutritionLog(Base):
    __tablename__ = "nutrition_logs"

    log_id     = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    meal_id    = Column(UUID(as_uuid=False), ForeignKey("meals.meal_id", ondelete="CASCADE"))
    food_item  = Column(String(255))
    quantity_g = Column(Float)
    calories   = Column(Float)
    protein_g  = Column(Float)
    carbs_g    = Column(Float)
    fat_g      = Column(Float)
    fiber_g    = Column(Float)
    sugar_g    = Column(Float)
    vitamins   = Column(JSONB)   # {"B12": 0.5, "D": 1.2, "C": 30}
    minerals   = Column(JSONB)   # {"iron": 3.1, "calcium": 200}

    meal = relationship("Meal", back_populates="nutrition_items")


class Goal(Base):
    __tablename__ = "goals"

    goal_id        = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    user_id        = Column(UUID(as_uuid=False), ForeignKey("users.user_id", ondelete="CASCADE"))
    type           = Column(String(20))   # lose | gain | maintain
    target_weight  = Column(Float)
    target_calories= Column(Integer)
    target_macros  = Column(JSONB)        # {"protein_pct":30,"carb_pct":45,"fat_pct":25}
    start_date     = Column(Date, default=date.today)
    end_date       = Column(Date)
    is_active      = Column(Boolean, default=True)

    user = relationship("User", back_populates="goals")


class Progress(Base):
    __tablename__ = "progress"
    __table_args__ = (UniqueConstraint("user_id", "recorded_on"),)

    progress_id  = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    user_id      = Column(UUID(as_uuid=False), ForeignKey("users.user_id", ondelete="CASCADE"))
    recorded_on  = Column(Date, default=date.today)
    weight_kg    = Column(Float)
    bmi          = Column(Float)
    avg_calories = Column(Float)
    avg_protein  = Column(Float)
    water_ml     = Column(Integer)
    streak_days  = Column(Integer, default=0)

    user = relationship("User", back_populates="progress")


class FoodDatabase(Base):
    __tablename__ = "food_database"

    food_id      = Column(UUID(as_uuid=False), primary_key=True, default=new_uuid)
    name         = Column(String(255), index=True)
    name_local   = Column(String(255))
    category     = Column(String(100))
    source       = Column(String(20))   # USDA | IFCT | WHO
    per_100g     = Column(JSONB)        # all nutrient values per 100g
    allergens    = Column(ARRAY(String))
    last_updated = Column(Date, default=date.today)
