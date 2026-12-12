# Pelajaran 12: Pantau ejen dalam persekitaran produksi (penjejakan, KQL, penilaian berterusan)

> **Status:** disemak pada 10 Disember 2026. Penjejakan sisi pelayan tersedia secara umum; penjejakan sisi klien
> penjejakan, penilaian berterusan dan Evaluation Alerts berada dalam **(pratonton)**. Langkah yang dijalankan
> terhadap projek Microsoft Foundry langsung disenaraikan dalam **Perkara yang disahkan**.

[Pelajaran 3](../lesson-3-agent-evals/README.md) mengajar anda menilai ejen sebelum pelancaran dan
memperkenalkan kebolehcerapan. Pelajaran ini berkaitan dengan **selepas pelancaran**: anda mengetahui perkara yang dialami pengguna sebenar
seberapa pantas dan mahalnya, serta sama ada kualiti merosot, tanpa membaca log secara manual.

## Perkara yang akan anda pelajari

- Sambungkan sumber **Application Insights** berasaskan ruang kerja kepada projek Foundry supaya setiap pelaksanaan ejen menghasilkan jejak.
- Tambah **penjejakan sisi klien** (pratonton) supaya kod anda sendiri dan pelaksanaan ejen berkongsi satu ID jejak.
- Buat pertanyaan terhadap telemetri dengan **KQL**: pelaksanaan terkini, persentil kependaman, kadar ralat, penggunaan token dan kos.
- Lampirkan **peraturan penilaian berterusan** (pratonton) supaya sampel respons langsung diberi skor secara automatik, kemudian baca skornya.
- Ketahui perkara yang `azd ai agent monitor` lakukan (ejen terhos sahaja) dan tempat amaran digunakan.

## Prasyarat

