from datetime import date

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

import auth
import storage
from muscle_diagram import muscle_svg
from orchestrator import Orchestrator, PlanBundle
from snake_game import SNAKE_HTML

st.set_page_config(page_title="Fitness & Nutrition Planner", page_icon="🏋️", layout="wide")

STANDARD_GYM_EQUIPMENT = (
    "barbell, dumbbells (full rack), kettlebells, squat rack, power rack, "
    "flat/incline/decline bench, cable machine, lat pulldown, seated row, "
    "leg press, leg curl, leg extension, pec deck, smith machine, pullup bar, "
    "dip station, treadmill, elliptical, stationary bike, rowing machine, "
    "stair climber, medicine balls, resistance bands, plyo box"
)

CITIES_BY_STATE: dict[str, list[str]] = {
    "Alabama": ["Birmingham", "Huntsville", "Mobile", "Montgomery", "Tuscaloosa"],
    "Alaska": ["Anchorage", "Fairbanks", "Juneau"],
    "Arizona": ["Chandler", "Gilbert", "Glendale", "Mesa", "Phoenix", "Scottsdale", "Tempe", "Tucson"],
    "Arkansas": ["Fayetteville", "Fort Smith", "Jonesboro", "Little Rock", "Springdale"],
    "California": ["Anaheim", "Bakersfield", "Fresno", "Irvine", "Long Beach", "Los Angeles", "Oakland", "Riverside", "Sacramento", "San Diego", "San Francisco", "San Jose", "Santa Ana"],
    "Colorado": ["Aurora", "Boulder", "Colorado Springs", "Denver", "Fort Collins", "Lakewood"],
    "Connecticut": ["Bridgeport", "Hartford", "New Haven", "Stamford", "Waterbury"],
    "Delaware": ["Dover", "Newark", "Wilmington"],
    "Florida": ["Cape Coral", "Fort Lauderdale", "Hialeah", "Jacksonville", "Miami", "Orlando", "St. Petersburg", "Tallahassee", "Tampa"],
    "Georgia": ["Athens", "Atlanta", "Augusta", "Columbus", "Macon", "Savannah"],
    "Hawaii": ["Hilo", "Honolulu", "Kailua", "Pearl City"],
    "Idaho": ["Boise", "Idaho Falls", "Meridian", "Nampa", "Pocatello"],
    "Illinois": ["Aurora", "Chicago", "Joliet", "Naperville", "Peoria", "Rockford", "Springfield"],
    "Indiana": ["Bloomington", "Evansville", "Fort Wayne", "Indianapolis", "South Bend"],
    "Iowa": ["Cedar Rapids", "Davenport", "Des Moines", "Iowa City", "Sioux City"],
    "Kansas": ["Kansas City", "Lawrence", "Olathe", "Overland Park", "Topeka", "Wichita"],
    "Kentucky": ["Bowling Green", "Lexington", "Louisville", "Owensboro"],
    "Louisiana": ["Baton Rouge", "Lafayette", "Lake Charles", "New Orleans", "Shreveport"],
    "Maine": ["Auburn", "Bangor", "Lewiston", "Portland"],
    "Maryland": ["Annapolis", "Baltimore", "Frederick", "Gaithersburg", "Rockville"],
    "Massachusetts": ["Boston", "Cambridge", "Lowell", "Springfield", "Worcester"],
    "Michigan": ["Ann Arbor", "Detroit", "Flint", "Grand Rapids", "Lansing", "Sterling Heights", "Warren"],
    "Minnesota": ["Bloomington", "Duluth", "Minneapolis", "Rochester", "St. Paul"],
    "Mississippi": ["Biloxi", "Gulfport", "Hattiesburg", "Jackson", "Southaven"],
    "Missouri": ["Columbia", "Independence", "Kansas City", "Springfield", "St. Louis"],
    "Montana": ["Billings", "Bozeman", "Great Falls", "Helena", "Missoula"],
    "Nebraska": ["Bellevue", "Grand Island", "Lincoln", "Omaha"],
    "Nevada": ["Carson City", "Henderson", "Las Vegas", "North Las Vegas", "Reno", "Sparks"],
    "New Hampshire": ["Concord", "Manchester", "Nashua", "Portsmouth"],
    "New Jersey": ["Edison", "Elizabeth", "Jersey City", "Newark", "Paterson", "Trenton"],
    "New Mexico": ["Albuquerque", "Las Cruces", "Rio Rancho", "Santa Fe"],
    "New York": ["Albany", "Buffalo", "New York City", "Rochester", "Syracuse", "Yonkers"],
    "North Carolina": ["Asheville", "Cary", "Charlotte", "Durham", "Fayetteville", "Greensboro", "Raleigh", "Winston-Salem"],
    "North Dakota": ["Bismarck", "Fargo", "Grand Forks", "Minot"],
    "Ohio": ["Akron", "Cincinnati", "Cleveland", "Columbus", "Dayton", "Toledo"],
    "Oklahoma": ["Broken Arrow", "Edmond", "Lawton", "Norman", "Oklahoma City", "Tulsa"],
    "Oregon": ["Beaverton", "Eugene", "Gresham", "Hillsboro", "Portland", "Salem"],
    "Pennsylvania": ["Allentown", "Erie", "Philadelphia", "Pittsburgh", "Reading", "Scranton"],
    "Rhode Island": ["Cranston", "Pawtucket", "Providence", "Warwick"],
    "South Carolina": ["Charleston", "Columbia", "Greenville", "Mount Pleasant", "North Charleston"],
    "South Dakota": ["Aberdeen", "Rapid City", "Sioux Falls"],
    "Tennessee": ["Chattanooga", "Clarksville", "Knoxville", "Memphis", "Murfreesboro", "Nashville"],
    "Texas": ["Arlington", "Austin", "Corpus Christi", "Dallas", "El Paso", "Fort Worth", "Frisco", "Garland", "Houston", "Irving", "Laredo", "Lubbock", "McKinney", "Plano", "San Antonio"],
    "Utah": ["Provo", "Salt Lake City", "Sandy", "St. George", "West Valley City"],
    "Vermont": ["Burlington", "Montpelier", "Rutland", "South Burlington"],
    "Virginia": ["Alexandria", "Arlington", "Chesapeake", "Hampton", "Newport News", "Norfolk", "Richmond", "Virginia Beach"],
    "Washington": ["Bellevue", "Everett", "Kent", "Seattle", "Spokane", "Tacoma", "Vancouver"],
    "Washington D.C.": ["Washington"],
    "West Virginia": ["Charleston", "Huntington", "Morgantown", "Parkersburg", "Wheeling"],
    "Wisconsin": ["Green Bay", "Kenosha", "Madison", "Milwaukee", "Racine"],
    "Wyoming": ["Casper", "Cheyenne", "Gillette", "Laramie"],
}

