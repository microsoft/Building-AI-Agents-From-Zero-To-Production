# שיעור 14: זיכרון לטווח ארוך ומיומנויות לשימוש חוזר עבור סוכני Foundry (תצוגה מקדימה)

> **מצב: תצוגה מקדימה. נבדק ב-10 בדצמבר 2026.** מאגרי זיכרון, כלי חיפוש הזיכרון, מיומנויות של Foundry
> ומסגרת העבודה של Microsoft Copilot נמצאים כולם בתצוגה מקדימה. שמות, מגבלות ואזורים עשויים
> להשתנות. ראו את [תנאי השימוש הנוספים עבור תצוגות מקדימות של Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## מה תלמדו

- איך **מאגר זיכרון** שומר עובדות על משתמש בין שיחות, ובמה הוא שונה מאחסון
  השיחות ב [שיעור 5](../lesson-5-hosted-agents-production/README.md).
- איך לתחום את הזיכרון לכל משתמש, לצרף אותו לסוכן באמצעות כלי חיפוש הזיכרון ולמחוק את הזיכרונות של
  המשתמש.
- איך ליצור **מיומנות** (חבילה עם גרסאות `SKILL.md` ממוספרות), לפרסם גרסה 2 ולצרף לסוכן גרסה
  מוצמדת.
- במה מיומנויות שונות מהכלים ומשרתי MCP שניהלתם ב [שיעור 6](../lesson-6-toolbox/README.md).

## דרישות מוקדמות

| דרוש | פרטים |
|------|--------|
| פרויקט Foundry | פרויקט Microsoft Foundry באזור שתומך בזיכרון (ובמסגרת העבודה של Copilot לצעד צירוף המיומנות). בדקו את דפי Learn תחת [מקורות](#sources). |
| תפקיד | Foundry User בפרויקט |
| מודל צ'אט | פריסה של `gpt-5.1` מודל (`FOUNDRY_MODEL`) |
| מודל הטמעות | פריסת הטמעות באותו פרויקט (`MEMORY_EMBEDDING_MODEL`). הדוגמה של Learn משתמשת ב- `text-embedding-3-small`. בדקו את לוח הזמנים להוצאה משימוש של מודלים לפני הבחירה. |
| כלים | Python 3.12 ומעלה, Azure CLI עם כניסה מאומתת (`az login`), `azd` 1.40.2 ואילך עם ההרחבה `azure.ai.skills` 1.0.1 |
| חבילות | `pip install -r requirements.txt` (משתמש ב- `azure-ai-projects` 2.11.0) |
| עלות | החיוב כולל את פריסת ההטמעות, קריאות המודל וחילוץ הזיכרון. שמרו על קיבולת קטנה ונקו בסיום. |

## 1. מושגים

### זיכרון לעומת היסטוריית שיחות

| | אחסון שיחות (שיעור 5) | מאגר זיכרון (השיעור הזה, תצוגה מקדימה) | היסטוריה שאתם מאחסנים בעצמכם |
|---|---|---|---|
| מכיל | כל תור של שיחה אחת | עובדות על המשתמש, תקצירים והוראות שנלמדו, לאחר זיקוק | כל מה שתתכננו |
| משך חיים | שיחה אחת | בין שיחות, לפי מפתח `scope` | עד שתמחקו אותו |
| חילוץ | ללא (הפעלה חוזרת) | מתבצע עבורכם באמצעות מודל צ'אט, ולאחר מכן מוטמע לצורך חיפוש | אתם כותבים אותו |
| נדרש | מזהה שיחה | מודל צ'אט, מודל הטמעות ותחום לכל משתמש | מסד נתונים וקוד אחזור |
| מחיקה | מחיקת השיחה | `delete_scope` עבור משתמש אחד, או מחיקת המאגר | הקוד שלכם |

השתמשו בזיכרון עבור עובדות שהסוכן *למד* על אדם. השתמשו ב-Foundry IQ או ב-AI Search עבור ידע ארגוני שנערך בקפידה,
ובחיפוש קבצים עבור המסמכים של המשתמש עצמו.

### מיומנויות לעומת כלים לעומת MCP

| | כלי או שרת MCP ([שיעור 6](../lesson-6-toolbox/README.md)) | מיומנות (השיעור הזה, תצוגה מקדימה) |
|---|---|---|
| מה זה | נקודת קצה שניתן לקרוא לה וש *מבצעת* משהו | תיקייה עם קובץ `SKILL.md` שאומר למודל *איך* לעשות משהו |
| ניהול גרסאות | גרסאות של ארגז הכלים | גרסאות מיומנות בלתי ניתנות לשינוי, לצד ברירת מחדל שניתן להזיז |
| מריץ קוד | כן, בשרת | לא, אלה הוראות (ובתוספת קובצי עזר אופציונליים) |

אפשר להצמיד מיומנות לסוכן הנחיות שמשתמש במסגרת העבודה של Microsoft Copilot (בתצוגה מקדימה), לצרף אותה ל
ארגז כלים או להוריד אותה לפרויקט של סוכן.

## 2. זיכרון

### יצירת פריסת ההטמעות

מאגר זיכרון זקוק לפריסת הטמעות. צרו אחת בחשבון Foundry שלכם (פריסות נמצאות ברמת
החשבון, ולא המינוי). קיבולת 1 מספיקה לשיעור הזה. אם `Standard` אינה מוצעת
באזור שלכם, השתמשו ב- `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### הגדרת הסביבה

העתיקו `.env.example`, מלאו את הפרטים וייצאו אותה. דוגמה להפעלה אחת:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### יצירת המאגר והסוכן, ולאחר מכן הפעלת ההדגמה

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` יוצר את מאגר הזיכרון (`MemoryStoreDefaultDefinition` עם מודלי הצ'אט וההטמעות שלכם,
כאשר פרופיל המשתמש ותקציר הצ'אט מופעלים) ועם סוכן הנחיות ש `MemorySearchPreviewTool`. הכלי
מוגדר לתחום `{{$userId}}`, ש-Foundry ממלא מתוך הכותרת `x-memory-user-id` שאתם שולחים בכל קריאה.

`demo` מריץ שלוש שיחות:

1. אליס אומרת שהיא צמחונית, אוהבת קפה בקלייה כהה ועובדת עם Python.
2. הסקריפט ממתין **פעם אחת** (ברירת מחדל 70 שניות) מכיוון שהחילוץ הוא אסינכרוני ומושהה באמצעות
   `update_delay`.
3. בשיחה חדשה לגמרי, אליס שואלת מה להזמין. הסוכן נזכר בעובדות עליה.
4. בשיחה חדשה עם בוב נשאלת אותה שאלה. הסוכן אינו יודע עליו דבר.

פלט שהתקבל (מקוצר):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### בדיקת זיכרונות של משתמש ומחיקתם

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

חמשת הפריטים כללו עובדות מפרופיל, תקציר צ'אט ושני פריטים *נוהליים* פריטים (של הוראות
שנלמדו). זיכרון נוהלי מופעל כברירת מחדל, לכן צפו ליותר מהעובדות שהקלדתם.

### פרטיות ובטיחות

- מאגרי זיכרון מאחסנים נתונים אישיים. ספרו למשתמשים מה נשמר ואפשרו להם למחוק אותו
  (`delete_scope` לפי משתמש; מחיקת המאגר אינה הפיכה).
- השתמשו ב- `user_profile_details` כדי להחריג נתונים רגישים, וב- `default_ttl_seconds` (שמוגדר בעת היצירה)
  כדי לקבוע תפוגה אוטומטית.
- זיכרון עלול להיות מורעל באמצעות הזרקת הנחיות. השתמשו ב-Content Safety ובדקו אותו מול ניסיונות תקיפה.
- מגבלות: 100 תחומים למאגר ו-10,000 זיכרונות לכל תחום. אין תמיכה ב-VNet.

## 3. מיומנויות

שתי גרסאות המיומנות שבתיקייה זו הן `skills/dev-onboarding/v1` ו- `v2`. גרסה 2 מוסיפה שלב חובה של הדרכת אבטחה. בכל תיקייה יש קובץ
עם `SKILL.md` ו- `name` ו- `description` כותרת
קדמית (שניהם ללא מרכאות; השם מורכב מאותיות קטנות, ספרות ומקפים, עד 64 תווים).

### באמצעות azd

קבוצת הפקודות היא `azd ai skill` (ביחיד). הכותרת הקדמית `name` חייבת להיות זהה לשם המיומנות,
לכן השתמשו בעותק של התיקייה שה- `name` שלה תואם למיומנות שאתם יוצרים.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` אף פעם לא משנה גרסה קיימת; הוא יוצר את הגרסה הבאה. `--set-default-version` מעביר את
ברירת המחדל לצורך חזרה לגרסה קודמת.

### באמצעות ה-SDK

`manage_skill.py` משתמש ב- `project.beta.skills`. הוא דוחס את התיקייה (כאשר `SKILL.md` נמצא בשורש הארכיון
שלו), בודק את השם ומעלה אותה.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

העלאת גרסה גם קבעה אותה כברירת מחדל, לכן הפעילו את `default` כשרוצים לחזור לגרסה קודמת.

### צירוף לסוכן ושאילת שאלה

לצירוף נדרשים אזור ופרויקט שתומכים במסגרת העבודה של Microsoft Copilot (בתצוגה מקדימה). הצמידו גרסה
כדי שהסוכן לא ישתנה כשברירת המחדל משתנה:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

התשובה פעלה לפי רשימת הבדיקה של המיומנות, כולל שלב האבטחה של גרסה 2. לסוכני Harness
ניתן לגשת רק דרך נקודת הקצה של הסוכן עצמו, ונדרשת שיחה בכל קריאה; את זה
`ask` מטפל ב-

## 4. ניקוי

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

מחקו את סוכן המיומנות באמצעות API הסוכנים (`force`), ולאחר מכן מחקו את פריסת ההטמעות:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## פתרון בעיות

| תסמין | תיקון |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | השתמשו ב- `--sku-name GlobalStandard`. |
| המערכת אינה נזכרת במידע במפגש השני של אליס | החילוץ אסינכרוני. המתינו יותר מ- `MEMORY_UPDATE_DELAY`, או הגדילו את `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` הפעולה נכשלת עם שגיאת אימות | ל-azd יש מנגנון כניסה משלו: הפעילו `azd auth login`. סקריפט ה-SDK משתמש ב- `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | השתמשו ב- `get_openai_client(agent_name=...)` בתור `manage_skill.py ask` גם כן. |
| `conversation parameter is required` | צרו קודם שיחה והעבירו את המזהה שלה. |
| העלאת המיומנות נדחתה | ללא מרכאות `name` וגם `description`, השם זהה לשם המיומנות, עד 512 קבצים. |

## מה אומת

**נבדק בסביבת אמת (10 בדצמבר 2026, פרויקט זמני, צפון מרכז ארה״ב):** יצירת פריסת ההטמעות,
מאגר זיכרון וסוכן; היזכרות בין שיחות עבור משתמש אחד ובידוד עבור משתמש אחר;
`search_memories`, `delete_scope`, מחיקת מאגר וסוכן; יצירת מיומנות ב-SDK, גרסה שנייה, הצגת רשימה,
גרסאות, החלפת ברירת מחדל, צירוף לסוכן Harness של Copilot, אחת `ask`, ומחיקה; מחיקת פריסת
ההטמעות.

**לא אומת בסביבת אמת:** ה `azd ai skill` פקודות (אימות azd נכשל בסביבת הבדיקה
ולכן הן נבדקו לא מקוון מול העזרה של CLI בלבד), `azd ai skill download`, וכן
צירוף מיומנות לארגז כלים.

**בדיקות לא מקוונות:** `tests/test_memory_and_skills.py` בודקות את הכותרת הקדמית והגרסאות של המיומנות, את פקודות README
ואת פונקציות העזר לדוגמה, ללא רשת.

## מקורות

- [זיכרון ב-Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [יצירה ושימוש בזיכרון](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [מיומנויות](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [שימוש בכלים ובמיומנויות עם מסגרת העבודה של Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [לוח הזמנים להוצאה משימוש של מודלים](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [פורמט Agent Skills](https://agentskills.io)

## השלבים הבאים

חזרו אל [שיעור 5](../lesson-5-hosted-agents-production/README.md) לאחסון שיחות, או
אל [שיעור 6](../lesson-6-toolbox/README.md) כדי לנהל כלים ולצרף מיומנויות לארגז כלים.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->