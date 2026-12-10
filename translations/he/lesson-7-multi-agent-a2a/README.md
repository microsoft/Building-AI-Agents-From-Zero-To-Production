# שיעור 7: תזמור מרובה סוכנים ותקשורת בין סוכנים (A2A)

מאת [שיעור 6](../lesson-6-toolbox/README.md) אפשר לבנות כלים מנוהלים וסוכנים מתארחים.
אבל במערכות אמיתיות כמעט שלא משתמשים ב **סוכן** . ככל שהמערכת גדלה, מרכיבים **סוכנים רבים** — חלקם בבעלותכם, חלקם
בבעלות צוותים אחרים, וחלקם פועלים בארגונים אחרים לגמרי. השיעור הזה עוסק ב
האופן שבו סוכנים עובדים **יחד**.

כבר הכרתם צורה אחת של תכנון מרובה סוכנים ב
[שיעור 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): דפוס ה **העברת השליטה**
, שבו סוכן מיון מנתב לסוכנים מומחים **בתוך תהליך יחיד**. השיעור הזה עולה
רמה אחת — אל **Agent-to-Agent (A2A)**, הפרוטוקול הפתוח לסוכנים הפועלים כ
**שירותי רשת** וקוראים זה לזה מעבר לגבולות של תהליכים, צוותים וארגונים.

## יעדי הלמידה

בסוף השיעור תוכלו:

- להסביר את ההבדל בין **תזמור בתוך התהליך** (העברת שליטה/תהליכי עבודה) לבין
  **תקשורת Agent-to-Agent (A2A)** , ולבחור באפשרות המתאימה.
- לתאר את אבני הבניין של A2A: **Agent Card**, **מיומנויות**, **משימות**, ו **גילוי**.
- **לחשוף** סוכן של Microsoft Agent Framework כשירות A2A באמצעות `A2AExecutor`.
- **לצרוך** סוכן מרוחק כעמית המחובר לרשת באמצעות `A2AAgent`.
- להחיל על A2A שיקולים ארגוניים: **אבטחה, זהות, ממשל, יכולת תצפית ועלות**.

---

## דרישות מוקדמות

1. השלימו את [שיעור 2](../lesson-2-agent-development/README.md) (פיתוח ותזמור סוכנים).
2. פרויקט **Microsoft Foundry** עם פריסת מודל עדכנית (לדוגמה `gpt-5.1`, וכן
   `gpt-5-codex` עבור דוגמת הקוד). הימנעו מ-GPT-4o שהוצא משימוש / ו-GPT-4.1.
3. **Azure CLI** מחובר לחשבון: `az login`.
4. **Python 3.12+** עם התלויות של הקורס מותקנות (`pip install -r ../requirements.txt`).
   שיעור 7 מוסיף את גרסת התצוגה המקדימה `agent-framework-a2a`, `a2a-sdk`, וכן את `uvicorn` החבילות.
5. `FOUNDRY_PROJECT_ENDPOINT` והגדירו `FOUNDRY_MODEL` ב- `.env` (עיינו בקובץ README של הקורס).

---

## 1. שתי דרכים שבהן סוכנים עובדים יחד

אין דפוס יחיד של "ריבוי סוכנים". בחרו בדפוס המתאים ל **גבול**:

| דפוס | היכן הסוכנים פועלים | איך הם מתחברים | מתי להשתמש |
|---------|------------------|------------------|----------|
| **העברת שליטה / תהליך עבודה** (שיעור 2) | תהליך אחד, בסיס קוד אחד | גרף בזיכרון (`HandoffBuilder`, `WorkflowBuilder`) | כל הסוכנים בבעלותכם, ואתם פורסים אותם יחד. |
| **Agent-to-Agent (A2A)** (השיעור הזה) | שירותים נפרדים, מחזורי חיים נפרדים | פרוטוקול פתוח **A2A** מעל HTTP, עם גילוי באמצעות **Agent Cards** | הסוכנים בבעלות צוותים שונים/או ארגונים שונים, מתרחבים באופן עצמאי או נכתבו באמצעות מסגרות עבודה שונות. |

