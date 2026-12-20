# Pelajaran 10: Jalankan agen sesuai jadwal atau peristiwa dengan routines (pratinjau)

> **Pratinjau.** Routines dan ekstensi `azd ai routine` masih dalam pratinjau dan dapat berubah. Pelajaran ini diperiksa berdasarkan Microsoft Learn dan layanan aktif pada 10 Desember 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Sejauh ini, Anda memulai sendiri setiap proses agen. Sebuah **routine** memberi tahu Microsoft Foundry untuk memanggil agen bagi Anda saat pemicu aktif: pada waktu tertentu, menurut jadwal cron, atau saat peristiwa tiba. Dalam pelajaran ini, Anda membuat agen kecil "standup digest", menjalankannya dari routine sekali jalan dan routine cron, memeriksa prosesnya, lalu menghapus semuanya.

## Yang divalidasi

| Bagian | Status |
|------|--------|
| Pengujian offline (`tests/test_routines.py`): skema YAML, minimum cron, logika helper, perintah README, tanpa identifier | Lulus secara lokal; CI menjalankannya di setiap pull request |
| Membuat agen dan routines dengan Python SDK; routine sekali jalan dan `*/5` routine cron masing-masing terpicu dan selesai; `enable`, `disable`, `dispatch`, `list`, `delete` | Dijalankan secara langsung pada 10 Desember 2026 |
| `azd ai routine create --file`, `show`, `delete` | Dijalankan secara langsung. `list` mengembalikan "No routines found" saat routines tersedia; gunakan SDK `list` (lihat [Pemecahan masalah](#troubleshooting)) |
| Membaca balasan agen untuk proses routine | **Tidak diverifikasi.** Catatan proses memberikan `response_id`, tetapi pengambilannya dari Responses API mengembalikan 404 dalam pengujian kami |
| Pemicu peristiwa (`github_issue`Teams `custom`) | **Tidak dijalankan.** Memerlukan koneksi GitHub atau Teams; hanya dijelaskan berdasarkan Learn |
| `azd ai routine update`, dan `create` dengan `--trigger/--at/--time-zone` flag | **Tidak dijalankan secara langsung** |

## Tujuan pembelajaran

- Jelaskan apa itu routine dan apa yang bukan.
- Pilih pemicu (sekali jalan, berulang, peristiwa) serta pahami batasannya.
- Tulis routine sebagai file YAML atau buat dari baris perintah atau Python.
- Baca riwayat proses, jeda routine, dan **hapus** agar routine berhenti menggunakan token.

## Prasyarat

- Pelajaran 1–2 (agen prompt) dan, untuk kasus yang di-host, [Pelajaran 4](../lesson-4-agentdeployment/README.md) dan [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).
- Proyek Microsoft Foundry dengan sebuah `gpt-5.1` deployment, di [wilayah yang didukung](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (bukan UK West, Switzerland West, Japan West, UAE North, atau Norway East).
- Peran **Foundry User** atau yang lebih tinggi (atau lebih tinggi) pada proyek.
- Python 3.12+, Azure CLI (`az login`) dan Azure Developer CLI (`azd`) dengan ekstensi routines: `azd ext install azure.ai.routines`.

> **Biaya.** Routine akan terus terpicu, dan setiap pemicuan menjalankan model, sampai Anda menghapusnya. Hapus setiap routine yang Anda buat. Bagian [Pembersihan](#clean-up) harus selalu Anda ingat sejak awal, bukan di akhir.

## 1. Apa itu routine

Routine adalah aturan tersimpan: **satu pemicu** ditambah **satu tindakan**. Saat pemicu aktif, Foundry memanggil agen Anda dengan input yang disimpan. Routine bukanlah:

| Bukan | Alasannya |
|-----------|-----|
| Sebuah [A2A](../lesson-7-multi-agent-a2a/README.md) panggilan | A2A adalah satu agen yang memanggil agen lain sementara Anda menunggu. Routine tidak memiliki pemanggil: platformlah yang menjadi pemanggilnya nanti. |
| Pekerjaan CI atau cron di komputer Anda | Routine berjalan di Foundry, dengan identitas agen, bahkan saat laptop Anda mati. |
| Loop milik agen yang di-host | Agen yang di-host menjalankan kode Anda saat dipanggil. Routine menentukan *kapan* agen dipanggil. Sebagai gantinya, alat pengingat khusus agen yang di-host memungkinkan agen menjadwalkan dirinya sendiri. |

### Pemicu

| Pemicu `type` | Waktu terpicu | Batasan |
|----------------|-------|--------|
| `schedule` | Pada ekspresi cron 5 bidang | Jarak antarproses minimal 5 menit (layanan akan menolak `*/2 * * * *`); `time_zone` wajib (Nama IANA atau Windows) |
| `timer` | Sekali, pada waktu ISO 8601 dengan offset UTC | Hanya sekali; tidak berulang |
| `github_issue` | Saat sebuah issue dibuka atau ditutup | Memerlukan koneksi GitHub, pemilik, repositori, dan `issue_event` |
| `custom` (Teams) | Saat ada pesan baru di kanal | Memerlukan koneksi Teams dan detail kanal |

### Tindakan, input, dan identitas

- Tindakannya adalah `invoke_agent_responses_api` (protokol Responses) atau `invoke_agent_invocations_api`. Tentukan target dengan tepat salah satu dari `agent_name` atau `agent_endpoint_id`. Agen prompt dan agen yang di-host dapat digunakan; agen workflow tidak.
- `input` adalah yang diterima agen. Untuk pemicu peristiwa, payload peristiwa menggantikannya.
- Secara default, routine berjalan sebagai **identitas agen**. `authorization.identity: creator` menjalankannya sebagai Anda, tetapi Anda hanya dapat mengaturnya saat membuat routine.
- Pengiriman yang gagal akan dicoba ulang (hingga 5 kali). Proses ditandai selesai saat endpoint agen menerima panggilan dengan status 2xx, bukan saat agen menyelesaikan pekerjaannya.

### File YAML atau baris perintah?

| Gunakan | Kapan |
|-----|------|
| File YAML (`--file`, atau `manage_routines.py create FILE`) | Mudah ditinjau, dapat diulang, masuk ke kontrol sumber |
| Flag (`azd ai routine create --trigger ...`) | Eksperimen singkat |

**Nama bidang berbeda-beda menurut alat.** File-file di [`routines/`](../../../lesson-10-routines/routines) menggunakan nama camelCase `azd` mengharapkan (`cronExpression`, `timeZone`, `agentName`). `azd` ditolak snake_case dalam `--file` dalam pengujian kami. REST API dan Python SDK menggunakan snake_case (`cron_expression`), jadi `manage_routines.py` mengonversinya untuk Anda.

## 2. Buat agen target

Agen contoh hanya berisi instruksi: agen ini mengubah beberapa catatan menjadi ringkasan standup tiga butir. Atur endpoint, lalu buat agennya.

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

## 3. Pratinjau routine tanpa mengirimkannya

`--dry-run` memvalidasi file (batas minimum cron, zona waktu, satu pemicu, satu bidang agen) dan mencetak isi permintaan SDK. Tidak ada yang dibuat.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Jalankan sekali, lima menit dari sekarang

`--run-in-minutes` mengganti tanggal placeholder dalam file dengan "sekarang plus N menit" dalam UTC.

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

Tepat setelah pembuatan, `runs` sudah menampilkan satu proses, `Running` dalam fase `queued`. Jalankan lagi setelah waktunya tiba: statusnya menjadi `Finished` / `completed`, dengan `attempt_source` `timer_delivery`, sebuah `response_id` dan sebuah `task_id`. Dalam pengujian kami, proses berakhir sekitar satu detik setelah waktu pemicunya.

Picu routine sesuai permintaan dengan `dispatch`; input hanya berlaku untuk proses ini:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Jalankan sesuai jadwal, lalu jeda

Buat routine hari kerja, tampilkan daftarnya, lalu nonaktifkan dan aktifkan kembali. Routine yang dinonaktifkan tidak akan pernah terpicu.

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

Kedua `*.disabled.yaml` file tersebut menunjukkan routines yang dibuat dengan `enabled: false`: rangkuman akhir hari Jumat, dan satu routine yang menggunakan `authorization.identity: creator`. Buat dalam keadaan nonaktif, baca dengan `show`, dan aktifkan hanya jika memang diperlukan.

## 6. Lakukan hal yang sama dengan `azd`

`azd` membaca file yang sama. Perintah-perintah ini memerlukan endpoint proyek (`-p`, atau `azd ai project set`) dan sesi `az` yang sudah masuk. Di komputer yang lambat, panggilan pertama mungkin gagal dengan kesalahan masuk hingga token Azure CLI tersimpan dalam cache; jalankan `az account get-access-token` sekali, lalu coba lagi.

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

Flag digunakan untuk eksperimen singkat, misalnya `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Jenis pemicu, jenis tindakan, dan identitas pengiriman hanya dapat diatur saat pembuatan; `update` mengubah bagian lainnya. Jalankan `azd ai routine create --help` untuk melihat daftar lengkap.

## Pembersihan

Hapus **routines terlebih dahulu, lalu agennya**. Routine yang dibiarkan akan terus memanggil agen yang sudah tidak ada, atau tetap menggunakan token jika agen tersebut masih ada. Nama yang tidak pernah dibuat hanya akan menampilkan "not found".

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

`list` seharusnya tidak menampilkan apa pun milik Anda sebelum Anda menghapus agen.

## Uji bagian offline

Dari root repositori: `python -m unittest discover -v -s tests -p test_routines.py`. Tidak memerlukan akses Azure.

## Pemecahan masalah

| Gejala | Penyebab dan solusi |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Interval cron kurang dari 5 menit. Gunakan `*/5` atau interval yang lebih lama. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Anda memberikan `azd` perintah create sebuah snake_case file. Gunakan camelCase, atau buat dengan `manage_routines.py`. |
| `azd` gagal dengan `AzureDeveloperCLICredential: exit status 1` | Pengambilan token `az` lambat. Jalankan `az account get-access-token` sekali, lalu coba lagi. |
| `azd ai routine list` menampilkan "No routines found" | Terlihat pada versi 1.0.0 saat layanan memiliki routines. Gunakan `python manage_routines.py list`. |
| Routine sekali jalan tidak pernah terpicu | `at` berada di masa lalu, tidak memiliki offset UTC, atau routine dinonaktifkan. |
| 404 saat mengambil `response_id` | proses; terlihat dalam pengujian kami. Baca catatan proses dari `runs` sebagai gantinya. |
| Kesalahan izin | Anda memerlukan peran Foundry User atau yang lebih tinggi pada proyek. |

## Langkah berikutnya

- Pantau proses routine, biaya, dan kegagalan di [Pelajaran 12: pemantauan produksi](../lesson-12-production-monitoring/README.md).
- Bandingkan dengan panggilan antaragen di [Pelajaran 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Sumber

- [Jalankan agen dengan routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Alat pengingat untuk agen yang di-host (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->