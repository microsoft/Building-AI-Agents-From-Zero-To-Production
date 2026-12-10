# Pelajaran 5: Ejen Terhos — Storan, Memori & Tadbir Urus

Dalam [Pelajaran 4](../lesson-4-agentdeployment/README.md) anda menggunakan
Ejen **Terhos Microsoft Foundry** dan menyediakan bahagian hadapan ChatKit untuknya. Pelajaran itu menjawab
soalan *"bagaimanakah saya menerbitkan ejen?"*. Pelajaran ini menjawab soalan yang timbul seterusnya
dalam perusahaan: **Di manakah data ejen saya disimpan? Siapakah yang mengawalnya? Bagaimanakah saya memenuhi keperluan pematuhan,
rangkaian dan tadbir urus?**

Idea paling penting dalam pelajaran ini ialah perbezaan antara **Ejen Terhos** dengan
**Hos Keupayaan** — dua konsep yang mudah dikelirukan tetapi menyelesaikan masalah yang sama sekali berbeza
.

## Objektif Pembelajaran

Pada akhir pelajaran ini, anda akan dapat:

- Terangkan perkara yang diberikan oleh **Ejen Terhos** kepada anda (pelaksanaan yang diurus Microsoft) dan perkara yang **tidak**.
- Terangkan maksud **Hos Keupayaan** dan bila tepatnya anda memerlukannya.
- Pilih antara **persediaan ejen asas** (storan terurus Microsoft) dengan **persediaan ejen standard**
  (sumber Azure milik anda sendiri).
- Fahami cara **sejarah perbualan, muat naik fail dan stor vektor** dikekalkan, serta cara
  menghalakannya ke Azure Cosmos DB, Azure Storage dan Azure AI Search anda sendiri.
- Gunakan kawalan tadbir urus: kedaulatan data, rangkaian peribadi dan **kelulusan alat MCP Terhos**.

---

## Prasyarat

1. Telah menyelesaikan [Pelajaran 4](../lesson-4-agentdeployment/README.md) — anda telah menggunakan ejen terhos.
2. Projek **Microsoft Foundry** dan akaun Azure dengan kebenaran untuk mencipta sumber
   (Cosmos DB, Storage, Azure AI Search) serta menetapkan peranan dalam langganan/dan kumpulan sumber.
3. **Azure CLI** telah disahkan: `az login` (dan `az account set --subscription <id>` jika anda mempunyai
   lebih daripada satu langganan).
4. **Azure Developer CLI** (`azd`) telah dipasang — digunakan untuk aliran penyediaan persediaan standard.
5. **Python 3.12+** dengan kebergantungan kursus dipasang (`pip install -r ../requirements.txt`).
6. Penggunaan model semasa yang belum dihentikan (contohnya `gpt-5.1`). Elakkan GPT-4o yang telah dihentikan / dan GPT-4.1.

> Pelajaran ini kebanyakannya berfokus pada konsep dan satah kawalan. Anda boleh membacanya dari mula hingga akhir tanpa
> menyediakan apa-apa, kemudian gunakan latihan amali apabila anda bersedia mengkonfigurasi
> persediaan standard.

---

## 1. Ejen Terhos: perkara yang diuruskan Foundry untuk anda

Ejen **Terhos** ialah ejen yang *persekitaran pelaksanaannya* diurus sepenuhnya oleh Microsoft
melalui Foundry Agent Service. Apabila anda menggunakan ejen terhos (seperti yang anda lakukan dalam Pelajaran 4), Foundry menyediakan:

- **Pengkomputeran** — masa jalan yang melaksanakan kod dan alat ejen anda.
- **Penskalaan** — replika diskalakan naik atau turun mengikut beban (lihat `agent.yaml` `scale` dalam Pelajaran 4).
- **Identiti** — identiti terurus untuk ejen, supaya ia mengesahkan diri ke Azure tanpa rahsia.
- **Kebolehcerapan** — penjejakan dan telemetri (lihat bahagian kebolehcerapan dalam Pelajaran 3).
- **Pengurusan sesi** — bebenang/perbualan, supaya sembang berbilang giliran "mengingati" giliran sebelumnya.

> **Perkara utama:** Anda **tidak** perlu mengkonfigurasi Hos Keupayaan semata-mata untuk *menjalankan* Ejen
> Terhos. Ejen terhos berfungsi terus dengan infrastruktur terurus Microsoft.

