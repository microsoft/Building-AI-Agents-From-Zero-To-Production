# Pelajaran 7: Orkestrasi Multi-Agen & Agen-ke-Agen (A2A)

Dengan [Pelajaran 6](../lesson-6-toolbox/README.md) Anda dapat membangun alat yang diatur dan agen yang dihosting.
Namun, sistem nyata jarang menggunakan **satu** agen. Seiring skala bertambah, Anda menggabungkan **banyak** agen — beberapa Anda
miliki, beberapa dimiliki tim lain, dan beberapa sepenuhnya berjalan di organisasi lain. Pelajaran ini membahas
cara agen bekerja **bersama**.

Anda telah melihat salah satu bentuk desain multi-agen di
[Pelajaran 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): pola **serah-terima**
di mana agen triase mengarahkan ke spesialis **dalam satu proses**. Pelajaran ini membahas
satu tingkat lebih tinggi — tentang **Agen-ke-Agen (A2A)**, protokol terbuka untuk agen yang berjalan sebagai
**layanan berjaringan** dan saling memanggil melintasi batas proses, tim, dan organisasi.

## Tujuan Pembelajaran

Di akhir pelajaran ini, Anda akan dapat:

- Menjelaskan perbedaan antara **orkestrasi dalam proses** (serah-terima/alur kerja) dan
  **komunikasi Agen-ke-Agen (A2A)** serta memilih yang tepat.
- Menjelaskan blok penyusun A2A: **Agent Card**, **keterampilan**, **tugas**, dan **penemuan**.
- **Mengekspos** agen Microsoft Agent Framework sebagai layanan A2A dengan `A2AExecutor`.
- **Menggunakan** agen jarak jauh sebagai rekan berjaringan dengan `A2AAgent`.
- Menerapkan pertimbangan perusahaan pada A2A: **keamanan, identitas, tata kelola, observabilitas, dan biaya**.

---

## Prasyarat

1. Menyelesaikan [Pelajaran 2](../lesson-2-agent-development/README.md) (pengembangan dan orkestrasi agen).
2. Untuk **server**, sebuah **proyek Microsoft Foundry** dengan `gpt-5-codex` deployment, dan
   **Azure CLI** yang telah diautentikasi menggunakan `az login`. Klien lokal tidak memerlukan kredensial Azure.
3. **Python 3.12+** dengan dependensi kursus yang telah terpasang (`python -m pip install -r requirements.txt`
   dari direktori root repositori). `agent-framework-a2a` **Adapter** masih prarilis; contoh ini menggunakan
   A2A Python SDK 1.x dengan ekstra `http-server` serta Uvicorn untuk melayani HTTP.
4. Atur `FOUNDRY_PROJECT_ENDPOINT` di root `.env`. Jika deployment coding Anda memiliki
   nama `FOUNDRY_CODING_MODEL` khusus, atur `gpt-5-codex`.

---

## 1. Dua cara agen bekerja sama

Tidak ada satu pola "multi-agen" yang berlaku untuk semua. Pilih pola yang sesuai dengan **batas**:

| Pola | Tempat agen berjalan | Cara mereka terhubung | Gunakan saat |
|---------|------------------|------------------|----------|
| **Alur kerja / serah-terima** (Pelajaran 2) | Satu proses, satu basis kode | Graf dalam memori (`HandoffBuilder`, `WorkflowBuilder`) | Anda memiliki semua agen dan men-deploy-nya bersama-sama. |
| **Agen-ke-Agen (A2A)** (pelajaran ini) | Layanan terpisah, siklus hidup terpisah | Protokol **A2A terbuka** melalui HTTP, ditemukan melalui **Agent Card** | Agen dimiliki oleh tim yang berbeda/atau organisasi, diskalakan secara independen, atau ditulis dengan framework yang berbeda. |

Serah-terima berkaitan dengan **perutean di dalam aplikasi**. A2A berkaitan dengan **menggabungkan agen sebagai
layanan independen** — padanan agen dari peralihan panggilan fungsi ke microservice.

