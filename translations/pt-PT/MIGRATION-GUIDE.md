# Guia de migração — Microsoft Foundry Agent Framework (julho de 2026)

Este guia mapeia a superfície do SDK contra a qual os exemplos do curso foram originalmente escritos
para os pacotes Microsoft Agent Framework utilizados na **migração de julho de 2026**. Cada mapeamento e
assinatura abaixo foi verificado nessa altura através da inspeção dos pacotes instalados
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **instantâneo do SDK, não uma referência atual da API.** A configuração de raiz `requirements.txt` seleciona agora versões mais recentes
> dos pacotes do que as registadas nesta migração. Utilize-a para o ambiente do curso e consulte
> a [referência atual da integração com Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> e a [referência dos fornecedores de modelos](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> antes de atualizar as chamadas ao SDK. Os excertos antes/e depois abaixo são exemplos históricos de migração.

Para o curso atual, instale os pacotes de componentes em [requirements.txt](../../requirements.txt).
Em particular, não adapte a antiga `client.get_toolbox()` chamada da tabela abaixo:
utilize o [consumidor Toolbox executável](../../lesson-6-toolbox/toolbox_agent.py).
Para recursos de agente com versões, em vez de agentes locais do framework, compare os exemplos de
[prompts guardados e harnesses geridos](./lesson-2-agent-development/saved-agents/README.md)
com o [runtime alojado](./lesson-4-agentdeployment/README.md).

> **Porque é que isto é importante:** com a mudança de marca para **Microsoft Foundry**, a superfície do cliente mudou
> de `agent_framework.azure` (as antigas `AzureAI*` classes) para **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). As antigas classes de ferramentas alojadas de nível superior
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) foram removidas; as ferramentas alojadas
> são agora criadas **a partir do cliente** através de `get_*_tool(...)` métodos de fábrica.

---

## 1. Mapeamento de importações e cliente

| Antigos (exemplos do curso) | Novos (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → devolve `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP do lado do cliente) | inalterado — continua a `from agent_framework import MCPStreamableHTTPTool` |

**Parâmetro de credenciais renomeado:** os clientes antigos recebiam `async_credential=...`;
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

## 3. Antes / depois — um único agente com uma ferramenta MCP alojada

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

## 4. Antes / depois — pesquisa de ficheiros alojada (armazenamento vetorial)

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

`asyncio.get_event_loop()` está obsoleto. Prefira a ferramenta alojada `client.get_mcp_tool(...)`
(sem ligação manual), ou, se tiver de utilizar o `MCPStreamableHTTPTool`, envolva-o
num `asyncio.run(...)` ou num `async with` contexto.

---

## 6. Superfícies avançadas na altura da migração

| Funcionalidade | Importação |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Memória do Foundry** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observabilidade / avaliação** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **runtime de agente alojado** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Nota.** Estes excertos foram verificados quanto às importações e assinaturas com os pacotes de julho de 2026 indicados acima.
> A execução de ponta a ponta requer também um projeto do Microsoft Foundry, um modelo de chat implementado
> e (para a pesquisa de ficheiros) um armazenamento vetorial preenchido.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->