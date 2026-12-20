# Pelajaran 4: Deployment Agen dengan Microsoft Foundry Hosted Agents + ChatKit

Pelajaran ini menunjukkan cara men-deploy agen yang menggunakan alat ke Microsoft Foundry sebagai agen hosted, lalu membuat frontend berbasis ChatKit untuk berinteraksi dengannya.

## Arsitektur

Agen hosted ini adalah **tunggal `DevOnboardingAgent`** (yang berjalan di `gpt-5.1`) dan menjawab pertanyaan orientasi developer menggunakan dua alat hosted: alat **File Search** untuk vector store direktori karyawan, dan alat **Microsoft Learn MCP** . Frontend React ChatKit berkomunikasi dengan backend FastAPI, yang memanggil agen melalui **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Prasyarat

1. **Proyek Microsoft Foundry** di wilayah yang mendukung agen hosted dan alat yang Anda gunakan
   (North Central US adalah contoh yang digunakan dalam kursus ini; periksa [ketersediaan terkini](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** yang telah diautentikasi (`az login`)
3. **Azure Developer CLI** (`azd`) dengan ekstensi Microsoft Foundry untuk deployment yang direkomendasikan
4. **Python 3.13** untuk runtime hosted (ChatKit juga mendukung Python 3.12), dan **Node.js 22.12+** untuk Vite
5. Sebuah `gpt-5.1` deployment dan vector store direktori karyawan **di proyek yang sama**. Gunakan [skrip penyiapan vector store kursus](../../../setup_vector_store.py) jika diperlukan.
6. Peran **Foundry Project Manager** untuk melakukan deployment, serta akses model dan alat yang sesuai untuk identitas agen. Lihat [izin agen hosted](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Mulai Cepat

> **Mengapa agen hosted?** Agen prompt memungkinkan Foundry menjalankan konfigurasi model, instruksi
> dan alat yang didukung; agen hosted menjalankan kode dan framework Anda sendiri.
> Kursus ini mempertahankan kendali atas orkestrasi Microsoft Agent Framework, dependensi, dan serah terima di masa mendatang
> sementara Foundry mengelola hosting.
> Deployment di bawah dimulai dengan satu agen orientasi yang menggunakan alat, bukan alur kerja multiagen lengkap
> dari Pelajaran 2–3.
> Baca kembali [Memilih jenis agen di Pelajaran 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> sebelum memilih runtime untuk skenario Anda sendiri.

### 1. Siapkan Variabel Lingkungan

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Deploy Agen Hosted

**Opsi A: Deploy kode sumber dengan `azd` (direkomendasikan; tidak memerlukan Docker atau registry).** Mulai dari
`lesson-4-agentdeployment`. Manifes menggunakan proyek dan model yang sudah ada; jangan menyediakan
proyek baru hanya untuk menjalankan contoh ini. Dengan `azd` 1.40.2 dan ekstensi `azure.ai.agents` 1.3.1
, scaffold Python noninteraktif secara default menggunakan deployment kode. Templat ini
sudah memilihnya: `codeConfiguration` menetapkan Python 3.13 dan `main.py`. `azd deploy` mengunggah
kode sumber untuk build jarak jauh; opsi ini **tidak** membangun Dockerfile di sebelahnya. Berkas
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) dari layanan mengecualikan lingkungan virtual, `.env` file
dan artefak lokal lainnya dari unggahan. Deployment dan pemanggilan dapat dikenai biaya.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Gunakan direktori target baru untuk `init`; jalankan `azd` perintah berikutnya dan lakukan perubahan agen di salinan yang
telah diinisialisasi. Gunakan **ID sumber daya** proyek untuk `--project-id`, bukan endpoint API HTTPS-nya.
Deployment membaca lingkungan `azd` , bukan **lingkungan** pelajaran Anda. Foundry menyuntikkan nilai model dan vector store dari manifes `.env`ke dalamnya. `FOUNDRY_PROJECT_ENDPOINT`;
Tunggu hingga versi Anda melaporkan status
**aktif**, lalu tetapkan `HOSTED_AGENT_NAME` di pelajaran `.env` ke **nama agen yang di-deploy**
dari `show`. Menggunakan kembali nama agen orang lain akan membuat versi dari agen mereka.
Untuk memeriksa endpoint, file sesi, dan log, lihat [Mengoperasikan agen hosted yang
di-deploy](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Lihat [hosting dengan Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Opsi B: Daftarkan kontainer Linux Anda sendiri.** Gunakan registry yang sudah ada. Anda memerlukan akses untuk mengunggah
dan identitas terkelola proyek Foundry memerlukan **AcrPull** (atau peran **Container Registry Repository
Reader** pada registry yang mengaktifkan ABAC). Lihat [persyaratan dan izin kontainer](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Tetapkan `IMAGE_URI` di pelajaran `.env` ke server login registry, repositori, dan tag unik.
Dari `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry secara otomatis menyediakan setiap versi yang terdaftar. Bicep opsional [untuk registry](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
hanya membuat ACR dan grup sumber daya; Bicep ini tidak mengonfigurasi Foundry atau menetapkan peran registry.

### 3. Jalankan Backend ChatKit

Di **terminal baru di root repositori**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Server memuat `../.env`. Kunjungi `http://127.0.0.1:8001/health` untuk memeriksa kesiapan lokal
tanpa memanggil Foundry. Saat Anda mengirim pesan, server menggunakan identitas developer Anda dan rilis default agen yang disebutkan
. ChatKit menyimpan transkrip lokalnya sendiri di SQLite dan mengirim pesan terbaru
pada setiap giliran.

### 4. Jalankan Frontend ChatKit

Di **terminal baru lainnya di root repositori**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Buka `http://localhost:3000`. Vite mem-proxy `/chatkit` ke `127.0.0.1:8001`; jika Anda mengubah port
backend, tetapkan `BACKEND_URL` saat menjalankan Vite. Kedua server ini adalah demo lokal **untuk satu pengguna**.
Backend hanya menerima `/chatkit` permintaan dari origin browser yang persis sama
`http://localhost:3000` dengan jenis konten `application/json` . Permintaan yang Origin-nya tidak ada,
`null`berbeda, atau berasal dari origin yang berbeda akan ditolak, termasuk panggilan API baris perintah tanpa origin.
Pemeriksaan permintaan browser ini bukan autentikasi.
Jangan paparkan proxy atau backend kepada pengguna lain. Untuk produksi, diperlukan autentikasi, konteks store khusus pengguna,
rute same-origin, `/chatkit` dan `VITE_CHATKIT_API_DOMAIN_KEY`
publik terdaftar pada waktu build frontend. Browser juga memerlukan akses ke CDN OpenAI ChatKit.

### 5. Uji Aplikasi

Buka `http://localhost:3000` di browser Anda dan coba kueri berikut:

**Pencarian Karyawan:**
- "Saya baru di sini! Apakah ada yang pernah bekerja di Microsoft?"
- "Siapa yang berpengalaman menggunakan Azure Functions?"

**Sumber Belajar:**
- "Buat jalur belajar untuk Kubernetes"
- "Sertifikasi apa yang sebaiknya saya ambil untuk arsitektur cloud?"

**Bantuan Pemrograman:**
- "Bantu saya menulis kode Python untuk terhubung ke CosmosDB"
- "Tunjukkan cara membuat Azure Function"

**Pertanyaan yang mencakup dua alat:**
- "Saya mulai bekerja sebagai cloud engineer. Siapa yang sebaiknya saya hubungi dan apa yang perlu saya pelajari?"

## Struktur Proyek

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## Agen dan Alatnya

Agen hosted ini adalah agen **tunggal** (`DevOnboardingAgent`, yang didefinisikan di `hosted-agent/main.py`) dan menangani tiga domain orientasi. Alih-alih mengorkestrasi subagen yang terpisah, agen ini menyediakan setiap kapabilitas sebagai alat (atau mengandalkan model secara langsung):

| Kapabilitas | Cara penanganan | Alat |
|-----------|------------------|------|
| **Pencarian dan koneksi karyawan** | File Search hosted Foundry pada vector store direktori karyawan | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Pembelajaran dan pelatihan** | Server Microsoft Learn MCP (alat MCP hosted) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Bantuan pemrograman** | Ditangani langsung oleh `gpt-5.1` model — tanpa alat eksternal | — |

Agen dibuat dengan `Agent(client=client, ...)` dan disajikan pada port 8088 dengan
`ResponsesHostServer(agent).run()`. Adapter host menangani riwayat Responses; klien model di dalamnya
juga tidak menyimpan salinan transkrip.

> **Catatan desain.** Draf awal pelajaran ini menggunakan alur kerja `HandoffBuilder` multiagen (Triage → spesialis). Agen yang disertakan adalah satu agen yang menggunakan alat, sehingga lebih sederhana untuk di-deploy dan dipahami dalam tanya jawab orientasi. Untuk contoh orkestrasi multiagen dan serah terima, lihat Pelajaran 2 dan Pelajaran 3.

## Uji Asap Agen Hosted (Gerbang CI)

Keberhasilan men-deploy agen hosted hanya membuktikan bahwa control plane menerima
definisinya — itu **tidak** membuktikan bahwa agen benar-benar menjawab. Dependensi yang hilang,
perutean model yang keliru, atau koneksi kedaluwarsa dapat membuat agen tampak berhasil tetapi tidak merespons.

Pelajaran ini menyertakan **uji asap** ringan sebagai
gerbang cepat dan murah setelah deployment. Uji ini menggunakan [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action untuk mengirim prompt POST ke endpoint Foundry **Responses** milik agen
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
dan memeriksa teks yang dikembalikan. Uji ini mendeteksi deployment yang rusak, regresi autentikasi,
pergeseran prompt sistem, dan kerusakan threading dalam hitungan detik.

> Uji asap **bukan** pengganti evaluasi lengkap di
> [Pelajaran 3](../lesson-3-agent-evals/README.md) — uji asap melengkapinya. Uji asap
> menjawab pertanyaan *"apakah agen dapat dijangkau, merespons, dan mengikuti ekspektasi prompt dasar?"*;
> sedangkan evaluasi menjawab pertanyaan *"seberapa baik responsnya?"*. Jalankan gerbang murah ini pada setiap deployment.

### Apa yang diuji

Katalog berada di [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
dan menguji tiga domain agen, kepatuhan terhadap prompt, serta threading multi-giliran:

| Pengujian | Hal yang diverifikasi |
|------|------------------|
| `reachability` | Agen merespons dengan teks yang tidak kosong dan sesuai topik |
| `employee-search` | Domain pencarian file memberikan `200` (respons yang baik dan bergantung pada data) |
| `learning-path` | Domain pembelajaran mengulang topik dan menghasilkan jawaban berbentuk jalur belajar |
| `coding-assistance` | Domain pemrograman menghasilkan jawaban Python berbentuk kode |
| `prompt-adherence-offtopic` | Respons menghindari istilah khusus resep kue; ini hanya proksi, bukan evaluasi kualitas |
| `threading-turn-1/2` | Status percakapan dipertahankan antar giliran melalui `previous_response_id` |

### Jalankan di CI

Alur kerja [validasi kursus Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
memeriksa perilaku Python, build frontend, pengemasan deployment, dan dokumentasi tanpa akun Azure
. Lihat [Memvalidasi contoh](../README.md#validate-the-samples) untuk perintah lokal.
Uji asap yang terhubung ke Azure dijalankan secara terpisah: di Actions, pilih **Validasi kursus Foundry → Jalankan
workflow** pada `main`, pilih `hosted` dan arahkan ke agen yang sudah ada. Uji ini mengirim prompt yang dapat dikenai biaya;
uji ini tidak men-deploy sumber daya.

Konfigurasikan **variabel** dan **rahasia** repositori berikut untuk tugas uji asap:

| Jenis | Nama | Nilai |
|------|------|-------|
| Variabel | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variabel | `HOSTED_AGENT_NAME` | Nama agen yang di-deploy (misalnya `dev-onboarding` — harus cocok dengan deployment Anda) |
| Rahasia | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Identitas federasi OIDC untuk `azure/login` |

Identitas runner memerlukan peran **Foundry User** pada cakupan **proyek Foundry** untuk operasi Responses dan percakapan contoh ini.
Peran ini sebelumnya bernama **Azure AI User**;
ID perannya tidak berubah. Gunakan ID peran selama proses perubahan nama:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Jalankan secara lokal

Anda dapat menjalankan katalog yang sama sebelum melakukan push. Dapatkan token data plane dengan cakupan
`https://ai.azure.com/` dan arahkan runner ke deployment Anda:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Kode keluar: `0` semua pengujian lulus, `1` ada asersi yang gagal, `2` kesalahan runner (katalog tidak valid / token).

## Hal yang divalidasi

Diperiksa pada 10 Desember 2026 terhadap proyek Microsoft Foundry sementara dengan deployment `gpt-5.1` .

| Langkah | Hasil |
|------|--------|
| `setup_vector_store.py` menunggu pengindeksan, lalu agen menjawab pertanyaan tentang direktori karyawan | Dijalankan langsung |
| Agen hosted dijalankan secara lokal: jawaban direktori yang berlandaskan data dan jawaban pemrograman | Dijalankan langsung |
| Deployment kode sumber Opsi A, `show`, `doctor`, dua pemanggilan dalam satu sesi yang mengingat giliran pertama | Dijalankan langsung dengan build ekstensi `azure.ai.agents` yang lebih lama (beta.22) dan sekali lagi dengan `azd` 1.40.2 dan `azure.ai.agents` 1.3.1 |
| Kasus uji asap di `hosted-agent/tests/smoke-tests.json` terhadap agen yang di-deploy | Proses pertama lulus 6 dari 7 karena agen menjawab permintaan di luar topik. Instruksi cakupan di `main.py` diperketat, lalu pengujian ulang lulus 7 dari 7 pada kedua toolchain |
| Backend ChatKit terhadap agen yang telah diterapkan: balasan streaming, pemutaran ulang percakapan setelah mulai ulang | Jalankan secara langsung hanya dengan build ekstensi sebelumnya. Frontend telah di-build, tetapi tidak dijalankan melalui browser |
| `azd ai agent delete --force` | Jalankan secara langsung; agen dan versinya telah dihapus |
| Pengujian offline (`hosted-agent` 2, `chatkit-server` 4), build kontainer, dan `/readiness` pemeriksaan | Pengujian dan build kontainer berhasil secara lokal; `/readiness` mengembalikan HTTP 200 dan pemeriksaan kesehatan Docker berhasil. Semua ini dikonfigurasi sebagai pemeriksaan CI untuk pull request; alur kerja yang telah ditulis ulang belum dijalankan di GitHub |

**Belum dijalankan:** Opsi B (`deploy.py` mengirim ke registry Anda sendiri dan mendaftarkan image),
tugas smoke test manual GitHub Actions, dan build kontainer CI yang dihosting GitHub.

## Pemecahan masalah

### Agen tidak merespons
- Pastikan agen yang dihosting telah diterapkan dan berjalan di Microsoft Foundry
- Periksa apakah `HOSTED_AGENT_NAME` sesuai dengan deployment Anda dan apakah versi rilis sudah **aktif**

### Kesalahan vector store
- Pastikan `VECTOR_STORE_ID` telah diatur dengan benar
- Pastikan vector store berisi data karyawan

### Kesalahan autentikasi
- Jalankan `az login` untuk memperbarui kredensial
- Pastikan Anda memiliki akses ke proyek Microsoft Foundry

## Sumber daya

- [Agen yang dihosting Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Contoh Microsoft ChatKit yang dihosting sendiri](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Tindakan GitHub AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Menjalankan Smoke Test Agen Microsoft Foundry dengan GitHub Actions (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Ringkasan Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agen prompt di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Menggunakan harness Microsoft Copilot dengan agen prompt (pratinjau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman Microsoft Copilot harness dan ketahanan agen yang dihosting](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agen yang didukung Microsoft Copilot harness di Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Membandingkan agen deklaratif dan agen mesin kustom untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrol akses berbasis peran di Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Langkah selanjutnya

Untuk **agen pengujian khusus**, jalankan `azd ai agent show --output json` di salinan yang telah diinisialisasi
dan konfirmasikan namanya sebelum menjalankan `azd ai agent delete --force`. Tindakan ini menghapus **semua versi**
dan mengakhiri sesi agen. Hapus percakapan pengujian, vector store direktori karyawan
vector store **serta file sumber yang diunggah secara terpisah** hanya jika Anda membuatnya untuk latihan ini.
Hapus image apa pun yang Anda buat. Hapus grup sumber daya lab khusus
hanya setelah memastikan bahwa grup tersebut tidak berisi proyek, model, atau data bersama. Hentikan
server lokal dan hapus `chatkit-server/chatkit_onboarding.db` jika transkripnya tidak lagi Anda perlukan.

Agen Anda berjalan di infrastruktur yang dikelola Microsoft. Untuk membawanya ke lingkungan produksi perusahaan —
mengendalikan lokasi penyimpanan datanya (kedaulatan data, jaringan privat, Azure Anda sendiri
Cosmos DB / Storage / AI Search) serta mengatur alatnya — lanjutkan ke
**[Pelajaran 5: Agen Terhosting untuk Produksi](../lesson-5-hosted-agents-production/README.md)**, yang
menjelaskan perbedaan penting antara **Agen Terhosting** dan **Capability Host**.

Setelah agen diterapkan, Anda juga dapat [menjalankannya sesuai jadwal dengan rutinitas](../lesson-10-routines/README.md)
(pratinjau) dan [memantaunya di lingkungan produksi](../lesson-12-production-monitoring/README.md).
Untuk membatasi perubahan dengan smoke test dan evaluasi, lalu mempromosikan versi yang telah diuji, lihat
[Pelajaran 13: CI/CD untuk Agen](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->