---

## 2. Ejen Terhos berbanding Hos Keupayaan

**Ejen Terhos dan Hos Keupayaan menyelesaikan masalah yang berbeza.**

**Ejen Terhos** menyediakan persekitaran pelaksanaan terurus Microsoft, termasuk pengkomputeran, penskalaan,
identiti, kebolehcerapan dan pengurusan sesi. Anda **tidak** memerlukan Hos Keupayaan semata-mata untuk menjalankan
Ejen Terhos.

**Hos Keupayaan** hanya diperlukan apabila anda mahu Agent Service menggunakan **sumber milik pelanggan
dan bukannya storan terurus Microsoft. Jika anda berpuas hati dengan storan lalai** terurus Microsoft, carian vektor dan pengekalan perbualan,
tiada konfigurasi Hos Keupayaan **diperlukan
..**

Jika organisasi anda memerlukan **kedaulatan data, rangkaian peribadi, kawalan pematuhan atau
storan dalam sumber Azure Cosmos DB, Azure Storage Account dan Azure AI Search anda sendiri**, maka
konfigurasikan Hos Keupayaan untuk menyambungkan Agent Service kepada sumber tersebut.

Dalam satu ayat:

> Ejen **Terhos** berkaitan dengan *tempat ejen anda berjalan*. Hos **Keupayaan** berkaitan dengan *tempat data
> ejen anda disimpan*.

| Keperluan | Ejen Terhos | Hos Keupayaan |
|---------|--------------|-----------------|
| Pengkomputeran / penskalaan / identiti | ✅ Disediakan | — |
| Kebolehcerapan / penjejakan | ✅ Disediakan | — |
| Pengurusan sesi perbualan dan bebenang | ✅ Disediakan | Penghalaan semula *tempat ia disimpan* |
| Tempat sejarah perbualan disimpan | Diurus Microsoft secara lalai | Azure Cosmos DB anda |
| Tempat fail yang dimuat naik disimpan | Diurus Microsoft secara lalai | Azure Storage Account anda |
| Tempat benaman vektor disimpan | Diurus Microsoft secara lalai | Azure AI Search anda |
| Diperlukan untuk menjalankan ejen? | ✅ Ya (ia *ialah* hos ejen) | ❌ Tidak — pilihan |
| Diperlukan untuk kedaulatan data / Storan BYO? | ❌ Tidak mencukupi secara bersendirian | ✅ Ya |

---

## 3. Persediaan ejen asas berbanding standard

Foundry menerangkan dua konfigurasi data sebagai **asas** dan **standard** untuk persediaan ejen.

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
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

### Bila perlu kekal dengan persediaan asas (tiada Hos Keupayaan)

- Pembangunan, prototaip dan ujian.
- Alat dalaman yang mematuhi dasar pengendalian data anda dengan storan terurus Microsoft.
- Anda mahukan cara terpantas untuk mendapatkan ejen yang berfungsi dengan infrastruktur yang paling minimum.

### Bila anda memerlukan persediaan standard (Hos Keupayaan)

- **Kedaulatan data** — semua data ejen mesti kekal dalam langganan Azure anda/wilayah.
- **Kawalan keselamatan** — anda mesti menggunakan akaun storan, pangkalan data dan perkhidmatan carian sendiri.
- **Pematuhan** — anda mempunyai keperluan kawal selia atau organisasi tentang tempat data disimpan.
- **Rangkaian peribadi** — trafik mesti kekal dalam rangkaian maya anda (Rangkaian maya BYO).

> **Syor daripada Microsoft:** gunakan *akaun Foundry* yang berasingan/dan projek untuk persediaan standard berbanding
> persediaan asas. Elakkan mencampurkan jenis persediaan dalam akaun Foundry yang sama.

---

## 4. Cara Hos Keupayaan berfungsi

Hos **Keupayaan** ialah sub-sumber yang anda konfigurasi pada **dua skop**: akaun **Foundry**
dan projek **Foundry**. . Ia memberitahu Agent Service tempat untuk menyimpan dan memproses data ejen:
sejarah perbualan, muat naik fail dan stor vektor.

Dua peraturan paling penting:

1. **Akaun sebelum projek.** Anda tidak boleh mencipta hos keupayaan projek melainkan hos keupayaan
   peringkat akaun telah pun wujud.
