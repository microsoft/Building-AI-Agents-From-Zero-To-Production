# Taşıma Kılavuzu — Microsoft Foundry Agent Framework (Temmuz 2026)

Bu kılavuz, kurs örneklerinin başlangıçta hedeflediği SDK arayüzünü
Microsoft Agent Framework paketlerine **Temmuz 2026 geçişi**. Her eşleme ve
aşağıdaki imza, o tarihte kurulu paketler incelenerek doğrulandı
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK anlık görüntüsüdür; güncel bir API başvurusu değildir.** Kök `requirements.txt` artık daha yeni
> paket sürümlerini seçiyor. Bu kaydedilmiş geçişi kurs ortamı için kullanın ve SDK çağrılarını güncellemeden önce
> şu [güncel Foundry entegrasyon başvurusuna](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> ve [model sağlayıcı başvurusuna](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> başvurun. Aşağıdaki önce/sonra parçacıkları, geçmişe ait geçiş örnekleridir.

Mevcut kurs için bileşen paketlerini [requirements.txt](../../requirements.txt).
Özellikle, aşağıdaki tablodaki eski `client.get_toolbox()` çağrısını taşımayın:
bunun yerine [çalıştırılabilir Toolbox tüketicisini](../../lesson-6-toolbox/toolbox_agent.py).
Yerel framework aracıları yerine sürümlenmiş aracı kaynakları için, şunları karşılaştırın:
[kaydedilmiş istem ve yönetilen harness örneklerini](./lesson-2-agent-development/saved-agents/README.md)
şununla: [barındırılan çalışma zamanı](./lesson-4-agentdeployment/README.md).

> **Bunun önemi:** yeniden markalanmasıyla **Microsoft Foundry**, istemci arayüzü taşındı
> şuradan `agent_framework.azure` (eski `AzureAI*` sınıflarından) şuraya **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Eski üst düzey barındırılan araç sınıfları
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) kaldırıldı; barındırılan
> araçlar artık **istemci üzerinden** fabrika yöntemleriyle `get_*_tool(...)` oluşturuluyor.

---

## 1. İçe aktarma ve istemci eşlemesi

| Eski (kurs örnekleri) | Yeni (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → döndürür `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (istemci tarafı MCP) | değişmedi — hâlâ `from agent_framework import MCPStreamableHTTPTool` |

**Kimlik bilgisi parametresinin adı değiştirildi:** eski istemciler alıyordu `async_credential=...`;
`FoundryChatClient` alır `credential=...`.

---

## 2. Doğrulanmış imzalar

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

## 3. Önce / sonra — barındırılan MCP aracına sahip tek bir aracı

**Önce** (`azure-learning-agent.py`):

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

**Sonra** (Microsoft Foundry):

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

## 4. Önce / sonra — barındırılan dosya araması (vektör deposu)

**Önce** (`employee-search-agent.py`):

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

**Sonra**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Kullanımdan kaldırılmış eşzamansız kalıp

**Önce** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` kullanımdan kaldırıldı. Barındırılan `client.get_mcp_tool(...)`
(manuel bağlantı gerektirmeyeni)ya da istemci tarafındakini kullanmanız gerekiyorsa `MCPStreamableHTTPTool`sarmalayın
içinde `asyncio.run(...)` veya bir `async with` bağlamında.

---

## 6. Geçiş sırasındaki gelişmiş arayüzler

| Yetenek | İçe aktarma |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Gözlemlenebilirlik / değerlendirme** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Barındırılan aracı çalışma zamanı** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Not.** Bu parçacıkların içe aktarma ve imza doğrulamaları yukarıdaki Temmuz 2026 paketlerine göre yapıldı.
> Uçtan uca çalıştırma için ayrıca bir Microsoft Foundry projesi, dağıtılmış bir sohbet
> modeli ve (dosya araması için) doldurulmuş bir vektör deposu gerekir.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->