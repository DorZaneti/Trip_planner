"""Deterministic tools. Every fact with one right answer is computed here, never by an LLM.

All functions take plain data and return JSON-friendly dicts, so they can be wrapped as
LangChain tools for the agents and tested directly with pytest.
"""
from __future__ import annotations

import copy
import datetime as dt

from .world import validator, world

V = validator()


# ---------- small helpers ----------

def _d(s: str) -> dt.date:
    return dt.date.fromisoformat(s)


def _hhmm(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def _travelers(scn: dict, traveler_ids: list[str] | None = None) -> list[dict]:
    ts = scn["travelers"]
    if traveler_ids is None:
        return ts
    return [t for t in ts if t["id"] in traveler_ids]


def trip_days(scn: dict) -> list[dict]:
    """Every date of the trip with its weekday code. First = outbound, last = return."""
    start, end = _d(scn["trip"]["start_date"]), _d(scn["trip"]["end_date"])
    out = []
    for k in range((end - start).days + 1):
        day = start + dt.timedelta(days=k)
        out.append({"date": day.isoformat(), "dow": V.dow(day),
                    "role": "outbound" if k == 0 else "return" if day == end else "full"})
    return out


def nights(scn: dict) -> int:
    return (_d(scn["trip"]["end_date"]) - _d(scn["trip"]["start_date"])).days


# ---------- rules: passports, documents ----------

def check_passports(scn: dict, dest: str) -> dict:
    """Who may enter `dest`, using the exact rule from rules.json / validate.py."""
    dinfo = world().rules["destinations"][dest]
    pr = dinfo.get("passport")
    end = _d(scn["trip"]["end_date"])
    result = []
    for t in scn["travelers"]:
        exp = _d(t["passport_expires"])
        ok, need = True, None
        if pr and pr["type"] == "schengen":
            need = V.add_months(end, pr["min_validity_months_after_departure"])
            ok = exp >= need
        elif pr and pr["type"] == "valid_through_stay":
            need = end
            ok = exp >= end
        result.append({"traveler_id": t["id"], "ok": ok, "passport_expires": t["passport_expires"],
                       "valid_until_needed": need.isoformat() if need else None})
    return {"destination": dest, "rule": pr["type"] if pr else None,
            "blocked": [r["traveler_id"] for r in result if not r["ok"]], "travelers": result}


def required_documents(dest: str, traveler_ids: list[str]) -> dict:
    rules = world().rules
    docs = []
    for doc_id in rules["destinations"][dest]["documents"]:
        d = rules["documents"][doc_id]
        docs.append({"doc_id": doc_id, "name": d["name"], "fee_pp_ils": d["fee_pp_ils"],
                     "traveler_ids": list(traveler_ids), "total_fee": d["fee_pp_ils"] * len(traveler_ids)})
    return {"destination": dest, "documents": docs, "total_fee": sum(d["total_fee"] for d in docs)}


# ---------- transport ----------

def list_transport(scn: dict, dest: str) -> dict:
    """Transport that runs on the trip's first/last day, with when people are free/needed."""
    w = world()
    dinfo = w.rules["destinations"][dest]
    timing = w.rules["timing"]
    start, end = _d(scn["trip"]["start_date"]), _d(scn["trip"]["end_date"])
    out = {"outbound": [], "return": [], "not_running": []}
    for t in w.transport.values():
        if t["city"] != dest:
            continue
        date = start if t["direction"] == "outbound" else end
        if V.dow(date) not in t["days"]:
            out["not_running"].append({"transport_id": t["id"], "date": date.isoformat(),
                                       "reason": f"does not run on {V.dow(date)}"})
            continue
        item = {"transport_id": t["id"], "mode": t["mode"], "date": date.isoformat(),
                "depart": t["depart"], "arrive": t["arrive"], "price_pp": t["price_pp"]}
        if t["direction"] == "outbound":
            item["free_from"] = _hhmm(V.tmin(t["arrive"]) + dinfo["transfer_min"])
        else:
            buf = timing["flight_checkin_buffer_min"] if t["mode"] == "flight" else timing["bus_buffer_min"]
            item["activities_must_end_by"] = _hhmm(V.tmin(t["depart"]) - buf - dinfo["transfer_min"])
        out[t["direction"]].append(item)
    for k in ("outbound", "return"):
        out[k].sort(key=lambda x: x["price_pp"])
    return out


# ---------- hotels ----------

def room_layouts(n_people: int) -> list[dict]:
    """All ways to put n people in single/double rooms with no empty bed."""
    layouts = []
    for doubles in range(n_people // 2 + 1):
        layouts.append({"double": doubles, "single": n_people - 2 * doubles})
    return layouts


def list_hotels(scn: dict, dest: str, traveler_ids: list[str] | None = None) -> dict:
    """Hotels in dest, who can reach them (steps), quiet flag, and cost of each room layout."""
    w = world()
    ts = _travelers(scn, traveler_ids)
    n = nights(scn)
    out = []
    for h in w.hotels.values():
        if h["city"] != dest:
            continue
        blocked = [t["id"] for t in ts if t["max_steps"] is not None and h["steps"] > t["max_steps"]]
        layouts = []
        for lay in room_layouts(len(ts)):
            total = n * (lay["double"] * h["room_price_per_night"]["double"]
                         + lay["single"] * h["room_price_per_night"]["single"])
            layouts.append({**lay, "total": total})
        layouts.sort(key=lambda x: x["total"])
        out.append({"hotel_id": h["id"], "name": h["name"], "stars": h["stars"], "steps": h["steps"],
                    "quiet": h["quiet"], "room_price_per_night": h["room_price_per_night"],
                    "nights": n, "blocked_by_steps": blocked, "layouts": layouts})
    out.sort(key=lambda x: x["layouts"][0]["total"])
    return {"destination": dest, "hotels": out}


# ---------- activities ----------

def list_activities(scn: dict, dest: str, date: str, traveler_ids: list[str] | None = None) -> dict:
    """Activities open on `date` in dest, with real hours and who may join each."""
    w = world()
    day = V.dow(_d(date))
    ts = _travelers(scn, traveler_ids)
    out = []
    for a in w.acts.values():
        if a["city"] != dest or day not in a["days"]:
            continue
        o, c = V.hours_for(a, day)
        cant = []
        for t in ts:
            if t["max_steps"] is not None and a["steps"] > t["max_steps"]:
                cant.append({"traveler_id": t["id"], "reason": f"{a['steps']} steps > {t['max_steps']}"})
            elif t["dietary"] == "vegetarian" and a["category"] == "food" and not a["vegetarian_ok"]:
                cant.append({"traveler_id": t["id"], "reason": "not vegetarian"})
        if V.tmin(c) - V.tmin(o) < a["duration_min"]:
            continue  # cannot fit on this day at all
        out.append({"activity_id": a["id"], "name": a["name"], "category": a["category"],
                    "price_pp": a["price_pp"], "duration_min": a["duration_min"], "open": o, "close": c,
                    "steps": a["steps"], "quiet": a.get("quiet"), "vegetarian_ok": a["vegetarian_ok"],
                    "cannot_join": cant})
    return {"destination": dest, "date": date, "dow": day, "activities": out}


def check_activity_slot(scn: dict, activity_id: str, date: str, start: str, end: str,
                        traveler_ids: list[str]) -> dict:
    """One activity at one time for some travelers. Same rules as the validator."""
    plan = {"scenario_id": scn["scenario_id"], "status": "feasible",
            "destination": world().acts.get(activity_id, {}).get("city"),
            "days": [{"date": date, "items": [{"activity_id": activity_id, "start": start, "end": end,
                                               "traveler_ids": traveler_ids}]}]}
    fails = []
    if plan["destination"] is None:
        return {"ok": False, "problems": [f"grounding: unknown activity {activity_id}"]}
    V.compute(world(), scn, copy.deepcopy(plan), fails)
    keep = ("activity:", "grounding:", "steps:", "dietary:")
    problems = [f for f in fails if f.startswith(keep)]
    return {"ok": not problems, "problems": problems}


# ---------- whole-plan evaluation ----------

CATEGORY_OWNER = {
    "budget": "budget",
    "passport": "compliance", "documents": "compliance", "steps": "compliance",
    "dietary": "compliance", "abroad_only": "compliance", "everyone_travels": "compliance",
    "transport": "logistics", "lodging": "logistics", "destination": "logistics",
    "activity": "itinerary", "grounding": "itinerary", "timing": "itinerary", "overlap": "itinerary",
    "days": "itinerary", "traveler": "logistics",
}


def evaluate_plan(scn: dict, plan: dict) -> dict:
    """Runs the official checks on a full plan. Returns problems grouped by the agent that owns them."""
    p = copy.deepcopy(plan)
    fails: list[str] = []
    V.compute(world(), scn, p, fails)
    # budget.total mismatch is a bookkeeping error we fix in code, not a real violation
    real = [f for f in fails if "budget.total" not in f]
    by_owner: dict[str, list[str]] = {}
    for f in real:
        owner = CATEGORY_OWNER.get(f.split(":", 1)[0], "travel_agent")
        by_owner.setdefault(owner, []).append(f)
    return {"ok": not real, "problems": real, "by_owner": by_owner,
            "computed": p.get("_computed"), "wishes": V.soft_checks(world(), scn, p)}


def compute_costs(scn: dict, plan: dict) -> dict:
    """Exact group total, per category and per traveler, plus budget verdicts."""
    ev = evaluate_plan(scn, plan)
    c = ev["computed"] or {}
    caps = {t["id"]: t["personal_budget_ils"] for t in scn["travelers"] if t["personal_budget_ils"] is not None}
    over = [{"traveler_id": i, "cost": c["per_traveler"].get(i), "cap": cap}
            for i, cap in caps.items() if c and c["per_traveler"].get(i, 0) > cap]
    return {"total": c.get("total"), "group_budget": scn["group_budget_ils"],
            "group_ok": c.get("total") is not None and c["total"] <= scn["group_budget_ils"],
            "by_category": c.get("by_category"), "per_traveler": c.get("per_traveler"),
            "personal_over_cap": over, "budget_problems": ev["by_owner"].get("budget", [])}


# ---------- destination screening (lower bounds) ----------

def cheapest_base_cost(scn: dict, dest: str, traveler_ids: list[str] | None = None) -> dict | None:
    """Cheapest possible cost with zero activities: the floor no plan can go under."""
    ts = _travelers(scn, traveler_ids)
    ids = [t["id"] for t in ts]
    tr = list_transport(scn, dest)
    if not tr["outbound"] or not tr["return"]:
        return None
    hotels = [h for h in list_hotels(scn, dest, ids)["hotels"] if not h["blocked_by_steps"]]
    if not hotels:
        return None
    w = world()
    dinfo = w.rules["destinations"][dest]
    transport_pp = tr["outbound"][0]["price_pp"] + tr["return"][0]["price_pp"]
    local_pp = dinfo["local_transport_pp_per_day"] * (nights(scn) + 1)
    docs_pp = sum(w.rules["documents"][d]["fee_pp_ils"] for d in dinfo["documents"])
    best = hotels[0]
    lodging = best["layouts"][0]["total"]
    total = len(ts) * (transport_pp + local_pp + docs_pp) + lodging
    # cheapest personal share: sharing a double in the cheapest step-ok hotel
    share = min(h["room_price_per_night"]["double"] / 2 for h in hotels) * nights(scn)
    return {"destination": dest, "travelers": ids, "floor_total": total,
            "floor_per_person": transport_pp + local_pp + docs_pp + share,
            "parts": {"transport_pp": transport_pp, "local_transport_pp": local_pp, "documents_pp": docs_pp,
                      "lodging": lodging, "hotel_id": best["hotel_id"], "layout": best["layouts"][0]}}


def nearby_dates_that_work(scn: dict, max_shift: int = 3) -> list[dict]:
    """Same trip length, moved by up to max_shift days: which dates pass the screening.
    Used only to tell Noa what she could move to; dates are not something an alternative can relax."""
    import copy
    from datetime import date, timedelta
    start, end = (date.fromisoformat(scn["trip"][k]) for k in ("start_date", "end_date"))
    out = []
    for shift in sorted(range(-max_shift, max_shift + 1), key=lambda x: (abs(x), x)):
        if shift == 0:
            continue
        s = copy.deepcopy(scn)
        s["trip"]["start_date"], s["trip"]["end_date"] = str(start + timedelta(shift)), str(end + timedelta(shift))
        sc = screen_destinations(s)
        if sc["any_possible"]:
            out.append({"start_date": s["trip"]["start_date"], "end_date": s["trip"]["end_date"],
                        "possible_destinations": [d["destination"] for d in sc["destinations"] if d["possible"]]})
        if len(out) == 2:
            break
    return out


def steps_blocked_everywhere(scn: dict, dest: str) -> list[str]:
    """Travelers who cannot reach any hotel in dest because of stairs."""
    hotels = list_hotels(scn, dest)["hotels"]
    if not hotels:
        return []
    blocked = set(hotels[0]["blocked_by_steps"])
    for h in hotels[1:]:
        blocked &= set(h["blocked_by_steps"])
    return sorted(blocked)


def screen_destinations(scn: dict) -> dict:
    """For each allowed destination: is it possible at all, and if not, which constraint breaks."""
    w = world()
    out = []
    for dest in scn["destinations_allowed"]:
        dinfo = w.rules["destinations"][dest]
        reasons = []
        if scn.get("abroad_only") and not dinfo["abroad"]:
            reasons.append("abroad_only")
        pp = check_passports(scn, dest)
        if pp["blocked"]:
            reasons.append("passport")
        floor = cheapest_base_cost(scn, dest)
        tr = list_transport(scn, dest)
        step_blocked = steps_blocked_everywhere(scn, dest)
        if not tr["outbound"] or not tr["return"]:
            reasons.append("no_transport")
        elif floor is None:
            reasons.append("no_step_free_hotel")
        else:
            if floor["floor_total"] > scn["group_budget_ils"]:
                reasons.append("budget")
            for t in scn["travelers"]:
                cap = t["personal_budget_ils"]
                if cap is not None and floor["floor_per_person"] > cap:
                    reasons.append("budget")
                    break
        out.append({"destination": dest, "possible": not reasons, "breaks": sorted(set(reasons)),
                    "passport_blocked": pp["blocked"], "steps_blocked": step_blocked, "floor": floor,
                    "no_transport_dates": [] if tr["outbound"] and tr["return"] else
                    [d for d, legs in ((scn["trip"]["start_date"], tr["outbound"]), (scn["trip"]["end_date"], tr["return"])) if not legs]})
    return {"scenario_id": scn["scenario_id"], "destinations": out,
            "any_possible": any(d["possible"] for d in out)}
