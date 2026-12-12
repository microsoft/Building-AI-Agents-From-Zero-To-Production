# AGENTS.md

הנחיות לסוכני קידוד מבוססי AI (ולתורמים אנושיים) העובדים במאגר הזה&#46; אם אתה
סוכן אוטומטי שעורך שינויים כאן, קרא תחילה את הקובץ הזה ופעל לפיו&#46;

## מה יש במאגר הזה

**בניית סוכני AI מאפס ועד הפקה** הוא קורס לימוד של Microsoft&#46; הוא מלמד מפתחים
לתכנן, לבנות, להעריך, לפרוס ולהפעיל סוכני AI באמצעות **Microsoft Foundry** תוך שימוש ב
**Microsoft Agent Framework (MAF)**. התוכן מאורגן כרצף של שיעורים, ולכל אחד מהם יש
`README.md` ודוגמאות Python שאפשר להריץ&#46;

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

מסמכי השורש&#58; `README.md` (התחילו כאן), `MIGRATION-GUIDE.md` (פרטי הגירת SDK), `CHANGELOG.md`.

## כללי זהב

1. **לעולם אל תבצע commit של סודות.** רק `*.env.example` קבצים נמצאים במעקב; קובצי `.env` האמיתיים אינם
   נכללים במעקב של git&#46; אל תקודד ישירות נקודות קצה, מפתחות, אסימונים או מחרוזות חיבור בדוגמאות או במסמכים&#46;
2. **אל תיגע ב `translations/` או ב `translated_images/`.** אלה נוצרים אוטומטית באמצעות
   פעולת GitHub לתרגום&#46; לעולם אל תערוך אותם ידנית; בצע שינויים במקור רק בקובצי השיעורים שברמה העליונה&#46;
   קובצי
