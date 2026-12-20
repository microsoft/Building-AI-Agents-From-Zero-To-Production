# שיעור 2: פיתוח סוכנים

בשיעור 1 מיפיתם שאלות קליטה לכלים. כאן תגדירו את הסוכן המקומי הראשון שלכם, תאמתו תשובה מול ספריית העובדים ותראו כיצד מתאם מעביר בקשה למומחה.

## כלים והוראות התקנה

### Microsoft Foundry

הדוגמאות פועלות בתהליך Python שלכם ומשתמשות ב [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) להסקת מודלים ולהפעלת כלים מתארחים. פתיחת DevUI שלהם אינה פורסה סוכן. שליחת הודעות ואחסון קבצים עשויים להיות כרוכים בתשלום.

### מודלים של OpenAI

דוגמאות הקוד של הסוכנים בקורס זה מוגדרות להשתמש במודלים של OpenAI דרך [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

פעלו לפי ההוראות [להגדרת משאבי Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) כדי לפרוס את `gpt-5.1` לצ'אט. עבור בקשות קידוד, פרסו גם את `gpt-5-codex` באותו פרויקט. רשמו את **שמות הפריסה**, שאינם חייבים להיות זהים לשמות המודלים.

### Microsoft Agent Framework

כפי שצוין קודם, נשתמש ב [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) כדי ליצור ולתזמר את סוכני ה-AI שלנו.

מתיקיית השורש של המאגר, צרו סביבה וירטואלית עם **Python 3.12 ואילך** והפעילו אותה. לאחר מכן התקינו את חבילות הקורס בגרסאות הנעולות:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### אימות באמצעות Azure

הסוכנים מבצעים אימות מול Microsoft Foundry באמצעות פרטי הכניסה שלכם ל-Azure CLI
(`AzureCliCredential`)לכן עליכם להיכנס לפני הרצת דוגמה כלשהי:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

ודאו שלחשבון שלכם יש את התפקיד **Foundry User** בפרויקט Foundry, כדי שיוכל לבנות
ולבדוק סוכנים. בעבר נקרא תפקיד זה **Azure AI User**; מזהה התפקיד שלו והרשאות הליבה
לא השתנו. ראו [בקרת גישה מבוססת תפקידים ב-Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
אם הפורטל עדיין מציג את השם הישן במהלך פריסת שינוי השם.

### הגדרת משתני ‎.env

כדי להריץ את דוגמאות הקוד בקורס זה, תצטרכו ליצור `.env` קובץ בתיקיית השורש של הפרויקט הזה. 

כדי להקל על התהליך, תוכלו להעתיק את `.env.example` הקובץ שסופק:

```bash
cp .env.example .env
``` 

מלאו את הגדרות הפריסה הבאות:

| משתנה | מהו | היכן למצוא אותו |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | נקודת הקצה של פרויקט **Foundry** שלכם, שמסתיימת ב- `/api/projects/<project>` | פורטל Foundry ← הפרויקט שלכם ← **סקירה כללית** → *נקודות קצה* |
| `FOUNDRY_MODEL` | שם פריסת המודל שעליה הסוכנים שלכם פועלים (לדוגמה `gpt-5.1`) | פורטל Foundry ← **מודלים ונקודות קצה** |
| `FOUNDRY_CODING_MODEL` | הפריסה המשמשת לקידוד (ברירת המחדל היא `gpt-5-codex`) | אותו פרויקט ← **מודלים ונקודות קצה** |

### יצירת מאגר וקטורי של העובדים

סוכן העובדים, תהליך העברת השליטה והחיפוש בשיעור 3 משתמשים בספריית עובדים המאוחסנת ב-
Microsoft Foundry **מאגר וקטורי**. צרו אותו פעם אחת והעתיקו את המזהה שהוא מציג אל `.env`
בתור `VECTOR_STORE_ID` (הריצו מתיקיית השורש של המאגר כדי שיזהה את `.env`):

```bash
python setup_vector_store.py
```

שתי נקודות הכניסה להגדרה מעלות את אותו [`data/employees.md`](../data/employees.md) למאגר חדש; הריצו אחת מהן בלבד. אם אתם משתמשים בחשבון אחסון משלכם, בדקו את [הרשאות חיפוש הקבצים](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)כולל **Storage Blob Data Contributor** להעלאות.

### הרצת דוגמה

כל סוכן מפעיל DevUI מקומי משלו. לדוגמה:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

פתחו את `http://localhost:8090`. אם DevUI מבקש אסימון bearer, הדביקו את **אסימון DevUI המקומי** מהמסוף, ולא את פרטי הכניסה שלכם ל-Azure או ל-GitHub. נסו לשאול „מי מנהל את צוות הנדסת ה-AI?” ובדקו את התשובה מול [`data/employees.md`](../data/employees.md). עצרו את השרת באמצעות Ctrl+C. השתמשו שוב במאגר הווקטורי בשיעור 3; בסיום הקורס הסירו אותו ואת הקובץ שהועלה מהפרויקט.

## הסוכנים בשיעור הזה

כל דוגמה היא סוכן עצמאי שנבנה באמצעות Microsoft Agent Framework. יחד הם
מממשים את התרחישים שתכננתם ב [שיעור 1](../lesson-1-agent-design/README.md):

| דוגמה | תרחיש משיעור 1 | הכלי שבו נעשה שימוש | יציאה |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | תרחיש 1 — חיפוש עובדים | מתארח ב-Foundry **חיפוש קבצים** במאגר וקטורי | 8090 |
| `task-recommendation-agent.py` | תרחיש 2 — המלצת משימות | **שרת GitHub MCP** שרת (כלי MCP מתארח) | 8095 |
| `azure-learning-agent.py` | תרחיש 3 — עוזר קוד (מחקר) | **שרת Microsoft Learn MCP** שרת (כלי MCP מתארח) | 8092 |
| `coding-agent.py` | תרחיש 3 — עוזר קוד (קוד) | מודל קידוד ישירות; ללא כלי Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | סוכן תומך | Learn MCP + הסקה | 8091 |
| `agent-orchestration.py` | מנתב שאלות על אנשים, למידה וקידוד (אינו קורא ל-GitHub) | רב-סוכני **העברת שליטה** תזמור | 8094 |

כדי לנסות העברת שליטה, הפעילו את `python lesson-2-agent-development/agent-orchestration.py` ופתחו את יציאה 8094. שאלו „הראו לי דוגמת Python לפונקציית Azure שמופעלת באמצעות HTTP”. בדקו שהמיון הראשוני מעביר את הבקשה לסוכן הלמידה לקבלת תיעוד, ואז לסוכן הקידוד לקבלת קטע קוד. בדקו את הקוד שנוצר לפני שתפעילו אותו בעצמכם.

> **הערה לגבי סוכן המלצת המשימות.** `task-recommendation-agent.py` נדרש
> `GITHUB_PERSONAL_ACCESS_TOKEN` בחשבון ה- `.env` (צרו אחד בכתובת
> <https://github.com/settings/personal-access-tokens/new>). הוא קורא את ה-
> של המפתח ואת הבעיות הפתוחות במאגר שתציינו. השתמשו באסימון
> בעל הרשאות קריאה בלבד, מוגבל ומוגבל בזמן **Contents** ו- **Issues** רק במאגרים הרצויים.
> הסוכן מעביר את האסימון דרך Foundry אל GitHub. אל תדביקו אותו ב-DevUI.

כדי להשוות את הסוכנים האלה, שפועלים בתוך התהליך, למשאב מנוהל גרסאות ב-Foundry, המשיכו לדוגמאות של [סוכן הנחיה שמור ודוגמאות לרתמת Microsoft Copilot](./saved-agents/README.md). כדי לאפשר למשתמש לדבר עם סוכן במקום להקליד, ראו את [שיעור 11: סוכני קול](../lesson-11-voice-agents/README.md).

## משאבים

- [סקירה כללית של Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [סוכני הנחיה ב-Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [שימוש ברתמת Microsoft Copilot עם סוכני הנחיה (בתצוגה מקדימה)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [הכרזה על רתמת Microsoft Copilot ועל עמידות של סוכנים מתארחים](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [סוכנים המופעלים באמצעות רתמת Microsoft Copilot ב-Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [השוואה בין סוכנים הצהרתיים לסוכנים עם מנוע מותאם אישית עבור Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [שילוב Microsoft Agent Framework עם Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [בקרת גישה מבוססת תפקידים ב-Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->