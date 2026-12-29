/* =========================================================
   D Consulting: interactions + EN/HE i18n
   English lives inline in index.html (captured on load);
   Hebrew strings live here. Toggle swaps innerHTML + dir.
   ========================================================= */
(function () {
  "use strict";

  /* ---------- Hebrew dictionary (keys match data-i18n) ---------- */
  var HE = {
    "nav.about": "אודות",
    "nav.services": "שירותים",
    "nav.platform": "הפלטפורמה",
    "nav.blog": "תובנות",
    "nav.qa": "שאלות ותשובות",
    "nav.jobs": "דרושים",
    "nav.approach": "הגישה",
    "nav.results": "תוצאות",
    "nav.contact": "צור קשר",
    "nav.cta": "דברו איתנו",

    "hero.eyebrow": "ניהול תשואה וניהול ערוצי מכירה למלונות ולמקומות אירוח, מאז 2016",
    "hero.title": "יותר הכנסות מכל ערוץ.",
    "hero.lead": "אנחנו מנהלים איתכם את המחירים ואת ערוצי המכירה, בעזרת מערכות שפיתחנו בעצמנו: <a href='#platform'>Pacer</a> חוזה ביקוש וממליצה על מחירים, ו-<a href='#platform'>OpenBook</a> מנתחת את ההזמנות שלכם. אנחנו בודקים את ההמלצות, ואת ההחלטות מקבלים יחד איתכם.",
    "hero.cta1": "קבעו שיחת ייעוץ",
    "hero.cta2": "לשירותים שלנו",
    "hero.card.label": "הכנסות · הרבעון הנוכחי",
    "hero.card.direct": "ישיר",

    "about.kicker": "מי אנחנו",
    "about.h2": "שותפים לצמיחה ולחדשנות בתעשיית האירוח.",
    "about.p1": "מאז 2016 D Consulting עובדת עם מלונות ונכסי אירוח בישראל, באירופה, בארצות הברית, במקסיקו ובתאילנד. החברה עוסקת בניהול תשואה, בניהול ערוצי מכירה ובטכנולוגיית תיירות.",
    "about.p2": "הגישה שלנו משלבת יצירת פתרונות ייחודיים המותאמים אישית לכל לקוח, יחד עם הידע והניסיון להבטיח את התוצאות הטובות ביותר. אנחנו חלק אינטגרלי מצוות השיווק שלכם, מרמת האסטרטגיה ועד רמת הביצוע, עם מענה מהיר ומיידי לכל שאלה ובקשה.",
    "about.p3": "מה שמניע אותנו הוא הרצון לשנות את הסטטוס קוו: חשיבה יצירתית ולמידה מתמדת. לאורך השנים פיתחנו מגוון שיטות וכלים ייחודיים, המבוססים על הבנה מעמיקה של ניהול ערוצי מכירה מקוונים ושל ההתנהגות הצרכנית, יחד עם היכרות קרובה עם השוק המקומי.",
    "about.p4": "אנחנו מציעים פתרון 360° אמיתי: ניהול ערוצי מכירה, ניהול תשואה ותמחור, הזמנות ישירות, Meta Search, טכנולוגיה ואנליטיקה, והדרכות.",
    "about.founderRole": "מייסד ומנכ\"ל",
    "about.tick1": "מאסטרטגיה ועד ביצוע מעשי",
    "about.tick2": "טכנולוגיית הכנסות ייחודית בעלת למידה עצמית",
    "about.tick3": "היכרות עמוקה עם השוק המקומי",
    "about.tick4": "פתרון דיגיטלי 360° אמיתי",

    "services.kicker": "מה אנחנו עושים",
    "services.h2": "השירותים שלנו",
    "services.sub": "פתרון 360°: בחרו את המודולים שאתם צריכים, או תנו לנו לנהל מקצה לקצה.",
    "svc.1.t": "ניהול ערוצי מכירה והקמת ערוצים",
    "svc.1.d": "הקמה ואופטימיזציה של הנוכחות שלכם ב-Booking.com, Airbnb, Expedia ועוד: הקמת פרופיל, תכנים, תכניות תעריף וסנכרון מלא ל-PMS / מנהל הערוצים.",
    "svc.2.t": "ניהול תשואה ותמחור",
    "svc.2.d": "ניהול תשואה ואסטרטגיית תמחור מלאה לכל ערוץ וקהל יעד, בהתחשב במחירים, תפוסות, מוניטין ותקציב, למקסום הרווח.",
    "svc.3.t": "הזמנות ישירות ואתר הבית",
    "svc.3.d": "הגדלת הכנסות ללא עמלות: אופטימיזציה של מנוע ההזמנות, שיפור המרות, קמפיינים ממוקדים ותוכניות נאמנות לאתר שלכם.",
    "svc.4.t": "Meta Search",
    "svc.4.d": "שתופיעו ותוזמנו ישירות דרך Google Hotel Ads, Trivago, TripAdvisor ומנועי מטא נוספים.",
    "svc.5.t": "טכנולוגיה ואנליטיקה",
    "svc.5.d": "כלים ייחודיים בעלי למידה עצמית שחוזים ביקוש, קוראים את נתוני ההזמנות שלכם והופכים אותם להחלטות על תמחור ועל ניהול ערוצי המכירה.",
    "svc.6.t": "הדרכות וליווי שוטף",
    "svc.6.d": "הדרכות צוות, דוחות ביצועים שבועיים, דוח חודשי מפורט ופגישות אסטרטגיות שוטפות.",

    "logos.clients": "מלווים מלונות וקבוצות אירוח",
    "logos.platforms": "הערוצים והפלטפורמות שאנחנו מנהלים",

    "tool.more": "לפרטים נוספים",
    "platform.kicker": "טכנולוגיה שפיתחנו",
    "platform.h2": "לא מצאנו את הכלים שחיפשנו. אז בנינו אותם.",
    "platform.sub": "רוב חברות הייעוץ עובדות עם מה שהשוק נותן להן. אנחנו נתקלנו שוב ושוב באותן מגבלות, ולכן בנינו מערכות משלנו. הן לומדות מכל נכס, בכל שבוע, ומשתפרות ככל שהן פועלות לאורך זמן.",

    "tool.1.t": "ניהול תשואה שלומד.",
    "tool.1.d": "מערכת ניהול תשואה בעלת למידה עצמית, שחוזה ביקוש וממליצה על תמחור לכל נכס בכל שבוע, ואז מבקרת את ההמלצות של עצמה כדי לאתר היכן טעתה.",
    "tool.1.p1": "<b>חיזוי מהנתונים שלכם:</b> עקומות איסוף הזמנות (pickup) שנבנות לכל נכס בנפרד מנתוני OTB רב-שנתיים, ולא מממוצעי שוק גנריים.",
    "tool.1.p2": "<b>מודעוּת לשינויי שוק:</b> המערכת משקללת מחדש את משקל העונות כשהשוק משתנה, כך ששנה חריגה אחת לא מרעילה את המודל.",
    "tool.1.p3": "<b>היא מבקרת את עצמה:</b> שכבה ייעודית מנקדת המלצות עבר ומכיילת את המודל אוטומטית.",
    "tool.1.p4": "<b>פועלת לפי לוח זמנים:</b> התהליך השבועי רץ בענן ומגיע כדשבורד מוכן להחלטה.",

    "tool.2.t": "היסטוריית ההזמנות שלכם כבר מכילה את התשובות.",
    "tool.2.d": "אנליטיקת הזמנות שקוראת קובץ ייצוא כמעט מכל מערכת ניהול או ערוץ מכירה, והופכת אותו לתמונה שרוב בעלי הנכסים לא זוכים לראות.",
    "tool.2.p1": "<b>אגנוסטית למקור:</b> מזהה את הפורמט ומנרמלת אותו, כך שנתונים ממערכות שונות הופכים סוף-סוף להשוואתיים.",
    "tool.2.p2": "<b>השאלות שבאמת חשובות:</b> תמהיל ערוצים, מרחק ההזמנה מראש, אורך שהייה, ביצועי סוגי חדרים ועונתיות.",
    "tool.2.p3": "<b>ביטולים, בכימות:</b> היכן באמת נאבדות ההכנסות, לפי ערוץ ולפי חלון ההזמנה.",
    "tool.2.p4": "<b>רצה בדפדפן שלכם:</b> הניתוח מתבצע במחשב שלכם; הנתונים לא עוזבים אותו.",

    "shot.demo": "נתוני הדגמה",
    "shot.zoom": "הגדלת התמונה",
    "shot.close": "סגירה",
    "shot.1": "מסך הפתיחה של Pacer: החודש מול היעד, מה נוסף השבוע וההמלצות לשבוע.",
    "shot.2": "הדשבורד של OpenBook: המדדים המרכזיים ולוח ההזמנות, לילה אחרי לילה.",
    "shot.3": "לוח השנה של OpenBook: הכנסה, תפוסה ומחיר ממוצע לכל לילה, עם האירועים בעיר.",
    "shot.4": "אותו לוח שנה בטלפון.",
    "shot.5": "מסך הקצב: לילות שבהם הביקוש גבוה מהרגיל, ומצב כל חודש היום מול השנה שעברה.",
    "shot.6": "מול השוק: מה השתנה מאז הבדיקה הקודמת, לכל נכס.",

    "tool.4.tag": "קצב",
    "tool.4.t": "כל לילה מול אותה נקודה בשנה שעברה.",
    "tool.4.d": "מסך קצב שמשווה את ההזמנות של השנה למה שהיה באותה נקודה בשנה שעברה, לילה אחרי לילה, ומסמן את הלילות שבהם הביקוש גבוה מהרגיל.",
    "tool.5.tag": "מול השוק",
    "tool.5.t": "התנאים שלכם מול המתחרים.",
    "tool.5.d": "מבצעים, תנאי ביטול ושיעור ההמרה ב-Booking.com לכל נכס, מול המתחרים שלו, ומה השתנה מאז הבדיקה הקודמת.",

    "tool.3.tag": "דיווח אוטומטי",
    "tool.3.t": "כל לקוח, אותה משמעת, בכל שבוע.",
    "tool.3.d": "דוחות קצב שבועיים וניתוחי עומק חודשיים נבנים אוטומטית מנתונים חיים, ואז עוברים בדיקה אנושית לפני שהם מגיעים אליכם. העקביות היא המוצר.",
    "tool.3.p1": "<b>קצב שבועי:</b> היכן עומד החודש מול היעד, ומה בדיוק השתנה מאז השבוע שעבר.",
    "tool.3.p2": "<b>ניתוח עומק חודשי:</b> ביצועי ערוצים, תמהיל סוגי חדרים ועמלות, מוצלבים מול נתוני המקור.",
    "tool.3.p3": "<b>כתוב כדי להיקרא:</b> המספרים מגיעים עם הפרשנות, לא כגיליון נתונים גולמי.",
    "tool.3.p4": "<b>נבדק, לא נשלח בעיוורון:</b> האוטומציה מרכיבה; שיקול הדעת נשאר אנושי.",

    "quote.text": "העבודה עם איתי הגדילה את ההכנסות שלנו בלפחות 25%. תשומת הלב שלו לפרטים והידע שלו בשוק האירוח הופכים אותו למיוחד כמנהל הכנסות ושיווק דיגיטלי. איתי, עם העבודה הקשה והשירות האישי המצוין שלך, אתה נכס לכל צוות, ותענוג אמיתי לעבוד איתך.",
    "quote.role": "מנהל מלון · YMCA Three Arches",
    "examples.h2": "דוגמאות מהעבודה שלנו",
    "examples.l.goal": "המטרה",
    "examples.l.did": "מה עשינו",
    "examples.1.w1": "הכנסה כוללת",
    "examples.1.w2": "לילות חדר שנמכרו",
    "examples.2.n1": "פי 4",
    "examples.2.w1": "הכנסה מהזמנות און ליין, מבסיס נמוך",
    "examples.2.w2": "הכנסה כוללת של המלון, כולל מזון ומשקאות",
    "examples.l.per": "התקופה",
    "examples.1.t": "מלון עם פחות מ-20 חדרים ביוון",
    "examples.1.goal": "להגדיל את ההכנסה בעונה השנייה של המלון.",
    "examples.1.did": "קבענו יעד הכנסה לכל חודש, עקבנו אחרי ההזמנות בכל שבוע ועדכנו את המחירים בהתאם.",
    "examples.1.per": "1 במאי עד 10 באוקטובר 2026, לעומת אותם תאריכים ב-2025, העונה הראשונה של המלון.",
    "examples.2.t": "מלון עם כ-50 חדרים בקפריסין",
    "examples.2.goal": "להגדיל את מכירות האון ליין.",
    "examples.2.did": "עדכנו מחירים ובנינו מבצעים באתרי ההזמנות.",
    "examples.2.per": "ספטמבר ואוקטובר 2026, לעומת אותם חודשים ב-2025. העבודה התחילה במאי 2026, וכ-90% מההכנסה מהזמנות און ליין לחודשים האלה נוספו מסוף מאי ואילך.",

    "approach.kicker": "איך אנחנו עובדים",
    "approach.h2": "מהאסטרטגיה ועד הביצוע.",
    "step.1.t": "להבין",
    "step.1.d": "לומדים את הנכס, השוק, תמהיל האורחים והיעדים שלכם, ובונים תכנית שיווק והכנסות מפורטת עם תקציב.",
    "step.2.t": "להקים",
    "step.2.d": "מקימים ומחברים את הערוצים, התכנים, התמחור והטכנולוגיה: נוכחות מקצועית ומסונכרנת מהיום הראשון.",
    "step.3.t": "לייעל",
    "step.3.d": "מנהלים ומשפרים לאורך הערוצים והעונות, כדי להגדיל את החשיפה, הנראות והביקוש הישיר.",
    "step.4.t": "לדווח ולצמוח",
    "step.4.d": "דיווח שבועי, ניתוח עומק חודשי ועבודה משותפת עם כל הגורמים הרלוונטיים, תמיד בהתאם לאסטרטגיה.",

    "results.h2": "מארצות הברית ועד תאילנד.",
    "map.lead": "צברנו ניסיון בישראל, ברחבי אירופה, בארצות הברית, במקסיקו ובתאילנד, עם מלונות, דירות, וילות, הוסטלים וכפר נופש. אנחנו יודעים ללמוד כל שוק חדש ולעבוד בו, עם כל סוג של נכס אירוח.",
    "map.hintMouse": "העבירו את העכבר על המפה כדי להתקרב",
    "map.hintTouch": "הקישו על המפה כדי להתקרב",
    "map.us": "ארצות הברית",
    "map.mx": "מקסיקו",
    "map.eu": "אירופה וישראל",
    "map.th": "תאילנד",
    "map.uk": "בריטניה",
    "map.de": "גרמניה",
    "map.pl": "פולין",
    "map.at": "אוסטריה",
    "map.it": "איטליה",
    "map.pt": "פורטוגל",
    "map.es": "ספרד",
    "map.gr": "יוון",
    "map.cy": "קפריסין",
    "map.il": "ישראל",

    "ins.h2": "מהשטח של עולם האירוח וערוצי המכירה.",
    "ins.qa.t": "ניהול תשואה וניהול ערוצי מכירה למלונות",
    "ins.qa.more": "לכל השאלות",
    "ins.read": "לקריאת המאמר",
    "ins.p1.t": "את ההנחה הזאת Booking.com מממנת. כדאי לכם לספור אותה בכל זאת",
    "ins.p2.tag": "ניהול ערוצי מכירה",
    "ins.p2.t": "המחיר הזהה לא נעלם. הוא התפצל.",
    "ins.p3.tag": "הזמנות ישירות",
    "ins.p3.t": "האורח הישיר שלכם הוא לא האורח של ה-OTA",
    "ins.all": "כל המאמרים",
    "mcta.call": "שיחת היכרות",

    "contact.kicker": "צור קשר",
    "contact.h2": "בואו נגדיל את ההכנסות שלכם.",
    "contact.sub": "ספרו לנו על הנכס והיעדים שלכם, ונחזור אליכם תוך יום עסקים אחד.",
    "book.title": "קבעו שיחת ייעוץ של 30 דקות",
    "book.text": "נעבור על ערוצי המכירה הנוכחיים שלכם, נזהה 2\u2060-\u20603 הזדמנויות להגדלת ההכנסות, ואם נראה שאנחנו מתאימים, נציע את הצעד הבא. בלי התחייבות.",
    "book.cta": "בחרו מועד לשיחה",
    "book.note": "תקבלו זימון ליומן ותזכורת במייל. מעדיפים לכתוב? אפשר למלא את טופס יצירת הקשר.",
    "contact.addr": "תל אביב-יפו, ישראל",
    "contact.wa": "שיחה בוואטסאפ",
    "form.name": "שם",
    "form.email": "אימייל",
    "form.phone": "טלפון",
    "form.msg": "איך נוכל לעזור?",
    "form.send": "שליחת הודעה",
    "form.pick": "בחרו",
    "form.opt": "(לא חובה)",
    "form.type": "סוג הנכס",
    "form.rooms": "מספר חדרים או יחידות",
    "form.loc": "עיר ומדינה",
    "form.ch": "איפה אתם מוכרים היום?",
    "form.ch.d": "הזמנות ישירות",
    "form.ch.n": "עדיין לא מוכרים און ליין",
    "form.goal": "מה הכי חשוב לכם לשפר?",
    "form.more": "משהו נוסף שכדאי שנדע?",
    "form.type.1": "מלון",
    "form.type.2": "מלון דירות",
    "form.type.3": "דירות נופש או וילות",
    "form.type.4": "מקום אירוח אחר",
    "form.type.5": "הפנייה לא קשורה לנכס",
    "form.rooms.1": "עד 10",
    "form.rooms.2": "11-20",
    "form.rooms.3": "21-50",
    "form.rooms.4": "51-100",
    "form.rooms.5": "יותר מ-100",
    "form.goal.1": "תפוסה גבוהה יותר",
    "form.goal.2": "מחיר ממוצע גבוה יותר ללילה (ADR)",
    "form.goal.3": "יותר הזמנות ישירות",
    "form.goal.4": "הקמה או ניהול של ערוצי מכירה",
    "form.goal.5": "משהו אחר",

    "sub.title": "עוד לא מוכנים לשיחה?",
    "sub.lead": "אפשר לקבל ניתוח חדש במייל, בערך פעם בשבועיים.",
    "sub.label": "כתובת המייל שלכם",
    "sub.btn": "הרשמה לעדכונים",
    "sub.consent": "אין חובה להירשם, אבל בלי כתובת מייל לא תקבלו את העדכונים. בערך פעם בשבועיים יגיע אליכם פוסט חדש, ומדי פעם גם פרסומת לשירותים של D Consulting. את הרשימה מנהל איתי גל, ואפשר לפנות אליו בכתובת itai@dconsult.me. הרשימה נשמרת אצל Resend בארה\"ב, ותיעוד ההסכמה נשמר אצל Google. אתם זכאים לעיין בפרטים שלכם ולבקש לתקן אותם, ובכל מייל יש קישור להסרה מהרשימה. שאר הפרטים ב<a href=\"privacy.html?lang=he#email-updates-he\">מדיניות הפרטיות</a>.",

    "footer.tag": "מפתחים אסטרטגיות חדשניות · משיגים תוצאות",
    "footer.indep": "מלונות עצמאיים",
    "footer.parity": "פערי מחירים בין ערוצים",
    "footer.rights": "כל הזכויות שמורות.",
    "footer.privacy": "מדיניות פרטיות",
    "engage.h": "שתי הדרכים הנפוצות להתחיל",
    "engage.1.t": "ליווי שוטף (ריטיינר חודשי)",
    "engage.1.d": "ליווי מלא: תכנית שיווק והכנסות, ניהול תשואה ותמחור לכל ערוץ ולכל קהל, האתר שלכם וההזמנות הישירות, Booking.com, Expedia ושאר ה-OTA, מנועי ה-Meta Search, דוח שבועי ודוח חודשי מפורט, הדרכות לצוות ופגישה אחת לשבועיים.",
    "engage.1.p": "התשלום חודשי: סכום קבוע, תשלום שתלוי בתוצאות, או שילוב של השניים. הוא נקבע לפי גודל הנכס והיקף העבודה, ותקבלו אותו בהצעה כתובה.",
    "engage.2.t": "הקמת ערוצי מכירה (פרויקט חד-פעמי)",
    "engage.2.d": "הקמת הנכס בשני מסלולים, Booking.com בלבד או Booking.com, Airbnb ו-Expedia: פרופיל הנכס, סוגי החדרים ותכניות התעריף, תכנים ותמונות, סנכרון מלא עם מערכת הניהול או עם מנהל הערוצים, ובדיקות לפני העלייה לאוויר. האספקה תוך 7 ימי עסקים ממועד קבלת התכנים והגישות מכם.",
    "engage.next": "הצעד הראשון הוא שיחה של 30 דקות על הנכס ועל היעדים שלכם, בלי התחייבות.",
    "engage.cta": "קבעו שיחת ייעוץ",

    "consent.text": "אנחנו משתמשים בעוגיות אנליטיקס כדי להבין איך משתמשים באתר. בלי פרסום ובלי מכירת מידע. ראו את <a href=\"privacy.html\">מדיניות הפרטיות</a>.",
    "consent.accept": "אישור",
    "consent.decline": "דחייה"
  };

  var STATUS = {
    en: { sending: "Sending…",
          mail: "Opening your email app…", err: "Please fill in the marked fields.", mailErr: "Please enter a valid email address.",
          fail: "The message did not go through. Please write to itai@dconsult.me or send us a WhatsApp message." },
    he: { sending: "שולח…",
          mail: "פותח את אפליקציית המייל…", err: "נא למלא את השדות המסומנים.", mailErr: "נא להזין כתובת אימייל תקינה.",
          fail: "ההודעה לא נשלחה. אפשר לכתוב לנו ל-itai@dconsult.me או לשלוח הודעה בוואטסאפ." }
  };

  var EN = {};          // captured from DOM
  var nodes = [];       // [{el, key}]
  var lang = "en";
  /* Each language has its own URL: / (data-page-lang="en") and /he/
     (data-page-lang="he", built by blog/build.py with the HE strings above
     already in the markup). The toggle moves between the two URLs. */
  var PAGE_LANG = document.documentElement.getAttribute("data-page-lang") || "";
  var BASE = PAGE_LANG === "he" ? "../" : "";

  function captureEN() {
    nodes = [].slice.call(document.querySelectorAll("[data-i18n]"));
    nodes.forEach(function (el) {
      EN[el.getAttribute("data-i18n")] = el.innerHTML;
    });
  }

  function apply(l) {
    lang = (l === "he") ? "he" : "en";
    var dict = (lang === "he") ? HE : EN;
    nodes.forEach(function (el) {
      var k = el.getAttribute("data-i18n");
      var v = (lang === "he") ? (HE[k] != null ? HE[k] : EN[k]) : EN[k];
      if (v != null) el.innerHTML = v;
    });
    /* subscription form: the mailing language and the consent version follow
       the page language, so the consent text shown is the one recorded */
    [].slice.call(document.querySelectorAll("form[data-subscribe]")).forEach(function (f) {
      function set(n, v) { var el = f.elements.namedItem(n); if (el) { el.value = v; el.setAttribute("value", v); } }
      set("lang", lang);
      set("consent_version", lang === "he" ? "he-1" : "en-1");
      var em = f.elements.namedItem("email");
      if (em) em.setAttribute("placeholder", lang === "he" ? HE["sub.label"] : (EN["sub.label"] || ""));
    });
    [].slice.call(document.querySelectorAll(".js-jobs")).forEach(function (a) {
      a.setAttribute("href", BASE + (lang === "he" ? "jobs/analyst/" : "jobs/analyst/en.html"));
    });
    var html = document.documentElement;
    html.setAttribute("lang", lang);
    html.setAttribute("dir", lang === "he" ? "rtl" : "ltr");
    [].slice.call(document.querySelectorAll(".langtoggle__opt")).forEach(function (o) {
      o.classList.toggle("is-active", o.getAttribute("data-lang") === lang);
    });
    try { localStorage.setItem("dc_lang", lang); } catch (e) {}
  }

  /* ---------- boot ---------- */
  document.addEventListener("DOMContentLoaded", function () {
    /* the campaign (utm) stays in the address when the visitor moves to the other language */
    function keepQuery() {
      var q = new URLSearchParams(location.search);
      q.delete("lang");
      q = q.toString();
      return q ? "?" + q : "";
    }
    /* the address alone decides the language: / is English and /he/ is Hebrew, whatever was
       read before (Itai, 29.12.2026). dc_lang is only a hint for the "page not found" page. */
    var qp = new URLSearchParams(location.search).get("lang");
    if (PAGE_LANG === "he") {
      apply("he");                    /* already Hebrew in the markup: nothing to swap */
    } else if (PAGE_LANG === "en" && qp === "he") {
      try { if (localStorage.getItem("dc_consent") === "yes" && window.DC && DC.saveSource) DC.saveSource(); } catch (e) {}
      location.replace("he/" + keepQuery() + location.hash);   /* old ?lang=he links */
      return;
    } else {
      captureEN();
      apply("en");
    }

    var yr = document.getElementById("year");
    if (yr) yr.textContent = new Date().getFullYear();

    /* language toggle */
    document.getElementById("langToggle").addEventListener("click", function () {
      if (PAGE_LANG) {
        var to = PAGE_LANG === "he" ? "en" : "he";
        try { localStorage.setItem("dc_lang", to); } catch (e) {}
        location.href = (PAGE_LANG === "he" ? "../" : "he/") + keepQuery() + location.hash;
        return;
      }
      apply(lang === "en" ? "he" : "en");
    });

    /* nav: solid on scroll */
    var nav = document.getElementById("nav");
    function onScroll() { nav.classList.toggle("scrolled", window.scrollY > 30); }
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });

    /* mobile menu */
    var burger = document.getElementById("hamburger");
    var links = document.getElementById("navLinks");
    function closeMenu() { links.classList.remove("open"); burger.classList.remove("active"); burger.setAttribute("aria-expanded", "false"); }
    burger.addEventListener("click", function () {
      var open = links.classList.toggle("open");
      burger.classList.toggle("active", open);
      burger.setAttribute("aria-expanded", open ? "true" : "false");
    });
    [].slice.call(links.querySelectorAll("a")).forEach(function (a) {
      a.addEventListener("click", closeMenu);
    });

    /* experience map: moves closer to the region under the mouse; a tap or the keyboard does the same */
    var xmap = document.getElementById("expMap");
    if (xmap) {
      var mTimer, mNext = "", mTouch = false, mClosed = false;
      var mShow = function (v) { clearTimeout(mTimer); mNext = ""; xmap.setAttribute("data-view", v); };
      var mZone = function (e) {
        var r = xmap.getBoundingClientRect(), x = (e.clientX - r.left) / r.width;
        return x < 0.375 ? "na" : x < 0.76 ? "eu" : "as";
      };
      xmap.addEventListener("pointerdown", function (e) { mTouch = e.pointerType !== "mouse"; });
      xmap.addEventListener("pointermove", function (e) {
        if (e.pointerType !== "mouse" || mClosed) return;
        var v = mZone(e);
        if (v === mNext) return;
        clearTimeout(mTimer);
        mNext = "";
        /* the short wait keeps the map still when the page only scrolls past the mouse */
        if (v !== xmap.getAttribute("data-view")) { mNext = v; mTimer = setTimeout(function () { mShow(v); }, 140); }
      });
      xmap.addEventListener("pointerleave", function (e) {
        if (e.pointerType === "mouse") { mClosed = false; mShow("world"); }
      });
      xmap.addEventListener("click", function (e) {
        var key = e.detail === 0 && e.target.getAttribute("data-view");
        if (!key && !mTouch) return;
        var v = key || mZone(e);
        mShow(xmap.getAttribute("data-view") === "world" || (key && xmap.getAttribute("data-view") !== v) ? v : "world");
      });
      xmap.addEventListener("focusin", function (e) {
        if (e.target.matches(":focus-visible")) mShow(e.target.getAttribute("data-view"));
      });
      xmap.addEventListener("focusout", function () { if (!mTouch) mShow("world"); });
      /* focus must not scroll the drawing inside its frame */
      xmap.addEventListener("scroll", function () { xmap.scrollLeft = 0; xmap.scrollTop = 0; });
      document.addEventListener("keydown", function (e) {
        mTouch = false;
        if (e.key === "Escape" && xmap.getAttribute("data-view") !== "world") { mClosed = xmap.matches(":hover"); mShow("world"); }
      });
    }

    /* result examples: the bars rise once, when they come into view */
    if ("IntersectionObserver" in window) {
      var cio = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) { e.target.classList.remove("is-waiting"); cio.unobserve(e.target); }
        });
      }, { threshold: 0.35 });
      [].slice.call(document.querySelectorAll(".case__chart")).forEach(function (c) {
        c.classList.add("is-waiting"); cio.observe(c);
      });
    }

    /* scrollspy */
    var secs = [].slice.call(document.querySelectorAll("main section[id]"));
    var map = {};
    [].slice.call(document.querySelectorAll(".nav__links a")).forEach(function (a) {
      map[a.getAttribute("href").slice(1)] = a;
    });
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          var a = map[e.target.id];
          if (a && e.isIntersecting) {
            for (var id in map) map[id].classList.remove("active");
            a.classList.add("active");
          }
        });
      }, { rootMargin: "-45% 0px -50% 0px" });
      secs.forEach(function (s) { io.observe(s); });
      /* back on the opening screen no menu item is the current one */
      var hero = document.querySelector(".hero");
      if (hero) new IntersectionObserver(function (entries) {
        if (entries[entries.length - 1].isIntersecting) for (var id in map) map[id].classList.remove("active");
      }, { rootMargin: "-45% 0px -50% 0px" }).observe(hero);
    }

    /* cookie consent: GA4 loads only after an explicit "accept" */
    (function () {
      var box = document.getElementById("consent");
      if (!box) return;
      var KEY = "dc_consent", choice = null;
      try { choice = localStorage.getItem(KEY); } catch (e) {}

      function loadGA() {
        if (!window.DC_GA_ID || window.__dcGaLoaded) return;
        window.__dcGaLoaded = true;
        if (window.DC && DC.saveSource) DC.saveSource();
        var s = document.createElement("script");
        s.async = true;
        s.src = "https://www.googletagmanager.com/gtag/js?id=" + window.DC_GA_ID;
        document.head.appendChild(s);
        gtag("js", new Date());
        gtag("config", window.DC_GA_ID, { anonymize_ip: true });
      }
      function decide(v) {
        try { localStorage.setItem(KEY, v); } catch (e) {}
        box.hidden = true;
        if (v === "yes") loadGA();
      }

      if (choice === "yes") loadGA();
      else if (choice !== "no") box.hidden = false;

      document.getElementById("consentYes").addEventListener("click", function () { decide("yes"); });
      document.getElementById("consentNo").addEventListener("click", function () { decide("no"); });
    })();

    /* screenshots: click (or Enter/Space on the focused button) opens the full-size
       image in a modal <dialog>; Esc, the close button or a click outside closes it,
       and the browser returns focus to the screenshot that opened it */
    (function () {
      var dlg = document.getElementById("lightbox");
      if (!dlg || typeof dlg.showModal !== "function") return;
      var img = document.getElementById("lightboxImg");
      var cap = document.getElementById("lightboxCap");
      [].slice.call(document.querySelectorAll("[data-zoom]")).forEach(function (b) {
        b.addEventListener("click", function () {
          var src = b.querySelector("img");
          var fc = b.parentNode.querySelector("figcaption");
          img.src = src.currentSrc || src.src;
          img.alt = src.alt;
          img.width = src.naturalWidth || src.width;
          img.height = src.naturalHeight || src.height;
          var demo = fc && fc.querySelector(".shotfig__demo");
          var parts = fc ? [].slice.call(fc.children).map(function (c) { return c.textContent.trim(); }) : [];
          cap.textContent = demo ? parts.join(" · ") : (fc ? fc.textContent.trim() : "");
          dlg.showModal();
          document.getElementById("lightboxClose").focus();
        });
      });
      document.getElementById("lightboxClose").addEventListener("click", function () { dlg.close(); });
      dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
    })();

    /* mobile contact bar: shown on small screens (CSS), hidden while the contact
       section is on screen or while any field has focus, so it never covers the form */
    (function () {
      var bar = document.getElementById("stickyCta");
      var contact = document.getElementById("contact");
      if (!bar) return;
      var inContact = false, typing = false;
      /* inert as well as hidden: an invisible bar must not take focus or be read out */
      function sync() { var h = inContact || typing; bar.classList.toggle("is-hidden", h); bar.inert = h; }
      document.documentElement.classList.add("has-stickycta");
      if (contact && "IntersectionObserver" in window) {
        new IntersectionObserver(function (entries) {
          entries.forEach(function (e) { inContact = e.isIntersecting; });
          sync();
        }, { rootMargin: "0px 0px -15% 0px" }).observe(contact);
      }
      document.addEventListener("focusin", function (e) {
        if (e.target.matches && e.target.matches("input, textarea, select")) { typing = true; sync(); }
      });
      document.addEventListener("focusout", function () { typing = false; setTimeout(sync, 0); });
    })();

    /* contact form: Formspree if configured, else mailto fallback */
    var form = document.getElementById("contactForm");
    var statusEl = document.getElementById("formStatus");
    /* an enquiry that is not about a property needs only the message */
    var typeEl = document.getElementById("cf-type");
    function aboutProperty() { var o = typeEl.options[typeEl.selectedIndex]; return !(o && o.hasAttribute("data-other")); }
    function syncForm() {
      var on = aboutProperty();
      form.classList.toggle("is-other", !on);
      [].slice.call(form.querySelectorAll("[data-prop]")).forEach(function (b) {
        b.hidden = !on;
        [].slice.call(b.querySelectorAll("input, select")).forEach(function (el) {
          el.disabled = !on;
          if (el.type !== "checkbox") el.required = on;
        });
      });
      /* "something else" says nothing by itself, so it needs a few words */
      var g = document.getElementById("cf-goal"), go = g.options[g.selectedIndex];
      form.message.required = !on || !!(go && go.hasAttribute("data-more"));
      form.classList.toggle("needs-msg", form.message.required);
      if (!form.message.required) unmark(form.message);
    }
    function unmark(el) { el.removeAttribute("aria-invalid"); el.removeAttribute("aria-describedby"); }
    form.noValidate = true;   /* with JavaScript the messages below replace the browser's */
    form.addEventListener("change", syncForm);
    form.addEventListener("input", function (e) { unmark(e.target); });
    /* the language button opens the other address: keep what was already typed */
    var DRAFT = "dc_form_draft";
    var fields = [].slice.call(form.querySelectorAll("input, select, textarea"));
    document.getElementById("langToggle").addEventListener("click", function () {
      try {
        sessionStorage.setItem(DRAFT, JSON.stringify(fields.map(function (el) {
          return el.type === "checkbox" ? el.checked : el.tagName === "SELECT" ? el.selectedIndex : el.value;
        })));
      } catch (e) {}
    }, true);
    try {
      var draft = JSON.parse(sessionStorage.getItem(DRAFT) || "null");
      sessionStorage.removeItem(DRAFT);
      if (draft && draft.length === fields.length) fields.forEach(function (el, i) {
        if (el.type === "checkbox") el.checked = draft[i]; else if (el.tagName === "SELECT") el.selectedIndex = draft[i]; else el.value = draft[i];
      });
    } catch (e) {}
    syncForm();
    window.addEventListener("pageshow", function () { setTimeout(syncForm, 0); });   /* Back restores the answers late */
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var t = STATUS[lang];
      var name = form.name.value.trim();
      var email = form.email.value.trim();
      var phone = form.phone.value.trim();
      var msg = form.message.value.trim();
      var emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
      statusEl.className = "form__status";
      var bad = [].slice.call(form.querySelectorAll("[required]:not(:disabled)")).filter(function (el) {
        var ok = el === form.email ? emailOk : !!el.value.trim();
        if (ok) unmark(el); else { el.setAttribute("aria-invalid", "true"); el.setAttribute("aria-describedby", "formStatus"); }
        return !ok;
      });
      if (bad.length) { statusEl.textContent = (bad.length === 1 && bad[0] === form.email && email) ? t.mailErr : t.err; statusEl.classList.add("err"); bad[0].focus(); return; }
      /* one line per answer in the mail: the ticked channels are joined */
      var data = new FormData(form);
      var ch = data.getAll("channels");
      data.delete("channels");
      if (aboutProperty()) data.append("channels", ch.join(", ") || "-");
      var src = window.DC && DC.source ? DC.source() : "";   /* empty without consent */
      if (src) data.append("source", src);

      var endpoint = (form.getAttribute("data-formspree") || "").trim();
      if (endpoint) {
        statusEl.textContent = t.sending;
        fetch("https://formspree.io/f/" + endpoint, {
          method: "POST", headers: { "Accept": "application/json" },
          body: data
        }).then(function (r) {
          if (r.ok) {
            form.reset(); syncForm(); statusEl.textContent = "";
            /* credited to the last post read in this tab (extras.js), only with consent */
            if (window.__dcGaLoaded) {
              var from = ""; try { from = sessionStorage.getItem("dc_from_post") || ""; } catch (e) {}
              gtag("event", "contact_submit", { post_slug: from || "(none)", lang: lang, transport_type: "beacon" });
            }
            /* the thank-you page: the confirmation, and the next step */
            window.location.href = (document.documentElement.getAttribute("data-page-lang") === "he" ? "../" : "") +
              (lang === "he" ? "thanks/he.html" : "thanks/");
          }
          else { throw new Error("bad"); }
        }).catch(function () {
          statusEl.textContent = t.fail; statusEl.classList.add("err");
        });
      } else {
        /* no backend yet → open email client pre-filled */
        var subj = "Website enquiry: " + name;
        var body = "Name: " + name + "\nEmail: " + email + "\nPhone: " + phone + "\n";
        ["property_type", "rooms", "location", "channels", "goal"].forEach(function (k) { if (data.get(k)) body += k + ": " + data.get(k) + "\n"; });
        body += "\n" + msg;
        statusEl.textContent = t.mail; statusEl.classList.add("ok");
        window.location.href = "mailto:itai@dconsult.me?subject=" + encodeURIComponent(subj) + "&body=" + encodeURIComponent(body);
      }
    });
  });
})();
