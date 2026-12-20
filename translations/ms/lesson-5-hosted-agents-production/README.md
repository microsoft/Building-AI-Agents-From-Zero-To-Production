# Pelajaran 5: Ejen Dihoskan Pengeluaran — Storan, Memori & Tadbir Urus

Dalam [Pelajaran 4](../lesson-4-agentdeployment/README.md) anda menggunakan
Ejen **Dihoskan Microsoft Foundry** sebagai
pelajaran itu menjawab *"bagaimanakah saya menghantar ejen?"*. Pelajaran ini menjawab soalan seterusnya
dalam perusahaan: **Di manakah data ejen saya disimpan? Siapakah yang mengawalnya? Bagaimanakah saya memenuhi keperluan pematuhan,
rangkaian dan tadbir urus?**

Idea paling penting dalam pelajaran ini ialah perbezaan antara **Ejen Dihoskan** dengan
**Hos Keupayaan** — dua konsep yang mudah dikelirukan tetapi menyelesaikan masalah yang berbeza sama sekali
.

## Objektif Pembelajaran

Pada akhir pelajaran ini, anda akan dapat:

- Terangkan perkara yang diberikan oleh **Ejen Dihoskan** kepada anda (pelaksanaan yang diurus oleh Microsoft) dan perkara yang **tidak**.
- Pilih pihak yang memiliki orkestrasi: ejen gesaan, kerangka kerja Microsoft Copilot **(pratonton)** dalam
  Foundry atau kod ejen dihoskan anda.
- Terangkan maksud **Hos Keupayaan** dan bila anda benar-benar memerlukannya.
- Pilih antara **persediaan ejen asas** (storan yang diurus oleh Microsoft) dengan **persediaan ejen standard**
  (sumber Azure anda sendiri).
- Fahami cara **sejarah perbualan, muat naik fail dan storan vektor** dikekalkan, serta cara
  mengalihkannya ke Azure Cosmos DB, Azure Storage dan Azure AI Search anda sendiri.
- Gunakan kawalan tadbir urus: kedaulatan data, rangkaian peribadi dan **kelulusan alat MCP Dihoskan**.

---

## Prasyarat

1. Selesaikan [Pelajaran 4](../lesson-4-agentdeployment/README.md) — anda telah menggunakan ejen dihoskan.
2. Projek **Microsoft Foundry** dan akaun Azure dengan kebenaran untuk mencipta sumber
   (Cosmos DB, Storage, Azure AI Search) serta memberikan peranan dalam langganan/dan kumpulan sumber.
3. **Azure CLI** telah disahkan: `az login` (dan `az account set --subscription <id>` jika anda mempunyai
   lebih daripada satu langganan).
4. Jika anda mengikuti prosedur peruntukan pilihan, **Azure CLI dengan Bicep** serta kuota untuk
   model, SKU dan rantau yang dipilih. Pemasangan pakej Python tidak diperlukan untuk pelajaran ini.

> Pelajaran ini kebanyakannya berfokus pada konsep dan satah kawalan. Anda boleh membacanya dari awal hingga akhir tanpa
> memperuntukkan apa-apa, kemudian gunakan latihan amali apabila anda bersedia untuk mengkonfigurasi
> persediaan standard.

---

## 1. Ejen Dihoskan: perkara yang diuruskan oleh Foundry untuk anda

Satu **Ejen Dihoskan** ialah ejen yang *persekitaran pelaksanaannya* diurus sepenuhnya oleh Microsoft
Foundry Agent Service. Apabila anda menggunakan ejen dihoskan (seperti yang anda lakukan dalam Pelajaran 4), Foundry menyediakan:

- **Pengkomputeran** — persekitaran masa jalan yang melaksanakan kod dan alat ejen anda.
- **Saiz pengkomputeran** — Foundry mengurus peruntukan kotak pasir; permintaan dalam `azure.yaml` Pelajaran 4
  menentukan CPU dan memori bagi setiap kotak pasir.
