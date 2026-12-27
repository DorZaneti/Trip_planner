"""Edge cases of the infeasible path, checked in code with no model calls."""
from trip_team import tools as T
from trip_team.graph import candidate_alternatives
from trip_team.travel_agent import destination_note
from trip_team.world import load_scenario


def _alts(scn):
    sc = T.screen_destinations(scn)
    assert not sc["any_possible"]
    return [(c["destination"], c["relaxes"]) for c in candidate_alternatives(scn, sc)]


def test_s4_alternatives_unchanged_one_constraint_first():
    alts = _alts(load_scenario("s4"))
    assert alts[:2] == [("ATH", ["everyone_travels"]), ("ETH", ["abroad_only"])]


def test_s4_tiny_budget_still_gives_two_alternatives_by_lifting_two_constraints():
    scn = load_scenario("s4")
    scn["group_budget_ils"] = 8000
    alts = _alts(scn)
    assert len(alts) >= 2
    assert alts[0] == ("LON", ["budget"])
    assert any(len(r) == 2 for _, r in alts)


def test_shabbat_dates_give_no_alternative_but_nearby_dates():
    scn = load_scenario("s1")
    scn["trip"]["start_date"], scn["trip"]["end_date"] = "2027-03-13", "2027-03-17"
    assert _alts(scn) == []
    assert T.nearby_dates_that_work(scn)


def test_no_step_free_hotel_has_a_reason_in_the_note():
    scn = load_scenario("s1")
    next(t for t in scn["travelers"] if t["id"] == "dana")["max_steps"] = 0
    sc = T.screen_destinations(scn)
    note = destination_note(scn, sc, "ETH", 20000, [])["reason"]
    assert "לונדון נפסלה: אין בה מלון" in note and "דנה" in note


def test_quiet_traveler_does_not_share_a_room_with_nightlife():
    from trip_team.agents.logistics import room_pairing_check
    from trip_team.schemas import LogisticsProposal
    scn = load_scenario("s2")
    def prop(rooms):
        return LogisticsProposal(destination="ETH", transport=[], summary="", lodging=[{
            "hotel_id": "H-ETH-1", "check_in": "2027-03-11", "check_out": "2027-03-15",
            "rooms": [{"room_type": "double" if len(r) == 2 else "single", "traveler_ids": r} for r in rooms]}])
    assert room_pairing_check(scn, prop([["noa", "itai"], ["ran", "yael"], ["dana"]]))
    assert not room_pairing_check(scn, prop([["noa", "dana"], ["ran", "yael"], ["itai"]]))


def test_placeholder_summary_is_rejected():
    from types import SimpleNamespace
    from trip_team.llm import summary_problems
    assert summary_problems(SimpleNamespace(summary="x"))
    assert summary_problems(SimpleNamespace(summary="..."))
    assert summary_problems(SimpleNamespace(summary=" "))
    assert not summary_problems(SimpleNamespace(summary="כל הכללים מתקיימים, מאשר"))
    assert not summary_problems(SimpleNamespace(notes=[]))
