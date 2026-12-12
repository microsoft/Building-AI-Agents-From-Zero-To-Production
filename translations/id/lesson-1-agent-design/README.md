# Pelajaran 1: Desain Agen AI

Dalam pelajaran ini, Anda akan merancang asisten untuk minggu pertama seorang pengembang di tempat kerja. Anda akan memilih jenis agen, menentukan siapa yang bertanggung jawab atas perutean antarspesialis, dan mencocokkan setiap tugas orientasi dengan alat dan data yang dibutuhkannya.

> **Sebelum memulai kursus.** Pelajaran pertama ini bersifat konseptual — tidak ada kode yang perlu dijalankan.
> Mulai [Pelajaran 2](../lesson-2-agent-development/README.md) dan seterusnya, Anda akan memerlukan: langganan **Azure
> yang** memiliki akses ke **Microsoft Foundry**, serta **`gpt-5.1` model**
> (`gpt-5-codex` yang telah diterapkan untuk tugas pemrograman), **Python 3.12+**, dan **Azure CLI**
> (`az login`). Lihat [Yang Anda Perlukan](../README.md#what-you-need) di README kursus untuk daftar lengkap dan tautannya.
> daftar lengkap dan tautan.

## Apa Itu Agen AI?

![Apa Itu Agen AI?](../../../translated_images/id/what-are-ai-agents.47a544a1d03481ab.webp)

Agen menggunakan model dan instruksi untuk menentukan cara menjalankan suatu tugas. Misalnya, ketika pegawai baru bertanya, “Siapa manajer tim saya?”, agen pegawai seharusnya mencari jawabannya, bukan menebak.

- **Model dan instruksi:** Model menafsirkan permintaan; instruksinya menjelaskan tugas agen dan kapan harus memeriksa direktori.
- **Alat:** Alat memungkinkan agen melakukan sesuatu di luar model, seperti mencari berkas atau meminta API untuk melihat isu yang masih terbuka.
- **Status percakapan:** Status menyimpan konteks antar giliran percakapan. Mengingat sesuatu di antara percakapan yang terpisah memerlukan rancangan penyimpanan dan pengambilan data yang eksplisit; hal itu tidak terjadi secara otomatis.

## Memilih jenis agen

Sebelum memilih alat, tentukan seberapa banyak bagian agen yang perlu Anda kelola. Microsoft menjelaskan jenis-jenis agen
di setiap platform, jadi agen prompt Foundry dan agen deklaratif Microsoft 365
bukan istilah yang dapat dipertukarkan. Mulailah dengan pertanyaan produksi ini: **siapa yang bertanggung jawab atas orkestrasi
dan runtime — Microsoft atau Anda?** Orkestrasi adalah logika yang menentukan pemanggilan model,
alat, spesialis, atau langkah persetujuan berikutnya. Hosting terkelola tidak selalu berarti Microsoft yang memiliki
logika tersebut: agen yang dihosting menjalankan kode Anda pada infrastruktur yang dikelola Foundry.

### Mulailah dengan platform dan batas tanggung jawab

Gunakan ikhtisar ini untuk mencocokkan tingkat kendali dengan skenario orientasi Anda, alih-alih
secara otomatis memilih opsi yang paling fleksibel.

| Platform dan opsi | Yang Anda sediakan | Siapa yang bertanggung jawab atas orkestrasi dan eksekusi? | Pilih opsi ini ketika |
|---|---|---|---|
| **Foundry Agent Service: agen prompt** | Model, instruksi, dan alat yang didukung, disimpan sebagai konfigurasi berversi | Foundry menjalankan agen dan mengoordinasikan model serta alatnya; Anda memanggilnya melalui Responses API | Instruksi dan alat yang didukung sudah mencakup tugas, tanpa kode runtime khusus |
| **Foundry Agent Service: agen prompt berbasis suara** | Konfigurasi agen suara | Foundry mengelola orkestrasi; klien terhubung melalui Voice Live | Anda memerlukan interaksi lisan waktu nyata tanpa menghosting orkestrasi suara |
| **Foundry Agent Service: agen yang dihosting** | Kode dan framework Anda, dikemas sebagai kontainer | Anda memiliki logika aplikasi; Foundry menyediakan endpoint, identitas, penskalaan, sesi, dan observabilitas | Anda memerlukan orkestrasi, middleware, status, percabangan, persetujuan manusia, atau alur multiagen khusus |
| **Microsoft 365 Copilot: agen deklaratif** | Instruksi, pengetahuan, dan tindakan | Copilot menyediakan orkestrator dan modelnya, tanpa hosting mesin tambahan | Anda ingin memperluas Copilot dengan orkestrasi dan kontrol Microsoft 365 yang sudah ada |
| **Microsoft 365 Copilot: agen mesin kustom** | Model dan orkestrasi Anda | Anda memiliki mesin dan mengatur hosting di luar Microsoft 365 | Anda memerlukan alur kerja yang kompleks atau otonom, atau kolaborasi ant agen |

Kursus ini menggunakan **Microsoft Foundry**. Agen yang dihosting dapat menggunakan Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK, atau framework lain; kontainer adalah batas penerapannya,
bukan kewajiban untuk menggunakan pustaka orkestrasi tertentu. Ketahanan untuk agen yang dihosting dan berjalan lama
tersedia secara umum sejak **28 Oktober 2026**. Ketersediaan tersebut tidak otomatis membuat setiap
aplikasi tangguh: sertakan pemulihan dan penanganan tindakan duplikat dalam rancangan Anda.

Memanggil **Responses API secara langsung** adalah opsi lain jika aplikasi Anda memiliki definisinya sendiri
dan tidak memerlukan sumber daya agen tersimpan. Jangan samakan pola ini dengan menerapkan agen prompt
berversi atau aplikasi yang dihosting. Alur kerja deklaratif Foundry (pratinjau) dihentikan
pada **1 Desember 2026**; untuk alur kerja kustom baru, gunakan orkestrasi berbasis kode dengan Microsoft
Agent Framework dalam agen yang dihosting.

### Anggap harness Microsoft Copilot sebagai pilihan runtime

Harness **Microsoft Copilot** menyediakan perulangan agen yang dikelola Microsoft. Harness ini memilih langkah saat
pekerjaan berlangsung, memanggil alat, menerapkan keterampilan yang dapat digunakan kembali, bekerja dengan berkas di sandbox, dan
mendelegasikan pekerjaan terbatas kepada subagen bawaan. Ini bukan jenis agen Foundry keempat.

Di Foundry, harness ini memasuki **pratinjau publik pada 28 Oktober 2026**. Pilih harness ini untuk
**agen prompt** yang memerlukan pekerjaan bertahap dengan alat, keterampilan, berkas, atau perintah tanpa mengharuskan
tim Anda mengoperasikan perulangannya. Sumber dayanya tetap merupakan agen prompt yang dipanggil melalui endpoint
Responses API khusus agennya. Kemampuannya mencakup alat sistem berkas, shell, pengambilan web, dan subagen;
keterampilan yang dikemas dalam `SKILL.md` folder; serta alat MCP yang kompatibel. Setiap percakapan memiliki
ruang kerja terpisah yang terisolasi dalam sandbox.

> **Poin penting:** Di Foundry, pilih harness Microsoft Copilot **(pratinjau)** hanya saat
> membuat agen; agen yang sudah ada tidak dapat dialihkan. Penggunaan model Anda sendiri tidak
> didukung dengan runtime ini. Microsoft tidak merekomendasikan pratinjau ini untuk beban kerja produksi.

Bandingkan kedua runtime di [lab agen tersimpan](../lesson-2-agent-development/saved-agents/README.md):
pertama-tama minta agen prompt default membuat daftar periksa, lalu minta harness menyimpannya dan membacanya pada giliran berikutnya.

Copilot Studio juga menawarkan harness Microsoft Copilot selain harness standarnya.
Penulisan dengan bahasa alami **(pratinjau)** menggantikan penulisan topik eksplisit; keterampilan menggantikan
alat prompt, dan hook menggantikan topik untuk perilaku siklus hidup. Fitur ini menyertakan Code
Interpreter dan memori **(pratinjau)**, dengan penagihan berdasarkan penggunaan dalam **Copilot Credits**.
Pratinjau peningkatan **(pratinjau)** Studio dapat membuat agen harness baru dari agen standar; jangan
menganggap batasan pemilihan Foundry berlaku sama di semua platform.

### Pisahkan keputusan produksi

Pilih perulangan yang dikelola Microsoft jika perilaku yang didukung sudah memadai. Pilih agen yang dihosting
jika Anda perlu mengelola framework, orkestrasi, middleware, dependensi, atau model prosesnya.
Dalam kedua kasus, tinjau identitas, izin alat, batas persetujuan, pelacakan, dan biaya sebelum
penerapan. Runtime terkelola tidak menghapus tanggung jawab Anda atas tindakan yang dilakukan alat.

Bagi pengguna Microsoft 365, agen deklaratif mewarisi kontrol keamanan, kepatuhan, dan
AI yang Bertanggung Jawab Microsoft 365. Agen mesin kustom memberi Anda kendali, tetapi tanggung jawab keamanan
dan kepatuhan mesin Anda tetap berada pada Anda. Agen Foundry juga dapat diterbitkan ke Microsoft
Teams dan Microsoft 365 Copilot: tempat pengguna berinteraksi dengan agen tidak menentukan siapa yang memiliki mesinnya.

> **Poin penting:** Ingin Microsoft menjalankan perulangan pengambilan keputusan? Pilih agen deklaratif atau agen
> prompt Foundry; pertimbangkan harness Copilot **(pratinjau)** di Foundry hanya setelah menyetujui ketentuan
> pratinjaunya. Perlu mengelola perulangan tersebut sendiri? Pilih agen mesin kustom atau agen Foundry yang dihosting.

### Alasan kursus ini menggunakan agen yang dihosting

Agen Orientasi Pengembang Anda mencakup tanggung jawab **Pencarian Pegawai**, **Rekomendasi Tugas** dan
**Asisten Kode** . Microsoft Agent Framework memungkinkan Anda mengelola perutean,
serah terima, dan orkestrasi multiagen mereka, alih-alih bergantung pada perulangan terkelola yang tetap. **Inilah
alasan Pelajaran 4 menerapkan agen yang dihosting.** Penerapan tersebut sengaja dimulai dengan satu agen yang menggunakan alat untuk menangani pencarian pegawai, pembelajaran, dan pemrograman, bukan alur kerja spesialis yang lengkap; Pelajaran 2–3
mengajarkan serah terima, dan Pelajaran 7 menambahkan rekan yang terhubung melalui jaringan. Agen yang dihosting mempertahankan jalur menuju orkestrasi
kustom tanpa mengharuskan Anda mengelola sendiri infrastruktur hosting.
sendiri.

## Kasus Penggunaan Agen AI Kita

![Apa yang Akan Kita Bangun?](../../../translated_images/id/what-are-we-building.1ff3b9a752eb8570.webp)

Dalam kursus ini, kita akan membangun aplikasi Agen AI yang membantu pengembang baru menjalani orientasi di Tim Pengembangan Agen AI kita!

Sebelum melakukan pekerjaan pengembangan, langkah pertama untuk membuat aplikasi Agen AI yang sukses adalah menetapkan skenario yang jelas tentang cara kita mengharapkan pengguna berinteraksi dengan Agen AI.

Untuk aplikasi ini, kita akan menggunakan skenario berikut:

**Skenario 1**:  Seorang pegawai baru bergabung dengan organisasi kita dan ingin mengetahui lebih banyak tentang tim yang diikutinya serta cara menghubungi mereka.

**Skenario 2:** Seorang pegawai baru ingin mengetahui tugas awal terbaik yang dapat mulai dikerjakannya.

**Skenario 3:** Seorang pegawai baru ingin mengumpulkan sumber belajar dan contoh kode untuk membantu mereka mulai menyelesaikan tugas ini.

## Mengidentifikasi Alat dan Layanan

Setelah membuat skenario ini, langkah berikutnya adalah memetakannya ke alat dan layanan yang diperlukan agen AI kita untuk menyelesaikan tugas-tugas tersebut.

Proses ini termasuk dalam kategori Rekayasa Konteks karena kita akan berfokus memastikan Agen AI memiliki konteks yang tepat pada waktu yang tepat untuk menyelesaikan tugas.

Mari kita bahas satu per satu setiap skenario dan menerapkan desain agen yang baik dengan mencantumkan tugas, alat, dan hasil yang diinginkan untuk setiap agen.

![Desain Agen](../../../translated_images/id/agent-design.07edb7ae37f47803.webp)

### Skenario 1 - Agen Pencarian Pegawai

**Tugas** -   Menjawab pertanyaan tentang pegawai dalam organisasi, seperti tanggal bergabung, tim saat ini, lokasi, dan jabatan terakhir.

**Alat** - Penyimpanan data daftar pegawai terkini dan bagan organisasi

**Hasil** - Mampu mengambil informasi dari penyimpanan data untuk menjawab pertanyaan umum tentang organisasi dan pertanyaan khusus tentang pegawai.

### Skenario 2 - Agen Rekomendasi Tugas

**Tugas** - Berdasarkan pengalaman pengembangan pegawai baru, menyarankan 1–3 isu yang dapat dikerjakan pegawai baru tersebut.

**Alat** - GitHub MCP Server untuk mendapatkan isu yang masih terbuka dan menyusun profil pengembang

**Hasil** - Mencocokkan commit terbaru pengembang yang terlihat dengan isu terbuka di repositori yang mereka tentukan. Jika riwayat yang tersedia terlalu singkat untuk membuat rekomendasi, jelaskan informasi apa yang kurang.

### Skenario 3 - Agen Asisten Kode

**Tugas** - Berdasarkan Isu Terbuka yang direkomendasikan oleh Agen "Rekomendasi Tugas", melakukan riset, menyediakan sumber daya, dan membuat cuplikan kode untuk membantu pegawai.

**Alat** - Microsoft Learn MCP untuk menemukan sumber daya; model pemrograman untuk membuat cuplikan kode khusus.

**Hasil** - Jika Anda meminta bantuan pemrograman tambahan, alur kerja menggunakan Microsoft Learn MCP untuk
menemukan sumber daya, lalu menyerahkan tugas kepada Agen Pemrograman untuk membuat cuplikan kode beserta penjelasannya.
Contoh pemrograman yang disediakan membuat kode dengan model; kode tersebut tidak dijalankan di Code
Interpreter.

## Merancang Arsitektur Aplikasi Agen Kita

Setelah menetapkan setiap Agen, mari buat diagram arsitektur yang membantu kita memahami cara setiap agen bekerja bersama dan secara terpisah, bergantung pada tugasnya:

![Arsitektur Agen](../../../translated_images/id/agent-architecture.4fd5efa371e77a3c.webp)

Dalam Pelajaran 2, pemberi rekomendasi tugas GitHub berjalan secara terpisah. Salin isu yang direkomendasikan ke alur kerja orientasi jika Anda ingin bantuan untuk meneliti atau mengerjakannya. Alur kerja itu sendiri merutekan tugas di antara spesialis pegawai, pembelajaran, dan pemrograman.

## Langkah Berikutnya

Setelah merancang setiap agen dan sistem agen kita, mari lanjutkan ke pelajaran berikutnya, tempat kita akan mengembangkan setiap agen ini!

## Sumber Daya

- [Ikhtisar Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agen prompt di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Menggunakan harness Microsoft Copilot dengan agen prompt (pratinjau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman harness Microsoft Copilot dan ketahanan agen yang dihosting](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agen yang didukung harness Microsoft Copilot di Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Membandingkan agen deklaratif dan agen mesin kustom untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Penghentian alur kerja deklaratif Foundry dan migrasi](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Ketahanan untuk agen yang dihosting dan berjalan lama](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Berikutnya:** [Pelajaran 2 — Pengembangan Agen](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->