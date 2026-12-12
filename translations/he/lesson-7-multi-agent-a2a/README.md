# שיעור 7: תזמור מרובה סוכנים ותקשורת בין סוכנים (A2A)

מאת [שיעור 6](../lesson-6-toolbox/README.md) אפשר לבנות כלים מפוקחים וסוכנים מתארחים.
אבל במערכות אמיתיות כמעט אף פעם לא משתמשים ב **סוכן אחד** . ככל שמתרחבים, משלבים **סוכנים רבים** — חלקם בבעלותכם
, חלקם בבעלות צוותים אחרים, וחלקם פועלים בארגונים אחרים לגמרי. השיעור הזה עוסק באופן שבו סוכנים עובדים
יחד **ב**.

כבר פגשתם צורה אחת של תכנון מרובה סוכנים ב
[שיעור 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): תבנית ה **העברת השליטה**
, שבה סוכן מיון מנתב למומחים **בתוך תהליך יחיד**. . בשיעור הזה נעלה
רמה אחת — אל **תקשורת בין סוכנים (A2A)**, הפרוטוקול הפתוח לסוכנים הפועלים כשירותים עצמאיים
**ברשת** וקוראים זה לזה מעבר לגבולות של תהליכים, צוותים וארגונים.

## יעדי למידה

בסוף השיעור תוכלו:

- להסביר את ההבדל בין **תזמור בתוך התהליך** (תהליכי עבודה עם העברת שליטה/לבין) תקשורת
  **בין סוכנים (A2A)** , ולבחור באפשרות המתאימה.
- לתאר את אבני הבניין של A2A: **כרטיס סוכן**, **יכולות**, **משימות**, ו **גילוי**.
- **לחשוף** סוכן של Microsoft Agent Framework כשירות A2A באמצעות `A2AExecutor`.
- **לצרוך** סוכן מרוחק כעמית ברשת באמצעות `A2AAgent`.
- להחיל שיקולים ארגוניים על A2A: **אבטחה, זהות, ממשל, תצפיתיות ועלות**.

---

## דרישות קדם

1. השלמתם את [שיעור 2](../lesson-2-agent-development/README.md) (פיתוח ותזמור סוכנים).
2. עבור **השרת**, פרויקט **Microsoft Foundry** עם פריסה של `gpt-5-codex` וכן
   **Azure CLI** שבוצע בו אימות באמצעות `az login`. הלקוח המקומי אינו זקוק לאישורי Azure.
3. **Python 3.12+** כאשר תלויות הקורס מותקנות (`python -m pip install -r requirements.txt`
   מתיקיית הבסיס של המאגר). ה `agent-framework-a2a` **מתאם** נמצא בגרסת טרום-הפצה; בדוגמה נעשה שימוש ב
   SDK ל-Python של A2A בגרסה 1.x, עם התוסף `http-server` וב-Uvicorn כדי להגיש HTTP.
4. הגדירו `FOUNDRY_PROJECT_ENDPOINT` בתיקיית הבסיס `.env`. אם לפריסת הקידוד שלכם יש שם מותאם אישית, הגדירו את
   לשם הזה; ברירת המחדל היא `FOUNDRY_CODING_MODEL` שיעור 1. שתי דרכים לשיתוף פעולה בין סוכנים `gpt-5-codex`.

---

## אין תבנית יחידה ל״ריבוי סוכנים״. בחרו בתבנית שמתאימה ל

גבול **התבנית**:

| היכן הסוכנים פועלים | איך הם מתחברים | מתי להשתמש | בה |
|---------|------------------|------------------|----------|
| **העברת שליטה / תהליך עבודה / שיעור 2** (תהליך אחד, בסיס קוד אחד) | גרף בזיכרון | אתם הבעלים של כל הסוכנים ופורסים אותם יחד. (`HandoffBuilder`, `WorkflowBuilder`) | תקשורת בין סוכנים |
| **A2A (השיעור הזה)** (שירותים נפרדים, מחזורי חיים נפרדים) | פתוח | פרוטוקול A2A **דרך HTTP, עם גילוי באמצעות** כרטיסי סוכן **הסוכנים בבעלות צוותים שונים** | או ארגונים, מתרחבים באופן עצמאי, או נכתבו באמצעות מסגרות שונות./העברת שליטה עוסקת ב |

ניתוב בתוך יישום **A2A עוסקת ב**. הרכבת סוכנים כ **שירותים עצמאיים
— המקבילה בעולם הסוכנים למעבר מקריאות לפונקציות למיקרו-שירותים.** תזמור מותאם אישית של ריבוי סוכנים ועמיתי A2A ברשת שתבנו כאן מתאימים לנתיב ה

