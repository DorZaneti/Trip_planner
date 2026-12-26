"""Logistics agent: destination, transport, hotel and rooms."""
from __future__ import annotations

import json

from langchain_core.tools import tool

from .. import tools as T
from ..llm import AgentRun, run_agent
from ..plan import plan_from_parts
from ..schemas import LogisticsProposal

OWNED = ("transport:", "lodging:", "steps:", "passport:", "destination:", "everyone_travels:", "abroad_only:",
         "budget:")  # without activities, any budget breach is already logistics' fault


def make_tools(scn: dict) -> list:
    @tool
    def list_transport(destination: str) -> str:
        """Outbound and return transport that actually runs on the trip's first and last day,
        with price per person, when travelers are free after arrival, and by when activities must end."""
        return json.dumps(T.list_transport(scn, destination), ensure_ascii=False)

    @tool
    def list_hotels(destination: str) -> str:
        """Hotels in the destination: steps, quiet, price per room per night, which travelers are
        blocked by steps, and the total cost of every room layout for the whole stay."""
        return json.dumps(T.list_hotels(scn, destination), ensure_ascii=False)

    @tool
    def check_passports(destination: str) -> str:
        """Which travelers' passports are valid for the destination under rules.json."""
        return json.dumps(T.check_passports(scn, destination), ensure_ascii=False)

    @tool
    def required_documents(destination: str) -> str:
        """Entry documents the destination requires and their fee for the whole group."""
        ids = [t["id"] for t in scn["travelers"]]
        return json.dumps(T.required_documents(destination, ids), ensure_ascii=False)

    return [list_transport, list_hotels, check_passports, required_documents]


def build_message(scn: dict, screening: dict, instruction: str = "") -> str:
    travelers = [{k: t[k] for k in ("id", "name", "max_steps", "dietary", "personal_budget_ils", "wishes")}
                 for t in scn["travelers"]]
    parts = {
        "scenario_id": scn["scenario_id"],
        "trip": scn["trip"],
        "group_budget_ils": scn["group_budget_ils"],
        "abroad_only": scn.get("abroad_only"),
        "travelers": travelers,
        "destination_screening": [{k: d[k] for k in ("destination", "possible", "breaks", "passport_blocked")}
                                  | {"floor_total": (d["floor"] or {}).get("floor_total"),
                                     "local_transport_pp_per_day":
                                         T.world().rules["destinations"][d["destination"]]["local_transport_pp_per_day"],
                                     "days_of_local_transport": T.nights(scn) + 1}
                                  for d in screening["destinations"]],
    }
    msg = "Task data:\n" + json.dumps(parts, ensure_ascii=False, indent=1)
    if instruction:
        msg += "\n\nInstruction from the travel agent:\n" + instruction
    return msg


def code_check(scn: dict, out: LogisticsProposal) -> list[str]:
    ev = T.evaluate_plan(scn, plan_from_parts(scn, out, None))
    return [p for p in ev["problems"] if p.startswith(OWNED)]


def room_pairing_check(scn: dict, out: LogisticsProposal) -> list[str]:
    """A traveler who asked for quiet does not share a room with one who asked for nightlife."""
    wishes = {t["id"]: set(t.get("wishes") or []) for t in scn["travelers"]}
    names = {t["id"]: t["name"] for t in scn["travelers"]}
    bad = []
    for lo in out.lodging:
        for r in lo.rooms:
            quiet = [i for i in r.traveler_ids if "שקט" in wishes.get(i, set())]
            night = [i for i in r.traveler_ids if "חיי לילה" in wishes.get(i, set())]
            if quiet and night and set(quiet) != set(night):
                bad.append(f"rooms: {names[quiet[0]]} asked for quiet and shares a room with {names[night[0]]}, "
                           f"who asked for nightlife. Pair them differently.")
    return bad


def summary_of(out: dict) -> str:
    """Built in code from the proposal itself, so the summary never names one destination and plans another."""
    w = T.world()
    names = {"ETH": "אילת", "ATH": "אתונה", "LON": "לונדון"}
    tickets = sorted({t["transport_id"] for t in out["transport"]})
    hotels = ", ".join(w.hotels[lo["hotel_id"]]["name"] for lo in out["lodging"] if lo["hotel_id"] in w.hotels)
    rooms = sum(len(lo["rooms"]) for lo in out["lodging"])
    return f"{names.get(out['destination'], out['destination'])}: {', '.join(tickets)}, {hotels}, {rooms} חדרים"


def run(scn: dict, screening: dict, instruction: str = "", tier: str = "fast",
        self_check: bool = False) -> AgentRun:
    run = run_agent("logistics", make_tools(scn), LogisticsProposal,
                    build_message(scn, screening, instruction), tier=tier,
                    check=lambda out: room_pairing_check(scn, out) + (code_check(scn, out) if self_check else []))
    run.output.summary = summary_of(run.output.model_dump())
    return run
