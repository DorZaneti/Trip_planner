"""Edge cases: run the team on a changed copy of a scenario and save the result next to stage 4.

Run: python run_edge_case.py <name> <scenario> key=value ...
     python run_edge_case.py tight_budget s2 group_budget_ils=16000
     python run_edge_case.py shabbat s1 trip.start_date='"2027-03-13"' trip.end_date='"2027-03-17"'
     python run_edge_case.py no_stairs s1 travelers.dana.max_steps=0
Output: ../stage4-travel-agent/edge-cases/<name>_trip_plan.json, <name>_trace.json, <name>_check.txt
"""
import json
import sys
import time

from trip_team.llm import STAGE4
from trip_team.travel_agent import run_scenario
from trip_team.world import load_scenario, validator, world

sys.stdout.reconfigure(encoding="utf-8")


def main(name: str, sid: str, changes: list[str]) -> None:
    scn = load_scenario(sid)
    for c in changes:
        key, val = c.split("=", 1)
        path = key.split(".")
        if path[0] == "travelers":          # travelers.<id>.<field>
            next(t for t in scn["travelers"] if t["id"] == path[1])[path[2]] = json.loads(val)
        elif len(path) == 2:                # e.g. trip.start_date
            scn[path[0]][path[1]] = json.loads(val)
        else:
            scn[key] = json.loads(val)
    out = STAGE4 / "edge-cases"
    out.mkdir(exist_ok=True)
    t0 = time.time()
    plan, trace = run_scenario(scn)
    V = validator()
    fails, warns = V.check_trip_plan(world(), scn, plan)
    f2, w2 = V.check_trace(trace, scn, plan["status"])
    report = [f"edge case {name}: {sid} with {', '.join(changes)}",
              f"status: {plan['status']}, {len(trace)} trace steps, {time.time() - t0:.0f}s",
              f"actions: {[e['agent'] + ':' + e['action'] for e in trace]}"]
    report += [f"FAIL {x}" for x in fails + f2] + [f"warn {x}" for x in warns + w2]
    report.append("PASS" if not fails + f2 else "FAILED")
    (out / f"{name}_trip_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / f"{name}_trace.json").write_text(json.dumps(trace, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / f"{name}_check.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
