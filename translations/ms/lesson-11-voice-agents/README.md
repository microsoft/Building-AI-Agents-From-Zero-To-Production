# Pelajaran 11: Berikan suara kepada ejen anda dengan ejen suara Foundry

> **Status (disemak berdasarkan Microsoft Learn pada 10 Disember 2026).** Ejen suara Microsoft Foundry **tersedia
> secara umum (GA)**. Beberapa komponen di sekelilingnya masih dalam **pratonton**: Ejen suara GPT-Live
> (`sub_protocol: live`), model `microsoft-realtime-flash-1` , pengikatan SIP, kempen telefoni,
> penghantaran selepas panggilan, subejen sebaris dan WebRTC. Pelajaran ini hanya menggunakan laluan GA dan menandakan setiap
> komponen pratonton. *Pratonton* bermakna tiada perjanjian tahap perkhidmatan, ciri boleh berubah dan Microsoft
> tidak mengesyorkannya untuk pengeluaran.

> **Perkara yang disahkan.** Dijalankan secara langsung pada 10 Disember 2026 menggunakan projek Foundry sementara:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), penciptaan ejen suara
> terurus, dan `voice_client.py` dengan `--text` dan `--wav` (sapaan, panggilan alat, transkrip dan audio
> yang dikembalikan). **Tidak dijalankan:** `azd deploy` hingga selesai (lihat bahagian terakhir), klien mikrofon, laluan
> pembalut dihoskan dan playground. Ujian luar talian dijalankan dalam CI tanpa akaun Azure.

Dalam [Pelajaran 2](../lesson-2-agent-development/README.md) anda membina ejen teks. Ramai pengguna sebenar tidak
mahu menaip: mereka mahu bercakap tanpa menggunakan tangan dan mendengar jawapan dalam masa kurang daripada sesaat. Sebuah **ejen suara**
melakukan tepat perkara itu. Dalam pelajaran ini anda menciptanya dengan satu perintah `azd` , menggunakannya dan mengadakan
perbualan dengannya daripada Python **tanpa mikrofon**.

## Perkara yang akan anda pelajari

- Perbezaan antara ejen suara dengan ejen teks yang anda bina sebelum ini.
- Dua cara untuk menjalankannya: **terurus** (Foundry mengehoskan semuanya) atau **pembalut dihoskan** (kod anda
  menjana jawapan).
- Fungsi tetapan model masa nyata, suara, pengesanan giliran dan transkripsi.
- Cara klien bersambung melalui WebSocket dan urutan peristiwa yang anda lihat dalam perbualan.
- Cara menguji dengan teks yang ditaip atau fail audio yang dirakam, dan (secara pilihan) dengan mikrofon.
- Asas kependaman, kos, rantau dan keselamatan.

## Prasyarat

