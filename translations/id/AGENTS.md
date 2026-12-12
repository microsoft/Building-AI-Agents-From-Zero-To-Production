# AGENTS.md

Panduan untuk agen pengkodean AI (dan kontributor manusia) yang bekerja dalam repositori ini. Jika Anda adalah
agen otomatis yang membuat perubahan di sini, bacalah file ini terlebih dahulu dan ikuti.

## Apa itu repositori ini

**Membangun Agen AI dari Nol hingga Produksi** adalah kursus pembelajaran Microsoft. Kursus ini mengajarkan pengembang
untuk merancang, membangun, mengevaluasi, menyebarkan, dan mengoperasikan agen AI di **Microsoft Foundry** menggunakan
**Microsoft Agent Framework (MAF)**. Konten disusun sebagai rangkaian pelajaran, masing-masing dengan
`README.md` dan contoh Python yang dapat dijalankan.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Dokumen utama: `README.md` (mulai di sini), `MIGRATION-GUIDE.md` (detail migrasi SDK), `CHANGELOG.md`.

## Aturan emas

1. **Jangan pernah melakukan commit rahasia.** Hanya `*.env.example` file yang dilacak; file asli `.env` file tersebut
   diabaikan oleh Git. Jangan menulis endpoint, kunci, token, atau string koneksi secara hard-code dalam contoh atau dokumentasi.
2. **Jangan sentuh `translations/` atau `translated_images/`.** Semua ini dibuat secara otomatis oleh sebuah
   GitHub Action penerjemahan. Jangan pernah mengeditnya secara manual; buat perubahan sumber hanya pada file pelajaran tingkat teratas
   saja.
