# שיעור 7: תזמור רב-סוכני וסוכן-לסוכן (A2A)

מאת [שיעור 6](../lesson-6-toolbox/README.md) אפשר לבנות כלים מנוהלים וסוכנים מתארחים.
אבל מערכות אמיתיות כמעט אף פעם לא משתמשות ב **סוכן** אחד. ככל שהמערכת גדלה, משלבים בה **סוכנים רבים** — חלקם בבעלותכם, חלקם בבעלות צוותים אחרים, וחלקם פועלים בארגונים אחרים לגמרי. השיעור הזה עוסק ב
כיצד סוכנים עובדים
יחד **יחדיו**.

כבר הכרתם צורה אחת של תכנון רב-סוכני ב
[שיעור 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): דפוס ה **העברת השליטה**
, שבו סוכן מיון מנתב למומחים **בתוך תהליך יחיד**. השיעור הזה מתקדם
רמה אחת למעלה — אל **תקשורת בין סוכנים (A2A)**, הפרוטוקול הפתוח לסוכנים הפועלים כשירותים עצמאיים
**המחוברים לרשת** ומתקשרים זה עם זה מעבר לגבולות של תהליכים, צוותים וארגונים.

## יעדי הלמידה

בסוף השיעור תוכלו:

- להסביר את ההבדל בין **תזמור בתוך התהליך** (זרימות עבודה של העברת שליטה/לבין) תקשורת
  **בין סוכנים (A2A)** ולבחור באפשרות המתאימה.
- לתאר את אבני הבניין של A2A: **כרטיס סוכן**, **יכולות**, **משימות**, ו **גילוי**.
- **לחשוף** סוכן של Microsoft Agent Framework כשירות A2A באמצעות `A2AExecutor`.
- **לצרוך** סוכן מרוחק כעמית ברשת באמצעות `A2AAgent`.
- להחיל שיקולים ארגוניים על A2A: **אבטחה, זהות, ממשל, נצפיות ועלות**.

---

## דרישות מוקדמות

1. השלימו את [שיעור 2](../lesson-2-agent-development/README.md) (פיתוח סוכנים ותזמור).
2. עבור **השרת**, פרויקט **Microsoft Foundry** עם פריסה של `gpt-5-codex` ו
   **Azure CLI** שמאומת באמצעות `az login`. הלקוח המקומי אינו זקוק לאישורי Azure.
3. **Python 3.12+** כשהתלויות של הקורס מותקנות (`python -m pip install -r requirements.txt`
   מתיקיית השורש של המאגר). ה `agent-framework-a2a` **מתאם** נמצא בגרסת טרום-הפצה; בדוגמה נעשה שימוש ב
   ערכת ה-SDK של A2A ל-Python מגרסה 1.x עם תוספת ה `http-server` וב-Uvicorn להגשת HTTP.
4. הגדירו את `FOUNDRY_PROJECT_ENDPOINT` בתיקיית השורש `.env`. אם לפריסת המודל שלכם יש שם מותאם אישית, הגדירו את
   לשם הזה; ברירת המחדל היא `FOUNDRY_CODING_MODEL` . `gpt-5-codex`.

---

## 1. שתי דרכים שבהן סוכנים עובדים יחד

אין תבנית רב-סוכנית יחידה. בחרו בזו שתואמת ל **גבול**:

| תבנית | היכן הסוכנים פועלים | כיצד הם מתחברים | מתי להשתמש |
|---------|------------------|------------------|----------|
| **העברת שליטה / זרימת עבודה** (שיעור 2) | תהליך אחד, בסיס קוד אחד | גרף בזיכרון (`HandoffBuilder`, `WorkflowBuilder`) | אתם הבעלים של כל הסוכנים ופורסים אותם יחד. |
| **תקשורת בין סוכנים (A2A)** (השיעור הזה) | שירותים נפרדים, מחזורי חיים נפרדים | פרוטוקול **A2A פתוח** מעל HTTP, עם גילוי באמצעות **כרטיסי סוכן** | הסוכנים נמצאים בבעלות צוותים שונים/או ארגונים, מתרחבים באופן עצמאי, או נכתבו באמצעות מסגרות שונות. |

העברת שליטה עוסקת ב **ניתוב בתוך יישום**. A2A עוסק ב **הרכבת סוכנים כ
שירותים עצמאיים** — המקבילה של סוכנים למעבר מקריאות פונקציה למיקרו-שירותים.

