# Pelajaran 5: Ejen Dihoskan Pengeluaran — Storan, Memori dan Tadbir Urus

Dalam [Pelajaran 4](../lesson-4-agentdeployment/README.md) anda menggunakan Developer Onboarding
Agent sebagai **Microsoft Foundry Hosted Agent** dan meletakkan antara muka ChatKit di hadapannya. Pelajaran
itu menjawab soalan *"bagaimanakah saya menerbitkan ejen?"*. Pelajaran ini menjawab soalan yang timbul seterusnya
dalam perusahaan: **Di manakah data ejen saya disimpan? Siapa yang mengawalnya? Bagaimanakah saya memenuhi keperluan pematuhan,
rangkaian dan tadbir urus?**

Idea paling penting dalam pelajaran ini ialah perbezaan antara **Hosted Agent** dan
**Capability Host** — dua konsep yang mudah dikelirukan tetapi menyelesaikan
masalah yang sama sekali berbeza.

## Objektif Pembelajaran

Pada akhir pelajaran ini anda akan dapat:

- Menerangkan apa yang disediakan oleh **Hosted Agent** kepada anda (pelaksanaan yang diuruskan oleh Microsoft) dan apa yang **tidak disediakannya**.
- Memilih pihak yang mengurus orkestrasi: ejen prompt, harness Microsoft Copilot **(pratonton)** dalam
  Foundry, atau kod hosted agent anda.
- Menerangkan apa itu **Capability Host** dan dengan tepat bila anda memerlukannya.
- Memilih antara **persediaan ejen asas** (storan yang diuruskan oleh Microsoft) dan **persediaan ejen standard**
  (menggunakan sumber Azure sendiri).
- Memahami cara **sejarah perbualan, muat naik fail dan stor vektor** disimpan secara berterusan, dan cara
  mengalihkannya ke Azure Cosmos DB, Azure Storage dan Azure AI Search anda sendiri.
- Melaksanakan kawalan tadbir urus: kedaulatan data, rangkaian peribadi dan **kelulusan alat Hosted MCP**.

---

## Prasyarat

1. Telah menyelesaikan [Pelajaran 4](../lesson-4-agentdeployment/README.md) — anda mempunyai hosted agent yang telah digunakan.
2. Sebuah projek **Microsoft Foundry** dan akaun Azure yang mempunyai kebenaran untuk mencipta sumber
   (Cosmos DB, Storage, Azure AI Search) dan menetapkan peranan dalam langganan/kumpulan sumber.
3. **Azure CLI** telah disahkan: `az login` (dan `az account set --subscription <id>` jika anda mempunyai
   lebih daripada satu langganan).
4. Jika anda mengikuti prosedur peruntukan pilihan, **Azure CLI dengan Bicep** dan kuota untuk
   model, SKU dan rantau yang dipilih. Tiada pemasangan pakej Python diperlukan untuk pelajaran ini.

> Pelajaran ini kebanyakannya bersifat konsep dan tertumpu pada satah kawalan. Anda boleh membacanya dari awal hingga akhir tanpa
> memperuntukkan apa-apa, kemudian gunakan latihan amali apabila anda bersedia untuk mengkonfigurasi
> persediaan standard.

---

## 1. Hosted Agents: perkara yang diuruskan oleh Foundry untuk anda

Sebuah **Hosted Agent** ialah ejen yang *persekitaran pelaksanaannya* diuruskan sepenuhnya oleh Microsoft
Foundry Agent Service. Apabila anda menggunakan hosted agent (seperti yang anda lakukan dalam Pelajaran 4), Foundry menyediakan:

- **Pengkomputeran** — masa jalan yang melaksanakan kod dan alat ejen anda.
- **Penentuan saiz pengkomputeran** — Foundry mengurus peruntukan kotak pasir; dalam Pelajaran 4, `azure.yaml` meminta
  CPU dan memori untuk setiap kotak pasir.
