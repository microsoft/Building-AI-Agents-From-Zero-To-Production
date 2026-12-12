# שיעור 12: ניטור סוכנים בסביבת ייצור (מעקב, KQL, הערכה רציפה)

> **סטטוס:** נבדק ב-10 בדצמבר 2026. מעקב בצד השרת זמין בדרך כלל; מעקב בצד הלקוח
> מעקב, הערכה רציפה והתראות הערכה נמצאים ב **(תצוגה מקדימה)**. השלבים שבוצעו
> מול פרויקט Microsoft Foundry פעיל מפורטים ב **מה אומת**.

[שיעור 3](../lesson-3-agent-evals/README.md) לימד אותך להעריך סוכן לפני ההשקה ו
הציג יכולות ניטור. השיעור הזה עוסק ב **לאחר ההשקה**: מגלים מה משתמשים אמיתיים
חווים, כמה מהר וכמה זה עולה, והאם האיכות מידרדרת, בלי לקרוא יומנים ידנית.

## מה תלמדו

- חבר משאב **Application Insights** מבוסס סביבת עבודה לפרויקט Foundry, כך שכל הפעלה של סוכן תפיק מעקבים.
- הוסף **מעקב בצד הלקוח** (תצוגה מקדימה) כדי שהקוד שלך והפעלת הסוכן ישתפו מזהה מעקב אחד.
- בצע שאילתות בטלמטריה באמצעות **KQL**: הפעלות אחרונות, אחוזוני השהיה, שיעור שגיאות, שימוש באסימונים ועלות.
- צרף כלל **הערכה רציפה** (תצוגה מקדימה) כדי שמדגם של תגובות בזמן אמת יקבל ציונים באופן אוטומטי, ואז עיין בציונים.
- דע מה `azd ai agent monitor` עושה (לסוכנים מתארחים בלבד) ואיפה ההתראות משתלבות.

## דרישות מוקדמות

- השלמת שיעורים 1–3; פרויקט Microsoft Foundry עם פריסה של `gpt-5.1` ; `az login` הושלם.
- Python 3.12+ ו- `pip install -r requirements.txt` בשורש המאגר, וכן
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- הרשאות ליצירת משאב Application Insights וסביבת עבודה של Log Analytics, **Log Analytics Reader**
  בהם לצורך הפעלת שאילתות, ו- **Foundry User** עבור הזהות המנוהלת של הפרויקט (שנדרשת לכללי הערכה).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ולמילוי מצייני המיקום.

## 1. חיבור Application Insights לפרויקט

צור סביבת עבודה של Log Analytics ומשאב Application Insights מבוסס סביבת עבודה, ואז חבר אותם:
בפורטל Foundry, בחר **תפעול > ניהול** (או **בנייה > סוכנים > מעקבים**) ואז **חבר** משאב
Application Insights. מעקבים בצד השרת עבור סוכני הנחיות וסוכנים מתארחים יזרמו אוטומטית;
אין צורך להוסיף קוד.

הפורטל עושה זאת בלחיצה אחת. כדי לתזמן זאת בסקריפט, צור את המשאבים באמצעות `az`, ואז הוסף לפרויקט חיבור
מהקטגוריה `AppInsights` (החיבור הוא צאצא של הפרויקט ב-ARM):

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

