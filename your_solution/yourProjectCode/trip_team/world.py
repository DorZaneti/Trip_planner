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


def all_scenario_ids() -> list[str]:
    return sorted(p.stem for p in SCENARIO_DIR.glob("s*.json"))
