"""The Travel Agent: runs the team for one scenario and returns (trip_plan, trace).

Code decides everything that can be decided by facts: whether any destination is possible
(screening), when to revise, when to stop. The Travel Agent's model is called only when the
answer is infeasible, to explain it to Noa and ask her one question. That call runs on the
strong model, because it is the decision Noa will read.
"""
from __future__ import annotations

import copy
import json
import re

from pydantic import BaseModel, Field

from . import tools as T
from .graph import candidate_alternatives, plan_with_team, relaxed_scenario
from .llm import run_agent
from .schemas import Note

DEST_NAME = {"ETH": "אילת", "ATH": "אתונה", "LON": "לונדון"}
BREAK_TEXT = {"abroad_only": "ההנהלה דורשת חו\"ל", "passport": "דרכון", "budget": "תקציב"}
MAX_TRADEOFFS = 7


class CuratedTradeoffs(BaseModel):
    tradeoffs: list[Note] = Field(description="The edited list, at most 7 items, one item per topic, in Hebrew")

MAX_ALTERNATIVES = 2      # the validator asks for at least 2
MAX_ATTEMPTS = 3          # at most this many alternatives are tried


class Escalation(BaseModel):
    violated_constraints: list[str] = Field(description="In Hebrew: every constraint that cannot be met, with the numbers")
    question_for_human: str = Field(description="One question to Noa, in Hebrew, that presents the alternatives")
    alternative_titles: list[str] = Field(description="A short Hebrew name for each alternative, in the same order")


def _ev(agent, action, summary, rnd=1, **extra):
    return {"agent": agent, "action": action, "round": rnd, "summary": summary, **extra}


def _costs(scn, plan):
    c = T.compute_costs(scn, plan)
    return {"total": c["total"], "per_traveler": c["per_traveler"]}


# ---------------- tradeoffs: one note on the destination (code), the rest edited by the Travel Agent ----------------

def _fmt(n) -> str:
    return f"{int(round(n)):,}"


def destination_note(scn: dict, screening: dict, chosen: str, plan_total, options: list[dict]) -> dict:
    """Why this destination and not the others. Written by code from the screening, so it cannot be wrong."""
    names = {t["id"]: t["name"] for t in scn["travelers"]}
    parts = []
    for d in screening["destinations"]:
        dest, nm = d["destination"], DEST_NAME[d["destination"]]
        if dest == chosen:
            continue
        if d["possible"]:
            opt = next((o for o in options if o["destination"] == dest), None)
            docs = T.required_documents(dest, [t["id"] for t in scn["travelers"]])
            fee = f", כולל {docs['documents'][0]['name']} ב-{docs['documents'][0]['fee_pp_ils']} ₪ לאדם" if docs["documents"] else ""
            parts.append(f"{nm} אפשרית גם היא: " + (f"תוכנית מלאה ב-{_fmt(opt['budget']['total'])} ₪ (ב-other_options){fee}"
                                                     if opt else f"מינימום {_fmt(d['floor']['floor_total'])} ₪ בלי פעילויות{fee}"))
            continue
        why = []
        if "abroad_only" in d["breaks"]:
            why.append("היא בארץ, וההנהלה דורשת חו\"ל")
        if "passport" in d["breaks"]:
            pp = T.check_passports(scn, dest)
            for t in pp["travelers"]:
                if not t["ok"]:
                    why.append(f"הדרכון של {names[t['traveler_id']]} תקף עד {t['passport_expires']}, ונדרש תוקף עד {t['valid_until_needed']}")
        if "budget" in d["breaks"] and d["floor"]:
            why.append(f"המינימום בלי פעילויות הוא {_fmt(d['floor']['floor_total'])} ₪, מול תקציב של {_fmt(scn['group_budget_ils'])} ₪"
                       if d["floor"]["floor_total"] > scn["group_budget_ils"] else "חורגת מתקרה אישית")
        if "no_transport" in d["breaks"]:
            why.append("אין תחבורה בתאריכי הטיול (" + ", ".join(d["no_transport_dates"]) + ")")
        if "no_step_free_hotel" in d["breaks"]:
            who = ", ".join(names[i] for i in d["steps_blocked"])
            why.append(f"אין בה מלון שמספיק מעט מדרגות בשביל {who}")
        parts.append(f"{nm} נפסלה: " + ("; ".join(why) if why else "לא עומדת באילוצים"))
    return {"traveler_id": None, "issue": "בחירת היעד",
            "decision": f"{DEST_NAME[chosen]}, {_fmt(plan_total)} ₪ מתוך {_fmt(scn['group_budget_ils'])} ₪",
            "reason": ". ".join(parts) + "." if parts else "זה היעד היחיד בחבילה."}


