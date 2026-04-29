from typing import Optional

from pydantic import BaseModel, Field


class MacroTargets(BaseModel):
    calories: int = Field(ge=0)
    protein_g: int = Field(ge=0)
    carbs_g: int = Field(ge=0)
    fat_g: int = Field(ge=0)


class Meal(BaseModel):
    name: str
    description: str
    calories: int = Field(ge=0)
    protein_g: int = Field(ge=0)
    carbs_g: int = Field(ge=0)
    fat_g: int = Field(ge=0)
    ingredients: list[str]
    prep_minutes: int = Field(ge=0)
    recipe_steps: list[str]


class DayPlan(BaseModel):
    label: str
    theme: str
    meals: list[Meal]


class ShoppingItem(BaseModel):
    name: str
    quantity: str
    estimated_price_usd: float = Field(ge=0)


class ShoppingCategory(BaseModel):
    category: str
    items: list[ShoppingItem]
    subtotal_usd: float = Field(ge=0)


class NutritionPlan(BaseModel):
    summary: str
    daily_targets: MacroTargets
    sample_days: list[DayPlan]
    hydration_notes: str
    shopping_categories: list[ShoppingCategory]
    estimated_total_cost_usd: float = Field(ge=0)
    weekly_budget_usd: Optional[float] = None
    budget_notes: str