הוסף את מחרוזת החיבור אל `.env` בתור `APPLICATIONINSIGHTS_CONNECTION_STRING` ואת מזהה ה-ARM של הרכיב בתור
`APPINSIGHTS_RESOURCE_ID`. יצירת משאב App Insights יוצרת גם כלל התראות של *Failure Anomalies* smart-detector
בקבוצת המשאבים שלך; זכור זאת בעת [הניקוי](#clean-up).

## 2. יצירת הסוכן והפקת מעקבים

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (מעקב בצד הלקוח, **תצוגה מקדימה**) מגדיר את יצואן Azure Monitor, שולח שלוש
שאלות דרך נקודת הקצה Responses של הפרויקט ומדפיס **מזהה מעקב**. הבקשות חייבות לעבור דרך
נקודת הקצה של הפרויקט עם `agent_reference`, אחרת ההערכה הרציפה לא תוכל לראות אותן.
הנחיות ותשובות **אינן** נרשמות אלא אם מעבירים `--record-content`; השתמש בכך רק במהלך הפיתוח.
`--entra-auth` מייצא באמצעות זהות Entra שלך במקום באמצעות המפתח של מחרוזת החיבור (לא אומת בזמן אמת).

הטלמטריה מופיעה ב-Application Insights לאחר כמה דקות. המתן פעם אחת ואז הרץ שאילתה. מיד אחרי
חיבור Application Insights, לשירות עשויות להידרש כמה דקות כדי להתחיל לנתב אליו מקטעים בצד השרת:
בבדיקה הפעילה, שלוש ההפעלות הראשונות שנשלחו מיד לאחר החיבור הפיקו מקטעים בצד הלקוח בלבד, ואילו
הפעלות שנשלחו מאוחר יותר הפיקו מקטעים משני הצדדים. אם המקטעים בצד השרת חסרים, שלח שאלות נוספות לאחר המתנה קצרה.

## 3. ביצוע שאילתות בטלמטריה באמצעות KQL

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

המחירים שלמעלה הם מצייני מיקום; השתמש בנתונים העדכניים מדף התמחור של Foundry.
מקטעי סוכן נכתבים לטבלה `dependencies` . השדות שבהם משתמשות השאילתות, כולם נצפו בהרצה חיה:

| שדה ב- `customDimensions` | משמעות |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | איזה סוכן ואיזו גרסה הפיקו את המקטע |
| `gen_ai.request.model`, `gen_ai.response.model` | המודל שהתבקש והמודל שהשיב (לתגובה מצורפת סיומת תאריך) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | אסימונים לכל קריאת מודל, ב- `chat` מקטעים |
| `gen_ai.conversation.id`, `gen_ai.response.id` | קשר בין מעקב לשיחה או לתגובה |

שני דברים שמפתיעים אנשים:

- **כל הפעלה מופיעה פעמיים.** השירות מפיק `invoke_agent <name>:<version>` וגם, כשמופעל מעקב בצד הלקוח,
  התהליך שלך מפיק `invoke_agent <name>`. למקטע השירות יש `gen_ai.agent.version`; שאילתות ההפעלות, הנפח ו
  השגיאות כוללות רק אותו, כך שכל הפעלה נספרת פעם אחת.
- **לשמות המודלים מצורפת סיומת תאריך** (לדוגמה `gpt-5.1-2025-11-13`), לכן יש לקבץ לפי מודל ולא לפי שם הפריסה.

נצפה בהרצה הפעילה (3 שאלות): `chat` p50 של כ-1.7 שניות, השירות `invoke_agent` p50 של כ-2.5 שניות, ו-
266 אסימוני קלט ועוד 505 אסימוני פלט. שאילתת השגיאות לא החזירה שורות כי לא היו כשלים. שאילתות לכשלים בקריאות לכלים
לכשלים (`execute_tool`) נכתבות באותה דרך, אך **לא אומתו בזמן אמת**: לסוכן ההדגמה אין כלים.

## 4. מתן ציונים לתעבורה בזמן אמת באמצעות הערכה רציפה (תצוגה מקדימה)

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

הכלל מופעל על `responseCompleted`, דוגם אחוז מסוים מהתגובות (`--sampling-rate`) ומגביל את העלות באמצעות
`--max-hourly-runs` (ברירת המחדל של השירות היא 100 הפעלות בשעה). כל תגובה שנדגמה הופכת להפעלת הערכה אחת
שמקבלת ציון מהמעריכים (ברירת מחדל: רלוונטיות, היצמדות למשימה, אלימות). השתמש בשיעור דגימה נמוך בתעבורה אמיתית. וריאנט
בתעבורה אמיתית. וריאנט `scheduled` מעריך (`--interval-hours`, `--max-traces`) מעקבים אחרונים לפי לוח זמנים; הוא
**בתצוגה מקדימה** ו **לא אומת בזמן אמת**.

תוצאה בזמן אמת: שלוש תגובות הניבו שלוש הפעלות שהושלמו. הבקשה הלא קשורה שהסוכן סירב לה בצדק
קיבלה ציון 1.0 ברלוונטיות ולא עמדה בסף הזה. זו תזכורת לבדוק כשלים לפני שמחליטים
לפעול לפיהם: סירוב יכול להיות ההתנהגות הנכונה.

**באיזה API??** הקורס משתמש ב- `openai_client.evals.create` בתוספת `project_client.evaluation_rules.create_or_update`
כי זה מה שמתועד כיום בדף Learn על הערכה רציפה. ערכת OpenAI SDK מדפיסה אזהרה
`DeprecationWarning` שלפיה Evals API הוצא משימוש, ו-Learn אינו מזכיר אותו. בדוק שוב את הדף
לפני שתסתמך על כך; השיעור הזה אינו מנחש מה יבוא במקום.

## 5. צפייה ביומנים בזמן אמת באמצעות `azd ai agent monitor`

עבור סוכן **מתארח** כמו זה שב (שיעורים 4, 5 ו-8) אפשר להזרים יומני קונטיינר:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

זה לא עובד עבור סוכן ההנחיות שבשיעור הזה. הדגלים נבדקו מול `azd ai agent monitor
--help` (azd agents 1.3.1) אבל הפקודה **לא אומתה בזמן אמת**.

## 6. התראות ולוח המחוונים (מה הלאה)

לא אומת בזמן אמת, למעט העובדה שיצירת Application Insights יוצרת גם כלל התראות של *Failure Anomalies* .
הכרטיסייה **בנייה > סוכנים > ניטור** ב-Foundry מציגה הערכות חוזרות, צוות אדום מתוזמן (תצוגה מקדימה)
והתראות הערכה (בתצוגה מקדימה). כללי התראות של Azure Monitor המבוססים על KQL משלך (לדוגמה, שיעור שגיאות מעל
סף) הם השלב הבא; בנה אותם מהשאילתות שבסעיף `kql_queries.py`.

## מה אומת

אומת ב-10 בדצמבר 2026 באמצעות azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 ו-openai 3.63.0 מול פרויקט פעיל:
יצירת המשאבים, חיבור הפרויקט, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` ו `errors` עם המסנן הסופי על `gen_ai.agent.version`, נבדק
מול ספירה גולמית של שני סוגי המקטעים; `trace`, `latency` ו `tokens` בהרצה מוקדמת יותר),
`create_evaluation_rule.py` (מעריכים, רציף, רשימה, תוצאות, השהיה, חידוש, מחיקה) וניקוי.
השאילתה `errors` החזירה אפס שורות כי לא היו כשלים, ולכן נתיב הכשל שלה לא נבדק בזמן אמת.
**לא אומת בזמן אמת:** הכלל המתוזמן, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
שאילתות לכשלים בקריאות לכלים, כללי התראות ותצוגות הפורטל. הבדיקות הלא מקוונות ב-
`tests/test_production_monitoring.py` אינן דורשות רשת.

## ניקוי

מחק בסדר הבא. תחילה את הכללים המתוזמנים כדי שיפסיקו לחייב:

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
| השאילתות לא מחזירות שורות | המתן כמה דקות לאחר ההפעלה; ודא את חלון הזמן ואת `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | מחשב איטי; הגדר `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| הפעלת הערכה מסתיימת ככישלון | קרא לסוכן דרך נקודת הקצה Responses של הפרויקט עם `agent_reference`. |
| ההרשאה לכלל ההערכה נדחתה | הענק לזהות המנוהלת של הפרויקט את התפקיד **Foundry User** במשאב Foundry. |
| השאילתה נדחתה | הוסף **Log Analytics Reader** (וגם Privileged Monitoring Data Reader עבור טבלאות מוגנות). |
| HTTP 429 מממשק ה-API של השאילתות | העוזר ממתין ומנסה שוב; צמצם את חלון הזמן. |
| הספירות נראות כפולות | נספרים מקטעי לקוח ושירות; סנן לפי `gen_ai.agent.version`. |

## מקורות

- [הגדרת מעקב עבור סוכני Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [מעקב בצד הלקוח (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [הערכה רציפה ומתוזמנת (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [לוח מחוונים לניטור סוכנים](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## השלבים הבאים

- השתמש באותות האלה כדי לשפר את הסוכן ב [שיעור 9](../../../lesson-9-agent-optimizer).
- הצב תנאי סף לשחרורים על סמך הערכות והפץ בבטחה ב [שיעור 13](../../../lesson-13-agent-cicd).
- תזמן הפעלות חוזרות או מונעות אירועים באמצעות [שיעור 10: שגרות](../lesson-10-routines/README.md) (תצוגה מקדימה).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->