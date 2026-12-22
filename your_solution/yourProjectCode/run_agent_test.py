"""Stage 3: run one agent alone on its stage3-agents/<agent>/test_input.json and save test_output.json.

Run: python run_agent_test.py logistics

The input is self-contained: "scenario" holds only the scenario fields this agent needs, copied
from instructions_and_data/scenarios/s2.json, and the ids come from the data files.
"""
import json
import sys
import time

from trip_team.llm import STAGE3
from trip_team.world import scenario_from_test_input

sys.stdout.reconfigure(encoding="utf-8")


def main(agent: str) -> None:
    folder = STAGE3 / agent
    inp = json.loads((folder / "test_input.json").read_text(encoding="utf-8"))
    scn = scenario_from_test_input(inp["scenario"])
    t0 = time.time()
    if agent == "logistics":
        from trip_team.agents import logistics
        from trip_team.tools import screen_destinations
        run = logistics.run(scn, screen_destinations(scn), inp.get("instruction", ""), self_check=True)
        extra = {"code_check": logistics.code_check(scn, run.output)}
    elif agent == "itinerary":
        from trip_team.agents import itinerary
        run = itinerary.run(scn, inp["logistics"], inp.get("instruction", ""), self_check=True)
        extra = {"code_check": itinerary.code_check(scn, inp["logistics"], run.output)}
    elif agent in ("budget", "compliance"):
        mod = __import__(f"trip_team.agents.{agent}", fromlist=["run"])
        run = mod.run(scn, inp["plan"])
        extra = {}
    else:
        raise SystemExit(f"unknown agent {agent}")
    out = {"agent": agent, "model_tier": run.tier, "escalated": run.escalated,
           "escalation_reason": run.reason, "seconds": round(time.time() - t0, 1),
           "output": run.output.model_dump(), **extra}
    (folder / "test_output.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1)[:3000])


if __name__ == "__main__":
    main(sys.argv[1])