US_STATES = list(CITIES_BY_STATE.keys())

OTHER_CITY = "Other (enter manually)"

CATEGORY_ICONS = {
    "Protein": "🥩",
    "Carbohydrates": "🌾",
    "Vegetables": "🥦",
    "Dairy & Eggs": "🥛",
    "Fats & Oils": "🥑",
    "Pantry & Seasonings": "🧂",
}


def get_orchestrator() -> Orchestrator:
    # Not cached — caching held stale references to the agent / model classes
    # across hot-reloads. The Anthropic client construction is cheap.
    return Orchestrator()


# ── Fitness ──────────────────────────────────────────────────────────────────

def render_fitness_plan(bundle: PlanBundle) -> None:
    plan = bundle.fitness_plan
    st.subheader("Fitness Plan")
    st.write(plan.summary)

    for workout in plan.weekly_schedule:
        with st.expander(
            f"**{workout.day}** — {workout.focus} · {workout.estimated_duration_minutes} min",
            expanded=False,
        ):
            st.markdown(f"**Warmup:** {workout.warmup}")
            st.markdown("---")

            for i, ex in enumerate(workout.exercises, 1):
                with st.expander(f"Exercise {i}: {ex.name}", expanded=False):
                    text_col, diagram_col = st.columns([3, 2])
                    targets = getattr(ex, "target_muscles", []) or []
                    with text_col:
                        st.markdown(f"**{ex.sets} sets × {ex.reps}** · Rest {ex.rest_seconds}s")
                        if targets:
                            pretty = ", ".join(
                                m.value.replace("_", " ").title() for m in targets
                            )
                            st.caption(f"Targets: {pretty}")
                        if ex.notes:
                            st.info(ex.notes)
                    with diagram_col:
                        if targets:
                            components.html(muscle_svg(targets), height=350)
                        else:
                            st.caption("Muscle diagram unavailable for this exercise. Click 'Start over' to regenerate the plan.")

            st.markdown("---")
            st.markdown(f"**Cooldown:** {workout.cooldown}")

    st.markdown("**Progression:** " + plan.progression_notes)
    st.markdown("**Safety:** " + plan.safety_notes)


