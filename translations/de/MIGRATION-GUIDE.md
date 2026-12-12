# Migrationsleitfaden — Microsoft Foundry Agent Framework (Juli 2026)

Dieser Leitfaden ordnet die SDK-Oberfläche, für die die Kursbeispiele ursprünglich geschrieben wurden,
den Microsoft Agent Framework-Paketen zu, die für die **Migration im Juli 2026**. Jede Zuordnung und
Signatur unten wurde damals durch Prüfung der installierten Pakete verifiziert
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK-Snapshot, keine aktuelle API-Referenz.** Das Root-Projekt `requirements.txt` wählt jetzt neuere
> Paketversionen als bei dieser dokumentierten Migration. Verwenden Sie es für die Kursumgebung und konsultieren Sie
> die [aktuelle Foundry-Integrationsreferenz](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> und die [Referenz zu Modellanbietern](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> bevor Sie SDK-Aufrufe aktualisieren. Die Vorher-/Nachher-Codeausschnitte unten sind historische Migrationsbeispiele.

Installieren Sie für den aktuellen Kurs die Komponentenpakete aus [requirements.txt](../../requirements.txt).
Übernehmen Sie insbesondere nicht den alten `client.get_toolbox()` Aufruf aus der Tabelle unten:
Verwenden Sie stattdessen den [ausführbaren Toolbox-Consumer](../../lesson-6-toolbox/toolbox_agent.py).
Vergleichen Sie für versionierte Agent-Ressourcen statt lokaler Framework-Agenten die
[Beispiele für gespeicherte Prompts und verwaltete Harnesses](./lesson-2-agent-development/saved-agents/README.md)
mit der [gehosteten Laufzeit](./lesson-4-agentdeployment/README.md).

> **Warum das wichtig ist:** Mit der Umbenennung in **Microsoft Foundry**, wurde die Client-Schnittstelle
> von `agent_framework.azure` (den alten `AzureAI*` Klassen) auf **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Die alten Hosted-Tool-Klassen der obersten Ebene
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) wurden entfernt; gehostete
> Tools werden jetzt **vom Client** über `get_*_tool(...)` Factory-Methoden erstellt.

---

## 1. Zuordnung von Imports und Clients

| Alt (Kursbeispiele) | Neu (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → gibt zurück `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (clientseitiges MCP) | unverändert – weiterhin `from agent_framework import MCPStreamableHTTPTool` |

**Umbenennung des Credential-Parameters:** Bei den alten Clients war erforderlich: `async_credential=...`;
`FoundryChatClient` erfordert: `credential=...`.

---

## 2. Verifizierte Signaturen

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

## 3. Vorher / nachher — ein einzelner Agent mit einem gehosteten MCP-Tool

**Vorher** (`azure-learning-agent.py`):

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

**Nachher** (Microsoft Foundry):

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

## 4. Vorher / nachher — gehostete Dateisuche (Vektorspeicher)

**Vorher** (`employee-search-agent.py`):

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

**Nachher**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Veraltetes asynchrones Muster

**Vorher** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` ist veraltet. Verwenden Sie vorzugsweise das gehostete `client.get_mcp_tool(...)`
(keine manuelle Verbindung), oder wenn Sie unbedingt das clientseitige `MCPStreamableHTTPTool`verwenden müssen, umschließen Sie es
mit `asyncio.run(...)` oder einem `async with` Kontext.

---

## 6. Erweiterte Schnittstellen zum Zeitpunkt der Migration

| Funktion | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Beobachtbarkeit / Evaluierung** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Laufzeit gehosteter Agenten** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Hinweis.** Diese Codeausschnitte wurden anhand der oben genannten Pakete vom Juli 2026 auf Imports und Signaturen überprüft.
> Für die End-to-End-Ausführung sind außerdem ein Microsoft Foundry-Projekt, ein bereitgestelltes Chat-
> Modell und (für die Dateisuche) ein befüllter Vektorspeicher erforderlich.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->