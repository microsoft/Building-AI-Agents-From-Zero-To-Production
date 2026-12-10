# Pelajaran 6: Microsoft Toolbox — Alat Terkelola untuk Agen

Oleh [Pelajaran 5](../lesson-5-hosted-agents-production/README.md) agen yang dihosting berjalan di
produksi dengan sikap penyimpanan dan tata kelola yang dibutuhkan organisasi Anda. Namun, lihat kembali
agen dari Pelajaran 4: setiap alat **dikodekan secara permanen** ke dalam `main.py` — URL MCP Microsoft Learn, penyimpanan vektor pencarian
file, dan sebagainya. Cara ini berhasil untuk satu agen. Namun, cara ini **tidak** dapat diskalakan ke
organisasi dengan puluhan agen dan tim.

Pelajaran ini memperkenalkan **Microsoft Toolbox**: cara Foundry memungkinkan Anda menentukan sekumpulan
alat **sekali**, mengelolanya **secara terpusat**, dan menyediakannya bagi agen mana pun melalui satu **endpoint
yang dikelola**.

## Tujuan Pembelajaran

Di akhir pelajaran ini, Anda akan mampu:

- Menjelaskan masalah proliferasi alat yang diatasi Toolbox.
- Menguraikan **Membangun** dan **Menggunakan** pilar serta jenis alat yang dapat dimuat dalam toolbox.
- **Membangun** versi toolbox dengan Foundry SDK.
- **Menggunakan** toolbox dari agen yang dihosting Microsoft Agent Framework melalui satu endpoint MCP.
- Menggunakan **pembuatan versi** untuk merilis perubahan alat tanpa perubahan kode agen atau penerapan ulang.
- Menerapkan **tata kelola**: RBAC, injeksi kredensial, dan kebijakan pagar pembatas (RAI) .

---

## Prasyarat

1. Menyelesaikan [Pelajaran 4](../lesson-4-agentdeployment/README.md) dan idealnya
   [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).
2. Proyek **Microsoft Foundry** dengan izin untuk membuat dan mengelola sumber daya toolbox.
3. **Azure CLI** sudah diautentikasi: `az login`. API toolbox Foundry memerlukan
   `https://ai.azure.com/.default` cakupan token (yang ditampilkan dalam kode di bawah).
4. **Python 3.12+** dengan dependensi kursus terpasang (`pip install -r ../requirements.txt`).
5. Penerapan model yang masih berlaku dan belum dihentikan (misalnya `gpt-5.1`). Hindari GPT-4o yang sudah dihentikan / GPT-4.1.

---

## 1. Masalah: proliferasi alat

Satu agen dapat bergantung pada banyak alat — API REST, server MCP, konektor, dan alur — masing-masing
dengan model autentikasi dan tim pemiliknya sendiri. Saat Anda melakukan penskalaan di seluruh organisasi:

- Tim **menerapkan ulang alat yang sama** secara mandiri.
- **Kredensial diduplikasi** di berbagai agen dan repositori.
- **Tata kelola menjadi tidak konsisten** — setiap agen menerapkan (atau melupakan) kebijakannya sendiri.
- Visibilitas **yang tersedia sangat terbatas** mengenai alat yang ada atau siapa yang menggunakannya.

Pengembang terhambat — bukan karena modelnya tidak mampu, melainkan karena **integrasi alat menjadi
hambatan utama**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Perusahaan sudah memiliki infrastrukturnya — gateway, brankas kredensial, kebijakan, observabilitas.
Yang belum tersedia adalah pengalaman pengembang yang mengemasnya menjadi sesuatu yang **dapat digunakan kembali,
mudah ditemukan, dan dikelola secara default**. Itulah Toolbox.

---

## 2. Apa itu Toolbox

Sebuah **Toolbox** adalah **sumber daya Foundry terkelola**. Anda menentukan sekumpulan alat pilihan sekali, mengelolanya
secara terpusat di Foundry, dan menyediakannya melalui **satu endpoint yang kompatibel dengan MCP** yang dapat digunakan oleh agen mana pun. Saat runtime, platform menangani
injeksi kredensial, penyegaran token, dan **penegakan kebijakan perusahaan
.**.

Karena toolbox adalah sumber daya terkelola, Anda dapat menambahkan, menghapus, atau mengonfigurasi ulang alat **tanpa
mengubah kode di agen** — agen selalu terhubung ke endpoint yang sama.

Toolbox mencakup siklus hidup alat melalui empat pilar; **Bangun** dan **Gunakan** tersedia
saat ini:

