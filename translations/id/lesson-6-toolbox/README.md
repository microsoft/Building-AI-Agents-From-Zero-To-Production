# Pelajaran 6&#58; Microsoft Toolbox — Alat Terkelola untuk Agen

Oleh [Pelajaran 5](../lesson-5-hosted-agents-production/README.md) agen Anda yang dihosting berjalan di
lingkungan produksi dengan postur penyimpanan dan tata kelola yang dibutuhkan organisasi Anda&#46; Namun, lihat kembali
agen Lesson 4&#58; setiap alat **dikodekan secara hardcode** ke dalamnya `main.py` — URL MCP Microsoft Learn, penyimpanan vektor pencarian file, dan sebagainya&#46; Cara ini berfungsi untuk satu agen&#46; Namun, cara ini
tidak **dapat** diskalakan untuk
organisasi dengan puluhan agen dan tim&#46;

Pelajaran ini memperkenalkan **Microsoft Toolbox**: cara Foundry memungkinkan Anda menentukan sekumpulan
alat **sekali**, mengelolanya **secara terpusat**, dan menyediakannya kepada agen mana pun melalui satu **titik akhir
yang dikelola**. Layanan [Toolbox tersedia secara umum](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
setiap alat dan integrasi klien dapat memiliki status rilis yang berbeda&#46;

## Tujuan Pembelajaran

Di akhir pelajaran ini, Anda akan dapat&#58;

- Menjelaskan masalah penyebaran alat yang diatasi Toolbox&#46;
- Menjelaskan cara membuat, menemukan, menggunakan, dan mengelola alat toolbox&#46;
- **Membuat** versi toolbox dengan Foundry SDK&#46;
- **Menggunakan** toolbox dari agen Microsoft Agent Framework lokal melalui satu titik akhir MCP&#46;
- Menggunakan **pembuatan versi** untuk merilis perubahan alat tanpa perubahan kode agen atau penerapan ulang&#46;
- Menerapkan **tata kelola**: RBAC, penyisipan kredensial, dan kebijakan (RAI) &#46;

---

## Prasyarat

1. Telah menyelesaikan [Lesson 4](../lesson-4-agentdeployment/README.md) dan sebaiknya juga
   [Lesson 5](../lesson-5-hosted-agents-production/README.md).
2. Proyek **Microsoft Foundry** dengan izin untuk membuat dan mengelola sumber daya toolbox&#46;
3. **Azure CLI** yang telah diautentikasi&#58; `az login`&#46; Contoh ini meminta token untuk
   `https://ai.azure.com/.default` menggunakan identitas pengembang Anda&#46;
4. **Python 3.12+** dengan dependensi kursus telah terpasang (`python -m pip install -r requirements.txt`
   dari direktori akar repositori).
5. Penerapan model (misalnya `gpt-5.1`)&#46; Di direktori akar `.env`, tetapkan `FOUNDRY_PROJECT_ENDPOINT`
   ke titik akhir proyek Anda dan `FOUNDRY_MODEL` ke **nama penerapan**.

---

## 1&#46; Masalah&#58; penyebaran alat

Satu agen dapat bergantung pada banyak alat — API REST, server MCP, konektor, dan alur — masing&#45;masing
dengan model autentikasi dan tim penanggung jawabnya sendiri&#46; Saat Anda memperluas penggunaan di seluruh organisasi&#58;

- Tim **menerapkan ulang alat yang sama** secara mandiri&#46;
- **Kredensial diduplikasi** di antara agen dan repositori&#46;
- **Tata kelola menjadi tidak konsisten** — setiap agen menerapkan (atau melupakan) kebijakannya sendiri&#46;
- Selain itu, **visibilitasnya minim** terhadap alat apa saja yang tersedia atau siapa yang menggunakannya&#46;

Pengembang terhambat — bukan karena model tidak mumpuni, tetapi karena **integrasi alat menjadi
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

Perusahaan sebenarnya sudah memiliki infrastrukturnya — gateway, brankas kredensial, kebijakan, dan observabilitas&#46;
Yang belum tersedia adalah pengalaman pengembang yang mengemas semua itu menjadi sesuatu yang **dapat digunakan kembali,
mudah ditemukan, dan dikelola secara default**. Itulah Toolbox&#46;

---

## 2&#46; Apa itu Toolbox

Sebuah **Toolbox** adalah sebuah **sumber daya Foundry terkelola**. Anda menentukan sekumpulan alat pilihan satu kali, mengelolanya
secara terpusat di Foundry, dan menyediakannya melalui **satu titik akhir yang kompatibel dengan MCP** yang dapat digunakan oleh agen mana pun&#46; Saat berjalan, platform menangani
penyisipan kredensial, penyegaran token, dan **penerapan kebijakan perusahaan
&#46;**.

Karena toolbox adalah sumber daya terkelola, Anda dapat menambahkan, menghapus, atau mengonfigurasi ulang alat **tanpa
mengubah kode di agen Anda** — agen selalu terhubung ke titik akhir yang sama&#46;

Gambaran umum [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
menjelaskan empat cara bekerja dengan alat&#58;

| Pilar | Fungsi |
|--------|-----------------|
| **Membangun** | Memilih alat, mengonfigurasi koneksinya, dan menerbitkan versi&#46; |
| **Menemukan** | Menggunakan pencarian alat untuk menemukan alat yang relevan tanpa mencantumkan setiap definisi dalam setiap permintaan model&#46; |
| **Menggunakan** | Menghubungkan agen ke satu titik akhir yang kompatibel dengan MCP untuk menemukan dan memanggil alat&#46; |
| **Mengelola** | Mengelola akses, kebijakan, dan promosi versi secara terpusat&#46; |

Antarmuka konsumsinya **terbuka**: runtime atau klien apa pun yang kompatibel dengan MCP dapat menggunakan toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio, atau
kode kustom&#46;

Toolbox dapat digunakan bersama oleh berbagai jenis agen, tidak hanya untuk agen yang dihosting&#46;
Agen prompt yang menggunakan harness Microsoft Copilot **(pratinjau)** dapat memanggil toolbox, tetapi
identitas instansnya sendiri memerlukan peran **Foundry User** pada proyek, terpisah dari peran pengguna Anda&#46;
Tetapkan peran tersebut hanya setelah agen dibuat; lihat
[prasyarat identitas harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Jenis alat yang dapat dimuat dalam toolbox

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · referensi Skill (pratinjau), serta
**Guardrail (RAI) kebijakan** yang diterapkan pada lapisan toolbox&#46;

> **Tips:** Gunakan nama yang berbeda dan deskripsi yang jelas agar model dapat membedakan alat yang serupa&#46;
> Lihat [panduan toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> untuk mengetahui dukungan berdasarkan alat, wilayah, model, dan klien&#46;

---

## 3&#46; Membuat toolbox

Dengan `azure-ai-projects` paket `project.toolboxes.create_version` gunakan kelas alat khusus toolbox&#46; Contoh berikut menerbitkan versi yang berisi pencarian dokumentasi
Microsoft Learn yang hanya&#45;baca&#46;
Menjalankannya akan menulis ke proyek Foundry Anda **Jika Anda sudah**. memiliki toolbox, lewati langkah ini dan gunakan titik akhir konsumennya&#46;
Server MCP Learn publik tidak memerlukan kredensial layanan hilir&#46; Untuk server yang dilindungi,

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

konfigurasikan koneksi Foundry
dan rujuk koneksi itu melalui **; jangan masukkan kunci API** ke dalam agen Anda&#46; Anda juga dapat mengelola toolbox dengan REST API, `project_connection_id`atau Foundry Toolkit&#46;
4&#46; Menggunakan toolbox dari agen Anda `azd`Toolbox menyediakan

---

## titik akhir MCP

Ada dua pola&#58; **Peran**. Titik akhir

| Kapan digunakan | Konsumen toolbox | Menghubungkan agen&#46; Selalu menyajikan versi |
|------|----------|-------------|
| **default** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Pengembang toolbox **Menguji versi tertentu sebelum mempromosikannya&#46;**. |
| **Hubungkan agen ke titik akhir** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | konsumen |

> **Karena titik akhir ini selalu menyajikan versi default, Anda *dapat mempromosikan versi baru* tanpa mengubah kode agen atau menerapkannya ulang.** Hubungkan agen lokal
> menggunakan **, yang disediakan oleh paket**.

### prarilis

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) &#46; Tidak seperti alat MCP yang dihosting dan dipanggil oleh layanan model, `FoundryToolbox`adaptor ini berjalan dalam proses agen Anda&#46; Adaptor ini mengautentikasi
baik `agent-framework-foundry-hosting` penemuan alat maupun pemanggilan alat
serta memetakan pengaturan persetujuan per alat dari toolbox ke permintaan persetujuan Agent Framework&#46; **Tetapkan variabel ini di direktori akar** &#46; Gunakan titik akhir HTTPS tepercaya milik toolbox Anda sendiri&#58;
adaptor mengirim token bearer Foundry ke URL tersebut&#46;

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Verifikasi terlebih dahulu `.env`Gunakan klien MCP yang terautentikasi dengan titik akhir
khusus versi

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **dan.** untuk memeriksa nama alat&#46; Pencantuman membuktikan penemuan, bukan akses layanan hilir&#58; uji pemanggilan alat **hanya&#45;baca sebelum mempromosikan versi&#46;** Jalankan contoh penggunaan
> `tools/list` Dari direktori akar repositori&#58;
> Buka URL DevUI lokal yang dicetak untuk port

### Jika diminta, gunakan token DevUI yang dicetak di

terminal Anda; token ini hanya berlaku untuk sesi lokal tersebut&#46; Untuk contoh di atas, tanyakan “Cari di Microsoft

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Learn prasyarat untuk toolbox Foundry&#46;” Tinjau nama dan argumen alat sebelum **8096**. menyetujui pencarian&#46; Jika penemuan atau pemanggilan menghasilkan
atau
, periksa identitas mana yang
mengakses toolbox dan, secara terpisah, koneksi mana yang mengakses layanan hilirnya&#46; `401` Untuk memeriksa konfigurasi contoh `403`tanpa Azure
jalankan

Contoh ini menggunakan server MCP loopback dan token sintetis, bukan proyek Foundry&#46; **5&#46; Pembuatan versi&#58; merilis perubahan alat dengan aman**, Pembuatan versi Toolbox memberi Anda kendali eksplisit atas kapan perubahan diterapkan&#58; `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Buat

---

## versi toolbox baru dengan kumpulan alat yang diperbarui&#46;

Uji

1. **versi tersebut menggunakan titik akhir khusus versi** pengembang
2. **&#46;** Promosikan (versi tersebut ke) saat Anda siap&#46;
3. **Setiap agen yang diarahkan ke titik akhir** konsumen `default_version` akan otomatis menggunakan versi yang dipromosikan —

tanpa **perubahan kode dan tanpa penerapan ulang** &#46; &#40;Versi pertama yang Anda buat otomatis dipromosikan sebagai versi default&#46;&#41; **Ini setara dengan tata kelola alat untuk penerapan biru
hijau&#58; Anda memvalidasi perubahan secara terisolasi,**. (lalu mengubah versi default untuk semua konsumen sekaligus&#46;)

6&#46; Tata kelola&#58; cara Toolbox meningkatkan kontrol/Toolbox
dikelola secara default

---

## Mekanisme tata kelola yang perlu Anda ketahui&#58;

RBAC **Tetapkan peran**. Foundry User

- **pada proyek toolbox kepada.** pengembang **yang** mengelola versi dan, untuk alur OAuth, kepada setiap **pengguna akhir** yang identitasnya diproksikan&#46;
  Agen prompt juga memerlukan penetapan peran pada identitas instansnya sendiri&#46; Untuk agen yang dihosting, **verifikasi identitas pemanggil dan persyaratan autentikasi koneksi; jangan berasumsi bahwa** izin pengembang Anda berlaku juga saat runtime&#46;
  Kredensial terpusat
  Kredensial alat disimpan dalam
  koneksi
- **Foundry, bukan dalam kode agen.** atau **file&#46; Platform menyisipkannya dan menyegarkan token saat runtime&#46;**, Guardrail
  Kebijakan RAI `.env` Lampirkan kebijakan AI yang bertanggung jawab bernama ke versi toolbox melalui
- **&#46; Kebijakan ini berjalan pada (lapisan toolbox).** secara terpisah dari filter konten tingkat
  `policies.rai_config.rai_policy_name`model, dengan menyaring masukan dan keluaran alat&#46; **Persetujuan MCP**, melaporkan kebijakan per alat&#46; Titik akhir toolbox
  tidak
- **memblokir.** `tools/list` pemanggilan **&#58;**
  runtime agen `tools/call` harus berhenti sejenak dan menunggu `require_approval="always"`keputusan pengguna sebelum setiap pemanggilan&#46; Jangan timpa kebijakan metadata adaptor dengan aturan umum “jangan pernah minta persetujuan”&#46; Lihat **Menerapkan persetujuan alat** Jaringan privat
  Toolbox mendukung konfigurasi jaringan virtual untuk perusahaan yang ingin
  menjaga lalu lintas tetap berada di dalam jaringan mereka&#46; [Visibilitas](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Karena alat dikatalogkan secara terpusat, Anda akhirnya dapat melihat inventaris hal yang.** tersedia dan siapa yang menggunakannya&#46;
  Latihan praktik
- **Refaktor Lesson 4.** Agen Lesson 4 mengodekan alat MCP Microsoft Learn secara hardcode&#46; Buat sketsa tentang bagaimana Anda
  akan memindahkan alat tersebut ke dalam

---

## toolbox dan mengarahkan ulang

1. **ke konsumen toolbox.** titik akhir&#46; Apa yang berubah di
   ? Apa yang tidak lagi disimpan di sana? `agent-tools` Rancang peningkatan versi `main.py` Anda perlu menambahkan alat Web Search ke toolbox aktif yang digunakan lima
   agen&#46; Jelaskan urutan buat → uji → promosikan, dan terangkan mengapa kelima agen tersebut tidak perlu `main.py`diterapkan ulang&#46;
2. **Pilih identitas autentikasi.** Untuk agen yang dihosting dan memanggil alat MCP berbasis OAuth melalui
   toolbox, sebutkan identitas mana yang memerlukan peran
   Foundry User
3. **dan alasannya&#46;.** Penempatan guardrail
   Jelaskan perbedaan antara filter konten tingkat model dan **guardrail toolbox, serta berikan satu skenario yang secara khusus memerlukan guardrail toolbox&#46;** Terkait&#58; skill
4. **Toolbox berbagi.** alat
   hal&#45;hal yang dapat dipanggil agen

---

## &#46; Sebuah

skill **berbagi** (instruksi)paket pengetahuan berversi yang diikuti agen **Pelajaran 14** pratinjau **membandingkan keduanya dan menunjukkan cara membuat serta memberi versi pada skill&#46;** (Sumber daya). [Membuat, menguji, dan menerapkan toolbox di Foundry](../lesson-14-memory-and-skills/README.md) (Katalog alat — Foundry Agent Service) Microsoft Agent Framework — penyedia Microsoft Foundry

---

## alat

- [Gambaran umum guardrail](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Memulai Foundry di VS Code](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Foundry Toolkit (Model Context Protocol)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Gambaran umum Foundry Agent Service](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Agen prompt di Foundry Agent Service (Menggunakan harness Microsoft Copilot dengan agen prompt)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [pratinjau](https://modelcontextprotocol.io/)
- [Pengumuman harness Microsoft Copilot dan ketahanan agen yang dihosting](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agen yang didukung harness Microsoft Copilot di Copilot Studio](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gunakan harness Microsoft Copilot dengan agen prompt (pratinjau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman harness Microsoft Copilot dan ketahanan agen yang dihosting](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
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