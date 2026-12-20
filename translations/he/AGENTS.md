# AGENTS.md

הנחיות לסוכני קידוד מבוססי בינה מלאכותית (ולתורמים אנושיים) העובדים במאגר זה. אם אתה
סוכן אוטומטי שעורך שינויים כאן, קרא תחילה את הקובץ הזה ופעל לפי ההנחיות שבו.

## מהו המאגר הזה

**בניית סוכני בינה מלאכותית מאפס ועד לייצור** הוא קורס לימודי של Microsoft. הקורס מלמד מפתחים
לתכנן, לבנות, להעריך, לפרוס ולהפעיל סוכני בינה מלאכותית באמצעות **Microsoft Foundry** תוך שימוש ב
**Microsoft Agent Framework (MAF)**. התוכן מאורגן כרצף של שיעורים, שכל אחד מהם כולל
`README.md` ודוגמאות Python שניתן להריץ.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

מסמכי הבסיס: `README.md` (התחילו כאן), `MIGRATION-GUIDE.md` (פרטים על העברת ה-SDK), `CHANGELOG.md`.

## כללי זהב

1. **לעולם אל תעלה סודות למאגר.** רק קובצי `*.env.example` נמצאים במעקב; קובצי `.env` אמיתיים מוחרגים באמצעות
   git. אל תקבע בקוד נקודות קצה, מפתחות, אסימונים או מחרוזות חיבור בדוגמאות או במסמכים.
2. **אל תיגע ב `translations/` או ב `translated_images/`.** אלה נוצרים אוטומטית באמצעות פעולת GitHub
   לתרגום. לעולם אל תערוך אותם ידנית; בצע שינויים במקור רק בקובצי
   השיעורים שברמה העליונה.