2. **Konfigurasi tidak diwarisi.** Hos keupayaan **projek** ialah perkara yang benar-benar dibaca oleh Agent Service
   untuk menentukan sumber storan,/perbualan dan/vektor yang akan digunakan. Sambungan peringkat akaun
   tidak *akan* digunakan secara automatik oleh projek — hos keupayaan projek mesti
   merujuknya secara jelas.

### Sambungan yang diperlukan oleh persediaan standard

Hos keupayaan merujuk kepada **sambungan** (yang dicipta dalam akaun/atau projek) Foundry anda
yang menghala ke sumber Azure anda:

| Sifat hos keupayaan | Menyimpan | Sumber Azure anda |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Takrif ejen + sejarah perbualan | Azure Cosmos DB |
| `storageConnections` | Muat naik fail / storan blob | Azure Storage Account |
| `vectorStoreConnections` | Benaman vektor untuk pengambilan/carian | Azure AI Search |
| `aiServicesConnections` *(pilihan)* | Penggunaan model anda sendiri | Azure OpenAI |

Setiap sambungan mesti mempunyai `authType`, `category`, `target` (URL titik akhir **perkhidmatan**, bukan
ID sumber), dan `metadata.ResourceId` (ID sumber Azure yang lengkap) diisi, jika tidak Agent Service
tidak dapat menyelesaikan lokasi sumber semasa masa jalan.

### Mengkonfigurasi hos keupayaan (satah kawalan)

Hos keupayaan kini diurus melalui **Azure Resource Manager REST API** (belum ada
SDK untuk pengurusan hos keupayaan). Mula-mula cipta hos keupayaan **akaun:** akaun

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Kemudian cipta hos keupayaan **projek** yang merujuk kepada sambungan anda:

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
> - **Satu hos keupayaan bagi setiap skop.** Hos kedua pada skop yang sama akan menghasilkan `409 Conflict`.
> - **Tiada kemas kini.** Untuk mengubah konfigurasi, anda mesti **memadam dan mencipta semula** hos keupayaan itu.
> - **Pemadaman memusnahkan data.** Memadam hos keupayaan akan mengalih keluar akses ejen kepada fail,
>   perbualan dan stor vektor yang dirujuknya.

### Sahkan ia berfungsi

Selepas konfigurasi, jalankan perbualan ujian dan sahkan bahawa:

- Perbualan muncul dalam **Azure Cosmos DB anda**.
- Fail yang dimuat naik muncul dalam **akaun Azure Storage anda**.
- Data vektor muncul dalam **indeks Azure AI Search anda**.

---

## 5. Pengurusan memori & konteks

"Pengurusan sesi" (ialah ciri Ejen Terhos) dan "tempat bebenang disimpan" (ialah perkara yang berkaitan dengan
Hos Keupayaan) yang digabungkan untuk memberikan ejen anda **memori**:

- Satu **bebenang** (perbualan) menyimpan giliran sembang mengikut turutan. Bebenang panggilan Responses API
  bersama-sama melalui `previous_response_id` (anda melihatnya dalam ujian ringkas Pelajaran 4).
- Dalam **persediaan asas**, keadaan perbualan bebenang/disimpan dalam storan terurus Microsoft.
- Dalam **persediaan standard**, keadaan yang sama dikekalkan dalam **Azure Cosmos DB anda** melalui
  `threadStorageConnections` — memberikan anda sejarah perbualan yang berterusan, boleh disoal dan berdaulat.

Inilah perbezaan antara ejen yang "mengingati dalam satu sesi" dengan sistem perusahaan
yang mengekalkan setiap perbualan dalam sempadan pematuhan anda sendiri.

---

## 6. Senarai semak tadbir urus & keselamatan

Gunakan senarai semak ini apabila memindahkan ejen terhos daripada prototaip ke produksi:

- [ ] **Tentukan persediaan asas atau standard** berdasarkan soalan dalam §3 — dokumentasikan keputusan.
- [ ] **Kedaulatan data:** jika diperlukan, konfigurasikan Hos Keupayaan supaya sejarah perbualan
      (Cosmos DB), fail (Storage)dan vektor (AI Search) kekal dalam langganan/dan wilayah anda.
