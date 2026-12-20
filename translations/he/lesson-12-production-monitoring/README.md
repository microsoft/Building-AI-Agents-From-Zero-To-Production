# שיעור 12: ניטור סוכנים בסביבת ייצור (מעקב, KQL, הערכה רציפה)

> **מצב:** נבדק ב-10 בדצמבר 2026. מעקב בצד השרת זמין לכלל המשתמשים; מעקב בצד הלקוח
> מעקב, הערכה רציפה והתראות הערכה נמצאים ב **(תצוגה מקדימה)**. השלבים שבוצעו
> בפרויקט Microsoft Foundry פעיל מפורטים ב **מה אומת**.

[שיעור 3](../lesson-3-agent-evals/README.md) לימד אותך להעריך סוכן לפני ההשקה ו
הציג יכולות תצפית. השיעור הזה עוסק ב **לאחר ההשקה**: אתה מגלה מה משתמשים אמיתיים
חווים, כמה מהר ובאיזו עלות, והאם האיכות מידרדרת, בלי לקרוא יומנים ידנית.

## מה תלמדו

- לחבר משאב **Application Insights** מבוסס סביבת עבודה לפרויקט Foundry, כך שכל הפעלה של סוכן תפיק עקבות.
- להוסיף **מעקב בצד הלקוח** (בתצוגה מקדימה) כך שהקוד שלך והפעלת הסוכן ישתפו מזהה מעקב אחד.
- לשאול את נתוני הטלמטריה באמצעות **KQL**: כדי לראות הפעלות אחרונות, אחוזוני השהיה, שיעור שגיאות, שימוש באסימונים ועלות.
- לצרף **כלל הערכה רציפה** (בתצוגה מקדימה) כדי לדגום תגובות פעילות ולדרג אותן אוטומטית, ואז לקרוא את הציונים.
- לדעת מה `azd ai agent monitor` עושה (לסוכנים מתארחים בלבד) והיכן משתלבות התראות.

## דרישות מוקדמות

- הושלמו שיעורים 1–3; פרויקט Microsoft Foundry עם `gpt-5.1` פריסה; `az login` הושלם.
- Python 3.12 ומעלה ו `pip install -r requirements.txt` בשורש המאגר, וכן
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- הרשאות ליצירת משאב Application Insights וסביבת עבודה של Log Analytics, **Log Analytics Reader**
  בהם כדי להריץ שאילתות, ו **Foundry User** עבור הזהות המנוהלת של הפרויקט (הנחוצה לכללי הערכה).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ולמילוי מצייני המיקום.

## 1. חיבור Application Insights לפרויקט

צור סביבת עבודה של Log Analytics ומשאב Application Insights המבוסס על סביבת עבודה, ואז חבר אותו:
בפורטל Foundry, בחר **תפעול > ניהול** (או **בנייה > סוכנים > עקבות**) ו **חבר** משאב
Application Insights. לאחר מכן, עקבות בצד השרת עבור סוכני הנחיות וסוכנים מתארחים זורמות אוטומטית;
אין צורך להוסיף קוד.

הפורטל עושה זאת בלחיצה אחת. כדי ליצור סקריפט, צור את המשאבים באמצעות `az`, ואז הוסף חיבור לפרויקט מסוג
קטגוריה `AppInsights` (החיבור הוא צאצא של הפרויקט ב-ARM):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

