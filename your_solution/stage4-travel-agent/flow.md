# תרשים זרימה

הגרף כפי שהוא בנוי בקוד (`yourProjectCode/trip_team/graph.py`). כל חץ הוא הודעה שעוברת דרך סוכן הנסיעות ונכתבת ל-trace.

```mermaid
flowchart TD
    S[תרחיש] --> SC[סינון בקוד:<br/>חו״ל, דרכונים, עלות מינימלית]
    SC --> Q{יש יעד שעומד<br/>בכל האילוצים?}

    Q -->|כן| D[סוכן הנסיעות: dispatch<br/>סבב 1]
    D --> L[לוגיסטיקה<br/>יעד, תחבורה, מלון, חדרים]
    L --> I[מסלול<br/>פעילויות לכל יום]
    I --> B[תקציב]
    I --> C[כללים]
    B --> X{סוכן הנסיעות: decide}
    C --> X
    X -->|שניהם approve| P[trip_plan feasible<br/>+ tradeoffs לנועה]
    X -->|veto, סבב < 3<br/>fix_owner = logistics| L
    X -->|veto, סבב < 3<br/>fix_owner = itinerary| I
    X -->|veto בסבב 3| E

    Q -->|לא| E[escalate:<br/>בונים חלופות]
    E --> R[לכל חלופה: תרחיש עם אילוץ אחד משוחרר<br/>budget / passport / abroad_only / everyone_travels]
    R --> T[אותו צוות, אותו גרף<br/>עד 3 סבבים לכל חלופה]
    T --> H[סוכן הנסיעות על Sonnet:<br/>violated_constraints + שאלה לנועה]
    H --> N[trip_plan infeasible<br/>+ לפחות 2 חלופות מלאות]
```

## מה רץ במקביל
התקציב והכללים רצים במקביל (שני ענפים בגרף), וסוכן הנסיעות מחכה לשניהם לפני שהוא מחליט.

## מודל לכל צומת
| צומת | מודל |
|---|---|
| סינון, decide, הרכבת התוכנית | קוד, בלי מודל |
| לוגיסטיקה, מסלול, תקציב, כללים | Haiku. עוברים ל-Sonnet אם הפלט שבור או אם אותו סוכן נפסל פעמיים |
| הסבר infeasible לנועה | Sonnet |
