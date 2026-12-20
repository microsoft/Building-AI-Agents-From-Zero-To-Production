# AGENTS.md

Panduan untuk ejen pengekodan AI (dan penyumbang manusia) yang bekerja dalam repositori ini. Jika anda adalah
ejen automatik yang membuat perubahan di sini, baca fail ini dahulu dan ikutinya.

## Apa itu repositori ini

**Membina Ejen AI dari Kosong ke Penghasilan** adalah kursus pembelajaran Microsoft. Ia mengajar pembangun
untuk mereka bentuk, membina, menilai, melaksanakan dan mengendalikan ejen AI pada **Microsoft Foundry** menggunakan
**Microsoft Agent Framework (MAF)**. Kandungan disusun sebagai satu siri pelajaran, setiap satu dengan
`README.md` dan contoh Python yang boleh dijalankan.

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

Dokumen utama: `README.md` (mula di sini), `MIGRATION-GUIDE.md` (perincian migrasi SDK), `CHANGELOG.md`.

## Peraturan emas

1. **Jangan sekali-kali commit rahsia.** Hanya `*.env.example` fail dijejak; fail sebenar `.env` fail
   diabaikan oleh git. Jangan tetapkan endpoint, kunci, token atau rentetan sambungan secara keras dalam sampel atau dokumentasi.
2. **Jangan sentuh `translations/` atau `translated_images/`.** Semua ini dijana secara automatik oleh
   Tindakan GitHub untuk terjemahan. Jangan suntingnya secara manual; buat perubahan sumber hanya dalam fail pelajaran peringkat teratas
   sahaja.