def _numbers(text: str) -> set[str]:
    return {n.replace(",", "") for n in re.findall(r"\d[\d,]*", text)}


WORD_FIXES = {"צעדים": "מדרגות", "ש\"ח": "₪"}   # the data says "steps"; in Hebrew stairs are מדרגות


def _fix_words(notes: list[dict]) -> list[dict]:
    out = []
    for n in notes:
        n = dict(n)
        for k in ("issue", "decision", "reason"):
            for a, b in WORD_FIXES.items():
                n[k] = (n.get(k) or "").replace(a, b)
        out.append(n)
    return out


def curate_tradeoffs(scn: dict, plan: dict) -> list[dict]:
    return _fix_words(_curate_tradeoffs(scn, plan))


def _curate_tradeoffs(scn: dict, plan: dict) -> list[dict]:
    """The Travel Agent edits the workers' and checkers' notes into one short list for Noa.
    Code guard: a note may not carry a number that is not in its input; if it does, the strong model redoes it."""
    raw = [n for n in plan.get("tradeoffs", [])]
    costs = T.compute_costs(scn, plan)
    facts = {"total": costs["total"], "group_budget_ils": scn["group_budget_ils"],
             "per_traveler": costs["per_traveler"],
             "personal_caps": {t["id"]: t["personal_budget_ils"] for t in scn["travelers"] if t["personal_budget_ils"]}}
    msg = ("The agents' notes:\n" + json.dumps(raw, ensure_ascii=False, indent=1) +
           "\n\nFacts computed in code:\n" + json.dumps(facts, ensure_ascii=False))
    known = _numbers(msg)
    ids = {t["id"] for t in scn["travelers"]}

    def check(out):
        bad = []
        for n in out.tradeoffs:
            unknown = _numbers(n.issue + " " + n.decision + " " + n.reason) - known
            if unknown:
                bad.append(f"numbers that are not in the input: {sorted(unknown)}")
            if n.traveler_id is not None and n.traveler_id not in ids:
                bad.append(f"unknown traveler_id: {n.traveler_id}")
        if len(out.tradeoffs) > MAX_TRADEOFFS:
            bad.append(f"more than {MAX_TRADEOFFS} items")
        return bad

    try:
        run = run_agent("travel_agent", [], CuratedTradeoffs, msg, check=check, prompt_block=1)
        if check(run.output):
            raise ValueError("curated tradeoffs failed the code check")
        return [n.model_dump() for n in run.output.tradeoffs]
    except Exception:
        return raw[:MAX_TRADEOFFS]


