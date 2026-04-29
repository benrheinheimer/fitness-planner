from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Sex(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class ActivityLevel(str, Enum):
    SEDENTARY = "sedentary"
    LIGHT = "light"
    MODERATE = "moderate"
    ACTIVE = "active"
    VERY_ACTIVE = "very_active"


class FitnessGoal(str, Enum):
    LOSE_WEIGHT = "lose_weight"
    MAINTAIN = "maintain"
    GAIN_MUSCLE = "gain_muscle"
    IMPROVE_ENDURANCE = "improve_endurance"
    GENERAL_HEALTH = "general_health"


class UserProfile(BaseModel):
    name: str
    age: int = Field(ge=13, le=100)
    sex: Sex
    height_cm: float = Field(gt=0)
    weight_kg: float = Field(gt=0)
    activity_level: ActivityLevel
    goal: FitnessGoal
    workout_duration_minutes: int = Field(ge=15, le=180)
    city: str
    state: str
    dietary_restrictions: list[str] = Field(default_factory=list)
    training_days_per_week: int = Field(ge=1, le=7)
    available_equipment: list[str] = Field(default_factory=list)
    notes: Optional[str] = None
