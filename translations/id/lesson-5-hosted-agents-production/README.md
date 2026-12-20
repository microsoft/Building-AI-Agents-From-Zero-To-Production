# Pelajaran 5: Agen Hosted Produksi — Penyimpanan, Memori & Tata Kelola

Di [Pelajaran 4](../lesson-4-agentdeployment/README.md) Anda menerapkan Developer Onboarding
Agent sebagai **Microsoft Foundry Hosted Agent** dan menambahkan frontend ChatKit di depannya. Pelajaran itu
menjawab *"bagaimana cara merilis agen?"*. Pelajaran ini menjawab pertanyaan berikutnya
di lingkungan perusahaan: **Di mana data agen saya disimpan? Siapa yang mengendalikannya? Bagaimana saya memenuhi persyaratan kepatuhan,
jaringan, dan tata kelola?**

Gagasan terpenting dalam pelajaran ini adalah perbedaan antara **Hosted Agent** dan
**Capability Host** — dua konsep yang mudah tertukar, tetapi menyelesaikan masalah yang sepenuhnya berbeda
satu sama lain.

## Tujuan Pembelajaran

Di akhir pelajaran ini, Anda akan dapat:

- Menjelaskan hal yang diberikan oleh **Hosted Agent** kepada Anda (eksekusi yang dikelola Microsoft) dan hal yang **tidak**.
- Memilih pihak yang memiliki orkestrasi: agen prompt, harness Microsoft Copilot **(pratinjau)** di
  Foundry, atau kode hosted agent Anda.
- Menjelaskan apa itu **Capability Host** dan kapan tepatnya Anda membutuhkannya.
- Memilih antara **penyiapan agen dasar** (penyimpanan yang dikelola Microsoft) dan **penyiapan agen standar**
  (sumber daya Azure milik Anda sendiri).
- Memahami cara **riwayat percakapan, unggahan file, dan penyimpanan vektor** dipertahankan, serta cara
  mengalihkannya ke Azure Cosmos DB, Azure Storage, dan Azure AI Search milik Anda sendiri.
- Menerapkan kontrol tata kelola: kedaulatan data, jaringan privat, dan **persetujuan alat Hosted MCP**.

---

## Prasyarat

1. Menyelesaikan [Pelajaran 4](../lesson-4-agentdeployment/README.md) — Anda telah menerapkan hosted agent.
2. Proyek **Microsoft Foundry** dan akun Azure dengan izin untuk membuat sumber daya
   (Cosmos DB, Storage, Azure AI Search) serta menetapkan peran di langganan/grup sumber daya.
3. **Azure CLI** telah diautentikasi: `az login` (dan `az account set --subscription <id>` jika Anda memiliki
   lebih dari satu langganan).
4. Jika Anda mengikuti prosedur penyediaan opsional, **Azure CLI dengan Bicep** dan kuota untuk
   model, SKU, dan wilayah yang dipilih. Tidak diperlukan instalasi paket Python untuk pelajaran ini.

> Pelajaran ini sebagian besar bersifat konseptual dan berfokus pada control plane. Anda dapat membacanya dari awal hingga akhir tanpa
> menyediakan apa pun, lalu menggunakan latihan praktik saat Anda siap mengonfigurasi
> penyiapan standar.

---

## 1. Hosted Agent: hal-hal yang dikelola Foundry untuk Anda

Sebuah **Hosted Agent** adalah agen yang *lingkungan eksekusinya* sepenuhnya dikelola oleh Microsoft
Foundry Agent Service. Saat Anda menerapkan hosted agent (seperti yang Anda lakukan di Pelajaran 4), Foundry menyediakan:

- **Komputasi** — runtime yang menjalankan kode dan alat agen Anda.
- **Ukuran komputasi** — Foundry mengelola alokasi sandbox; `azure.yaml` permintaan
  Pelajaran 4 menentukan CPU dan memori untuk setiap sandbox.
