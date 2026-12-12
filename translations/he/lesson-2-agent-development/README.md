# שיעור 2 פיתוח סוכן

בשיעור 1 מיפית שאלות קליטה לכלים. כאן תגדיר את הסוכן המקומי הראשון שלך, תאמת תשובה מול ספריית העובדים ותראה כיצד מתאם מעביר בקשה למומחה.

## כלים והוראות התקנה

### Microsoft Foundry

הדוגמאות פועלות בתהליך Python שלך ומשתמשות ב [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) לצורך הסקת מודל ושימוש בכלים מתארחים. פתיחת ה-DevUI שלהן אינה מבצעת פריסה של סוכן. שליחת הודעות ואחסון קבצים עלולים לגרור חיובים.

### מודלי OpenAI

דוגמאות הקוד של הסוכנים בקורס הזה מוגדרות לשימוש במודלים של OpenAI דרך [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

פעל לפי [הגדרת משאבי Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) כדי לפרוס `gpt-5.1` לצ'אט. עבור בקשות קידוד, פרוס גם את `gpt-5-codex` באותו פרויקט. רשום את **שמות הפריסות**, שלא חייבים להיות שמות המודלים.

### Microsoft Agent Framework

כפי שהוזכר קודם, נשתמש ב-[Microsoft Agent Framework](https://github.com/microsoft/agent-framework) כדי ליצור וגם לארגן את סוכני הבינה המלאכותית שלנו.

מתיקיית השורש של המאגר, צרו סביבה וירטואלית באמצעות **Python 3.12 ואילך** והפעילו אותה. לאחר מכן התקינו את חבילות הקורס עם הגרסאות המקובעות:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### אימות עם Azure

הסוכנים מאמתים את עצמם מול Microsoft Foundry באמצעות אישורי Azure CLI שלכם
(`AzureCliCredential`), לכן יש להיכנס לפני הרצת כל דוגמה:

```bash
az login
# אם יש לך יותר מהמנוי אחד, בחר את זה עם פרויקט Foundry שלך:
az account set --subscription "<your-subscription-id>"
```

ודא שלחשבון שלך יש את התפקיד **Foundry User** בפרויקט Foundry כדי שיוכל לבנות
ולבדוק סוכנים. תפקיד זה נקרא בעבר **Azure AI User**; מזהה התפקיד והרשאות הליבה שלו
לא השתנו. למידע נוסף, עיין ב [בקרת גישה מבוססת תפקידים ב-Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
אם הפורטל עדיין מציג את השם הישן במהלך פריסת שינוי השם.

### הגדרת משתני .env

כדי להריץ את דוגמאות הקוד בקורס זה, תצטרכו ליצור קובץ `.env` בתיקיית השורש של הפרויקט.

כדי להקל, תוכלו להעתיק את קובץ הדוגמה `.env.example` שסופק:

```bash
cp .env.example .env
``` 

מלאו את הגדרות הפריסה הבאות:

| משתנה | מה זה | איפה למצוא אותו |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | שלך ב־Foundry **פרויקט** נקודת קצה, המסתיימת ב־ `/api/projects/<project>` | פורטל Foundry → הפרויקט שלך → **סקירה כללית** → *נקודות קצה* |
| `FOUNDRY_MODEL` | שם פריסת המודל שעליה פועלים הסוכנים שלך (לדוגמה `gpt-5.1`) | פורטל Foundry → **מודלים + נקודות קצה** |
| `FOUNDRY_CODING_MODEL` | פריסה המשמשת לקידוד (ברירת המחדל היא `gpt-5-codex`) | אותו פרויקט → **מודלים + נקודות קצה** |

### יצירת מאגר וקטורי של עובדים

סוכן העובדים, תהליך מסירת השליטה ושיעור 3 מחפשים בספריית עובדים המאוחסנת ב
Microsoft Foundry **מאגר וקטורי**. צור אותו פעם אחת והעתק את המזהה שהוא מציג אל תוך ה `.env`
בתור `VECTOR_STORE_ID` (להריץ מתוך תיקיית השורש של המאגר כדי שיזהה את `.env`):

```bash
python setup_vector_store.py
```

שתי נקודות הכניסה להגדרה מעלות את אותו [`data/employees.md`](../data/employees.md) לחנות חדשה; יש להריץ רק אחת מהן. אם משתמשים בחשבון אחסון משלכם, בדקו את [הרשאות חיפוש קבצים](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), כולל **Storage Blob Data Contributor** לצורך העלאות.

### הרצת דוגמה

כל סוכן מריץ ממשק DevUI מקומי משלו. לדוגמה:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

פתח `http://localhost:8090`. אם DevUI מבקש אסימון Bearer, הדבק את **אסימון DevUI המקומי** מהטרמינל, ולא את פרטי הכניסה שלך ל-Azure או ל-GitHub. נסה לשאול „מי מנהל את צוות הנדסת הבינה המלאכותית?” והשווה את התשובה ל [`data/employees.md`](../data/employees.md). עצור את השרת באמצעות Ctrl+C. השתמש שוב במאגר הווקטורי עבור שיעור 3; הסר אותו ואת הקובץ שהעלית מהפרויקט כשתסיים את הקורס.

## הסוכנים בשיעור זה

כל דוגמה היא סוכן עצמאי שנבנה עם Microsoft Agent Framework. ביחד הם
מממשים את התרחישים שתכננתם ב-[שיעור 1](../lesson-1-agent-design/README.md):

| דוגמה | תרחיש לשיעור 1 | הכלי שבו נעשה שימוש | פורט |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | תרחיש 1 — חיפוש עובדים | מתארח ב-Foundry **חיפוש קבצים** מעל מאגר וקטורי | 8090 |
| `task-recommendation-agent.py` | תרחיש 2 — המלצה על משימות | **GitHub MCP** שרת (כלי MCP מתארח) | 8095 |
| `azure-learning-agent.py` | תרחיש 3 — עוזר קוד (מחקר) | **Microsoft Learn MCP** שרת (כלי MCP מתארח) | 8092 |
| `coding-agent.py` | תרחיש 3 — עוזר קוד (קוד) | מודל קידוד ישירות; ללא כלי Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | סוכן מסייע | Learn MCP + הסקה | 8091 |
| `agent-orchestration.py` | מנתב שאלות על אנשים, למידה וקידוד (אינו קורא ל-GitHub) | רב־סוכני **העברה** תזמור | 8094 |

כדי לנסות מסירת משימה, הפעל `python lesson-2-agent-development/agent-orchestration.py` ופתח את פורט 8094. בקש „הראה לי דוגמה לפונקציית Azure שמופעלת באמצעות HTTP ב-Python”. בדוק אם סוכן הטריאז׳ מעביר את המשימה לסוכן הלמידה לצורך תיעוד, ולאחר מכן לסוכן הקידוד לצורך קטע קוד. עיין בקוד שנוצר לפני שתפעיל אותו בעצמך.

> **הערה לגבי סוכן המלצות המשימות.** `task-recommendation-agent.py` זקוק ל־
> `GITHUB_PERSONAL_ACCESS_TOKEN` ב־ `.env` (יוצרים אחד ב־
> <https://github.com/settings/personal-access-tokens/new>). הוא קורא את
> הקומיטים האחרונים ב-GitHub ואת הבעיות הפתוחות במאגר שציינתם. השתמשו באסימון בעל הרשאות מפורטות וקצר־מועד
> עם גישת קריאה בלבד ל־ **Contents** ול־ **Issues** במאגרים הרצויים בלבד.
> הסוכן מעביר את האסימון דרך Foundry אל GitHub. אל תדביקו אותו ב-DevUI.

כדי להשוות בין הסוכנים האלה הפועלים באותו תהליך לבין משאב מנוהל גרסאות ב-Foundry, המשיכו אל [דוגמאות לסוכן prompt שמור ול-harness של Microsoft Copilot](./saved-agents/README.md). כדי לאפשר למשתמש לדבר עם סוכן במקום להקליד, ראו [שיעור 11: סוכני קול](../lesson-11-voice-agents/README.md).

## משאבים

- [סקירה כללית על Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [סוכני הנחיות ב־Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [שימוש ב־Microsoft Copilot harness עם סוכני הנחיות (תצוגה מקדימה)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [ההכרזה על Microsoft Copilot harness ועל עמידותם של סוכנים מתארחים](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [סוכנים המבוססים על Microsoft Copilot harness ב־Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [השוואה בין סוכנים הצהרתיים לסוכנים עם מנוע מותאם אישית עבור Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [שילוב Microsoft Agent Framework עם Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [בקרת גישה מבוססת תפקידים ב־Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->