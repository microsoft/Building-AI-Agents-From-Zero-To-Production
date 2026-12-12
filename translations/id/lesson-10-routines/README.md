# Pelajaran 10: Jalankan agen sesuai jadwal atau saat terjadi peristiwa dengan rutinitas (pratinjau)

> **Pratinjau.** Rutinitas dan ekstensi `azd ai routine` sedang dalam pratinjau dan dapat berubah. Pelajaran ini diperiksa berdasarkan Microsoft Learn dan layanan aktif pada 10 Desember 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Sejauh ini, Anda memulai sendiri setiap proses agen. Sebuah **rutinitas** memberi tahu Microsoft Foundry untuk memanggil agen untuk Anda saat pemicu aktif: pada waktu tertentu, sesuai jadwal cron, atau saat suatu peristiwa tiba. Dalam pelajaran ini, Anda membuat agen "ringkasan standup" kecil, menjalankannya dengan rutinitas sekali jalan dan rutinitas cron, memeriksa prosesnya, lalu menghapus semuanya.

## Yang divalidasi

| Bagian | Status |
|------|--------|
| Pengujian offline (`tests/test_routines.py`): skema YAML, batas minimum cron, logika helper, perintah README, tanpa pengenal | Lulus secara lokal; CI menjalankannya pada setiap pull request |
| Membuat agen dan rutinitas dengan Python SDK; rutinitas sekali jalan dan rutinitas `*/5` cron masing-masing terpicu dan selesai; `enable`, `disable`, `dispatch`, `list`, `delete` | Dijalankan langsung pada 10 Desember 2026 |
| `azd ai routine create --file`, `show`, `delete` | Jalankan langsung. `list` mengembalikan "No routines found" meskipun rutinitas ada; gunakan SDK `list` (lihat [Pemecahan Masalah](#troubleshooting)) |
| Membaca balasan agen untuk proses rutinitas | **Belum diverifikasi.** Catatan proses memberikan `response_id`, tetapi pengambilannya dari Responses API mengembalikan 404 dalam pengujian kami |
| Pemicu peristiwa (`github_issue`Teams `custom`) | **Belum dijalankan.** Memerlukan koneksi GitHub atau Teams; hanya dijelaskan berdasarkan Learn |
| `azd ai routine update`serta `create` dengan `--trigger/--at/--time-zone` flag | **Belum dijalankan secara langsung** |

## Tujuan pembelajaran

- Jelaskan apa itu rutinitas dan apa yang bukan rutinitas.
- Pilih pemicu (sekali jalan, berulang, peristiwa) dan pahami batasannya.
- Tulis rutinitas sebagai file YAML atau buat dari baris perintah atau Python.
- Baca riwayat proses, jeda rutinitas, dan **hapus** agar rutinitas berhenti menghabiskan token.

## Prasyarat

- Pelajaran 1–2 (agen prompt) dan, untuk kasus yang di-host, [Pelajaran 4](../lesson-4-agentdeployment/README.md) dan [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).
- Proyek Microsoft Foundry dengan `gpt-5.1` deployment, di [wilayah yang didukung](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (bukan UK West, Switzerland West, Japan West, UAE North, atau Norway East).
- Peran **Foundry User** atau lebih tinggi (atau lebih tinggi) pada proyek.
- Python 3.12+, Azure CLI (`az login`) dan Azure Developer CLI (`azd`) dengan ekstensi routines: `azd ext install azure.ai.routines`.

> **Biaya.** Rutinitas akan terus terpicu, dan setiap pemicuan menjalankan model, sampai Anda menghapusnya. Hapus setiap rutinitas yang Anda buat. Bagian [Pembersihan](#clean-up) harus selalu Anda ingat, bukan baru di akhir.

## 1. Apa itu rutinitas

Rutinitas adalah aturan tersimpan: **satu pemicu** ditambah **satu tindakan**. Saat pemicu aktif, Foundry memanggil agen Anda dengan input yang Anda simpan. Rutinitas bukanlah:

| Bukan | Alasannya |
|-----------|-----|
| Panggilan [A2A](../lesson-7-multi-agent-a2a/README.md) antaragen | A2A adalah satu agen yang memanggil agen lain sementara Anda menunggu. Rutinitas tidak memiliki pemanggil: platformlah yang memanggilnya, di kemudian waktu. |
| Tugas CI atau cron di komputer Anda | Rutinitas berjalan di Foundry dengan identitas agen, bahkan saat laptop Anda mati. |
| Loop milik agen yang di-host | Agen yang di-host menjalankan kode Anda saat dipanggil. Rutinitas menentukan *kapan* agen itu dipanggil. Alat pengingat yang hanya tersedia untuk agen yang di-host memungkinkan agen menjadwalkan dirinya sendiri. |

### Pemicu

| Pemicu `type` | Terjadi | Batasan |
|----------------|-------|--------|
| `schedule` | Dengan ekspresi cron 5 bidang | Minimal 5 menit di antara proses (layanan menolak `*/2 * * * *`); `time_zone` wajib (nama IANA atau Windows) |
| `timer` | Sekali, pada waktu ISO 8601 dengan offset UTC | Hanya sekali; tidak berulang |
| `github_issue` | Saat masalah dibuka atau ditutup | Memerlukan koneksi GitHub, pemilik, repositori, dan `issue_event` |
| `custom` (Teams) | Saat ada pesan baru di saluran | Memerlukan koneksi Teams dan detail saluran |

### Tindakan, input, dan identitas

- Tindakannya adalah `invoke_agent_responses_api` (protokol Responses) atau `invoke_agent_invocations_api`. Tentukan target dengan tepat salah satu dari `agent_name` atau `agent_endpoint_id`. Agen prompt dan agen yang di-host dapat digunakan; agen alur kerja tidak.
- `input` adalah yang diterima agen. Untuk pemicu peristiwa, payload peristiwa menggantikannya.
- Secara default, rutinitas berjalan dengan **identitas agen**. `authorization.identity: creator` menjalankannya sebagai Anda, tetapi Anda hanya dapat mengaturnya saat membuat rutinitas.
- Pengiriman yang gagal akan dicoba ulang (hingga 5 kali). Proses ditandai selesai saat endpoint agen menerima panggilan dengan status 2xx, bukan saat agen menyelesaikan pekerjaannya.

### File YAML atau baris perintah?

| Gunakan | Jika |
|-----|------|
| File YAML (`--file`, atau `manage_routines.py create FILE`) | Dapat ditinjau, dapat diulang, dan dapat disimpan dalam kontrol sumber |
| Flag (`azd ai routine create --trigger ...`) | Eksperimen cepat |

**Nama bidang berbeda-beda menurut alat.** File di [`routines/`](../../../lesson-10-routines/routines) menggunakan nama camelCase `azd` mengharapkan (`cronExpression`, `timeZone`, `agentName`). `azd` ditolak snake_case dalam `--file` dalam pengujian kami. REST API dan Python SDK menggunakan snake_case (`cron_expression`), jadi `manage_routines.py` mengonversinya untuk Anda.

## 2. Buat agen target

Agen contoh ini hanya berisi instruksi: mengubah beberapa catatan menjadi ringkasan standup dengan tiga butir. Atur endpoint, lalu buat agen tersebut.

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

## 3. Pratinjau rutinitas tanpa mengirimkannya

`--dry-run` memvalidasi file (batas minimum cron, zona waktu, satu pemicu, satu bidang agen) dan mencetak isi SDK. Tidak ada yang dibuat.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Jalankan sekali, lima menit dari sekarang

`--run-in-minutes` mengganti tanggal placeholder dalam file dengan "sekarang ditambah N menit" dalam UTC.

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

Segera setelah dibuat, `runs` sudah menampilkan satu proses, `Running` dalam tahap `queued`. Jalankan lagi setelah waktunya tiba: statusnya menjadi `Finished` / `completed`, dengan `attempt_source` `timer_delivery`, sebuah `response_id` dan sebuah `task_id`. Dalam pengujian kami, proses berakhir sekitar satu detik setelah waktu pemicunya.

Picu rutinitas sesuai permintaan dengan `dispatch`; input hanya berlaku untuk proses ini:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Jalankan sesuai jadwal, lalu jeda

Buat rutinitas hari kerja, tampilkan daftarnya, lalu nonaktifkan dan aktifkan kembali. Rutinitas yang dinonaktifkan tidak pernah terpicu.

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

Kedua `*.disabled.yaml` file menunjukkan rutinitas yang dibuat dengan `enabled: false`: rangkuman akhir pekan pada hari Jumat, dan satu lagi yang menggunakan `authorization.identity: creator`. Buat dalam keadaan nonaktif, baca dengan `show`, dan aktifkan hanya jika memang diperlukan.

## 6. Hal yang sama dengan `azd`

`azd` membaca file yang sama. Perintah memerlukan endpoint proyek (`-p`, atau `azd ai project set`) serta sesi `az` yang sudah masuk. Pada komputer yang lambat, panggilan pertama dapat gagal dengan kesalahan masuk sampai token Azure CLI tersimpan dalam cache; jalankan `az account get-access-token` sekali lalu coba lagi.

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

Flag digunakan untuk eksperimen cepat, misalnya `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Jenis pemicu, jenis tindakan, dan identitas pengiriman hanya dapat ditetapkan saat pembuatan; `update` mengubah sisanya. Jalankan `azd ai routine create --help` untuk melihat daftar lengkap.

## Pembersihan

Hapus **rutinitas terlebih dahulu, lalu agennya**. Rutinitas yang tertinggal akan terus terpicu untuk agen yang sudah tidak ada, atau terus menghabiskan token jika agennya masih ada. Nama yang tidak pernah dibuat cukup dilaporkan sebagai "not found".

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

Dari direktori root repositori: `python -m unittest discover -v -s tests -p test_routines.py`. Tidak memerlukan akses Azure.

## Pemecahan masalah

| Gejala | Penyebab dan solusi |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Interval cron kurang dari 5 menit. Gunakan `*/5` atau interval yang lebih lama. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Anda memberikan `azd` perintah create sebuah snake_case file. Gunakan camelCase, atau buat dengan `manage_routines.py`. |
| `azd` gagal dengan `AzureDeveloperCLICredential: exit status 1` | Pengambilan token yang lambat. Jalankan `az` sekali, lalu coba lagi. `az account get-access-token` sekali, lalu coba lagi. |
| `azd ai routine list` menampilkan "No routines found" | Terlihat pada versi 1.0.0 saat layanan memiliki rutinitas. Gunakan `python manage_routines.py list`. |
| Rutinitas sekali jalan tidak pernah terpicu | `at` berada di masa lalu, tidak memiliki offset UTC, atau rutinitas dinonaktifkan. |
| 404 saat mengambil `response_id` | proses. Terlihat dalam pengujian kami; baca catatan proses dari `runs` sebagai gantinya. |
| Kesalahan izin | Anda memerlukan peran Foundry User atau lebih tinggi pada proyek. |

## Langkah selanjutnya

- Pantau proses rutinitas, biaya, dan kegagalan di [Pelajaran 12: pemantauan produksi](../lesson-12-production-monitoring/README.md).
- Bandingkan dengan panggilan antaragen di [Pelajaran 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Sumber

- [Jalankan agen dengan rutinitas (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Alat pengingat untuk agen yang di-host (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->