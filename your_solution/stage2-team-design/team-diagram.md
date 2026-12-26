# Team diagram

The agents do not talk to each other: everything goes through the travel agent. Solid arrows are instructions and proposals; dashed arrows are vetoes that go back for a fix.

```mermaid
flowchart TD
    SCN[/"scenario sN.json"/] --> SCREEN["Destination screening in code<br/>passports, abroad only, minimum cost"]
    SCREEN --> TA{{"Travel agent<br/>manager, counts rounds (up to 3)"}}

    TA -- "1. pick destination, tickets and hotel" --> LOG["Logistics agent<br/>destination, tickets, hotel, rooms"]
    LOG -- "proposal" --> TA
    TA -- "2. build itinerary by arrival and departure times" --> ITI["Itinerary agent<br/>activities for every day, tradeoffs"]
    ITI -- "proposal" --> TA

    TA -- "3. check" --> BUD["Budget agent (veto)<br/>group and personal"]
    TA -- "3. check" --> COM["Compliance agent (veto)<br/>passports, ETA, stairs, hours, Shabbat, diet"]
    BUD -. "veto + reason" .-> TA
    COM -. "veto + reason" .-> TA
    BUD -- "approve (+ notes for Noa)" --> TA
    COM -- "approve (+ notes for Noa)" --> TA

    TA -- "all approved" --> OUT[/"trip_plan + trace<br/>after validate.py"/]
    TA -- "no possible destination, or 3 rounds" --> HUMAN[/"escalate to Noa<br/>infeasible + 2 alternatives + question"/]

    TOOLS[("Tools in code<br/>tools.py + validate.py")]
    LOG -.- TOOLS
    ITI -.- TOOLS
    BUD -.- TOOLS
    COM -.- TOOLS
```

| Who | Can talk to | What passes |
|---|---|---|
| Travel agent | All workers | An instruction, and after a veto: the reason and what to fix |
| Each worker | The travel agent only | A proposal (`propose`/`revise`) or a check result (`approve`/`veto`) |
| Travel agent | Noa | `question_for_human` and alternatives, only when no plan meets every constraint |
