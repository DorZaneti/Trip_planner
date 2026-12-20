"""Structured outputs. Every agent returns one of these, never free text."""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class Note(BaseModel):
    """A tradeoff or a heads-up for Noa. Same shape as trip_plan.tradeoffs."""
    traveler_id: Optional[str] = Field(None, description="המטייל שזה נוגע לו, או null אם זה כל הקבוצה")
    issue: str = Field(description="מה לא מתקיים או מה כדאי לדעת")
    decision: str = Field(description="מה הוחלט")
    reason: str = Field(description="למה, עם מספרים מהכלים")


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
    transport: list[TransportPick] = Field(description="לכל מטייל בדיוק כרטיס הלוך אחד וחזור אחד")
    lodging: list[LodgingPick]
    notes: list[Note] = Field(default_factory=list, description="פשרות והערות לידיעת נועה")
    summary: str = Field(description="משפט אחד ליומן הריצה")


class ActivityPick(BaseModel):
    activity_id: str
    start: str = Field(description="HH:MM")
    end: str = Field(description="HH:MM")
    traveler_ids: list[str]


class DayPlan(BaseModel):
    date: str
    items: list[ActivityPick]


class ItineraryProposal(BaseModel):
    days: list[DayPlan] = Field(description="יום לכל תאריך בטיול, כולל ימי ההגעה והחזרה")
    tradeoffs: list[Note] = Field(default_factory=list)
    summary: str = Field(description="משפט אחד ליומן הריצה")


class Review(BaseModel):
    """Answer of a checker (budget or compliance)."""
    verdict: Literal["approve", "veto"]
    problems: list[str] = Field(default_factory=list, description="הפרות של אילוצים קשיחים, כפי שהכלי החזיר")
    fix_owner: Optional[Literal["logistics", "itinerary"]] = Field(None, description="מי צריך לתקן")
    suggestions: list[str] = Field(default_factory=list, description="הצעות קונקרטיות לתיקון, עם מזהים ומספרים")
    notes: list[Note] = Field(default_factory=list, description="דברים לידיעת נועה שלא מצדיקים פסילה")
    summary: str = Field(description="משפט אחד ליומן הריצה")
