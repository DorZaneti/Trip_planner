"""The two checkers: budget and compliance.

Split of work: the code finds every hard violation (with the official validator) and decides the
verdict. The model reads those facts, writes the suggestions for a fix and the notes for Noa.
A checker model can never approve a plan the code found a violation in, or veto a legal one.
"""
from __future__ import annotations

import json

from langchain_core.tools import tool

from .. import tools as T
from ..llm import AgentRun, run_agent
from ..schemas import Review

NEAR_CAP = 0.90      # personal cost at or above 90% of the cap -> heads-up
UNDERUSED = 0.25     # more than 25% of the group budget left -> heads-up (upgrade possible)
LOGISTICS_PREFIX = ("transport:", "lodging:", "passport:", "destination:", "documents:",
                    "abroad_only:", "everyone_travels:", "traveler:")


def _readonly_tools(scn: dict, dest: str) -> list:
    @tool
    def list_transport() -> str:
        """All transport options for the trip dates in this destination, cheapest first."""
        return json.dumps(T.list_transport(scn, dest), ensure_ascii=False)

    @tool
    def list_hotels() -> str:
        """All hotels in this destination with the cost of every room layout and who is blocked by steps."""
        return json.dumps(T.list_hotels(scn, dest), ensure_ascii=False)

    @tool
    def list_activities(date: str) -> str:
        """Activities open on a date (YYYY-MM-DD), with price and who cannot join."""
        return json.dumps(T.list_activities(scn, dest, date), ensure_ascii=False)

    return [list_transport, list_hotels, list_activities]


def _owner(problems: list[str], logistics_only_cost_over: bool = False) -> str | None:
    if not problems:
        return None
    if logistics_only_cost_over or any(p.startswith(LOGISTICS_PREFIX) for p in problems):
        return "logistics"
    return "itinerary"


# ---------------- budget ----------------

def budget_facts(scn: dict, plan: dict) -> dict:
    c = T.compute_costs(scn, plan)
    heads_up = []
    for t in scn["travelers"]:
        cap = t["personal_budget_ils"]
        cost = (c["per_traveler"] or {}).get(t["id"])
        if cap and cost is not None and NEAR_CAP * cap <= cost <= cap:
            heads_up.append(f"{t['id']} at {cost} of cap {cap} ({round(100 * cost / cap)}%)")
    if c["total"] is not None and c["total"] < (1 - UNDERUSED) * scn["group_budget_ils"]:
        heads_up.append(f"group uses {c['total']} of {scn['group_budget_ils']}: "
                        f"{scn['group_budget_ils'] - c['total']} left")
    no_acts = {**plan, "days": []}
    base = T.compute_costs(scn, no_acts)
    base_over = not base["group_ok"] or bool(base["personal_over_cap"])
    return {**c, "heads_up": heads_up, "cost_without_activities": base["total"],
            "over_even_without_activities": base_over}


def run_budget(scn: dict, plan: dict, tier: str = "fast") -> AgentRun:
    facts = budget_facts(scn, plan)
    msg = ("התוכנית:\n" + json.dumps(plan, ensure_ascii=False) +
           "\n\nהעובדות שהקוד חישב (מקור האמת):\n" + json.dumps(facts, ensure_ascii=False, indent=1))
    run = run_agent("budget", _readonly_tools(scn, plan["destination"]), Review, msg, tier=tier)
    hard = facts["budget_problems"]
    out = run.output
    run.model_agreed = out.verdict == ("veto" if hard else "approve")
    out.verdict = "veto" if hard else "approve"
    out.problems = hard
    out.fix_owner = _owner(hard, facts["over_even_without_activities"]) if hard else None
    return run


# ---------------- compliance ----------------

def compliance_facts(scn: dict, plan: dict) -> dict:
    ev = T.evaluate_plan(scn, plan)
    hard = [p for p in ev["problems"] if not p.startswith("budget:")]
    heads_up = list(ev["wishes"])
    if len({lo["hotel_id"] for lo in plan.get("lodging", [])}) > 1:
        heads_up.append("group split across more than one hotel")
    if len({(t["transport_id"]) for t in plan.get("transport", [])}) > 2:
        heads_up.append("travelers do not all travel together")
    days = T.trip_days(scn)
    ids = plan.get("traveler_ids") or [t["id"] for t in scn["travelers"]]
    by_date = {d["date"]: d.get("items", []) for d in plan.get("days", [])}
    for d in days:
        if d["role"] != "full":
            continue
        busy = {i for it in by_date.get(d["date"], []) for i in it["traveler_ids"]}
        idle = [i for i in ids if i not in busy]
        if idle:
            heads_up.append(f"{d['date']} ({d['dow']}): no activity for {', '.join(idle)}")
    return {"hard_problems": hard, "heads_up": heads_up,
            "passports": T.check_passports(scn, plan["destination"])["blocked"],
            "documents_required": T.required_documents(plan["destination"], ids)["documents"]}


def run_compliance(scn: dict, plan: dict, tier: str = "fast") -> AgentRun:
    facts = compliance_facts(scn, plan)
    msg = ("התוכנית:\n" + json.dumps(plan, ensure_ascii=False) +
           "\n\nהעובדות שהקוד בדק (מקור האמת):\n" + json.dumps(facts, ensure_ascii=False, indent=1))
    run = run_agent("compliance", _readonly_tools(scn, plan["destination"]), Review, msg, tier=tier)
    hard = facts["hard_problems"]
    out = run.output
    run.model_agreed = out.verdict == ("veto" if hard else "approve")
    out.verdict = "veto" if hard else "approve"
    out.problems = hard
    out.fix_owner = _owner(hard)
    return run
