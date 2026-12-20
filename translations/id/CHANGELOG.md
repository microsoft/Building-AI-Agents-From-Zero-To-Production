# Catatan perubahan

Semua perubahan penting pada **Building AI Agents from Zero to Production** didokumentasikan di sini.

Format ini didasarkan pada [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Kursus ini merupakan kurikulum yang terus berkembang, bukan paket perangkat lunak berversi, sehingga entri dikelompokkan
berdasarkan tanggal serangkaian perubahan diterapkan, bukan berdasarkan nomor versi semantik.

## 11 Desember 2026

- Memperbarui image dasar dev container publik menjadi
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, dengan mempertahankan runtime
  Python 3.12 kursus dan pin versi mayor image secara eksplisit.
- Menambahkan cakupan CI yang membangun seluruh dev container, menjalankan perintah penyiapannya,
  memeriksa dependensi dan menjalankan rangkaian pengujian root sebagai `vscode` pengguna non-root.
  Pengujian kontrak offline mencegah pembaruan image diam-diam mengubah Python
  tanpa memperbarui matriks CI kursus.

## 10 Desember 2026

- Menambahkan [Lesson 8: Hosted Agents on Your Own AKS Cluster](./lesson-8-hosted-agents-on-aks/README.md)
  untuk opsi **pratinjau** bawa AKS Anda sendiri. Materi ini membahas kapan opsi tersebut sebaiknya dipilih, model operasi dan identitas bersama,
  batasan pratinjau (termasuk tidak adanya penerapan kode sumber, sehingga diperlukan
  image container), jaringan dan izin, serta panduan penerapan, pemanggilan, dan pemantauan
  secara langsung. Materi ini menyertakan agen sampel berbasis container dengan `azure.yaml` yang menggunakan
  `agentHosting`, serta alat offline `aks_preflight.py` yang memeriksa klaster AKS berdasarkan persyaratan yang
  didokumentasikan. Skill baru dan `aks-hosted-agents` pengujian offline turut disertakan. Agen sampel dan image containernya
  telah dijalankan terhadap penerapan aktif `gpt-5.1` di luar AKS.
  Penyediaan klaster, penerapan ke AKS, dan pemantauan mengikuti Microsoft Learn dan sampel resmi
  serta belum dijalankan secara menyeluruh karena memerlukan langganan yang mengaktifkan pratinjau dan
  node Kata berbayar.
- Menambahkan [lab agen prompt tersimpan dan harness Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Peserta dapat membandingkan definisi prompt berversi, harness pratinjau dengan ruang kerja file per percakapan, dan runtime Python ter-host yang sudah ada. Sampel harness mengaktifkan pembacaan file
  dan penulisan file/tanpa mengaktifkan perintah shell, pengambilan data web, atau subagen.
  Memperbarui sampel yang dapat dijalankan agar menggunakan komponen SDK yang kompatibel dan versinya dipatok. Memperbaiki pendaftaran DevUI,
- pengindeksan vector store, input evaluasi, penerapan ter-host, pemutaran ulang percakapan ChatKit,
  penemuan Toolbox terautentikasi, serta penanganan permintaan dan
  respons A2A./Memperluas
- CI kursus [dari kompilasi byte dan tautan ke dokumen yang diubah](./README.md#validate-the-samples) menjadi pengujian kontrak runtime, pemeriksaan frontend, build container yang menjalankan agen ter-host Lesson 4
  dan agen AKS Lesson 8, pemeriksaan definisi azd, serta semua Markdown yang dipelihara.
  Pull request dan proses mingguan tidak memerlukan kredensial Azure. Pengujian asap manual terpisah dapat
  menargetkan penerapan harness ter-host, prompt bawaan, atau terkelola yang sudah ada. Alur kerja GitHub Actions
  diperiksa dengan actionlint, termasuk templat penerapan dan evaluasi Lesson 13.
  Proses pertama yang dijalankan di GitHub-hosted menemukan dua cacat yang tidak terdeteksi saat dijalankan secara lokal: lychee 0.24 mengemas ulang
  arsipnya, sehingga pemeriksa tautan beralih ke
  2.9.0, dan pemeriksaan container `lychee-action` kini mencoba ulang setiap kesalahan koneksi karena Docker di Linux mengatur ulang koneksi ke port yang dipublikasikan
  sampai server di dalam container mulai mendengarkan.
  Memperluas Dependabot, selain untuk GitHub Actions, ke tujuh set persyaratan Python yang versinya dipatok, frontend ChatKit,
- dan image dasar container. Pembaruan dikelompokkan menjadi pull request mingguan setelah
  masa tunggu tujuh hari, sehingga alur kerja validasi kursus mengujinya sebelum digabungkan.
  Memindahkan toolchain tervalidasi ke
- azd 1.40.2 **dan ekstensi Foundry agents** 1.3.1 **sebelumnya**
  (. Pull request menguji versi yang dipatok tersebut. Proses mingguan juga menguji `1.0.0-beta.22`)azd terbaru dan
  , yaitu jalur instalasi yang diajarkan dalam pelajaran, `azd ext install microsoft.foundry`sehingga rilis upstream baru terdeteksi di sana sebelum tersedia bagi peserta. Paket
  ini tidak menyertakan ekstensi Beta evaluations
  `microsoft.foundry` , yang digunakan oleh
  (`azure.ai.evaluations`atau ekstensi Beta dataset `azd ai eval`) , yang digunakan oleh
  (`azure.ai.dataset`; pelajaran yang memerlukannya akan memasangnya secara eksplisit. `azd ai dataset`)Pengujian instalasi bersih menunjukkan bahwa perintah dataset dalam pembersihan Lesson 9 gagal dalam pemeriksaan dokumentasi sampai ekstensi tersebut dipatok versinya.
  Menambahkan pengujian kontrak repositori offline
  . Menjalankan pemeriksaan CI
- terhadap manifes yang sengaja dirusak menunjukkan bahwa (`tests/test_repository_contracts.py`)tidak
  memverifikasi keberadaan titik masuk code-deploy, sehingga pengujian memeriksa folder proyek, titik masuk, Dockerfile, dan variabel terdokumentasi untuk setiap definisi azd. `azd ai agent doctor --local-only` Pengujian juga gagal jika suatu rangkaian pengujian tidak
  terhubung ke CI, serta memindai sumber untuk model yang sudah dihentikan, klien lama, dan pengenal atau rahasia aktif.
  Setiap aturan dipastikan gagal saat menemukan pelanggaran yang disisipkan tanpa mencetak nilai yang cocok.
  Menambahkan pemeriksaan dokumentasi,
  , yang menyelesaikan
- perintah dalam contoh Markdown dan blok GitHub Actions `.github/scripts/check_azd_docs.py`berdasarkan CLI terpasang `azd` serta gagal
  jika menemukan subperintah atau flag yang tidak dikenal. Pemeriksaan ini berjalan di CI menggunakan versi ekstensi yang dipatok di `run:` , dan setiap minggu menggunakan rilis terbaru, sehingga flag yang namanya berubah terdeteksi `--help`sebelum digunakan peserta. Pengujian lokal terakhir, dalam konfigurasi azd bersih yang hanya memuat ekstensi
  yang versinya dipatok, memeriksa 337 perintah
  `.github/azd-extensions.txt`dalam 64 kelompok berbeda
  tanpa perintah usang. Pemeriksaan sebelumnya terhadap
  dokumen yang berisi enam kesalahan sisipan melaporkan keenamnya. (Mendokumentasikan siklus hidup model dan menambahkan pemeriksaan mingguan. Microsoft Learn mencantumkan) penghentian
  pada 17 Maret 2027 dan
- pada 13 Juli 2027, sehingga README root dan `gpt-5-codex` kini menyatakannya serta
  menjelaskan cara beralih ke model yang lebih baru. `gpt-5.1` Pemeriksaan `AGENTS.md` membaca jadwal penghentian Learn, menemukan setiap model yang disebutkan dalam sumber, dan memberikan peringatan 180 hari sebelum penghentian serta
  gagal 60 hari sebelumnya. Pemeriksaan ini berjalan sesuai jadwal mingguan, bukan pada pull request. Model kursus `.github/scripts/check_model_lifecycle.py` itu sendiri tidak berubah dan tetap memerlukan keputusan sebelum tanggal tersebut.
  Menjalankan Lesson 1–7 terhadap proyek Microsoft Foundry aktif
  dan memperbaiki temuan yang ada.
  Klien Lesson 7 kini membaca Agent Card A2A sebelum memanggil server, dan server tidak lagi
- mengulangi jawaban akhir. Pengujian asap aktif pertama untuk agen ter-host Lesson 4 menjawab permintaan (`gpt-5.1`) di luar topik, sehingga instruksi cakupannya diperketat dan seluruh rangkaian pengujian asap kini lolos. Satu
  sampel Lesson 2 yang memerlukan token GitHub pribadi tidak dijalankan, dan langkah penyimpanan bawa-sendiri
  serta host kapabilitas Lesson 5 tidak diuji secara langsung.
  Menambahkan
  Lesson 9: Agent Optimizer
  pratinjau
- , dengan siklus optimisasi berbasis evaluasi dan peninjauan kandidat. Pemenang yang diuji secara langsung meningkatkan [skor terukur, tetapi terlalu menyesuaikan diri dengan dataset kecil, sehingga pelajaran ini mewajibkan evaluasi pada data yang disisihkan sebelum digunakan.](./lesson-9-agent-optimizer/README.md) (Menambahkan)Lesson 10: Routines
  pratinjau
  , dengan proses agen terjadwal dan
- yang dipicu peristiwa, riwayat proses, pengelolaan siklus hidup, dan pembersihan. Rutinitas sekali jalan dan cron lima menit [telah diuji langsung; jalur yang dipicu peristiwa masih didokumentasikan tetapi belum diverifikasi.](./lesson-10-routines/README.md) (Menambahkan)Lesson 11: Voice Agents
  , yang membahas jalur suara terkelola GA serta batasan pratinjau seputar realtime, telepon, dan fitur terkait. Klien teks yang diketik dan WAV
  telah diuji langsung;
- serta input mikrofon yang bersih masih belum diverifikasi. [Menambahkan](./lesson-11-voice-agents/README.md)Lesson 12: Production Monitoring
  , yang membahas
  jejak Application Insights, KQL, dan evaluasi berkelanjutan. Kueri akhir yang difilter, volume, dan `azd deploy` kesalahan dijalankan ulang secara langsung dan menghitung rentang agen sisi server satu kali.
- Menambahkan [Lesson 13: CI](./lesson-12-production-monitoring/README.md)CD untuk Agen
  , dengan templat GitHub Actions
  untuk pemeriksaan pull request offline, pengujian asap staging, gerbang evaluasi, promosi, dan pemulihan.
- Perintah dijalankan ulang terhadap proyek sementara; baik proses yang di-host GitHub maupun [tidak dijalankan./Menambahkan](./lesson-13-agent-cicd/README.md)Lesson 14: Memory and Skills
  pratinjau
  , yang membahas
  `azd pipeline config` memori lintas percakapan, isolasi pengguna, penghapusan memori, dan skill yang dapat digunakan ulang serta berversi. Alur kerja
- SDK telah diuji langsung; [operasi CLI masih belum diverifikasi.](./lesson-14-memory-and-skills/README.md) (2 Desember 2026)Menambahkan
  Memilih jenis agen
  di Lesson 1: agen prompt Foundry, agen prompt berbasis suara, dan agen ter-host; `azd ai skill` pemanggilan Responses API langsung; agen deklaratif dan custom engine Microsoft 365 Copilot; serta

## harness Microsoft Copilot sebagai pilihan runtime, bukan jenis agen lain.

### Penghubung singkat di Lesson 4–7 yang menjelaskan alasan Developer Onboarding Agent menggunakan agen
- **ter-host, bagaimana toolbox mencakup berbagai jenis agen, dan perbedaan subagen bawaan dengan rekan A2A melalui jaringan.** Perbandingan produksi, butir daftar periksa tata kelola runtime, dan latihan klasifikasi skenario
  di Lesson 5, serta tautan sumber terkini di setiap pelajaran.
  Mengubah
- Memvalidasi penyegaran berdasarkan dokumentasi Microsoft pada
  2 Desember 2026
- Microsoft
  Copilot harness di Foundry tetap dalam status

### pratinjau
- dengan pemilihan yang hanya tersedia saat pembuatan, tanpa dukungan **model bawa-sendiri, dan tanpa rekomendasi untuk produksi.**. Membedakan pratinjau pemutakhiran Copilot Studio
  yang membuat agen harness baru dari agen **(standar, dengan pilihan runtime Foundry yang hanya tersedia saat pembuatan.)**, Memperbaiki panduan lama:
  Azure AI User → Foundry User
- gratis **(pelacakan selalu aktif →)**, telemetri yang dikonfigurasi secara eksplisit dengan kemungkinan biaya, migrasi dalam proses → sampel yang sudah
  dimigrasikan, dan klaim Code Interpreter → sampel coding model-only yang disediakan.
- Memisahkan jaringan privat dari pilihan penyimpanan **standar dasar: jaringan virtual BYO**, mendukung keduanya. Mempertahankan perbedaan antara Hosted Agent dan Capability Host./Menandai kutipan SDK Toolbox terdahulu sebagai historis atau ilustratif, lalu menautkan panduan pengelolaan terkini
  tanpa mengubah sampel kode atau dependensi yang versinya dipatok. Menjelaskan bahwa panduan migrasi
  mencatat signature SDK bulan Juli, bukan versi dependensi saat ini.
- Mengganti placeholder opsi hosting mendatang di README root dengan ikhtisar jenis agen dan/mengubah panduan penghentian GitHub Models menjadi bentuk lampau.
  Memperbaiki tautan sumber daya ChatKit dan A2A yang berpindah, menautkan dokumentasi Learn MCP alih-alih endpoint
- programatisnya, dan menghapus entri rencana implementasi yang tidak ada dari Lesson 4.
  Tidak digunakan lagi
  Dihapus
- Alur kerja deklaratif Foundry
  pratinjau
- dihentikan pada 1 Desember 2026
  Gunakan orkestrasi berbasis kode

### dengan Microsoft Agent Framework di agen ter-host. Hal ini tidak menghentikan alur kerja Agent / Framework. Lihat panduan migrasi layanan
- **tetap menjadi referensi SDK Juli 2026, bukan panduan perubahan layanan. (13 Juli 2026) Menambahkan.** Kebersihan repositori untuk berbagi publik
  — memperkuat
  dengan bagian khusus untuk [Python](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` notebook

## rahasia

### dan sistem operasi
- **varian file env,** , sambil mempertahankan setiap `.gitignore` file tetap terlacak. Menambahkan
  ini, sebuah panduan / agen / kontributor, dan file skill kursus. / Mengubah (Menyiapkan repositori agar dapat dibagikan secara publik: menghapus pengenal pribadi dan lingkungan aktif `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)seperti nama akun, proyek, grup sumber daya, dan identitas `*.env.example`
  dari dokumen yang diterbitkan, serta memindahkan laporan analisis kesenjangan `CHANGELOG.md`modernisasi `AGENTS.md` internal ke luar repositori/ringkasan yang ditujukan bagi peserta tersedia dalam
  catatan perubahan ini

### Penyegaran teknis, terminologi, dan kurikulum secara menyeluruh yang menyelaraskan kursus dengan platform
- Microsoft Foundry 2026
  (. Lihat) untuk detail migrasi di tingkat kode.
  Menambahkan/Lesson 5 – Agen Ter-host untuk Produksi (: Hosted Agents vs
  Capability Hosts, Cosmos DB bawa-sendiri).

## [2026 Foundry modernisation]

Storage
**AI Search, memori dan persistensi thread,** alur kerja persetujuan Hosted MCP, dan daftar periksa tata kelola. `MIGRATION-GUIDE.md` Lesson 6 – Microsoft Toolbox

### : definisikan alat sekali dan kelola
- **secara terpusat, plus sampel penggunaan yang dapat dijalankan** (`lesson-5-hosted-agents-production/`)yang mengakses toolbox melalui satu
  endpoint MCP. / Lesson 7 – Multi-Agent & A2A / : tampilkan agen melalui protokol terbuka
  Agent-to-Agent
- **A2A** (`lesson-6-toolbox/`)dan gunakan agen jarak jauh sebagai rekan
  . Divalidasi secara langsung dari awal hingga akhir. (`toolbox_agent.py`) x
  x
- **x** (`lesson-7-multi-agent-a2a/`)x
  x (x) x (`a2a_server.py`) x
  (`a2a_client.py`)x
- **Agen Rekomendasi Tugas** (`lesson-2-agent-development/task-recommendation-agent.py`):
  mengimplementasikan Skenario 2 Pelajaran 1 dengan menggunakan server MCP jarak jauh GitHub sebagai alat.
- **Skrip penyiapan penyimpanan vektor** (`setup_vector_store.py`): membuat dan mengisi penyimpanan vektor
  yang menjadi dependensi agen pencarian karyawan (yang sebelumnya dirujuk tetapi tidak tersedia).
- **Uji smoke CI + gerbang statis** (`.github/workflows/smoke-test-hosted-agent.yml`): sebuah `static` pekerjaan menjalankan
  `py_compile` dan markdown-link-check pada setiap PR/push; sebuah `smoke` pekerjaan menjalankan AI Smoke Test
  aksi terhadap agen ter-host yang telah diterapkan (OIDC, `workflow_dispatch`).
- **Prasyarat dan panduan penyiapan** ditambahkan ke setiap pelajaran dan README root
  (Python 3.12+, `az login`, panduan model, biaya & pembersihan).
- **Dokumen unggulan baru**: `MIGRATION-GUIDE.md`.

### Perubahan
- **Perubahan merek**: *Azure AI Foundry* → **Microsoft Foundry** di seluruh kursus.
- **Migrasi SDK** ke API Microsoft Agent Framework terkini — sampel kini menggunakan
  `agent-framework` `1.2.0` dengan `FoundryChatClient` serta **Responses API**, menggantikan pola
  sebelumnya `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` .
- **Dependensi yang dipatok**: `requirements.txt` kini mematok `agent-framework`, `agent-framework-foundry`
  dan paket terkait alih-alih memasang versi pra-rilis tanpa pin, sehingga sampel dapat direproduksi.
- **Variabel lingkungan** diselaraskan di `deploy.py`, `agent.yaml`, `main.py` dan
  `.env.example` berkas.
- Diagram arsitektur README dan katalog skenario agen/ditulis ulang agar sesuai dengan kode yang dirilis.

### Diperbaiki
- Memperbaiki tautan README root yang rusak ke Pelajaran 4 (`lesson-4-agentdeployment`).
- Menulis README Pelajaran 3 yang sebelumnya kosong (evaluasi + observabilitas).
- Mengganti pola `asyncio.get_event_loop().run_until_complete` yang sudah usang pada
  agen rekomendasi pembelajaran.

### Usang / Dihapus
- Menghapus semua penggunaan **GPT-4o / GPT-4.1** model. Sampel obrolan dan evaluasi kini menggunakan
  **gpt-5.1**; sampel pemrograman menggunakan **gpt-5-codex**.
- Mendokumentasikan bahwa **GitHub Models** akan dihentikan (30 Juli 2026); kursus menyediakan semua model
  melalui Microsoft Foundry dan tidak bergantung pada GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->