1. [Pelajaran 2](../lesson-2-agent-development/README.md) (anda tahu apa itu ejen, arahan dan alat).
2. Projek Microsoft Foundry di rantau yang menyediakan ejen suara (lihat
   [rantau yang disokong](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   dan halaman **Models** projek anda).
3. Peranan **Foundry User** pada projek (peranan ini membolehkan anda mencipta dan memanggil ejen).
4. Azure CLI yang telah dilog masuk (`az login`), **Azure Developer CLI (`azd`) 1.37.0 atau lebih baharu** dengan sambungan
   `azure.ai.agents` versi **1.0.0 atau lebih baharu** (pelajaran ini dijalankan dengan azd 1.40.2 dan sambungan 1.3.1), dan
   **Python 3.12 atau lebih baharu**.
5. **Nota kos.** Ejen suara mengenakan bayaran untuk input dan output model masa nyata (token audio), pengecaman
   pertuturan untuk transkrip dan sebarang ciri telefon atau avatar yang anda tambah. Perbualan ujian yang pendek
   hanya berharga beberapa sen; membiarkan sesi terbuka pula lebih mahal. Lihat
   [Harga untuk ejen berasaskan suara](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Sediakan Python daripada folder pelajaran:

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

## 1. Ejen suara atau ejen teks?

Sebuah **ejen suara** ialah ejen Foundry yang masa jalanannya berupa sesi langsung **pertuturan ke pertuturan** dan bukannya
permintaan dan respons. Audio mengalir dalam kedua-dua arah melalui satu sambungan terbuka. Foundry menjalankan
sesi melalui **Voice Live**, perkhidmatan yang mengendalikan pengecaman pertuturan, **pengambilan giliran** (mengetahui
bila anda berhenti bercakap), model dan sintesis pertuturan.

| | Ejen teks (Pelajaran 2) | Ejen suara |
|---|---|---|
| Input dan output | Teks, satu permintaan dan satu respons | Audio penstriman dua hala (teks juga boleh digunakan) |
| Sambungan | HTTPS (Responses API) | Satu WebSocket bagi setiap perbualan |
| Siapa yang menentukan bila giliran berakhir | Anda (anda menghantar mesej) | Perkhidmatan (pengesanan giliran) |
| Bolehkah pengguna mencelah? | Tidak | Ya (mencelah) |
| Uji dengan `azd ai agent invoke` | Ya | **Tidak.** Ia bukan klien suara. Gunakan playground atau klien Voice Live seperti yang digunakan dalam pelajaran ini |
| Mod interaksi | Boleh diubah | **Ditetapkan semasa penciptaan.** Untuk bertukar, cipta ejen lain |

Terdapat dua **seni bina** . Perkhidmatan memilih satu berdasarkan model yang anda pilih:

| Seni bina | Aliran | Pilih apabila |
|---|---|---|
| **Pertuturan ke pertuturan asli** (model masa nyata) | audio masuk, model, audio keluar | Anda mahukan perbualan yang paling semula jadi dengan kependaman paling rendah. Pelajaran ini menggunakannya |
| **Berlatarkan** | pengecaman pertuturan, model teks, sintesis pertuturan | Anda memerlukan model teks, kawalan penuh terhadap transkripsi atau suara Azure, dan menerima kependaman yang lebih tinggi |

## 2. Terurus atau pembalut dihoskan?

| Pilihan | Yang menjalankan logik anda | Status | Gunakan apabila |
|---|---|---|---|
| **Ejen suara terurus** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Tiada kod, tiada kontena, **tiada penggunaan model anda sendiri** | GA | Arahan dan alat sudah memadai. **Pelajaran ini** |
| Ejen suara terurus dengan model anda sendiri (`modelType: self_deployed`) | Foundry, pada penggunaan yang anda cipta | GA | Anda mesti menggunakan penggunaan anda sendiri (kuota, pematuhan, model teks berlatarkan) |
| **Pembalut suara dihoskan** (`conversationEngine: { type: hosted_agent }`) | Ejen dihoskan anda ([Pelajaran 4](../lesson-4-agentdeployment/README.md)) menjana teks jawapan; pembalut suara menambah pertuturan | Semak artikel Learn: sebahagiannya ditandakan sebagai pratonton | Logik anda memerlukan kod tersuai, seperti rangka kerja atau akses data peribadi |

Kedua-dua pilihan terurus memberikan pengalaman klien yang sama. Pembalut dihoskan menambah dua perkhidmatan dalam satu
`azure.yaml` (sasaran dihoskan dan pembalut suara yang menunjuk kepadanya dengan `conversationEngine`). Pelajaran ini
tidak menggunakannya; mulakan dengan
[panduan Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Tetapan yang membentuk perbualan

| Tetapan | Fungsinya | Dalam pelajaran ini |
|---|---|---|
| **Model** (`model.id`) | Model pertuturan masa nyata. Dengan `modelType: managed`, **perkhidmatan** mengehoskannya | `gpt-realtime-2.1` |
| **Suara** (`voice`, atau `audio.output.voice`) | Bunyi suara ejen. Suara standard Azure seperti `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Pengesanan giliran** (`audio.input.turnDetection`) | Menentukan bila pemanggil selesai bercakap. Dihidupkan secara lalai. Jenisnya termasuk `server_vad` (berasaskan kesunyian), `semantic_vad` dan jenis semantik Azure | Lalai |
| **Transkripsi** (`audio.input.transcription`) | Teks yang diucapkan pemanggil, untuk log dan paparan. Sebuah *nama* model seperti `azure-speech`, bukan penggunaan | Lalai |
| **Sapaan** (`greeting`) | Apa yang dikatakan ejen apabila sesi bermula | Templat |
| **Arahan** | Prom suara adalah ringkas: personaliti, persekitaran ("dalam panggilan"), nada, matlamat, batasan | Lihat `azure.yaml` |
| **Alat** (`tools`) | Fungsi yang boleh dipanggil oleh ejen. Klien anda menjalankan alat `function` dan mengembalikan hasilnya | `get_onboarding_checklist` |
| **Format audio** | PCM mono 24 kHz, 16-bit secara lalai | Sama |

Buka `azure.yaml` dalam folder ini. Semua tetapan di atas yang anda tetapkan ialah satu blok perkhidmatan, tanpa kod.
Learn menamakan senarai penuh medan lanjutan sebagai
[Konfigurasikan ejen suara](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Pilih model sambil merujuk jadual penamatan.** Model masa nyata ditamatkan mengikut
> jadual yang diterbitkan. Pada 10 Disember 2026, Learn menyenaraikan `gpt-realtime` (2025-08-28) sebagai akan ditamatkan pada 2 Mac 2027 (pengganti
> `gpt-realtime-2.1`), `gpt-realtime-mini` pada 15 Jun 2027 (pengganti `gpt-realtime-2.1-mini`) dan
> `gpt-live-1` pada 10 September 2027 (pengganti `gpt-live-1.1`). Bantuan `azd` masih menunjukkan
> `gpt-realtime` sebagai nilai lalainya, jadi pelajaran ini menetapkan `gpt-realtime-2.1` secara jelas. Semak
> [jadual penamatan model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> sebelum anda membina. Dasar kursus `gpt-5.1` untuk ejen teks tidak terpakai kepada model masa nyata. Ia
> merupakan keluarga model yang berasingan dengan tarikh masing-masing.

## 4. Cipta dan gunakan ejen suara

`azd ai agent init --kind prompt-voice` mencipta manifes untuk anda. Repositori ini sudah mengandungi
hasilnya dengan arahan, sapaan dan alat Dev Buddy, jadi anda boleh melangkau `init` dan menggunakan `azure.yaml` seperti sedia ada.
Untuk melihat apa yang `init` jana, jalankannya dalam folder sementara yang kosong:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Perintah ini menulis `kind: prompt-voice`, `modelType: managed`, `model.id` dan `voice`. Bendera `--voice`
hanya untuk ejen suara **baharu** : untuk menukar suara kemudian, edit `azure.yaml`. Ambil perhatian bahawa `init` terhadap projek
sedia ada juga menulis titik akhir projek ke dalam `azure.yaml`. Jangan komit fail itu dengan titik akhir sebenar
anda di dalamnya.

Untuk menggunakan ejen pelajaran ini, salin `azure.yaml` ke dalam folder kosong, kemudian jalankan `azd ai agent init`
dan pilih projek anda, atau tunjuk kepada projek yang sudah anda miliki. Langkah di bawah menganggap anda berada dalam
folder yang `azure.yaml` mentakrifkan perkhidmatan `dev-onboarding-voice` dan persekitaran azd:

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

`azd provision` hanya diperlukan apabila projek belum wujud; jika anda menggunakan semula projek sedia ada,
langkaunya. Dalam output titik akhir, cari `endpoints.voice` yang berakhir dengan `/endpoint/protocols/voice?api-version=v1`.
Itulah alamat WebSocket bagi protokol suara.

## 5. Sambung daripada Python tanpa mikrofon

`voice_client.py` membuka WebSocket Voice Live ke ejen anda menggunakan Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) dan log masuk anda sendiri
(`DefaultAzureCredential`). Ia hanya memerlukan titik akhir projek dan nama ejen:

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

Klien mencetak sapaan, menjalankan soalan anda, menjawab sebarang panggilan alat secara setempat dan mencetak transkrip,
jumlah audio yang dikembalikan, masa hingga audio pertama dan jenis peristiwa yang diterimanya. Untuk membolehkannya mendengar
soalan yang dirakam seolah-olah daripada mikrofon, berikan fail WAV mono 24 kHz, 16-bit dengan `--wav question.wav`; klien
menstrimkannya pada kelajuan masa nyata, diikuti dengan satu saat kesunyian supaya pengesanan giliran menyedari anda telah berhenti.

### Aliran peristiwa

Anda tidak perlu menghafal protokol ini, tetapi mengetahui urutannya membantu anda menyahpepijat:

| Langkah | Peristiwa (pelayan ke klien melainkan dinyatakan) | Maksud |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sesi dibuka dengan tetapan ejen anda |
| 2 | `response.created`, kemudian `response.output_audio.delta` dan `response.output_audio_transcript.*` | Sapaan dimainkan |
| 3 | `conversation.item.create` dan `response.create` (klien ke pelayan) | Anda menghantar giliran yang ditaip. Dengan audio, anda menghantar `input_audio_buffer.append` sebaliknya |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Pengesanan giliran mengesan anda mula dan berhenti bercakap (audio sahaja) |
| 5 | `conversation.item.input_audio_transcription.completed` | Teks yang anda ucapkan |
| 6 | `response.function_call_arguments.done` | Ejen mahu menggunakan alat anda. Anda membalas dengan item `function_call_output` dan `response.create` |
| 7 | `response.output_audio.delta` (banyak), `response.output_audio_transcript.done` | Jawapan lisan, dalam cebisan kecil yang anda mainkan semasa ia tiba |
| 8 | `response.done` | Giliran berakhir. `status` ialah `completed`, atau menyatakan sebabnya tidak demikian |

Semuanya ialah teks JSON pada satu WebSocket; audio ialah base64 di dalam `delta`. Dalam pelayar, anda akan menggunakan
peristiwa yang sama, sebab itulah SDK mendedahkannya sebagai objek bertip.

## 6. Pilihan: gunakan mikrofon

`voice_mic.py` menstrim mikrofon anda kepada ejen dan memainkan jawapannya, dengan gangguan apabila (anda bercakap,
audio yang beratur akan digugurkan). Gunakan set kepala supaya ejen tidak mendengar suaranya sendiri.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Langkah ini **pilihan dan tidak disahkan** dalam kursus ini: mesin ujian tidak mempunyai perkakasan audio. Jika
> ia tidak berfungsi dengan betul, uji ejen yang sama dalam taman permainan portal Foundry (**Bina > Ejen >** ejen anda **> Buka
> dalam taman permainan**) untuk membezakan masalah klien daripada masalah ejen.

## 7. Latensi, kos, rantau dan keselamatan

- **Latensi.** Perbualan semula jadi memerlukan audio pertama dalam masa kurang daripada satu saat. Klien mencetak
  *masa hingga audio pertama*. Panggilan alat menambah masa, jadi pastikan alat pantas dan gunakan respons sementara (yang ringkas
  "sebentar") untuk panggilan yang lambat. Seni bina bertingkat menambah satu lompatan bagi setiap peringkat.
- **Kos.** Caj dikenakan berdasarkan token audio dan perkhidmatan pertuturan, jadi sesi senyap yang panjang tetap
  menelan kos. Tutup sesi yang tidak lagi diperlukan. Peristiwa `response.done` boleh menyertakan anggaran kos yang
  dicetak oleh klien. Anggapnya sebagai anggaran, bukan bil.
- **Rantau dan model.** Ketersediaan bergantung pada rantau projek, model, suara dan langganan.
  Semak halaman **Model** dalam portal, bukan pelajaran ini sahaja.
- **Keselamatan.** Jangan sekali-kali meletakkan kunci atau token dalam halaman web atau aplikasi mudah alih. Klien Python log masuk menggunakan
  identiti Microsoft Entra ID anda. Aplikasi pelayar harus mendapatkan kelayakan jangka pendek daripada **bahagian belakang
  anda sendiri**, yang menyimpan identiti dan peranan Foundry User. Jangan log audio penuh atau transkrip:
  suara boleh mengenal pasti seseorang, sebab itulah `.gitignore` mengecualikan `*.wav`.
- **Langkah perlindungan.** Nyatakan dalam arahan anda bahawa ejen tidak boleh meminta kata laluan atau token, seperti yang dilakukan oleh arahan
  dalam pelajaran ini, dan tambahkan dasar keselamatan kandungan seperti dalam [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).

## 8. Pembersihan

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Tambahkan `--force` kerana ejen dengan sesi aktif atau terkini tidak akan dipadamkan jika tidak. Padamkan fail
`reply.wav` setempat. Jika `azd` mencipta projek khusus untuk anda, `azd down` akan memadamkan **seluruh sumber
kumpulan**: jangan sekali-kali jalankannya terhadap projek yang dikongsi.

## Penyelesaian masalah

| Gejala | Punca | Pembaikan |
|---|---|---|
| `azd ai agent invoke` menyatakan bahawa ia tidak dapat memulakan perbualan suara | Ejen suara bukan ejen teks | Gunakan `voice_client.py` atau taman permainan |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Pemboleh ubah tiada | Tetapkannya kepada titik akhir projek (dengan `/api/projects/<project>`) |
| `Could not get an access token` | Belum log masuk | Jalankan `az login` |
| `403` atau ralat kebenaran semasa menyambung | Peranan tiada | Minta **Foundry User** pada projek |
| Model atau suara ditolak semasa penggunaan | Tidak tersedia di rantau anda | Pilih model atau suara lain pada halaman **Model** dalam portal, atau rantau lain |
| `needs 24 kHz, 16-bit, mono PCM` | Format WAV salah | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Ejen selesai tanpa audio | Modaliti output audio dialih keluar | Kekalkan `outputModalities` sebagai lalai atau sertakan `audio` |
| Tiada transkrip tentang perkara yang anda tuturkan | Transkripsi dilumpuhkan | Tetapkan `audio.input.transcription.model` kepada `azure-speech` |
| Ejen terus menjawab dirinya sendiri | Pembesar suara menyalurkan bunyi ke mikrofon | Pakai set kepala |
| `Timed out waiting for the agent` | Alat perlahan atau kapasiti tidak mencukupi | Tingkatkan `--timeout`, semak alat |

## Perkara yang disahkan

Disemak secara langsung, dengan `azure-ai-projects` 2.11.0 dan model terurus `gpt-realtime-2.1` (tiada model
penggunaan model anda sendiri diperlukan):

- **`azd ai agent init`** dengan `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  menghasilkan bentuk manifes yang digunakan di sini (`modelType: managed`, `model.id`, peringkat teratas `voice`). Ia menulis
  titik akhir projek sebenar anda ke dalam fail yang dijana `azure.yaml`, jadi jangan komitkan fail itu.
- **`azd deploy`** menerima manifes dan mencapai "Deploying voice agent", tetapi pada mesin ujian, ia
  gagal tiga kali dengan `AzureDeveloperCLICredential: exit status 1`: permintaan `az` token yang perlahan mengatasi
  had masa log masuk azd yang singkat. Sebaliknya, kami mencipta versi ejen yang sama dengan SDK Python
  (`agents.create_version` menggunakan model, arahan, sapaan dan alat yang sama). Jika anda melihat ralat ini,
  panaskan dahulu dengan `az account get-access-token`, kemudian cuba lagi. Kursus ini tidak mengesahkan penggunaan azd yang berjaya.
- **`--text "What should I do on day two?"`**: sapaan diterima sebagai audio (selepas kira-kira 9 saat), ejen memanggil
  `get_onboarding_checklist` dengan `{"day": 2}`, membacakan semula tiga item itu dan menstrim kira-kira 14 saat audio
  berserta transkrip. Masa hingga audio pertama ialah 0.78 saat termasuk panggilan alat. Kira-kira 120 peristiwa, kebanyakannya
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` dan `response.output_item.added`. Perkhidmatan melaporkan kira-kira
  0.013 USD untuk giliran itu (anggaran).
- **`--wav`** dengan fail mono 24 kHz yang distrim dalam masa nyata: ejen menjawab dan memanggil alat
  (audio pertama pada 1.5 saat), tetapi klien mencetak `Heard: (nothing)`, jadi tiada transkrip input diterima dalam
  larian itu. Anggap transkrip pertuturan anda sendiri belum disahkan.
- Pembersihan: ejen dipadamkan secara paksa, dan penyenaraian selepas itu menunjukkan tiada ejen yang tertinggal.

## Sumber

- [Panduan mula pantas: Cipta ejen gesaan berasaskan suara](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurasikan ejen suara](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Ejen dalam Microsoft Foundry (ejen suara, ciri GA dan pratonton)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Gunakan ejen suara terhos](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Harga untuk ejen berasaskan suara](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Rantau dan had yang disokong](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Jadual persaraan model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Langkah seterusnya

- Kembali ke [Pelajaran 2: bina ejen](../lesson-2-agent-development/README.md).
- Seterusnya, [Pelajaran 12: pantau ejen dalam persekitaran produksi](../lesson-12-production-monitoring/README.md). Suara
  carta seperti latensi sambungan memerlukan Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->