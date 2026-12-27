# Trip Planner: an agent team that plans a group trip

**What we built:** a team of 5 agents that plans a 5-day trip for 5 travelers. A travel agent (the manager) splits the work between four agents: logistics, itinerary, budget and compliance. The two checkers may veto a hard-constraint violation, and the proposal then goes back for a fix, for up to 3 rounds. When more than one destination meets every constraint, the team also builds a plan for the second one (`other_options`), so Noa can compare prices. When no plan can meet every constraint, the team builds at least 2 full alternatives and asks Noa what to give up. The only case with no alternatives is when there is no transport on the trip dates; Noa then gets nearby dates that work.

**Tools and model:** Python 3.13 with LangGraph (the travel agent's graph) and LangChain (`create_agent` for each agent, with Pydantic structured output). The model is Claude in a tiered setup: every agent starts on Haiku, and the code moves to Sonnet only when the output is broken, when an agent's summary for the trace is empty or a placeholder, when the same agent was vetoed twice, or when an infeasible decision has to be written for Noa. Every check that code can do is done in code, with the official validator.

**How to run:**
```
cd your_solution/yourProjectCode
pip install -r requirements.txt        # then copy .env.example to .env with your ANTHROPIC_API_KEY
python run_trip.py all                 # writes your_solution/outputs/
python ../../instructions_and_data/selfValidationTool/validate.py ../outputs
```
More detail, including running a single agent: [`your_solution/yourProjectCode/README.md`](your_solution/yourProjectCode/README.md).

## Language
The documentation and the team's prompts are in English. Everything the agents write for Noa (the tradeoffs, the question and the log summaries) is in Hebrew, as the course's output format asks, and so are the outputs. The stage 1 prompt is in English too: it was first run in Hebrew, then translated and run again, and the failure log quotes the English runs. The original Hebrew prompt, runs and failure log are kept next to them.

## Eval results
The eval ran twice, 3 runs per scenario each time: first with Hebrew prompts (Dec 22) and again with all prompts in English (Dec 27). With English prompts the team passed the official validator in 12 of 12 runs, a single agent with a tiered model in 9 of 12, and the stage 1 single agent in 4 of 12 (with Hebrew prompts: 12, 7 and 3). The team cost $0.075 per run against $0.087 for the tiered single agent, so per valid plan it is cheaper ($0.075 vs $0.115). The tiered single agent failed only s4, where it has to build full alternatives. With 3 runs per scenario, a difference of one or two runs can be chance. Full table and conclusion: [`your_solution/eval/README.md`](your_solution/eval/README.md).

## Where things are
| Stage | Folder |
|---|---|
| 1. Single agent and failure log | [`your_solution/stage1-single-agent/`](your_solution/stage1-single-agent/) |
| 2. Team design | [`your_solution/stage2-team-design/`](your_solution/stage2-team-design/) |
| 3. Each agent and its test | [`your_solution/stage3-agents/`](your_solution/stage3-agents/) |
| 4. Travel agent, flow and rules | [`your_solution/stage4-travel-agent/`](your_solution/stage4-travel-agent/) |
| Outputs for the four scenarios | [`your_solution/outputs/`](your_solution/outputs/) |
| Eval: the team vs the single agent, 3 runs per scenario | [`your_solution/eval/`](your_solution/eval/) |

---
The challenge materials (`instructions_and_data/`) belong to Place IL. © Place IL