def _escalate(scn: dict, screening: dict, alts: list[dict], why: str) -> Escalation:
    facts = {
        "scenario": {k: scn[k] for k in ("scenario_id", "story", "trip", "group_budget_ils", "abroad_only")},
        "personal_caps": {t["id"]: t["personal_budget_ils"] for t in scn["travelers"] if t["personal_budget_ils"]},
        "why_no_plan": why,
        "destinations": [{"destination": d["destination"], "breaks": d["breaks"],
                          "passport_blocked": d["passport_blocked"], "steps_blocked": d["steps_blocked"],
                          "no_transport_dates": d["no_transport_dates"],
                          "floor_total": (d["floor"] or {}).get("floor_total"),
                          "floor_per_person": (d["floor"] or {}).get("floor_per_person")}
                         for d in screening["destinations"]],
        "nearby_dates_that_work": T.nearby_dates_that_work(scn) if not alts else [],
        "alternatives": [{"destination": a["destination"], "relaxes": a["relaxes"],
                          "traveler_ids": a.get("traveler_ids"), **_costs(scn, {**a, "_relax": a["relaxes"]}),
                          "tradeoffs": [t["issue"] for t in a.get("tradeoffs", [])][:5]} for a in alts],
    }
    msg = "The facts (source of truth, computed in code):\n" + json.dumps(facts, ensure_ascii=False, indent=1)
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
            options = []
            for d in screening["destinations"]:
                if not d["possible"] or d["destination"] == plan["destination"]:
                    continue
                label = f"אפשרות נוספת: {DEST_NAME[d['destination']]}"
                log(f"{scn['scenario_id']}: {label}")
                trace.append(_ev("travel_agent", "propose",
                                 f"[{label}] גם {DEST_NAME[d['destination']]} בתקציב. מבקש מהצוות תוכנית מלאה כדי שנועה תשווה",
                                 to="logistics", model="code"))
                oscn = copy.deepcopy(scn)
                oscn["destinations_allowed"] = [d["destination"]]
                st = plan_with_team(oscn, label=label)
                trace += st["trace"]
                if st["status"] == "approved" and not T.evaluate_plan(scn, st["plan"])["problems"]:
                    o = st["plan"]
                    o["tradeoffs"] = curate_tradeoffs(scn, o)
                    o["title"] = f"{DEST_NAME[o['destination']]}: {_fmt(o['budget']['total'])} ₪"
                    options.append(o)
            plan["tradeoffs"] = [destination_note(scn, screening, plan["destination"], plan["budget"]["total"], options)] \
                + curate_tradeoffs(scn, plan)
            if options:
                plan["other_options"] = options
                summary = (f"התוכנית: {DEST_NAME[plan['destination']]} ב-{_fmt(plan['budget']['total'])} ₪. "
                           + "; ".join(f"אפשרות נוספת בלי חריגה: {o['title']}" for o in options) + ". נועה יכולה לבחור")
            else:
                summary = f"התוכנית מוכנה: {DEST_NAME[plan['destination']]} ב-{_fmt(plan['budget']['total'])} ₪"
            trace.append(_ev("travel_agent", "approve", summary, rnd=max(e["round"] for e in trace), model="code"))
            return plan, _number(trace)
        why = "הצוות לא הגיע לתוכנית תקינה אחרי 3 סבבים: " + "; ".join(
            p for r in state["reviews"].values() for p in r["problems"])
    else:
        breaks = "; ".join(f"{d['destination']}: {', '.join(d['breaks'])}" for d in screening["destinations"])
        why = "אין יעד שעומד בכל האילוצים. " + breaks
        trace.append(_ev("travel_agent", "escalate",
                         f"הסינון בקוד: אין יעד שעומד בכל האילוצים ({breaks}). לא מתפשר בשקט: בונה חלופות לנועה",
                         model="code"))

    # infeasible: build full alternatives, each by the whole team, each lifting one constraint
    alts = []
    for cand in candidate_alternatives(scn, screening)[:MAX_ATTEMPTS]:
        if len(alts) >= MAX_ALTERNATIVES:
            break
        label = f"חלופה {len(alts) + 1}: {cand['destination']}, משחררת {' + '.join(cand['relaxes'])}"
        log(f"{scn['scenario_id']}: {label}")
        trace.append(_ev("travel_agent", "propose", f"[{label}] שולח לצוות לבנות תוכנית מלאה", to="logistics",
                         model="code"))
        rscn, ids = relaxed_scenario(scn, cand["destination"], cand["relaxes"])
        st = plan_with_team(rscn, label=label, traveler_ids=ids)
        trace += st["trace"]
        if st["status"] != "approved":
            continue
        p = st["plan"]
        p.update({"scenario_id": scn["scenario_id"], "relaxes": cand["relaxes"]})
        if ids:
            p["traveler_ids"] = ids
        p["status"] = "feasible"
        p["tradeoffs"] = curate_tradeoffs(rscn, p)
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