העברת שליטה עוסקת ב **ניתוב בתוך יישום**. A2A עוסק ב **הרכבת סוכנים כ
שירותים עצמאיים** — המקבילה בעולם הסוכנים למעבר מקריאות לפונקציות למיקרו־שירותים.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **הם משתלבים זה בזה.** מתזמר שתבנו באמצעות `HandoffBuilder` יכול לכלול **סוכני A2A מרוחקים**
> כמשתתפים — ניתוב בתוך התהליך לשירותים שיכולים לפעול בכל מקום.

---

## 2. אבני הבניין של A2A

A2A הוא **פרוטוקול פתוח** (שאינו ייחודי ל-Microsoft), ולכן סוכן A2A יכול להיצרך על ידי Microsoft
Agent Framework,‏ LangGraph, קוד מותאם אישית או מערך של חברה אחרת. ארבעה מושגים חשובים:

- **Agent Card** — מסמך JSON קטן, המתפרסם בכתובת
  `/.well-known/agent-card.json`, ומציג את ה **שם הסוכן, תיאורו, כתובתו, גרסתו,
  המיומנויות והיכולות שלו**. כך לקוח **מגלה** מה סוכן מרוחק יכול לעשות.
- **מיומנויות** — הדברים שהסוכן מצהיר שהוא מסוגל לבצע (`id`, `name`, `description`, `tags`,
  `examples`). לקוחות (ומודלים) משתמשים בהן כדי להחליט אם לקרוא לו.
- **משימות** — קריאה לסוכן A2A היא **משימה** בעלת מחזור חיים (נשלחה ← בעבודה ←
  הושלמה/נכשלה). השרת עוקב אחר משימות ב **מאגר משימות**; ונתמכים עדכונים זורמים.
- **גילוי** — לקוח שקיבל כתובת URL בלבד מאחזר את ה-Agent Card ויודע כיצד לקרוא לסוכן.

---

## 3. חשיפת סוכן כשירות A2A — `a2a_server.py`

ה **Build/serve** עוטף כל סוכן של Microsoft Agent Framework באמצעות `A2AExecutor` ומעלה אותו
ליישום HTTP של A2A. ראו [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py). החיבור המרכזי:

```python
from agent_framework.a2a import A2AExecutor
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

agent = client.as_agent(name="coding-assistant", instructions="...")

agent_card = AgentCard(
    name="Coding Assistant",
    description="Generates runnable code samples...",
    url="http://localhost:9000/",
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text"],
    default_output_modes=["text"],
    skills=[AgentSkill(id="generate-code", name="Generate code",
                       description="Write a runnable code snippet.", tags=["code"])],
)

request_handler = DefaultRequestHandler(
    agent_executor=A2AExecutor(agent),
    task_store=InMemoryTaskStore(),
)
app = A2AStarletteApplication(agent_card=agent_card, http_handler=request_handler).build()
# served with uvicorn on port 9000
```

שימו לב שקוד הסוכן **נותר ללא שינוי** — `A2AExecutor` ומתאים את הסוכן הקיים שלכם לפרוטוקול.
ה-Agent Card הוא שהופך אותו ל **ניתן לגילוי** עבור כל לקוח A2A.

---

## 4. צריכת סוכן מרוחק — `a2a_client.py`

