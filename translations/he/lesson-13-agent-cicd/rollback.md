# החזרת סוכן מתארח לגרסה קודמת

גרסת סוכן מתארח היא בלתי משתנה, ומספרי גרסאות לעולם אינם בשימוש חוזר. לכן, החזרה לגרסה קודמת היא **שינוי ניתוב**: הפניית נקודת הקצה של הסוכן לגרסה התקינה האחרונה. שום דבר לא נבנה או נפרס מחדש, והגרסה הפגומה נשארת זמינה לאבחון.

> **מצב:** נבדק ב-10 בדצמבר 2026 עם azd 1.40.2 ועם `azure.ai.agents` ההרחבה 1.3.1. חלקים מההנחיות של Learn עבור סוכנים מתארחים ב-CI//CD מסומנים כ **(תצוגה מקדימה)**, לכן פקודות ופלט עשויים להשתנות. מדריך הפעולה הזה הוא חלק מ- [שיעור 13](README.md).

## לפני שמתחילים

דרושים לכם שלושה דברים:

- ה **שם הסוכן** (השדה `name` של השירות ב `azure.yaml`) וגם ה **שם השירות** (המפתח תחת `services:`). בשיעור, הערכים שלהם הם `dev-onboarding` עבור שניהם. הפקודות `azd ai agent` מקבלות את שם השירות. azd נעצר עם `no azure.ai.agent service named '<agent-name>' found in azure.yaml` כאשר נותנים לו שם סוכן ששונה משם השירות. כתובות הבקשות שלהלן משתמשות בשם הסוכן.
- ה **מספר הגרסה התקינה האחרונה**. מופיע בסיכום המשימה של הריצה שנכשלה בתור `Previous version`. אפשר לקרוא אותו גם בפורטל Foundry.
- סביבת azd עבור השלב שאתם מתקנים, שנוצרה באמצעות `azd env new` או שנבחרה באמצעות `azd env select <environment>`, ואישורי כניסה לפרויקט.

## 1. הצמדת נקודת הקצה לגרסה התקינה

נקודת הקצה מגישה את הגרסה החדשה ביותר, אלא אם בורר גרסה מציין אחרת. הוסיפו בורר לשירות בתוך `azure.yaml`. השתמשו במספר גרסה מפורש, בכלל יחיד וב-100 אחוז מהתעבורה. azd אינו מרחיב הפניות `${VAR}` בתוך הבלוק הזה.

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

החילו את השינוי. פעולה זו אינה יוצרת גרסה חדשה:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

הצעד בצינור ההפצה שנקרא **החזרת הגרסה הקודמת** מבצע את אותו הדבר באופן אוטומטי כאשר צעד שמתרחש אחרי הקידום נכשל, ומפיק אזהרה. הצעד הזה משחזר רק את הגרסה הקודמת. הוא לעולם אינו מוחק את המועמדת.

## 2. בדיקת הגרסה שנקודת הקצה מגישה

קראו בחזרה את הבורר. בפלט צריכים להופיע כלל אחד, עבור הגרסה התקינה, עם 100 אחוז מהתעבורה:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

לאחר מכן אמתו זאת באמצעות בקשה אמיתית. שלחו בקשה אחת **ללא** הפעלה, כי הפעלה שהוצמדה לגרסה נשארת באותה גרסה כל עוד המחשוב שלה פועל. בתשובה מופיעה הגרסה שענתה, בתוך `agent_reference.version`:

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

לבסוף, הריצו שוב את מקרי הבדיקה המהירים באותו אופן שבו הצינור עושה זאת ([בשלב 2 של השיעור](README.md#step-2-replay-the-smoke-cases)). הם אינם מציינים גרסה, ולכן בודקים את הניתוב שבו הלקוחות שלכם משתמשים.

## 3. הבנת מי עדיין משתמש בגרסה הפגומה

- **בקשות חדשות** מופנות לפי נקודת הקצה, ולכן מגיעות לגרסה התקינה ברגע שהעדכון מצליח.
- **הפעלות שהוצמדו לגרסה** ממשיכות לפעול בה. לאחר זמן קצוב של חוסר פעילות (15 דקות כברירת מחדל) הפעלה כזאת ממשיכה בנקודת הקצה לגרסה שלה.

## 4. תיקון קבוע

הצמדה מחדש היא פתרון זמני. לאחר שתגלו את הסיבה, שלחו את התיקון דרך צינור ההפצה:

1. בטלו את השינוי או תקנו אותו ב- `main`. לאחר מכן הצינור פורס **חדשה** ומצמיד את הייצור לגרסה הפעילה כרגע, מריץ בדיקות מהירות על המועמדת ומקדם אותה לאחר אישור.
2. אל תריצו מחדש את הריצה של תהליך העבודה עבור commit ישן יותר. הצעד הראשון שלה נעצר בכוונה כאשר `main` יש commit חדש יותר, כך שריצה מיושנת לעולם לא תוכל לדרוס הפצה חדשה יותר.
3. תעדו את מספר הגרסה ואת הסיבה ברשומת ההפצה (בקשת המשיכה או issue). הצמדה ידנית מחדש אינה נשמרת ב-git, מפני שהצינור עורך את `azure.yaml` רק בעותק של runner.

## מחיקת גרסה פגומה היא פעולת ניקוי בלבד

מחיקת גרסה אינה החזרה לגרסה קודמת, כי היא אינה משנה את הגרסה שנקודת הקצה מגישה. לאחר שנקודת הקצה הוצמדה בבטחה לגרסה וכבר אין צורך בגרסה הישנה, מחקו רק את אותה גרסה:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

בלי `--version`, הפקודה מוחקת את כל הסוכן ואת כל הגרסאות שלו. `--force` מסיימת הפעלות פעילות ונדרשת כהסכמה בעת הרצה עם `--no-prompt`.

## כשהניתוב אינו משתנה

| תסמין | סיבה אפשרית | מה לעשות |
| --- | --- | --- |
| `endpoint update` מבקש מכם לאשר שינוי | azd מבקש הסכמה לשינוי שעלול לשבור תאימות. `--force` מדלג על האישור. | קראו את ההודעה, ואז העבירו את `--force` אם זהו השינוי שאליו התכוונתם. |
| `endpoint show` עדיין מציג את הגרסה הפגומה | הכלל לא נשמר בקובץ `azure.yaml` ש-azd קרא. | בדקו שאתם נמצאים בתיקיית הסוכן וששם השירות תואם, ואז עדכנו שוב. |
| בקשות עדיין מגיעות מהגרסה הפגומה | המשתמש שולח בקשה בהפעלה שהוצמדה לגרסה הזאת. | התחילו הפעלה חדשה או המתינו עד שתסתיים תקופת חוסר הפעילות. |
| `azd ai agent show` נכשל | הוא קורא ערכים ש- `azd deploy` כותבת לסביבת azd, ובסביבה הזאת עדיין אין ערכים. | השתמשו ב- `azd ai agent endpoint show`. הפקודה פועלת בסביבה חדשה. |
| צינור ההפצה לא שחזר את הגרסה | הכשל התרחש לפני הקידום, ולכן הייצור כלל לא הועבר. | אין צורך לעשות דבר. בדקו את נקודת הקצה ליתר ביטחון. |

## ראו גם

- [שיעור 13: פריסת סוכנים באמצעות CI/CD](README.md)
- [ניהול סוכנים מתארחים](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [קידום סוכנים מתארחים לייצור באמצעות Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->