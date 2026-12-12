# Riwayat perubahan

Semua perubahan penting pada **Building AI Agents from Zero to Production** didokumentasikan di sini.

Format ini didasarkan pada [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Kursus ini adalah kurikulum yang terus berkembang, bukan paket perangkat lunak berversi, sehingga entri dikelompokkan
berdasarkan tanggal serangkaian perubahan dirilis, bukan berdasarkan nomor versi semantik.

## 10 Desember 2026

- Ditambahkan [Pelajaran 8: Agen Terkelola di Klaster AKS Anda Sendiri](./lesson-8-hosted-agents-on-aks/README.md)
  untuk opsi **pratinjau** bawa AKS Anda sendiri. Materi ini membahas kapan opsi ini dipilih, model operasi dan identitas bersama,
  batasan pratinjau (termasuk tidak adanya penerapan kode sumber, sehingga
  diperlukan image kontainer), jaringan dan izin, serta panduan penerapan, pemanggilan, dan pemantauan
  langkah demi langkah. Materi ini menyertakan contoh agen berbasis kontainer dengan `azure.yaml` yang menggunakan
  `agentHosting`, serta `aks_preflight.py` alat offline yang memeriksa klaster AKS berdasarkan
  persyaratan yang didokumentasikan. Skill `aks-hosted-agents` dan pengujian offline baru turut disertakan. Agen contoh
  dan image kontainernya telah dijalankan pada `gpt-5.1` penerapan langsung di luar AKS.
  Penyediaan klaster, penerapan ke AKS, dan pemantauan mengikuti Microsoft Learn dan
  contoh resmi, tetapi belum dijalankan dari awal hingga akhir karena memerlukan langganan berkemampuan pratinjau dan
  node Kata berbayar.
- Ditambahkan [lab agen prompt tersimpan dan harness Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Peserta dapat membandingkan definisi prompt berversi, harness pratinjau dengan ruang kerja file per percakapan, dan runtime Python terkelola yang sudah ada. Contoh harness mengaktifkan pembacaan file
  dan/penulisan
  tanpa mengaktifkan perintah shell, pengambilan konten web, atau subagen.
- Memperbarui contoh yang dapat dijalankan agar menggunakan komponen SDK yang kompatibel dan dipatok versinya. Memperbaiki pendaftaran DevUI,
  pengindeksan vector store, input evaluasi, penerapan terkelola, pemutaran ulang percakapan ChatKit,
  penemuan Toolbox yang terautentikasi, serta penanganan permintaan/dan respons A2A.
- Memperluas [CI kursus](./README.md#validate-the-samples) dari kompilasi byte dan tautan dokumen yang diubah
  menjadi pengujian kontrak runtime, pemeriksaan frontend, build kontainer yang menjalankan agen terkelola Pelajaran 4
  dan agen AKS Pelajaran 8, pemeriksaan definisi azd, serta semua Markdown yang dipelihara.
  Pull request dan proses mingguan tidak memerlukan kredensial Azure. Uji asap manual terpisah dapat
  menargetkan penerapan harness terkelola yang sudah ada, prompt default, atau yang dihosting. Alur kerja GitHub Actions
  diperiksa dengan actionlint, termasuk templat penerapan dan evaluasi Pelajaran 13.
  Proses pertama yang dijalankan di GitHub menemukan dua cacat yang tidak terdeteksi saat dijalankan secara lokal: lychee 0.24 mengemas ulang
  arsipnya, sehingga pemeriksa tautan beralih ke `lychee-action` 2.9.0, dan probe kontainer
  kini mengulangi percobaan pada setiap kesalahan koneksi, karena Docker di Linux mereset koneksi ke port yang dipublikasikan
  hingga server di dalam kontainer mulai menerima koneksi.
- Memperluas Dependabot di luar GitHub Actions ke tujuh set persyaratan Python yang dipatok versinya, frontend ChatKit,
  dan image dasar kontainer. Pembaruan dikelompokkan ke dalam pull request mingguan, setelah masa tunggu
  tujuh hari, agar alur kerja validasi kursus mengujinya sebelum digabungkan.
- Memutakhirkan toolchain tervalidasi ke **azd 1.40.2** dan ekstensi agen **Foundry 1.3.1**
  (sebelumnya `1.0.0-beta.22`). Pull request menguji versi yang dipatok tersebut. Proses mingguan juga menguji
  azd terbaru dan `azd ext install microsoft.foundry`yang merupakan jalur instalasi yang diajarkan
  dalam pelajaran, sehingga rilis baru dari upstream muncul di sana sebelum sampai ke peserta. Paket
  `microsoft.foundry` ini tidak menyertakan ekstensi evaluasi Beta
  (`azure.ai.evaluations`, yang digunakan oleh `azd ai eval`) atau ekstensi dataset Beta
  (`azure.ai.dataset`, yang digunakan oleh `azd ai dataset`); pelajaran yang memerlukannya memasangnya secara eksplisit.
  Pengujian instalasi bersih menunjukkan bahwa perintah pembersihan dataset di Pelajaran 9 gagal dalam pemeriksaan
  dokumentasi hingga ekstensi tersebut dipatok versinya.
- Menambahkan pengujian kontrak repositori offline (`tests/test_repository_contracts.py`). Menjalankan pemeriksaan CI
  pada manifes yang sengaja dibuat rusak menunjukkan bahwa `azd ai agent doctor --local-only` tidak
  memverifikasi keberadaan titik masuk code-deploy, sehingga pengujian memeriksa folder proyek, titik masuk, Dockerfile, dan variabel terdokumentasi pada setiap definisi azd.
  Pengujian juga gagal jika rangkaian pengujian tidak dihubungkan ke CI dan memindai sumber untuk model yang sudah dihentikan, klien lama, serta pengenal atau rahasia aktif.
  Setiap aturan dipastikan gagal saat menemukan pelanggaran yang disisipkan, tanpa mencetak nilai yang cocok.
  Setiap aturan dipastikan gagal saat menemukan pelanggaran yang disisipkan, tanpa mencetak nilai yang cocok.
- Menambahkan pemeriksaan dokumentasi, `.github/scripts/check_azd_docs.py`, yang menyelesaikan `azd` perintah dalam
  contoh Markdown dan blok GitHub Actions `run:` berdasarkan `--help`CLI yang terpasang, lalu gagal
  jika menemukan subperintah atau tanda opsi yang tidak dikenal. Pemeriksaan ini berjalan di CI menggunakan versi ekstensi yang dipatok di
  `.github/azd-extensions.txt`, dan setiap minggu menggunakan rilis terbaru, sehingga perubahan nama tanda opsi terdeteksi
  sebelum peserta menemukannya. Pengujian lokal terakhir, dalam konfigurasi azd bersih yang hanya memuat ekstensi
  yang dipatok, memeriksa 337 perintah (yang terdiri dari 64) perintah berbeda tanpa perintah usang. Probe sebelumnya
  pada dokumen dengan enam kesalahan yang disisipkan berhasil melaporkan keenamnya.
- Mendokumentasikan siklus hidup model dan menambahkan pengawasan mingguan. Microsoft Learn mencantumkan `gpt-5-codex` penghentian
  pada 17 Maret 2027 dan `gpt-5.1` pada 13 Juli 2027, sehingga README root dan `AGENTS.md` kini menyebutkannya dan
  menjelaskan cara beralih ke model yang lebih baru. `.github/scripts/check_model_lifecycle.py` membaca jadwal penghentian Learn, menemukan setiap model yang disebutkan dalam sumber, memberi peringatan 180 hari sebelum penghentian, dan
  gagal 60 hari sebelumnya. Pemeriksaan ini berjalan sesuai jadwal mingguan, bukan pada pull request. Model kursus
  itu sendiri tidak berubah dan tetap memerlukan keputusan sebelum tanggal tersebut.
  itu sendiri tidak berubah dan tetap memerlukan keputusan sebelum tanggal tersebut.
- Menjalankan Pelajaran 1–7 pada proyek Microsoft Foundry aktif (`gpt-5.1`) dan memperbaiki masalah yang ditemukan.
  Klien Pelajaran 7 kini membaca Agent Card A2A sebelum memanggil server, dan server tidak lagi
  mengulangi jawaban akhir. Uji asap langsung pertama pada agen terkelola Pelajaran 4 menjawab permintaan yang
  di luar topik, sehingga instruksi cakupannya diperketat dan seluruh rangkaian uji asap kini lulus. Satu
  contoh Pelajaran 2 yang memerlukan token GitHub pribadi tidak dijalankan, dan langkah penyimpanan bawa-sendiri
  serta host kapabilitas Pelajaran 5 tidak diuji secara langsung.
- Menambahkan [Pelajaran 9: Pengoptimal Agen](./lesson-9-agent-optimizer/README.md) (pratinjau), dengan
  loop pengoptimalan berbasis evaluasi dan peninjauan kandidat. Kandidat terbaik pada pengujian langsung meningkatkan
  skor terukur, tetapi terlalu menyesuaikan diri dengan dataset kecil, sehingga pelajaran mewajibkan evaluasi dengan data yang disisihkan sebelum digunakan.
- Menambahkan [Pelajaran 10: Rutinitas](./lesson-10-routines/README.md) (pratinjau), dengan proses agen terjadwal dan
  yang dipicu peristiwa, riwayat proses, pengelolaan siklus hidup, dan pembersihan. Rutinitas satu kali dan cron lima menit
  telah diuji langsung; jalur yang dipicu peristiwa masih didokumentasikan tetapi belum diverifikasi.
- Menambahkan [Pelajaran 11: Agen Suara](./lesson-11-voice-agents/README.md), yang mencakup jalur suara terkelola GA
  dan batasan pratinjau untuk fitur realtime, telepon, serta fitur terkait. Klien teks ketikan dan WAV
  telah diuji langsung; klien yang bersih `azd deploy` dan input mikrofon masih belum diverifikasi.
- Menambahkan [Pelajaran 12: Pemantauan Produksi](./lesson-12-production-monitoring/README.md), yang mencakup
  trace Application Insights, KQL, dan evaluasi berkelanjutan. Kueri akhir untuk proses yang difilter, volume, dan
  kesalahan dijalankan ulang secara langsung dan menghitung rentang agen sisi server satu kali.
- Menambahkan [Pelajaran 13: CI/CD untuk Agen](./lesson-13-agent-cicd/README.md), dengan templat GitHub Actions
  untuk pemeriksaan pull request offline, uji asap staging, gerbang evaluasi, promosi, dan rollback.
  Perintah dijalankan ulang pada proyek sementara; baik proses yang dihosting GitHub maupun
  `azd pipeline config` tidak dijalankan.
- Menambahkan [Pelajaran 14: Memori dan Skill](./lesson-14-memory-and-skills/README.md) (pratinjau), yang mencakup
  memori lintas percakapan, isolasi pengguna, penghapusan memori, dan skill yang dapat digunakan ulang serta berversi. Alur kerja
  SDK telah diuji langsung; `azd ai skill` operasi CLI masih belum diverifikasi.

## 2 Desember 2026

### Ditambahkan
- **Memilih jenis agen** di Pelajaran 1: prompt Foundry, prompt berbasis suara, dan agen terkelola;
  pemanggilan langsung Responses API; agen deklaratif dan mesin kustom Microsoft 365 Copilot; serta
  harness Microsoft Copilot sebagai pilihan runtime, bukan jenis agen lainnya.
- Koneksi singkat dalam Pelajaran 4–7 yang menjelaskan alasan Developer Onboarding Agent menggunakan agen
  terkelola, cara Toolbox mencakup berbagai jenis agen, dan perbedaan subagen bawaan dengan rekan A2A berjaringan.
- Perbandingan produksi, butir daftar periksa tata kelola runtime, dan latihan klasifikasi skenario
  di Pelajaran 5, serta tautan sumber terkini di setiap pelajaran.

### Diubah
- Memvalidasi pembaruan berdasarkan dokumentasi Microsoft **2 Desember 2026**. Microsoft
  Copilot harness di Foundry tetap dalam status **(pratinjau)**, dengan pemilihan yang hanya tersedia saat pembuatan, tanpa dukungan
  model bawa-sendiri dan tanpa rekomendasi untuk produksi.
- Membedakan pratinjau pemutakhiran Copilot Studio **(pratinjau)**, yang membuat agen harness baru dari agen
  standar, dengan pilihan runtime Foundry yang hanya tersedia saat pembuatan.
- Memperbaiki panduan lama: **Azure AI User → Foundry User**, gratis/pelacakan selalu aktif →
  telemetri yang dikonfigurasi secara eksplisit dengan kemungkinan biaya, migrasi yang sedang berlangsung → contoh yang sudah
  dimigrasikan, dan klaim Code Interpreter → contoh pengodean model saja yang disertakan.
- Memisahkan jaringan privat dari pilihan dasar/penyimpanan standar: jaringan virtual BYO
  mendukung keduanya. Mempertahankan perbedaan antara Hosted Agent dan Capability Host.
- Menandai cuplikan SDK Toolbox terdahulu sebagai historis atau ilustratif, lalu menautkan panduan pengelolaan terkini
  tanpa mengubah contoh kode atau dependensi yang dipatok. Memperjelas bahwa panduan migrasi
  mencatat tanda tangan SDK bulan Juli, bukan versi dependensi saat ini.
- Mengganti placeholder opsi hosting mendatang di README root dengan ringkasan jenis agen dan
  mengubah panduan penghentian GitHub Models ke bentuk lampau.
- Memperbaiki tautan sumber ChatKit dan A2A yang berpindah, menautkan dokumentasi Learn MCP alih-alih titik akhir
  programatiknya, serta menghapus entri rencana implementasi yang tidak ada dari Pelajaran 4.

### Dihentikan / Dihapus
- **Alur kerja deklaratif Foundry (pratinjau) dihentikan pada 1 Desember 2026.** Gunakan orkestrasi
  berbasis kode dengan Microsoft Agent Framework dalam agen terkelola. Ini tidak menghentikan alur kerja Agent
  Framework. Lihat [panduan migrasi layanan](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` tetap menjadi referensi SDK Juli 2026, bukan panduan perubahan layanan.

## 13 Juli 2026

### Ditambahkan
- **Kerapian repositori untuk berbagi secara publik** — diperkuat `.gitignore` dengan bagian khusus untuk
  Python / notebook / rahasia / dan sistem operasi (variasi file env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)seraya mempertahankan semua yang `*.env.example`
  dilacak. Menambahkan `CHANGELOG.md`ini, `AGENTS.md` panduan agen/kontributor dan skill kursus
  berkas.

### Diubah
- Menyiapkan repositori untuk dibagikan secara publik: menghapus pengenal pribadi dan lingkungan aktif
  (seperti nama akun, proyek, grup sumber daya, dan identitas) dari dokumentasi yang diterbitkan, serta memindahkan laporan analisis kesenjangan
  modernisasi/ke luar repositori (ringkasan untuk peserta kursus tersedia di
  changelog ini).

## [2026 Foundry modernisation]

Pembaruan teknis, terminologi, dan kurikulum menyeluruh yang menyelaraskan kursus dengan
**platform Microsoft Foundry 2026** . Lihat `MIGRATION-GUIDE.md` untuk detail migrasi pada tingkat kode.

### Ditambahkan
- **Pelajaran 5 – Agen Terkelola untuk Produksi** (`lesson-5-hosted-agents-production/`): Hosted Agent vs
  Capability Host, Cosmos DB bawa-sendiri / Storage / AI Search, memori dan persistensi thread,
  alur kerja persetujuan Hosted MCP, serta daftar periksa tata kelola.
- **Pelajaran 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definisikan alat sekali dan kelola
  secara terpusat, beserta contoh konsumsi yang dapat dijalankan (`toolbox_agent.py`) yang mengakses toolbox melalui
  satu titik akhir MCP.
- **Pelajaran 7 – Multi-Agen & A2A** (`lesson-7-multi-agent-a2a/`): tampilkan agen melalui protokol terbuka
  Agent-to-Agent (A2A) dan gunakan agen jarak jauh sebagai rekan (`a2a_server.py`) melalui protokol tersebut
  (`a2a_client.py`). Divalidasi langsung dari awal hingga akhir.
- **Agen Rekomendasi Tugas** (`lesson-2-agent-development/task-recommendation-agent.py`):
  mengimplementasikan Skenario 2 Pelajaran 1 dengan server MCP jarak jauh GitHub sebagai alat.
- **Skrip penyiapan vector store** (`setup_vector_store.py`): membuat dan mengisi vector store
  yang menjadi dependensi agen pencarian karyawan (yang sebelumnya dirujuk tetapi tidak tersedia).
- **Uji asap CI + gerbang statis** (`.github/workflows/smoke-test-hosted-agent.yml`): sebuah `static` job berjalan
  `py_compile` dan pemeriksaan tautan Markdown pada setiap PR/push; sebuah `smoke` job menjalankan AI Smoke Test
  aksi terhadap agen ter-host yang telah diterapkan (OIDC, `workflow_dispatch`).
- **Prasyarat dan panduan penyiapan** ditambahkan ke setiap pelajaran dan README root
  (Python 3.12+, `az login`, panduan model, biaya & pembersihan).
- **Dokumen unggulan baru**: `MIGRATION-GUIDE.md`.

### Diubah
- **Perubahan merek**: *Azure AI Foundry* → **Microsoft Foundry** di seluruh kursus.
- **Migrasi SDK** ke antarmuka Microsoft Agent Framework terkini — sampel kini menggunakan
  `agent-framework` `1.2.0` dengan `FoundryChatClient` dan **Responses API**, menggantikan pola
  sebelumnya `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` yang lebih lama.
- **Dependensi yang dipatok versinya**: `requirements.txt` kini mematok versi `agent-framework`, `agent-framework-foundry`
  dan paket terkait, alih-alih memasang rilis pra-rilis yang versinya tidak dipatok, sehingga sampel dapat direproduksi.
- **Variabel lingkungan** diselaraskan di seluruh `deploy.py`, `agent.yaml`, `main.py` dan
  `.env.example` file.
- Diagram arsitektur README dan katalog skenario agen/ditulis ulang agar sesuai dengan kode yang dirilis.

### Diperbaiki
- Memperbaiki tautan README root yang rusak ke Pelajaran 4 (`lesson-4-agentdeployment`).
- Menulis README Pelajaran 3 yang sebelumnya kosong (evaluasi + observabilitas).
- Mengganti pola usang `asyncio.get_event_loop().run_until_complete` pada
  agen rekomendasi pembelajaran.

### Usang / Dihapus
- Menghapus semua penggunaan **GPT-4o / GPT-4.1** model. Sampel obrolan dan evaluasi kini menggunakan
  **gpt-5.1**; sampel pemrograman menggunakan **gpt-5-codex**.
- Mendokumentasikan bahwa **GitHub Models** akan dihentikan (30 Juli 2026); kursus ini menyediakan semua model
  melalui Microsoft Foundry dan tidak bergantung pada GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->