- **Identiti** — identiti terurus untuk ejen, supaya ia mengesahkan diri kepada Azure tanpa rahsia.
- **Kebolehcerapan** — penjejakan dan telemetri (lihat bahagian kebolehcerapan dalam Pelajaran 3).
- **Pengurusan sesi** — platform mengurus sesi yang dihoskan. Pemanggil masih perlu mengenal pasti
  perbualan, merantaikan respons atau menghantar sejarah yang diperlukan untuk giliran seterusnya.

> **Perkara penting:** Anda **tidak** perlu mengkonfigurasi Capability Host hanya untuk *menjalankan* Hosted
> Agent. Hosted agent berfungsi terus pada infrastruktur yang diuruskan oleh Microsoft.

> **Pilihan pengehosan (pratonton).** Secara lalai, Foundry juga mengendalikan pengkomputeran. Jika
> organisasi anda mesti menjalankan beban kerja ejen dalam sempadan Kubernetes sendiri, Foundry boleh mengehoskan
> ejen kontena yang sama pada **kluster AKS milik anda**. Ini memindahkan operasi kluster kepada anda dan mempunyai perbezaan ciri. Lihat
> juga [Pelajaran 8](../lesson-8-hosted-agents-on-aks/README.md).

### Mengendalikan hosted agent yang telah digunakan