| Pilar | Status | Fungsi |
|--------|--------|-----------------|
| **Bangun** | Tersedia saat ini | Pilih alat, konfigurasikan autentikasi secara terpusat, dan terbitkan toolbox yang dapat digunakan oleh tim mana pun. |
| **Gunakan** | Tersedia saat ini | Hubungkan agen mana pun ke satu endpoint yang kompatibel dengan MCP untuk menemukan dan memanggil semua alat dalam toolbox secara dinamis. |

Permukaan penggunaannya **terbuka**: runtime atau klien apa pun yang kompatibel dengan MCP dapat menggunakan toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio, atau
kode kustom.

### Jenis alat yang dapat dimuat dalam toolbox

Pencarian Web · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agen-ke-Agen
(A2A)** · Fabric IQ · Pencarian Alat · Work IQ · Otomatisasi Browser · Referensi keterampilan, ditambah
**Pagar pembatas (RAI) kebijakan** yang diterapkan pada lapisan toolbox.

> **Tips:** Tambahkan `description` ke **setiap** alat agar model dapat memilih alat yang tepat. Toolbox
> mengizinkan paling banyak **satu alat tanpa nama untuk setiap jenis** — beri nama unik pada setiap instans tambahan dari jenis yang sama
> yang `name`unik `invalid_payload` , atau Anda akan mendapatkan

---

## 3. Membangun toolbox

Toolbox dikelola menggunakan Foundry SDK (Python/.NET/JavaScript), REST API, `azd`, dan
**Microsoft Foundry Toolkit untuk VS Code**. Berikut pola (`azure-ai-projects`) Python:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

Perhatikan hal yang **tidak** Anda lakukan: tidak ada rahasia di agen. Kredensial disimpan dalam
**koneksi** (`project_connection_id`) Foundry dan diinjeksi oleh platform saat pemanggilan.

> **Catatan pratinjau.** Pengelolaan **Toolbox** (pembuatan/pembaruan versi) adalah kemampuan pratinjau.
> Operasi `project.toolboxes.*` yang ditampilkan di atas tersedia dalam build SDK pratinjau, REST API, `azd`,
> dan **Foundry Toolkit untuk VS Code** — operasi tersebut **tidak** tersedia dalam `azure-ai-projects` yang dipatok
> di bagian lain kursus ini. Anggap cuplikan di atas sebagai gambaran langkah Build; untuk alur dengan klik, buat toolbox di
> portal Foundry **atau** Foundry Toolkit **.**. Langkah
> **Gunakan** di bawah ini berfungsi dengan SDK kursus yang dipatok saat ini.

---

## 4. Menggunakan toolbox dari agen Anda

Toolbox menyediakan **endpoint MCP**. . Ada dua pola:

| Peran | Endpoint | Kapan digunakan |
|------|----------|-------------|
| **Konsumen toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Hubungkan agen. Selalu menyajikan **versi default**. |
| **Pengembang toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Uji versi tertentu sebelum mempromosikannya. |

> **Hubungkan agen ke *konsumen* endpoint.** Karena endpoint ini selalu menyajikan versi default, Anda
> dapat mempromosikan versi baru **tanpa mengubah kode agen atau menerapkannya ulang**.

### Integrasi dengan agen yang dihosting Microsoft Agent Framework

Ingat, agen Pelajaran 4 menambahkan satu alat MCP yang dikodekan secara permanen dengan `client.get_mcp_tool(...)`. Dengan
Toolbox, Anda cukup mengarahkan **satu** `MCPStreamableHTTPTool` ke endpoint toolbox — dan agen
mendapatkan **setiap** alat dalam toolbox, dengan tata kelola terpusat:

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

