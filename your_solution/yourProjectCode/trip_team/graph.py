"""Stage 4: the Travel Agent orchestrator as a LangGraph StateGraph.

    dispatch -> logistics -> itinerary -> (budget || compliance) -> decide
                    ^            ^                                   |
                    +------------+------- revise (round <= 3) -------+
                                                                     +--> done / stuck

Workers never talk to each other: every hand-off goes through the Travel Agent's state, and
every message is written to the trace. Which way the graph goes is decided by code, not by a model.
"""
from __future__ import annotations

import copy
import json
import operator
from typing import Annotated, Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from . import tools as T
from .agents import budget, compliance, itinerary, logistics
from .plan import plan_from_parts

MAX_ROUNDS = 3


def _merge(a: dict, b: dict) -> dict:
    return {**(a or {}), **(b or {})}


class TripState(TypedDict, total=False):
    scn: dict                      # the scenario the team plans for (maybe relaxed, for an alternative)
    label: str                     # "" for the main plan, else the alternative's name for the trace
    traveler_ids: Optional[list]   # set only when not everyone travels
    screening: dict
    round: int
    logistics: dict
    itinerary: dict
    reviews: Annotated[dict, _merge]
    veto_counts: dict
    owner: str                     # who must revise next
    instruction: dict              # agent -> instruction text from the Travel Agent
    status: str                    # "approved" | "stuck"
    trace: Annotated[list, operator.add]


def _ev(state, agent, action, summary, **extra) -> dict:
    label = state.get("label")
    return {"agent": agent, "action": action, "round": state["round"],
            "summary": (f"[{label}] " if label else "") + summary, **extra}


def _tier(state, agent) -> str:
    # same worker vetoed twice -> its next attempt runs on the strong model
    return "strong" if state.get("veto_counts", {}).get(agent, 0) >= 2 else "fast"


# ---------------- nodes ----------------

def dispatch(state: TripState) -> dict:
    scn = state["scn"]
    possible = [d["destination"] for d in state["screening"]["destinations"] if d["possible"]]
    msg = (f"סבב 1. יעדים אפשריים לפי הסינון: {', '.join(possible)}. בחר יעד, הלוך וחזור לכל מטייל, מלון וחדרים. "
           f"תקציב קבוצתי {scn['group_budget_ils']} ₪.")
    caps = [f"{t['name']} {t['personal_budget_ils']} ₪" for t in scn["travelers"] if t["personal_budget_ils"]]
    if caps:
        msg += " תקרות אישיות: " + ", ".join(caps) + "."
    return {"round": 1, "veto_counts": {}, "instruction": {"logistics": msg},
            "trace": [_ev({**state, "round": 1}, "travel_agent", "propose",
                          f"פותח משימה. יעדים אפשריים: {', '.join(possible)}. שולח ללוגיסטיקה", to="logistics",
                          model="code")]}


def _logistics_summary(out: dict) -> str:
    """Built in code from the proposal itself, so the trace never says one destination and plans another."""
    w = T.world()
    names = {"ETH": "אילת", "ATH": "אתונה", "LON": "לונדון"}
    tickets = sorted({t["transport_id"] for t in out["transport"]})
    hotels = ", ".join(w.hotels[lo["hotel_id"]]["name"] for lo in out["lodging"] if lo["hotel_id"] in w.hotels)
    rooms = sum(len(lo["rooms"]) for lo in out["lodging"])
    return f"{names.get(out['destination'], out['destination'])}: {', '.join(tickets)}, {hotels}, {rooms} חדרים"


def logistics_node(state: TripState) -> dict:
    first = state["round"] == 1
    run = logistics.run(state["scn"], state["screening"], state["instruction"].get("logistics", ""),
                        tier=_tier(state, "logistics"))
    out = run.output.model_dump()
    action = "propose" if first else "revise"
    return {"logistics": out,
            "instruction": {**state["instruction"],
                            "itinerary": state["instruction"].get("itinerary") or
                            f"סבב {state['round']}. היעד, התחבורה והמלון נקבעו. בנה מסלול לכל יום ולכל מטייל."},
            "trace": [_ev(state, "logistics", action, _logistics_summary(out), model=run.tier,
                          escalated=run.escalated)]}


