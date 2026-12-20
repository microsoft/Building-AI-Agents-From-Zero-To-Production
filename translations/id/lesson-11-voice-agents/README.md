# Pelajaran 11: Beri agen Anda suara dengan agen suara Foundry

> **Status (diperiksa terhadap Microsoft Learn pada 10 Desember 2026).** Agen suara Microsoft Foundry **tersedia
> secara umum (GA)**. Beberapa bagian terkait masih dalam **pratinjau**: agen suara GPT-Live
> (`sub_protocol: live`), model `microsoft-realtime-flash-1` , pengikatan SIP, kampanye telepon,
> pengiriman pascapanggilan, subagen inline, dan WebRTC. Pelajaran ini hanya menggunakan jalur GA dan menandai setiap
> bagian pratinjau. *Pratinjau* berarti tidak ada perjanjian tingkat layanan, fitur dapat berubah, dan Microsoft
> tidak merekomendasikannya untuk produksi.

> **Yang telah divalidasi.** Dijalankan langsung pada 10 Desember 2026 terhadap proyek Foundry sementara:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), membuat
> agen suara terkelola, dan `voice_client.py` dengan `--text` dan `--wav` (salam, pemanggilan alat, transkrip, dan audio
> yang diterima). **Tidak dijalankan:** `azd deploy` hingga selesai (lihat bagian terakhir), klien mikrofon, jalur
> wrapper yang di-host, dan playground. Pengujian offline berjalan di CI tanpa akun Azure.

Dalam [Pelajaran 2](../lesson-2-agent-development/README.md) Anda membuat agen teks. Banyak pengguna nyata tidak
ingin mengetik: mereka ingin berbicara tanpa menggunakan tangan dan mendengar jawaban dalam waktu kurang dari satu detik. Sebuah **agen suara**
melakukan tepat itu. Dalam pelajaran ini Anda membuatnya dengan satu perintah `azd` , men-deploy-nya, dan melakukan
percakapan dengannya dari Python **tanpa mikrofon**.

## Yang akan Anda pelajari

- Perbedaan agen suara dengan agen teks yang telah Anda buat sebelumnya.
- Dua cara menjalankannya: **terkelola** (Foundry meng-host semuanya) atau **wrapper yang di-host** (kode Anda
  menghasilkan jawaban).
- Fungsi pengaturan model realtime, suara, deteksi giliran, dan transkripsi.
- Cara klien terhubung melalui WebSocket, dan urutan peristiwa yang muncul dalam percakapan.
- Cara menguji dengan teks yang diketik atau file audio rekaman, dan (secara opsional) dengan mikrofon.
- Dasar-dasar latensi, biaya, wilayah, dan keamanan.

## Prasyarat

