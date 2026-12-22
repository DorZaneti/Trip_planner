"""Small eval: the team vs the stage 1 single agent, 3 runs per scenario each.

Run: python run_eval.py team      (or: single, or: summary)
Results: ../eval/runs/<system>_<scenario>_<n>.json, then ../eval/results.json and ../eval/README.md
Nothing here writes to ../outputs/ or ../stage1-single-agent/runs/.
"""
import json
import sys
import time
import traceback

from langchain_core.callbacks import get_usage_metadata_callback

from trip_team.world import REPO_ROOT, all_scenario_ids, load_scenario, validator, world

sys.stdout.reconfigure(encoding="utf-8")
EVAL = REPO_ROOT / "your_solution" / "eval"
RUNS = EVAL / "runs"
N = 3
EXPECTED = {"s1": "feasible", "s2": "feasible", "s3": "feasible", "s4": "infeasible"}


def _tokens(cb) -> dict:
    out = {"input": 0, "output": 0, "by_model": {}}
    for model, u in cb.usage_metadata.items():
        out["input"] += u.get("input_tokens", 0)
        out["output"] += u.get("output_tokens", 0)
        out["by_model"][model] = {"input": u.get("input_tokens", 0), "output": u.get("output_tokens", 0)}
    return out


def run_team(scn):
    from trip_team.travel_agent import run_scenario
    plan, trace = run_scenario(scn, log=lambda *_: None)
    return plan, trace


def run_single(scn):
    import os
    from langchain_anthropic import ChatAnthropic
    from stage1_single_agent import build_user_message, extract_json, prompt_text
    llm = ChatAnthropic(model=os.getenv("MODEL_FAST") or "claude-haiku-5-5", max_tokens=16000)
    msg = llm.invoke([("system", prompt_text()), ("human", build_user_message(scn))])
    return extract_json(msg.text), None


def one(system: str, sid: str, n: int) -> dict:
    scn = load_scenario(sid)
    V = validator()
    rec = {"system": system, "scenario": sid, "run": n}
    t0 = time.time()
    with get_usage_metadata_callback() as cb:
        try:
            plan, trace = (run_team if system == "team" else run_single)(scn)
            fails, _ = V.check_trip_plan(world(), scn, plan)
            if trace is not None:
                fails += V.check_trace(trace, scn, plan.get("status"))[0]
            rec.update(ok=True, status=plan.get("status"), fails=fails, passed=not fails,
                       correct_status=plan.get("status") == EXPECTED[sid],
                       total=(plan.get("budget") or {}).get("total"),
                       vetoes=sum(e["action"] == "veto" for e in trace) if trace else None,
                       revisions=sum(e["action"] == "revise" for e in trace) if trace else None)
        except Exception as ex:   # a run that crashes or returns broken JSON counts as a fail
            rec.update(ok=False, passed=False, correct_status=False, error=f"{type(ex).__name__}: {ex}",
                       tb=traceback.format_exc()[-1500:])
        rec["tokens"] = _tokens(cb)
    rec["seconds"] = round(time.time() - t0, 1)
    return rec


def main(system: str) -> None:
    RUNS.mkdir(parents=True, exist_ok=True)
    for sid in all_scenario_ids():
        for n in range(1, N + 1):
            path = RUNS / f"{system}_{sid}_{n}.json"
            if path.exists():
                continue
            rec = one(system, sid, n)
            path.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
            print(system, sid, n, "PASS" if rec["passed"] else "FAIL", rec.get("status"), rec.get("total"),
                  rec["tokens"]["input"] + rec["tokens"]["output"], f"{rec['seconds']}s", flush=True)


def summary() -> None:
    recs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(RUNS.glob("*.json"))]
    rows = []
    for system in ("single", "team"):
        for sid in all_scenario_ids():
            rs = [r for r in recs if r["system"] == system and r["scenario"] == sid]
            if not rs:
                continue
            totals = [r["total"] for r in rs if r.get("passed") and r.get("total")]
            rows.append({
                "system": system, "scenario": sid, "runs": len(rs),
                "passed": sum(r["passed"] for r in rs),
                "correct_status": sum(r["correct_status"] for r in rs),
                "vetoes": sum(r.get("vetoes") or 0 for r in rs) if system == "team" else None,
                "cost_range": f"{min(totals):,}-{max(totals):,}" if totals else "-",
                "avg_tokens": round(sum(r["tokens"]["input"] + r["tokens"]["output"] for r in rs) / len(rs)),
                "avg_seconds": round(sum(r["seconds"] for r in rs) / len(rs)),
                "fail_examples": [f for r in rs for f in (r.get("fails") or [r.get("error", "")])][:3],
            })
    (EVAL / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["| מערכת | תרחיש | עברו את הבודק | סטטוס נכון | פסילות | עלות הטיול (₪, בריצות שעברו) | טוקנים בממוצע | שניות בממוצע |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        name = "סוכן יחיד" if r["system"] == "single" else "צוות"
        lines.append(f"| {name} | {r['scenario']} | {r['passed']}/{r['runs']} | {r['correct_status']}/{r['runs']} | "
                     f"{'-' if r['vetoes'] is None else r['vetoes']} | {r['cost_range']} | {r['avg_tokens']:,} | {r['avg_seconds']} |")
    (EVAL / "table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    for r in rows:
        if r["passed"] < r["runs"]:
            print(r["system"], r["scenario"], "fails:", r["fail_examples"])


if __name__ == "__main__":
    summary() if sys.argv[1] == "summary" else main(sys.argv[1])
