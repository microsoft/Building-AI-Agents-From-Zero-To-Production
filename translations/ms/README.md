# Membina Ejen AI dari Asas hingga Produksi

![Membina Ejen AI dari Asas hingga Produksi](../../translated_images/ms/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Sokongan Pelbagai Bahasa

#### Terjemahan diselenggarakan dengan [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arab](../ar/README.md) | [Bengali](../bn/README.md) | [Bulgaria](../bg/README.md) | [Burma (Myanmar)](../my/README.md) | [Cina (Ringkas)](../zh-CN/README.md) | [Cina (Tradisional, Hong Kong)](../zh-HK/README.md) | [Cina (Tradisional, Macau)](../zh-MO/README.md) | [Cina (Tradisional, Taiwan)](../zh-TW/README.md) | [Croatia](../hr/README.md) | [Czech](../cs/README.md) | [Denmark](../da/README.md) | [Belanda](../nl/README.md) | [Estonia](../et/README.md) | [Finland](../fi/README.md) | [Perancis](../fr/README.md) | [Jerman](../de/README.md) | [Greek](../el/README.md) | [Ibrani](../he/README.md) | [Hindi](../hi/README.md) | [Hungary](../hu/README.md) | [Indonesia](../id/README.md) | [Itali](../it/README.md) | [Jepun](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Korea](../ko/README.md) | [Lithuania](../lt/README.md) | [Melayu](./README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepal](../ne/README.md) | [Pidgin Nigeria](../pcm/README.md) | [Norway](../no/README.md) | [Parsi (Farsi)](../fa/README.md) | [Poland](../pl/README.md) | [Portugis (Brazil)](../pt-BR/README.md) | [Portugis (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Romania](../ro/README.md) | [Rusia](../ru/README.md) | [Serbia (Cyrillic)](../sr/README.md) | [Slovak](../sk/README.md) | [Slovenia](../sl/README.md) | [Sepanyol](../es/README.md) | [Swahili](../sw/README.md) | [Sweden](../sv/README.md) | [Tagalog (Filipino)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Turki](../tr/README.md) | [Ukraine](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnam](../vi/README.md)

> **Lebih suka mengklon secara setempat?**
>
> Repositori ini merangkumi terjemahan dalam lebih 50 bahasa, yang meningkatkan saiz muat turun dengan ketara. Untuk mengklon tanpa terjemahan, gunakan sparse checkout:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Ini menyediakan semua yang anda perlukan untuk menamatkan kursus dengan muat turun yang jauh lebih pantas.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kursus yang mengajar asas kitar hayat pembangunan Ejen AI

[![Lesen GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Penyumbang GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Isu GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Permintaan tarik GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Sumbangan PR dialu-alukan](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Bermula

Kursus ini mempunyai pelajaran yang merangkumi asas pembinaan dan penggunaan Ejen AI.

Setiap pelajaran dibina berdasarkan pelajaran sebelumnya, jadi kami mengesyorkan anda bermula dari awal dan mengikuti kursus sehingga tamat.

Jika anda ingin meneroka lebih lanjut tentang topik Ejen AI, anda boleh melihat [Kursus Ejen AI untuk Pemula](https://aka.ms/ai-agents-beginners).

### Temui Pelajar Lain dan Dapatkan Jawapan kepada Soalan Anda

Jika anda menghadapi kesukaran atau mempunyai sebarang soalan tentang membina Ejen AI, sertai Saluran Discord khusus kami di [Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Perkara yang Anda Perlukan

Pelajaran 1 dan 5 menumpukan pada keputusan reka bentuk dan produksi. Pelajaran lain merangkumi sampel yang boleh dijalankan. Anda boleh [mencabang repositori ini](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) untuk mencipta salinan anda sendiri.

Kursus ini menggunakan perkara berikut pada masa ini:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — projek dengan **siri GPT-5** model (contohnya `gpt-5.1`). Jangan **sekali-kali** gunakan model GPT-4o yang telah ditamatkan / dan GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — log masuk dengan `az login` sebelum menjalankan sebarang sampel
- **Python 3.12 atau lebih baharu**

Pastikan anda mempunyai akses kepada perkhidmatan ini sebelum bermula.

**Kitar hayat model:** Model Foundry ditamatkan mengikut jadual yang diterbitkan. Setakat 10 Disember 2026, Microsoft Learn menyenaraikan `gpt-5-codex` (model ejen pengekodan itu) yang akan ditamatkan pada **17 Mac 2027** dan `gpt-5.1` pada **13 Julai 2027**; Model GPT-5 dan GPT-6 yang lebih baharu tersedia secara umum. Kebanyakan sampel ejen teks membaca nama penggunaan daripada pemboleh ubah persekitaran seperti `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` atau `MODEL_DEPLOYMENT`; sesetengahnya memerlukannya, manakala yang lain menyediakan nilai lalai. Untuk beralih kepada model yang lebih baharu, gunakan model itu dan ubah pemboleh ubah sampel atau konfigurasi ejen yang disimpan. Beberapa manifes menetapkan model secara langsung, termasuk `azure.yaml`Pelajaran 8 [jadual penamatan model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) sebelum anda bermula. Semakan CI mingguan memberikan amaran apabila model yang dinamakan dalam kursus ini hampir ditamatkan.

### Membangun dalam Kontena

Konfigurasi [devcontainer](../../.devcontainer/devcontainer.json) menyediakan Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI serta sambungan Python dan Bicep
untuk VS Code. Ia juga berfungsi dalam GitHub Codespaces.

1. Untuk pembangunan setempat, pasang Docker Desktop (atau persekitaran masa jalan lain yang serasi dengan Docker) dan sambungan VS Code **Dev Containers** , kemudian mulakan Docker.
2. Buka repositori ini dalam VS Code dan jalankan **Dev Containers: Reopen in Container** daripada Palet Perintah, atau cipta Codespace untuk repositori ini.
3. Tunggu persediaan memasang keperluan Python di peringkat akar dalam `/home/vscode/.venvs/course`, yang dipilih secara automatik untuk Python dan terminal baharu. Jangan aktifkan persekitaran maya yang dicipta pada sistem pengendalian hos anda.
4. Cipta fail `.env` akar daripada [`.env.example`](../../.env.example), kekalkan sebarang nilai sedia ada dan isikan tetapan projek serta model Microsoft Foundry anda.
5. Dalam terminal kontena, log masuk dengan `az login --use-device-code`. Untuk pelajaran penggunaan, jalankan juga `azd auth login --use-device-code`.

Ikuti arahan pelajaran untuk menjalankan sampel. Port DevUI **8090-8096**, A2A
port pelayan **9000**, dan port ChatKit **3000** serta **8001** akan dimajukan secara automatik.
Tiada ejen dimulakan dan tiada sumber Azure diperuntukkan semasa persediaan kontena.

Pelajaran 4 mempunyai kebergantungan tambahan untuk bahagian belakang, ejen yang dihoskan dan bahagian hadapan. Ikuti
[arahan persediaannya](./lesson-4-agentdeployment/README.md), dengan menggunakan persekitaran maya yang berasingan
untuk komponen Pythonnya supaya setiap komponen menggunakan keperluannya sendiri.
Pasang pakej bahagian hadapan dengan `npm ci`
daripada direktori bahagian hadapannya.

Python 3.12 dalam kontena pembangunan boleh menjalankan sampel kursus dan ChatKit. Untuk
masa jalan yang dihoskan itu sendiri, gunakan Dockerfile Python 3.13 atau `azd` sumber
pelajaran tersebut; kedua-duanya memilih masa jalan secara berasingan daripada kontena pembangunan.

Apabila menggunakan GitHub Codespaces berasaskan pelayar, mulakan bahagian hadapan daripada direktori itu
dengan membenarkan nama hos yang dimajukannya secara jelas dengan menjalankan
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Kontena boleh mengakses daemon Docker hos untuk membina imej Pelajaran 4. Buka hanya
repositori yang dipercayai di dalamnya kerana akses Docker memberikan kawalan terhadap daemon hos.
Kelayakan Azure tidak dipasang daripada hos anda; log masuk semula di dalam kontena
selepas membinanya semula. Fail `.env` sedia ada tidak akan ditulis ganti oleh persediaan kontena.

> **💰 Kos dan pembersihan.** Pelajaran amali mencipta sumber Azure sebenar — projek Microsoft Foundry
> penggunaan model, stor vektor dan (dalam Pelajaran 4–6) ejen serta kotak alat yang dihoskan.
> Semua ini mungkin menimbulkan kos selagi masih wujud. Apabila anda selesai dengan sesuatu pelajaran — atau kursus ini — padamkan
> sumber yang tidak lagi diperlukan. Cara paling mudah ialah meletakkan semuanya dalam kumpulan sumber khusus
> dan memadamkan seluruh kumpulan itu apabila selesai:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Anda juga boleh memadamkan ejen, stor vektor dan kotak alat satu demi satu daripada portal Foundry.

> **Nota tentang model.** Kursus ini menyediakan semua model melalui **Microsoft Foundry**. Kursus ini **tidak**
> menggunakan *GitHub Models*, yang ditamatkan pada **30 Julai 2026** — Microsoft Foundry ialah laluan migrasi
> rasmi. Jika anda mempunyai kod lama yang memanggil GitHub Models, halakannya kepada penggunaan model Foundry
> sebaliknya.

Mulakan dengan [Memilih jenis ejen](./lesson-1-agent-design/README.md#choosing-an-agent-type)
untuk membandingkan ejen gesaan dan ejen dihoskan Foundry, harness Microsoft Copilot **(pratonton)** dalam
Foundry dan ejen Microsoft 365 Copilot. Kursus ini mengekalkan
logik Ejen Penerimaan Pembangun dalam kod anda sementara Foundry mengurus pengehosan produksinya.

Untuk melihat perbezaan dalam kod, jalankan [makmal ejen gesaan tersimpan dan harness terurus](./lesson-2-agent-development/saved-agents/README.md). Ejen gesaan lalai memulangkan senarai semak orientasi. Contoh harness menyimpannya ke ruang kerja perbualan dan membacanya semula pada giliran seterusnya. Gunakan [Pelajaran 4](./lesson-4-agentdeployment/README.md) sebaliknya apabila anda memerlukan Foundry menjalankan proses Python anda sendiri. Semak [jadual ketersediaan Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) sebelum memilih model, alat atau masa jalan pratonton.

## 🗃️ Pelajaran

| **Pelajaran**         | **Penerangan**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Reka Bentuk Ejen](./lesson-1-agent-design/README.md)       | Pengenalan kepada Kes Penggunaan Ejen "Orientasi Pembangun" kami dan cara mereka bentuk ejen yang berkesan  |
| [Pembangunan Ejen](./lesson-2-agent-development/README.md)  | Dengan menggunakan Microsoft Agent Framework (MAF), bina sekumpulan ejen khusus untuk membantu pembangun baharu menjalani proses orientasi.       |
| [Penilaian Ejen](./lesson-3-agent-evals/README.md)  | Dengan menggunakan Microsoft Foundry, ketahui prestasi Ejen AI kami dan cara untuk meningkatkannya. |
| [Penggunaan Ejen](./lesson-4-agentdeployment/README.md)   | Dengan menggunakan ejen dihoskan Microsoft Foundry dan OpenAI ChatKit, lihat cara menggunakan Ejen AI dalam produksi.       |
| [Ejen Dihoskan untuk Produksi](./lesson-5-hosted-agents-production/README.md)   | Bawa ejen yang dihoskan ke produksi perusahaan: Ejen Dihoskan berbanding Hos Keupayaan, storan pilihan sendiri, memori dan tadbir urus.       |
| [Kotak Alat Microsoft](./lesson-6-toolbox/README.md)   | Tentukan alat sekali dan tadbir urusnya secara berpusat: bina kotak alat, gunakannya daripada ejen melalui satu titik akhir MCP dan kawal versi alat dengan selamat.       |
| [Ejen Berbilang & A2A](./lesson-7-multi-agent-a2a/README.md)   | Gubah ejen sebagai perkhidmatan rangkaian: dedahkan ejen melalui protokol Agent-to-Agent terbuka (A2A) dan gunakan ejen jauh sebagai rakan setara.       |
| [Ejen Dihoskan pada AKS Anda Sendiri (Pratonton)](./lesson-8-hosted-agents-on-aks/README.md)   | Jalankan ejen dihoskan pada kluster Kubernetes yang anda kendalikan: AKS milik anda, model operasi bersama, pemeriksaan prasyarat kluster dan panduan penggunaan.       |
| [Pengoptimum Ejen (Pratonton)](./lesson-9-agent-optimizer/README.md)   | Tingkatkan ejen melalui gelung berpandukan penilaian: skor garis dasar, biarkan Pengoptimum Ejen mencadangkan calon, kemudian semak dan gunakan calon terbaik.       |
| [Rutin (Pratonton)](./lesson-10-routines/README.md)   | Jalankan ejen mengikut jadual atau sebagai tindak balas kepada peristiwa, baca sejarah larian dan padam rutin supaya ia berhenti menggunakan token.       |
| [Ejen Suara](./lesson-11-voice-agents/README.md)   | Berikan suara kepada ejen: cipta ejen suara terurus, bercakap dengannya daripada Python tanpa mikrofon, dan pelajari aliran peristiwa, kependaman serta keselamatan.       |
| [Pemantauan Pengeluaran](./lesson-12-production-monitoring/README.md)   | Kendalikan ejen selepas pelancaran: hantar surih kepada Application Insights, buat pertanyaan dengannya menggunakan KQL dan skor trafik langsung dengan penilaian berterusan (pratonton).       |
| [CI/CD untuk Ejen](./lesson-13-agent-cicd/README.md)   | Pastikan ejen tidak merosot: jalankan penilaian dan ujian asap dalam GitHub Actions dan promosikan versi yang telah diuji ke pengeluaran.       |
| [Memori dan Kemahiran (Pratonton)](./lesson-14-memory-and-skills/README.md)   | Berikan ejen memori jangka panjang merentas perbualan dan himpunkan kemahiran boleh guna semula, berversi, yang anda lampirkan pada ejen.       |


## Sahkan sampel

Aliran kerja pengesahan kursus [aliran kerja pengesahan kursus](../../.github/workflows/smoke-test-hosted-agent.yml) berjalan pada permintaan tarik, tolakan ke `main`, dan setiap minggu. Larian mingguan mengesan perubahan di luar repositori ini, termasuk kebergantungan, keluaran sambungan azd atau Foundry yang baharu, serta dokumentasi yang telah dipindahkan. Kerja ini memerlukan akses rangkaian untuk memasang pakej, tetapi **akaun Azure, penggunaan model, PAT atau akaun sebenar tidak diperlukan `.env`**.

| Semakan | Jalankan semula secara setempat |
| --- | --- |
| Tingkah laku sampel Python dan keserasian SDK | Gunakan **persekitaran maya yang berasingan** di akar repositori (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, sepadan dengan masa jalan masing-masing), dan `lesson-4-agentdeployment/chatkit-server` (3.12). Dalam setiap satu, jalankan `python -m pip install -r requirements.txt`, `python -m pip check`, kemudian `python -m unittest discover -v -s tests`. |
| Kontrak repositori | Sebahagian daripada suite akar (`tests/test_repository_contracts.py`). Ia gagal apabila takrifan azd menunjuk kepada titik masuk, Dockerfile atau folder projek yang tiada, membaca pemboleh ubah yang tidak didokumenkan, atau mempunyai suite ujian yang tidak dijalankan oleh CI. Ia juga mengimbas sumber untuk model yang telah ditamatkan, klien legasi serta pengecam atau rahsia langsung. |
| Bahagian hadapan ChatKit | Daripada `lesson-4-agentdeployment/chatkit-server/frontend`, jalankan `npm ci` dan `npm run build` dengan Node.js 22. |
| Pembungkusan penggunaan | CI menyusun Bicep pendaftaran pilihan, membina imej Docker ejen yang dihoskan Lesson 4 dan ejen AKS Lesson 8 daripada keperluan yang dipinkan, serta menguji `/readiness` pada setiap satu. Ia menjalankan `azd ai agent doctor --local-only` dengan titik akhir ujian yang tidak boleh dihalakan pada setiap `azure.yaml` dalam kursus (abah-abah terurus yang dihoskan dan [dihoskan pada AKS](./lesson-8-hosted-agents-on-aks/README.md) hari ini). Permintaan tarik menggunakan versi azd dan sambungan yang dipinkan (`.github/azd-extensions.txt`); larian mingguan turut memasang versi terkini dengan `azd ext install microsoft.foundry`. Ia tidak menggunakan ejen. |
| Sintaks aliran kerja | CI menjalankan actionlint pada aliran kerja kursus dan templat penggunaan serta penilaian Lesson 13. Secara setempat, jalankan `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Perintah azd yang didokumenkan | `python .github/scripts/check_azd_docs.py` menyemak contoh Markdown dan blok GitHub Actions `run:` akan gagal jika `azd` perintah, subperintah atau bendera tiada dalam CLI yang dipasang. Jalankannya selepas memasang sambungan yang disenaraikan dalam `.github/azd-extensions.txt`; log masuk tidak diperlukan. |
| Kitar hayat model | Dalam larian mingguan, `python .github/scripts/check_model_lifecycle.py` membandingkan setiap model yang dinamakan oleh sumber dengan [jadual penamatan Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Ia memberikan amaran 180 hari sebelum penamatan dan gagal 60 hari sebelumnya. |
| Dokumentasi dan sintaks | CI menyusun fail Python yang dijejak dan menyemak laluan setempat, sauh serta pautan awam dalam Markdown sumber. Terjemahan yang dijana tidak disunting. |

**Perkara yang memerlukan Azure:** semakan setempat tidak dapat memastikan bahawa model tersedia di rantau anda, identiti boleh membaca data anda atau ejen memberikan jawapan yang berguna. Untuk menguji secara ringkas penggunaan **sedia ada** , jalankan **Pengesahan kursus Foundry → Jalankan aliran kerja** pada `main`. Pilih `hosted`, `prompt`, atau `harness` dan berikan nama ejen yang sepadan. Gesaan/semakan abah-abah mengesahkan masa jalan yang disimpan, menghantar gesaan melalui titik akhir Responses yang dikhususkan kepada ejen, memerlukan teks yang lengkap dan tidak kosong, serta membersihkan perbualannya. Semakan ejen dihoskan menggunakan [kes ujian asap Lesson 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Tiada satu pun kerja ini menggunakan ejen.

Tetapkan pemboleh ubah repositori `FOUNDRY_PROJECT_ENDPOINT`, dan rahsia `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` dan `AZURE_SUBSCRIPTION_ID` untuk identiti GitHub berfederasi OIDC [identiti GitHub berfederasi OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) dengan akses **Pengguna Foundry** kepada projek ujian. Panggilan model dan alat mungkin dikenakan caj. Gunakan [Lesson 3](./lesson-3-agent-evals/README.md) untuk penilaian kualiti; ujian asap yang berjaya bukanlah skor kualiti.

## 🎒 Kursus Lain

Pasukan kami menghasilkan kursus lain! Lihat:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j untuk Pemula](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js untuk Pemula](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain untuk Pemula](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Ejen
[![AZD untuk Pemula](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI untuk Pemula](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP untuk Pemula](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Ejen AI untuk Pemula](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Siri AI Generatif
[![AI Generatif untuk Pemula](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI Generatif (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![AI Generatif (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![AI Generatif (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Pembelajaran Teras
[![ML untuk Pemula](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Sains Data untuk Pemula](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI untuk Pemula](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Keselamatan Siber untuk Pemula](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Pembangunan Web untuk Pemula](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT untuk Pemula](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Pembangunan XR untuk Pemula](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Siri Copilot
[![Copilot untuk Pengaturcaraan Berpasangan AI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot untuk C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Pengembaraan Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Menyumbang

Projek ini mengalu-alukan sumbangan dan cadangan. Kebanyakan sumbangan memerlukan anda bersetuju dengan
Perjanjian Lesen Penyumbang (CLA) yang mengisytiharkan bahawa anda berhak untuk memberikan, dan benar-benar memberikan kepada kami
hak untuk menggunakan sumbangan anda. Untuk butiran, lawati <https://cla.opensource.microsoft.com>.

Apabila anda menghantar permintaan tarik, bot CLA akan menentukan secara automatik sama ada anda perlu memberikan
CLA dan menandakan PR sewajarnya (contohnya, semakan status, komen). Ikuti sahaja arahan
yang diberikan oleh bot. Anda hanya perlu melakukannya sekali untuk semua repositori yang menggunakan CLA kami.

Projek ini telah menerima pakai [Tatakelakuan Sumber Terbuka Microsoft](https://opensource.microsoft.com/codeofconduct/).
Untuk mendapatkan maklumat lanjut, lihat [Soalan Lazim Tatakelakuan](https://opensource.microsoft.com/codeofconduct/faq/) atau
hubungi [opencode@microsoft.com](mailto:opencode@microsoft.com) jika ada soalan atau komen tambahan.

## Tanda dagangan

Projek ini mungkin mengandungi tanda dagangan atau logo untuk projek, produk atau perkhidmatan. Penggunaan tanda dagangan atau logo Microsoft yang dibenarkan
tertakluk pada dan mesti mematuhi
[Garis Panduan Tanda Dagangan & Jenama Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Penggunaan tanda dagangan atau logo Microsoft dalam versi projek ini yang diubah suai tidak boleh menimbulkan kekeliruan atau membayangkan penajaan oleh Microsoft.
Sebarang penggunaan tanda dagangan atau logo pihak ketiga tertakluk pada dasar pihak ketiga tersebut.

## Dapatkan Bantuan

Jika anda buntu atau mempunyai soalan tentang membina aplikasi AI, sertai:

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

Jika anda mempunyai maklum balas tentang produk atau menemui ralat semasa membina, lawati:

[![Forum Pembangun Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->