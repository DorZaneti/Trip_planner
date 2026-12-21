"""The veto loop, end to end through the real graph, with scripted workers and no model calls."""
from trip_team.tools import evaluate_plan
from trip_team.world import load_scenario
from veto_loop_demo import run_demo


def test_broken_itinerary_is_vetoed_revised_and_approved():
    st = run_demo()
    steps = [(e["round"], e["agent"], e["action"]) for e in st["trace"]]
    assert (1, "compliance", "veto") in steps          # the broken proposal is caught
    assert (2, "travel_agent", "revise") in steps      # and sent back
    assert (2, "itinerary", "revise") in steps         # to the agent that owns it
    assert (2, "compliance", "approve") in steps
    assert steps[-1] == (2, "travel_agent", "approve")
    veto = next(e for e in st["trace"] if e["action"] == "veto")
    assert veto["fix_owner"] == "itinerary"
    assert any(p.startswith("steps:") for p in veto["problems"])
    assert st["status"] == "approved"
    assert evaluate_plan(load_scenario("s2"), st["plan"])["problems"] == []