3. **Tiada model yang tidak digunakan lagi.** Gunakan **`gpt-5.1`** untuk sembang/penilaian dan **`gpt-5-codex`** untuk pengekodan.
   Jangan **sekali-kali** memperkenalkan `gpt-4o`, `gpt-4.1`, atau mana-mana model yang telah ditamatkan, dan jangan gunakan *GitHub Models*
   (ditamatkan pada 30 Julai 2026) — semua model disediakan melalui Microsoft Foundry. Model ditamatkan mengikut
   [jadual yang diterbitkan oleh Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   setakat 10 Disember 2026, `gpt-5-codex` akan ditamatkan pada 17 Mac 2027 dan `gpt-5.1` pada 13 Julai 2027. Pelaksanaan mingguan
   `check_model_lifecycle.py` memberi amaran 180 hari lebih awal dan gagal 60 hari lebih awal. Apabila hal ini berlaku, gunakan
   pengganti, ubah nilai lalai, `.env.example` fail, `azure.yaml` dan dokumentasi bersama-sama, serta ulangi pemeriksaan langsung pelajaran
   sebelum menggabungkan perubahan.
4. **Gunakan permukaan SDK semasa.** Sampel menyasarkan pakej komponen Agent Framework yang versinya dikunci dalam `requirements.txt`
   dengan `FoundryChatClient` serta **Responses API**. Jangan perkenalkan semula corak lama
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` corak.
5. **Pastikan istilah sentiasa terkini**: *Microsoft Foundry* (bukan "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *ejen dihoskan pada kluster AKS anda sendiri (BYO AKS, pratonton)*.

## Persediaan

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # sampel mengesahkan dengan identiti pembangun anda
cp .env.example .env         # kemudian isi titik hujung projek Foundry + model anda
```

Keperluan: **Python 3.12+**, **Azure CLI**, dan akses ke projek **Microsoft Foundry**
dengan model siri GPT-5 yang sudah dipasang. Setiap README pelajaran menyenaraikan prasyarat dan pemboleh ubah persekitaran
yang diperlukan (rujuk `.env.example` pada tahap pelajaran jika ada).

## Menjalankan contoh

Kebanyakan contoh pelajaran-2 melancarkan **DevUI** tempatan pada port khusus (contohnya 8090–8096); pelayan A2A
dalam pelajaran 7 mendengar pada port 9000. Semak docstring / README setiap contoh untuk arahan tepat
dan port. Oleh kerana contoh memanggil titik akhir Foundry yang hidup, mereka memerlukan `.env` yang sah dan `az login`.

## Mengesahkan perubahan

Gunakan [arahan pengesahan dalam README](./README.md#validate-the-samples).
Jalankan setiap suite kontrak Python dalam persekitarannya sendiri untuk `requirements.txt`.

- **Pemeriksaan statik (mesti lulus sebelum komit):** lakukan byte-compile pada setiap sampel.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Dalam Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Pautan Markdown:** CI menyemak semua Markdown sumber menggunakan lychee. Semak sauh tempatan di luar talian
  dan pautan awam dengan `.github/lychee.toml`.
- **Ujian kontrak luar talian:** `tests/test_repository_contracts.py` menyebabkan binaan gagal apabila azd
  `azure.yaml` merujuk projek, titik masuk atau Dockerfile yang tiada, membaca pemboleh ubah yang tidak didokumenkan dalam README atau
  `.env.example` dokumentasi, atau apabila suite ujian tiada dalam matriks CI. Ia turut mengimbas sumber untuk
  model yang telah ditamatkan, klien legasi, titik akhir GitHub Models serta pengecam atau rahsia aktif. Mesejnya
  menyatakan nama fail dan peraturan, bukan nilai yang sepadan.
- **Takrifan azd dan arahan yang didokumenkan:** kerja `manifests` CI memasang sambungan azd yang disenaraikan
  dalam `.github/azd-extensions.txt`menjalankan `azd ai agent doctor --local-only` pada setiap `azure.yaml` yang
  ditemui, dan menjalankan `python .github/scripts/check_azd_docs.py`, yang menyemak contoh Markdown dan
  GitHub Actions `run:` menyekat blok bagi `azd` arahan, subarahan dan bendera yang tiada dalam CLI yang dipasang
  CLI. Permintaan tarik menggunakan versi azd dan
  sambungan yang dipinkan; jadual mingguan turut menjalankan keluaran terkini (`azd ext install
  microsoft.foundry`), supaya perubahan huluan muncul di sana sebelum sampai kepada pelajar. Letakkan
  `docs-check: skip` pada baris sebelum blok kod untuk mengecualikan contoh arahan lama yang disengajakan.
  Secara setempat, pasang sambungan yang sama, kemudian jalankan skrip dari akar repositori.
- **Kitar hayat model:** mengikut jadual mingguan dan semasa larian manual (bukan pada permintaan tarik, kerana ia membaca
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` mengesan setiap nama model yang digunakan dalam
  sumber dan membandingkannya dengan jadual penamatan Learn. Ia memberikan amaran 180 hari sebelum penamatan dan menggagalkan binaan
  60 hari sebelum penamatan, atau sebaik sahaja model ditamatkan. Model yang dilarang oleh kursus diabaikan.
- **Ujian asap:** `.github/workflows/smoke-test-hosted-agent.yml` boleh memanggil penggunaan terhos sedia ada,
  gesaan lalai atau penggunaan harness terurus (`workflow_dispatch` pada `main`, OIDC).
  Pemeriksaan permintaan tarik tidak memerlukan kelayakan Azure atau penggunaan. Pelajaran pengehosan AKS
  (Pelajaran 8) diliputi di luar talian sahaja: ujian unit dan `azd ai agent doctor --local-only`.

CI mengesan secara automatik `.py` fail dan `azure.yaml` takrifan, jadi sampel baharu diliputi tanpa mengedit
aliran kerja. Suite ujian baharu (satu `tests/` folder bersebelahan dengan satu `requirements.txt`) memerlukan satu entri dalam
`python-samples` matriks; ujian kontrak gagal sehingga ia ditambahkan. Jangan komitkan kod yang gagal
`py_compile`.

## Konvensyen komit

- Tulis komit fokus dengan mesej yang jelas dan imperatif.
- Sertakan trailer pengarang bersama pada komit yang dibantu ejen:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Jangan komit cache yang dijana, persekitaran maya, atau fail `.env` (semuanya diabaikan git).

## Tempat membuat perubahan tertentu

| Perubahan | Lokasi |
|--------|----------|
| Naratif kursus / teks pelajaran | `lesson-*/README.md` (sumber sahaja — jangan sekali-kali `translations/`) |
| Kod boleh dijalankan | `lesson-*/**.py`, `setup_vector_store.py` |
| Kebergantungan | `requirements.txt` fail (pastikan versi kekal dikunci). Dependabot membuka kemas kini berkumpulan setiap minggu; gabungkannya hanya apabila aliran kerja pengesahan kursus lulus |
| Dokumentasi pemboleh ubah persekitaran | `.env.example`, pada peringkat pelajaran `.env.example` |
| CI / pintu semakan statik | `.github/workflows/` |
| Kemahiran kursus untuk pembantu AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->