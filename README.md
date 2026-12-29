# WARDROBELY | מה ללבוש היום?

אתר אישי שמציג בכל בוקר שלושה לוקים מהארון, לפי מזג האוויר.

האתר:
https://eladmal.github.io/wardobely-demo/

## איפה נשמרות התמונות

| מה | איפה |
|---|---|
| תמונת הגוף (נפרדת מהארון) | `profile/full-body.jpg` |
| חולצות | `wardrobe/shirts/` |
| מכנסיים | `wardrobe/pants/` |
| נעליים | `wardrobe/shoes/` |
| מעילים | `wardrobe/coats/` |
| קטלוג הפריטים | `wardrobe/catalog.json` |
| תמונות הלוקים לפי תאריך | `archive/YYYY-MM-DD/look-1.jpg` … |
| רשימת הימים והלוקים | `archive/index.json` |

אותה תמונת לוק מוצגת גם ב"הלוק היומי" (היום האחרון ב־`archive/index.json`) וגם ב"ארכיון לוקים".

## קריאת הארון

`wardrobe/catalog.json` הוא מקור האמת. לכל פריט: `id`, `type` (shirts / pants / shoes / coats), `name`, `description`, `colors`, `image`, `sha256`, `added`. מרכיבים לוקים רק מפריטים שמופיעים בקטלוג.

## הוספת בגד

```
python3 tools/add_item.py IMAGE TYPE ID "שם" "תיאור קצר" "צבע,צבע"
```

הסקריפט מעתיק את התמונה לתיקייה של הסוג, מוסיף שורה לקטלוג, ומדלג על תמונה שכבר קיימת (לפי `sha256`). אחר כך `git commit` ו־`git push`.

## פרסום הלוקים של היום

```
python3 tools/publish_looks.py --date YYYY-MM-DD --city "רמת גן, ישראל" \
  --weather "תיאור מזג האוויר בעברית" --temps "14-19C" \
  --look "id,id,id,id|כותרת|הסבר קצר" --look "..." --look "..."
```

- כל לוק: חולצה אחת, מכנסיים אחד, זוג נעליים אחד, ומעיל אם צריך.
- התמונה היא קולאז': תמונת הגוף לצד צילומי הפריטים של הלוק.
- לוק שנכשל מדולג. אם אף לוק לא הצליח, שום דבר לא נכתב והאתר נשאר כמו שהוא.
- מפרסמים הכול ב־commit אחד וב־push אחד ל־`main`. האתר מתעדכן לבד תוך דקה או שתיים.
- דורש Python 3 ו־Pillow (`pip install pillow`).

## טלגרם

`.github/workflows/telegram.yml` רץ בכל push שמשנה את `archive/index.json` ושולח את הלוקים של היום האחרון באלבום אחד עם "בוקר טוב ☀️" וקישור לאתר. הוספת בגד או שינוי עיצוב לא מפעילים שליחה.

דורש שני סודות במאגר (Settings → Secrets and variables → Actions): `TELEGRAM_BOT_TOKEN` ו־`TELEGRAM_CHAT_ID`.

## עדכון האתר

האתר סטטי ומתפרסם דרך GitHub Pages מהענף `main`. העיצוב ב־`assets/style.css`, הלוגיקה ב־`assets/app.js`, המבנה ב־`index.html`. כל push ל־`main` מעדכן את האתר.
