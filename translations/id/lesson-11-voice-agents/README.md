# Pelajaran 11: Beri agen Anda suara dengan agen suara Foundry

> **Status (divalidasi terhadap Microsoft Learn pada 10 Desember 2026).** Microsoft Foundry **agen suara
> tersedia secara umum (GA)**. Beberapa komponen di sekitarnya masih dalam tahap **pratinjau**: agen suara GPT-Live
> (`sub_protocol: live`), model `microsoft-realtime-flash-1` , binding SIP, kampanye telepon,
> pengiriman pascapanggilan, subagen inline, dan WebRTC. Pelajaran ini hanya menggunakan jalur GA dan menandai setiap komponen
> pratinjau. *Pratinjau* berarti tidak ada perjanjian tingkat layanan, fitur dapat berubah, dan Microsoft
> tidak merekomendasikannya untuk produksi.

> **Yang divalidasi.** Dijalankan langsung pada 10 Desember 2026 terhadap proyek Foundry sementara:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), membuat
> agen suara terkelola, dan `voice_client.py` dengan `--text` serta `--wav` (salam, pemanggilan alat, transkrip, dan audio
> kembali). **Tidak dijalankan:** `azd deploy` hingga selesai (lihat bagian terakhir), klien mikrofon, jalur wrapper yang di-host, dan playground. Tes offline berjalan di CI tanpa akun Azure.
> Python 3.12 atau yang lebih baru.

Di [Pelajaran 2](../lesson-2-agent-development/README.md) Anda membuat agen teks. Banyak pengguna nyata tidak
ingin mengetik: mereka ingin berbicara, tanpa menggunakan tangan, dan mendengar jawaban dalam waktu kurang dari satu detik. Sebuah **agen suara**
melakukan hal itu. Dalam pelajaran ini Anda membuatnya dengan satu `azd` perintah, menerapkannya, dan melakukan
percakapan dengannya dari Python **tanpa mikrofon.**.

## Yang akan Anda pelajari

- Perbedaan agen suara dengan agen teks yang pernah Anda buat.
- Dua cara menjalankannya: **terkelola** (Foundry menghosting semuanya) atau **wrapper yang di-host** (kode Anda
  menghasilkan jawabannya).
- Fungsi pengaturan model real-time, suara, deteksi giliran bicara, dan transkripsi.
- Cara klien terhubung melalui WebSocket, dan urutan peristiwa yang Anda lihat dalam percakapan.
- Cara menguji dengan teks yang diketik atau berkas audio rekaman, dan (secara opsional) dengan mikrofon.
- Dasar-dasar latensi, biaya, wilayah, dan keamanan.

## Prasyarat

