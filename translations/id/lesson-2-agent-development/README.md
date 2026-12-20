# Pelajaran 2 Pengembangan Agen

Pada Pelajaran 1, Anda memetakan pertanyaan orientasi karyawan ke berbagai alat. Di sini, Anda akan mengonfigurasi agen lokal pertama, memverifikasi jawaban menggunakan direktori karyawan, dan melihat cara koordinator meneruskan permintaan ke agen spesialis.

## Petunjuk Alat dan Penyiapan

### Microsoft Foundry

Sampel berjalan dalam proses Python Anda dan menggunakan [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) untuk inferensi model dan alat yang dihosting. Membuka DevUI-nya tidak menerapkan agen. Mengirim pesan dan menyimpan file dapat menimbulkan biaya.

### Model OpenAI

Sampel kode agen dalam kursus ini dikonfigurasi untuk menggunakan model OpenAI melalui [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Ikuti [Menyiapkan sumber daya Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) untuk menerapkan `gpt-5.1` untuk obrolan. Untuk permintaan coding, terapkan juga `gpt-5-codex` di proyek yang sama. Catat **nama deployment**, yang tidak harus sama dengan nama model.

### Microsoft Agent Framework

Seperti yang disebutkan sebelumnya, kita akan menggunakan [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) untuk membuat dan mengorkestrasi Agen AI kita.

Dari root repositori, buat lingkungan virtual dengan **Python 3.12 atau yang lebih baru** dan aktifkan. Lalu instal paket kursus yang versinya telah ditetapkan:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Lakukan autentikasi dengan Azure

Agen melakukan autentikasi ke Microsoft Foundry menggunakan kredensial Azure CLI Anda
(`AzureCliCredential`), jadi Anda harus masuk sebelum menjalankan sampel apa pun:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Pastikan akun Anda memiliki peran **Foundry User** di proyek Foundry agar dapat membuat
dan menguji agen. Sebelumnya, peran ini disebut **Azure AI User**; ID peran dan izin intinya
tidak berubah. Lihat [kontrol akses berbasis peran Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
jika portal masih menampilkan nama lama selama proses penggantian nama.

### Menyiapkan Variabel .env

Untuk menjalankan sampel kode dalam kursus ini, Anda perlu membuat `.env` file di direktori root proyek ini. 

Agar lebih mudah, Anda dapat menyalin `.env.example` file yang disediakan:

```bash
cp .env.example .env
``` 

Isi pengaturan deployment berikut:

| Variabel | Keterangan | Lokasi |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Endpoint proyek **Foundry Anda** yang diakhiri dengan `/api/projects/<project>` | Portal Foundry → proyek Anda → **Ringkasan** → *Endpoint* |
| `FOUNDRY_MODEL` | Nama deployment model yang digunakan agen Anda (misalnya `gpt-5.1`) | Portal Foundry → **Model + endpoint** |
| `FOUNDRY_CODING_MODEL` | Deployment yang digunakan untuk coding (secara default adalah `gpt-5-codex`) | Proyek yang sama → **Model + endpoint** |

### Membuat vector store karyawan

Agen karyawan, alur serah-terima, dan Pelajaran 3 mencari direktori karyawan yang tersimpan dalam
Microsoft Foundry **vector store**. Buat sekali, lalu salin ID yang ditampilkan ke dalam `.env`
sebagai `VECTOR_STORE_ID` (dijalankan dari root repositori agar mengenali `.env`):

```bash
python setup_vector_store.py
```

Kedua cara penyiapan mengunggah [`data/employees.md`](../data/employees.md) yang sama ke store baru; jalankan salah satu saja. Jika Anda menggunakan akun penyimpanan sendiri, periksa [izin pencarian file](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), termasuk **Storage Blob Data Contributor** untuk pengunggahan.

### Menjalankan sampel

Setiap agen menjalankan DevUI lokalnya sendiri. Contohnya:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Buka `http://localhost:8090`. Jika DevUI meminta token bearer, tempelkan **token DevUI lokal** dari terminal, bukan kredensial Azure atau GitHub Anda. Coba “Who manages the AI Engineering Team?” lalu cocokkan jawabannya dengan [`data/employees.md`](../data/employees.md). Hentikan server dengan Ctrl+C. Gunakan kembali vector store untuk Pelajaran 3; hapus store dan file yang diunggah dari proyek setelah Anda menyelesaikan kursus.

## Agen dalam pelajaran ini

Setiap sampel adalah agen mandiri yang dibuat dengan Microsoft Agent Framework. Secara bersama-sama, agen-agen ini
menerapkan skenario yang Anda rancang dalam [Pelajaran 1](../lesson-1-agent-design/README.md):

| Sampel | Skenario Pelajaran 1 | Alat yang digunakan | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Skenario 1 — Pencarian Karyawan | Foundry yang dihosting **pencarian file** pada vector store | 8090 |
| `task-recommendation-agent.py` | Skenario 2 — Rekomendasi Tugas | **GitHub MCP** server (alat MCP yang dihosting) | 8095 |
| `azure-learning-agent.py` | Skenario 3 — Asisten Kode (riset) | **Microsoft Learn MCP** server (alat MCP yang dihosting) | 8092 |
| `coding-agent.py` | Skenario 3 — Asisten Kode (coding) | Model coding secara langsung; tanpa alat Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agen pendukung | Learn MCP + penalaran | 8091 |
| `agent-orchestration.py` | Merutekan pertanyaan tentang orang, pembelajaran, dan coding (tidak memanggil GitHub) | Multi-agen **serah-terima** orkestrasi | 8094 |

Untuk mencoba serah-terima, jalankan `python lesson-2-agent-development/agent-orchestration.py` dan buka port 8094. Tanyakan “Show me a Python example of an HTTP-triggered Azure Function.” Perhatikan proses triase yang meneruskan permintaan ke agen pembelajaran untuk dokumentasi, lalu ke agen coding untuk cuplikan kode. Tinjau kode yang dihasilkan sebelum menjalankannya sendiri.

> **Catatan tentang Agen Rekomendasi Tugas.** `task-recommendation-agent.py` memerlukan
> `GITHUB_PERSONAL_ACCESS_TOKEN` token di `.env` (buat satu di
> <https://github.com/settings/personal-access-tokens/new>). Agen ini membaca
> commit GitHub terbaru dan masalah terbuka dalam repositori yang Anda tentukan. Gunakan token
> dengan akses baca-saja ke **Contents** dan **Issues** hanya pada repositori yang diinginkan.
> Agen meneruskan token melalui Foundry ke GitHub. Jangan tempelkan token ke DevUI.

Untuk membandingkan agen dalam proses ini dengan sumber daya berversi di Foundry, lanjutkan ke contoh [agen prompt tersimpan dan harness Microsoft Copilot](./saved-agents/README.md). Untuk memungkinkan pengguna berbicara dengan agen alih-alih mengetik, lihat [Pelajaran 11: agen suara](../lesson-11-voice-agents/README.md).

## Sumber daya

- [Ikhtisar Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agen prompt di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Menggunakan harness Microsoft Copilot dengan agen prompt (pratinjau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman harness Microsoft Copilot dan ketahanan agen yang dihosting](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agen yang didukung oleh harness Microsoft Copilot di Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Membandingkan agen deklaratif dan agen mesin kustom untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrol akses berbasis peran di Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->