# ── Nutrition ─────────────────────────────────────────────────────────────────

def render_nutrition_plan(bundle: PlanBundle) -> None:
    plan = bundle.nutrition_plan
    st.subheader("Nutrition Plan")
    st.write(plan.summary)

    t = plan.daily_targets
    cols = st.columns(4)
    cols[0].metric("Daily Calories", f"{t.calories:,}")
    cols[1].metric("Protein", f"{t.protein_g}g")
    cols[2].metric("Carbs", f"{t.carbs_g}g")
    cols[3].metric("Fat", f"{t.fat_g}g")

    st.markdown("#### 5-Day Sample Plan")
    day_tabs = st.tabs([d.label for d in plan.sample_days])
    for tab, day in zip(day_tabs, plan.sample_days):
        with tab:
            st.caption(f"Theme: {day.theme}")
            day_cals = sum(m.calories for m in day.meals)
            day_p = sum(m.protein_g for m in day.meals)
            day_c = sum(m.carbs_g for m in day.meals)
            day_f = sum(m.fat_g for m in day.meals)
            dcols = st.columns(4)
            dcols[0].metric("Calories", f"{day_cals:,}")
            dcols[1].metric("Protein", f"{day_p}g")
            dcols[2].metric("Carbs", f"{day_c}g")
            dcols[3].metric("Fat", f"{day_f}g")

            for meal in day.meals:
                with st.expander(f"**{meal.name}** — {meal.calories} kcal"):
                    st.markdown(
                        f"P: **{meal.protein_g}g** · C: **{meal.carbs_g}g** "
                        f"· F: **{meal.fat_g}g** · Prep: {meal.prep_minutes} min"
                    )
                    st.write(meal.description)

                    ing_col, recipe_col = st.columns(2)
                    with ing_col:
                        st.markdown("**Ingredients**")
                        for ing in meal.ingredients:
                            st.markdown(f"- {ing}")
                    with recipe_col:
                        st.markdown("**Recipe**")
                        recipe_steps = getattr(meal, "recipe_steps", []) or []
                        if recipe_steps:
                            for step_num, step in enumerate(recipe_steps, 1):
                                st.markdown(f"{step_num}. {step}")
                        else:
                            st.caption("Recipe not available — start over to regenerate.")

    st.markdown("**Hydration:** " + plan.hydration_notes)

    # ── Shopping list ──────────────────────────────────────────────────────
    st.markdown("#### Shopping List (covers all 5 days)")
    st.caption("Prices are regional estimates based on your location — not live data.")

    budget_cols = st.columns(3)
    budget_cols[0].metric("Estimated Total", f"${plan.estimated_total_cost_usd:,.2f}")
    if plan.weekly_budget_usd is not None:
        delta = plan.weekly_budget_usd - plan.estimated_total_cost_usd
        budget_cols[1].metric("Your Budget", f"${plan.weekly_budget_usd:,.2f}")
        budget_cols[2].metric(
            "Under / Over",
            f"${abs(delta):,.2f} {'under' if delta >= 0 else 'over'}",
            delta=round(delta, 2),
            delta_color="normal" if delta >= 0 else "inverse",
        )

    categories = getattr(plan, "shopping_categories", None)
    legacy_items = getattr(plan, "shopping_list", None)
    if categories:
        for cat in categories:
            if not cat.items:
                continue
            icon = CATEGORY_ICONS.get(cat.category, "🛒")
            with st.expander(
                f"{icon} **{cat.category}** — ${cat.subtotal_usd:,.2f}",
                expanded=True,
            ):
                rows = [
                    {
                        "Item": item.name,
                        "Quantity": item.quantity,
                        "Price (USD)": f"${item.estimated_price_usd:,.2f}",
                    }
                    for item in cat.items
                ]
                st.table(rows)
    elif legacy_items:
        st.warning("This plan uses an older shopping-list format. Click 'Start over' to regenerate with categorized groceries.")
        rows = [
            {
                "Item": item.name,
                "Quantity": item.quantity,
                "Price (USD)": f"${item.estimated_price_usd:,.2f}",
            }
            for item in legacy_items
        ]
        st.table(rows)

    if getattr(plan, "budget_notes", None):
        st.markdown(f"**Budget notes:** {plan.budget_notes}")


