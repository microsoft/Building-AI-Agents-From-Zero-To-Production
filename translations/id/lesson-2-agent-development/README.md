# Pelajaran 2 Pengembangan Agen

Di Pelajaran 1, Anda memetakan pertanyaan orientasi ke alat. Di sini Anda akan mengonfigurasi agen lokal pertama, memverifikasi jawaban dengan direktori karyawan, dan melihat bagaimana koordinator meneruskan permintaan kepada spesialis.

## Alat dan Instruksi Pengaturan

### Microsoft Foundry

Sampel berjalan di proses Python Anda dan menggunakan [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) untuk inferensi model dan alat yang dihosting. Membuka DevUI-nya tidak menerapkan agen. Mengirim pesan dan menyimpan file dapat menimbulkan biaya.

### Model OpenAI

Contoh kode agen dalam kursus ini dikonfigurasi untuk menggunakan model OpenAI melalui [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Ikuti [Menyiapkan sumber daya Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) untuk menerapkan `gpt-5.1` untuk chat. Untuk permintaan coding, terapkan juga `gpt-5-codex` di proyek yang sama. Catat **nama deployment**, yang tidak harus sama dengan nama model.

### Microsoft Agent Framework

Seperti disebutkan sebelumnya, kita akan menggunakan [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) untuk membuat dan mengorkestrasi Agen AI kita.

Dari root repositori, buat lingkungan virtual dengan **Python 3.12 atau yang lebih baru** dan aktifkan. Kemudian instal paket kursus dengan versi yang telah dipatok:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autentikasi dengan Azure

Agen mengautentikasi ke Microsoft Foundry menggunakan kredensial Azure CLI Anda
(`AzureCliCredential`), jadi Anda harus masuk terlebih dahulu sebelum menjalankan contoh apapun:

```bash
az login
# Jika Anda memiliki lebih dari satu langganan, pilih yang memiliki proyek Foundry Anda:
az account set --subscription "<your-subscription-id>"
```

Pastikan akun Anda memiliki peran **Foundry User** di proyek Foundry agar dapat membangun
serta menguji agen. Peran ini sebelumnya disebut **Azure AI User**; ID peran dan inti
izinnya tidak berubah. Lihat [Kontrol akses berbasis peran Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
jika portal masih menampilkan nama lama selama proses peluncuran perubahan nama.

### Pengaturan Variabel .env

Untuk menjalankan contoh kode dalam kursus ini, Anda perlu membuat file `.env` di direktori root proyek ini.

Untuk memudahkan, Anda bisa menyalin file `.env.example` yang disediakan:

```bash
cp .env.example .env
``` 

Isi pengaturan deployment berikut:

| Variabel | Apa itu | Di mana menemukannya |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundry Anda **proyek** endpoint, yang diakhiri dengan `/api/projects/<project>` | Portal Foundry → proyek Anda → **Ikhtisar** → *Endpoint* |
| `FOUNDRY_MODEL` | Nama deployment model yang digunakan agen Anda (misalnya `gpt-5.1`) | Portal Foundry → **Model + endpoint** |
| `FOUNDRY_CODING_MODEL` | Deployment yang digunakan untuk coding (secara default menggunakan `gpt-5-codex`) | Proyek yang sama → **Model + endpoint** |

### Buat penyimpanan vektor karyawan

Agen karyawan, alur kerja serah terima, dan Pencarian Pelajaran 3 menggunakan direktori karyawan yang tersimpan di sebuah
Microsoft Foundry **penyimpanan vektor**. Buat sekali, lalu salin ID yang ditampilkan ke dalam `.env`
sebagai `VECTOR_STORE_ID` (jalankan dari direktori root repositori agar dapat menggunakan `.env`):

```bash
python setup_vector_store.py
```

Kedua titik masuk penyiapan mengunggah [`data/employees.md`](../data/employees.md) ke penyimpanan baru; jalankan hanya salah satunya. Jika Anda menggunakan akun penyimpanan sendiri, periksa [izin pencarian file](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), termasuk **Storage Blob Data Contributor** untuk pengunggahan.

### Jalankan sebuah contoh

Setiap agen menjalankan DevUI lokalnya sendiri. Misalnya:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Buka `http://localhost:8090`. Jika DevUI meminta token bearer, tempelkan **token DevUI lokal** dari terminal, bukan kredensial Azure atau GitHub Anda. Coba “Siapa yang mengelola AI Engineering Team?” dan cocokkan jawabannya dengan [`data/employees.md`](../data/employees.md). Hentikan server dengan Ctrl+C. Gunakan kembali penyimpanan vektor untuk Pelajaran 3; hapus penyimpanan tersebut dan file yang diunggah dari proyek setelah Anda menyelesaikan kursus.

## Agen dalam pelajaran ini

Setiap contoh adalah agen mandiri yang dibangun dengan Microsoft Agent Framework. Bersama-sama mereka
mengimplementasikan skenario yang Anda rancang di [Pelajaran 1](../lesson-1-agent-design/README.md):

| Contoh | Skenario Pelajaran 1 | Alat yang digunakan | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Skenario 1 — Pencarian Karyawan | Dihosting Foundry **pencarian file** pada penyimpanan vektor | 8090 |
| `task-recommendation-agent.py` | Skenario 2 — Rekomendasi Tugas | **GitHub MCP** server (alat MCP yang dihosting) | 8095 |
| `azure-learning-agent.py` | Skenario 3 — Asisten Kode (riset) | **Microsoft Learn MCP** server (alat MCP yang dihosting) | 8092 |
| `coding-agent.py` | Skenario 3 — Asisten Kode (kode) | Model pengodean secara langsung; tanpa alat Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agen pendukung | Learn MCP + penalaran | 8091 |
| `agent-orchestration.py` | Menangani pertanyaan tentang orang, pembelajaran, dan pengodean (tidak memanggil GitHub) | Multiagen **serah terima** orkestrasi | 8094 |

Untuk mencoba serah terima, mulai `python lesson-2-agent-development/agent-orchestration.py` dan buka port 8094. Minta “Tunjukkan contoh Python untuk Azure Function yang dipicu HTTP.” Perhatikan apakah triage dialihkan ke agen pembelajaran untuk dokumentasi, lalu ke agen coding untuk cuplikan kode. Tinjau kode yang dihasilkan sebelum menjalankannya sendiri.

> **Catatan tentang Task Recommendation Agent.** `task-recommendation-agent.py` memerlukan sebuah
> `GITHUB_PERSONAL_ACCESS_TOKEN` di `.env` (buatlah satu di
> <https://github.com/settings/personal-access-tokens/new>). Agen ini membaca commit terbaru seorang developer
> commit GitHub dan issue terbuka di repositori yang Anda tentukan. Gunakan token yang terperinci dan berumur pendek
> token dengan akses hanya-baca ke **Contents** dan **Issues** akses hanya ke repositori yang diinginkan.
> Agen meneruskan token melalui Foundry ke GitHub. Jangan tempelkan token itu ke DevUI.

Untuk membandingkan agen dalam proses ini dengan sumber daya berversi di Foundry, lanjutkan ke [contoh agen prompt tersimpan dan harness Microsoft Copilot](./saved-agents/README.md). Untuk memungkinkan pengguna berbicara dengan agen alih-alih mengetik, lihat [Pelajaran 11: agen suara](../lesson-11-voice-agents/README.md).

## Sumber Daya

- [Ikhtisar Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agen prompt di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gunakan harness Microsoft Copilot dengan agen prompt (pratinjau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman harness Microsoft Copilot dan ketahanan agen yang dihosting](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agen yang didukung oleh harness Microsoft Copilot di Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan agen deklaratif dan agen mesin kustom untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrol akses berbasis peran di Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->