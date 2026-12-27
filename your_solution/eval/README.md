# Eval: the team vs the single agent

Three systems, 3 runs per scenario, and every run checked by the official validator (the plan, and for the team the trace too):
- **Single agent:** the stage 1 agent, on Haiku, in one call, with no tools.
- **Tiered single agent:** the same agent and the same prompt, starting on Haiku. If the JSON is broken or the official validator fails the plan, it gets one retry on Sonnet with the list of violations. This is the same tiered-model idea the team has.
- **Team:** stage 4.

Run from `yourProjectCode/`: `python run_eval.py single`, `single_tiered`, `team`, then `summary`. Every run is saved in `runs/`, and the summary in `results.json`. These runs do not touch `outputs/` or `stage1-single-agent/runs/`.

The dollar cost was computed from the per-model tokens saved in every run, at the official prices on 2026-12-22: Haiku 5.5 $0.10 input and $0.50 output, Sonnet 5.5 $2 input and $10 output, per million tokens. It assumes no request went over 100,000 input tokens (above that Haiku costs more), and no prompt caching was used.

| System | Scenario | Passed validator | Correct status | Vetoes | Trip cost (ILS, passing runs) | Avg tokens | Avg seconds | $ per run |
|---|---|---|---|---|---|---|---|---|
| Single agent | s1 | 2/3 | 2/3 | - | 20,460-21,290 | 30,550 | 65 | 0.009 |
| Single agent | s2 | 0/3 | 0/3 | - | - | 30,981 | 69 | 0.009 |
| Single agent | s3 | 1/3 | 1/3 | - | 19,060-19,060 | 30,681 | 66 | 0.009 |
| Single agent | s4 | 0/3 | 3/3 | - | - | 21,952 | 32 | 0.005 |
| Tiered single agent | s1 | 3/3 | 3/3 | - | 19,030-20,540 | 51,630 | 106 | 0.100 |
| Tiered single agent | s2 | 2/3 | 3/3 | - | 15,685-17,305 | 45,674 | 100 | 0.081 |
| Tiered single agent | s3 | 2/3 | 3/3 | - | 18,865-19,650 | 52,326 | 109 | 0.103 |
| Tiered single agent | s4 | 0/3 | 3/3 | - | - | 43,293 | 73 | 0.088 |
| Team | s1 | 3/3 | 3/3 | 0 | 21,640-21,960 | 185,953 | 216 | 0.081 |
| Team | s2 | 3/3 | 3/3 | 0 | 16,630-16,950 | 92,874 | 116 | 0.068 |
| Team | s3 | 3/3 | 3/3 | 0 | 20,450-21,750 | 167,491 | 167 | 0.032 |
| Team | s4 | 3/3 | 3/3 | 1 | - | 213,191 | 275 | 0.203 |

| System | Passed | $ for all 12 runs | $ per run | $ per passing run |
|---|---|---|---|---|
| Single agent | 3/12 | 0.10 | 0.008 | 0.033 |
| Tiered single agent | 7/12 | 1.12 | 0.093 | 0.159 |
| Team | 12/12 | 1.15 | 0.096 | 0.096 |

> **Note:** this eval was measured on 2026-12-22, while the team's prompts were in Hebrew. On Dec 24 the team's prompts moved to English (the text the agents write stayed in Hebrew), and s1 to s4 ran once more and passed the official validator. Tokens in that run, against the average of the 3 Hebrew runs: s1 163,414 vs 185,953, s2 80,577 vs 92,874, s3 155,261 vs 167,491, s4 156,671 vs 213,191. That is one run per scenario, not a new eval. The single agent's numbers here were measured with the original Hebrew stage 1 prompt. On Dec 27 that prompt moved to English and ran twice on s2 and s3 (`stage1-single-agent/runs/english/`): one of the four runs passed the validator. That is not a new eval either.

## What we see
- **The team passed 12 of 12, the tiered single agent 7 of 12, and the single agent 3 of 12.**
- **Per run, the team and the tiered agent cost almost the same:** $0.096 vs $0.093. Every Sonnet retry of the tiered agent sends all the data again, and that costs about as much as the whole team on Haiku.
- **Per valid plan, the team is cheaper:** $0.096 vs $0.159 for the tiered agent. The plain single agent is the cheapest per valid plan too ($0.033), but it passes in only a quarter of the runs, so it cannot be relied on.
- **Where the tiered agent failed:** in all 3 s4 runs its alternatives were not full plans (no destination). In s3 it forgot the UK ETA. In s2 the total it wrote was 5 ILS off the computed cost. These are exactly the things the team does in code: documents, budget, and building alternatives.
- **Where the tiered agent is as good as the team:** in s1 it passed 3 of 3, and when it passes, its plans are even a little cheaper for the group (19,030 to 20,540 ILS in s1).
- **The team takes longer:** 1.5 to 4 times the tiered agent. Part of that time goes to building the extra option (London in s1 and s3) and the alternatives in s4, which the single agent does not build at all.

## Conclusion
At almost the same cost per run, the team is more reliable (12 of 12 vs 7 of 12), and so cheaper per valid plan. The data does not show that the advantage comes from the number of agents itself. It shows that it comes from the work the team moves into code: computing documents and budget, checking against the official validator before answering, and building full alternatives. A single agent with the same tools was not tested here, and it might come close to the team.
