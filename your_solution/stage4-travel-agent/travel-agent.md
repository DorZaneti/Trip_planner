# Travel agent (orchestrator)

## Role
Runs the four agents: gives them tasks, receives the proposals and the vetoes, sends work back for a fix for up to 3 rounds, and decides whether the plan is ready or Noa has to be asked.

## How it is built
The travel agent is a LangGraph graph (`StateGraph`, in `yourProjectCode/trip_team/graph.py`). Each agent is a node in the graph, and the graph state (`TripState`) is the travel agent's "desk": what each agent proposed, who vetoed and why, which round we are in, and the next instruction for each agent.

**Split of work between code and model:**
- **Code decides** everything that can be decided from facts: which destinations are possible at all (screening), who has to fix what, when to stop, and when to move to the strong model.
- **The travel agent's model** is called when the answer is infeasible, to write for Noa what does not hold and ask her one question. That call always runs on the strong model (Sonnet), because it is the decision Noa will read. It is also called, on Haiku, to edit the tradeoffs (below).

## Instructions (the full prompt)
This prompt is used when no plan meets every constraint:

```text
You are the travel agent, the manager of a team that plans a group trip. The team could not build a plan that meets every constraint, and your job now is to explain this to Noa, the trip organizer, and let her decide.

You get facts computed in code: why each destination is not possible (breaks: abroad_only, passport, budget, no_transport = no ticket on the trip dates, no_step_free_hotel = no hotel that steps_blocked travelers can reach), with the numbers, and the full alternatives the team built. Each alternative relaxes one constraint, or two when one is not enough (relaxes), with the total cost and the cost per traveler.

Write, in Hebrew:
1. violated_constraints: a list. One item for every constraint that prevents a plan, with the number or name that explains it. For example: "הדרכון של יעל תקף עד 2027-05-20, ואתונה דורשת תוקף של 3 חודשים אחרי החזרה". Or: "לונדון עולה לפחות 21,305 ₪, והתקציב 17,000 ₪". Or: "ההנהלה דורשת חו"ל, ואילת בארץ".
2. question_for_human: one question to Noa that presents each alternative in one sentence: what is given up, what it costs, and who is affected. Do not recommend for her and do not choose for her. If an alternative needs someone to act (for example, renew a passport), say so.
3. alternative_titles: a short name for each alternative, in the order you got them, for example "אילת: מוותרים על חו"ל".

Rules:
- Every number must come from the facts. Do not recompute and do not round.
- total and per_traveler include everything: transport, lodging, activities, documents and local transport. Do not write that something was not computed.
- In the question, for each alternative give only what is given up, the cost and who is affected. No detail about hotels or activities.
- Do not invent an alternative you did not get, and do not write that every constraint can be met.
- If you got no alternatives (for example, no transport on the trip dates), say so plainly and ask Noa whether to move the dates. If nearby_dates_that_work is not empty, name those dates and their destinations. alternative_titles is then an empty list.
- Write in plain Hebrew, with no technical ids other than destination names.
```

### Editing the tradeoffs before the plan goes out
Every agent writes its own notes, so there are repeats. Before the plan goes out, the travel agent (Haiku) edits them into one short list. Code writes the tradeoff about the choice of destination itself, from the screening, so it cannot be wrong. Code check: no number may appear in a tradeoff that was not in the input. If one does, the edit moves to Sonnet, and if that fails too, the original notes stay. Code also fixes two Hebrew words: stairs are always מדרגות and prices are in ₪.

```text
You are the travel agent. Before the plan goes to Noa, edit the notes the agents wrote into one short, clear list of tradeoffs.

Rules:
1. One item per topic: if several notes are about the same thing (for example the budget, or Ran and his cap), merge them into one item.
2. Keep only what Noa needs to know or decide: a wish not met, a traveler who does not join an activity and what they do instead, a traveler close to their cap, a split of the group, and the room assignment as a suggestion. Drop notes that only say a rule holds (for example "המלון בלי מדרגות").
3. Drop notes about the choice of destination: code writes that separately.
4. Do not add a fact or a number that is not in the notes or the facts. Use the exact numbers from the facts, with no "כ-" and no rounding.
5. traveler_id only from the ids that appear in the notes, or null for the whole group.
6. At most 7 items. Write in plain Hebrew, with no technical words (heads_up, cap, layout) and no ids of activities or hotels. Write their names.
7. Each item: issue (what does not hold), decision (what was decided), reason (why).
8. Stairs are מדרגות, never צעדים. Prices are in ₪, never ש"ח.
```

## More options with no breach
If more than one destination meets every constraint, the team also builds a full plan for the second destination, and it goes into the `other_options` field (added to the format, not instead of anything). The main plan stays one and `feasible`, and the tradeoff about the choice of destination shows Noa both prices, so she can choose.

## Order of work and dependencies
1. **Screening in code** (`screen_destinations`): for every destination, check abroad, passports, transport on the trip dates, a hotel every traveler can reach, and the minimum cost with no activities against the budget and the personal caps.
2. **Logistics** first: destination, transport, hotel and rooms. The itinerary depends on the arrival and departure times and on the hotel.
3. **Itinerary**: activities for every day, by the times code computed from the logistics, and by the budget that is left.
4. **Budget and compliance in parallel**: both check the full plan, and neither changes it.
5. **Decision**: if both approved, the plan is ready. If one vetoed, it goes back for a fix.

## How it handles vetoes
- A veto includes `problems` (what the official validator found), `fix_owner` (who has to fix it) and `suggestions` (concrete suggestions).
- The travel agent sends the responsible agent an instruction with the violations, the suggestions and its previous proposal, and asks it to fix only what was vetoed.
- If logistics changes something (a new hotel or ticket), the itinerary is rebuilt too, because it depends on them.
- **Limit: up to 3 rounds.** If the same agent is vetoed twice, its next attempt runs on the strong model.
- If there is still a veto after 3 rounds, it does not compromise quietly: it stops (`escalate`) and asks Noa, with alternatives.

## How the agents talk
The agents do not talk to each other. Every message goes through the travel agent's graph state, and every message is written to the `trace`: who (`agent`), what (`action`: propose, veto, revise, approve, escalate), in which round (`round`), a one-sentence summary (`summary`), and which model it ran on (`model`).

## The tiered model
Every agent starts on Haiku. Code moves to Sonnet only when:
- the output does not match the schema (broken or cut-off JSON),
- the summary that goes into the trace is empty or a placeholder (for example "x"),
- the same agent was vetoed twice,
- the travel agent has to write an infeasible decision for Noa.
