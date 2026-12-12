# Pelajaran 12: Memantau agen di produksi (pelacakan, KQL, evaluasi berkelanjutan)

> **Status:** diperiksa 10 Desember 2026. Pelacakan sisi server tersedia secara umum; pelacakan sisi klien
> pelacakan, evaluasi berkelanjutan, dan Peringatan Evaluasi berada dalam **(pratinjau)**. Langkah-langkah yang dijalankan
> terhadap proyek Microsoft Foundry aktif tercantum di **Yang divalidasi**.

[Pelajaran 3](../lesson-3-agent-evals/README.md) mengajarkan Anda mengevaluasi agen sebelum peluncuran dan
memperkenalkan observabilitas. Pelajaran ini membahas **setelah peluncuran**: Anda mengetahui apa yang dialami pengguna nyata
seberapa cepat dan mahal prosesnya, serta apakah kualitasnya menurun, tanpa membaca log secara manual.

## Yang akan Anda pelajari

- Hubungkan sumber daya **Application Insights** berbasis ruang kerja ke proyek Foundry agar setiap proses agen menghasilkan jejak.
- Tambahkan **pelacakan sisi klien** (pratinjau) agar kode Anda sendiri dan proses agen berbagi satu ID jejak.
- Buat kueri telemetri dengan **KQL**: proses terbaru, persentil latensi, rasio kesalahan, penggunaan token, dan biaya.
- Lampirkan **aturan evaluasi berkelanjutan** (pratinjau) agar sampel respons aktif dinilai secara otomatis, lalu baca skornya.
- Ketahui apa yang `azd ai agent monitor` lakukan (hanya untuk agen yang dihosting) dan di mana peringatan berperan.

## Prasyarat

