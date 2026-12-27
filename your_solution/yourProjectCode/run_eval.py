"""Small eval: the team vs the stage 1 single agent, 3 runs per scenario each.

Run: python run_eval.py team [set]      (or: single, single_tiered, summary)
`set` is the folder under ../eval/: "english" (default, today's English prompts) or "hebrew"
(the first eval, Dec 22, with the Hebrew prompts; kept as it was, rerunning it skips every saved run).
Results: ../eval/<set>/runs/<system>_<scenario>_<n>.json, then ../eval/<set>/results.json and table.md
Nothing here writes to ../outputs/ or ../stage1-single-agent/runs/.
"""
import json
import sys
import time

from langchain_core.callbacks import get_usage_metadata_callback

from trip_team.world import REPO_ROOT, all_scenario_ids, load_scenario, validator, world

sys.stdout.reconfigure(encoding="utf-8")
EVAL = REPO_ROOT / "your_solution" / "eval" / (sys.argv[2] if len(sys.argv) > 2 else "english")
RUNS = EVAL / "runs"
N = 3
# USD per million tokens (input, output), platform.claude.com/docs/en/about-claude/pricing, checked 2026-12-22.
# Haiku 5.5 at the price for prompts up to 100,000 tokens; no prompt caching is used.
PRICES = {"haiku": (0.10, 0.50), "sonnet": (2.0, 10.0)}
EXPECTED = {"s1": "feasible", "s2": "feasible", "s3": "feasible", "s4": "infeasible"}


def _tokens(cb) -> dict:
    out = {"input": 0, "output": 0, "by_model": {}}
    for model, u in cb.usage_metadata.items():
        out["input"] += u.get("input_tokens", 0)
        out["output"] += u.get("output_tokens", 0)
        out["by_model"][model] = {"input": u.get("input_tokens", 0), "output": u.get("output_tokens", 0)}
    return out


def usd(rec: dict) -> float:
    total = 0.0
    for model, u in rec["tokens"]["by_model"].items():
        pin, pout = PRICES["haiku" if "haiku" in model else "sonnet"]
        total += u["input"] / 1e6 * pin + u["output"] / 1e6 * pout
    return total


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


def run_single_tiered(scn):
    """The stage 1 agent with the team's tiering: Haiku first; if the JSON is broken or the official
    checker fails the plan, one retry on Sonnet with the error list. Same prompt, no tools."""
    import os
    from langchain_anthropic import ChatAnthropic
    from stage1_single_agent import build_user_message, extract_json, prompt_text
    V = validator()
    msgs = [("system", prompt_text()), ("human", build_user_message(scn))]
    fast = ChatAnthropic(model=os.getenv("MODEL_FAST") or "claude-haiku-5-5", max_tokens=16000)
    try:
        plan = extract_json(fast.invoke(msgs).text)
        problems = V.check_trip_plan(world(), scn, plan)[0]
        if not problems:
            return plan, None
        why = "הבודק הרשמי פסל את התוכנית:\n- " + "\n- ".join(problems[:15])
    except Exception as ex:
        why = f"הפלט לא היה JSON תקין ({type(ex).__name__}). החזר JSON תקין ושלם, קצר ככל האפשר."
    strong = ChatAnthropic(model=os.getenv("MODEL_STRONG") or "claude-sonnet-5-5", max_tokens=16000)
    msgs.append(("human", "ניסיון קודם נכשל. " + why + "\nהחזר תוכנית מתוקנת מלאה."))
    return extract_json(strong.invoke(msgs).text), None


def one(system: str, sid: str, n: int) -> dict:
    scn = load_scenario(sid)
    V = validator()
    rec = {"system": system, "scenario": sid, "run": n}
    t0 = time.time()
    with get_usage_metadata_callback() as cb:
        try:
            plan, trace = {"team": run_team, "single": run_single, "single_tiered": run_single_tiered}[system](scn)
            fails, _ = V.check_trip_plan(world(), scn, plan)
            if trace is not None:
                fails += V.check_trace(trace, scn, plan.get("status"))[0]
            rec.update(ok=True, status=plan.get("status"), fails=fails, passed=not fails,
                       correct_status=plan.get("status") == EXPECTED[sid],
                       total=(plan.get("budget") or {}).get("total"),
                       vetoes=sum(e["action"] == "veto" for e in trace) if trace else None,
                       revisions=sum(e["action"] == "revise" for e in trace) if trace else None)
        except Exception as ex:   # a run that crashes or returns broken JSON counts as a fail
            rec.update(ok=False, passed=False, correct_status=False, error=f"{type(ex).__name__}: {ex}")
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
    for system in ("single", "single_tiered", "team"):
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
                "usd_per_run": round(sum(usd(r) for r in rs) / len(rs), 4),
                "usd_per_pass": round(sum(usd(r) for r in rs) / sum(r["passed"] for r in rs), 4)
                if any(r["passed"] for r in rs) else None,
                "fail_examples": [f for r in rs for f in (r.get("fails") or [r.get("error", "")])][:3],
            })
    (EVAL / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["| System | Scenario | Passed validator | Correct status | Vetoes | Trip cost (ILS, passing runs) | Avg tokens | Avg seconds | $ per run |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        name = {"single": "Single agent", "single_tiered": "Tiered single agent", "team": "Team"}[r["system"]]
        lines.append(f"| {name} | {r['scenario']} | {r['passed']}/{r['runs']} | {r['correct_status']}/{r['runs']} | "
                     f"{'-' if r['vetoes'] is None else r['vetoes']} | {r['cost_range']} | {r['avg_tokens']:,} | {r['avg_seconds']} | "
                     f"{r['usd_per_run']:.3f} |")
    recs_by = {}
    for r in recs:
        recs_by.setdefault(r["system"], []).append(r)
    lines += ["", "| System | Passed | $ for all 12 runs | $ per run | $ per passing run |", "|---|---|---|---|---|"]
    for system in ("single", "single_tiered", "team"):
        rs = recs_by.get(system, [])
        if not rs:
            continue
        name = {"single": "Single agent", "single_tiered": "Tiered single agent", "team": "Team"}[system]
        tot, ok = sum(usd(r) for r in rs), sum(r["passed"] for r in rs)
        lines.append(f"| {name} | {ok}/{len(rs)} | {tot:.2f} | {tot / len(rs):.3f} | {tot / ok:.3f} |" if ok else
                     f"| {name} | 0/{len(rs)} | {tot:.2f} | {tot / len(rs):.3f} | - |")
    (EVAL / "table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    for r in rows:
        if r["passed"] < r["runs"]:
            print(r["system"], r["scenario"], "fails:", r["fail_examples"])


if __name__ == "__main__":
    summary() if sys.argv[1] == "summary" else main(sys.argv[1])