1. [Pelajaran 2](../lesson-2-agent-development/README.md) (Anda mengetahui apa itu agen, instruksi, dan alat).
2. Proyek Microsoft Foundry di wilayah yang menyediakan agen suara (lihat
   [wilayah yang didukung](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   dan halaman **Models** di proyek Anda).
3. Peran **Foundry User** di proyek (peran ini memungkinkan Anda membuat dan memanggil agen).
4. Azure CLI yang sudah masuk (`az login`), **Azure Developer CLI (`azd`) 1.37.0 atau lebih baru** dengan ekstensi
   `azure.ai.agents` versi **1.0.0 atau lebih baru** (pelajaran ini dijalankan dengan azd 1.40.2 dan ekstensi 1.3.1), dan
   **Python 3.12 atau lebih baru**.
5. **Catatan biaya.** Agen suara mengenakan biaya untuk input dan output model realtime (token audio), pengenalan
   ucapan untuk transkrip, serta fitur telepon atau avatar apa pun yang Anda tambahkan. Percakapan uji singkat
   berbiaya beberapa sen; membiarkan sesi tetap terbuka tidak. Lihat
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

Sebuah **agen suara** adalah agen Foundry yang runtime-nya berupa sesi **ucapan-ke-ucapan** langsung alih-alih
permintaan dan respons. Audio mengalir dua arah melalui satu koneksi terbuka. Foundry menjalankan
sesi melalui **Voice Live**, layanan yang menangani pengenalan ucapan, **pergantian giliran** (mengetahui
kapan Anda berhenti berbicara), model, dan sintesis ucapan.

| | Agen teks (Pelajaran 2) | Agen suara |
|---|---|---|
| Input dan output | Teks, satu permintaan dan satu respons | Audio streaming dua arah (teks juga bisa digunakan) |
| Koneksi | HTTPS (Responses API) | Satu WebSocket per percakapan |
| Siapa yang menentukan kapan giliran berakhir | Anda (Anda mengirim pesan) | Layanan (deteksi giliran) |
| Bisakah pengguna menyela? | Tidak | Ya (interupsi) |
| Uji dengan `azd ai agent invoke` | Ya | **Tidak.** Itu bukan klien suara. Gunakan playground atau klien Voice Live seperti yang digunakan dalam pelajaran ini |
| Mode interaksi | Dapat diubah | **Ditetapkan saat pembuatan.** Untuk beralih, buat agen lain |

Ada dua **arsitektur** . Layanan memilih salah satunya berdasarkan model yang Anda pilih:

| Arsitektur | Alur | Pilih ketika |
|---|---|---|
| **Ucapan-ke-ucapan native** (model realtime) | audio masuk, model, audio keluar | Anda menginginkan percakapan yang paling alami dan berlatensi paling rendah. Pelajaran ini menggunakannya |
| **Bertingkat** | pengenalan ucapan, model teks, sintesis ucapan | Anda memerlukan model teks, kendali penuh atas transkripsi atau suara Azure, dan menerima latensi yang lebih tinggi |

## 2. Terkelola atau wrapper yang di-host?

| Opsi | Yang menjalankan logika Anda | Status | Gunakan ketika |
|---|---|---|---|
| **Agen suara terkelola** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Tanpa kode, tanpa container, **tanpa deployment model Anda sendiri** | GA | Instruksi dan alat sudah cukup. **Pelajaran ini** |
| Agen suara terkelola dengan model Anda sendiri (`modelType: self_deployed`) | Foundry, pada deployment yang Anda buat | GA | Anda harus menggunakan deployment sendiri (kuota, kepatuhan, model teks bertingkat) |
| **Wrapper suara yang di-host** (`conversationEngine: { type: hosted_agent }`) | Agen Anda yang di-host ([Pelajaran 4](../lesson-4-agentdeployment/README.md)) menghasilkan teks jawaban; wrapper suara menambahkan ucapan | Periksa artikel Learn: sebagian bagiannya ditandai sebagai pratinjau | Logika Anda memerlukan kode khusus, seperti framework atau akses data privat |

Kedua opsi terkelola memberikan pengalaman klien yang sama. Wrapper yang di-host menambahkan dua layanan dalam satu
`azure.yaml` (target yang di-host dan wrapper suara yang menunjuk ke target tersebut dengan `conversationEngine`). Pelajaran ini
tidak men-deploy-nya; mulai dari
[panduan Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Pengaturan yang membentuk percakapan

| Pengaturan | Fungsinya | Dalam pelajaran ini |
|---|---|---|
| **Model** (`model.id`) | Model ucapan realtime. Dengan `modelType: managed`, **layanan** meng-host-nya | `gpt-realtime-2.1` |
| **Suara** (`voice`, atau `audio.output.voice`) | Bagaimana suara agen terdengar. Suara standar Azure seperti `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Deteksi giliran** (`audio.input.turnDetection`) | Kapan penelepon selesai berbicara. Aktif secara default. Jenisnya meliputi `server_vad` (berdasarkan keheningan), `semantic_vad` dan jenis semantik Azure | Default |
| **Transkripsi** (`audio.input.transcription`) | Teks dari ucapan penelepon, untuk log dan tampilan. Sebuah *nama* model seperti `azure-speech`, bukan deployment | Default |
| **Salam** (`greeting`) | Yang diucapkan agen saat sesi dimulai | Sebuah templat |
| **Instruksi** | Prompt suara singkat: kepribadian, lingkungan ("sedang menelepon"), nada, tujuan, batasan | Lihat `azure.yaml` |
| **Alat** (`tools`) | Fungsi yang dapat dipanggil agen. Klien Anda menjalankan alat `function` dan mengembalikan hasilnya | `get_onboarding_checklist` |
| **Format audio** | PCM mono 24 kHz, 16-bit secara default | Sama |

Buka `azure.yaml` di folder ini. Semua pengaturan di atas yang Anda tetapkan berada dalam satu blok layanan, tanpa kode.
Learn menyebut daftar lengkap bidang lanjutan
[Mengonfigurasi agen suara](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Pilih model sambil membuka jadwal penghentian.** Model realtime dihentikan berdasarkan
> jadwal yang diterbitkan. Pada 10 Desember 2026, Learn mencantumkan `gpt-realtime` (2025-08-28) akan dihentikan pada 2 Maret 2027 (pengganti
> `gpt-realtime-2.1`), `gpt-realtime-mini` pada 15 Juni 2027 (pengganti `gpt-realtime-2.1-mini`) dan
> `gpt-live-1` pada 10 September 2027 (pengganti `gpt-live-1.1`). Bantuan `azd` masih menampilkan
> `gpt-realtime` sebagai default-nya, jadi pelajaran ini menetapkan `gpt-realtime-2.1` secara eksplisit. Periksa
> [jadwal penghentian model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> sebelum Anda mulai membuat. Kebijakan kursus tentang `gpt-5.1` untuk agen teks tidak berlaku untuk model realtime. Keduanya
> merupakan keluarga model yang terpisah dengan tanggalnya masing-masing.

## 4. Buat dan deploy agen suara

`azd ai agent init --kind prompt-voice` membuat manifest untuk Anda. Repositori ini sudah menyertakan
hasilnya dengan instruksi, salam, dan alat Dev Buddy, sehingga Anda dapat melewati `init` dan menggunakan `azure.yaml` apa adanya.
Untuk melihat apa yang dihasilkan `init` , jalankan di folder sementara yang kosong:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Perintah ini menulis `kind: prompt-voice`, `modelType: managed`, `model.id` dan `voice`. Flag `--voice`
hanya untuk agen suara **baru** : untuk mengubah suara nanti, edit `azure.yaml`. Perhatikan bahwa `init` terhadap proyek
yang sudah ada juga menulis endpoint proyek ke dalam `azure.yaml`. Jangan commit file tersebut dengan
endpoint asli Anda di dalamnya.

Untuk men-deploy agen pelajaran ini, salin `azure.yaml` ke folder kosong, lalu jalankan `azd ai agent init`
dan pilih proyek Anda, atau arahkan ke proyek yang sudah Anda miliki. Langkah-langkah di bawah ini mengasumsikan Anda berada di dalam
folder yang `azure.yaml` mendefinisikan layanan `dev-onboarding-voice` dan lingkungan azd:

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

`azd provision` hanya diperlukan jika proyek belum ada; jika Anda menggunakan kembali proyek yang sudah ada,
lewati langkah ini. Dalam output endpoint, cari `endpoints.voice` yang berakhir dengan `/endpoint/protocols/voice?api-version=v1`.
Itulah alamat WebSocket dari protokol suara.

## 5. Terhubung dari Python tanpa mikrofon

`voice_client.py` membuka WebSocket Voice Live ke agen Anda menggunakan Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) dan akun Anda sendiri
(`DefaultAzureCredential`). Ini hanya memerlukan endpoint proyek dan nama agen:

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
jumlah audio yang diterima, waktu hingga audio pertama, dan jenis peristiwa yang diterimanya. Agar klien mendengar
pertanyaan rekaman seolah-olah dari mikrofon, berikan file WAV mono 24 kHz, 16-bit dengan `--wav question.wav`; klien
melakukan streaming file tersebut dengan kecepatan real-time, diikuti satu detik keheningan agar deteksi giliran mengetahui Anda telah berhenti.

### Alur peristiwa

Anda tidak perlu menghafal protokolnya, tetapi mengetahui urutannya membantu Anda melakukan debug:

| Langkah | Peristiwa (server ke klien kecuali disebutkan lain) | Makna |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sesi dibuka dengan pengaturan agen Anda |
| 2 | `response.created`, lalu `response.output_audio.delta` dan `response.output_audio_transcript.*` | Salam diputar |
| 3 | `conversation.item.create` dan `response.create` (klien ke server) | Anda mengirim giliran berupa teks yang diketik. Dengan audio, Anda mengirim `input_audio_buffer.append` sebagai gantinya |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Deteksi giliran melihat Anda mulai dan berhenti berbicara (hanya audio) |
| 5 | `conversation.item.input_audio_transcription.completed` | Teks dari apa yang Anda ucapkan |
| 6 | `response.function_call_arguments.done` | Agen ingin menggunakan alat Anda. Anda membalas dengan item `function_call_output` dan `response.create` |
| 7 | `response.output_audio.delta` (banyak), `response.output_audio_transcript.done` | Jawaban lisan, dalam potongan kecil yang Anda putar saat tiba |
| 8 | `response.done` | Giliran berakhir. `status` adalah `completed`, atau menjelaskan alasannya jika tidak |

Semuanya berupa teks JSON melalui satu WebSocket; audio berupa base64 di dalam `delta`. Di browser, Anda akan menggunakan
peristiwa yang sama, itulah sebabnya SDK menyediakannya sebagai objek bertipe.

## 6. Opsional: gunakan mikrofon

`voice_mic.py` mengalirkan audio mikrofon Anda ke agen dan memutar jawabannya, dengan interupsi (saat Anda berbicara,
audio yang diantrekan akan dibuang). Gunakan headset agar agen tidak mendengar suaranya sendiri.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Langkah ini bersifat **opsional dan tidak divalidasi** dalam kursus ini: mesin pengujian tidak memiliki perangkat keras audio. Jika
> terjadi masalah, uji agen yang sama di playground portal Foundry (**Build > Agents >** agen Anda **> Open
> di playground**) untuk membedakan masalah klien dari masalah agen.

## 7. Latensi, biaya, wilayah, dan keamanan

- **Latensi.** Percakapan alami memerlukan audio pertama dalam waktu jauh di bawah satu detik. Klien mencetak
  *waktu hingga audio pertama*. Pemanggilan alat menambah waktu, jadi pastikan alat berjalan cepat, dan gunakan respons sementara (singkat seperti
  "sebentar") untuk proses yang lambat. Arsitektur bertingkat menambahkan satu jeda di setiap tahap.
- **Biaya.** Biaya dihitung berdasarkan token audio dan layanan ucapan, jadi sesi panjang tanpa suara tetap
  memerlukan biaya. Tutup sesi yang tidak lagi diperlukan. Peristiwa `response.done` dapat menyertakan perkiraan biaya yang
  dicetak oleh klien. Anggap angka ini sebagai perkiraan, bukan tagihan.
- **Wilayah dan model.** Ketersediaan bergantung pada wilayah proyek, model, suara, dan langganan.
  Periksa halaman **Models** di portal, bukan hanya pelajaran ini.
- **Keamanan.** Jangan pernah menaruh kunci atau token di halaman web atau aplikasi seluler. Klien Python masuk menggunakan
  identitas Microsoft Entra ID Anda. Aplikasi browser sebaiknya mendapatkan kredensial berumur singkat dari **bagian belakang
  Anda sendiri**, yang menyimpan identitas dan peran Foundry User. Jangan mencatat audio atau transkrip lengkap:
  suara dapat mengidentifikasi seseorang, itulah sebabnya `.gitignore` mengecualikan `*.wav`.
- **Pagar pengaman.** Nyatakan dalam instruksi Anda bahwa agen tidak boleh meminta kata sandi atau token, seperti yang dilakukan instruksi
  pelajaran ini, dan tambahkan kebijakan keamanan konten seperti di [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).

## 8. Bersihkan

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Tambahkan `--force` karena agen dengan sesi aktif atau sesi terbaru tidak akan dihapus jika tidak demikian. Hapus
`reply.wav` file. Jika `azd` membuat proyek khusus untuk Anda, `azd down` akan menghapus seluruh **sumber daya
grup**: jangan pernah menjalankannya pada proyek yang digunakan bersama.

## Pemecahan masalah

| Gejala | Penyebab | Solusi |
|---|---|---|
| `azd ai agent invoke` menyatakan tidak dapat memulai percakapan suara | Agen suara bukan agen teks | Gunakan `voice_client.py` atau playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Variabelnya tidak ada | Atur ke endpoint proyek (dengan `/api/projects/<project>`) |
| `Could not get an access token` | Belum masuk | Jalankan `az login` |
| `403` atau terjadi kesalahan izin saat menyambungkan | Peran belum diberikan | Minta **Foundry User** pada proyek |
| Model atau suara ditolak saat deployment | Tidak tersedia di wilayah Anda | Pilih model atau suara lain di halaman **Models** portal, atau pilih wilayah lain |
| `needs 24 kHz, 16-bit, mono PCM` | Format WAV salah | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agen selesai tanpa audio | Modalitas keluaran audio dihapus | Pertahankan `outputModalities` sebagai default atau sertakan `audio` |
| Tidak ada transkrip dari ucapan Anda | Transkripsi dinonaktifkan | Atur `audio.input.transcription.model` ke `azure-speech` |
| Agen terus menjawab dirinya sendiri | Suara dari speaker masuk ke mikrofon | Gunakan headset |
| `Timed out waiting for the agent` | Alat lambat atau kapasitas terbatas | Naikkan `--timeout`, periksa alatnya |

## Yang divalidasi

Diuji langsung menggunakan `azure-ai-projects` 2.11.0 dan model terkelola `gpt-realtime-2.1` (tanpa model
deployment Anda sendiri diperlukan):

- **`azd ai agent init`** dengan `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  menghasilkan bentuk manifes yang digunakan di sini (`modelType: managed`, `model.id`, tingkat teratas `voice`). File ini menulis
  endpoint proyek Anda yang sebenarnya ke dalam file yang dihasilkan `azure.yaml`, jadi jangan commit file tersebut.
- **`azd deploy`** menerima manifes dan mencapai "Deploying voice agent", tetapi pada mesin pengujian
  gagal tiga kali dengan `AzureDeveloperCLICredential: exit status 1`: permintaan token yang lambat `az` melampaui batas waktu masuk azd yang singkat. Kami membuat versi agen yang sama menggunakan Python SDK
  sebagai gantinya
  (`agents.create_version` dengan model, instruksi, sapaan, dan alat yang sama). Jika Anda melihat kesalahan ini,
  lakukan pemanasan dengan `az account get-access-token`, lalu coba lagi. Kursus ini tidak mengonfirmasi deployment azd yang berhasil tanpa masalah.
- **`--text "What should I do on day two?"`**: sapaan diterima dalam bentuk audio (sekitar 9 dtk), agen memanggil
  `get_onboarding_checklist` dengan `{"day": 2}`, membacakan kembali ketiga item, dan mengalirkan audio selama sekitar 14 dtk
  beserta transkrip. Waktu hingga audio pertama adalah 0,78 dtk termasuk pemanggilan alat. Sekitar 120 peristiwa, terutama
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` dan `response.output_item.added`. Layanan melaporkan sekitar
  0,013 USD untuk giliran tersebut (sebagai perkiraan).
- **`--wav`** dengan file mono 24 kHz yang dialirkan secara real time: agen menjawab dan memanggil alat
  (audio pertama pada 1,5 dtk), tetapi klien mencetak `Heard: (nothing)`, sehingga transkrip masukan tidak diterima pada
  pengujian tersebut. Anggap transkrip ucapan Anda sendiri belum terkonfirmasi.
- Pembersihan: agen dihapus dengan force, dan hasil pencantuman setelahnya menunjukkan tidak ada agen yang tersisa.

## Sumber

- [Panduan memulai cepat: Membuat agen prompt berbasis suara](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Mengonfigurasi agen suara](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agen di Microsoft Foundry (agen suara, fitur GA dan pratinjau)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Menyebarkan agen suara yang di-host](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Harga untuk agen berbasis suara](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Wilayah dan batas yang didukung](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Jadwal penghentian model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Langkah berikutnya

- Kembali ke [Pelajaran 2: membangun agen](../lesson-2-agent-development/README.md).
- Berikutnya, [Pelajaran 12: memantau agen dalam produksi](../lesson-12-production-monitoring/README.md). Grafik suara
  seperti latensi koneksi memerlukan Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->