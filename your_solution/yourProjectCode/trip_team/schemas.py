"""Structured outputs. Every agent returns one of these, never free text."""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class Note(BaseModel):
    """A tradeoff or a heads-up for Noa. Same shape as trip_plan.tradeoffs."""
    traveler_id: Optional[str] = Field(None, description="The traveler this is about, or null for the whole group")
    issue: str = Field(description="What does not hold, or what is worth knowing (Hebrew)")
    decision: str = Field(description="What was decided (Hebrew)")
    reason: str = Field(description="Why, with numbers from the tools (Hebrew)")


class TransportPick(BaseModel):
    transport_id: str
    date: str = Field(description="YYYY-MM-DD")
    traveler_ids: list[str]


class RoomPick(BaseModel):
    room_type: Literal["single", "double"]
    traveler_ids: list[str]


class LodgingPick(BaseModel):
    hotel_id: str
    check_in: str
    check_out: str
    rooms: list[RoomPick]


class LogisticsProposal(BaseModel):
    destination: Literal["ETH", "ATH", "LON"]
    transport: list[TransportPick] = Field(description="Exactly one outbound and one return ticket for every traveler")
    lodging: list[LodgingPick]
    notes: list[Note] = Field(default_factory=list, description="Tradeoffs and notes for Noa (Hebrew)")
    summary: str = Field(description="One sentence for the run log (Hebrew)")


class ActivityPick(BaseModel):
    activity_id: str
    start: str = Field(description="HH:MM")
    end: str = Field(description="HH:MM")
    traveler_ids: list[str]


class DayPlan(BaseModel):
    date: str
    items: list[ActivityPick]


class ItineraryProposal(BaseModel):
    days: list[DayPlan] = Field(description="One day for every date of the trip, including the arrival and return days")
    tradeoffs: list[Note] = Field(default_factory=list)
    summary: str = Field(description="One sentence for the run log (Hebrew)")


class Review(BaseModel):
    """Answer of a checker (budget or compliance)."""
    verdict: Literal["approve", "veto"]
    problems: list[str] = Field(default_factory=list, description="Hard constraint violations, as the tool returned them")
    fix_owner: Optional[Literal["logistics", "itinerary"]] = Field(None, description="Who needs to fix it")
    suggestions: list[str] = Field(default_factory=list, description="Concrete fixes, with ids and numbers (Hebrew)")
    notes: list[Note] = Field(default_factory=list, description="Things for Noa to know that do not justify a veto (Hebrew)")
    summary: str = Field(description="One sentence for the run log (Hebrew)")
