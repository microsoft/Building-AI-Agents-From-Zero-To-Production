# Pembangunan Ejen — Pelajaran 2

Dalam Pelajaran 1, anda memadankan soalan orientasi dengan alat. Di sini, anda akan mengkonfigurasi ejen setempat pertama anda, mengesahkan jawapan menggunakan direktori pekerja dan melihat cara penyelaras menyerahkan permintaan kepada pakar.

## Arahan Alat dan Persediaan

### Microsoft Foundry

Sampel berjalan dalam proses Python anda dan menggunakan [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) untuk inferens model dan alat yang dihoskan. Membuka DevUI mereka tidak akan menggunakan ejen. Menghantar mesej dan menyimpan fail mungkin dikenakan caj.

### Model OpenAI

Sampel kod ejen dalam kursus ini dikonfigurasikan untuk menggunakan model OpenAI melalui [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Ikuti [Sediakan sumber Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) untuk menggunakan `gpt-5.1` untuk sembang. Untuk permintaan pengekodan, gunakan juga `gpt-5-codex` dalam projek yang sama. Catatkan nama **deployment**, yang tidak semestinya sama dengan nama model.

### Microsoft Agent Framework

Seperti yang dinyatakan sebelum ini, kita akan menggunakan [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) untuk mencipta dan mengatur Ejen AI kita.

Dari akar repositori, cipta persekitaran maya dengan **Python 3.12 atau lebih baharu** dan aktifkannya. Kemudian pasang pakej kursus yang versinya telah ditetapkan:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Sahkan dengan Azure

Ejen mengesahkan diri dengan Microsoft Foundry menggunakan kelayakan Azure CLI anda
(`AzureCliCredential`), jadi anda mesti log masuk sebelum menjalankan sebarang sampel:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Pastikan akaun anda mempunyai peranan **Foundry User** pada projek Foundry supaya akaun itu boleh membina
dan menguji ejen. Nama peranan ini sebelum ini ialah **Azure AI User**; ID peranannya dan
kebenaran terasnya tidak berubah. Lihat [Kawalan akses berasaskan peranan Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
jika portal masih memaparkan nama lama semasa pelancaran penukaran nama.

### Sediakan Pemboleh Ubah .env

Untuk menjalankan sampel kod dalam kursus ini, anda perlu mencipta fail `.env` dalam direktori akar projek ini. 

Untuk memudahkan, anda boleh menyalin fail `.env.example` yang disediakan:

```bash
cp .env.example .env
``` 

Isikan tetapan deployment ini:

| Pemboleh ubah | Perihal | Lokasi untuk mencarinya |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Titik akhir **projek** Foundry anda, yang berakhir dengan `/api/projects/<project>` | Portal Foundry → projek anda → **Gambaran keseluruhan** → *Titik akhir* |
| `FOUNDRY_MODEL` | Nama deployment model yang digunakan oleh ejen anda (contohnya `gpt-5.1`) | Portal Foundry → **Model + titik akhir** |
| `FOUNDRY_CODING_MODEL` | Deployment yang digunakan untuk pengekodan (lalainya ialah `gpt-5-codex`) | Projek yang sama → **Model + titik akhir** |

### Cipta stor vektor pekerja

Ejen pekerja, aliran kerja serahan dan Pelajaran 3 mencari dalam direktori pekerja yang disimpan dalam
Microsoft Foundry **stor vektor**. Ciptakannya sekali dan salin ID yang dipaparkan ke dalam `.env`
sebagai `VECTOR_STORE_ID` (dijalankan dari akar repositori supaya ia mengesan `.env`):

```bash
python setup_vector_store.py
```

Kedua-dua titik masuk persediaan memuat naik [`data/employees.md`](../data/employees.md) yang sama ke stor baharu; jalankan satu sahaja. Jika anda menggunakan akaun storan sendiri, semak [kebenaran carian fail](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), termasuk **Penyumbang Data Blob Storan** untuk muat naik.

### Jalankan sampel

Setiap ejen menjalankan DevUI setempatnya sendiri. Contohnya:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Buka `http://localhost:8090`. Jika DevUI meminta token pembawa, tampal **token DevUI setempat** daripada terminal, bukan kelayakan Azure atau GitHub anda. Cuba “Siapa yang mengurus Pasukan Kejuruteraan AI?” dan semak jawapannya menggunakan [`data/employees.md`](../data/employees.md). Hentikan pelayan dengan Ctrl+C. Gunakan semula stor vektor untuk Pelajaran 3; alih keluar stor itu dan fail yang dimuat naik daripada projek apabila anda selesai mengikuti kursus.

## Ejen dalam pelajaran ini

Setiap sampel ialah ejen kendiri yang dibina menggunakan Microsoft Agent Framework. Secara bersama, mereka
melaksanakan senario yang anda reka dalam [Pelajaran 1](../lesson-1-agent-design/README.md):

| Sampel | Senario Pelajaran 1 | Alat yang digunakan | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Senario 1 — Carian Pekerja | Dihoskan Foundry **carian fail** melalui stor vektor | 8090 |
| `task-recommendation-agent.py` | Senario 2 — Pengesyoran Tugasan | **GitHub MCP** pelayan (alat MCP yang dihoskan) | 8095 |
| `azure-learning-agent.py` | Senario 3 — Pembantu Kod (penyelidikan) | **Microsoft Learn MCP** pelayan (alat MCP yang dihoskan) | 8092 |
| `coding-agent.py` | Senario 3 — Pembantu Kod (kod) | Model pengekodan secara langsung; tiada alat Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Ejen sokongan | Learn MCP + penaakulan | 8091 |
| `agent-orchestration.py` | Menghalakan soalan tentang orang, pembelajaran dan pengekodan (tidak memanggil GitHub) | serahan **berbilang ejen** orkestrasi | 8094 |

Untuk mencuba serahan, mulakan `python lesson-2-agent-development/agent-orchestration.py` dan buka port 8094. Tanya “Tunjukkan contoh Python bagi Azure Function yang dicetuskan oleh HTTP.” Perhatikan proses triage menyerahkan permintaan kepada ejen pembelajaran untuk dokumentasi, kemudian kepada ejen pengekodan untuk cebisan kod. Semak kod yang dijana sebelum menjalankannya sendiri.

> **Nota tentang Ejen Pengesyoran Tugasan.** `task-recommendation-agent.py` memerlukan
> `GITHUB_PERSONAL_ACCESS_TOKEN` dalam `.env` (cipta satu di
> <https://github.com/settings/personal-access-tokens/new>). Ejen ini membaca
> komit GitHub terkini pembangun dan isu terbuka dalam repositori yang anda tentukan. Gunakan token berbutiran halus yang berjangka pendek
> dengan akses baca sahaja kepada **Kandungan** dan **Isu** hanya untuk repositori yang dikehendaki.
> Ejen menghantar token itu melalui Foundry ke GitHub. Jangan tampalkannya ke dalam DevUI.

Untuk membandingkan ejen dalam proses ini dengan sumber berversi dalam Foundry, teruskan ke contoh [ejen gesaan tersimpan dan harness Microsoft Copilot](./saved-agents/README.md). Untuk membolehkan pengguna bercakap dengan ejen dan bukannya menaip, lihat [Pelajaran 11: ejen suara](../lesson-11-voice-agents/README.md).

## Sumber

- [Gambaran keseluruhan Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Ejen gesaan dalam Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gunakan harness Microsoft Copilot dengan ejen gesaan (pratonton)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman harness Microsoft Copilot dan daya tahan ejen yang dihoskan](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Ejen berkuasa harness Microsoft Copilot dalam Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan ejen deklaratif dan ejen enjin tersuai untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kawalan akses berasaskan peranan dalam Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->