# ── Intake form ───────────────────────────────────────────────────────────────

def intake_form() -> tuple[str, float | None]:
    st.subheader("Tell us about yourself")

    # Location lives OUTSIDE the form so the city dropdown can react to the state.
    st.markdown("**Location** *(used for regional grocery pricing)*")
    loc_col1, loc_col2 = st.columns(2)
    state = loc_col1.selectbox(
        "State",
        US_STATES,
        index=US_STATES.index("Texas"),
        key="intake_state",
    )
    city_options = CITIES_BY_STATE.get(state, []) + [OTHER_CITY]
    city_choice = loc_col2.selectbox("City", city_options, key="intake_city")
    if city_choice == OTHER_CITY:
        city = st.text_input("Enter your city", key="intake_custom_city")
    else:
        city = city_choice

    with st.form("intake"):

        # Basic info
        st.markdown("**Basic Info**")
        col_name, col_age, col_sex = st.columns(3)
        name = col_name.text_input("Name", value="Alex")
        age = col_age.number_input("Age", min_value=13, max_value=100, value=30)
        sex = col_sex.selectbox("Sex", ["male", "female", "other"])

        # Height & weight (US standard dropdowns)
        st.markdown("**Height & Weight**")
        col_ft, col_in, col_wt = st.columns(3)
        height_ft = col_ft.selectbox("Feet", list(range(4, 8)), index=1)
        height_in = col_in.selectbox("Inches", list(range(0, 12)), index=10)
        weight_lb = col_wt.number_input("Weight (lbs)", min_value=80, max_value=400, value=175, step=1)

        # Training
        st.markdown("**Training**")
        activity = st.selectbox(
            "Activity level",
            ["sedentary", "light", "moderate", "active", "very_active"],
            format_func=lambda x: {
                "sedentary": "Sedentary (desk job, little exercise)",
                "light": "Light (1–2 days/week)",
                "moderate": "Moderate (3–4 days/week)",
                "active": "Active (5–6 days/week)",
                "very_active": "Very Active (athlete / physical job)",
            }[x],
            index=2,
        )
        goal = st.selectbox(
            "Primary goal",
            ["lose_weight", "maintain", "gain_muscle", "improve_endurance", "general_health"],
            format_func=lambda x: {
                "lose_weight": "Lose Weight",
                "maintain": "Maintain Weight",
                "gain_muscle": "Gain Muscle",
                "improve_endurance": "Improve Endurance",
                "general_health": "General Health",
            }[x],
            index=2,
        )
        col_days, col_dur = st.columns(2)
        days = col_days.slider("Training days per week", 1, 7, 4)
        duration = col_dur.slider("Minutes per workout", 15, 180, 60, step=15)

        standard_gym = st.checkbox(
            "I have access to a standard gym (full equipment)",
            value=False,
        )
        equipment = st.text_input(
            "Available equipment (comma-separated)",
            value="dumbbells, pullup bar, bench",
            disabled=standard_gym,
        )

        # Nutrition
        st.markdown("**Nutrition**")
        restrictions = st.text_input("Dietary restrictions (comma-separated)", value="")
        use_budget = st.checkbox("Set a weekly grocery budget", value=True)
        budget = st.number_input(
            "Weekly grocery budget (USD)",
            min_value=0.0,
            max_value=1000.0,
            value=100.0,
            step=5.0,
            disabled=not use_budget,
        )

        notes = st.text_area("Anything else we should know?", value="")
        submitted = st.form_submit_button("Build my plan", use_container_width=True)

    if not submitted:
        return "", None

    if not city or not city.strip():
        st.error("Please choose a city or enter one manually.")
        return "", None

    equipment_value = STANDARD_GYM_EQUIPMENT if standard_gym else equipment
    weekly_budget = float(budget) if use_budget else None
    height_str = f"{height_ft}ft {height_in}in"
    weight_str = f"{weight_lb} lb"

    raw = (
        f"Name: {name}\nAge: {age}\nSex: {sex}\n"
        f"Height: {height_str}\nWeight: {weight_str}\n"
        f"City: {city}\nState: {state}\n"
        f"Activity level: {activity}\nGoal: {goal}\n"
        f"Training days per week: {days}\n"
        f"Preferred workout duration: {duration} minutes\n"
        f"Available equipment: {equipment_value}\n"
        f"Dietary restrictions: {restrictions}\n"
        f"Notes: {notes}"
    )
    return raw, weekly_budget


