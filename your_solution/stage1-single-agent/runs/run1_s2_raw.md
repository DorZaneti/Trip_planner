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
      "date": "2027-03-12",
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
          "activity_id": "A-ETH-08",
          "start": "15:30",
          "end": "17:30",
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
      "date": "2027-03-15",
      "items": []
    }
  ],
  "documents": [],
  "tradeoffs": [
    {
      "traveler_id": "all",
      "issue": "יעד לונדון (LON) נבדק ונפסל",
      "decision": "לא נבחר LON",
      "reason": "טיסה הלוך וחזור בזול ביותר עולה 2,700 ₪ לאדם (13,500 ₪ לקבוצה), בתוספת 375 ₪ ל-ETA ומלון לארבעה לילות בזול ביותר (לפחות 5,680 ₪). סה\"כ חורג מתקציב הקבוצה של 17,500 ₪. בנוסף, לרן נשארים פחות מ-3,200 ₪ אחרי הטיסה והמלון."
    },
    {
      "traveler_id": "all",
      "issue": "יעד אתונה (ATH) נבדק ונפסל",
      "decision": "לא נבחר ATH",
      "reason": "כללי שנגן דורשים דרכון תקף 3 חודשים אחרי היציאה (עד 2027-06-15). הדרכון של יעל פג ב-2027-05-20, ולכן היא לא יכולה להיכנס לאתונה."
    },
    {
      "traveler_id": "dana",
      "issue": "דנה מוגבלת ל-10 מדרגות לכל היותר",
      "decision": "אכסניית \"הר\" (H-ETH-3, 24 מדרגות) ופעילות המצפה התת-ימי (A-ETH-03, 40 מדרגות) לא נכללו",
      "reason": "שתי האפשרויות חורגות מהמגבלה. כל המלונות והפעילויות בתוכנית הם עד 8 מדרגות (מלון H-ETH-1: 0, H-ETH-2: 4, שנורקלינג: 8)."
    },
    {
      "traveler_id": "noa",
      "issue": "נועה רוצה שקט וטבע",
      "decision": "נועה ודנה במלון \"ים סוף\" השקט (H-ETH-1). הפעילויות כוללות שנורקלינג, שייט שקיעה וספא שקטים, לצד טיול ג'יפים בהרי אילת",
      "reason": "הבחירה מכבדת את הרצון לשקט ולטבע. טיול הג'יפים לא שקט, אבל הוא הפעילות הטבעית הזולה והמתאימה ביותר ב-ETH."
    },
    {
      "traveler_id": "itai",
      "issue": "איתי רוצה חיי לילה וצמחוני",
      "decision": "איתי, רן ויעל במלון הטיילת (H-ETH-2) עם ברים בערב כל יום, ואכילה ב\"הפרדס\" (A-ETH-06), המסעדה הצמחונית היחידה ב-ETH",
      "reason": "חיי הלילה בטיילת מתאימים לאיתי. לא נמצאה ארוחת ערב צמחונית בנתונים, ואין ארוחה ביום שבת (כל המסעדות סגורות בשבת או שאינן פתוחות בשבת), ולכן ארוחת שבת לא נכללה."
    },
    {
      "traveler_id": "ran",
      "issue": "תקציב אישי מוגבל של 3,200 ₪",
      "decision": "הטיסה נפסלה לטובת אוטובוס (T-ETH-B1 / T-ETH-B2), ומלון H-ETH-2 בחדר זוגי עם איתי",
      "reason": "סך ההוצאה האישית של רן: אוטובוס 240 ₪, לינה 1,400 ₪ (חלק מחדר זוגי), פעילויות 1,345 ₪. סה\"כ 2,985 ₪, מתחת לתקציב."
    },
    {
      "traveler_id": "yael",
      "issue": "הדרכון של יעל פג ב-2027-05-20",
      "decision": "יעל נשארת בתוכנית ETH",
      "reason": "ל-ETH אין דרישת דרכון (passport: null) ואין מסמכים נדרשים, ולכן התוקף של הדרכון לא מגביל את הטיול הזה."
    },
    {
      "traveler_id": "all",
      "issue": "טיסות פנימיות מול אוטובוס",
      "decision": "נבחר אוטובוס בהלוך ובחזור לכל מטייל",
      "reason": "האוטובוס עולה 120 ₪ לאדם לכל כיוון, לעומת 280 ₪ בטיסה פנימית. בתוכנית זו האוטובוס מתאים לכל הימים (כולל יום חמישי והשני), ונשאר מקום בתקציב הקבוצתי."
    }
  ],
  "budget": {
    "total": 15565,
    "by_category": {
      "transport": 1200,
      "lodging": 8400,
      "activities": 5965,
      "documents": 0,
      "local_transport": 0
    }
  }
}
```