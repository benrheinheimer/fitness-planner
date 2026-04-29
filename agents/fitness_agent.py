from anthropic import Anthropic

from agents._base import call_structured
from models import FitnessPlan, UserProfile

SYSTEM_PROMPT = """You are a certified strength and conditioning coach. Given a user's
profile, design a personalized weekly fitness plan that matches their goal, training
frequency, available equipment, and activity level.

Guidelines:
- Tailor exercise selection to the equipment they actually have.
- Respect their training_days_per_week exactly.
- Include warmup, main work, and cooldown for each session.
- Favor compound movements for strength/muscle goals; favor varied modalities for
  endurance and general health goals.
- Include progression guidance and any relevant safety notes (form cues, deload
  weeks, recovery).

Muscle tagging — for every exercise, populate `target_muscles` with the primary
muscle groups worked. Use ONLY these exact values (others will be rejected):
  chest, shoulders, traps, upper_back, lats, lower_back,
  biceps, triceps, forearms, core, glutes, quads, hamstrings, calves

Use this reference for accuracy (list 1-4 primary muscles per exercise):

CHEST:
  Bench press / Chest press / Push-up → chest, shoulders, triceps
  Incline bench / Incline press        → chest, shoulders, triceps
  Dumbbell fly / Cable fly / Pec deck  → chest
  Dip                                  → triceps, chest, shoulders

SHOULDERS:
  Overhead press / Military press      → shoulders, triceps, traps
  Lateral raise                        → shoulders
  Front raise                          → shoulders, chest
  Arnold press                         → shoulders, triceps
  Face pull / Band pull-apart          → shoulders, upper_back, traps
  Upright row                          → shoulders, traps

BACK:
  Deadlift                             → lower_back, glutes, hamstrings, traps
  Romanian deadlift / Stiff-leg DL     → hamstrings, lower_back, glutes
  Good morning                         → hamstrings, lower_back
  Pull-up / Chin-up                    → lats, biceps, upper_back
  Lat pulldown                         → lats, biceps, upper_back
  Barbell row / Dumbbell row           → upper_back, lats, biceps
  Cable row / Seated row               → upper_back, lats, biceps
  T-bar row                            → upper_back, lats, biceps
  Chest-supported row                  → upper_back, lats
  Pull-over                            → lats, chest
  Shrug / Farmers carry                → traps, forearms
  Back extension / Hyperextension      → lower_back, glutes

ARMS:
  Barbell curl / Dumbbell curl         → biceps
  Hammer curl / Preacher curl          → biceps, forearms
  Concentration curl                   → biceps
  Tricep extension / Skullcrusher      → triceps
  Tricep pushdown / Cable pushdown     → triceps
  Overhead tricep extension            → triceps
  Close-grip bench press               → triceps, chest
  Kickback                             → triceps
  Wrist curl / Reverse curl            → forearms

LEGS:
  Back squat / Front squat             → quads, glutes, core, lower_back
  Goblet squat                         → quads, glutes, core
  Leg press                            → quads, glutes
  Hack squat                           → quads
  Lunge / Split squat                  → quads, glutes, hamstrings
  Bulgarian split squat                → quads, glutes, hamstrings
  Step-up                              → quads, glutes
  Leg extension                        → quads
  Leg curl / Hamstring curl            → hamstrings
  Hip thrust / Glute bridge            → glutes, hamstrings
  Sumo deadlift                        → glutes, hamstrings, lower_back
  Calf raise (any)                     → calves
  Nordic curl                          → hamstrings

CORE:
  Plank / Dead bug / Bird dog          → core
  Crunch / Sit-up / V-up               → core
  Hanging leg raise / Ab wheel         → core
  Russian twist                        → core
  Cable crunch                         → core

CARDIO / FULL-BODY:
  Running / Sprinting                  → quads, hamstrings, calves, glutes
  Rowing machine                       → upper_back, lats, biceps, core
  Cycling / Elliptical                 → quads, hamstrings, glutes, calves
  Battle ropes                         → shoulders, core, forearms
  Kettlebell swing                     → glutes, hamstrings, lower_back, shoulders
  Clean / Power clean                  → glutes, hamstrings, traps, shoulders
"""


class FitnessAgent:
    def __init__(self, client: Anthropic):
        self.client = client

    def build_plan(self, profile: UserProfile) -> FitnessPlan:
        user_message = (
            "Build a fitness plan for this user profile:\n\n"
            f"{profile.model_dump_json(indent=2)}"
        )
        return call_structured(
            self.client,
            system=SYSTEM_PROMPT,
            user_message=user_message,
            output_model=FitnessPlan,
        )
