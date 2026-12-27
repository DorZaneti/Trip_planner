# Flow chart

The graph as it is built in code (`yourProjectCode/trip_team/graph.py`). Every arrow is a message that goes through the travel agent and is written to the trace.

```mermaid
flowchart TD
    S[Scenario] --> SC[Screening in code:<br/>abroad, passports, transport,<br/>reachable hotel, minimum cost]
    SC --> Q{Is there a destination that<br/>meets every constraint?}

    Q -->|yes| D[Travel agent: dispatch<br/>round 1]
    D --> L[Logistics<br/>destination, transport, hotel, rooms]
    L --> I[Itinerary<br/>activities for every day]
    I --> B[Budget]
    I --> C[Compliance]
    B --> X{Travel agent: decide}
    C --> X
    X -->|both approve| O{Another destination<br/>with no breach?}
    O -->|yes| OO[Same team builds a plan<br/>for the second destination: other_options]
    O -->|no| ED
    OO --> ED[Travel agent: destination tradeoff in code<br/>+ edit the tradeoffs]
    ED --> P[trip_plan feasible]
    X -->|veto, round < 3<br/>fix_owner = logistics| L
    X -->|veto, round < 3<br/>fix_owner = itinerary| I
    X -->|veto in round 3| E

    Q -->|no| E[escalate:<br/>build alternatives]
    E --> R[For each alternative: a scenario with one constraint lifted,<br/>or two when one is not enough<br/>budget / passport / abroad_only / everyone_travels]
    R --> T[Same team, same graph<br/>up to 3 rounds per alternative]
    T --> H[Travel agent on Sonnet:<br/>violated_constraints + question for Noa]
    H --> N[trip_plan infeasible<br/>+ at least 2 full alternatives,<br/>or nearby dates when there is no transport on the dates]
```

## What runs in parallel
Budget and compliance run in parallel (two branches in the graph), and the travel agent waits for both before it decides.

## Model per node
| Node | Model |
|---|---|
| Screening, decide, assembling the plan | Code, no model |
| Logistics, itinerary, budget, compliance | Haiku. Move to Sonnet if the output is broken, its summary for the trace is empty or a placeholder, or the same agent was vetoed twice. Logistics also moves to Sonnet if a traveler who asked for quiet shares a room with one who asked for nightlife |
| Editing the tradeoffs | Haiku. Sonnet if a number appears that was not in the input |
| Explaining infeasible to Noa | Sonnet |