שים את מחרוזת החיבור ב `.env` בתור `APPLICATIONINSIGHTS_CONNECTION_STRING` ואת מזהה ARM של הרכיב בתור
`APPINSIGHTS_RESOURCE_ID`. יצירת משאב App Insights גם יוצרת *חריגות כשלים* כלל התראה חכם
בקבוצת המשאבים שלך; זכור אותו בעת [ניקוי](#clean-up).

## 2. יצירת הסוכן והפקת עקבות

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (מעקב בצד הלקוח, **בתצוגה מקדימה**) מגדיר את היצואן של Azure Monitor, שואל שלוש
שאלות דרך נקודת הקצה Responses של הפרויקט ומדפיס **מזהה מעקב**. הבקשות חייבות לעבור דרך
נקודת הקצה של הפרויקט עם `agent_reference`, אחרת ההערכה הרציפה לא תוכל לראות אותן.
הנחיות ותשובות **אינן** מתועדות אלא אם מעבירים `--record-content`; השתמש בזה רק במהלך הפיתוח.
`--entra-auth` מייצא באמצעות זהות Entra שלך במקום מפתח מחרוזת החיבור (לא אומת בסביבה פעילה).

לוקח כמה דקות עד שנתוני הטלמטריה מופיעים ב-Application Insights. המתן פעם אחת ואז הרץ שאילתה. מיד לאחר
חיבור Application Insights, ייתכן שיחלפו כמה דקות עד שהשירות יתחיל לנתב אליו מקטעים בצד השרת:
בבדיקה בסביבה פעילה, שלוש ההפעלות הראשונות שנשלחו מיד לאחר החיבור הפיקו מקטעים בצד הלקוח בלבד, ואילו
הפעלות שנשלחו מאוחר יותר הפיקו מקטעים משני הצדדים. אם מקטעי הצד השרת חסרים, שלח שאלות נוספות לאחר המתנה קצרה.

## 3. שאילתת נתוני הטלמטריה באמצעות KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

המחירים שלמעלה הם ערכי מציין מיקום; השתמש בנתונים העדכניים מדף התמחור של Foundry.
מקטעי סוכן נשמרים בטבלה `dependencies` . השדות שבהם משתמשות השאילתות, וכולם נצפו בהרצה פעילה:

| שדה ב `customDimensions` | משמעות |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | איזה סוכן ואיזו גרסה הפיקו את המקטע |
| `gen_ai.request.model`, `gen_ai.response.model` | המודל שהתבקש והמודל שענה (התגובה כוללת סיומת תאריך) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | אסימונים לכל קריאה למודל, ב `chat` מקטעים |
| `gen_ai.conversation.id`, `gen_ai.response.id` | צירוף מעקב לשיחה או לתגובה |

שני דברים שמפתיעים אנשים:

- **כל הפעלה מופיעה פעמיים.** השירות מפיק `invoke_agent <name>:<version>` ובעקבות מעקב בצד הלקוח,
  התהליך שלך מפיק `invoke_agent <name>`. למקטע השירות יש `gen_ai.agent.version`; שאילתות ההפעלות, הנפח ו
  השגיאות כוללות רק אותו, כך שכל הפעלה נספרת פעם אחת.
- **לשמות המודלים יש סיומת תאריך** (לדוגמה `gpt-5.1-2025-11-13`), לכן יש לקבץ לפי מודל ולא לפי שם הפריסה.

נצפה בהרצה הפעילה (3 שאלות): `chat` חציון 50% של כ-1.7 שניות, השירות `invoke_agent` חציון 50% של כ-2.5 שניות, ו
266 אסימוני קלט ועוד 505 אסימוני פלט. שאילתת השגיאות לא החזירה שורות כי לא היו כשלים. שאילתות כשלים של קריאות לכלים
שאילתות כשלים (`execute_tool`) נכתבות באותה דרך, אך **לא אומתו בסביבה פעילה**: לסוכן ההדגמה אין כלים.

## 4. ניקוד תעבורה פעילה באמצעות הערכה רציפה (בתצוגה מקדימה)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

הכלל מופעל על `responseCompleted`, דוגם אחוז מהתגובות (`--sampling-rate`) ומגביל עלויות באמצעות
`--max-hourly-runs` (ברירת המחדל של השירות היא 100 הפעלות בשעה). כל תגובה שנדגמה הופכת להפעלת הערכה אחת
המדורגת באמצעות מעריכי ברירת המחדל (ברירת מחדל: רלוונטיות, היצמדות למשימה, אלימות). השתמש בשיעור דגימה נמוך בתעבורה
פעילה. וריאנט `scheduled` גרסה (`--interval-hours`, `--max-traces`) מדרג עקבות אחרונות לפי לוח זמנים; הוא
**בתצוגה מקדימה** ו **לא אומת בסביבה פעילה**.

תוצאה בסביבה פעילה: שלוש תגובות יצרו שלוש הפעלות שהושלמו. הבקשה הלא קשורה לנושא, שהסוכן סירב לה כראוי,
קיבלה ציון רלוונטיות של 1.0 ולא עמדה בסף הזה. הדבר מזכיר שכדאי לעיין בכשלים לפני שמגיבים
להם: סירוב יכול להיות התנהגות נכונה.

**באיזה API?** הקורס משתמש ב `openai_client.evals.create` בתוספת `project_client.evaluation_rules.create_or_update`
כי זה מה שמתועד כיום בדף Learn בנושא הערכה רציפה. ערכת ה-SDK של OpenAI מדפיסה
`DeprecationWarning` שה-Evals API הוצא משימוש, ו-Learn אינו מזכיר זאת. בדוק שוב את הדף
לפני שתבסס על כך את הפיתוח; השיעור הזה אינו מנחש מהו התחליף.

## 5. צפייה ביומנים פעילים באמצעות `azd ai agent monitor`

עבור סוכן **מתארח** סוכן (שיעורים 4, 5 ו-8) אפשר להזרים יומני מכולה:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

זה לא עובד עבור סוכן ההנחיות שבשיעור הזה. הדגלים נבדקו מול `azd ai agent monitor
--help` (azd agents 1.3.1) אבל הפקודה **לא אומתה בסביבה פעילה**.

## 6. התראות ולוח המחוונים (השלב הבא)

לא אומת בסביבה פעילה, למעט העובדה שיצירת Application Insights גם יוצרת כלל התראה של *חריגות כשלים* .
הכרטיסייה **בנייה > סוכנים > ניטור** ב-Foundry מציגה הערכות חוזרות, צוות אדום מתוזמן (בתצוגה מקדימה)
והתראות הערכה (בתצוגה מקדימה). כללי התראה של Azure Monitor על שאילתות KQL משלך (לדוגמה, שיעור שגיאות גבוה מ-
סף) הם השלב הבא; צור אותם מתוך השאילתות שב `kql_queries.py`.

## מה אומת

אומת ב-10 בדצמבר 2026 עם azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 ו-openai 3.63.0, מול פרויקט פעיל:
יצירת המשאבים, חיבור הפרויקט, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` ו `errors` עם המסנן הסופי על `gen_ai.agent.version`, נבדקו
מול ספירה גולמית של שני סוגי המקטעים; `trace`, `latency` ו `tokens` בהרצה מוקדמת יותר),
`create_evaluation_rule.py` (מעריכים, רציף, רשימה, תוצאות, השהיה, חידוש, מחיקה) וניקוי.
השאילתה `errors` לא החזירה שורות כי לא היו כשלים, ולכן מסלול הטיפול בכשלים לא נבדק בסביבה פעילה.
**לא אומת בסביבה פעילה:** הכלל המתוזמן, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
שאילתות כשלים של קריאות לכלים, כללי התראה ותצוגות הפורטל. הבדיקות הלא מקוונות שב
`tests/test_production_monitoring.py` אינן דורשות רשת.

## ניקוי

מחק לפי הסדר הזה. תחילה כללים מתוזמנים כדי להפסיק את החיוב:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## פתרון בעיות

| תסמין | תיקון |
|---|---|
| שאילתות לא מחזירות שורות | המתן כמה דקות לאחר ההפעלה; ודא את חלון הזמן ואת `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | מחשב איטי; הגדר `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| הפעלות הערכה מסתיימות בכישלון | קרא לסוכן דרך נקודת הקצה Responses של הפרויקט עם `agent_reference`. |
| כלל ההערכה נדחה | הענק לזהות המנוהלת של הפרויקט את התפקיד **Foundry User** במשאב Foundry. |
| הגישה לשאילתה נדחתה | הוסף את התפקיד **Log Analytics Reader** (ואת Privileged Monitoring Data Reader עבור טבלאות מוגנות). |
| HTTP 429 מממשק ה-API של השאילתות | העזר ממתין ומנסה שוב; צמצם את חלון הזמן. |
| הספירות נראות כפולות | אתה סופר מקטעי לקוח ושירות; סנן לפי `gen_ai.agent.version`. |

## מקורות

- [הגדרת מעקב לסוכני Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [מעקב בצד הלקוח (בתצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [הערכה רציפה ומתוזמנת (בתצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [לוח מחוונים לניטור סוכנים](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## השלבים הבאים

- השתמש באותות האלה כדי לשפר את הסוכן ב [שיעור 9](../../../lesson-9-agent-optimizer).
- התנה שחרורים בהערכות והפץ בבטחה ב [שיעור 13](../../../lesson-13-agent-cicd).
- תזמן הפעלות חוזרות או מונעות-אירועים באמצעות [שיעור 10: שגרות](../lesson-10-routines/README.md) (בתצוגה מקדימה).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->