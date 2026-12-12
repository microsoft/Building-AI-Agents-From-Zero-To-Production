# Üleviimisjuhend — Microsoft Foundry Agent Framework (juuli 2026)

See juhend seostab kursuse näidete algselt kasutatud SDK-liidese
Microsoft Agent Frameworki pakettidega, mida kasutatakse **2026. aasta juuli üleviimisel**. Kõik vastendused ja
allpool toodud signatuurid kontrolliti sel ajal installitud pakette uurides
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK hetktõmmis, mitte ajakohane API-viide.** Projekti juur `requirements.txt` valib nüüd uuemad
> paketiversioonid kui selles dokumenteeritud üleviimises. Kasuta seda kursuse keskkonnas ning tutvu
> praeguse [Foundry integratsiooni juhendiga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> ja [mudelipakkuja juhendiga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> enne SDK-kutsete uuendamist. Allpool toodud enne-/ja pärast-üleviimise näited on ajaloolised üleviimisnäited.

Praeguse kursuse jaoks paigalda komponendipaketid failis [requirements.txt](../../requirements.txt).
Eelkõige ära vii üle allolevas tabelis toodud vana `client.get_toolbox()` kutset:
kasuta selle asemel [käivitatavat Toolboxi tarbijat](../../lesson-6-toolbox/toolbox_agent.py).
Versioonitud agendiressursside, mitte kohalike raamistikupõhiste agentide puhul võrdle
[salvestatud prompti ja hallatava harness'i näiteid](./lesson-2-agent-development/saved-agents/README.md)
koos [majutatud käituskeskkonnaga](./lesson-4-agentdeployment/README.md).

> **Miks see oluline on:** seoses kaubamärgi muutmisega nimeks **Microsoft Foundry**, muutus kliendiliides
> vanadest `agent_framework.azure` (vanadest `AzureAI*` klassidest) asemele **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Vanad tipptaseme majutatud tööriistaklassid
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) eemaldati; majutatud
> tööriistad luuakse nüüd **kliendist** kaudu `get_*_tool(...)` tehasemeetodite abil.

---

## 1. Impordi- ja kliendivastendused

| Vana (kursuse näidised) | Uus (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → tagastab `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (kliendipoolne MCP) | muutmata — endiselt `from agent_framework import MCPStreamableHTTPTool` |

**Voliparameetri nimi muutus:** vanad kliendid kasutasid `async_credential=...`;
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

## 3. Enne / pärast — üks agent majutatud MCP-tööriistaga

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

## 4. Enne / pärast — majutatud failiotsing (vektorsalv)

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

`asyncio.get_event_loop()` on aegunud. Eelista majutatud `client.get_mcp_tool(...)`
(ilma käsitsi ühendamata)või kui pead kasutama kliendipoolset `MCPStreamableHTTPTool`siis ümbritse see
kontekstiga `asyncio.run(...)` või `async with` kontekstiga.

---

## 6. Täpsemad liidesed üleviimise ajal

| Võimekus | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Vaadeldavus / hindamine** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Majutatud agendi käituskeskkond** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Märkus.** Ülaltoodud näidete import ja signatuurid kontrolliti 2026. aasta juuli pakettide põhjal.
> Otsast lõpuni käivitamiseks on lisaks vaja Microsoft Foundry projekti ja juurutatud vestlusmudelit
> ning (failiotsingu jaoks) täidetud vektorsalve.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->