# ── Login / Register ──────────────────────────────────────────────────────────

def login_screen() -> None:
    st.title("🏋️ Fitness & Nutrition Planner")
    st.caption("Sign in to save your plan and track your progress.")

    tab_login, tab_register = st.tabs(["Log in", "Create account"])

    with tab_login:
        with st.form("login_form"):
            u = st.text_input("Username", key="login_user")
            p = st.text_input("Password", type="password", key="login_pass")
            ok = st.form_submit_button("Log in", use_container_width=True, type="primary")
        if ok:
            success, err = auth.login(u, p)
            if success:
                st.session_state.username = auth.normalize_username(u)
                st.rerun()
            else:
                st.error(err)

    with tab_register:
        with st.form("register_form"):
            u = st.text_input("Choose a username", key="reg_user")
            p1 = st.text_input("Password (≥ 6 characters)", type="password", key="reg_pass1")
            p2 = st.text_input("Confirm password", type="password", key="reg_pass2")
            ok = st.form_submit_button("Create account", use_container_width=True, type="primary")
        if ok:
            if p1 != p2:
                st.error("Passwords don't match.")
            else:
                success, err = auth.register(u, p1)
                if success:
                    st.session_state.username = auth.normalize_username(u)
                    st.success("Account created — logging you in...")
                    st.rerun()
                else:
                    st.error(err)


# ── Progress tab ──────────────────────────────────────────────────────────────

