# שלב 3: בונים כל סוכן בנפרד

בונים תיקייה לכל סוכן: `stage3-agents/<שם-הסוכן>/`, ובה שלושה קבצים:

- `agent.md`: ההגדרה של הסוכן (תפקיד, קלט, פלט, כלים, מה אסור לו, וטו, והפרומפט).
- `test_input.json`: קלט שנתתם לסוכן הזה לבד, עם מזהים מחבילת הנתונים.
- `test_output.json`: מה הסוכן החזיר על הקלט הזה.

## מה בתיקייה `_example-agent/`

זו **דוגמה לפורמט בלבד**: "סוכן מזג אוויר" שהמצאנו, ולא חלק מהפתרון המצופה. היא מכילה את שלושת הקבצים שלמעלה, כך שאפשר לראות איך נראה כל אחד.

איך משתמשים בה: מעתיקים את התיקייה, משנים את שמה לשם הסוכן שלכם, מחליפים את התוכן, ומוחקים את `_example-agent/` לפני ההגשה. אם משאירים אותה, זה בסדר: תיקיות שמתחילות ב-`_` לא נספרות כסוכנים.

## How we built test_input.json

Each input stands on its own. Under `scenario` there are only the scenario fields this agent needs, copied from `s2.json`. The budget agent, for example, gets the group budget, the dates and the personal caps, and no passports, stairs or wishes. The ids of tickets, hotels and activities come from the data files. A field that is not given gets a value in code that limits nothing (`scenario_from_test_input` in `trip_team/world.py`), so the agent cannot rely on it. `test_output.json` is exactly what the agent returned, from `python run_agent_test.py <agent>`.
