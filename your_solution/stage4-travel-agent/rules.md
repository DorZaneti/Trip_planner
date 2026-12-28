# Rules for stopping, vetoing and asking a human

## Round limit
At most 3 rounds per plan (also per alternative, separately). A new round starts when the travel agent sends a proposal back for a fix (`revise`). If the same agent is vetoed twice, its next attempt runs on the strong model. After a veto in round 3, the team stops.

## Who may veto, and on what
- **Budget**: only on an actual breach of the group budget or a personal cap. With every veto it suggests a fix.
- **Compliance**: only on a hard-constraint violation: passport, document, stairs, diet, opening days and hours, arrival and departure timing, a missing ticket or bed.
- The decision to veto is made **in code**, by the official validator. The model only explains and suggests a fix, so it cannot approve a broken plan or veto a valid one.
- **No veto** on a wish: quiet, nature, nightlife, a split group, a traveler close to their cap, a thin day. All of these go into `tradeoffs` so Noa can decide.

## When the plan is ready (`feasible`)
When both checkers approved in the same round, meaning the official validator found no violation. The plan goes out with:
- `tradeoffs`: every wish not met and every checker note, with the decision and the reason.
- `budget.total`: computed in code, not by a model.
- `documents`: computed in code from `rules.json`.

## When the team stops and asks Noa (`infeasible`)
1. **The screening in code shows no possible destination**: every destination breaks on a hard constraint (abroad, passport, no transport on the dates, no hotel a traveler can reach, or a minimum cost above the budget). The travel agent does not decide this by judgment. It follows from the facts.
2. **The team is stuck**: there is still a veto after 3 rounds.

In that case it returns:
- `violated_constraints`: every constraint that prevents a plan, in Hebrew, with the numbers.
- `alternatives`: at least 2 full plans. Each is built by the whole team, in the graph, with one constraint lifted (`relaxes`), or two when one is not enough for any destination, and passes the same checkers. The exception: when there is no transport on the trip dates there is no full alternative, because dates cannot be relaxed, and the travel agent suggests nearby dates instead (see "Edge cases with no solution" below). The order: first an alternative that keeps everyone on the original terms except one thing (for example without a traveler whose passport is not valid, or a destination in Israel), and only at the end a budget breach.
- `question_for_human`: one question to Noa that presents the alternatives, what is given up in each and what it costs.

## What it does not do
- Does not compromise quietly: does not drop a traveler, go over the budget or change the destination without writing it down and asking.
- Does not invent a solution: every id comes from the data, and every number is computed in code.
- Does not choose between the alternatives for Noa.
- Does not let the agents talk to each other directly.

## Where to see the veto loop in action
The final runs (s1, s2 and s4 on Dec 26, s3 again on Dec 27) have a real veto in the submitted output itself: in `trace_s4.json` (steps 7 to 9) the compliance agent vetoed the Athens alternative, because the Acropolis Museum is closed on Monday, and the itinerary agent fixed it in round 2. In the real runs of s1, s2 and s3 the team built a valid plan in the first round, so the validator warns that "there is no veto in the log". That does not mean the mechanism is missing: the tools give the agents the hours, the prices and who cannot join, so they no longer repeat the stage 1 failures. Three harder edge cases (a budget of 16,000 and of 11,000 in s2, and a cap of 2,000 for Ran) also passed in the first round. All of them are saved in `edge-cases/`, and their last run is from Dec 25, on the version with English prompts.

The veto and the fix can be seen here:
- **A real run**: `examples/real_veto_s2_trace.json`. In one s2 run the itinerary agent placed a spa on Shabbat, the compliance agent vetoed, and the fix was approved in round 2. Nothing staged. The plan from that run is saved next to it. It is from an earlier version of the code, in which the logistics summary in the trace was still written by the model (which is why it wrongly says "אתונה").
- **Stage 3**: `stage3-agents/budget/test_output.json` (Ran over his cap, a veto with a suggested fix) and `stage3-agents/compliance/test_output.json` (violations, a veto with alternatives).
- **The full graph**: `examples/veto_loop_trace.json`. The itinerary agent's first proposal was broken **on purpose** (jeeps on Shabbat, Dana at the observatory with 40 stairs, an overlap). The compliance agent vetoed, the travel agent sent it back to the itinerary agent, and the plan was approved in round 2. The graph and the checks are real; only the workers' answers are scripted. The same scenario runs as an automated test: `yourProjectCode/tests/test_veto_loop.py`.

## Edge cases with no solution (Dec 25)

I ran the team on three changed scenarios. Each is saved in `edge-cases/` with the official validator's `_check.txt`:

| Case | What happens | Validator |
|---|---|---|
| `tiny_budget_s4`: s4 with a budget of 8,000 ILS | No one-constraint alternative works except London without the budget. So the travel agent also builds an alternative that lifts two constraints: Athens without Yael and without the budget. | Passes |
| `no_stairs_dana`: s1 when Dana cannot climb a single stair | Eilat fits. The tradeoffs say, written in code, why London and Athens were rejected: neither has a hotel with few enough stairs for Dana. | Passes |
| `shabbat_dates`: s1 from 13.3 to 17.3 (leaving on Shabbat) | No ticket to any destination on the departure day. Dates are not a constraint that can be relaxed (the validator's `relaxes` has no such key), so there is no full alternative. The travel agent tells Noa so honestly and suggests nearby dates that work: 12.3 to 16.3, or 14.3 to 18.3. | Fails, as expected: the validator requires 2 alternatives |

The rule for alternatives: each alternative lifts one constraint. Only when one constraint is not enough for any destination does it lift two. Alternatives with fewer concessions come first.
