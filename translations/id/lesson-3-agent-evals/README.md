# Pelajaran 3: Evaluasi Agen dengan Microsoft Foundry

Selamat datang di pelajaran ketiga dari **"Building AI Agents from Zero to Production"** kursus!

Dalam [Pelajaran 2](../lesson-2-agent-development/README.md) Anda membangun agen. Dalam pelajaran ini, Anda
akan belajar menjawab pertanyaan yang jauh lebih sulit: **apakah kinerjanya bagus?** Meluncurkan agen yang
berjalan itu mudah; mengetahui apakah agen merutekan dengan benar, tetap berpijak pada data Anda, dan menggunakan
alatnya dengan benar adalah hal yang membedakan demo dari sistem produksi.

Dalam pelajaran ini kita akan membahas:

- Mengapa evaluasi agen penting dan apa bedanya dengan pengujian tradisional
- Perbedaan antara **observabilitas**, **pengujian asap**, dan **evaluasi**
- Alur kerja multi-agen yang akan kita ukur
- Evaluator bawaan **Microsoft Foundry** (relevansi, keterlandasan, akurasi pemanggilan alat, pemanfaatan keluaran alat)
- Panduan langkah demi langkah alur evaluasi di [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Cara menjalankannya dan membaca hasilnya

---

## Mengapa mengevaluasi agen?

Tes unit tradisional menegaskan bahwa `add(2, 2) == 4`. Agen tidak bekerja seperti itu — prompt yang sama dapat menghasilkan susunan kata yang berbeda setiap kali dijalankan, alat dapat dipanggil dalam urutan berbeda, dan
"benar" sering kali bersifat bertingkat, bukan nilai boolean. Anda tidak dapat menegaskan kecocokan string yang persis.
Sebaliknya, Anda mengevaluasi agen berdasarkan

dimensi kualitas **dengan menggunakan** evaluator berbasis model *(yang juga* (disebut "LLM-as-a-judge")
serta pemeriksaan deterministik pada penggunaan alat. Ini memberi tahu Anda hal-hal seperti:) Apakah jawaban benar-benar menanggapi pertanyaan?

- relevansi (**Apakah jawaban didukung oleh data yang diambil, atau apakah agen berhalusinasi?**)
- keterlandasan (**Apakah agen memanggil alat yang tepat dengan argumen yang tepat?**)
- akurasi pemanggilan alat (**Apakah agen benar-benar menggunakan hasil yang dikembalikan alat?**)
- pemanfaatan keluaran alat (**Tiga lapisan kualitas yang saling melengkapi**)

### Ini bukan teknik yang saling bersaing — agen produksi menggunakan ketiganya:

Lapisan

| Pertanyaan yang dijawab | Biaya | Kapan dijalankan | Dibahas dalam | Observabilitas |
|-------|--------------------|------|--------------|------------|
| **pelacakan / Apa yang dilakukan agen, langkah demi langkah** | *Gratis?* | selalu aktif (Terus-menerus di lingkungan produksi) | Pelajaran ini | Pengujian asap |
| **Apakah agen dapat dijangkau dan mengikuti prompt dasarnya** | *Murah, hitungan detik?* | Setiap penerapan | Pelajaran 4 | [Evaluasi](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Seberapa** | *bagus **responsnya** Lebih lambat, biaya model terukur?* | Sesuai permintaan | setiap malam / sebelum rilis / Pelajaran ini | Pengujian asap menjawab "apakah ada yang rusak?"; evaluasi menjawab "apakah kinerjanya bagus?". Anda memerlukan keduanya. |

Prasyarat

---

## Selesaikan

1. Pelajaran 2 [agen + penyimpanan vektor](../lesson-2-agent-development/README.md) (Sebuah).
2. proyek **Microsoft Foundry** .
3. **Azure CLI** sudah diautentikasi: `az login`.
4. **Python 3.12+** dan dependensi kursus telah terpasang:

   ```bash
   pip install -r ../requirements.txt
   ```

5. Variabel lingkungan (buat sebuah `.env` file di folder ini atau ekspor variabelnya):

   | Variabel | Tujuan |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Endpoint proyek Foundry Anda (`https://<account>.services.ai.azure.com/api/projects/<project>`). Dibaca oleh `FoundryChatClient` **agen** dan helper evaluasi. |
   | `FOUNDRY_MODEL` | Penerapan model tempat **agen** dijalankan (misalnya, `gpt-5.1`). |
   | `VECTOR_STORE_ID` | Penyimpanan vektor direktori karyawan yang dibuat di Pelajaran 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Penerapan model yang digunakan **oleh evaluator** (secara default menggunakan `FOUNDRY_MODEL`, lalu `gpt-5.1`) |

> Agen menggunakan `FoundryChatClient`, yang membaca konfigurasi dari variabel `FOUNDRY_`berawalan
> . Helper evaluasi cloud (`FOUNDRY_PROJECT_ENDPOINT`, `FOUNDRY_MODEL`)menggunakan
> SDK dan akan menggunakan `azure-ai-projects` sebagai fallback jika `FOUNDRY_PROJECT_ENDPOINT` tidak diatur — jadi dua
> `AZURE_AI_PROJECT_ENDPOINT` variabel tersebut cukup untuk `FOUNDRY_` menjalankan seluruh pelajaran.
> Evaluator itu sendiri didukung oleh model, jadi
>
> mengendalikan penerapan mana yang melakukan penilaian — modelnya tidak harus sama dengan yang digunakan `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> agen Anda.
> Alur kerja yang kita evaluasi

---

## Untuk mengevaluasi sesuatu, Anda harus menjalankannya terlebih dahulu. Pelajaran ini menggunakan kembali alur kerja

Developer Onboarding **multi-agen: sebuah koordinator**
triase **menyerahkan tugas kepada tiga spesialis.** Alur kerja ini dibangun dengan orkestrasi

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

handoff **dari Microsoft Agent Framework. Gagasan** utama untuk evaluasi adalah bahwa
setiap giliran agen disimpan di sisi server **dan diidentifikasi dengan sebuah** . ID tersebut yang kita berikan kepada layanan evaluasi.
`response_id`Alur evaluasi, langkah demi langkah

---

## mengimplementasikan alur enam langkah. Berikut fungsi setiap langkah

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) dan alasannya.
Langkah 1 — Jalankan alur kerja dan lacak ID respons

### Alur kerja dijalankan dengan

, dan saat peristiwa mengalir kembali, kode mencatat `run_stream(...)`serta
`response_id` yang dihasilkan oleh setiap agen. Respons yang disimpan menjadi `conversation_id` bahan mentah untuk evaluasi — Anda menilai respons
nyata *yang mencerminkan kondisi produksi, bukan respons yang dibuat ulang* .
Langkah 2 — Rangkum apa yang telah direkam

### Ringkasan singkat menampilkan jumlah respons yang dihasilkan setiap agen, sehingga Anda dapat memastikan alur kerja

benar-benar menjalankan agen yang ingin Anda nilai.
Langkah 3 — Ambil respons terakhir

### Untuk setiap agen,

terakhir diambil melalui klien `response_id` yang kompatibel dengan OpenAI milik proyek
agar Anda dapat meninjau (`project_client.get_openai_client().responses.retrieve(...)`) teks yang akan dinilai.
Langkah 4 — Buat evaluasi

### Evaluasi dibuat dengan empat evaluator bawaan

Foundry **:**:

| Evaluator | `evaluator_name` | Hal yang diukur |
|-----------|------------------|------------------|
| Relevansi | `builtin.relevance` | Apakah respons menanggapi permintaan pengguna? |
| Keterlandasan | `builtin.groundedness` | Apakah respons didukung oleh data alat/yang diambil (dan bukan hasil halusinasi?)? |
| Akurasi pemanggilan alat | `builtin.tool_call_accuracy` | Apakah alat yang tepat dipanggil dengan argumen yang tepat? |
| Pemanfaatan keluaran alat | `builtin.tool_output_utilization` | Apakah agen benar-benar menggunakan hasil alat dalam jawabannya? |

Setiap evaluator diinisialisasi dengan penerapan yang disebutkan oleh `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Mengapa keempatnya?** Relevansi dan keterlandasan mengukur *kualitas jawaban*; sedangkan dua evaluator alat
> mengukur *perilaku agen* — aspek yang sama sekali luput dari metrik NLP tradisional. Untuk sistem
> multi-agen yang menggunakan alat, metrik alat sering kali menjadi tempat tersembunyinya regresi yang sebenarnya.

### Langkah 5 — Jalankan evaluasi

Respons yang direkam `response_id`diteruskan ke `evals.runs.create(...)` sebagai sumber data. Layanan
memutar ulang setiap respons tersimpan melalui setiap evaluator.

### Langkah 6 — Pantau dan baca hasil

Kode melakukan polling pada proses hingga statusnya `completed` atau `failed`, lalu mencetak jumlah hasil dan
**`report_url`** — tautan langsung ke portal Foundry tempat Anda dapat memeriksa skor per metrik, jumlah
lulus/dan gagal, serta respons individual yang dinilai.

---

## Jalankan

```bash
cd lesson-3-agent-evals
python agent-evals.py
```

Secara default, evaluasi dilakukan terhadap kueri contoh pertama
(`"I'm new here! Has anyone worked at Microsoft here?"`). Dua kueri contoh multi-inten lainnya
disertakan di `run_evaluation_workflow()` — ganti variabel `query` untuk mencoba skenario perutean
yang menjalankan lebih banyak agen dalam satu proses.

Alur konsol yang diharapkan:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Observabilitas dan pelacakan

Evaluasi memberi tahu Anda *seberapa bagus* respons yang dihasilkan; **observabilitas** memberi tahu Anda *apa yang terjadi*
hingga respons tersebut dihasilkan — setiap lompatan agen, pemanggilan alat, jumlah token, dan latensi. Di Microsoft Foundry,
proses agen menghasilkan pelacakan OpenTelemetry yang dapat Anda lihat di portal, dan Agent Framework dapat
mengekspornya ke Azure Monitor / Application Insights dengan satu pemanggilan:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient()
client.configure_azure_monitor()   # export traces + metrics to Application Insights
```

Gunakan pelacakan untuk **menelusuri kesalahan** pada skor evaluasi yang buruk: ketika keterlandasan menurun, pelacakan menunjukkan kepada Anda
apakah alat pencarian file tidak mengembalikan apa pun, atau mengembalikan data yang kemudian diabaikan agen (dan hal itulah yang
dinilai oleh metrik pemanfaatan keluaran alat).

---

## Dari "berjalan" menjadi "bagus": cara menggunakan ini dalam praktik

- **Gerbang sebelum rilis.** Jalankan evaluasi terhadap sekumpulan kueri representatif yang tetap sebelum
  mempromosikan prompt atau model baru. Bandingkan skor dengan versi sebelumnya — anggap penurunan sebagai
  regresi.
- **Sinyal kualitas harian.** Jadwalkan evaluasi untuk mendeteksi pergeseran akibat perubahan data atau dependensi
  .
- **Pasangkan dengan pengujian asap.** Pengujian asap di [Pelajaran 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  adalah gerbang cepat untuk setiap penerapan; evaluasi merupakan gerbang kualitas yang lebih lambat dan mendalam. Jalankan pengujian murah
  setiap kali ada penggabungan, dan pengujian mahal sesuai jadwal atau sebelum rilis.

---

## Catatan modernisasi

Contoh ini sedang dimigrasikan ke permukaan API Microsoft Agent Framework Foundry terkini
(`agent_framework.foundry`). Jika Anda memperbarui kode, lihat
[`MIGRATION-GUIDE.md`](../MIGRATION-GUIDE.md) di root repositori untuk pemetaan impor dan klien/sebelum dan sesudah
yang telah diverifikasi (misalnya `AzureAIClient` -> `FoundryChatClient`, serta pembuatan alat yang di-host melalui
`client.get_file_search_tool(...)` / `client.get_mcp_tool(...)`). Konsep evaluasi dan
alur enam langkah di atas tidak berubah akibat migrasi tersebut.

---

## Sumber daya

- [Evaluasi model dan aplikasi AI generatif (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Evaluator bawaan untuk AI generatif](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observabilitas di Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkestrasi handoff agen](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->