def itinerary_node(state: TripState) -> dict:
    run = itinerary.run(state["scn"], state["logistics"], state["instruction"].get("itinerary", ""),
                        tier=_tier(state, "itinerary"))
    out = run.output.model_dump()
    action = "propose" if state["round"] == 1 else "revise"
    return {"itinerary": out,
            "trace": [_ev(state, "itinerary", action, out["summary"], model=run.tier, escalated=run.escalated)]}


def _plan(state) -> dict:
    return plan_from_parts(state["scn"], state["logistics"], state["itinerary"], state.get("traveler_ids"))


def _review_node(name, mod):
    def node(state: TripState) -> dict:
        run = mod.run(state["scn"], _plan(state))
        out = run.output
        summary = out.summary if (getattr(run, "model_agreed", True) and out.summary) else (
            ("פוסל: " + out.problems[0]) if out.problems else "כל האילוצים מתקיימים, מאשר")
        return {"reviews": {name: out.model_dump()},
                "trace": [_ev(state, name, out.verdict, summary, model=run.tier, fix_owner=out.fix_owner,
                              problems=out.problems)]}
    node.__name__ = f"{name}_node"
    return node


def decide(state: TripState) -> dict:
    reviews = state["reviews"]
    vetoes = {k: r for k, r in reviews.items() if r["verdict"] == "veto"}
    if not vetoes:
        return {"status": "approved", "owner": "",
                "trace": [_ev(state, "travel_agent", "approve", "התקציב והכללים אישרו. התוכנית מוכנה", model="code")]}
    owner = "logistics" if any(r["fix_owner"] == "logistics" for r in vetoes.values()) else "itinerary"
    counts = dict(state.get("veto_counts", {}))
    counts[owner] = counts.get(owner, 0) + 1
    if state["round"] >= MAX_ROUNDS:
        return {"status": "stuck", "veto_counts": counts,
                "trace": [_ev(state, "travel_agent", "escalate",
                              f"אחרי {MAX_ROUNDS} סבבים עדיין יש פסילה ({', '.join(vetoes)}). עוצר ופונה לנועה", model="code")]}
    nxt = state["round"] + 1
    problems = [p for r in vetoes.values() for p in r["problems"]]
    suggestions = [s for r in vetoes.values() for s in r["suggestions"]]
    text = (f"סבב {nxt}. ההצעה הקודמת נפסלה על ידי {', '.join(vetoes)}.\nהפרות:\n- " + "\n- ".join(problems) +
            ("\nהצעות תיקון מהבודקים:\n- " + "\n- ".join(suggestions) if suggestions else "") +
            "\nתקן בדיוק את מה שנפסל ושמור על כל השאר.")
    prev = {"logistics": {k: state["logistics"][k] for k in ("destination", "transport", "lodging")},
            "itinerary": {"days": state["itinerary"]["days"]}}
    instr = {"logistics": text + "\nההצעה הקודמת שלך:\n" + json.dumps(prev["logistics"], ensure_ascii=False),
             "itinerary": text + "\nהמסלול הקודם שלך:\n" + json.dumps(prev["itinerary"], ensure_ascii=False)}
    if owner == "logistics":   # a new hotel or flight means the itinerary is rebuilt too
        instr["itinerary"] = text + "\nהלוגיסטיקה עודכנה, ולכן בנה את המסלול מחדש לפי השעות והמלון החדשים."
    return {"round": nxt, "owner": owner, "veto_counts": counts, "instruction": instr,
            "trace": [_ev({**state, "round": nxt}, "travel_agent", "revise",
                          f"מחזיר ל-{owner} לתיקון: {problems[0][:120]}", to=owner, model="code")]}


