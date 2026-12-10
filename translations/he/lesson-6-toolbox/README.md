# שיעור 6: Microsoft Toolbox — כלים מנוהלים לסוכנים

עד [שיעור 5](../lesson-5-hosted-agents-production/README.md) הסוכן המתארח שלכם פועל
בסביבת ייצור עם מערך האחסון והממשל שהארגון שלכם צריך. אבל חזרו לסוכן של
שיעור 4: כל כלי הוגדר **באופן קשיח** בתוך `main.py` — כתובת ה-MCP של Microsoft Learn, מאגר הווקטורים לחיפוש קבצים
וכן הלאה. זה עובד לסוכן אחד. זה **לא** מתאים להתרחבות
לארגון עם עשרות סוכנים וצוותים.

שיעור זה מציג את **Microsoft Toolbox**: הדרך שבה Foundry מאפשרת להגדיר אוסף נבחר של
כלים **פעם אחת**, לנהל אותם **באופן מרכזי**, ולחשוף אותם לכל סוכן דרך **נקודת קצה אחת
המנוהלת באמצעות מדיניות ממשל**.

## מטרות הלמידה

בסוף השיעור תוכלו:

- להסביר את בעיית ריבוי הכלים ש-Toolbox פותר.
- לתאר את עמודי התווך **Build** ו- **Consume** ואת סוגי הכלים שארגז כלים יכול להכיל.
- **לבנות** גרסה של ארגז כלים באמצעות Foundry SDK.
- **לצרוך** ארגז כלים מסוכן מתארח של Microsoft Agent Framework דרך נקודת קצה אחת של MCP.
- להשתמש ב **ניהול גרסאות** כדי להפיץ שינויים בכלים בלי לשנות קוד סוכן או לפרוס אותו מחדש.
- להחיל **מדיניות ממשל**: הכוללת RBAC, הזרקת אישורים ומדיניות מעקות בטיחות (RAI) לשימוש אחראי בבינה מלאכותית.

---

## דרישות מוקדמות

1. השלמת [שיעור 4](../lesson-4-agentdeployment/README.md) ורצוי גם את
   [שיעור 5](../lesson-5-hosted-agents-production/README.md).
2. פרויקט **Microsoft Foundry** עם הרשאה ליצור ולנהל משאבי ארגז כלים.
3. **Azure CLI** לאחר אימות: `az login`. ממשקי ה-API של ארגזי הכלים ב-Foundry דורשים את
   `https://ai.azure.com/.default` טווח האסימון (המוצג בקוד שלהלן).
4. **Python 3.12+** עם יחסי התלות של הקורס מותקנים (`pip install -r ../requirements.txt`).
5. פריסת מודל עדכנית שלא הוצאה משימוש (לדוגמה `gpt-5.1`). הימנעו מ-GPT-4o שהוצא משימוש / GPT-4.1.

---

## 1. הבעיה: ריבוי כלים

סוכן יחיד עשוי להסתמך על כלים רבים — ממשקי REST API, שרתי MCP, מחברים וזרימות — שלכל אחד מהם
מודל אימות וצוות אחראי משלו. ככל שהשימוש מתרחב בארגון:

- צוותים **מממשים מחדש את אותם כלים** באופן עצמאי.
- **אישורי גישה משוכפלים** בין סוכנים ומאגרי קוד.
- **מדיניות הממשל נעשית לא עקבית** — כל סוכן אוכף (או שוכח לאכוף) את המדיניות בעצמו.
- יש **מעט מאוד נראות** לגבי הכלים הקיימים והמשתמשים בהם.

המפתחים נתקעים — לא משום שהמודלים אינם מסוגלים, אלא משום **ששילוב הכלים הופך
לצוואר הבקבוק**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

לארגונים כבר יש התשתית הדרושה — שערים, כספות לאישורי גישה, מדיניות וניטור.
מה שחסר הוא חוויית מפתחים שאורזת את כל אלה לפתרון **שניתן לשימוש חוזר,
לגילוי ומנוהל כברירת מחדל**. זהו Toolbox.

---

## 2. מהו ארגז כלים

ארגז כלים מסוג **Toolbox** הוא **משאב מנוהל של Foundry**. מגדירים אוסף נבחר של כלים פעם אחת, מנהלים
אותם באופן מרכזי ב-Foundry וחושפים אותם דרך **נקודת קצה אחת התואמת ל-MCP** שכל
סוכן יכול לצרוך. בזמן ריצה הפלטפורמה מטפלת ב **הזרקת אישורים, רענון אסימונים ו
אכיפת מדיניות ארגונית**.

מכיוון שארגז כלים הוא משאב מנוהל, אפשר להוסיף כלים, להסיר אותם או להגדיר אותם מחדש **בלי
לשנות קוד בסוכן** — הסוכן תמיד מתחבר לאותה נקודת קצה.

Toolbox מכסה את מחזור החיים של הכלים באמצעות ארבעה עמודי תווך; **Build** ו- **Consume** זמינים
כיום:

