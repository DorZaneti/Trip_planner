# Failure log

The single agent (Claude Haiku, one prompt, no tools) was run twice on each scenario with the English prompt in `prompt.md` (Dec 27). All outputs and validator results are in `runs/english/`. The agent writes its text fields in Hebrew, so the quotes below are in Hebrew.

Out of four runs, one plan passed the official validator. Both s2 runs were cut off before the JSON ended, and on s3 the same input gave two different plans, one of them invalid. The failures below are what the validator caught, and what it does not catch but is still wrong.

| Run | s2 | s3 |
| --- | --- | --- |
| 1 | JSON cut off, no plan | feasible, Eilat, 20,250 ILS, passes the validator |
| 2 | JSON cut off, no plan | feasible, Eilat, 21,050 ILS, fails the validator (an activity before opening time) |

The prompt was first written and run in Hebrew (Dec 21). Those runs found two more failures that did not repeat here: a false fact about the return tickets that made the whole trip `infeasible`, and alternatives that were text and not plans. They are kept in `failure-log-hebrew-original.md`, with the runs in `runs/`.

## Failure 1: output cut off, no plan at all
- **Scenario:** s2, runs 1 and 2 (`runs/english/run1_s2_raw.md`, `runs/english/run2_s2_raw.md`)
- **What happened:** in both runs the model spent most of its 16,000 output tokens on thinking (15,628 in run 1, 13,900 in run 2), hit the output limit (`stop_reason: max_tokens`), and the JSON stopped in the middle.
- **Quote from the output (the last lines of run 2):**
  > "reason": "כל המלונות והפעילויות שנבחרו עומדים במגבלת 10 המדרגות"
  > },
  > {
  > "
- **What the run reported:** `JSON parse error: Expecting ',' delimiter: line 151 column 6 (char 4219)`. Run 1 stopped even earlier, at line 48, inside `lodging`.
- **Why it is a failure:** s2 is the busy scenario (Shabbat in the middle, a personal cap, quiet against nightlife), and the single agent did not produce a plan for it once. One agent that holds the whole world, all the rules and all the travelers in its head produces a long, expensive output that breaks with no warning.

## Failure 2: an activity before it opens
- **Scenario:** s3, run 2 (`runs/english/run2_s3_check.txt`)
- **What happened:** on the last day, Thursday 2027-03-25, the plan puts the whole group in the spa from 09:30.
- **Quote from the output:**
  > "activity_id": "A-ETH-08", "start": "09:30", "end": "11:30"
- **What the validator said:** `activity: A-ETH-08 פתוחה 10:00-18:00 ביום חמישי, והתוכנית 09:30-11:30`
- **Why it is a failure:** the opening hours are in `activities.json`, and in run 1, on the same input, the agent placed the same spa at 10:00. An agent that reads a table on its own reads it right in one run and wrong in the next, and the plan breaks a hard constraint.

## Failure 3: a false budget reason for rejecting London
- **Scenario:** s3, run 1 (`runs/english/run1_s3_plan.json`)
- **What happened:** London was rejected because it supposedly brings the trip close to the group budget and unbalances Ran's personal budget.
- **Quote from the output:**
  > "הדבר מקרב את הטיול לתקציב הקבוצתי ויוצר חוסר איזון בתקציב האישי של רן"
- **Why it is a failure:** computed by the data package (`screen_destinations` in our code), the minimum for London is 21,305 ILS against a budget of 30,000 ILS, and Ran's minimum is 4,165 ILS against his cap of 6,000 ILS. Eilat was a reasonable choice, but the reason in `tradeoffs` is invented, and Noa gets an explanation that is not true. The validator does not catch it, because the plan itself is valid. The same failure appeared in the Hebrew runs.

## Failure 4: date arithmetic done in its head
- **Scenario:** s3, runs 1 and 2 (`runs/english/run1_s3_plan.json`, `runs/english/run2_s3_plan.json`)
- **What happened:** to explain why Athens is out, the agent computed the date until which Yael's passport has to be valid, and got it wrong in both runs.
- **Quote from the output (run 1):**
  > "אתונה דורשת תוקף של לפחות 3 חודשים אחרי היציאה, כלומר עד 21 ביוני 2027"
- **Why it is a failure:** in `rules.json` the passport must be valid at least 3 months after the date of leaving Greece. The trip ends on 2027-03-25, so the date is 2027-06-25, not June 21 (which is 3 months after the day the trip starts). Here the conclusion was still right, because Yael's passport expires on 2027-05-20. But it is the kind of mistake that decides a destination: a traveler whose passport expires on June 23 would be let into Athens by this reasoning, and the trip would break at the border.

## What we learned
- Failures 2, 3 and 4 are the same problem: the model reads tables and does arithmetic on its own, and the result changes from run to run. So in the team every fact (opening days and hours, passports, the minimum cost) comes from a tool in code, and the agent only chooses from what the tool returned.
- Failure 1 led to splitting the work between agents, so each output is short, to structured output (Pydantic) in every agent, and to a tiered model: Haiku first, and a move to Sonnet when the JSON is broken or missing.
- Failure 3 led to a separate budget agent whose numbers all come from the official validator's cost computation, and to the destination tradeoff being written in code from the screening.
- The difference between run 1 and run 2 on s3 is the reason for screening destinations in code before any model starts: the same input should give the same decision about what is possible.