תזמור רב-הסוכנים המותאם אישית ועמיתי A2A ברשת שתבנו כאן מתאימים לנתיב ה
**סוכן המתארח** ב-Foundry; גם Microsoft 365 Copilot **סוכני מנוע מותאם אישית** תומכים ב
תרחישי סוכן-לסוכן.
מעטפת Microsoft Copilot **(בתצוגה מקדימה)** ב-Foundry יכולה להאציל משימות לסוכני משנה מובנים, אבל
זה אינו אותו גבול כמו עמיתי A2A עצמאיים, פרוסים ונגישים ברשת.
ה [כלי A2A מנוהל](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
של Foundry הוא דרך נפרדת ל **קרוא ל** סוכנים מרוחקים: `a2a` עבור פרוטוקול 1.0 זמין באופן כללי;
`a2a_preview` עבור פרוטוקול 0.3 עדיין בתצוגה מקדימה. כאן אתם מריצים בעצמכם את **השרת והלקוח**;
אף אחד מהם אינו נפרס במסגרת הדוגמה.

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

> **הם משתלבים.** מתזמר שתבנו באמצעות `HandoffBuilder` יכול לכלול **סוכני A2A מרוחקים**
> כמשתתפים — ניתוב בתוך התהליך אל שירותים שיכולים לפעול בכל מקום.

---

## 2. אבני הבניין של A2A

A2A הוא **פרוטוקול פתוח** (שאינו ייחודי ל-Microsoft), ולכן ניתן לצרוך סוכן A2A באמצעות Microsoft
Agent Framework,‏ LangGraph, קוד מותאם אישית או מחסנית של חברה אחרת. ארבעה מושגים חשובים:

- **כרטיס סוכן** — מסמך JSON קטן, המתפרסם בכתובת
  `/.well-known/agent-card.json`, שמציג את ה **שם, תיאור, כתובת URL וגרסה של הסוכן,
  היכולות והמיומנויות שלו**. כך לקוח **מגלה** מה סוכן מרוחק יכול לעשות.
- **יכולות** — הדברים שהסוכן מצהיר שהוא מסוגל לעשות (`id`, `name`, `description`, `tags`,
  `examples`). לקוחות (ומודלים) משתמשים בהן כדי להחליט אם לקרוא לו.
- **משימות** — שירות יכול להחזיר הודעה ישירות או לעקוב אחר בקשה כ **משימה** (שהוגשה →
  בתהליך → הושלמה/נכשלה). השרת הזה עוקב אחר משימות בזיכרון ומפרסם את ה
  טקסט שהוזרם כ **ארטיפקט**: הפלט שהלקוח קורא מהמשימה שהושלמה.
- **גילוי** — לקוח שמקבל רק כתובת URL שולף את כרטיס הסוכן ולומד כיצד לקרוא לסוכן.

---

## 3. חשיפת סוכן כשירות A2A — `a2a_server.py`

ה **בנייה/והגשה** עוטפת את עוזר התכנות ב `A2AExecutor`. ב
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` יש שני דברים. ראשית, כרטיס הסוכן שלו
מצהיר `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`על: הלקוח
לומד הן לאן לשלוח הודעה והן כיצד לקודד אותה. שנית, השרת מתקין שני נתיבים:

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

שימו לב שקוד הסוכן **לא השתנה** — `A2AExecutor` מתאים את הסוכן הקיים שלכם לפרוטוקול.
ה `FoundryTextExecutor` של הדוגמה משמר פרט אחד מזרם Responses: תמונת המצב הסופית של ה
טקסט **מחליפה** את מקטעי הזרם במקום להוסיף את התשובה פעם נוספת.
כרטיס הסוכן הוא מה שהופך אותו ל **ניתן לגילוי** על ידי כל לקוח A2A.

---

## 4. צריכת סוכן מרוחק — `a2a_client.py`

ה **צריכה** מתחברת לסוכן מרוחק **באמצעות כתובת URL,**, שולפת את כרטיס הסוכן שלו וקוראת לו
בדיוק כמו לסוכן מקומי. ראו [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

כאן `url` כתובת הבסיס של השרת המהימן. העברת `url` בלבד `A2AAgent` תיצור
כרטיס מינימלי במקום לשלוף את הכרטיס שפורסם.

זו כל המטרה של A2A: מנקודת המבט של הקורא, סוכן מרוחק מתנהג כמו כל
`agent_framework` סוכן אחר, כך שאפשר לשלב אותו בזרימת עבודה או להעביר אליו את השליטה — אף שהוא פועל
בתהליך אחר, במחשב אחר, ובבעלות צוות אחר.

### הרצה מקצה לקצה

הריצו את הפקודות האלה מ **תיקיית השורש של המאגר**, באמצעות סביבת הקורס בשני המסופים.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

תראו את התשובה של עוזר התכנות מגיעה דרך פרוטוקול A2A. פתחו את
`http://localhost:9000/.well-known/agent-card.json` בדפדפן כדי לראות את כרטיס הסוכן שפורסם.
אם יציאה 9000 תפוסה, שנו את `A2A_PORT` ואת `A2A_SERVER_URL` ב `.env`. השאירו את `A2A_HOST`
ב-loopback: להדגמה אין **אימות**. עצרו את השרת באמצעות Ctrl+C.

**ללא Azure:** הריצו את `python -m unittest discover -s tests -p test_toolbox_a2a.py`. בדיקת A2A
מפעילה שרת ביציאת loopback זמינה, מגלה את כרטיס הסוכן ושולחת בקשת
JSON-RPC אמיתית דרך `A2AAgent`. סוכן דטרמיניסטי מחליף רק את הסוכן שמבוסס על מודל.

---

## 5. שיקולים ארגוניים

הפיכת סוכנים לשירותים ברשת מציגה את אותם שיקולים כמו בכל מערכת מבוזרת —
ובתוספת כמה שיקולים ייחודיים לבינה מלאכותית:

- **זהות ואימות.** השדות בכרטיס הסוכן `security_schemes` ו `security_requirements`
  **מתארים**, אימות, אך אינם אוכפים אותו. לפני פריסה, אכפו אימות ו
  הגדירו הרשאות לכל מזהה משימה והקשר של כל קורא. לקוחות יכולים לצרף אישורים באמצעות
  `auth_interceptor`; השתמשו ב-HTTPS ובכתובות URL מהימנות של סוכנים לעמיתים ברשת.
- **ממשל.** שלבו A2A עם [ארגז הכלים של שיעור 6](../lesson-6-toolbox/README.md): אפשר לפרסם
  סוכן מרוחק בתור **כלי A2A** בתוך ארגז כלים מנוהל, כך ש-RBAC, הזרקת אישורים,
  ומדיניות מעקות בטיחות יחולו באופן מרכזי.
- **נצפיות.** בקשה חוצה כעת גבולות בין תהליכים, ולכן העבירו את נתוני המעקב לאורך הקריאה.
  הפעילו [נצפיות של Foundry / באמצעות OpenTelemetry](../lesson-3-agent-evals/README.md) ב **שניהם:** ב
  המתזמר ובכל סוכן מרוחק, כדי לקבל מעקב אחד מקצה לקצה.
- **ניהול גרסאות.** לכרטיס הסוכן יש שדה `version`. התייחסו אליו כמו ל-API: שינויים תוספתיים בטוחים;
  שבירת החוזה של יכולת מחייבת גרסה חדשה ותקופת מעבר לצרכנים.
- **אמינות.** סוכנים מרוחקים נכשלים באופן עצמאי. הגדירו מגבלות זמן (`A2AAgent(timeout=...)`) ו
  טפלו בכשלים חלקיים. `InMemoryTaskStore` מאבד משימות בהפעלה מחדש; העתקים בסביבת ייצור זקוקים ל
  מאגר משותף ועמיד עם בדיקות בעלות.
- **עלות.** סוכן מרוחק עשוי לבצע אפס, קריאת מודל אחת או כמה קריאות מודל. פיזור הבקשה עלול להכפיל את צריכת ה
  אסימונים; העדיפו לנתב אל **סוכן** מתאים אחד במקום להפיץ את הבקשה לרבים.

לסוכן שאמור לפעול מאוחר יותר לפי לוח זמנים או אירוע, במקום לקרוא מיד לעמית, ראו
[שיעור 10: שגרות](../lesson-10-routines/README.md) (תצוגה מקדימה).

---

## תרגילים מעשיים

1. **הוסיפו שירות שני.** העתיקו את `a2a_server.py` כדי לחשוף את סוכן **employee-search** ביציאה
   9001 עם כרטיס סוכן ויכולות משלו. הריצו את שניהם, וגרמו ללקוח לקרוא לכל אחד מהם.
2. **תזמור עמיתים מרוחקים.** בנו `HandoffBuilder` (נתב קטן) שהמשתתפים שלו
   כוללים שני `A2AAgent`סוכנים שמצביעים על שני השירותים שלכם. נתבו שאילתה לסוכן המתאים.
3. **אבטחו את המערכת.** הוסיפו `auth_interceptor` ללקוח ודרשו אסימון bearer בשרת.
   מה ייכשל אם האסימון חסר? היכן הייתם מאחסנים אותו בסביבת ייצור?
4. **העברת שליטה לעומת A2A.** כתבו שתי פסקאות קצרות: מתי תשאירו את
   העברת השליטה בתוך התהליך משיעור 2, ומתי מורכבות A2A הנוספת מוצדקת? תנו דוגמה מוחשית לכל אחד מהמקרים.

---

## משאבים

- [אירוח עצמי של סוכני A2A — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [יכולות זרימת עבודה ותזמור רב-סוכני — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [מפרט פרוטוקול A2A](https://a2a-protocol.org/)
- [ערכת SDK של A2A ל-Python (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [התחברות לנקודת קצה של A2A מ-Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [סקירה כללית של Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [סוכני הנחיות ב-Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [שימוש במעטפת Microsoft Copilot עם סוכני הנחיות (תצוגה מקדימה)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [הכרזה על מעטפת Microsoft Copilot ועמידות של סוכנים מתארחים](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [סוכנים המופעלים באמצעות מעטפת Microsoft Copilot ב-Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [השוואה בין סוכנים הצהרתיים לסוכני מנוע מותאם אישית עבור Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [שילוב של Microsoft Agent Framework עם Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [התחברות לסוכני A2A מרוחקים באמצעות Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**הקודם:** [שיעור 6 — ארגז הכלים של Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->