ה **Consume** מתחבר לסוכן מרוחק **באמצעות כתובת URL**, מאחזר את ה-Agent Card שלו וקורא לו
בדיוק כמו לסוכן מקומי. ראו [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

זה כל הרעיון של A2A: מבחינת הצד הקורא, סוכן מרוחק מתנהג כמו כל
`agent_framework` סוכן אחר, ולכן אפשר לשלב אותו בתהליך עבודה או להעביר אליו את השליטה — אף שהוא פועל
בתהליך אחר, במחשב אחר ובבעלות צוות אחר.

### הריצו את התהליך מקצה לקצה

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

תראו את תגובת עוזר התכנות מתקבלת דרך פרוטוקול A2A. פתחו
`http://localhost:9000/.well-known/agent-card.json` בדפדפן כדי לראות את ה-Agent Card שפורסם.

---

## 5. שיקולים ארגוניים

הפיכת סוכנים לשירותים המחוברים לרשת מעלה את אותם השיקולים שקיימים בכל מערכת מבוזרת —
ובנוסף כמה שיקולים ייחודיים לבינה מלאכותית:

- **זהות ואימות.** לעולם אל תחשפו סוכן A2A ללא אימות. ה-Agent Card מכיל
  `security` / `security_schemes`, ו `A2AAgent` מקבל `auth_interceptor` כדי שהקוראים יצרפו
  פרטי אימות (אסימוני נושא מסוג OAuth, מפתחות API). השתמשו ב-Entra ID / ובזהויות מנוהלות לצורך
  אימות שירות-לשירות בסביבת ייצור; הציבו את השירות מאחורי שער.
- **ממשל.** שלבו A2A עם [ארגז הכלים של שיעור 6](../lesson-6-toolbox/README.md): ניתן לפרסם
  סוכן מרוחק בתור **כלי A2A** בתוך ארגז כלים מנוהל, כך ש-RBAC, הזרקת פרטי אימות,
  ומדיניות מעקות הבטיחות יחולו באופן מרכזי.
- **יכולת תצפית.** בקשה חוצה כעת גבולות בין תהליכים, לכן העבירו את נתוני המעקב לאורך הקריאה.
  הפעילו את [יכולת התצפית של Foundry / ואת OpenTelemetry](../lesson-3-agent-evals/README.md) גם ב **מתזמר** וב
  כל אחד מהסוכנים המרוחקים, כדי לקבל מעקב אחד מקצה לקצה.
- **ניהול גרסאות.** ל-Agent Card יש שדה `version`. התייחסו אליו כמו ל-API: שינויים תוספתיים בטוחים;
  שבירת החוזה של מיומנות מחייבת גרסה חדשה וחלון מעבר לצרכנים.
- **אמינות.** סוכנים מרוחקים עלולים להיכשל בנפרד. הגדירו זמני קצוב (`A2AAgent(timeout=...)`), טפלו ב
  כשל חלקי, ואל תאפשרו לעמית איטי אחד לעכב את התזמור כולו.
- **עלות.** כל קריאה לסוכן מרוחק היא הפעלה נפרדת של מודל. פיזור הקריאות מגדיל את הוצאות האסימונים —
  הקצו לכך תקציב, והעדיפו לנתב אל **הסוכן הטוב ביותר** במקום לשדר לרבים.

---

## תרגילים מעשיים

1. **הוסיפו שירות שני.** העתיקו את `a2a_server.py` כדי לחשוף את סוכן **employee-search** ביציאה 9001, עם Agent Card ומיומנויות משלו. הפעילו את שניהם, וגרמו ללקוח לקרוא לכל אחד מהם.
   הפעילו את שניהם, וגרמו ללקוח לקרוא לכל אחד מהם.
2. **תזמור עמיתים מרוחקים.** בנו נתב קטן מסוג `HandoffBuilder` (או נתב רגיל) שהמשתתפים שלו
   כוללים שני `A2AAgent`מצביעים לשני השירותים שלכם. נתבו שאילתה לשירות המתאים.
3. **אבטחו אותו.** הוסיפו `auth_interceptor` ללקוח ודרשו אסימון נושא בשרת.
   מה לא יעבוד אם האסימון חסר? היכן תאחסנו את האסימון בסביבת ייצור?
4. **העברת שליטה לעומת A2A.** כתבו שתי פסקאות קצרות: מתי תשאירו את העברת השליטה בתוך התהליך משיעור 2,
   ומתי מורכבות נוספת של A2A מוצדקת? תנו דוגמה מוחשית לכל אפשרות.

---

## משאבים

- [Agent-to-Agent (A2A) — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [תזמור מרובה סוכנים — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [מפרט פרוטוקול A2A](https://a2a-protocol.org/)
- [ערכת SDK של A2A ל-Python (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [שירות הסוכנים של Foundry — דפוסים מרובי סוכנים](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**הקודם:** [שיעור 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->