"""Tiered model calls: start on the fast model, move to the strong one only when code says so.

The escalation decision is made here, in code, never by a model:
  - the fast model's output did not parse into the agent's schema  -> retry on strong
  - the output's summary is empty or a placeholder (it goes into the trace) -> retry on strong
  - the caller asks for strong (repeated veto, infeasible decision) -> strong from the start
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Callable

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.structured_output import ProviderStrategy
from langchain_anthropic import ChatAnthropic
from pydantic import BaseModel

from .world import REPO_ROOT

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

STAGE3 = REPO_ROOT / "your_solution" / "stage3-agents"
STAGE4 = REPO_ROOT / "your_solution" / "stage4-travel-agent"
TIERS = {"fast": os.getenv("MODEL_FAST") or "claude-haiku-5-5",
         "strong": os.getenv("MODEL_STRONG") or "claude-sonnet-5-5"}


def load_prompt(agent_name: str, block: int = 0) -> str:
    """The prompt lives in stage3-agents/<agent>/agent.md, in the ```text block, so doc and code never drift."""
    path = STAGE4 / "travel-agent.md" if agent_name == "travel_agent" else STAGE3 / agent_name / "agent.md"
    md = path.read_text(encoding="utf-8")
    blocks = re.findall(r"```text\r?\n(.*?)\r?\n```", md, re.S)
    if len(blocks) <= block:
        raise ValueError(f"no ```text prompt block #{block} for {agent_name}")
    return blocks[block]


class AgentRun:
    """Result of one agent call, with what it cost and whether it escalated."""

    def __init__(self, output: BaseModel, tier: str, escalated: bool, reason: str = ""):
        self.output, self.tier, self.escalated, self.reason = output, tier, escalated, reason


def _call(tier: str, prompt: str, tools: list, schema: type[BaseModel], message: str) -> BaseModel:
    model = ChatAnthropic(model=TIERS[tier], max_tokens=16000)
    agent = create_agent(model, tools=tools, system_prompt=prompt,
                         response_format=ProviderStrategy(schema))
    result = agent.invoke({"messages": [("user", message)]}, {"recursion_limit": 40})
    out = result.get("structured_response")
    if out is None:
        raise ValueError("agent finished without a structured response")
    return out


def summary_problems(out: BaseModel) -> list[str]:
    """The summary is written to the trace, so a blank or placeholder one ("x", "...") is not accepted:
    it needs at least two words of two or more letters."""
    summary = getattr(out, "summary", None)
    if summary is None:
        return []
    if len(re.findall(r"[^\W\d_]{2,}", summary)) < 2:
        return [f"summary {summary!r} is empty or a placeholder: write one real sentence about what you decided"]
    return []


def run_agent(agent_name: str, tools: list, schema: type[BaseModel], message: str,
              tier: str = "fast", check: Callable[[BaseModel], list[str]] | None = None,
              prompt_block: int = 0) -> AgentRun:
    """Runs one agent. `check` is a code-side sanity check (e.g. unknown ids); failing it escalates once."""
    prompt = load_prompt(agent_name, prompt_block)
    try:
        out = _call(tier, prompt, tools, schema, message)
        problems = summary_problems(out) + (check(out) if check else [])
        if not problems or tier == "strong":
            return AgentRun(out, tier, False)
        reason = "code check failed: " + "; ".join(problems[:3])
    except Exception as ex:  # parse failure, truncated output, tool loop
        if tier == "strong":
            raise
        reason = f"fast model failed: {type(ex).__name__}: {str(ex)[:200]}"
    out = _call("strong", prompt, tools, schema,
                message + "\n\nThe previous attempt failed: " + reason + "\nFix this.")
    return AgentRun(out, "strong", True, reason)