| עמוד תווך | מצב | מה הוא מאפשר |
|--------|--------|-----------------|
| **Build** | זמין כיום | לבחור כלים, להגדיר אימות באופן מרכזי ולפרסם ארגז כלים לשימוש חוזר שכל צוות יכול לצרוך. |
| **Consume** | זמין כיום | לחבר כל סוכן לנקודת קצה אחת התואמת ל-MCP כדי לגלות ולהפעיל באופן דינמי את כל הכלים בארגז. |

ממשק הצריכה הוא **פתוח**: כל סביבת ריצה או לקוח התואמים ל-MCP יכולים להשתמש בארגז כלים —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio או
קוד מותאם אישית.

### סוגי כלים שארגז כלים יכול להכיל

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · הפניות למיומנויות, וכן
**מדיניות מעקות בטיחות (RAI) לשימוש אחראי בבינה מלאכותית** המוחלת בשכבת ארגז הכלים.

> **טיפ:** הוסיפו `description` ל **כל** כלי כדי שהמודל יוכל לבחור בכלי המתאים. ארגז כלים
> מאפשר לכל היותר **כלי אחד ללא שם מכל סוג** — תנו לכל מופע נוסף מאותו סוג
> ייחודי `name`, אחרת תקבלו שגיאת `invalid_payload` .

---

## 3. בניית ארגז כלים

ארגזי כלים מנוהלים באמצעות ערכות ה-SDK של Foundry (Python/.NET/JavaScript), ממשק ה-REST API, `azd`ו-
**Microsoft Foundry Toolkit for VS Code**. להלן תבנית (`azure-ai-projects`) ב-Python:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

שימו לב למה שאתם **לא** עושים: אין סודות בסוכן. אישורי הגישה נשמרים ב
**חיבור** (`project_connection_id`) של Foundry ומוזרקים על ידי הפלטפורמה בעת הקריאה.

> **הערת תצוגה מקדימה.** יכולת **הניהול** (יצירה/עדכון גרסאות) של Toolbox זמינה בתצוגה מקדימה.
> פעולות `project.toolboxes.*` המוצגות לעיל זמינות בגרסאות תצוגה מקדימה של ה-SDK, בממשק ה-REST API `azd`,
> וב- **Foundry Toolkit for VS Code** — הן **אינן** כלולות בגרסה המקובעת של `azure-ai-projects` המשמשת
> במקומות אחרים בקורס זה. ראו בקטע הקוד שלעיל דוגמה למבנה של שלב Build; כדי
> לבצע את הפעולה בממשק גרפי, צרו את ארגז הכלים ב **פורטל Foundry** או ב- **Foundry Toolkit**. שלב
> **Consume** שלהלן עובד כיום עם גרסת ה-SDK המקובעת של הקורס.

---

## 4. צריכת ארגז כלים מהסוכן

ארגז כלים חושף **נקודת קצה של MCP**. יש שתי תבניות שימוש:

| תפקיד | נקודת קצה | מתי להשתמש |
|------|----------|-------------|
| **צרכן ארגז כלים** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | לחיבור סוכנים. תמיד מגישה את **גרסת ברירת המחדל**. |
| **מפתח ארגז כלים** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | לבדיקת גרסה מסוימת לפני קידומה. |

> **חברו סוכנים לנקודת הקצה של *הצרכן* של ארגז הכלים.** מכיוון שהיא תמיד מגישה את גרסת ברירת המחדל, אפשר
> לקדם גרסאות חדשות **בלי לשנות קוד סוכן או לפרוס אותו מחדש**.

### שילוב עם סוכן מתארח של Microsoft Agent Framework

כזכור, הסוכן בשיעור 4 הוסיף כלי MCP יחיד שהוגדר באופן קשיח באמצעות `client.get_mcp_tool(...)`. עם
Toolbox מפנים במקום זאת **מופע אחד של** `MCPStreamableHTTPTool` לנקודת הקצה של ארגז הכלים — והסוכן
מקבל **כל** כלי בארגז, תחת ניהול מרכזי:

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

