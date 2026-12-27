"""Stage 1: one agent, one prompt, no tools. We want to see where it breaks.

Run: python stage1_single_agent.py <run number> s2 s3
Writes the raw reply, the parsed plan and the official checker's verdict to
your_solution/stage1-single-agent/runs/english/run<N>_<scenario>_*.
The original Hebrew runs (prompt-hebrew-original.md) are in runs/ and are never overwritten.
"""
import json
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic

from trip_team.tools import evaluate_plan
from trip_team.world import DATA_DIR, REPO_ROOT, load_scenario, validator, world

load_dotenv(Path(__file__).with_name(".env"))
sys.stdout.reconfigure(encoding="utf-8")

STAGE1 = REPO_ROOT / "your_solution" / "stage1-single-agent"
RUNS = STAGE1 / "runs" / "english"
FORMAT_DIR = REPO_ROOT / "instructions_and_data" / "output-format"


def prompt_text() -> str:
    """The system prompt lives in prompt.md between the two ``` fences, so the doc and the run never drift."""
    md = (STAGE1 / "prompt.md").read_text(encoding="utf-8")
    return re.search(r"```text\r?\n(.*?)\r?\n```", md, re.S).group(1)


def build_user_message(scn: dict) -> str:
    files = {name: (DATA_DIR / name).read_text(encoding="utf-8")
             for name in ("rules.json", "transport.json", "hotels.json", "activities.json")}
    example = (FORMAT_DIR / "example_trip_plan.json").read_text(encoding="utf-8")
    parts = [f"### {n}\n{c}" for n, c in files.items()]
    parts.append(f"### example_trip_plan.json (format only, a different scenario)\n{example}")
    parts.append(f"### The scenario\n{json.dumps(scn, ensure_ascii=False, indent=2)}")
    return "\n\n".join(parts)


def extract_json(text: str) -> dict:
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    raw = m.group(1) if m else text[text.find("{"): text.rfind("}") + 1]
    return json.loads(raw)


def run(sid: str, model: str, n: int = 1) -> None:
    scn = load_scenario(sid)
    llm = ChatAnthropic(model=model, max_tokens=16000)
    msg = llm.invoke([("system", prompt_text()), ("human", build_user_message(scn))])
    reply = msg.text
    meta = msg.response_metadata
    print(sid, "stop_reason:", meta.get("stop_reason"), "usage:", msg.usage_metadata)
    RUNS.mkdir(parents=True, exist_ok=True)
    (RUNS / f"run{n}_{sid}_raw.md").write_text(reply, encoding="utf-8")
    try:
        plan = extract_json(reply)
    except Exception as ex:  # a broken JSON is itself a failure worth logging
        (RUNS / f"run{n}_{sid}_check.txt").write_text(f"JSON parse error: {ex}\n", encoding="utf-8")
        print(sid, "JSON parse error:", ex)
        return
    (RUNS / f"run{n}_{sid}_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [f"model: {model}", f"status: {plan.get('status')}", f"destination: {plan.get('destination')}",
             f"claimed total: {(plan.get('budget') or {}).get('total')}"]
    if plan.get("status") == "feasible":
        ev = evaluate_plan(scn, plan)
        lines.append(f"computed total: {(ev['computed'] or {}).get('total')}")
        lines += ["FAIL " + p for p in ev["problems"]] + ["WISH " + w for w in ev["wishes"]]
    else:  # infeasible (or a bad status): the official structural checks
        fails, _ = validator().check_trip_plan(world(), scn, plan)
        lines += ["FAIL " + f for f in fails]
    (RUNS / f"run{n}_{sid}_check.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    model = os.getenv("MODEL_FAST", "claude-haiku-5-5")
    n = int(sys.argv[1])
    for sid in sys.argv[2:] or ["s2", "s3"]:
        print(f"=== run {n}: {sid} ===")
        run(sid, model, n)
