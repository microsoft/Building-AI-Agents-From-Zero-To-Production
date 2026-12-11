# Pelajaran 14: Memori jangka panjang dan keterampilan yang dapat digunakan kembali untuk agen Foundry (pratinjau)

> **Status: pratinjau. Learn diperiksa pada 10 Desember 2026.** Penyimpanan memori, alat pencarian memori, keterampilan Foundry
> dan harness Microsoft Copilot semuanya merupakan fitur pratinjau. Nama, batas, dan wilayah dapat
> berubah. Lihat [Ketentuan Penggunaan Tambahan untuk Pratinjau Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Yang akan Anda pelajari

- Bagaimana **penyimpanan memori** menyimpan fakta tentang pengguna di berbagai percakapan, dan perbedaannya dengan
  penyimpanan percakapan di [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).
- Cara membatasi cakupan memori per pengguna, melampirkannya ke agen dengan alat pencarian memori, dan menghapus
  memori pengguna.
- Cara membuat **keterampilan** (sebuah `SKILL.md` paket), menerbitkan versi 2, dan melampirkan versi
  tertentu ke agen.
- Perbedaan keterampilan dengan alat dan server MCP yang Anda atur di [Pelajaran 6](../lesson-6-toolbox/README.md).

## Prasyarat

| Kebutuhan | Detail |
|------|--------|
| Proyek Foundry | Proyek Microsoft Foundry di wilayah yang mendukung memori (dan harness Copilot untuk langkah melampirkan keterampilan). Periksa halaman Learn di [Sumber](#sources). |
| Peran | Foundry User pada proyek |
| Model obrolan | Sebuah `gpt-5.1` deployment (`FOUNDRY_MODEL`) |
| Model embedding | Deployment embedding dalam proyek yang sama (`MEMORY_EMBEDDING_MODEL`). Contoh Learn menggunakan `text-embedding-3-small`. Periksa jadwal penghentian model sebelum memilih. |
| Alat | Python 3.12+, Azure CLI telah masuk (`az login`), `azd` 1.40.2 atau lebih baru dengan ekstensi `azure.ai.skills` 1.0.1 |
| Paket | `pip install -r requirements.txt` (menggunakan `azure-ai-projects` 2.11.0) |
| Biaya | Deployment embedding, panggilan model, dan ekstraksi memori dikenai biaya. Pertahankan kapasitas kecil dan lakukan pembersihan di akhir. |

## 1. Konsep

### Memori vs riwayat percakapan

| | Penyimpanan percakapan (Pelajaran 5) | Penyimpanan memori (pelajaran ini, pratinjau) | Riwayat yang Anda simpan sendiri |
|---|---|---|---|
| Menyimpan | Setiap giliran dalam satu percakapan | Fakta pengguna, ringkasan, dan instruksi yang dipelajari yang telah dirangkum | Apa pun yang Anda rancang |
| Masa berlaku | Satu percakapan | Di berbagai percakapan, dikunci berdasarkan `scope` | Sampai Anda menghapusnya |
| Ekstraksi | Tidak ada (pemutaran ulang) | Dilakukan untuk Anda oleh model obrolan, lalu disematkan untuk pencarian | Anda yang menulisnya |
| Memerlukan | ID percakapan | Model obrolan, model embedding, cakupan per pengguna | Basis data dan kode pengambilan |
| Hapus | Hapus percakapan | `delete_scope` untuk satu pengguna, atau hapus penyimpanan | Kode Anda |

Gunakan memori untuk fakta yang *dipelajari* agen tentang seseorang. Gunakan Foundry IQ atau AI Search untuk pengetahuan perusahaan yang terkurasi
dan pencarian file untuk dokumen milik pengguna sendiri.

### Keterampilan vs alat vs MCP

| | Alat atau server MCP ([Pelajaran 6](../lesson-6-toolbox/README.md)) | Keterampilan (pelajaran ini, pratinjau) |
|---|---|---|
| Apa itu | Titik akhir yang dapat dipanggil untuk *melakukan* sesuatu | Folder dengan `SKILL.md` yang memberi tahu model *cara* melakukan sesuatu |
| Pembuatan versi | Versi kotak alat | Versi keterampilan yang tidak dapat diubah, ditambah default yang dapat dipindahkan |
| Menjalankan kode | Ya, di server | Tidak, ini adalah instruksi (ditambah file referensi opsional) |

Keterampilan dapat ditetapkan versinya pada agen prompt yang menggunakan harness Microsoft Copilot (pratinjau), dilampirkan ke
kotak alat, atau diunduh ke proyek agen.

## 2. Memori

### Buat deployment embedding

Penyimpanan memori memerlukan deployment embedding. Buat satu di akun Foundry Anda (deployment berada di
akun, bukan langganan). Kapasitas 1 sudah cukup untuk pelajaran ini. Jika `Standard` tidak tersedia
di wilayah Anda, gunakan `GlobalStandard`.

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

### Atur lingkungan

Salin `.env.example`, isi, lalu ekspor. Contoh untuk satu sesi:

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

### Buat penyimpanan dan agen, lalu jalankan demo

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` membuat penyimpanan memori (`MemoryStoreDefaultDefinition` dengan model obrolan dan embedding Anda,
profil pengguna dan ringkasan obrolan diaktifkan) serta agen prompt dengan `MemorySearchPreviewTool`. Cakupan alat
adalah `{{$userId}}`, yang diisi oleh Foundry dari `x-memory-user-id` header yang Anda kirim pada setiap panggilan.

`demo` menjalankan tiga percakapan:

1. Alice mengatakan bahwa ia vegetarian, menyukai kopi sangrai gelap, dan bekerja dengan Python.
2. Skrip menunggu **satu kali** (70 d secara default) karena ekstraksi berlangsung secara asinkron dan diberi jeda debounce oleh
   `update_delay`.
3. Percakapan baru untuk Alice menanyakan apa yang harus dipesan. Agen mengingat fakta tentangnya.
4. Percakapan baru untuk Bob menanyakan hal yang sama. Agen tidak mengetahui apa pun tentangnya.

Output yang diamati (dipersingkat):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Periksa dan hapus memori pengguna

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

Kelima item tersebut mencakup fakta profil, ringkasan obrolan, dan dua item *prosedural* item (yang dipelajari
instruksi). Memori prosedural aktif secara default, jadi perkirakan jumlahnya melebihi fakta yang Anda ketik.

### Privasi dan keamanan

- Penyimpanan memori menyimpan data pribadi. Beri tahu pengguna apa yang disimpan dan sediakan cara untuk menghapusnya
  (`delete_scope` per pengguna; penghapusan penyimpanan tidak dapat dibatalkan).
- Gunakan `user_profile_details` untuk mengecualikan data sensitif, dan `default_ttl_seconds` (ditetapkan saat pembuatan)
  untuk kedaluwarsa otomatis.
- Memori dapat diracuni oleh injeksi prompt. Gunakan Content Safety dan lakukan pengujian dengan skenario adversarial.
- Batas: 100 cakupan per penyimpanan dan 10.000 memori per cakupan. Tidak didukung dengan VNet.

## 3. Keterampilan

Dua versi keterampilan dalam folder ini adalah `skills/dev-onboarding/v1` dan `v2`. Versi 2 menambahkan langkah pelatihan keamanan yang
wajib. Setiap folder memiliki `SKILL.md` dengan `name` dan `description` front
matter (keduanya tanpa tanda kutip; nama terdiri atas huruf kecil, angka, dan tanda hubung, maksimal 64 karakter).

### Dengan azd

Grup perintahnya `azd ai skill` (tunggal). Front matter `name` harus sama dengan nama keterampilan,
jadi gunakan salinan folder yang `name` sesuai dengan keterampilan yang Anda buat.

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

`update` tidak pernah mengubah versi yang sudah ada; perintah ini membuat versi berikutnya. `--set-default-version` memindahkan
default untuk pemulihan.

### Dengan SDK

`manage_skill.py` menggunakan `project.beta.skills`. Perintah ini mengompres folder (dengan `SKILL.md` di
akar arsip), memeriksa namanya, lalu mengunggahnya.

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

Mengunggah versi juga menjadikannya default, jadi jalankan `default` saat Anda ingin kembali ke versi sebelumnya.

### Lampirkan ke agen dan ajukan pertanyaan

Pelampiran memerlukan wilayah dan proyek yang mendukung pratinjau harness Microsoft Copilot (pratinjau). Tetapkan versi
agar agen tidak berpindah saat default berubah:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Balasan mengikuti daftar periksa keterampilan, termasuk langkah keamanan versi 2. Agen harness
hanya dapat dijangkau melalui titik akhir agennya sendiri dan memerlukan percakapan pada setiap panggilan, yang
`ask` ditangani oleh

## 4. Bersihkan

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Hapus agen keterampilan dengan API agents (`force`), lalu hapus deployment embedding:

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

## Pemecahan masalah

| Gejala | Perbaikan |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Gunakan `--sku-name GlobalStandard`. |
| Sesi kedua Alice tidak mengingat | Ekstraksi berlangsung secara asinkron. Tunggu lebih lama dari `MEMORY_UPDATE_DELAY`, atau tingkatkan `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` gagal dengan kesalahan autentikasi | azd memiliki proses masuknya sendiri: jalankan `azd auth login`. Skrip SDK menggunakan `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Gunakan `get_openai_client(agent_name=...)` sebagai `manage_skill.py ask` juga melakukannya. |
| `conversation parameter is required` | Buat percakapan terlebih dahulu dan teruskan ID-nya. |
| Unggahan keterampilan ditolak | Tanpa tanda kutip `name` dan `description`, nama sama dengan nama keterampilan, maksimal 512 file. |

## Yang divalidasi

**Langsung (10 Desember 2026, proyek sementara, North Central US):** pembuatan deployment embedding,
penyimpanan memori dan agen; pengingatan lintas percakapan untuk satu pengguna serta isolasi untuk pengguna lainnya;
`search_memories`, `delete_scope`, penghapusan penyimpanan dan agen; pembuatan keterampilan SDK, versi kedua, daftar,
versi, peralihan default, pelampiran ke agen harness Copilot, satu `ask`, dan penghapusan deployment embedding
.

**Tidak diverifikasi secara langsung:** perintah `azd ai skill` tersebut (autentikasi azd gagal di lingkungan pengujian
sehingga hanya diperiksa secara offline menggunakan bantuan CLI), `azd ai skill download`, serta
pelampiran keterampilan ke kotak alat.

**Offline:** `tests/test_memory_and_skills.py` memeriksa front matter dan versi keterampilan, perintah README
serta fungsi bantuan contoh, tanpa jaringan.

## Sumber

- [Memori di Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Membuat dan menggunakan memori](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Keterampilan](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Menggunakan alat dan keterampilan dengan harness Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Jadwal penghentian model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Format Agent Skills](https://agentskills.io)

## Langkah berikutnya

Kembali ke [Pelajaran 5](../lesson-5-hosted-agents-production/README.md) untuk penyimpanan percakapan, atau
lanjutkan ke [Pelajaran 6](../lesson-6-toolbox/README.md) untuk mengatur alat dan melampirkan keterampilan ke kotak alat.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->