ההגדרה המתאימה של `.env` (שימו לב: השתמשו במודל **עדכני** כגון `gpt-5.1`, **ולא** במודל שהוצא משימוש
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **אמתו תחילה.** לפני חיבור הסוכן המלא, חברו SDK של לקוח MCP (`pip install mcp`) אל
> נקודת הקצה **של הגרסה המסוימת** ורשמו את הכלים כדי לוודא שהם נטענים כצפוי.

### הרצת דוגמת הצריכה

שיעור זה כולל דוגמה ניתנת להרצה בצד הצרכן, [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). היא משתמשת
באותה תבנית `FoundryChatClient.get_mcp_tool(...)` שלמדתם בשיעור 2, אך מפנה את כלי ה-MCP
היחיד לנקודת הקצה של **ארגז הכלים** שלכם — כך שהסוכן מקבל כל כלי מנוהל בארגז:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

פתחו את כתובת ה- `http://localhost:8096` שהודפסה ושאלו שאלה שמפעילה אחד
מכלי ארגז הכלים שלכם. הוסיפו או שדרגו כלי בארגז ושאלו שוב — **בלי לשנות את
הקוד הזה** — כדי לראות ניהול מרכזי וניהול גרסאות בפעולה.

---

## 5. ניהול גרסאות: הפצת שינויים בכלים בבטחה

ניהול הגרסאות של Toolbox נותן לכם שליטה מפורשת במועד כניסת השינויים לתוקף:

1. **צרו** גרסה חדשה של ארגז הכלים עם אוסף הכלים המעודכן.
2. **בדקו** אותה מול נקודת הקצה של (המפתח) עבור הגרסה המסוימת.
3. **קדמו** אותה ל- `default_version` כשתהיו מוכנים.

כל סוכן שמופנה לנקודת הקצה של **הצרכן** מקבל את הגרסה שקודמה באופן אוטומטי — **בלי
שינויי קוד ובלי פריסה מחדש**. (הגרסה הראשונה שאתם יוצרים מקודמת אוטומטית לברירת המחדל.)

זו המקבילה לניהול כלים של פריסת blue/green: מאמתים שינוי בסביבה מבודדת,
ואז מחליפים את ברירת המחדל עבור כל הצרכנים בבת אחת.

---

## 6. ממשל: כיצד Toolbox משפר את השליטה

Toolbox **מנוהל כברירת מחדל**. אלה מנגנוני הממשל שכדאי להכיר:

- **RBAC.** העניקו את התפקיד **Foundry User** בפרויקט לכל זהות: ל **מפתח** ש
  מנהל את גרסאות ארגז הכלים, ל **זהות המנוהלת של הסוכן** (עבור סוכנים מתארחים שקוראים לכלים
  בזמן ריצה), ובתזרימי OAuth גם ל **משתמש הקצה** שזהותו מועברת באמצעות מתווך.
- **אישורי גישה מרכזיים.** אישורי הגישה לכלים נמצאים ב **חיבורים**, של Foundry, ולא בקוד הסוכן
  או בקובצי `.env` . הפלטפורמה מזריקה אותם ומרעננת אסימונים בזמן ריצה.
- **מעקות בטיחות (מדיניות RAI).** צרפו מדיניות בעלת שם לשימוש אחראי בבינה מלאכותית לגרסת ארגז כלים באמצעות
  `policies.rai_config.rai_policy_name`. היא פועלת ב **שכבת ארגז הכלים**, בנפרד מכל
  מסנן תוכן ברמת המודל, ובודקת את הקלטים והפלטים של הכלים.
- **אישור MCP.** ההגדרה `require_approval` לכל כלי קובעת אם קריאה לכלי MCP דורשת אישור —
  אותו עיקרון של תהליך אישור שראיתם ב [שיעור 5 סעיף 7](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **רשת פרטית.** Toolbox תומך בתצורות רשת וירטואלית לארגונים
  שמשאירים את התעבורה בתוך הרשת שלהם.
- **נראות.** מכיוון שכלים מקוטלגים באופן מרכזי, מתקבל סוף סוף מלאי של הכלים
  הקיימים ושל מי שצורך אותם.

---

## תרגילים מעשיים

1. **שכתבו את שיעור 4.** הסוכן בשיעור 4 מגדיר את כלי ה-MCP של Microsoft Learn באופן קשיח. תארו כיצד
   תעבירו את הכלי לארגז כלים מסוג `agent-tools` ותפנו מחדש את `main.py` לנקודת הקצה של צרכן
   ארגז הכלים. מה משתנה ב- `main.py`? מה כבר לא נמצא שם?
2. **תכננו עדכון גרסה.** עליכם להוסיף כלי Web Search לארגז כלים פעיל המשמש חמישה
   סוכנים. תארו את רצף היצירה → הבדיקה → הקידום והסבירו מדוע אף אחד מחמשת הסוכנים
   אינו זקוק לפריסה מחדש.
3. **בחרו את זהויות האימות.** עבור סוכן מתארח שקורא לכלי MCP המבוסס על OAuth דרך
   ארגז כלים, ציינו אילו זהויות זקוקות לתפקיד **Foundry User** ומדוע.
4. **מיקום מעקות בטיחות.** הסבירו את ההבדל בין מסנן תוכן ברמת המודל לבין
   מעקה בטיחות של ארגז כלים, ותנו תרחיש אחד שבו נדרש דווקא מעקה הבטיחות של ארגז הכלים.

---

## משאבים

- [יצירה, בדיקה ופריסה של ארגז כלים ב-Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [קטלוג הכלים — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — ספק Microsoft Foundry (כלים)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [סקירת מעקות בטיחות](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [תחילת העבודה עם Foundry ב-VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**הקודם:** [שיעור 5 — סוכנים מתארחים בסביבת ייצור](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **הבא:** [שיעור 7 — ריבוי סוכנים ו-A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->