# Trip Planner: an agent team that plans a group trip

**What we built:** a team of 5 agents that plans a 5-day trip for 5 travelers. A travel agent (the manager) splits the work between four agents: logistics, itinerary, budget and compliance. The two checkers may veto a hard-constraint violation, and the proposal then goes back for a fix, for up to 3 rounds. When more than one destination meets every constraint, the team also builds a plan for the second one (`other_options`), so Noa can compare prices. When no plan can meet every constraint, the team builds at least 2 full alternatives and asks Noa what to give up. The only case with no alternatives is when there is no transport on the trip dates; Noa then gets nearby dates that work.

**Tools and model:** Python 3.13 with LangGraph (the travel agent's graph) and LangChain (`create_agent` for each agent, with Pydantic structured output). The model is Claude in a tiered setup: every agent starts on Haiku, and the code moves to Sonnet only when the output is broken, when the same agent was vetoed twice, or when an infeasible decision has to be written for Noa. Every check that code can do is done in code, with the official validator.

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
The team passed the official validator in 12 of 12 runs, a single agent with a tiered model in 7 of 12, and the stage 1 single agent (with its original Hebrew prompt) in 3 of 12. The cost per run of the team and of the tiered single agent is almost the same ($0.096 vs $0.093), so per valid plan the team is cheaper ($0.096 vs $0.159). The eval was measured on Dec 22, while the team's prompts were still in Hebrew. After the move to English, s1 to s4 ran again and pass the validator, but the 12 runs were not repeated. Full table and conclusion: [`your_solution/eval/README.md`](your_solution/eval/README.md).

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
