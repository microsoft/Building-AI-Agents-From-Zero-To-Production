# שיעור 9: מיטוב הסוכן באמצעות Agent Optimizer (תצוגה מקדימה)

בשיעור [Lesson 3](../lesson-3-agent-evals/README.md) מדדת סוכן. עכשיו תיתן ל-Microsoft
Foundry **לשפר אותו עבורך**. ה **מיטוב הסוכנים** מריץ את הסוכן שלך מול קבוצת בדיקה קטנה,
מנקד את התשובות, מציע תצורות משופרות, מנקד גם אותן ומציג לך איזו מהן ניצחה.
אתה בודק את המנצחת, מחיל אותה ופורס מחדש.

> **תצוגה מקדימה.** מיטוב הסוכנים ופקודת `azd ai agent optimize` נמצאים ב **תצוגה מקדימה**
> (Microsoft Learn נבדק ב-10 בדצמבר 2026). המשמעות עבורך: הפקודות, הדגלים והפלט עשויים
> להשתנות בין מהדורות, ו
> [תנאי השימוש המשלימים עבור תצוגות מקדימות של Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> חלים, וייתכן שיהיה צורך לאשר את המנוי שלך לשימוש בו (Learn מציין שגיאת HTTP 400 עבור
> `optimize` כשהמנוי אינו ברשימת ההיתרים). הצמד את גרסאות הכלים שלך וקרא שוב את
> `azd ai agent optimize --help` לפני שאתה מסתמך על דגל. כל ריצה **מפעילה את המודלים שלך ואת
> הסוכן שלך**, ולכן כרוכה בעלויות.

> **מה מאומת במאגר זה.** ריצה חיה ב-10 בדצמבר 2026 עם `azd` וגם
> `azure.ai.agents` 1.40.2 ו-1.3.1: init, deploy, invoke, `optimize` (דגלים ישירים, `gpt-5.1` עבור שני ה
> מודלים, 2 מועמדים), `status`, `status --candidate`, `list`, `download`, `apply`, וכן
> פריסה מחדש ולאחריה הפעלת המנצח, ופקודות הניקוי (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **לא אומת בריצה חיה:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, וכן `cancel` במשימה פעילה
> (ביטול של משימה שהסתיימה מחזיר שגיאה). בדיקות לא מקוונות בודקות את הפקודות, הדגלים וקובצי הדוגמה.

## יעדי למידה

בסוף השיעור תוכלו:

- להסביר מה מיטוב הסוכנים משנה (הוראות, תיאורי כלים ומודל) ומה הוא
  לעולם אינו משנה (הקוד שלך, לוגיקת הכלים וסוגי הפרמטרים).
- להפוך סוכן מתארח ל **מוכן למיטוב** באמצעות `load_config()` ותיקיית `.agent_configs/baseline/` .
- לכתוב מערך נתוני הערכה קטן עם קריטריונים ברמת המשימה ולהריץ את הלולאה: קו בסיס, מערך נתונים,
  מעריך, יעד, מועמדים, סטטוס, החלה או פריסה, הורדה, ביטול ורישום.
- לקרוא את טבלת התוצאות ולהחליט אם שיפור בניקוד הוא אמיתי.
- לבחור בין **מיטוב**, **עריכת ההוראות בעצמך** לבין **הרצת הערכה של Lesson 3**.

---

## דרישות מוקדמות

1. [Lesson 3](../lesson-3-agent-evals/README.md) (הערכות) ו-
   [Lesson 4](../lesson-4-agentdeployment/README.md) (פרסת סוכן מתארח מקוד המקור).
2. פרויקט Microsoft Foundry באזור שבו
   [סוכנים מתארחים זמינים](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   מיטוב של סוכנים מתארחים זמין בכל מקום שבו סוכנים מתארחים זמינים, למעט Norway East.
3. תפקידים: **Foundry User** בפרויקט (כדי לפרוס, להפעיל ולהריץ מיטובים)יצירת
   פרויקט או פריסת מודל דורשים הרשאות נוספות (Owner, או Contributor בתוספת תפקיד להקצאת תפקידים).
4. נדרשת **`gpt-5.1` פריסה** בפרויקט. בשיעור הזה משתמשים בה עבור הסוכן, ב *מודל ההערכה*
   (שמנקד תשובות) וב *מודל המיטוב* (שיוצר מועמדים). השתמש ב `gpt-5.1` עבור שלושתם.
   בדוק את [לוח הזמנים להוצאה משימוש של מודלים](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   לפני שתתכנן על סמך מודל כלשהו.
5. כלים: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** וההרחבה
   **`azure.ai.agents` 1.3.1** שלו (`azd extension install azure.ai.agents`), Python 3.12 ואילך.
6. **עלות.** ריצה אחת עם 8 משימות, מעריך אחד ו-2 מועמדים מעריכה את הסוכן על
   (קו בסיס אחד + 2 מועמדים) כפול 8 שורות, והשופט מנקד כל תשובה. נוסחת האומדן של Learn
   מופיעה ב [עלות מיטוב הסוכנים ושימוש באסימונים](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   האומדן וגם הנתון בפורטל אינם מגבלה על ההוצאות. מחק את מה שיצרת (ראו
   [ניקוי](#clean-up)).

> **בטיחות תחילה.** במהלך הריצה, המיטוב **מפעיל בפועל את כלי הסוכן שלך**, עם
> ההרשאות של הסוכן. לעולם אל תבצע מיטוב לסוכן שהכלים שלו כותבים, שולחים או מוחקים משהו ב
> מערכת אמיתית. הכלים בשיעור הזה קוראים רק נתונים בדיוניים שנשמרים בזיכרון.

---

## 1. מה עושה המיטוב (ומה הוא לא עושה)

אתה נותן למיטוב **קו בסיס** (התצורה שהסוכן שלך טוען כעת), **מערך נתונים**
(משימות עם בדיקות), **מעריכים** (אופן הניקוד) ו **יעד**. לאחר מכן הוא מריץ לולאה:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| הוא משנה | הוא אינו משנה |
| --- | --- |
| **הוראות** (`instructions.md`) | קוד Python שלך, מסגרת העבודה או מתאם האירוח |
| **תיאורי כלים** ותיאורי פרמטרים (`tools.json`) | לוגיקת הכלים, סוגי הפרמטרים, ערכי ברירת המחדל והשדות הנדרשים |
| **מיומנויות** (תיקיית `skills/` לסוכנים מתארחים בלבד; לא נעשה בה שימוש בשיעור הזה) | הנתונים, מקורות הידע או התשתית שלך |
| **מודל** (רק אם תספק לו פריסות אחרות לחיפוש `--target-model`) | מערך הנתונים והמעריכים |

הסוכן שלך קורא ל `load_config()` בעת ההפעלה. כשאין ריצה פעילה הוא מחזיר את קו הבסיס; במהלך
ריצה, השירות מפנה את *אותו קוד* למועמד, כך שאינך צריך לערוך קוד כדי לנסות אותו.

### איזה סוג סוכן?

בסקירה של Learn נאמר ש **סוכני prompt** עוברים מיטוב מתוך פורטל Foundry (דרך **Optimize**
הכרטיסייה) ואילו **סוכנים מתארחים** עוברים מיטוב באמצעות Azure Developer CLI. בשיעור הזה משתמשים ב-CLI, ולכן היעד הוא
סוכן מתארח קטן **סוכן מתארח**. סוכני prompt אינם דורשים שינוי קוד, והפורטל מציג אומדן עלות
לפני השליחה. זו סיבה טובה לנסות בהמשך את הפורטל עבור סוכן prompt
([מדריך למתחילים: מיטוב של סוכן prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### למטב, לערוך ידנית או להעריך?

| מצב | השתמש ב |
| --- | --- |
| עדיין אינך יודע אם הסוכן טוב | הערכת [Lesson 3](../lesson-3-agent-evals/README.md) תחילה. מיטוב ללא קו בסיס מהימן הוא בזבוז כסף. |
| תקלה ברורה אחת (טון שגוי, כלל חסר) | ערוך את ההוראות בעצמך. זה מהיר וחינמי. |
| כמה חולשות קטנות במשימות שונות, או רצון לנסות כמה ניסוחים ומודלים בצורה הוגנת | במיטוב: הוא בודק כל מועמד מול אותו מערך נתונים. |
| החולשה נמצאת בקוד הכלי, בנתונים או באחזור | תקן את הקוד או את הנתונים. המיטוב משנה רק את מה שהמודל קורא. |
| הסוכן כבר מקבל ניקוד כמעט מרבי | אין מה להרוויח: לפי Learn, שיפורים מתחת ל-0.03 הם "רעש". |

---

## 2. הדוגמה: סוכן קליטה חלש במכוון

`onboarding-agent/` הוא סוכן מתארח קטן עבור חברה בדיונית (Contoso). יש לו שלושה
כלים לקריאה בלבד (לחיפוש עמיתים, לחיפוש מסלול למידה ולקבלת רשימת בדיקה). קו הבסיס שלו חלש ב
כוונה, כדי שיהיה למיטוב משהו לתקן:

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` הוא כל האינטגרציה:

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

מכיוון שההוראות בקו הבסיס אומרות "עשר מילים או פחות", הסוכן אינו יכול להציג רשימת בדיקה או
להחזיר קוד עובד, ולכן מידת השלמות מול ה `ground_truth` נמוכה. זהו הפער שהמיטוב סוגר.

### מערך הנתונים

מערך נתונים הוא **JSONL**: משימה אחת בכל שורה, עם מזהה ייחודי `name`, `query`וכן קריטריונים אופציונליים ברמת המשימה
`criteria` (כל אחד מהם הוא `name` ובתוספת תנאי ספציפי שאפשר לבדוק `instruction`). המעריכים שתבחר מופעלים עבור כל
משימה; הקריטריונים מוסיפים בדיקות לכל משימה.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

התחל עם 3 עד 10 משימות בזמן הלמידה. כלול מקרי קצה (נושא לא מוכר, בקשה מחוץ לתחום
בקשה), כי שם הוראות חלשות נכשלות.

---

## 3. התנסות מעשית

הרץ הכול מתוך `lesson-9-agent-optimizer`. השתמש ב **שם סוכן חדש וייחודי**. סוכני Foundry
ייחודיים לפי שם בתוך פרויקט, כך ששימוש חוזר בשם יוצר גרסה חדשה של אותו סוכן.

### שלב 1. צור פרויקט azd ופרוס את קו הבסיס

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*נצפה: קו הבסיס עונה בקצרה, בעשר מילים או פחות.*

> אם `init` אומר שאינך מחובר או מנסה לשכפל תבנית מ-GitHub, הפעל אותו בתוך
> מאגר git (השיבוט שלך של הקורס הזה) ונסה שוב; עם `--debug` זה הצליח אצלנו כאשר
> הפקודה הרגילה לא הצליחה. בסביבה שלנו זו הייתה התחברות לא יציבה, ולא התנהגות מתועדת.

### שלב 2. הרץ את המיטוב

הצורה הפשוטה ביותר מעבירה ישירות את מערך הנתונים ואת המעריכים. `builtin.task_adherence` בודק
אם הסוכן עשה את שהתבקש; `builtin.response_completeness` משווה כל תשובה ל
של השורה, `ground_truth`וזה מה שחושף קו בסיס קצר מדי.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| דגל | משמעות |
| --- | --- |
| `--dataset` | קובץ JSONL מקומי, או מערך נתונים רשום בתור `name:version`. |
| `--evaluator` | מעריך מובנה או מותאם אישית. חזור על הדגל כדי להוסיף מעריכים נוספים. |
| `--eval-model` | המודל ש **מנקד** תשובות. |
| `--optimize-model` | המודל ש **יוצר** מועמדים (`gpt-5.1` בקורס הזה). נדרש. |
| `--goal` | `improve_quality` (ברירת מחדל) או `reduce_cost`. |
| `--max-candidates` | כמה מועמדים ליצור. לפי Learn: יצירת 2 מועמדים אורכת כ-5 עד 10 דקות; ברירת המחדל היא 5. |
| `--target-model` | פריסות אחרות לחיפוש כמודל המשרת. השתמש בזה יחד עם `--goal reduce_cost`. מודל שזהה למודל הנוכחי של הסוכן מושמט. |
| `--no-wait` | שלח והחזר את מזהה הפעולה במקום להמתין. |

> `azd` 1.40.2 עם `azure.ai.agents` 1.3.1 **דוחה את סוכן ה-legacy `eval.yaml`**. אם ה
> הערות הישנות שלך מזכירות אותו, צור הערכה באמצעות `azd ai eval init` (ראו
> [יצירת מערך נתוני הערכה ומעריכים](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> והעבר את `--eval <name>`, או השתמש ב `--config` עם קובץ בקשת מיטוב.

### שלב 3. עקוב אחר הריצה

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

ריצה של 2 מועמדים על 8 משימות אורכת בערך 8 עד 16 דקות. מועמד עשוי להציג `-`
אם החיפוש נעצר לפני סיום האימות; הריצה עדיין מצליחה.

### שלב 4. בדוק מועמד

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### שלב 5. החל את המנצח, בדוק את ההבדלים ופרוס מחדש

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` כותב את המועמד אל `.agent_configs/<candidate-id>/` ו `azd deploy` פורס אותו.
`azd ai agent optimize deploy --candidate <candidate-id>` יוצר את הגרסה ישירות באמצעות ה
API בלי לגעת בקבצים שלך. Learn ממליץ על `apply` ולאחר מכן `deploy` לכל דבר מעבר ל
בדיקה, כי כך אפשר לבדוק את השינוי ולעקוב אחריו בבקרת מקור.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### שלב 6. השווה בין קו הבסיס לגרסה שעברה מיטוב

הפעל שוב את אותה שאלה והשווה לתוצאה משלב 1.

### שלב 7. נהל ריצות

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` פועל רק כאשר משימה ממתינה בתור או נמצאת בתהליך. `download` מוריד קובץ שמועמד
מצהיר עליו (לדוגמה, דוח ניתוח trace); קבל את הנתיבים מתוך
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. קריאת התוצאות

ריצה אמיתית מתוך האימות (8 משימות, 2 מעריכים, `--max-candidates 2`כ-16 דקות):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

כיצד לקרוא את התוצאות:

- הציון הוא ציון משוקלל בין 0.0 ל־1.0. Learn מתייחסת לשיפורים קטנים מ־0.03 כרעש. השיפור הזה
  (+0.28) גדול, אבל הוא מבוסס על **8 משימות**, לכן יש להתייחס אליו כאות, לא כהוכחה.
- **עלות למשימה** חשובה. הזוכה עולה בערך פי 2.7 למשימה מקו הבסיס.
- **בדקו את ההבדלים לפני הפריסה.** ההוראות של הזוכה התארכו משורה אחת לכ־66
  וכללו שמות ותשובות מצוטטים שנלקחו ממערך הנתונים. זהו **התאמת יתר למערך הבדיקות שלכם**.
  בדקו שוב את הסוכן שהוחלו עליו השינויים, במשימות שהאופטימייזר לא ראה (בקובץ שמור בנפרד, או בהערכה של Lesson 3
  הערכה) לפני שתשיקו אותו.
- אם כל המועמדים מקבלים ציון נמוך מקו הבסיס, אל תפרסו אותם. זו תוצאה תקפה.
- כשהציון של קו הבסיס כבר 1.0, העבודה נעצרת מוקדם (״כל המועמדים כבר משיגים
  ציונים מושלמים״). שתי הרצות אימות הדגימו זאת: קו בסיס שכבר עומד בדרישות הבוחן
  לא משאיר לאופטימייזר דבר לשפר, לכן הקשו את מערך הנתונים או דלגו על האופטימיזציה.

ממצאים מעשיים מהאימות:

- `builtin.task_adherence` לבדו העניק לקו בסיס תמציתי ציון 1.0, כי הסוכן אכן פעל לפי
  ההוראה שלו עצמו. הוספת `builtin.response_completeness` יחד עם `ground_truth` לכל שורה היא מה ש
  חשף את החולשה. בחרו מעריכים שמודדים את הדבר שברצונכם לשפר.
- בתוצאות שהורדו לכל משימה, נימוקי הבוחן לא ציינו את המדד ברמת המשימה
  `criteria`, לכן אל תסתמכו עליהם בלבד; השתמשו ב- `ground_truth` ובמעריכים.
- המועמד שכלל כלים בלבד קיבל בהרצה אחת ציון נמוך מקו הבסיס. מועמדים עלולים להיות גרועים יותר.
- `apply` כותב `.agent_configs/<candidate>/`, תיקיית `baseline_opt_<job>` גיבוי, ומגדיר את
  `OPTIMIZATION_CANDIDATE_ID` תחת השירות `env` בתוך `azure.yaml`, וכך
  `load_config()` בוחר את המועמד אחרי `azd deploy <service-name>`.
- ממשק שורת הפקודה משכתב את `metadata.yaml` באמצעות המפתח `tool_file` (ביחיד).
- `azd ai agent init` כתב את נקודת הקצה של הפרויקט שלכם לתוך `azure.yaml`; אל תכללו את הקובץ הזה בבקרת גרסאות.

---

## ניקוי

הרצות האופטימייזר משאירות משאבים בפרויקט שלכם. מחקו אותם כשתסיימו:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

הריצו אותו מתוך תיקיית פרויקט azd. `<service-name>` הוא המפתח תחת `services:` בתוך `azure.yaml`,
שעשוי להיות שונה מזה של הסוכן שנפרס `name:`. azd דוחה שם סוכן שאינו גם שם של
שירות. השאירו את `--force` לאחר שהסוכן הופעל: בלעדיו השירות עלול להשיב
HTTP 409, מכיוון שהפעלת הפעלות חוסמת את המחיקה.

הסוכן אינו הדבר היחיד שנוצר. כל משימה גם רושמת **הערכה**
(`agent_optimization_eval_...`), אחת `opt-inline-...` **מערך נתונים**, ואחד `eval-data-<timestamp>`
מערך נתונים לכל הרצת הערכה. באימות של השיעור הזה, שלוש משימות הותירו 3 הערכות ו-
43 מערכי נתונים ((40 הרצות הערכה)). פקודות ההערכה מגיעות מה- `azure.ai.evaluations`
הרחבה, ופקודות מערכי הנתונים מה- `azure.ai.dataset` הרחבה. שתיהן
**בגרסת בטא**, ו- `microsoft.foundry` החבילה אינה כוללת אף אחת מהן. התקינו אותן ואז מחקו את
השאריות מתוך תיקיית פרויקט azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

מחיקת הערכה מסירה את ההרצות שלה אך לא את מערכי הנתונים שלה, לכן מחקו את שניהם. הקידומת `eval-data-`
משמשת גם למערכי נתונים שנותרו מתהליכי עבודה אחרים, למשל ב- `azd ai eval` תהליכי עבודה אחרים, למשל ב-
[שיעור 13](../lesson-13-agent-cicd/README.md), לכן פתחו מערך נתונים ובדקו את השורות שלו ואת מועד היצירה
לפני מחיקה לפי קידומת. אין `optimize delete` פקודה בגרסה 1.3.1, לכן המשימות נשארות ב-
`optimize list` היסטוריה.

---

## פתרון בעיות

| תסמין | סיבה סבירה | פתרון |
| --- | --- | --- |
| `optimize` מחזיר HTTP 400 | המינוי אינו מורשה לתצוגה המקדימה | בקשו מאיש הקשר שלכם ב-Microsoft גישה (Learn). |
| `legacy optimization/eval configuration is not supported` | סוכן מדור קודם `eval.yaml` או `--config` קובץ שבו מופיע ברמה העליונה `agent` מפתח | השתמשו בדגלים, `--eval`, או בקובץ עדכני של בקשת אופטימיזציה. |
| `a dataset is required` / `at least one evaluator is required` | חסר `--dataset` או `--evaluator` | העבירו את שניהם. |
| `optimization_model ... required` | אין `--optimize-model` | העבירו מודל `gpt-5.1` שנפרס. |
| לא נמצאה תצורה בעת ההפעלה | `.agent_configs/baseline` לא נפרס | השאירו את התיקייה לצד `main.py` והרחק מ- `.agentignore`. |
| המשימה תקועה | בעיית שירות | `azd ai agent optimize cancel <operation-id>` ונסו שוב. |
| HTTP 429 | מכסת מודל משותפת | המתינו ונסו שוב; השתמשו בפחות שורות ומועמדים. |

---

## מקורות

- [מהו אופטימייזר הסוכנים?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [הכינו את הסוכן שלכם לעבודה עם האופטימייזר](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [בצעו אופטימיזציה להוראות, למיומנויות, לכלים ולמודלים של הסוכן](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [צרו מערך נתונים להערכה ומעריכים](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [עלות אופטימייזר הסוכנים והשימוש באסימונים](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [התחלה מהירה: בצעו אופטימיזציה לסוכן מתארח](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## השלבים הבאים

- חזרה אל [שיעור 3: הערכות סוכנים](../lesson-3-agent-evals/README.md) כדי ליצור מעריכים חזקים יותר.
- המשיכו אל [שיעור 12: ניטור בסביבת ייצור](../lesson-12-production-monitoring/README.md) כדי לעקוב אחר הסוכן שעבר אופטימיזציה בסביבת ייצור.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->