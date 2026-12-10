# AGENTS.md

הנחיות לסוכני תכנות מבוססי בינה מלאכותית (ולתורמים אנושיים) העובדים במאגר זה. אם אתם
סוכנים אוטומטיים המבצעים כאן שינויים, קראו תחילה את הקובץ הזה ופעלו לפיו.

## מהו המאגר הזה

**בניית סוכני בינה מלאכותית מאפס ועד לייצור** הוא קורס לימוד של Microsoft. הוא מלמד מפתחים
לתכנן, לבנות, להעריך, לפרוס ולהפעיל סוכני בינה מלאכותית על גבי **Microsoft Foundry** באמצעות
**Microsoft Agent Framework (MAF)**. התוכן מאורגן כרצף שיעורים, שכל אחד מהם כולל
`README.md` ודוגמאות Python הניתנות להרצה.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

מסמכים בספריית השורש: `README.md` (התחילו כאן), `MIGRATION-GUIDE.md` (פרטי המעבר בין גרסאות ה-SDK), `CHANGELOG.md`.

## כללי זהב

1. **לעולם אין לבצע commit של סודות.** רק קובצי `*.env.example` נמצאים במעקב; קובצי `.env` אמיתיים
   מוחרגים מ-Git. אין לקודד באופן קשיח נקודות קצה, מפתחות, אסימונים או מחרוזות חיבור בדוגמאות או בתיעוד.
2. **אין לגעת ב- `translations/` או ב- `translated_images/`.** אלה נוצרים אוטומטית על ידי
   GitHub Action לתרגום. לעולם אין לערוך אותם ידנית; יש לבצע שינויים במקור רק בקובצי השיעורים
   שברמה העליונה.
3. **אין להשתמש במודלים שהוצאו משימוש.** השתמשו ב- **`gpt-5.1`** לצ'אט/להערכה וב- **`gpt-5-codex`** לקידוד.
   אין **בשום אופן** להוסיף את `gpt-4o`, `gpt-4.1`, או כל מודל שהוצא משימוש, ואין להשתמש ב- *GitHub Models*
   (יוצא משימוש ב-30 ביולי 2026) — כל המודלים מוגשים דרך Microsoft Foundry.
4. **השתמשו בממשקי ה-SDK העדכניים.** הדוגמאות מיועדות ל- `agent-framework` (המקובע ב- `requirements.txt`)
   עם `FoundryChatClient` ועם **Responses API**. אין להחזיר את דפוסי השימוש הישנים של
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` .
5. **הקפידו על מינוח עדכני**: *Microsoft Foundry* (לא "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## הגדרה

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

דרישות: **Python 3.12+**, ‏ **Azure CLI**, וגישה לפרויקט **Microsoft Foundry** ‏
שנפרס בו מודל מסדרת GPT-5. קובץ ה-README של כל שיעור מפרט את דרישות הקדם ואת משתני הסביבה
הנדרשים לו (ראו את `.env.example` ברמת השיעור, אם קיים).

## הרצת דוגמאות

רוב הדוגמאות בשיעור 2 מפעילות **DevUI** מקומי בפורט ייעודי (למשל 8090–8096); שרת A2A
בשיעור 7 מאזין בפורט 9000. בדקו את מחרוזת התיעוד/קובץ ה-README של כל דוגמה כדי למצוא את הפקודה המדויקת
ואת הפורט. מכיוון שהדוגמאות פונות לנקודות קצה פעילות של Foundry, הן דורשות `.env` ו- `az login`.

## אימות שינויים

אין חבילת בדיקות יחידה; האימות כולל בדיקות סטטיות ובדיקות חיות:

- **בדיקה סטטית (חייבת לעבור לפני ביצוע commit):** יש להדר כל דוגמה לקוד בתים.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  ב-Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **קישורי Markdown:** משימת ה-CI `static` מריצה את `markdown-link-check`
  (הגדרות: `.github/workflows/markdown-link-check-config.json`). ודאו שכל קישור חיצוני חדש
  נפתח בהצלחה (HTTP 200).
- **בדיקת עשן:** `.github/workflows/smoke-test-hosted-agent.yml` מריץ את פעולת AI Smoke Test
  מול סוכן מתארח שנפרס (`workflow_dispatch`, OIDC). הרצות חיות של סוכנים דורשות גישה ל-Azure.

ה-CI (`static` משימה) מגלה אוטומטית קובצי `.py` , כך שדוגמאות חדשות נכללות ללא צורך בעריכת
. אין לבצע commit של קוד שנכשל ב- `py_compile`.

## מוסכמות commit

- כתבו commits ממוקדים עם הודעות ברורות בלשון ציווי.
- כללו שורת co-author ב-commits שנוצרו בסיוע סוכן:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
אין לבצע commit של מטמונים שנוצרו, סביבות וירטואליות או קובצי `.env` ‏ (כולם מוחרגים מ-Git).

## היכן לבצע שינויים ספציפיים

| שינוי | מיקום |
|--------|----------|
| תוכן הקורס / טקסט השיעור | `lesson-*/README.md` (המקור בלבד — לעולם לא `translations/`) |
| קוד הניתן להרצה | `lesson-*/**.py`, `setup_vector_store.py` |
| תלויות | `requirements.txt` (יש להשאיר את הגרסאות מקובעות) |
| תיעוד משתני סביבה | `.env.example`, ברמת השיעור `.env.example` |
| CI / בדיקה סטטית | `.github/workflows/` |
| יכולות הקורס לעוזרי בינה מלאכותית | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->