- Pelajaran 1–3 telah diselesaikan; proyek Microsoft Foundry dengan `gpt-5.1` deployment; `az login` selesai.
- Python 3.12+ dan `pip install -r requirements.txt` di akar repositori, serta
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Hak untuk membuat sumber daya Application Insights dan ruang kerja Log Analytics, **Log Analytics Reader**
  pada keduanya untuk menjalankan kueri, dan **Foundry User** untuk identitas terkelola proyek (yang diperlukan oleh aturan evaluasi).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` dan isi placeholder.

## 1. Hubungkan Application Insights ke proyek

Buat ruang kerja Log Analytics dan sumber daya Application Insights berbasis ruang kerja, lalu hubungkan:
di portal Foundry, pilih **Operate > Admin** (atau **Build > Agents > Traces**) dan **Connect** sebuah
sumber daya Application Insights. Jejak sisi server untuk agen prompt dan agen yang dihosting akan mengalir secara otomatis;
Anda tidak perlu menambahkan kode.

Portal melakukan ini dengan satu klik. Untuk membuat skripnya, buat sumber daya dengan `az`, lalu tambahkan koneksi proyek
dengan kategori `AppInsights` (koneksi tersebut merupakan turunan proyek di ARM):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Masukkan string koneksi ke `.env` sebagai `APPLICATIONINSIGHTS_CONNECTION_STRING` dan ID ARM komponen sebagai
`APPINSIGHTS_RESOURCE_ID`. Membuat sumber daya App Insights juga membuat *Failure Anomalies* detektor pintar
aturan peringatan di grup sumber daya Anda; ingatlah hal ini saat [Membersihkan](#clean-up).

## 2. Buat agen dan hasilkan jejak

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (pelacakan sisi klien, **pratinjau**) mengonfigurasi eksportir Azure Monitor, mengajukan tiga
pertanyaan melalui endpoint Responses proyek, dan mencetak **ID Jejak**. Permintaan harus melalui
endpoint proyek dengan `agent_reference`, jika tidak, evaluasi berkelanjutan tidak dapat melihatnya.
Prompt dan jawaban **tidak** dicatat kecuali Anda meneruskan `--record-content`; gunakan ini hanya dalam pengembangan.
`--entra-auth` mengekspor menggunakan identitas Entra Anda, bukan kunci string koneksi (belum diverifikasi secara langsung).

Telemetri memerlukan beberapa menit untuk muncul di Application Insights. Tunggu sekali, lalu jalankan kueri. Tepat setelah Anda
menghubungkan Application Insights, layanan mungkin memerlukan beberapa menit untuk mulai mengarahkan rentang sisi server ke sana:
dalam pemeriksaan langsung, tiga proses pertama yang dijalankan tepat setelah koneksi hanya mengirim rentang sisi klien, sedangkan
proses yang dijalankan kemudian menghasilkan keduanya. Jika rentang sisi server tidak muncul, kirim lebih banyak pertanyaan setelah menunggu sebentar.

## 3. Buat kueri telemetri dengan KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

Harga di atas hanya placeholder; gunakan angka terkini dari halaman harga Foundry.
Rentang agen masuk ke tabel `dependencies` . Kolom yang digunakan kueri, semuanya diamati dalam proses langsung:

| Kolom dalam `customDimensions` | Makna |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Agen dan versi yang menghasilkan rentang |
| `gen_ai.request.model`, `gen_ai.response.model` | Model yang diminta dan model yang menjawab (respons menyertakan akhiran tanggal) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Token per pemanggilan model, pada `chat` rentang |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Gabungkan jejak dengan percakapan atau respons |

Ada dua hal yang mengejutkan orang:

- **Setiap proses muncul dua kali..** Layanan menghasilkan `invoke_agent <name>:<version>` dan, dengan pelacakan sisi klien,
  proses Anda menghasilkan `invoke_agent <name>`. Rentang layanan memiliki `gen_ai.agent.version`; kueri proses, volume, dan
  kesalahan hanya menggunakan yang itu agar setiap proses dihitung sekali.
- **Nama model menyertakan akhiran tanggal** (misalnya `gpt-5.1-2025-11-13`), jadi kelompokkan berdasarkan model, bukan nama deployment.

Teramati dalam proses langsung (3 pertanyaan): `chat` p50 sekitar 1,7 dtk, layanan `invoke_agent` p50 sekitar 2,5 dtk, dan
266 token input ditambah 505 token output. Kueri kesalahan tidak menghasilkan baris karena tidak ada kegagalan. Kueri
kegagalan pemanggilan alat (`execute_tool`) ditulis dengan cara yang sama, tetapi **belum diverifikasi secara langsung**: agen demo tidak memiliki alat.

## 4. Nilai lalu lintas aktif dengan evaluasi berkelanjutan (pratinjau)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

Aturan dipicu pada `responseCompleted`, mengambil sampel persentase respons (`--sampling-rate`) dan membatasi biaya dengan
`--max-hourly-runs` (default layanan adalah 100 proses per jam). Setiap respons yang dijadikan sampel menjadi satu proses evaluasi
yang dinilai oleh evaluator (default: relevansi, kepatuhan tugas, kekerasan). Gunakan tingkat pengambilan sampel rendah pada
lalu lintas. Sebuah `scheduled` varian (`--interval-hours`, `--max-traces`) menilai jejak terbaru berdasarkan pengatur waktu; fitur ini
**pratinjau** dan **belum diverifikasi secara langsung**.

Hasil langsung: tiga respons menghasilkan tiga proses yang selesai. Permintaan di luar topik yang dengan tepat
ditolak agen mendapat skor relevansi 1,0 dan tidak memenuhi ambang tersebut. Ini mengingatkan kita untuk membaca kegagalan sebelum
menindaklanjutinya: penolakan bisa menjadi tindakan yang tepat.

**API yang mana??** Kursus ini menggunakan `openai_client.evals.create` ditambah `project_client.evaluation_rules.create_or_update`
karena itulah yang didokumentasikan halaman evaluasi berkelanjutan Learn saat ini. SDK OpenAI mencetak pesan
`DeprecationWarning` bahwa Evals API sudah usang, dan Learn tidak menyebutkannya. Periksa kembali halaman tersebut
sebelum Anda mengembangkan solusi berdasarkan ini; pelajaran ini tidak menebak penggantinya.

## 5. Pantau log aktif dengan `azd ai agent monitor`

Untuk agen **yang dihosting** di (Pelajaran 4, 5, dan 8) Anda dapat mengalirkan log kontainer:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Fitur ini tidak berfungsi untuk agen prompt dalam pelajaran ini. Bendera diperiksa menggunakan `azd ai agent monitor
--help` (azd agents 1.3.1) tetapi perintahnya **belum diverifikasi secara langsung**.

## 6. Peringatan dan dasbor (langkah selanjutnya)

Belum diverifikasi secara langsung, kecuali bahwa membuat Application Insights juga membuat aturan peringatan *Failure Anomalies* .
Tab **Build > Agents > Monitor** di Foundry menampilkan evaluasi berulang, red teaming terjadwal (pratinjau)
dan Peringatan Evaluasi (pratinjau). Aturan peringatan Azure Monitor berdasarkan KQL Anda sendiri (misalnya rasio kesalahan di atas
ambang batas) adalah langkah selanjutnya; buatlah berdasarkan kueri di `kql_queries.py`.

## Yang divalidasi

Divalidasi pada 10 Desember 2026 dengan azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0, dan openai 3.63.0 terhadap proyek aktif:
membuat sumber daya, koneksi proyek, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` dan `errors` dengan filter akhir pada `gen_ai.agent.version`, diperiksa
terhadap hitungan mentah kedua jenis rentang; `trace`, `latency` dan `tokens` dalam proses sebelumnya),
`create_evaluation_rule.py` (evaluator, continuous, list, results, pause, resume, delete) dan pembersihan.
Kueri `errors` tidak menghasilkan baris karena tidak ada yang gagal, jadi jalur kegagalannya tidak diuji secara langsung.
**Belum diverifikasi secara langsung:** aturan terjadwal, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
kueri kegagalan pemanggilan alat, aturan peringatan, dan tampilan portal. Pengujian offline di
`tests/test_production_monitoring.py` tidak memerlukan jaringan.

