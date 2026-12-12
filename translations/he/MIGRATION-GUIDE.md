# מדריך הגירה — Microsoft Foundry Agent Framework (יולי 2026)

המדריך הזה ממפה את ממשק ה-SDK שעליו נכתבו במקור דוגמאות הקורס
לחבילות Microsoft Agent Framework המשמשות עבור **ההגירה של יולי 2026**. כל מיפוי ו
חתימה שלהלן אומתו באותה עת באמצעות בדיקת החבילות המותקנות
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **תמונת מצב של ה-SDK, ולא תיעוד עדכני של ה-API.** השורש `requirements.txt` בוחר כעת
> גרסאות חבילה חדשות יותר מאלה של ההגירה המתועדת הזו. השתמשו בו עבור סביבת הקורס, ועיינו ב
> ב [מסמך העזר העדכני לשילוב עם Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> וב [מסמך העזר לספקי מודלים](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> לפני עדכון קריאות ה-SDK. קטעי הקוד שלפני/ואחרי שלהלן הם דוגמאות היסטוריות להגירה.

עבור הקורס הנוכחי, התקינו את חבילות הרכיבים שבקובץ [requirements.txt](../../requirements.txt).
בפרט, אל תעבירו את הקריאה הישנה `client.get_toolbox()` מהטבלה שלהלן:
השתמשו ב [צרכן Toolbox שניתן להריץ](../../lesson-6-toolbox/toolbox_agent.py).
עבור משאבי סוכנים מנוהלים עם גרסאות, במקום סוכני framework מקומיים, השוו בין
[דוגמאות של הנחיות שמורות ושל סביבת הרצה מנוהלת](./lesson-2-agent-development/saved-agents/README.md)
לבין [סביבת הריצה המתארחת](./lesson-4-agentdeployment/README.md).

> **למה זה חשוב:** עם המיתוג מחדש ל- **Microsoft Foundry**, ממשק הלקוח השתנה
> מ- `agent_framework.azure` (המחלקות הישנות `AzureAI*` אל המחלקות) אל **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). המחלקות הישנות של כלים מתארחים ברמה העליונה
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) הוסרו; כלים מתארחים
> נוצרים כעת **מהלקוח** באמצעות `get_*_tool(...)` שיטות מפעל.

---

## 1. מיפוי ייבוא ולקוח

| ישן (דוגמאות הקורס) | חדש (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → מחזיר `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP בצד הלקוח) | ללא שינוי — עדיין `from agent_framework import MCPStreamableHTTPTool` |

**שינוי שם של פרמטר האישורים:** הלקוחות הישנים קיבלו `async_credential=...`;
`FoundryChatClient` מקבל `credential=...`.

---

## 2. חתימות שאומתו

```python
FoundryChatClient(
    *, project_endpoint: str | None = None,   # or set AZURE_AI_PROJECT_ENDPOINT
    project_client: AIProjectClient | None = None,
    model: str | None = None,                 # or set the model env var
    credential=None, ...
)

client.as_agent(*, id=None, name=None, description=None, instructions=None,
                tools=None, context_providers=None, middleware=None, ...) -> Agent

client.get_file_search_tool(*, vector_store_ids: list[str],
                            max_num_results: int | None = None, ...)

client.get_mcp_tool(*, name: str, url: str | None = None,
                    approval_mode: "always_require" | "never_require" | dict | None = None,
                    allowed_tools: list[str] | None = None, ...)

client.get_toolbox(name: str, *, version: str | None = None)   # Microsoft Toolbox
client.configure_azure_monitor(enable_sensitive_data: bool = False)  # Observability
```

---

## 3. לפני / אחרי — סוכן יחיד עם כלי MCP מתארח

**לפני** (`azure-learning-agent.py`):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework import HostedMCPTool
from agent_framework.azure import AzureAIClient

client = AzureAIClient(async_credential=AzureCliCredential())
agent = client.create_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=HostedMCPTool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

**אחרי** (Microsoft Foundry):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=client.get_mcp_tool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

---

## 4. לפני / אחרי — חיפוש קבצים מתארח (מאגר וקטורי)

**לפני** (`employee-search-agent.py`):

```python
from agent_framework import ChatAgent, HostedFileSearchTool, HostedVectorStoreContent
from agent_framework.azure import AzureAIAgentClient

file_search_tool = HostedFileSearchTool(
    inputs=[HostedVectorStoreContent(vector_store_id=os.environ["VECTOR_STORE_ID"])]
)
agent = ChatAgent(
    chat_client=AzureAIAgentClient(async_credential=AzureCliCredential()),
    instructions="...",
    tools=[file_search_tool],
)
```

**אחרי**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. תבנית אסינכרונית שהוצאה משימוש

**לפני** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` הוצא משימוש. העדיפו את המתארח `client.get_mcp_tool(...)`
(ללא צורך בחיבור ידני), או אם חייבים להשתמש ב `MCPStreamableHTTPTool`, עטפו אותו
בתוך `asyncio.run(...)` או בהקשר `async with` המתאים.

---

## 6. ממשקים מתקדמים בזמן ההגירה

| יכולת | ייבוא |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **יכולת תצפית / הערכה** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **סביבת ריצה של סוכן מתארח** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **הערה.** קטעי הקוד האלה אומתו מבחינת ייבוא וחתימות מול חבילות יולי 2026 שלעיל.
> כדי להריץ מקצה לקצה נדרשים בנוסף פרויקט Microsoft Foundry, מודל צ'אט פרוס
> וכן (עבור חיפוש קבצים) מאגר וקטורי מאוכלס.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->