# Eval: the team vs the single agent

Three systems, 3 runs per scenario (12 runs per system), and every run checked by the official validator (the plan, and for the team the trace too):
- **Single agent:** the stage 1 agent, on Haiku, in one call, with no tools.
- **Tiered single agent:** the same agent and the same prompt, starting on Haiku. If the JSON is broken or the official validator fails the plan, it gets one retry on Sonnet with the list of violations. This is the same tiered-model idea the team has.
- **Team:** stage 4.

Run from `yourProjectCode/`: `python run_eval.py single`, `single_tiered`, `team`, then `summary`. Every run is saved in `english/runs/`, and the summary in `english/results.json` and `english/table.md`. The first eval, with the Hebrew prompts, is kept as it was in `hebrew/` (`python run_eval.py summary hebrew` rebuilds its table). These runs do not touch `outputs/` or `stage1-single-agent/runs/`.

The dollar cost was computed from the per-model tokens saved in every run, at the official prices on 2026-12-22: Haiku 5.5 $0.10 input and $0.50 output, Sonnet 5.5 $2 input and $10 output, per million tokens. It assumes no request went over 100,000 input tokens (above that Haiku costs more), and no prompt caching was used.

## English prompts (2026-12-27)
All prompts in English: the team's, and the stage 1 prompt that the single agent and the tiered single agent use. The text the agents write for Noa stays in Hebrew.

| System | Scenario | Passed validator | Correct status | Vetoes | Trip cost (ILS, passing runs) | Avg tokens | Avg seconds | $ per run |

|---|---|---|---|---|---|---|---|---|

| Single agent | s1 | 1/3 | 1/3 | - | 19,950-19,950 | 30,709 | 69 | 0.009 |

| Single agent | s2 | 2/3 | 2/3 | - | 14,260-17,305 | 30,483 | 67 | 0.009 |

| Single agent | s3 | 1/3 | 1/3 | - | 18,945-18,945 | 30,166 | 68 | 0.009 |

| Single agent | s4 | 0/3 | 3/3 | - | - | 20,371 | 27 | 0.004 |

| Tiered single agent | s1 | 3/3 | 3/3 | - | 18,865-21,310 | 43,274 | 90 | 0.064 |

| Tiered single agent | s2 | 3/3 | 3/3 | - | 17,185-17,245 | 53,102 | 121 | 0.113 |

| Tiered single agent | s3 | 3/3 | 3/3 | - | 18,275-20,650 | 51,328 | 106 | 0.096 |

| Tiered single agent | s4 | 0/3 | 3/3 | - | - | 39,879 | 59 | 0.073 |

| Team | s1 | 3/3 | 3/3 | 0 | 19,450-21,750 | 149,884 | 165 | 0.029 |

| Team | s2 | 3/3 | 3/3 | 0 | 16,350-16,650 | 94,883 | 119 | 0.060 |

| Team | s3 | 3/3 | 3/3 | 0 | 18,350-21,750 | 164,870 | 191 | 0.043 |

| Team | s4 | 3/3 | 3/3 | 1 | - | 186,186 | 257 | 0.169 |



| System | Passed | $ for all 12 runs | $ per run | $ per passing run |

|---|---|---|---|---|

| Single agent | 4/12 | 0.10 | 0.008 | 0.024 |

| Tiered single agent | 9/12 | 1.04 | 0.087 | 0.115 |

| Team | 12/12 | 0.90 | 0.075 | 0.075 |

## Hebrew prompts (2026-12-22, the first eval)
The same setup, with the prompts in Hebrew.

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

## Hebrew vs English

| System | Passed (Hebrew) | Passed (English) | $ per run (Hebrew) | $ per run (English) | $ per passing run (Hebrew) | $ per passing run (English) |
|---|---|---|---|---|---|---|
| Single agent | 3/12 | 4/12 | 0.008 | 0.008 | 0.033 | 0.024 |
| Tiered single agent | 7/12 | 9/12 | 0.093 | 0.087 | 0.159 | 0.115 |
| Team | 12/12 | 12/12 | 0.096 | 0.075 | 0.096 | 0.075 |

3 runs per scenario is a small sample: a difference of one or two runs out of 12 can be chance, so we do not read the pass counts of the two single agents as a real change. What does hold in both evals:
- **The team passed 12 of 12 both times**, and it is the only system that ever passed s4.
- **The team got cheaper in English:** $0.075 per run against $0.096, and about 10% fewer tokens on average (149,884 vs 185,953 in s1, 186,186 vs 213,191 in s4). In s1 its cost per run fell from $0.081 to $0.029: in Hebrew one s1 run moved an agent to Sonnet, and in English none did.
- **The tiered single agent still fails s4 in all 3 runs**, now for different reasons: alternatives with no ETA for London and with travelers who have no ticket. In English it passed every s1, s2 and s3 run.
- **The plain single agent still breaks the same way:** 5 of its 8 failures are broken or empty JSON (the output ran out while the model was still thinking), and in s4 its alternatives have no `relaxes`.

## What we see (English run)
- **The team passed 12 of 12, the tiered single agent 9 of 12, and the single agent 4 of 12.**
- **Per run, the team is now a little cheaper than the tiered agent:** $0.075 vs $0.087. Every Sonnet retry of the tiered agent sends all the data again, and that costs about as much as the whole team on Haiku.
- **Per valid plan, the team is cheaper:** $0.075 vs $0.115 for the tiered agent. The plain single agent costs $0.024 per valid plan, but it passes in only a third of the runs, so it cannot be relied on.
- **Where the tiered agent failed:** only s4, all 3 runs. Its alternatives were not valid plans (a missing ETA, travelers with no outbound or return ticket). Building alternatives is exactly what the team does with the whole graph and the validator.
- **Where the tiered agent is as good as the team:** s1, s2 and s3, 3 of 3 each, and its plans there are about as cheap for the group (17,185 to 17,245 ILS in s2, against 16,350 to 16,650 for the team).
- **The team takes longer:** up to about 4 times the tiered agent (about the same in s2, 4 times in s4). Part of that time goes to building the extra option (London in s1 and s3) and the alternatives in s4, which the single agent does not build at all.

## Conclusion
In both evals the team was the most reliable (12 of 12), and per valid plan the cheapest of the systems that can be relied on. With English prompts the tiered single agent came close on the feasible scenarios, so the gap is mostly s4: deciding infeasible and building full alternatives. The data does not show that the advantage comes from the number of agents itself. It shows that it comes from the work the team moves into code: computing documents and budget, checking against the official validator before answering, and building full alternatives. A single agent with the same tools was not tested here, and it might come close to the team.