Orkestrasi multi-agen khusus dan rekan A2A berjaringan yang Anda bangun di sini termasuk dalam jalur
**agen yang dihosting** di Foundry; Microsoft 365 Copilot **agen mesin kustom** juga mendukung
skenario agen-ke-agen.
Harness Microsoft Copilot **(pratinjau)** di Foundry dapat mendelegasikan tugas ke subagen bawaan, tetapi
batas ini tidak sama dengan rekan A2A berjaringan yang di-deploy secara independen.
A2A terkelola Foundry [alat](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
merupakan cara terpisah untuk **memanggil** agen jarak jauh: `a2a` untuk protokol 1.0 telah tersedia secara umum;
`a2a_preview` untuk protokol 0.3 masih dalam pratinjau. Di sini Anda menjalankan **server dan klien sendiri**;
keduanya tidak di-deploy oleh contoh ini.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Mereka dapat digabungkan.** Orkestrator yang Anda bangun dengan `HandoffBuilder` dapat memiliki **agen A2A jarak jauh**
> sebagai peserta — perutean dalam proses ke layanan yang dapat berjalan di mana saja.

---

## 2. Blok penyusun A2A

A2A adalah **protokol terbuka** (yang tidak khusus untuk Microsoft), sehingga agen A2A dapat digunakan oleh Microsoft
Agent Framework, LangGraph, kode kustom, atau stack perusahaan lain. Ada empat konsep penting:

- **Agent Card** — dokumen JSON kecil yang dipublikasikan di
  `/.well-known/agent-card.json`, yang mengiklankan **nama, deskripsi, URL, versi,
  keterampilan, dan kapabilitas agen**. Inilah cara klien **menemukan** kemampuan agen jarak jauh.
- **Keterampilan** — hal-hal yang dinyatakan dapat dilakukan oleh agen (`id`, `name`, `description`, `tags`,
  `examples`). Klien (dan model) menggunakannya untuk menentukan apakah agen perlu dipanggil.
- **Tugas** — layanan dapat langsung mengembalikan pesan atau melacak permintaan sebagai **tugas** (dikirim →
  berjalan → selesai/gagal). Server ini melacak tugas dalam memori dan menerbitkan
  teks yang dialirkan sebagai **artefak**: keluaran yang dibaca klien dari tugas yang selesai.
- **Penemuan** — klien yang hanya diberi URL mengambil Agent Card dan mengetahui cara memanggil agen.

---

## 3. Mengekspos agen sebagai layanan A2A — `a2a_server.py`

Sisi **Build/serve** membungkus asisten coding dengan `A2AExecutor`. Di
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` melakukan dua hal. Pertama, Agent Card-nya
menyatakan `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klien
mengetahui ke mana harus mengirim pesan dan cara mengodekannya. Kedua, server memasang dua rute:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Perhatikan bahwa kode agen **tidak berubah** — `A2AExecutor` menyesuaikan agen yang sudah ada dengan protokol.
Contoh ini `FoundryTextExecutor` mempertahankan satu detail dari stream Responses:
snapshot teks akhir **menggantikan** fragmen yang dialirkan, bukan menambahkan jawaban untuk kedua kalinya.
Agent Card membuat agen **dapat ditemukan** oleh klien A2A mana pun.

---

## 4. Menggunakan agen jarak jauh — `a2a_client.py`

Sisi **Consume** terhubung ke agen jarak jauh **berdasarkan URL**, mengambil Agent Card-nya, lalu memanggilnya
sama seperti agen lokal. Lihat [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

Di sini `url` adalah URL dasar server tepercaya. Jika hanya memberikan `url` ke `A2AAgent` maka akan dibuat
kartu minimal, bukan mengambil kartu yang dipublikasikan.

Itulah inti A2A: dari sisi pemanggil, agen jarak jauh berperilaku seperti agen
`agent_framework` lain, sehingga Anda dapat memasukkannya ke alur kerja atau menyerahkan tugas kepadanya — meskipun agen itu berjalan
dalam proses berbeda, di komputer berbeda, dan dimiliki tim berbeda.

### Jalankan dari awal hingga akhir

Jalankan perintah ini dari **root repositori**, dengan lingkungan kursus di kedua terminal.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Anda akan melihat respons asisten coding diterima melalui protokol A2A. Buka
`http://localhost:9000/.well-known/agent-card.json` di browser untuk melihat Agent Card yang dipublikasikan.
Jika port 9000 sedang digunakan, ubah `A2A_PORT` dan `A2A_SERVER_URL` di `.env`. Pertahankan `A2A_HOST`
pada loopback: demo ini **tidak memiliki autentikasi**. Hentikan server dengan Ctrl+C.

**Tanpa Azure:** jalankan `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Pengujian A2A
memulai server pada port loopback yang tersedia, menemukan Agent Card, dan mengirim
permintaan JSON-RPC nyata melalui `A2AAgent`. Agen deterministik menggantikan hanya agen yang didukung model.

---

## 5. Pertimbangan perusahaan

Mengubah agen menjadi layanan berjaringan menghadirkan pertimbangan yang sama seperti sistem terdistribusi lainnya —
ditambah beberapa hal khusus AI:

- **Identitas & autentikasi.** Agent Card memuat `security_schemes` dan `security_requirements`
  **yang menjelaskan**, tetapi tidak memberlakukan autentikasi. Sebelum deployment, berlakukan autentikasi dan
  otorisasi ID tugas dan konteks setiap pemanggil. Klien dapat menyertakan kredensial dengan
  `auth_interceptor`; gunakan HTTPS dan URL agen tepercaya untuk rekan berjaringan.
- **Tata kelola.** Gabungkan A2A dengan [Toolbox di Pelajaran 6](../lesson-6-toolbox/README.md): agen jarak jauh
  dapat dipublikasikan sebagai **alat A2A** di dalam toolbox terkelola sehingga RBAC, injeksi kredensial,
  dan kebijakan guardrail diterapkan secara terpusat.
- **Observabilitas.** Permintaan kini melintasi batas proses, jadi teruskan pelacakan di sepanjang pemanggilan.
  Aktifkan [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) pada **keduanya** :
  orkestrator dan setiap agen jarak jauh agar Anda memperoleh satu pelacakan menyeluruh.
- **Pembuatan versi.** Agent Card memiliki `version`. Perlakukan seperti API: perubahan aditif aman;
  perubahan yang merusak kontrak keterampilan memerlukan versi baru dan masa migrasi bagi pengguna.
- **Keandalan.** Agen jarak jauh dapat gagal secara independen. Tetapkan batas waktu (`A2AAgent(timeout=...)`) dan
  tangani kegagalan parsial. `InMemoryTaskStore` akan kehilangan tugas saat dimulai ulang; replika produksi memerlukan
  penyimpanan bersama yang persisten dengan pemeriksaan kepemilikan.
- **Biaya.** Agen jarak jauh dapat melakukan nol, satu, atau beberapa pemanggilan model. Fan-out dapat melipatgandakan penggunaan token
  ; lebih baik arahkan ke **satu** agen yang sesuai daripada menyiarkan ke banyak agen.

Untuk agen yang seharusnya berjalan nanti sesuai jadwal atau peristiwa, alih-alih langsung memanggil rekan, lihat
[Pelajaran 10: rutinitas](../lesson-10-routines/README.md) (pratinjau).

---

## Latihan praktik

1. **Tambahkan layanan kedua.** Salin `a2a_server.py` untuk mengekspos agen **employee-search** di port
   9001 dengan Agent Card dan keterampilannya sendiri. Jalankan keduanya, lalu minta klien memanggil masing-masing.
2. **Orkestrasi rekan jarak jauh.** Bangun sebuah `HandoffBuilder` (atau perute biasa) yang pesertanya
   mencakup dua `A2AAgent`yang menunjuk ke kedua layanan Anda. Rutekan kueri ke agen yang tepat.
3. **Amankan.** Tambahkan `auth_interceptor` ke klien dan wajibkan token bearer di server.
   Apa yang rusak jika token tidak ada? Di mana Anda akan menyimpan token tersebut di lingkungan produksi?
4. **Serah-terima vs A2A.** Tulis dua paragraf singkat: kapan Anda akan mempertahankan serah-terima dalam proses dari Pelajaran 2
   dan kapan kompleksitas tambahan A2A dapat dibenarkan? Berikan contoh konkret untuk masing-masing.

---

## Sumber

- [Agen A2A yang dihosting sendiri — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Kapabilitas alur kerja dan orkestrasi multi-agen — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Spesifikasi protokol A2A](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Terhubung ke endpoint A2A dari Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Ikhtisar Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agen prompt di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Menggunakan harness Microsoft Copilot dengan agen prompt (pratinjau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman harness Microsoft Copilot dan ketahanan agen yang dihosting](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agen yang didukung harness Microsoft Copilot di Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Membandingkan agen deklaratif dan agen mesin kustom untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Terhubung ke agen A2A jarak jauh dengan Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Sebelumnya:** [Pelajaran 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->