def render_progress(bundle: PlanBundle, username: str) -> None:
    st.subheader("Progress Tracking")
    st.caption("Log your body weight and lifts. Everything saves to your account.")

    # Pull exercise names from the user's plan so the dropdown is personalized.
    plan_exercises = sorted({
        ex.name for w in bundle.fitness_plan.weekly_schedule for ex in w.exercises
    })

    user_data = storage.load_user_data(username)
    weight_log = user_data.get("weight_log", [])
    exercise_log = user_data.get("exercise_log", [])

    log_tab, history_tab = st.tabs(["Log Today", "History"])

    with log_tab:
        # ── Body weight ────────────────────────────────────────────────────
        st.markdown("#### Body Weight")
        with st.form("weight_form", clear_on_submit=True):
            wcol1, wcol2 = st.columns([2, 1])
            current = weight_log[-1]["weight_lb"] if weight_log else round(
                bundle.profile.weight_kg * 2.20462, 1
            )
            new_weight = wcol1.number_input(
                "Weight (lbs)",
                min_value=50.0,
                max_value=500.0,
                value=float(current),
                step=0.1,
            )
            w_date = wcol2.date_input("Date", value=date.today(), key="w_date")
            w_note = st.text_input("Note (optional)", key="w_note")
            saved = st.form_submit_button("Save weight", use_container_width=True)
        if saved:
            storage.add_weight_entry(username, new_weight, w_date.isoformat(), w_note)
            st.success(f"Saved {new_weight} lbs for {w_date.isoformat()}.")
            st.rerun()

        st.divider()

        # ── Exercise log ──────────────────────────────────────────────────
        st.markdown("#### Exercise — Weight Lifted")
        with st.form("exercise_form", clear_on_submit=True):
            options = plan_exercises + ["Other (type below)"]
            choice = st.selectbox("Exercise", options, key="ex_choice")
            custom = ""
            if choice == "Other (type below)":
                custom = st.text_input("Exercise name")
            ecols = st.columns(3)
            ex_weight = ecols[0].number_input("Weight (lbs)", min_value=0.0, value=135.0, step=2.5)
            ex_reps = ecols[1].number_input("Reps", min_value=1, max_value=100, value=8)
            ex_sets = ecols[2].number_input("Sets", min_value=1, max_value=20, value=3)
            ex_date = st.date_input("Date", value=date.today(), key="ex_date")
            ex_note = st.text_input("Note (optional)", key="ex_note")
            saved = st.form_submit_button("Save lift", use_container_width=True)
        if saved:
            ex_name = custom.strip() if choice == "Other (type below)" else choice
            if not ex_name:
                st.error("Please pick or enter an exercise.")
            else:
                storage.add_exercise_entry(
                    username, ex_name, ex_weight, ex_reps, ex_sets, ex_date.isoformat(), ex_note
                )
                st.success(f"Saved {ex_name}: {ex_weight} lbs × {ex_reps} × {ex_sets}.")
                st.rerun()

    with history_tab:
        # ── Body weight history (daily) ───────────────────────────────────
        st.markdown("#### Body Weight Trend — Daily")
        if weight_log:
            wdf = pd.DataFrame(weight_log)
            wdf["date"] = pd.to_datetime(wdf["date"])
            wdf = wdf.sort_values("date")

            # Average per day in case of multiple entries on the same date
            daily_weight = wdf.groupby(wdf["date"].dt.date)["weight_lb"].mean()
            st.line_chart(daily_weight, height=240)

            display = wdf[["date", "weight_lb", "note"]].copy()
            display["date"] = display["date"].dt.strftime("%Y-%m-%d")
            display.columns = ["Date", "Weight (lbs)", "Note"]
            st.dataframe(display, use_container_width=True, hide_index=True)
        else:
            st.caption("No weight entries yet. Log your first one in the **Log Today** tab.")

        st.divider()

        # ── Exercise history (daily) ──────────────────────────────────────
        st.markdown("#### Exercise Progress — Daily")
        if exercise_log:
            edf = pd.DataFrame(exercise_log)
            edf["date"] = pd.to_datetime(edf["date"])

            unique_exs = sorted(edf["exercise"].unique())
            choice = st.selectbox(
                "Filter by exercise",
                ["All"] + unique_exs,
                key="hist_filter",
            )
            view = edf if choice == "All" else edf[edf["exercise"] == choice]
            view = view.sort_values("date")

            if choice != "All" and not view.empty:
                # Heaviest set per day — shows your best lift each day
                daily_max = view.groupby(view["date"].dt.date)["weight_lb"].max()
                st.line_chart(daily_max, height=240)
                st.caption("Each point is the heaviest lift you logged that day.")

            display = view[["date", "exercise", "weight_lb", "reps", "sets", "note"]].copy()
            display["date"] = display["date"].dt.strftime("%Y-%m-%d")
            display.columns = ["Date", "Exercise", "Weight (lbs)", "Reps", "Sets", "Note"]
            st.dataframe(display, use_container_width=True, hide_index=True)
        else:
            st.caption("No exercise entries yet. Log your first lift in the **Log Today** tab.")


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    # Initialize session state
    if "username" not in st.session_state:
        st.session_state.username = None
    if "bundle" not in st.session_state:
        st.session_state.bundle = None
    if "chat" not in st.session_state:
        st.session_state.chat = []

    # Gate everything behind login
    if st.session_state.username is None:
        login_screen()
        return

    username = st.session_state.username

    st.title("🏋️ Fitness & Nutrition Planner")
    st.caption(f"Logged in as **{username}**")

    try:
        orch = get_orchestrator()
    except RuntimeError as e:
        st.error(str(e))
        st.stop()

    # Load saved plan for returning users
    if st.session_state.bundle is None:
        saved = storage.load_plan(username)
        if saved is not None:
            st.session_state.bundle = saved

    if st.session_state.bundle is None:
        raw, weekly_budget = intake_form()
        if raw:
            # Render the Snake game first so the iframe (and its JS) stays
            # interactive while the Python API calls block below.
            game_box = st.container()
            with game_box:
                st.markdown("### 🐍 Play Snake while we cook your plan")
                components.html(SNAKE_HTML, height=500, scrolling=False)

            with st.spinner("Building your profile..."):
                profile = orch.build_profile(raw)
            with st.spinner("Designing your fitness and nutrition plans..."):
                bundle = orch.generate_plans(profile, weekly_budget)
                storage.save_plan(username, bundle.profile, bundle.fitness_plan, bundle.nutrition_plan)
                st.session_state.bundle = bundle
            st.rerun()
        return

    bundle: PlanBundle = st.session_state.bundle

    # Auto-detect bundles created with an older schema and force a regenerate
    # rather than silently render fallback warnings.
    is_stale = (
        not hasattr(bundle.nutrition_plan, "shopping_categories")
        or not hasattr(bundle.profile, "city")
        or any(
            not hasattr(meal, "recipe_steps")
            for day in bundle.nutrition_plan.sample_days
            for meal in day.meals
        )
    )
    if is_stale:
        st.warning(
            "Your saved plan is from an older version. Click below to regenerate "
            "with the latest features (recipes, categorized groceries, and location-based pricing)."
        )
        if st.button("Regenerate now", type="primary"):
            st.session_state.bundle = None
            st.session_state.chat = []
            st.cache_resource.clear()
            st.cache_data.clear()
            st.rerun()
        st.stop()

    with st.sidebar:
        st.subheader("Your Profile")
        profile = bundle.profile
        total_inches = profile.height_cm / 2.54
        feet = int(total_inches // 12)
        inches = int(round(total_inches - feet * 12))
        weight_lb = round(profile.weight_kg * 2.20462, 1)
        goal_pretty = profile.goal.value.replace("_", " ").title()

        loc_city = getattr(profile, "city", "")
        loc_state = getattr(profile, "state", "")
        duration = getattr(profile, "workout_duration_minutes", None)

        with st.expander(profile.name, expanded=False):
            st.markdown(f"**Age:** {profile.age}")
            st.markdown(f"**Height:** {feet}ft {inches}in")
            st.markdown(f"**Weight:** {weight_lb} lbs")
            st.markdown(f"**Goal:** {goal_pretty}")
            if loc_city and loc_state:
                st.markdown(f"**Location:** {loc_city}, {loc_state}")
            if duration:
                st.markdown(f"**Workout duration:** {duration} min")

        st.divider()
        if st.button("Start new plan", use_container_width=True, help="Clears your current plan and intake — your progress logs are kept."):
            storage.clear_plan(username)
            st.session_state.bundle = None
            st.session_state.chat = []
            st.cache_resource.clear()
            st.cache_data.clear()
            st.rerun()
        if st.button("Log out", use_container_width=True):
            st.session_state.username = None
            st.session_state.bundle = None
            st.session_state.chat = []
            st.cache_resource.clear()
            st.cache_data.clear()
            st.rerun()

    tab_fitness, tab_nutrition, tab_progress, tab_coach = st.tabs(
        ["Fitness", "Nutrition", "Progress", "Coach Chat"]
    )

    with tab_fitness:
        render_fitness_plan(bundle)
    with tab_nutrition:
        render_nutrition_plan(bundle)
    with tab_progress:
        render_progress(bundle, username)
    with tab_coach:
        st.subheader("Ask your coach")
        for msg in st.session_state.chat:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg.get("follow_ups"):
                    st.caption("Try asking: " + " · ".join(msg["follow_ups"]))

        question = st.chat_input("Ask about your plan...")
        if question:
            st.session_state.chat.append({"role": "user", "content": question})
            with st.spinner("Thinking..."):
                reply = orch.ask_coach(bundle, question)
            st.session_state.chat.append(
                {
                    "role": "assistant",
                    "content": reply.answer,
                    "follow_ups": reply.follow_up_suggestions,
                }
            )
            st.rerun()


if __name__ == "__main__":
    main()