def route(state: TripState) -> str:
    if state.get("status") in ("approved", "stuck"):
        return END
    return state["owner"]


def build_graph():
    g = StateGraph(TripState)
    g.add_node("dispatch", dispatch)
    g.add_node("logistics", logistics_node)
    g.add_node("itinerary", itinerary_node)
    g.add_node("budget", _review_node("budget", budget))
    g.add_node("compliance", _review_node("compliance", compliance))
    g.add_node("decide", decide)
    g.add_edge(START, "dispatch")
    g.add_edge("dispatch", "logistics")
    g.add_edge("logistics", "itinerary")
    g.add_edge("itinerary", "budget")       # the two checkers run in parallel
    g.add_edge("itinerary", "compliance")
    g.add_edge(["budget", "compliance"], "decide")
    g.add_conditional_edges("decide", route, {"logistics": "logistics", "itinerary": "itinerary", END: END})
    return g.compile()


def plan_with_team(scn: dict, label: str = "", traveler_ids: list | None = None) -> dict:
    """Runs the team once. Returns the final state (status approved or stuck)."""
    screening = T.screen_destinations(scn)
    state = build_graph().invoke({"scn": scn, "label": label, "traveler_ids": traveler_ids,
                                  "screening": screening, "trace": [], "reviews": {}},
                                 {"recursion_limit": 60})
    state["plan"] = _plan(state)
    notes = []
    for r in state["reviews"].values():
        notes += r.get("notes", [])
    state["plan"]["tradeoffs"] += notes
    return state


# ---------------- relaxed scenarios, for alternatives ----------------

def relaxed_scenario(scn: dict, dest: str, relax: str) -> tuple[dict, list | None]:
    """A copy of the scenario where one constraint is lifted, for planning one alternative.
    The final alternative is still checked by validate.py against the real scenario with `relaxes`."""
    s = copy.deepcopy(scn)
    s["destinations_allowed"] = [dest]
    ids = None
    if relax == "abroad_only":
        s["abroad_only"] = False
    elif relax == "budget":
        s["group_budget_ils"] = 10 ** 7
        for t in s["travelers"]:
            t["personal_budget_ils"] = None
    elif relax == "passport":   # plan as if the blocked passports were renewed
        blocked = set(T.check_passports(scn, dest)["blocked"])
        for t in s["travelers"]:
            if t["id"] in blocked:
                t["passport_expires"] = "2099-12-31"
    elif relax == "everyone_travels":
        blocked = set(T.check_passports(scn, dest)["blocked"])
        s["travelers"] = [t for t in s["travelers"] if t["id"] not in blocked]
        ids = [t["id"] for t in s["travelers"]]
    return s, ids


def candidate_alternatives(scn: dict, screening: dict) -> list[dict]:
    """Every alternative that lifts exactly one constraint and then has a real plan, cheapest floor first."""
    out = []
    for d in screening["destinations"]:
        breaks = set(d["breaks"])
        if breaks == {"abroad_only"} or breaks == {"budget"}:
            out.append({"destination": d["destination"], "relaxes": next(iter(breaks))})
        if breaks == {"passport"}:
            out.append({"destination": d["destination"], "relaxes": "passport"})
            out.append({"destination": d["destination"], "relaxes": "everyone_travels"})
    for c in out:
        s, ids = relaxed_scenario(scn, c["destination"], c["relaxes"])
        floor = T.cheapest_base_cost(s, c["destination"], ids)
        c["floor_total"] = floor["floor_total"] if floor else None
        c["possible"] = T.screen_destinations(s)["any_possible"]
    out = [c for c in out if c["possible"]]
    order = {"everyone_travels": 0, "abroad_only": 1, "passport": 2, "budget": 3}
    return sorted(out, key=lambda c: (order[c["relaxes"]], c["floor_total"] or 0))
