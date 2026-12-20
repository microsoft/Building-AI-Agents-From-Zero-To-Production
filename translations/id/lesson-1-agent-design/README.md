# Pelajaran 1: Desain Agen AI

Dalam pelajaran ini, Anda akan merancang asisten untuk minggu pertama seorang pengembang di tempat kerja. Anda akan memilih jenis agen, menentukan siapa yang mengendalikan perutean antarspecialis, dan mencocokkan setiap tugas orientasi dengan alat serta data yang dibutuhkan.

> **Sebelum memulai kursus.** Pelajaran pertama ini bersifat konseptual — tidak ada kode yang perlu dijalankan.
> Mulai [Pelajaran 2](../lesson-2-agent-development/README.md) dan seterusnya, Anda memerlukan: **langganan
> Azure** dengan akses ke **Microsoft Foundry**, sebuah **`gpt-5.1` model yang telah di-deploy**
> (`gpt-5-codex` untuk tugas pengodean), **Python 3.12+**, dan **Azure CLI**
> (`az login`). Lihat [Yang Anda Butuhkan](../README.md#what-you-need) di README kursus untuk daftar lengkap
> beserta tautannya.

## Apa Itu Agen AI?

![Apa Itu Agen AI?](../../../translated_images/id/what-are-ai-agents.47a544a1d03481ab.webp)

Agen menggunakan model dan instruksi untuk memutuskan cara melaksanakan suatu tugas. Misalnya, ketika karyawan baru bertanya “Siapa yang mengelola tim saya?”, agen karyawan harus mencari jawabannya, bukan menebak.

- **Model dan instruksi:** Model menafsirkan permintaan; instruksinya menjelaskan tugas model dan kapan harus memeriksa direktori.
- **Alat:** Alat memungkinkan agen melakukan sesuatu di luar model, seperti mencari dalam file atau meminta daftar issue terbuka dari API.
- **Status percakapan:** Status membawa konteks dari satu giliran ke giliran berikutnya. Mengingat sesuatu di antara percakapan yang terpisah memerlukan rancangan penyimpanan dan pengambilan yang eksplisit; hal itu tidak terjadi secara otomatis.

## Memilih jenis agen

Sebelum memilih alat, tentukan seberapa besar kendali yang perlu Anda pegang atas agen. Microsoft menjelaskan
jenis agen dalam masing-masing platform, sehingga prompt agent Foundry dan declarative agent Microsoft 365
bukanlah nama yang dapat dipertukarkan. Mulailah dengan pertanyaan produksi ini: **siapa yang mengendalikan orkestrasi
dan runtime — Microsoft atau Anda?** Orkestrasi adalah logika yang memilih panggilan model,
alat, spesialis, atau langkah persetujuan berikutnya. Hosting terkelola tidak selalu berarti Microsoft mengendalikan
logika tersebut: hosted agent menjalankan kode Anda pada infrastruktur yang dikelola Foundry.

### Mulailah dengan platform dan batas kendali

Gunakan ikhtisar ini untuk mencocokkan tingkat kendali dengan skenario orientasi Anda, alih-alih
memilih opsi yang paling fleksibel secara otomatis.

| Platform dan opsi | Yang Anda sediakan | Siapa yang mengendalikan orkestrasi dan eksekusi? | Pilih jika |
|---|---|---|---|
| **Foundry Agent Service: prompt agent** | Model, instruksi, dan alat yang didukung, disimpan sebagai konfigurasi berversi | Foundry menjalankan agen dan mengoordinasikan model serta alatnya; Anda memanggilnya melalui Responses API | Instruksi dan alat yang didukung mencakup tugas tersebut, tanpa kode runtime kustom |
| **Foundry Agent Service: prompt agent berbasis suara** | Konfigurasi agen suara | Foundry mengelola orkestrasi; klien terhubung melalui Voice Live | Anda memerlukan interaksi suara secara real-time tanpa menghosting orkestrasi suara |
| **Foundry Agent Service: hosted agent** | Kode dan framework Anda, dikemas sebagai container | Anda mengendalikan logika aplikasi; Foundry menyediakan endpoint, identitas, penskalaan, sesi, dan observabilitas | Anda memerlukan orkestrasi kustom, middleware, status, percabangan, persetujuan manusia, atau alur multiagen |
| **Microsoft 365 Copilot: declarative agent** | Instruksi, pengetahuan, dan tindakan | Copilot menyediakan orkestrator dan modelnya sendiri, tanpa hosting engine tambahan | Anda ingin memperluas Copilot dalam orkestrasi dan kontrol Microsoft 365 yang sudah ada |
| **Microsoft 365 Copilot: custom engine agent** | Model dan orkestrasi Anda | Anda mengendalikan engine dan mengatur hosting di luar Microsoft 365 | Anda memerlukan alur kerja yang kompleks atau otonom, atau kolaborasi antaragen |

Kursus ini menggunakan **Microsoft Foundry**. Hosted agent dapat menggunakan Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK, atau framework lain; container adalah batas deployment,
bukan persyaratan untuk menggunakan pustaka orkestrasi tertentu. Ketahanan untuk hosted agent yang
berjalan lama tersedia secara umum pada **28 Oktober 2026**. Ketersediaan tersebut tidak otomatis membuat setiap
aplikasi tangguh: tetap sertakan pemulihan dan penanganan tindakan duplikat dalam desain Anda.

Memanggil **Responses API secara langsung** adalah pilihan lain ketika aplikasi Anda mengendalikan
definisi agen dan tidak memerlukan resource agen yang tersimpan. Jangan samakan pola itu dengan deployment
prompt agent berversi atau aplikasi yang dihosting. Foundry declarative workflows (pratinjau) dihentikan
pada **1 Desember 2026**; untuk alur kerja kustom baru, gunakan orkestrasi berbasis kode dengan Microsoft
Agent Framework dalam hosted agent.

### Pertimbangkan Microsoft Copilot harness sebagai pilihan runtime

Microsoft Copilot harness **yang dikelola Microsoft** menyediakan loop agen. Harness ini memilih langkah seiring
berjalannya pekerjaan, memanggil alat, menerapkan skill yang dapat digunakan kembali, bekerja dengan file dalam sandbox, dan
mendelegasikan pekerjaan yang cakupannya terbatas kepada subagen bawaan. Ini bukan jenis agen Foundry keempat.

Di Foundry, harness memasuki **pratinjau publik pada 28 Oktober 2026**. Pilih harness untuk
**prompt agent** yang membutuhkan pekerjaan multilangkah dengan alat, skill, file, atau perintah tanpa mengharuskan
tim Anda mengoperasikan loop tersebut. Resource tetap berupa prompt agent, yang dipanggil melalui endpoint
Responses API khusus agen. Kemampuannya mencakup alat sistem file, shell, web-fetch, dan subagen,
skill yang dikemas dalam folder `SKILL.md` , serta alat MCP yang kompatibel. Setiap percakapan memiliki
ruang kerja tersendiri dalam sandbox.

> **Poin penting:** Di Foundry, pilih Microsoft Copilot harness **(pratinjau)** hanya saat
> membuat agen; mengubah agen yang sudah ada tidak didukung. Penggunaan model sendiri juga tidak
> didukung pada runtime ini. Microsoft tidak merekomendasikan pratinjau untuk beban kerja produksi.

Bandingkan kedua runtime dalam [lab agen tersimpan](../lesson-2-agent-development/saved-agents/README.md):
pertama minta prompt agent default membuat daftar periksa, lalu minta harness menyimpannya dan membacanya pada giliran berikutnya.

Copilot Studio juga menawarkan Microsoft Copilot harness selain harness standarnya.
Pembuatan dengan bahasa alami **(pratinjau)** menggantikan pembuatan topik secara eksplisit; skill menggantikan
alat prompt, dan hook menggantikan topik untuk perilaku siklus hidup. Harness ini mencakup Code
Interpreter bawaan dan memori **(pratinjau)**, dengan penagihan berbasis penggunaan dalam **Copilot Credits**.
Peningkatan Studio **(pratinjau)** dapat membuat agen harness baru dari agen standar; jangan
berasumsi bahwa batasan pemilihan di Foundry berlaku sama di semua platform.

### Pisahkan keputusan produksi

Pilih loop yang dikelola Microsoft jika perilaku yang didukung sudah memadai. Pilih hosted agent
jika Anda perlu mengendalikan framework, orkestrasi, middleware, dependensi, atau model proses.
Dalam kedua kasus, tinjau identitas, izin alat, batas persetujuan, pelacakan, dan biaya sebelum
deployment. Runtime terkelola tidak menghilangkan tanggung jawab atas tindakan alat Anda.

Bagi pengguna Microsoft 365, declarative agent mewarisi kontrol keamanan, kepatuhan, dan
Responsible AI Microsoft 365. Custom engine agent memberi Anda kendali, tetapi tanggung jawab keamanan
dan kepatuhan engine tetap berada pada Anda. Agen Foundry juga dapat dipublikasikan ke Microsoft
Teams dan Microsoft 365 Copilot: tempat pengguna berinteraksi dengan agen tidak menentukan siapa yang mengendalikan engine-nya.

> **Poin penting:** Ingin Microsoft menjalankan loop pengambilan keputusan? Pilih declarative agent atau
> prompt agent Foundry; pertimbangkan Copilot harness **(pratinjau)** di Foundry hanya setelah menerima
> ketentuan pratinjaunya. Perlu mengendalikan loop tersebut? Pilih custom engine agent atau hosted agent Foundry.

### Mengapa kursus ini menggunakan hosted agent

Developer Onboarding Agent Anda mencakup tanggung jawab **Employee Search**, **Task Recommendation** dan
**Code Assistant** . Microsoft Agent Framework memungkinkan Anda mengendalikan perutean,
serah tugas, dan orkestrasi multiagen alih-alih bergantung pada loop terkelola yang tetap. **Inilah
alasan Pelajaran 4 men-deploy hosted agent.** Deployment tersebut sengaja dimulai dengan satu
agen yang menggunakan alat untuk pencarian karyawan, pembelajaran, dan pengodean, bukan alur kerja spesialis lengkap; Pelajaran 2–3
mengajarkan serah tugas, dan Pelajaran 7 menambahkan agen sejawat yang terhubung melalui jaringan. Hosted agent mempertahankan jalur menuju
orkestrasi kustom tanpa mengharuskan Anda mengelola sendiri infrastruktur hosting.

## Kasus Penggunaan Agen AI Kita

![Apa yang Akan Kita Bangun?](../../../translated_images/id/what-are-we-building.1ff3b9a752eb8570.webp)

Dalam kursus ini, kita akan membangun aplikasi Agen AI yang membantu pengembang baru menjalani orientasi di Tim Pengembangan Agen AI kita!

Sebelum melakukan pekerjaan pengembangan, langkah pertama untuk membuat aplikasi Agen AI yang sukses adalah menentukan skenario yang jelas tentang cara kita mengharapkan pengguna bekerja dengan Agen AI kita.

Untuk aplikasi ini, kita akan menggunakan skenario berikut:

**Skenario 1**:  Seorang karyawan baru bergabung dengan organisasi kita dan ingin mengetahui lebih banyak tentang timnya serta cara terhubung dengan anggota tim tersebut.

**Skenario 2:** Seorang karyawan baru ingin mengetahui tugas pertama terbaik yang dapat mulai dikerjakannya.

**Skenario 3:** Seorang karyawan baru ingin mengumpulkan sumber belajar dan contoh kode untuk membantunya mulai menyelesaikan tugas tersebut.

## Mengidentifikasi Alat dan Layanan

Setelah membuat skenario ini, langkah selanjutnya adalah memetakannya ke alat dan layanan yang dibutuhkan agen AI kita untuk menyelesaikan tugas-tugas tersebut.

Proses ini termasuk dalam kategori rekayasa konteks karena kita akan berfokus pada memastikan Agen AI kita memiliki konteks yang tepat pada waktu yang tepat untuk menyelesaikan tugas.

Mari kita bahas setiap skenario dan terapkan desain agen yang baik dengan mencantumkan tugas, alat, dan hasil yang diinginkan untuk setiap agen.

![Desain Agen](../../../translated_images/id/agent-design.07edb7ae37f47803.webp)

### Skenario 1 - Employee Search Agent

**Tugas** - Menjawab pertanyaan tentang karyawan dalam organisasi, seperti tanggal bergabung, tim saat ini, lokasi, dan jabatan terakhir.

**Alat** - Penyimpanan data daftar karyawan saat ini dan bagan organisasi

**Hasil** - Mampu mengambil informasi dari penyimpanan data untuk menjawab pertanyaan umum tentang organisasi dan pertanyaan spesifik tentang karyawan.

### Skenario 2 - Task Recommendation Agent

**Tugas** - Berdasarkan pengalaman pengembangan karyawan baru, menentukan 1–3 issue yang dapat dikerjakannya.

**Alat** - GitHub MCP Server untuk mendapatkan issue terbuka dan membangun profil pengembang

**Hasil** - Mencocokkan commit terbaru pengembang yang terlihat dengan issue terbuka dalam repositori yang ditentukan. Jika riwayat yang tersedia terlalu singkat untuk membuat rekomendasi, jelaskan informasi yang kurang.

### Skenario 3 - Code Assistant Agent

**Tugas** - Berdasarkan issue terbuka yang direkomendasikan oleh agen "Task Recommendation", meneliti dan menyediakan sumber daya serta menghasilkan cuplikan kode untuk membantu karyawan.

**Alat** - Microsoft Learn MCP untuk menemukan sumber daya; model pengodean untuk menghasilkan cuplikan kode kustom.

**Hasil** - Jika Anda meminta bantuan pengodean tambahan, alur kerja menggunakan Microsoft Learn MCP untuk
menemukan sumber daya, lalu menyerahkan tugas kepada Coding Agent untuk menghasilkan cuplikan beserta penjelasannya.
Contoh pengodean yang disertakan menghasilkan kode dengan model; contoh tersebut tidak menjalankan kode itu di Code
Interpreter.

## Merancang Arsitektur Aplikasi Agen Kita

Setelah mendefinisikan setiap agen, mari buat diagram arsitektur yang membantu kita memahami cara setiap agen bekerja bersama dan secara terpisah sesuai dengan tugasnya:

![Arsitektur Agen](../../../translated_images/id/agent-architecture.4fd5efa371e77a3c.webp)

Dalam Pelajaran 2, pemberi rekomendasi tugas GitHub berjalan secara terpisah. Salin issue yang direkomendasikan ke alur kerja orientasi jika Anda ingin bantuan untuk meneliti atau mengerjakannya dalam kode. Alur kerja itu sendiri merutekan tugas antara spesialis karyawan, pembelajaran, dan pengodean.

## Langkah Selanjutnya

Setelah merancang setiap agen dan sistem agen kita, mari lanjutkan ke pelajaran berikutnya untuk mengembangkan setiap agen tersebut!

## Sumber Daya

- [Ikhtisar Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agent di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Menggunakan Microsoft Copilot harness dengan prompt agent (pratinjau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman Microsoft Copilot harness dan ketahanan hosted agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agen yang didukung Microsoft Copilot harness di Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Membandingkan declarative agent dan custom engine agent untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Penghentian dan migrasi Foundry declarative workflow](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Ketahanan untuk hosted agent yang berjalan lama](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Selanjutnya:** [Pelajaran 2 — Pengembangan Agen](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->