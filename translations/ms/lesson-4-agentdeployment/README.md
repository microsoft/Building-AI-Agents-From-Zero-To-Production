# Pelajaran 4: Penggunaan Ejen dengan Microsoft Foundry Hosted Agents + ChatKit

Pelajaran ini menunjukkan cara menggunakan ejen yang menggunakan alat ke Microsoft Foundry sebagai ejen terhos dan mencipta frontend berasaskan ChatKit untuk berinteraksi dengannya.

## Seni bina

Ejen terhos ialah **tunggal `DevOnboardingAgent`** (yang berjalan pada `gpt-5.1`) yang menjawab soalan orientasi pembangun menggunakan dua alat terhos: alat **File Search** atas gedung vektor direktori pekerja dan alat **Microsoft Learn MCP** . Frontend React ChatKit berkomunikasi dengan backend FastAPI, yang memanggil ejen melalui **Responses API**.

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

1. **Projek Microsoft Foundry** di rantau yang menyokong ejen terhos dan alat yang anda gunakan
   (North Central US ialah contoh dalam kursus ini; semak [ketersediaan semasa](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** yang telah disahkan (`az login`)
3. **Azure Developer CLI** (`azd`) dengan sambungan Microsoft Foundry untuk penggunaan yang disyorkan
4. **Python 3.13** untuk persekitaran masa jalan terhos (ChatKit turut menyokong Python 3.12)dan **Node.js 22.12+** untuk Vite
5. Satu `gpt-5.1` penggunaan dan gedung vektor direktori pekerja **dalam projek yang sama**. Gunakan [skrip persediaan gedung vektor kursus](../../../setup_vector_store.py) jika perlu.
6. Peranan **Foundry Project Manager** untuk membuat penggunaan, serta akses model dan alat yang sesuai untuk identiti ejen. Lihat [kebenaran ejen terhos](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Mula Pantas

> **Mengapa ejen terhos?** Ejen gesaan membolehkan Foundry menjalankan konfigurasi model, arahan
> dan alat yang disokong; ejen terhos menjalankan kod dan rangka kerja anda sendiri.
> Kursus ini mengekalkan pemilikan penyelarasan Microsoft Agent Framework, kebergantungan dan penyerahan tugas pada masa hadapan
> sementara Foundry mengurus pengehosan.
> Penggunaan di bawah bermula dengan satu ejen orientasi yang menggunakan alat, bukannya aliran kerja berbilang ejen penuh
> daripada Pelajaran 2–3.
> Rujuk semula [Memilih jenis ejen dalam Pelajaran 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> sebelum memilih persekitaran masa jalan untuk senario anda sendiri.

### 1. Sediakan Pemboleh Ubah Persekitaran

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Gunakan Ejen Terhos

**Pilihan A: Gunakan sumber dengan `azd` (disyorkan; Docker atau registry tidak diperlukan).** Mulakan dalam
`lesson-4-agentdeployment`. Manifes menggunakan projek dan model sedia ada; jangan sediakan
projek baharu semata-mata untuk menjalankan sampel ini. Dengan `azd` 1.40.2 dan sambungan `azure.ai.agents` 1.3.1
, rangka asas Python bukan interaktif menggunakan penggunaan kod secara lalai. Templat ini
telah memilihnya: `codeConfiguration` menentukan Python 3.13 dan `main.py`. `azd deploy` memuat naik
sumber untuk binaan jauh; ia **tidak** membina Dockerfile bersebelahan. Perkhidmatan
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) mengecualikan persekitaran maya, `.env` fail
dan artifak setempat yang lain daripada muat naik. Penggunaan dan pemanggilan mungkin dikenakan caj.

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

Gunakan direktori sasaran baharu untuk `init`; jalankan arahan `azd` kemudian dan buat perubahan ejen dalam salinan yang
dimulakan itu. Gunakan ID sumber **projek** untuk `--project-id`, bukan titik akhir API HTTPS-nya.
Penggunaan membaca `azd` persekitaran, **bukan** pelajaran anda `.env`. Foundry menyuntik `FOUNDRY_PROJECT_ENDPOINT`;
nilai model dan gedung vektor dibekalkan oleh manifes. Tunggu sehingga versi anda melaporkan status
**aktif**, kemudian tetapkan `HOSTED_AGENT_NAME` dalam pelajaran `.env` kepada nama ejen yang **telah digunakan**
daripada `show`. Menggunakan semula nama ejen orang lain akan mencipta versi ejen mereka.
Untuk memeriksa titik akhir, fail sesi dan log, lihat [Mengendalikan ejen terhos yang telah digunakan
ejen](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Lihat [pengehosan dengan Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Pilihan B: Daftarkan bekas Linux anda sendiri.** Gunakan registry sedia ada. Anda memerlukan akses muat naik
dan identiti terurus projek Foundry memerlukan peranan **AcrPull** (atau **Container Registry Repository
Reader** pada registry berdaya ABAC). Lihat [keperluan dan kebenaran bekas](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Tetapkan `IMAGE_URI` dalam pelajaran `.env` kepada pelayan log masuk registry, repositori dan tag unik.
Daripada `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry menyediakan setiap versi berdaftar secara automatik. Bicep registry pilihan [registry](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
hanya mencipta ACR dan kumpulan sumber; ia tidak mengkonfigurasi Foundry atau menetapkan peranan registry.

### 3. Mulakan Backend ChatKit

Dalam **terminal baharu di akar repositori**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Pelayan memuatkan `../.env`. Lawati `http://127.0.0.1:8001/health` untuk menyemak kesediaan setempat
tanpa memanggil Foundry. Ia menggunakan identiti pembangun anda dan keluaran lalai bagi ejen yang dinamakan
apabila anda menghantar mesej. ChatKit menyimpan transkrip SQLite setempatnya sendiri dan menghantar mesej terkini
bersama setiap giliran.

### 4. Mulakan Frontend ChatKit

Dalam **terminal baharu yang lain di akar repositori**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Buka `http://localhost:3000`. Vite memproksi `/chatkit` kepada `127.0.0.1:8001`; jika anda menukar
port backend, tetapkan `BACKEND_URL` semasa memulakan Vite. Kedua-dua pelayan ialah demo setempat **untuk seorang pengguna**.
Jangan dedahkan proksi atau backend kepada pengguna lain. Persekitaran pengeluaran memerlukan pengesahan, konteks gedung khusus pengguna,
laluan same-origin `/chatkit` dan pendaftaran awam `VITE_CHATKIT_API_DOMAIN_KEY`
pada masa binaan frontend. Pelayar juga memerlukan akses kepada CDN OpenAI ChatKit.

### 5. Uji Aplikasi

Buka `http://localhost:3000` dalam pelayar anda dan cuba pertanyaan berikut:

**Carian Pekerja:**
- "Saya baru di sini! Pernahkah sesiapa bekerja di Microsoft?"
- "Siapa yang berpengalaman dengan Azure Functions?"

**Sumber Pembelajaran:**
- "Cipta laluan pembelajaran untuk Kubernetes"
- "Pensijilan apakah yang patut saya ambil untuk seni bina awan?"

**Bantuan Pengekodan:**
- "Bantu saya menulis kod Python untuk menyambung ke CosmosDB"
- "Tunjukkan cara mencipta Azure Function"

**Soalan yang merangkumi dua alat:**
- "Saya akan mula bekerja sebagai jurutera awan. Siapakah yang patut saya hubungi dan apakah yang patut saya pelajari?"

## Struktur Projek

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

## Ejen dan Alatnya

Ejen terhos ialah ejen **tunggal** (`DevOnboardingAgent`, ditakrifkan dalam `hosted-agent/main.py`) yang mengendalikan tiga domain orientasi. Daripada menyelaraskan subejen berasingan, ia menyediakan setiap keupayaan sebagai alat (atau bergantung terus pada model):

| Keupayaan | Cara pengendalian | Alat |
|-----------|------------------|------|
| **Carian dan hubungan pekerja** | File Search terhos Foundry pada gedung vektor direktori pekerja | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Pembelajaran dan latihan** | Pelayan Microsoft Learn MCP (alat MCP terhos) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Bantuan pengekodan** | Dikendalikan terus oleh `gpt-5.1` model — tiada alat luaran | — |

Ejen dicipta dengan `Agent(client=client, ...)` dan disediakan pada port 8088 dengan
`ResponsesHostServer(agent).run()`. Penyesuai hos mengendalikan sejarah Responses; klien model dalaman
tidak menyimpan salinan transkrip pendua.

> **Nota reka bentuk.** Draf awal pelajaran ini menggunakan aliran kerja `HandoffBuilder` berbilang ejen (Triage → pakar). Ejen yang diterbitkan ialah ejen tunggal yang menggunakan alat, yang lebih mudah digunakan dan difahami untuk soal jawab gaya orientasi. Untuk contoh penyelarasan berbilang ejen dan penyerahan tugas, lihat Pelajaran 2 dan Pelajaran 3.

## Ujian Asap Ejen Terhos (Gerbang CI)

Penggunaan ejen terhos yang "berjaya" hanya membuktikan bahawa satah kawalan menerima
takrifannya — ia **tidak** membuktikan bahawa ejen benar-benar menjawab. Kebergantungan yang tiada,
penghalaan model yang salah atau sambungan yang tamat tempoh boleh menyebabkan ejen kelihatan aktif tetapi tidak memberi respons.

Pelajaran ini menyertakan **ujian asap** ringan yang berfungsi sebagai gerbang pascapenggunaan yang pantas dan murah
. Ujian ini menggunakan [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action untuk menghantar gesaan POST kepada **Responses** ejen Foundry
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
dan mengesahkan teks yang dipulangkan. Ujian ini mengesan penggunaan yang rosak, regresi pengesahan,
perubahan tidak sengaja pada gesaan sistem dan kerosakan threading dalam beberapa saat.

> Ujian asap **bukan** pengganti penilaian penuh dalam
> [Pelajaran 3](../lesson-3-agent-evals/README.md) — sebaliknya, ujian ini melengkapkannya. Ujian asap menjawab soalan
> adakah *"ejen boleh dicapai, memberi respons dan mematuhi jangkaan asas gesaan?"*;
> manakala penilaian menjawab soalan *"sejauh manakah mutu respons?"*. Jalankan gerbang murah ini pada setiap penggunaan.

### Perkara yang diuji

Katalog terletak di [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
dan menguji tiga domain ejen serta pematuhan gesaan dan threading berbilang giliran:

| Ujian | Perkara yang disahkan |
|------|------------------|
| `reachability` | Ejen memberi respons dengan teks tidak kosong yang menepati skop |
| `employee-search` | Domain carian fail memberikan `200` (respons yang sihat dan bergantung pada data) |
| `learning-path` | Domain pembelajaran mengulangi topik dan menghasilkan jawapan berbentuk laluan |
| `coding-assistance` | Domain pengekodan memberikan jawapan Python berbentuk kod |
| `prompt-adherence-offtopic` | Respons mengelakkan istilah khusus resipi kek; ini proksi, bukannya penilaian mutu |
| `threading-turn-1/2` | Keadaan perbualan dikekalkan merentas giliran melalui `previous_response_id` |

### Jalankannya dalam CI

Aliran kerja [pengesahan kursus Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
menyemak tingkah laku Python, binaan frontend, pembungkusan penggunaan dan dokumentasi tanpa memerlukan akaun Azure
. Lihat [Mengesahkan sampel](../README.md#validate-the-samples) untuk arahan setempat.
Ujian asap yang disambungkan ke Azure dijalankan secara berasingan: dalam Actions, pilih **Pengesahan kursus Foundry → Jalankan
aliran kerja** pada `main`, pilih `hosted` dan halakannya kepada ejen sedia ada. Ujian ini menghantar gesaan yang dikenakan bayaran;
ia tidak menggunakan sumber.

Konfigurasikan **pemboleh ubah** dan **rahsia** repositori ini untuk tugas ujian asap:

| Jenis | Nama | Nilai |
|------|------|-------|
| Pemboleh ubah | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Pemboleh ubah | `HOSTED_AGENT_NAME` | Nama ejen yang telah digunakan (cth. `dev-onboarding` — mesti sepadan dengan penggunaan anda) |
| Rahsia | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Identiti bersekutu OIDC untuk `azure/login` |

Identiti pelaksana memerlukan peranan **Foundry User** pada skop **projek Foundry** untuk operasi Responses dan perbualan sampel ini. Nama peranan ini sebelum ini ialah
Azure AI User **; ID peranannya tidak berubah.**;
Gunakan ID peranan semasa pelancaran penamaan semula:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Jalankannya secara setempat

Anda boleh menjalankan katalog yang sama sebelum menolak perubahan. Dapatkan token satah data yang berskop kepada
`https://ai.azure.com/` dan halakan pelaksana kepada penggunaan anda:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Kod keluar: `0` semuanya lulus, `1` pengesahan gagal, `2` ralat pelaksana (katalog tidak sah / token).

## Perkara yang disahkan

Disemak pada 10 Disember 2026 terhadap projek Microsoft Foundry sementara dengan penggunaan `gpt-5.1` .

| Langkah | Hasil |
|------|--------|
| `setup_vector_store.py` menunggu pengindeksan, kemudian ejen menjawab soalan direktori pekerja | Dijalankan secara langsung |
| Ejen terhos dijalankan secara setempat: jawapan direktori berasaskan sumber dan jawapan pengekodan | Dijalankan secara langsung |
| Penggunaan sumber Pilihan A, `show`, `doctor`, dua pemanggilan dalam satu sesi yang mengingati giliran pertama | Dijalankan secara langsung dengan binaan terdahulu sambungan `azure.ai.agents` extension (beta.22) dan sekali lagi dengan `azd` 1.40.2 dan `azure.ai.agents` 1.3.1 |
| Kes asap dalam `hosted-agent/tests/smoke-tests.json` terhadap ejen yang telah digunakan | Larian pertama lulus 6 daripada 7 kerana ejen menjawab permintaan di luar topik. Arahan skop dalam `main.py` diperketat dan larian semula kemudian lulus 7 daripada 7 pada kedua-dua rantaian alat |
| Backend ChatKit terhadap ejen yang telah digunakan: respons distrim, main semula perbualan selepas dimulakan semula | Dijalankan secara langsung hanya dengan binaan sambungan terdahulu. Frontend dibina, tetapi tidak diuji melalui pelayar |
| `azd ai agent delete --force` | Dijalankan secara langsung; ejen dan versinya telah dialih keluar |
| Ujian luar talian (`hosted-agent` 2, `chatkit-server` 4), binaan kontena dan `/readiness` probe | Ujian dan binaan kontena lulus secara setempat; `/readiness` memulangkan HTTP 200 dan pemeriksaan kesihatan Docker lulus. Ini dikonfigurasikan sebagai semakan CI permintaan tarik; aliran kerja yang ditulis semula belum dijalankan di GitHub |

**Tidak dijalankan:** Pilihan B (`deploy.py` menolak ke pendaftaran anda sendiri dan mendaftarkan imej), kerja
tugas ujian asap GitHub Actions manual dan binaan kontena CI yang dihoskan GitHub.

## Penyelesaian masalah

### Ejen tidak memberikan respons
- Sahkan bahawa ejen terhos digunakan dan berjalan dalam Microsoft Foundry
- Semak bahawa `HOSTED_AGENT_NAME` sepadan dengan penggunaan anda dan versi keluaran adalah **aktif**

### Ralat stor vektor
- Pastikan `VECTOR_STORE_ID` ditetapkan dengan betul
- Sahkan bahawa stor vektor mengandungi data pekerja

### Ralat pengesahan
- Jalankan `az login` untuk menyegarkan bukti kelayakan
- Pastikan anda mempunyai akses kepada projek Microsoft Foundry

## Sumber

- [Ejen terhos Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Rangka Kerja Ejen Microsoft](https://github.com/microsoft/agent-framework)
- [Contoh dihoskan sendiri OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Tindakan GitHub Ujian Asap AI](https://github.com/marketplace/actions/ai-smoke-test)
- [Uji Ejen Microsoft Foundry dengan Ujian Asap GitHub Actions (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Gambaran keseluruhan Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Ejen gesaan dalam Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gunakan abah-abah Microsoft Copilot dengan ejen gesaan (pratonton)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman abah-abah Microsoft Copilot dan daya tahan ejen terhos](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Ejen yang dikuasakan oleh abah-abah Microsoft Copilot dalam Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan ejen deklaratif dan ejen enjin tersuai untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Penyepaduan Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kawalan akses berasaskan peranan dalam Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Langkah seterusnya

Untuk **ejen ujian khusus**, yang berjalan `azd ai agent show --output json` dalam salinan yang dimulakan
dan sahkan namanya sebelum menjalankan `azd ai agent delete --force`. Tindakan ini memadamkan **semua versi**
dan menamatkan sesi ejen. Alih keluar sebarang perbualan ujian, stor direktori pekerja
vektor **dan fail sumbernya yang dimuat naik secara berasingan** hanya jika anda menciptanya untuk latihan ini.
Alih keluar sebarang imej yang anda cipta. Padamkan kumpulan sumber makmal khusus
hanya selepas mengesahkan bahawa kumpulan itu tidak mengandungi projek, model atau data yang dikongsi. Hentikan
pelayan setempat dan padamkan `chatkit-server/chatkit_onboarding.db` jika anda tidak lagi memerlukan transkripnya.

Ejen anda berjalan pada infrastruktur terurus Microsoft. Untuk membawanya ke pengeluaran perusahaan —
mengawal lokasi penyimpanan datanya (kedaulatan data, rangkaian persendirian, Azure bawa sendiri
Cosmos DB / Storage / AI Search) dan mengawal alatnya — teruskan ke
**[Pelajaran 5: Ejen Terhos untuk Pengeluaran](../lesson-5-hosted-agents-production/README.md)**, yang
menerangkan perbezaan penting antara **Ejen Terhos** dengan **Hos Keupayaan**.

Selepas ejen digunakan, anda juga boleh [menjalankannya mengikut jadual dengan rutin](../lesson-10-routines/README.md)
(pratonton) dan [memantaunya dalam pengeluaran](../lesson-12-production-monitoring/README.md).
Untuk mengehadkan perubahan dengan ujian asap dan penilaian, kemudian mempromosikan versi yang telah diuji, lihat
[Pelajaran 13: CI/CD untuk Ejen](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->