3. **אין להשתמש במודלים שהוצאו משימוש.** השתמש ב **`gpt-5.1`** לצ'אט, ב/להערכה וב **`gpt-5-codex`** לקידוד.
   אל **ת** שלב `gpt-4o`, `gpt-4.1`, או מודל אחר שהוצא משימוש, ואל תשתמש ב *GitHub Models*
   (שהוצא משימוש ב-30 ביולי 2026) — כל המודלים מסופקים דרך Microsoft Foundry. מודלים יוצאים משימוש בהתאם ל
   [לוח הזמנים שפורסם ב-Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   נכון ל-10 בדצמבר 2026, `gpt-5-codex` יוצא משימוש ב-17 במרץ 2027 ו `gpt-5.1` ב-13 ביולי 2027. הרצה שבועית של
   `check_model_lifecycle.py` מזהירה 180 יום מראש ונכשלת 60 יום מראש. כשזה קורה, פרוס את
   התחליף, שנה יחד את ברירות המחדל, `.env.example` הקבצים `azure.yaml` והמסמכים, וחזור על
   בדיקות הפעולה החיה של השיעורים לפני המיזוג.
4. **השתמש בממשק ה-SDK העדכני.** הדוגמאות מיועדות לחבילות הרכיבים של Agent Framework, שהגרסאות שלהן נעולות ב `requirements.txt`
   עם `FoundryChatClient` וב **Responses API**. אל תחזיר לשימוש את הדפוסים הישנים של
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` .
5. **שמור על מינוח עדכני**: *Microsoft Foundry* (ולא „Azure AI Foundry”), *Microsoft Agent
   Framework*, *סוכנים מתארחים*, *מארחי יכולות*, *Microsoft Toolbox*, *MCP / MCP מתארח*, *A2A*,
   *סוכן מתארח באשכול AKS משלך (הביאו אשכול AKS משלכם, תצוגה מקדימה)*.

## הגדרה

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

דרישות: **Python 3.12+**, ה **Azure CLI**, וגישה ל **Microsoft Foundry** פרויקט
עם מודל מסדרת GPT-5 שנפרס. קובץ README של כל שיעור מפרט את הדרישות המוקדמות שלו ואת משתני הסביבה
הנחוצים לו (עיינו ב `.env.example` של השיעור, אם קיים).

## הפעלת דוגמאות

רוב הדוגמאות של שיעור 2 מפעילות ממשק **DevUI** מקומי ביציאה ייעודית (לדוגמה, 8090–8096); שרת ה-A2A
בשיעור 7 מאזין ביציאה 9000. בדקו את מחרוזת התיעוד/וקובץ README של כל דוגמה כדי למצוא את הפקודה המדויקת ואת היציאה
ומספר היציאה. מכיוון שהדוגמאות קוראות לנקודות קצה פעילות של Foundry, הן זקוקות ל `.env` תקין ול `az login`.

## אימות שינויים

השתמש ב [פקודות האימות שבקובץ README](./README.md#validate-the-samples).
הרץ כל חבילת בדיקות חוזה של Python בסביבה המתאימה לה `requirements.txt`.

- **שער סטטי (חייב לעבור לפני ביצוע commit):** הידור כל הדוגמאות לבייט-קוד.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  ב-Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **קישורי Markdown:** CI בודק את כל קובצי Markdown שבמקור באמצעות lychee. בדוק עוגנים מקומיים במצב לא מקוון
  וקישורים ציבוריים באמצעות `.github/lychee.toml`.
- **בדיקות חוזה לא מקוונות:** `tests/test_repository_contracts.py` הבנייה נכשלת כאשר הגדרה של azd
  `azure.yaml` מפנה לפרויקט, לנקודת כניסה או לקובץ Dockerfile חסרים, קוראת משתנה שאינו מתועד בקובץ README או ב
  `.env.example` המסמכים, או כשחבילת בדיקות חסרה במטריצת CI. הבדיקות גם סורקות את המקורות לאיתור
  מודלים שיצאו משימוש, לקוחות מדור קודם, נקודות קצה של GitHub Models ומזהים פעילים או סודות. הודעות
  הבדיקה מציינות את שם הקובץ ואת הכלל, ולעולם לא את הערך שהתאים.
- **הגדרות azd ופקודות מתועדות:** ה `manifests` משימת CI מתקינה את הרחבות azd המפורטות
  ב `.github/azd-extensions.txt`, מריצה את `azd ai agent doctor --local-only` בכל אחד מ `azure.yaml` שהיא
  מאתרת, ומריצה את `python .github/scripts/check_azd_docs.py`, שבודק דוגמאות Markdown ואת
  חסימות של GitHub Actions `run:` עבור `azd` פקודות, פקודות משנה ודגלים שאינם קיימים בגרסת ה-CLI המותקנת. בקשות משיכה משתמשות בגרסאות הנעולות של azd ושל
  ההרחבות; גם התזמון השבועי מריץ את הגרסה העדכנית ביותר
  של ההפצה (`azd ext install
  microsoft.foundry`), כך ששינוי במקור במעלה הזרם מתגלה שם לפני שהוא מגיע ללומדים. הוסף
  `docs-check: skip` בשורה שלפני בלוק קוד כדי להחריג דוגמה מכוונת של פקודה שיצאה משימוש.
  באופן מקומי, התקן את אותן הרחבות ואז הרץ את הסקריפט משורש המאגר.
- **מחזור החיים של מודלים:** בהרצות לפי התזמון השבועי ובהרצות ידניות (אך לא בבקשות משיכה, מכיוון שהיא קוראת את
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ומאתרת כל שם מודל שמופיע ב
  מקורות ומשווה אותו ללוח הזמנים של Learn להוצאת מודלים משימוש. הבדיקה מזהירה 180 יום לפני ההוצאה משימוש ונכשלת
  60 יום לפני כן, או לאחר שהמודל יוצא משימוש. מתעלמים ממודלים שהקורס אוסר להשתמש בהם.
- **בדיקת עשן:** `.github/workflows/smoke-test-hosted-agent.yml` יכולה להפעיל פריסה קיימת של
  הנחיית ברירת מחדל או סביבת בדיקה מנוהלת (`workflow_dispatch` ב `main`, באמצעות OIDC).
  בדיקות בקשות המשיכה אינן דורשות פריסות או אישורי Azure. שיעור האירוח ב-AKS
  (שיעור 8) נבדק במצב לא מקוון בלבד: באמצעות בדיקות יחידה ו `azd ai agent doctor --local-only`.

CI מגלה אוטומטית קובצי `.py` ו `azure.yaml` הגדרות, כך שדוגמאות חדשות נכללות בבדיקות בלי לערוך את
תהליך העבודה. חבילת בדיקות חדשה (דורשת `tests/` תיקייה `requirements.txt`) לצד תיקייה של
`python-samples` רישום אחד במטריצה; בדיקת החוזה נכשלת עד שמוסיפים אותו. אל תבצע commit לקוד שנכשל ב
`py_compile`.

## מוסכמות commit

- צור commits ממוקדים עם הודעות ברורות המנוסחות כפקודות.
- כלול את שורת הקרדיט למחבר-השותף בביצועי commit שנעזרו בסוכן:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- אל תבצע commit למטמונים שנוצרו אוטומטית, לסביבות וירטואליות או ל `.env` קובצי (המוחרגים כולם באמצעות git).

## היכן לבצע שינויים מסוימים

| השינוי | המיקום |
|--------|----------|
| תוכן הקורס / טקסט השיעור | `lesson-*/README.md` (מקור בלבד — לעולם לא `translations/`) |
| קוד שניתן להריץ | `lesson-*/**.py`, `setup_vector_store.py` |
| תלויות | `requirements.txt` קובצי (יש לנעול את הגרסאות). Dependabot פותח עדכונים שבועיים מקובצים; מזג אותם רק כאשר תהליך האימות של הקורס עובר |
| תיעוד משתני סביבה | `.env.example`, ברמת השיעור `.env.example` |
| CI / שער סטטי | `.github/workflows/` |
| כישורי הקורס לעוזרי בינה מלאכותית | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->