# שיעור 3: הערכת סוכנים באמצעות Microsoft Foundry

ברוכים הבאים לשיעור השלישי בקורס **"בניית סוכני AI מאפס ועד ייצור"** !!

ב [שיעור 2](../lesson-2-agent-development/README.md) בניתם סוכנים. בשיעור הזה
תלמדו איך לענות על שאלה קשה הרבה יותר: **האם הם טובים בכלל?** פריסת סוכן ש
פועל היא קלה; לדעת אם הוא מנתב נכון, נשאר מבוסס על הנתונים שלכם ומשתמש ב
כלים שלו כראוי — זה מה שמבדיל בין הדגמה למערכת ייצור.

בשיעור הזה נלמד על:

- מדוע הערכת סוכנים חשובה ובמה היא שונה מבדיקות מסורתיות
- ההבדל בין **יכולת הצפייה**, **בדיקות עשן**, לבין **הערכות**
- תהליך העבודה הרב־סוכני שנמדוד
- המעריכים המובנים של **Microsoft Foundry** (רלוונטיות, מבוססות, דיוק בקריאות לכלים, ניצול פלט הכלים)
- הדרכה שלב אחר שלב על צינור ההערכה ב [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- איך להריץ אותו ולקרוא את התוצאות

---

## למה להעריך סוכנים?

בדיקת יחידה מסורתית קובעת ש `add(2, 2) == 4`. סוכנים לא עובדים כך — אותה
הנחיה יכולה להפיק ניסוח שונה בכל הרצה, אפשר לקרוא לכלים בסדרים שונים, ו
לעיתים קרובות "נכון" הוא עניין של מידה ולא ערך בוליאני. אי אפשר לבדוק התאמה למחרוזות מדויקות.

במקום זאת, מעריכים סוכנים לפי **ממדי איכות** באמצעות *מעריכים מבוססי מודל* (הנקראים גם
"LLM-as-a-judge") ובנוסף בדיקות דטרמיניסטיות לשימוש בכלים. כך אפשר לברר דברים כמו:

- האם התשובה אכן התייחסה לשאלה? (**רלוונטיות**)
- האם התשובה נתמכת בנתונים שאוחזרו, או שהסוכן הזיה? (**מבוססות**)
- האם הסוכן קרא לכלי הנכון עם הארגומנטים הנכונים? (**דיוק בקריאות לכלים**)
- האם הסוכן אכן השתמש במה שהכלי החזיר? (**ניצול פלט הכלים**)

### שלוש שכבות איכות משלימות

אלה אינן שיטות מתחרות — סוכן ייצור משתמש בשלושתן:

| שכבה | על איזו שאלה היא עונה | עלות | מתי היא מופעלת | נכלל ב |
|-------|--------------------|------|--------------|------------|
| **יכולת צפייה / ומעקב** | *מה הסוכן עשה, שלב אחר שלב?* | קליטת טלמטריה ושמירתה עשויות להיות כרוכות בתשלום | באופן רציף בסביבת הייצור, לאחר הגדרה | השיעור הזה |
| **בדיקות עשן** | *האם אפשר להגיע לסוכן והאם הוא פועל לפי ההנחיה הבסיסית שלו?* | קריאה חיה אחת או יותר למודל | באופן ידני לאחר פריסה בקורס הזה | [שיעור 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **הערכות** | *עד כמה **טובות** התשובות?* | איטיות יותר; העלות מחושבת לפי שימוש במודל | לפי דרישה / בלילה / לפני שחרור | השיעור הזה |

בדיקות עשן עונות על השאלה "האם משהו התקלקל?"; הערכות עונות על השאלה "האם זה טוב?". צריך את שתיהן.

---

## דרישות מקדימות

1. השלמתם את [שיעור 2](../lesson-2-agent-development/README.md) (הסוכנים + מאגר הווקטורים).
2. פרויקט **Microsoft Foundry** עם התפקיד **Foundry User** ופריסת צ'אט עבור השופט. בדקו את [הדרישות המקדימות להערכה בענן](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** כשהוא מאומת: `az login`.
4. **Python 3.12+** וסביבת העבודה הווירטואלית של שיעור 2 מופעלת. משורש המאגר:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. השתמשו מחדש ב `.env`:

   | משתנה | מטרה |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | נקודת הקצה של פרויקט Foundry שלכם (`https://<account>.services.ai.azure.com/api/projects/<project>`). נקרא על ידי הסוכנים ב `FoundryChatClient` **ועל ידי** עוזר ההערכה. |
   | `FOUNDRY_MODEL` | פריסת המודל שעליה **הסוכנים** פועלים (למשל `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | פריסת המודל לבקשות קוד (ברירת המחדל היא `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | מאגר הווקטורים של ספריית העובדים שנוצר בשיעור 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | פריסת המודל שבה משתמשים **המעריכים** (ברירת המחדל היא `FOUNDRY_MODEL`, ולאחר מכן `gpt-5.1`) |

> המעריכים עצמם מופעלים באמצעות מודל, ולכן `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> קובע איזו פריסה תשמש להערכה — היא לא חייבת להיות אותו מודל שבו משתמשים
> הסוכנים שלכם.

---

## תהליך העבודה שאותו נעריך

כדי להעריך משהו, צריך קודם להריץ אותו. בשיעור הזה נעשה שימוש חוזר בתהליך העבודה של **קליטת מפתחים**
הרב־סוכני: מתאם **מיון** מעביר את הטיפול לשלושה מומחים.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

תהליך העבודה נבנה באמצעות תזמור **מסירה** של Microsoft Agent Framework. הרעיון
המרכזי בהערכה הוא ש **כל תור של סוכן נשמר בצד השרת** ומזוהה באמצעות
`response_id`. אלה המזהים שמעבירים לשירות ההערכה.

---

## צינור ההערכה, שלב אחר שלב

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) מממש צינור בן שישה שלבים. הנה מה שעושה כל שלב
ומדוע.

### שלב 1 — הרצת תהליך העבודה ומעקב אחר מזהי התגובות

הדוגמה מעבירה `store=True` באפשרויות ברירת המחדל של כל סוכן ומריצה את `workflow.run(query, stream=True)`. עבור כל סוכן, היא מתעדת כל `AgentResponseUpdate.response_id`ייחודי. מזהה תגובה מציין תגובת מודל שמורה אחת, ולא שיחה שלמה. התגובות שנשמרו הן חומר הגלם
להערכה — מדרגים *אמיתיות* בצורתן האופיינית לייצור, ולא תגובות שנוצרו מחדש
.

### שלב 2 — סיכום הנתונים שנלכדו

סיכום קצר מציג כמה תגובות הפיק כל סוכן, כדי לוודא שתהליך העבודה
הפעיל בפועל את הסוכנים שבכוונתכם להעריך.

### שלב 3 — אחזור התגובות הסופיות

האחרונה של כל סוכן `response_id` מאוחזרת דרך
התואם ל-OpenAI של הפרויקט (`project_client.get_openai_client().responses.retrieve(...)`) כדי שתוכלו להציג תצוגה מקדימה של
הטקסט שיישפט.

### שלב 4 — יצירת ההערכה

הערכה נוצרת באמצעות ארבעה **מעריכים מובנים של Foundry**:

| מעריך | `evaluator_name` | מה הוא מודד |
|-----------|------------------|------------------|
| רלוונטיות | `builtin.relevance` | האם התגובה מתייחסת לבקשת המשתמש? |
| מבוססות | `builtin.groundedness` | האם התגובה נתמכת בנתונים שאוחזרו מ/הכלים (ולא בהזיה?)? |
| דיוק בקריאות לכלים | `builtin.tool_call_accuracy` | האם נקראו הכלים הנכונים עם הארגומנטים הנכונים? |
| ניצול פלט הכלים | `builtin.tool_output_utilization` | האם הסוכן אכן השתמש בתוצאות הכלים בתשובתו? |

כל מעריך מאותחל באמצעות הפריסה שצוינה ב `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **למה דווקא ארבעת אלה?** רלוונטיות ומבוססות מודדות את *איכות התשובה*; שני מעריכי הכלים מודדים
> את *ההתנהגות הסוכנית* — ההיבט שמדדי NLP מסורתיים מחמיצים לגמרי. במערכת
> רב־סוכנית המשתמשת בכלים, מדדי הכלים הם לעיתים קרובות המקום שבו מסתתרות נסיגות הביצועים האמיתיות.

### שלב 5 — הרצת ההערכה

התגובות שנלכדו `response_id`מועברות אל `evals.runs.create(...)` כמקור הנתונים. השירות
מריץ מחדש כל תגובה שמורה באמצעות כל אחד מהמעריכים.

### שלב 6 — מעקב וקריאת התוצאות

עם סיום התהליך, הדוגמה מציגה את מספרי התוצאות ואת
**`report_url`** — קישור עמוק לפורטל Foundry, שבו אפשר לבדוק ציונים לכל מדד,
ספירות של הצלחות/וכישלונות, וכן תגובות בודדות שנשפטו. הרצה שנכשלה או בוטלה מעלה שגיאה. הדוגמה מפסיקה לבדוק לאחר 15 דקות; היא **לא** מבטלת את הרצת הענן. השתמשו במזהה שמוצג כדי לבדוק בפורטל.

---

## הרצה

```bash
python lesson-3-agent-evals/agent-evals.py
```

כברירת מחדל, ההערכה מתבצעת על שאילתת הדוגמה הראשונה
(`"I'm new here! Has anyone worked at Microsoft here?"`). שתי שאילתות לדוגמה נוספות, ללמידה ולקידוד,
כלולות ב `run_evaluation_workflow()` — החליפו את המשתנה `query` כדי לנסות תרחישי ניתוב
שמפעילים יותר סוכנים בהרצה אחת.

מהלך צפוי במסוף:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## יכולת צפייה ומעקב

הערכות מספרות לכם *עד כמה התשובות היו טובות* ; **יכולת הצפייה** מספרת לכם *מה קרה*
כדי להפיק אותן. סקריפט ההערכה משתמש במזהי תגובות שמורות ואינו מפעיל מעקב או דורש משאב Application Insights. כדי להצטרף, חברו את Application Insights לפרויקט, התקינו את המייצא האופציונלי בסביבה הווירטואלית שלכם והפעילו אותו פעם אחת ב `create_agents`, מיד לאחר יצירת `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

השתמשו במעקב כדי לברר מה גרם לציון נמוך: למשל, האם סוכן העובדים בכלל קרא לחיפוש קבצים? השאירו את תיעוד התוכן הרגיש כבוי כשעובדים עם נתוני עובדים אמיתיים. קליטת טלמטריה ושמירתה עשויות להיות כרוכות בתשלום.

---

## מ"רץ" ל"טוב": איך להשתמש בזה בפועל

- **שער לפני שחרור.** הריצו הערכות על קבוצה קבועה של שאילתות מייצגות לפני
  קידום של הנחיה או מודל חדשים. השוו את הציונים לגרסה הקודמת — התייחסו לירידה כאל
  נסיגה.
- **מדד איכות לילי.** תזמנו את ההערכה כדי לזהות סטיות שנגרמות עקב שינויים בנתונים או בתלויות
  .
- **שלבו עם בדיקות עשן.** הריצו את [בדיקת העשן של שיעור 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  מול נקודת קצה שנפרסה. השתמשו בהערכות לפי לוח זמנים או לפני שחרור לצורך בדיקת איכות מעמיקה יותר; בקורס הזה אף אחת מהבדיקות החיות אינה מופעלת אוטומטית בכל מיזוג.

---

## הערה על תאימות SDK

הדוגמה משתמשת בלקוח OpenAI המוגדר עבור הפרויקט וב [בחוזה ההערכה של תגובות שמורות](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). היצמדו לתלויות הנעולות של הקורס כשאתם פועלים לפי ההדרכה. אם למדד מסוים של כלי אין ציון, בדקו אם התגובה אכן כללה קריאה לכלי או את הפלט שלו; תשובת העברה בלבד אינה תשובה מלאה.

ספריית הלקוח של OpenAI עשויה להציג אזהרת הוצאה משימוש בנוגע ל-Evals API של OpenAI. הדוגמה הזו קוראת אל **נקודת הקצה של פרויקט Foundry שלכם**, ולא אל `api.openai.com`; השתמשו במדריך של Microsoft Foundry שלמעלה כדי להבין את חוזה השירות של Azure.

---

## לאן ממשיכים מכאן

ההערכה לא מסתיימת עם ההשקה. [שיעור 12](../lesson-12-production-monitoring/README.md) מדרג תעבורה חיה באמצעות הערכה רציפה, [שיעור 9](../lesson-9-agent-optimizer/README.md) משתמש במערך נתוני הערכה כדי לשפר סוכן באופן אוטומטי (בתצוגה מקדימה), ו [שיעור 13](../lesson-13-agent-cicd/README.md) הופך הערכות ובדיקות עשן לשערי בדיקה לבקשות משיכה.

---

## משאבים

- [הערכת מודלים ויישומים של בינה מלאכותית יוצרת (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [מעריכים מובנים לבינה מלאכותית יוצרת](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [יכולת צפייה ב-Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [תזמור העברת טיפול בין סוכנים](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [סקירה כללית של Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [סוכני הנחיות ב-Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [שימוש ב-Microsoft Copilot harness עם סוכני הנחיות (תצוגה מקדימה)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [הכרזה על Microsoft Copilot harness ועמידות של סוכנים מתארחים](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [סוכנים המופעלים באמצעות Microsoft Copilot harness ב-Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [השוואה בין סוכנים הצהרתיים לסוכני מנוע מותאם אישית עבור Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [שילוב Microsoft Agent Framework עם Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [סקירה כללית של מעקב אחר סוכנים ושיקולי עלות](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->