1. [Pelajaran 2](../lesson-2-agent-development/README.md) (Anda sudah mengetahui apa itu agen, instruksi, dan alat).
2. Proyek Microsoft Foundry di wilayah tempat agen suara tersedia (lihat
   [wilayah yang didukung](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   dan halaman **Model** di proyek Anda).
3. Peran **Pengguna Foundry** pada proyek (peran ini memungkinkan Anda membuat dan memanggil agen).
4. Azure CLI telah masuk (`az login`), **Azure Developer CLI (`azd`) 1.37.0 atau yang lebih baru** dengan ekstensi
   `azure.ai.agents` Azure Developer CLI **1.0.0 atau yang lebih baru** (pelajaran ini dijalankan dengan azd 1.40.2 dan ekstensi 1.3.1), serta
   **Python 3.12 atau yang lebih baru**.
5. **Catatan biaya.** Agen suara mengenakan biaya untuk input dan output model real-time (token audio), pengenalan ucapan untuk transkrip, dan fitur telepon atau avatar apa pun yang Anda tambahkan. Percakapan pengujian singkat
   biayanya hanya beberapa sen; membiarkan sesi tetap terbuka tidak menimbulkan biaya. Lihat
   Harga untuk agen berbasis suara
   [Harga untuk agen berbasis suara](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Siapkan Python dari folder pelajaran:

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 1. Agen suara atau agen teks?

Sebuah **agen suara** adalah agen Foundry yang runtime-nya berupa sesi **ucapan-ke-ucapan** langsung, bukan
permintaan dan respons. Audio mengalir ke dua arah melalui satu koneksi terbuka. Foundry menjalankan
sesi melalui **Voice Live**, layanan yang menangani pengenalan ucapan, **pengaturan giliran bicara** (menentukan
kapan Anda berhenti berbicara), model, dan sintesis ucapan.

| | Agen teks (Pelajaran 2) | Agen suara |
|---|---|---|
| Input dan output | Teks, satu permintaan dan satu respons | Audio streaming dua arah (teks juga bisa digunakan) |
| Koneksi | HTTPS (Responses API) | Satu WebSocket untuk setiap percakapan |
| Siapa yang menentukan kapan giliran berakhir | Anda (Anda mengirim pesan) | Layanan (deteksi giliran bicara) |
| Dapatkah pengguna menyela? | Tidak | Ya (interupsi saat berbicara) |
| Uji dengan `azd ai agent invoke` | Ya | **Tidak.** Ini bukan klien suara. Gunakan playground atau klien Voice Live seperti yang ada di pelajaran ini |
| Mode interaksi | Dapat diubah | **Tetap saat dibuat.** Untuk beralih, buat agen lain |

Dua **arsitektur** tersedia. Layanan memilih salah satunya berdasarkan model yang Anda pilih:

| Arsitektur | Alur | Pilih jika |
|---|---|---|
| **Ucapan-ke-ucapan native** (model real-time) | audio masuk, model, audio keluar | Anda menginginkan percakapan yang paling alami dengan latensi terendah. Pelajaran ini menggunakannya |
| **Bertahap** | pengenalan ucapan, model teks, sintesis ucapan | Anda memerlukan model teks, kendali penuh atas transkripsi atau suara Azure, dan dapat menerima latensi yang lebih tinggi |

## 2. Terkelola atau wrapper yang di-host?

| Opsi | Yang menjalankan logika Anda | Status | Gunakan jika |
|---|---|---|---|
| **Agen suara terkelola** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Tanpa kode, tanpa kontainer, **tanpa deployment model milik Anda sendiri** | GA | Instruksi dan alat sudah cukup. **Pelajaran ini** |
| Agen suara terkelola dengan model Anda sendiri (`modelType: self_deployed`) | Foundry, menggunakan deployment yang Anda buat | GA | Anda harus menggunakan deployment sendiri (kuota, kepatuhan, model teks bertahap) |
| **Wrapper suara yang di-host** (`conversationEngine: { type: hosted_agent }`) | Agen Anda yang di-host ([Pelajaran 4](../lesson-4-agentdeployment/README.md)) menghasilkan teks jawaban; wrapper suara menambahkan ucapan | Periksa artikel Learn: beberapa bagiannya ditandai sebagai pratinjau | Logika Anda memerlukan kode khusus, seperti framework atau akses ke data privat |

Kedua opsi terkelola memberikan pengalaman klien yang sama. Wrapper yang di-host menambahkan dua layanan dalam satu
`azure.yaml` (target yang di-host dan wrapper suara yang mengarah ke sana dengan `conversationEngine`). Pelajaran ini
tidak menerapkannya; mulai dari
[panduan Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Pengaturan yang membentuk percakapan

| Pengaturan | Fungsinya | Dalam pelajaran ini |
|---|---|---|
| **Model** (`model.id`) | Model ucapan real-time. Dengan `modelType: managed`, **layanan** menghostingnya | `gpt-realtime-2.1` |
| **Suara** (`voice`, atau `audio.output.voice`) | Bagaimana suara agen terdengar. Misalnya, suara standar Azure seperti `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Deteksi giliran bicara** (`audio.input.turnDetection`) | Kapan penelepon selesai berbicara. Aktif secara default. Jenisnya mencakup `server_vad` (berdasarkan keheningan), `semantic_vad` dan jenis semantik Azure | Default |
| **Transkripsi** (`audio.input.transcription`) | Teks dari ucapan penelepon, untuk log dan tampilan. Sebuah *nama* model seperti `azure-speech`, bukan deployment | Default |
| **Salam** (`greeting`) | Ucapan agen saat sesi dimulai | Templat |
| **Instruksi** | Prompt suara singkat: kepribadian, lingkungan ("dalam panggilan"), nada, tujuan, batasan | Lihat `azure.yaml` |
| **Alat** (`tools`) | Fungsi yang dapat dipanggil agen. Klien Anda menjalankan `function` alat dan mengembalikan hasilnya | `get_onboarding_checklist` |
| **Format audio** | PCM mono 24 kHz, 16-bit secara default | Sama |

Buka `azure.yaml` di folder ini. Semua pengaturan di atas yang Anda tetapkan berada dalam satu blok layanan, tanpa kode.
Learn memuat daftar lengkap kolom lanjutan
[Mengonfigurasi agen suara](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Pilih model dengan jadwal penghentian yang tersedia.** Model real-time dihentikan sesuai
> jadwal yang dipublikasikan. Pada 10 Desember 2026, Learn mencantumkan `gpt-realtime` (2025-08-28) akan dihentikan pada 2 Maret 2027 (penggantinya
> `gpt-realtime-2.1`), `gpt-realtime-mini` pada 15 Juni 2027 (penggantinya `gpt-realtime-2.1-mini`) serta
> `gpt-live-1` pada 10 September 2027 (penggantinya `gpt-live-1.1`). Halaman `azd` bantuan masih menampilkan
> `gpt-realtime` sebagai default, jadi pelajaran ini menetapkan `gpt-realtime-2.1` secara eksplisit. Periksa
> [jadwal penghentian model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> sebelum Anda membuatnya. Kebijakan kursus yang menetapkan `gpt-5.1` untuk agen teks tidak berlaku bagi model real-time. Model tersebut
> merupakan keluarga model terpisah dengan jadwalnya sendiri.

## 4. Membuat dan menerapkan agen suara

`azd ai agent init --kind prompt-voice` membuat manifes untuk Anda. Repositori ini sudah menyertakan
hasilnya, dengan instruksi, salam, dan alat Dev Buddy, jadi Anda dapat melewati `init` dan menggunakan `azure.yaml` apa adanya.
Untuk melihat hasil yang `init` dihasilkan, jalankan di folder scratch kosong:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Perintah ini menulis `kind: prompt-voice`, `modelType: managed`, `model.id` dan `voice`. `--voice`
Flag **baru** agen suara: untuk mengubah suara nanti, edit `azure.yaml`. Perhatikan bahwa `init` terhadap
proyek yang sudah ada juga menulis endpoint proyek ke dalam `azure.yaml`. Jangan commit berkas itu jika berisi
endpoint Anda yang sebenarnya.

Untuk menerapkan agen dalam pelajaran ini, salin `azure.yaml` ke folder kosong, lalu jalankan `azd ai agent init`
dan pilih proyek Anda, atau arahkan ke proyek yang sudah ada. Langkah-langkah di bawah mengasumsikan Anda berada di dalam
folder yang `azure.yaml` menentukan `dev-onboarding-voice` layanan dan lingkungan azd:

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` hanya diperlukan jika proyek belum ada; jika menggunakan kembali proyek yang sudah ada,
lewati langkah tersebut. Pada keluaran endpoint, cari `endpoints.voice` yang berakhiran `/endpoint/protocols/voice?api-version=v1`.
Itulah alamat WebSocket untuk protokol suara.

## 5. Terhubung dari Python tanpa mikrofon

`voice_client.py` membuka WebSocket Voice Live ke agen Anda menggunakan SDK Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) dan proses masuk Anda sendiri
(`DefaultAzureCredential`). Yang diperlukan hanya endpoint proyek dan nama agen:

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

Klien mencetak salam, menjalankan pertanyaan Anda, menjawab setiap pemanggilan alat secara lokal, dan mencetak transkrip,
jumlah audio yang diterima, waktu hingga audio pertama, serta jenis peristiwa yang diterimanya. Agar klien mendengar rekaman
pertanyaan seolah-olah berasal dari mikrofon, berikan berkas WAV mono 24 kHz, 16-bit dengan `--wav question.wav`; klien
mengalirkannya secara real-time, lalu mengirimkan satu detik keheningan agar deteksi giliran bicara mengetahui bahwa Anda sudah berhenti.

### Alur peristiwa

Anda tidak perlu menghafal protokol, tetapi memahami urutannya membantu Anda melakukan debug:

| Langkah | Peristiwa (server ke klien, kecuali dinyatakan lain) | Arti |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sesi dibuka dengan pengaturan agen Anda |
| 2 | `response.created`, lalu `response.output_audio.delta` dan `response.output_audio_transcript.*` | Salam diputar |
| 3 | `conversation.item.create` dan `response.create` (klien ke server) | Anda mengirim giliran berupa teks. Untuk audio, Anda mengirim `input_audio_buffer.append` sebagai gantinya |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Deteksi giliran bicara mengetahui bahwa Anda mulai dan berhenti berbicara (audio saja) |
| 5 | `conversation.item.input_audio_transcription.completed` | Teks dari ucapan Anda |
| 6 | `response.function_call_arguments.done` | Agen ingin menggunakan alat Anda. Anda membalas dengan `function_call_output` item dan `response.create` |
| 7 | `response.output_audio.delta` (banyak), `response.output_audio_transcript.done` | Jawaban lisan, dalam potongan kecil yang diputar saat diterima |
| 8 | `response.done` | Giliran berakhir. `status` adalah `completed`, atau menjelaskan alasannya |

Semuanya adalah teks JSON melalui satu WebSocket; audio dikodekan base64 di dalam `delta`. Di browser, Anda akan menggunakan
peristiwa yang sama, itulah sebabnya SDK mengeksposnya sebagai objek bertipe.

## 6. Opsional: gunakan mikrofon

`voice_mic.py` mengalirkan audio dari mikrofon Anda ke agen dan memutar jawabannya, dengan fitur interupsi (saat Anda berbicara,
audio yang diantrekan akan dibuang). Gunakan headset agar agen tidak mendengar suaranya sendiri.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Langkah ini **opsional dan tidak divalidasi** dalam kursus ini: mesin pengujian tidak memiliki perangkat keras audio. Jika
> terjadi masalah, uji agen yang sama di playground portal Foundry (**Bangun > Agen >** agen Anda **> Buka
> di playground**) untuk membedakan masalah klien dari masalah agen.

## 7. Latensi, biaya, wilayah, dan keamanan

- **Latensi.** Percakapan alami membutuhkan audio pertama dalam waktu jauh di bawah satu detik. Klien mencetak
  *waktu hingga audio pertama*. Pemanggilan alat menambah waktu, jadi pastikan alat berjalan cepat dan gunakan respons sementara (yang singkat, seperti
  "sebentar") untuk proses yang lambat. Arsitektur bertingkat menambah satu lompatan untuk setiap tahap.
- **Biaya.** Biaya dihitung berdasarkan token audio dan layanan suara, jadi sesi panjang tanpa suara tetap
  memerlukan biaya. Tutup sesi yang tidak lagi Anda perlukan. Peristiwa `response.done` dapat menyertakan perkiraan biaya yang
  dicetak oleh klien. Anggap ini sebagai perkiraan, bukan tagihan.
- **Wilayah dan model.** Ketersediaan bergantung pada wilayah proyek, model, suara, dan langganan.
  Periksa halaman **Model** di portal, bukan hanya pelajaran ini.
- **Keamanan.** Jangan pernah menaruh kunci atau token di halaman web atau aplikasi seluler. Klien Python masuk menggunakan
  identitas Microsoft Entra ID Anda. Aplikasi browser sebaiknya mendapatkan kredensial berumur singkat dari **backend
  milik Anda**, yang menyimpan identitas dan peran Foundry User. Jangan mencatat audio atau transkrip secara lengkap:
  suara dapat mengidentifikasi seseorang, itulah sebabnya `.gitignore` mengecualikan `*.wav`.
- **Pagar pengaman.** Nyatakan dalam instruksi bahwa agen tidak boleh meminta kata sandi atau token, seperti yang dilakukan instruksi
  pelajaran ini, dan tambahkan kebijakan keamanan konten seperti di [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).

## 8. Pembersihan

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Tambahkan `--force` karena agen dengan sesi aktif atau sesi terbaru tidak akan dihapus jika tidak. Hapus berkas lokal
`reply.wav` Jika `azd` membuat proyek khusus untuk Anda, `azd down` akan menghapus **seluruh grup
sumber daya**: jangan pernah menjalankannya pada proyek yang digunakan bersama.

## Pemecahan masalah

| Gejala | Penyebab | Solusi |
|---|---|---|
| `azd ai agent invoke` menyatakan bahwa percakapan suara tidak dapat dimulai | Agen suara bukan agen teks | Gunakan `voice_client.py` atau playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Variabel tidak ditemukan | Atur ke endpoint proyek (dengan `/api/projects/<project>`) |
| `Could not get an access token` | Belum masuk | Jalankan `az login` |
| `403` atau terjadi kesalahan izin saat menyambungkan | Peran tidak ada | Minta peran **Foundry User** pada proyek |
| Model atau suara ditolak saat penerapan | Tidak tersedia di wilayah Anda | Pilih model atau suara lain di halaman **Model** portal, atau pilih wilayah lain |
| `needs 24 kHz, 16-bit, mono PCM` | Format WAV salah | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agen selesai tanpa audio | Modalitas keluaran audio dihapus | Biarkan `outputModalities` sebagai nilai default atau sertakan `audio` |
| Tidak ada transkrip dari ucapan Anda | Transkripsi dinonaktifkan | Atur `audio.input.transcription.model` ke `azure-speech` |
| Agen terus menjawab dirinya sendiri | Suara dari speaker masuk ke mikrofon | Gunakan headset |
| `Timed out waiting for the agent` | Alat atau kapasitas lambat | Naikkan `--timeout`, periksa alatnya |

## Yang divalidasi

Diuji langsung dengan `azure-ai-projects` 2.11.0 dan model terkelola `gpt-realtime-2.1` (tanpa model
yang Anda terapkan sendiri):

- **`azd ai agent init`** dengan `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  menghasilkan bentuk manifes yang digunakan di sini (`modelType: managed`, `model.id`, tingkat teratas `voice`). Ini menulis
  endpoint proyek Anda yang sebenarnya ke dalam berkas yang dihasilkan `azure.yaml`, jadi jangan commit berkas itu.
- **`azd deploy`** menerima manifes dan mencapai tahap "Deploying voice agent", tetapi pada mesin pengujian
  gagal tiga kali dengan `AzureDeveloperCLICredential: exit status 1`: permintaan `az` token yang lambat melampaui
  batas waktu masuk singkat azd. Sebagai gantinya, kami membuat versi agen yang sama dengan SDK Python
  (`agents.create_version` menggunakan model, instruksi, sapaan, dan alat yang sama). Jika Anda melihat kesalahan ini,
  panaskan terlebih dahulu dengan `az account get-access-token`, lalu coba lagi. Kursus ini tidak mengonfirmasi keberhasilan penerapan azd.
- **`--text "What should I do on day two?"`**: sapaan diterima dalam bentuk audio (sekitar 9 dtk), agen memanggil
  `get_onboarding_checklist` dengan `{"day": 2}`, membacakan kembali tiga item, dan mengalirkan audio selama sekitar 14 dtk
  beserta transkrip. Waktu hingga audio pertama adalah 0,78 dtk, termasuk pemanggilan alat. Sekitar 120 peristiwa, terutama
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` dan `response.output_item.added`. Layanan melaporkan sekitar
  0,013 USD untuk giliran tersebut (sebagai perkiraan).
- **`--wav`** dengan berkas mono 24 kHz yang dialirkan secara waktu nyata: agen menjawab dan memanggil alat
  (audio pertama pada 1,5 dtk), tetapi klien mencetak `Heard: (nothing)`, sehingga transkrip masukan tidak diterima pada
  pengujian tersebut. Anggap transkripsi ucapan Anda sendiri belum terkonfirmasi.
- Pembersihan: agen dihapus dengan force, dan pemeriksaan daftar setelahnya menunjukkan tidak ada agen yang tersisa.

## Sumber

- [Panduan mulai cepat: Membuat agen prompt berbasis suara](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Mengonfigurasi agen suara](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agen di Microsoft Foundry (agen suara, fitur GA dan pratinjau)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Menerapkan agen suara terhosting](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Harga untuk agen berbasis suara](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Wilayah dan batas yang didukung](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Jadwal penghentian model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Langkah berikutnya

- Kembali ke [Pelajaran 2: membangun agen](../lesson-2-agent-development/README.md).
- Berikutnya, [Pelajaran 12: memantau agen di lingkungan produksi](../lesson-12-production-monitoring/README.md). Bagan suara
  seperti latensi koneksi memerlukan Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->