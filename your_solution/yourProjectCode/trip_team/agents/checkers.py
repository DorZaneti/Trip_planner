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
    caps = {t["id"]: t["personal_budget_ils"] for t in scn["travelers"]}
    return {**c, "personal_caps": {k: v for k, v in caps.items() if v is not None},
            "travelers_without_cap": [k for k, v in caps.items() if v is None], "heads_up": heads_up, "cost_without_activities": base["total"],
            "over_even_without_activities": base_over}


def room_swap_fixes(scn: dict, plan: dict) -> list[dict]:
    """Fixes that give nothing up: a traveler over a personal cap who sleeps in a single room swaps
    with someone in a double room of the same hotel. Checked in code against the real cost rules."""
    names = {t["id"]: t["name"] for t in scn["travelers"]}
    over = T.compute_costs(scn, plan)["personal_over_cap"]
    fixes = []
    for o in over:
        tid = o["traveler_id"]
        for li, lo in enumerate(plan.get("lodging", [])):
            singles = [ri for ri, r in enumerate(lo["rooms"]) if r["room_type"] == "single" and r["traveler_ids"] == [tid]]
            for ri in singles:
                for rj, r2 in enumerate(lo["rooms"]):
                    if r2["room_type"] != "double":
                        continue
                    for uid in r2["traveler_ids"]:
                        alt = json.loads(json.dumps(plan))
                        alt["lodging"][li]["rooms"][ri]["traveler_ids"] = [uid]
                        alt["lodging"][li]["rooms"][rj]["traveler_ids"] = [tid if x == uid else x for x in r2["traveler_ids"]]
                        c = T.compute_costs(scn, alt)
                        if c["group_ok"] and not c["personal_over_cap"]:
                            pt = c["per_traveler"]
                            fixes.append({"traveler_id": tid, "swap_with": uid, "new_cost": pt[tid],
                                          "cap": o["cap"], "other_new_cost": pt[uid],
                                          "text": f"שיבוץ חדרים בלי ויתור: להחליף בין {names[tid]} ל{names[uid]}, כך ש{names[tid]} "
                                                  f"בחדר הזוגי ו{names[uid]} בחדר היחיד באותו מלון. העלות של {names[tid]}: "
                                                  f"{pt[tid]:,.0f} ₪ (תקרה {o['cap']:,} ₪). העלות של {names[uid]}: {pt[uid]:,.0f} ₪."})
    fixes.sort(key=lambda f: f["other_new_cost"])
    return fixes[:1]


def _about_room_swap(text: str) -> bool:
    """A model line about reassigning rooms, when code already wrote the checked room swap:
    it would repeat the swap or contradict it."""
    return any(w in text for w in ("שיבוץ", "לשבץ", "להחליף בין", "החלפת חדרים", "החלפת החדרים"))


def run_budget(scn: dict, plan: dict, tier: str = "fast") -> AgentRun:
    facts = budget_facts(scn, plan)
    fixes = room_swap_fixes(scn, plan) if facts["budget_problems"] else []
    if fixes:
        facts["room_swap_fix"] = fixes[0]["text"]
    msg = ("The plan:\n" + json.dumps(plan, ensure_ascii=False) +
           "\n\nFacts computed in code (source of truth):\n" + json.dumps(facts, ensure_ascii=False, indent=1))
    run = run_agent("budget", _readonly_tools(scn, plan["destination"]), Review, msg, tier=tier)
    hard = facts["budget_problems"]
    out = run.output
    run.model_agreed = out.verdict == ("veto" if hard else "approve")
    out.verdict = "veto" if hard else "approve"
    out.problems = hard
    out.fix_owner = _owner(hard, facts["over_even_without_activities"]) if hard else None
    if hard:
        # the order of suggestions is decided in code: a fix that gives nothing up always comes first
        if fixes:
            out.notes = [n for n in out.notes if not _about_room_swap(n.issue + " " + n.decision + " " + n.reason)]
            out.suggestions = [f["text"] for f in fixes] + [s for s in out.suggestions if not _about_room_swap(s)]
            out.fix_owner = "logistics"   # rooms belong to logistics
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
    msg = ("The plan:\n" + json.dumps(plan, ensure_ascii=False) +
           "\n\nFacts checked in code (source of truth):\n" + json.dumps(facts, ensure_ascii=False, indent=1))
    run = run_agent("compliance", _readonly_tools(scn, plan["destination"]), Review, msg, tier=tier)
    hard = facts["hard_problems"]
    out = run.output
    run.model_agreed = out.verdict == ("veto" if hard else "approve")
    out.verdict = "veto" if hard else "approve"
    out.problems = hard
    out.fix_owner = _owner(hard)
    return run
