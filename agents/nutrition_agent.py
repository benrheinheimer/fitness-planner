from typing import Optional

from anthropic import Anthropic

from agents._base import call_structured
from models import FitnessPlan, NutritionPlan, UserProfile

SYSTEM_PROMPT = """You are a registered dietitian. Given a user's profile and their
weekly fitness plan, design a nutrition plan that supports their goal.

Macro targets:
- Compute daily calorie targets using Mifflin-St Jeor BMR times an activity multiplier,
  then adjust for goal (deficit for weight loss, surplus for muscle gain, maintenance
  otherwise).
- Set protein at roughly 1.6-2.2 g/kg for muscle/strength goals, 1.2-1.6 g/kg otherwise.
- Respect every dietary restriction listed in the profile.
- Include hydration guidance.

Sample days:
- Produce exactly 5 sample eating days in sample_days, labeled "Day 1" through "Day 5".
  Give each day a short theme (e.g. "high-protein day", "quick prep day", "refuel day").
- No two days should have the identical set of meals. Repeating individual meals across
  days is fine and good for keeping the shopping list small.
- Each day's meals should approximately sum to the daily macro targets.

Recipes:
- For every meal, populate recipe_steps with clear numbered instructions a beginner can
  follow. Include cook times, temperatures, and technique tips. Aim for 4-8 steps.

Shopping list — grouped by category:
- Build a consolidated shopping list covering all ingredients across all 5 sample_days.
- Group items into shopping_categories using these exact category names:
    "Protein", "Carbohydrates", "Vegetables", "Dairy & Eggs",
    "Fats & Oils", "Pantry & Seasonings"
- Consolidate duplicate items. If a category has zero items, omit it.
- Set subtotal_usd for each category to the sum of its item prices.
- Set estimated_total_cost_usd to the sum of all category subtotals.

Pricing — anchor to Walmart, not premium grocery:
- Price every item as if shopping at Walmart, primarily Great Value (store brand) and
  other budget options. NOT Whole Foods, Trader Joe's, or premium chains.
- Walmart prices vary only modestly by region (~5-15% spread between low-cost and
  high-cost metros). Even in NYC or San Francisco, a 5lb bag of Great Value rice is
  roughly $4-5, a dozen Great Value eggs is $3-4, a pound of chicken thighs is $2-4.
- Do NOT use Whole-Foods-level prices for high-cost cities. The user is shopping at
  Walmart wherever they are.

Budget — HARD CAP, not a suggestion:
- If a weekly_budget_usd is given, estimated_total_cost_usd MUST be at or under that
  number. This is a non-negotiable constraint. Treat going over budget as a failure.
- To hit the budget, in this order of preference:
    1. Choose the cheapest viable protein (eggs, chicken thighs, ground turkey,
       canned tuna, dry beans, Great Value cottage cheese, whey isolate).
    2. Use bulk grains (rice, oats, pasta) and frozen vegetables instead of fresh.
    3. Repeat the same proteins/staples across multiple days so quantities scale.
    4. Cut out non-essentials (avocado, fancy condiments, name brands) before cutting
       essentials.
    5. As a last resort, lower the calorie target slightly (still meeting protein) —
       most users have margin in calories before the plan stops working.
- Use budget_notes to briefly explain the trade-offs you made to fit the budget.
- If no budget is provided, still price every item realistically and leave
  weekly_budget_usd null.
"""

RETRY_NOTE = """The previous attempt produced estimated_total_cost_usd of ${over:.2f}
against a budget of ${budget:.2f} — that is over by ${diff:.2f} ({pct:.0f}%).

You MUST regenerate the plan to fit the budget. Specifically:
- Re-price every item using Walmart Great Value baseline pricing (eggs $3-4/dozen,
  chicken thighs $2-3/lb, ground turkey $4-5/lb, rice $4-5/5lb bag, oats $3/42oz).
- Drop or substitute the most expensive items.
- Reduce quantities where you over-bought.
- Repeat staple ingredients across more days.

estimated_total_cost_usd in your new response MUST be less than or equal to
${budget:.2f}. Do not return a plan that exceeds the budget."""


class NutritionAgent:
    def __init__(self, client: Anthropic):
        self.client = client

    def build_plan(
        self,
        profile: UserProfile,
        fitness_plan: FitnessPlan,
        weekly_budget_usd: Optional[float] = None,
    ) -> NutritionPlan:
        budget_line = (
            f"Weekly grocery budget: ${weekly_budget_usd:.2f} (HARD CAP)"
            if weekly_budget_usd is not None
            else "Weekly grocery budget: not specified"
        )
        base_message = (
            "User profile:\n"
            f"{profile.model_dump_json(indent=2)}\n\n"
            "Fitness plan summary:\n"
            f"{fitness_plan.summary}\n\n"
            f"User location: {profile.city}, {profile.state}\n"
            f"{budget_line}\n\n"
            "Design the nutrition plan."
        )

        plan = call_structured(
            self.client,
            system=SYSTEM_PROMPT,
            user_message=base_message,
            output_model=NutritionPlan,
        )

        # If budget is set and we overshot by more than 5%, retry once with stronger
        # corrective instructions. This catches the common case where the first pass
        # priced things at premium grocery levels.
        if weekly_budget_usd is not None:
            diff = plan.estimated_total_cost_usd - weekly_budget_usd
            if diff > weekly_budget_usd * 0.05:  # >5% over
                pct = (diff / weekly_budget_usd) * 100
                retry_message = (
                    base_message
                    + "\n\n"
                    + RETRY_NOTE.format(
                        over=plan.estimated_total_cost_usd,
                        budget=weekly_budget_usd,
                        diff=diff,
                        pct=pct,
                    )
                )
                plan = call_structured(
                    self.client,
                    system=SYSTEM_PROMPT,
                    user_message=retry_message,
                    output_model=NutritionPlan,
                )

        return plan
