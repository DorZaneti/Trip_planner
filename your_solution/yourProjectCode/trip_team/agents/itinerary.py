"""Itinerary agent: activities for every day and every traveler, plus tradeoffs for unmet wishes."""
from __future__ import annotations

import json

from langchain_core.tools import tool

from .. import tools as T
from ..llm import AgentRun, run_agent
from ..plan import plan_from_parts
from ..schemas import ItineraryProposal, LogisticsProposal

OWNED = ("activity:", "grounding:", "timing:", "overlap:", "days:", "steps:", "dietary:", "budget:")


def make_tools(scn: dict, dest: str) -> list:
    @tool
    def list_activities(date: str) -> str:
        """Activities open on this date (YYYY-MM-DD) in the trip's destination, with that day's real
        opening hours, duration, price per person, category, steps, and which travelers cannot join and why."""
        return json.dumps(T.list_activities(scn, dest, date), ensure_ascii=False)

    @tool
    def check_activity_slot(activity_id: str, date: str, start: str, end: str, traveler_ids: list[str]) -> str:
        """Checks one activity at one time (HH:MM) for some travelers against the official rules.
        Returns ok and the list of problems."""
        return json.dumps(T.check_activity_slot(scn, activity_id, date, start, end, traveler_ids),
                          ensure_ascii=False)

    return [list_activities, check_activity_slot]


def _as_dict(lg):
    return lg.model_dump() if hasattr(lg, "model_dump") else dict(lg)


def context(scn: dict, logistics: LogisticsProposal | dict) -> dict:
    """Facts the itinerary depends on, all computed in code."""
    lg = _as_dict(logistics)
    dest = lg["destination"]
    tr = T.list_transport(scn, dest)
    free_from = {t["transport_id"]: t["free_from"] for t in tr["outbound"]}
    end_by = {t["transport_id"]: t["activities_must_end_by"] for t in tr["return"]}
    timing = {}
    for pick in lg["transport"]:
        for tid in pick["traveler_ids"]:
            slot = timing.setdefault(tid, {})
            if pick["transport_id"] in free_from:
                slot["first_day_free_from"] = free_from[pick["transport_id"]]
            if pick["transport_id"] in end_by:
                slot["last_day_activities_end_by"] = end_by[pick["transport_id"]]
    base = T.compute_costs(scn, plan_from_parts(scn, lg, None))
    remaining = {"group": scn["group_budget_ils"] - (base["total"] or 0)}
    for t in scn["travelers"]:
        if t["personal_budget_ils"] is not None:
            remaining[t["id"]] = t["personal_budget_ils"] - base["per_traveler"].get(t["id"], 0)
    hotels = {lo["hotel_id"]: {k: v for k, v in T.world().hotels[lo["hotel_id"]].items()
                               if k in ("name", "quiet", "notes")} for lo in lg["lodging"]}
    return {"destination": dest, "days": T.trip_days(scn), "timing_per_traveler": timing,
            "budget_left_for_activities": remaining, "hotels": hotels}


def build_message(scn: dict, logistics, instruction: str = "") -> str:
    travelers = [{k: t[k] for k in ("id", "name", "max_steps", "dietary", "personal_budget_ils", "wishes")}
                 for t in scn["travelers"]]
    parts = {"scenario_id": scn["scenario_id"], "travelers": travelers, **context(scn, logistics)}
    msg = "Task data:\n" + json.dumps(parts, ensure_ascii=False, indent=1)
    if instruction:
        msg += "\n\nInstruction from the travel agent:\n" + instruction
    return msg


def code_check(scn: dict, logistics, out: ItineraryProposal) -> list[str]:
    ev = T.evaluate_plan(scn, plan_from_parts(scn, _as_dict(logistics), out))
    return [p for p in ev["problems"] if p.startswith(OWNED)]


def run(scn: dict, logistics, instruction: str = "", tier: str = "fast",
        self_check: bool = False) -> AgentRun:
    dest = _as_dict(logistics)["destination"]
    return run_agent("itinerary", make_tools(scn, dest), ItineraryProposal,
                     build_message(scn, logistics, instruction), tier=tier,
                     check=None if not self_check else lambda out: code_check(scn, logistics, out))
