from enum import Enum

from pydantic import BaseModel, Field


class MuscleGroup(str, Enum):
    CHEST = "chest"
    SHOULDERS = "shoulders"
    TRAPS = "traps"
    UPPER_BACK = "upper_back"
    LATS = "lats"
    LOWER_BACK = "lower_back"
    BICEPS = "biceps"
    TRICEPS = "triceps"
    FOREARMS = "forearms"
    CORE = "core"
    GLUTES = "glutes"
    QUADS = "quads"
    HAMSTRINGS = "hamstrings"
    CALVES = "calves"


class Exercise(BaseModel):
    name: str
    sets: int = Field(ge=1)
    reps: str
    rest_seconds: int = Field(ge=0)
    target_muscles: list[MuscleGroup] = Field(default_factory=list)
    notes: str = ""


class Workout(BaseModel):
    day: str
    focus: str
    warmup: str
    exercises: list[Exercise]
    cooldown: str
    estimated_duration_minutes: int = Field(ge=0)


class FitnessPlan(BaseModel):
    summary: str
    weekly_schedule: list[Workout]
    progression_notes: str
    safety_notes: str