- **Identiti** — identiti terurus untuk ejen supaya ia mengesahkan diri ke Azure tanpa rahsia.
- **Kebolehcerapan** — penjejakan dan telemetri (lihat bahagian kebolehcerapan dalam Pelajaran 3).
- **Pengurusan sesi** — platform mengurus sesi yang dihoskan. Pemanggil masih perlu mengenal pasti
  perbualan, merantaikan respons atau menghantar sejarah yang diperlukan untuk giliran seterusnya.

> **Perkara utama:** Anda **tidak** perlu mengkonfigurasi Hos Keupayaan semata-mata untuk *menjalankan* Ejen
> Dihoskan. Ejen dihoskan terus berfungsi pada infrastruktur yang diurus oleh Microsoft.

> **Pilihan pengehosan (pratonton).** Secara lalai, Foundry turut mengendalikan pengkomputeran. Jika
> organisasi anda mesti menjalankan beban kerja ejen dalam sempadan Kubernetesnya sendiri, Foundry boleh mengehos
> ejen kontena yang sama pada kluster **AKS milik anda**. Ini memindahkan operasi kluster kepada anda
> dan mempunyai perbezaan ciri. Lihat [Pelajaran 8](../lesson-8-hosted-agents-on-aks/README.md).

### Mengendalikan ejen dihoskan yang telah digunakan