- Pelajaran 1–3 selesai; projek Microsoft Foundry dengan `gpt-5.1` deployment; `az login` selesai.
- Python 3.12+ dan `pip install -r requirements.txt` di akar repositori, serta
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Kebenaran untuk mencipta sumber Application Insights dan ruang kerja Log Analytics, **Log Analytics Reader**
  padanya untuk menjalankan pertanyaan, dan **Foundry User** untuk identiti terurus projek (yang diperlukan oleh peraturan penilaian).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` dan isikan ruang letak.

## 1. Sambungkan Application Insights kepada projek

Cipta ruang kerja Log Analytics dan sumber Application Insights berasaskan ruang kerja, kemudian sambungkannya:
dalam portal Foundry, pilih **Operate > Admin** (atau **Build > Agents > Traces**) dan **Connect** sumber
Application Insights. Jejak sisi pelayan untuk ejen prompt dan ejen terhos akan mengalir secara automatik;
anda tidak perlu menambah kod.

Portal melakukannya dengan satu klik. Untuk menskripkannya, cipta sumber dengan `az`, kemudian tambahkan
sambungan projek dalam kategori `AppInsights` (sambungan itu ialah anak projek dalam ARM):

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

Letakkan rentetan sambungan dalam `.env` sebagai `APPLICATIONINSIGHTS_CONNECTION_STRING` dan ID ARM komponen sebagai
`APPINSIGHTS_RESOURCE_ID`. Mencipta sumber App Insights turut mencipta peraturan amaran *Failure Anomalies* pengesan pintar
dalam kumpulan sumber anda; ingat untuk memasukkannya dalam [Pembersihan](#clean-up).

## 2. Cipta ejen dan keluarkan jejak

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (penjejakan sisi klien, **pratonton**) mengkonfigurasi pengeksport Azure Monitor, mengajukan tiga
soalan melalui titik akhir Responses projek dan mencetak **ID Jejak**. Permintaan mesti melalui
titik akhir projek dengan `agent_reference`, jika tidak, penilaian berterusan tidak dapat melihatnya.
Prompt dan jawapan **tidak** direkodkan melainkan anda menghantar `--record-content`; gunakan itu hanya dalam pembangunan.
`--entra-auth` mengeksport dengan identiti Entra anda dan bukannya kunci rentetan sambungan (tidak disahkan secara langsung).

Telemetri mengambil masa beberapa minit untuk muncul dalam Application Insights. Tunggu sekali, kemudian jalankan pertanyaan. Sejurus selepas anda
menyambungkan Application Insights, perkhidmatan mungkin mengambil masa beberapa minit untuk mula menghalakan span sisi pelayan kepadanya:
dalam semakan langsung, tiga pelaksanaan pertama yang dihantar sejurus selepas sambungan menghasilkan span sisi klien sahaja, manakala
pelaksanaan yang dihantar kemudian menghasilkan kedua-duanya. Jika span sisi pelayan tiada, hantar lebih banyak soalan selepas menunggu sebentar.

## 3. Buat pertanyaan terhadap telemetri dengan KQL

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

Harga di atas hanyalah ruang letak; gunakan angka terkini daripada halaman harga Foundry.
Span ejen dimasukkan ke dalam jadual `dependencies` . Medan yang digunakan oleh pertanyaan, semuanya diperhatikan dalam pelaksanaan langsung:

| Medan dalam `customDimensions` | Maksud |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Ejen dan versi yang menghasilkan span |
| `gen_ai.request.model`, `gen_ai.response.model` | Model yang diminta dan model yang menjawab (respons mempunyai akhiran tarikh) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Token bagi setiap panggilan model, pada span `chat` span |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Sertai jejak dengan perbualan atau respons |

Dua perkara yang mengejutkan orang:

- **Setiap pelaksanaan muncul dua kali.** Perkhidmatan mengeluarkan `invoke_agent <name>:<version>` dan, dengan penjejakan sisi klien,
  proses anda mengeluarkan `invoke_agent <name>`. Span perkhidmatan mempunyai `gen_ai.agent.version`; pertanyaan pelaksanaan, volum dan
  ralat hanya menggunakan span itu supaya setiap pelaksanaan dikira sekali sahaja.
- **Nama model mempunyai akhiran tarikh** (contohnya `gpt-5.1-2025-11-13`), jadi kumpulkan mengikut model, bukan nama deployment.

Diperhatikan dalam pelaksanaan langsung (3 soalan): `chat` p50 kira-kira 1.7 s, perkhidmatan `invoke_agent` p50 kira-kira 2.5 s, dan
266 token input serta 505 token output. Pertanyaan ralat tidak mengembalikan baris kerana tiada apa-apa yang gagal. Pertanyaan kegagalan panggilan alat
kegagalan (`execute_tool`) ditulis dengan cara yang sama tetapi **tidak disahkan secara langsung**: ejen demo tidak mempunyai alat.

## 4. Beri skor kepada trafik langsung dengan penilaian berterusan (pratonton)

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

Peraturan itu dicetuskan pada `responseCompleted`, mengambil sampel daripada peratusan respons (`--sampling-rate`) dan mengehadkan kos dengan
`--max-hourly-runs` (lalai perkhidmatan ialah 100 pelaksanaan sejam). Setiap respons yang dijadikan sampel menjadi satu pelaksanaan penilaian
yang diberi skor oleh penilai (lalai: kerelevanan, pematuhan tugas, keganasan). Gunakan kadar pensampelan yang rendah dalam
trafik sebenar. Satu `scheduled` varian (`--interval-hours`, `--max-traces`) memberi skor kepada jejak terkini mengikut pemasa; ciri ini
**pratonton** dan **tidak disahkan secara langsung**.

Hasil langsung: tiga respons menghasilkan tiga pelaksanaan yang selesai. Permintaan luar topik yang ditolak dengan betul oleh ejen
mendapat skor 1.0 untuk kerelevanan dan gagal melepasi ambang tersebut. Ini mengingatkan kita supaya membaca kegagalan sebelum
bertindak berdasarkan hasilnya: penolakan boleh menjadi tingkah laku yang betul.

**API yang mana?** Kursus ini menggunakan `openai_client.evals.create` bersama `project_client.evaluation_rules.create_or_update`
kerana itulah yang didokumenkan oleh halaman penilaian berterusan Learn pada masa ini. SDK OpenAI mencetak
`DeprecationWarning` yang menyatakan bahawa Evals API telah ditamatkan, dan Learn tidak menyebutnya. Semak semula halaman itu
sebelum anda membina sesuatu berdasarkannya; pelajaran ini tidak meneka penggantinya.

## 5. Pantau log langsung dengan `azd ai agent monitor`

Untuk **ejen** terhos (Pelajaran 4, 5 dan 8) anda boleh menstrim log kontena:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Ia tidak berfungsi untuk ejen prompt dalam pelajaran ini. Bendera telah disemak berbanding `azd ai agent monitor
--help` (azd agents 1.3.1) tetapi perintah itu **tidak disahkan secara langsung**.

## 6. Amaran dan papan pemuka (langkah seterusnya)

Tidak disahkan secara langsung, kecuali bahawa penciptaan Application Insights turut mencipta peraturan amaran *Failure Anomalies* .
Tab Foundry **Build > Agents > Monitor** memaparkan penilaian berulang, red teaming berjadual (pratonton)
dan Evaluation Alerts (pratonton). Peraturan amaran Azure Monitor pada KQL anda sendiri (contohnya kadar ralat melebihi
ambang) ialah langkah seterusnya; bina peraturan itu daripada pertanyaan dalam `kql_queries.py`.

## Perkara yang disahkan

Disahkan pada 10 Disember 2026 dengan azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 dan openai 3.63.0, terhadap projek langsung:
mencipta sumber, sambungan projek, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` dan `errors` dengan penapis akhir pada `gen_ai.agent.version`, disemak
berbanding kiraan mentah kedua-dua jenis span; `trace`, `latency` dan `tokens` dalam pelaksanaan terdahulu),
`create_evaluation_rule.py` (penilai, berterusan, senarai, hasil, jeda, sambung semula, padam) dan pembersihan.
Pertanyaan `errors` tidak mengembalikan baris kerana tiada apa-apa yang gagal, jadi laluan kegagalannya tidak diuji secara langsung.
**Tidak disahkan secara langsung:** peraturan berjadual, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
pertanyaan kegagalan panggilan alat, peraturan amaran dan paparan portal. Ujian luar talian dalam
`tests/test_production_monitoring.py` tidak memerlukan rangkaian.