סוכן מתארח
**ב-Foundry; סוכני** המנוע המותאם אישית של Microsoft 365 Copilot **תומכים גם הם בתרחישי** תקשורת בין סוכנים.
מעטפת Microsoft Copilot
בתצוגה מקדימה **(ב-Foundry יכולה להאציל עבודה לתת-סוכנים מובנים, אבל)** זה אינו אותו גבול כמו עמיתי A2A עצמאיים, פרוסים ברשת.
הכלי המנוהל של Foundry ל
A2A [הוא דרך נפרדת](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
לקרוא **לסוכנים מרוחקים:** עבור פרוטוקול 1.0 זמינה באופן כללי; `a2a` עבור פרוטוקול 0.3 עדיין נמצאת בתצוגה מקדימה. כאן אתם מפעילים בעצמכם את
`a2a_preview` השרת והלקוח **אף אחד מהם אינו נפרס באמצעות הדוגמה.**;
הם משתלבים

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

> **מתזמר שתבנו באמצעות.** יכול לכלול `HandoffBuilder` סוכני A2A מרוחקים **כמשתתפים — ניתוב בתוך התהליך לשירותים שיכולים לפעול בכל מקום.**
> 2. אבני הבניין של A2A

---

## A2A הוא

פרוטוקול פתוח **שאינו ספציפי ל-Microsoft** (, ולכן אפשר לצרוך סוכן A2A באמצעות Microsoft)Agent Framework, LangGraph, קוד מותאם אישית או מחסנית של חברה אחרת. ארבעה מושגים חשובים:
כרטיס סוכן

- **— מסמך JSON קטן, שמתפרסם ב** , ומציג את הסוכן:
  `/.well-known/agent-card.json`שם, תיאור, כתובת URL, גרסה, **יכולות ותכונות
  . כך לקוח**. מגלה **מה יכול לעשות סוכן מרוחק.** יכולות
- **— הדברים המוצהרים שהסוכן יכול לעשות** . לקוחות (`id`, `name`, `description`, `tags`,
  `examples`)ומודלים (משתמשים בהן כדי להחליט אם לקרוא לו.) משימות
- **— שירות יכול להחזיר הודעה ישירות או לעקוב אחר בקשה בתור** משימה **נשלחה →** (בעבודה → הושלמה
  נכשלה/. השרת הזה עוקב אחר משימות בזיכרון ומפרסם את)הטקסט המוזרם של הסוכן בתור
  פריט **— הפלט שהלקוח קורא מהמשימה שהושלמה.**: גילוי
- **— לקוח שקיבל כתובת URL בלבד שולף את כרטיס הסוכן ולומד כיצד לקרוא לסוכן.** 3. חשיפת סוכן כשירות A2A —

---

## הצד של `a2a_server.py`

הבנייה **וההגשה/עוטף את עוזר הקידוד באמצעות** . בתוך `A2AExecutor`מתבצעים שני דברים. ראשית, כרטיס הסוכן שלו
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` מצהיר
: הלקוח `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`לומד גם לאן לשלוח הודעה וגם כיצד לקודד אותה. שנית, השרת מתקין שני נתיבים:
שימו לב שקוד הסוכן

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

לא השתנה **מתאים את הסוכן הקיים שלכם לפרוטוקול.** — `A2AExecutor` ה
של הדוגמה משמרת פרט אחד מזרם Responses: תמונת המצב הסופית של `FoundryTextExecutor` הטקסט
מחליפה **את המקטעים שהוזרמו, במקום להוסיף את התשובה פעם נוספת.** כרטיס הסוכן הוא זה שהופך אותו ל
ניתן לגילוי **על ידי כל לקוח A2A.** 4. צריכת סוכן מרוחק —

---

## הצד של `a2a_client.py`

הצריכה **מתחבר לסוכן מרוחק** לפי כתובת URL **, שולף את כרטיס הסוכן שלו וקורא לו**, בדיוק כמו לסוכן מקומי. ראו
כאן [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

נמצאת כתובת הבסיס של השרת המהימן. העברת `url` בלבד אל `url` תיצור `A2AAgent` כרטיס מינימלי במקום לשלוף את הכרטיס שפורסם.
זה כל הרעיון של A2A: מנקודת המבט של הקורא, סוכן מרוחק מתנהג כמו כל

סוכן אחר, כך שאפשר לשלב אותו בתהליך עבודה או להעביר אליו שליטה — אף שהוא פועל
`agent_framework` בתהליך אחר, במחשב אחר ובבעלות צוות אחר.
הריצו מקצה לקצה

### הריצו את הפקודות האלה מתיקיית

הבסיס של המאגר **באמצעות סביבת הקורס בשני המסופים.**, תראו את תגובת עוזר הקידוד מגיעה דרך פרוטוקול A2A. פתחו בדפדפן את

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

כדי לראות את כרטיס הסוכן שפורסם.
`http://localhost:9000/.well-known/agent-card.json` אם יציאה 9000 תפוסה, שנו גם את
וגם את `A2A_PORT` ב `A2A_SERVER_URL` . השאירו את `.env`על loopback: בדוגמה אין `A2A_HOST`
אימות **. עצרו את השרת באמצעות Ctrl+C.**. ללא Azure

**הריצו:** . בדיקת A2A `python -m unittest discover -s tests -p test_toolbox_a2a.py`מפעילה שרת ביציאת loopback זמינה, מגלה את כרטיס הסוכן ושולחת בקשת
JSON-RPC אמיתית דרך
. סוכן דטרמיניסטי מחליף רק את הסוכן שמבוסס על מודל. `A2AAgent`5. שיקולים ארגוניים

---

## הפיכת סוכנים לשירותים ברשת מציגה את אותם שיקולים כמו בכל מערכת מבוזרת —

ובנוסף כמה שיקולים ייחודיים ל-AI:
זהות ואימות

- **השדות של כרטיס הסוכן.** ו `security_schemes` מתארים `security_requirements`
  **אך אינם אוכפים אימות. לפני פריסה, אכפו אימות ו**, הרשו לכל מתקשר להשתמש במזהי המשימה וההקשר שלו. לקוחות יכולים לצרף אישורים באמצעות
  ; השתמשו ב-HTTPS ובכתובות URL מהימנות של סוכנים עבור עמיתים ברשת.
  `auth_interceptor`ממשל
- **שלבו A2A עם.** ארגז הכלים של שיעור 6 [: אפשר לפרסם סוכן מרוחק כ](../lesson-6-toolbox/README.md)כלי A2A
  בתוך ארגז כלים מפוקח, כך ש-RBAC, הזרקת אישורים, **ומדיניות הגנה יחולו באופן מרכזי.** תצפיתיות
  בקשה עוברת כעת בין גבולות של תהליכים, ולכן יש להעביר נתוני מעקב לאורך הקריאה.
- **הפעילו את.** תצפיתיות Foundry
  ואת OpenTelemetry [גם ב / שניהם](../lesson-3-agent-evals/README.md) במתזמר ובכל סוכן מרוחק, כדי לקבל מעקב אחד מקצה לקצה. **ניהול גרסאות** בכרטיס הסוכן יש
  . התייחסו אליו כמו ל-API: שינויים מוספים בטוחים;
- **שבירת חוזה של יכולת מחייבת גרסה חדשה ותקופת מעבר לצרכנים..** אמינות `version`סוכנים מרוחקים נכשלים באופן עצמאי. הגדירו פסקי זמן
  ו
- **טפלו בכשלים חלקיים..** מאבד משימות בהפעלה מחדש; העתקי ייצור זקוקים ל (`A2AAgent(timeout=...)`) מאגר משותף ועמיד עם בדיקות בעלות.
  עלות `InMemoryTaskStore` סוכן מרוחק יכול לבצע אפס, אחת או כמה קריאות למודל. פיזור קריאות יכול להכפיל את הוצאות ה
  אסימונים; העדיפו ניתוב אל סוכן מתאים
- **אחד.** במקום שידור לכמה סוכנים.
  לסוכן שאמור לפעול מאוחר יותר לפי לוח זמנים או אירוע, במקום לקרוא מיד לעמית, ראו **שיעור 10: שגרות** תצוגה מקדימה

תרגילים מעשיים
[הוסיפו שירות שני](../lesson-10-routines/README.md) (העתיקו את).

---

## כדי לחשוף את סוכן

1. **חיפוש העובדים.** ביציאה `a2a_server.py` 9001, עם כרטיס סוכן ויכולות משלו. הפעילו את שניהם ותנו ללקוח לקרוא לכל אחד מהם. **תזמור עמיתים מרוחקים** בנו
   נתב קטן או נתב רגיל
2. **שהמשתתפים שלו.** יכללו שני `HandoffBuilder` (ים שמצביעים על שני השירותים שלכם. נתחו את השאילתה לשירות המתאים.) אבטחו אותו
   הוסיפו `A2AAgent`ללקוח ודרשו אסימון bearer בשרת.
3. **מה נכשל אם האסימון חסר? היכן הייתם מאחסנים אותו בסביבת ייצור?.** העברת שליטה לעומת A2A `auth_interceptor` כתבו שתי פסקאות קצרות: מתי תשאירו את העברת השליטה בתוך התהליך משיעור 2,
   ומתי המורכבות הנוספת של A2A מוצדקת? תנו דוגמה קונקרטית לכל מקרה.
4. **משאבים.** אירוח עצמי של סוכני A2A — Microsoft Agent Framework
   יכולות תהליכי עבודה ותזמור מרובה סוכנים — Microsoft Agent Framework

---

## מפרט פרוטוקול A2A

- [SDK ל-Python של A2A](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [התחברות לנקודת קצה של A2A מתוך Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [סקירה כללית של Foundry Agent Service](https://a2a-protocol.org/)
- [סוכני prompt ב-Foundry Agent Service (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [שימוש במעטפת Microsoft Copilot עם סוכני prompt](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [תצוגה מקדימה](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [הכרזה על מעטפת Microsoft Copilot ועל העמידות של סוכנים מתארחים](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [סוכנים המופעלים באמצעות מעטפת Microsoft Copilot ב-Copilot Studio (השוואה בין סוכנים הצהרתיים לסוכני מנוע מותאם אישית עבור Microsoft 365 Copilot)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [שילוב Microsoft Agent Framework עם Foundry Agent Service](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [התחברות לסוכני A2A מרוחקים באמצעות Microsoft Agent Framework](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [הקודם](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [שיעור 6 — Microsoft Toolbox](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [של](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**שיעור 7: תזמור מרובה סוכנים ותקשורת בין סוכנים:** [תוכן נוסף נמצא בקישור](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->