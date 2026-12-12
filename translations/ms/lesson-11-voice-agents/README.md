# Pelajaran 11: Berikan ejen anda suara dengan ejen suara Foundry

> **Status (disemak berdasarkan Microsoft Learn pada 10 Disember 2026).** Microsoft Foundry **ejen suara
> tersedia secara umum (GA)**. Beberapa komponen di sekelilingnya masih dalam **pratonton**: ejen suara GPT-Live
> (`sub_protocol: live`), model `microsoft-realtime-flash-1` pengikatan SIP, kempen telefoni,
> penghantaran selepas panggilan, subejen sebaris dan WebRTC. Pelajaran ini hanya menggunakan laluan GA dan menandakan setiap komponen
> pratonton. *Pratonton* bermaksud tiada perjanjian tahap perkhidmatan, ciri boleh berubah dan Microsoft
> tidak mengesyorkannya untuk produksi.

> **Perkara yang disahkan.** Dijalankan secara langsung pada 10 Disember 2026 terhadap projek Foundry sementara:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), mencipta
> ejen suara terurus dan `voice_client.py` dengan `--text` dan `--wav` (ucapan alu-aluan, panggilan alat, transkrip dan audio
> kembali). **Tidak dijalankan:** `azd deploy` hingga selesai (lihat bahagian terakhir), klien mikrofon, laluan pembalut hos dan taman permainan. Ujian luar talian dijalankan dalam CI tanpa akaun Azure.
> Laluan pembalut hos dan taman permainan. Ujian luar talian dijalankan dalam CI tanpa akaun Azure.

Dalam [Pelajaran 2](../lesson-2-agent-development/README.md) anda membina ejen teks. Ramai pengguna sebenar tidak
mahu menaip: mereka mahu bercakap tanpa menggunakan tangan dan mendengar jawapan dalam masa kurang daripada satu saat. Ejen **suara**
melakukan perkara itu. Dalam pelajaran ini, anda mencipta ejen dengan satu `azd` arahan, melancarkannya dan mengadakan
perbualan dengannya daripada Python **tanpa mikrofon**.

## Perkara yang akan dipelajari

- Perbezaan ejen suara daripada ejen teks yang anda bina sebelum ini.
- Dua cara untuk menjalankannya: **terurus** (Foundry mengehoskan semuanya) atau **pembalut hos** (kod anda
  menjana jawapan).
- Fungsi model masa nyata, suara, pengesanan giliran dan tetapan transkripsi.
- Cara klien menyambung melalui WebSocket dan turutan peristiwa yang anda lihat dalam perbualan.
- Cara menguji dengan teks yang ditaip atau fail audio yang dirakam, dan (secara pilihan) dengan mikrofon.
- Asas kependaman, kos, rantau dan keselamatan.

## Prasyarat

