# Pelajaran 10: Jalankan ejen mengikut jadual atau peristiwa dengan rutin (pratonton)

> **Pratonton.** Rutin dan sambungan `azd ai routine` dalam pratonton dan mungkin berubah. Pelajaran ini disemak berdasarkan Microsoft Learn dan perkhidmatan langsung pada 10 Disember 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Setakat ini, anda memulakan setiap larian ejen sendiri. Satu **rutin** memberitahu Microsoft Foundry supaya memanggil ejen untuk anda apabila pencetus diaktifkan: pada waktu tertentu, mengikut jadual cron, atau apabila peristiwa tiba. Dalam pelajaran ini, anda membina ejen "ringkasan standup" kecil, menjalankannya daripada rutin sekali sahaja dan rutin cron, memeriksa larian, dan memadamkan semuanya.

## Perkara yang disahkan

| Bahagian | Status |
|------|--------|
| Ujian luar talian (`tests/test_routines.py`): skema YAML, minimum cron, logik pembantu, arahan README, tanpa pengecam | Lulus secara setempat; CI menjalankannya pada setiap permintaan tarik |
| Mencipta ejen dan rutin dengan SDK Python; rutin sekali sahaja dan rutin `*/5` cron masing-masing dicetuskan dan selesai; `enable`, `disable`, `dispatch`, `list`, `delete` | Dijalankan secara langsung pada 10 Disember 2026 |
| `azd ai routine create --file`, `show`, `delete` | Larian langsung. `list` mengembalikan "No routines found" walaupun rutin wujud; gunakan SDK untuk `list` (lihat [Penyelesaian masalah](#troubleshooting)) |
| Membaca balasan ejen untuk larian rutin | **Tidak disahkan.** Rekod larian memberikan `response_id`, tetapi permintaan untuk mendapatkannya daripada Responses API mengembalikan 404 dalam ujian kami |
| Pencetus peristiwa (`github_issue`, Teams `custom`) | **Tidak dijalankan.** Pencetus ini memerlukan sambungan GitHub atau Teams; ia hanya diterangkan berdasarkan Learn |
| `azd ai routine update`, dan `create` dengan `--trigger/--at/--time-zone` bendera | **Tidak diuji secara langsung** |

## Objektif pembelajaran

- Terangkan maksud rutin dan perkara yang bukan rutin.
- Pilih pencetus (sekali sahaja, berulang, peristiwa) dan patuhi hadnya.
- Tulis rutin sebagai fail YAML atau cipta rutin daripada baris perintah atau Python.
- Baca sejarah larian, jeda rutin dan **padamkannya** supaya penggunaan token dihentikan.

## Prasyarat

- Pelajaran 1–2 (ejen prompt) dan, untuk kes terhos, [Pelajaran 4](../lesson-4-agentdeployment/README.md) dan [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).
- Projek Microsoft Foundry dengan `gpt-5.1` deployment di [rantau yang disokong](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (bukan UK West, Switzerland West, Japan West, UAE North atau Norway East).
- Peranan **Foundry User** atau lebih tinggi (atau lebih tinggi) pada projek.
- Python 3.12+, Azure CLI (`az login`) dan Azure Developer CLI (`azd`) dengan sambungan routines: `azd ext install azure.ai.routines`.

> **Kos.** Rutin terus dicetuskan dan setiap pencetusan menjalankan model, sehinggalah anda memadamkannya. Padamkan setiap rutin yang anda cipta. Bahagian [Pembersihan](#clean-up) perlu diutamakan, bukan dibuat terakhir.

## 1. Maksud rutin

Rutin ialah peraturan tersimpan: **satu pencetus** ditambah **satu tindakan**. Apabila pencetus diaktifkan, Foundry memanggil ejen anda dengan input yang anda simpan. Rutin bukanlah:

| Bukan | Sebab |
|-----------|-----|
| Panggilan [A2A](../lesson-7-multi-agent-a2a/README.md) panggilan | A2A ialah satu ejen memanggil ejen lain sementara anda menunggu. Rutin tiada pemanggil: platform ialah pemanggilnya, kemudian. |
| Kerja CI atau cron pada komputer anda | Ia berjalan dalam Foundry dengan identiti ejen, walaupun komputer riba anda dimatikan. |
| Gelung ejen terhos itu sendiri | Ejen terhos menjalankan kod anda apabila dipanggil. Rutin menentukan *bila* hendak memanggilnya. Alat peringatan khusus ejen terhos membolehkan ejen menjadualkan dirinya sendiri. |

### Pencetus

| Pencetus `type` | Dicetuskan | Had |
|----------------|-------|--------|
| `schedule` | Pada ungkapan cron 5 medan | Sekurang-kurangnya 5 minit antara larian (perkhidmatan menolak `*/2 * * * *`); `time_zone` diperlukan (nama IANA atau Windows) |
| `timer` | Sekali, pada waktu ISO 8601 dengan ofset UTC | Sekali sahaja; tidak berulang |
| `github_issue` | Apabila isu dibuka atau ditutup | Memerlukan sambungan GitHub, pemilik, repositori dan `issue_event` |
| `custom` (Teams) | Apabila mesej saluran baharu diterima | Memerlukan sambungan Teams dan butiran saluran |

### Tindakan, input dan identiti

- Tindakannya ialah `invoke_agent_responses_api` (protokol Responses) atau `invoke_agent_invocations_api`. Namakan sasaran dengan tepat salah satu daripada `agent_name` atau `agent_endpoint_id`. Ejen prompt dan terhos berfungsi; ejen aliran kerja tidak.
- `input` ialah perkara yang diterima oleh ejen. Untuk pencetus peristiwa, muatan peristiwa menggantikannya.
- Secara lalai, rutin berjalan menggunakan **identiti ejen**. `authorization.identity: creator` menjalankannya sebagai anda, tetapi anda hanya boleh menetapkannya semasa mencipta rutin.
- Penghantaran yang gagal akan dicuba semula (sehingga 5 percubaan). Larian ditandakan selesai apabila titik akhir ejen menerima panggilan dengan status 2xx, bukannya apabila ejen selesai menjalankan tugasnya.

### Fail YAML atau baris perintah?

| Gunakan | Bila |
|-----|------|
| Fail YAML (`--file`, atau `manage_routines.py create FILE`) | Mudah disemak, boleh diulang, boleh disimpan dalam kawalan sumber |
| Bendera (`azd ai routine create --trigger ...`) | Percubaan pantas |

**Nama medan berbeza mengikut alat.** Fail dalam [`routines/`](../../../lesson-10-routines/routines) menggunakan nama camelCase `azd` menjangkakan (`cronExpression`, `timeZone`, `agentName`). `azd` ditolak snake_case dalam `--file` dalam ujian kami. REST API dan SDK Python menggunakan snake_case (`cron_expression`), jadi `manage_routines.py` menukarkannya untuk anda.

## 2. Cipta ejen sasaran

Ejen contoh ini hanya terdiri daripada arahan: ia menukar beberapa nota menjadi ringkasan standup dengan tiga butiran. Tetapkan titik akhir, kemudian cipta ejen itu.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Pratonton rutin tanpa menghantarnya

`--dry-run` mengesahkan fail (minimum cron, zon waktu, satu pencetus, satu medan ejen) dan mencetak isi SDK. Tiada apa-apa yang dicipta.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Jalankan sekali, lima minit dari sekarang

`--run-in-minutes` menggantikan tarikh pemegang tempat dalam fail dengan "sekarang tambah N minit" dalam UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Sejurus selepas penciptaan, `runs` sudah menunjukkan satu larian, `Running` dalam fasa `queued`. Jalankan sekali lagi selepas waktunya berlalu: statusnya menjadi `Finished` / `completed`, dengan `attempt_source` `timer_delivery`, satu `response_id` dan satu `task_id`. Dalam ujian kami, larian berakhir kira-kira satu saat selepas waktu pencetusnya.

Cetuskankan rutin apabila diminta dengan `dispatch`; input ini hanya digunakan untuk larian ini:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Jalankan mengikut jadual, kemudian jedakannya

Cipta rutin hari bekerja, senaraikannya, kemudian nyahdayakan dan dayakannya semula. Rutin yang dinyahdayakan tidak akan dicetuskan.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Kedua-dua `*.disabled.yaml` fail menunjukkan rutin yang dicipta dengan `enabled: false`: rumusan hari Jumaat, dan satu lagi yang menggunakan `authorization.identity: creator`. Ciptakannya dalam keadaan dinyahdayakan, baca dengan `show`, dan dayakan hanya apabila anda benar-benar mahu.

## 6. Perkara yang sama dengan `azd`

`azd` membaca fail yang sama. Arahan ini memerlukan titik akhir projek (`-p`, atau `azd ai project set`) dan sesi yang telah dilog masuk `az` . Pada komputer yang perlahan, panggilan pertama mungkin gagal dengan ralat log masuk sehingga token Azure CLI dicache; jalankan `az account get-access-token` sekali dan cuba lagi.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Bendera digunakan untuk percubaan pantas, contohnya `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Jenis pencetus, jenis tindakan dan identiti penghantaran hanya boleh ditetapkan semasa penciptaan; `update` mengubah selebihnya. Jalankan `azd ai routine create --help` untuk melihat senarai penuh.

## Pembersihan

Padamkan **rutin dahulu, kemudian ejen**. Rutin yang tertinggal akan terus mencetuskan ejen yang sudah tiada, atau terus menggunakan token jika ejen itu masih ada. Nama yang tidak pernah dicipta hanya akan melaporkan "not found".

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` sepatutnya tidak menunjukkan apa-apa milik anda sebelum anda memadamkan ejen.

## Uji bahagian luar talian

Dari direktori akar repositori: `python -m unittest discover -v -s tests -p test_routines.py`. Ia tidak memerlukan akses Azure.

## Penyelesaian masalah

| Gejala | Punca dan pembaikan |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Selang cron kurang daripada 5 minit. Gunakan `*/5` atau lebih lama. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Anda memberikan fail `azd` kepada arahan create sebagai snake_case . Gunakan camelCase, atau cipta dengannya menggunakan `manage_routines.py`. |
| `azd` gagal dengan `AzureDeveloperCLICredential: exit status 1` | Perolehan token `az` yang perlahan. Jalankan `az account get-access-token` sekali, kemudian cuba lagi. |
| `azd ai routine list` memaparkan "No routines found" | Dilihat dalam versi 1.0.0 ketika perkhidmatan mempunyai rutin. Gunakan `python manage_routines.py list`. |
| Rutin sekali sahaja tidak pernah dicetuskan | `at` berada pada masa lalu, tiada ofset UTC, atau rutin dinyahdayakan. |
| 404 semasa mendapatkan `response_id` | rekod larian. Dilihat dalam ujian kami; baca rekod larian daripada `runs` sebaliknya. |
| Ralat kebenaran | Anda memerlukan peranan Foundry User atau lebih tinggi pada projek. |

## Langkah seterusnya

- Pantau larian rutin, kos dan kegagalan dalam [Pelajaran 12: pemantauan pengeluaran](../lesson-12-production-monitoring/README.md).
- Bandingkan dengan panggilan antara ejen dalam [Pelajaran 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Sumber

- [Jalankan ejen dengan routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Alat peringatan untuk ejen terhos (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->