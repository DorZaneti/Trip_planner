```json
{
  "scenario_id": "s3",
  "status": "feasible",
  "destination": "ETH",
  "traveler_ids": ["noa", "dana", "itai", "ran", "yael"],
  "transport": [
    {
      "transport_id": "T-ETH-B1",
      "date": "2027-03-21",
      "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
    },
    {
      "transport_id": "T-ETH-B2",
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
          "activity_id": "A-ETH-06",
          "start": "14:00",
          "end": "15:30",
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
          "activity_id": "A-ETH-01",
          "start": "08:30",
          "end": "11:30",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        },
        {
          "activity_id": "A-ETH-06",
          "start": "12:00",
          "end": "13:30",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        },
        {
          "activity_id": "A-ETH-08",
          "start": "14:00",
          "end": "16:00",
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
      "date": "2027-03-24",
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
          "activity_id": "A-ETH-10",
          "start": "21:00",
          "end": "23:30",
          "traveler_ids": ["itai", "ran", "yael"]
        }
      ]
    },
    {
      "date": "2027-03-25",
      "items": []
    }
  ],
  "documents": [],
  "tradeoffs": [
    {
      "traveler_id": "noa",
      "issue": "נועה רוצה שקט וטבע",
      "decision": "נועה ודנה במלון ״ים סוף״ (H-ETH-1, שקט, 0 מדרגות). הפעילויות כוללות שנורקלינג, טיול ג'יפים ושייט שקיעה",
      "reason": "המלון היחיד השקט שעומד באילוץ המדרגות של דנה והתקציב, והפעילויות הן טבע ושקט"
    },
    {
      "traveler_id": "itai",
      "issue": "איתי רוצה חיי לילה ותזונה צמחונית",
      "decision": "איתי, רן ויעל במלון ״הטיילת״ (H-ETH-2, 4 מדרגות). ערבי הבר (A-ETH-07, A-ETH-10) רק עם איתי, רן ויעל. כל הארוחות במסעדה צמחונית A-ETH-06",
      "reason": "הטיילת קרובה לברים, ורק A-ETH-06 מסומנת כצמחונית. מסעדות הבשר A-ETH-05 ו-A-ETH-09 לא נכללו"
    },
    {
      "traveler_id": "dana",
      "issue": "דנה לא יכולה לעלות על יותר מ-10 מדרגות",
      "decision": "לא נכללו המצפה התת-ימי (A-ETH-03, 40 מדרגות) ואכסניית ״הר״ (H-ETH-3, 24 מדרגות)",
      "reason": "כל המקומות שנבחרו הם עד 8 מדרגות, והמלונות הם עד 4 מדרגות"
    },
    {
      "traveler_id": "ran",
      "issue": "תקציב אישי מוגבל של 6,000 ₪",
      "decision": "רן נמצא בחדר משותף עם איתי במלון H-ETH-2, וההוצאה האישית שלו היא 3,425 ₪",
      "reason": "עלות החדר מתחלקת בין השוהים בו, וההוצאה נשארת מתחת לתקציב האישי"
    },
    {
      "traveler_id": "yael",
      "issue": "דרכון שפג ב-20 במאי 2027",
      "decision": "נבחר יעד ETH ולא ATH. ביעד LON נדרש ETA לכל מטייל",
      "reason": "באתונה (שנגן) הדרכון חייב להיות תקף 3 חודשים אחרי היציאה ב-25 במרץ, כלומר עד 25 ביוני 2027. יעל לא עומדת בתנאי. בלונדון הדרכון תקף לתקופת השהות, אבל יש עלות ETA של 375 ₪ והתקציב מאפשר בחירה טובה יותר באילת"
    }
  ],
  "budget": {
    "total": 17725,
    "by_category": {
      "transport": 1200,
      "lodging": 8400,
      "activities": 8125,
      "documents": 0,
      "local_transport": 0
    },
    "per_traveler": {
      "noa": 3425,
      "dana": 3425,
      "itai": 3425,
      "ran": 3425,
      "yael": 4025
    },
    "group_budget_ils": 30000,
    "personal_budget_check": {
      "ran": {
        "limit": 6000,
        "spent": 3425,
        "ok": true
      }
    }
  }
}
```