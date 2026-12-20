# Pelajaran 3: Evaluasi Agen dengan Microsoft Foundry

Selamat datang di pelajaran ketiga dari **"Building AI Agents from Zero to Production"** kursus!

Dalam [Pelajaran 2](../lesson-2-agent-development/README.md) Anda membangun agen. Dalam pelajaran ini Anda
akan mempelajari cara menjawab pertanyaan yang jauh lebih sulit: **apakah agen tersebut cukup baik?** Meluncurkan agen yang
berjalan itu mudah; mengetahui apakah agen merutekan dengan benar, tetap berpijak pada data Anda, dan menggunakan
alatnya dengan tepat adalah hal yang membedakan demo dari sistem produksi.

Dalam pelajaran ini kita akan membahas:

- Mengapa evaluasi agen penting dan perbedaannya dengan pengujian tradisional
- Perbedaan antara **observabilitas**, **uji asap**, dan **evaluasi**
- Alur kerja multiagen yang akan kita ukur
- evaluator bawaan **Microsoft Foundry** (relevansi, keterdasaran, akurasi pemanggilan alat, pemanfaatan keluaran alat)
- Panduan langkah demi langkah untuk pipeline evaluasi di [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Cara menjalankannya dan membaca hasilnya

---

## Mengapa mengevaluasi agen?

Pengujian unit tradisional memeriksa bahwa `add(2, 2) == 4`. Agen tidak bekerja seperti itu — perintah
yang sama dapat menghasilkan kata-kata berbeda setiap kali dijalankan, alat dapat dipanggil dalam urutan berbeda, dan
"benar" sering kali memiliki tingkat kebenaran, bukan sekadar nilai boolean. Anda tidak dapat memeriksa string yang persis sama.

Sebaliknya, Anda mengevaluasi agen berdasarkan **dimensi kualitas** dengan menggunakan *evaluator* (berbasis model
yang juga disebut "LLM-as-a-judge") serta pemeriksaan deterministik atas penggunaan alat. Ini memberi tahu Anda hal-hal seperti:

- Apakah jawaban benar-benar menanggapi pertanyaan? (**relevansi**)
- Apakah jawaban didukung oleh data yang diambil, atau apakah agen berhalusinasi? (**keterdasaran**)
- Apakah agen memanggil alat yang tepat dengan argumen yang tepat? (**akurasi pemanggilan alat**)
- Apakah agen benar-benar menggunakan hasil yang dikembalikan alat? (**pemanfaatan keluaran alat**)

### Tiga lapisan kualitas yang saling melengkapi

Ini bukan teknik yang saling bersaing — agen produksi menggunakan ketiganya:

| Lapisan | Pertanyaan yang dijawab | Biaya | Waktu dijalankan | Dibahas di |
|-------|--------------------|------|--------------|------------|
| **Observabilitas / pelacakan** | *Apa yang dilakukan agen, langkah demi langkah?* | Penyerapan dan retensi telemetri dapat dikenai biaya | Terus-menerus di lingkungan produksi, setelah dikonfigurasi | Pelajaran ini |
| **Uji asap** | *Apakah agen dapat diakses dan mengikuti perintah dasarnya?* | Satu atau lebih panggilan model langsung | Secara manual setelah deployment dalam kursus ini | [Pelajaran 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evaluasi** | *Seberapa **baik** respons yang diberikan?* | Lebih lambat, biayanya dihitung berdasarkan penggunaan model | Sesuai kebutuhan / setiap malam / sebelum rilis | Pelajaran ini |

Uji asap menjawab "apakah ada yang rusak?"; evaluasi menjawab "apakah hasilnya baik?". Anda memerlukan keduanya.

---

## Prasyarat

1. Selesaikan [Pelajaran 2](../lesson-2-agent-development/README.md) (agen + penyimpanan vektor).
2. Sebuah **Microsoft Foundry** proyek dengan peran **Foundry User** serta deployment chat untuk evaluator. Periksa [prasyarat evaluasi cloud](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** yang sudah diautentikasi: `az login`.
4. **Python 3.12+** dan lingkungan virtual Pelajaran 2 yang sudah diaktifkan. Dari root repositori:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Gunakan kembali variabel di root repositori `.env`:

   | Variabel | Tujuan |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Endpoint proyek Foundry Anda (`https://<account>.services.ai.azure.com/api/projects/<project>`). Dibaca oleh `FoundryChatClient` **dan** helper evaluasi milik agen. |
   | `FOUNDRY_MODEL` | Deployment model tempat **agen** dijalankan (mis. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Deployment untuk permintaan coding (secara default menggunakan `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Penyimpanan vektor direktori karyawan yang dibuat di Pelajaran 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Deployment model yang digunakan **oleh evaluator** (secara default menggunakan `FOUNDRY_MODEL`, lalu `gpt-5.1`) |

> Evaluator sendiri didukung oleh model, jadi `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> mengatur deployment yang melakukan penilaian — modelnya tidak harus sama dengan yang digunakan
> agen Anda.

---

## Alur kerja yang kita evaluasi

Untuk mengevaluasi sesuatu, Anda harus menjalankannya terlebih dahulu. Pelajaran ini menggunakan kembali alur kerja **Orientasi Pengembang**
multiagen: sebuah koordinator **triase** meneruskan tugas kepada tiga spesialis.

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

Alur kerja ini dibuat dengan orkestrasi **serah terima** Microsoft Agent Framework. Hal utama
dalam evaluasi adalah bahwa **giliran setiap agen disimpan di sisi server** dan diidentifikasi dengan sebuah
`response_id`. ID tersebutlah yang kita berikan ke layanan evaluasi.

---

## Pipeline evaluasi, langkah demi langkah

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) menerapkan pipeline enam langkah. Berikut fungsi setiap langkah
dan alasannya.

### Langkah 1 — Jalankan alur kerja dan lacak ID respons

Contoh ini meneruskan `store=True` di opsi default setiap agen dan menjalankan `workflow.run(query, stream=True)`. Untuk setiap agen, contoh ini mencatat setiap `AgentResponseUpdate.response_id`yang unik. ID respons mengidentifikasi satu respons model tersimpan, bukan seluruh percakapan. Respons yang tersimpan merupakan
bahan mentah untuk evaluasi — Anda menilai respons *nyata* yang menyerupai kondisi produksi, bukan respons yang dibuat ulang
.

### Langkah 2 — Rangkum apa yang terekam

Ringkasan singkat menampilkan jumlah respons yang dihasilkan setiap agen, sehingga Anda dapat memastikan alur kerja
benar-benar menjalankan agen yang ingin Anda nilai.

### Langkah 3 — Ambil respons terakhir

Untuk setiap agen, respons terakhir `response_id` diambil melalui klien
yang kompatibel dengan OpenAI milik proyek (`project_client.get_openai_client().responses.retrieve(...)`) agar Anda dapat melihat pratinjau
teks yang akan dinilai.

### Langkah 4 — Buat evaluasi

Evaluasi dibuat dengan empat evaluator bawaan **Foundry**:

| Evaluator | `evaluator_name` | Yang diukur |
|-----------|------------------|------------------|
| Relevansi | `builtin.relevance` | Apakah respons menanggapi permintaan pengguna? |
| Keterdasaran | `builtin.groundedness` | Apakah respons didukung oleh data alat yang diambil/oleh alat (dan bukan hasil halusinasi)? |
| Akurasi pemanggilan alat | `builtin.tool_call_accuracy` | Apakah alat yang tepat dipanggil dengan argumen yang tepat? |
| Pemanfaatan keluaran alat | `builtin.tool_output_utilization` | Apakah agen benar-benar menggunakan hasil alat dalam jawabannya? |

Setiap evaluator diinisialisasi dengan deployment yang disebutkan oleh `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Mengapa keempatnya?** Relevansi dan keterdasaran mengukur *kualitas jawaban*; sedangkan kedua evaluator alat
> mengukur *perilaku agentik* — aspek yang sepenuhnya luput dari metrik NLP tradisional. Untuk sistem
> multiagen yang menggunakan alat, metrik alat sering kali mengungkap regresi yang sebenarnya.

### Langkah 5 — Jalankan evaluasi

Respons yang direkam `response_id`diteruskan ke `evals.runs.create(...)` sebagai sumber data. Layanan
memutar ulang setiap respons tersimpan melalui semua evaluator.

### Langkah 6 — Pantau dan baca hasil

Setelah selesai, contoh ini mencetak jumlah hasil dan
**`report_url`** — tautan langsung ke portal Foundry tempat Anda dapat memeriksa skor per metrik,
jumlah lulus/dan gagal, serta respons yang dinilai satu per satu. Proses yang gagal atau dibatalkan akan menimbulkan kesalahan. Contoh berhenti melakukan polling setelah 15 menit; hal ini tidak **akan** membatalkan proses cloud. Gunakan ID yang dicetak untuk memeriksanya di portal.

---

## Jalankan

```bash
python lesson-3-agent-evals/agent-evals.py
```

Secara default, evaluasi dilakukan pada kueri contoh pertama
(`"I'm new here! Has anyone worked at Microsoft here?"`). Dua kueri contoh lainnya untuk pembelajaran dan coding
disertakan dalam `run_evaluation_workflow()` — ganti variabel `query` untuk mencoba skenario perutean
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

Evaluasi memberi tahu Anda *seberapa baik* respons yang dihasilkan; **observabilitas** memberi tahu Anda *apa yang terjadi*
hingga respons tersebut dihasilkan. Skrip evaluasi menggunakan ID respons tersimpan dan tidak mengaktifkan pelacakan atau memerlukan sumber daya Application Insights. Untuk mengaktifkannya, hubungkan Application Insights ke proyek, instal eksportir opsional di lingkungan virtual, lalu aktifkan sekali di `create_agents`, tepat setelah membuat `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Gunakan pelacakan untuk menyelidiki skor buruk: misalnya, apakah agen karyawan sama sekali memanggil pencarian file? Jangan aktifkan perekaman konten sensitif untuk data karyawan sungguhan. Penyerapan dan retensi telemetri dapat dikenai biaya.

---

## Dari "berjalan" menjadi "baik": cara menggunakan ini dalam praktik

- **Gerbang sebelum rilis.** Jalankan evaluasi terhadap sekumpulan kueri representatif yang tetap sebelum
  mempromosikan perintah atau model baru. Bandingkan skor dengan versi sebelumnya — anggap penurunan sebagai
  regresi.
- **Sinyal kualitas harian.** Jadwalkan evaluasi untuk mendeteksi perubahan kualitas akibat data atau dependensi
  yang berubah.
- **Padukan dengan uji asap.** Jalankan [uji asap Pelajaran 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  terhadap endpoint yang sudah di-deploy. Jadwalkan evaluasi atau jalankan sebelum rilis untuk pemeriksaan kualitas yang lebih mendalam; dalam kursus ini, pemeriksaan langsung tidak dijalankan secara otomatis pada setiap penggabungan.

---

## Catatan kompatibilitas SDK

Contoh ini menggunakan klien OpenAI yang cakupannya pada proyek dan [kontrak evaluasi respons tersimpan](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Gunakan dependensi yang dipatok dalam kursus saat mengikuti panduan ini. Jika metrik khusus alat tidak memiliki skor, periksa apakah respons tersebut benar-benar memuat pemanggilan alat atau keluarannya; balasan yang hanya berisi serah terima bukanlah jawaban lengkap.

Pustaka klien OpenAI mungkin mengeluarkan peringatan penghentian penggunaan terkait Evals API milik OpenAI. Contoh ini memanggil **endpoint proyek Foundry Anda**, bukan `api.openai.com`; gunakan panduan Microsoft Foundry di atas untuk kontrak layanan Azure.

---

## Langkah selanjutnya

Evaluasi tidak berhenti saat peluncuran. [Pelajaran 12](../lesson-12-production-monitoring/README.md) menilai lalu lintas langsung dengan evaluasi berkelanjutan, [Pelajaran 9](../lesson-9-agent-optimizer/README.md) menggunakan set data evaluasi untuk meningkatkan agen secara otomatis dalam (pratinjau), dan [Pelajaran 13](../lesson-13-agent-cicd/README.md) menjadikan evaluasi dan uji asap sebagai gerbang permintaan pull.

---

## Sumber daya

- [Mengevaluasi model dan aplikasi AI generatif (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Evaluator bawaan untuk AI generatif](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observabilitas di Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkestrasi serah terima agen](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Gambaran umum Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agen prompt di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Menggunakan Microsoft Copilot harness dengan agen prompt (pratinjau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman Microsoft Copilot harness dan ketahanan agen terhosting](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agen yang didukung Microsoft Copilot harness di Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Membandingkan agen deklaratif dan agen mesin kustom untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Gambaran umum pelacakan agen dan pertimbangan biaya](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->