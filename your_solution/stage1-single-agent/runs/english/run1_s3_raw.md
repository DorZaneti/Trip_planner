```json
{
  "scenario_id": "s3",
  "status": "feasible",
  "destination": "ETH",
  "traveler_ids": ["noa", "dana", "itai", "ran", "yael"],
  "transport": [
    {
      "transport_id": "T-ETH-F1",
      "date": "2027-03-21",
      "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
    },
    {
      "transport_id": "T-ETH-R2",
      "date": "2027-03-25",
      "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
    }
  ],
  "lodging": [
    {
      "hotel_id": "H-ETH-1",
      "check_in": "2027-03-21",
      "check_out": "2027-03-25",
      "rooms": [
        {
          "room_type": "double",
          "traveler_ids": ["noa", "dana"]
        }
      ]
    },
    {
      "hotel_id": "H-ETH-2",
      "check_in": "2027-03-21",
      "check_out": "2027-03-25",
      "rooms": [
        {
          "room_type": "double",
          "traveler_ids": ["itai", "ran"]
        },
        {
          "room_type": "single",
          "traveler_ids": ["yael"]
        }
      ]
    }
  ],
  "days": [
    {
      "date": "2027-03-21",
      "items": [
        {
          "activity_id": "A-ETH-01",
          "start": "09:30",
          "end": "12:30",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        },
        {
          "activity_id": "A-ETH-06",
          "start": "13:00",
          "end": "14:30",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        },
        {
          "activity_id": "A-ETH-04",
          "start": "17:00",
          "end": "19:00",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        },
        {
          "activity_id": "A-ETH-07",
          "start": "20:30",
          "end": "23:30",
          "traveler_ids": ["itai", "ran", "yael"]
        }
      ]
    },
    {
      "date": "2027-03-22",
      "items": [
        {
          "activity_id": "A-ETH-02",
          "start": "08:00",
          "end": "13:00",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        },
        {
          "activity_id": "A-ETH-06",
          "start": "13:30",
          "end": "15:00",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        },
        {
          "activity_id": "A-ETH-10",
          "start": "21:00",
          "end": "23:30",
          "traveler_ids": ["itai", "ran", "yael"]
        }
      ]
    },
    {
      "date": "2027-03-23",
      "items": [
        {
          "activity_id": "A-ETH-08",
          "start": "10:00",
          "end": "12:00",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        },
        {
          "activity_id": "A-ETH-06",
          "start": "12:30",
          "end": "14:00",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        },
        {
          "activity_id": "A-ETH-07",
          "start": "20:30",
          "end": "23:30",
          "traveler_ids": ["itai", "ran", "yael"]
        }
      ]
    },
    {
      "date": "2027-03-24",
      "items": [
        {
          "activity_id": "A-ETH-01",
          "start": "09:00",
          "end": "12:00",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        },
        {
          "activity_id": "A-ETH-06",
          "start": "12:30",
          "end": "14:00",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        },
        {
          "activity_id": "A-ETH-04",
          "start": "17:00",
          "end": "19:00",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        },
        {
          "activity_id": "A-ETH-10",
          "start": "21:00",
          "end": "23:30",
          "traveler_ids": ["itai", "ran", "yael"]
        }
      ]
    },
    {
      "date": "2027-03-25",
      "items": [
        {
          "activity_id": "A-ETH-08",
          "start": "10:00",
          "end": "12:00",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        },
        {
          "activity_id": "A-ETH-06",
          "start": "12:30",
          "end": "14:00",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        }
      ]
    }
  ],
  "documents": [],
  "tradeoffs": [
    {
      "traveler_id": "yael",
      "issue": "הדרכון של יעל פג ב-20 במאי 2027, ולכן יעל לא יכלה לנסוע לאתונה. אתונה דורשת תוקף של לפחות 3 חודשים אחרי היציאה, כלומר עד 21 ביוני 2027",
      "decision": "נבחר יעד בלי דרישת דרכון כזו. ETH הוא יעד מקומי ואין בו דרישת דרכון",
      "reason": "בלי זה לא ניתן לצאת לאתונה עם כל הקבוצה. אתונה נפסלה על בסיס כלל הדרכון, לא בגלל מחיר"
    },
    {
      "traveler_id": "all",
      "issue": "לונדון אפשרית מבחינת מסמכים (ETA 75 ₪ לכל מטייל, והדרכונים תקפים לכל השהות), אך היא יקרה מאוד",
      "decision": "לא נבחרה לונדון",
      "reason": "טיסה הלוך-ושוב זולה ביותר היא 2,700 ₪ למטייל, כלומר כ-13,500 ₪ לחמישה, בתוספת 375 ₪ ל-ETA ומלון. הדבר מקרב את הטיול לתקציב הקבוצתי ויוצר חוסר איזון בתקציב האישי של רן"
    },
    {
      "traveler_id": "dana",
      "issue": "דנה לא יכולה לעלות על יותר מ-10 מדרגות",
      "decision": "מלון H-ETH-1 (0 מדרגות) ובלי המצפה התת-ימי A-ETH-03 (40 מדרגות). כל הפעילויות שדנה משתתפת בהן הן עד 8 מדרגות",
      "reason": "כך נשמרת הגישה לכל מקום בלי עליות מדרגות"
    },
    {
      "traveler_id": "noa",
      "issue": "נועה רוצה שקט וטבע",
      "decision": "נועה ודנה במלון השקט H-ETH-1 על החוף, בלי ברים. בתוכנית יש ג'יפים בהרי אילת ושנורקלינג, ושייט שקיעה שקט",
      "reason": "המלון והפעילויות מתאימים לשקט ולטבע, והעלות נשארת בתקציב"
    },
    {
      "traveler_id": "itai",
      "issue": "איתי רוצה חיי לילה ורוצה לאכול צמחוני",
      "decision": "איתי, רן ויעל מתארחים במלון H-ETH-2 שליד הטיילת, ויש להם ברים בערבים (A-ETH-07, A-ETH-10). כל ארוחות הקבוצה הן ב-A-ETH-06, המסעדה הצמחונית היחידה בעיר",
      "reason": "הבילוי הלילי ממוקם איפה שאיתי רוצה, והארוחות מתאימות לתזונה שלו. נועה ודנה אינן משתתפות בערבים הרועשים"
    },
    {
      "traveler_id": "ran",
      "issue": "לרן תקציב אישי של 6,000 ₪",
      "decision": "רן משתתף בפעילויות הקבוצה ובערבי הבילוי, וחולק את החדר הזוגי עם איתי",
      "reason": "העלות האישית של רן מוערכת ב-3,930 ₪, כלומר בתוך התקציב האישי עם מרווח של 2,070 ₪"
    },
    {
      "traveler_id": "all",
      "issue": "בחירת טיסה או אוטובוס",
      "decision": "נבחרו טיסות (F1 בבוקר ו-R2 בערב) במקום אוטובוס",
      "reason": "הטיסה חוסכת כארבע שעות בכל כיוון. ההפרש בעלות הוא 160 ₪ למטייל הלוך-ושוב, והתקציב הקבוצתי מאפשר זאת"
    },
    {
      "traveler_id": "all",
      "issue": "תוכנית יום חמישי ושעת החזרה",
      "decision": "טיסת חזרה בשעה 19:30, כך שיש לצאת מהמלון בשעה 16:00 (buffer של 180 דקות בשדה ו-30 דקות העברה). הפעילויות של היום מסתיימות עד 14:00",
      "reason": "כך מובטחת הגעה לשדה בזמן לפי כללי ה-buffer"
    }
  ],
  "budget": {
    "total": 20250,
    "by_category": {
      "transport": 2800,
      "lodging": 8400,
      "activities": 9050,
      "documents": 0,
      "local_transport": 0
    }
  }
}
```