## Pembersihan

Padam mengikut turutan ini. Padam peraturan berjadual dahulu supaya pengebilannya dihentikan:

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

## Penyelesaian masalah

| Gejala | Pembaikan |
|---|---|
| Pertanyaan tidak mengembalikan baris | Tunggu beberapa minit selepas pelaksanaan; sahkan julat masa dan `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Mesin perlahan; tetapkan `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Pelaksanaan penilaian berakhir dengan kegagalan | Panggil ejen melalui titik akhir Responses projek dengan `agent_reference`. |
| Peraturan penilaian ditolak | Berikan identiti terurus projek peranan **Foundry User** pada sumber Foundry. |
| Pertanyaan dilarang | Tambah **Log Analytics Reader** (dan Privileged Monitoring Data Reader untuk jadual terlindung). |
| HTTP 429 daripada API pertanyaan | Pembantu akan menunggu seketika dan mencuba semula; kurangkan julat. |
| Kiraan kelihatan berganda | Anda sedang mengira span klien dan perkhidmatan; tapis pada `gen_ai.agent.version`. |

## Sumber

- [Sediakan penjejakan untuk ejen Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Penjejakan sisi klien (pratonton)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Penilaian berterusan dan berjadual (pratonton)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Papan pemuka pemantauan ejen](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Langkah seterusnya

- Gunakan isyarat ini untuk menambah baik ejen dalam [Pelajaran 9](../../../lesson-9-agent-optimizer).
- Tetapkan syarat keluaran berdasarkan penilaian dan lancarkan dengan selamat dalam [Pelajaran 13](../../../lesson-13-agent-cicd).
- Jadualkan pelaksanaan berulang atau dipacu peristiwa dengan [Pelajaran 10: rutin](../lesson-10-routines/README.md) (pratonton).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->