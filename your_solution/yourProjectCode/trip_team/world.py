"""Loads the travel world and the official validator.

The official validator (instructions_and_data/selfValidationTool/validate.py) is the
single source of truth for hard constraints. We import it instead of re-implementing
its rules, so our agents are checked by exactly the code that grades the submission.
"""
from __future__ import annotations

import importlib.util
import json
from functools import lru_cache
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "instructions_and_data" / "data"
SCENARIO_DIR = REPO_ROOT / "instructions_and_data" / "scenarios"
VALIDATOR_PATH = REPO_ROOT / "instructions_and_data" / "selfValidationTool" / "validate.py"
OUTPUT_DIR = REPO_ROOT / "your_solution" / "outputs"


@lru_cache(maxsize=1)
def validator():
    """The official validate.py, imported as a module."""
    spec = importlib.util.spec_from_file_location("official_validate", VALIDATOR_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@lru_cache(maxsize=1)
def world():
    """World object from the validator: rules, transport, hotels, acts (dicts by id)."""
    return validator().World(str(DATA_DIR))


def load_scenario(scenario_id: str) -> dict:
    path = SCENARIO_DIR / f"{scenario_id}.json"
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def scenario_from_test_input(part: dict) -> dict:
    """Stage 3: a test_input.json holds only the scenario fields that one agent needs.
    Fields it leaves out are filled with values that limit nothing, so the agent cannot
    depend on them: no budget limit, no personal cap, no step limit, no wishes."""
    scn = {"title": "", "story": "", "currency": "ILS", "today": part["trip"]["start_date"],
           "group_budget_ils": 10 ** 9, "abroad_only": False,
           "destinations_allowed": sorted({h["city"] for h in world().hotels.values()}), **part}
    defaults = {"passport_expires": "9999-12-31", "max_steps": None, "dietary": None,
                "personal_budget_ils": None, "wishes": [], "notes": ""}
    scn["travelers"] = [{**defaults, **t} for t in part["travelers"]]
    return scn


def all_scenario_ids() -> list[str]:
    return sorted(p.stem for p in SCENARIO_DIR.glob("s*.json"))
