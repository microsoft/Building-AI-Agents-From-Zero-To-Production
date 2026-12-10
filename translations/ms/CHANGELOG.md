# Log perubahan

Semua perubahan ketara pada **Building AI Agents from Zero to Production** didokumenkan di sini.

Format ini berdasarkan [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Kursus ini ialah kurikulum yang sentiasa berkembang dan bukannya pakej perisian berversi, jadi entri dikelompokkan
mengikut tarikh sekumpulan perubahan digabungkan, bukannya mengikut nombor versi semantik.

## 13 Julai 2026

### Ditambah
- **Kebersihan repositori untuk perkongsian awam** — diperkukuh `.gitignore` dengan bahagian khusus
  Python / buku nota / rahsia / OS (varian fail persekitaran, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), sambil memastikan setiap `*.env.example`
  dijejak. Ditambah `CHANGELOG.md`, panduan `AGENTS.md` penyumbang/ejen dan fail kemahiran kursus
  .

### Diubah
- Menyediakan repositori untuk perkongsian awam: mengalih keluar pengecam peribadi dan persekitaran aktif
  (nama akaun, projek, kumpulan sumber dan identiti) daripada dokumen yang diterbitkan, dan memindahkan laporan analisis jurang
  pemodenan/ke luar repositori (ringkasan untuk pelajar tersedia dalam
  log perubahan ini).

## [2026 Foundry modernisation]

Penyegaran teknikal, istilah dan kurikulum yang menyeluruh, menyelaraskan kursus dengan platform
**Microsoft Foundry 2026** . Lihat `MIGRATION-GUIDE.md` untuk butiran migrasi pada peringkat kod.

### Ditambah
- **Pelajaran 5 – Ejen Dihoskan untuk Pengeluaran** (`lesson-5-hosted-agents-production/`): Ejen Dihoskan berbanding
  Hos Keupayaan, Cosmos DB milik anda sendiri / Storage / AI Search, memori dan kegigihan utas,
  aliran kerja kelulusan Hosted MCP dan senarai semak tadbir urus.
- **Pelajaran 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): takrifkan alat sekali dan tadbir urusnya
  secara berpusat, serta contoh penggunaan yang boleh dijalankan (`toolbox_agent.py`) yang mengakses toolbox melalui satu
  titik akhir MCP.
- **Pelajaran 7 – Berbilang Ejen & A2A** (`lesson-7-multi-agent-a2a/`): dedahkan ejen melalui protokol terbuka
  Agent-to-Agent (A2A) dan gunakan ejen jauh sebagai rakan setara (`a2a_server.py`) melalui protokol
  (`a2a_client.py`). Disahkan secara langsung dari hujung ke hujung.
- **Ejen Pengesyoran Tugas** (`lesson-2-agent-development/task-recommendation-agent.py`):
  melaksanakan Senario 2 Pelajaran 1 menggunakan pelayan MCP jauh GitHub sebagai alat.
- **Skrip persediaan stor vektor** (`setup_vector_store.py`): mencipta dan mengisi stor vektor
  yang diperlukan oleh ejen carian pekerja (yang sebelum ini dirujuk tetapi tiada).
- **Ujian asap CI + pintu pagar statik** (`.github/workflows/smoke-test-hosted-agent.yml`): satu `static` kerja menjalankan
  `py_compile` dan markdown-link-check pada setiap PR/push; satu `smoke` kerja menjalankan tindakan Ujian Asap AI
  terhadap ejen dihoskan yang telah digunakan (OIDC, `workflow_dispatch`).
- **Prasyarat dan panduan persediaan** ditambahkan pada setiap pelajaran dan README akar
  (Python 3.12+, `az login`, panduan model, kos dan pembersihan).
- **Dokumen utama baharu**: `MIGRATION-GUIDE.md`.

### Diubah
- **Penjenamaan semula**: *Azure AI Foundry* → **Microsoft Foundry** di seluruh kursus.
- **Migrasi SDK** kepada permukaan Microsoft Agent Framework semasa — sampel kini menggunakan
  `agent-framework` `1.2.0` bersama `FoundryChatClient` dan **Responses API**, menggantikan corak
  terdahulu `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` .
- **Kebergantungan dipinkan**: `requirements.txt` kini meminkan `agent-framework`, `agent-framework-foundry`
  serta pakej berkaitan dan bukannya memasang prapeluaran tanpa pin, menjadikan sampel boleh dihasilkan semula.
- **Pemboleh ubah persekitaran** diselaraskan merentas `deploy.py`, `agent.yaml`, `main.py` dan fail
  `.env.example` .
- Rajah seni bina README dan ejen/serta katalog senario ditulis semula agar sepadan dengan kod yang dihantar.

### Dibaiki
- Membetulkan pautan README akar yang rosak ke Pelajaran 4 (`lesson-4-agentdeployment`).
- Menulis README Pelajaran 3 yang sebelum ini kosong (penilaian + kebolehcerapan).
- Menggantikan corak `asyncio.get_event_loop().run_until_complete` yang tidak digunakan lagi dalam ejen
  pengesyoran pembelajaran.

### Tidak digunakan lagi / Dibuang
- Mengalih keluar semua penggunaan model **GPT-4o / GPT-4.1** . Sampel sembang dan penilaian kini menggunakan
  **gpt-5.1**; sampel pengekodan menggunakan **gpt-5-codex**.
- Mendokumentasikan bahawa **GitHub Models** akan dihentikan (30 Julai 2026); kursus ini menyediakan semua model
  melalui Microsoft Foundry dan tidak bergantung pada GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->