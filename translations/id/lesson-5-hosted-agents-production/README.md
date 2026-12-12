# Pelajaran 5: Agen Hosted Produksi — Penyimpanan, Memori & Tata Kelola

Di [Pelajaran 4](../lesson-4-agentdeployment/README.md) Anda men-deploy
Agen Developer Onboarding **Microsoft Foundry Hosted Agent** dan memasang frontend ChatKit di depannya. Pelajaran
tersebut menjawab *"bagaimana cara merilis agen?"*. Pelajaran ini menjawab pertanyaan berikutnya
di lingkungan perusahaan: **Di mana data agen saya disimpan? Siapa yang mengendalikannya? Bagaimana cara memenuhi persyaratan kepatuhan,
jaringan, dan tata kelola?**

Gagasan terpenting dalam pelajaran ini adalah perbedaan antara **Hosted Agent** dan
**Capability Host** — dua konsep yang mudah tertukar, tetapi menyelesaikan masalah yang sepenuhnya berbeda
.

## Tujuan Pembelajaran

Di akhir pelajaran ini, Anda akan mampu:

- Menjelaskan apa yang diberikan **Hosted Agent** kepada Anda (eksekusi yang dikelola Microsoft) dan apa yang **tidak**.
- Memilih pihak yang memiliki orkestrasi: prompt agent, harness Microsoft Copilot **(pratinjau)** di
  Foundry, atau kode hosted-agent Anda.
- Menjelaskan apa itu **Capability Host** dan kapan tepatnya Anda membutuhkannya.
- Memilih antara **penyiapan agen dasar** (penyimpanan yang dikelola Microsoft) dan **penyiapan agen standar**
  (menggunakan sumber daya Azure milik Anda sendiri).
- Memahami bagaimana **riwayat percakapan, unggahan file, dan vector store** disimpan, serta bagaimana
  mengalihkannya ke Azure Cosmos DB, Azure Storage, dan Azure AI Search milik Anda.
- Menerapkan kontrol tata kelola: kedaulatan data, jaringan privat, dan **persetujuan alat Hosted MCP**.

---

## Prasyarat

1. Menyelesaikan [Pelajaran 4](../lesson-4-agentdeployment/README.md) — Anda telah men-deploy hosted agent.
2. Proyek **Microsoft Foundry** dan akun Azure dengan izin untuk membuat sumber daya
   (Cosmos DB, Storage, Azure AI Search) serta menetapkan peran di langganan/dan grup sumber daya.
3. **Azure CLI** yang sudah diautentikasi: `az login` (dan `az account set --subscription <id>` jika Anda memiliki
   lebih dari satu langganan).
4. Jika mengikuti prosedur penyediaan opsional, **Azure CLI dengan Bicep** dan kuota untuk
   model, SKU, dan wilayah yang dipilih. Pelajaran ini tidak memerlukan instalasi paket Python.

> Pelajaran ini sebagian besar bersifat konseptual dan berfokus pada control plane. Anda dapat membacanya dari awal hingga akhir tanpa
> menyediakan apa pun, lalu menggunakan latihan praktik saat siap mengonfigurasi penyiapan
> standar.

---

## 1. Hosted Agent: hal yang dikelola Foundry untuk Anda

Sebuah **Hosted Agent** adalah agen yang *lingkungan eksekusinya* sepenuhnya dikelola oleh Microsoft
Foundry Agent Service. Saat Anda men-deploy hosted agent (seperti yang Anda lakukan di Pelajaran 4), Foundry menyediakan:

- **Komputasi** — runtime yang menjalankan kode dan alat agen Anda.
- **Ukuran komputasi** — Foundry mengelola alokasi sandbox; `azure.yaml` permintaan
  Pelajaran 4 menentukan CPU dan memori untuk setiap sandbox.
