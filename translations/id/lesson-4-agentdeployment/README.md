# Pelajaran 4: Deployment Agen dengan Microsoft Foundry Hosted Agents + ChatKit

Pelajaran ini menunjukkan cara men-deploy agen yang menggunakan alat ke Microsoft Foundry sebagai agen yang di-host, lalu membuat frontend berbasis ChatKit untuk berinteraksi dengannya.

## Arsitektur

Agen yang di-host adalah **satu `DevOnboardingAgent`** (yang berjalan di `gpt-5.1`) yang menjawab pertanyaan orientasi developer menggunakan dua alat yang di-host: alat **File Search** pada penyimpanan vektor direktori karyawan, dan alat **Microsoft Learn MCP** . Frontend React ChatKit berkomunikasi dengan backend FastAPI, yang memanggil agen melalui **Responses API**.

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

1. **Proyek Microsoft Foundry** di wilayah yang mendukung agen yang di-host dan alat yang Anda gunakan
   (North Central US adalah contoh untuk kursus ini; periksa [ketersediaan terkini](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** yang sudah diautentikasi (`az login`)
3. **Azure Developer CLI** (`azd`) dengan ekstensi Microsoft Foundry untuk deployment yang direkomendasikan
4. **Python 3.13** untuk runtime yang di-host (ChatKit juga mendukung Python 3.12), dan **Node.js 22.12+** untuk Vite
5. Sebuah `gpt-5.1` deployment dan penyimpanan vektor direktori karyawan **di proyek yang sama**. Gunakan [skrip penyiapan penyimpanan vektor kursus](../../../setup_vector_store.py) jika diperlukan.
6. Peran **Foundry Project Manager** untuk men-deploy, serta akses model dan alat yang sesuai untuk identitas agen. Lihat [izin agen yang di-host](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Mulai Cepat

> **Mengapa menggunakan agen yang di-host?** Agen prompt memungkinkan Foundry menjalankan konfigurasi model, instruksi
> dan alat yang didukung; agen yang di-host menjalankan kode dan framework Anda sendiri.
> Dalam kursus ini, kepemilikan orkestrasi Microsoft Agent Framework, dependensi, dan serah terima di masa mendatang tetap berada pada kita,
> sementara Foundry mengelola hosting.
> Deployment di bawah ini dimulai dengan satu agen orientasi yang menggunakan alat, bukan alur kerja multi-agen lengkap
> dari Pelajaran 2–3.
> Tinjau kembali [Memilih jenis agen di Pelajaran 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> sebelum memilih runtime untuk skenario Anda sendiri.

### 1. Siapkan Variabel Lingkungan

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Deploy Agen yang Di-host

**Opsi A: Deploy sumber dengan `azd` (direkomendasikan; tidak memerlukan Docker atau registry).** Mulai di
`lesson-4-agentdeployment`. Manifest menggunakan proyek dan model yang sudah ada; jangan sediakan
proyek baru hanya untuk menjalankan sampel ini. Dengan `azd` 1.40.2 dan ekstensi `azure.ai.agents` 1.3.1
, scaffold Python noninteraktif secara default menggunakan deployment kode. Template di sini
sudah memilihnya: `codeConfiguration` menentukan Python 3.13 dan `main.py`. `azd deploy` mengunggah
sumber untuk build jarak jauh; cara ini **tidak** membangun Dockerfile yang berada di direktori yang sama. Layanan
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) mengecualikan lingkungan virtual, `.env` file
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

Gunakan direktori target baru untuk `init`; jalankan `azd` perintah berikutnya dan buat perubahan agen di salinan yang
sudah diinisialisasi. Gunakan ID sumber daya proyek **untuk** ; gunakan `--project-id`, bukan endpoint API HTTPS-nya.
Deployment membaca `azd` lingkungan, **bukan** pelajaran Anda `.env`. Foundry menyuntikkan nilai model dan penyimpanan vektor dari manifest. Tunggu hingga versi Anda melaporkan status `FOUNDRY_PROJECT_ENDPOINT`;
aktif
**lalu tetapkan**, di pelajaran `HOSTED_AGENT_NAME` ke `.env` nama agen yang di-deploy **dari**
. Menggunakan kembali nama agen orang lain akan membuat versi dari agen mereka. `show`Untuk memeriksa endpoint, file sesi, dan log, lihat
Mengoperasikan agen ter-deploy yang di-host [agen
Lihat](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
hosting dengan Agent Framework [Opsi B: Daftarkan kontainer Linux Anda sendiri](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Gunakan registry yang sudah ada. Anda memerlukan akses untuk mengirim image.** dan identitas terkelola proyek Foundry memerlukan
AcrPull **atau** (Container Registry Repository **Reader
pada registry yang mengaktifkan ABAC** . Lihat)persyaratan dan izin kontainer [Tetapkan](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
di pelajaran `IMAGE_URI` ke server login registry, repositori, dan tag unik. `.env` Dari
Foundry menyediakan setiap versi yang didaftarkan secara otomatis. Bicep registry opsional `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

registry Bicep [hanya membuat ACR dan grup sumber daya; Bicep ini tidak mengonfigurasi Foundry atau menetapkan peran registry.](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
3. Jalankan Backend ChatKit

### Di

terminal baru di root repositori **Server memuat**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

. Kunjungi `../.env`untuk memeriksa kesiapan lokal `http://127.0.0.1:8001/health` tanpa memanggil Foundry. Server menggunakan identitas developer Anda dan rilis default agen bernama tersebut
saat Anda mengirim pesan. ChatKit menyimpan transkrip SQLite lokalnya sendiri dan mengirim pesan terbaru
pada setiap giliran.
4. Jalankan Frontend ChatKit

### Di

terminal baru lainnya di root repositori **Buka**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

. Vite mem-proxy `http://localhost:3000`ke `/chatkit` ; jika Anda mengubah port `127.0.0.1:8001`backend, tetapkan
saat menjalankan Vite. Kedua server merupakan `BACKEND_URL` demo lokal untuk satu pengguna **Jangan paparkan proxy atau backend kepada pengguna lain. Lingkungan produksi memerlukan autentikasi, konteks penyimpanan khusus pengguna,**.
rute same-origin,
serta `/chatkit` publik yang terdaftar `VITE_CHATKIT_API_DOMAIN_KEY`
pada waktu build frontend. Browser juga memerlukan akses ke CDN OpenAI ChatKit.

### 5. Uji Aplikasi

Buka `http://localhost:3000` di browser Anda dan coba kueri berikut:

**Pencarian Karyawan:**
- "Saya baru di sini! Apakah ada yang pernah bekerja di Microsoft?"
- "Siapa yang berpengalaman dengan Azure Functions?"

**Sumber Belajar:**
- "Buat jalur pembelajaran untuk Kubernetes"
- "Sertifikasi apa yang sebaiknya saya ambil untuk arsitektur cloud?"

**Bantuan Pemrograman:**
- "Bantu saya menulis kode Python untuk terhubung ke CosmosDB"
- "Tunjukkan cara membuat Azure Function"

**Pertanyaan yang mencakup dua alat:**
- "Saya mulai bekerja sebagai engineer cloud. Siapa yang sebaiknya saya hubungi dan apa yang perlu saya pelajari?"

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

Agen yang di-host adalah **agen tunggal** (`DevOnboardingAgent`, yang ditentukan di `hosted-agent/main.py`) dan menangani tiga ranah orientasi. Alih-alih mengorkestrasi sub-agen terpisah, agen ini menyediakan setiap kemampuan sebagai alat (atau mengandalkan model secara langsung):

| Kemampuan | Cara penanganan | Alat |
|-----------|------------------|------|
| **Pencarian dan koneksi karyawan** | File Search ter-host Foundry pada penyimpanan vektor direktori karyawan | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Pembelajaran dan pelatihan** | Server MCP Microsoft Learn (alat MCP yang di-host) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Bantuan pemrograman** | Ditangani langsung oleh `gpt-5.1` model — tanpa alat eksternal | — |

Agen dibuat dengan `Agent(client=client, ...)` dan disajikan pada port 8088 dengan
`ResponsesHostServer(agent).run()`. Adaptor host menangani riwayat Responses; klien model di dalam
tidak menyimpan salinan transkrip yang sama.

> **Catatan desain.** Draf awal pelajaran ini menggunakan `HandoffBuilder` alur kerja multi-agen (Triage → spesialis). Agen yang dirilis adalah agen tunggal yang menggunakan alat, sehingga lebih sederhana untuk di-deploy dan dipahami untuk tanya jawab seputar orientasi. Untuk contoh orkestrasi multi-agen dan serah terima, lihat Pelajaran 2 dan Pelajaran 3.

## Uji Asap Agen yang Di-host (Gerbang CI)

Keberhasilan men-deploy agen yang di-host hanya membuktikan bahwa control plane menerima
definisi — hal itu **tidak** membuktikan bahwa agen benar-benar menjawab. Dependensi yang hilang,
perutean model yang keliru, atau koneksi kedaluwarsa dapat membuat agen tampak berhasil tetapi tidak merespons.

Pelajaran ini menyertakan **uji asap** ringan yang berfungsi sebagai gerbang pasca-deployment yang cepat dan murah
. Uji ini menggunakan [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action untuk mengirim prompt dengan POST ke endpoint Foundry **Responses** agen
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
dan memeriksa teks yang dikembalikan. Uji ini mendeteksi deployment yang rusak, regresi autentikasi,
pergeseran prompt sistem, dan kerusakan threading dalam hitungan detik.

> Uji asap **bukan** pengganti evaluasi lengkap di
> [Pelajaran 3](../lesson-3-agent-evals/README.md) — melainkan pelengkap. Uji asap
> menjawab pertanyaan *"apakah agen dapat dijangkau, merespons, dan mengikuti ekspektasi dasar prompt?"*;
> sedangkan evaluasi menjawab *"seberapa baik responsnya?"*. Jalankan gerbang murah ini setiap kali melakukan deployment.

### Yang diuji

Katalog berada di [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
dan menguji tiga ranah agen, kepatuhan terhadap prompt, serta threading multi-giliran:

| Pengujian | Yang diverifikasi |
|------|------------------|
| `reachability` | Agen merespons dengan teks yang tidak kosong dan sesuai topik |
| `employee-search` | Ranah pencarian file menghasilkan `200` (respons yang baik dan bergantung pada data) |
| `learning-path` | Ranah pembelajaran menyebutkan topik dan menghasilkan jawaban berbentuk jalur pembelajaran |
| `coding-assistance` | Ranah pemrograman menghasilkan jawaban Python berbentuk kode |
| `prompt-adherence-offtopic` | Respons tidak menggunakan istilah khusus resep kue; ini hanya proksi, bukan evaluasi kualitas |
| `threading-turn-1/2` | Status percakapan dipertahankan antar-giliran melalui `previous_response_id` |

### Jalankan di CI

Alur kerja [validasi kursus Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
memeriksa perilaku Python, build frontend, pengemasan deployment, dan dokumentasi tanpa memerlukan akun Azure
. Lihat [Memvalidasi sampel](../README.md#validate-the-samples) untuk perintah lokal.
Uji asap yang terhubung ke Azure dijalankan secara terpisah: di Actions, pilih **Foundry course validation → Run
workflow** di `main`, pilih `hosted` dan arahkan ke agen yang sudah ada. Uji ini mengirim prompt yang dikenai biaya;
uji ini tidak men-deploy sumber daya.

Konfigurasikan **variabel** dan **rahasia** repositori berikut untuk tugas uji asap:

| Jenis | Nama | Nilai |
|------|------|-------|
| Variabel | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variabel | `HOSTED_AGENT_NAME` | Nama agen yang di-deploy (mis. `dev-onboarding` — harus cocok dengan deployment Anda) |
| Rahasia | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Identitas federasi OIDC untuk `azure/login` |

Identitas runner memerlukan peran **Foundry User** pada cakupan **proyek Foundry** untuk operasi Responses dan percakapan sampel ini. Nama peran ini sebelumnya adalah
Azure AI User **ID perannya tidak berubah. Gunakan ID peran selama peluncuran perubahan nama:**;
Jalankan secara lokal

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Anda dapat menjalankan katalog yang sama sebelum mengirim perubahan. Dapatkan token data-plane dengan cakupan

dan arahkan runner ke deployment Anda:
`https://ai.azure.com/` Kode keluar:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

semua lolos, `0` assertion gagal, `1` kesalahan runner `2` katalog (token tidak valid / Yang divalidasi).

## Diperiksa pada 10 Desember 2026 terhadap proyek Microsoft Foundry sementara dengan deployment

. `gpt-5.1` Langkah

| Hasil | menunggu pengindeksan, lalu agen menjawab pertanyaan tentang direktori karyawan |
|------|--------|
| `setup_vector_store.py` Jalankan langsung | Agen yang di-host dijalankan secara lokal: jawaban direktori yang berlandaskan data dan jawaban pemrograman |
| Jalankan langsung | Deployment sumber Opsi A, |
| , dua pemanggilan dalam satu sesi yang mengingat giliran pertama `show`, `doctor`Jalankan langsung dengan build ekstensi | yang lebih lama `azure.ai.agents` beta.22 (dan sekali lagi dengan) 1.40.2 serta `azd` Kasus uji asap di `azure.ai.agents` 1.3.1 |
| terhadap agen yang di-deploy `hosted-agent/tests/smoke-tests.json` Eksekusi pertama meloloskan 6 dari 7 kasus karena agen menjawab permintaan di luar topik. Instruksi cakupan di | diperketat, lalu pengujian ulang meloloskan 7 dari 7 kasus pada kedua toolchain `main.py` Backend ChatKit terhadap agen yang di-deploy: respons streaming, pemutaran ulang percakapan setelah restart |
| Jalankan langsung hanya dengan build ekstensi yang lebih lama. Frontend berhasil di-build, tetapi tidak dijalankan melalui browser | Jalankan langsung; agen dan versinya telah dihapus |
| `azd ai agent delete --force` | Sukses |
| Pengujian offline (`hosted-agent` 2, `chatkit-server` 4), build kontainer dan `/readiness` probe | Pengujian dan build kontainer berhasil secara lokal; `/readiness` mengembalikan HTTP 200 dan pemeriksaan kesehatan Docker berhasil. Ini dikonfigurasi sebagai pemeriksaan CI pull request; alur kerja yang ditulis ulang belum dijalankan di GitHub |

**Belum dijalankan:** Opsi B (`deploy.py` mengirim ke registry Anda sendiri dan mendaftarkan image), yaitu
tugas smoke test manual GitHub Actions dan build kontainer CI yang di-host GitHub.

## Pemecahan masalah

### Agen tidak merespons
- Pastikan agen yang di-host telah di-deploy dan berjalan di Microsoft Foundry
- Pastikan `HOSTED_AGENT_NAME` sesuai dengan deployment Anda dan versi rilis sudah **aktif**

### Masalah penyimpanan vektor
- Pastikan `VECTOR_STORE_ID` diatur dengan benar
- Pastikan penyimpanan vektor berisi data karyawan

### Masalah autentikasi
- Jalankan `az login` untuk memperbarui kredensial
- Pastikan Anda memiliki akses ke proyek Microsoft Foundry

## Referensi

- [Agen yang di-host Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Contoh OpenAI ChatKit yang di-host sendiri](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Uji smoke test Microsoft Foundry Agents dengan GitHub Actions (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Ringkasan Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agen prompt di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gunakan harness Microsoft Copilot dengan agen prompt (pratinjau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman harness Microsoft Copilot dan ketahanan agen yang di-host](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agen yang didukung oleh harness Microsoft Copilot di Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan agen deklaratif dan agen mesin kustom untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrol akses berbasis peran di Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Langkah berikutnya

Untuk **agen pengujian khusus**, jalankan `azd ai agent show --output json` di salinan yang telah diinisialisasi
dan konfirmasikan namanya sebelum menjalankan `azd ai agent delete --force`. Ini menghapus **semua versi**
dan mengakhiri sesi agen. Hapus percakapan pengujian, penyimpanan vektor direktori karyawan
penyimpanan vektor **dan file sumbernya yang diunggah secara terpisah** hanya jika Anda membuatnya untuk latihan ini.
Hapus image apa pun yang Anda buat. Hapus grup sumber daya lab khusus
hanya setelah memastikan bahwa grup tersebut tidak berisi proyek, model, atau data bersama. Hentikan
server lokal dan hapus `chatkit-server/chatkit_onboarding.db` jika transkripnya tidak lagi Anda perlukan.

Agen Anda berjalan di infrastruktur yang dikelola Microsoft. Untuk menerapkannya ke produksi perusahaan —
mengendalikan lokasi penyimpanan datanya (kedaulatan data, jaringan privat, Azure milik Anda sendiri
Cosmos DB / Storage / AI Search) serta mengatur tata kelola alatnya — lanjutkan ke
**[Pelajaran 5: Agen yang Di-host untuk Produksi](../lesson-5-hosted-agents-production/README.md)**, yang
menjelaskan perbedaan penting antara **Hosted Agents** dan **Capability Hosts**.

Setelah agen di-deploy, Anda juga dapat [menjalankannya sesuai jadwal dengan rutinitas](../lesson-10-routines/README.md)
(pratinjau) dan [memantaunya di lingkungan produksi](../lesson-12-production-monitoring/README.md).
Untuk membatasi perubahan dengan uji smoke test dan evaluasi, lalu mempromosikan versi yang telah diuji, lihat
[Pelajaran 13: CI/CD untuk Agen](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->