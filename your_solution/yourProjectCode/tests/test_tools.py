"""The deterministic tools must agree with the data and with the official validator."""
import pytest

from trip_team.tools import (check_activity_slot, check_passports, compute_costs, evaluate_plan,
                             list_activities, list_hotels, list_transport, required_documents,
                             screen_destinations, trip_days)
from trip_team.world import load_scenario

ALL = ["noa", "dana", "itai", "ran", "yael"]


@pytest.fixture
def s1():
    return load_scenario("s1")


def eth_plan(scn, **over):
    plan = {
        "scenario_id": scn["scenario_id"], "status": "feasible", "destination": "ETH",
        "transport": [{"transport_id": "T-ETH-F1", "date": "2027-03-07", "traveler_ids": ALL},
                      {"transport_id": "T-ETH-R2", "date": "2027-03-11", "traveler_ids": ALL}],
        "lodging": [{"hotel_id": "H-ETH-1", "check_in": "2027-03-07", "check_out": "2027-03-11",
                     "rooms": [{"room_type": "double", "traveler_ids": ["noa", "dana"]},
                               {"room_type": "double", "traveler_ids": ["itai", "yael"]},
                               {"room_type": "single", "traveler_ids": ["ran"]}]}],
        "days": [], "documents": [], "budget": {"total": 12400}, "tradeoffs": [],
    }
    plan.update(over)
    return plan


def test_trip_days_s2_includes_shabbat():
    days = trip_days(load_scenario("s2"))
    assert [d["dow"] for d in days] == ["thu", "fri", "sat", "sun", "mon"]


@pytest.mark.parametrize("sid", ["s1", "s2", "s3", "s4"])
def test_yael_cannot_enter_athens(sid):
    assert check_passports(load_scenario(sid), "ATH")["blocked"] == ["yael"]


def test_london_and_eilat_passports_ok(s1):
    assert check_passports(s1, "LON")["blocked"] == []
    assert check_passports(s1, "ETH")["rule"] is None


def test_london_needs_eta_for_everyone():
    docs = required_documents("LON", ALL)
    assert docs["documents"][0]["doc_id"] == "DOC-UK-ETA"
    assert docs["total_fee"] == 375


def test_no_shabbat_transport():
    # s2 starts Thursday, so all outbound runs; the Friday-only issue does not apply,
    # but no transport may be listed for a Saturday date.
    tr = list_transport(load_scenario("s2"), "ETH")
    assert all(t["date"] != "2027-03-13" for t in tr["outbound"] + tr["return"])


def test_eth_evening_flight_not_on_friday():
    scn = load_scenario("s1")
    scn = {**scn, "trip": {**scn["trip"], "start_date": "2027-03-12", "end_date": "2027-03-16"}}
    ids = [t["transport_id"] for t in list_transport(scn, "ETH")["outbound"]]
    assert "T-ETH-F2" not in ids and "T-ETH-F1" in ids


def test_dana_blocked_from_stair_hotels(s1):
    hotels = {h["hotel_id"]: h for h in list_hotels(s1, "ATH")["hotels"]}
    assert hotels["H-ATH-1"]["blocked_by_steps"] == ["dana"]
    assert hotels["H-ATH-2"]["blocked_by_steps"] == []


def test_saturday_activities_are_open_on_saturday():
    acts = list_activities(load_scenario("s2"), "ETH", "2027-03-13")["activities"]
    ids = {a["activity_id"] for a in acts}
    assert "A-ETH-01" in ids          # snorkeling is open on Saturday
    assert "A-ETH-02" not in ids      # jeep tour is not


def test_activity_slot_respects_friday_hours(s1):
    # jeep tour closes 14:00 on Friday; 08:00-13:00 fits, 09:00-14:30 does not
    scn = {**s1, "trip": {**s1["trip"], "start_date": "2027-03-08", "end_date": "2027-03-12"}}
    assert check_activity_slot(scn, "A-ETH-02", "2027-03-12", "08:00", "13:00", ["noa"])["ok"]
    assert not check_activity_slot(scn, "A-ETH-02", "2027-03-12", "09:00", "14:30", ["noa"])["ok"]


def test_activity_slot_blocks_dana_on_stairs(s1):
    r = check_activity_slot(s1, "A-ETH-03", "2027-03-08", "09:00", "11:00", ["dana"])
    assert not r["ok"] and r["problems"][0].startswith("steps:")


def test_valid_eth_plan_passes_official_checks(s1):
    ev = evaluate_plan(s1, eth_plan(s1))
    assert ev["ok"], ev["problems"]
    assert ev["computed"]["total"] == 12400
    assert ev["wishes"]  # no nature / nightlife -> warnings the itinerary must answer


def test_problems_are_routed_to_owner(s1):
    plan = eth_plan(s1)
    plan["lodging"][0]["hotel_id"] = "H-ETH-3"  # 24 steps -> Dana
    ev = evaluate_plan(s1, plan)
    assert "compliance" in ev["by_owner"]


def test_costs_flag_personal_cap():
    s2 = load_scenario("s2")
    plan = eth_plan(s2, transport=[
        {"transport_id": "T-ETH-F1", "date": "2027-03-11", "traveler_ids": ALL},
        {"transport_id": "T-ETH-R2", "date": "2027-03-15", "traveler_ids": ALL}])
    for lo in plan["lodging"]:
        lo["check_in"], lo["check_out"] = "2027-03-11", "2027-03-15"
    c = compute_costs(s2, plan)
    assert c["per_traveler"]["ran"] == 560 + 2400
    assert c["personal_over_cap"] == []   # 2960 <= 3200


def test_screening_matches_expected_outcomes():
    expected = {
        "s1": {"ETH": True, "ATH": False, "LON": True},
        "s2": {"ETH": True, "ATH": False, "LON": False},
        "s3": {"ETH": True, "ATH": False, "LON": True},
        "s4": {"ETH": False, "ATH": False, "LON": False},
    }
    for sid, exp in expected.items():
        got = {d["destination"]: d["possible"] for d in screen_destinations(load_scenario(sid))["destinations"]}
        assert got == exp, sid
    assert not screen_destinations(load_scenario("s4"))["any_possible"]


def test_room_swap_fix_comes_first_for_ran_in_single():
    import json
    from trip_team.agents.checkers import room_swap_fixes
    from trip_team.llm import STAGE3
    inp = json.loads((STAGE3 / "budget" / "test_input.json").read_text(encoding="utf-8"))
    fixes = room_swap_fixes(load_scenario("s2"), inp["plan"])
    assert fixes and fixes[0]["traveler_id"] == "ran"
    assert fixes[0]["new_cost"] <= 3200
