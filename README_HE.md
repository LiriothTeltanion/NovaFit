<div align="center" dir="rtl">

# NovaFit Ultimate 4.4 💙

### מערכת מקומית לתיעוד, ניתוח ומוטיבציה · פרופילים מרובים · אנגלית/ספרדית/עברית · 12 ערכות נושא

[![איכות NovaFit](https://github.com/LiriothTeltanion/NovaFit/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/LiriothTeltanion/NovaFit/actions/workflows/quality.yml)
[![תצוגה חיה](https://img.shields.io/badge/Live-GitHub%20Pages-2DD4BF?style=for-the-badge&logo=github)](https://liriothteltanion.github.io/NovaFit/)

[English](README.md) · [Español](README_ES.md) · [עברית](README_HE.md)

</div>

---

<div dir="rtl">

## 🌄 יומן בדפדפן · 0.3.0

[**נסו את ההדגמה**](https://liriothteltanion.github.io/NovaFit/app/?demo=1&lang=he) · [ליומן שלי](https://liriothteltanion.github.io/NovaFit/app/?lang=he) · [מדריך טכני](web/README.md)

[![יומן לדוגמה בעברית מימין לשמאל עם זריחה מעל האגם, בחירת יום ונתוני צעדים ושתייה](web/docs/dashboard-he.png)](https://liriothteltanion.github.io/NovaFit/app/?demo=1&lang=he)

בחרו יום מתחת לאגם כדי לראות או לערוך את נתוני הצעדים והשתייה. לחיצה על **זריחה** מחליפה את הנוף. אחרי הטעינה הראשונה היומן והנופים זמינים גם ללא חיבור לרשת. כדי לבדוק את **מזג האוויר**, בחרו עיר ולחצו על **בדיקה**. השירות מקבל את קואורדינטות מרכז העיר ואת כתובת ה־IP. רשומות היומן נשארות במכשיר.

ערכו רישום יומי בהדגמה וחזרו למרכז הבקרה כדי לראות את השינוי בגרפים. רענון הדף מאפס את ההדגמה. היומן האישי נשמר בדפדפן הזה. כל מי שמשתמש באותו פרופיל דפדפן יכול לראות את הרשומות. לפני מחיקת נתוני האתר כדאי לייצא גיבוי בקובץ JSON.

[יומן האימונים בעברית](web/docs/training-he.png) · צילומי מסך מ־27.12.2026 עם נתונים לדוגמה.

### יומן אימונים אחד בשני יישומים

[![שבעה אימונים יוצאו מהמחשב, כל השבעה חזרו דרך יומן הדפדפן וייבוא חוזר לא הוסיף כפילויות.](docs/training-transfer.svg)](scripts/verify_workout_transfer.py)

[בדיקת ההעברה](scripts/verify_workout_transfer.py) משווה כל שדה ברשומה יומית אחת ובשבעה אימונים לדוגמה. ההעברה ידנית. לפני הייבוא בחרו את הפרופיל המתאים ושמרו את הקובץ במקום פרטי.

## השבוע שלי · 4.4.0

בחרו יום, עברו בין צעדים למים ופתחו את הרישום לעריכה. הכפתורים **הקודם** ו**הבא** מעבירים בין שבועות. הכפתור **היום** מחזיר לטווח הנוכחי. טיוטה שלא נשמרה תיפתח תחילה כדי לשמור על העבודה שלכם.

[![יישום למחשב בעברית מימין לשמאל עם שישה ימי רישום, יום שלישי חסר ואפס צעדים בשבת](./assets/novafit-week-he.png)](./assets/novafit-week-he.png)

בחרו בשבת ואז ביום שלישי ב[הדגמה בדפדפן](https://liriothteltanion.github.io/NovaFit/). אפס נכלל בממוצע ויום ללא רישום אינו נכלל. בהדגמה מופיעים נתוני דוגמה בלבד. אפשר לערוך רשומות ביומן הדפדפן וגם ביישום המחשב, וכל אחד שומר את הנתונים בנפרד.

[![הדגמה של השבוע בדפדפן במחשב](./assets/novafit-web-desktop.png)](https://liriothteltanion.github.io/NovaFit/)

[תצוגה בטלפון](./assets/novafit-web-mobile.png) · [היסטוריית שינויים](./docs/CHANGELOG.md)

_צילומי המסך מ־21.12.2026 מבוססים על נתוני דוגמה. אפשר להוריד את [גרסה 4.4.0 ל־Windows](https://github.com/LiriothTeltanion/NovaFit/releases/tag/v4.4.0) או להריץ את קוד המקור._

## בחירת יום בתצוגת המחשב

אפשר לבחור יום בעזרת העכבר או מקשי החצים, ולעבור לתחילת הטווח או לסופו בעזרת Home ו־End. בשני התרשימים מוצג אותו תאריך, ולכל מדד סולם משלו. יום ללא רישום מוצג כרווח. ערך אפס שהוזן נשאר גלוי.

![צעדים ושתייה של פרופיל לדוגמה](./assets/daily-overview-he.png)

_צילום מסך מגרסת הפיתוח 4.3 עם נתוני הדגמה. קובץ ההורדה ל־Windows שייך לגרסה שפורסמה._

## 🌌 מהי NovaFit?

NovaFit היא אפליקציית שולחן עבודה ושורת פקודה מקומית. היא שומרת צעדים, מים, קלוריות אופציונליות, מצב רוח והערות פרטיות ב־SQLite במכשיר שלך.

היכולות של גרסה 4.2 זמינות גם בגרסה 4.4.

- פרופילי משתמשים מבודדים;
- טקסט מלא באנגלית, ספרדית ועברית;
- מבנה RTL אמיתי בפאנלים, טפסים, כרטיסים וטבלאות;
- 12 ערכות נושא;
- ארבע תצוגות ניתוח;
- מרכז מוטיבציה והתאוששות;
- מאמן פעילות ונתונים;
- אייקונים חדים עם מצב פעיל ומצב מעומעם;
- אנימציות יעילות שנעצרות כשהמסך מוסתר ותומכות בהפחתת תנועה;
- תרשימים רספונסיביים ללא חפיפות;
- ייצוא JSON/CSV וגיבוי ZIP מלא עם בדיקת שלמות;
- דוחות HTML ללא שרת;
- CLI מורחב;
- הפעלה, תיקון ואימות מלאים בלחיצה אחת ב־Windows;
- תצוגת GitHub Pages ציבורית וניתנת להתקנה עם נתוני פרויקט מאומתים;
- בדיקה ששומרת על מסד הנתונים האישי.

> NovaFit מספקת מידע כללי ותיאורי בלבד. היא אינה ייעוץ רפואי, אבחון, טיפול או תוכנית אימון מקצועית.

---

## 🌐 תצוגה חיה והגבול בין PWA לשולחן העבודה

אפשר לפתוח את התצוגה הציבורית ב־**[liriothteltanion.github.io/NovaFit](https://liriothteltanion.github.io/NovaFit/)**.

דף התצוגה והיומן ניתנים להתקנה בנפרד. לשימוש ללא חיבור לרשת יש לפתוח את היומן ולהתקין אותו. אפשר להעביר רשומות יומיות בקובצי JSON או CSV. קובץ JSON מעביר גם אימונים בין היומן בדפדפן לאפליקציה למחשב. גרסאות ל־Windows שקדמו ל־4.4.0 אינן מייבאות אימונים.

האפליקציה המלאה זמינה כקובץ Windows דרך
[GitHub Releases](https://github.com/LiriothTeltanion/NovaFit/releases/latest)
או מהמקור עם `run_novafit.bat`. הפרסום ל־Pages מתבצע רק אחרי בדיקת
`main` ירוקה ובדיקה של ה־artifact המדויק ללא נתונים פרטיים או קישורים שבורים.
פרטים נוספים: [PAGES_AND_RELEASES.md](docs/PAGES_AND_RELEASES.md).

---

## ✅ תיקון שגיאת האימות

הבדיקות עברו, אך הבודק הישן נכשל מפני שמצא את `data/novafit.db` — מסד נתונים לגיטימי שנוצר בעת שימוש באפליקציה.

כעת קיימים שני מצבים:

- **Workspace:** שומר את מסד הנתונים וממשיך לבדוק את הקוד.
- **Distribution:** יוצר עותק נקי ללא DB, לוגים או הגדרות אישיות.

<img src="./assets/distribution-safety-animated.svg" width="100%" alt="בדיקת הפצה בטוחה" />

---

## 🖥️ ממשק שולחן העבודה

<img src="./assets/hebrew-rtl-command-center.png" width="100%" alt="מרכז הבקרה של NovaFit בעברית RTL" />

במצב עברית:

- סרגל הניווט מופיע מימין;
- בקרי המשתמש, השפה וערכת הנושא עוברים לצד המתאים;
- הטקסט המרכזי מוצג בעברית;
- כל פרופיל שומר שפה וערכת נושא משלו.

---

## 👥 פרופילים מקומיים

<img src="./assets/multi-profile-i18n-animated.svg" width="100%" alt="פרופילים ושפות" />

לכל פרופיל יש:

- שם ואווטאר;
- שפה;
- ערכת נושא;
- יעדי צעדים, מים וקלוריות;
- רמת פעילות;
- תחום פעילות מועדף;
- רשומות מבודדות לפי `user_id` ותאריך.

<img src="./assets/multi-profile-language-center.png" width="100%" alt="ניהול פרופילים" />

---

## 🎨 שתים־עשרה ערכות נושא

Midnight Neon · Aurora Borealis · Negev Sunrise · Ocean Depth · Forest Focus · Rose Quartz · Cloud Day · Solar Paper · High Contrast · Royal Sapphire · Cyber Lime · Sunset Arcade.

<img src="./assets/theme-spectrum.png" width="100%" alt="12 ערכות הנושא" />

---

## 📊 תצוגות ניתוח

1. Wellness Command Center
2. Trend Lab
3. Consistency Map
4. Training Atlas

<img src="./assets/analytics-training-atlas.png" width="100%" alt="Training Atlas" />

התרשימים מציגים דפוסים מתועדים, ימים חסרים, ממוצעים, רצפים ועמידה ביעדים. הם אינם מציגים אבחון רפואי.

---

## 🏋️ יומן אימונים

יומן האימונים מוסיף את מה שחסר באפליקציית כושר: האימונים עצמם. כל פרופיל מקומי שומר יומן משלו של הליכה,
ריצה, רכיבה, כוח, גמישות, שחייה וספורט.

- רישום אימון עם סוג, דקות, מאמץ בסולם RPE 1–10, מרחק לא חובה והערה פרטית.
- השבוע במבט אחד: דקות, אימונים וימים פעילים, רצף שבועי, שינוי לעומת השבוע שעבר ותרשים של שמונה שבועות.
- הקו המקווקו מסמן את הייחוס הכללי של ארגון הבריאות העולמי, 150 דקות בשבוע למבוגרים. זהו כיוון כללי ולא מרשם אישי.
- המאמן קורא את האימונים: קפיצה חדה בעומס, הפסקה של שבועיים או ארבעה שבועות של סוג אחד בלבד.
- ייבוא וייצוא JSON כוללים את האימונים, וגם הגיבוי המלא.

<img src="./assets/training-log-hebrew-rtl.png" width="100%" alt="יומן האימונים של NovaFit בעברית" />

---

## 🧠 מאמן פעילות ונתונים

<img src="./assets/sport-data-engine-animated.svg" width="100%" alt="מנוע המלצות" />

המאמן עשוי להציע:

- התקדמות הדרגתית;
- תיעוד מים עקבי;
- הגנה על התאוששות;
- שיפור איכות הנתונים;
- קצב שבועי בהתאם להעדפת הליכה, ניידות, כוח, ריצה, רכיבה או שילוב.

כל המלצה כוללת פעולה, סיבה, עדיפות ורמת ביטחון.

---

## ⌨️ CLI

```bash
python -m novafit.cli --help
python -m novafit.cli --profiles
python -m novafit.cli --user 3 --dashboard --language he
python -m novafit.cli --user 3 --recommendations --language he
```

יצירת פרופיל:

```bash
python -m novafit.cli \
  --create-user "נועה" \
  --language he \
  --theme sapphire \
  --avatar moon \
  --activity-level balanced \
  --sport-focus mobility
```

---

## 🪟 הפעלה בלחיצה אחת ב־Windows

1. אפשר להשאיר את הפרויקט במיקום הנוכחי ב־OneDrive.
2. לחץ פעמיים על `run_novafit.bat` כדי לתקן את הסביבה בעת הצורך ולפתוח את NovaFit.
3. לפני פרסום, לחץ פעמיים על `VERIFY_ALL.bat` כדי להריץ את כל בדיקות האיכות.

הבודק יוצר `.venv`, מתקין תלויות, בודק `Asia/Jerusalem`, מגלה את כל הבדיקות הנוכחיות, מאמת תיעוד ונכסים, מריץ Ruff/Pyright ומבצע smoke workflow מבודד.

---

## 🧪 תוצאה שנבדקה

התג בראש הדף מציג את מצב ה־commit הנוכחי ב־`main`. הגרסה, מספר הבדיקות שהתגלו, ערכות הנושא וגודל הנכסים נוצרים אוטומטית בקובץ [PROJECT_FACTS.md](docs/PROJECT_FACTS.md), ולכן אין במסמך מספר ישן שנכתב ידנית.

נבדקו גם SQLite, מיגרציה, JSON/CSV, תרשימי PNG, דוח HTML, פרופילים, עברית RTL, המלצות, CLI והתנהגות ההפצה.

בנוסף נבדקים staging מדויק של Pages, manifest ציבורי, קישורים מקומיים והיעדר נתוני runtime פרטיים.

---

## 🔒 פרטיות

- הנתונים נשארים במכשיר.
- פרופילים אינם מערבבים רשומות.
- קובצי release אינם כוללים DB או לוגים.
- מזג האוויר מקבל רק קואורדינטות עיר.
- ההמלצות כלליות ומוגבלות במכוון.

---

## 👨‍💻 יוצר

**Kevin “Lirioth” Cusnir** · באר שבע · Asia/Jerusalem  
[GitHub](https://github.com/LiriothTeltanion) · [LinkedIn](https://www.linkedin.com/in/kevin-cusnir-883173b4/)

## 📄 רישיון

MIT — ראו [LICENSE](LICENSE).

**עיצוב קודם של גרסת המחשב · 4.2**

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/hebrew-rtl-command-center.png" />
  <img src="./assets/novafit-ultimate-banner-animated.svg" width="100%" alt="NovaFit Ultimate 4.2" />
</picture>

**NovaFit Ultimate 4.2 · Wellness Intelligence Studio · 2026-07-16**

</div>

---

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/LiriothTeltanion/LiriothTeltanion/bf431e9359c02235126bd863726f793f1b528e57/assets/brand/kc-lt-signature-v3b-on-dark.svg">
    <img src="https://raw.githubusercontent.com/LiriothTeltanion/LiriothTeltanion/bf431e9359c02235126bd863726f793f1b528e57/assets/brand/kc-lt-signature-v3b-on-light.svg" width="160" alt="Kevin Cusnir / Lirioth Teltanion signature">
  </picture>
</div>