- **Identitas** — identitas terkelola untuk agen, sehingga agen dapat melakukan autentikasi ke Azure tanpa rahasia.
- **Observabilitas** — pelacakan dan telemetri (lihat bagian observabilitas di Pelajaran 3).
- **Manajemen sesi** — platform mengelola sesi hosted. Pemanggil tetap harus mengidentifikasi
  percakapan, merangkai respons, atau mengirim riwayat yang diperlukan untuk giliran berikutnya.

> **Poin utama:** Anda **tidak** perlu mengonfigurasi Capability Host hanya untuk *menjalankan* Hosted
> Agent. Hosted agent langsung berfungsi di infrastruktur yang dikelola Microsoft.

> **Opsi hosting (pratinjau).** Secara default, Foundry juga mengoperasikan komputasinya. Jika
> organisasi Anda harus menjalankan beban kerja agen di dalam batas Kubernetes miliknya sendiri, Foundry dapat meng-host
> container agent yang sama pada **klaster AKS milik Anda**. Dengan begitu, Anda yang mengelola operasi klaster
> dan terdapat perbedaan fitur. Lihat [Pelajaran 8](../lesson-8-hosted-agents-on-aks/README.md).

### Mengoperasikan hosted agent yang telah di-deploy

Dari **direktori deployment yang telah diinisialisasi** di Pelajaran 4, periksa versinya dan endpoint yang dapat dipanggil
. `show` menunjukkan apakah versi tersebut aktif; `endpoint show` menunjukkan cara klien dapat
mengaksesnya. Kedua perintah ini tidak mengirim permintaan model.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Gunakan `agent_session_id` yang dikembalikan oleh `create` untuk `SESSION_ID` di bawah (Bash). Sesi ini merupakan
sandbox yang diisolasi VM, **bukan** transkrip. Biasanya pemanggilan pertama akan membuat sesi untuk Anda;
buat sesi secara eksplisit jika Anda perlu menyiapkan file sebelum permintaan pertama.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` menghentikan komputasi yang berjalan dan mempertahankan file sesi biasa; `delete` menghapus secara permanen
sesi dan file-file di dalamnya. Keduanya bukan pengganti penghapusan percakapan Responses.
Foundry menskalakan **per sesi**, bukan per replika: alokasi CPU dan RAM Pelajaran 4 ditagihkan
untuk setiap sandbox yang aktif, termasuk waktu menganggur hingga sandbox ditangguhkan. Periksa [ketersediaan wilayah hosted-agent
dan harga](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
sebelum memilih wilayah deployment. Latihan ini tidak memerlukan pengaktifan fitur pratinjau.
Untuk memanggil agen secara otomatis berdasarkan jadwal atau peristiwa, lihat [Pelajaran 10: rutinitas](../lesson-10-routines/README.md) (pratinjau).
Untuk gerbang evaluasi pull request, pengujian smoke, deployment bertahap, dan promosi, lihat
[Pelajaran 13: CI/CD untuk Agen](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted agent, prompt agent, atau harness Copilot?

Di [Pelajaran 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), Anda memilih jenis agen
sebelum memilih detail deployment. Sebuah **Hosted Agent** berkaitan dengan *tempat agen Anda berjalan*, tetapi
pilihan jenis dan runtime juga menentukan **pihak yang memiliki orkestrasi**. Hosting oleh Foundry
tidak berarti Foundry menentukan alur kontrolnya.

| Pilihan di Foundry | Pihak yang memiliki orkestrasi | Hal yang Anda pelihara | Pilih jika |
|---|---|---|---|
| **Prompt agent** | Foundry mengoordinasikan model yang dikonfigurasi dan alat yang didukung | Definisi berversi: model, instruksi, dan alat | Konfigurasi sudah mencakup tugas |
| **Prompt agent dengan harness Microsoft Copilot (pratinjau)** | Microsoft mengoperasikan loop terkelola, alat, keterampilan, ruang kerja sandbox, dan delegasi subagen bawaan | Definisi prompt agent serta alat dan keterampilan yang telah ditinjau | Anda memerlukan pekerjaan alat, keterampilan, file, atau perintah bertahap tanpa mengoperasikan runtime |
| **Hosted agent** | Anda memiliki kendali atas framework dan alur kontrol aplikasi; Foundry mengelola hosting | Kode, container, dependensi, middleware, dan perilaku pemulihan | Anda memerlukan status kustom, percabangan, persetujuan manusia, serah-terima, atau orkestrasi multiagen |

Harness adalah **pilihan runtime untuk prompt agent**, bukan jenis agen lain. Prompt agent
dengan atau tanpa harness dipanggil melalui Responses API. Pilih hosted agent jika
Anda perlu mengubah framework, dependensi, atau model proses, bukan mengonfigurasi
loop terkelola. Ketahanan jangka panjang untuk hosted agent tersedia secara umum mulai
**28 Oktober 2026**; aplikasi Anda tetap memerlukan checkpoint dan perlindungan dari tindakan duplikat.
Fitur ini tidak diaktifkan hanya dengan mempertahankan percakapan.

> **Poin utama:** Harness Microsoft Copilot di Foundry masih **(dalam pratinjau)**. Pilih opsi ini hanya saat
> pembuatan agen; agen yang sudah ada tidak dapat dialihkan. Model milik Anda sendiri tidak
> didukung, dan Microsoft tidak merekomendasikan runtime pratinjau ini untuk beban kerja produksi.

Pisahkan keputusan tentang data. **Capability Host** tetap menentukan lokasi data Agent Service yang didukung
apa pun jenis agen yang Anda pilih; Capability Host tidak memilih mesin orkestrasi.
Ruang kerja percakapan harness bukan pengganti penyimpanan output yang persisten, dan
Capability Host bukan tombol untuk mengalihkan semua file sandbox atau data alat eksternal.
Tinjau batas penyimpanan dan persetujuan setiap layanan yang terhubung.

Copilot Studio juga menawarkan harness Microsoft Copilot bersama harness standarnya.
Penulisan dengan bahasa alami **(pratinjau)**, keterampilan, hook, Code Interpreter bawaan, dan memori
**(pratinjau)** memiliki dukungan dan penagihan Copilot Credits berbasis penggunaan masing-masing.
Peningkatan versi Studio **(pratinjau)** membuat agen harness baru dari agen standar, bukan
mengalihkan agen yang sudah ada secara langsung.
Jangan menerapkan batasan atau asumsi penagihan pratinjau Foundry ke platform lain.

---

## 3. Hosted Agent vs Capability Host

**Hosted Agent dan Capability Host menyelesaikan masalah yang berbeda.**

**Hosted Agent** menyediakan lingkungan eksekusi yang dikelola Microsoft, termasuk komputasi, penskalaan,
identitas, observabilitas, dan manajemen sesi. Anda **tidak** memerlukan Capability Host hanya untuk menjalankan
Hosted Agent.

**Capability Host** hanya diperlukan jika Anda ingin Agent Service menggunakan **sumber daya milik
pelanggan** alih-alih penyimpanan yang dikelola Microsoft. Jika penyimpanan default yang dikelola Microsoft,
pencarian vektor, dan persistensi percakapan sudah sesuai, **konfigurasi
Capability Host tidak diperlukan.**

Jika organisasi Anda mensyaratkan **kedaulatan data, kontrol kepatuhan, atau penyimpanan di sumber daya
Azure Cosmos DB, Azure Storage Account, dan Azure AI Search milik Anda**, maka
konfigurasikan Capability Host agar Agent Service terhubung ke sumber daya tersebut.
Pilih jaringan secara terpisah: jaringan privat didukung dengan penyiapan dasar maupun standar,
dengan tunduk pada [persyaratan jaringan](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Singkatnya:

> Sebuah **Hosted Agent** berkaitan dengan *tempat agen Anda berjalan*. Sebuah **Capability Host** berkaitan dengan *lokasi data
> agen Anda*.

| Hal yang diperhatikan | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Komputasi / penskalaan / identitas | ✅ Disediakan | — |
| Observabilitas / pelacakan | ✅ Disediakan | — |
| Manajemen sesi percakapan & thread | ✅ Disediakan | Mengalihkan *lokasi penyimpanannya* |
| Lokasi penyimpanan riwayat percakapan | Dikelola Microsoft secara default | Azure Cosmos DB milik Anda |
| Lokasi penyimpanan file yang diunggah | Dikelola Microsoft secara default | Azure Storage Account milik Anda |
| Lokasi penyimpanan embedding vektor | Dikelola Microsoft secara default | Azure AI Search milik Anda |
| Diperlukan untuk menjalankan agen? | Hanya jika Anda memilih jenis hosted-agent | ❌ Tidak — opsional |
| Diperlukan untuk kedaulatan data / Penyimpanan milik sendiri? | ❌ Tidak cukup jika berdiri sendiri | ✅ Ya |

---

## 4. Penyiapan agen dasar vs standar

Foundry menyebut dua konfigurasi data ini sebagai penyiapan agen **dasar** dan **standar** .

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

### Kapan tetap menggunakan penyiapan dasar (tanpa Capability Host)

- Pengembangan, pembuatan prototipe, dan pengujian.
- Alat internal yang kebijakannya tentang penanganan data mengizinkan penyimpanan yang dikelola Microsoft.
- Anda menginginkan cara tercepat untuk menjalankan agen dengan infrastruktur sesedikit mungkin.

### Kapan memerlukan penyiapan standar (Capability Host)

- **Kedaulatan data** — data Agent Service yang didukung harus tetap berada di langganan Azure Anda/dan wilayahnya.
- **Kontrol keamanan** — Anda harus menggunakan akun penyimpanan, basis data, dan layanan pencarian milik sendiri.
- **Kepatuhan** — Anda memiliki persyaratan regulasi atau organisasi terkait lokasi penyimpanan data.

Jaringan privat saja tidak mengharuskan penyiapan standar. Penyiapan dasar maupun standar mendukung
jaringan virtual milik Anda; penyiapan standar juga menempatkan data agen yang didukung di sumber daya Anda.

> **Rekomendasi dari Microsoft:** gunakan *akun Foundry* dan proyek terpisah/untuk penyiapan standar dan
> penyiapan dasar. Definisi agen, file, percakapan, dan vector store yang ada **tidak akan
> dimigrasikan** saat Anda mengganti penyimpanan. Jangan bereksperimen pada proyek Pelajaran 4 yang sedang Anda gunakan.

---

## 5. Cara kerja Capability Host

Sebuah **Capability Host** adalah sub-sumber daya yang Anda konfigurasi pada **dua cakupan**: akun Foundry **dan**
proyek Foundry **.**. Capability Host memberi tahu Agent Service tempat menyimpan dan memproses data agen:
riwayat percakapan, unggahan file, dan vector store.

Dua aturan terpenting:

1. **Akun sebelum proyek.** Anda tidak dapat membuat capability host proyek jika
   capability host tingkat akun belum ada.
2. **Konfigurasi tidak diwariskan.** Capability host **proyek** adalah yang benar-benar dibaca Agent Service
   untuk menentukan penyimpanan mana/percakapan/dan sumber daya vektor yang akan digunakan. Koneksi tingkat akun
   adalah *tidak* otomatis digunakan oleh proyek — capability host proyek harus
   merujuknya secara eksplisit.

### Koneksi yang diperlukan untuk penyiapan standar

Capability host merujuk pada **koneksi** (yang dibuat di akun Foundry Anda/dan proyek) yang mengarah ke
sumber daya Azure Anda:

| Properti capability host | Menyimpan | Sumber daya Azure Anda |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definisi agen + riwayat percakapan | Azure Cosmos DB |
| `storageConnections` | Unggahan file / penyimpanan blob | Azure Storage Account |
| `vectorStoreConnections` | Embedding vektor untuk pengambilan/pencarian | Azure AI Search |
| `aiServicesConnections` *(opsional)* | Deployment model Anda sendiri | Azure OpenAI |

Setiap koneksi harus memiliki `authType`, `category`, `target` (URL endpoint **layanan**, bukan
ID sumber daya)Azure, serta `metadata.ResourceId` (ID sumber daya Azure lengkap) yang terisi, agar Agent Service
dapat menemukan sumber daya saat runtime.

### Mengonfigurasi capability host (di control plane)

Untuk lingkungan pengujian baru, gunakan [templat Bicep penyiapan standar Microsoft](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Templat tersebut menyediakan atau menghubungkan layanan penyimpanan, mengonfigurasi koneksi dan penetapan peran,
serta membuat capability host dalam urutan yang diwajibkan. Baca parameter templat **sebelum**
men-deploy: pilih versi `gpt-5.1` model dan kapasitas yang didukung untuk wilayah Anda, alih-alih
menerima model default, dan tinjau sumber daya telemetri opsional. Hal ini dapat menimbulkan biaya
meskipun tidak ada yang memanggil agen. Gunakan [penyiapan jaringan privat](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
alih-alih templat jaringan publik jika diperlukan.

Berikut ini **Azure Resource Manager** permintaan hanya menggambarkan dua host kapabilitas
resource; keduanya tidak **akan** membuat layanan, izin, atau koneksi yang mendasarinya. Pertama
buat **host kapabilitas akun** dan tunggu hingga provisi berhasil:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Lalu buat **host kapabilitas proyek** yang merujuk ke koneksi Anda:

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

> **Batasan yang perlu diingat:**
> - **Satu host kapabilitas per cakupan.** Host kedua pada cakupan yang sama akan menghasilkan `409 Conflict`.
> - **Tidak ada pembaruan.** Untuk mengubah konfigurasi, Anda harus **menghapus dan membuat ulang** host kapabilitas tersebut.
> - **Penghapusan bersifat destruktif.** Menghapus host kapabilitas akan mencabut akses agen ke file,
>   percakapan, dan penyimpanan vektor yang dituju host tersebut.

### Pastikan berfungsi

Setelah konfigurasi, jalankan percakapan uji dan pastikan bahwa:

- Percakapan muncul di **Azure Cosmos DB Anda**.
- File yang diunggah muncul di **akun Azure Storage Anda**.
- Data vektor muncul di **indeks Azure AI Search Anda**.

---

## 6. Pengelolaan memori & konteks

"Pengelolaan sesi" (fitur Hosted Agent) dan "tempat penyimpanan utas" (fitur Capability Host
berpadu) untuk memberi agen Anda **memori**:

- Sebuah **percakapan** Foundry menampung item obrolan yang berurutan. Sebagai alternatif, Responses API dapat
  merangkai pemanggilan melalui `previous_response_id`, seperti dalam uji smoke Lesson 4. Ini tidak
  sama dengan menyimpan status proses arbitrer atau mengingat semua obrolan terdahulu.
- Pada **penyiapan dasar**, status/percakapan disimpan di penyimpanan yang dikelola Microsoft.
- Pada **penyiapan standar**, status yang sama disimpan secara persisten ke **Azure Cosmos DB Anda** melalui
  `threadStorageConnections` — sehingga riwayat percakapan Anda tahan lama, dapat dikueri, dan berada dalam kendali Anda.

Lesson 4 **utas ChatKit** adalah rekaman terpisah dalam basis data SQLite backend. Item terbarunya
diputar ulang pada permintaan berikutnya. Capability Host tidak **akan** memindahkan
basis data tersebut, jejak, lalu lintas MCP, atau data alat eksternal ke Cosmos DB. Perhitungkan salinan-salinan itu
secara terpisah saat merancang kebijakan retensi, akses, dan penghapusan.

**Memori jangka panjang (pratinjau).** Percakapan mengingat satu obrolan. Untuk mengingat fakta tentang pengguna
di berbagai percakapan terpisah, gunakan penyimpanan memori Foundry, yang dibahas di
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Daftar periksa tata kelola & keamanan

Gunakan daftar periksa ini saat mempromosikan agen ter-host dari prototipe ke produksi:

- [ ] **Dokumentasikan jenis agen dan pilihan runtime;** jangan gunakan runtime pratinjau seperti
      Microsoft Copilot harness **(pratinjau)** di Foundry untuk produksi.
- [ ] **Tentukan penyiapan dasar atau standar** dengan menggunakan pertanyaan di §4 — dokumentasikan keputusan tersebut.
- [ ] **Kedaulatan data:** jika diwajibkan, konfigurasi Capability Hosts agar riwayat percakapan
      (Cosmos DB), file (Storage), dan vektor (AI Search) tetap berada di dalam langganan/dan wilayah Anda.
- [ ] **Jaringan privat:** pilih konfigurasi jaringan virtual BYO yang didukung untuk penyiapan dasar atau
      standar, dan tinjau dependensi keluar alih-alih berasumsi bahwa semua lalu lintas alat tetap
      berada di dalam jaringan Anda.
- [ ] **RBAC:** berikan hak akses seminimal mungkin. Membuat host kapabilitas memerlukan peran **Contributor** pada
      akun Foundry; penetapan akses ke sumber daya Azure Anda memerlukan peran **User Access Administrator**
      atau **Owner**.
- [ ] **Tata kelola alat MCP ter-host:** tinjau setiap server MCP yang dapat dipanggil agen Anda dan tetapkan
      **mode persetujuan** (lihat §8). Jangan pernah mengekspos alat eksternal yang belum ditinjau kepada agen produksi.
- [ ] **Observabilitas:** pastikan pelacakan/telemetri aktif (Lesson 3) agar Anda dapat mengaudit pemanggilan alat.
- [ ] **Biaya:** Sumber daya BYO (Cosmos DB, AI Search, Storage) ditagihkan ke *langganan* Anda —
      tentukan ukurannya dan pantau. Penyiapan dasar mencakup penyimpanan dalam layanan terkelola.

---

## 8. Alat MCP ter-host & alur kerja persetujuan

Developer Onboarding Agent di Lesson 4 sudah menggunakan **alat MCP ter-host** — yaitu
[server MCP Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — yang ditambahkan dengan:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **(protokol konteks model) (MCP)** adalah standar terbuka yang memungkinkan agen menemukan dan memanggil
alat eksternal melalui antarmuka seragam. **Alat MCP ter-host** memungkinkan Foundry memanggil server MCP atas nama
agen. Dua mekanisme tata kelola penting dalam produksi:

- **`approval_mode`** — mengatur apakah/pemanggil manusia harus menyetujui setiap pemanggilan alat.
  - `never_require` cocok untuk server tepercaya yang hanya-baca seperti Microsoft Learn.
  - Untuk server yang dapat **menulis** atau mengakses sistem sensitif, wajibkan persetujuan agar pemanggilan
    ditinjau sebelum dijalankan. Inilah **alur kerja persetujuan**.
- **Daftar izin server** — hanya hubungkan server MCP yang sudah Anda tinjau dan percayai. Perlakukan
  URL seperti dependensi produksi lainnya.

> **Latihan desain:** ubah kebijakan di atas kertas menjadi `always_require`. Di mana Anda akan menampilkan
> nama dan argumen alat, mengautentikasi peninjau, serta mengirimkan persetujuan atau penolakannya
> kembali ke agen? Adaptor ChatKit berbasis teks saja di Lesson 4 tidak **menerapkan** alur bolak-balik tersebut;
> mengubah flag saja tidak akan membuat UI konfirmasi.

---

## Yang divalidasi

Diperiksa pada 10 Desember 2026 dengan `azd` 1.40.2 dan `azure.ai.agents` 1.3.1 terhadap proyek Microsoft Foundry sementara
menggunakan agen Lesson 4.

- **Dijalankan langsung:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` melalui `delete --force`.
- **SDK, bukan CLI:** untuk membuat, mencantumkan, dan menampilkan sesi. Latensi masuk pada
  mesin uji menyebabkan pemanggilan setara `azd ai agent sessions create`, `list` serta `show` gagal sesekali, sehingga
  perintah persis yang ada di [Mengoperasikan agen ter-host yang telah diterapkan](#operate-a-deployed-hosted-agent) tidak
  diverifikasi langsung untuk ketiga subperintah tersebut (meskipun tersedia di bantuan CLI).
- **Tidak dijalankan:** penyiapan standar dengan Capability Hosts (bagian 3 hingga 5), penyimpanan milik sendiri, dan
  daftar periksa tata kelola. Perlakukan bagian-bagian tersebut sebagai panduan desain, dan periksa setiap perintah pada halaman
  Learn yang ditautkan sebelum menjalankannya di lingkungan Anda.

---

## Latihan praktik

1. **Klasifikasikan sebuah skenario.** Untuk setiap kasus berikut, tentukan *penyiapan dasar* atau *standar* dan berikan alasannya:
   (a) demo hackathon, (b) asisten orientasi layanan kesehatan yang menangani PII, (c) bot FAQ
   internal, (d) agen bank yang harus menyimpan semua data di wilayah yang sama.
2. **Petakan penyimpanan.** Untuk agen Lesson 4, sebutkan properti host kapabilitas yang akan menyimpan
   riwayat (a) obrolannya, (b) file karyawan yang diunggah, (c) embedding vektor.
3. **Rancang alur kerja persetujuan.** Tambahkan alat MCP "buat tiket Jira" hipotetis ke agen.
   Apa `approval_mode` yang akan Anda gunakan dan mengapa?
4. **Pertimbangan biaya.** Tuliskan dua atau tiga kalimat tentang implikasi biaya jika beralih dari penyiapan dasar
   ke penyiapan standar untuk agen dengan lalu lintas tinggi.
5. **Klasifikasikan skenario: agen prompt, agen prompt + Copilot harness, atau agen ter-host.**
   Pilih untuk (a) FAQ yang menggunakan alat pencarian yang didukung, (b) eksperimen khusus pratinjau yang meneliti
   file menggunakan keterampilan dan perintah shell, serta (c) alur kerja orientasi produksi dengan
   middleware khusus, persetujuan, dan serah terima kepada spesialis. Jelaskan siapa yang mengelola orkestrasi dan mengapa
   Microsoft Copilot harness **(pratinjau)** di Foundry bukan pilihan untuk produksi.

---

## Sumber daya

- [Templat Bicep penyiapan standar dan prasyarat](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Penyiapan agen standar (kesiapan perusahaan bawaan)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Gunakan sumber daya Anda sendiri](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Siapkan lingkungan agen Anda (dasar vs standar)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Siapkan jaringan privat untuk Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Tambahkan koneksi ke proyek Anda](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Server MCP Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Gambaran umum Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agen prompt di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gunakan Microsoft Copilot harness dengan agen prompt (pratinjau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman Microsoft Copilot harness dan ketahanan agen ter-host](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agen yang didukung Microsoft Copilot harness di Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan agen deklaratif dan agen mesin khusus untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ketahanan untuk agen ter-host yang berjalan lama](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Opsi jaringan untuk Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Agen ter-host di klaster AKS Anda sendiri (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — lihat [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harness di Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Tingkatkan ke Microsoft Copilot harness di Copilot Studio (pratinjau)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Pembersihan:** Jika Anda menyediakan lab khusus, tinjau sumber dayanya dan hapus grup sumber daya
lab setelah selesai. Menghapus agen saja tidak menghentikan penagihan untuk sumber daya BYO
pencarian, basis data, penyimpanan, atau pemantauan. Jangan hapus sumber daya bersama.

**Sebelumnya:** [Lesson 4 — Penerapan Agen](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Berikutnya:** [Lesson 6 — Perangkat Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->