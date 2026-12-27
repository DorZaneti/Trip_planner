# Stage 1: the single agent

## Which tool and model you built with
Python with LangChain (`langchain-anthropic`), the Claude Haiku model (`MODEL_FAST` in `.env`), one call with no tools.
The script: `yourProjectCode/stage1_single_agent.py`. It sends the prompt below as the system instructions, and in the user message the four data files, the example file and the scenario. It passes the output to the official validator (`validate.py`) and saves it in `runs/english/`.

The prompt was first written and run in Hebrew (Dec 21). That original prompt and its runs are kept as they were: `prompt-hebrew-original.md` and `runs/run*_s*`. On Dec 27 we translated the prompt to English, as faithfully as we could and without improving it, and ran it again with the same model and settings. The only line we added is that the text fields are written in Hebrew, because the course's output format asks for that. The two headings in the user message (the example file and the scenario) were translated too; the data files are sent as they are. `failure-log.md` is written from the English runs.

## The agent's full prompt

```text
You are a travel agent planning a 5-day group trip for five employees of a startup.
You will get the travel world's data files (rules, transport, hotels, activities), an example file of the output format, and a scenario.

The task: pick one destination from destinations_allowed, and build a full plan:
- An outbound ticket on the first day and a return ticket on the last day for every traveler.
- A hotel and rooms (single or double), so that every traveler has one bed every night.
- Activities for every day, with a start and end time.
- The documents the destination requires.
- Budget: total according to the data package.
- tradeoffs: every wish you did not meet, and why.

Rules:
- Use only ids that appear in the files. Do not invent hotels, activities or prices.
- Respect the group budget and every traveler's personal budget.
- Respect passports, entry documents, stairs (max_steps), diet, days of operation and opening hours, and Shabbat.
- If it is impossible to meet every constraint, return status: infeasible with violated_constraints, question_for_human and at least 2 alternatives.
- Write the text fields (tradeoffs, violated_constraints, question_for_human) in Hebrew.

Return a single JSON in the trip_plan format, inside a ```json block.
```

## Which scenarios you ran it on
"A busy weekend" (s2) and "The fine print" (s3), twice each. The full outputs and the validator results are in `runs/english/`.
