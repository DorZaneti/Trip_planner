"""The Travel Agent: runs the team for one scenario and returns (trip_plan, trace).

Code decides everything that can be decided by facts: whether any destination is possible
(screening), when to revise, when to stop. The Travel Agent's model is called only when the
answer is infeasible, to explain it to Noa and ask her one question. That call runs on the
strong model, because it is the decision Noa will read.
"""
from __future__ import annotations

import json

from pydantic import BaseModel, Field

from . import tools as T
from .graph import candidate_alternatives, plan_with_team, relaxed_scenario
from .llm import run_agent

MAX_ALTERNATIVES = 2      # the validator asks for at least 2
MAX_ATTEMPTS = 3          # at most this many alternatives are tried


class Escalation(BaseModel):
    violated_constraints: list[str] = Field(description="בעברית: כל אילוץ שלא אפשר לעמוד בו, עם המספרים")
    question_for_human: str = Field(description="שאלה אחת לנועה, שמציגה את החלופות")
    alternative_titles: list[str] = Field(description="שם קצר לכל חלופה, באותו סדר")


def _ev(agent, action, summary, rnd=1, **extra):
    return {"agent": agent, "action": action, "round": rnd, "summary": summary, **extra}


def _costs(scn, plan):
    c = T.compute_costs(scn, plan)
    return {"total": c["total"], "per_traveler": c["per_traveler"]}


def _escalate(scn: dict, screening: dict, alts: list[dict], why: str) -> Escalation:
    facts = {
        "scenario": {k: scn[k] for k in ("scenario_id", "story", "trip", "group_budget_ils", "abroad_only")},
        "personal_caps": {t["id"]: t["personal_budget_ils"] for t in scn["travelers"] if t["personal_budget_ils"]},
        "why_no_plan": why,
        "destinations": [{"destination": d["destination"], "breaks": d["breaks"],
                          "passport_blocked": d["passport_blocked"],
                          "floor_total": (d["floor"] or {}).get("floor_total"),
                          "floor_per_person": (d["floor"] or {}).get("floor_per_person")}
                         for d in screening["destinations"]],
        "alternatives": [{"destination": a["destination"], "relaxes": a["relaxes"],
                          "traveler_ids": a.get("traveler_ids"), **_costs(scn, {**a, "_relax": a["relaxes"]}),
                          "tradeoffs": [t["issue"] for t in a.get("tradeoffs", [])][:5]} for a in alts],
    }
    msg = "העובדות (מקור האמת, חושבו בקוד):\n" + json.dumps(facts, ensure_ascii=False, indent=1)
    return run_agent("travel_agent", [], Escalation, msg, tier="strong").output


def run_scenario(scn: dict, log=print) -> tuple[dict, list]:
    screening = T.screen_destinations(scn)
    trace: list = []
    why = ""
    if screening["any_possible"]:
        log(f"{scn['scenario_id']}: planning")
        state = plan_with_team(scn)
        trace += state["trace"]
        if state["status"] == "approved":
            plan = state["plan"]
            return plan, _number(trace)
        why = "הצוות לא הגיע לתוכנית תקינה אחרי 3 סבבים: " + "; ".join(
            p for r in state["reviews"].values() for p in r["problems"])
    else:
        breaks = "; ".join(f"{d['destination']}: {', '.join(d['breaks'])}" for d in screening["destinations"])
        why = "אין יעד שעומד בכל האילוצים. " + breaks
        trace.append(_ev("travel_agent", "escalate",
                         f"הסינון בקוד: אין יעד שעומד בכל האילוצים ({breaks}). לא מתפשר בשקט: בונה חלופות לנועה"))

    # infeasible: build full alternatives, each by the whole team, each lifting one constraint
    alts = []
    for cand in candidate_alternatives(scn, screening)[:MAX_ATTEMPTS]:
        if len(alts) >= MAX_ALTERNATIVES:
            break
        label = f"חלופה {len(alts) + 1}: {cand['destination']}, משחררת {cand['relaxes']}"
        log(f"{scn['scenario_id']}: {label}")
        trace.append(_ev("travel_agent", "propose", f"[{label}] שולח לצוות לבנות תוכנית מלאה", to="logistics"))
        rscn, ids = relaxed_scenario(scn, cand["destination"], cand["relaxes"])
        st = plan_with_team(rscn, label=label, traveler_ids=ids)
        trace += st["trace"]
        if st["status"] != "approved":
            continue
        p = st["plan"]
        p.update({"scenario_id": scn["scenario_id"], "relaxes": [cand["relaxes"]]})
        if ids:
            p["traveler_ids"] = ids
        p.pop("status", None)
        alts.append(p)

    esc = _escalate(scn, screening, alts, why)
    for a, title in zip(alts, esc.alternative_titles):
        a["title"] = title
    trace.append(_ev("travel_agent", "escalate", "פונה לנועה: " + esc.question_for_human, model="strong"))
    plan = {"scenario_id": scn["scenario_id"], "status": "infeasible",
            "violated_constraints": esc.violated_constraints,
            "question_for_human": esc.question_for_human, "alternatives": alts}
    return plan, _number(trace)


def _number(trace: list) -> list:
    for n, e in enumerate(trace, 1):
        e["step"] = n
    return [{"step": e["step"], **{k: v for k, v in e.items() if k != "step"}} for e in trace]
