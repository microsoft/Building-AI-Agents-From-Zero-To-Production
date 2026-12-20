# Pelajaran 3: Penilaian Ejen dengan Microsoft Foundry

Selamat datang ke pelajaran ketiga **"Membina Ejen AI dari Awal hingga Pengeluaran"** kursus!

Dalam [Pelajaran 2](../lesson-2-agent-development/README.md) anda membina ejen. Dalam pelajaran ini anda
akan belajar cara menjawab soalan yang jauh lebih sukar: **adakah ejen itu bagus?** Melancarkan ejen yang
berjalan memang mudah; mengetahui sama ada ejen itu membuat penghalaan dengan betul, berpandukan data anda dan menggunakan
alatnya dengan betul membezakan demonstrasi daripada sistem pengeluaran.

Dalam pelajaran ini kita akan membincangkan:

- Sebab penilaian ejen penting dan perbezaannya daripada pengujian tradisional
- Perbezaan antara **kebolehcerapan**, **ujian asas**, dan **penilaian**
- Aliran kerja berbilang ejen yang akan kita ukur
- Penilai terbina dalam **Microsoft Foundry** (kerelevanan, kesandaran, ketepatan panggilan alat, penggunaan output alat)
- Panduan langkah demi langkah tentang saluran paip penilaian dalam [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Cara menjalankannya dan membaca hasilnya

---

## Mengapa menilai ejen?

Ujian unit tradisional mengesahkan bahawa `add(2, 2) == 4`. Ejen tidak berfungsi begitu —
gesaan yang sama boleh menghasilkan ungkapan berbeza setiap kali dijalankan, alat boleh dipanggil dalam susunan yang berbeza, dan
"betul" selalunya bersifat berperingkat dan bukannya benar atau palsu. Anda tidak boleh mengesahkan rentetan yang tepat.

Sebaliknya, anda menilai ejen berdasarkan **dimensi kualiti** menggunakan *penilai berasaskan model* (yang juga
dipanggil "LLM-as-a-judge") serta semakan deterministik terhadap penggunaan alat. Ini memberitahu anda perkara seperti:

- Adakah jawapan itu benar-benar menjawab soalan? (**kerelevanan**)
- Adakah jawapan disokong oleh data yang diperoleh, atau adakah ejen berhalusinasi? (**kesandaran**)
- Adakah ejen memanggil alat yang betul dengan argumen yang betul? (**ketepatan panggilan alat**)
- Adakah ejen benar-benar menggunakan hasil yang dikembalikan oleh alat? (**penggunaan output alat**)

### Tiga lapisan kualiti yang saling melengkapi

Teknik-teknik ini tidak bersaing — ejen pengeluaran menggunakan ketiga-tiganya:

| Lapisan | Soalan yang dijawab | Kos | Masa dijalankan | Dibincangkan dalam |
|-------|--------------------|------|--------------|------------|
| **Kebolehcerapan / pengesanan** | *Apakah yang dilakukan oleh ejen, langkah demi langkah?* | Pemerolehan dan penyimpanan telemetri boleh dikenakan caj | Secara berterusan dalam persekitaran pengeluaran, selepas dikonfigurasi | Pelajaran ini |
| **Ujian asas** | *Adakah ejen boleh dicapai dan mematuhi gesaan asasnya?* | Satu atau lebih panggilan model langsung | Secara manual selepas penggunaan dalam kursus ini | [Pelajaran 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Penilaian** | *Sejauh mana **baik** responsnya?* | Lebih perlahan, kos dikira berdasarkan penggunaan model | Apabila diminta / setiap malam / sebelum keluaran | Pelajaran ini |

Ujian asas menjawab "adakah ia rosak?"; penilaian menjawab "adakah ia bagus?". Anda memerlukan kedua-duanya.

---

## Prasyarat

1. Selesaikan [Pelajaran 2](../lesson-2-agent-development/README.md) (ejen + stor vektor).
2. Sebuah **Microsoft Foundry** projek dengan peranan **Foundry User** dan penggunaan sembang untuk hakim. Semak [prasyarat penilaian awan](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** yang telah disahkan: `az login`.
4. **Python 3.12+** dan persekitaran maya Pelajaran 2 diaktifkan. Dari akar repositori:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Gunakan semula pemboleh ubah pada akar repositori anda `.env`:

   | Pemboleh ubah | Tujuan |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Titik akhir projek Foundry anda (`https://<account>.services.ai.azure.com/api/projects/<project>`). Dibaca oleh ejen `FoundryChatClient` **dan** pembantu penilaian. |
   | `FOUNDRY_MODEL` | Penggunaan model yang **digunakan oleh ejen** untuk dijalankan (cth. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Penggunaan untuk permintaan pengekodan (ditetapkan secara lalai kepada `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Stor vektor direktori pekerja yang dicipta dalam Pelajaran 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Penggunaan model yang digunakan **oleh penilai** (ditetapkan secara lalai kepada `FOUNDRY_MODEL`, kemudian `gpt-5.1`) |

> Penilai itu sendiri dikuasakan oleh model, jadi `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> menentukan penggunaan yang menjalankan penilaian — model itu tidak semestinya model yang sama dengan yang digunakan oleh
> ejen anda.

---

## Aliran kerja yang sedang kita nilai

Untuk menilai sesuatu, anda perlu menjalankannya dahulu. Pelajaran ini menggunakan semula aliran kerja **Orientasi Pembangun**
berbilang ejen: penyelaras **triage** menyerahkan tugas kepada tiga pakar.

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

Aliran kerja ini dibina dengan **serahan tugas** orkestrasi Microsoft Agent Framework. Perkara utama
untuk penilaian ialah **setiap giliran ejen disimpan pada bahagian pelayan** dan dikenal pasti melalui
`response_id`. ID tersebut akan kita serahkan kepada perkhidmatan penilaian.

---

## Saluran paip penilaian, langkah demi langkah

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) melaksanakan saluran paip enam langkah. Berikut ialah fungsi setiap langkah
dan sebabnya.

### Langkah 1 — Jalankan aliran kerja dan jejaki ID respons

Contoh ini menghantar `store=True` dalam pilihan lalai setiap ejen dan menjalankan `workflow.run(query, stream=True)`. Bagi setiap ejen, contoh ini merekodkan setiap `AgentResponseUpdate.response_id`yang berbeza. ID respons mengenal pasti satu respons model yang disimpan, bukan keseluruhan perbualan. Respons yang disimpan ialah bahan mentah
untuk penilaian — anda menilai respons *sebenar* yang menyerupai pengeluaran, bukannya respons yang dijana semula
.

### Langkah 2 — Ringkaskan perkara yang dirakam

Ringkasan ringkas memaparkan bilangan respons yang dihasilkan oleh setiap ejen, supaya anda boleh mengesahkan bahawa aliran kerja itu
benar-benar menggunakan ejen yang ingin anda nilai.

### Langkah 3 — Dapatkan respons akhir

Yang terakhir bagi setiap ejen `response_id` diambil melalui klien
yang serasi dengan OpenAI bagi projek itu (`project_client.get_openai_client().responses.retrieve(...)`) supaya anda boleh melihat pratonton
teks yang akan dinilai.

### Langkah 4 — Cipta penilaian

Penilaian dicipta dengan empat **penilai terbina dalam Foundry**:

| Penilai | `evaluator_name` | Perkara yang diukur |
|-----------|------------------|------------------|
| Kerelevanan | `builtin.relevance` | Adakah respons menjawab permintaan pengguna? |
| Kesandaran | `builtin.groundedness` | Adakah respons disokong oleh data yang diperoleh daripada/alat (dan bukannya hasil halusinasi)? |
| Ketepatan panggilan alat | `builtin.tool_call_accuracy` | Adakah alat yang betul dipanggil dengan argumen yang betul? |
| Penggunaan output alat | `builtin.tool_output_utilization` | Adakah ejen benar-benar menggunakan hasil alat dalam jawapannya? |

Setiap penilai dimulakan menggunakan penggunaan yang dinamakan oleh `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Mengapa empat penilai ini?** Kerelevanan dan kesandaran mengukur *kualiti jawapan*; Dua penilai
> mengukur *tingkah laku ejen* — aspek yang langsung tidak diukur oleh metrik NLP tradisional. Bagi sistem yang menggunakan
> alat dan melibatkan berbilang ejen, metrik alat sering menjadi tempat regresi sebenar tersembunyi.

### Langkah 5 — Jalankan penilaian

Yang dirakam `response_id`diserahkan kepada `evals.runs.create(...)` sebagai sumber data. Perkhidmatan
memainkan semula setiap respons yang disimpan melalui setiap penilai.

### Langkah 6 — Pantau dan baca hasil

Setelah selesai, contoh ini memaparkan bilangan hasil dan
**`report_url`** — pautan terus ke portal Foundry untuk anda memeriksa skor setiap metrik,
bilangan lulus/dan gagal serta respons yang dinilai satu per satu. Pelaksanaan yang gagal atau dibatalkan akan menimbulkan ralat. Contoh ini berhenti meninjau selepas 15 minit; tindakan ini **tidak** membatalkan pelaksanaan awan. Gunakan ID yang dipaparkan untuk menyemak portal.

---

## Jalankannya

```bash
python lesson-3-agent-evals/agent-evals.py
```

Secara lalai, penilaian dilakukan terhadap pertanyaan contoh pertama
(`"I'm new here! Has anyone worked at Microsoft here?"`). Dua lagi pertanyaan contoh untuk pembelajaran dan pengekodan
disertakan dalam `run_evaluation_workflow()` — tukar pemboleh ubah `query` untuk mencuba senario penghalaan
yang menggunakan lebih banyak ejen dalam satu pelaksanaan.

Aliran konsol yang dijangka:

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

## Kebolehcerapan dan pengesanan

Penilaian memberitahu anda *sejauh mana baik* respons yang dihasilkan; **kebolehcerapan** memberitahu anda *perkara yang berlaku*
untuk menghasilkannya. Skrip penilaian menggunakan ID respons yang disimpan dan tidak mengaktifkan pengesanan atau memerlukan sumber Application Insights. Untuk mengaktifkannya, sambungkan Application Insights kepada projek, pasang pengeksport pilihan dalam persekitaran maya anda dan aktifkannya sekali dalam `create_agents`, sejurus selepas membina `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Gunakan pengesanan untuk menyiasat skor yang rendah: contohnya, adakah ejen pekerja langsung memanggil carian fail? Jangan rakam kandungan sensitif bagi data pekerja sebenar. Pemerolehan dan penyimpanan telemetri boleh dikenakan caj.

---

## Daripada "berjalan" kepada "bagus": cara menggunakannya dalam amalan

- **Gerbang sebelum keluaran.** Jalankan penilaian terhadap set pertanyaan wakil yang tetap sebelum
  mempromosikan gesaan atau model baharu. Bandingkan skor dengan versi sebelumnya — anggap penurunan sebagai
  regresi.
- **Petunjuk kualiti setiap malam.** Jadualkan penilaian untuk mengesan hanyutan akibat perubahan data atau
  kebergantungan.
- **Gabungkan dengan ujian asas.** Jalankan [ujian asas Pelajaran 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  terhadap titik akhir yang telah digunakan. Gunakan penilaian mengikut jadual atau sebelum keluaran untuk pemeriksaan kualiti yang lebih mendalam; dalam kursus ini, kedua-dua semakan langsung tidak dijalankan secara automatik pada setiap penggabungan.

---

## Nota keserasian SDK

Contoh ini menggunakan klien OpenAI khusus projek dan [kontrak penilaian respons tersimpan](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Kekalkan kebergantungan kursus yang telah dipinkan semasa mengikuti panduan ini. Jika metrik khusus alat tidak mempunyai skor, semak sama ada respons itu benar-benar mengandungi panggilan alat atau outputnya; balasan yang hanya menyerahkan tugas bukanlah jawapan yang lengkap.

Pustaka klien OpenAI mungkin mengeluarkan amaran penamatan tentang API Evals OpenAI. Contoh ini memanggil **titik akhir projek Foundry anda**, dan bukannya `api.openai.com`; gunakan panduan Microsoft Foundry di atas untuk kontrak perkhidmatan Azure.

---

## Langkah seterusnya

Penilaian tidak terhenti selepas pelancaran. [Pelajaran 12](../lesson-12-production-monitoring/README.md) menilai trafik langsung dengan penilaian berterusan, [Pelajaran 9](../lesson-9-agent-optimizer/README.md) menggunakan set data penilaian untuk menambah baik ejen secara automatik (pratonton), dan [Pelajaran 13](../lesson-13-agent-cicd/README.md) menjadikan penilaian dan ujian asas sebagai gerbang permintaan tarik.

---

## Sumber

- [Menilai model dan aplikasi AI generatif (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Penilai terbina dalam untuk AI generatif](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Kebolehcerapan dalam Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkestrasi serahan tugas ejen](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Gambaran keseluruhan Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Ejen gesaan dalam Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gunakan abah-abah Microsoft Copilot dengan ejen gesaan (pratonton)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman abah-abah Microsoft Copilot dan daya tahan ejen terhos](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Ejen yang dikuasakan oleh abah-abah Microsoft Copilot dalam Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan ejen deklaratif dan enjin tersuai untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Penyepaduan Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Gambaran keseluruhan pengesanan ejen dan pertimbangan kos](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->