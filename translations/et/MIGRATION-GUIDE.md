# Migratsioonijuhend — Microsoft Foundry Agent Framework (juuli 2026)

See juhend seostab SDK liidese, mille jaoks kursuse näited algselt kirjutati,
Microsoft Agent Frameworki pakettidega, mida kasutati **2026. aasta juuli migratsioonis**. Kõik vastendused ja
allpool toodud signatuurid kontrolliti sel ajal installitud pakette uurides
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK hetktõmmis, mitte praegune API viide.** Juurprojekt `requirements.txt` valib nüüd uuemad
> paketiversioonid kui selles dokumenteeritud migratsioonis. Kasuta seda kursuse keskkonna jaoks ja vaata
> ka [praegust Foundry integratsiooni juhendit](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> ja [mudelipakkujate juhendit](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> enne SDK kutsete uuendamist. Allpool toodud enne-/ja pärast-näited on ajaloolised migratsiooninäited.

Praeguse kursuse jaoks installi komponendipaketid failis [requirements.txt](../../requirements.txt).
Eelkõige ära teisalda allolevast tabelist vana `client.get_toolbox()` kutset:
kasuta selle asemel [käivitatavat Toolboxi tarbijat](../../lesson-6-toolbox/toolbox_agent.py).
Versioonitud agendiressursside võrdlemiseks kohalike raamistikupõhiste agentide asemel vaata
[salvestatud prompti ja hallatud käituskeskkonna näiteid](./lesson-2-agent-development/saved-agents/README.md)
koos [hostitud käituskeskkonnaga](./lesson-4-agentdeployment/README.md).

> **Miks see oluline on:** kaubamärgi muutmisega **Microsoft Foundryks**, kliendiliides muutus
> vanadest `agent_framework.azure` (vanadest `AzureAI*` klassidest) uutele **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Vanad tipptaseme hostitud tööriistaklassid
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) eemaldati; hostitud
> tööriistu luuakse nüüd **kliendis** tehase `get_*_tool(...)` meetodite kaudu.

---

## 1. Impordi- ja kliendivastendused

| Vanad (kursuse näited) | Uued (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → tagastab `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (kliendipoolne MCP) | muutmata — endiselt `from agent_framework import MCPStreamableHTTPTool` |

**Autentimisandmete parameeter nimetati ümber:** vanad kliendid kasutasid `async_credential=...`;
`FoundryChatClient` kasutab `credential=...`.

---

## 2. Kontrollitud signatuurid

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

## 3. Enne / ja pärast — üks agent hostitud MCP-tööriistaga

**Enne** (`azure-learning-agent.py`):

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

**Pärast** (Microsoft Foundry):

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

## 4. Enne / ja pärast — hostitud failiotsing (vektorhoidla)

**Enne** (`employee-search-agent.py`):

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

**Pärast**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Aegunud asünkroonne muster

**Enne** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` on aegunud. Eelista hostitud `client.get_mcp_tool(...)`
(ilma käsitsi ühendamata), või kui pead kasutama kliendipoolset `MCPStreamableHTTPTool`, ümbritse see
-ga `asyncio.run(...)` või `async with` kontekstiga.

---

## 6. Migratsiooni ajal saadaolevad täiustatud liidesed

| Võimekus | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Vaadeldavus / hindamine** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Hostitud agendi käituskeskkond** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Märkus.** Need näited kontrolliti impordi ja signatuuride osas ülaltoodud 2026. aasta juuli pakettidega.
> Täielik käivitamine nõuab lisaks Microsoft Foundry projekti, juurutatud vestlusmudelit
> ja (failiotsingu jaoks) täidetud vektorhoidlat.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->