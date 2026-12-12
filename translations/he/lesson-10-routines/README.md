# שיעור 10: הפעלת סוכנים לפי לוח זמנים או בעקבות אירוע באמצעות שגרות (תצוגה מקדימה)

> **תצוגה מקדימה.** השגרות וההרחבה `azd ai routine` נמצאות בתצוגה מקדימה ועשויות להשתנות. השיעור הזה נבדק מול Microsoft Learn והשירות הפעיל ב-10 בדצמבר 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

עד כה הפעלת כל הרצה של סוכן בעצמך. **שגרה** מורה ל-Microsoft Foundry להפעיל סוכן עבורך כשמתרחש גורם מפעיל: במועד מסוים, לפי לוח זמנים של cron או כשמגיע אירוע. בשיעור הזה תבנה סוכן קטן ל״תקציר סטנד-אפ״, תפעיל אותו באמצעות שגרה חד-פעמית ושגרת cron, תבדוק את ההרצות ותמחק הכול.

## מה אומת

| חלק | מצב |
|------|--------|
| בדיקות לא מקוונות (`tests/test_routines.py`): סכמת YAML, מינימום cron, לוגיקת עזר, פקודות README, ללא מזהים | עברו באופן מקומי; CI מריץ אותן בכל בקשת משיכה |
| יצירת הסוכן והשגרות באמצעות Python SDK; שגרה חד-פעמית ושגרת `*/5` cron הופעלו כל אחת והסתיימו; `enable`, `disable`, `dispatch`, `list`, `delete` | הרצה בשירות הפעיל ב-10 בדצמבר 2026 |
| `azd ai routine create --file`, `show`, `delete` | הרצה בשירות הפעיל. `list` החזיר "No routines found" אף שהיו שגרות; השתמש ב-SDK כדי `list` (לעיין ב [פתרון בעיות](#troubleshooting)) |
| קריאת תשובת הסוכן להרצת שגרה | **לא אומת.** רשומת ההרצה מספקת `response_id`, אך שליפתה דרך Responses API החזירה 404 בבדיקה שלנו |
| גורמי הפעלה של אירועים (`github_issue`Teams `custom`) | **לא הופעל.** הם דורשים חיבור ל-GitHub או ל-Teams; הם מתוארים על סמך Learn בלבד |
| `azd ai routine update`ו- `create` עם `--trigger/--at/--time-zone` דגלים | **לא הופעל בשירות הפעיל** |

## מטרות הלמידה

- להסביר מהי שגרה ומה היא לא.
- לבחור גורם מפעיל (חד-פעמי, חוזר, אירוע) ולפעול במסגרת המגבלות שלו.
- לכתוב שגרה כקובץ YAML או ליצור אותה משורת הפקודה או באמצעות Python.
- לקרוא את היסטוריית ההרצות, להשהות שגרה ול **מחוק אותה** כדי שתפסיק לצרוך אסימונים.

## דרישות מוקדמות

- שיעורים 1–2 (סוכן הנחיה) ולמקרה המתארח, [שיעור 4](../lesson-4-agentdeployment/README.md) ו- [שיעור 5](../lesson-5-hosted-agents-production/README.md).
- פרויקט Microsoft Foundry עם `gpt-5.1` פריסה, באזור [נתמך](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (לא UK West, Switzerland West, Japan West, UAE North או Norway East).
- תפקיד **Foundry User** או גבוה יותר (או גבוה יותר) בפרויקט.
- Python 3.12 ומעלה, Azure CLI (`az login`) ו-Azure Developer CLI (`azd`) עם הרחבת השגרות: `azd ext install azure.ai.routines`.

> **עלות.** שגרה ממשיכה לפעול, וכל הפעלה מריצה את המודל, עד שמוחקים אותה. מחק כל שגרה שאתה יוצר. סעיף [ניקוי](#clean-up) צריך להיות לנגד עיניך מההתחלה, לא בסוף.

## 1. מהי שגרה

שגרה היא כלל שמור: **גורם מפעיל אחד** בתוספת **פעולה אחת**. כשהגורם המפעיל מתרחש, Foundry קורא לסוכן שלך עם הקלט ששמרת. שגרה היא לא:

| זה לא | למה |
|-----------|-----|
| קריאת [A2A](../lesson-7-multi-agent-a2a/README.md) אחת | A2A היא מצב שבו סוכן אחד קורא לסוכן אחר בזמן שאתה ממתין. לשגרה אין קורא: הפלטפורמה היא הקוראת, במועד מאוחר יותר. |
| משימת CI או cron במחשב שלך | היא פועלת ב-Foundry, בזהות של הסוכן, גם כשהמחשב הנייד שלך כבוי. |
| לולאה פנימית של הסוכן המתארח | סוכן מתארח מריץ את הקוד שלך כשקוראים לו. שגרה קובעת *מתי* לקרוא לו. כלי התזכורות הזמין רק לסוכנים מתארחים מאפשר לסוכן לתזמן את עצמו במקום זאת. |

### גורמי הפעלה

| גורם מפעיל `type` | מועד ההפעלה | מגבלות |
|----------------|-------|--------|
| `schedule` | לפי ביטוי cron בן 5 שדות | לפחות 5 דקות בין הרצות (השירות דוחה `*/2 * * * *`); `time_zone` נדרש (שם IANA או Windows) |
| `timer` | פעם אחת, במועד ISO 8601 עם היסט UTC | חד-פעמי; אינו חוזר |
| `github_issue` | כשבעיה נפתחת או נסגרת | נדרשים חיבור ל-GitHub, בעלים, מאגר ו- `issue_event` |
| `custom` (Teams) | בהודעת ערוץ חדשה | נדרשים חיבור ל-Teams ופרטי ערוץ |

### פעולה, קלט וזהות

- הפעולה היא `invoke_agent_responses_api` (פרוטוקול Responses) או `invoke_agent_invocations_api`. יש לציין את היעד באמצעות אחד מאלה בלבד: `agent_name` או `agent_endpoint_id`. סוכני הנחיה וסוכנים מתארחים נתמכים; סוכני זרימת עבודה אינם נתמכים.
- `input` הוא מה שהסוכן מקבל. בגורמי הפעלה של אירועים, מטען האירוע מחליף אותו.
- כברירת מחדל, השגרה פועלת בזהות של **הסוכן**. `authorization.identity: creator` מריץ אותה בשמך, אך ניתן להגדיר זאת רק בעת יצירת השגרה.
- ניסיונות שליחה שנכשלו מתבצעים מחדש (עד 5 פעמים). הרצה מסומנת כהושלמה כאשר נקודת הקצה של הסוכן מקבלת את הקריאה עם מצב 2xx, ולא כשהסוכן מסיים את עבודתו.

### קובץ YAML או שורת הפקודה?

| השתמש ב- | כאשר |
|-----|------|
| קובץ YAML (`--file`, או `manage_routines.py create FILE`) | ניתן לבדיקה ולשימוש חוזר, ונשמר בבקרת המקור |
| דגלים (`azd ai routine create --trigger ...`) | ניסוי מהיר |

**שמות השדות משתנים בין הכלים.** הקבצים שב- [`routines/`](../../../lesson-10-routines/routines) משתמשים בשמות camelCase `azd` מצפה ל- (`cronExpression`, `timeZone`, `agentName`). `azd` נדחו snake_case ב- `--file` בבדיקה שלנו. ה-REST API וה-Python SDK משתמשים ב- snake_case (`cron_expression`), ולכן `manage_routines.py` ממיר עבורך.

## 2. יצירת סוכן היעד

סוכן הדוגמה כולל הוראות בלבד: הוא הופך כמה הערות לתקציר סטנד-אפ בן שלוש נקודות. הגדר את נקודת הקצה ואז צור אותו.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. הצגת תצוגה מקדימה של שגרה בלי להפעיל אותה

`--dry-run` מאמת את הקובץ (מינימום cron, אזור זמן, גורם מפעיל אחד, שדה סוכן אחד) ומדפיס את גוף ה-SDK. שום דבר לא נוצר.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. הפעלה חד-פעמית בעוד חמש דקות

`--run-in-minutes` מחליף את תאריך הדמה בקובץ ב״עכשיו ועוד N דקות״ לפי UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

מיד לאחר היצירה, `runs` כבר מופיעה הרצה אחת, `Running` במצב `queued`. בדוק שוב לאחר שיחלוף המועד: היא הופכת ל- `Finished` / `completed`, עם `attempt_source` `timer_delivery`, `response_id` ו- `task_id`. בבדיקה שלנו ההרצה הסתיימה כשנייה לאחר מועד ההפעלה שלה.

הפעל שגרה לפי דרישה באמצעות `dispatch`; הקלט חל על ההרצה הזאת בלבד:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. הפעלה לפי לוח זמנים, ואז השהיה

צור את שגרת ימי החול, הצג אותה ברשימה, ואז השבת אותה והפעל אותה מחדש. שגרה מושבתת לעולם לא מופעלת.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

שני קובצי ה- `*.disabled.yaml` מציגים שגרות שנוצרו באמצעות `enabled: false`: סיכום סוף שבוע, ושגרה שמשתמשת ב- `authorization.identity: creator`. צור אותן כשהן מושבתות, קרא אותן באמצעות `show`, והפעל רק כשזו אכן כוונתך.

## 6. אותו הדבר באמצעות `azd`

`azd` קורא את אותם קבצים. הפקודות דורשות נקודת קצה של פרויקט (`-p`, או `azd ai project set`) והפעלה של הפעלת `az` מושב. במחשב איטי, הקריאה הראשונה עלולה להיכשל עם שגיאת כניסה עד שאסימון Azure CLI נשמר במטמון; הרץ `az account get-access-token` פעם אחת ונסה שוב.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

דגלים מיועדים לניסויים מהירים, למשל `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. אפשר להגדיר את סוג גורם ההפעלה, סוג הפעולה וזהות השליחה רק בזמן היצירה; `update` משנה את השאר. הרץ `azd ai routine create --help` כדי לראות את הרשימה המלאה.

## ניקוי

מחק תחילה את **השגרות, ואז את הסוכן**. שגרה שנותרת פעילה ממשיכה לקרוא לסוכן שכבר אינו קיים, או ממשיכה לצרוך אסימונים אם הוא עדיין קיים. שמות שלא נוצרו מציגים פשוט את ההודעה "not found".

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` אמור להציג אפס פריטים שלך לפני שתמחק את הסוכן.

## בדיקת החלקים הלא מקוונים

משורש המאגר: `python -m unittest discover -v -s tests -p test_routines.py`. אין צורך בגישה ל-Azure.

## פתרון בעיות

| תסמין | סיבה ופתרון |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | מרווח cron קצר מ-5 דקות. השתמש ב- `*/5` או יותר. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | נתת לפקודת `azd` היצירה snake_case קובץ. השתמש ב-camelCase, או צור אותו באמצעות `manage_routines.py`. |
| `azd` נכשל עם `AzureDeveloperCLICredential: exit status 1` | שליפת אסימון איטית. הרץ `az` פעם אחת, ואז נסה שוב. `az account get-access-token` פעם אחת, ואז נסה שוב. |
| `azd ai routine list` מציג "No routines found" | נצפה בגרסה 1.0.0 כשהשירות הכיל שגרות. השתמש ב- `python manage_routines.py list`. |
| שגרה חד-פעמית לא מופעלת לעולם | `at` נמצא בעבר, אין בו היסט UTC, או שהשגרה מושבתת. |
| 404 בעת שליפת `response_id` | נצפה בבדיקה שלנו; קרא את רשומת ההרצה מתוך `runs` במקום זאת. |
| שגיאת הרשאה | נדרש תפקיד Foundry User או גבוה יותר בפרויקט. |

## השלבים הבאים

- עקוב אחר הרצות שגרה, עלויות וכשלים ב- [שיעור 12: ניטור בסביבת ייצור](../lesson-12-production-monitoring/README.md).
- השווה לקריאות בין סוכנים ב- [שיעור 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## מקורות

- [הפעלת סוכנים באמצעות שגרות (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [כלי תזכורות לסוכנים מתארחים (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->