Catatan yang sesuai `.env` (: gunakan model **terbaru** seperti `gpt-5.1`, **bukan** model yang sudah dihentikan
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **Verifikasi terlebih dahulu.** Sebelum menghubungkan agen secara lengkap, hubungkan SDK klien MCP (`pip install mcp`) ke
> endpoint **khusus versi** dan tampilkan daftar alat untuk memastikan alat dimuat sesuai harapan.

### Jalankan contoh penggunaan

Pelajaran ini menyertakan contoh sisi penggunaan yang dapat dijalankan, [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). Contoh ini menggunakan
pola `FoundryChatClient.get_mcp_tool(...)` yang sama seperti yang dipelajari di Pelajaran 2, tetapi mengarahkan satu alat
MCP ke endpoint **toolbox** Anda — sehingga agen mendapatkan setiap alat yang dikelola dalam toolbox:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

Buka `http://localhost:8096` URL yang dicetak dan ajukan pertanyaan yang menggunakan salah satu alat di
toolbox Anda. Tambahkan atau tingkatkan versi alat di toolbox dan ajukan pertanyaan lagi — **tanpa mengubah
kode ini** — untuk melihat tata kelola terpusat dan pembuatan versi beraksi.

---

## 5. Pembuatan versi: rilis perubahan alat dengan aman

Pembuatan versi Toolbox memberi Anda kendali eksplisit atas kapan perubahan berlaku:

1. **Buat** versi toolbox baru dengan rangkaian alat yang diperbarui.
2. **Uji** versi tersebut melalui endpoint khusus (pengembang) .
3. **Promosikan** versi tersebut ke `default_version` saat Anda siap.

Setiap agen yang diarahkan ke endpoint **konsumen** akan otomatis menggunakan versi yang dipromosikan — **tanpa
perubahan kode, tanpa penerapan ulang**. (Versi pertama yang Anda buat otomatis dipromosikan menjadi versi default.)

Ini adalah padanan tata kelola alat untuk penerapan biru/hijau: Anda memvalidasi perubahan secara terpisah,
lalu mengubah versi default untuk semua konsumen sekaligus.

---

## 6. Tata kelola: cara Toolbox meningkatkan kendali

Toolbox **dikelola secara default**. Berikut aspek tata kelola yang perlu Anda ketahui:

- **RBAC.** Berikan **peran Foundry User** pada proyek kepada setiap identitas: **pengembang** yang
  mengelola versi toolbox, **identitas terkelola agen** (untuk agen yang dihosting dan memanggil alat saat
  runtime), serta, untuk alur OAuth, **pengguna akhir** yang identitasnya diproksikan.
- **Kredensial terpusat.** Kredensial alat disimpan dalam **koneksi**, Foundry,
  bukan di `.env` kode atau file agen. Platform menginjeksi kredensial dan menyegarkan token saat runtime.
- **Pagar pembatas (Kebijakan RAI).** Lampirkan kebijakan AI yang bertanggung jawab bernama ke versi toolbox melalui
  `policies.rai_config.rai_policy_name`. Kebijakan ini berjalan di **lapisan toolbox**, secara terpisah dari filter konten tingkat model mana pun, dengan menyaring input dan output alat.
  serta keluaran alat.
- **Persetujuan MCP.** Kontrol per alat `require_approval` menentukan apakah pemanggilan alat MCP memerlukan persetujuan —
  konsep alur kerja persetujuan yang sama dengan yang Anda lihat di [Pelajaran 5 §7](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **Jaringan privat.** Toolbox mendukung konfigurasi jaringan virtual untuk perusahaan yang
  menjaga lalu lintas tetap berada di dalam jaringan mereka.
- **Visibilitas.** Karena alat dikatalogkan secara terpusat, Anda akhirnya mendapatkan inventaris tentang hal yang
  tersedia dan siapa yang menggunakannya.

---

## Latihan praktik

1. **Refaktor Pelajaran 4.** Agen Pelajaran 4 mengodekan alat MCP Microsoft Learn secara permanen. Buat sketsa cara Anda
   memindahkan alat tersebut ke dalam `agent-tools` toolbox dan mengarahkan ulang `main.py` ke konsumen toolbox
   endpoint. Apa yang berubah di `main.py`? Apa yang tidak lagi disimpan di sana?
2. **Rancang peningkatan versi.** Anda perlu menambahkan alat Pencarian Web ke toolbox aktif yang digunakan oleh lima
   agen. Uraikan urutan buat → uji → promosikan dan jelaskan mengapa tidak satu pun dari kelima agen
   perlu diterapkan ulang.
3. **Pilih identitas autentikasi.** Untuk agen yang dihosting dan memanggil alat MCP berbasis OAuth melalui
   toolbox, sebutkan identitas mana yang memerlukan peran **Foundry User** dan alasannya.
4. **Penempatan pagar pembatas.** Jelaskan perbedaan antara filter konten tingkat model dan pagar pembatas
   toolbox, serta berikan satu skenario ketika Anda secara khusus memerlukan pagar pembatas toolbox.

---

## Sumber daya

- [Membuat, menguji, dan menerapkan toolbox di Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Katalog alat — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — penyedia Microsoft Foundry (alat)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Ikhtisar pagar pembatas](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Memulai dengan Foundry di VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**Sebelumnya:** [Pelajaran 5 — Agen Terhosting untuk Produksi](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Berikutnya:** [Pelajaran 7 — Multi-Agen & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->