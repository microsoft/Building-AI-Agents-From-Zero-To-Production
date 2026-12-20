# Pelajaran 8: Agen Hosted di Klaster AKS Anda Sendiri (Pratinjau)

Di [Pelajaran 4](../lesson-4-agentdeployment/README.md) Anda menerapkan agen hosted dan Microsoft
Foundry menjalankannya untuk Anda. Di [Pelajaran 5](../lesson-5-hosted-agents-production/README.md) Anda
mempelajari cara mengaturnya. Bagi banyak tim, itu sudah cukup.

Beberapa organisasi memiliki satu persyaratan lagi: **beban kerja agen harus berjalan di dalam
batas Kubernetes yang sudah mereka operasikan**, dengan jaringan, kebijakan, pemantauan, dan
perencanaan kapasitas mereka sendiri. Fitur Foundry **agen hosted di klaster AKS Anda sendiri** yang juga disebut
**bawa AKS Anda sendiri (BYO AKS)**, dirancang untuk kasus tersebut. Agen Anda berjalan di klaster
Azure Kubernetes Service (AKS) milik Anda, dan **Foundry Agent Service tetap menjadi tempat Anda
menerapkan, memberi versi, dan memanggilnya**.

> **Pratinjau.** Agen hosted di klaster AKS Anda sendiri berada dalam **pratinjau publik**. Ketentuan
> [Ketentuan Penggunaan Tambahan untuk Pratinjau Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> berlaku, rangkaian fiturnya dapat berubah, dan sampel Microsoft sendiri dijelaskan sebagai *bukan* sebuah
> templat siap produksi. Fitur ini juga memerlukan langganan dan wilayah yang diaktifkan untuk
> pratinjau. Node AKS, penyebaran model, registri kontainer, penyimpanan, dan telemetri semuanya
> **menimbulkan biaya Azure**.

> **Yang divalidasi dalam repositori ini.** Alat preflight, agen sampel,
> manifest, dan pengujian dalam pelajaran ini tercakup dalam pemeriksaan CI offline tanpa akun Azure.
> Image kontainer dibangun secara lokal: `/readiness` mengembalikan HTTP 200 dan pemeriksaan kesehatan Docker
> berhasil. Alur kerja yang di-host GitHub belum dijalankan. Langkah-langkah
> penyediaan, penyebaran, dan verifikasi klaster mengikuti Microsoft Learn dan
> sampel resmi, tetapi kursus ini **belum menjalankannya dari awal hingga akhir**: langkah-langkah tersebut memerlukan
> langganan yang diaktifkan untuk pratinjau dan node AKS berbayar. Khususnya, `gpt-5.1` penyebaran dengan
> `FoundryChatClient` merupakan pilihan kursus ini; sampel resmi menggunakan `gpt-oss-120b`. Periksa
> [artikel ketersediaan fitur](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> untuk mengetahui status terkini sebelum merencanakan penggunaan fitur.

## Tujuan Pembelajaran

Di akhir pelajaran ini, Anda akan dapat:

- Memutuskan kapan akan meng-host agen di **klaster AKS Anda sendiri** alih-alih menggunakan hosting yang dikelola Foundry.
- Menjelaskan **siapa yang mengoperasikan apa** (Foundry, Anda, dan Azure) serta **identitas** mana saja yang terlibat.
- Mencantumkan **batasan** pratinjau yang memengaruhi desain Anda sebelum mulai membangun.
- **Memeriksa klaster AKS** berdasarkan persyaratan terdokumentasi dengan alat preflight yang dapat dijalankan.
- Membaca `azure.yaml` yang menghubungkan proyek Foundry ke klaster dan menyebarkan **kontainer**
  agen hosted.
- Menyebarkan, memanggil, dan memantau agen, serta mengetahui bagian mana yang harus Anda pantau sendiri.

---

## Prasyarat

1. Menyelesaikan [Pelajaran 4](../lesson-4-agentdeployment/README.md) (Anda mengetahui apa itu agen hosted)
   dan membaca [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).
2. Langganan dan wilayah Azure **yang diaktifkan untuk pratinjau BYO AKS**. Agar Foundry dapat membuat
   identitas pendukung dan penetapan perannya, akun Anda memerlukan **Owner**, atau
   **Contributor** serta **Role Based Access Control Administrator**, pada langganan.
   Administrator dapat menyediakan ini terlebih dahulu secara manual; lihat
   [menyiapkan sumber daya secara manual](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kuota untuk penyebaran `gpt-5.1` Global Standard dan untuk kumpulan node agen AKS.
4. Alat lokal: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 atau yang lebih baru**, Python 3.13,
   `kubectl` dan Azure `kubelogin`.
5. Ekstensi yang digunakan pratinjau:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Untuk bagian offline dalam pelajaran ini (alat preflight dan pengujiannya) Anda hanya memerlukan
dependensi kursus dari direktori root repositori (`python -m pip install -r requirements.txt`).

---

## 1. Mengapa meng-host agen di klaster AKS Anda sendiri?

Anggaplah ini sebagai pilihan **tempat komputasi dijalankan**. Kode agen, protokol Responses, dan
cara Anda memanggil agen tetap sama. Hanya mesin yang mendasarinya yang berganti pemilik.

| Pilih... | Kapan |
|---|---|
| **Hosting yang dikelola Foundry** (Pelajaran 4 dan 5) | Anda menginginkan pekerjaan operasional seminimal mungkin. Microsoft menjalankan infrastruktur hosting. Ini adalah opsi default dan memiliki fitur terbanyak. |
| **Klaster AKS Anda sendiri** (pelajaran ini) | Kebijakan mengharuskan beban kerja berjalan di dalam batas Kubernetes Anda; Anda sudah memiliki praktik tata kelola, jaringan, pemantauan, dan kapasitas AKS; atau Anda memerlukan jaringan, identitas, penyimpanan, dan registri yang dikelola pelanggan untuk komputasi agen. |

Tanggung jawabnya **dibagi**:

| Microsoft mengelola | Anda mengelola |
|---|---|
| Foundry Agent Service dan API-nya | Klaster AKS, kumpulan node, versi Kubernetes, dan image node |
| Menyebarkan dan memperbarui komponen Foundry yang dipasang di klaster Anda | Jaringan virtual, DNS, rute, firewall, dan titik akhir privat |
| Orkestrasi agen dan perutean pemanggilan yang terautentikasi | Identitas terkelola, penetapan peran, penyimpanan, dan Azure Container Registry |
| Kondisi layanan Foundry | Kode agen, image kontainer, kapasitas klaster, dan pemantauan Anda sendiri |

> **Poin utama:** BYO AKS mengalihkan **operasi** kepada Anda. Jika tidak ada anggota tim Anda yang ingin memperbarui
> image node dan menyesuaikan ukuran kumpulan node, tetap gunakan hosting yang dikelola Foundry.

---

## 2. Cara kerjanya

Foundry tetap menjadi **titik masuk layanan**. Agen berjalan sebagai beban kerja Kubernetes di
kumpulan node khusus yang di-sandbox di klaster Anda. Komponen yang dipasang Foundry (ekstensi AKS)
menerjemahkan penyebaran agen menjadi sumber daya Kubernetes dan merutekan permintaan ke agen tersebut.

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

Lima identitas memisahkan tanggung jawab. Mengetahui mana yang mana dapat menghemat berjam-jam
proses penelusuran kesalahan:

| Identitas | Tujuan |
|---|---|
| **Anda (operator)** | Membuat konfigurasi hosting dan menyebarkan agen. Tidak digunakan oleh agen yang sedang berjalan. |
| **Identitas terkelola hosting** | Foundry menggunakannya untuk memasang dan mengelola komponen Foundry di klaster Anda. |
| **Identitas terkelola beban kerja** | Digunakan oleh beban kerja agen untuk mengakses penyimpanan snapshot sesi. |
| **Identitas kubelet AKS** | Mengautentikasi node saat mengambil image agen Anda dari Azure Container Registry. Kontainer agen tidak mengambil image-nya sendiri. |
| **Identitas instans agen** | Identitas agen yang disebarkan itu sendiri. Identitas ini memerlukan akses ke **model Anda**. |

Sesi agen ditangguhkan dan dilanjutkan dengan mengarsipkan direktori home setiap sesi ke
akun penyimpanan **milik Anda**. Microsoft mengelola isinya, yang dapat diubah atau dihapus
tanpa pemberitahuan. Perlakukan sebagai status platform, bukan tempat untuk data Anda sendiri.

Baca artikel [arsitektur](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
selengkapnya untuk alur jaringan, TLS internal, dan penanganan sertifikat.

---

## 3. Periksa batasannya sebelum mulai membangun

Banyak fitur agen hosted bekerja sama pada kedua opsi hosting, tetapi tidak semuanya. Rencanakan
dengan mempertimbangkan perbedaan ini (status per pratinjau Desember 2026; selalu periksa kembali
[artikel ketersediaan fitur](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Tidak didukung dalam pratinjau:**

- **Menyebarkan dari kode sumber.** Fitur `azure.yaml` Pelajaran 4 `codeConfiguration`menggunakan
  Anda harus menyediakan **image kontainer** sebagai gantinya, itulah sebabnya pelajaran ini memiliki
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Penerbitan langsung ke Microsoft 365 Copilot dan Teams.
- Perintah komputasi sesi dan port sesi yang diekspos.
- Tata kelola Azure Policy untuk egress, snapshot memori saat startup, dan katalog keterampilan privat.
- Harness **Microsoft Copilot**. adalah runtime untuk agen prompt (lihat
  [Pelajaran 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  jadi fitur tersebut tidak berlaku di sini.

**Tersedia, dengan perbedaan:**

- Sesi serentak bergantung pada **kapasitas kumpulan node**, bukan batas tetap dari platform.
- Kebijakan egress jaringan tersedia, kecuali untuk header yang didukung rahasia.
- Terraform berfungsi sebagai **Terraform mandiri** tetapi tidak melalui `azd`.
- Registri pihak ketiga (JFrog, Harbor) berfungsi melalui penyedia kredensial Kubernetes yang Anda
  pasang pada node.

**Masalah yang diketahui:** di Japan West, Poland Central, Switzerland West, UK West, dan West Central US,
lalu lintas dari Foundry ke klaster Anda menggunakan jaringan **publik** meskipun menggunakan jaringan virtual
kustom.

---

## 4. Langkah 1: Periksa klaster Anda

Klaster yang hampir memenuhi syarat dapat gagal pada tahap akhir dan prosesnya lambat. Pratinjau ini mewajibkan pengaturan tertentu, jadi
periksa terlebih dahulu. Pelajaran ini menyertakan [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)alat kecil
yang membaca keluaran dari `az aks show` dan melaporkan setiap persyaratan terdokumentasi sebagai **LULUS**, **GAGAL**
atau **PERINGATAN**.

| Area | Persyaratan |
|---|---|
| Klaster | AKS **Standard** (bukan Automatic), Kubernetes **1.31 atau yang lebih baru**, identitas terkelola (bukan perwakilan layanan) |
| Jaringan | **Azure CNI Overlay** atau **Azure CNI Pod Subnet**, dengan **kebijakan jaringan** diaktifkan (kubenet dan Azure CNI Node Subnet tidak memenuhi syarat) |
| Identitas | **penerbit OIDC** dan **Workload Identity** diaktifkan |
| Kumpulan agen | Kumpulan **User** khusus di **Azure Linux** dengan **`KataVmIsolation`**, setidaknya satu node, image node `AKSAzureLinux-V3katagen2-202608.14.0` atau yang lebih baru, serta label `agents.ai.azure.com/sandbox-node=true` |
| Status | Klaster **dan** kumpulan agen sama-sama melaporkan `Succeeded` |
| Wilayah | Klaster berada di **wilayah yang sama** dengan akun Foundry, dalam langganan yang sama |

Jalankan terhadap klaster Anda (hanya baca, alat ini hanya memanggil `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Atau jalankan dengan keluaran yang disimpan, tanpa akses Azure sama sekali:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Berikut tampilan klaster dengan beberapa kesalahan (ini adalah contoh sintetis):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

Kode keluar adalah `0` jika tidak ada kegagalan, `1` jika ada persyaratan yang gagal, dan `2` jika klaster
tidak dapat dibaca, sehingga Anda dapat menggunakannya dalam pipeline. Alat ini tidak pernah mencetak ID langganan atau sumber daya.

> **Hasil lulus diperlukan, tetapi belum cukup.** Alat ini tidak memeriksa jaringan dan
> aturan firewall, izin, kuota, atau aktivasi pratinjau.

Tidak memiliki klaster yang kompatibel? Repositori sampel resmi,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
menyertakan `provision_aks` skrip untuk membuatnya (Azure CNI Overlay, OIDC, Workload Identity
dan kumpulan sandbox Kata). Jalankan sekali tanpa `-Apply` untuk meninjau rencana terlebih dahulu, lalu jalankan
preflight pada hasilnya.

---

## 5. Langkah 2: Rencanakan jaringan dan izin

Foundry harus dapat menjangkau klaster Anda dan agen Anda harus dapat menjangkau dependensinya. Tinjau
[aturan jaringan dan firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**sebelum** menyediakan sumber daya. Hal-hal yang paling sering berpengaruh:

- **Masuk.** Foundry menjangkau `foundry-router` layanan di klaster. Untuk jaringan privat, izinkan TCP 443 dari subnet delegasi Foundry
  melalui jaringan privat, izinkan TCP 443 dari subnet delegasi Foundry (berukuran `/27` atau lebih besar
  yang didelegasikan `Microsoft.App/environments`) ke load balancer internalnya. Jika akun Foundry Anda
  tidak menggunakan injeksi jaringan virtual privat (dan di wilayah yang mengalami masalah yang diketahui di bawah ini,),
  Foundry menggunakan load balancer **publik** sebagai gantinya: izinkan TCP 443 ke IP-nya dari
  `AzureMachineLearning` tag layanan (`AzureCloud` di East US 2 dan Sweden Central), dan jangan
  menempatkan proksi atau firewall aplikasi web yang mengakhiri TLS di depannya.
- **Keluar.** Izinkan ekstensi AKS, Microsoft Container Registry, Microsoft Entra ID,
  registri Anda, penyimpanan snapshot sesi, telemetri, dan titik akhir Foundry Anda. Jangan menerapkan
  inspeksi TLS pada bidang kontrol AKS, Microsoft Container Registry, atau proses masuk Entra.
- **Memblokir titik akhir ini dapat menyebabkan penyediaan atau pembaruan ekstensi kehabisan waktu**, jadi
  yang macet `azd provision` sering kali menandakan masalah firewall.

---

## 6. Langkah 3: Baca agen dan manifest

Sampel ini sengaja dibuat sederhana agar **hosting** menjadi fokus pelajaran, bukan agennya.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** adalah agen Microsoft Agent Framework biasa yang disajikan oleh
`ResponsesHostServer`, persis seperti di Pelajaran 4. Satu-satunya tambahan adalah sebuah alat,
`describe_runtime`, yang melaporkan fakta tentang proses yang menjawab (nama host, versi Python
dan apakah variabel layanan Kubernetes tersedia). Instruksinya meminta model untuk melaporkan
hanya apa yang dikembalikan alat, sehingga agen tidak pernah *mengklaim* berjalan di AKS tanpa bukti.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** membangun image. Image hosted-agent harus mendengarkan
pada port **8088** dan merespons `/readiness`, seperti yang dilakukan Lesson 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** adalah tempat BYO AKS muncul. Ada tiga bagian penting:

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` menentukan `azd` cluster mana yang akan dihubungkan ke proyek Foundry.
  Tanpanya, `azd` tidak membuat koneksi tersebut. (Jika Anda membuat sumber daya Foundry di
  portal Azure dan memilih **Cluster AKS terhubung**, portal akan membuat koneksi, dan Anda
  menghapus blok ini.)
- `docker` dengan `remoteBuild: true` men-deploy sebuah **kontainer**. Tidak ada `codeConfiguration`,
  karena deployment dari sumber tidak didukung di AKS.
- Deployment model-nya `gpt-5.1`, standar kursus ini. Sampel resmi Microsoft menggunakan
  `gpt-oss-120b` dan mengganti pustaka klien untuk itu; sampel ini tetap menggunakan
  `FoundryChatClient` yang sama seperti bagian lain kursus.

> **Catatan.** Akun Foundry dan cluster AKS harus berada di **wilayah yang sama** dan
> langganan yang sama. Atur `AZURE_LOCATION` ke wilayah cluster.

---

## 7. Langkah 4: Sediakan dan deploy

Jalankan perintah ini dari `lesson-8-hosted-agents-on-aks`. Perintah ini membuat sumber daya berbayar. Ganti
placeholder dengan nilai Anda sendiri dan **jangan pernah memasukkannya ke commit**; `azd` menyimpan nilai lingkungan di
folder yang diabaikan oleh git `.azure/` .

**1. Aktifkan pratinjau di shell tempat `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Buat lingkungan dan arahkan ke cluster Anda:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Sediakan Foundry (akun, proyek, model, dan koneksi AKS), lalu deploy agen:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Lanjutkan jika JSON berisi `instance_identity.principal_id`. Itu adalah **instance agen
identitas** dari Langkah 2.

**4. Berikan akses ke model kepada agen.** Ekstensi ini tidak menetapkan peran tersebut untuk Anda. Gunakan
principal **instance agen** , bukan identitas hosting atau beban kerja, dan tetapkan cakupannya ke
akun Foundry yang meng-host deployment model:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Periksa kesiapan dan berinteraksilah dengan agen:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Jawaban kedua seharusnya menyertakan `ORCHID`, yang menunjukkan bahwa sesi Foundry mempertahankan
percakapan. `azd ai agent doctor` tidak menguji pemanggilan model, jadi invoke adalah pengujian yang sesungguhnya.
Penetapan peran mungkin memerlukan beberapa menit untuk diterapkan; jika pemanggilan pertama gagal dengan
kesalahan otorisasi, tunggu lalu coba lagi.

---

## 8. Langkah 5: Verifikasi dan operasikan

Gunakan perintah **hanya-baca** untuk melihat bagaimana Foundry menempatkan agen Anda. Foundry mengelola sumber daya ini, jadi cukup lihat dan jangan ubah.
sumber daya ini, jadi cukup lihat dan jangan ubah.

Ketiga alat Kubernetes (`az aks get-credentials`, `kubelogin` dan `kubectl`) harus semuanya menggunakan
file kubeconfig yang sama **.**. Pelajaran ini menggunakan file khusus agar perintah tidak dapat mengubah konteks cluster
lain, dan menetapkan `KUBECONFIG` agar setiap alat dapat menemukannya. Variabel lingkungan
hanya berlaku untuk shell saat ini, jadi jalankan semua perintah ini dalam satu sesi.

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

Di daftar namespace, cari `foundry-system` dan namespace proyek Anda. Layanan
`foundry-router` seharusnya memiliki IP load balancer (bukan `<pending>`) dan pod-nya seharusnya berstatus
berjalan `Ready`. Folder `.azure/` diabaikan oleh git, sehingga kubeconfig tidak akan masuk ke commit.

Baca log agen itu sendiri melalui Foundry, menggunakan ID sesi yang dicetak oleh `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Di AKS, observabilitas memiliki dua lapisan. Foundry mencatat **jejak pemanggilan sisi layanan** ke
sumber daya Application Insights yang terhubung ke proyek Anda. **Anda** bertanggung jawab atas kesehatan node,
Kubernetes, jaringan, registry, dan penyimpanan, serta collector OpenTelemetry apa pun yang Anda jalankan.

**Pemecahan masalah**

| Gejala | Pemeriksaan |
|---|---|
| `azd provision` atau instalasi ekstensi mengalami timeout | Aturan keluar untuk ekstensi AKS dan endpoint Microsoft Container Registry |
| `azd provision` gagal dengan kesalahan izin | Anda memerlukan Owner, atau Contributor ditambah Role Based Access Control Administrator. Jika tidak, minta administrator [menyiapkan sumber daya secara manual](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke gagal dengan kesalahan otorisasi model | Peran ditetapkan pada principal **instance agen** dan cakupannya ditetapkan ke akun **yang meng-host model**; tunggu hingga penerapan selesai |
| Belum ada `instance_identity.principal_id` sampai saat ini | Deployment belum selesai. Tunggu, lalu jalankan ulang `azd ai agent show --output json` dan `azd ai agent doctor` |
| Foundry tidak dapat menjangkau cluster | `foundry-router` memiliki IP load balancer, aturan masuk cocok dengannya, dan wilayah tersebut tidak tercantum dalam daftar masalah yang diketahui |
| Pengaturan AKS tidak dikenali oleh `azd` | Anda menetapkan `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` di **shell tersebut, dan ekstensi Anda** mendukung BYO AKS `microsoft.foundry` catatan sampel resmi menyebutkan bahwa bundel standar mungkin belum menyertakan kemampuan pratinjau (sampel resmi menyebutkan bahwa bundel standar mungkin belum menyertakan kemampuan pratinjau) |
| `kubectl` menampilkan cluster yang salah atau meminta Anda untuk masuk | `KUBECONFIG` mengarah ke file pelajaran **di shell ini**. Jalankan `kubectl config current-context`, lalu jalankan `kubelogin convert-kubeconfig -l azurecli` lagi |

Lihat panduan resmi
[pemecahan masalah](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
untuk diagnostik lebih lanjut.

Untuk gerbang evaluasi pull request, pengujian smoke, dan promosi bertahap versi agen, lihat
[Lesson 13: CI/CD untuk Agen](../lesson-13-agent-cicd/README.md).

Untuk gerbang evaluasi pull request, pengujian smoke, dan promosi bertahap versi agen, lihat
[Lesson 13: CI/CD untuk Agen](../lesson-13-agent-cicd/README.md).

---

## 9. Bersihkan

Node AKS, registry, penyimpanan, dan deployment model terus menimbulkan biaya sampai Anda menghapus
semuanya. Setelah selesai, ikuti proses yang disetujui organisasi Anda, misalnya dengan menghapus
grup sumber daya yang menampung sumber daya Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Hapus cluster AKS secara terpisah jika Anda membuatnya untuk pelajaran ini, dan hapus file
kubeconfig lokal agar tidak ada kredensial cluster yang tertinggal. Jangan hapus sumber daya yang bukan milik Anda.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Uji bagian yang dapat dijalankan secara offline

Dari root repositori:

```bash
python -m unittest -v tests.test_aks_hosting
```

Pengujian memeriksa setiap persyaratan prapemeriksaan (dan memastikan masing-masing dapat gagal), baik ejaan properti Azure CLI maupun
ARM REST, bahwa laporan tidak pernah mencetak ID sumber daya, serta invarian manifes
(menghubungkan AKS, men-deploy kontainer, tanpa `codeConfiguration`), dan bahwa agen dimulai serta merespons
`/readiness` di dalam proses. CI juga menjalankan `azd ai agent doctor --local-only` pada manifes.

---

## Latihan praktik

1. **Temukan kesalahannya.** Simpan keluaran dari `az aks show` untuk cluster pengujian, lalu jalankan prapemeriksaan.
   Perbaiki setiap pemeriksaan yang gagal, atau jelaskan mengapa Anda tidak dapat mengubahnya pada cluster yang sudah ada.
2. **Pilih host.** Untuk (a) demo hackathon, (b) bank yang kebijakannya mewajibkan semua komputasi berada di dalam
   Kubernetes milik langganannya sendiri, dan (c) tim tanpa keahlian Kubernetes, tentukan pilihan antara
   hosting yang dikelola Foundry dan cluster AKS Anda sendiri, lalu jelaskan alasannya.
3. **Baca manifes.** Di `azure.yaml`, temukan baris yang menentukan tempat agen dijalankan. Apa
   yang terjadi pada `azure.yaml` yang sama jika Anda menghapusnya?
4. **Petakan identitas.** Untuk setiap langkah (penarikan image, snapshot sesi, pemanggilan model, pemasangan ekstensi
   Foundry), sebutkan identitas yang melakukannya.
5. **Konversikan agen Lesson 4.** Apa yang perlu Anda ubah di `azure.yaml` Lesson 4 untuk men-deploy
   agennya di AKS, dan fitur Lesson 4 mana yang akan hilang?

---

## Sumber daya

- [Agen yang di-host di cluster AKS Anda sendiri (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Panduan cepat: Deploy agen yang di-host ke AKS (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Prasyarat dan persyaratan AKS (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arsitektur dan sumber daya (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Ketersediaan fitur dan batasan (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurasikan aturan jaringan dan firewall untuk BYO-AKS (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Siapkan sumber daya secara manual untuk agen yang di-host di cluster AKS Anda](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Atasi masalah agen yang di-host di cluster AKS Anda sendiri](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Sampel resmi: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Agen yang di-host di Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentasi Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->