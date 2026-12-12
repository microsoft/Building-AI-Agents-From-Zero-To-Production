# Guia de migração — Microsoft Foundry Agent Framework (julho de 2026)

Este guia mapeia a superfície do SDK para a qual os exemplos do curso foram originalmente escritos
para os pacotes do Microsoft Agent Framework usados na **migração de julho de 2026**. Cada mapeamento e
assinatura abaixo foi verificado naquele momento por meio da introspecção dos pacotes instalados
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **instantâneo do SDK, não uma referência atual da API.** O arquivo raiz `requirements.txt` agora seleciona versões mais recentes dos
> pacotes do que esta migração registrada. Use-o para o ambiente do curso e consulte
> a [referência atual de integração do Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> e a [referência de provedores de modelos](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> antes de atualizar as chamadas do SDK. Os exemplos de antes/e depois abaixo são exemplos históricos de migração.

Para o curso atual, instale os pacotes de componentes listados em [requirements.txt](../../requirements.txt).
Em particular, não porte a antiga `client.get_toolbox()` chamada da tabela abaixo:
use o [consumidor executável do Toolbox](../../lesson-6-toolbox/toolbox_agent.py).
Para recursos de agente com versão, em vez de agentes locais do framework, compare os exemplos de
[prompt salvo e harness gerenciado](./lesson-2-agent-development/saved-agents/README.md)
com o [runtime hospedado](./lesson-4-agentdeployment/README.md).

> **Por que isso importa:** com a mudança de marca para **Microsoft Foundry**, a superfície do cliente mudou
> de `agent_framework.azure` (as antigas `AzureAI*` classes) para **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). As antigas classes de ferramentas hospedadas de nível superior foram removidas; as ferramentas hospedadas
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) foram removidas; as ferramentas hospedadas
> agora são criadas **a partir do cliente** por meio de `get_*_tool(...)` métodos de fábrica.

---

## 1. Mapeamento de imports e clientes

| Antigos (exemplos do curso) | Novos (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → retorna `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP do lado do cliente) | inalterado — ainda `from agent_framework import MCPStreamableHTTPTool` |

**Parâmetro de credencial renomeado:** os clientes antigos recebiam `async_credential=...`;
`FoundryChatClient` recebe `credential=...`.

---

## 2. Assinaturas verificadas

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

## 3. Antes / e depois — um único agente com uma ferramenta MCP hospedada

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

**Depois** (Microsoft Foundry):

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

## 4. Antes / e depois — pesquisa de arquivos hospedada (com armazenamento vetorial)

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

**Depois**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Padrão assíncrono obsoleto

**Antes** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` está obsoleto. Prefira o padrão hospedado `client.get_mcp_tool(...)`
(sem conexão manual), ou, se precisar usar o padrão do lado do cliente `MCPStreamableHTTPTool`, envolva-o
em um `asyncio.run(...)` ou em um contexto `async with` de contexto.

---

## 6. Superfícies avançadas na época da migração

| Recurso | Importação |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observabilidade / avaliação** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **runtime de agente hospedado** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Observação.** Estes exemplos tiveram seus imports e assinaturas verificados em relação aos pacotes de julho de 2026 listados acima.
> A execução de ponta a ponta também requer um projeto do Microsoft Foundry, um modelo de chat
> implantado e (para pesquisa de arquivos,) um armazenamento vetorial preenchido.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->