3. **Tidak menggunakan model yang sudah usang.** Gunakan **`gpt-5.1`** untuk chat/evaluasi dan **`gpt-5-codex`** untuk coding.
   Harap **jangan** memperkenalkan `gpt-4o`, `gpt-4.1`, atau model apa pun yang sudah dihentikan, dan jangan gunakan *GitHub Models*
   (dihentikan pada 30 Juli 2026) — semua model disediakan melalui Microsoft Foundry. Model dihentikan sesuai
   [jadwal yang dipublikasikan Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   per 10 Desember 2026, `gpt-5-codex` dihentikan pada 17 Maret 2027 dan `gpt-5.1` pada 13 Juli 2027. Proses mingguan
   `check_model_lifecycle.py` memberi peringatan 180 hari sebelumnya dan gagal 60 hari sebelumnya. Jika itu terjadi, terapkan
   penggantinya, ubah nilai default, `.env.example` file, `azure.yaml` serta dokumentasi secara bersamaan, dan ulangi
   pemeriksaan langsung pelajaran sebelum penggabungan.
4. **Gunakan antarmuka SDK terkini.** Sampel menargetkan paket komponen Agent Framework yang versinya dikunci di `requirements.txt`
   dengan `FoundryChatClient` dan **API Responses**. Jangan memperkenalkan kembali pola
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` yang lebih lama.
5. **Gunakan terminologi terkini**: *Microsoft Foundry* (bukan "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *agen yang dihosting di klaster AKS Anda sendiri (BYO AKS, pratinjau)*.

## Setup

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # contoh mengautentikasi dengan identitas pengembang Anda
cp .env.example .env         # kemudian isi endpoint proyek Foundry + model Anda
```

Persyaratan: **Python 3.12+**, **Azure CLI**, dan akses ke proyek **Microsoft Foundry**
dengan model GPT-5-series yang sudah disebarkan. Setiap README pelajaran mencantumkan prasyaratnya sendiri dan variabel lingkungan
yang dibutuhkan (lihat `.env.example` tingkat pelajaran jika tersedia).

## Menjalankan contoh

Sebagian besar contoh pelajaran-2 menjalankan **DevUI** lokal pada port khusus (misalnya 8090–8096); server A2A di pelajaran 7
mendengarkan port 9000. Periksa docstring/README masing-masing contoh untuk perintah dan port yang tepat.
Karena contoh memanggil endpoint Foundry langsung, mereka membutuhkan `.env` yang valid dan `az login`.

## Memvalidasi perubahan

Gunakan [perintah validasi di README](./README.md#validate-the-samples).
Jalankan setiap rangkaian pengujian kontrak Python di lingkungan masing-masing `requirements.txt`.

- **Gerbang statis (harus lolos sebelum commit):** kompilasi bytecode setiap contoh.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Di Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Tautan Markdown:** CI memeriksa semua Markdown sumber menggunakan lychee. Periksa jangkar lokal secara offline
  dan tautan publik dengan `.github/lychee.toml`.
- **Pengujian kontrak offline:** `tests/test_repository_contracts.py` menggagalkan build jika suatu azd
  `azure.yaml` mengarah ke proyek, titik masuk, atau Dockerfile yang tidak ada, membaca variabel yang tidak didokumentasikan oleh README atau
  `.env.example` dokumen, atau jika rangkaian pengujian tidak ada dalam matriks CI. Ini juga memindai sumber untuk
  model yang sudah dihentikan, klien lama, endpoint GitHub Models, serta pengenal aktif atau rahasia. Pesannya
  menyebutkan file dan aturan, bukan nilai yang cocok.
- **Definisi azd dan perintah yang didokumentasikan:** job `manifests` memasang ekstensi azd yang tercantum
  di `.github/azd-extensions.txt`, menjalankan `azd ai agent doctor --local-only` pada setiap `azure.yaml` yang
  ditemukannya, dan menjalankan `python .github/scripts/check_azd_docs.py`, yang memeriksa contoh Markdown dan
  GitHub Actions `run:` memblokir `azd` perintah, subperintah, dan flag yang tidak ada di
  CLI yang terpasang. Pull request menggunakan azd dan
  versi ekstensi yang dipatok; jadwal mingguan juga menjalankan rilis terbaru (`azd ext install
  microsoft.foundry`), sehingga perubahan upstream terlihat di sana sebelum sampai ke peserta. Letakkan
  `docs-check: skip` pada baris sebelum blok kode untuk mengecualikan contoh yang disengaja dari perintah yang sudah dihentikan.
  Secara lokal, pasang ekstensi yang sama, lalu jalankan skrip dari akar repositori.
- **Siklus hidup model:** pada jadwal mingguan dan eksekusi manual (tidak pada pull request, karena membaca
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` menemukan setiap nama model yang digunakan dalam
  sumber dan membandingkannya dengan jadwal penghentian Learn. Ini memberi peringatan 180 hari sebelum penghentian dan menggagalkan
  60 hari sebelumnya, atau setelah model dihentikan. Model yang dilarang oleh kursus diabaikan.
- **Pengujian smoke:** `.github/workflows/smoke-test-hosted-agent.yml` dapat memanggil deployment terhosting yang sudah ada,
  prompt default, atau deployment harness terkelola (`workflow_dispatch` di `main`, OIDC).
  Pemeriksaan PR tidak memerlukan kredensial Azure atau deployment. Pelajaran hosting AKS
  (Pelajaran 8) hanya dicakup secara offline: pengujian unit dan `azd ai agent doctor --local-only`.

CI secara otomatis menemukan `.py` file dan `azure.yaml` definisi, sehingga sampel baru tercakup tanpa mengubah
alur kerja. Suite pengujian baru (sebuah `tests/` folder di samping sebuah `requirements.txt`) memerlukan satu entri dalam
`python-samples` ; uji kontrak akan gagal sampai entri tersebut ditambahkan. Jangan commit kode yang gagal
`py_compile`.

## Konvensi commit

- Tulislah commit yang fokus dengan pesan imperatif yang jelas.
- Sertakan trailer co-author pada commit dengan bantuan agen:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Jangan commit cache yang dihasilkan, lingkungan virtual, atau file `.env` (semua diabaikan git).

## Tempat membuat perubahan spesifik

| Perubahan | Lokasi |
|--------|----------|
| Narasi kursus / teks pelajaran | `lesson-*/README.md` (hanya sumber — jangan pernah `translations/`) |
| Kode yang dapat dijalankan | `lesson-*/**.py`, `setup_vector_store.py` |
| Dependensi | `requirements.txt` file (pertahankan versi agar tetap terkunci). Dependabot membuka pembaruan mingguan yang dikelompokkan; gabungkan pembaruan tersebut hanya jika alur kerja validasi kursus berhasil |
| Dokumentasi variabel env | `.env.example`, tingkat pelajaran `.env.example` |
| CI / gerbang statis | `.github/workflows/` |
| Keterampilan kursus untuk asisten AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->