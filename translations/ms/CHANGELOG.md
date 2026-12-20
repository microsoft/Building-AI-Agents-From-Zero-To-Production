# Log perubahan

Semua perubahan penting pada **Membina Ejen AI dari Sifar hingga Pengeluaran** didokumenkan di sini.

Format ini berdasarkan [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Kursus ini ialah kurikulum yang sentiasa berkembang dan bukannya pakej perisian berversi, jadi entri dikumpulkan
mengikut tarikh sekumpulan perubahan diterapkan dan bukannya mengikut nombor versi semantik.

## 11 Disember 2026

- Menyegarkan imej asas bekas pembangunan awam kepada
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, sambil mengekalkan
  masa jalan Python 3.12 kursus dan pin utama imej yang dinyatakan secara jelas.
- Menambah liputan CI yang membina keseluruhan bekas pembangunan, menjalankan arahan persediaannya,
  menyemak kebergantungan dan menjalankan suite ujian akar sebagai `vscode` pengguna bukan akar.
  Ujian kontrak luar talian menghalang kemas kini imej daripada mengubah Python secara senyap
  tanpa mengemas kini matriks CI kursus.

## 10 Disember 2026

- Menambah [Pelajaran 8: Ejen Terhos pada Kluster AKS Anda Sendiri](./lesson-8-hosted-agents-on-aks/README.md)
  bagi pilihan **pratonton** bawa AKS sendiri. Pelajaran ini merangkumi masa untuk memilihnya, model operasi dan identiti
  bersama, batasan pratonton (termasuk tiada penggunaan kod sumber, maka
  imej bekas diperlukan), rangkaian dan kebenaran, serta panduan penggunaan, pemanggilan dan pemantauan
  langkah demi langkah. Ia menyertakan ejen contoh berasaskan bekas dengan `azure.yaml` yang menggunakan
  `agentHosting`, serta alat luar talian `aks_preflight.py` yang menyemak kluster AKS berdasarkan keperluan yang
  didokumenkan. Kemahiran `aks-hosted-agents` baharu dan ujian luar talian turut disertakan. Ejen
  contoh dan imej bekasnya dijalankan terhadap penggunaan `gpt-5.1` langsung di luar AKS.
  Penyediaan kluster, penggunaan ke AKS dan pemantauan mengikuti Microsoft Learn serta contoh rasmi
  dan belum dijalankan dari hujung ke hujung, kerana memerlukan langganan yang menyokong pratonton dan
  nod Kata yang dikenakan bayaran.
- Menambah makmal [ejen prompt tersimpan dan abah-abah Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Pelajar boleh membandingkan takrif prompt berversi, abah-abah pratonton dengan ruang kerja fail
  setiap perbualan, dan masa jalan Python terhos sedia ada. Contoh abah-abah membolehkan pembacaan fail/dan penulisan
  tanpa membolehkan arahan shell, pengambilan web atau subejen.
- Mengemas kini contoh yang boleh dijalankan kepada komponen SDK yang serasi dan dipinkan. Membetulkan pendaftaran DevUI,
  pengindeksan stor vektor, input penilaian, penggunaan terhos, main semula perbualan ChatKit,
  penemuan Toolbox yang disahkan dan pengendalian permintaan/serta respons A2A.
- Memperluas [CI kursus](./README.md#validate-the-samples) daripada kompilasi bait dan pautan dokumen yang diubah
  kepada ujian kontrak masa jalan, semakan bahagian hadapan, binaan bekas yang memulakan ejen terhos Pelajaran 4
  dan ejen AKS Pelajaran 8, semakan takrif azd dan semua Markdown yang diselenggara.
  Permintaan tarik dan pelaksanaan mingguan tidak memerlukan kelayakan Azure. Ujian asap manual berasingan boleh
  menyasarkan penggunaan sedia ada bagi ejen terhos, prompt lalai atau abah-abah terurus. Aliran kerja GitHub Actions
  diperiksa dengan actionlint, termasuk templat penggunaan dan penilaian Pelajaran 13.
  Pelaksanaan pertama yang dihoskan GitHub menemui dua kecacatan yang tidak dapat dikesan melalui pelaksanaan setempat: lychee 0.24 membungkus semula
  arkibnya, jadi penyemak pautan ditukar kepada `lychee-action` 2.9.0, dan prob bekas
  kini mencuba semula sebarang ralat sambungan, kerana Docker pada Linux menetapkan semula sambungan ke port yang diterbitkan
  sehingga pelayan di dalam bekas mula mendengar.
- Memperluas Dependabot daripada GitHub Actions kepada tujuh set keperluan Python yang dipinkan, bahagian hadapan ChatKit
  dan imej asas bekas. Kemas kini dikumpulkan ke dalam permintaan tarik mingguan selepas tempoh bertenang
  tujuh hari supaya aliran kerja pengesahan kursus mengujinya sebelum digabungkan.
- Mengalihkan rantai alat yang disahkan kepada **azd 1.40.2** dan sambungan **Foundry agents 1.3.1**
  (yang digunakan sebelum ini `1.0.0-beta.22`). Permintaan tarik menguji versi yang dipinkan tersebut. Pelaksanaan mingguan turut menguji
  azd terkini dan `azd ext install microsoft.foundry`, iaitu laluan pemasangan yang diajar oleh pelajaran
  , supaya keluaran baharu di huluan muncul di situ sebelum sampai kepada pelajar. Himpunan
  `microsoft.foundry` ini tidak menyertakan sambungan penilaian Beta
  (`azure.ai.evaluations`, yang digunakan oleh `azd ai eval`) atau sambungan set data Beta
  (`azure.ai.dataset`, yang digunakan oleh `azd ai dataset`); pelajaran yang memerlukannya memasangnya secara jelas.
  Pelaksanaan pemasangan bersih menunjukkan bahawa arahan set data dalam pembersihan Pelajaran 9 gagal dalam
  semakan dokumentasi sehingga sambungan itu dipinkan.
- Menambah ujian kontrak repositori luar talian (`tests/test_repository_contracts.py`). Menjalankan semakan CI
  terhadap manifes yang sengaja dirosakkan menunjukkan bahawa `azd ai agent doctor --local-only` tidak
  mengesahkan kewujudan titik masuk penggunaan kod, jadi ujian menyemak folder projek, titik masuk, Dockerfile dan pemboleh ubah yang didokumenkan bagi setiap takrif azd.
  Ujian juga gagal jika suite ujian tidak disambungkan kepada CI, dan mengimbas sumber untuk mencari model yang telah ditamatkan, klien legasi serta pengecam langsung atau rahsia.
  Setiap peraturan disahkan gagal apabila pelanggaran dimasukkan sebagai ujian, tanpa mencetak nilai yang sepadan.
  Menambah semakan dokumentasi,
- , yang menyelesaikan `.github/scripts/check_azd_docs.py`arahan dalam `azd` contoh Markdown dan blok GitHub Actions
  berdasarkan `run:` CLI yang dipasang, `--help`serta gagal
  apabila subarahan atau bendera tidak diketahui. Ia dijalankan dalam CI menggunakan versi sambungan yang dipinkan dalam
  `.github/azd-extensions.txt`, dan setiap minggu menggunakan keluaran terkini, supaya bendera yang dinamakan semula dikesan
  sebelum pelajar menemuinya. Pelaksanaan setempat terakhir, dalam konfigurasi azd bersih yang hanya mengandungi sambungan
  dipinkan, menyemak 337 arahan (yang berbeza) tanpa arahan lapuk. Dokumen prob terdahulu
  dengan enam ralat yang sengaja dimasukkan melaporkan kesemua enamnya.
- Mendokumentasikan kitar hayat model dan menambah kawalan mingguan. Microsoft Learn menyenaraikan `gpt-5-codex` penamatan
  pada 17 Mac 2027 dan `gpt-5.1` pada 13 Julai 2027, maka README akar dan `AGENTS.md` kini menyatakannya serta
  menerangkan cara beralih kepada model yang lebih baharu. `.github/scripts/check_model_lifecycle.py` membaca jadual
  penamatan Microsoft Learn, mencari setiap model yang dinamakan dalam sumber dan memberikan amaran 180 hari sebelum penamatan serta
  gagal 60 hari sebelumnya. Ia dijalankan mengikut jadual mingguan dan bukannya pada permintaan tarik. Model kursus
  sendiri tidak berubah dan masih memerlukan keputusan sebelum tarikh tersebut.
- Menjalankan Pelajaran 1–7 terhadap projek Microsoft Foundry langsung (`gpt-5.1`) dan membetulkan perkara yang ditemui.
  Klien Pelajaran 7 kini membaca Kad Ejen A2A sebelum memanggil pelayan, dan pelayan tidak lagi
  mengulangi jawapan akhir. Ujian asap langsung pertama bagi ejen terhos Pelajaran 4 menjawab permintaan
  di luar topik, jadi arahan skopnya diperketat dan keseluruhan set ujian asap kini lulus. Satu
  contoh Pelajaran 2 yang memerlukan token GitHub peribadi tidak dijalankan, dan langkah storan bawa-sendiri serta hos keupayaan
  Pelajaran 5 tidak dijalankan secara langsung.
- Menambah [Pelajaran 9: Pengoptimum Ejen](./lesson-9-agent-optimizer/README.md) (pratonton), dengan gelung pengoptimuman berasaskan penilaian dan semakan calon.
  Calon terbaik langsung meningkatkan skor yang diukur tetapi terlalu menyesuaikan diri dengan set data kecil, jadi pelajaran ini mewajibkan penilaian data diketepikan sebelum digunakan.
  Menambah
- Pelajaran 10: Rutin [pratonton](./lesson-10-routines/README.md) (, dengan pelaksanaan ejen berjadual dan)dicetuskan oleh peristiwa, sejarah pelaksanaan, pengurusan kitar hayat dan pembersihan. Rutin cron sekali jalan dan lima minit
  telah diuji secara langsung; laluan yang dicetuskan oleh peristiwa masih didokumenkan tetapi belum disahkan.
  Menambah
- Pelajaran 11: Ejen Suara [, meliputi laluan suara terurus GA](./lesson-11-voice-agents/README.md)dan batasan pratonton sekitar masa nyata, telefoni dan ciri berkaitan. Klien teks ditaip dan WAV
  telah diuji secara langsung; sambungan baharu yang bersih
  dan input mikrofon masih belum disahkan. `azd deploy` Menambah
- Pelajaran 12: Pemantauan Pengeluaran [, meliputi](./lesson-12-production-monitoring/README.md)jejak Application Insights, KQL dan penilaian berterusan. Pertanyaan akhir yang ditapis, kelantangan dan
  ralat dijalankan semula secara langsung dan mengira rentang ejen pada bahagian pelayan sekali sahaja.
  Menambah
- Pelajaran 13: CI [CD untuk Ejen/, dengan templat GitHub Actions](./lesson-13-agent-cicd/README.md)untuk semakan permintaan tarik luar talian, ujian asap peringkat pementasan, gerbang penilaian, promosi dan pemulihan.
  Arahan dimainkan semula terhadap projek sementara; pelaksanaan yang dihoskan GitHub mahupun
  tidak dijalankan.
  `azd pipeline config` Menambah
- Pelajaran 14: Memori dan Kemahiran [pratonton](./lesson-14-memory-and-skills/README.md) (, meliputi)memori merentas perbualan, pengasingan pengguna, pemadaman memori dan kemahiran boleh guna semula yang berversi. Aliran kerja
  SDK diuji secara langsung;
  operasi CLI masih belum disahkan. `azd ai skill` 2 Disember 2026

## Ditambah

### Memilih jenis ejen
- **dalam Pelajaran 1: ejen prompt Foundry, prompt berasaskan suara dan ejen terhos;** panggilan API Responses secara langsung; ejen deklaratif dan enjin tersuai Microsoft 365 Copilot; serta
  abah-abah Microsoft Copilot sebagai pilihan masa jalan, bukan jenis ejen tambahan.
  Pautan ringkas dalam Pelajaran 4–7 yang menerangkan sebab Developer Onboarding Agent menggunakan ejen terhos,
- cara toolbox merangkumi pelbagai jenis ejen, dan perbezaan subejen terbina dalam dengan rakan A2A berangkaian.
  Perbandingan pengeluaran, item senarai semak tadbir urus masa jalan dan latihan pengelasan senario
- dalam Pelajaran 5, serta pautan sumber semasa dalam setiap pelajaran.
  Diubah

### Mengesahkan kemas kini berdasarkan dokumentasi Microsoft pada
- 2 Disember 2026 **Microsoft**. Copilot harness dalam Foundry kekal dalam status
  pratonton **(dengan pilihan semasa penciptaan sahaja, tanpa sokongan)**, model bawa-sendiri dan tanpa saranan untuk pengeluaran.
  Membezakan pratonton naik taraf Copilot Studio
- yang mencipta ejen abah-abah baharu daripada ejen **(standard, dengan pilihan masa jalan Foundry yang hanya tersedia semasa penciptaan.)**, Membetulkan panduan legasi:
  Azure AI User → Foundry User
- percuma **pengesanan sentiasa aktif →**, telemetri yang dikonfigurasi secara jelas dengan kemungkinan caj, migrasi sedang berjalan → sampel yang/telah dimigrasikan, dan dakwaan Code Interpreter → sampel pengekodan model sahaja yang disertakan.
  Mengasingkan rangkaian peribadi daripada pilihan storan asas
  standard: rangkaian maya BYO menyokong kedua-duanya. Mengekalkan perbezaan antara Hosted Agent dengan Capability Host.
- Menandakan petikan SDK Toolbox terdahulu sebagai sejarah atau ilustrasi dan memautkan panduan pengurusan semasa tanpa mengubah sampel kod atau kebergantungan yang dipinkan. Menjelaskan bahawa panduan migrasi/merekodkan tandatangan SDK bulan Julai dan bukannya versi kebergantungan semasa.
  Menggantikan ruang letak pilihan pengehosan masa hadapan dalam README akar dengan gambaran keseluruhan jenis ejen dan
- menukar panduan penamatan GitHub Models kepada bentuk lampau.
  Membaiki pautan sumber ChatKit dan A2A yang telah dipindahkan, memautkan dokumentasi MCP Learn dan bukannya titik akhir
  berprogramnya, serta membuang entri pelan pelaksanaan yang tidak wujud daripada Pelajaran 4.
- Diusangkan
  Dibuang
- Aliran kerja deklaratif Foundry
  pratonton

### ditamatkan pada 1 Disember 2026 / Gunakan
- **orkestrasi berasaskan kod dengan Microsoft Agent Framework dalam ejen terhos. Ini tidak menamatkan aliran kerja Agent (Framework. Lihat panduan) migrasi perkhidmatan.** masih merupakan rujukan SDK Julai 2026, bukan panduan perubahan perkhidmatan.
  13 Julai 2026
  Ditambah [Kebersihan repositori untuk perkongsian awam](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` — memperkukuh

## dengan bahagian khusus

### Python
- **notebook** rahsia `.gitignore` sistem pengendalian
  varian fail persekitaran, / , sambil memastikan setiap / kekal dijejak. Menambah / ini, panduan ejen (penyumbang `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)dan fail kemahiran kursus. `*.env.example`
  Diubah `CHANGELOG.md`Menyediakan repositori untuk perkongsian awam: membuang pengecam peribadi dan persekitaran langsung `AGENTS.md` seperti nama akaun, projek, kumpulan sumber dan identiti/daripada dokumen yang diterbitkan, dan mengalihkan laporan analisis jurang
  pemodenan dalaman keluar daripada repositori

### ringkasan untuk pelajarnya terdapat dalam
- log perubahan ini
  (Penyegaran teknikal, istilah dan kurikulum yang lengkap, sejajar dengan platform) Microsoft Foundry 2026
  . Lihat/untuk butiran migrasi peringkat kod. (Ditambah
  Pelajaran 5 – Ejen Terhos untuk Pengeluaran).

## [2026 Foundry modernisation]

: Hosted Agents berbanding
**Capability Hosts, Cosmos DB bawa-sendiri** Storage `MIGRATION-GUIDE.md` AI Search, memori dan pengekalan thread,

### aliran kerja kelulusan Hosted MCP dan senarai semak tadbir urus.
- **Pelajaran 6 – Microsoft Toolbox** (`lesson-5-hosted-agents-production/`): takrifkan alat sekali dan tadbir uruskannya
  secara berpusat, serta sampel penggunaan yang boleh dijalankan / yang mencapai toolbox melalui satu / titik akhir MCP.
  Pelajaran 7 – Berbilang Ejen & A2A
- **: dedahkan ejen melalui protokol terbuka** (`lesson-6-toolbox/`)Agent-to-Agent
  A2A (`toolbox_agent.py`) dan gunakan ejen jauh sebagai rakan
  . Disahkan secara langsung dari hujung ke hujung.
- **Kemas kini teknikal, istilah dan kurikulum yang lengkap sejajar dengan platform** (`lesson-7-multi-agent-a2a/`)Microsoft Foundry 2026
  . Lihat (untuk butiran migrasi peringkat kod.) Menambah (`a2a_server.py`) Pelajaran 5 – Ejen Terhos untuk Pengeluaran
  (`a2a_client.py`): Hosted Agents berbanding Capability Hosts, Cosmos DB bawa-sendiri, AI Search, memori dan pengekalan thread, aliran kerja kelulusan Hosted MCP serta senarai semak tadbir urus.
- **Ejen Cadangan Tugasan** (`lesson-2-agent-development/task-recommendation-agent.py`):
  melaksanakan Senario 2 Pelajaran 1 menggunakan pelayan MCP jauh GitHub sebagai alat.
- **Skrip persediaan stor vektor** (`setup_vector_store.py`): mencipta dan mengisi stor vektor
  yang diperlukan oleh ejen carian pekerja (yang dirujuk sebelum ini tetapi tiada).
- **Ujian asap CI + gerbang statik** (`.github/workflows/smoke-test-hosted-agent.yml`): satu `static` kerja berjalan
  `py_compile` dan markdown-link-check pada setiap PR/tolak; satu `smoke` kerja menjalankan tindakan Ujian Asap AI
  terhadap ejen terhos yang telah dilancarkan (OIDC, `workflow_dispatch`).
- **Prasyarat dan panduan persediaan** ditambahkan pada setiap pelajaran dan README akar
  (Python 3.12+, `az login`, panduan model, kos & pembersihan).
- **Dokumen utama baharu**: `MIGRATION-GUIDE.md`.

### Perubahan
- **Penjenamaan semula**: *Azure AI Foundry* → **Microsoft Foundry** sepanjang kursus.
- **Migrasi SDK** kepada permukaan Microsoft Agent Framework semasa — sampel kini menggunakan
  `agent-framework` `1.2.0` dengan `FoundryChatClient` dan **Responses API**, menggantikan
  yang lebih awal `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` corak.
- **Kebergantungan yang dikunci versinya**: `requirements.txt` kini menetapkan versi `agent-framework`, `agent-framework-foundry`
  dan pakej berkaitan dan bukannya memasang prapeluaran tanpa versi tetap, menjadikan sampel boleh dihasilkan semula.
- **Pemboleh ubah persekitaran** diselaraskan merentas `deploy.py`, `agent.yaml`, `main.py` dan
  `.env.example` fail.
- Rajah seni bina README dan ejen/katalog senario ditulis semula agar sepadan dengan kod yang dihantar.

### Dibaiki
- Membetulkan pautan README akar yang rosak ke Pelajaran 4 (`lesson-4-agentdeployment`).
- Menulis README Pelajaran 3 yang sebelum ini kosong (penilaian + kebolehcerapan).
- Menggantikan `asyncio.get_event_loop().run_until_complete` dalam
  ejen cadangan pembelajaran.

### Usang / Dikeluarkan
- Mengeluarkan semua penggunaan **GPT-4o / GPT-4.1** model. Sampel sembang dan penilaian kini menggunakan
  **gpt-5.1**; sampel pengekodan menggunakan **gpt-5-codex**.
- Mendokumentasikan bahawa **GitHub Models** akan dihentikan (30 Julai 2026); kursus ini menyediakan semua model
  melalui Microsoft Foundry dan tidak bergantung pada GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->