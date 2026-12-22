"""Shows the veto loop working, without calling any model.

The real graph runs, with the real code checks of the budget and compliance agents. Only the
workers' answers are scripted: the itinerary's FIRST proposal is broken on purpose (jeep tour on
Shabbat, Dana in the 40-step underwater observatory, an overlap), and its second proposal is the
one the real itinerary agent produced in stage 3. The checkers' models are replaced by an empty
answer, so the veto comes only from the code check.

Run: python veto_loop_demo.py   -> writes ../stage4-travel-agent/examples/veto_loop_trace.json
"""
import json
import sys
from unittest import mock

from trip_team import graph
from trip_team.llm import STAGE3, STAGE4, AgentRun
from trip_team.schemas import ItineraryProposal, LogisticsProposal, Review
from trip_team.world import load_scenario

NOTE = ("דוגמה מבוימת: ההצעה הראשונה של סוכן המסלול הוכנסה בכוונה עם 3 הפרות, כדי להראות את לולאת הפסילה. "
        "הבדיקות של התקציב והכללים והגרף עצמו אמיתיים.")


def _load(agent, name):
    return json.loads((STAGE3 / agent / name).read_text(encoding="utf-8"))


def run_demo() -> dict:
    scn = load_scenario("s2")
    lg = _load("itinerary", "test_input.json")["logistics"]
    broken_days = _load("compliance", "test_input.json")["plan"]["days"]
    good = _load("itinerary", "test_output.json")["output"]
    answers = iter([
        ItineraryProposal(days=broken_days, tradeoffs=[], summary="כולל ג'יפים בשבת והמצפה התת-ימי לדנה"),
        ItineraryProposal(**{**good, "summary": "מוריד את הג'יפים מהשבת, ובמקום המצפה לדנה: ספא"}),
    ])

    def fake_logistics(scn, screening, instruction="", tier="fast", **_):
        return AgentRun(LogisticsProposal(**lg, summary=graph.logistics.summary_of(lg)), tier, False)

    def fake_itinerary(scn, logistics, instruction="", tier="fast", **_):
        return AgentRun(next(answers), tier, False)

    def fake_checker_model(name, tools, schema, message, tier="fast", **_):
        return AgentRun(Review(verdict="approve", summary=""), tier, False)

    with mock.patch.object(graph.logistics, "run", fake_logistics), \
            mock.patch.object(graph.itinerary, "run", fake_itinerary), \
            mock.patch("trip_team.agents.checkers.run_agent", fake_checker_model):
        return graph.plan_with_team(scn)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    st = run_demo()
    trace = [{"step": n, **e} for n, e in enumerate(st["trace"], 1)]
    out = STAGE4 / "examples"
    out.mkdir(exist_ok=True)
    (out / "veto_loop_trace.json").write_text(
        json.dumps({"note": NOTE, "status": st["status"], "trace": trace}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    for e in trace:
        print(e["step"], e["round"], e["agent"], e["action"], e["summary"][:90])
