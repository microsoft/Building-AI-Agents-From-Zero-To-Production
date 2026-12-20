# Panduan Migrasi — Microsoft Foundry Agent Framework (Juli 2026)

Panduan ini memetakan permukaan SDK yang menjadi acuan awal penulisan sampel kursus
ke paket Microsoft Agent Framework yang digunakan untuk **migrasi Juli 2026**. Setiap pemetaan dan
tanda tangan di bawah ini diverifikasi pada saat itu dengan memeriksa paket yang terpasang
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **snapshot SDK, bukan referensi API terkini.** Root `requirements.txt` kini memilih versi paket yang lebih baru
> daripada yang tercatat dalam migrasi ini. Gunakan panduan ini untuk lingkungan kursus, dan lihat
> referensi integrasi Foundry [terkini](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> dan [referensi penyedia model](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> sebelum memperbarui pemanggilan SDK. Cuplikan sebelum/dan sesudah di bawah ini adalah contoh migrasi historis.

Untuk kursus saat ini, instal paket komponen di [requirements.txt](../../requirements.txt).
Secara khusus, jangan porting pemanggilan lama `client.get_toolbox()` dari tabel di bawah ini:
gunakan [konsumen Toolbox yang dapat dijalankan](../../lesson-6-toolbox/toolbox_agent.py).
Untuk resource agen berversi, bukan agen framework lokal, bandingkan contoh
[prompt tersimpan dan harness terkelola](./lesson-2-agent-development/saved-agents/README.md)
dengan [runtime yang di-host](./lesson-4-agentdeployment/README.md).

> **Alasan hal ini penting:** seiring perubahan merek menjadi **Microsoft Foundry**, permukaan klien berubah
> dari `agent_framework.azure` (kelas lama `AzureAI*` ke) ke **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Kelas alat yang di-host tingkat teratas yang lama
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) telah dihapus; alat yang di-host
> kini dibuat **dari klien** melalui `get_*_tool(...)` metode factory.

---

## 1. Pemetaan impor dan klien

| Lama ((sampel kursus)) | Baru ((Microsoft Foundry)) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → mengembalikan `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP sisi klien) | tidak berubah — tetap `from agent_framework import MCPStreamableHTTPTool` |

**Parameter kredensial diganti namanya:** klien lama menerima `async_credential=...`;
`FoundryChatClient` menerima `credential=...`.

---

## 2. Tanda tangan yang diverifikasi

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

## 3. Sebelum / dan sesudah — satu agen dengan alat MCP yang di-host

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

## 4. Sebelum / dan sesudah — pencarian file yang di-host (penyimpanan vektor)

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

## 5. Pola async yang tidak lagi digunakan

**Sebelum** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` tidak lagi digunakan. Sebaiknya gunakan `client.get_mcp_tool(...)`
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
| **Runtime agen yang di-host** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Catatan.** Cuplikan ini diverifikasi impor dan tanda tangannya terhadap paket Juli 2026 di atas.
> Eksekusi menyeluruh juga memerlukan proyek Microsoft Foundry, sebuah chat
> model yang telah diterapkan, dan (untuk pencarian file) penyimpanan vektor yang telah diisi.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->