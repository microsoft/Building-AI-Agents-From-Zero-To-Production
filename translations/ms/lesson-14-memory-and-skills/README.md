# Pelajaran 14: Memori jangka panjang dan kemahiran boleh guna semula untuk ejen Foundry (pratonton)

> **Status: pratonton. Learn disemak pada 10 Disember 2026.** Storan memori, alat carian memori, kemahiran Foundry
> dan abah-abah Microsoft Copilot semuanya ialah ciri pratonton. Nama, had dan rantau mungkin
> berubah. Lihat [Terma Penggunaan Tambahan untuk Pratonton Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Perkara yang akan anda pelajari

- Cara **storan memori** menyimpan fakta tentang pengguna merentas perbualan, dan perbezaannya daripada
  storan perbualan dalam [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).
- Cara mengehadkan skop memori mengikut pengguna, melampirkannya pada ejen dengan alat carian memori, dan memadamkan
  memori pengguna.
- Cara mencipta **kemahiran** (pakej `SKILL.md` berversi), menerbitkan versi 2 dan melampirkan
  versi yang dipinkan pada ejen.
- Cara kemahiran berbeza daripada alat dan pelayan MCP yang anda tadbir dalam [Pelajaran 6](../lesson-6-toolbox/README.md).

## Prasyarat

| Keperluan | Butiran |
|------|--------|
| Projek Foundry | Projek Microsoft Foundry di rantau yang menyokong memori (dan abah-abah Copilot untuk langkah melampirkan kemahiran). Semak halaman Learn dalam [Sumber](#sources). |
| Peranan | Foundry User pada projek |
| Model sembang | Satu `gpt-5.1` pelaksanaan (`FOUNDRY_MODEL`) |
| Model pembenaman | Pelaksanaan pembenaman dalam projek yang sama (`MEMORY_EMBEDDING_MODEL`). Contoh Learn menggunakan `text-embedding-3-small`. Semak jadual penamatan model sebelum membuat pilihan. |
| Alat | Python 3.12+, Azure CLI telah dilog masuk (`az login`), `azd` 1.40.2 atau lebih baharu dengan sambungan `azure.ai.skills` 1.0.1 |
| Pakej | `pip install -r requirements.txt` (menggunakan `azure-ai-projects` 2.11.0) |
| Kos | Pelaksanaan pembenaman, panggilan model dan pengekstrakan memori dikenakan bayaran. Pastikan kapasiti rendah dan bersihkan semuanya pada akhir. |

## 1. Konsep

### Memori berbanding sejarah perbualan

| | Storan perbualan (Pelajaran 5) | Storan memori (pelajaran ini, pratonton) | Sejarah yang anda simpan sendiri |
|---|---|---|---|
| Menyimpan | Setiap giliran dalam satu perbualan | Fakta pengguna, ringkasan dan arahan yang dipelajari, yang telah dirumuskan | Apa-apa yang anda reka bentuk |
| Jangka hayat | Satu perbualan | Merentas perbualan, dengan kunci `scope` | Sehingga anda memadamkannya |
| Pengekstrakan | Tiada (main semula) | Dilakukan untuk anda oleh model sembang, kemudian dibenamkan untuk carian | Anda menulisnya |
| Memerlukan | ID perbualan | Model sembang, model pembenaman, skop bagi setiap pengguna | Pangkalan data dan kod pengambilan |
| Padam | Padam perbualan | `delete_scope` untuk seorang pengguna, atau padamkan storan | Kod anda |

Gunakan memori untuk fakta yang *dipelajari* oleh ejen tentang seseorang. Gunakan Foundry IQ atau AI Search untuk maklumat syarikat yang dikurasi
dan carian fail untuk dokumen milik pengguna sendiri.

### Kemahiran berbanding alat berbanding MCP

| | Alat atau pelayan MCP ([Pelajaran 6](../lesson-6-toolbox/README.md)) | Kemahiran (pelajaran ini, pratonton) |
|---|---|---|
| Maksudnya | Titik akhir yang boleh dipanggil dan *melakukan* sesuatu | Folder dengan `SKILL.md` yang memberitahu model *cara* melakukan sesuatu |
| Pemversian | Versi kotak alat | Versi kemahiran tidak boleh diubah serta lalai yang boleh dialihkan |
| Menjalankan kod | Ya, pada pelayan | Tidak, ia merupakan arahan (serta fail rujukan pilihan) |

Kemahiran boleh dipinkan pada ejen gesaan yang menggunakan abah-abah Microsoft Copilot (pratonton), dilampirkan pada
kotak alat, atau dimuat turun ke dalam projek ejen.

## 2. Memori

### Cipta pelaksanaan pembenaman

Storan memori memerlukan pelaksanaan pembenaman. Cipta satu dalam akaun Foundry anda (pelaksanaan berada pada
akaun, bukan langganan). Kapasiti 1 sudah memadai untuk pelajaran ini. Jika `Standard` tidak ditawarkan
di rantau anda, gunakan `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Tetapkan persekitaran

Salin `.env.example`, isikannya dan eksport. Contoh untuk satu sesi:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Cipta storan dan ejen, kemudian jalankan demo

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` mencipta storan memori (`MemoryStoreDefaultDefinition` dengan model sembang dan pembenaman anda,
profil pengguna dan ringkasan sembang didayakan) serta ejen gesaan dengan `MemorySearchPreviewTool`. Skop alat itu
ialah `{{$userId}}`, yang diisi oleh Foundry daripada pengepala `x-memory-user-id` yang anda hantar pada setiap panggilan.

`demo` menjalankan tiga perbualan:

1. Alice mengatakan bahawa dia vegetarian, suka kopi panggang gelap dan bekerja dengan Python.
2. Skrip menunggu **sekali** (lalai 70 s) kerana pengekstrakan berlaku secara tak segerak dan dinyahgandakan oleh
   `update_delay`.
3. Perbualan baharu untuk Alice bertanya apa yang patut dipesan. Ejen mengingati faktanya.
4. Perbualan baharu untuk Bob bertanya soalan yang sama. Ejen tidak mengetahui apa-apa tentangnya.

Output yang diperhatikan (dipendekkan):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Periksa dan padam memori pengguna

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Lima item itu merangkumi fakta profil, ringkasan sembang dan dua *prosedural* item (arahan
yang dipelajari). Memori prosedural dihidupkan secara lalai, jadi jangkakan lebih banyak daripada fakta yang anda taip.

### Privasi dan keselamatan

- Storan memori mengandungi data peribadi. Maklumkan pengguna tentang perkara yang disimpan dan berikan mereka cara untuk memadamkannya
  (`delete_scope` bagi setiap pengguna; pemadaman storan tidak boleh dibuat asal).
- Gunakan `user_profile_details` untuk mengecualikan data sensitif, dan tetapkan `default_ttl_seconds` (semasa penciptaan)
  untuk tamat tempoh automatik.
- Memori boleh diracuni melalui suntikan gesaan. Gunakan Content Safety dan uji dengan serangan adversarial.
- Had: 100 skop bagi setiap storan dan 10,000 memori bagi setiap skop. Tidak disokong dengan VNet.

## 3. Kemahiran

Dua versi kemahiran dalam folder ini ialah `skills/dev-onboarding/v1` dan `v2`. Versi 2 menambah langkah latihan keselamatan yang
wajib. Setiap folder mempunyai `SKILL.md` dengan `name` dan `description` front
matter (kedua-duanya tanpa tanda petik; nama menggunakan huruf kecil, angka dan tanda sempang, maksimum 64 aksara).

### Dengan azd

Kumpulan perintah itu berbentuk `azd ai skill` (tunggal). Front matter `name` mestilah sama dengan nama kemahiran,
jadi gunakan salinan folder yang `name` sepadan dengan kemahiran yang anda cipta.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` tidak pernah mengubah versi sedia ada; ia mencipta versi seterusnya. `--set-default-version` mengalihkan
lalai untuk pemulihan.

### Dengan SDK

`manage_skill.py` menggunakan `project.beta.skills`. Ia memampatkan folder (dengan `SKILL.md` pada
akar arkib), menyemak nama dan memuat naiknya.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

Memuat naik versi juga menjadikannya versi lalai, jadi jalankan `default` apabila anda mahu kembali ke versi sebelumnya.

### Lampirkan pada ejen dan tanya

Pautan memerlukan rantau dan projek yang menyokong abah-abah Microsoft Copilot (pratonton). Pinkan satu
versi supaya ejen tidak berubah apabila versi lalai berubah:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Jawapan itu mengikuti senarai semak kemahiran, termasuk langkah keselamatan versi 2. Ejen abah-abah
hanya boleh dicapai melalui titik akhir ejen masing-masing dan memerlukan perbualan pada setiap panggilan, yang dikendalikan oleh
`ask` .

## 4. Bersihkan

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Padam ejen kemahiran dengan API ejen (`force`), kemudian padam pelaksanaan pembenaman:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Penyelesaian masalah

| Gejala | Pembaikan |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Gunakan `--sku-name GlobalStandard`. |
| Sesi kedua Alice tidak mengingati | Pengekstrakan berlaku secara tak segerak. Tunggu lebih lama daripada `MEMORY_UPDATE_DELAY`, atau tingkatkan `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` gagal dengan ralat pengesahan | azd menggunakan log masuknya sendiri: jalankan `azd auth login`. Skrip SDK menggunakan `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Gunakan `get_openai_client(agent_name=...)` sebagai `manage_skill.py ask` juga. |
| `conversation parameter is required` | Cipta perbualan dahulu dan hantarkan ID-nya. |
| Muat naik kemahiran ditolak | Tanpa tanda petik `name` dan `description`, nama mesti sama dengan nama kemahiran, maksimum 512 fail. |

## Perkara yang telah disahkan

**Secara langsung (10 Disember 2026, projek sementara, North Central US):** mencipta pelaksanaan pembenaman,
storan memori dan ejen; mengingati fakta merentas perbualan untuk seorang pengguna serta pengasingan bagi pengguna lain;
`search_memories`, `delete_scope`, pemadaman storan dan ejen; penciptaan kemahiran SDK, versi kedua, senarai
versi, pertukaran lalai, lampiran pada ejen abah-abah Copilot, satu `ask`, dan pemadaman; pemadaman pelaksanaan
pembenaman.

**Tidak disahkan secara langsung:** perintah `azd ai skill` itu (pengesahan azd gagal dalam persekitaran ujian
jadi perintah tersebut hanya disemak secara luar talian berdasarkan bantuan CLI), `azd ai skill download`, dan
melampirkan kemahiran pada kotak alat.

**Luar talian:** `tests/test_memory_and_skills.py` menyemak front matter dan versi kemahiran, perintah README
serta pembantu contoh, tanpa rangkaian.

## Sumber

- [Memori dalam Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Cipta dan gunakan memori](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Kemahiran](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Gunakan alat dan kemahiran dengan abah-abah Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Jadual penamatan model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Format Agent Skills](https://agentskills.io)

## Langkah seterusnya

Kembali ke [Pelajaran 5](../lesson-5-hosted-agents-production/README.md) untuk storan perbualan, atau
pergi ke [Pelajaran 6](../lesson-6-toolbox/README.md) untuk mentadbir alat dan melampirkan kemahiran pada kotak alat.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->