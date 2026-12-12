# Panduan Migrasi — Microsoft Foundry Agent Framework (Juli 2026)

Panduan ini memetakan permukaan SDK yang awalnya menjadi acuan penulisan sampel kursus
ke paket Microsoft Agent Framework yang digunakan untuk **migrasi Juli 2026**. Setiap pemetaan dan
signature di bawah ini diverifikasi saat itu dengan menginspeksi paket yang terpasang
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **snapshot SDK, bukan referensi API terkini.** Direktori root `requirements.txt` sekarang memilih versi paket yang lebih baru
> daripada migrasi yang tercatat ini. Gunakan panduan ini untuk lingkungan kursus, dan lihat
> referensi [integrasi Foundry terkini](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> dan [referensi penyedia model](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> sebelum memperbarui pemanggilan SDK. Cuplikan sebelum/sesudah di bawah ini adalah contoh migrasi historis.

Untuk kursus saat ini, instal paket komponen di [requirements.txt](../../requirements.txt).
Secara khusus, jangan porting pemanggilan `client.get_toolbox()` lama dari tabel di bawah ini:
gunakan [konsumen Toolbox yang dapat dijalankan](../../lesson-6-toolbox/toolbox_agent.py).
Untuk sumber daya agen berversi, bukan agen framework lokal, bandingkan
[contoh prompt tersimpan dan harness terkelola](./lesson-2-agent-development/saved-agents/README.md)
dengan [runtime yang dihosting](./lesson-4-agentdeployment/README.md).

> **Mengapa ini penting:** seiring perubahan merek menjadi **Microsoft Foundry**, permukaan klien berpindah
> dari `agent_framework.azure` (kelas `AzureAI*` lama) menjadi **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Kelas alat hosted tingkat teratas yang lama
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) dihapus; alat hosted
> sekarang dibuat **dari klien** melalui `get_*_tool(...)` metode factory.

---

## 1. Pemetaan impor & klien

| Lama (sampel kursus) | Baru (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → menghasilkan `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP sisi klien) | tidak berubah — tetap `from agent_framework import MCPStreamableHTTPTool` |

**Nama parameter kredensial diubah:** klien lama menerima `async_credential=...`;
`FoundryChatClient` menerima `credential=...`.

---

## 2. Signature terverifikasi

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

## 3. Sebelum / sesudah — satu agen dengan alat MCP hosted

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

**Sesudah** (Microsoft Foundry):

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

## 4. Sebelum / sesudah — pencarian file hosted (penyimpanan vektor)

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

**Sesudah**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Pola async yang tidak digunakan lagi

**Sebelum** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` tidak digunakan lagi. Utamakan hosted `client.get_mcp_tool(...)`
(tanpa koneksi manual), atau jika Anda harus menggunakan versi sisi klien `MCPStreamableHTTPTool`, bungkus
dalam `asyncio.run(...)` atau sebuah `async with` konteks.

---

## 6. Permukaan lanjutan pada saat migrasi

| Kapabilitas | Impor |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Observabilitas / evaluasi** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Runtime agen hosted** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Catatan.** Cuplikan ini telah diverifikasi impor dan signature-nya terhadap paket Juli 2026 yang disebutkan di atas.
> Eksekusi menyeluruh juga memerlukan proyek Microsoft Foundry, chat
> model yang telah di-deploy, dan (untuk pencarian file) penyimpanan vektor yang telah terisi.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->