Dari **direktori penggunaan yang telah dimulakan** dalam Pelajaran 4, periksa versi dan titik akhir
yang boleh dipanggil. `show` melaporkan sama ada versi itu aktif; `endpoint show` melaporkan cara klien boleh
mengaksesnya. Kedua-dua perintah tidak menghantar permintaan model.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Gunakan `agent_session_id` yang dikembalikan oleh `create` untuk `SESSION_ID` di bawah (Bash). Sesi ini ialah
kotak pasir yang diasingkan oleh VM, **bukan** transkrip. Lazimnya panggilan pertama mencipta sesi untuk anda;
ciptakannya secara eksplisit apabila anda perlu menyediakan fail sebelum permintaan pertama.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` melepaskan sumber pengkomputeran yang sedang berjalan dan mengekalkan fail sesi biasa; `delete` memadamkan sesi dan failnya
secara kekal. Kedua-duanya bukan pengganti untuk memadamkan perbualan Responses.
Foundry menskalakan **mengikut sesi**, bukan mengikut replika: peruntukan CPU dan RAM Pelajaran 4 dibilkan
untuk setiap kotak pasir yang aktif, termasuk masa melahu sehingga digantung. Semak [ketersediaan dan harga
hosted agent mengikut rantau](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
sebelum memilih rantau penggunaan. Tiada suis pratonton diperlukan untuk latihan ini.
Untuk memanggil ejen secara automatik mengikut pemasa atau peristiwa, lihat [Pelajaran 10: rutin](../lesson-10-routines/README.md) (pratonton).
Untuk gerbang penilaian pull request, ujian asap, penggunaan berperingkat dan promosi, lihat
[Pelajaran 13: CI/CD untuk Ejen](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted agent, ejen prompt atau harness Copilot?

Dalam [Pelajaran 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), anda memilih jenis ejen
sebelum memilih butiran penggunaan. Sebuah **Hosted Agent** berkaitan dengan *tempat ejen anda berjalan*, tetapi
pilihan jenis dan masa jalan juga menentukan **siapa yang mengurus orkestrasi**. Foundry yang mengehoskan
kod anda tidak bermakna Foundry menentukan aliran kawalannya.

| Pilihan dalam Foundry | Siapa yang mengurus orkestrasi? | Perkara yang anda selenggara | Pilih apabila |
|---|---|---|---|
| **Ejen prompt** | Foundry menyelaraskan model yang dikonfigurasi dan alat yang disokong | Definisi berversi: model, arahan dan alat | Konfigurasi mencukupi untuk tugas tersebut |
| **Ejen prompt dengan harness Microsoft Copilot (pratonton)** | Microsoft mengendalikan gelung terurus, alat, kemahiran, ruang kerja kotak pasir dan perwakilan subejen terbina dalam | Definisi ejen prompt serta alat dan kemahiran yang telah disemak | Anda memerlukan kerja berbilang langkah yang melibatkan alat, kemahiran, fail atau perintah tanpa mengendalikan masa jalan |
| **Hosted agent** | Anda mengurus aliran kawalan rangka kerja dan aplikasi; Foundry mengurus pengehosan | Kod, kontena, kebergantungan, perisian tengah dan tingkah laku pemulihan | Anda memerlukan keadaan tersuai, pencabangan, kelulusan manusia, penyerahan atau orkestrasi berbilang ejen |

Harness ialah **pilihan masa jalan untuk ejen prompt**, bukan jenis ejen yang lain. Ejen prompt
dengan atau tanpa harness dipanggil melalui Responses API. Pilih hosted agent jika
anda perlu mengubah rangka kerja, kebergantungan atau model proses dan bukannya mengkonfigurasi
gelung terurus. Ketahanan untuk operasi jangka panjang bagi hosted agent tersedia secara umum pada
**28 Oktober 2026**; aplikasi anda masih memerlukan titik semak dan perlindungan terhadap tindakan pendua.
Ia tidak didayakan hanya dengan mengekalkan perbualan.

> **Perkara penting:** Harness Microsoft Copilot dalam Foundry ialah **(pratonton)**. Pilihnya hanya semasa
> penciptaan ejen; penukaran ejen sedia ada tidak disokong. Penggunaan model sendiri tidak
> disokong dan Microsoft tidak mengesyorkan masa jalan pratonton ini untuk beban kerja pengeluaran.

Asingkan keputusan tentang data. **Capability Hosts** masih menentukan lokasi data Agent Service
yang disokong, apa jua jenis ejen yang anda pilih; ia tidak memilih enjin orkestrasi.
Ruang kerja perbualan harness bukan pengganti storan output tahan lama, dan
Capability Host bukan suis untuk mengalihkan setiap fail kotak pasir atau data alat luaran.
Semak sempadan storan dan kelulusan setiap perkhidmatan yang disambungkan.

Copilot Studio juga menawarkan harness Microsoft Copilot bersama harness standardnya.
Pengarangan bahasa semula jadinya **(pratonton)**, kemahiran, hooks, Code Interpreter asli dan memori
**(pratonton)** mempunyai sokongan dan pengebilan Copilot Credits berasaskan penggunaan masing-masing.
Peningkatan Studio **(pratonton)** mencipta ejen harness baharu daripada ejen standard dan bukannya
menukar ejen sedia ada secara langsung.
Jangan gunakan andaian kekangan pratonton atau pengebilan Foundry pada platform lain.

---

## 3. Hosted Agents berbanding Capability Hosts

**Hosted Agents dan Capability Hosts menyelesaikan masalah yang berbeza.**

**Hosted Agents** menyediakan persekitaran pelaksanaan yang diuruskan oleh Microsoft, termasuk pengkomputeran, penskalaan,
identiti, kebolehcerapan dan pengurusan sesi. Anda **tidak** memerlukan Capability Hosts hanya untuk menjalankan
Hosted Agent.

**Capability Hosts** hanya diperlukan apabila anda mahu Agent Service menggunakan **sumber milik
pelanggan** dan bukannya storan yang diuruskan oleh Microsoft. Jika anda berpuas hati dengan
storan, carian vektor dan penyimpanan perbualan lalai yang diuruskan oleh Microsoft, **tiada konfigurasi Capability Host
diperlukan.**

Jika organisasi anda memerlukan **kedaulatan data, kawalan pematuhan atau storan dalam sumber
Azure Cosmos DB, Azure Storage Account dan Azure AI Search anda sendiri**, maka
anda mengkonfigurasi Capability Hosts untuk menyambungkan Agent Service kepada sumber tersebut.
Pilih rangkaian secara berasingan: rangkaian peribadi disokong dengan persediaan asas atau standard,
tertakluk pada [keperluan rangkaian](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Dalam satu ayat:

> Sebuah **Hosted Agent** berkaitan dengan *tempat ejen anda berjalan*. Sebuah **Capability Host** berkaitan dengan *tempat data
> ejen anda disimpan*.

| Aspek | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Pengkomputeran / penskalaan / identiti | ✅ Disediakan | — |
| Kebolehcerapan / penjejakan | ✅ Disediakan | — |
| Pengurusan perbualan dan sesi thread | ✅ Disediakan | Mengalihkan *tempat ia disimpan* |
| Tempat sejarah perbualan disimpan | Diuruskan oleh Microsoft secara lalai | Azure Cosmos DB anda |
| Tempat fail yang dimuat naik disimpan | Diuruskan oleh Microsoft secara lalai | Azure Storage Account anda |
| Tempat pembenaman vektor disimpan | Diuruskan oleh Microsoft secara lalai | Azure AI Search anda |
| Diperlukan untuk menjalankan ejen? | Hanya jika anda memilih jenis hosted agent | ❌ Tidak — pilihan |
| Diperlukan untuk kedaulatan data / storan sendiri? | ❌ Tidak mencukupi secara bersendirian | ✅ Ya |

---

## 4. Persediaan ejen asas berbanding standard

Foundry menerangkan dua konfigurasi data sebagai persediaan ejen **asas** dan **standard** .

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Bila hendak kekal menggunakan persediaan asas (tanpa Capability Host)

- Pembangunan, prototaip dan pengujian.
- Alat dalaman yang mana storan diuruskan oleh Microsoft memenuhi dasar pengendalian data anda.
- Anda mahukan cara terpantas untuk mendapatkan ejen yang berfungsi dengan infrastruktur paling sedikit.

### Bila anda memerlukan persediaan standard (Capability Hosts)

- **Kedaulatan data** — data Agent Service yang disokong mesti kekal dalam langganan Azure/rantau anda.
- **Kawalan keselamatan** — anda mesti menggunakan akaun storan, pangkalan data dan perkhidmatan carian anda sendiri.
- **Pematuhan** — anda mempunyai keperluan kawal selia atau organisasi tentang lokasi data.

Rangkaian peribadi semata-mata tidak memerlukan persediaan standard. Persediaan asas dan standard kedua-duanya menyokong
rangkaian maya sendiri; persediaan standard juga menempatkan data ejen yang disokong dalam sumber anda.

> **Cadangan daripada Microsoft:** gunakan akaun *berasingan* Foundry/projek untuk persediaan standard berbanding
> persediaan asas. Definisi ejen, fail, perbualan dan stor vektor sedia ada **tidak
> dipindahkan** apabila anda menukar storan. Jangan bereksperimen pada projek Pelajaran 4 anda yang berfungsi.

---

## 5. Cara Capability Hosts berfungsi

Sebuah **Capability Host** ialah subsumber yang anda konfigurasikan pada **dua skop**: iaitu **akaun**
Foundry dan **projek**. Foundry. Ia memberitahu Agent Service tempat untuk menyimpan dan memproses data ejen:
sejarah perbualan, muat naik fail dan stor vektor.

Dua peraturan paling penting:

1. **Akaun sebelum projek.** Anda tidak boleh mencipta capability host projek melainkan
   capability host peringkat akaun sudah wujud.
2. **Tiada pewarisan konfigurasi.** Capability host **projek** ialah yang sebenarnya dibaca oleh Agent Service
   untuk menentukan sumber storan/perbualan/vektor yang hendak digunakan. Sambungan peringkat akaun
   tidak *digunakan* secara automatik oleh projek — capability host projek mesti
   merujuknya secara eksplisit.

### Sambungan yang diperlukan oleh persediaan standard

Capability hosts merujuk **sambungan** (yang dicipta dalam akaun Foundry/projek anda) yang menghala ke
sumber Azure anda:

| Sifat capability host | Menyimpan | Sumber Azure anda |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definisi ejen + sejarah perbualan | Azure Cosmos DB |
| `storageConnections` | Muat naik fail / storan blob | Azure Storage Account |
| `vectorStoreConnections` | Pembenaman vektor untuk dapatan semula/carian | Azure AI Search |
| `aiServicesConnections` *(pilihan)* | Penggunaan model anda sendiri | Azure OpenAI |

Setiap sambungan mesti mempunyai `authType`, `category`, `target` (perkhidmatan **URL titik akhir**, bukan
ID sumber), dan `metadata.ResourceId` (ID sumber Azure penuh) yang diisi, jika tidak Agent Service
tidak dapat mengenal pasti sumber pada masa jalan.

### Mengkonfigurasi capability hosts (satah kawalan)

Untuk persekitaran ujian baharu, gunakan [templat Bicep persediaan standard](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
daripada Microsoft. Ia memperuntukkan atau menyambungkan perkhidmatan storan, mengkonfigurasi sambungan dan penetapan peranan,
serta mencipta capability hosts mengikut urutan yang diperlukan. Baca parameter templat **sebelum**
menggunakan: pilih versi model `gpt-5.1` dan kapasiti yang disokong untuk rantau anda dan bukannya
menerima model lalai, dan semak sumber telemetri pilihan. Ini mungkin dikenakan caj
walaupun tiada sesiapa memanggil ejen. Gunakan [persediaan rangkaian peribadi](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
dan bukannya templat rangkaian awam apabila diperlukan.

Berikut ialah **Azure Resource Manager** permintaan yang menggambarkan hanya dua hos keupayaan
sumber; permintaan ini **tidak** mencipta perkhidmatan sandaran, kebenaran atau sambungan. Mula-mula
cipta **hos keupayaan akaun** dan tunggu sehingga peruntukan berjaya:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Kemudian cipta **hos keupayaan projek** yang merujuk sambungan anda:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Kekangan yang perlu diingat:**
> - **Satu hos keupayaan bagi setiap skop.** Hos kedua pada skop yang sama akan memulangkan `409 Conflict`.
> - **Tiada kemas kini.** Untuk mengubah konfigurasi, anda mesti **memadam dan mencipta semula** hos keupayaan itu.
> - **Pemadaman memusnahkan data.** Memadam hos keupayaan akan menghilangkan akses ejen kepada fail,
>   perbualan dan stor vektor yang dirujuknya.

### Sahkan bahawa ia berfungsi

Selepas konfigurasi, jalankan perbualan ujian dan sahkan bahawa:

- Perbualan muncul dalam **Azure Cosmos DB anda**.
- Fail yang dimuat naik muncul dalam **akaun Azure Storage anda**.
- Data vektor muncul dalam **indeks Azure AI Search anda**.

---

## 6. Pengurusan memori & konteks

"Pengurusan sesi" (ciri Hosted Agent) dan kebimbangan tentang "tempat utas disimpan" (Capability Host
bergabung untuk memberikan ejen anda) keupayaan ingatan **memori**:

- Perbualan **Foundry** menyimpan item sembang mengikut turutan. Sebagai alternatif, Responses API boleh
  merantaikan panggilan melalui `previous_response_id`, seperti dalam ujian smoke Lesson 4. Ini tidak
  sama dengan menyimpan keadaan proses sewenang-wenangnya atau mengingati semua sembang terdahulu.
- Dalam **persediaan asas**, keadaan/perbualan disimpan dalam storan yang diuruskan Microsoft.
- Dalam **persediaan standard**, keadaan yang sama disimpan secara berterusan ke **Azure Cosmos DB anda** melalui
  `threadStorageConnections` — memberikan anda sejarah perbualan yang kekal, boleh disoal dan berdaulat.

Utas **ChatKit** Lesson 4 ialah rekod berasingan dalam pangkalan data SQLite bahagian belakang. Item
terkininya dimainkan semula pada permintaan seterusnya. Capability Host tidak **memindahkan** pangkalan data, surihan, trafik MCP atau data alat luaran itu ke Cosmos DB. Ambil kira salinan tersebut
secara berasingan apabila mereka bentuk dasar pengekalan, akses dan pemadaman.
Apabila mereka bentuk dasar pengekalan, akses dan pemadaman, ambil kira salinan tersebut secara berasingan.

**Memori jangka panjang (pratonton).** Perbualan mengingati satu sembang. Untuk mengingati fakta tentang pengguna
merentas perbualan berasingan, gunakan stor memori Foundry yang dibincangkan dalam
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Senarai semak tadbir urus & keselamatan

Gunakan senarai semak ini apabila menaik taraf ejen terhos daripada prototaip kepada pengeluaran:

- [ ] **Dokumentasikan jenis ejen dan pilihan masa jalan;** jangan gunakan masa jalan pratonton seperti
      Microsoft Copilot harness **(pratonton)** dalam Foundry untuk pengeluaran.
- [ ] **Tentukan persediaan asas atau standard** berdasarkan soalan dalam §4 — dokumentasikan keputusan itu.
- [ ] **Kedaulatan data:** jika diperlukan, konfigurasikan Capability Hosts supaya sejarah perbualan
      (Cosmos DB)fail (Storage)dan vektor (AI Search) kekal dalam/rantau langganan anda.
- [ ] **Rangkaian peribadi:** pilih konfigurasi rangkaian maya BYO yang disokong untuk persediaan asas atau
      standard, dan semak kebergantungan keluar dan bukannya menganggap semua trafik alat kekal
      dalam rangkaian anda.
- [ ] **RBAC:** berikan keistimewaan minimum. Untuk mencipta hos keupayaan, anda memerlukan peranan **Contributor** pada
      akaun Foundry; untuk memberikan akses kepada sumber Azure anda, anda memerlukan peranan **User Access Administrator**
      atau **Owner**.
- [ ] **Tadbir urus alat MCP terhos:** semak setiap pelayan MCP yang boleh dipanggil oleh ejen anda dan tetapkan
      **mod kelulusan** (lihat §8). Jangan sekali-kali dedahkan alat luaran yang belum disemak kepada ejen pengeluaran.
- [ ] **Kebolehcerapan:** sahkan bahawa surihan/telemetri dihidupkan (Lesson 3) supaya anda boleh mengaudit panggilan alat.
- [ ] **Kos:** Sumber BYO (Cosmos DB, AI Search, Storage) dikenakan bayaran kepada *langganan* anda —
      tentukan saiz dan pantau sumber tersebut. Persediaan asas menggabungkan storan ke dalam perkhidmatan terurus.

---

## 8. Alat MCP terhos & aliran kerja kelulusan

Developer Onboarding Agent dalam Lesson 4 sudah menggunakan **alat MCP terhos** — iaitu
[pelayan MCP Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — yang ditambah dengan:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Protokol Konteks Model **Model Context Protocol (MCP)** ialah standard terbuka yang membolehkan ejen menemui dan memanggil
alat luaran melalui antara muka seragam. **Alat MCP terhos** membolehkan Foundry memanggil pelayan MCP bagi pihak
ejen. Dua mekanisme tadbir urus penting dalam pengeluaran:

- **`approval_mode`** — mengawal sama ada pemanggil manusia/mesti meluluskan setiap panggilan alat.
  - `never_require` sesuai untuk pelayan baca sahaja yang dipercayai seperti Microsoft Learn.
  - Bagi pelayan yang boleh **menulis** atau mengakses sistem sensitif, wajibkan kelulusan supaya panggilan
    disemak sebelum dilaksanakan. Inilah **aliran kerja kelulusan**.
- **Senarai dibenarkan pelayan** — sambungkan hanya pelayan MCP yang telah anda semak dan percayai. Anggap URL MCP
  seperti kebergantungan pengeluaran yang lain.

> **Latihan reka bentuk:** ubah dasar di atas kertas kepada `always_require`. Di manakah anda akan memaparkan
> nama alat dan argumen, mengesahkan pengulas, serta menghantar kelulusan atau penolakan mereka
> kembali kepada ejen? Penyesuai ChatKit berasaskan teks sahaja dalam Lesson 4 tidak **melaksanakan** proses pergi balik itu;
> menukar bendera sahaja tidak akan mewujudkan UI pengesahan.

---

## Perkara yang disahkan

Disemak pada 10 Disember 2026 dengan `azd` 1.40.2 dan `azure.ai.agents` 1.3.1 terhadap projek
Microsoft Foundry sementara, menggunakan ejen Lesson 4.

- **Dijalankan secara langsung:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` dan `delete --force`.
- **Jalankan secara langsung melalui SDK, bukan CLI:** untuk mencipta, menyenaraikan dan memaparkan sesi. Kependaman log masuk pada
  mesin ujian menyebabkan panggilan setara kepada `azd ai agent sessions create`, `list` dan `show` gagal sekali-sekala, jadi
  arahan tepat dalam [Mengendalikan ejen terhos yang digunakan](#operate-a-deployed-hosted-agent) tidak
  disahkan secara langsung untuk tiga subperintah tersebut (walaupun arahan itu terdapat dalam bantuan CLI).
- **Tidak dijalankan:** persediaan standard dengan Capability Hosts (bahagian 3 hingga 5), storan bawa sendiri dan
  senarai semak tadbir urus. Anggap bahagian tersebut sebagai panduan reka bentuk, dan semak setiap arahan pada halaman Learn yang dipautkan
  sebelum menjalankannya dalam persekitaran anda.

---

## Latihan praktikal

1. **Kelaskan senario.** Bagi setiap senario ini, tentukan sama ada *persediaan* asas *atau standard* dan berikan alasan:
   (a) demo hackathon, (b) pembantu pendaftaran penjagaan kesihatan yang mengendalikan PII, (c) bot FAQ
   dalaman, (d) ejen bank yang mesti menyimpan semua data dalam rantau.
2. **Petakan storan.** Bagi ejen Lesson 4, senaraikan sifat hos keupayaan yang akan menyimpan
   sejarah (a) sembangnya, (b) fail pekerja yang dimuat naik, (c) pembenaman vektor.
3. **Reka aliran kerja kelulusan.** Tambahkan alat MCP "cipta tiket Jira" secara hipotesis kepada ejen.
   Apakah `approval_mode` yang akan anda gunakan dan mengapa?
4. **Pertukaran kos.** Tulis dua atau tiga ayat tentang implikasi kos apabila beralih daripada persediaan asas
   kepada persediaan standard bagi ejen dengan trafik tinggi.
5. **Kelaskan senario: ejen prompt, ejen prompt + Copilot harness atau ejen terhos.**
   Pilih untuk (a) FAQ yang menggunakan alat carian yang disokong, (b) eksperimen pratonton sahaja yang menyelidik
   fail menggunakan kemahiran dan perintah shell, dan (c) aliran kerja pendaftaran pengeluaran dengan
   perisian tengah tersuai, kelulusan dan penyerahan kepada pakar. Terangkan pihak yang mengawal orkestrasi dan sebab
   Microsoft Copilot harness **(pratonton)** dalam Foundry bukan pilihan untuk pengeluaran.

---

## Sumber

- [Templat Bicep dan prasyarat persediaan standard](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Persediaan ejen standard (kesediaan perusahaan terbina dalam)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Gunakan sumber anda sendiri](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Sediakan persekitaran ejen anda (asas berbanding standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Sediakan rangkaian peribadi untuk Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Tambah sambungan kepada projek anda](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Pelayan MCP Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Protokol Konteks Model](https://modelcontextprotocol.io/)
- [Gambaran keseluruhan Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Ejen prompt dalam Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gunakan Microsoft Copilot harness dengan ejen prompt (pratonton)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman Microsoft Copilot harness dan daya tahan ejen terhos](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Ejen yang dikuasakan oleh Microsoft Copilot harness dalam Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan ejen enjin deklaratif dan tersuai untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Penyepaduan Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Daya tahan untuk ejen terhos yang berjalan lama](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Pilihan rangkaian untuk Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Ejen terhos pada kluster AKS anda sendiri (pratonton)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — lihat [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harness dalam Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Naik taraf kepada Microsoft Copilot harness dalam Copilot Studio (pratonton)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Pembersihan:** Jika anda menyediakan makmal khusus, semak sumbernya dan alih keluar kumpulan sumber makmal
setelah selesai. Memadam ejen sahaja tidak menghentikan caj bagi sumber BYO
carian, pangkalan data, storan atau pemantauan. Jangan padam sumber yang dikongsi.

**Sebelumnya:** [Lesson 4 — Penggunaan Ejen](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Seterusnya:** [Lesson 6 — Kotak Alat Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->