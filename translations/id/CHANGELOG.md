# Catatan perubahan

Semua perubahan penting pada **Building AI Agents from Zero to Production** didokumentasikan di sini.

Format ini didasarkan pada [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Kursus ini merupakan kurikulum yang terus berkembang, bukan paket perangkat lunak berversi, sehingga entri dikelompokkan
berdasarkan tanggal serangkaian perubahan diterapkan, bukan berdasarkan nomor versi semantik.

## 13 Juli 2026

### Ditambahkan
- **Kerapian repositori untuk berbagi secara publik** — diperketat `.gitignore` dengan bagian khusus
  Python / notebook / rahasia / OS (varian file env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), sambil menjaga setiap `*.env.example`
  tetap terlacak. Ditambahkan ini `CHANGELOG.md`, sebuah `AGENTS.md` kontributor/panduan agen, dan keterampilan kursus
  file.

### Diubah
- Menyiapkan repositori untuk berbagi secara publik: menghapus pengenal pribadi dan lingkungan aktif
  (nama akun, proyek, grup sumber daya, dan identitas) dari dokumen yang dipublikasikan, serta memindahkan
  modernisasi/laporan analisis kesenjangan ke luar repositori (ringkasan yang ditujukan bagi peserta didik ada di
  catatan perubahan ini).

## [2026 Foundry modernisation]

Penyegaran teknis, terminologi, dan kurikulum secara menyeluruh untuk menyelaraskan kursus dengan
**Microsoft Foundry 2026** platform. Lihat `MIGRATION-GUIDE.md` untuk detail migrasi tingkat kode.

### Ditambahkan
- **Pelajaran 5 – Agen Hosted Produksi** (`lesson-5-hosted-agents-production/`): Agen Hosted vs.
  Capability Hosts, Cosmos DB milik sendiri / Penyimpanan / AI Search, memori, dan persistensi thread,
  alur kerja persetujuan Hosted MCP, serta daftar periksa tata kelola.
- **Pelajaran 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): mendefinisikan alat sekali dan mengaturnya
  secara terpusat, plus sampel konsumsi yang dapat dijalankan (`toolbox_agent.py`) yang mengakses toolbox melalui
  satu endpoint MCP.
- **Pelajaran 7 – Multi-Agen & A2A** (`lesson-7-multi-agent-a2a/`): mengekspos agen melalui protokol terbuka
  Agent-to-Agent (A2A) protokol (`a2a_server.py`) dan menggunakan agen jarak jauh sebagai rekan
  (`a2a_client.py`). Divalidasi langsung secara menyeluruh.
- **Agen Rekomendasi Tugas** (`lesson-2-agent-development/task-recommendation-agent.py`):
  mengimplementasikan Skenario 2 Pelajaran 1 dengan server MCP jarak jauh GitHub sebagai alat.
- **Skrip penyiapan vector store** (`setup_vector_store.py`): membuat dan mengisi vector store
  yang dibutuhkan agen pencarian karyawan (yang sebelumnya dirujuk tetapi tidak ada).
- **Pemeriksaan asap CI + gerbang statis** (`.github/workflows/smoke-test-hosted-agent.yml`): sebuah `static` pekerjaan menjalankan
  `py_compile` dan pemeriksaan tautan markdown pada setiap PR/push; sebuah `smoke` pekerjaan menjalankan Uji Asap AI
  action terhadap agen hosted yang telah diterapkan (OIDC, `workflow_dispatch`).
- **Prasyarat dan panduan penyiapan** ditambahkan ke setiap pelajaran dan README root
  (Python 3.12+, `az login`, panduan model, biaya & pembersihan).
- **Dokumen unggulan baru**: `MIGRATION-GUIDE.md`.

### Diubah
- **Pemberian nama ulang**: *Azure AI Foundry* → **Microsoft Foundry** di seluruh kursus.
- **Migrasi SDK** ke permukaan Microsoft Agent Framework saat ini — sampel kini menggunakan
  `agent-framework` `1.2.0` dengan `FoundryChatClient` serta **Responses API**, menggantikan
  pola `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` sebelumnya.
- **Dependensi dipatok versinya**: `requirements.txt` kini mematok versi `agent-framework`, `agent-framework-foundry`
  dan paket terkait, alih-alih memasang prarilis tanpa versi pin, sehingga sampel dapat direproduksi.
- **Variabel lingkungan** diselaraskan di seluruh `deploy.py`, `agent.yaml`, `main.py` dan
  `.env.example` file.
- Diagram arsitektur README dan/katalog skenario agen ditulis ulang agar sesuai dengan kode yang dirilis.

### Diperbaiki
- Memperbaiki tautan README root yang rusak ke Pelajaran 4 (`lesson-4-agentdeployment`).
- Menulis README Pelajaran 3 yang sebelumnya kosong (evaluasi + observabilitas).
- Mengganti pola `asyncio.get_event_loop().run_until_complete` yang sudah usang di
  agen rekomendasi pembelajaran.

### Usang / Dihapus
- Menghapus semua penggunaan model **GPT-4o / GPT-4.1** yang sudah dihentikan. Sampel chat dan evaluasi kini menggunakan
  **gpt-5.1**; sampel coding menggunakan **gpt-5-codex**.
- Mendokumentasikan bahwa **GitHub Models** akan dihentikan (30 Juli 2026); kursus menyediakan semua model
  melalui Microsoft Foundry dan tidak bergantung pada GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->