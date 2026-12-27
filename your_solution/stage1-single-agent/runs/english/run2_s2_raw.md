```json
{
  "scenario_id": "s2",
  "status": "feasible",
  "destination": "ETH",
  "traveler_ids": ["noa", "dana", "itai", "ran", "yael"],
  "transport": [
    {
      "transport_id": "T-ETH-B1",
      "date": "2027-03-11",
      "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
    },
    {
      "transport_id": "T-ETH-B2",
      "date": "2027-03-15",
      "traveler_ids": ["noa", "dana", "itai", "ran", "yael"]
    }
  ],
  "lodging": [
    {
      "hotel_id": "H-ETH-1",
      "check_in": "2027-03-11",
      "check_out": "2027-03-15",
      "rooms": [
        {
          "room_type": "double",
          "traveler_ids": ["noa", "dana"]
        }
      ]
    },
    {
      "hotel_id": "H-ETH-2",
      "check_in": "2027-03-11",
      "check_out": "2027-03-15",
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
      "date": "2027-03-11",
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
        }
      ]
    },
    {
      "date": "2027-03-12",
      "items": [
        {
          "activity_id": "A-ETH-02",
          "start": "08:00",
          "end": "13:00",
          "traveler_ids": ["noa", "dana", "itai", "yael"]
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
      "date": "2027-03-13",
      "items": [
        {
          "activity_id": "A-ETH-01",
          "start": "09:00",
          "end": "12:00",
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
      "date": "2027-03-14",
      "items": [
        {
          "activity_id": "A-ETH-08",
          "start": "10:00",
          "end": "12:00",
          "traveler_ids": ["noa", "dana", "yael"]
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
      "date": "2027-03-15",
      "items": []
    }
  ],
  "documents": [],
  "tradeoffs": [
    {
      "traveler_id": "noa",
      "issue": "נועה רוצה שקט וטבע, ואיתי רוצה חיי לילה באותו טיול",
      "decision": "נועה ודנה במלון \"ים סוף\" השקט (קרקע, 0 מדרגות). איתי, רן ויעל במלון \"הטיילת\" שליד הברים. בפעילויות הטבע והשקט (ג'יפים, שנורקלינג, ספא) נועה משתתפת עם כולם, והלילות הרועשים מופרדים",
      "reason": "כל אחד ישן בסביבה שמתאימה לו, והפעילויות המשותפות נשארות בתוך התקציב"
    },
    {
      "traveler_id": "noa",
      "issue": "יעד אתונה ולונדון נבדקו והוצאו מהתכנון",
      "decision": "נבחרה אילת (ETH)",
      "reason": "אתונה: הדרכון של יעל פג ב-20/05/2027, פחות משלושה חודשים אחרי היציאה (נדרש עד 15/06/2027), ולכן אסור לה להיכנס לאזור שנגן. לונדון: כרטיסי טיסה של כ-1,350 עד 1,450 ש\"ח לאדם לכיוון, יחד עם מלונות ו-ETA לחמישה אנשים (75 ש\"ח לאדם), חורגים מתקציב הקבוצה של 17,500 ש\"ח"
    },
    {
      "traveler_id": "dana",
      "issue": "דנה לא יכולה לעלות על יותר מ-10 מדרגות",
      "decision": "נבחר מלון ללא מדרגות (H-ETH-1). לא נבחרו מלון H-ETH-3 (24 מדרגות), המצפה התת-ימי (40 מדרגות), ומלון שמיוחד בדרגות. כל הפעילויות של דנה עד 8 מדרגות",
      "reason": "כל המלונות והפעילויות שנבחרו עומדים במגבלת 10 המדרגות"
    },
    {
      "