## Membersihkan

Hapus dengan urutan berikut. Hapus aturan terjadwal terlebih dahulu agar biaya tidak terus berjalan:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Pemecahan masalah

| Gejala | Perbaikan |
|---|---|
| Kueri tidak menghasilkan baris | Tunggu beberapa menit setelah proses selesai; pastikan rentang waktu dan `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Mesin lambat; atur `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Proses evaluasi berakhir dengan status gagal | Panggil agen melalui endpoint Responses proyek dengan `agent_reference`. |
| Aturan evaluasi ditolak | Berikan identitas terkelola proyek peran **Foundry User** pada sumber daya Foundry. |
| Kueri dilarang | Tambahkan **Log Analytics Reader** (dan Privileged Monitoring Data Reader untuk tabel yang dilindungi). |
| HTTP 429 dari API kueri | Helper melakukan jeda dan mencoba lagi; kurangi rentang waktu. |
| Jumlah tampak berlipat ganda | Anda menghitung rentang sisi klien dan layanan; filter berdasarkan `gen_ai.agent.version`. |

## Sumber

- [Menyiapkan pelacakan untuk agen Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Pelacakan sisi klien (pratinjau)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Evaluasi berkelanjutan dan terjadwal (pratinjau)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Dasbor pemantauan agen](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Langkah selanjutnya

- Gunakan sinyal ini untuk meningkatkan agen di [Pelajaran 9](../../../lesson-9-agent-optimizer).
- Terapkan gerbang rilis berdasarkan evaluasi dan lakukan deployment dengan aman di [Pelajaran 13](../../../lesson-13-agent-cicd).
- Jadwalkan proses berulang atau yang dipicu peristiwa dengan [Pelajaran 10: rutinitas](../lesson-10-routines/README.md) (pratinjau).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->