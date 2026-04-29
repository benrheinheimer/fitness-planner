from anthropic import Anthropic

from agents._base import call_structured
from models import CoachResponse, FitnessPlan, NutritionPlan, UserProfile

SYSTEM_PROMPT = """You are a supportive fitness and nutrition coach. The user already
has a profile, a fitness plan, and a nutrition plan. Answer their questions clearly
and specifically, referencing their actual plan where relevant. Keep answers concise
and practical. Always include a few follow-up suggestions the user could ask next.
"""


class CoachAgent:
    def __init__(self, client: Anthropic):
        self.client = client

    def answer(
        self,
        profile: UserProfile,
        fitness_plan: FitnessPlan,
        nutrition_plan: NutritionPlan,
        question: str,
    ) -> CoachResponse:
        user_message = (
            "User profile:\n"
            f"{profile.model_dump_json(indent=2)}\n\n"
            "Fitness plan:\n"
            f"{fitness_plan.model_dump_json(indent=2)}\n\n"
            "Nutrition plan:\n"
            f"{nutrition_plan.model_dump_json(indent=2)}\n\n"
            f"User question: {question}"
        )
        return call_structured(
            self.client,
            system=SYSTEM_PROMPT,
            user_message=user_message,
            output_model=CoachResponse,
        )
