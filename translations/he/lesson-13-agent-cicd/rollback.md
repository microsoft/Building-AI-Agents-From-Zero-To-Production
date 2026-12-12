# החזרת סוכן מתארח לגרסה קודמת

לכן החזרה לגרסה קודמת היא **שינוי ניתוב**: הפניית נקודת הקצה של הסוכן לגרסה התקינה האחרונה. לא בונים מחדש או פורסים מחדש דבר, והגרסה הבעייתית נשארת זמינה לאבחון.

> **סטטוס:** נבדק ב־10 בדצמבר 2026 עם azd 1.40.2 ועם `azure.ai.agents` הרחבה 1.3.1. חלקים מההנחיות של Learn בנושא CI של סוכנים מתארחים/CD מסומנים כ **(תצוגה מקדימה)**, ולכן פקודות ופלט עשויים להשתנות. מדריך ההפעלה הזה הוא חלק מ־ [שיעור 13](README.md).

## לפני שמתחילים

דרושים שלושה דברים:

- ה **שם הסוכן** (ה `name` של השירות ב־ `azure.yaml`) ו **שם השירות** (המפתח תחת `services:`). בשיעור הם `dev-onboarding` עבור שניהם. ה `azd ai agent` פקודות מקבלות את שם השירות. azd נעצר עם `no azure.ai.agent service named '<agent-name>' found in azure.yaml` כאשר נותנים לו שם סוכן ששונה משם השירות. כתובות הבקשה שלהלן משתמשות בשם הסוכן.
- ה **מספר הגרסה התקינה האחרונה**. סיכום המשימה של הריצה שנכשלה מציג אותו בתור `Previous version`. אפשר גם לקרוא אותו בפורטל Foundry.
- סביבת azd עבור השלב שמתקנים, שנוצרה באמצעות `azd env new` או נבחרה באמצעות `azd env select <environment>`, וכן פרטי כניסה מאומתים לפרויקט.

## 1. הצמדת נקודת הקצה לגרסה התקינה

נקודת הקצה מגישה את הגרסה החדשה ביותר, אלא אם בורר גרסה מורה אחרת. הוסיפו בורר לשירות ב־ `azure.yaml`. השתמשו במספר גרסה מפורש, בכלל יחיד וב־100 אחוז מהתעבורה. azd לא מרחיב הפניות `${VAR}` בתוך הבלוק הזה.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

החילו את השינוי. פעולה זו לא יוצרת גרסה חדשה:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

שלב ה־ **החזרת הגרסה הקודמת** בצינור העבודה עושה את אותו הדבר באופן אוטומטי כאשר שלב שאחרי הקידום נכשל, ומדווח על אזהרה. שלב זה משחזר רק את הגרסה הקודמת. הוא לעולם לא מוחק את המועמדת.

## 2. בדיקת הגרסה שנקודת הקצה מגישה

קראו בחזרה את הבורר. הפלט חייב להציג כלל אחד, עבור הגרסה התקינה, עם 100 אחוז מהתעבורה:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

לאחר מכן אשרו באמצעות בקשה אמיתית. שלחו בקשה אחת **ללא** הפעלה, מכיוון שהפעלה שמוצמדת לגרסה נשארת באותה גרסה כל עוד המחשוב שלה פועל. התשובה מציינת ב־ `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

לבסוף, הריצו שוב את מקרי בדיקת העשן באותו אופן שבו הצינור עושה זאת ([שלב 2 בשיעור](README.md#step-2-replay-the-smoke-cases)). הם לא שולחים גרסה, ולכן בודקים את הנתיב שבו משתמשים הלקוחות שלכם.

## 3. הבנת מי עדיין משתמש בגרסה הבעייתית

- **בקשות חדשות** עוקבות אחר נקודת הקצה, ולכן מגיעות לגרסה התקינה מיד לאחר שהעדכון מצליח.
- **הפעלות שמוצמדות לגרסה** ממשיכות לפעול בה. לאחר פסק הזמן לחוסר פעילות (15 דקות כברירת מחדל) הפעלה כזאת ממשיכה בגרסה של נקודת הקצה.

## 4. תיקון יסודי

הצמדה מחדש היא פתרון זמני. לאחר שמבינים את הסיבה, שולחים את התיקון דרך צינור העבודה:

1. בטלו או תקנו את השינוי ב־ `main`. לאחר מכן צינור העבודה פורס **חדשה** את הגרסה, מצמיד את הייצור לגרסה הפעילה באותו רגע, מריץ בדיקות עשן למועמדת ומקדם אותה לאחר אישור.
2. אל תריצו מחדש את ריצת תהליך העבודה של commit ישן. השלב הראשון שלה נעצר בכוונה כאשר ל־ `main` יש commit חדש יותר, ולכן ריצה מיושנת לעולם לא תוכל להחליף גרסה חדשה יותר.
3. תעדו את מספר הגרסה ואת הסיבה ברשומת ההפצה (בקשת המשיכה או issue). הצמדה ידנית מחדש לא נשמרת ב־git, מפני שצינור העבודה עורך את `azure.yaml` רק בעותק של ה־runner.

## מחיקת גרסה בעייתית לצורכי ניקוי בלבד

מחיקת גרסה אינה החזרה לגרסה קודמת, כי היא לא משנה את הגרסה שנקודת הקצה מגישה. לאחר שנקודת הקצה הוצמדה בבטחה לגרסה ואין עוד צורך בגרסה הבעייתית, מחקו רק אותה:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

ללא `--version`, הפקודה מוחקת את הסוכן כולו ואת כל הגרסאות שלו. `--force` מסיים הפעלות פעילות, והוא נדרש כהסכמה כאשר מריצים עם `--no-prompt`.

## כשהנתיב לא משתנה

| תסמין | סיבה אפשרית | מה לעשות |
| --- | --- | --- |
| `endpoint update` מבקש מכם לאשר שינוי | azd מבקש הסכמה לשינוי שעלול לגרום לשבירה. `--force` מדלג על האישור. | קראו את ההודעה, ואז העבירו את `--force` אם זהו השינוי שאליו התכוונתם. |
| `endpoint show` עדיין מציג את הגרסה הבעייתית | הכלל לא נשמר ב־ `azure.yaml` ש־azd קרא. | בדקו שאתם בתיקיית הסוכן וששם השירות תואם, ואז עדכנו שוב. |
| בקשות עדיין מגיעות מהגרסה הבעייתית | הלקוח משתמש בהפעלה שמוצמדת לגרסה הזאת. | התחילו הפעלה חדשה או המתינו עד שפסק הזמן לחוסר פעילות יסתיים. |
| `azd ai agent show` נכשל | הוא קורא ערכים ש־ `azd deploy` כותב לסביבת azd, ובסביבה הזאת עדיין אין ערכים. | השתמשו ב־ `azd ai agent endpoint show`. זה עובד בסביבה חדשה. |
| צינור העבודה לא שחזר את הגרסה | הכשל אירע לפני הקידום, ולכן הייצור לא הועבר לגרסה אחרת. | אין צורך לעשות דבר. בדקו את נקודת הקצה כדי לוודא. |

## ראו גם

- [שיעור 13: הפצת סוכנים באמצעות CI/CD](README.md)
- [ניהול סוכנים מתארחים](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [קידום סוכנים מתארחים לייצור באמצעות Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->