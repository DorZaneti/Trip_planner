# סוכן הנסיעות (Orchestrator)

## תפקיד
מנהל את ארבעת הסוכנים: מחלק להם משימות, מקבל את ההצעות ואת הפסילות, מחזיר לתיקון עד 3 סבבים, ומחליט אם התוכנית מוכנה או שצריך לפנות לנועה.

## איך זה בנוי
סוכן הנסיעות הוא גרף ב-LangGraph (`StateGraph`, בקובץ `yourProjectCode/trip_team/graph.py`). כל סוכן הוא צומת בגרף, ומצב הגרף (`TripState`) הוא "השולחן" של סוכן הנסיעות: מה כל סוכן הציע, מי פסל ולמה, באיזה סבב אנחנו, ומה ההוראה הבאה לכל סוכן.

**חלוקת עבודה בין קוד למודל:**
- **הקוד מחליט** כל מה שאפשר להחליט לפי עובדות: אילו יעדים אפשריים בכלל (סינון), מי צריך לתקן, מתי עוצרים, ומתי עוברים למודל החזק.
- **המודל של סוכן הנסיעות** נקרא רק כשהתשובה היא infeasible. אז הוא מנסח לנועה מה לא מתקיים ושואל אותה שאלה אחת. הקריאה הזו רצה תמיד על המודל החזק (Sonnet), כי זו ההחלטה שנועה תקרא.

## הוראות (הפרומפט המלא)
הפרומפט הזה משמש כשאין תוכנית שעומדת בכל האילוצים:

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

### עריכת הפשרות (tradeoffs) לפני שהתוכנית יוצאת
כל סוכן כותב הערות משלו, ולכן יש חזרות. לפני שהתוכנית יוצאת, סוכן הנסיעות (Haiku) עורך אותן לרשימה אחת קצרה. את הפשרה על בחירת היעד הקוד כותב לבד מתוך הסינון, כדי שהיא לא תהיה שגויה. בדיקה בקוד: אסור שבפשרה יופיע מספר שלא הופיע בקלט. אם מופיע, העריכה עוברת ל-Sonnet, ואם גם זה נכשל, נשארות ההערות המקוריות.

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

## אפשרויות נוספות בלי חריגה
אם יותר מיעד אחד עומד בכל האילוצים, הצוות בונה תוכנית מלאה גם ליעד השני, והיא נכנסת לשדה `other_options` (נוסף על הפורמט, לא במקום). התוכנית הראשית נשארת אחת ו-`feasible`, והפשרה על בחירת היעד מראה לנועה את שני המחירים, כדי שהיא תוכל לבחור.

## סדר עבודה ותלויות
1. **סינון בקוד** (`screen_destinations`): לכל יעד בודקים חו"ל, דרכונים, והעלות המינימלית בלי פעילויות מול התקציב והתקרות האישיות.
2. **לוגיסטיקה** קודם: יעד, תחבורה, מלון וחדרים. המסלול תלוי בשעות ההגעה והיציאה ובמלון.
3. **מסלול**: פעילויות לכל יום, לפי השעות שהקוד חישב מתוך הלוגיסטיקה, ולפי התקציב שנשאר.
4. **תקציב וכללים במקביל**: שניהם בודקים את התוכנית המלאה, ואף אחד מהם לא משנה אותה.
5. **החלטה**: אם שניהם אישרו, התוכנית מוכנה. אם מישהו פסל, מחזירים לתיקון.

## איך הוא מנהל פסילות
- הפסילה כוללת `problems` (מה הבודק הרשמי מצא), `fix_owner` (מי צריך לתקן) ו-`suggestions` (הצעות קונקרטיות).
- סוכן הנסיעות שולח לסוכן האחראי הוראה עם ההפרות, ההצעות וההצעה הקודמת שלו, ומבקש לתקן רק את מה שנפסל.
- אם הלוגיסטיקה מתקנת (מלון או טיסה חדשים), גם המסלול נבנה מחדש, כי הוא תלוי בהם.
- **מגבלה: עד 3 סבבים.** אם אותו סוכן נפסל פעמיים, הניסיון הבא שלו רץ על המודל החזק.
- אם אחרי 3 סבבים עדיין יש פסילה, הוא לא מתפשר בשקט: הוא עוצר (`escalate`) ופונה לנועה עם חלופות.

## איך הסוכנים מדברים
הסוכנים לא מדברים זה עם זה. כל הודעה עוברת דרך מצב הגרף של סוכן הנסיעות, וכל הודעה נכתבת ל-`trace`: מי (`agent`), מה (`action`: propose, veto, revise, approve, escalate), באיזה סבב (`round`), משפט סיכום (`summary`), ועל איזה מודל זה רץ (`model`).

## המודל המדורג
כל סוכן מתחיל על Haiku. הקוד מעביר ל-Sonnet רק כש:
- הפלט לא תואם את המבנה (JSON שבור או חתוך),
- אותו סוכן נפסל פעמיים,
- סוכן הנסיעות צריך לנסח החלטת infeasible לנועה.
