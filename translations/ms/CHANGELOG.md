# Log Perubahan

Semua perubahan ketara kepada **Building AI Agents from Zero to Production** didokumenkan di sini.

Format ini berdasarkan [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Kursus ini ialah kurikulum yang sentiasa berkembang dan bukannya pakej perisian berversi, jadi entri dikumpulkan
mengikut tarikh sekumpulan perubahan dibuat dan bukannya mengikut nombor versi semantik.

## 10 Disember 2026

- Ditambah [Pelajaran 8: Ejen Terhos pada Kluster AKS Anda Sendiri](./lesson-8-hosted-agents-on-aks/README.md)
  untuk **pratonton** pilihan bawa AKS sendiri. Topik yang dibincangkan termasuk bila hendak memilihnya, model operasi dan identiti bersama, had pratonton
  dan identiti bersama, had pratonton (termasuk tiada penggunaan kod sumber, jadi imej
  kontena diperlukan), rangkaian dan keizinan, serta panduan penggunaan, pemanggilan dan pemantauan
  walkthrough. Ia merangkumi ejen sampel berasaskan kontena dengan `azure.yaml` yang menggunakan
  `agentHosting`, serta `aks_preflight.py` alat yang menyemak kluster AKS berdasarkan
  keperluan yang didokumenkan. Kemahiran baharu `aks-hosted-agents` dan ujian luar talian turut disertakan. Ejen sampel dan imej kontenanya telah dijalankan terhadap
  penggunaan langsung di luar AKS. `gpt-5.1` Penyediaan kluster, penggunaan pada AKS dan pemantauan mengikut Microsoft Learn dan sampel rasmi
  serta sampel rasmi, dan belum dijalankan dari hujung ke hujung kerana memerlukan langganan yang didayakan pratonton serta
  nod Kata yang dikenakan bayaran.
  nod Kata yang dikenakan bayaran.
- Ditambah [makmal ejen prompt tersimpan dan Microsoft Copilot harness](./lesson-2-agent-development/saved-agents/README.md).
  Pelajar boleh membandingkan takrif prompt berversi, harness pratonton dengan ruang kerja fail bagi setiap perbualan, dan masa jalan Python terhos yang sedia ada. Sampel harness membolehkan pembacaan fail
  dan penulisan fail/tanpa membolehkan arahan shell, pengambilan web atau subejen.
  tanpa membolehkan arahan shell, pengambilan web atau subejen.
- Sampel yang boleh dijalankan dikemas kini kepada komponen SDK yang serasi dan dipinkan. Pendaftaran DevUI, pengindeksan stor vektor, input penilaian, penggunaan terhos, main semula perbualan ChatKit, penemuan Toolbox yang disahkan dan pengendalian permintaan
  sampel vektor, input penilaian, penggunaan terhos, main semula perbualan ChatKit, penemuan Toolbox yang disahkan dan pengendalian permintaan
  serta pengendalian respons A2A/serta pengendalian respons.
- Diperluas [CI kursus](./README.md#validate-the-samples) daripada kompilasi bait dan pautan dokumen yang diubah
  kepada ujian kontrak masa jalan, semakan bahagian hadapan, binaan kontena yang memulakan ejen terhos Pelajaran 4 dan ejen AKS Pelajaran 8, semakan takrif azd dan semua Markdown yang diselenggara.
  kepada ujian kontrak masa jalan, semakan bahagian hadapan, binaan kontena yang memulakan ejen terhos Pelajaran 4 dan ejen AKS Pelajaran 8, semakan takrif azd dan semua Markdown yang diselenggara.
  Permintaan tarik dan pelaksanaan mingguan tidak memerlukan kelayakan Azure. Ujian asap manual berasingan boleh
  menyasarkan penggunaan harness terhos, prompt lalai atau terurus yang sedia ada. Aliran kerja GitHub Actions
  disemak dengan actionlint, termasuk templat penggunaan dan penilaian Pelajaran 13.
  Pelaksanaan pertama yang dihoskan GitHub menemui dua kecacatan yang tidak dapat dikesan oleh pelaksanaan setempat: lychee 0.24 membungkus semula
  arkibnya, jadi penyemak pautan bertukar kepada `lychee-action` 2.9.0, dan siasatan kontena
  kini mencuba semula sebarang ralat sambungan kerana Docker pada Linux menetapkan semula sambungan ke port yang diterbitkan
  sehingga pelayan di dalam kontena mula mendengar.
- Dependabot diperluas melangkaui GitHub Actions kepada tujuh set keperluan Python yang dipinkan, bahagian hadapan ChatKit
  dan imej asas kontena. Kemas kini dikumpulkan ke dalam permintaan tarik mingguan selepas tempoh bertenang
  tujuh hari, supaya aliran kerja pengesahan kursus mengujinya sebelum digabungkan.
- Rantaian alat yang disahkan dinaik taraf kepada **azd 1.40.2** dan sambungan Foundry agents **1.3.1**
  (sebelum ini `1.0.0-beta.22`). Permintaan tarik menguji versi yang dipinkan itu. Pelaksanaan mingguan turut menguji
  azd terkini dan `azd ext install microsoft.foundry`, iaitu laluan pemasangan yang diajar dalam pelajaran
  , jadi keluaran huluan baharu muncul di situ sebelum sampai kepada pelajar. Himpunan
  `microsoft.foundry` itu tidak menyertakan sambungan Beta evaluations
  (`azure.ai.evaluations`, yang digunakan oleh `azd ai eval`) atau sambungan Beta dataset
  (`azure.ai.dataset`, yang digunakan oleh `azd ai dataset`); pelajaran yang memerlukannya memasangnya secara eksplisit.
  Pelaksanaan pemasangan bersih menunjukkan bahawa arahan set data dalam pembersihan Pelajaran 9 gagal dalam
  semakan dokumentasi sehingga sambungan itu dipinkan.
- Ujian kontrak repositori luar talian ditambah (`tests/test_repository_contracts.py`). Menjalankan semakan CI
  terhadap manifes yang sengaja dirosakkan menunjukkan bahawa `azd ai agent doctor --local-only` tidak
  mengesahkan kewujudan titik masuk penggunaan kod, jadi ujian menyemak folder projek, titik masuk, Dockerfile dan pemboleh ubah yang didokumenkan bagi setiap takrif azd.
  Ujian juga gagal jika suit ujian tidak disambungkan kepada CI dan mengimbas sumber untuk model yang telah ditamatkan, klien legasi serta pengecam atau rahsia langsung.
  Ujian juga gagal jika suit ujian tidak disambungkan kepada CI dan mengimbas sumber untuk model yang telah ditamatkan, klien legasi serta pengecam atau rahsia langsung.
  Setiap peraturan disahkan gagal apabila pelanggaran yang disuntik ditemui tanpa mencetak nilai yang sepadan.
- Semakan dokumentasi ditambah, `.github/scripts/check_azd_docs.py`, yang menyelesaikan `azd` arahan dalam
  contoh Markdown dan blok GitHub Actions `run:` berdasarkan CLI yang dipasang `--help`, dan gagal
  apabila subarahan atau bendera tidak diketahui. Semakan ini dijalankan dalam CI menggunakan versi sambungan yang dipinkan dalam
  `.github/azd-extensions.txt`, dan setiap minggu menggunakan keluaran terkini, supaya bendera yang dinamakan semula dikesan
  sebelum pelajar menggunakannya. Pelaksanaan setempat terakhir, dalam konfigurasi azd bersih yang hanya mempunyai sambungan
  yang dipinkan, menyemak 337 arahan (64 yang berbeza) tanpa arahan lapuk. Dokumen siasatan terdahulu
  dengan enam ralat yang disuntik melaporkan kesemuanya.
- Kitar hayat model didokumenkan dan pengawal mingguan ditambah. Microsoft Learn menyenaraikan `gpt-5-codex` penamatan
  pada 17 Mac 2027 dan `gpt-5.1` pada 13 Julai 2027, jadi README akar dan `AGENTS.md` kini menyatakannya serta
  menerangkan cara beralih kepada model yang lebih baharu. `.github/scripts/check_model_lifecycle.py` membaca jadual
  penamatan Learn, mencari setiap model yang dinamakan dalam sumber dan memberi amaran 180 hari sebelum penamatan serta
  gagal 60 hari sebelumnya. Ia dijalankan mengikut jadual mingguan dan bukannya semasa permintaan tarik. Model kursus
  itu sendiri tidak berubah dan masih memerlukan keputusan sebelum tarikh tersebut.
- Pelajaran 1–7 dijalankan terhadap projek Microsoft Foundry langsung (`gpt-5.1`) dan perkara yang ditemui telah diperbaiki.
  Klien Pelajaran 7 kini membaca Agent Card A2A sebelum memanggil pelayan, dan pelayan tidak lagi
  mengulangi jawapan akhir. Ujian asap langsung pertama untuk ejen terhos Pelajaran 4 menjawab permintaan di luar topik, jadi arahan skopnya diperketat dan keseluruhan set ujian asap kini lulus. Satu
  sampel Pelajaran 2 yang memerlukan token GitHub peribadi tidak dijalankan, dan langkah storan bawa-sendiri serta hos keupayaan Pelajaran 5 tidak diuji secara langsung.
  sampel Pelajaran 2 yang memerlukan token GitHub peribadi tidak dijalankan, dan langkah storan bawa-sendiri serta hos keupayaan Pelajaran 5 tidak diuji secara langsung.
  sampel Pelajaran 2 yang memerlukan token GitHub peribadi tidak dijalankan, dan langkah storan bawa-sendiri serta hos keupayaan Pelajaran 5 tidak diuji secara langsung.
- Ditambah [Pelajaran 9: Pengoptimum Ejen](./lesson-9-agent-optimizer/README.md) (pratonton), dengan gelung
  pengoptimuman berasaskan penilaian dan semakan calon. Pemenang ujian langsung meningkatkan skor yang diukur tetapi terlebih suai pada set data kecil, jadi pelajaran ini mewajibkan penilaian berasingan sebelum digunakan.
  pengoptimuman berasaskan penilaian dan semakan calon. Pemenang ujian langsung meningkatkan skor yang diukur tetapi terlebih suai pada set data kecil, jadi pelajaran ini mewajibkan penilaian berasingan sebelum digunakan.
- Ditambah [Pelajaran 10: Rutin](./lesson-10-routines/README.md) (pratonton), dengan pelaksanaan ejen berjadual dan
  yang dicetuskan peristiwa, sejarah pelaksanaan, pengurusan kitar hayat dan pembersihan. Rutin sekali jalan dan cron lima minit diuji secara langsung; laluan yang dicetuskan peristiwa masih didokumenkan tetapi belum disahkan.
  yang dicetuskan peristiwa, sejarah pelaksanaan, pengurusan kitar hayat dan pembersihan. Rutin sekali jalan dan cron lima minit diuji secara langsung; laluan yang dicetuskan peristiwa masih didokumenkan tetapi belum disahkan.
- Ditambah [Pelajaran 11: Ejen Suara](./lesson-11-voice-agents/README.md), meliputi laluan suara terurus GA
  dan had pratonton untuk realtime, telephony dan ciri berkaitan. Klien teks taip dan WAV diuji secara langsung; klien bersih
  serta input mikrofon masih belum disahkan. `azd deploy` serta input mikrofon masih belum disahkan.
- Ditambah [Pelajaran 12: Pemantauan Produksi](./lesson-12-production-monitoring/README.md), meliputi
  jejak Application Insights, KQL dan penilaian berterusan. Pertanyaan akhir yang ditapis untuk pelaksanaan, volum dan ralat dijalankan semula secara langsung dan mengira rentang ejen sisi pelayan sekali sahaja.
  jejak Application Insights, KQL dan penilaian berterusan. Pertanyaan akhir yang ditapis untuk pelaksanaan, volum dan ralat dijalankan semula secara langsung dan mengira rentang ejen sisi pelayan sekali sahaja.
- Ditambah [Pelajaran 13: CI/CD untuk Ejen](./lesson-13-agent-cicd/README.md), dengan templat GitHub Actions
  untuk semakan permintaan tarik luar talian, ujian asap pementasan, gerbang penilaian, promosi dan undur balik.
  Arahan diuji semula terhadap projek sementara; pelaksanaan yang dihoskan GitHub mahupun
  `azd pipeline config` tidak dijalankan.
- Ditambah [Pelajaran 14: Memori dan Kemahiran](./lesson-14-memory-and-skills/README.md) (pratonton), meliputi
  memori merentas perbualan, pengasingan pengguna, pemadaman memori dan kemahiran boleh guna semula berversi. Aliran kerja SDK diuji secara langsung;
  aliran kerja SDK diuji secara langsung; `azd ai skill` operasi CLI masih belum disahkan.

## 2 Disember 2026

### Ditambah
- **Pemilihan jenis ejen** dalam Pelajaran 1: ejen prompt Foundry, ejen prompt berasaskan suara dan ejen terhos;
  panggilan terus kepada Responses API; ejen deklaratif dan enjin tersuai Microsoft 365 Copilot; serta
  Microsoft Copilot harness sebagai pilihan masa jalan, bukannya jenis ejen yang lain.
- Hubungan ringkas dalam Pelajaran 4–7 yang menerangkan sebab Developer Onboarding Agent menggunakan ejen terhos, cara toolbox merangkumi pelbagai jenis ejen dan perbezaan subejen terbina dalam dengan rakan A2A berangkaian.
  Hubungan ringkas dalam Pelajaran 4–7 yang menerangkan sebab Developer Onboarding Agent menggunakan ejen terhos, cara toolbox merangkumi pelbagai jenis ejen dan perbezaan subejen terbina dalam dengan rakan A2A berangkaian.
- Perbandingan produksi, item senarai semak tadbir urus masa jalan dan latihan pengelasan senario
  dalam Pelajaran 5, serta pautan sumber semasa dalam setiap pelajaran.

### Diubah
- Penyegaran disahkan berdasarkan dokumentasi Microsoft **2 Disember 2026**. Microsoft
  Copilot harness dalam Foundry kekal dalam **(pratonton)**, dengan pemilihan semasa penciptaan sahaja, tanpa sokongan
  model bawa-sendiri dan tanpa saranan untuk produksi.
- Peningkatan Copilot Studio dibezakan daripada **(pratonton)**, yang mencipta ejen harness baharu daripada ejen
  standard, berbeza daripada pilihan masa jalan Foundry yang hanya tersedia semasa penciptaan.
- Panduan legasi diperbetulkan: **Azure AI User → Foundry User**, penjejakan sentiasa aktif percuma →/telemetri yang dikonfigurasikan secara eksplisit dengan kemungkinan caj, migrasi sedang berlangsung →
  sampel yang sudah dimigrasikan, dan dakwaan Code Interpreter → sampel pengekodan model sahaja yang dihantar.
  sampel yang sudah dimigrasikan, dan dakwaan Code Interpreter → sampel pengekodan model sahaja yang dihantar.
- Rangkaian peribadi dipisahkan daripada pilihan storan asas/standard: rangkaian maya bawa-sendiri
  menyokong kedua-duanya. Perbezaan antara Hosted Agent dengan Capability Host dikekalkan.
- Petikan SDK Toolbox terdahulu ditandai sebagai bersejarah atau ilustrasi dan pautan panduan pengurusan semasa ditambah tanpa mengubah sampel kod atau kebergantungan yang dipinkan. Panduan migrasi dijelaskan sebagai
  rekod tandatangan SDK bulan Julai dan bukannya versi kebergantungan semasa.
  rekod tandatangan SDK bulan Julai dan bukannya versi kebergantungan semasa.
- Pemegang tempat pilihan pengehosan masa depan dalam README akar digantikan dengan gambaran keseluruhan jenis ejen dan panduan penamatan GitHub Models ditukar kepada bentuk lampau.
  Pemegang tempat pilihan pengehosan masa depan dalam README akar digantikan dengan gambaran keseluruhan jenis ejen dan panduan penamatan GitHub Models ditukar kepada bentuk lampau.
- Pautan sumber ChatKit dan A2A yang telah dipindahkan dibaiki, dokumentasi MCP Learn dipautkan dan bukannya titik akhir programatiknya, dan entri pelan pelaksanaan yang tidak wujud daripada Pelajaran 4 dibuang.
  Pautan sumber ChatKit dan A2A yang telah dipindahkan dibaiki, dokumentasi MCP Learn dipautkan dan bukannya titik akhir programatiknya, dan entri pelan pelaksanaan yang tidak wujud daripada Pelajaran 4 dibuang.

### Ditamatkan / Dibuang
- **Aliran kerja deklaratif Foundry (pratonton) ditamatkan pada 1 Disember 2026.** Gunakan
  orkestrasi berasaskan kod dengan Microsoft Agent Framework dalam ejen terhos. Ini tidak menamatkan aliran kerja Agent Framework. Lihat
  panduan migrasi perkhidmatan [panduan migrasi perkhidmatan](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` kekal sebagai rujukan SDK Julai 2026, bukannya panduan perubahan perkhidmatan.

## 13 Julai 2026

### Ditambah
- **Kebersihan repositori untuk perkongsian awam** — diperkukuh `.gitignore` dengan bahagian khusus
  Python / notebook / rahsia / OS (varian fail persekitaran, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), sambil memastikan setiap `*.env.example`
  fail dijejaki. Ditambah `CHANGELOG.md`, sebuah `AGENTS.md` penyumbang/panduan ejen dan kemahiran kursus
  fail.

### Diubah
- Repositori disediakan untuk perkongsian awam: pengecam peribadi dan persekitaran langsung dibersihkan
  (nama akaun, projek, kumpulan sumber dan identiti) daripada dokumen yang diterbitkan, dan laporan
  analisis jurang/pemodenan dalaman dikeluarkan daripada repositori (ringkasan untuk pelajarnya kini terdapat dalam
  log perubahan ini).

## [2026 Foundry modernisation]

Penyegaran teknikal, istilah dan kurikulum yang lengkap, sejajar dengan platform
**Microsoft Foundry 2026** . Lihat `MIGRATION-GUIDE.md` untuk butiran migrasi pada peringkat kod.

### Ditambah
- **Pelajaran 5 – Ejen Terhos untuk Produksi** (`lesson-5-hosted-agents-production/`): Hosted Agents berbanding
  Capability Hosts, Cosmos DB bawa-sendiri / Storage / AI Search, memori dan ketekalan thread,
  aliran kerja kelulusan Hosted MCP dan senarai semak tadbir urus.
- **Pelajaran 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): takrifkan alat sekali dan tadbir urusnya
  secara berpusat, serta sampel penggunaan yang boleh dijalankan (`toolbox_agent.py`) yang mencapai toolbox melalui satu
  titik akhir MCP.
- **Pelajaran 7 – Berbilang Ejen dan A2A** (`lesson-7-multi-agent-a2a/`): dedahkan ejen melalui protokol terbuka
  Agent-to-Agent (A2A) protokol (`a2a_server.py`) dan gunakan ejen jauh sebagai rakan setara
  (`a2a_client.py`). Disahkan secara langsung dari hujung ke hujung.
- **Ejen Pengesyoran Tugasan** (`lesson-2-agent-development/task-recommendation-agent.py`):
  melaksanakan Senario 2 Pelajaran 1 menggunakan pelayan MCP jauh GitHub sebagai alat.
- **Skrip persediaan stor vektor** (`setup_vector_store.py`): mencipta dan mengisi stor vektor
  yang diperlukan oleh ejen carian pekerja (yang dirujuk sebelum ini tetapi tiada).
- **Ujian ringkas CI + gerbang statik** (`.github/workflows/smoke-test-hosted-agent.yml`): satu `static` tugas menjalankan
  `py_compile` dan markdown-link-check pada setiap PR/tolak; satu `smoke` tugas menjalankan Ujian Ringkas AI
  tindakan terhadap ejen hos yang telah digunakan (OIDC, `workflow_dispatch`).
- **Prasyarat dan panduan persediaan** ditambahkan pada setiap pelajaran dan README akar
  (Python 3.12+, `az login`, panduan model, kos & pembersihan).
- **Dokumen unggulan baharu**: `MIGRATION-GUIDE.md`.

### Perubahan
- **Penjenamaan semula**: *Azure AI Foundry* → **Microsoft Foundry** di seluruh kursus.
- **Migrasi SDK** kepada permukaan Microsoft Agent Framework semasa — sampel kini menggunakan
  `agent-framework` `1.2.0` dengan `FoundryChatClient` dan **Responses API**, menggantikan
  corak terdahulu `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` corak.
- **Kebergantungan dipinkan**: `requirements.txt` kini meminkan `agent-framework`, `agent-framework-foundry`
  dan pakej berkaitan dan bukannya memasang keluaran prapelancaran yang tidak dipinkan, menjadikan sampel boleh dihasilkan semula.
- **Pemboleh ubah persekitaran** diselaraskan merentas `deploy.py`, `agent.yaml`, `main.py` dan
  `.env.example` fail.
- Rajah seni bina README dan ejen/katalog senario ditulis semula agar sepadan dengan kod yang dihantar.

### Dibaiki
- Pautan README akar yang rosak ke Pelajaran 4 dibetulkan (`lesson-4-agentdeployment`).
- README Pelajaran 3 yang sebelum ini kosong telah ditulis (penilaian + kebolehcerapan).
- Menggantikan corak `asyncio.get_event_loop().run_until_complete` yang telah ditamatkan dalam ejen
  pengesyoran pembelajaran.

### Tidak digunakan lagi / Dialih keluar
- Semua penggunaan yang telah dihentikan bagi model **GPT-4o / GPT-4.1** telah dialih keluar. Sampel sembang dan penilaian kini menggunakan
  **gpt-5.1**; sampel pengekodan menggunakan **gpt-5-codex**.
- Didokumenkan bahawa **GitHub Models** akan ditamatkan (30 Julai 2026); kursus ini menyediakan semua model
  melalui Microsoft Foundry dan tidak bergantung pada GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->