"""Stage 4: run the whole team on scenarios and write outputs/trip_plan_<id>.json + trace_<id>.json.

Run:  python run_trip.py s1 s2      (or: python run_trip.py all)
Then: python ../../instructions_and_data/selfValidationTool/validate.py ../outputs
"""
import json
import sys
import time

from trip_team.travel_agent import run_scenario
from trip_team.world import OUTPUT_DIR, all_scenario_ids, load_scenario, validator, world

sys.stdout.reconfigure(encoding="utf-8")


def main(ids: list[str]) -> None:
    V = validator()
    for sid in ids:
        t0 = time.time()
        scn = load_scenario(sid)
        plan, trace = run_scenario(scn)
        (OUTPUT_DIR / f"trip_plan_{sid}.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2),
                                                         encoding="utf-8")
        (OUTPUT_DIR / f"trace_{sid}.json").write_text(json.dumps(trace, ensure_ascii=False, indent=2),
                                                     encoding="utf-8")
        fails, warns = V.check_trip_plan(world(), scn, plan)
        f2, w2 = V.check_trace(trace, scn, plan["status"])
        print(f"== {sid}: {plan['status']} in {time.time() - t0:.0f}s, {len(trace)} trace steps, "
              f"{len(fails + f2)} fails, {len(warns + w2)} warnings")
        for x in fails + f2:
            print("  FAIL", x)
        for x in warns + w2:
            print("  warn", x)


if __name__ == "__main__":
    args = sys.argv[1:] or ["all"]
    main(all_scenario_ids() if args == ["all"] else args)
