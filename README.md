# Trip Planner: צוות סוכנים שמתכנן טיול קבוצתי

**מה בנינו:** צוות של 5 סוכנים שמתכנן טיול של 5 ימים ל-5 מטיילים. סוכן נסיעות (מנהל) מחלק עבודה לארבעה סוכנים: לוגיסטיקה, מסלול, תקציב וכללים. שני הבודקים רשאים לפסול על הפרה של אילוץ קשיח, ואז ההצעה חוזרת לתיקון, עד 3 סבבים. כשיותר מיעד אחד עומד בכל האילוצים, הצוות בונה תוכנית גם ליעד השני (`other_options`), כדי שנועה תשווה מחירים. כשאי אפשר לעמוד בכל האילוצים, הצוות בונה לפחות 2 חלופות מלאות ושואל את נועה על מה לוותר. המקרה היחיד שבו אין חלופות הוא כשאין תחבורה בתאריכי הטיול, ואז נועה מקבלת הצעה לתאריכים קרובים.

**כלי ומודל:** Python 3.13 עם LangGraph (הגרף של סוכן הנסיעות) ו-LangChain (`create_agent` לכל סוכן, עם פלט מובנה ב-Pydantic). המודל הוא Claude במבנה מדורג: כל סוכן מתחיל על Haiku, והקוד מעביר ל-Sonnet רק כשהפלט שבור, כשאותו סוכן נפסל פעמיים, או כשצריך לנסח לנועה החלטת infeasible. כל בדיקה שאפשר לעשות בקוד נעשית בקוד, בעזרת הבודק הרשמי.

**איך מריצים:**
```
cd your_solution/yourProjectCode
pip install -r requirements.txt        # ומעתיקים את .env.example ל-.env עם ANTHROPIC_API_KEY
python run_trip.py all                 # כותב את your_solution/outputs/
python ../../instructions_and_data/selfValidationTool/validate.py ../outputs
```
פרטים נוספים, כולל הרצה של סוכן בודד: [`your_solution/yourProjectCode/README.md`](your_solution/yourProjectCode/README.md).

## שפה
הפרומפטים של הצוות כתובים באנגלית. כל מה שהסוכנים כותבים לנועה, כמו הפשרות, השאלה והסיכומים ביומן, נשאר בעברית. הפרומפט של שלב 1 נשאר בעברית, כי יומן הכשלים מצטט הרצות שנעשו איתו.

## תוצאות ה-eval
הצוות עבר את הבודק הרשמי ב-12 מתוך 12 הרצות, סוכן יחיד עם מודל מדורג ב-7 מתוך 12, והסוכן היחיד משלב 1 ב-3 מתוך 12. העלות להרצה של הצוות ושל הסוכן המדורג כמעט זהה (0.096$ מול 0.093$), ולכן לכל תוכנית תקינה הצוות זול יותר (0.096$ מול 0.159$). ה-eval נמדד ב-22.12, כשהפרומפטים של הצוות עוד היו בעברית. אחרי המעבר לאנגלית, s1 עד s4 רצו שוב ועוברים את הבודק, אבל לא חזרנו על 12 ההרצות. הטבלה המלאה והמסקנה: [`your_solution/eval/README.md`](your_solution/eval/README.md).

## איפה מה
| שלב | תיקייה |
|---|---|
| 1. סוכן יחיד ויומן כשלים | [`your_solution/stage1-single-agent/`](your_solution/stage1-single-agent/) |
| 2. תכנון הצוות | [`your_solution/stage2-team-design/`](your_solution/stage2-team-design/) |
| 3. כל סוכן ובדיקה שלו | [`your_solution/stage3-agents/`](your_solution/stage3-agents/) |
| 4. סוכן הנסיעות, זרימה וכללים | [`your_solution/stage4-travel-agent/`](your_solution/stage4-travel-agent/) |
| תוצרים לארבעת התרחישים | [`your_solution/outputs/`](your_solution/outputs/) |
| Eval: הצוות מול הסוכן היחיד, 3 הרצות לתרחיש | [`your_solution/eval/`](your_solution/eval/) |

---
חומרי האתגר (`instructions_and_data/`) הם של Place IL. © Place IL
