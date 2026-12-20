"""Assembling a trip_plan from the agents' parts. Pure code: documents and budget are never guessed."""
from __future__ import annotations

from . import tools as T
from .schemas import ItineraryProposal, LogisticsProposal


def plan_from_parts(scn: dict, logistics: LogisticsProposal | dict,
                    itinerary: ItineraryProposal | dict | None, traveler_ids: list[str] | None = None) -> dict:
    lg = logistics.model_dump() if hasattr(logistics, "model_dump") else dict(logistics)
    it = itinerary.model_dump() if hasattr(itinerary, "model_dump") else (itinerary or {})
    ids = traveler_ids or [t["id"] for t in scn["travelers"]]
    plan = {
        "scenario_id": scn["scenario_id"],
        "status": "feasible",
        "destination": lg["destination"],
        "transport": lg["transport"],
        "lodging": lg["lodging"],
        "days": it.get("days", []),
        "documents": [{"doc_id": d["doc_id"], "traveler_ids": d["traveler_ids"]}
                      for d in T.required_documents(lg["destination"], ids)["documents"]],
        "tradeoffs": [n for n in lg.get("notes", []) + it.get("tradeoffs", [])],
    }
    if traveler_ids:
        plan["traveler_ids"] = ids
    costs = T.evaluate_plan(scn, plan)["computed"]
    plan["budget"] = {"total": costs["total"], "by_category": costs["by_category"]} if costs else {"total": 0}
    return plan