3. **אין להשתמש במודלים שהוצאו משימוש.** השתמש ב **`gpt-5.1`** לצ&#39;אט,/להערכה וב **`gpt-5-codex`** לקידוד&#46;
   אל **נא** להוסיף `gpt-4o`, `gpt-4.1`, או בכל מודל שהוצא משימוש, ואל תשתמש ב *GitHub Models*
   (הוצא משימוש ב־30 ביולי 2026) — כל המודלים מוגשים דרך Microsoft Foundry&#46; מודלים יוצאים משימוש לפי
   [לוח הזמנים שפורסם ב&#45;Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   נכון ל־10 בדצמבר 2026, `gpt-5-codex` יוצא משימוש ב־17 במרץ 2027 ו `gpt-5.1` ב־13 ביולי 2027&#46; הריצה השבועית
   `check_model_lifecycle.py` מציגה אזהרה 180 יום מראש ונכשלת 60 יום מראש&#46; כשזה קורה, פרוס את
   החלופה, שנה יחד את ברירות המחדל, `.env.example` הקבצים, `azure.yaml` והמסמכים, וחזור על
   בדיקות הפעולה של השיעורים לפני המיזוג&#46;
4. **השתמש בממשק ה&#45;SDK העדכני.** הדוגמאות מיועדות לחבילות הרכיבים של Agent Framework, שהגרסאות שלהן נעולות ב `requirements.txt`
   עם `FoundryChatClient` ה **Responses API**. אל תחזיר את דפוסי
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` השימוש הישנים&#46;
5. **שמור על מינוח עדכני**: *Microsoft Foundry* (ולא &#34;Azure AI Foundry&#34;), *Microsoft Agent
   Framework*, *סוכנים מתארחים*, *מארחי יכולות*, *Microsoft Toolbox*, *MCP / MCP מתארח*, *A2A*,
   *סוכן מתארח באשכול AKS משלך (BYO AKS, תצוגה מקדימה)*.

## הגדרה

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

דרישות&#58; **Python 3.12+**, ה **Azure CLI**, וגישה ל **פרויקט של Microsoft Foundry** עם מודל מסדרת GPT&#45;5 שפרוס בו&#46; קובץ ה&#45;README של כל שיעור מפרט את דרישות הקדם ואת משתני הסביבה
שהוא דורש
שהוא זקוק להם (ראו את הקובץ ברמת השיעור `.env.example` אם קיים).

## הרצת דוגמאות

רוב הדוגמאות בשיעור 2 מפעילות ממשק מקומי של **DevUI** ביציאה ייעודית (לדוגמה, 8090–8096); השרת של A2A
בשיעור 7 מאזין ביציאה 9000&#46; בדוק בתיעוד המחרוזת של כל דוגמה/או בקובץ README את הפקודה והיציאה המדויקות
ומספר היציאה&#46; מכיוון שהדוגמאות פונות לנקודות קצה פעילות של Foundry, דרוש להן `.env` תקף וכן `az login`.

## אימות שינויים

השתמש ב [פקודות האימות שבקובץ README](./README.md#validate-the-samples).
הרץ כל חבילת בדיקות חוזה של Python בסביבה שלה `requirements.txt`.

- **בדיקה סטטית (חייבת לעבור לפני ביצוע commit):** הדר את כל הדוגמאות ב&#45;byte&#45;compile&#46;
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  ב&#45;Windows PowerShell&#58;
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **קישורי Markdown:** CI בודק את כל קובצי Markdown שבמקור באמצעות lychee&#46; בדוק עוגנים מקומיים ללא חיבור לרשת
  וקישורים ציבוריים באמצעות `.github/lychee.toml`.
- **בדיקות חוזה ללא חיבור לרשת:** `tests/test_repository_contracts.py` גורמות לכישלון הבנייה כאשר azd
  `azure.yaml` מפנה לפרויקט, לנקודת כניסה או לקובץ Dockerfile חסרים, קורא משתנה שלא מתועד בשום README או
  `.env.example` כשחבילת בדיקות חסרה במטריצת CI&#46; הבדיקות סורקות גם את קובצי המקור בחיפוש אחר
  מודלים שהוצאו משימוש, לקוחות מדור קודם, נקודות קצה של GitHub Models ומזהים חיים או סודות&#46; ההודעות שלהן
  מציינות את הקובץ ואת הכלל, אך לעולם לא את הערך שנמצא&#46;
- **הגדרות azd ופקודות מתועדות:** ה `manifests` משימת CI מתקינה את הרחבות azd המפורטות
  ב `.github/azd-extensions.txt`, מריצה את `azd ai agent doctor --local-only` בכל `azure.yaml` שהיא
  מוצאת, ומריצה את `python .github/scripts/check_azd_docs.py`, שבודק דוגמאות Markdown ואת
  חסימות GitHub Actions `run:` עבור `azd` פקודות, פקודות משנה ודגלים שחסרים ב&#45;CLI המותקן&#46; בקשות משיכה משתמשות בגרסאות הנעולות של azd ושל
  ההרחבות; גם התזמון השבועי מריץ את הגרסה העדכנית ביותר
  כך ששינוי במעלה הזרם מתגלה שם לפני שהוא מגיע ללומדים&#46; הוסף את (`azd ext install
  microsoft.foundry`)בשורה שלפני בלוק קוד כדי להחריג דוגמה מכוונת של פקודה שהוצאה משימוש&#46;
  `docs-check: skip` באופן מקומי, התקן את אותן הרחבות ואז הרץ את הסקריפט משורש המאגר&#46;
  מחזור החיים של מודלים
- **בתזמון השבועי ובהרצות ידניות:** לא בבקשות משיכה, מכיוון שהיא קוראת את (Microsoft Learn
  מוצאת את כל שמות המודלים שמופיעים בקובצי), `python .github/scripts/check_model_lifecycle.py` המקור ומשווה אותם ללוח הזמנים של Learn להוצאת מודלים משימוש&#46; היא מציגה אזהרה 180 יום לפני ההוצאה משימוש ונכשלת
  60 יום לפני כן, או לאחר שמודל הוצא משימוש&#46; מודלים שהקורס אוסר אינם נכללים בבדיקה&#46;
  בדיקת עשן
- **יכולה להפעיל פריסה קיימת של:** `.github/workflows/smoke-test-hosted-agent.yml` הנחיית ברירת המחדל, או סביבת הרצה מנוהלת
  מתארחת ב (`workflow_dispatch` עם OIDC `main`אין צורך באישורי Azure או בפריסות לצורך בדיקות בקשות המשיכה&#46; השיעור על אירוח ב&#45;AKS).
  שיעור 8
  (נבדק באופן לא מקוון בלבד&#58; באמצעות בדיקות יחידה ו) CI מגלה אוטומטית `azd ai agent doctor --local-only`.

קבצים ו `.py` הגדרות, כך שדוגמאות חדשות נכללות בבדיקות בלי לערוך את `azure.yaml` תהליך העבודה&#46; לחבילת בדיקות חדשה
בתיקייה (לצד תיקיית `tests/` נדרשת רשומה אחת ב `requirements.txt`) המטריצה; בדיקת החוזה נכשלת עד להוספתה&#46; אל תבצע commit של קוד שנכשל ב
`python-samples` מוסכמות לביצוע commit
`py_compile`.

## כתוב commits ממוקדים עם הודעות ברורות המנוסחות כפקודות&#46;

- הוסף שורת co&#45;author ל&#45;commits שנוצרו בסיוע סוכן&#58;
- &#45; אל תבצע commit של מטמונים שנוצרו, סביבות וירטואליות או
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
קובצי `.env` שכולם מוחרגים על ידי git (היכן לבצע שינויים מסוימים).

## שינוי

| מיקום | תוכן הקורס |
|--------|----------|
| טקסט השיעורים / רק במקור — לעולם לא בקובצי | `lesson-*/README.md` (קוד שניתן להריץ `translations/`) |
| תלויות | `lesson-*/**.py`, `setup_vector_store.py` |
| קובצי | `requirements.txt` יש לנעול את הגרסאות (&#46; Dependabot פותח בקשות עדכון מקובצות מדי שבוע; מזג אותן רק לאחר שתהליך האימות של הקורס עובר)תיעוד משתני סביבה |
| , ברמת השיעור | `.env.example`CI `.env.example` |
| בדיקה סטטית / מיומנויות הקורס לעוזרי AI | `.github/workflows/` |
| יכולות הקורס לעוזרי AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->