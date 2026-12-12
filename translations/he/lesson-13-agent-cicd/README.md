# שיעור 13: פריסת סוכנים באמצעות CI/CD

בשיעורים 4 ו-5 פרסתם את סוכן קליטת המפתחים באופן ידני באמצעות `azd deploy`. זה עובד עבור מהדורה ראשונה. זה לא עובד עבור העשירית: אף אחד לא זוכר איזו גרסה פעילה, אף אחד לא מריץ שוב את הבדיקות, ושינוי שגוי בהנחיה מגיע למשתמשים לפני שמישהו מספיק לקרוא אותו.

בשיעור הזה תוסיפו צינור עיבוד לאותו סוכן. כל בקשת משיכה נבדקת. כל מיזוג נבנה, נבדק, נפרס לסביבת Staging, נבדק בבדיקת עשן ומקודם לייצור רק לאחר אישור של אדם. תקבלו שתי תבניות GitHub Actions מוכנות להעתקה, קובץ בדיקות עשן שאפשר להריץ מחדש במחשב הנייד, הערכה קטנה ומדריך להפעלת שחזור לגרסה קודמת.

> **סטטוס:** נבדק ב-10 בדצמבר 2026. ה- `azd ai eval` פקודה (ההרחבה `azure.ai.evaluations` 1.0.0-beta.2) ו- `microsoft/ai-agent-evals` פעולת GitHub הם **בטא**, וחלקים מהנחיות Learn בנושא CI/CD לסוכנים מתארחים מסומנים כ- **(תצוגה מקדימה)**. פקודות ופלט עשויים להשתנות. דפי Learn מופיעים ב- [מקורות](#sources).

> **מה אומת:** הבדיקות הלא מקוונות ב- `tests/test_agent_cicd.py` ו- `actionlint` בודקות את שתי תבניות זרימת העבודה. הפקודות שזרימות העבודה מריצות הופעלו מחדש באופן ידני מול פרויקט Microsoft Foundry זמני באמצעות azd 1.40.2 ו- `azure.ai.agents` 1.3.1. **לא הורצה זרימת עבודה מתארחת ב-GitHub, וגם `azd pipeline config` לא הורץ.** הרשימה המלאה נמצאת ב- [מה אומת](#what-is-validated).

## יעדי הלמידה

בסיום השיעור תוכלו:

- להסביר במה אספקת סוכן שונה מאספקת אפליקציה רגילה.
- להגדיר כניסה ל-Azure ללא סיסמה מ-GitHub באמצעות (OIDC), ולדעת בדיוק מה `azd pipeline config` יוצר.
- להתנות אישור של בקשות משיכה בשיעור מעבר של הערכה באמצעות `azd ai eval`.
- לפרוס לסביבת Staging, להריץ בדיקת עשן ולקדם לייצור בכפוף לאישור, בלי לשלוח תעבורה לגרסה שלא נבדקה.
- לבצע שחזור לגרסה קודמת באמצעות הפניית נקודת הקצה לגרסה ידועה כתקינה.
- לשמור על צינור עיבוד חסכוני, בטוח עבור בקשות משיכה ממאגרים מסועפים ומוקשח מפני התקפות על שרשרת האספקה.

## דרישות קדם

| נדרשים לכם | למה |
| --- | --- |
| הסוכן המתארח משיעור 4, שנפרס לפחות פעם אחת | צינור העיבוד פורס את `lesson-4-agentdeployment/hosted-agent`. |
| [הערכות](../lesson-3-agent-evals/README.md) (משיעור 3) | השער משתמש מחדש ברעיון של מעריכים שהניקוד שלהם נקבע על ידי שופט. |
| מאגר GitHub שביכולתכם לנהל, עם סביבות | הסביבות מכילות את האישורים ואת המשתנים לכל שלב. בתוכנית GitHub Free, סביבות זמינות רק למאגרים ציבוריים. |
| Azure Developer CLI (`azd`) גרסה 1.40.2 ואילך | התבניות מקבעות את גרסה 1.40.2. |
| ה- `azure.ai.agents` ההרחבה (1.3.1) | התקינו אותה באמצעות `azd extension install azure.ai.agents --version 1.3.1`. |
| ה- `azure.ai.evaluations` ההרחבה (**בטא**, 1.0.0-beta.2) | התקינו אותה באמצעות `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. החבילה של ההרחבה אינה כוללת אותו, לכן התקינו אותו במפורש. `microsoft.foundry` חבילת ההרחבה אינה כוללת אותו, לכן התקינו אותו במפורש. |
| Python 3.13 | הבדיקות של הסוכן משיעור 4 רצות ב-CI באמצעות 3.13. |
| GitHub CLI (`gh`) | מגדיר משתנים ומאמת נעיצת גרסאות של פעולות. |
| `jq` ו- `yq` (אופציונלי) | להריץ מחדש את שלבי זרימת העבודה במחשב שלכם. התבניות משתמשות בעותקים שכבר מותקנים במריצים המתארחים ב-GitHub. |
| הרשאה ליצור רישום אפליקציה ב-Microsoft Entra ולהקצות תפקידים בפרויקט Foundry | OIDC זקוק לזהות עבור צינור העיבוד. בקשו ממנהל מערכת לעזור אם אינכם יכולים לעשות זאת. |

התבניות קוראות את שם פריסת המודל מתוך המשתנה `MODEL_DEPLOYMENT` , והקורס משתמש ב- `gpt-5.1` לצ'אט ולשופט ההערכה. מודלים יוצאים משימוש בהתאם ללוח זמנים שפורסם, לכן בדקו את [לוח הזמנים להוצאת מודלים משימוש](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) לפני שתבחרו פריסה לצינור עיבוד שירוץ במשך חודשים.

## במה אספקת סוכנים שונה מאספקת אפליקציות

לצינור עיבוד של סוכן יש אותם שלבים כמו לכל צינור אחר: בנייה, בדיקה, פריסה והשקה. ההבדל הוא במה שכל שלב יכול להבטיח.

| היבט | צינור עיבוד של אפליקציה רגילה | צינור עיבוד של סוכן |
| --- | --- | --- |
| המשמעות של בדיקה שעברה | אותו קלט, אותו פלט. מאמתים שוויון. | אותה הנחיה מניבה ניסוח שונה בכל פעם. **תרחישי בדיקת עשן** מאמתים התאמה חלקית וגמישה, ללא תלות ברישיות, כדי להוכיח שהסוכן פעיל ונשאר בתחום תפקידו. הערכה **מעריכה** איכות: מודל שופט מדרג תשובות במערך נתונים, והשער בודק שיעור מעבר ולא מצב של "הכול ירוק". |
| מה משתנה בלי ביצוע commit | כמעט כלום: התלויות נעולות. | פריסת המודל (גרסאות יוצאות משימוש, המכסה משתנה), נקודות הקצה של הכלים ותוכן מאגר הווקטורים. אותו commit עשוי להתנהג אחרת בשבוע הבא, לכן יש להריץ בדיקות גם לפי לוח זמנים ([משיעור 12](../lesson-12-production-monitoring/README.md)). |
| פריסה לעומת השקה | הפריסה היא ההשקה. | `azd deploy` יוצרת גרסה חדשה ובלתי ניתנת לשינוי של הסוכן **גרסה**. נקודת הקצה של הסוכן מגישה את הגרסה החדשה ביותר, אלא אם נועצים גרסה מסוימת. השקה היא שינוי ניתוב, לכן יש לנעוץ תחילה את גרסת הייצור. |
| שחזור לגרסה קודמת | פריסה מחדש של הבנייה הישנה. | הפניית נקודת הקצה לגרסה ישנה יותר. הגרסאות נשארות עד שמוחקים אותן, ומספרי גרסאות לעולם אינם בשימוש חוזר. |
| זהויות | זהות פריסה אחת. | זהות צינור העיבוד מבצעת את הפריסה. הזהות של כל סוכן עצמו קוראת למודלים ולכלים בזמן ריצה. העניקו לכל זהות רק את התפקידים הדרושים לה. |
| סביבות | לעיתים קרובות אפליקציה אחת עם כמה משבצות. | Learn ממליץ על פרויקט Foundry אחד לכל סביבה. |
| עלות של הרצת בדיקה | דקות מעבד. | גם אסימוני מודל. הערכה בת חמש שורות השתמשה בכ-10 עד 12 אלף אסימוני שופט ונמשכה בערך דקה בהרצה החוזרת של השיעור הזה. |

## מה יש בשיעור הזה

| מסלול | מה זה |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | דחיפה אל `main`: בנייה ובדיקה, פריסה לסביבת Staging, בדיקת עשן ולאחר מכן קידום לייצור לאחר אישור. |
| `workflows/evaluate-agent.yml` | שער לבקשות משיכה: בדיקות לא מקוונות לכולם, והערכה חיה לבקשות משיכה ממאגר זהה. |
| `smoke-cases.json` | חמישה תרחישי בדיקת עשן שאפשר להריץ מחדש, במבנה שבו משתמשת זרימת העבודה של בדיקות העשן בקורס. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | הגדרת ההערכה ומערך הנתונים שלה בן חמש השורות. |
| `evals/evidence.jq` | בונה פריט ראיות מממצאים ברשימת היתרים, כך שתשובות הסוכן לעולם לא יוצאות מהריצה. |
| `rollback.md` | מדריך השחזור לגרסה קודמת. |

זרימות העבודה נמצאות בתיקייה הזאת ולא ב- `.github/workflows/`, ולכן הן לעולם אינן רצות במאגר הקורס. העתיקו אותן למאגר שלכם כדי להשתמש בהן ([שלב 5](#step-5-copy-and-adapt-the-templates)).

## צינור העיבוד במבט חטוף

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| שער | היכן | צינור העיבוד נעצר כאשר |
| --- | --- | --- |
| בדיקות יחידה | `build-test`, `offline-checks` | בדיקת סוכן כלשהי נכשלת, או שלסוכן אין בדיקות. |
| `azd ai agent doctor --local-only` | `build-test` | הגדרת הפרויקט או קובצי האריזה פגומים. אין כניסה ל-Azure. |
| תרחישי בדיקת עשן | `deploy-staging`, `promote-production` | גרסה שנפרסה אינה משיבה, או חורגת מתחום תפקידה. |
| שיעור המעבר בהערכה | `live-eval` | פחות מ-80 אחוז מהשורות עוברות. |
| אישור סביבה | `evaluation`, `production` | סוקר נדרש לא אישר. |
| בדיקת הגרסה המוגשת | `promote-production` | נקודת הקצה אינה מגישה את הגרסה שקידמתם זה עתה. |

## שלב 1: הריצו את הבדיקות במחשב שלכם

הריצו את מה ש- `build-test` המשימה מריצה, כדי שצינור עיבוד אדום לא יפתיע אתכם.

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

לאחר מכן הריצו את בדיקת הפרויקט הלא מקוונת. אין צורך בכניסה: ערכי מציין מקום משמשים במקום פרויקט Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

הפקודה מסתיימת בקוד 0 כשעברה לפחות בדיקה אחת ואף אחת לא נכשלה, בקוד 1 כשבדיקה כלשהי נכשלה, ובקוד 2 כשכל הבדיקות דולגו. `azd env new` הופכת את הסביבה החדשה לברירת המחדל, לכן בסיום מחקו את תיקיית `.azure/offline` והריצו `azd env select <your-environment>` כדי לחזור לסביבה שלכם.

## שלב 2: הריצו מחדש את תרחישי בדיקת העשן

`smoke-cases.json` בעל אותו מבנה כמו הקובץ שבו משתמשת זרימת העבודה של בדיקות העשן בקורס. כל תרחיש שולח הנחיה לנקודת הקצה Responses של הסוכן ובודק את התשובה:

| בדיקה | משמעות |
| --- | --- |
| `status` | סטטוס HTTP חייב להתאים. |
| `contains_any` | לפחות אחת מהמילים חייבת להופיע. |
| `contains_all` | כל המילים חייבות להופיע. |
| `contains_none` | אף אחת מהמילים אינה רשאית להופיע. |

ההתאמה אינה תלויה ברישיות, ולכן שינוי ניסוח התשובה של הסוכן אינו מפריע. `save_response_id_as` ו- `use_previous_response_id` משרשרים שני תורות, וכך `threading-turn-2` בודק שהסוכן זוכר מה אמרתם.

שמרו על מספר קטן של תרחישי בדיקת עשן ועל עלות נמוכה. הם מוכיחים שהסוכן פעיל ונשאר בתחום תפקידו. ההערכה בוחנת איכות.

צינור העיבוד מריץ את התרחישים האלה באמצעות פעולת `JFolberth/ai-smoketest` . תוכלו להריץ את אותו סקריפט מריץ, כשהוא מקובע לאותו commit, מהמחשב הנייד שלכם. תחילה פרסו את הסוכן וקראו את הגרסה שיצר:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

ה- `show` הפלט כולל מזהים, לכן קראו רק את השדות הדרושים לכם: `name`, `version` ו- `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

החליפו את `--agent-version 1` בגרסה שעליה דווח `show` . השאירו את הדגל בחוץ כדי לבדוק את הגרסה שנקודת הקצה מגישה. הגדירו את `FOUNDRY_PROJECT_ENDPOINT` ל- `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. מחקו את `smoke-tests.py` כשתסיימו. זהו עותק שהורד, ולא חלק מהשיעור.

## שלב 3: אפשרו ל-GitHub להיכנס ל-Azure בלי סוד

OpenID Connect (OIDC) מאפשר לזרימת עבודה להחליף אסימון GitHub קצר-חיים באסימון Azure. אין צורך לשמור סיסמה. Azure נותן אמון ב- **אישור מאוחד** שקובע: אסימונים ממאגר זה, עם הנושא הזה, רשאים לפעול כאפליקציה הזאת. פעולת `azure/login` מבצעת את ההחלפה. `azd config set auth.useAzCliAuth true` לאחר מכן גורם ל-azd לעשות שימוש חוזר בהפעלה של Azure CLI.

יש שתי דרכים ליצור את הזהות:

| | `azd pipeline config` | ידני (פורטל או `az`) |
| --- | --- | --- |
| מאמץ | פקודה אינטראקטיבית אחת. | שלבים נוספים. |
| תפקידים | מקצה כברירת מחדל את התפקידים Contributor ו-User Access Administrator. `--principal-role` משנה את התפקידים. | מקצים את מה ש-Learn מונה: **Foundry User** ו- **Contributor** בפרויקט Foundry. |
| אישורים מאוחדים | נושאי ענף ובקשת משיכה בלבד. | אחד לכל נושא שבו משתמשים, כולל סביבות. |
| משתנים | כותב משתני מאגר. | אתם כותבים אותם. |
| מתאים ל- | למידה במינוי Sandbox. | מינויים משותפים ומינויי ייצור. |

### מה `azd pipeline config` עושה

`azd pipeline config` הוא אינטראקטיבי. הוא לא יכול לפעול עם `--no-prompt`, גם כש-azd מפעיל בעצמו מצב ללא הנחיות ב-CI. מאחר שהוא משנה את הדייר שלכם, השיעור הזה **לא** הריץ אותו. התיאור שלהלן מבוסס על עזרת הפקודה ועל קוד המקור של azd 1.40.2.

```bash
azd pipeline config
```

הפקודה:

1. יוצרת או עושה שימוש חוזר ברישום אפליקציה של Microsoft Entra ובישות שירות בשם (`--principal-id`, `--principal-name`).
2. מקצה לה תפקידים. ברירת המחדל היא Contributor ו-User Access Administrator במינוי שלכם, הרבה מעבר לנדרש לצינור עיבוד פריסה.
3. מוסיפה אישורים מאוחדים עם המנפיק `https://token.actions.githubusercontent.com` ועם הקהל `api://AzureADTokenExchange`. הנושאים הם `repo:<owner>/<repo>:pull_request`, הענף הנוכחי שלכם ו- `main`.
4. מגדירה משתני **מאגר**, ולא סודות: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` ו- `AZURE_CLIENT_ID`. המזהים האלה אינם פרטי כניסה. סודות מגיעים רק מ- `pipeline.secrets` ב- `azure.yaml`.
5. מוסיפה קובץ התחלה של `.github/workflows/azure-dev.yml` כאשר אין כזה במאגר. הוא אינו מקובע לגרסה ובו מאפיין ברמה העליונה בשם `id-token: write`, לכן השתמשו במקום זאת בתבניות של השיעור הזה.

הוא **אינו** יוצר אישורים מאוחדים עבור סביבות GitHub. אם השתמשתם ב־azd ישן יותר, והפרמטרים של Bicep או Terraform מכילים מרכאות, לוכסנים הפוכים או ירידות שורה, הריצו אותו שוב לאחר השדרוג ל־azd 1.40.2, כי במהדורה זו השתנתה הדרך שבה הערכים האלה נשמרים (עיינו בהערות המהדורה ב־ [מקורות](#sources)).

אל תשתמשו ב־ `--auth-type client-credentials` עבור צינור זה. הוא יוצר סוד ארוך־חיים, בדיוק הדבר ש־OIDC נועד למנוע.

### הוסיפו את אישורי הסביבה

משימה שמצהירה על `environment:` מקבלת את נושא ה־OIDC `repo:<owner>/<repo>:environment:<name>`. כל אחת משלוש הסביבות בתבניות זקוקה לאישור מאוחד משלה:

| משימה | סביבה | נושא |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

שמרו זאת בשם `credential-production.json`, ואז חזרו על כך עבור שתי הסביבות האחרות עם השם והנושא שלהן. שלב זה לא בוצע עבור השיעור:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

לאחר מכן הקצו לזהות את התפקידים ש־Learn מציין לפריסת קוד, **Foundry User** ו־ **Contributor**, בפרויקט Foundry היעד. הגדירו את היקף ההקצאה לפרויקט, ולא למינוי. פריסות של מכולות זקוקות לתפקידי Azure Container Registry נוספים. השתמשו בפרויקט Foundry נפרד, ועדיף גם בזהות נפרדת, עבור סביבת הייצור.

## שלב 4: יצירת הסביבות והמשתנים

צרו את הסביבות ב־ **הגדרות** > **סביבות**:

| סביבה | בשימוש על ידי | הגנה |
| --- | --- | --- |
| `evaluation` | ההערכה הפעילה של בקשת המשיכה | נדרשים מאשרים. בקשת משיכה מאותו מאגר יכולה לערוך את קובץ זרימת העבודה, ולכן אישור זה הוא הבקרה שמונעת מקוד שלא נבדק להגיע ל־Azure. |
| `staging` | פריסה לסביבת staging | ענפי פריסה: `main` בלבד. |
| `production` | קידום לסביבת production | נדרשים מאשרים (עד שישה), **מניעת אישור עצמי**, ענפי פריסה: `main` בלבד. |

ההגדרה של משימה `environment:` קובעת את המשתנים והסודות של איזו סביבה היא קוראת, וסודות הסביבה מגיעים למשימה רק לאחר שהאישורים שלה עברו. לכן התבניות קוראות את ערכי Foundry מכל סביבה. החריג היחיד הוא `AGENT_EVAL_ENABLED`: ה־ `live-eval` של המשימה `if:` נבדק לפני שהסביבה ידועה, ולכן המתג הזה חייב להיות **משתנה של המאגר** .

הוסיפו את המשתנים האלה ל־ **כל** סביבה, עם הערכים שלה. השתמשו ב־ `gh variable set` או בדף ההגדרות:

| שם | ערך |
| --- | --- |
| `AZURE_CLIENT_ID` | מזהה היישום של רישום היישום (לקוח) . |
| `AZURE_TENANT_ID` | מזהה דייר Entra שלכם. |
| `AZURE_SUBSCRIPTION_ID` | המינוי שמכיל את פרויקט Foundry. |
| `AZURE_LOCATION` | אזור הפרויקט, לדוגמה `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | מזהה משאב Azure של הפרויקט, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | שם פריסת המודל בפרויקט הזה, לדוגמה `gpt-5.1`. |
| `VECTOR_STORE_ID` | מאגר הווקטורים שבו סוכן שיעור 4 משתמש בחיפוש. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

לאחר מכן הפעילו את ההערכה הפעילה. היא כבויה עד שתגדירו את משתנה המאגר הזה:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### סודות או משתנים?

| ערך | לשמור בתור | סיבה |
| --- | --- | --- |
| מזהי לקוח, דייר ומינוי | משתנה (או סוד סביבה אם הארגון שלכם מעדיף זאת) | הם מזהים את הזהות. הם אינם פרטי אימות: הנושא של האישור המאוחד קובע מי יכול להיכנס. התבניות קוראות את `secrets.X || vars.X`, ולכן שתי האפשרויות מתאימות. |
| נקודת קצה של Foundry, מזהה פרויקט, שם מודל | משתנה | תצורה. |
| סיסמאות, מפתחות, סודות לקוח | בשום מקום. | OIDC מסיר אותם. אם מוסיפים אחד, שמרו אותו כסוד סביבה ולעולם אל תדפיסו אותו. |

## שלב 5: העתקה והתאמה של התבניות

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

שנו את הדברים הבאים לפני שתדחפו את השינויים:

| מיקום | מה |
| --- | --- |
| `env:` בראש כל קובץ | `AGENT_DIR`, `SERVICE` (שם השירות ב־ `azure.yaml`), `SMOKE_CASES`, והגרסאות המקובעות. |
| `paths:` מסננים | מסננים לא יכולים לקרוא את `env`, לכן שנו גם את הנתיבים המפורשים. |
| `PASS_RATE`, `MAX_ROWS` | סף השער ומגבלת גודל מערך הנתונים ב־ `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` ומערך הנתונים שלכם. |

כל פעולה בתבניות מקובעת ל־SHA מלא של commit, עם הגרסה בהערה בסוף. בדקו בעצמכם כל קיבוע. הפקודה מדפיסה את ה־commit שאליו התג מצביע:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

עבור `actions/checkout` ב־ `v7.0.1` היא מדפיסה `3d3c42e5aac5ba805825da76410c181273ba90b1`, הערך שבתבניות.

## כך פועלת זרימת העבודה לפריסה

`deploy-hosted-agent.yml` מופעלת בעקבות דחיפה אל `main` שמשנה את הסוכן, מקרי בדיקת העשן או את זרימת העבודה, וגם לפי דרישה. ההרשאות ברמה העליונה שלה `permissions` ריקות. כל משימה מבקשת רק את ההרשאות הדרושות לה, ורק שתי משימות הפריסה מקבלות `id-token: write`.

### בנייה ובדיקות

`build-test` אין גישה ל־Azure. היא מתקינה את התלויות של הסוכן, מריצה את בדיקות היחידה שלו (ונכשלת אם אין כאלה, כי צינור ללא בדיקות לא חוסם דבר), מאמתת את `smoke-cases.json` באמצעות `jq`, ואז מריצה `azd ai agent doctor --local-only` עם ערכי מציין מקום.

### פריסה לסביבת staging

`deploy-staging` מופעלת בסביבת `staging` , אחת בכל פעם (`cancel-in-progress: false`, כך שריצה חדשה ממתינה במקום להפסיק פריסה באמצע). היא נכנסת באמצעות OIDC, ואז:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` פועלת במפעיל חדש, ולכן זרימת העבודה מגדירה כל ערך שה־ `azure.yaml` של הסוכן זקוק להם: הדייר, נקודת הקצה ומזהה הפרויקט, פריסת המודל ומאגר הווקטורים. זרימת העבודה כותבת את הפלט של `show` לקובץ תחת `$RUNNER_TEMP` ומדפיסה רק את הגרסה והמצב. המצב חייב להיות `active`. לאחר מכן מקרי בדיקת העשן מופעלים מול אותה גרסה בדיוק.

לפני הפריסה, זרימת העבודה מוודאת ש־ `azure.yaml` מופיע ב־ `.agentignore`של הסוכן. azd אורז `azure.yaml` יחד עם הקוד, אלא אם מחריגים אותו, ומשימת סביבת הייצור עורכת את `azure.yaml` בסביבת העבודה של המפעיל. ללא החרגה, שינוי ניתוב ישנה את החבילה וייצור גרסה חדשה.

### קידום לסביבת production

`promote-production` ממתין למאשר. מאשר יכול לאשר שעות לאחר הדחיפה, ולכן המשימה מתחילה בבדיקה: אם ל־ `main` יש commit חדש יותר מזה שנבנה בריצה זו, היא נעצרת. אשרו במקום זאת את הריצה החדשה יותר. לאחר מכן:

1. **איתור הגרסה שמשרתת כרגע את סביבת הייצור.** למפעיל חדש אין מצב azd עבור הסוכן, ולכן המשימה שואלת את REST API של Foundry איזו גרסה נקודת הקצה משרתת. תשובת 404 פירושה שזו המהדורה הראשונה.
2. **קיבוע סביבת הייצור לגרסה הזאת.** נקודת הקצה משתמשת בגרסה החדשה ביותר, אלא אם בורר גרסאות מציין אחרת, ו־ `azd deploy` מחיל את הבורר ב־ `azure.yaml`. לכן המשימה כותבת כלל של 100 אחוזים עבור הגרסה הנוכחית לתוך `azure.yaml`, ואז מריצה את `azd ai agent endpoint update "$SERVICE" --force --no-prompt` ובודקת את התוצאה באמצעות `azd ai agent endpoint show "$SERVICE" -o json`. לא נוצרת גרסה חדשה.
3. **פריסת המועמדת.** `azd deploy --no-prompt` יוצר את הגרסה החדשה. סביבת הייצור עדיין משרתת את הגרסה המקובעת.
4. **בדיקת העשן של המועמדת** באמצעות הפעלה שהגרסה שלה מקובעת. הפעלה מקובעת נשארת על המועמדת בזמן שהמחשוב שלה פועל. לאחר זמן ההמתנה (15 דקות כברירת מחדל) היא חוזרת לגרסת נקודת הקצה.
5. **קידום.** כתבו כלל של 100 אחוזים עבור המועמדת והריצו את `endpoint update` שוב.
6. **אימות.** בקשה חדשה ללא הפעלה חייבת להגיע מהגרסה שקודמה. התשובה מדווחת עליה ב־ `agent_reference.version`.
7. **בדיקת עשן נוספת כפי שהלקוחות רואים אותה**, ללא גרסה.
8. **ביטול במקרה של כשל.** אם שלב כלשהו לאחר הקידום נכשל, המשימה מקבעת שוב את הגרסה הקודמת. היא לעולם אינה מוחקת את המועמדת. ראו [rollback.md](rollback.md).

שלושה פרטים חשובים, וההרצה החוזרת של השיעור אימתה כל אחד מהם:

- הבורר הוא ערך מפורש. azd לא מרחיב את `${VAR}` בתוך `agentEndpoint`, ולכן המשימה עורכת את הקובץ בסביבת העבודה של המפעיל. העריכה לעולם אינה נשמרת ב־commit.
- הבורר מקבל כלל אחד ב־100 אחוזים. פיצול לשני כללים נדחה בתשובת HTTP 400, ולכן התבניות מנתבות את כל התעבורה לגרסה אחת.
- אי אפשר להציב שער בפני המהדורה הראשונה. אין גרסה שאפשר לקבע, ובורר ברירת המחדל משרת את הגרסה החדשה ביותר. האישור ובדיקת העשן בסביבת staging עדיין מגינים עליה.

## שלב 6: הצבת שער לבקשות משיכה באמצעות הערכה

`evaluate-agent.yml` כוללת שתי משימות.

**`offline-checks`** פועלת עבור כל בקשת משיכה, כולל ממאגרים מפוצלים. היא מריצה את הבדיקות של הסוכן, מאמתת את מקרי בדיקת העשן, בודקת שלהגדרת ההערכה יש יעד סוכן אחד ומעריך אחד לפחות, ונכשלת אם מערך הנתונים ריק, אם יש בו שורה ללא `query`, או אם יש בו יותר מ־ `MAX_ROWS` שורות. היא אינה צורכת אסימונים.

**`live-eval`** פועלת רק כאשר כל התנאים הבאים מתקיימים: משתנה המאגר `AGENT_EVAL_ENABLED` הוא `true`, בקשת המשיכה מגיעה מאותו מאגר, היא אינה טיוטה, והמחבר אינו Dependabot. בקשות משיכה ממאגרים מפוצלים ומ־Dependabot אינן מקבלות סודות או אסימון OIDC, ולכן הן לעולם אינן מגיעות למשימה הזאת. המשימה:

1. פורסת את הקוד של בקשת המשיכה בתור **סוכן זמני** בשם `<agent>-pr<number>-<run id>`, באמצעות מתן שם חדש לשירות בעותק של `azure.yaml`שנמצא אצל המפעיל. כל בקשת משיכה בודקת את הקוד שלה ואינה נוגעת בסוכן האמיתי.
2. מריצה בדיקות עשן על הסוכן הזמני. חמש בקשות זולות מוודאות שהפריסה פועלת לפני שההערכה צורכת אסימוני שיפוט.
3. רושמת את ההערכה בשם ייחודי לריצה, מפעילה אותה וממתינה:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. יוצרת חפץ **ראיות** באמצעות `evals/evidence.jq`, כותבת טבלת סיכום למשימה, ומכשילה את הבדיקה אם השער נכשל.
5. תמיד, גם במקרה של כשל או ביטול, מוחקת את ההערכה ואת הסוכן הזמני:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### כיצד פועל שיעור המעבר

`--fail-on "pass-rate=0.8"` מחלק את מספר השורות שעברו במספר השורות הכולל. שורות שנכשלו, שגיאה בהן או שדולגו, כולן נזקפות לחובת הריצה, ולכן שורה שבורה אחת פוגעת בשיעור המעבר באותה מידה כמו תשובה שגויה אחת.

ההגדרה שב־ `evals/azure.eval.yaml` משתמשת במעריך המובנה `builtin.relevance` , שמעניק לכל תשובה ציון מ־1 עד 5. שורה עוברת כאשר הציון שלה עומד בסף של המעריך, שהוא 3 אלא אם מגדירים את `initializationParameters.threshold`. ההרצה החוזרת אישרה שמכובד סף לכל מעריך. מודל השיפוט מגיע מ־ `MODEL_DEPLOYMENT`, ולכן הריצה אינה זקוקה לפריסה אחרת.

שני פרטים גזלו זמן בהרצה החוזרת:

- **מיפוי התשובה אל `{{sample.output_text}}`.** מיפוי ברירת המחדל שולח את `sample.output_items`, דבר שגורם לשגיאה בשורות שבהן הסוכן קרא לכלי MCP המתארח. שורות שבהן אירעה שגיאה פוגעות בשיעור המעבר.
- **שימוש בשם ההערכה, ולא במזהה שלה, עבור ההרצה הראשונה.** `azd ai eval run start` זקוק ל־ `--eval <name>` ו־ `--path`. הפקודה `create` של מפעיל חדש תמיד יוצרת קבוצת הערכה חדשה, ולכן כל ריצה מקבלת שם משלה ומוחקת אותה.

### קודי יציאה

Learn מציין שהפקודה יוצאת עם 1 במקרה של חריגה באיכות ובמקרה של כשל תפעולי. בהרצה החוזרת, azd 1.40.2 עם `azure.ai.evaluations` 1.0.0-beta.2 יצאו עם **2** במקרה של חריגה באיכות ועם **1** במקרה של שגיאה תפעולית. זרימת העבודה מתייחסת לכל קוד יציאה שאינו אפס כאל כשל, ולכן היא אינה תלויה בהבדל. גם הסקריפטים שלכם צריכים לפעול כך.

### מה מכילות הראיות

הייצוא הגולמי מכיל את מלוא התשובות של הסוכן, קישור לדוח ושם משתמש, ולכן תהליך העבודה לעולם לא מעלה אותו. `evals/evidence.jq` מעתיק רק רשימת ערכים מותרים: את הגדרות השער, מצב ההרצה והספירות, השימוש באסימונים, ולכל שורה את השאילתה, גרסת הסוכן, המעריך, הציון, הסף, התווית וסיבת שיפוט שנחתכת ל-300 תווים. הסיבה עשויה לצטט כמה מילים מהתשובה, לכן יש להתייחס לארטיפקט כאל מידע רגיש. הוא נשמר למשך 14 ימים. הקבצים הגולמיים נמחקים בשלב הניקוי.

### הריצו את השער בעצמכם

לפני שמסתמכים על CI, הריצו את השער מול הסוכן שפרסתם. `evals/azure.eval.yaml` יעדים `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

קחו את `<run-id>` מהפלט. העבירו את קוד היציאה של השער אל `run start` מכיל את מלוא התשובות וקישור לדוח, ולכן הוא מוחרג מ-Git. מחקו אותו כשתסיימו. ב-PowerShell, החליפו את `--arg gate_exit`. `export.json` ב- `"$FOUNDRY_PROJECT_ENDPOINT"` והשתמשו ב- `$env:FOUNDRY_PROJECT_ENDPOINT` חלופות `cd lesson-13-agent-cicd\evals`.

### בטא (גם Learn מתעד את)

GitHub Action `microsoft/ai-agent-evals` , שמקבל מזהי סוכנים כ- (`v3-beta`). הוא `name:version`בטא **התג עשוי להשתנות, והמדריך הזה לא הריץ אותו. אם תבחרו להשתמש בו, הצמידו אותו ל-commit שנבדק, כמו כל פעולה אחרת כאן.**, הערה על Evals API

### ערכת ה-SDK של OpenAI ל-Python מציגה הודעה שלפיה Evals API של פלטפורמת OpenAI הוצא משימוש, ותאריך הסגירה הוא 30 בנובמבר 2026. הרצות ההערכה של המדריך הזה עדיין הצליחו ב-10 בדצמבר 2026, ודפי Learn עבור

ו-GitHub Action, שנבדקו באותו יום, אינם מזכירים את הוצאתו משימוש. במדריך הזה משתמשים ב- `azd ai eval` , הנתיב ש-Learn מתעד עבור צינורות עיבוד. קראו שוב את דפי Learn שב- `azd ai eval`מקורות [לפני שתסתמכו עליו, ועקבו אחר שינויים.](#sources) הגנה על ענפים

## הגנו על

ב- `main` הגדרות **ענפים** > **או באמצעות ערכת כללים** (:):

- דרשו בקשת משיכה לפני מיזוג, ודרשו אישור של בעלי הקוד. הוסיפו רשומה של `CODEOWNERS` עבור `.github/workflows/` כדי ששינויים בתהליכי העבודה יידרשו לבדיקה של האנשים שאחראים על צינור העיבוד.
- דרשו בדיקות מצב **בדיקות לא מקוונות** ו- **הערכת הסוכן של בקשת המשיכה**.
- דרשו שהענפים יהיו מעודכנים לפני המיזוג.
- חסמו דחיפות בכוח ומחיקות.

משימה נדרשת שמסומנת כ- **דילוג** מדווחת על `Success` ואינה חוסמת את המיזוג. כך בקשות משיכה ממזלג, בקשות משיכה שהן טיוטה ו- `AGENT_EVAL_ENABLED` שלא הוגדר עוברים את השער החי. עבור תרומות ממזלג, בדקו את השינוי ואז דחפו את הענף למאגר שלכם, כך שבקשת המשיכה תגיע מאותו מאגר ותריץ את השער. התייחסו לערך חסר של `AGENT_EVAL_ENABLED` כאל שער כבוי, ולא כאל שער שעבר.

## בקרת עלויות

| אמצעי | אופן השימוש בו בתבניות |
| --- | --- |
| מסנני נתיבים | שני תהליכי העבודה רצים רק כשחל שינוי בסוכן, בהערכה, במקרי בדיקת העשן או בקובץ תהליך העבודה. |
| מקביליות | ההערכה מבטלת הרצה ישנה יותר של אותה בקשת משיכה. משימות הפריסה ממתינות בתור, כדי שפריסה לעולם לא תיעצר באמצע. |
| כללי דילוג | בקשות משיכה שהן טיוטה, בקשות משיכה ממזלג ובקשות משיכה של Dependabot לעולם אינן מפעילות את המשימה החיה. |
| מתג | המשימה החיה נשארת כבויה עד ש- `AGENT_EVAL_ENABLED` הוא `true`. |
| מגבלת שורות | `MAX_ROWS` (25) נכשל במשימה הלא מקוונת לפני שנצרכים אסימונים כלשהם. |
| מערכי נתונים קטנים | הערכה של חמש שורות השתמשה בכ-10 עד 12 אלף אסימוני שופט ונמשכה 50 עד 75 שניות. |

קריאות לשופט נספרות במכסת האסימונים לדקה של הפריסה, ולכן שתי בקשות משיכה שמבצעות הערכה במקביל עלולות לקבל HTTP 429 בפריסה קטנה. אם זה קורה, השתמשו בפריסה נפרדת עבור CI. אם רץ נעצר לפני שלב הניקוי, הסוכן וההערכה הזמניים נשארים מאחור. בדקו מדי פעם אם נותרו פריטים: שמות הסוכנים הם `<agent>-pr<number>-<run id>`, שמות ההערכות הם `pr<number>-<run id>-<attempt>`. מחיקת הערכה אינה מוחקת את מערך הנתונים שהיא קראה: לאחר הרצת הפקודות של המדריך הזה שוב, מערכי נתונים בשם `eval-data-<timestamp>` שהשורות שלהם תואמות ל- `evals/dataset.jsonl` עדיין היו בפרויקט, לכן בדקו ומחקו גם אותם (עיינו ב- [ניקוי](#clean-up)). אל תריצו מחדש שערי בקשות משיכה לפי לוח זמנים. הערכה רציפה של סביבת הייצור היא [מדריך 12](../lesson-12-production-monitoring/README.md).

## חזרה לגרסה קודמת

`rollback.md` הוא נוהל ההפעלה. בקיצור: חזרה לגרסה קודמת היא שינוי ניתוב, לא פריסה מחדש. הצמידו את נקודת הקצה לגרסה התקינה האחרונה באמצעות `azd ai agent endpoint update`, ואז ודאו איזו גרסה משיבה. אל תמחקו את הגרסה הבעייתית בחיפזון. Learn מבהיר שמחיקה אינה חזרה לגרסה קודמת.

## חיזוק צינור העיבוד

| נוהל מומלץ | למה |
| --- | --- |
| הצמידו כל פעולה ל-SHA מלא של commit, וציינו את הגרסה בהערה שבסוף | תגים משתנים. תג שנפרץ רץ בצינור העיבוד שלכם עם ההרשאות שלכם. |
| אפשרו ל-Dependabot לעדכן את ההצמדות | ראו את קטע הקוד שלהלן. הוא מעדכן יחד את ה-SHA ואת ההערה. |
| הפעילו את מדיניות המאגר שדורשת SHA מלא של commit עבור פעולות | הפלטפורמה תדחה פעולה שאינה מוצמדת, במקום להסתמך על בדיקה. |
| `permissions: {}` ברמה העליונה, ואז לכל משימה | משימה אינה מקבלת דבר שלא ביקשה. `id-token: write` מופיע רק במשימות שמתחברות ל-Azure. |
| `persist-credentials: false` בשלב checkout | האסימון של המשימה אינו נשאר במאגר שבוצע לו checkout. |
| לעולם אל תשתמשו ב- `pull_request_target` עם קוד מבקשת המשיכה | הוא רץ עם סודות. התבניות האלה משתמשות ב- `pull_request`. |
| לעולם אל תכניסו `${{ github.event.* }}` טקסט בתוך `run:` | כותרות ושמות ענפים לא מהימנים הופכים לקוד shell. העבירו אותם דרך `env:`. |
| אל תדפיסו `azd env get-values` או פלט גולמי של `azd ai agent show` הם כוללים מזהים ונקודות קצה. הדפיסו רק את שני השדות שאתם צריכים. | השאירו מזהים מחוץ לבלוקי |
| של שלב שאינכם יכולים להסתיר `env:` GitHub מדפיס את הערכים של | של שלב בראש יומן הריצה שלו, לכן התבניות מעבירות מזהי הרצה דרך קבצים ב- `env:` בדקו שינויים ב- `$RUNNER_TEMP`. |
| באמצעות בעלי הקוד `.github/workflows/` בקשת משיכה מאותו מאגר יכולה לערוך את תהליך העבודה שמקבל גישה ל-Azure. סביבת | היא אמצעי הבקרה השני. `evaluation` Dependabot קורא רק תהליכי עבודה שנמצאים תחת |

, לכן העתיקו תחילה את התבניות. שמרו זאת בשם `.github/workflows/`פתרון בעיות `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## תסמין

| סיבה | תיקון | נכשל עם |
| --- | --- | --- |
| `azure/login` , אין רשומת זהות מאוחדת תואמת `AADSTS70021`לנושא OIDC של המשימה אין אישור מאוחד. משימות עם | משתמשות בנושא של סביבה, ו- `environment:` אינו יוצר אישורים כאלה. `azd pipeline config` הוסיפו אישור עבור | שלב 3 `repo:<owner>/<repo>:environment:<name>` ([אינו יכול לקבל אסימון מזהה](#add-the-environment-credentials)). |
| `azure/login` למשימה חסרה הרשאת | הוסיפו את ההרשאה למשימה הזו בלבד. `id-token: write`. | או |
| `azd deploy` נכשל עם שגיאת הרשאה `azd ai agent delete` בדרך כלל HTTP 403 (לזהות חסר תפקיד Foundry User או Contributor בפרויקט.) | הקצו את שני התפקידים בהיקף הפרויקט. | נכשל בסביבת azd חדשה |
| `azd ai agent show` קורא ערכים ש- | `show` כותב לסביבת azd, ולרץ חדש עדיין אין ערכים כאלה. `azd deploy` הריצו את | אחרי `show` באותה משימה. `azd deploy` פועל בסביבה חדשה. `azd ai agent endpoint show` ללא |
| `azd ai agent doctor` (נכשל ב- `--local-only`) סוכנים מתארחים פעילים **הסוכן עדיין לא נפרס בפרויקט הזה.** | הריצו את | . צינור העיבוד משתמש רק ב- `azd deploy`לפני הפריסה. `--local-only` "עצירה אם commit חדש יותר נכנס" |
| אישרתם הרצה ישנה יותר או הפעלתם אותה מחדש. | אשרו את ההרצה העדכנית ביותר. חזרה לגרסה קודמת פירושה להצמיד מחדש, לא להריץ מחדש | rollback.md ([מקרה בדיקת עשן נכשל ב-](rollback.md)). |
| ייתכן שיש נסיגה אמיתית או שהניסוח השתנה. `contains_any` | קראו את התשובה ביומן המשימה, הריצו את אותו מקרה מהמחשב שלכם | שלב 2 ([, ואז תקנו את ההוראות או הרחיבו את המילים.](#step-2-replay-the-smoke-cases))בהערכה יש |
| שורות `errored` מיפוי התשובות שמוגדר כברירת מחדל מטפל באופן שגוי בשורות של קריאות לכלים. | מפו את | ל- `response` נכשל `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` בהרצה הראשונה נדרשים שם ההערכה ו- | העבירו את השם, כפי שעושה תהליך העבודה. `--path`. | שלב השער מסתיים בקוד 2 |
| הפרת איכות | עיינו ב- (קודי יציאה [קראו את טבלת סיכום המשימה, ואז תקנו את הסוכן או את הסף.](#exit-codes)). | מציג אזהרה שלא ניתן לקרוא את מצב ההרחבה |
| `azd ai eval` רץ מחוץ לפרויקט azd. האזהרה אינה מזיקה. | `delete` התעלמו ממנה. ודאו שההערכה נמחקה. | ההערכה נתקלת ב-HTTP 429 |
| מכסת הפריסה של השופט אזלה. | המתינו והריצו שוב, הגדילו את המכסה או השתמשו בפריסה נפרדת עבור CI. | שגיאת "אין בדיקות |
| בדיקה/py"_*.לסוכן אין בדיקות יחידה. | הוסיפו בדיקות. צינור עיבוד ללא בדיקות אינו בודק דבר. | נותרו סוכנים בשם |
| שלב הניקוי לא רץ. `<agent>-pr<number>-<run id>` | מחקו אותם בפורטל Foundry. | ניקוי |

## אם בניתם צינור עיבוד אמיתי לתרגול, הסירו את מה שיצרתם:

הפקודה הראשונה מוחקת את הסוכן ששירות

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

ב- `dev-onboarding` מתאר, על כל גרסאותיו. הריצו אותה בתיקיית הסוכן: azd מאתר את שם השירות בתוך `azure.yaml` , ולכן שם סוכן ששונה משם השירות יידחה. הוסיפו את `azure.yaml`כדי למחוק גרסה אחת. `--version <number>` מסיר את ההערכה ואת ההרצות שלה, ולא את מערך הנתונים שהיא קראה. מערכי נתונים בשם `azd ai eval delete` שהשורות שלהם תואמות ל- `eval-data-<timestamp>` נשארים בפרויקט, לכן הציגו אותם ומחקו גם אותם. פקודות מערך הנתונים מגיעות מהרחבת Beta נפרדת, ו- `evals/dataset.jsonl` מדריך 9 `azure.ai.dataset` מסביר כיצד להתקין אותה, מהן הפקודות, ומדוע יש לבדוק את שורות מערך הנתונים לפני מחיקה לפי התחילית שלו. לאחר מכן מחקו את הסביבות תחת [הגדרות](../lesson-9-agent-optimizer/README.md#clean-up) סביבות **ואת המשתנה** > **, והסירו את תהליכי העבודה שהעתקתם. מחיקת רישום היישום מסירה את האישורים המאוחדים שלו.** מה אומת `AGENT_EVAL_ENABLED` נבדק ב-10 בדצמבר 2026 עם azd 1.40.2,

## 1.3.1 ו-

1.0.0-beta.2 `azure.ai.agents` בטא `azure.ai.evaluations` הרצה חיה (**מול פרויקט Microsoft Foundry זמני, באמצעות הרצת הפקודות שתהליכי העבודה מריצים, ידנית, עם זהות מפתחים:**).

**אימוץ של** מדריך 4

- בתיקיית scratch באמצעות `azure.yaml` , ואז `azd ai agent init --template`חמשת מקרי בדיקת העשן `azd deploy --no-prompt`.
- 5 מתוך 5 עברו (, הן באמצעות סקריפט ההרצה שב-)שלב 2 [והן כבקשה רגילה ב-](#step-2-replay-the-smoke-cases) , ב-bash וב-PowerShell. [`rollback.md`](rollback.md)הצמדת נקודת הקצה לגרסה, פריסת גרסה חדשה, קידומה, בדיקת הגרסה שמוגשת באמצעות
- , חזרה לגרסה קודמת, ו- `agent_reference.version`ה `azd ai agent delete --version`.
- שינוי: עם ה- `.agentignore` של מדריך 4 `.agentignore`, `azd package` שלו, ה- `azure.yaml` נכלל בחבילת הקוד. כש- `azure.yaml` הוחרג, שינוי בורר הגרסה והרצה של `azd deploy --no-prompt` שוב לא יצרו גרסה חדשה.
- שער ההערכה: `create`, `run start`, `run show --wait --fail-on`, `run output export`, ו- `delete`, כולל מסנן הראיות, סף לכל מעריך וקודי היציאה.
- תהליך העבודה של סוכן זמני לכל בקשת משיכה, כולל ניקוי.
- `azd ai agent doctor --local-only` (7 עברו, 0 נכשלו, 8 דולגו).

**נבדק במצב לא מקוון:** `tests/test_agent_cicd.py` מנתח את שני תהליכי העבודה ובודק את הנעיצות, ההרשאות, הטריגרים, בדיקות העשן, קובצי ההערכה, מסנן הראיות ואת הפקודות והדגלים בקובץ README זה. `actionlint` גרסה 1.7.12 עם ShellCheck לא דיווחה על בעיות באף אחת משתי התבניות.

**לא הורץ:**

- הרצת תהליך עבודה שמתארחת ב-GitHub, ולכן אישורי סביבה, כניסה באמצעות OIDC מתוך ראנר, התנהגות במקביליות בזמן שמשימה ממתינה לאישור והעלאת ארטיפקטים לא נבדקו.
- `azd pipeline config` ו־ `az ad app federated-credential create`. התיאורים שלהם מבוססים על טקסט העזרה ועל קוד המקור של azd.
- ה־ `microsoft/ai-agent-evals` פעולה.
- הקבוצה המינימלית של תפקידי Azure. ההרצה החוזרת השתמשה בזהות של מפתח.
- האם מחיקת סוכן מסירה גם את זהות הסוכן שלו ב-Entra.
- פרויקטים נפרדים לסביבת Staging ולסביבת Production. ההרצה החוזרת השתמשה בפרויקט אחד לשני השלבים.

## מקורות

- [הגדרת CI/CD לסוכנים מתארחים באמצעות Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (תצוגה מקדימה)
- [הגדרת CI/CD לסוכן מתארח](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [כיצד להריץ הערכה ב-GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (תצוגה מקדימה)
- [הרצת הערכות סוכנים באמצעות azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (תצוגה מקדימה)
- [סקירה כללית של הרחבת ההערכות של Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [קידום סוכנים מתארחים לייצור באמצעות Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [ניהול סוכנים מתארחים](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [מחזור החיים של פיתוח סוכנים ב-Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [סוכנים מתארחים ב-Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [לוח הזמנים להוצאה משימוש של מודלים](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [אימות מול Azure מתוך GitHub Actions באמצעות OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [בחינת התמיכה של Azure Developer CLI ב-CI/‎/CD בצינורות](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [הערות למהדורה azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [מידע על הקשחת האבטחה באמצעות OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [ניהול סביבות לפריסה](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [מדריך לעבודה מאובטחת](https://docs.github.com/en/actions/reference/security/secure-use)
- [שמירה על עדכניות הפעולות שלך באמצעות Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [שימוש בתנאים לשליטה בהרצת משימות](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) ו־ [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## השלבים הבאים

- מעקב אחר הסוכן לאחר ההפצה: [שיעור 12: ניטור בסביבת ייצור](../lesson-12-production-monitoring/README.md).
- שיפור הסוכן על סמך העקבות שלו לפני ההפצה הבאה: [שיעור 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- הרצת עבודה מתוזמנת מול הסוכן שלך: [שיעור 10: שגרות](../lesson-10-routines/README.md).
- הוספת זיכרון ומיומנויות לסוכן: [שיעור 14: זיכרון ומיומנויות](../lesson-14-memory-and-skills/README.md).
- בחינה מחדש של הפריסה עצמה: [שיעור 4](../lesson-4-agentdeployment/README.md) ו־ [שיעור 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->