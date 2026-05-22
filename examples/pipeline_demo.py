"""Example: planner -> researcher -> coder -> reviewer -> summarizer.

Run:
    python -m examples.pipeline_demo
"""
import json
from pathlib import Path

from mimo_orbit import Pipeline
from mimo_orbit.pipeline import Step
from mimo_orbit.agents import AgentRole


def main() -> None:
    plan_path = Path(__file__).parent / "plan.default.json"
    plan = json.loads(plan_path.read_text())
    steps = [Step(role=AgentRole(s["role"]), instruction=s["instruction"]) for s in plan]

    goal = (
        "Build a small Python module `slugify.py` that converts arbitrary "
        "user input into URL-safe slugs (ASCII, max 60 chars, no trailing "
        "hyphens, dedup repeated dashes). Include pytest tests."
    )

    result = Pipeline().run(goal, steps)
    print(result.to_json())


if __name__ == "__main__":
    main()
