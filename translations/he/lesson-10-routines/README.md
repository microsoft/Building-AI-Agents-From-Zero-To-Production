# שיעור 10: הפעלת סוכנים לפי לוח זמנים או בעקבות אירוע באמצעות רוטינות (תצוגה מקדימה)

> **תצוגה מקדימה.** רוטינות וההרחבה `azd ai routine` נמצאות בתצוגה מקדימה ועשויות להשתנות. השיעור הזה נבדק מול Microsoft Learn והשירות הפעיל ב-10 בדצמבר 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

עד כה הפעלתם כל ריצה של סוכן בעצמכם. **רוטינה** מורה ל-Microsoft Foundry להפעיל סוכן עבורכם כשמתרחש אירוע הפעלה: בשעה מסוימת, לפי לוח זמנים של cron או כשמגיע אירוע. בשיעור הזה תבנו סוכן קטן ל״תקציר ישיבת צוות״, תפעילו אותו באמצעות רוטינה חד-פעמית ורוטינת cron, תבדקו את הריצות ותמחקו הכול.

## מה אומת

| חלק | מצב |
|------|--------|
| בדיקות לא מקוונות (`tests/test_routines.py`): סכמת YAML, מינימום cron, לוגיקת עזר, פקודות README, ללא מזהים | עברו מקומית; CI מריץ אותן בכל בקשת משיכה |
| יצירת הסוכן והרוטינות באמצעות Python SDK; רוטינה חד-פעמית ורוטינת `*/5` cron הופעלו והסתיימו כל אחת; `enable`, `disable`, `dispatch`, `list`, `delete` | ריצה פעילה ב-10 בדצמבר 2026 |
| `azd ai routine create --file`, `show`, `delete` | ריצה פעילה. `list` החזירה ״לא נמצאו רוטינות״ אף שהיו רוטינות; השתמשו ב-SDK כדי `list` (לעיין ב [פתרון בעיות](#troubleshooting)) |
| קריאת תשובת הסוכן עבור ריצת רוטינה | **לא אומת.** רשומת הריצה מספקת `response_id`, אך שליפתה מ-Responses API החזירה 404 בבדיקה שלנו |
| מפעילי אירועים (`github_issue`, Teams `custom`) | **לא הורצה.** הם זקוקים לחיבור GitHub או Teams; הם מתוארים על סמך Learn בלבד |
| `azd ai routine update`, ו `create` עם `--trigger/--at/--time-zone` דגלים | **לא הורץ בשירות הפעיל** |

## מטרות הלמידה

- הסבירו מהי רוטינה ומה היא אינה.
- בחרו מפעיל (חד-פעמי, חוזר, אירוע) והקפידו על המגבלות שלו.
- כתבו רוטינה בקובץ YAML או צרו אותה משורת הפקודה או באמצעות Python.
- קראו את היסטוריית הריצות, השהו רוטינה ו **מחקו אותה** כדי שתפסיק לצרוך אסימונים.

## דרישות מוקדמות

- שיעורים 1–2 (סוכן הנחיה) ובמקרה של סביבה מתארחת, [שיעור 4](../lesson-4-agentdeployment/README.md) ו [שיעור 5](../lesson-5-hosted-agents-production/README.md).
- פרויקט Microsoft Foundry עם `gpt-5.1` פריסה, באזור [נתמך](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (לא UK West, Switzerland West, Japan West, UAE North או Norway East).
- תפקיד **Foundry User** או תפקיד גבוה יותר (ומעלה) בפרויקט.
- Python 3.12+, Azure CLI (`az login`) ו-Azure Developer CLI (`azd`) עם ההרחבה של routines: `azd ext install azure.ai.routines`.

> **עלות.** רוטינה ממשיכה לפעול, וכל הפעלה מפעילה את המודל, עד שתמחקו אותה. מחקו כל רוטינה שתיצרו. סעיף [ניקוי](#clean-up) צריך לעלות בדעתכם תחילה, ולא בסוף.

## 1. מהי רוטינה

רוטינה היא כלל שמור: **מפעיל אחד** בתוספת **פעולה אחת**. כשהמפעיל מופעל, Foundry קורא לסוכן שלכם עם הקלט ששמרתם. רוטינה אינה:

| זה לא | למה |
|-----------|-----|
| קריאת [A2A](../lesson-7-multi-agent-a2a/README.md) ל | קריאת A2A היא מצב שבו סוכן אחד קורא לסוכן אחר בזמן שאתם ממתינים. לרוטינה אין גורם קורא: הפלטפורמה היא הגורם הקורא, מאוחר יותר. |
| משימת CI או cron במחשב שלכם | היא פועלת ב-Foundry, עם הזהות של הסוכן, גם כשהמחשב הנייד שלכם כבוי. |
| הלולאה של הסוכן המתארח עצמו | סוכן מתארח מריץ את הקוד שלכם כשקוראים לו. רוטינה קובעת *מתי* לקרוא לו. כלי התזכורות הזמין רק לסוכנים מתארחים מאפשר לסוכן לתזמן את עצמו במקום זאת. |

### מפעילים

| מפעיל `type` | מופעל | מגבלות |
|----------------|-------|--------|
| `schedule` | לפי ביטוי cron בן 5 שדות | לפחות 5 דקות בין ריצה לריצה (השירות דוחה `*/2 * * * *`); `time_zone` נדרש (שם IANA או Windows) |
| `timer` | פעם אחת, בזמן ISO 8601 עם היסט UTC | הפעלה חד-פעמית; היא אינה חוזרת |
| `github_issue` | כשבעיה נפתחת או נסגרת | נדרשים חיבור GitHub, בעלים, מאגר ו `issue_event` |
| `custom` (Teams) | בהגעת הודעה חדשה לערוץ | נדרשים חיבור Teams ופרטי ערוץ |

### פעולה, קלט וזהות

- הפעולה היא `invoke_agent_responses_api` (פרוטוקול Responses) או `invoke_agent_invocations_api`. ציינו את היעד באמצעות אחד מאלה בלבד: `agent_name` או `agent_endpoint_id`. סוכני הנחיה וסוכנים מתארחים פועלים; סוכני workflow אינם פועלים.
- `input` הוא מה שהסוכן מקבל. במפעילי אירועים, מטען האירוע מחליף אותו.
- כברירת מחדל, הרוטינה פועלת בזהות של **הסוכן**. `authorization.identity: creator` מפעיל אותה בזהות שלכם, אך אפשר להגדיר זאת רק בעת יצירת הרוטינה.
- ניסיונות שליחה שנכשלו מתבצעים שוב (עד 5 ניסיונות). ריצה מסומנת כהושלמה כשה-endpoint של הסוכן מקבל את הקריאה עם מצב 2xx, ולא כשהסוכן מסיים את עבודתו.

### קובץ YAML או שורת פקודה?

| השתמשו ב | כאשר |
|-----|------|
| קובץ YAML (`--file`, או `manage_routines.py create FILE`) | ניתן לבדיקה ולשחזור, ונשמר בבקרת מקור |
| דגלים (`azd ai routine create --trigger ...`) | ניסוי מהיר |

**שמות השדות שונים בין הכלים.** הקבצים ב [`routines/`](../../../lesson-10-routines/routines) משתמשים בשמות camelCase `azd` מצפה ל (`cronExpression`, `timeZone`, `agentName`). `azd` נדחה snake_case ב `--file` בבדיקה שלנו. ממשק REST API ו-Python SDK משתמשים ב snake_case (`cron_expression`), ולכן `manage_routines.py` מבצע את ההמרה עבורכם.

## 2. יצירת סוכן היעד

סוכן הדוגמה כולל הנחיות בלבד: הוא הופך כמה הערות לתקציר ישיבת צוות בן שלוש נקודות. הגדירו את ה-endpoint ואז צרו אותו.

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

## 3. תצוגה מקדימה של רוטינה בלי להפעיל אותה

`--dry-run` מאמת את הקובץ (מינימום cron, אזור זמן, מפעיל אחד, שדה סוכן אחד) ומציג את גוף ה-SDK. לא נוצר דבר.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. הפעלה חד-פעמית, בעוד חמש דקות

`--run-in-minutes` מחליף את תאריך מציין המיקום בקובץ ב״עכשיו ועוד N דקות״ לפי UTC.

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

מיד לאחר היצירה, `runs` כבר מופיעה ריצה אחת, `Running` בשלב `queued`. בדקו שוב לאחר שהזמן עובר: המצב משתנה ל `Finished` / `completed`, עם `attempt_source` `timer_delivery`, `response_id` ו `task_id`. בבדיקה שלנו הריצה הסתיימה בערך שנייה אחת לאחר מועד ההפעלה שלה.

הפעילו רוטינה לפי דרישה באמצעות `dispatch`; הקלט חל רק על הריצה הזאת:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. הפעלה לפי לוח זמנים ואז השהיה

צרו את הרוטינה לימי חול, הציגו אותה ברשימה ואז השביתו והפעילו אותה מחדש. רוטינה מושבתת אינה מופעלת לעולם.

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

שני ה `*.disabled.yaml` קבצים מציגים רוטינות שנוצרו באמצעות `enabled: false`: סיכום יום שישי, ואחת המשתמשת ב `authorization.identity: creator`. צרו אותן כשהן מושבתות, קראו אותן באמצעות `show`, והפעילו רק כשאתם מתכוונים לכך.

## 6. אותו הדבר באמצעות `azd`

`azd` קורא את אותם הקבצים. הפקודות זקוקות ל-endpoint של פרויקט (`-p`, או `azd ai project set`) ולהפעלה של `az` הפעלה מאומתת. במחשב איטי, הקריאה הראשונה עלולה להיכשל עם שגיאת התחברות עד שמאוחסן במטמון האסימון של Azure CLI; הריצו `az account get-access-token` פעם אחת ונסו שוב.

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

דגלים מיועדים לניסויים מהירים, למשל `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. אפשר להגדיר את סוג המפעיל, סוג הפעולה וזהות השליחה רק בעת היצירה; `update` משנה את השאר. הריצו `azd ai routine create --help` כדי לראות את הרשימה המלאה.

## ניקוי

מחקו תחילה את **הרוטינות, ולאחר מכן את הסוכן**. רוטינה שנותרה ממשיכה לפעול מול סוכן שכבר אינו קיים, או ממשיכה לצרוך אסימונים אם הוא קיים. שמות שלא נוצרו פשוט מדווחים ״לא נמצא״.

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

`list` אמור להציג רק את הפריטים שלכם לפני שתמחקו את הסוכן.

## בדיקת החלקים הלא מקוונים

מתיקיית השורש של המאגר: `python -m unittest discover -v -s tests -p test_routines.py`. אין צורך בגישה ל-Azure.

## פתרון בעיות

| תסמין | סיבה ופתרון |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | מרווח cron קצר מ-5 דקות. השתמשו ב `*/5` או יותר. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | נתתם לפקודת `azd` היצירה קובץ snake_case . השתמשו ב-camelCase, או צרו אותו באמצעות `manage_routines.py`. |
| `azd` נכשל עם `AzureDeveloperCLICredential: exit status 1` | שליפה איטית של `az` אסימון. הריצו `az account get-access-token` פעם אחת, ואז נסו שוב. |
| `azd ai routine list` מציג ״לא נמצאו רוטינות״ | נראה בגרסה 1.0.0 בזמן שהיו רוטינות בשירות. השתמשו ב `python manage_routines.py list`. |
| רוטינה חד-פעמית אינה מופעלת לעולם | `at` נמצא בעבר, אין לו היסט UTC או שהרוטינה מושבתת. |
| 404 בעת שליפת `response_id` | של ריצה. נראה בבדיקה שלנו; קראו את רשומת הריצה מתוך `runs` במקום זאת. |
| שגיאת הרשאה | נדרש לכם תפקיד Foundry User ומעלה בפרויקט. |

## השלבים הבאים

- עקבו אחר ריצות, עלויות וכשלים של רוטינות ב [שיעור 12: ניטור בסביבת ייצור](../lesson-12-production-monitoring/README.md).
- השוו לקריאות בין סוכנים ב [שיעור 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## מקורות

- [הפעלת סוכנים באמצעות רוטינות (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [כלי תזכורות לסוכנים מתארחים (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->