1. [Pelajaran 2](../lesson-2-agent-development/README.md) (anda tahu maksud ejen, arahan dan alat).
2. Projek Microsoft Foundry di rantau yang menyediakan ejen suara (lihat
   [rantau yang disokong](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   dan halaman **Model** projek anda).
3. Peranan **Pengguna Foundry** pada projek (peranan ini membolehkan anda mencipta dan memanggil ejen).
4. Azure CLI telah dilog masuk (`az login`), **Azure Developer CLI (`azd`) 1.37.0 atau lebih baharu** dengan sambungan
   `azure.ai.agents` sambungan **1.0.0 atau lebih baharu** (pelajaran ini dijalankan dengan azd 1.40.2 dan sambungan 1.3.1), dan
   **Python 3.12 atau lebih baharu**.
5. **Nota kos.** Ejen suara mengenakan bayaran untuk input dan output model masa nyata (token audio), pengecaman pertuturan
   untuk transkrip dan sebarang ciri telefon atau avatar yang anda tambah. Perbualan ujian yang singkat
   berkos beberapa sen; membiarkan sesi terbuka tidak. Lihat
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

Ejen **suara** ialah ejen Foundry yang masa jalankannya merupakan sesi **pertuturan-ke-pertuturan** secara langsung dan bukannya
permintaan dan respons. Audio mengalir dalam kedua-dua arah melalui satu sambungan terbuka. Foundry menjalankan sesi
melalui **Voice Live**, iaitu perkhidmatan yang mengendalikan pengecaman pertuturan, **pengambilan giliran** (mengetahui
bila anda berhenti bercakap), model dan sintesis pertuturan.

| | Ejen teks (Pelajaran 2) | Ejen suara |
|---|---|---|
| Input dan output | Teks, satu permintaan dan satu respons | Audio penstriman dua hala (teks juga boleh digunakan) |
| Sambungan | HTTPS (Responses API) | Satu WebSocket bagi setiap perbualan |
| Siapa yang menentukan bila giliran berakhir | Anda (anda menghantar mesej) | Perkhidmatan (pengesanan giliran) |
| Bolehkah pengguna mencelah? | Tidak | Ya (mencelah) |
| Uji dengan `azd ai agent invoke` | Ya | **Tidak.** Ini bukan klien suara. Gunakan taman permainan atau klien Voice Live seperti dalam |
| Mod interaksi | Boleh diubah | **Ditetapkan semasa penciptaan.** Untuk menukar, cipta ejen lain |

Dua **seni bina** tersedia. Perkhidmatan memilih salah satunya berdasarkan model yang anda pilih:

| Seni bina | Aliran | Pilih apabila |
|---|---|---|
| **Pertuturan-ke-pertuturan natif** (model masa nyata) | audio masuk, model, audio keluar | Anda mahukan perbualan yang paling semula jadi dan kependaman paling rendah. Pelajaran ini menggunakannya |
| **Berturutan** | pengecaman pertuturan, model teks, sintesis pertuturan | Anda memerlukan model teks, kawalan penuh terhadap transkripsi atau suara Azure, dan boleh menerima kependaman yang lebih tinggi |

## 2. Ejen terurus atau pembalut hos?

| Pilihan | Perkara yang menjalankan logik anda | Status | Gunakannya apabila |
|---|---|---|---|
| **Ejen suara terurus** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Tiada kod, tiada kontena, **tiada pelancaran model anda sendiri** | GA | Arahan serta alat sudah memadai. **Pelajaran ini** |
| Ejen suara terurus dengan model anda sendiri (`modelType: self_deployed`) | Foundry, pada pelancaran yang anda cipta | GA | Anda mesti menggunakan pelancaran anda sendiri (kuota, pematuhan, model teks berturutan) |
| **Pembalut suara hos** (`conversationEngine: { type: hosted_agent }`) | Ejen hos anda ([Pelajaran 4](../lesson-4-agentdeployment/README.md)) menjana teks jawapan; pembalut suara menambah pertuturan | Semak artikel Learn: sebahagiannya ditandakan sebagai pratonton | Logik anda memerlukan kod tersuai, seperti rangka kerja atau akses kepada data peribadi |

Kedua-dua pilihan terurus memberikan pengalaman klien yang sama. Pembalut hos menambah dua perkhidmatan dalam satu
`azure.yaml` (sasaran hos dan pembalut suara yang menunjuk kepadanya dengan `conversationEngine`). Pelajaran ini
tidak melancarkannya; mulakan dengan
[panduan Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Tetapan yang membentuk perbualan

| Tetapan | Fungsinya | Dalam pelajaran ini |
|---|---|---|
| **Model** (`model.id`) | Model pertuturan masa nyata. Dengan `modelType: managed`, **perkhidmatan** mengehoskannya | `gpt-realtime-2.1` |
| **Suara** (`voice`, atau `audio.output.voice`) | Cara ejen berbunyi. Contohnya, suara standard Azure seperti `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Pengesanan giliran** (`audio.input.turnDetection`) | Bila pemanggil selesai bercakap. Dihidupkan secara lalai. Jenisnya termasuk `server_vad` (berasaskan kesenyapan), `semantic_vad` serta jenis semantik Azure | Lalai |
| **Transkripsi** (`audio.input.transcription`) | Teks perkara yang dikatakan pemanggil, untuk log dan paparan. Nama *model* seperti `azure-speech`, bukan pelancaran | Lalai |
| **Ucapan alu-aluan** (`greeting`) | Perkara yang dikatakan ejen apabila sesi bermula | Templat |
| **Arahan** | Gesaan suara adalah ringkas: personaliti, persekitaran ("dalam panggilan"), nada, matlamat, batasan | Lihat `azure.yaml` |
| **Alat** (`tools`) | Fungsi yang boleh dipanggil oleh ejen. Klien anda menjalankan `function` alat dan memulangkan hasilnya | `get_onboarding_checklist` |
| **Format audio** | PCM mono 24 kHz, 16-bit secara lalai | Sama |

Buka `azure.yaml` dalam folder ini. Semua tetapan di atas yang anda tetapkan terkandung dalam satu blok perkhidmatan, tanpa kod.
Learn menyenaraikan semua medan lanjutan
[Konfigurasikan ejen suara](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Pilih model dengan jadual penamatan hayat dibuka.** Model masa nyata ditamatkan mengikut
> jadual yang diterbitkan. Pada 10 Disember 2026, Learn menyenaraikan `gpt-realtime` (2025-08-28) akan ditamatkan pada 2 Mac 2027 (pengganti
> `gpt-realtime-2.1`), `gpt-realtime-mini` pada 15 Jun 2027 (pengganti `gpt-realtime-2.1-mini`) dan
> `gpt-live-1` pada 10 September 2027 (pengganti `gpt-live-1.1`). `azd` bantuan masih memaparkan
> `gpt-realtime` sebagai lalai, jadi pelajaran ini menetapkan `gpt-realtime-2.1` secara jelas. Semak
> [jadual penamatan model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> sebelum anda membina. Dasar kursus untuk `gpt-5.1` ejen teks tidak terpakai pada model masa nyata. Model-model ini
> ialah keluarga model yang berasingan dengan tarikh masing-masing.

## 4. Cipta dan lancarkan ejen suara

`azd ai agent init --kind prompt-voice` mencipta manifes untuk anda. Repositori ini sudah menyertakan
hasilnya dengan arahan, ucapan alu-aluan dan alat Dev Buddy, jadi anda boleh melangkau `init` dan menggunakannya `azure.yaml` seadanya.
Untuk melihat perkara yang `init` jana, jalankannya dalam folder kerja sementara yang kosong:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Arahan itu menulis `kind: prompt-voice`, `modelType: managed`, `model.id` dan `voice`. `--voice`
Bendera **baharu** ejen suara sahaja: untuk menukar suara kemudian, edit `azure.yaml`. Ambil perhatian bahawa `init` terhadap
projek sedia ada turut menulis titik akhir projek ke dalam `azure.yaml`. Jangan komit fail itu jika mengandungi titik akhir sebenar anda
.

Untuk melancarkan ejen dalam pelajaran ini, salin `azure.yaml` ke dalam folder kosong, kemudian jalankan `azd ai agent init`
dan pilih projek anda, atau tunjuk kepada projek yang sudah anda miliki. Langkah di bawah mengandaikan anda berada dalam
folder yang `azure.yaml` mentakrifkan `dev-onboarding-voice` perkhidmatan dan persekitaran azd:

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
langkau langkah itu. Dalam output titik akhir, cari `endpoints.voice` yang berakhir dengan `/endpoint/protocols/voice?api-version=v1`.
Itulah alamat WebSocket bagi protokol suara.

## 5. Sambung daripada Python tanpa mikrofon

`voice_client.py` membuka WebSocket Voice Live kepada ejen anda menggunakan Foundry SDK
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

Klien mencetak ucapan alu-aluan, menjalankan soalan anda, mengendalikan sebarang panggilan alat secara setempat dan mencetak transkrip,
jumlah audio yang diterima, masa sehingga audio pertama dan jenis peristiwa yang diterima. Untuk membuatnya mendengar soalan yang dirakam
seolah-olah daripada mikrofon, berikan fail WAV mono 24 kHz, 16-bit dengan `--wav question.wav`; klien
menstrimkannya pada kelajuan masa nyata, diikuti satu saat kesenyapan supaya pengesanan giliran menyedari bahawa anda telah berhenti.

### Aliran peristiwa

Anda tidak perlu menghafal protokol, tetapi mengetahui turutannya membantu anda menyahpepijat:

| Langkah | Peristiwa (pelayan kepada klien melainkan dinyatakan sebaliknya) | Maksud |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sesi dibuka dengan tetapan ejen anda |
| 2 | `response.created`, kemudian `response.output_audio.delta` dan `response.output_audio_transcript.*` | Ucapan alu-aluan dimainkan |
| 3 | `conversation.item.create` dan `response.create` (klien kepada pelayan) | Anda menghantar giliran bertulis. Dengan audio, anda menghantar `input_audio_buffer.append` sebaliknya |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Pengesanan giliran mengesan anda mula dan berhenti bercakap (audio sahaja) |
| 5 | `conversation.item.input_audio_transcription.completed` | Teks perkara yang anda katakan |
| 6 | `response.function_call_arguments.done` | Ejen memerlukan alat anda. Anda membalas dengan item `function_call_output` dan `response.create` |
| 7 | `response.output_audio.delta` (banyak), `response.output_audio_transcript.done` | Jawapan yang dituturkan, dalam cebisan kecil yang dimainkan sebaik sahaja diterima |
| 8 | `response.done` | Giliran berakhir. `status` ialah `completed`, atau menyatakan sebabnya |

Semuanya ialah teks JSON pada satu WebSocket; audio ialah base64 di dalamnya `delta`. Dalam pelayar, anda akan menggunakan
peristiwa yang sama, sebab itulah SDK mendedahkannya sebagai objek bertip.

## 6. Pilihan: gunakan mikrofon

`voice_mic.py` menstrimkan mikrofon anda kepada ejen dan memainkan jawapannya, dengan gangguan pertuturan (apabila anda bercakap,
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
> ia berkelakuan tidak menentu, uji ejen yang sama dalam taman permainan portal Foundry (**Bina > Ejen >** ejen anda **> Buka
> dalam taman permainan**) untuk membezakan masalah klien daripada masalah ejen.

## 7. Kependaman, kos, rantau dan keselamatan

- **Kependaman.** Perbualan semula jadi memerlukan audio pertama dalam masa kurang daripada satu saat. Klien mencetak
  *masa sehingga audio pertama*. Panggilan alat menambah masa, jadi pastikan alat pantas dan gunakan respons sementara (yang ringkas
  "tunggu sebentar") untuk yang lambat. Seni bina bertingkat menambah satu lompatan bagi setiap peringkat.
- **Kos.** Caj dikenakan berdasarkan token audio dan perkhidmatan pertuturan, jadi sesi senyap yang panjang tetap
  menelan kos. Tutup sesi yang tidak lagi diperlukan. Peristiwa `response.done` boleh menyertakan anggaran kos yang
  dicetak oleh klien. Anggapnya sebagai anggaran, bukan bil.
- **Rantau dan model.** Ketersediaan bergantung pada rantau projek, model, suara dan langganan.
  Semak halaman **Model** dalam portal, bukan pelajaran ini sahaja.
- **Keselamatan.** Jangan sekali-kali meletakkan kunci atau token dalam halaman web atau aplikasi mudah alih. Klien Python log masuk menggunakan
  identiti Microsoft Entra ID anda. Aplikasi pelayar sepatutnya mendapatkan kelayakan jangka pendek daripada **bahagian belakang
  anda sendiri**, yang memegang identiti dan peranan Foundry User. Jangan log audio penuh atau transkrip:
  suara boleh mengenal pasti seseorang, sebab itulah `.gitignore` mengecualikan `*.wav`.
- **Perlindungan.** Nyatakan dalam arahan anda bahawa ejen tidak boleh meminta kata laluan atau token, seperti yang dilakukan oleh arahan
  dalam pelajaran ini, dan tambahkan dasar keselamatan kandungan seperti dalam [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).

## 8. Pembersihan

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Tambahkan `--force` kerana ejen dengan sesi aktif atau terkini tidak akan dipadamkan jika tidak. Padamkan fail tempatan
`reply.wav` tersebut. Jika `azd` mencipta projek khusus untuk anda, `azd down` akan mengalih keluar **seluruh kumpulan
sumber**: jangan sekali-kali jalankannya pada projek yang dikongsi.

## Penyelesaian masalah

| Gejala | Punca | Penyelesaian |
|---|---|---|
| `azd ai agent invoke` menyatakan bahawa ia tidak dapat memulakan perbualan suara | Ejen suara bukan ejen teks | Gunakan `voice_client.py` atau taman permainan |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Pemboleh ubah tiada | Tetapkannya kepada titik akhir projek (dengan `/api/projects/<project>`) |
| `Could not get an access token` | Belum log masuk | Jalankan `az login` |
| `403` atau ralat kebenaran semasa menyambung | Peranan tiada | Minta **Foundry User** pada projek |
| Model atau suara ditolak semasa penggunaan | Tidak tersedia di rantau anda | Pilih model atau suara lain pada halaman **Model** dalam portal, atau rantau lain |
| `needs 24 kHz, 16-bit, mono PCM` | Format WAV salah | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Ejen selesai tanpa audio | Modaliti output audio dialih keluar | Kekalkan `outputModalities` sebagai lalai atau sertakan `audio` |
| Tiada transkrip tentang apa yang anda katakan | Transkripsi dilumpuhkan | Tetapkan `audio.input.transcription.model` kepada `azure-speech` |
| Ejen terus menjawab dirinya sendiri | Pembesar suara menyalurkan audio ke mikrofon | Pakai set kepala |
| `Timed out waiting for the agent` | Alat atau kapasiti perlahan | Tingkatkan `--timeout`, semak alat |

## Perkara yang disahkan

Disemak secara langsung, dengan `azure-ai-projects` 2.11.0 dan model terurus `gpt-realtime-2.1` (tiada model
penggunaan model yang anda gunakan sendiri diperlukan):

- **`azd ai agent init`** dengan `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  menghasilkan bentuk manifes yang digunakan di sini (`modelType: managed`, `model.id`, peringkat teratas `voice`). Ia menulis
  titik akhir projek sebenar anda ke dalam fail yang dijana `azure.yaml`, jadi jangan komitkan fail itu.
- **`azd deploy`** menerima manifes dan mencapai "Deploying voice agent", tetapi pada mesin ujian ia
  gagal tiga kali dengan `AzureDeveloperCLICredential: exit status 1`: permintaan `az` token yang perlahan melebihi
  had masa log masuk azd yang singkat. Sebaliknya, kami mencipta versi ejen yang sama menggunakan SDK Python
  (`agents.create_version` dengan model, arahan, sapaan dan alat yang sama). Jika anda melihat ralat ini,
  panaskan dahulu dengan `az account get-access-token`, kemudian cuba lagi. Kursus ini tidak mengesahkan penggunaan azd yang berjaya.
- **`--text "What should I do on day two?"`**: sapaan diterima sebagai audio (kira-kira 9 s), ejen memanggil
  `get_onboarding_checklist` dengan `{"day": 2}`, membacakan semula tiga item itu dan menstrimkan kira-kira 14 s audio
  berserta transkrip. Masa sehingga audio pertama ialah 0.78 s, termasuk panggilan alat. Kira-kira 120 peristiwa, terutamanya
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` dan `response.output_item.added`. Perkhidmatan melaporkan kira-kira
  0.013 USD untuk giliran itu (sebagai anggaran).
- **`--wav`** dengan fail mono 24 kHz yang distrim dalam masa nyata: ejen menjawab dan memanggil alat
  (audio pertama pada 1.5 s), tetapi klien mencetak `Heard: (nothing)`, jadi tiada transkrip input diterima dalam
  percubaan itu. Anggap transkrip pertuturan anda sendiri sebagai belum disahkan.
- Pembersihan: ejen dipadamkan dengan force, dan penyenaraian selepas itu menunjukkan tiada ejen yang tinggal.

## Sumber

- [Panduan mula pantas: Cipta ejen gesaan berasaskan suara](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurasikan ejen suara](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Ejen dalam Microsoft Foundry (ejen suara, ciri GA dan pratonton)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Gunakan ejen suara yang dihoskan](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Harga untuk ejen berasaskan suara](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Rantau dan had yang disokong](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Jadual persaraan model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Langkah seterusnya

- Kembali ke [Pelajaran 2: bina ejen](../lesson-2-agent-development/README.md).
- Seterusnya, [Pelajaran 12: pantau ejen dalam persekitaran pengeluaran](../lesson-12-production-monitoring/README.md). Carta suara
  seperti kependaman sambungan memerlukan Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->