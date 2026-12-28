# Trip planning agent team

## How to run

Python 3.13, LangGraph + LangChain, Claude (Haiku first, Sonnet when the code escalates).

```
py -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env        # paste your ANTHROPIC_API_KEY into .env
python run_trip.py all        # writes ../outputs/trip_plan_sN.json + trace_sN.json
python ../../instructions_and_data/selfValidationTool/validate.py ../outputs
```

- `python run_agent_test.py <logistics|itinerary|budget|compliance>`: run one agent alone on its `stage3-agents/<agent>/test_input.json`.
- `python stage1_single_agent.py <run number> s2 s3`: the stage 1 single agent, saved to `stage1-single-agent/runs/english/run<N>_<scenario>_*`.
- `python run_eval.py <single|single_tiered|team>`, then `python run_eval.py summary`: the eval, 3 runs per scenario, saved to `eval/english/` (add `hebrew` after the command for the first eval in `eval/hebrew/`).
- `pytest`: tests for the deterministic tools, for the veto loop (`tests/test_veto_loop.py`), and for the alternatives when no plan fits, the room pairing and the placeholder-summary check (`tests/test_alternatives.py`).
- `python run_edge_case.py <name> <scenario> key=value`: run the team on a changed scenario, saved to `stage4-travel-agent/edge-cases/`.
- `python veto_loop_demo.py`: the veto loop with a deliberately broken first itinerary, no model calls, saved to `stage4-travel-agent/examples/`.
- Code map: `trip_team/graph.py` (the LangGraph orchestrator), `trip_team/travel_agent.py` (feasible / infeasible flow), `trip_team/agents/` (the four workers), `trip_team/tools.py` (deterministic checks that reuse the official validator). Prompts live in each agent's `agent.md`.