Daripada **direktori penggunaan yang dimulakan** dalam Pelajaran 4, periksa versi dan titik akhir yang boleh dipanggil
. `show` menunjukkan sama ada versi itu aktif; `endpoint show` menunjukkan cara klien boleh
mengaksesnya. Kedua-dua arahan tidak menghantar permintaan model.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Gunakan `agent_session_id` yang dikembalikan oleh `create` untuk `SESSION_ID` di bawah (Bash). Sesi ini ialah
kotak pasir yang diasingkan daripada VM, **bukan** transkrip. Biasanya, pemanggilan pertama mencipta satu untuk anda;
cipta satu secara jelas apabila anda perlu menyediakan fail sebelum permintaan pertama.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` melepaskan pengkomputeran yang sedang berjalan dan mengekalkan fail sesi biasa; `delete` secara kekal
mengalih keluar sesi dan failnya. Kedua-duanya bukan pengganti untuk memadamkan perbualan Responses.
Foundry menskalakan **mengikut sesi**, bukan mengikut replika: peruntukan CPU dan RAM Pelajaran 4 dibilkan
bagi setiap kotak pasir aktif, termasuk masa melahu sehingga penggantungan. Semak [ketersediaan mengikut rantau bagi ejen dihoskan
dan harga](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
sebelum memilih rantau penggunaan. Tiada suis pratonton diperlukan untuk latihan ini.
Untuk memanggil ejen secara automatik mengikut pemasa atau peristiwa, lihat [Pelajaran 10: rutin](../lesson-10-routines/README.md) (pratonton).
Untuk gerbang penilaian permintaan tarik, ujian asap, penggunaan berperingkat dan promosi, lihat
[Pelajaran 13: CI/CD untuk Ejen](../lesson-13-agent-cicd/README.md).

---

## 2. Ejen Dihoskan, ejen gesaan atau kerangka kerja Copilot?

Dalam [Pelajaran 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), anda memilih jenis ejen
sebelum memilih butiran penggunaan. Satu **Ejen Dihoskan** berkaitan dengan *tempat ejen anda dijalankan*, tetapi
pilihan jenis dan masa jalan juga menentukan **pihak yang memiliki orkestrasi**. Pengehosan Foundry
tidak bermakna Foundry menentukan aliran kawalannya.

| Pilihan dalam Foundry | Siapakah yang memiliki orkestrasi? | Perkara yang anda selenggara | Pilih apabila |
|---|---|---|---|
| **Ejen gesaan** | Foundry menyelaraskan model yang dikonfigurasikan dan alat yang disokong | Takrif berversi: model, arahan dan alat | Konfigurasi memenuhi keperluan tugas |
| **Ejen gesaan dengan kerangka kerja Microsoft Copilot (pratonton)** | Microsoft mengendalikan gelung terurus, alat, kemahiran, ruang kerja kotak pasir dan perwakilan subejen terbina dalam | Takrif ejen gesaan serta alat dan kemahiran yang disemak | Anda memerlukan kerja berbilang langkah menggunakan alat, kemahiran, fail atau arahan tanpa mengendalikan masa jalan |
| **Ejen dihoskan** | Anda memiliki kerangka kerja dan aliran kawalan aplikasi; Foundry mengurus pengehosan | Kod, kontena, kebergantungan, perisian tengah dan tingkah laku pemulihan | Anda memerlukan keadaan tersuai, percabangan, kelulusan manusia, serahan tugas atau orkestrasi berbilang ejen |

Kerangka kerja itu ialah **pilihan masa jalan untuk ejen gesaan**, bukan jenis ejen yang lain. Ejen gesaan
dengan atau tanpa kerangka kerja dipanggil melalui Responses API. Pilih ejen dihoskan jika
anda perlu mengubah kerangka kerja, kebergantungan atau model proses dan bukannya mengkonfigurasi
gelung terurus. Ketahanan untuk ejen dihoskan yang berjalan lama tersedia secara umum pada
**28 Oktober 2026**; aplikasi anda masih memerlukan titik semak dan perlindungan daripada tindakan pendua.
Ciri itu tidak diaktifkan hanya dengan mengekalkan perbualan.

> **Perkara utama:** Kerangka kerja Microsoft Copilot dalam Foundry ialah **(pratonton)**. Pilihnya hanya semasa
> penciptaan ejen; ejen sedia ada tidak boleh ditukar. Model bawa sendiri tidak
> disokong dan Microsoft tidak mengesyorkan masa jalan pratonton ini untuk beban kerja pengeluaran.

Asingkan keputusan data. **Hos Keupayaan** tetap menentukan tempat data Agent Service yang disokong
disimpan, tanpa mengira jenis ejen yang anda pilih; ia tidak memilih enjin orkestrasi.
Ruang kerja perbualan kerangka kerja itu bukan pengganti storan output yang berterusan, dan
Hos Keupayaan bukan suis untuk mengalihkan setiap fail kotak pasir atau data alat luaran.
Semak storan dan sempadan kelulusan bagi setiap perkhidmatan yang disambungkan.

Copilot Studio turut menawarkan kerangka kerja Microsoft Copilot bersama kerangka kerja standardnya.
Pengarangan bahasa semula jadinya **(pratonton)**, kemahiran, cangkuk, Code Interpreter natif dan memori
**(pratonton)** mempunyai sokongan tersendiri dan pengebilan Copilot Credits berdasarkan penggunaan.
Naik taraf Studio **(pratonton)** mencipta ejen kerangka kerja baharu daripada ejen standard dan bukannya
menukar ejen sedia ada di tempat yang sama.
Jangan pindahkan kekangan pratonton atau andaian pengebilan Foundry ke platform lain.

---

## 3. Ejen Dihoskan berbanding Hos Keupayaan

**Ejen Dihoskan dan Hos Keupayaan menyelesaikan masalah yang berbeza.**

**Ejen Dihoskan** menyediakan persekitaran pelaksanaan terurus Microsoft, termasuk pengkomputeran, penskalaan,
identiti, kebolehcerapan dan pengurusan sesi. Anda **tidak** memerlukan Hos Keupayaan semata-mata untuk menjalankan
Ejen Dihoskan.

**Hos Keupayaan** hanya diperlukan apabila anda mahu Agent Service menggunakan **sumber milik pelanggan
dan bukannya** storan yang diurus oleh Microsoft. Jika anda berpuas hati dengan storan terurus Microsoft
carian vektor dan pengekalan perbualan lalai, **tiada konfigurasi
Hos Keupayaan diperlukan.**

Jika organisasi anda memerlukan **kedaulatan data, kawalan pematuhan atau storan dalam sumber
Azure Cosmos DB, Azure Storage Account dan Azure AI Search milik anda**, maka
anda mengkonfigurasi Hos Keupayaan untuk menyambungkan Agent Service kepada sumber tersebut.
Pilih rangkaian secara berasingan: rangkaian peribadi disokong dengan persediaan asas atau standard,
tertakluk pada [keperluan rangkaian](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Ringkasnya:

> Ejen **Dihoskan** berkaitan dengan *tempat ejen anda dijalankan*. Hos **Keupayaan** berkaitan dengan *tempat data
> ejen anda disimpan*.

| Perkara | Ejen Dihoskan | Hos Keupayaan |
|---------|--------------|-----------------|
| Pengkomputeran / penskalaan / identiti | ✅ Disediakan | — |
| Kebolehcerapan / penjejakan | ✅ Disediakan | — |
| Pengurusan sesi perbualan dan urutan perbualan | ✅ Disediakan | Pengalihan *tempat ia disimpan* |
| Tempat sejarah perbualan disimpan | Diurus oleh Microsoft secara lalai | Azure Cosmos DB anda |
| Tempat fail yang dimuat naik disimpan | Diurus oleh Microsoft secara lalai | Azure Storage Account anda |
| Tempat benaman vektor disimpan | Diurus oleh Microsoft secara lalai | Azure AI Search anda |
| Diperlukan untuk menjalankan ejen? | Hanya jika anda memilih jenis ejen dihoskan | ❌ Tidak — pilihan |
| Diperlukan untuk kedaulatan data / Storan bawa sendiri? | ❌ Tidak mencukupi secara bersendirian | ✅ Ya |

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

### Bila perlu kekal menggunakan persediaan asas (tiada Hos Keupayaan)

- Pembangunan, prototaip dan pengujian.
- Alat dalaman yang dasar pengendalian datanya membenarkan storan yang diurus oleh Microsoft.
- Anda mahukan cara terpantas untuk menghasilkan ejen yang berfungsi dengan infrastruktur minimum.

### Bila anda memerlukan persediaan standard (Hos Keupayaan)

- **Kedaulatan data** — data Agent Service yang disokong mesti kekal dalam langganan Azure anda/dan rantau anda.
- **Kawalan keselamatan** — anda mesti menggunakan akaun storan, pangkalan data dan perkhidmatan carian sendiri.
- **Pematuhan** — anda mempunyai keperluan kawal selia atau organisasi tentang tempat data disimpan.

Rangkaian peribadi sahaja tidak memerlukan persediaan standard. Persediaan asas dan standard kedua-duanya menyokong
rangkaian maya bawa sendiri; persediaan standard turut menempatkan data ejen yang disokong dalam sumber anda.

> **Syor daripada Microsoft:** gunakan *akaun Foundry* projek yang berasingan/untuk persediaan standard dan
> asas. Takrif ejen, fail, perbualan dan storan vektor sedia ada **tidak
> dipindahkan** apabila anda menukar storan. Jangan bereksperimen pada projek Pelajaran 4 yang sedang berfungsi.

---

## 5. Cara Hos Keupayaan berfungsi

Satu **Hos Keupayaan** ialah sub-sumber yang anda konfigurasikan pada **dua skop**: akaun **Foundry**
dan projek **Foundry**. Ia memberitahu Agent Service tempat data ejen disimpan dan diproses:
sejarah perbualan, muat naik fail dan storan vektor.

Dua peraturan paling penting:

1. **Akaun sebelum projek.** Anda tidak boleh mencipta hos keupayaan projek melainkan hos keupayaan
   peringkat akaun sudah wujud.
2. **Konfigurasi tidak diwarisi.** Hos keupayaan **peringkat** projek ialah perkara yang
   sebenarnya dibaca oleh Agent Service untuk menentukan sumber storan,/perbualan dan/vektor yang akan digunakan. Sambungan peringkat akaun
   ialah *bukan* secara automatik digunakan oleh projek — hos keupayaan projek mesti
   merujuknya secara jelas.

### Sambungan yang diperlukan oleh persediaan standard

Hos keupayaan merujuk kepada **sambungan** (yang dicipta dalam akaun Foundry atau/projek Foundry) anda, yang menunjuk kepada
sumber Azure anda:

| Sifat hos keupayaan | Menyimpan | Sumber Azure anda |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Takrif ejen + sejarah perbualan | Azure Cosmos DB |
| `storageConnections` | Muat naik fail / storan blob | Azure Storage Account |
| `vectorStoreConnections` | Benaman vektor untuk mendapatkan semula/carian | Azure AI Search |
| `aiServicesConnections` *(pilihan)* | Penggunaan model anda sendiri | Azure OpenAI |

Setiap sambungan mesti mempunyai `authType`, `category`, `target` (URL titik akhir **perkhidmatan**, bukan
ID sumber), dan `metadata.ResourceId` (ID sumber Azure penuh) diisi; jika tidak, Agent Service
tidak dapat menyelesaikan sumber itu semasa masa jalan.

### Mengkonfigurasi hos keupayaan (satah kawalan)

Untuk persekitaran ujian baharu, gunakan [templat Bicep persediaan standard Microsoft](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Templat ini memperuntukkan atau menyambungkan perkhidmatan storan, mengkonfigurasi sambungan dan penetapan peranan,
serta mencipta hos keupayaan mengikut turutan yang diperlukan. Baca parameter templat **sebelum**
menggunakannya: pilih `gpt-5.1` versi dan kapasiti model yang disokong untuk rantau anda dan bukannya
menerima model lalai, dan semak sumber telemetri pilihan. Tindakan ini boleh dikenakan caj
walaupun tiada sesiapa memanggil ejen. Gunakan [persediaan rangkaian peribadi](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
dan bukannya templat rangkaian awam apabila diperlukan.

Berikut ialah **Azure Resource Manager** permintaan yang menggambarkan hanya dua sumber hos keupayaan
; ia **tidak** mencipta perkhidmatan, keizinan atau sambungan yang mendasarinya. Mula-mula
cipta **hos keupayaan akaun** dan tunggu sehingga peruntukan berjaya:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Kemudian cipta hos keupayaan **projek** yang merujuk sambungan anda:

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

> **Kekangan yang perlu diingati:**
> - **Satu hos keupayaan bagi setiap skop.** Hos kedua pada skop yang sama akan memulangkan `409 Conflict`.
> - **Tiada kemas kini.** Untuk mengubah konfigurasi, anda mesti **memadam dan mencipta semula** hos keupayaan itu.
> - **Pemadaman bersifat memusnahkan.** Memadam hos keupayaan akan menarik balik akses ejen kepada fail,
>   perbualan dan stor vektor yang ditujunya.

### Sahkan ia berfungsi

Selepas konfigurasi, jalankan perbualan ujian dan sahkan bahawa:

- Perbualan muncul dalam **Azure Cosmos DB anda**.
- Fail yang dimuat naik muncul dalam **akaun Azure Storage anda**.
- Data vektor muncul dalam **indeks Azure AI Search anda**.

---

## 6. Pengurusan memori & konteks

"Pengurusan sesi" (ciri Hosted Agent) dan "tempat utas disimpan" (hos keupayaan
bergabung) untuk memberikan ejen anda **memori**:

- Perbualan **Foundry** menyimpan item sembang mengikut turutan. Sebagai alternatif, Responses API boleh
  merangkaikan panggilan melalui `previous_response_id`, seperti dalam ujian asap Lesson 4. Ini tidak
  sama dengan menyimpan keadaan proses sewenang-wenangnya atau mengingati semua sembang terdahulu.
- Pada **persediaan asas**, keadaan perbualan/utas disimpan dalam storan terurus Microsoft.
- Pada **persediaan standard**, keadaan yang sama disimpan secara berterusan ke **Azure Cosmos DB anda** melalui
  `threadStorageConnections` — memberikan anda sejarah perbualan yang berkekalan, boleh disoal dan berdaulat.

Utas ChatKit **Lesson 4** ialah rekod berasingan dalam pangkalan data SQLite bahagian belakang. Item
terkini akan dimainkan semula pada permintaan seterusnya. Hos Keupayaan tidak **memindahkan** pangkalan data itu, jejak, trafik MCP atau data alat luaran ke dalam Cosmos DB. Ambil kira salinan tersebut
secara berasingan apabila mereka bentuk dasar pengekalan, akses dan pemadaman.
semasa mereka bentuk dasar pengekalan, akses dan pemadaman.

**Memori jangka panjang (pratonton).** Perbualan mengingati satu sembang. Untuk mengingati fakta pengguna
merentas perbualan berasingan, gunakan stor memori Foundry yang dibincangkan dalam
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Senarai semak tadbir urus & keselamatan

Gunakan senarai semak ini apabila menaik taraf ejen terhos daripada prototaip kepada pengeluaran:

- [ ] **Dokumentasikan jenis ejen dan pilihan masa jalan;** jangan gunakan masa jalan pratonton seperti
      Microsoft Copilot harness **(pratonton)** dalam Foundry untuk pengeluaran.
- [ ] **Tentukan persediaan asas atau standard** menggunakan soalan dalam §4 — dokumentasikan keputusan itu.
- [ ] **Kedaulatan data:** jika diperlukan, konfigurasikan Hos Keupayaan supaya sejarah perbualan
      (Cosmos DB), fail (Storage)dan vektor (AI Search) kekal dalam langganan anda/dan rantau anda.
- [ ] **Rangkaian peribadi:** pilih konfigurasi rangkaian maya BYO yang disokong untuk persediaan asas atau
      standard, dan semak kebergantungan keluar dan bukannya mengandaikan semua trafik alat kekal
      dalam rangkaian anda.
- [ ] **RBAC:** berikan keistimewaan minimum. Penciptaan hos keupayaan memerlukan peranan **Contributor** pada
      akaun Foundry; pemberian akses kepada sumber Azure anda memerlukan **User Access Administrator**
      atau **Owner**.
- [ ] **Tadbir urus alat MCP terhos:** semak setiap pelayan MCP yang boleh dipanggil oleh ejen anda dan tetapkan
      **mod kelulusan** (lihat §8). Jangan sekali-kali dedahkan alat luaran yang belum disemak kepada ejen pengeluaran.
- [ ] **Kebolehcerapan:** sahkan penjejakan/telemetri dihidupkan (Lesson 3) supaya anda boleh mengaudit panggilan alat.
- [ ] **Kos:** Sumber BYO (Cosmos DB, AI Search, Storage) dibilkan kepada *langganan* anda —
      tentukan saiz dan pantau sumber tersebut. Persediaan asas menggabungkan storan ke dalam perkhidmatan terurus.

---

## 8. Alat MCP terhos & aliran kerja kelulusan

Ejen Onboarding Pembangun dalam Lesson 4 sudah menggunakan **alat MCP terhos** — iaitu
[pelayan MCP Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — yang ditambah menggunakan:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Protokol **Konteks Model (MCP)** ialah piawaian terbuka yang membolehkan ejen menemui dan memanggil
alat luaran melalui antara muka yang seragam. **Alat MCP terhos** membolehkan Foundry memanggil pelayan MCP bagi pihak
ejen. Dua mekanisme tadbir urus penting dalam pengeluaran:

- **`approval_mode`** — mengawal sama ada pemanggil manusia/mesti meluluskan setiap seruan alat.
  - `never_require` sesuai untuk pelayan dipercayai baca sahaja seperti Microsoft Learn.
  - Bagi pelayan yang boleh **menulis** atau mencapai sistem sensitif, wajibkan kelulusan supaya panggilan
    disemak sebelum dilaksanakan. Inilah **aliran kerja kelulusan**.
- **Senarai benarkan pelayan** — hanya sambungkan pelayan MCP yang telah anda semak dan percayai. Anggap URL MCP
  seperti kebergantungan pengeluaran yang lain.

> **Latihan reka bentuk:** ubah dasar di atas kertas kepada `always_require`. Di manakah anda akan memaparkan
> nama dan argumen alat, mengesahkan identiti penyemak, serta menghantar kelulusan atau penolakan mereka
> kembali kepada ejen? Penyesuai ChatKit berasaskan teks dalam Lesson 4 tidak **melaksanakan** perjalanan pergi balik itu;
> mengubah bendera sahaja tidak akan mewujudkan UI pengesahan.

---

## Perkara yang disahkan

Disemak pada 10 Disember 2026 dengan `azd` 1.40.2 dan `azure.ai.agents` 1.3.1 terhadap projek
Microsoft Foundry sementara, menggunakan ejen Lesson 4.

- **Dijalankan secara langsung:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` dan `delete --force`.
- **Jalankan secara langsung melalui SDK, bukan CLI:** untuk mencipta, menyenaraikan dan memaparkan sesi. Kependaman log masuk pada mesin
  ujian menyebabkan panggilan yang setara `azd ai agent sessions create`, `list` dan `show` gagal sekali-sekala, jadi
  arahan tepat dalam [Mengendalikan ejen terhos yang telah digunakan](#operate-a-deployed-hosted-agent) belum
  disahkan secara langsung untuk tiga subperintah tersebut (ia memang wujud dalam bantuan CLI).
- **Tidak dijalankan:** persediaan standard dengan Hos Keupayaan (bahagian 3 hingga 5), storan milik sendiri, dan
  senarai semak tadbir urus. Anggap bahagian tersebut sebagai panduan reka bentuk, dan semak setiap arahan pada halaman Learn yang dipautkan
  sebelum menjalankannya dalam persekitaran anda.

---

## Latihan amali

1. **Kelaskan senario.** Bagi setiap senario ini, tentukan *persediaan asas* atau *standard* dan berikan justifikasi:
   (a) demo hackathon, (b) pembantu orientasi penjagaan kesihatan yang mengendalikan PII, (c) bot
   Soalan Lazim dalaman, (d) ejen bank yang mesti menyimpan semua data dalam rantau.
2. **Petakan storan.** Bagi ejen Lesson 4, senaraikan sifat hos keupayaan yang akan menyimpan
   sejarah (a) sembangnya, (b) fail pekerja yang dimuat naik, (c) benaman vektor.
3. **Reka bentuk aliran kerja kelulusan.** Tambahkan alat MCP "cipta tiket Jira" secara hipotesis kepada ejen.
   Apakah `approval_mode` yang akan anda gunakan dan mengapa?
4. **Pertimbangan kos.** Tulis dua atau tiga ayat tentang implikasi kos apabila beralih daripada persediaan asas
   kepada persediaan standard bagi ejen yang menerima trafik tinggi.
5. **Kelaskan senario: ejen prompt, ejen prompt + Copilot harness, atau ejen terhos.**
   Pilih untuk (a) Soalan Lazim yang menggunakan alat carian yang disokong, (b) eksperimen pratonton sahaja yang menyelidik
   fail dengan kemahiran dan arahan shell, dan (c) aliran kerja orientasi pengeluaran dengan
   perisian perantara tersuai, kelulusan dan serahan kepada pakar. Terangkan pihak yang bertanggungjawab terhadap orkestrasi dan sebab
   Microsoft Copilot harness **(pratonton)** dalam Foundry bukan pilihan untuk pengeluaran.

---

## Sumber

- [Templat Bicep persediaan standard dan prasyarat](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Hos keupayaan — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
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
- [Bandingkan ejen deklaratif dan ejen enjin tersuai untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Penyepaduan Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Daya tahan untuk ejen terhos yang berjalan lama](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Pilihan rangkaian untuk Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Ejen terhos pada kluster AKS anda sendiri (pratonton)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — lihat [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harness dalam Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Naik taraf kepada Microsoft Copilot harness dalam Copilot Studio (pratonton)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Pembersihan:** Jika anda menyediakan makmal khusus, semak sumbernya dan alih keluar kumpulan sumber makmal
apabila selesai. Memadam ejen sahaja tidak menghentikan pengebilan untuk sumber BYO
carian, pangkalan data, storan atau pemantauan. Jangan padam sumber yang dikongsi.

**Sebelumnya:** [Lesson 4 — Penggunaan Ejen](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Seterusnya:** [Lesson 6 — Kotak Alat Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->