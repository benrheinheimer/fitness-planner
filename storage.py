"""Per-user JSON persistence for profile, plan, and progress logs."""

import json
from pathlib import Path
from typing import Optional

from models import FitnessPlan, NutritionPlan, UserProfile

DATA_DIR = Path("data")
USER_DATA_DIR = DATA_DIR / "user_data"


def _ensure() -> None:
    USER_DATA_DIR.mkdir(parents=True, exist_ok=True)


def _user_file(username: str) -> Path:
    _ensure()
    return USER_DATA_DIR / f"{username.lower()}.json"


def _empty_data() -> dict:
    return {
        "profile": None,
        "plan": None,
        "weight_log": [],
        "exercise_log": [],
    }


def load_user_data(username: str) -> dict:
    f = _user_file(username)
    if not f.exists():
        return _empty_data()
    try:
        data = json.loads(f.read_text())
    except json.JSONDecodeError:
        return _empty_data()
    # Backfill any missing keys for older saves
    base = _empty_data()
    base.update(data)
    return base


def save_user_data(username: str, data: dict) -> None:
    _user_file(username).write_text(json.dumps(data, indent=2, default=str))


# ── Plan persistence ──────────────────────────────────────────────────────────

def save_plan(
    username: str,
    profile: UserProfile,
    fitness_plan: FitnessPlan,
    nutrition_plan: NutritionPlan,
) -> None:
    data = load_user_data(username)
    data["profile"] = profile.model_dump(mode="json")
    data["plan"] = {
        "fitness": fitness_plan.model_dump(mode="json"),
        "nutrition": nutrition_plan.model_dump(mode="json"),
    }
    save_user_data(username, data)


def load_plan(username: str):
    """Returns a PlanBundle if a saved plan exists and is still valid, else None."""
    from orchestrator import PlanBundle  # local import to avoid circular deps

    data = load_user_data(username)
    profile_d = data.get("profile")
    plan_d = data.get("plan")
    if not profile_d or not plan_d:
        return None
    try:
        profile = UserProfile.model_validate(profile_d)
        fitness = FitnessPlan.model_validate(plan_d["fitness"])
        nutrition = NutritionPlan.model_validate(plan_d["nutrition"])
        return PlanBundle(profile=profile, fitness_plan=fitness, nutrition_plan=nutrition)
    except Exception:
        # Schema drift between versions — treat as no saved plan.
        return None


def clear_plan(username: str) -> None:
    data = load_user_data(username)
    data["profile"] = None
    data["plan"] = None
    save_user_data(username, data)


# ── Progress logs ─────────────────────────────────────────────────────────────

def add_weight_entry(username: str, weight_lb: float, date_str: str, note: str = "") -> None:
    data = load_user_data(username)
    data["weight_log"].append(
        {"date": date_str, "weight_lb": float(weight_lb), "note": note}
    )
    save_user_data(username, data)


def add_exercise_entry(
    username: str,
    exercise: str,
    weight_lb: float,
    reps: int,
    sets: int,
    date_str: str,
    note: str = "",
) -> None:
    data = load_user_data(username)
    data["exercise_log"].append(
        {
            "date": date_str,
            "exercise": exercise,
            "weight_lb": float(weight_lb),
            "reps": int(reps),
            "sets": int(sets),
            "note": note,
        }
    )
    save_user_data(username, data)


def delete_weight_entry(username: str, index: int) -> None:
    data = load_user_data(username)
    if 0 <= index < len(data["weight_log"]):
        data["weight_log"].pop(index)
        save_user_data(username, data)


def delete_exercise_entry(username: str, index: int) -> None:
    data = load_user_data(username)
    if 0 <= index < len(data["exercise_log"]):
        data["exercise_log"].pop(index)
        save_user_data(username, data)
