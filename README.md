# Fitness & Nutrition Planner

A multi-agent fitness and nutrition planning app built with Streamlit and the Anthropic SDK.

## Structure

```
.
├── app.py                  # Streamlit UI
├── orchestrator.py         # Wires agents together
├── agents/                 # One file per agent
│   ├── intake_agent.py     # Parses raw user info into a UserProfile
│   ├── fitness_agent.py    # Designs a weekly workout plan
│   ├── nutrition_agent.py  # Designs a macro-aligned nutrition plan
│   └── coach_agent.py      # Answers follow-up questions about the plan
├── models/                 # Pydantic schemas flowing between agents
│   ├── user_profile.py
│   ├── fitness_plan.py
│   ├── nutrition_plan.py
│   └── coach_response.py
├── requirements.txt
├── .env.example
└── .env                    # Not committed — holds your API key
```

## Setup

1. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Add your Anthropic API key to `.env`:

   ```
   ANTHROPIC_API_KEY=sk-ant-...
   ```

3. Run the app:

   ```bash
   streamlit run app.py
   ```

## How it works

1. **Intake agent** parses your free-form intake into a validated `UserProfile`.
2. **Fitness agent** builds a weekly workout plan tailored to your goal and equipment.
3. **Nutrition agent** receives the profile and fitness summary, computes macro targets, and designs a sample day of meals plus a shopping list.
4. **Coach agent** answers follow-up questions with full context of your profile and plans.

All agents share an `Anthropic` client created by the orchestrator and use adaptive thinking with structured JSON output parsed into the Pydantic models in `models/`.
