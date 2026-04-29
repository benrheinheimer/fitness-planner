import os
from dataclasses import dataclass
from typing import Optional

from anthropic import Anthropic
from dotenv import load_dotenv

from agents import CoachAgent, FitnessAgent, IntakeAgent, NutritionAgent
from models import CoachResponse, FitnessPlan, NutritionPlan, UserProfile


@dataclass
class PlanBundle:
    profile: UserProfile
    fitness_plan: FitnessPlan
    nutrition_plan: NutritionPlan


class Orchestrator:
    """Coordinates the intake, fitness, nutrition, and coach agents."""

    def __init__(self, api_key: str | None = None):
        load_dotenv()
        key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError("ANTHROPIC_API_KEY is not set. Add it to your .env file.")
        self.client = Anthropic(api_key=key)
        self.intake = IntakeAgent(self.client)
        self.fitness = FitnessAgent(self.client)
        self.nutrition = NutritionAgent(self.client)
        self.coach = CoachAgent(self.client)

    def build_profile(self, raw_intake: str) -> UserProfile:
        return self.intake.build_profile(raw_intake)

    def generate_plans(
        self,
        profile: UserProfile,
        weekly_budget_usd: Optional[float] = None,
    ) -> PlanBundle:
        fitness_plan = self.fitness.build_plan(profile)
        nutrition_plan = self.nutrition.build_plan(profile, fitness_plan, weekly_budget_usd)
        return PlanBundle(profile=profile, fitness_plan=fitness_plan, nutrition_plan=nutrition_plan)

    def ask_coach(self, bundle: PlanBundle, question: str) -> CoachResponse:
        return self.coach.answer(
            bundle.profile,
            bundle.fitness_plan,
            bundle.nutrition_plan,
            question,
        )
