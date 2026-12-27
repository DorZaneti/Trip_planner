# Team design: roles

Five agents: the travel agent (the manager) and four workers. Two workers propose (logistics, itinerary) and two check and may veto (budget, compliance). The agents do not talk to each other: every message goes through the travel agent and is written to the trace.

A rule for all of them: every fact with one right answer (days of operation, hours, passports, stairs, prices, totals) comes from a tool in code (`yourProjectCode/trip_team/tools.py`), built on the official validator. The agent chooses and explains; it does not compute or read tables itself.

| Name | Role (one sentence) | Input | Output | Tools or data | What it must not do (guardrails) | May it veto? On what | Why it exists (which stage 1 failure it solves; "Hebrew" means the original Hebrew runs in `failure-log-hebrew-original.md`) |
|---|---|---|---|---|---|---|---|
| **Travel agent** (`travel_agent`) | Runs the team: decides who works and in what order, sends vetoes back for a fix, stops after 3 rounds and assembles the final output | The scenario, the destination screening, the workers' proposals and vetoes | `trip_plan` and `trace`, and when needed `question_for_human` and alternatives | `screen_destinations`, `evaluate_plan`, the official validator | Does not pick items itself, does not ignore a veto, does not declare feasible when a checker vetoed, does not go past 3 rounds | No. It decides and escalates to Noa | Hebrew failures 1 and 2: declaring infeasible on a false fact, and alternatives that are not plans. Here infeasible is decided only after screening in code, and every alternative is built and checked like a normal plan |
| **Logistics agent** (`logistics`) | Picks the destination, outbound and return tickets, the hotel and the room assignment | The scenario, the destinations that passed screening, instructions from the travel agent (including the reason for a veto) | Destination, `transport`, `lodging` | `list_transport`, `list_hotels`, `check_passports`, `required_documents` | Does not invent ids, does not pick a ticket that does not run that day, does not put a traveler in a hotel with more stairs than their `max_steps` | No | Failure 4 and Hebrew failure 1: the single agent did passport dates in its head and misread the tickets' days of operation. Here the tools return only tickets that run on the date and the passport check |
| **Itinerary agent** (`itinerary`) | Builds an activity schedule for every day and every traveler according to their wishes, and writes `tradeoffs` for a wish that was not met | The scenario, the chosen destination, tickets and hotel, the arrival and departure times | `days` and `tradeoffs` | `list_activities`, `check_activity_slot` | Does not place a closed activity or one outside its hours, does not leave a traveler with nothing on a full day without a reason, does not write a reason that was not checked with a tool | No | Failure 2: the spa placed before it opens. Hebrew failure 5: an empty Shabbat for Noa and Dana, and a false claim that there is no vegetarian dinner |
| **Budget agent** (`budget`) | Computes the group and personal cost by the data package and checks it against the caps | The proposed plan | `approve`, `approve` with notes, or `veto`, with the total, who is over and by how much, and a suggestion where to save | `compute_costs` (the official validator's cost computation) | Does not change the plan itself, does not round or estimate: every number comes from the tool. Does not veto for "expensive" when nothing is over, only notes it | Yes, only on an actual breach of the group budget or a personal cap (for example Ran). Being close to a cap or leaving a lot unused is flagged for Noa | Failure 3: a false budget reason for rejecting London |
| **Compliance agent** (`compliance`) | Checks passports, entry documents, stairs, diet, opening days and hours, and Shabbat | The proposed plan | `approve`, `approve` with notes, or `veto`, with the list of violations and who has to fix them (logistics or itinerary) | `evaluate_plan`, `check_passports`, `required_documents` | Does not approve a plan in which the tool found a violation. Does not veto because of a wish (quiet, nature): a wish not met is flagged and goes into `tradeoffs` | Yes: an invalid passport, a missing document, stairs over `max_steps`, an activity that is closed or outside its hours, a non-vegetarian restaurant for a vegetarian traveler | Failures 2 and 4: hours and passport dates that the single agent stated without checking |

## Guardrails, grounding and harness
Where each of the three is in this project. The file names are under `yourProjectCode/trip_team/`.

**Guardrails: what an agent cannot do**
- Each agent's limits are in the "What it must not do" column above, and in the guardrails section of each worker's `agent.md` in stage 3.
- Each agent gets only its own tools, and every tool only reads or checks the data. No agent can change another agent's work: logistics and the itinerary propose, the checkers only answer `approve` or `veto`.
- The checkers' verdict is set in code by the official validator (`agents/checkers.py`): if the model writes `approve` on a plan with a violation, or `veto` on a valid one, code overrides it. A plan with a violation can never go out as feasible.
- At most 3 rounds (`MAX_ROUNDS` in `graph.py`). After that the travel agent stops and asks Noa instead of compromising quietly. Infeasible is decided by the screening in code, not by a model.

**Grounding: every fact comes from the data**
- The agents choose only from what the tools return from the data files: tickets that run on the date, hotels with their stairs and room prices, activities with that day's hours and who cannot join (`tools.py`).
- An id that is not in the data is caught by the tools and by the official validator (`grounding: unknown activity ...`).
- Costs, documents, passports and the reason a destination was or was not chosen are computed in code, so no model writes a number or a fact about them.
- When the travel agent edits the tradeoffs, code checks that every number in them appeared in its input. A new number sends the edit to Sonnet, and if that fails too, the original notes stay.
- The limit: the free-text wording of a tradeoff or a summary is only partly checked. Numbers are checked, and an empty or placeholder summary is rejected, but an inaccurate sentence can still pass. The plan itself is checked in full.

**Harness: the system that runs the agents**
- The travel agent is a LangGraph `StateGraph` (`graph.py`). Its edges set the order: dispatch, then logistics, then the itinerary, then budget and compliance in parallel (two edges out of the itinerary, joined into one `decide` node). `decide` reads both verdicts and a conditional edge routes the work back to the agent that has to fix it (logistics or the itinerary), or ends the graph. The graph state holds what each agent proposed, who vetoed and why, and the round.
- Every agent must return structured output (a Pydantic schema). Broken output, an empty or placeholder summary, or a second veto for the same agent moves the next call from Haiku to Sonnet (`llm.py`).
- Every step is written to the trace: who, what, which round, a summary and which model ran it.
- Automated tests (`yourProjectCode/tests/`, including the veto loop) and the eval (`your_solution/eval/`) check the whole system.

## Why this team and not a smaller one?
We separated who proposes from who checks, because in stage 1 the same agent both chose and approved itself, and explained its decisions with facts that were not true (failures 2, 3, 4). We split the proposal in two: logistics has one big decision (destination, flights, hotel), and the itinerary has many small decisions that depend on the arrival and departure times. That way each agent holds less information, its output is shorter, and it is less likely to be cut off (failure 1). We merged the accessibility, document and hours checks into one compliance agent, because all of them are checked with the same tool and return the same kind of answer. Budget stays separate, because it is the constraint that clashes most with wishes, and fixing it goes the other way (saving money, not fixing a violation).

## Three levels of answer: veto only on a hard constraint
A checker does not veto because of a wish or a preference. It flags it, and the human in the loop (Noa) decides. So every checker has three answers:

| Answer | When | What happens |
|---|---|---|
| `veto` | A hard-constraint violation: over the group or personal budget, passport, document, stairs, hours, Shabbat, diet | Goes back to the responsible worker for a fix, with the reason and a suggested fix. A plan with a violation never goes out as feasible, because the official validator fails it |
| `approve` with notes | The plan is valid, but there is something Noa needs to know | The plan goes on. The note goes into `tradeoffs` with `issue`, `decision`, `reason`, and when possible the alternative and its price |
| `approve` | Nothing to note | The plan goes on |

## Everyone together, and room assignment
- Default: the whole group in the same hotel and on the same tickets. A split only when a hard constraint requires it, and then it is flagged for Noa.
- Code computes every possible room layout and its price. The agent assigns: a traveler with a personal cap does not get a single room (there they pay the full price), every traveler is in a hotel they can reach, and a traveler who asked for quiet does not share a room with one who asked for nightlife.
- The scenarios say nothing about who wants to sleep with whom, so the pairs are flagged to Noa as a suggestion.

Cases that are flagged and not vetoed:

| Case | Who flags it | What Noa is told |
|---|---|---|
| A hotel that is not quiet for Noa, or a quiet hotel far from the bars for Itai | Compliance | Who gives up what, and the price of a hotel that suits both, if there is one |
| The group is split between two hotels | Logistics | Why, and what it would cost to bring it together |
| One traveler travels by other transport (for example Ran by bus because a flight goes over his cap) | Budget | The difference in hours and money, and that it can be merged if Ran gets more budget |
| A traveler reaches their personal cap (90% or more) | Budget | How much is left, and that any addition will need a decision |
| A lot of budget is left (more than 25%) | Budget | A suggested upgrade (quiet hotel, convenient flight) and its price |
| A traveler cannot join a group activity (Dana and stairs, Itai and a restaurant) | Itinerary | What they do at that time |
| A day with little activity (Shabbat, arrival day, return day) | Itinerary | What is open, and why this is what was chosen |
| A cheaper destination is rejected because of one traveler (Athens and Yael) | Travel agent | How much would be saved, and what has to happen for it to work (a new passport) |
| Two destinations that are almost equally good | Travel agent | Both options, and how they differ |
| A late evening followed by an early morning activity | Itinerary | The clash, and an option to move it |

## Tiered model
**What changed while building (stages 3-4):** the decision to veto is made in code by the official validator, and the checker's model only explains and suggests a fix. Budget and compliance run in parallel. The travel agent writes the tradeoff about the choice of destination in code and edits the other tradeoffs into one list. When more than one destination meets every constraint, the team also builds a plan for the second one (`other_options`) so Noa can compare.

Every agent first runs on Claude Haiku. Code moves to Claude Sonnet when the output does not match the schema, when its summary for the trace is empty or a placeholder (for example "x"), when the same worker was vetoed twice, or when the travel agent has to decide infeasible and build alternatives. Every switch is written to the trace.
