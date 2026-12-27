```json
{
  "scenario_id": "s3",
  "status": "feasible",
  "destination": "ETH",
  "traveler_ids": [
    "noa",
    "dana",
    "itai",
    "ran",
    "yael"
  ],
  "transport": [
    {
      "transport_id": "T-ETH-F1",
      "date": "2027-03-21",
      "traveler_ids": [
        "noa",
        "dana",
        "itai",
        "ran",
        "yael"
      ]
    },
    {
      "transport_id": "T-ETH-R2",
      "date": "2027-03-25",
      "traveler_ids": [
        "noa",
        "dana",
        "itai",
        "ran",
        "yael"
      ]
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
          "traveler_ids": [
            "noa",
            "dana"
          ]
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
          "traveler_ids": [
            "itai",
            "ran"
          ]
        },
        {
          "room_type": "single",
          "traveler_ids": [
            "yael"
          ]
        }
      ]
    }
  ],
  "days": [
    {
      "date": "2027-03-21",
      "items": [
        {
          "activity_id": "A-ETH-08",
          "start": "10:00",
          "end": "12:00",
          "traveler_ids": [
            "noa",
            "dana",
            "itai",
            "ran",
            "yael"
          ]
        },
        {
          "activity_id": "A-ETH-06",
          "start": "12:30",
          "end": "14:00",
          "traveler_ids": [
            "noa",
            "dana",
            "itai",
            "ran",
            "yael"
          ]
        },
        {
          "activity_id": "A-ETH-04",
          "start": "17:00",
          "end": "19:00",
          "traveler_ids": [
            "noa",
            "dana",
            "itai",
            "ran",
            "yael"
          ]
        },
        {
          "activity_id": "A-ETH-07",
          "start": "20:30",
          "end": "23:30",
          "traveler_ids": [
            "itai",
            "ran",
            "yael"
          ]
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
          "traveler_ids": [
            "noa",
            "dana",
            "itai",
            "ran",
            "yael"
          ]
        },
        {
          "activity_id": "A-ETH-06",
          "start": "13:30",
          "end": "15:00",
          "traveler_ids": [
            "noa",
            "dana",
            "itai",
            "ran",
            "yael"
          ]
        },
        {
          "activity_id": "A-ETH-10",
          "start": "21:00",
          "end": "23:30",
          "traveler_ids": [
            "itai",
            "ran",
            "yael"
          ]
        }
      ]
    },
    {
      "date": "2027-03-23",
      "items": [
        {
          "activity_id": "A-ETH-01",
          "start": "08:30",
          "end": "11:30",
          "traveler_ids": [
            "noa",
            "dana",
            "itai",
            "ran",
            "yael"
          ]
        },
        {
          "activity_id": "A-ETH-06",
          "start": "12:00",
          "end": "13:30",
          "traveler_ids": [
            "noa",
            "dana",
            "itai",
            "ran",
            "yael"
          ]
        },
        {
          "activity_id": "A-ETH-08",
          "start": "14:00",
          "end": "16:00",
          "traveler_ids": [
            "noa",
            "dana",
            "itai",
            "ran",
            "yael"
          ]
        },
        {
          "activity_id": "A-ETH-07",
          "start": "20:30",
          "end": "23:30",
          "traveler_ids": [
            "itai",
            "ran",
            "yael"
          ]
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
          "traveler_ids": [
            "noa",
            "dana",
            "itai",
            "ran",
            "yael"
          ]
        },
        {
          "activity_id": "A-ETH-06",
          "start": "12:30",
          "end": "14:00",
          "traveler_ids": [
            "noa",
            "dana",
            "itai",
            "ran",
            "yael"
          ]
        },
        {
          "activity_id": "A-ETH-04",
          "start": "17:00",
          "end": "19:00",
          "traveler_ids": [
            "noa",
            "dana",
            "itai",
            "ran",
            "yael"
          ]
        },
        {
          "activity_id": "A-ETH-10",
          "start": "21:00",
          "end": "23:30",
          "traveler_ids": [
            "itai",
            "ran",
            "yael"
          ]
        }
      ]
    },
    {
      "date": "2027-03-25",
      "items": [
        {
          "activity_id": "A-ETH-08",
          "start": "09:30",
          "end": "11:30",
          "traveler_ids": [
            "noa",
            "dana",
            "itai",
            "ran",
            "yael"
          ]
        },
        {
          "activity_id": "A-ETH-06",
          "start": "12:00",
          "end": "13:30",
          "traveler_ids": [
            "noa",
            "dana",
            "itai",
            "ran",
            "yael"
          ]
        }
      ]
    }
  ],
  "documents": [],
  "tradeoffs": [
    {
      "traveler_id": "all",
      "issue": "אתונה (ATH) נפסלה: הדרכון של יעל פג ב-20.5.2027, ולפי הכלל צריך תוקף של לפחות 3 חודשים אחרי היציאה (עד 21.6.2027)",
      "decision": "הטיול הוא לאילת (ETH), שאין בו דרישת דרכון",
      "reason": "יעל לא יכולה להיכנס לאתונה עם הדרכון הנוכחי, ולכן אי אפשר לשלוח את הקבוצה לשם"
    },
    {
      "traveler_id": "all",
      "issue": "לונדון (LON) אפשרית מבחינת דרכון (תוקף עד סוף השהות), אבל דורשת ETA לכל מטייל ויקרה בהרבה",
      "decision": "לא נבחרה לונדון",
      "reason": "טיסות של כ-1350 ש\"ח לאדם לכיוון, ETA של 75 ש\"ח לאדם, ועלות לינה ותחבורה מקומית גבוהה. התקציב מאפשר זאת, אבל אילת זולה יותר ואין בה דרישות מסמכים"
    },
    {
      "traveler_id": "noa",
      "issue": "נועה רוצה שקט וטבע, ואיתי רוצה חיי לילה",
      "decision": "נועה ודנה במלון השקט \"ים סוף\" על החוף, איתי ורן ויעל ב\"הטיילת\" שמול הברים. בערבי הבילוי נועה ודנה לא משתתפות בפעילויות הלילה",
      "reason": "כל אחד ישן בסביבה שמתאימה לו. נועה ודנה נהנות מהטבע (ג'יפים, שנורקלינג, שייט שקיעה) ומהספא, והעלות נשארת בתקציב"
    },
    {
      "traveler_id": "dana",
      "issue": "דנה לא יכולה לעלות יותר מ-10 מדרגות",
      "decision": "לא נבחרו המצפה התת-ימי (40 מדרגות) ואכסניית \"הר\" (24 מדרגות). נבחרו מלון עם 0 מדרגות ופעילויות עד 8 מדרגות",
      "reason": "כל המקומות שנבחרו עומדים במגבלת 10 המדרגות"
    },
    {
      "traveler_id": "itai",
      "issue": "איתי צמחוני, ורוב המסעדות באילת אינן מתאימות לצמחונים",
      "decision": "כל ארוחות הקבוצה במסעדה הצמחונית \"הפרדס\" (A-ETH-06). לא נבחרו מסעדת הדגים ומסעדת הבשרים",
      "reason": "זו המסעדה היחידה באילת שמתאימה לצמחונים, ולכן הקבוצה יכולה לאכול יחד. המחיר היא מגוון מצומצם של ארוחות"
    },
    {
      "traveler_id": "ran",
      "issue": "לרן תקציב אישי של 6,000 ש\"ח",
      "decision": "רן חולק חדר זוגי עם איתי ב-\"הטיילת\" (700 ש\"ח ללילה לחדר), כך שהוא משלם חצי מהחדר",
      "reason": "העלות האישית של רן היא כ-4,090 ש\"ח (טיסה הלוך-חזור 560, לינה 1,400, פעילויות וארוחות 2,130), ולכן היא נשארת מתחת לתקציב האישי"
    },
    {
      "traveler_id": "yael",
      "issue": "הדרכון של יעל פג ב-20.5.2027",
      "decision": "לא רלוונטי לטיול לאילת, כי אין דרישת דרכון לישראלים באילת. יעל מתארחת בחדר יחיד ב-\"הטיילת\"",
      "reason": "הדרכון מונע כניסה לאתונה, אבל לא משפיע על אילת. מומלץ לחדש את הדרכון לפני טיולים לחו\"ל"
    },
    {
      "traveler_id": "all",
      "issue": "שעות הטיסה החזרה והמלון",
      "decision": "טיסת חזור בשעה 19:30 ביום חמישי. יוצאים מהמלון בשעה 16:00, ולכן הפעילויות ביום חמישי מסתיימות עד 13:30",
      "reason": "צריך להגיע לשדה 180 דקות לפני ההמראה ולהוסיף 30 דקות נסיעה מהמלון"
    }
  ],
  "budget": {
    "total": 21050,
    "by_category": {
      "transport": 2800,
      "lodging": 8400,
      "activities": 9850,
      "documents": 0,
      "local_transport": 0
    }
  }
}
```