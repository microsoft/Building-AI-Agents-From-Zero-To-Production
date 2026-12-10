# Pelajaran 1: Desain Agen AI

Selamat datang di pelajaran pertama Kursus "Membangun Agen AI dari Nol hingga Produksi"!

Dalam pelajaran ini, kita akan membahas:

- Mendefinisikan Agen AI
  
- Membahas aplikasi Agen AI yang sedang kita bangun  

- Mengidentifikasi alat dan layanan yang diperlukan untuk setiap agen
  
- Merancang arsitektur aplikasi agen kita
  
Mari kita mulai dengan mendefinisikan apa itu agen dan mengapa kita menggunakannya dalam aplikasi.

> **Sebelum memulai kursus.** Pelajaran pertama ini bersifat konseptual — tidak ada kode yang perlu dijalankan.
> Mulai [Pelajaran 2](../lesson-2-agent-development/README.md) dan seterusnya, Anda akan memerlukan: langganan **Azure
> dengan akses ke** Microsoft Foundry **model seri**, GPT-5 **yang telah di-deploy** (sebagai
> contoh `gpt-5.1` — hindari GPT-4o yang sudah dihentikan / GPT-4.1), **Python 3.12+**, serta **Azure CLI**
> (`az login`). Lihat [Yang Anda Butuhkan](../README.md#what-you-need) di README kursus untuk melihat
> daftar lengkap dan tautannya.

## Apa Itu Agen AI?

![Apa Itu Agen AI?](../../../translated_images/id/what-are-ai-agents.47a544a1d03481ab.webp)

Jika ini pertama kalinya Anda mempelajari cara membangun Agen AI, mungkin Anda bertanya-tanya bagaimana sebenarnya mendefinisikan Agen AI.

Cara sederhana untuk mendefinisikan Agen AI adalah berdasarkan komponen-komponen penyusunnya:

**Model Bahasa Besar** - LLM akan mendukung kemampuan untuk memproses bahasa alami dari pengguna guna memahami tugas yang ingin mereka selesaikan, sekaligus memahami deskripsi alat yang tersedia untuk menyelesaikan tugas tersebut.

**Alat** - Alat ini dapat berupa fungsi, API, penyimpanan data, dan layanan lainnya yang dapat dipilih LLM untuk menyelesaikan tugas yang diminta pengguna.

**Memori** - Inilah cara kita menyimpan interaksi jangka pendek maupun jangka panjang antara Agen AI dan pengguna. Menyimpan dan mengambil informasi ini penting untuk melakukan perbaikan serta mengingat preferensi pengguna dari waktu ke waktu.

## Kasus Penggunaan Agen AI Kita

![Apa yang Akan Kita Bangun?](../../../translated_images/id/what-are-we-building.1ff3b9a752eb8570.webp)

Dalam kursus ini, kita akan membangun aplikasi Agen AI yang membantu para pengembang baru bergabung dengan Tim Pengembangan Agen AI kita!

Sebelum mulai mengembangkan apa pun, langkah pertama untuk membuat aplikasi Agen AI yang sukses adalah menentukan skenario yang jelas tentang cara pengguna diharapkan berinteraksi dengan Agen AI kita.

Untuk aplikasi ini, kita akan menggunakan skenario berikut:

**Skenario 1**:  Seorang karyawan baru bergabung dengan organisasi kita dan ingin mengetahui lebih banyak tentang tim yang mereka masuki serta cara menghubungi mereka.

**Skenario 2:** Seorang karyawan baru ingin mengetahui tugas pertama terbaik yang bisa mulai mereka kerjakan.

**Skenario 3:** Seorang karyawan baru ingin mengumpulkan sumber belajar dan contoh kode untuk membantu mereka mulai mengerjakan tugas tersebut.

## Mengidentifikasi Alat dan Layanan

Setelah skenario ini dibuat, langkah berikutnya adalah memetakannya ke alat dan layanan yang diperlukan agen AI kita untuk menyelesaikan tugas-tugas tersebut.

Proses ini termasuk dalam kategori Rekayasa Konteks, karena kita akan berfokus untuk memastikan Agen AI kita memiliki konteks yang tepat pada waktu yang tepat agar dapat menyelesaikan tugas.

Mari kita bahas setiap skenario satu per satu dan menerapkan desain agen yang baik dengan mencantumkan tugas, alat, dan hasil yang diinginkan untuk setiap agen.

![Desain Agen](../../../translated_images/id/agent-design.07edb7ae37f47803.webp)

### Skenario 1 - Agen Pencarian Karyawan

**Tugas** - Menjawab pertanyaan tentang karyawan di organisasi, seperti tanggal bergabung, tim saat ini, lokasi, dan jabatan terakhir.

**Alat** - Penyimpanan data berisi daftar karyawan terkini dan bagan organisasi

**Hasil** - Mampu mengambil informasi dari penyimpanan data untuk menjawab pertanyaan umum tentang organisasi dan pertanyaan khusus tentang karyawan.

### Skenario 2 - Agen Rekomendasi Tugas

**Tugas** - Berdasarkan pengalaman pengembangan karyawan baru, menentukan 1–3 isu yang dapat dikerjakan oleh karyawan tersebut.

**Alat** - Server GitHub MCP untuk mendapatkan isu terbuka dan menyusun profil pengembang

**Hasil** - Mampu membaca 5 commit terakhir dari profil GitHub dan isu terbuka pada proyek GitHub, lalu memberikan rekomendasi berdasarkan kecocokan

### Skenario 3 - Agen Asisten Kode

**Tugas** - Berdasarkan Isu Terbuka yang direkomendasikan oleh Agen "Rekomendasi Tugas", melakukan riset, menyediakan sumber daya, dan membuat cuplikan kode untuk membantu karyawan.

**Alat** - Microsoft Learn MCP untuk menemukan sumber daya dan Code Interpreter untuk membuat cuplikan kode khusus.

**Hasil** - Jika pengguna meminta bantuan tambahan, alur kerja harus menggunakan Learn MCP Server untuk menyediakan tautan dan cuplikan sumber daya, lalu menyerahkannya kepada agen Code Interpreter untuk membuat cuplikan kode singkat beserta penjelasannya.

## Merancang Arsitektur Aplikasi Agen Kita

Setelah menentukan setiap agen, mari kita buat diagram arsitektur untuk membantu memahami cara setiap agen bekerja bersama maupun secara terpisah, bergantung pada tugasnya:

![Arsitektur Agen](../../../translated_images/id/agent-architecture.4fd5efa371e77a3c.webp)

## Langkah Berikutnya

Setelah merancang setiap agen dan sistem agentik kita, mari lanjutkan ke pelajaran berikutnya, tempat kita akan mengembangkan setiap agen ini!

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->