- [ ] **Rangkaian peribadi:** untuk persediaan standard, hadkan trafik dengan Bring Your Own Virtual
      Network supaya data tidak dapat meninggalkan rangkaian anda (membantu mencegah penyingkiran data).
- [ ] **RBAC:** berikan keistimewaan minimum. Penciptaan hos keupayaan memerlukan peranan **Contributor** pada
      akaun Foundry; pemberian akses kepada sumber Azure anda memerlukan **User Access Administrator**
      atau **Owner**.
- [ ] **Tadbir urus alat MCP Terhos:** semak setiap pelayan MCP yang boleh dipanggil oleh ejen anda dan tetapkan
      **mod kelulusan** (lihat §7). Jangan sekali-kali dedahkan alat luaran yang belum disemak kepada ejen produksi.
- [ ] **Kebolehcerapan:** sahkan penjejakan dan/telemetri dihidupkan (dalam Pelajaran 3) supaya anda boleh mengaudit panggilan alat.
- [ ] **Kos:** Sumber BYO (Cosmos DB, AI Search, Storage) dibilkan kepada *langganan* anda —
      tentukan saiz dan pantau sumber tersebut. Persediaan asas merangkumi storan dalam perkhidmatan terurus.

---

## 7. Alat MCP Terhos & aliran kerja kelulusan

Ejen Developer Onboarding dalam Pelajaran 4 sudah menggunakan **alat MCP Terhos** — iaitu
[pelayan MCP Microsoft Learn](https://learn.microsoft.com/api/mcp) — yang ditambahkan dengan:

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Protokol **Konteks Model (MCP)** ialah standard terbuka yang membolehkan ejen menemui dan memanggil
alat luaran melalui antara muka seragam. **Alat MCP Terhos** membolehkan Foundry memanggil pelayan MCP bagi pihak
ejen. Dua kawalan tadbir urus penting dalam produksi:

- **`approval_mode`** — mengawal sama ada/pemanggil manusia mesti meluluskan setiap penggunaan alat.
  - `never_require` sesuai untuk pelayan baca sahaja yang dipercayai seperti Microsoft Learn.
  - Bagi pelayan yang boleh **menulis** atau mengakses sistem sensitif, wajibkan kelulusan supaya panggilan
    disemak sebelum dilaksanakan. Inilah **aliran kerja kelulusan**.
- **Senarai pelayan yang dibenarkan** — hanya sambungkan pelayan MCP yang telah anda semak dan percayai. Anggap
  URL seperti kebergantungan produksi yang lain.

> **Cuba:** ubah ejen Pelajaran 4 untuk `approval_mode` mewajibkan kelulusan, gunakan semula dan
> perhatikan cara panggilan alat kini dijeda untuk pengesahan sebelum dijalankan.

---

## Latihan amali

1. **Klasifikasikan senario.** Bagi setiap senario ini, tentukan *persediaan* asas *atau* standard dan berikan justifikasi:
   (a) demo hackathon, (b) pembantu pendaftaran penjagaan kesihatan yang mengendalikan PII, (c) bot FAQ
   dalaman, (d) ejen bank yang mesti menyimpan semua data dalam wilayah.
2. **Petakan storan.** Bagi ejen Pelajaran 4, senaraikan sifat hos keupayaan yang akan menyimpan
   sejarah (a) sembangnya, (b) fail pekerja yang dimuat naik, (c) benaman vektor.
3. **Reka aliran kerja kelulusan.** Tambahkan alat MCP "cipta tiket Jira" secara hipotesis kepada ejen.
   Apakah `approval_mode` yang akan anda gunakan dan mengapa?
4. **Pertukaran kos.** Tulis dua atau tiga ayat tentang implikasi kos apabila beralih daripada persediaan asas
   kepada persediaan standard untuk ejen dengan trafik tinggi.

---

## Sumber

- [Hos keupayaan — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Persediaan ejen standard (kesediaan perusahaan terbina dalam)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Gunakan sumber anda sendiri](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Sediakan persekitaran ejen anda (asas berbanding standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Sediakan rangkaian peribadi untuk Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Tambahkan sambungan pada projek anda](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Pelayan MCP Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Protokol Konteks Model](https://modelcontextprotocol.io/)

---

**Sebelumnya:** [Pelajaran 4 — Penggunaan Ejen](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Seterusnya:** [Pelajaran 6 — Kotak Alat Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->