- **Identitas** — identitas terkelola untuk agen, sehingga agen dapat mengautentikasi diri ke Azure tanpa rahasia.
- **Observabilitas** — pelacakan dan telemetri (lihat bagian observabilitas di Pelajaran 3).
- **Manajemen sesi** — platform mengelola sesi hosted. Pemanggil tetap harus mengidentifikasi
  percakapan, merangkai respons, atau mengirim riwayat yang diperlukan untuk giliran berikutnya.

> **Poin penting:** Anda **tidak** perlu mengonfigurasi Capability Host hanya untuk *menjalankan* Hosted
> Agent. Hosted agent langsung berfungsi dengan infrastruktur yang dikelola Microsoft.

> **Opsi hosting (pratinjau).** Secara default, Foundry juga mengoperasikan komputasi. Jika
> organisasi Anda harus menjalankan beban kerja agen di dalam batas Kubernetes miliknya sendiri, Foundry dapat meng-host
> agen kontainer yang sama pada **klaster AKS milik Anda**. Operasi klaster menjadi tanggung jawab Anda
> dan terdapat perbedaan fitur. Lihat [Pelajaran 8](../lesson-8-hosted-agents-on-aks/README.md).

### Mengoperasikan hosted agent yang telah diterapkan

Dari **direktori penerapan yang diinisialisasi** di Pelajaran 4, periksa versi dan endpoint yang dapat dipanggilnya.
endpoint. `show` menunjukkan apakah versi tersebut aktif; `endpoint show` menunjukkan cara klien dapat
mengaksesnya. Tidak satu pun perintah mengirim permintaan model.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Gunakan `agent_session_id` yang dikembalikan oleh `create` untuk `SESSION_ID` di bawah ini (Bash). Sesi ini adalah
sandbox yang diisolasi dari VM, **bukan** transkrip. Biasanya pemanggilan pertama membuat sesi untuk Anda;
buat sesi secara eksplisit jika Anda perlu menyiapkan file sebelum permintaan pertama.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` merilis komputasi yang sedang berjalan dan mempertahankan file sesi biasa; `delete` secara permanen
menghapus sesi dan file-file di dalamnya. Keduanya bukan pengganti untuk menghapus percakapan Responses.
Foundry menskalakan **per sesi**, bukan per replika: alokasi CPU dan RAM dari Pelajaran 4 ditagihkan
untuk setiap sandbox aktif, termasuk waktu menganggur hingga sandbox ditangguhkan. Periksa [ketersediaan regional hosted-agent
dan harga](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
sebelum memilih wilayah penerapan. Latihan ini tidak memerlukan pengaktifan fitur pratinjau apa pun.
Untuk memanggil agen secara otomatis berdasarkan jadwal atau peristiwa, lihat [Pelajaran 10: rutinitas](../lesson-10-routines/README.md) (pratinjau).
Untuk gerbang evaluasi pull request, pengujian smoke, penerapan bertahap, dan promosi, lihat
[Pelajaran 13: CI/CD untuk Agen](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted agent, prompt agent, atau harness Copilot?

Di [Pelajaran 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), Anda memilih jenis agen
sebelum memilih detail penerapan. Sebuah **Hosted Agent** berkaitan dengan *tempat agen Anda berjalan*, tetapi
pilihan jenis dan runtime juga menentukan **pihak yang memiliki orkestrasi**. Hosting Foundry
tidak berarti kode Anda menentukan alur kontrolnya.

| Pilihan di Foundry | Pihak yang memiliki orkestrasi | Hal yang Anda pelihara | Pilih jika |
|---|---|---|---|
| **Prompt agent** | Foundry mengoordinasikan model dan alat yang didukung sesuai konfigurasi | Definisi berversi: model, instruksi, dan alat | Konfigurasi sudah mencakup tugas tersebut |
| **Prompt agent dengan harness Microsoft Copilot (pratinjau)** | Microsoft mengoperasikan loop terkelola, alat, keterampilan, ruang kerja sandbox, dan delegasi subagen bawaan | Definisi prompt agent serta alat dan keterampilan yang ditinjau | Anda memerlukan pekerjaan multi-langkah yang melibatkan alat, keterampilan, file, atau perintah tanpa mengoperasikan runtime |
| **Hosted agent** | Anda memiliki kendali atas framework dan alur kontrol aplikasi; Foundry mengelola hosting | Kode, kontainer, dependensi, middleware, dan perilaku pemulihan | Anda memerlukan status khusus, percabangan, persetujuan manusia, serah terima, atau orkestrasi multiagen |

Harness adalah **pilihan runtime untuk prompt agent**, bukan jenis agen lain. Prompt agent
dengan atau tanpa harness dipanggil melalui Responses API. Pilih hosted agent jika
Anda perlu mengubah framework, dependensi, atau model proses alih-alih mengonfigurasi
loop terkelola. Ketahanan berjalan lama untuk hosted agent tersedia secara umum mulai
**28 Oktober 2026**; aplikasi Anda tetap memerlukan checkpoint dan perlindungan dari tindakan duplikat.
Fitur itu tidak diaktifkan hanya dengan mempertahankan percakapan.

> **Poin penting:** Harness Microsoft Copilot di Foundry berstatus **(pratinjau)**. Pilih hanya saat
> pembuatan agen; agen yang sudah ada tidak dapat dialihkan. Penggunaan model milik sendiri tidak
> didukung, dan Microsoft tidak merekomendasikan runtime pratinjau ini untuk beban kerja produksi.

Pisahkan keputusan data. **Capability Host** tetap menentukan lokasi data Agent Service yang didukung,
apa pun jenis agen yang Anda pilih; Capability Host tidak memilih mesin orkestrasi.
Ruang kerja percakapan harness bukan pengganti penyimpanan keluaran yang persisten, dan
Capability Host bukan sakelar untuk mengalihkan setiap file sandbox atau data alat eksternal.
Tinjau batas penyimpanan dan persetujuan setiap layanan yang terhubung.

Copilot Studio juga menawarkan harness Microsoft Copilot selain harness standarnya.
Penulisan bahasa alami **(pratinjau)**, keterampilan, hook, Code Interpreter bawaan, dan memori
**(pratinjau)** memiliki dukungan tersendiri dan penagihan Copilot Credits berdasarkan penggunaan.
Peningkatan versi Studio **(pratinjau)** membuat agen harness baru dari agen standar, bukan
mengalihkan agen yang ada secara langsung.
Jangan terapkan batasan pratinjau atau asumsi penagihan Foundry ke platform lain.

---

## 3. Hosted Agent vs Capability Host

**Hosted Agent dan Capability Host menyelesaikan masalah yang berbeda.**

**Hosted Agent** menyediakan lingkungan eksekusi yang dikelola Microsoft, termasuk komputasi, penskalaan,
identitas, observabilitas, dan manajemen sesi. Anda **tidak** memerlukan Capability Host hanya untuk menjalankan
Hosted Agent.

**Capability Host** hanya diperlukan jika Anda ingin Agent Service menggunakan **milik pelanggan
sumber daya** alih-alih penyimpanan yang dikelola Microsoft. Jika Anda puas dengan penyimpanan default yang
dikelola Microsoft, pencarian vektor, dan persistensi percakapan, **tidak diperlukan konfigurasi
Capability Host.**

Jika organisasi Anda mewajibkan **kedaulatan data, kontrol kepatuhan, atau penyimpanan di sumber daya
Azure Cosmos DB, Azure Storage Account, dan Azure AI Search milik Anda sendiri**, maka
Anda mengonfigurasi Capability Host untuk menghubungkan Agent Service ke sumber daya tersebut.
Pilih jaringan secara terpisah: jaringan privat didukung dengan penyiapan dasar maupun standar,
dengan tunduk pada [persyaratan jaringan](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Singkatnya:

> Sebuah **Hosted Agent** berkaitan dengan *tempat agen Anda berjalan*. Sebuah **Capability Host** berkaitan dengan *tempat data
> agen Anda disimpan*.

| Hal yang diperhatikan | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Komputasi / penskalaan / identitas | ✅ Disediakan | — |
| Observabilitas / pelacakan | ✅ Disediakan | — |
| Manajemen sesi percakapan & thread | ✅ Disediakan | Pengalihan *lokasi penyimpanannya* |
| Lokasi penyimpanan riwayat percakapan | Dikelola Microsoft secara default | Azure Cosmos DB Anda |
| Lokasi penyimpanan file yang diunggah | Dikelola Microsoft secara default | Azure Storage Account Anda |
| Lokasi penyimpanan embedding vektor | Dikelola Microsoft secara default | Azure AI Search Anda |
| Diperlukan untuk menjalankan agen? | Hanya jika Anda memilih jenis hosted agent | ❌ Tidak — opsional |
| Diperlukan untuk kedaulatan data / Penyimpanan milik sendiri? | ❌ Tidak cukup jika berdiri sendiri | ✅ Ya |

---

## 4. Penyiapan agen dasar vs standar

Foundry menyebut dua konfigurasi data tersebut sebagai penyiapan agen **dasar** dan **standar** .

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
- Alat internal yang kebijakannya terkait penanganan data dapat dipenuhi oleh penyimpanan yang dikelola Microsoft.
- Anda menginginkan cara tercepat untuk membuat agen berfungsi dengan infrastruktur seminimal mungkin.

### Kapan Anda memerlukan penyiapan standar (Capability Host)

- **Kedaulatan data** — data Agent Service yang didukung harus tetap berada di langganan Azure Anda/wilayah.
- **Kontrol keamanan** — Anda harus menggunakan akun penyimpanan, basis data, dan layanan pencarian milik sendiri.
- **Kepatuhan** — Anda memiliki persyaratan peraturan atau organisasi mengenai lokasi penyimpanan data.

Jaringan privat saja tidak mengharuskan penyiapan standar. Penyiapan dasar dan standar sama-sama mendukung
jaringan virtual milik Anda; penyiapan standar juga menempatkan data agen yang didukung di sumber daya Anda.

> **Rekomendasi dari Microsoft:** gunakan *akun* Foundry/dan proyek yang terpisah untuk penyiapan standar dan
> dasar. Definisi agen, file, percakapan, dan penyimpanan vektor yang sudah ada **tidak
> dimigrasikan** saat Anda mengganti penyimpanan. Jangan bereksperimen di proyek Pelajaran 4 yang sedang Anda gunakan.

---

## 5. Cara kerja Capability Host

Sebuah **Capability Host** adalah sub-sumber daya yang Anda konfigurasi pada **dua cakupan**: akun **Foundry**
dan proyek **Foundry**. Capability Host memberi tahu Agent Service tempat menyimpan dan memproses data agen:
riwayat percakapan, unggahan file, dan penyimpanan vektor.

Dua aturan paling penting:

1. **Akun sebelum proyek.** Anda tidak dapat membuat capability host tingkat proyek jika
   capability host tingkat akun belum ada.
2. **Konfigurasi tidak diwariskan.** Capability host tingkat **proyek** adalah yang benar-benar dibaca Agent Service
   untuk menentukan sumber daya penyimpanan,/percakapan, dan/vektor yang akan digunakan. Koneksi tingkat akun
   bersifat *tidak* otomatis digunakan oleh proyek — capability host proyek harus
   merujuknya secara eksplisit.

### Koneksi yang diperlukan untuk penyiapan standar

Capability host merujuk ke **koneksi** (yang dibuat di akun atau proyek/Foundry Anda) yang mengarah ke
sumber daya Azure Anda:

| Properti capability host | Menyimpan | Sumber daya Azure Anda |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definisi agen + riwayat percakapan | Azure Cosmos DB |
| `storageConnections` | Unggahan file / penyimpanan blob | Azure Storage Account |
| `vectorStoreConnections` | Embedding vektor untuk pengambilan/pencarian | Azure AI Search |
| `aiServicesConnections` *(opsional)* | Penerapan model Anda sendiri | Azure OpenAI |

Setiap koneksi harus diisi dengan `authType`, `category`, `target` (URL endpoint **layanan**, bukan
ID sumber daya), dan `metadata.ResourceId` (ID sumber daya Azure lengkap) agar terisi; jika tidak, Agent Service
tidak dapat menemukan sumber daya saat runtime.

### Mengonfigurasi capability host (control plane)

Untuk lingkungan pengujian baru, gunakan [template Bicep penyiapan standar Microsoft](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Template ini menyediakan atau menghubungkan layanan penyimpanan, mengonfigurasi koneksi dan penetapan peran,
serta membuat capability host dalam urutan yang diperlukan. Baca parameter template **sebelum**
menerapkan: pilih versi dan kapasitas `gpt-5.1` model yang didukung untuk wilayah Anda, bukan
menerima model default, dan tinjau sumber daya telemetri opsional. Hal ini dapat menimbulkan biaya
meskipun tidak ada yang memanggil agen. Gunakan [penyiapan jaringan privat](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
alih-alih template jaringan publik jika diperlukan.

Permintaan **Azure Resource Manager** berikut hanya menunjukkan dua
sumber daya capability host; permintaan tersebut **tidak** membuat layanan pendukung, izin, atau koneksi. Pertama,
buat capability host **akun** dan tunggu hingga provisi berhasil:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Kemudian buat capability host **proyek** yang merujuk ke koneksi Anda:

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
> - **Satu capability host per cakupan.** Capability host kedua pada cakupan yang sama akan menghasilkan `409 Conflict`.
> - **Tidak ada pembaruan.** Untuk mengubah konfigurasi, Anda harus **menghapus dan membuat ulang** capability host tersebut.
> - **Penghapusan bersifat destruktif.** Menghapus capability host akan menghilangkan akses agen ke file,
>   percakapan, dan penyimpanan vektor yang dirujuknya.

### Verifikasi bahwa semuanya berfungsi

Setelah konfigurasi, jalankan percakapan uji dan pastikan bahwa:

- Percakapan muncul di **Azure Cosmos DB Anda**.
- File yang diunggah muncul di **akun Azure Storage Anda**.
- Data vektor muncul di **indeks Azure AI Search Anda**.

---

## 6. Manajemen memori dan konteks

"Manajemen sesi" (fitur Hosted Agent) dan "tempat thread disimpan" (urusan Capability Host
tersebut) bersama-sama memberi agen Anda **memori**:

- Sebuah **percakapan** Foundry menyimpan item chat secara berurutan. Sebagai alternatif, Responses API dapat
  merangkai panggilan melalui `previous_response_id`, seperti dalam uji asap Pelajaran 4. Ini tidak
  sama dengan menyimpan status proses sembarang atau mengingat semua chat sebelumnya.
- Pada **penyiapan dasar**, status thread/percakapan berada di penyimpanan yang dikelola Microsoft.
- Pada **penyiapan standar**, status yang sama disimpan secara persisten di **Azure Cosmos DB Anda** melalui
  `threadStorageConnections` — memberi Anda riwayat percakapan yang tahan lama, dapat dikueri, dan berada dalam kendali Anda.

Pada Pelajaran 4, **thread ChatKit** adalah catatan terpisah di database SQLite backend. Item
terbarunya diputar ulang pada permintaan berikutnya. Capability Host **tidak** memindahkan
database tersebut, jejak, lalu lintas MCP, atau data alat eksternal ke Cosmos DB. Pertimbangkan salinan tersebut
secara terpisah saat merancang kebijakan retensi, akses, dan penghapusan.

**Memori jangka panjang (pratinjau).** Sebuah percakapan mengingat satu chat. Untuk mengingat fakta tentang pengguna
di berbagai percakapan terpisah, gunakan penyimpanan memori Foundry yang dibahas dalam
[Pelajaran 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Daftar periksa tata kelola dan keamanan

Gunakan daftar periksa ini saat memindahkan hosted agent dari prototipe ke produksi:

- [ ] **Dokumentasikan jenis agen dan pilihan runtime;** jangan gunakan runtime pratinjau seperti
      Microsoft Copilot harness **(pratinjau)** di Foundry untuk produksi.
- [ ] **Tentukan penyiapan dasar atau standar** menggunakan pertanyaan di §4 — dokumentasikan keputusan tersebut.
- [ ] **Kedaulatan data:** jika diperlukan, konfigurasikan Capability Host agar riwayat percakapan
      (Cosmos DB), file (Storage), dan vektor (AI Search) tetap berada di langganan/wilayah Anda.
- [ ] **Jaringan privat:** pilih konfigurasi jaringan virtual BYO yang didukung untuk penyiapan dasar atau
      standar, dan tinjau dependensi keluar alih-alih menganggap semua lalu lintas alat tetap berada
      di dalam jaringan Anda.
- [ ] **RBAC:** berikan hak akses minimum. Pembuatan capability host memerlukan peran **Contributor** pada
      akun Foundry; pemberian akses ke sumber daya Azure Anda memerlukan peran **User Access Administrator**
      atau **Owner**.
- [ ] **Tata kelola alat Hosted MCP:** tinjau setiap server MCP yang dapat dipanggil agen Anda dan tetapkan
      **mode persetujuan** (lihat §8). Jangan pernah mengekspos alat eksternal yang belum ditinjau kepada agen produksi.
- [ ] **Observabilitas:** pastikan penelusuran/telemetri aktif (Pelajaran 3) agar Anda dapat mengaudit panggilan alat.
- [ ] **Biaya:** sumber daya BYO (Cosmos DB, AI Search, Storage) ditagihkan ke langganan *Anda* —
      sesuaikan kapasitas dan pantau sumber daya tersebut. Penyiapan dasar menyertakan penyimpanan dalam layanan terkelola.

---

## 8. Alat Hosted MCP dan alur kerja persetujuan

Developer Onboarding Agent pada Pelajaran 4 sudah menggunakan **alat Hosted MCP** —
[server Microsoft Learn MCP](https://learn.microsoft.com/en-us/training/support/mcp) — yang ditambahkan dengan:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Protokol **Model Context Protocol (MCP)** adalah standar terbuka yang memungkinkan agen menemukan dan memanggil
alat eksternal melalui antarmuka yang seragam. **Alat Hosted MCP** memungkinkan Foundry memanggil server MCP atas
nama agen. Dua pengendali tata kelola penting dalam produksi:

- **`approval_mode`** — mengontrol apakah manusia/pemanggil harus menyetujui setiap pemanggilan alat.
  - `never_require` praktis untuk server tepercaya yang hanya-baca seperti Microsoft Learn.
  - Untuk server yang dapat **menulis** atau menjangkau sistem sensitif, wajibkan persetujuan agar panggilan
    ditinjau sebelum dijalankan. Inilah **alur kerja persetujuan Anda**.
- **Daftar server yang diizinkan** — hanya hubungkan server MCP yang telah Anda tinjau dan percayai. Perlakukan URL MCP
  seperti dependensi produksi lainnya.

> **Latihan desain:** ubah kebijakan di atas kertas menjadi `always_require`. Di mana Anda akan menampilkan
> nama dan argumen alat, mengautentikasi peninjau, dan mengirim persetujuan atau penolakannya
> kembali ke agen? Adapter ChatKit khusus teks pada Pelajaran 4 **tidak** mengimplementasikan proses bolak-balik tersebut;
> mengubah flag saja tidak akan membuat UI konfirmasi.

---

## Apa yang divalidasi

Diperiksa pada 10 Desember 2026 dengan `azd` 1.40.2 dan `azure.ai.agents` 1.3.1 pada proyek
Microsoft Foundry sementara, menggunakan agen Pelajaran 4.

- **Dijalankan secara langsung:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` dan `delete --force`.
- **Dijalankan secara langsung melalui SDK, bukan CLI:** membuat, mencantumkan, dan menampilkan sesi. Latensi masuk pada
  mesin pengujian menyebabkan panggilan `azd ai agent sessions create`, `list` dan `show` yang setara gagal sesekali, sehingga
  perintah persis dalam [Mengoperasikan hosted agent yang telah di-deploy](#operate-a-deployed-hosted-agent) belum
  diverifikasi secara langsung untuk ketiga subperintah tersebut (ketiganya memang ada dalam bantuan CLI).
- **Tidak dijalankan:** penyiapan standar dengan Capability Host (bagian 3 hingga 5), penyimpanan milik sendiri, dan
  daftar periksa tata kelola. Anggap bagian tersebut sebagai panduan desain, dan periksa setiap perintah terhadap halaman
  Learn yang ditautkan sebelum menjalankannya di lingkungan Anda.

---

## Latihan praktik

1. **Klasifikasikan skenario.** Untuk masing-masing berikut, tentukan penyiapan *dasar* atau *standar* dan jelaskan alasannya:
   (a) demo hackathon, (b) asisten orientasi layanan kesehatan yang menangani PII, (c) bot FAQ
   internal, (d) agen bank yang harus menyimpan semua data di dalam wilayah.
2. **Petakan penyimpanan.** Untuk agen Pelajaran 4, sebutkan properti capability host yang akan menyimpan
   masing-masing (a) riwayat chat, (b) file karyawan yang diunggah, (c) embedding vektor.
3. **Rancang alur kerja persetujuan.** Tambahkan alat MCP hipotetis "buat tiket Jira" ke agen.
   Apa `approval_mode` yang akan Anda gunakan dan mengapa?
4. **Pertimbangan biaya.** Tulis dua atau tiga kalimat tentang implikasi biaya saat beralih dari penyiapan dasar
   ke standar untuk agen dengan lalu lintas tinggi.
5. **Klasifikasikan skenario: prompt agent, prompt agent + Copilot harness, atau hosted agent.**
   Pilih untuk (a) FAQ yang menggunakan alat pencarian yang didukung, (b) eksperimen khusus pratinjau yang meneliti
   file dengan keterampilan dan perintah shell, serta (c) alur kerja orientasi produksi dengan
   middleware kustom, persetujuan, dan pelimpahan ke spesialis. Jelaskan siapa yang bertanggung jawab atas orkestrasi dan mengapa
   Microsoft Copilot harness **(pratinjau)** di Foundry bukan pilihan untuk produksi.

---

## Sumber daya

- [Templat Bicep penyiapan standar dan prasyarat](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability host — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Penyiapan agen standar (kesiapan perusahaan bawaan)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Gunakan sumber daya Anda sendiri](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Siapkan lingkungan agen Anda (dasar vs standar)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Siapkan jaringan privat untuk Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Tambahkan koneksi ke proyek Anda](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Server Microsoft Learn MCP](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Gambaran umum Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agent di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gunakan Microsoft Copilot harness dengan prompt agent (pratinjau)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman Microsoft Copilot harness dan ketahanan hosted agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agen yang didukung Microsoft Copilot harness di Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan agen deklaratif dan agen mesin kustom untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ketahanan untuk hosted agent yang berjalan lama](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Opsi jaringan untuk Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hosted agent pada klaster AKS Anda sendiri (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — lihat [Pelajaran 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harness di Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Tingkatkan ke Microsoft Copilot harness di Copilot Studio (pratinjau)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Pembersihan:** Jika Anda menyediakan lab khusus, tinjau sumber dayanya dan hapus
grup sumber daya lab setelah selesai. Menghapus agen saja tidak menghentikan penagihan untuk sumber daya BYO
pencarian, database, penyimpanan, atau pemantauannya. Jangan hapus sumber daya bersama.

**Sebelumnya:** [Pelajaran 4 — Deployment Agen](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Berikutnya:** [Pelajaran 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->