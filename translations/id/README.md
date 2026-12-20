# Membangun Agen AI dari Nol hingga Produksi

![Membangun Agen AI dari Nol hingga Produksi](../../translated_images/id/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Dukungan Multibahasa

#### Terjemahan dikelola oleh [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arab](../ar/README.md) | [Bengali](../bn/README.md) | [Bulgaria](../bg/README.md) | [Burma (Myanmar)](../my/README.md) | [Tionghoa (Sederhana)](../zh-CN/README.md) | [Tionghoa (Tradisional, Hong Kong)](../zh-HK/README.md) | [Tionghoa (Tradisional, Makau)](../zh-MO/README.md) | [Tionghoa (Tradisional, Taiwan)](../zh-TW/README.md) | [Kroasia](../hr/README.md) | [Ceko](../cs/README.md) | [Denmark](../da/README.md) | [Belanda](../nl/README.md) | [Estonia](../et/README.md) | [Finlandia](../fi/README.md) | [Prancis](../fr/README.md) | [Jerman](../de/README.md) | [Yunani](../el/README.md) | [Ibrani](../he/README.md) | [Hindi](../hi/README.md) | [Hungaria](../hu/README.md) | [Indonesia](./README.md) | [Italia](../it/README.md) | [Jepang](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Korea](../ko/README.md) | [Lituania](../lt/README.md) | [Melayu](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepali](../ne/README.md) | [Pidgin Nigeria](../pcm/README.md) | [Norwegia](../no/README.md) | [Persia (Farsi)](../fa/README.md) | [Polandia](../pl/README.md) | [Portugis (Brasil)](../pt-BR/README.md) | [Portugis (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Rumania](../ro/README.md) | [Rusia](../ru/README.md) | [Serbia (Sirilik)](../sr/README.md) | [Slowakia](../sk/README.md) | [Slovenia](../sl/README.md) | [Spanyol](../es/README.md) | [Swahili](../sw/README.md) | [Swedia](../sv/README.md) | [Tagalog (Filipino)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Turki](../tr/README.md) | [Ukraina](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnam](../vi/README.md)

> **Lebih Suka Mengkloning Secara Lokal?**
>
> Repositori ini mencakup terjemahan dalam lebih dari 50 bahasa, sehingga ukuran unduhan meningkat secara signifikan. Untuk mengkloning tanpa terjemahan, gunakan sparse checkout:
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
> Cara ini menyediakan semua yang Anda perlukan untuk menyelesaikan kursus dengan unduhan yang jauh lebih cepat.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kursus yang mengajarkan dasar-dasar Siklus Pengembangan Agen AI

[![Lisensi GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Kontributor GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Masalah GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Permintaan tarik GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR dipersilakan](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Memulai

Kursus ini mencakup pelajaran tentang dasar-dasar membangun dan menerapkan Agen AI.

Setiap pelajaran didasarkan pada pelajaran sebelumnya, jadi kami menyarankan Anda memulai dari awal dan mengikuti semuanya hingga akhir.

Jika ingin menjelajahi topik Agen AI lebih lanjut, Anda dapat melihat [Kursus Agen AI untuk Pemula](https://aka.ms/ai-agents-beginners).

### Temui Peserta Lain, Dapatkan Jawaban atas Pertanyaan Anda

Jika mengalami kendala atau memiliki pertanyaan tentang membangun Agen AI, bergabunglah dengan Saluran Discord khusus kami di [Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Yang Anda Perlukan

Pelajaran 1 dan 5 berfokus pada keputusan desain dan produksi. Pelajaran lainnya mencakup contoh yang dapat dijalankan. Anda dapat [membuat fork repositori ini](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) untuk membuat salinan Anda sendiri.

Saat ini, kursus ini menggunakan hal-hal berikut:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — sebuah proyek dengan **seri GPT-5** model (misalnya `gpt-5.1`). Jangan **pernah** menggunakan model GPT-4o / dan GPT-4.1 yang sudah dihentikan.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — masuk menggunakan `az login` sebelum menjalankan contoh apa pun
- **Python 3.12 atau yang lebih baru**

Pastikan Anda memiliki akses ke layanan-layanan ini sebelum memulai.

**Siklus hidup model:** Model Foundry dihentikan sesuai jadwal yang telah dipublikasikan. Per 10 Desember 2026, Microsoft Learn mencantumkan `gpt-5-codex` (model agen pengodean) yang dihentikan pada **17 Maret 2027** dan `gpt-5.1` pada **13 Juli 2027**; model GPT-5 dan GPT-6 yang lebih baru tersedia secara umum. Sebagian besar contoh agen teks membaca nama deployment dari variabel lingkungan seperti `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` atau `MODEL_DEPLOYMENT`; beberapa contoh mewajibkannya, sedangkan yang lain menyediakan nilai default. Untuk beralih ke model yang lebih baru, deploy model tersebut lalu ubah variabel dalam contoh atau konfigurasi agen yang disimpan. Beberapa manifes menetapkan model secara langsung, termasuk `azure.yaml`Pelajaran 8 [jadwal penghentian model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) sebelum memulai. Pemeriksaan CI mingguan akan memberikan peringatan saat model yang disebutkan dalam kursus ini mendekati masa penghentian.

### Mengembangkan di dalam Kontainer

Konfigurasi [devcontainer](../../.devcontainer/devcontainer.json) menggunakan
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` image publik dan menyediakan Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI, serta ekstensi Python dan Bicep
untuk VS Code. Konfigurasi ini juga berfungsi di GitHub Codespaces. Prefiks `3-` mengunci versi mayor
image; `3.12` mengunci versi Python ke versi yang digunakan oleh CI kursus.
Penyiapan kontainer tidak memerlukan registri privat atau login Azure.

1. Untuk pengembangan lokal, instal Docker Desktop (atau runtime lain yang kompatibel dengan Docker) serta ekstensi VS Code **Dev Containers** , lalu jalankan Docker.
2. Buka repositori ini di VS Code dan jalankan **Dev Containers: Buka Kembali di Kontainer** dari Palet Perintah, atau buat Codespace untuk repositori ini.
3. Tunggu hingga penyiapan menginstal persyaratan Python di direktori root ke dalam `/home/vscode/.venvs/course`, yang dipilih secara otomatis untuk Python dan terminal baru. Jangan aktifkan lingkungan virtual yang dibuat di sistem operasi host Anda.
4. Buat file root `.env` dari [`.env.example`](../../.env.example), pertahankan nilai yang sudah ada, lalu isi pengaturan proyek Microsoft Foundry dan model Anda.
5. Di terminal kontainer, masuk menggunakan `az login --use-device-code`. Untuk pelajaran deployment, jalankan juga `azd auth login --use-device-code`.

Ikuti petunjuk pelajaran untuk menjalankan contoh. Port DevUI **8090-8096**, port A2A
port server **9000**, dan port ChatKit **3000** dan **8001** akan diteruskan secara otomatis.
Tidak ada agen yang dijalankan dan tidak ada sumber daya Azure yang disediakan selama penyiapan kontainer.

Pelajaran 4 memiliki dependensi tambahan untuk backend, agen yang di-host, dan frontend. Ikuti
[petunjuk penyiapannya](./lesson-4-agentdeployment/README.md), dengan menggunakan lingkungan
virtual yang terpisah untuk komponen Python-nya agar masing-masing menggunakan persyaratannya sendiri.
Instal paket frontend menggunakan `npm ci`
dari direktori frontend-nya.

Python 3.12 pada kontainer pengembangan dapat menjalankan contoh kursus dan ChatKit. Untuk
runtime yang di-host itu sendiri, gunakan Dockerfile Python 3.13 atau `azd` sumber
pelajaran tersebut; keduanya memilih runtime secara terpisah dari kontainer pengembangan.

Saat menggunakan GitHub Codespaces berbasis browser, jalankan frontend dari direktori tersebut
dengan mengizinkan hostname yang diteruskan secara eksplisit menggunakan
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Kontainer dapat mengakses daemon Docker host untuk membangun image Pelajaran 4. Hanya buka repositori
tepercaya di dalamnya, karena akses Docker memberikan kendali atas daemon host.
Kredensial Azure tidak dipasang dari host Anda; masuk kembali di dalam kontainer
setelah membangunnya ulang. File `.env` yang sudah ada tidak akan pernah ditimpa oleh penyiapan kontainer.

> **💰 Biaya & pembersihan.** Pelajaran praktik membuat sumber daya Azure sungguhan — proyek Microsoft Foundry,
> deployment model, penyimpanan vektor, serta (di Pelajaran 4–6) agen yang di-host dan toolbox.
> Sumber daya ini dapat menimbulkan biaya selama masih tersedia. Setelah menyelesaikan pelajaran — atau kursus — hapus
> sumber daya yang tidak lagi Anda perlukan. Cara termudah adalah menempatkan semuanya dalam grup sumber daya khusus
> dan menghapus seluruh grup setelah selesai:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Anda juga dapat menghapus agen, penyimpanan vektor, dan toolbox satu per satu dari portal Foundry.

> **Catatan tentang model.** Kursus ini menyediakan semua model melalui **Microsoft Foundry**. Kursus ini **tidak**
> menggunakan *GitHub Models*, yang dihentikan pada **30 Juli 2026** — Microsoft Foundry adalah jalur migrasi
> resmi. Jika Anda memiliki kode lama yang memanggil GitHub Models, arahkan kode tersebut ke deployment model Foundry
> sebagai gantinya.

Mulai dengan [Memilih jenis agen](./lesson-1-agent-design/README.md#choosing-an-agent-type)
untuk membandingkan agen prompt dan agen yang di-host Foundry, harness Microsoft Copilot **(pratinjau)** di
Foundry, dan agen Microsoft 365 Copilot. Kursus ini mempertahankan
logika Developer Onboarding Agent di dalam kode Anda, sementara Foundry mengelola hosting produksinya.

Untuk melihat perbedaannya dalam kode, jalankan [lab agen prompt tersimpan dan harness terkelola](./lesson-2-agent-development/saved-agents/README.md). Agen prompt default menghasilkan daftar periksa onboarding. Contoh harness menyimpannya ke ruang kerja percakapan dan membacanya kembali pada giliran berikutnya. Gunakan [Pelajaran 4](./lesson-4-agentdeployment/README.md) jika Anda ingin Foundry menjalankan proses Python Anda sendiri. Periksa [tabel ketersediaan Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) sebelum memilih model, alat, atau runtime pratinjau.

## 🗃️ Pelajaran

| **Pelajaran**         | **Deskripsi**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Desain Agen](./lesson-1-agent-design/README.md)       | Pengantar untuk Kasus Penggunaan Agen "Developer Onboarding" kami dan cara merancang agen yang efektif  |
| [Pengembangan Agen](./lesson-2-agent-development/README.md)  | Menggunakan Microsoft Agent Framework (MAF), bangun sekumpulan agen khusus untuk membantu pengembang baru menjalani onboarding.       |
| [Evaluasi Agen](./lesson-3-agent-evals/README.md)  | Dengan menggunakan Microsoft Foundry, cari tahu seberapa baik kinerja Agen AI kami dan cara meningkatkannya. |
| [Deployment Agen](./lesson-4-agentdeployment/README.md)   | Dengan menggunakan agen yang di-host Microsoft Foundry dan OpenAI ChatKit, pelajari cara men-deploy Agen AI ke produksi.       |
| [Agen yang Di-host untuk Produksi](./lesson-5-hosted-agents-production/README.md)   | Bawa agen yang di-host ke produksi perusahaan: Agen yang Di-host vs. Capability Hosts, penyimpanan sendiri, memori, dan tata kelola.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definisikan alat sekali dan kelola secara terpusat: buat toolbox, gunakan dari agen melalui satu endpoint MCP, dan buat versi alat dengan aman.       |
| [Multi-Agen & A2A](./lesson-7-multi-agent-a2a/README.md)   | Rangkai agen sebagai layanan berjaringan: tampilkan agen melalui protokol terbuka Agent-to-Agent (A2A) dan gunakan agen jarak jauh sebagai rekan.       |
| [Agen Terhosting di AKS Anda Sendiri (Pratinjau)](./lesson-8-hosted-agents-on-aks/README.md)   | Jalankan agen terhosting di klaster Kubernetes yang Anda kelola: gunakan AKS milik sendiri, model operasi bersama, pemeriksaan awal klaster, dan panduan penerapan.       |
| [Pengoptimal Agen (Pratinjau)](./lesson-9-agent-optimizer/README.md)   | Tingkatkan agen melalui siklus berbasis evaluasi: beri skor pada baseline, biarkan Pengoptimal Agen mengusulkan kandidat, lalu tinjau dan terapkan kandidat terbaik.       |
| [Rutinitas (Pratinjau)](./lesson-10-routines/README.md)   | Jalankan agen sesuai jadwal atau sebagai respons terhadap peristiwa, baca riwayat proses, dan hapus rutinitas agar tidak lagi menggunakan token.       |
| [Agen Suara](./lesson-11-voice-agents/README.md)   | Beri agen kemampuan berbicara: buat agen suara terkelola, berbicara dengannya dari Python tanpa mikrofon, dan bahas alur peristiwa, latensi, serta keamanan.       |
| [Pemantauan Produksi](./lesson-12-production-monitoring/README.md)   | Operasikan agen setelah diluncurkan: kirim jejak ke Application Insights, kuerikan dengan KQL, dan beri skor pada lalu lintas langsung dengan evaluasi berkelanjutan (pratinjau).       |
| [CI/CD untuk Agen](./lesson-13-agent-cicd/README.md)   | Cegah kemunduran pada agen: jalankan evaluasi dan uji asap di GitHub Actions, lalu promosikan versi yang telah diuji ke produksi.       |
| [Memori dan Keterampilan (Pratinjau)](./lesson-14-memory-and-skills/README.md)   | Beri agen memori jangka panjang lintas percakapan, dan kemas keterampilan yang dapat digunakan kembali dan diberi versi untuk dilampirkan ke agen.       |


## Validasi sampel

Alur kerja validasi kursus [alur kerja validasi kursus](../../.github/workflows/smoke-test-hosted-agent.yml) berjalan pada permintaan pull, push ke `main`, dan setiap minggu. Proses mingguan mendeteksi perubahan di luar repositori ini, termasuk dependensi, rilis ekstensi azd atau Foundry baru, dan dokumentasi yang berpindah. Pekerjaan ini memerlukan akses jaringan untuk memasang paket, tetapi **tidak memerlukan akun Azure, penerapan model, PAT, atau `.env`**.

| Pemeriksaan | Jalankan ulang secara lokal |
| --- | --- |
| Perilaku sampel Python dan kompatibilitas SDK | Gunakan **lingkungan virtual terpisah** di root repositori (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, sesuai runtime-nya), dan `lesson-4-agentdeployment/chatkit-server` (3.12). Di masing-masing lingkungan, jalankan `python -m pip install -r requirements.txt`, `python -m pip check`, lalu `python -m unittest discover -v -s tests`. |
| Kontainer pengembangan | CI membangun seluruh `.devcontainer` konfigurasi, termasuk fiturnya dan `postCreateCommand`, lalu menjalankan `python -m pip check` dan rangkaian pengujian root sebagai `vscode` di lingkungan virtual kursus. Untuk mereproduksi, bangun ulang kontainer pengembangan di VS Code atau Codespaces, lalu jalankan pemeriksaan tersebut di terminalnya. Pengujian kontrak repositori juga mengharuskan versi Python-nya sesuai dengan matriks CI kursus. |
| Kontrak repositori | Bagian dari rangkaian root (`tests/test_repository_contracts.py`). Proses ini gagal jika definisi azd mengarah ke titik masuk, Dockerfile, atau folder proyek yang tidak ada, membaca variabel yang tidak didokumentasikan, atau memiliki rangkaian pengujian yang tidak dijalankan CI. Proses ini juga memindai sumber untuk mencari model yang sudah dihentikan, klien lama, serta pengenal atau rahasia aktif. |
| Frontend ChatKit | Dari `lesson-4-agentdeployment/chatkit-server/frontend`, jalankan `npm ci` dan `npm run build` dengan Node.js 22. |
| Pengemasan penerapan | CI mengompilasi Bicep registri opsional, membangun image Docker agen terhosting Lesson 4 dan AKS Lesson 8 dari persyaratan yang dipatok versinya, lalu menguji `/readiness` pada masing-masing. Proses ini menjalankan `azd ai agent doctor --local-only` dengan endpoint uji yang tidak dapat dirutekan pada setiap `azure.yaml` di dalam kursus (harness terkelola terhosting dan [di-hosting di AKS](./lesson-8-hosted-agents-on-aks/README.md) saat ini). Permintaan pull menggunakan versi azd dan ekstensi yang dipatok (`.github/azd-extensions.txt`); proses mingguan juga memasang versi terbaru dengan `azd ext install microsoft.foundry`. Proses ini tidak menerapkan agen. |
| Sintaks alur kerja | CI menjalankan actionlint pada alur kerja kursus dan templat penerapan serta evaluasi Lesson 13. Secara lokal, jalankan `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Perintah azd yang didokumentasikan | `python .github/scripts/check_azd_docs.py` memeriksa contoh Markdown dan blok GitHub Actions `run:` dan gagal jika suatu `azd` perintah, subperintah, atau bendera tidak tersedia di CLI yang terpasang. Jalankan setelah memasang ekstensi yang tercantum di `.github/azd-extensions.txt`; tidak perlu masuk. |
| Siklus hidup model | Pada proses mingguan, `python .github/scripts/check_model_lifecycle.py` membandingkan setiap model yang disebutkan dalam sumber dengan [jadwal penghentian Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Proses ini memberi peringatan 180 hari sebelum penghentian dan gagal 60 hari sebelumnya. |
| Dokumentasi dan sintaks | CI mengompilasi berkas Python yang dilacak serta memeriksa jalur lokal, jangkar, dan tautan publik dalam Markdown sumber. Terjemahan yang dihasilkan tidak diedit. |

**Yang memerlukan Azure:** pemeriksaan lokal tidak dapat memastikan bahwa model tersedia di wilayah Anda, identitas dapat membaca data Anda, atau agen memberikan jawaban yang berguna. Untuk menguji **yang sudah ada** penerapan dengan uji asap, jalankan **Validasi kursus Foundry → Jalankan alur kerja** di `main`. Pilih `hosted`, `prompt`, atau `harness` dan berikan nama agen yang sesuai. Pemeriksaan/harness memverifikasi runtime tersimpan, mengirim prompt melalui endpoint Responses yang cakupannya terbatas pada agen, mengharuskan teks selesai dan tidak kosong, lalu membersihkan percakapannya. Pemeriksaan terhosting menggunakan [kasus uji asap Lesson 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Tidak satu pun pekerjaan ini menerapkan agen.

Konfigurasikan variabel repositori `FOUNDRY_PROJECT_ENDPOINT`, dan rahasia `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` dan `AZURE_SUBSCRIPTION_ID` untuk sebuah [identitas GitHub terfederasi OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) dengan akses **Foundry User** ke proyek pengujian. Pemanggilan model dan alat dapat menimbulkan biaya. Gunakan [Lesson 3](./lesson-3-agent-evals/README.md) untuk evaluasi kualitas; uji asap yang berhasil bukanlah skor kualitas.

## 🎒 Kursus Lain

Tim kami membuat kursus lainnya! Lihat:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j untuk Pemula](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js untuk Pemula](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain untuk Pemula](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agen
[![AZD untuk Pemula](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI untuk Pemula](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP untuk Pemula](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Agen AI untuk Pemula](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Seri AI Generatif
[![AI Generatif untuk Pemula](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI Generatif (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![AI Generatif (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![AI Generatif (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Pembelajaran Inti
[![ML untuk Pemula](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Ilmu Data untuk Pemula](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI untuk Pemula](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Keamanan Siber untuk Pemula](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Pengembangan Web untuk Pemula](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT untuk Pemula](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Pengembangan XR untuk Pemula](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Seri Copilot
[![Copilot untuk Pemrograman Berpasangan dengan AI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot untuk C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Petualangan Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Kontribusi

Proyek ini menyambut kontribusi dan saran. Sebagian besar kontribusi mengharuskan Anda menyetujui
Perjanjian Lisensi Kontributor (CLA) yang menyatakan bahwa Anda berhak untuk, dan benar-benar memberikan kepada kami
hak untuk menggunakan kontribusi Anda. Untuk detailnya, kunjungi <https://cla.opensource.microsoft.com>.

Saat Anda mengirimkan permintaan pull, bot CLA akan secara otomatis menentukan apakah Anda perlu memberikan
CLA dan menandai PR dengan semestinya (misalnya, pemeriksaan status, komentar). Cukup ikuti petunjuk
yang diberikan bot. Anda hanya perlu melakukannya sekali untuk semua repositori yang menggunakan CLA kami.

Proyek ini telah mengadopsi [Kode Etik Sumber Terbuka Microsoft](https://opensource.microsoft.com/codeofconduct/).
Untuk informasi selengkapnya, lihat [FAQ Kode Etik](https://opensource.microsoft.com/codeofconduct/faq/) atau
hubungi [opencode@microsoft.com](mailto:opencode@microsoft.com) jika ada pertanyaan atau komentar tambahan.

## Merek dagang

Proyek ini mungkin memuat merek dagang atau logo untuk proyek, produk, atau layanan. Penggunaan merek dagang atau logo Microsoft yang diizinkan
tunduk pada dan harus mengikuti
[Panduan Merek Dagang & Merek Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Penggunaan merek dagang atau logo Microsoft dalam versi proyek ini yang telah dimodifikasi tidak boleh menimbulkan kebingungan atau menyiratkan sponsor dari Microsoft.
Setiap penggunaan merek dagang atau logo pihak ketiga tunduk pada kebijakan pihak ketiga tersebut.

## Mendapatkan Bantuan

Jika Anda mengalami kendala atau memiliki pertanyaan tentang pembuatan aplikasi AI, bergabunglah:

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

Jika Anda memiliki masukan tentang produk atau menemukan kesalahan saat membangun, kunjungi:

[![Forum Pengembang Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->