# שיעור 14: זיכרון לטווח ארוך ומיומנויות לשימוש חוזר עבור סוכני Foundry (תצוגה מקדימה)

> **מצב: תצוגה מקדימה. נבדק ב-Learn ב-10 בדצמבר 2026.** מאגרי זיכרון, כלי חיפוש הזיכרון, מיומנויות Foundry
> ורכיב Microsoft Copilot harness הם כולם תכונות בתצוגה מקדימה. שמות, מגבלות ואזורים עשויים
> להשתנות. ראו את [תנאי השימוש המשלימים עבור תצוגות מקדימות של Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## מה תלמדו

- איך **מאגר זיכרון** שומר עובדות על משתמש בין שיחות, ובמה הוא שונה מאחסון
  השיחות ב [שיעור 5](../lesson-5-hosted-agents-production/README.md).
- איך להגדיר היקף זיכרון לכל משתמש, לצרף אותו לסוכן באמצעות כלי חיפוש הזיכרון ולמחוק את
  הזיכרונות של המשתמש.
- איך ליצור **מיומנות** (חבילה עם גרסאות `SKILL.md` חבילה), לפרסם גרסה 2 ולצרף גרסה
  מסוימת לסוכן.
- במה מיומנויות שונות מהכלים ומשרתי MCP שניהלתם ב [שיעור 6](../lesson-6-toolbox/README.md).

## דרישות מוקדמות

| נדרש | פרטים |
|------|--------|
| פרויקט Foundry | פרויקט Microsoft Foundry באזור שתומך בזיכרון (וב-Copilot harness לצורך שלב צירוף המיומנות). בדקו את דפי Learn שב [מקורות](#sources). |
| תפקיד | Foundry User בפרויקט |
| מודל צ'אט | פריסת `gpt-5.1` מודל (`FOUNDRY_MODEL`) |
| מודל הטמעות | פריסת הטמעות באותו פרויקט (`MEMORY_EMBEDDING_MODEL`). הדוגמה של Learn משתמשת ב `text-embedding-3-small`. בדקו את לוח הזמנים לפרישת מודלים לפני הבחירה. |
| כלים | Python 3.12 ומעלה, Azure CLI עם התחברות פעילה (`az login`), `azd` 1.40.2 ואילך עם ההרחבה `azure.ai.skills` 1.0.1 |
| חבילות | `pip install -r requirements.txt` (משתמש ב `azure-ai-projects` 2.11.0) |
| עלות | החיוב הוא עבור פריסת ההטמעות, קריאות המודל והפקת הזיכרונות. שמרו על קיבולת נמוכה ונקו בסיום. |

## 1. מושגים

### זיכרון לעומת היסטוריית שיחות

| | אחסון שיחות (שיעור 5) | מאגר זיכרון (השיעור הזה, תצוגה מקדימה) | היסטוריה שאתם מאחסנים בעצמכם |
|---|---|---|---|
| מכיל | כל תור בשיחה אחת | עובדות מזוקקות על המשתמש, סיכומים והוראות שנלמדו | כל מה שתתכננו |
| משך חיים | שיחה אחת | בין שיחות, לפי מפתח `scope` | עד שתמחקו אותו |
| הפקה | אין (הפעלה חוזרת) | מתבצעת אוטומטית באמצעות מודל צ'אט, ולאחר מכן מוטמעת לצורך חיפוש | אתם כותבים אותה |
| דרישות | מזהה שיחה | מודל צ'אט, מודל הטמעות והיקף לכל משתמש | מסד נתונים וקוד אחזור |
| מחיקה | מחקו את השיחה | `delete_scope` עבור משתמש אחד, או מחקו את המאגר | הקוד שלכם |

השתמשו בזיכרון לעובדות שהסוכן *למד* על אדם. השתמשו ב-Foundry IQ או ב-AI Search עבור ידע ארגוני שנאסף באופן מבוקר
ובחיפוש קבצים עבור המסמכים של המשתמש עצמו.

### מיומנויות לעומת כלים לעומת MCP

| | כלי או שרת MCP ([שיעור 6](../lesson-6-toolbox/README.md)) | מיומנות (השיעור הזה, תצוגה מקדימה) |
|---|---|---|
| מה זה | נקודת קצה שאפשר לקרוא לה, והיא *מבצעת* משהו | תיקייה עם קובץ `SKILL.md` שמנחה את המודל *איך* לבצע משהו |
| ניהול גרסאות | גרסאות בארגז הכלים | גרסאות מיומנות בלתי משתנות, לצד ברירת מחדל שניתנת לשינוי |
| מריצה קוד | כן, בשרת | לא, אלה הוראות (בתוספת קובצי עזר אופציונליים) |

אפשר להצמיד מיומנות לסוכן prompt שמשתמש ב-Microsoft Copilot harness (תצוגה מקדימה), לצרף אותה אל
ארגז כלים או להוריד אותה לפרויקט סוכן.

## 2. זיכרון

### יצירת פריסת ההטמעות

מאגר זיכרון זקוק לפריסת הטמעות. צרו פריסה בחשבון Foundry שלכם (פריסות קיימות ב
חשבון, ולא במינוי). קיבולת 1 מספיקה לשיעור הזה. אם `Standard` אינה זמינה
באזור שלכם, השתמשו ב `GlobalStandard`.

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

העתיקו `.env.example`, מלאו את הפרטים וייצאו את המשתנים. דוגמה להפעלה אחת:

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

### יצירת המאגר והסוכן, ואז הרצת ההדגמה

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` יוצר את מאגר הזיכרון (`MemoryStoreDefaultDefinition` עם מודלי הצ'אט וההטמעות שלכם,
כאשר פרופיל המשתמש וסיכום השיחה מופעלים) וסוכן prompt עם `MemorySearchPreviewTool`. הכלי משתמש ב
ההיקף `{{$userId}}`, שאותו Foundry ממלא מתוך הכותרת `x-memory-user-id` שאתם שולחים בכל קריאה.

`demo` מריץ שלוש שיחות:

1. Alice אומרת שהיא צמחונית, אוהבת קפה בקלייה כהה ועובדת עם Python.
2. הסקריפט ממתין **פעם אחת** (70 שניות כברירת מחדל) מכיוון שהפקת הזיכרונות אסינכרונית ומושהית באמצעות
   `update_delay`.
3. שיחה חדשה לגמרי של Alice שואלת מה להזמין. הסוכן זוכר את העובדות עליה.
4. שיחה חדשה של Bob שואלת את אותה שאלה. הסוכן לא יודע עליו דבר.

פלט שנצפה (מקוצר):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### בדיקת הזיכרונות של משתמש ומחיקתם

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

חמשת הפריטים כללו עובדות פרופיל, סיכום שיחה ושני פריטים *פרוצדורליים* פריטים (שנלמדו
הוראות). זיכרון פרוצדורלי מופעל כברירת מחדל, לכן צפו לראות יותר מהעובדות שהקלדתם.

### פרטיות ובטיחות

- מאגרי זיכרון שומרים נתונים אישיים. יידעו את המשתמשים מה נשמר ותנו להם דרך למחוק אותו
  (`delete_scope` לכל משתמש; מחיקת המאגר היא בלתי הפיכה).
- השתמשו ב `user_profile_details` כדי למנוע הכללה של נתונים רגישים, וב `default_ttl_seconds` (שמוגדר בעת היצירה)
  כדי להגדיר תפוגה אוטומטית.
- אפשר להרעיל זיכרון באמצעות הזרקת הנחיות. השתמשו ב-Content Safety ובצעו בדיקות לעומתיות.
- מגבלות: 100 היקפים לכל מאגר ו-10,000 זיכרונות לכל היקף. אין תמיכה ב-VNet.

## 3. מיומנויות

שתי גרסאות המיומנות בתיקייה זו הן `skills/dev-onboarding/v1` ו `v2`. גרסה 2 מוסיפה שלב חובה של הדרכת אבטחה. בכל תיקייה יש קובץ
עם `SKILL.md` ו `name` מטא־נתונים `description` בראש
הקובץ (שניהם ללא מירכאות; השם מורכב מאותיות קטנות באנגלית, ספרות ומקפים, ואורכו עד 64 תווים).

### באמצעות azd

קבוצת הפקודות היא `azd ai skill` (ביחיד). שדה המטא־נתונים בראש הקובץ `name` חייב להיות זהה לשם המיומנות,
לכן השתמשו בעותק של התיקייה שבו `name` תואם למיומנות שאתם יוצרים.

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

`update` לעולם אינו משנה גרסה קיימת; הוא יוצר את הגרסה הבאה. `--set-default-version` מעביר את
ברירת המחדל לצורך שחזור.

### באמצעות ה-SDK

`manage_skill.py` משתמש ב `project.beta.skills`. הוא דוחס את התיקייה (עם `SKILL.md` בשורש הארכיון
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

העלאת גרסה גם הפכה אותה לברירת המחדל, לכן הריצו `default` כשרוצים לחזור לגרסה קודמת.

### צירוף לסוכן ושאלת שאלה

צירוף דורש אזור ופרויקט שתומכים ב-Microsoft Copilot harness (תצוגה מקדימה). הצמידו
גרסה כדי שהסוכן לא יעבור לגרסה אחרת כשברירת המחדל משתנה:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

התשובה פעלה לפי רשימת הבדיקה של המיומנות, כולל שלב האבטחה של גרסה 2. סוכני harness
נגישים רק דרך נקודת הקצה של הסוכן עצמו ודורשים שיחה בכל קריאה, דבר ש
`ask` מטפל בו.

## 4. ניקוי

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

מחקו את סוכן המיומנות באמצעות API הסוכנים (`force`), ואז מחקו את פריסת ההטמעות:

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
| `SKU 'Standard' ... not supported in this region` | השתמשו ב `--sku-name GlobalStandard`. |
| ההפעלה השנייה של Alice לא נזכרת | הפקת הזיכרונות היא אסינכרונית. המתינו יותר מ- `MEMORY_UPDATE_DELAY`, או הגדילו את `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` נכשל עם שגיאת אימות | ל-azd יש תהליך התחברות משלו: הריצו `azd auth login`. סקריפט ה-SDK משתמש ב `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | השתמשו ב `get_openai_client(agent_name=...)` בתור `manage_skill.py ask` עושה זאת. |
| `conversation parameter is required` | צרו שיחה תחילה והעבירו את המזהה שלה. |
| העלאת המיומנות נדחתה | ללא מירכאות `name` ו `description`, השם זהה לשם המיומנות, עד 512 קבצים. |

## מה אומת

**באופן פעיל (10 בדצמבר 2026, פרויקט זמני, North Central US):** יצירת פריסת ההטמעות,
מאגר הזיכרון והסוכן; זכירה בין שיחות עבור משתמש אחד ובידוד עבור משתמש אחר;
`search_memories`, `delete_scope`, מחיקת המאגר והסוכן; יצירת מיומנות באמצעות ה-SDK, גרסה שנייה, הצגה ברשימה,
גרסאות, החלפת ברירת מחדל, צירוף לסוכן Copilot harness, `ask`אחד ומחיקה; מחיקת פריסת
ההטמעות.

**לא אומת באופן פעיל:** ה `azd ai skill` פקודות (האימות של azd נכשל בסביבת הבדיקה
ולכן הן נבדקו במצב לא מקוון בלבד מול העזרה של CLI), `azd ai skill download`, וכן
צירוף מיומנות לארגז כלים.

**לא מקוון:** `tests/test_memory_and_skills.py` בודק את המטא־נתונים שבראש קובץ המיומנות ואת הגרסאות, את פקודות README
ואת פונקציות העזר לדוגמה, ללא חיבור לרשת.

## מקורות

- [זיכרון ב-Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [יצירה ושימוש בזיכרון](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [מיומנויות](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [שימוש בכלים ובמיומנויות עם Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [לוח הזמנים לפרישת מודלים](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [פורמט Agent Skills](https://agentskills.io)

## השלבים הבאים

חזרו אל [שיעור 5](../lesson-5-hosted-agents-production/README.md) עבור אחסון שיחות, או
אל [שיעור 6](../lesson-6-toolbox/README.md) כדי לנהל כלים ולצרף מיומנויות לארגז כלים.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->