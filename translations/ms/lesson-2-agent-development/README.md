# Pelajaran 2 Pembangunan Ejen

Dalam Pelajaran 1, anda memetakan soalan orientasi kepada alat. Di sini, anda akan mengkonfigurasi ejen setempat pertama anda, mengesahkan jawapan berdasarkan direktori pekerja dan melihat cara penyelaras menyerahkan permintaan kepada pakar.

## Alat dan Arahan Persediaan

### Microsoft Foundry

Sampel ini berjalan dalam proses Python anda dan menggunakan [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) untuk inferens model dan alat yang dihoskan. Membuka DevUI mereka tidak men-deploy ejen. Menghantar mesej dan menyimpan fail boleh dikenakan caj.

### Model OpenAI

Sampel kod ejen dalam kursus ini disediakan untuk menggunakan model OpenAI melalui [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Ikuti [Sediakan sumber Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) untuk men-deploy `gpt-5.1` untuk sembang. Untuk permintaan pengekodan, deploy juga `gpt-5-codex` dalam projek yang sama. Catat **nama deployment**, yang tidak semestinya nama model.

### Rangka Kerja Ejen Microsoft

Seperti yang disebutkan tadi, kita akan menggunakan [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) untuk mencipta dan menyelaras Ejen AI kita.

Dari direktori akar repositori, cipta persekitaran maya menggunakan **Python 3.12 atau lebih baharu** dan aktifkannya. Kemudian pasang pakej kursus yang versinya dikunci:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Pengesahan dengan Azure

Ejen mengesahkan kepada Microsoft Foundry menggunakan kelayakan Azure CLI anda
(`AzureCliCredential`), jadi anda mesti log masuk sebelum menjalankan sebarang contoh:

```bash
az login
# Jika anda mempunyai lebih daripada satu langganan, pilih yang mempunyai projek Foundry anda:
az account set --subscription "<your-subscription-id>"
```

Pastikan akaun anda mempunyai **Foundry User** peranan pada projek Foundry supaya ia boleh membina
dan menguji ejen. Peranan ini sebelum ini dipanggil **Azure AI User**; ID peranannya dan kebenaran terasnya
kekal tidak berubah. Lihat [kawalan akses berasaskan peranan Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
jika portal masih memaparkan nama lama semasa pelancaran penamaan semula.

### Tetapkan Pembolehubah .env

Untuk menjalankan contoh kod dalam kursus ini, anda perlu mencipta fail `.env` dalam direktori akar projek ini. 

Untuk memudahkan, anda boleh salin fail `.env.example` yang disediakan:

```bash
cp .env.example .env
``` 

Isi tetapan penggunaan ini:

| Pemboleh ubah | Maksudnya | Tempat mencarinya |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Titik akhir projek **Foundry** anda, berakhir dengan `/api/projects/<project>` | Portal Foundry → projek anda → **Gambaran keseluruhan** → *Titik akhir* |
| `FOUNDRY_MODEL` | Nama penggunaan model yang digunakan oleh ejen anda (contohnya `gpt-5.1`) | Portal Foundry → **Model + titik akhir** |
| `FOUNDRY_CODING_MODEL` | Penggunaan yang digunakan untuk pengekodan (lalai kepada `gpt-5-codex`) | Projek yang sama → **Model + titik akhir** |

### Cipta stor vektor pekerja

Ejen pekerja, aliran kerja serahan dan Lesson 3 mencari direktori pekerja yang disimpan dalam
Microsoft Foundry **stor vektor**. Cipta sekali dan salin ID yang dipaparkannya ke dalam medan yang anda gunakan `.env`
sebagai `VECTOR_STORE_ID` (jalankan dari direktori akar repositori supaya ia menemui nilai yang anda tetapkan `.env`):

```bash
python setup_vector_store.py
```

Kedua-dua titik masuk persediaan memuat naik yang sama [`data/employees.md`](../data/employees.md) ke stor baharu; jalankan satu sahaja. Jika anda menggunakan akaun storan sendiri, semak [kebenaran carian fail](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), termasuk **Storage Blob Data Contributor** untuk muat naik.

### Jalankan contoh

Setiap ejen menjalankan DevUI tempatan sendiri. Contohnya:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Buka `http://localhost:8090`. Jika DevUI meminta token pembawa, tampal **token DevUI setempat** daripada terminal, bukan kelayakan Azure atau GitHub anda. Cuba “Siapa yang mengurus Pasukan Kejuruteraan AI?” dan semak jawapan itu berdasarkan [`data/employees.md`](../data/employees.md). Hentikan pelayan dengan Ctrl+C. Gunakan semula stor vektor untuk Pelajaran 3; alih keluarnya dan fail yang dimuat naik daripada projek apabila anda menamatkan kursus.

## Ejen dalam pelajaran ini

Setiap contoh adalah ejen berdiri sendiri yang dibina dengan Microsoft Agent Framework. Bersama-sama mereka
melaksanakan senario yang anda reka dalam [Pelajaran 1](../lesson-1-agent-design/README.md):

| Contoh | Senario Pelajaran 1 | Alat yang digunakan | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Senario 1 — Carian pekerja | Foundry yang mengehoskan **carian fail** pada stor vektor | 8090 |
| `task-recommendation-agent.py` | Senario 2 — Pengesyoran tugasan | **GitHub MCP** pelayan (alat MCP yang dihoskan) | 8095 |
| `azure-learning-agent.py` | Senario 3 — Pembantu Kod (penyelidikan) | **Microsoft Learn MCP** pelayan (alat MCP yang dihoskan) | 8092 |
| `coding-agent.py` | Senario 3 — Pembantu Kod (kod) | Model pengekodan secara langsung; tiada alat Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Ejen sokongan | Learn MCP + penaakulan | 8091 |
| `agent-orchestration.py` | Menghala soalan tentang orang, pembelajaran dan pengekodan (tidak memanggil GitHub) | Berbilang ejen **serahan** orkestrasi | 8094 |

Untuk mencuba serahan tugas, mulakan `python lesson-2-agent-development/agent-orchestration.py` dan buka port 8094. Tanyakan “Tunjukkan contoh Python bagi Azure Function yang dicetuskan HTTP.” Pastikan triage menyerahkan tugas kepada ejen pembelajaran untuk dokumentasi, kemudian kepada ejen pengekodan untuk petikan kod. Semak kod yang dijana sebelum menjalankannya sendiri.

> **Nota tentang Ejen Cadangan Tugasan.** `task-recommendation-agent.py` memerlukan
> `GITHUB_PERSONAL_ACCESS_TOKEN` dalam `.env` (cipta satu di
> <https://github.com/settings/personal-access-tokens/new>). Ejen ini membaca komit terkini pembangun di
> GitHub dan isu terbuka dalam repositori yang anda tentukan. Gunakan token berbutir halus dan berjangka pendek
> token dengan akses baca sahaja kepada **Contents** dan **Issues** akses kepada repositori yang dikehendaki sahaja.
> Ejen ini menghantar token melalui Foundry ke GitHub. Jangan tampalkannya ke dalam DevUI.

Untuk membandingkan ejen dalam proses ini dengan sumber berversi dalam Foundry, teruskan ke [contoh ejen gesaan tersimpan dan harness Microsoft Copilot](./saved-agents/README.md). Untuk membolehkan pengguna bercakap dengan ejen dan bukannya menaip, lihat [Pelajaran 11: ejen suara](../lesson-11-voice-agents/README.md).

## Sumber

- [Gambaran keseluruhan Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Ejen prompt dalam Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gunakan Microsoft Copilot harness dengan ejen prompt (pratonton)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman Microsoft Copilot harness dan daya tahan ejen terhos](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Ejen yang dikuasakan oleh Microsoft Copilot harness dalam Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan ejen deklaratif dan ejen enjin tersuai untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Penyepaduan Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kawalan akses berasaskan peranan dalam Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->