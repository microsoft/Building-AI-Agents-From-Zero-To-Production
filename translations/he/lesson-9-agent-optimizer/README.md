# שיעור 9: מיטוב הסוכן באמצעות Agent Optimizer (תצוגה מקדימה)

בשיעור [Lesson 3](../lesson-3-agent-evals/README.md) מדדת סוכן. עכשיו תאפשר ל-Microsoft
Foundry **לשפר אותו עבורך**. ה **מיטוב הסוכן** מריץ את הסוכן שלך מול קבוצת בדיקה קטנה,
מדרג את התשובות, מציע תצורות טובות יותר, מדרג גם אותן ומודיע לך איזו מהן ניצחה.
אתה בודק את המנצחת, מחיל אותה ופורס מחדש.

> **תצוגה מקדימה.** מיטוב הסוכן והפקודה `azd ai agent optimize` נמצאים ב **תצוגה מקדימה**
> (Microsoft Learn נבדק לאחרונה ב-10 בדצמבר 2026). מבחינתך פירוש הדבר הוא שהפקודות, הדגלים והפלט עשויים
> להשתנות בין גרסאות;
> [תנאי השימוש המשלימים עבור תצוגות מקדימות של Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> חלים, וייתכן שיהיה צורך לאפשר זאת עבור המינוי שלך (ב-Learn מופיעה שגיאת HTTP 400 עבור
> `optimize` בתור "המינוי אינו נמצא ברשימת ההיתרים"). הצמד את גרסאות הכלים שלך ועיין מחדש ב
> `azd ai agent optimize --help` לפני שתסתמך על דגל. כל הפעלה **קוראת למודלים שלך ול
> סוכן שלך**, ולכן כרוכה בחיובים.

> **מה אומת במאגר הזה.** הופעל בפועל ב-10 בדצמבר 2026 עם `azd` 1.40.2 ו-
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (דגלים ישירים, `gpt-5.1` עבור שני
> המודלים, 2 מועמדים), `status`, `status --candidate`, `list`, `download`, `apply`, וכן
> פריסה מחדש והפעלה של המועמד המנצח, ופקודות הניקוי (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **לא אומת בהפעלה בפועל:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ו `cancel` במשימה פעילה
> (ביטול של משימה שהסתיימה מחזיר שגיאה). בדיקות לא מקוונות בודקות את הפקודות, הדגלים וקובצי הדוגמה.

## יעדי הלמידה

בסוף השיעור תוכל:

- להסביר מה מיטוב הסוכן משנה (הוראות, תיאורי כלים, מודל) ומה הוא
  לעולם אינו משנה (את הקוד שלך, את לוגיקת הכלים או את סוגי הפרמטרים).
- להכין סוכן מתארח **שמוכן למיטוב** באמצעות `load_config()` ותיקיית `.agent_configs/baseline/` .
- לכתוב מערך נתונים קטן להערכה עם קריטריונים ברמת המשימה ולהריץ את הלולאה: קו בסיס, מערך נתונים,
  מעריך, יעד, מועמדים, מצב, החלה או פריסה, הורדה, ביטול ורישום.
- לקרוא את טבלת התוצאות ולהחליט אם השיפור בציון אמיתי.
- לבחור בין **מיטוב**, **עריכה עצמית של ההוראות** לבין **הרצת הערכה משיעור 3**.

---

## דרישות מקדימות

1. [Lesson 3](../lesson-3-agent-evals/README.md) (הערכות) ו-
   [Lesson 4](../lesson-4-agentdeployment/README.md) (פרסת סוכן מתארח מתוך קוד המקור).
2. פרויקט Microsoft Foundry באזור שבו
   [סוכנים מתארחים זמינים](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   מיטוב סוכנים מתארחים זמין בכל מקום שבו סוכנים מתארחים זמינים, למעט Norway East.
3. תפקידים: **Foundry User** בפרויקט (לצורך פריסה, הפעלה והרצת מיטובים). יצירת
   פרויקט או פריסת מודל דורשת (Owner, או Contributor יחד עם תפקיד להקצאת תפקידים).
4. פריסת **`gpt-5.1` מודל** בפרויקט. בשיעור הזה משתמשים בה עבור הסוכן, עבור *מודל ההערכה*
   (שמדרג תשובות) ועבור *מודל המיטוב* (שיוצר מועמדים). השתמש ב- `gpt-5.1` בשלושתם.
   בדוק את [לוח הזמנים להוצאה משימוש של מודלים](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   לפני שתתכנן על סמך מודל כלשהו.
5. כלים: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** ותוסף
   **`azure.ai.agents` 1.3.1** ההרחבה (`azd extension install azure.ai.agents`), Python 3.12 ומעלה.
6. **עלות.** בהפעלה אחת עם 8 משימות, מעריך אחד ו-2 מועמדים, הסוכן מוערך על
   (קו בסיס אחד ועוד 2 מועמדים) כפול 8 שורות, והשופט מדרג כל תשובה. נוסחת האומדן של Learn
   נמצאת ב [עלות מיטוב הסוכן ושימוש באסימונים](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   האומדן וגם הנתון בפורטל אינם מגבלת הוצאה. מחק את מה שיצרת (ראה
   [ניקוי](#clean-up)).

> **בטיחות תחילה.** במהלך הפעלה, המיטוב **קורא לכלים של הסוכן שלך בפועל**, באמצעות
> ההרשאות של הסוכן. לעולם אל תבצע מיטוב לסוכן שהכלים שלו כותבים, שולחים או מוחקים משהו ב
> מערכת אמיתית. הכלים בשיעור הזה רק קוראים נתונים בדיוניים בזיכרון.

---

## 1. מה המיטוב עושה (ומה הוא אינו עושה)

אתה מספק למיטוב **קו בסיס** (התצורה שהסוכן שלך טוען כעת), **מערך נתונים**
(משימות עם בדיקות), **מעריכים** (כיצד לדרג) ו **יעד**. ואז הוא חוזר בלולאה:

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
| **הוראות** (`instructions.md`) | את קוד Python, את המסגרת או את מתאם האירוח שלך |
| **תיאורי כלים** ואת תיאורי הפרמטרים (`tools.json`) | את לוגיקת הכלים, סוגי הפרמטרים, ערכי ברירת המחדל והשדות הנדרשים |
| **כישורים** (תיקיית `skills/` , לסוכנים מתארחים בלבד; לא נעשה בה שימוש בשיעור הזה) | את הנתונים, מקורות הידע או התשתית שלך |
| **מודל** (רק אם תספק לו פריסות אחרות לחיפוש `--target-model`) | את מערך הנתונים והמעריכים |

הסוכן שלך קורא ל `load_config()` בעת ההפעלה. כשאין הפעלה פעילה, מוחזר קו הבסיס; במהלך
הפעלה, השירות מפנה את *אותו קוד* אל מועמד, כך שלעולם אינך עורך קוד כדי לנסות מועמד.

### איזה סוג סוכן?

הסקירה הכללית של Learn אומרת ש **סוכני prompt** עוברים מיטוב דרך פורטל Foundry (בלשונית **מיטוב**
ו) סוכנים מתארחים **באמצעות Azure Developer CLI. השיעור הזה משתמש ב-CLI, ולכן היעד הוא** סוכן מתארח
קטן **מתארח**. סוכני prompt אינם דורשים שינוי בקוד, והפורטל מציג אומדן עלות
לפני השליחה; זו סיבה טובה לנסות בהמשך את הפורטל עבור סוכן prompt
([מדריך התחלה מהירה: מיטוב סוכן prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### למטב, לערוך ידנית או להעריך?

| מצב | השתמש ב |
| --- | --- |
| עדיין אינך יודע אם הסוכן טוב | הערכת [Lesson 3](../lesson-3-agent-evals/README.md) תחילה. מיטוב בלי קו בסיס שאפשר לסמוך עליו מבזבז כסף. |
| באג ברור אחד (טון שגוי, כלל חסר) | ערוך בעצמך את ההוראות. זה מהיר וחינמי. |
| חולשות קטנות רבות לאורך משימות, או רצון לנסות כמה ניסוחים מחדש ומודלים באופן הוגן | המיטוב: הוא בודק כל מועמד מול אותו מערך נתונים. |
| החולשה נמצאת בקוד הכלים, בנתונים או באחזור | תקן את הקוד או את הנתונים. המיטוב משנה רק את מה שהמודל קורא. |
| הסוכן כבר מקבל ציון כמעט מושלם | אין מה לשפר: Learn מתייחסת לשיפורים הקטנים מ-0.03 כאל "רעש". |

---

## 2. הדוגמה: סוכן קליטה חלש במכוון

`onboarding-agent/` הוא סוכן מתארח קטן של חברה בדיונית (Contoso). יש לו שלושה
כלים לקריאה בלבד (חיפוש עמיתים, מציאת מסלול למידה וקבלת רשימת בדיקה). קו הבסיס שלו חלש מבחינת
מטרה, כדי שלמיטוב יהיה מה לתקן:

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

מכיוון שהוראות קו הבסיס אומרות "עשר מילים או פחות", הסוכן אינו יכול להציג רשימת בדיקה או
להחזיר קוד פעיל, ולכן מידת השלמות ביחס לכל `ground_truth` נמוכה. זה הפער שהמיטוב מצמצם.

### מערך הנתונים

מערך נתונים הוא **JSONL**: משימה אחת בכל שורה, עם מזהה ייחודי `name`, `query`, וקריטריונים אופציונליים ברמת המשימה
`criteria` (כל אחד מהם הוא `name` בתוספת קריטריון ספציפי וניתן לבדיקה `instruction`). המעריכים שתבחר רצים על כל
משימה; הקריטריונים מוסיפים בדיקות לכל משימה.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

הגבל את המערך ל-3 עד 10 משימות במהלך הלמידה. כלול מקרי קצה (נושא לא מוכר, בקשה שאינה בתחום
הטיפול), כי שם ההוראות החלשות נכשלות.

---

## 3. התנסות מעשית

הרץ הכול מתוך `lesson-9-agent-optimizer`. השתמש ב **שם סוכן חדש וייחודי**. סוכני Foundry
ייחודיים לפי שם בתוך פרויקט, ולכן שימוש חוזר בשם יוצר גרסה חדשה של אותו סוכן.

### שלב 1. צור את פרויקט azd ופרוס את קו הבסיס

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

*תצפית: תשובות קו הבסיס תמציתיות, בנות עשר מילים או פחות.*

> אם `init` אומר שאינך מחובר או מנסה לשכפל תבנית מ-GitHub, הרץ אותו בתוך
> מאגר git (שכפול המאגר של הקורס הזה) ונסה שוב; עם `--debug` הפעולה הצליחה אצלנו כאשר
> הקריאה הרגילה לא הצליחה. זו הייתה בעיית התחברות לסירוגין בסביבה שלנו, ולא התנהגות מתועדת.

### שלב 2. הרץ את המיטוב

בצורה הפשוטה ביותר, מעבירים את מערך הנתונים ואת המעריכים ישירות. `builtin.task_adherence` שופט
אם הסוכן ביצע את המבוקש; `builtin.response_completeness` משווה כל תשובה ל
קריטריונים של השורה, `ground_truth`וזה מה שחושף את קו הבסיס התמציתי מדי.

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
| `--evaluator` | מעריך מובנה או מותאם אישית. חזור על הדגל כדי להוסיף עוד. |
| `--eval-model` | המודל ש **מדרג** תשובות. |
| `--optimize-model` | המודל ש **יוצר** מועמדים (`gpt-5.1` בקורס הזה). נדרש. |
| `--goal` | `improve_quality` (ברירת המחדל) או `reduce_cost`. |
| `--max-candidates` | מספר המועמדים ליצירה. לפי Learn, 2 אורכים כ-5 עד 10 דקות; ברירת המחדל היא 5. |
| `--target-model` | פריסות אחרות לחיפוש כמודל המשרת. השתמש בו יחד עם `--goal reduce_cost`. מודל הזהה למודל הנוכחי של הסוכן מושמט. |
| `--no-wait` | שלח והחזר את מזהה הפעולה במקום להמתין. |

> `azd` 1.40.2 עם `azure.ai.agents` 1.3.1 **דוחה את סוכן legacy `eval.yaml`**. אם ה
> הערות הישנות שלך מזכירות אותו, צור הערכה באמצעות `azd ai eval init` (ראה
> [יצירת מערך נתונים להערכה ומעריכים](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> והעבר `--eval <name>`, או השתמש ב `--config` עם קובץ בקשת מיטוב.

### שלב 3. עקוב אחר ההפעלה

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

הפעלה של 2 מועמדים מול 8 משימות אורכת בערך 8 עד 16 דקות. מועמד עשוי להציג `-`
אם החיפוש נעצר לפני השלמת האימות; ההפעלה עדיין מצליחה.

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
`azd ai agent optimize deploy --candidate <candidate-id>` יוצר את הגרסה ישירות דרך ה
API בלי לגעת בקבצים שלך. Learn ממליצה על `apply` ואז `deploy` לכל דבר מעבר ל
בדיקה, משום שאז אפשר לבדוק את השינוי ולעקוב אחריו בבקרת המקור.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### שלב 6. השווה בין קו הבסיס לגרסה שעברה מיטוב

הפעל שוב את אותה השאלה והשווה לתוצאה שבשלב 1.

### שלב 7. נהל הפעלות

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` פועל רק בזמן שמשימה נמצאת בתור או בעיצומה. `download` מאחזר קובץ שמועמד
מציין (לדוגמה, דוח ניתוח מעקב); קבל את הנתיבים מתוך
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. קריאת התוצאות

הפעלה אמיתית מהאימות (8 משימות, 2 מעריכים, `--max-candidates 2`, כ-16 דקות):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

כך יש לקרוא את התוצאות:

- הציון הוא ציון משוקלל בין 0.0 ל־1.0. Learn מתייחס לשיפורים מתחת ל־0.03 כרעש. השיפור הזה
  (+0.28) גדול, אבל הוא מבוסס על **8 משימות**, לכן התייחסו אליו כאות, לא כהוכחה.
- **עלות למשימה** חשובה. העלות של המנצח למשימה גבוהה בערך פי 2.7 מזו של קו הבסיס.
- **בדקו את ההבדלים לפני הפריסה.** ההוראות הזוכות גדלו משורה אחת לכ־66 שורות
  וכוללות שמות ותשובות מצוטטים שנלקחו ממערך הנתונים. זו **התאמת יתר למערך הבדיקה שלכם**.
  בדקו מחדש את הסוכן שהוחלו עליו השינויים במשימות שהמיטוב לא ראה מעולם (קובץ שהוחזק בצד, או הערכה של Lesson 3
  הערכה) לפני הפריסה.
- אם כל המועמדים מקבלים ציון נמוך מקו הבסיס, אל תפרסו אותם. זו תוצאה תקפה.
- כאשר קו הבסיס כבר מקבל ציון 1.0, התהליך נעצר מוקדם ("כל המועמדים כבר משיגים
  ציונים מושלמים"). שתי הרצות אימות הראו זאת: קו בסיס שכבר עומד בדרישות השופט
  לא משאיר לממטב דבר לשפר, ולכן יש להקשות את מערך הנתונים או לוותר על המיטוב.

ממצאים מעשיים מתהליך האימות:

- `builtin.task_adherence` לבדו קיבל קו בסיס תמציתי ציון 1.0, כי הסוכן אכן פעל לפי ההוראה
  שלו. הוספת `builtin.response_completeness` יחד עם `ground_truth` לכל שורה היא ש
  חשפה את החולשה. בחרו מעריכים שמודדים את הדבר שאתם רוצים לשפר.
- בתוצאות שהורדו לכל משימה, נימוקי השופט לא ציינו את ה
  `criteria`, לכן אל תסתמכו עליהם בלבד; השתמשו ב `ground_truth` ובמעריכים.
- המועמד שכלל כלים בלבד קיבל באחת ההרצות ציון נמוך מקו הבסיס. מועמדים עלולים להיות גרועים יותר.
- `apply` כותב `.agent_configs/<candidate>/`, תיקיית `baseline_opt_<job>` גיבוי, ומגדיר את
  `OPTIMIZATION_CANDIDATE_ID` תחת השירות `env` ב `azure.yaml`, וכך
  `load_config()` בוחר את המועמד לאחר `azd deploy <service-name>`.
- ה־CLI משכתב את `metadata.yaml` באמצעות המפתח `tool_file` (יחיד).
- `azd ai agent init` כתב את נקודת הקצה של הפרויקט שלכם לתוך `azure.yaml`; אל תכללו את הקובץ הזה בבקרת המקור.

---

## ניקוי

הרצות הממטב משאירות משאבים בפרויקט שלכם. מחקו אותם כשתסיימו:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

הריצו אותו מתיקיית פרויקט azd. `<service-name>` הוא המפתח תחת `services:` בתוך `azure.yaml`,
שעשוי להיות שונה מזה של הסוכן שנפרס `name:`. azd דוחה שם סוכן שאינו גם שם
של שירות. השאירו את `--force` אחרי הפעלת הסוכן: בלעדיו השירות עלול להשיב
HTTP 409, כי הפעלות פעילות מונעות את המחיקה.

הסוכן אינו הדבר היחיד שנוצר. כל משימה גם רושמת **הערכה**
(`agent_optimization_eval_...`), אחד `opt-inline-...` **מערך נתונים**, ואחד `eval-data-<timestamp>`
מערך נתונים לכל הרצת הערכה. באימות של השיעור הזה, שלוש משימות הותירו 3 הערכות ו־
43 מערכי נתונים (40 הרצות הערכה). פקודות ההערכה מגיעות מההרחבה `azure.ai.evaluations`
ופקודות מערכי הנתונים מההרחבה הנפרדת `azure.ai.dataset` . שתיהן
**בגרסת בטא**, וה `microsoft.foundry` חבילה אינה כוללת אף אחת מהן. התקינו אותן, ואז מחקו את
המשאבים שנותרו מתיקיית פרויקט azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

מחיקת הערכה מסירה את ההרצות שלה, אך לא את מערכי הנתונים שלה, לכן מחקו את שניהם. הקידומת `eval-data-`
משמשת גם למערכי נתונים שהותירו אחריהם זרימות עבודה אחרות, למשל ב `azd ai eval` זרימות עבודה אחרות, לדוגמה ב
[שיעור 13](../lesson-13-agent-cicd/README.md), לכן פתחו מערך נתונים ובדקו את השורות שלו ואת מועד היצירה
לפני מחיקה לפי קידומת. אין פקודת `optimize delete` בגרסה 1.3.1, לכן המשימות נשארות ב
`optimize list` ההיסטוריה.

---

## פתרון בעיות

| תסמין | סיבה אפשרית | תיקון |
| --- | --- | --- |
| `optimize` מחזיר HTTP 400 | המינוי אינו מורשה להשתמש בגרסת התצוגה המקדימה | בקשו מאיש הקשר שלכם ב־Microsoft גישה (Learn). |
| `legacy optimization/eval configuration is not supported` | סוכן מדור קודם `eval.yaml` או קובץ `--config` עם מפתח עליון `agent` בקובץ | השתמשו בדגלים, `--eval`או בקובץ בקשת מיטוב עדכני. |
| `a dataset is required` / `at least one evaluator is required` | חסר `--dataset` או `--evaluator` | העבירו את שניהם. |
| `optimization_model ... required` | אין `--optimize-model` | העבירו מודל שנפרס `gpt-5.1` . |
| לא נמצאה תצורה בעת ההפעלה | `.agent_configs/baseline` אינו פרוס | השאירו את התיקייה לצד `main.py` ולא בתוך `.agentignore`. |
| המשימה תקועה | בעיה בשירות | `azd ai agent optimize cancel <operation-id>` ונסו שוב. |
| HTTP 429 | מכסת מודל משותפת | המתינו ונסו שוב; השתמשו בפחות שורות ומועמדים. |

---

## מקורות

- [מהו ממטב הסוכנים?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [הכינו את הסוכן שלכם למיטוב](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [מטבו הוראות, כישורים, כלים ומודלים של סוכנים](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [צרו מערך נתונים להערכה ומעריכים](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [עלות הממטב לסוכנים ושימוש באסימונים](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [מדריך להתחלה מהירה: מיטוב סוכן מתארח](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## השלבים הבאים

- חזרה אל [שיעור 3: הערכות סוכנים](../lesson-3-agent-evals/README.md) כדי לבנות מעריכים טובים יותר.
- המשיכו אל [שיעור 12: ניטור בסביבת ייצור](../lesson-12-production-monitoring/README.md) כדי לעקוב אחר הסוכן שעבר מיטוב בסביבת הייצור.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->