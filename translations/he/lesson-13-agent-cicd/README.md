# שיעור 13: פריסת סוכנים באמצעות CI/CD

בשיעורים 4 ו-5 פרסתם את סוכן Developer Onboarding באופן ידני באמצעות `azd deploy`. זה עובד עבור גרסה ראשונה. זה לא עובד עבור הגרסה העשירית: איש אינו זוכר איזו גרסה פעילה, איש אינו מריץ מחדש את הבדיקות, ושינוי prompt בעייתי מגיע למשתמשים לפני שמישהו מספיק לקרוא אותו.

בשיעור הזה תעטפו את אותו סוכן בצינור CI/CD. כל בקשת משיכה נבדקת. כל מיזוג נבנה, נבדק, נפרס לסביבת staging, עובר בדיקת עשן ומקודם לייצור רק לאחר אישור של אדם. תקבלו שני תהליכי עבודה של GitHub Actions שאפשר להעתיק ולהשתמש בהם, קובץ בדיקת עשן שאפשר להריץ מחדש במחשב הנייד, הערכה קטנה ומדריך להפעלת rollback.

> **סטטוס:** נבדק ב-10 בדצמבר 2026. ה- `azd ai eval` פקודה (התוסף `azure.ai.evaluations` 1.0.0-beta.2) וה- `microsoft/ai-agent-evals` GitHub Action הם **בבטא**, וחלקים מההנחיות של Learn בנושא CI/CD לסוכנים מתארחים מסומנים כ- **(תצוגה מקדימה)**. הפקודות והפלט עשויים להשתנות. דפי Learn מפורטים ב- [מקורות](#sources).

> **מה אומת:** הבדיקות הלא מקוונות שב- `tests/test_agent_cicd.py` ו- `actionlint` בודקות את שתי תבניות תהליכי העבודה. הפקודות שתהליכי העבודה מריצים הופעלו מחדש ידנית מול פרויקט Microsoft Foundry זמני, באמצעות azd 1.40.2 ו- `azure.ai.agents` 1.3.1. **לא הופעל תהליך עבודה מתארח ב-GitHub, ו- `azd pipeline config` לא הורץ.** הרשימה המלאה נמצאת ב- [מה אומת](#what-is-validated).

## יעדי הלמידה

בסיום השיעור תוכלו:

- להסביר במה שונה אספקת סוכן מאספקת אפליקציה רגילה.
- להגדיר כניסה ללא סיסמה מ-GitHub ל-Azure (OIDC), ולדעת בדיוק מה `azd pipeline config` יוצר.
- להתנות מיזוג של בקשות משיכה בשיעור מעבר של הערכה, באמצעות `azd ai eval`.
- לפרוס לסביבת staging, להריץ בדיקת עשן ולקדם לייצור לאחר אישור, בלי להפנות תעבורה לגרסה שלא נבדקה.
- לבצע rollback על ידי הפניית נקודת הקצה לגרסה ידועה כתקינה.
- לשמור על צינור זול, בטוח עבור בקשות משיכה ממאגרים מפוצלים ומאובטח מפני מתקפות על שרשרת האספקה.

## דרישות מקדימות

| תצטרכו | למה |
| --- | --- |
| את הסוכן המתארח משיעור 4, לאחר שנפרס לפחות פעם אחת | הצינור פורס את `lesson-4-agentdeployment/hosted-agent`. |
| [הערכות](../lesson-3-agent-evals/README.md) (משיעור 3) | השער עושה שימוש חוזר ברעיון של מעריכים שמקבלים ציון משופט. |
| מאגר GitHub שבאפשרותכם לנהל, עם סביבות | הסביבות מכילות את האישורים ואת המשתנים הייחודיים לכל שלב. בתוכנית GitHub Free, סביבות זמינות רק למאגרים ציבוריים. |
| Azure Developer CLI (`azd`) גרסה 1.40.2 ואילך | התבניות מקבעות את גרסה 1.40.2. |
| ה- `azure.ai.agents` תוסף (1.3.1) | התקינו אותו באמצעות `azd extension install azure.ai.agents --version 1.3.1`. |
| ה- `azure.ai.evaluations` תוסף (**גרסת בטא**, 1.0.0-beta.2) | התקינו אותו באמצעות `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. חבילת התוסף אינה כוללת אותו, לכן התקינו אותו במפורש. `microsoft.foundry` החבילה של התוסף אינה כוללת אותו, לכן התקינו אותו במפורש. |
| Python 3.13 | בדיקות הסוכן משיעור 4 פועלות ב-CI עם גרסה 3.13. |
| GitHub CLI (`gh`) | מגדיר משתנים ומוודא את קיבוע גרסאות הפעולות. |
| `jq` ו- `yq` (אופציונלי) | להריץ מחדש את שלבי תהליך העבודה במחשב שלכם. התבניות משתמשות בעותקים שכבר זמינים ברצים המתארחים של GitHub. |
| הרשאה ליצור רישום אפליקציה ב-Microsoft Entra ולהקצות תפקידים בפרויקט Foundry | OIDC זקוק לזהות עבור הצינור. פנו למנהל מערכת אם אינכם יכולים ליצור אותה. |

התבניות קוראות את שם פריסת המודל מתוך המשתנה `MODEL_DEPLOYMENT` , והקורס משתמש ב- `gpt-5.1` לצ'אט ולשופט ההערכה. מודלים יוצאים משימוש לפי לוח זמנים שפורסם, לכן בדקו את [לוח הזמנים להוצאה משימוש של מודלים](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) לפני בחירת פריסה עבור צינור שיפעל במשך חודשים.

## במה שונה אספקת סוכן מאספקת אפליקציה

לצינור של סוכן יש אותם שלבים כמו לכל צינור אחר: בנייה, בדיקה, פריסה והשקה. ההבדל הוא במה שכל שלב יכול להבטיח.

| נושא | צינור של אפליקציה רגילה | צינור של סוכן |
| --- | --- | --- |
| המשמעות של בדיקה שעברה | אותו קלט, אותו פלט. בודקים שוויון. | אותו prompt מנוסח אחרת בכל פעם. **מקרי בדיקת העשן** בודקים התאמה לא מדויקת וללא תלות באותיות גדולות או קטנות של מחרוזות משנה, כדי לוודא שהסוכן פעיל ונשאר בתחום. ה- **הערכה** מודדת איכות: מודל שופט מדרג תשובות על סמך מערך נתונים, והשער בודק את שיעור המעבר ולא מצב שבו "הכול ירוק". |
| מה משתנה בלי commit | כמעט כלום: התלויות נעולות. | פריסת המודל (גרסאות יוצאות משימוש, מכסות משתנות), וכך גם נקודות קצה של כלים ותוכן של מאגרי וקטורים. אותו commit עשוי להתנהג אחרת בשבוע הבא, לכן יש להריץ בדיקות גם לפי לוח זמנים ([שיעור 12](../lesson-12-production-monitoring/README.md)). |
| פריסה לעומת השקה | הפריסה היא ההשקה. | `azd deploy` יוצרת גרסת סוכן חדשה ובלתי ניתנת לשינוי **גרסה**. נקודת הקצה של הסוכן משרתת את הגרסה החדשה ביותר, אלא אם מצמידים אותה לגרסה מסוימת. השקה היא שינוי ניתוב, לכן תחילה מצמידים את סביבת הייצור לגרסה מסוימת. |
| Rollback | פורסים מחדש את הבנייה הישנה. | מפנים את נקודת הקצה לגרסה קודמת. הגרסאות נשמרות עד למחיקתן, ומספרי גרסאות אינם בשימוש חוזר לעולם. |
| זהויות | זהות פריסה אחת. | זהות הצינור מבצעת פריסה. הזהות של כל סוכן עצמו קוראת למודלים ולכלים בזמן ריצה. הקצו לכל אחת רק את התפקידים הדרושים לה. |
| סביבות | לעיתים קרובות אפליקציה אחת עם כמה משבצות. | Learn ממליץ על פרויקט Foundry אחד לכל סביבה. |
| עלות הרצת בדיקה | דקות CPU. | גם אסימוני מודל. הערכה בת חמש שורות השתמשה בכ-10 עד 12 אלף אסימוני שופט, וההרצה מחדש בשיעור הזה ארכה כדקה. |

## מה כולל השיעור הזה

| נתיב | מהו |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | דחיפה אל `main`: בנייה ובדיקה, פריסה ל-staging, בדיקת עשן, ואז קידום לייצור לאחר אישור. |
| `workflows/evaluate-agent.yml` | שער לבקשות משיכה: בדיקות לא מקוונות לכולם, והערכה חיה לבקשות משיכה מאותו מאגר. |
| `smoke-cases.json` | חמישה מקרי בדיקת עשן שאפשר להריץ מחדש, במבנה שבו משתמש תהליך העבודה של בדיקות העשן בקורס. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | הגדרת ההערכה ומערך הנתונים בן חמש השורות שלה. |
| `evals/evidence.jq` | יוצר פריט ראיות מתוך רשימת היתרים, כך שתשובות הסוכן לעולם אינן יוצאות מהריצה. |
| `rollback.md` | מדריך ה-rollback. |

תהליכי העבודה נמצאים בתיקייה הזו, ולא ב- `.github/workflows/`, ולכן הם לעולם אינם פועלים במאגר הקורס. העתיקו אותם למאגר שלכם כדי להשתמש בהם ([שלב 5](#step-5-copy-and-adapt-the-templates)).

## הצצה מהירה לצינור

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| שער | היכן | עוצר את הצינור כאשר |
| --- | --- | --- |
| בדיקות יחידה | `build-test`, `offline-checks` | בדיקת סוכן כלשהי נכשלת, או שאין לסוכן בדיקות. |
| `azd ai agent doctor --local-only` | `build-test` | הגדרת הפרויקט או קובצי האריזה פגומים. אין כניסה ל-Azure. |
| מקרי בדיקת עשן | `deploy-staging`, `promote-production` | גרסה שנפרסה אינה משיבה, או חורגת מתחום התפקיד שלה. |
| שיעור מעבר ההערכה | `live-eval` | פחות מ-80 אחוז מהשורות עוברות. |
| אישור סביבה | `evaluation`, `production` | סוקר נדרש לא אישר. |
| בדיקת הגרסה המוגשת | `promote-production` | נקודת הקצה אינה מגישה את הגרסה שקודמה זה עתה. |

## שלב 1: הריצו את הבדיקות במחשב שלכם

הריצו את מה ש- `build-test` מריץ, כדי שצינור שנכשל לא יפתיע אתכם.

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

הפקודה מסתיימת בקוד 0 אם עברה לפחות בדיקה אחת ואף בדיקה לא נכשלה, בקוד 1 אם בדיקה כלשהי נכשלה, ובקוד 2 אם דולגו על כל הבדיקות. `azd env new` הופכת את הסביבה החדשה לברירת המחדל, לכן כשתסיימו, מחקו את תיקיית `.azure/offline` והריצו `azd env select <your-environment>` כדי לחזור לסביבה שלכם.

## שלב 2: הריצו מחדש את מקרי בדיקת העשן

`smoke-cases.json` בנוי באותו מבנה כמו הקובץ שבו משתמש תהליך העבודה של בדיקות העשן בקורס. כל מקרה שולח prompt לנקודת הקצה Responses של הסוכן ובודק את התשובה:

| טענה | משמעות |
| --- | --- |
| `status` | קוד מצב ה-HTTP חייב להתאים. |
| `contains_any` | לפחות אחת מהמילים חייבת להופיע. |
| `contains_all` | כל המילים חייבות להופיע. |
| `contains_none` | אף אחת מהמילים אינה רשאית להופיע. |

ההתאמה אינה תלויה באותיות גדולות או קטנות, ולכן היא מאפשרת לסוכן לנסח מחדש תשובה. `save_response_id_as` ו- `use_previous_response_id` משורשרים לשני תורים, וכך `threading-turn-2` בודק שהסוכן זוכר את מה שאמרתם.

הסתפקו במספר קטן של מקרי בדיקת עשן, כדי לשמור על עלות נמוכה. הם מוכיחים שהסוכן פעיל ונשאר בתחום. ההערכה בודקת איכות.

הצינור מריץ את המקרים האלה באמצעות פעולת `JFolberth/ai-smoketest` . תוכלו להריץ את אותו סקריפט, כשהוא מקובע לאותו commit, מהמחשב הנייד שלכם. תחילה פרסו את הסוכן וקראו את הגרסה שנוצרה:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

ה- `show` פלט כולל מזהים, לכן קראו רק את השדות הדרושים לכם: `name`, `version` ו- `status`.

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

החליפו את `--agent-version 1` בגרסה שעליה `show` דווח. השמיטו את הדגל כדי לבדוק את הגרסה שנקודת הקצה משרתת. הגדירו את `FOUNDRY_PROJECT_ENDPOINT` ל- `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. מחקו את `smoke-tests.py` כשתסיימו. זהו עותק שהורד, והוא אינו חלק מהשיעור.

## שלב 3: אפשרו ל-GitHub להיכנס ל-Azure ללא סוד

OpenID Connect (OIDC) מאפשר לתהליך עבודה להחליף אסימון GitHub קצר-מועד באסימון Azure. אינכם שומרים סיסמה. Azure נותן אמון ב- **אישור מאוחד** שקובע: אסימונים מהמאגרים האלה, עם הנושא הזה, רשאים לפעול בשם האפליקציה הזו. ה- `azure/login` פעולה מבצעת את ההחלפה. `azd config set auth.useAzCliAuth true` לאחר מכן גורם ל-azd לעשות שימוש חוזר בהפעלת Azure CLI הזו.

יש שתי דרכים ליצור את הזהות:

| | `azd pipeline config` | ידנית (בפורטל או `az`) |
| --- | --- | --- |
| מאמץ | פקודה אינטראקטיבית אחת. | שלבים נוספים. |
| תפקידים | מקצה כברירת מחדל את Contributor ואת User Access Administrator. `--principal-role` משנה את התפקידים. | מקצים את מה ש-Learn מפרט: **Foundry User** ו- **Contributor** בפרויקט Foundry. |
| אישורים מאוחדים | נושאי ענף ובקשת משיכה בלבד. | אחד לכל נושא שבו משתמשים, כולל סביבות. |
| משתנים | כותב משתני מאגר. | אתם כותבים אותם. |
| מתאים ל- | למידה במינוי ארגז חול. | מינויים משותפים ומינויי ייצור. |

### מה ש- `azd pipeline config` עושה

`azd pipeline config` הוא אינטראקטיבי. אי אפשר להריץ אותו עם `--no-prompt`, גם כש-azd מפעיל בעצמו מצב ללא בקשות אישור ב-CI. מכיוון שהוא משנה את הדייר שלכם, השיעור הזה **לא** הריץ אותו. התיאור שלהלן מבוסס על העזרה של הפקודה ועל קוד המקור של azd 1.40.2.

```bash
azd pipeline config
```

הפקודה:

1. יוצרת או משתמשת מחדש ב- (`--principal-id`, `--principal-name`)רישום אפליקציה של Microsoft Entra ו-Service Principal.
2. מקצה להם תפקידים. ברירת המחדל היא Contributor ו-User Access Administrator במינוי שלכם, הרבה יותר ממה שצינור פריסה זקוק לו.
3. מוסיפה אישורים מאוחדים עם המנפיק `https://token.actions.githubusercontent.com` ועם הקהל `api://AzureADTokenExchange`. הנושאים הם `repo:<owner>/<repo>:pull_request`, הענף הנוכחי שלכם ו- `main`.
4. מגדירה במאגר את **המשתנים**, ולא סודות: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` ו- `AZURE_CLIENT_ID`. המזהים האלה אינם פרטי אימות. סודות מגיעים רק מ- `pipeline.secrets` ב- `azure.yaml`.
5. מוסיפה קובץ התחלה של `.github/workflows/azure-dev.yml` אם עדיין אין כזה במאגר שלכם. הקובץ אינו מקובע לגרסה מסוימת וכולל `id-token: write`ברמה העליונה, לכן השתמשו בתבניות של השיעור הזה במקום בו.

הוא **אינו** יוצר אישורים מאוחדים עבור סביבות GitHub. אם השתמשתם בגרסה ישנה יותר של azd ופרמטרי Bicep או Terraform שלכם מכילים מרכאות, לוכסנים הפוכים או ירידות שורה, הריצו אותו שוב לאחר השדרוג ל־azd 1.40.2, משום שהמהדורה שינתה את אופן אחסון הערכים האלה (עיינו בהערות המהדורה תחת [מקורות](#sources)).

אל תשתמשו ב־ `--auth-type client-credentials` עבור הצינור הזה. הוא יוצר סוד בעל תוקף ארוך, וזה בדיוק מה ש־OIDC נועד למנוע.

### הוסיפו את פרטי הכניסה של הסביבות

עבודה שמצהירה על `environment:` מקבלת את נושא ה־OIDC `repo:<owner>/<repo>:environment:<name>`. כל אחת משלוש הסביבות שבתבניות זקוקה לאישור מאוחד משלה:

| עבודה | סביבה | נושא |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

שמרו זאת בשם `credential-production.json`, ואז חזרו על הפעולה עבור שתי הסביבות האחרות עם שם ונושא משלהן. שלב זה לא הורץ עבור השיעור:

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

לאחר מכן העניקו לזהות את התפקידים ש־Learn מונה עבור פריסת קוד, **משתמש Foundry** ו־ **תורם**, בפרויקט Foundry היעד. הגבילו את הקצאת התפקיד לפרויקט, ולא למינוי. פריסות של מכלים זקוקות לתפקידי Azure Container Registry נוספים. השתמשו בפרויקט Foundry נפרד, ורצוי גם בזהות נפרדת, עבור סביבת הייצור.

## שלב 4: יצירת הסביבות והמשתנים

צרו את הסביבות תחת **הגדרות** > **סביבות**:

| סביבה | בשימוש על ידי | הגנה |
| --- | --- | --- |
| `evaluation` | הערכה פעילה של בקשת המשיכה | נדרשים מאשרים. בקשת משיכה מאותו מאגר יכולה לערוך את קובץ זרימת העבודה, ולכן האישור הזה הוא האמצעי שמונע מקוד שלא נבדק להגיע ל־Azure. |
| `staging` | פריסה לסביבת הביניים | ענפי פריסה: `main` בלבד. |
| `production` | קידום לסביבת הייצור | נדרשים מאשרים (עד שישה), **מניעת אישור עצמי**, ענפי פריסה: `main` בלבד. |

המאפיין `environment:` של עבודה קובע את הסביבה שהמשתנים והסודות שלה נקראים, וסודות הסביבה מגיעים לעבודה רק לאחר שהאישורים שלה מתקבלים. לכן התבניות קוראות את ערכי Foundry מכל סביבה. החריג היחיד הוא `AGENT_EVAL_ENABLED`: ה־ `live-eval` של העבודה `if:` מוערך לפני שידועה הסביבה שלה, ולכן המתג הזה חייב להיות משתנה **של המאגר** .

הוסיפו את המשתנים האלה ל־ **כל** סביבה, עם הערכים הייחודיים לה. השתמשו ב־ `gh variable set` או בדף ההגדרות:

| שם | ערך |
| --- | --- |
| `AZURE_CLIENT_ID` | מזהה היישום של רישום היישום (לקוח) . |
| `AZURE_TENANT_ID` | מזהה דייר Entra שלכם. |
| `AZURE_SUBSCRIPTION_ID` | המינוי שמכיל את פרויקט Foundry. |
| `AZURE_LOCATION` | אזור הפרויקט, לדוגמה `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | מזהה משאב Azure של הפרויקט, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | שם פריסת המודל בפרויקט, לדוגמה `gpt-5.1`. |
| `VECTOR_STORE_ID` | מאגר הווקטורים שסוכן שיעור 4 מחפש בו. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

לאחר מכן הפעילו את ההערכה הפעילה. היא כבויה עד שתגדירו את משתנה המאגר הזה:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### סודות או משתנים?

| ערך | לאחסן בתור | למה |
| --- | --- | --- |
| מזהי לקוח, דייר ומינוי | משתנה (או סוד סביבה, אם הארגון שלכם מעדיף זאת) | הם מזהים את הזהות. הם אינם פרטי כניסה: נושא האישורים המאוחדים קובע מי יכול להיכנס. התבניות קוראות את `secrets.X || vars.X`, ולכן שתי האפשרויות מתאימות. |
| נקודת קצה של Foundry, מזהה פרויקט, שם מודל | משתנה | תצורה. |
| סיסמאות, מפתחות, סודות לקוח | בשום מקום. | OIDC מבטל את הצורך בהם. אם מוסיפים אחד, שמרו אותו כסוד סביבה ולעולם אל תדפיסו אותו. |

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

שנו את אלה לפני הדחיפה:

| מיקום | מה |
| --- | --- |
| `env:` בראש כל קובץ | `AGENT_DIR`, `SERVICE` (שם השירות ב־ `azure.yaml`), `SMOKE_CASES`, והגרסאות המקובעות. |
| `paths:` מסננים | מסננים אינם יכולים לקרוא את `env`, לכן שנו גם את נתיבי הטקסט המילוליים. |
| `PASS_RATE`, `MAX_ROWS` | סף השער ומגבלת גודל מערך הנתונים ב־ `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` ומערך הנתונים שלכם. |

כל פעולה בתבניות מקובעת ל־SHA מלא של commit, עם הגרסה בהערה בסוף. בדקו בעצמכם כל ערך מקובע. הפקודה מדפיסה את ה־commit שאליו התג מצביע:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

עבור `actions/checkout` ב־ `v7.0.1` היא מדפיסה `3d3c42e5aac5ba805825da76410c181273ba90b1`, הערך שבתבניות.

## איך פועלת זרימת הפריסה

`deploy-hosted-agent.yml` מופעל בעת דחיפה אל `main` שמשנה את הסוכן, את מקרי בדיקת התקינות או את זרימת העבודה, וכן לפי דרישה. ההרשאות ברמה העליונה של `permissions` ריקות. כל עבודה מבקשת רק את מה שהיא צריכה, ורק שתי עבודות הפריסה מקבלות `id-token: write`.

### בנייה ובדיקה

`build-test` אינה מקבלת גישה ל־Azure. היא מתקינה את התלויות של הסוכן, מריצה את בדיקות היחידה שלו (ונכשלת כשאין בדיקות, משום שצינור בלי בדיקות אינו משמש כשער), מאמתת את `smoke-cases.json` באמצעות `jq`, ואז מריצה את `azd ai agent doctor --local-only` עם ערכי מציין מקום.

### פריסה לסביבת הביניים

`deploy-staging` פועלת בסביבת `staging` אחת בכל פעם (`cancel-in-progress: false`, כך שהרצה חדשה ממתינה במקום לקטוע פריסה באמצע). היא נכנסת באמצעות OIDC, ואז:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` פועלת על מפעיל חדש, לכן זרימת העבודה מגדירה כל ערך שה־ `azure.yaml` של הסוכן זקוק לו: הדייר, נקודת הקצה ומזהה הפרויקט, פריסת המודל ומאגר הווקטורים. זרימת העבודה כותבת את פלט ה־ `show` לקובץ תחת `$RUNNER_TEMP` ומדפיסה רק את הגרסה ואת המצב. המצב חייב להיות `active`. לאחר מכן מקרי בדיקת התקינות רצים מול אותה גרסה בדיוק.

לפני הפריסה, זרימת העבודה מוודאת ש־ `azure.yaml` מופיע ב־ `.agentignore`של הסוכן. azd אורז `azure.yaml` את הקוד, אלא אם מחריגים אותו, ועבודת הייצור עורכת את `azure.yaml` בסביבת העבודה של המפעיל. ללא ההחרגה, שינוי בניתוב ישנה את החבילה וייצור גרסה חדשה.

### קידום לסביבת הייצור

`promote-production` ממתין לאישור של בודק. בודק יכול לאשר שעות אחרי הדחיפה, לכן העבודה מתחילה בבדיקת הגנה: אם `main` יש commit חדש יותר מזה שנבנה בהרצה הזו, היא נעצרת. אשרו במקום זאת את ההרצה החדשה יותר. לאחר מכן:

1. **מציאת הגרסה שמשרתת כרגע את סביבת הייצור.** למפעיל חדש אין מצב azd עבור הסוכן, לכן העבודה שואלת את ממשק ה־REST של Foundry איזו גרסה נקודת הקצה משרתת. תשובת 404 פירושה שזו המהדורה הראשונה.
2. **קיבוע סביבת הייצור לגרסה הזו.** נקודת הקצה עוקבת אחר הגרסה החדשה ביותר, אלא אם בורר גרסה מורה אחרת, ו־ `azd deploy` מחיל את הבורר ב־ `azure.yaml`. לכן העבודה כותבת כלל של 100 אחוז עבור הגרסה הנוכחית לתוך `azure.yaml`, ואז מריצה את `azd ai agent endpoint update "$SERVICE" --force --no-prompt` ובודקת את התוצאה באמצעות `azd ai agent endpoint show "$SERVICE" -o json`. לא נוצרת גרסה חדשה.
3. **פריסת המועמדת.** `azd deploy --no-prompt` יוצרת את הגרסה החדשה. סביבת הייצור עדיין משרתת את הגרסה המקובעת.
4. **בדיקת התקינות של המועמדת** באמצעות הפעלה שמקובעת לגרסה. הפעלה מקובעת נשארת בגרסה המועמדת כל עוד החישוב שלה מתבצע. לאחר פרק הזמן הקצוב לחוסר פעילות (15 דקות כברירת מחדל) היא מתחדשת בגרסת נקודת הקצה.
5. **קידום.** כתיבת כלל של 100 אחוז עבור המועמדת והרצה של `endpoint update` שוב.
6. **אימות.** בקשה חדשה ללא הפעלה חייבת לחזור מהגרסה שקודמה. התשובה מדווחת עליה ב־ `agent_reference.version`.
7. **בדיקת תקינות נוספת כפי שהלקוחות רואים אותה**, ללא גרסה.
8. **ביטול במקרה של כשל.** אם שלב כלשהו לאחר הקידום נכשל, העבודה מקבעת שוב את הגרסה הקודמת. היא לעולם אינה מוחקת את המועמדת. ראו [rollback.md](rollback.md).

שלושה פרטים חשובים, וכל אחד מהם נצפה בהרצה החוזרת של השיעור:

- הבורר הוא ערך מילולי. azd אינו מרחיב את `${VAR}` בתוך `agentEndpoint`, ולכן העבודה עורכת את הקובץ בסביבת העבודה של המפעיל. העריכה לעולם אינה נשמרת ב־commit.
- הבורר מקבל כלל אחד ב־100 אחוז. פיצול לשני כללים נדחה עם HTTP 400, ולכן התבניות מנתבות את כל התעבורה לגרסה אחת.
- אי אפשר להציב שער בפני המהדורה הראשונה. אין גרסה שאפשר לקבע, והבורר כברירת מחדל משרת את הגרסה החדשה ביותר. האישור ובדיקת התקינות בסביבת הביניים עדיין מגינים עליה.

## שלב 6: הצבת שער לבקשות משיכה על סמך הערכה

`evaluate-agent.yml` כוללת שתי עבודות.

**`offline-checks`** פועלת בכל בקשת משיכה, כולל ממאגרים מסתעפים. היא מריצה את בדיקות הסוכן, מאמתת את מקרי בדיקת התקינות, בודקת שלהגדרת ההערכה יש יעד סוכן אחד ולפחות מעריך אחד, ונכשלת אם מערך הנתונים ריק, אם יש בו שורה ללא `query`, או אם יש בו יותר מ־ `MAX_ROWS` שורות. היא אינה צורכת אסימונים.

**`live-eval`** פועלת רק כאשר כל התנאים הבאים מתקיימים: משתנה המאגר `AGENT_EVAL_ENABLED` מוגדר כ־ `true`, בקשת המשיכה מגיעה מאותו מאגר, היא אינה טיוטה, והמחבר אינו Dependabot. בקשות משיכה ממאגרים מסתעפים ומ־Dependabot אינן מקבלות סודות או אסימון OIDC, ולכן לעולם אינן מגיעות אליה. העבודה:

1. פורסת את קוד בקשת המשיכה בתור סוכן **זמני** בשם `<agent>-pr<number>-<run id>`, באמצעות מתן שם חדש לשירות בעותק של `azure.yaml`שנמצא אצל המפעיל. כל בקשת משיכה בודקת את הקוד שלה עצמה ולעולם אינה נוגעת בסוכן האמיתי.
2. מריצה בדיקות תקינות לסוכן הזמני. חמש בקשות זולות מוכיחות שהפריסה פועלת לפני שההערכה צורכת אסימוני שיפוט.
3. רושמת את ההערכה בשם ייחודי להרצה, מתחילה אותה וממתינה:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. בונה פריט **ראיות** באמצעות `evals/evidence.jq`, כותבת טבלת סיכום לעבודה ומכשילה את הבדיקה אם השער נכשל.
5. תמיד, גם במקרה של כשל או ביטול, מוחקת את ההערכה ואת הסוכן הזמני:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### איך פועל שיעור המעבר

`--fail-on "pass-rate=0.8"` מחלק את מספר השורות שעברו במספר השורות הכולל. שורות שנכשלו, שגיאה אירעה בהן או שדולגו נזקפות כולן לחובת ההרצה, כך ששורה שבורה אחת עולה כמו תשובה שגויה אחת.

ההגדרה ב־ `evals/azure.eval.yaml` משתמשת במעריך המובנה `builtin.relevance` , שנותן לכל תשובה ציון בין 1 ל־5. שורה עוברת כשהציון שלה עומד בסף של המעריך, שהוא 3 אלא אם מגדירים את `initializationParameters.threshold`. ההרצה החוזרת אישרה שסף לפי מעריך מכובד. מודל השופט מגיע מ־ `MODEL_DEPLOYMENT`, ולכן ההרצה אינה זקוקה לפריסה אחרת.

שני פרטים גזלו זמן בהרצה החוזרת:

- **מיפוי התשובה אל `{{sample.output_text}}`.** מיפוי ברירת המחדל שולח אל `sample.output_items`, מה שגורם לשגיאות בשורות שבהן הסוכן קרא לכלי MCP המתארח. שורות שבהן אירעה שגיאה נזקפות לחובת שיעור המעבר.
- **בשימוש הראשון יש להשתמש בשם ההערכה, ולא במזהה שלה.** `azd ai eval run start` זקוק ל־ `--eval <name>` ול־ `--path`. ה־ `create` של מפעיל חדש תמיד יוצר קבוצת הערכה חדשה, ולכן כל הרצה מקבלת שם משלה ומוחקת אותה.

### קודי יציאה

Learn מציין שהפקודה יוצאת עם 1 במקרה של חריגה באיכות ובמקרה של כשל תפעולי. בהרצה החוזרת, azd 1.40.2 עם `azure.ai.evaluations` 1.0.0-beta.2 יצא עם **2** במקרה של חריגה באיכות ועם **1** במקרה של שגיאה תפעולית. זרימת העבודה מתייחסת לכל קוד יציאה שאינו אפס כאל כשל, ולכן היא אינה תלויה בהבדל. גם הסקריפטים שלכם צריכים לפעול כך.

### מה הראיות כוללות

הייצוא הגולמי מכיל את מלוא התשובות של הסוכן, קישור לדוח ושם משתמש, ולכן תהליך העבודה לעולם אינו מעלה אותו. `evals/evidence.jq` מעתיק רק רשימת היתרים: את הגדרות השער, מצב ההרצה והספירות, שימוש באסימונים, ולכל שורה את השאילתה, גרסת הסוכן, המעריך, הציון, הסף, התווית וסיבה של השופט שנחתכת ל־300 תווים. הסיבה עשויה לצטט כמה מילים מהתשובה, לכן יש להתייחס לתוצר כאל מידע רגיש. הוא נשמר למשך 14 ימים. הקבצים הגולמיים נמחקים בשלב הניקוי.

### הריצו את השער בעצמכם

לפני שתבטחו ב־CI, הריצו את השער מול הסוכן שפרסתם. `evals/azure.eval.yaml` targets `dev-onboarding`.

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

קחו `<run-id>` מהפלט של `run start` והעבירו את קוד היציאה של השער אל `--arg gate_exit`. `export.json` מכיל תשובות מלאות וקישור לדוח, ולכן הוא מוחרג מ־git. מחקו אותו כשתסיימו. ב־PowerShell, החליפו את `"$FOUNDRY_PROJECT_ENDPOINT"` ב־ `$env:FOUNDRY_PROJECT_ENDPOINT` והשתמשו ב־ `cd lesson-13-agent-cicd\evals`.

### חלופות (בטא)

גם מתאר את `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), שמקבל מזהי סוכנים כ־ `name:version`. הוא **בטא**, זו תגית שמשתנה, והשיעור הזה לא הריץ אותה. אם תבחרו להשתמש בה, הצמידו אותה ל־commit שנבדק, כמו כל פעולה אחרת כאן.

### הערה על Evals API

ערכת ה־SDK של OpenAI ל־Python מציגה הודעה שלפיה Evals API של פלטפורמת OpenAI הוצא משימוש, עם תאריך השבתה של 30 בנובמבר 2026. הרצות ההערכה עבור השיעור הזה עדיין הצליחו ב־10 בדצמבר 2026, ודפי Learn עבור `azd ai eval` ו־GitHub Action, שנבדקו באותו יום, אינם מזכירים את הוצאתו משימוש. השיעור הזה משתמש ב־ `azd ai eval`, הנתיב ש־Learn מתעד עבור צינורות עיבוד. קראו שוב את דפי Learn ב־ [מקורות](#sources) לפני שתבנו על כך, ועקבו אחר שינויים.

## הגנה על ענפים

הגנו על `main` ב־ **הגדרות** > **ענפים** (או באמצעות ערכת כללים):

- דרשו בקשת משיכה לפני המיזוג, ודרשו אישור של בעלי הקוד. הוסיפו רשומת `CODEOWNERS` עבור `.github/workflows/` כדי ששינויים בתהליכי העבודה ידרשו בדיקה מצד האחראים על צינור העיבוד.
- דרשו את בדיקות המצב **בדיקות לא מקוונות** ו־ **הערכת הסוכן שבבקשת המשיכה**.
- דרשו שהענפים יהיו מעודכנים לפני המיזוג.
- חסמו דחיפות כפויות ומחיקות.

משימה נדרשת שמסומנת כ־ **skipped** מדווחת על `Success` ואינה חוסמת את המיזוג. כך בקשות משיכה ממאגרים מפוצלים, בקשות משיכה בטיוטה ומשימות שבהן `AGENT_EVAL_ENABLED` לא הוגדר, עוברות את השער הפעיל. עבור תרומות ממאגרים מפוצלים, בדקו את השינוי ואז דחפו את הענף למאגר שלכם, כדי שבקשת המשיכה תגיע מאותו מאגר ותפעיל את השער. התייחסו ל־ `AGENT_EVAL_ENABLED` כשער כבוי, ולא כאל שער שעבר בהצלחה.

## בקרת עלויות

| מנגנון | אופן השימוש בו בתבניות |
| --- | --- |
| מסנני נתיבים | שני תהליכי העבודה מופעלים רק כשמשתנים הסוכן, ההערכה, מקרי בדיקת העשן או קובץ תהליך העבודה. |
| מקביליות | ההערכה מבטלת הרצה ישנה יותר של אותה בקשת משיכה. משימות הפריסה נכנסות לתור במקום זאת, כך שפריסה לעולם אינה נקטעת באמצע. |
| כללי דילוג | בקשות משיכה בטיוטה, בקשות משיכה ממאגרים מפוצלים ובקשות משיכה של Dependabot לעולם אינן מפעילות את המשימה הפעילה. |
| מתג | המשימה הפעילה נשארת כבויה עד ש־ `AGENT_EVAL_ENABLED` הוא `true`. |
| מגבלת שורות | `MAX_ROWS` (25) נכשלת במשימה הלא מקוונת לפני שנצרכים אסימונים כלשהם. |
| מערכי נתונים קטנים | הערכה של חמש שורות השתמשה בכ־10 עד 12 אלף אסימוני שופט ונמשכה 50 עד 75 שניות. |

קריאות לשופט נספרות במכסת האסימונים לדקה של הפריסה, ולכן שתי בקשות משיכה שמריצות הערכה במקביל עלולות לקבל HTTP 429 בפריסה קטנה. אם זה קורה, השתמשו בפריסה נפרדת עבור CI. אם רץ נכשל לפני שלב הניקוי, הסוכן וההערכה הזמניים נשארים. מדי פעם נקו שאריות: שמות הסוכנים הם `<agent>-pr<number>-<run id>`, ושמות ההערכות הם `pr<number>-<run id>-<attempt>`. מחיקת הערכה אינה מוחקת את מערך הנתונים שקראה: לאחר הפעלה מחדש של פקודות השיעור הזה, מערכי נתונים בשם `eval-data-<timestamp>` שתאמו ל־ `evals/dataset.jsonl` עדיין היו בפרויקט, לכן נקו גם אותם (ראו [ניקוי](#clean-up)). אל תריצו מחדש שערי בקשות משיכה לפי לוח זמנים. הערכה רציפה של סביבת הייצור היא [שיעור 12](../lesson-12-production-monitoring/README.md).

## ביטול פריסה

`rollback.md` הוא מדריך הפעולה. בקצרה: ביטול פריסה הוא שינוי ניתוב, לא פריסה מחדש. הצמידו את נקודת הקצה לגרסה התקינה האחרונה באמצעות `azd ai agent endpoint update`, ואז ודאו איזו גרסה משיבה. אל תמחקו בחיפזון את הגרסה הפגומה. Learn מבהיר שמחיקה אינה ביטול פריסה.

## חיזוק צינור העיבוד

| תרגול | למה |
| --- | --- |
| הצמידו כל פעולה ל־SHA מלא של commit, והוסיפו את הגרסה בהערה בסוף השורה | תגיות משתנות. תגית שנפרצה רצה בצינור העיבוד שלכם עם ההרשאות שלכם. |
| אפשרו ל־Dependabot לעדכן את ההצמדות | ראו את הקטע שלהלן. הוא מעדכן יחד את ה־SHA ואת ההערה. |
| הפעילו את מדיניות המאגר שדורשת SHA מלא של commit עבור פעולות | כך הפלטפורמה דוחה פעולה שאינה מוצמדת, במקום להסתמך על בדיקה. |
| `permissions: {}` בראש הקובץ, ואז לכל משימה | משימה אינה מקבלת דבר שלא ביקשה. `id-token: write` מופיע רק במשימות שנכנסות לחשבון Azure. |
| `persist-credentials: false` בעת checkout | האסימון של המשימה אינו נשאר במאגר שעבר checkout. |
| לעולם אל תשתמשו ב־ `pull_request_target` עם קוד מבקשת המשיכה | הוא רץ עם סודות. התבניות האלה משתמשות ב־ `pull_request`. |
| לעולם אל תכניסו `${{ github.event.* }}` טקסט לתוך `run:` | כותרות ושמות ענפים לא מהימנים הופכים לקוד מעטפת. העבירו אותם באמצעות `env:`. |
| אל תדפיסו `azd env get-values` או פלט גולמי של `azd ai agent show` פלט | הם כוללים מזהים ונקודות קצה. הדפיסו את שני השדות הדרושים לכם. |
| הרחיקו מזהים מבלוקים של שלבים `env:` שאי אפשר להסתיר | GitHub מדפיס את ה־ `env:` של שלב בראש היומן שלו, לכן התבניות מעבירות מזהי הרצה דרך קבצים ב־ `$RUNNER_TEMP`. |
| בדקו שינויים ב־ `.github/workflows/` באמצעות בעלי הקוד | בקשת משיכה מאותו מאגר יכולה לערוך את תהליך העבודה שמקבל גישה ל־Azure. האישור של סביבת `evaluation` הוא אמצעי הבקרה השני. |

Dependabot קורא תהליכי עבודה רק מתוך `.github/workflows/`, לכן העתיקו תחילה את התבניות. שמרו זאת בשם `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## פתרון בעיות

| תסמין | סיבה | תיקון |
| --- | --- | --- |
| `azure/login` נכשל עם `AADSTS70021`, אין רשומת זהות מאוחדת תואמת | לנושא OIDC של המשימה אין פרטי כניסה מאוחדים. משימות שמשתמשות ב־ `environment:` משתמשות בנושא של סביבה, ו־ `azd pipeline config` אינו יוצר אותם. | הוסיפו פרטי כניסה עבור `repo:<owner>/<repo>:environment:<name>` ([שלב 3](#add-the-environment-credentials)). |
| `azure/login` אינו יכול לקבל אסימון מזהה | למשימה חסרה ההרשאה `id-token: write`. | הוסיפו את ההרשאה רק למשימה הזאת. |
| `azd deploy` או `azd ai agent delete` נכשל עם שגיאת הרשאה (בדרך כלל HTTP 403) | לזהות אין תפקיד Foundry User או Contributor בפרויקט. | הקצו את שני התפקידים בהיקף הפרויקט. |
| `azd ai agent show` נכשל בסביבת azd חדשה | `show` קורא ערכים ש־ `azd deploy` כותב לסביבת azd, ולרץ חדש עדיין אין אותם. | הריצו `show` אחרי `azd deploy` באותה משימה. `azd ai agent endpoint show` עובד בסביבה חדשה. |
| `azd ai agent doctor` (ללא `--local-only`) נכשל ב־ **סוכנים מתארחים פעילים** | הסוכן עדיין לא נפרס בפרויקט הזה. | הריצו `azd deploy`. צינור העיבוד משתמש רק ב־ `--local-only` לפני הפריסה. |
| ״עצרו אם commit חדש יותר נכנס״ | אישרתם או הרצתם מחדש הרצה ישנה יותר. | אשרו את ההרצה העדכנית ביותר. ביטול פריסה הוא הצמדה מחדש, לא הרצה מחדש ([rollback.md](rollback.md)). |
| מקרה בדיקת עשן נכשל ב־ `contains_any` | או שמדובר ברגרסיה אמיתית או שהניסוח השתנה. | קראו את התשובה ביומן המשימה, הריצו את אותו מקרה מהמחשב שלכם ([שלב 2](#step-2-replay-the-smoke-cases)), ואז תקנו את ההוראות או הרחיבו את הניסוח. |
| בהערכה יש `errored` שורות | מיפוי התשובות המוגדר כברירת מחדל נכשל בשורות של קריאות לכלים. | מפו `response` אל `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` נכשל | בהרצה הראשונה נדרשים שם ההערכה ו־ `--path`. | העבירו את השם, כפי שעושה תהליך העבודה. |
| שלב השער יוצא עם 2 | חריגה ברף האיכות (ראו [קודי יציאה](#exit-codes)). | קראו את טבלת סיכום המשימה, ואז תקנו את הסוכן או את הסף. |
| `azd ai eval` מציג אזהרה שלא ניתן היה לקרוא את מצב התוסף | `delete` רץ מחוץ לפרויקט azd. האזהרה אינה מזיקה. | התעלמו ממנה. ודאו שההערכה נמחקה. |
| ההערכה מקבלת HTTP 429 | המכסה של פריסת השופט מוצתה. | המתינו והריצו שוב, הגדילו את המכסה או השתמשו בפריסה נפרדת עבור CI. |
| ״אין בדיקות/test_*.שגיאת py״ | לסוכן אין בדיקות יחידה. | הוסיפו בדיקות. צינור עיבוד ללא בדיקות אינו בודק דבר. |
| סוכנים שנותרו ושמם מתחיל ב־ `<agent>-pr<number>-<run id>` | שלב הניקוי לא רץ. | מחקו אותם בפורטל Foundry. |

## ניקוי

אם בניתם צינור עיבוד אמיתי לצורך תרגול, הסירו את מה שיצרתם:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

הפקודה הראשונה מוחקת את הסוכן ששירות `dev-onboarding` ב־ `azure.yaml` מתאר, על כל גרסאותיו. הריצו אותה בתיקיית הסוכן: azd מחפש את שם השירות ב־ `azure.yaml`, לכן שם סוכן השונה משם השירות נדחה. הוסיפו `--version <number>` כדי למחוק גרסה אחת. `azd ai eval delete` מסירה את ההערכה ואת ההרצות שלה, אך לא את מערך הנתונים שקראה. מערכי נתונים בשם `eval-data-<timestamp>` שהשורות שלהם תואמות ל־ `evals/dataset.jsonl` נשארים בפרויקט, לכן הציגו ומחקו גם אותם. פקודות מערך הנתונים מגיעות מהתוסף הנפרד בגרסת בטא, ו־ `azure.ai.dataset` מציג [שיעור 9](../lesson-9-agent-optimizer/README.md#clean-up) את אופן ההתקנה, הפקודות והסיבה לבדוק את שורות מערך הנתונים לפני מחיקה לפי קידומת. לאחר מכן מחקו את הסביבות דרך **הגדרות** > **סביבות** ואת המשתנה `AGENT_EVAL_ENABLED` , והסירו את תהליכי העבודה שהעתקתם. מחיקת רישום היישום מסירה את פרטי הכניסה המאוחדים שלו.

## מה אומת

נבדק ב־10 בדצמבר 2026 עם azd 1.40.2, `azure.ai.agents` 1.3.1 ו־ `azure.ai.evaluations` 1.0.0-beta.2 (**בטא**).

**הרצה פעילה** מול פרויקט Microsoft Foundry זמני, באמצעות הרצה ידנית של הפקודות שמריצים תהליכי העבודה, עם זהות מפתח:

- אימוץ של `azure.yaml` שיעור 4 לתיקיית עבודה זמנית באמצעות `azd ai agent init --template`, ואז `azd deploy --no-prompt`.
- חמשת מקרי בדיקת העשן (5 מתוך 5 עברו), הן באמצעות סקריפט ההרצה שב־ [שלב 2](#step-2-replay-the-smoke-cases) והן כבקשה רגילה ב־ [`rollback.md`](rollback.md), ב־bash וב־PowerShell.
- הצמדת נקודת הקצה לגרסה, פריסת גרסה חדשה, קידומה, בדיקת הגרסה שמוגשת באמצעות `agent_reference.version`, ביטול הפריסה ו־ `azd ai agent delete --version`.
- שער ההערכה: `.agentignore` השינוי: ה־ `.agentignore`, `azd package` של שיעור 4 עצמו מכניס את `azure.yaml` לחבילת הקוד. כאשר `azure.yaml` אינו כלול, שינוי בורר הגרסה והרצה של `azd deploy --no-prompt` שוב לא יצרו גרסה חדשה.
- ה־ `create`, `run start`, `run show --wait --fail-on`, `run output export`, ו־ `delete`, כולל מסנן הראיות, סף לכל מעריך וקודי היציאה.
- תהליך העבודה של סוכן זמני לכל בקשת משיכה, כולל ניקוי.
- `azd ai agent doctor --local-only` (7 עברו, 0 נכשלו, 8 דולגו).

**נבדק במצב לא מקוון:** `tests/test_agent_cicd.py` מנתח את שני תהליכי העבודה ובודק את ההצמדות, ההרשאות, הטריגרים, מקרי בדיקת העשן, קובצי ההערכה, מסנן הראיות, ואת הפקודות והדגלים בקובץ README הזה. `actionlint` 1.7.12 עם ShellCheck לא דיווח על בעיות באף אחת מהתבניות.

**לא הורץ:**

- הרצה של תהליך עבודה שמתארח ב-GitHub, ולכן אישורי סביבה, התחברות באמצעות OIDC מ-runner, התנהגות מקבילית בזמן שעבודה ממתינה לאישור, והעלאת ארטיפקטים לא נבדקו.
- `azd pipeline config` ו `az ad app federated-credential create`. התיאורים שלהם מבוססים על טקסט העזרה ועל קוד המקור של azd.
- ה `microsoft/ai-agent-evals` Action.
- מערך התפקידים המינימלי של Azure. ההרצה החוזרת השתמשה בזהות של מפתח.
- האם מחיקת agent מסירה גם את זהות ה-agent שלו ב-Entra.
- פרויקטים נפרדים לסביבת staging ולסביבת production. ההרצה החוזרת השתמשה בפרויקט אחד לשני השלבים.

## מקורות

- [הגדרת CI/CD לסוכנים מתארחים באמצעות Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (תצוגה מקדימה)
- [הגדרת CI/CD לסוכן מתארח](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [כיצד להריץ הערכה ב-GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (תצוגה מקדימה)
- [הרצת הערכות של סוכנים באמצעות azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (תצוגה מקדימה)
- [סקירה כללית של ההרחבה Microsoft Foundry evaluations](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [קידום סוכנים מתארחים ל-production באמצעות Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [ניהול סוכנים מתארחים](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [מחזור החיים של פיתוח סוכנים ב-Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [סוכנים מתארחים ב-Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [לוח הזמנים להוצאה משימוש של מודלים](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [אימות מול Azure מתוך GitHub Actions באמצעות OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [היכרות עם התמיכה של Azure Developer CLI ב-CI/צינורות CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [הערות לגרסה azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [מידע על חיזוק האבטחה באמצעות OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [ניהול סביבות לפריסה](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [מדריך לעבודה מאובטחת](https://docs.github.com/en/actions/reference/security/secure-use)
- [שמירת הפעולות שלך מעודכנות באמצעות Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [שימוש בתנאים לשליטה בהרצת עבודות](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) ו [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## השלבים הבאים

- מעקב אחר ה-agent לאחר השחרור: [שיעור 12: ניטור בסביבת production](../lesson-12-production-monitoring/README.md).
- שיפור ה-agent על סמך העקבות שלו לפני השחרור הבא: [שיעור 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- הרצת עבודה מתוזמנת מול ה-agent שלך: [שיעור 10: שגרות](../lesson-10-routines/README.md).
- הוספת זיכרון ומיומנויות ל-agent: [שיעור 14: זיכרון ומיומנויות](../lesson-14-memory-and-skills/README.md).
- בחינה מחדש של הפריסה עצמה: [שיעור 4](../lesson-4-agentdeployment/README.md) ו [שיעור 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->