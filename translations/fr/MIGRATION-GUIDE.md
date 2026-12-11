# Guide de migration — Microsoft Foundry Agent Framework (juillet 2026)

Ce guide fait correspondre la surface du SDK sur laquelle les exemples du cours s’appuyaient à l’origine
aux packages Microsoft Agent Framework utilisés pour la **migration de juillet 2026**. Chaque correspondance et
signature ci-dessous a été vérifiée à l’époque en inspectant les packages installés
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **instantané du SDK, et non une référence d’API actuelle.** Le fichier racine `requirements.txt` sélectionne désormais des versions plus récentes
> de packages que celles de cette migration consignée. Utilisez-le pour l’environnement du cours et consultez
> la [référence actuelle sur l’intégration Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> et [la référence sur les fournisseurs de modèles](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> avant de mettre à jour les appels au SDK. Les exemples avant/après ci-dessous sont des exemples historiques de migration.

Pour suivre le cours, installez les packages de composants indiqués dans [requirements.txt](../../requirements.txt).
En particulier, ne transposez pas l’ancien `client.get_toolbox()` appel du tableau ci-dessous :
utilisez le [client consommateur Toolbox exécutable](../../lesson-6-toolbox/toolbox_agent.py).
Pour les ressources d’agent versionnées plutôt que les agents locaux du framework, comparez les
[exemples de prompts enregistrés et de harness gérés](./lesson-2-agent-development/saved-agents/README.md)
à l’ [environnement d’exécution hébergé](./lesson-4-agentdeployment/README.md).

> **Pourquoi c’est important:** avec le changement de marque en **Microsoft Foundry**, la surface du client a migré
> des `agent_framework.azure` (anciennes `AzureAI*` classes) vers **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Les anciennes classes d’outils hébergés de premier niveau
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ont été supprimées ; les outils hébergés
> sont désormais créés **à partir du client** au moyen de `get_*_tool(...)` méthodes de fabrique.

---

## 1. Correspondance des imports et du client

| Ancien (exemples du cours) | Nouveau (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → renvoie `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP côté client) | inchangé — toujours `from agent_framework import MCPStreamableHTTPTool` |

**Paramètre d’identification renommé:** les anciens clients prenaient `async_credential=...`;
`FoundryChatClient` attend `credential=...`.

---

## 2. Signatures vérifiées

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

## 3. Avant / après — un agent unique avec un outil MCP hébergé

**Avant** (`azure-learning-agent.py`):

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

**Après** (Microsoft Foundry):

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

## 4. Avant / après — recherche de fichiers hébergée (stockage vectoriel)

**Avant** (`employee-search-agent.py`):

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

**Après**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Modèle asynchrone obsolète

**Avant** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` est obsolète. Préférez l’outil hébergé `client.get_mcp_tool(...)`
(aucune connexion manuelle requise), ou, si vous devez utiliser la version côté client `MCPStreamableHTTPTool`, encapsulez-le
dans `asyncio.run(...)` ou un `async with` contexte.

---

## 6. Fonctionnalités avancées au moment de la migration

| Fonctionnalité | Importation |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observabilité / évaluation** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **environnement d’exécution d’agent hébergé** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Remarque.** Ces exemples ont été vérifiés pour leurs imports et leurs signatures avec les packages de juillet 2026 indiqués ci-dessus.
> L’exécution de bout en bout nécessite également un projet Microsoft Foundry et un modèle de conversation déployé
> et (pour la recherche de fichiers) un stockage vectoriel alimenté.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->