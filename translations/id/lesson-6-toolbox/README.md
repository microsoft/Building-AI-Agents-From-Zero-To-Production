# Pelajaran 6: Microsoft Toolbox — Alat Terkelola untuk Agen

Oleh [Pelajaran 5](../lesson-5-hosted-agents-production/README.md) agen yang Anda host berjalan di
lingkungan produksi dengan konfigurasi penyimpanan dan tata kelola yang dibutuhkan organisasi Anda. Namun, lihat kembali
agen Pelajaran 4: setiap alat **ditulis langsung dalam kode** ke dalam `main.py` — URL MCP Microsoft Learn, penyimpanan vektor pencarian file, dan sebagainya. Cara itu berfungsi untuk satu agen. Namun, cara tersebut
tidak **dapat** diskalakan untuk
organisasi dengan puluhan agen dan tim.

Pelajaran ini memperkenalkan **Microsoft Toolbox**: cara Foundry memungkinkan Anda menentukan sekumpulan
alat **sekali**, mengelolanya **secara terpusat**, dan menyediakannya bagi agen mana pun melalui satu endpoint yang **tunggal dan
terkelola**. Layanan [Toolbox tersedia secara umum](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
status rilis alat individual dan integrasi klien dapat berbeda.

## Tujuan Pembelajaran

Di akhir pelajaran ini, Anda akan dapat:

- Menjelaskan masalah penyebaran alat yang ingin diatasi Toolbox.
- Menjelaskan cara membangun, menemukan, menggunakan, dan mengatur alat toolbox.
- **Membangun** versi toolbox dengan Foundry SDK.
- **Menggunakan** toolbox dari agen Microsoft Agent Framework lokal melalui satu endpoint MCP.
- Menggunakan **penerapan versi** untuk merilis perubahan alat tanpa mengubah kode agen atau melakukan deployment ulang.
- Menerapkan **tata kelola**: RBAC, penyisipan kredensial, dan kebijakan perlindungan (RAI) .

---

## Prasyarat

1. Telah menyelesaikan [Pelajaran 4](../lesson-4-agentdeployment/README.md) dan idealnya
   [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).
2. Proyek **Microsoft Foundry** dengan izin untuk membuat dan mengelola sumber daya toolbox.
3. **Azure CLI** sudah diautentikasi: `az login`. Contoh ini meminta token untuk
   `https://ai.azure.com/.default` menggunakan identitas pengembang Anda.
4. **Python 3.12+** dengan dependensi kursus telah terpasang (`python -m pip install -r requirements.txt`
   dari direktori akar repositori).
5. Deployment model (misalnya `gpt-5.1`). Di direktori akar `.env`, tetapkan `FOUNDRY_PROJECT_ENDPOINT`
   ke endpoint proyek Anda dan `FOUNDRY_MODEL` ke nama **deployment**.

---

## 1. Masalahnya: penyebaran alat

Satu agen dapat bergantung pada banyak alat — API REST, server MCP, konektor, dan alur kerja — yang masing-masing
memiliki model autentikasi dan tim penanggung jawab sendiri. Saat skala penggunaan meluas di seluruh organisasi:

- Tim **mengimplementasikan ulang alat yang sama** secara mandiri.
- **Kredensial diduplikasi** di berbagai agen dan repositori.
- **Tata kelola menjadi tidak konsisten** — setiap agen menerapkan (atau melupakan) kebijakan sendiri.
- Selain itu, **visibilitas sangat terbatas** atas alat yang tersedia atau siapa yang menggunakannya.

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

Perusahaan sudah memiliki infrastrukturnya — gateway, brankas kredensial, kebijakan, dan observabilitas.
Yang belum tersedia adalah pengalaman pengembang yang mengemas semua itu menjadi sesuatu yang **dapat digunakan kembali,
mudah ditemukan, dan terkelola secara default**. Itulah Toolbox.

---

## 2. Apa itu Toolbox

Sebuah **Toolbox** adalah sumber daya Foundry **terkelola**. Anda menentukan sekumpulan alat terkurasi sekali, mengelolanya
secara terpusat di Foundry, lalu menyediakannya melalui **satu endpoint yang kompatibel dengan MCP** yang dapat digunakan oleh agen mana pun. Saat runtime, platform menangani
penyisipan kredensial, penyegaran token, dan **penegakan kebijakan perusahaan
.**.

Karena toolbox merupakan sumber daya terkelola, Anda dapat menambahkan, menghapus, atau mengonfigurasi ulang alat **tanpa
mengubah kode dalam agen** — agen selalu terhubung ke endpoint yang sama.

Gambaran umum [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
menjelaskan empat cara bekerja dengan alat:

| Pilar | Fungsi yang disediakan |
|--------|-----------------|
| **Membangun** | Pilih alat, konfigurasikan koneksinya, lalu terbitkan versi. |
| **Menemukan** | Gunakan pencarian alat untuk menemukan alat yang relevan tanpa mencantumkan setiap definisi dalam setiap permintaan model. |
| **Menggunakan** | Hubungkan agen ke satu endpoint yang kompatibel dengan MCP untuk menemukan dan memanggil alat. |
| **Mengatur** | Kelola akses, kebijakan, dan promosi versi secara terpusat. |

Antarmuka penggunaan ini bersifat **terbuka**: runtime atau klien apa pun yang kompatibel dengan MCP dapat menggunakan toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio, atau
kode kustom.

Toolbox dapat digunakan bersama oleh berbagai jenis agen, bukan hanya untuk agen yang di-host.
Agen prompt yang menggunakan harness Microsoft Copilot **(pratinjau)** dapat memanggil toolbox, tetapi identitas instansnya sendiri
memerlukan peran **Foundry User** pada proyek, terpisah dari peran pengguna Anda.
Tetapkan peran itu hanya setelah agen tersedia; lihat
[prasyarat identitas harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Jenis alat yang dapat dimuat toolbox

Pencarian Web · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agen-ke-Agen
(A2A)** · Fabric IQ · Pencarian Alat · Work IQ · Otomatisasi Browser · referensi Skill (pratinjau), serta kebijakan
**Guardrail (RAI) yang** diterapkan pada lapisan toolbox.

> **Tips:** Gunakan nama yang berbeda dan deskripsi yang jelas agar model dapat membedakan alat-alat serupa.
> Periksa [panduan toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> untuk mengetahui dukungan berdasarkan alat, wilayah, model, dan klien.

---

## 3. Membangun toolbox

Dengan `azure-ai-projects` paket kursus, gunakan `project.toolboxes.create_version` dan kelas alat khusus
untuk toolbox. Contoh berikut menerbitkan versi yang berisi pencarian dokumentasi Microsoft Learn yang hanya dapat dibaca.
Microsoft Learn **Menjalankannya akan menulis ke proyek Foundry Anda.**. Jika Anda sudah
memiliki toolbox, lewati langkah ini dan gunakan endpoint konsumennya.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

Server MCP Learn publik tidak memerlukan kredensial ke layanan hilir. Untuk server yang dilindungi,
konfigurasikan **koneksi Foundry** dan rujuk `project_connection_id`-nya; jangan taruh API
key dalam agen Anda. Anda juga dapat mengelola toolbox dengan REST API, `azd`atau Foundry Toolkit.

---

## 4. Menggunakan toolbox dari agen Anda

Toolbox menyediakan **endpoint MCP**. Ada dua pola:

| Peran | Endpoint | Kapan digunakan |
|------|----------|-------------|
| **Konsumen toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Menghubungkan agen. Selalu menyajikan **versi default**. |
| **Pengembang toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Menguji versi tertentu sebelum mempromosikannya. |

> **Hubungkan agen ke endpoint *konsumen* Karena endpoint ini selalu menyajikan versi default, Anda.** dapat mempromosikan versi baru
> tanpa mengubah kode agen atau melakukan deployment ulang **.**.

### Hubungkan agen lokal

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) menggunakan `FoundryToolbox`, yang disediakan oleh paket
prarilis `agent-framework-foundry-hosting` . Tidak seperti alat MCP yang di-host dan dipanggil oleh layanan model,
adaptor ini berjalan dalam proses agen Anda. Adaptor ini mengautentikasi **baik** penemuan alat maupun pemanggilan alat
serta memetakan pengaturan persetujuan per alat pada toolbox ke permintaan persetujuan Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Tetapkan variabel ini di direktori akar `.env`. Gunakan endpoint HTTPS tepercaya milik toolbox Anda sendiri:
adaptor mengirimkan token bearer Foundry ke URL tersebut.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Lakukan verifikasi terlebih dahulu.** Gunakan klien MCP terautentikasi dengan endpoint **khusus versi** dan
> `tools/list` untuk memeriksa nama alat. Pencantuman membuktikan penemuan, bukan akses ke layanan hilir: uji pemanggilan alat
> hanya-baca sebelum mempromosikan versi.

### Jalankan contoh penggunaan

Dari direktori akar repositori:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Buka URL DevUI lokal yang ditampilkan untuk port **8096**. Jika diminta, gunakan token DevUI yang ditampilkan di
terminal Anda; token itu hanya berlaku untuk sesi lokal ini. Untuk contoh di atas, minta “Cari di Microsoft
Learn prasyarat untuk toolbox Foundry.” Tinjau nama dan argumen alat sebelum
menyetujui pencarian. Jika penemuan atau pemanggilan mengembalikan `401` atau `403`, periksa identitas mana yang
mengakses toolbox dan, secara terpisah, koneksi mana yang mengakses layanan hilirnya.

Untuk memeriksa konfigurasi contoh **tanpa Azure,**, jalankan `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Contoh ini menggunakan server MCP loopback dan token sintetis, bukan proyek Foundry.

---

## 5. Penerapan versi: merilis perubahan alat dengan aman

Penerapan versi Toolbox memberi Anda kendali eksplisit atas kapan perubahan mulai berlaku:

1. **Buat** versi toolbox baru dengan kumpulan alat yang telah diperbarui.
2. **Uji** versi tersebut menggunakan endpoint khusus versi (pengembang) .
3. **Promosikan** versi tersebut ke `default_version` saat Anda siap.

Setiap agen yang diarahkan ke endpoint **konsumen** akan otomatis menggunakan versi yang dipromosikan — **tanpa
perubahan kode dan tanpa deployment ulang**. (Versi pertama yang Anda buat otomatis dipromosikan menjadi versi default.)

Ini setara dengan deployment biru/hijau untuk tata kelola alat: Anda memvalidasi perubahan secara terpisah,
lalu mengubah versi default untuk semua konsumen sekaligus.

---

## 6. Tata kelola: cara Toolbox meningkatkan kontrol

Toolbox **dikelola secara default**. Berikut mekanisme tata kelola yang perlu Anda ketahui:

- **RBAC.** Berikan peran **Foundry User** pada proyek toolbox kepada **pengembang** yang
  mengelola versi dan, untuk alur OAuth, kepada setiap **pengguna akhir** yang identitasnya diproksikan.
  Agen prompt juga memerlukan penetapan peran pada identitas instansnya sendiri. Untuk agen yang di-host,
  verifikasikan identitas pemanggil dan persyaratan autentikasi koneksi, alih-alih menganggap
  izin pengembang Anda otomatis berlaku saat runtime.
- **Kredensial terpusat.** Kredensial alat disimpan dalam **koneksi**, Foundry, bukan dalam kode agen
  atau `.env` file. Platform menyisipkannya dan menyegarkan token saat runtime.
- **Guardrail (kebijakan RAI).** Lampirkan kebijakan AI yang bertanggung jawab bernama ke versi toolbox melalui
  `policies.rai_config.rai_policy_name`. Kebijakan ini berjalan pada **lapisan toolbox**, secara terpisah dari
  filter konten tingkat model, dengan menyaring masukan dan keluaran alat.
- **Persetujuan MCP.** `tools/list` melaporkan kebijakan per alat. Endpoint toolbox **tidak**
  memblokir `tools/call` permintaan untuk `require_approval="always"`: **runtime agen** harus berhenti sejenak dan menunggu
  keputusan pengguna sebelum setiap pemanggilan. Jangan timpa kebijakan metadata adaptor dengan pengaturan umum “jangan pernah minta persetujuan”. Lihat
  informasi tentang [Menerapkan persetujuan alat](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Jaringan privat.** Toolbox mendukung konfigurasi jaringan virtual bagi perusahaan yang ingin
  menjaga lalu lintas tetap berada di dalam jaringan mereka.
- **Visibilitas.** Karena alat dikatalogkan secara terpusat, Anda akhirnya memiliki inventaris tentang apa yang
  tersedia dan siapa yang menggunakannya.

---

## Latihan praktik

1. **Memfaktorkan ulang Pelajaran 4.** Agen Pelajaran 4 menulis alat MCP Microsoft Learn langsung dalam kode. Buat sketsa bagaimana Anda
   akan memindahkan alat itu ke dalam `agent-tools` toolbox dan mengarahkan ulang `main.py` ke konsumen toolbox
   endpoint. Apa yang berubah dalam `main.py`? Apa yang tidak lagi disimpan di sana?
2. **Merancang peningkatan versi.** Anda perlu menambahkan alat Pencarian Web ke toolbox aktif yang digunakan oleh lima
   agen. Jelaskan urutan buat → uji → promosikan dan mengapa tidak satu pun dari kelima agen tersebut
   perlu di-deploy ulang.
3. **Memilih identitas autentikasi.** Untuk agen yang di-host dan memanggil alat MCP berbasis OAuth melalui
   toolbox, sebutkan identitas mana yang memerlukan peran **Foundry User** dan alasannya.
4. **Penempatan guardrail.** Jelaskan perbedaan antara filter konten tingkat model dan
   guardrail toolbox, serta berikan satu skenario yang secara khusus memerlukan guardrail toolbox.

---

## Terkait: skill

Toolbox berbagi **alat** (hal-hal yang dapat dipanggil agen). Sebuah **skill** berbagi **instruksi** (paket pengetahuan berversi yang diikuti agen). [Pelajaran 14](../lesson-14-memory-and-skills/README.md) (pratinjau) membandingkan keduanya dan menunjukkan cara membuat serta menerapkan versi skill.

---

## Sumber daya

- [Membuat, menguji, dan men-deploy toolbox di Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Katalog alat — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — penyedia Microsoft Foundry (alat)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Gambaran umum Guardrails](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Memulai Foundry di VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Gambaran umum Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agen prompt di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Menggunakan harness Microsoft Copilot dengan agen prompt (pratinjau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman harness Microsoft Copilot dan ketahanan agen yang di-host](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agen yang didukung harness Microsoft Copilot di Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan agen deklaratif dan agen mesin kustom untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Sebelumnya:** [Pelajaran 5 — Agen yang Dihosting untuk Produksi](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Berikutnya:** [Pelajaran 7 — Multi-Agen & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->