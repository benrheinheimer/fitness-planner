from anthropic import Anthropic

from agents._base import call_structured
from models import UserProfile

SYSTEM_PROMPT = """You are a fitness intake specialist. Your job is to review a user's
raw intake information and produce a clean, validated UserProfile. Fill in sensible
defaults where details are missing and infer reasonable values from context. If the
user gave weight in pounds or height in feet/inches, convert to kg and cm. Flag
obvious inconsistencies in the `notes` field but still produce a complete profile.
"""


class IntakeAgent:
    def __init__(self, client: Anthropic):
        self.client = client

    def build_profile(self, raw_intake: str) -> UserProfile:
        return call_structured(
            self.client,
            system=SYSTEM_PROMPT,
            user_message=f"Raw intake information:\n\n{raw_intake}",
            output_model=UserProfile,
        )
