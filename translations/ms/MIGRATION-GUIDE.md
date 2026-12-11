# Panduan Migrasi — Microsoft Foundry Agent Framework (Julai 2026)

Panduan ini memetakan permukaan SDK yang pada asalnya digunakan oleh sampel kursus
kepada pakej Microsoft Agent Framework yang digunakan untuk **migrasi Julai 2026**. Setiap pemetaan dan
tandatangan di bawah telah disahkan pada masa itu dengan memeriksa pakej yang dipasang
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **Syot kilat SDK, bukan rujukan API semasa.** Fail akar `requirements.txt` kini memilih versi pakej yang lebih baharu daripada
> migrasi yang direkodkan ini. Gunakannya untuk persekitaran kursus, dan rujuk
> rujukan [integrasi Foundry semasa](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> serta [rujukan penyedia model](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> sebelum mengemas kini panggilan SDK. Petikan sebelum/selepas di bawah ialah contoh migrasi sejarah.

Untuk kursus semasa, pasang pakej komponen dalam [requirements.txt](../../requirements.txt).
Khususnya, jangan alihkan yang lama `client.get_toolbox()` panggilan daripada jadual di bawah:
gunakan [pengguna Toolbox yang boleh dijalankan](../../lesson-6-toolbox/toolbox_agent.py).
Untuk sumber ejen berversi dan bukannya ejen rangka kerja setempat, bandingkan
[contoh prompt tersimpan dan harness terurus](./lesson-2-agent-development/saved-agents/README.md)
dengan [runtime dihoskan](./lesson-4-agentdeployment/README.md).

> **Mengapa perkara ini penting:** dengan penjenamaan semula kepada **Microsoft Foundry**, permukaan klien telah berubah
> daripada `agent_framework.azure` (kelas lama `AzureAI*` kelas) kepada **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Kelas alat dihoskan peringkat atas yang lama
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) telah dialih keluar; alat dihoskan
> kini dicipta **daripada klien** melalui `get_*_tool(...)` kaedah kilang.

---

## 1. Pemetaan import & klien

| Lama (sampel kursus) | Baharu (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → memulangkan `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP sisi klien) | tidak berubah — masih `from agent_framework import MCPStreamableHTTPTool` |

**Parameter kelayakan dinamakan semula:** klien lama menerima `async_credential=...`;
`FoundryChatClient` menerima `credential=...`.

---

## 2. Tandatangan yang disahkan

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

## 3. Sebelum / selepas — satu ejen dengan alat MCP dihoskan

**Sebelum** (`azure-learning-agent.py`):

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

**Selepas** (Microsoft Foundry):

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

## 4. Sebelum / selepas — carian fail dihoskan (stor vektor)

**Sebelum** (`employee-search-agent.py`):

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

**Selepas**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Corak async yang tidak digunakan lagi

**Sebelum** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` sudah tidak digunakan lagi. Utamakan yang dihoskan `client.get_mcp_tool(...)`
(tiada sambungan manual), atau jika anda mesti menggunakan sisi klien `MCPStreamableHTTPTool`, bungkusnya
dalam `asyncio.run(...)` atau `async with` konteks.

---

## 6. Permukaan lanjutan pada masa migrasi

| Keupayaan | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Kebolehcerapan / penilaian** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Runtime ejen dihoskan** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Nota.** Petikan ini telah disahkan dari segi import dan tandatangan terhadap pakej Julai 2026 di atas.
> Pelaksanaan hujung ke hujung juga memerlukan projek Microsoft Foundry, model sembang yang digunakan
> dan (untuk carian fail) stor vektor yang telah diisi.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->