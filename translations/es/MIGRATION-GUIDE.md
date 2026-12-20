# Guía de migración — Microsoft Foundry Agent Framework (julio de 2026)

Esta guía relaciona la superficie del SDK para la que se escribieron originalmente los ejemplos del curso
con los paquetes de Microsoft Agent Framework que se usan para la **migración de julio de 2026**. Cada correspondencia y
firma que aparece a continuación se verificó en ese momento mediante la inspección de los paquetes instalados
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **instantánea del SDK, no una referencia de la API actual.** La raíz `requirements.txt` ahora selecciona versiones más recientes de los
> paquetes que las de esta migración documentada. Úsala para el entorno del curso y consulta
> la [referencia actual de integración de Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> y la [referencia de proveedores de modelos](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> antes de actualizar las llamadas al SDK. Los ejemplos de antes/y después que aparecen a continuación son ejemplos históricos de migración.

Para el curso actual, instala los paquetes de componentes en [requirements.txt](../../requirements.txt).
En particular, no traslades la antigua `client.get_toolbox()` llamada de la tabla siguiente:
usa el [consumidor ejecutable de Toolbox](../../lesson-6-toolbox/toolbox_agent.py).
Para recursos de agente versionados, en lugar de agentes locales del framework, compara los ejemplos de
[prompts guardados y arneses administrados](./lesson-2-agent-development/saved-agents/README.md)
con el [runtime alojado](./lesson-4-agentdeployment/README.md).

> **Por qué esto importa:** con el cambio de marca a **Microsoft Foundry**, la interfaz del cliente pasó
> de `agent_framework.azure` (las antiguas `AzureAI*` clases) a **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Las antiguas clases de herramientas alojadas de nivel superior
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) se eliminaron; las herramientas alojadas
> ahora se crean **desde el cliente** mediante `get_*_tool(...)` métodos de fábrica.

---

## 1. Correspondencia de importaciones y clientes

| Antiguos (ejemplos del curso) | Nuevos (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → devuelve `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP del lado del cliente) | sin cambios — sigue `from agent_framework import MCPStreamableHTTPTool` |

**Se cambió el nombre del parámetro de credenciales:** los clientes antiguos recibían `async_credential=...`;
`FoundryChatClient` recibe `credential=...`.

---

## 2. Firmas verificadas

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

## 3. Antes / y después: un único agente con una herramienta MCP alojada

**Antes** (`azure-learning-agent.py`):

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

**Después** (Microsoft Foundry):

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

## 4. Antes / y después: búsqueda de archivos alojada (almacén de vectores)

**Antes** (`employee-search-agent.py`):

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

**Después**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Patrón asíncrono obsoleto

**Antes** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` está obsoleto. Es preferible usar la herramienta alojada `client.get_mcp_tool(...)`
(sin conexión manual), o, si tienes que usar la del lado del cliente `MCPStreamableHTTPTool`, envuélvela
en `asyncio.run(...)` o en un contexto `async with` de contexto.

---

## 6. Interfaces avanzadas disponibles en el momento de la migración

| Capacidad | Importación |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Memoria de Foundry** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observabilidad / evaluación** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Runtime de agente alojado** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Nota.** Estos fragmentos se verificaron en cuanto a importaciones y firmas con los paquetes de julio de 2026 indicados anteriormente.
> La ejecución integral también requiere un proyecto de Microsoft Foundry y un modelo de chat
> implementado, y (para la búsqueda de archivos) un almacén de vectores con datos.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->