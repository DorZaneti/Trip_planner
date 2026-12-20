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
          "traveler_ids": ["itai"]
        }
      ]
    },
    {
      "date": "2027-03-22",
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
          "activity_id": "A-ETH-08",
          "start": "15:00",
          "end": "17:00",
          "traveler_ids": ["noa", "dana", "yael"]
        },
        {
          "activity_id": "A-ETH-10",
          "start": "21:00",
          "end": "23:30",
          "traveler_ids": ["itai"]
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
          "activity_id": "A-ETH-07",
          "start": "20:30",
          "end": "23:30",
          "traveler_ids": ["itai"]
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
          "traveler_ids": ["itai"]
        }
      ]
    },
    {
      "date": "2027-03-25",
      "items": [
        {
          "activity_id": "A-ETH-06",
          "start": "12:00",
          "end": "13:30",
          "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
        }
      ]
    }
  ],
  "documents": [],
  "tradeoffs": [
    {
      "traveler_id": "all",
      "issue": "יעד ATH: הדרכון של יעל פג ב-2027-05-20",
      "decision": "ATH נפסל",
      "reason": "יוון באזור שנגן דורשת תוקף של לפחות 3 חודשים אחרי היציאה ב-2027-03-25, כלומר עד 2027-06-25. הדרכון של יעל לא עומד בכך."
    },
    {
      "traveler_id": "all",
      "issue": "יעד LON: אישור ETA, טיסות יקרות ולינה יקרה",
      "decision": "LON נפסל לטובת ETH",
      "reason": "לונדון דורשת ETA בעלות 75 ש\"ח לכל מטייל, טיסות הלוך-חזור של לפחות 2,700 ש\"ח לאדם, תחבורה מקומית של 70 ש\"ח ליום לאדם ולינה מינימלית של 5,680 ש\"ח. התוצאה קרובה מאוד למגבלת התקציב הקבוצתי ופוגעת בתקציב האישי של רן, ולכן ETH מתאים יותר."
    },
    {
      "traveler_id": "noa",
      "issue": "נועה רוצה שקט וטבע",
      "decision": "נועה ודנה בחדר זוגי במלון \"ים