# שיעור 3: הערכות של סוכנים באמצעות Microsoft Foundry

ברוכים הבאים לשיעור השלישי בקורס **"בניית סוכני AI מאפס ועד לייצור"** של!

בשיעור [שיעור 2](../lesson-2-agent-development/README.md) בניתם סוכנים. בשיעור הזה
תלמדו לענות על שאלה קשה הרבה יותר: **האם הם טובים בכלל?** קל לשחרר סוכן ש
פועל; לדעת אם הוא מנתב נכון, נשאר מבוסס על הנתונים שלכם ומשתמש ב
כלים שלו כראוי — זה מה שמבדיל בין הדגמה למערכת ייצור.

בשיעור הזה נעסוק בנושאים הבאים:

- למה הערכת סוכנים חשובה ובמה היא שונה מבדיקות מסורתיות
- ההבדל בין **יכולת התצפית**, **בדיקות עשן**, לבין **הערכות**
- תהליך העבודה הרב־סוכני שנמדוד
- המעריכים המובנים של **Microsoft Foundry** (רלוונטיות, ביסוס, דיוק בקריאות לכלים וניצול פלטי כלים)
- הדרכה שלב אחר שלב בתהליך ההערכה ב [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- איך להריץ אותו ולקרוא את התוצאות

---

## למה להעריך סוכנים?

בדיקת יחידה מסורתית טוענת ש `add(2, 2) == 4`. סוכנים לא עובדים כך — אותו
prompt יכול להפיק ניסוחים שונים בכל הרצה, אפשר לקרוא לכלים בסדר שונה, ו
״נכון״ הוא לעיתים קרובות עניין של מידה ולא ערך בוליאני. אי אפשר לבדוק התאמה למחרוזות מדויקות.

במקום זאת, מעריכים סוכנים לפי **ממדי איכות** באמצעות *מעריכים מבוססי מודל* (שגם
נקראים ״LLM-as-a-judge״) ובנוסף מבצעים בדיקות דטרמיניסטיות של השימוש בכלים. כך אפשר לברר, למשל:

- האם התשובה אכן התייחסה לשאלה? (**רלוונטיות**)
- האם הנתונים שאוחזרו תומכים בתשובה, או שהסוכן הזיה? (**ביסוס**)
- האם הסוכן קרא לכלי הנכון עם הארגומנטים הנכונים? (**דיוק בקריאות לכלים**)
- האם הסוכן אכן השתמש במה שהכלי החזיר? (**ניצול פלטי כלים**)

### שלוש שכבות איכות משלימות

אלה אינן שיטות שמתחרות זו בזו — סוכן לייצור משתמש בשלושתן:

| שכבה | על איזו שאלה היא עונה | עלות | מתי היא פועלת | נידון ב |
|-------|--------------------|------|--------------|------------|
| **יכולת תצפית / ועקיבה** | *מה הסוכן עשה, צעד אחר צעד?* | קליטת טלמטריה ושמירתה עשויות להיות כרוכות בעלויות | באופן רציף בסביבת ייצור, לאחר הגדרה | השיעור הזה |
| **בדיקות עשן** | *האם אפשר להגיע לסוכן והאם הוא פועל לפי ההנחיה הבסיסית שלו?* | קריאה אחת או יותר למודל פעיל | באופן ידני לאחר הפריסה בקורס הזה | [שיעור 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **הערכות** | *עד כמה **טובות** התשובות?* | איטיות יותר, והעלות מחושבת לפי שימוש במודל | לפי דרישה / מדי לילה / לפני שחרור | השיעור הזה |

בדיקות עשן עונות על השאלה ״האם משהו התקלקל?״; הערכות עונות על השאלה ״האם זה טוב?״. צריך את שתיהן.

---

## דרישות מקדימות

1. השלימו את [שיעור 2](../lesson-2-agent-development/README.md) (הסוכנים + מאגר הווקטורים).
2. פרויקט **Microsoft Foundry** עם התפקיד **Foundry User** ופריסת צ׳אט עבור השופט. בדקו את [דרישות הקדם להערכה בענן](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** מאומת: `az login`.
4. **Python 3.12+** וסביבת העבודה הווירטואלית של שיעור 2 מופעלת. משורש המאגר:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. השתמשו מחדש ב `.env`:

   | משתנה | מטרה |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | נקודת הקצה של פרויקט Foundry שלכם (`https://<account>.services.ai.azure.com/api/projects/<project>`). הסוכנים קוראים את הערך מתוך `FoundryChatClient` **וגם** עוזר ההערכה. |
   | `FOUNDRY_MODEL` | פריסת המודל שעליה **הסוכנים** פועלים (לדוגמה, `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | פריסה עבור בקשות קוד (ברירת המחדל היא `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | מאגר הווקטורים של מדריך העובדים שנוצר בשיעור 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | פריסת המודל שבה משתמשים **המעריכים** (ברירת המחדל היא `FOUNDRY_MODEL`, ואז `gpt-5.1`) |

> המעריכים עצמם מופעלים באמצעות מודל, ולכן `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> קובע באיזו פריסה ייערך השיפוט — היא לא חייבת להיות אותו מודל שבו משתמשים
> הסוכנים שלכם.

---

## תהליך העבודה שאנו מעריכים

כדי להעריך משהו, צריך קודם להריץ אותו. בשיעור הזה נעשה שימוש חוזר ב **קליטת מפתחים**
תהליך העבודה הרב־סוכני: מתאם **מיון** מעביר את הטיפול לשלושה מומחים.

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

תהליך העבודה נבנה באמצעות **העברה** של התזמור ב-Microsoft Agent Framework. הרעיון
המרכזי בהערכה הוא ש **כל תור של סוכן נשמר בצד השרת** ומזוהה באמצעות
`response_id`. אלה המזהים שמעבירים לשירות ההערכה.

---

## תהליך ההערכה, שלב אחר שלב

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) מממש תהליך בן שישה שלבים. הנה מה שעושה כל שלב
ולמה.

### שלב 1 — הרצת תהליך העבודה ומעקב אחר מזהי תגובות

הדוגמה מעבירה את `store=True` באפשרויות ברירת המחדל של כל סוכן ומריצה את `workflow.run(query, stream=True)`. עבור כל סוכן, היא מתעדת כל `AgentResponseUpdate.response_id`ייחודי. מזהה תגובה מזהה תגובת מודל שמורה אחת, ולא שיחה שלמה. התגובות שנשמרו הן חומר הגלם
להערכה — מדרגים *תגובות אמיתיות* בעלות מאפיינים של סביבת ייצור, ולא תגובות שנוצרו מחדש
.

### שלב 2 — סיכום הנתונים שנאספו

סיכום מהיר מציג כמה תגובות הפיק כל סוכן, כדי שתוכלו לוודא שתהליך העבודה
הפעיל בפועל את הסוכנים שבכוונתכם להעריך.

### שלב 3 — אחזור התגובות הסופיות

האחרון של כל סוכן `response_id` מאוחזר באמצעות הלקוח התואם ל-OpenAI של הפרויקט
שלו (`project_client.get_openai_client().responses.retrieve(...)`) כדי שתוכלו לעיין ב
טקסט שיישפט.

### שלב 4 — יצירת ההערכה

ההערכה נוצרת עם ארבעה מעריכים מובנים של **Foundry**:

| מעריך | `evaluator_name` | מה הוא מודד |
|-----------|------------------|------------------|
| רלוונטיות | `builtin.relevance` | האם התגובה מתייחסת לבקשת המשתמש? |
| ביסוס | `builtin.groundedness` | האם התגובה נתמכת בנתונים שאוחזרו מ/כלים (ולא מבוססת על הזיות?)? |
| דיוק בקריאות לכלים | `builtin.tool_call_accuracy` | האם נקראו הכלים הנכונים עם הארגומנטים הנכונים? |
| ניצול פלטי כלים | `builtin.tool_output_utilization` | האם הסוכן אכן השתמש בתוצאות הכלים בתשובתו? |

כל מעריך מאותחל עם הפריסה שצוינה ב `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **למה דווקא ארבעת אלה?** רלוונטיות וביסוס מודדות את *איכות התשובה*; שני מעריכי הכלים
> מודדים את *ההתנהגות הסוכנית* — החלק שמדדי NLP מסורתיים מפספסים לחלוטין. במערכת
> רב־סוכנית שמשתמשת בכלים, מדדי הכלים הם לעיתים קרובות המקום שבו מסתתרות נסיגות הביצועים המשמעותיות.

### שלב 5 — הרצת ההערכה

התגובות שנאספו `response_id`מועברות אל `evals.runs.create(...)` כמקור הנתונים. ה
שירות מריץ מחדש כל תגובה שמורה מול כל מעריך.

### שלב 6 — מעקב וקריאת התוצאות

בסיום, הדוגמה מדפיסה את מספרי התוצאות ואת
**`report_url`** — קישור עמוק לפורטל Foundry, שבו אפשר לבדוק ציונים לכל מדד,
הצלחות/וכישלונות, וכן תגובות שנשפטו בנפרד. הרצה שנכשלה או בוטלה גורמת לשגיאה. הדוגמה מפסיקה לבדוק אם ההרצה הסתיימה אחרי 15 דקות; היא **לא** מבטלת את ההרצה בענן. השתמשו במזהה שהודפס כדי לבדוק בפורטל.

---

## הרצה

```bash
python lesson-3-agent-evals/agent-evals.py
```

כברירת מחדל, ההערכה מתבצעת על שאילתת הדוגמה הראשונה
(`"I'm new here! Has anyone worked at Microsoft here?"`). שתי שאילתות דוגמה נוספות ללמידה ולקידוד
נכללות ב `run_evaluation_workflow()` — החליפו את המשתנה `query` כדי לנסות תרחישי ניתוב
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

## יכולת תצפית ועקיבה

הערכות אומרות לכם *עד כמה טובות* היו התשובות; **יכולת התצפית** מראה לכם *מה קרה*
כדי להפיק אותן. סקריפט ההערכה משתמש במזהי תגובות שמורות ואינו מפעיל עקיבה או דורש משאב Application Insights. כדי להצטרף, חברו את Application Insights לפרויקט, התקינו את המייצא האופציונלי בסביבת העבודה הווירטואלית והפעילו אותו פעם אחת ב `create_agents`, מיד אחרי יצירת `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

השתמשו בעקיבה כדי לבדוק ציון נמוך: למשל, האם סוכן העובדים קרא בכלל לחיפוש קבצים? הימנעו מהקלטת תוכן רגיש בעת עבודה עם נתוני עובדים אמיתיים. קליטת טלמטריה ושמירתה עשויות להיות כרוכות בעלויות.

---

## מ״רץ״ ל״טוב״: איך להשתמש בזה בפועל

- **שער לפני שחרור.** הריצו הערכות על קבוצה קבועה של שאילתות מייצגות לפני
  קידום של הנחיה או מודל חדשים. השוו את הציונים לגרסה הקודמת — התייחסו לירידה כאל
  נסיגה.
- **מדד איכות לילי.** תזמנו את ההערכה כדי לזהות סטייה עקב שינויים בנתונים או ב
  תלויות.
- **שלבו עם בדיקות עשן.** הריצו את [בדיקת העשן של שיעור 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  מול נקודת קצה שנפרסה. השתמשו בהערכות לפי לוח זמנים או לפני שחרור כדי לבצע בדיקת איכות מעמיקה יותר; בקורס הזה, אף אחת מהבדיקות הפעילות אינה רצה אוטומטית בכל מיזוג.

---

## הערה על תאימות SDK

הדוגמה משתמשת בלקוח OpenAI המשויך לפרויקט וב [חוזה ההערכה של תגובות שמורות](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). הקפידו על התלויות המקובעות של הקורס כשאתם פועלים לפי המדריך. אם אין ציון למדד ספציפי לכלי, בדקו אם התגובה כללה קריאה לכלי או את הפלט שלו; תשובה שמכילה העברה בלבד אינה תשובה שלמה.

ספריית הלקוח של OpenAI עשויה להציג אזהרת הוצאה משימוש בנוגע ל-Evals API של OpenAI. הדוגמה הזו קוראת אל **נקודת הקצה של פרויקט Foundry שלכם**, ולא אל `api.openai.com`; השתמשו במדריך של Microsoft Foundry שלמעלה כדי לעיין בחוזה השירות של Azure.

---

## לאן ממשיכים מכאן

ההערכה אינה מסתיימת עם ההשקה. [שיעור 12](../lesson-12-production-monitoring/README.md) מחשב ציונים לתעבורה פעילה באמצעות הערכה רציפה, [שיעור 9](../lesson-9-agent-optimizer/README.md) משתמש במערך נתוני הערכה כדי לשפר סוכן באופן אוטומטי (בתצוגה מקדימה), ו [שיעור 13](../lesson-13-agent-cicd/README.md) הופך הערכות ובדיקות עשן לשערים לבקשות משיכה.

---

## משאבים

- [הערכת מודלים ויישומים של בינה מלאכותית גנרטיבית (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [מעריכים מובנים לבינה מלאכותית גנרטיבית](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [יכולת תצפית ב-Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [תזמור העברת טיפול בין סוכנים](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [סקירה כללית של Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [סוכני הנחיות ב-Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [שימוש ברתמת Microsoft Copilot עם סוכני הנחיות (בתצוגה מקדימה)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [הכרזה על רתמת Microsoft Copilot ועל עמידות של סוכנים מתארחים](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [סוכנים המופעלים באמצעות רתמת Microsoft Copilot ב-Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [השוואה בין סוכנים הצהרתיים לסוכני מנוע מותאם אישית עבור Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [שילוב Microsoft Agent Framework עם Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [סקירה כללית של עקיבת סוכנים ושיקולי עלות](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->