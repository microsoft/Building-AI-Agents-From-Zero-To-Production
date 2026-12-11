# Pelajaran 8: Agen yang Dihosting di Klaster AKS Anda Sendiri (Pratinjau)

Dalam [Pelajaran 4](../lesson-4-agentdeployment/README.md) Anda men-deploy agen yang dihosting dan Microsoft
Foundry menjalankannya untuk Anda. Dalam [Pelajaran 5](../lesson-5-hosted-agents-production/README.md) Anda
mempelajari cara mengelolanya. Bagi banyak tim, itu sudah cukup.

Beberapa organisasi memiliki satu persyaratan tambahan: **beban kerja agen harus berjalan di dalam
batas Kubernetes yang sudah mereka operasikan**, dengan jaringan, kebijakan, pemantauan, dan
perencanaan kapasitas mereka sendiri. Fitur **agen yang dihosting di klaster AKS Anda sendiri** dari Foundry, yang juga disebut
**bring your own AKS (BYO AKS)**, dibuat untuk kasus tersebut. Agen Anda berjalan di klaster Azure
Kubernetes Service (AKS) yang Anda miliki, dan **Foundry Agent Service tetap menjadi tempat Anda
men-deploy, membuat versi, dan memanggilnya**.

> **Pratinjau.** Agen yang dihosting di klaster AKS Anda sendiri berada dalam tahap **pratinjau publik**. Ketentuan
> [Ketentuan Penggunaan Tambahan untuk Pratinjau Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> berlaku, rangkaian fiturnya dapat berubah, dan sampel Microsoft sendiri dijelaskan sebagai *bukan* templat
> yang siap untuk produksi. Fitur ini juga memerlukan langganan dan wilayah yang diaktifkan untuk
> pratinjau. Node AKS, deployment model, registri kontainer, penyimpanan, dan telemetri semuanya
> **menimbulkan biaya Azure**.

> **Yang divalidasi dalam repositori ini.** Alat preflight, agen sampel,
> manifest, dan pengujian dalam pelajaran ini dicakup oleh pemeriksaan CI offline tanpa akun Azure.
> Image kontainer dibuat secara lokal: `/readiness` mengembalikan HTTP 200 dan pemeriksaan kesehatan Docker
> berhasil. Alur kerja yang dihosting GitHub belum dijalankan. Langkah
> provisioning, deployment, dan verifikasi klaster mengikuti Microsoft Learn dan
> sampel resmi, tetapi kursus ini **belum menjalankannya dari awal hingga akhir**: langkah-langkah tersebut memerlukan
> langganan yang diaktifkan untuk pratinjau dan node AKS yang dikenai biaya. Secara khusus, deployment `gpt-5.1` dengan
> `FoundryChatClient` merupakan pilihan kursus ini; sampel resmi menggunakan `gpt-oss-120b`. Periksa
> [artikel ketersediaan fitur](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> untuk mengetahui status terkini sebelum membuat rencana yang bergantung pada suatu fitur.

## Tujuan Pembelajaran

Pada akhir pelajaran ini, Anda akan dapat:

- Menentukan kapan harus menghosting agen di **klaster AKS Anda sendiri** alih-alih pada hosting yang dikelola Foundry.
- Menjelaskan **siapa yang mengoperasikan apa** (Foundry, Anda, dan Azure) serta **identitas** yang terlibat.
- Mencantumkan **batasan** pratinjau yang memengaruhi desain Anda sebelum membangun.
- **Memeriksa klaster AKS** terhadap persyaratan yang didokumentasikan dengan alat preflight yang dapat dijalankan.
- Membaca `azure.yaml` yang menghubungkan proyek Foundry ke klaster dan men-deploy agen yang dihosting sebagai **kontainer**
  .
- Men-deploy, memanggil, dan memantau agen, serta mengetahui bagian mana yang harus Anda pantau sendiri.

---

## Prasyarat

1. Telah menyelesaikan [Pelajaran 4](../lesson-4-agentdeployment/README.md) (Anda mengetahui apa itu agen yang dihosting)
   dan membaca [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).
2. Langganan dan wilayah Azure yang **diaktifkan untuk pratinjau BYO AKS**. Agar Foundry dapat membuat
   identitas pendukung dan penetapan perannya, akun Anda memerlukan **Owner**, atau
   **Contributor** ditambah **Role Based Access Control Administrator**, pada langganan tersebut.
   Administrator juga dapat melakukan pre-provisioning atas sumber daya ini; lihat
   [menyiapkan sumber daya secara manual](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kuota untuk deployment `gpt-5.1` Global Standard dan untuk kumpulan node agen AKS.
4. Alat lokal: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 atau yang lebih baru**, Python 3.13,
   `kubectl` dan Azure `kubelogin`.
5. Ekstensi yang digunakan pratinjau:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Untuk bagian offline dari pelajaran ini (alat preflight dan pengujian) Anda hanya memerlukan
dependensi kursus dari root repositori (`python -m pip install -r requirements.txt`).

---

## 1. Mengapa menghosting agen di klaster AKS Anda sendiri?

Anggap ini sebagai pilihan tentang **di mana komputasi berada**. Kode agen, protokol Responses, dan
cara Anda memanggil agen tetap sama. Hanya kepemilikan mesin yang mendasarinya yang berubah.

| Pilih... | Kapan |
|---|---|
| **Hosting yang dikelola Foundry** (Pelajaran 4 dan 5) | Anda menginginkan pekerjaan operasional seminimal mungkin. Microsoft menjalankan infrastruktur hosting. Ini adalah pilihan default dan memiliki fitur terbanyak. |
| **Klaster AKS Anda sendiri** (pelajaran ini) | Kebijakan mengharuskan beban kerja berjalan di dalam batas Kubernetes Anda; Anda sudah memiliki praktik tata kelola, jaringan, pemantauan, dan kapasitas AKS; atau Anda memerlukan jaringan, identitas, penyimpanan, dan registri yang dikelola pelanggan untuk komputasi agen. |

Tanggung jawabnya **dibagi**:

| Dikelola Microsoft | Dikelola Anda |
|---|---|
| Foundry Agent Service dan API-nya | Klaster AKS, kumpulan node, versi Kubernetes, dan image node |
| Men-deploy dan memperbarui komponen Foundry yang diinstal di klaster Anda | Jaringan virtual, DNS, rute, firewall, dan endpoint privat |
| Orkestrasi agen dan perutean pemanggilan yang diautentikasi | Identitas terkelola, penetapan peran, penyimpanan, dan Azure Container Registry |
| Kesehatan layanan Foundry | Kode agen, image kontainer, kapasitas klaster, dan pemantauan Anda sendiri |

> **Poin penting:** BYO AKS memindahkan tanggung jawab **operasional** kepada Anda. Jika tidak ada seorang pun di tim Anda yang ingin menambal image
> node dan menentukan ukuran kumpulan node, tetaplah menggunakan hosting yang dikelola Foundry.

---

## 2. Cara kerjanya

Foundry tetap menjadi **titik masuk layanan**. Agen berjalan sebagai beban kerja Kubernetes dalam
kumpulan node khusus yang diisolasi di klaster Anda. Komponen yang diinstal Foundry (ekstensi AKS)
menerjemahkan deployment agen menjadi sumber daya Kubernetes dan merutekan permintaan kepadanya.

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

Lima identitas memisahkan tanggung jawab. Mengetahui masing-masing identitas dapat menghemat waktu berjam-jam
saat melakukan debugging:

| Identitas | Tujuan |
|---|---|
| **Anda (operator)** | Membuat konfigurasi hosting dan men-deploy agen. Tidak digunakan oleh agen yang sedang berjalan. |
| **Identitas terkelola hosting** | Digunakan Foundry untuk menginstal dan mengelola komponen Foundry di klaster Anda. |
| **Identitas terkelola beban kerja** | Digunakan oleh beban kerja agen untuk mengakses penyimpanan snapshot sesi. |
| **Identitas kubelet AKS** | Mengautentikasi node saat menarik image agen Anda dari Azure Container Registry. Kontainer agen tidak menarik image-nya sendiri. |
| **Identitas instans agen** | Identitas agen yang di-deploy itu sendiri. Identitas ini memerlukan akses ke **model**. |

Sesi agen ditangguhkan dan dilanjutkan dengan mengarsipkan direktori home setiap sesi ke
akun penyimpanan **milik Anda**. Microsoft mengelola isinya, yang dapat berubah atau dihapus
tanpa pemberitahuan. Perlakukan sebagai status platform, bukan sebagai tempat untuk data Anda sendiri.

Baca [artikel arsitektur](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
selengkapnya untuk mengetahui alur jaringan, TLS internal, dan penanganan sertifikat.

---

## 3. Periksa batasan sebelum membangun

Banyak fitur agen yang dihosting bekerja dengan cara yang sama pada kedua opsi hosting, tetapi tidak semuanya. Susun rencana
dengan mempertimbangkan perbedaan ini (status pada pratinjau Desember 2026; selalu periksa kembali
[artikel ketersediaan fitur](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Tidak didukung dalam pratinjau:**

- **Deployment dari kode sumber.** Pada Pelajaran 4, `azure.yaml` menggunakan `codeConfiguration`. Pada AKS, Anda
  harus menyediakan **image kontainer** sebagai gantinya, itulah sebabnya pelajaran ini memiliki
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Publikasi langsung ke Microsoft 365 Copilot dan Teams.
- Perintah komputasi sesi dan port sesi yang diekspos.
- Tata kelola Azure Policy untuk egress, snapshot memori saat startup, dan katalog skill privat.
- Harness **Microsoft Copilot**. Ini adalah runtime untuk agen prompt (lihat
  [Pelajaran 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  sehingga tidak berlaku di sini.

**Tersedia, dengan perbedaan:**

- Sesi bersamaan bergantung pada **kapasitas kumpulan node Anda**, bukan batas platform yang tetap.
- Kebijakan egress jaringan tersedia, kecuali header yang didukung oleh secret.
- Terraform berfungsi secara **mandiri** tetapi tidak melalui `azd`.
- Registri pihak ketiga (JFrog, Harbor) berfungsi melalui penyedia kredensial Kubernetes yang Anda
  instal pada node.

**Masalah yang diketahui:** di Japan West, Poland Central, Switzerland West, UK West, dan West Central US,
lalu lintas dari Foundry ke klaster Anda menggunakan jaringan **publik** bahkan dengan
jaringan virtual kustom.

---

## 4. Langkah 1: Periksa klaster Anda

Klaster yang hampir sesuai dapat gagal pada tahap akhir dan membutuhkan waktu lama. Pratinjau memerlukan pengaturan tertentu, jadi
periksa terlebih dahulu. Pelajaran ini menyertakan [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), alat kecil yang
membaca output dari `az aks show` dan melaporkan setiap persyaratan yang didokumentasikan sebagai **LULUS**, **GAGAL**
atau **PERINGATAN**.

| Area | Persyaratan |
|---|---|
| Klaster | AKS **Standard** (bukan Automatic), Kubernetes **1.31 atau yang lebih baru**, identitas terkelola (bukan service principal) |
| Jaringan | **Azure CNI Overlay** atau **Azure CNI Pod Subnet**, dengan **kebijakan jaringan** diaktifkan (kubenet dan Azure CNI Node Subnet tidak memenuhi syarat) |
| Identitas | **Penerbit OIDC** dan **Workload Identity** diaktifkan |
| Kumpulan agen | Kumpulan **User** khusus pada **Azure Linux** dengan **`KataVmIsolation`**, setidaknya satu node, image node `AKSAzureLinux-V3katagen2-202608.14.0` atau yang lebih baru, dan label `agents.ai.azure.com/sandbox-node=true` |
| Status | Klaster **dan** kumpulan agen sama-sama melaporkan `Succeeded` |
| Wilayah | Klaster berada di **wilayah yang sama** dengan akun Foundry, dalam langganan yang sama |

Jalankan terhadap klaster Anda (hanya baca, hanya memanggil `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Atau jalankan pada output yang disimpan, tanpa akses Azure sama sekali:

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

Kode keluarnya adalah `0` jika tidak ada yang gagal, `1` jika suatu persyaratan gagal, dan `2` jika klaster
tidak dapat dibaca, sehingga Anda dapat menggunakannya dalam pipeline. Alat ini tidak pernah mencetak ID langganan atau sumber daya.

> **Hasil yang lulus diperlukan, tetapi belum cukup.** Alat ini tidak memeriksa aturan jaringan dan
> firewall, izin, kuota, atau pengaktifan pratinjau.

Tidak memiliki klaster yang kompatibel? Repositori sampel resmi,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
menyertakan skrip `provision_aks` yang membuatnya (Azure CNI Overlay, OIDC, Workload Identity
dan kumpulan sandbox Kata). Jalankan sekali tanpa `-Apply` untuk meninjau rencananya terlebih dahulu, lalu jalankan
preflight pada hasilnya.

---

## 5. Langkah 2: Rencanakan jaringan dan izin

Foundry harus dapat menjangkau klaster Anda dan agen Anda harus dapat menjangkau dependensinya. Pelajari
[aturan jaringan dan firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**sebelum** melakukan provisioning. Hal-hal yang paling sering penting:

- **Lalu lintas masuk.** Foundry menjangkau layanan `foundry-router` di klaster. Dengan
  jaringan privat, izinkan TCP 443 dari subnet yang didelegasikan ke Foundry (subnet `/27` atau yang lebih besar
  yang didelegasikan ke `Microsoft.App/environments`) menuju load balancer internalnya. Jika akun Foundry
  Anda tidak menggunakan injeksi jaringan virtual privat (dan di wilayah dengan masalah yang diketahui di bawah ini),
  Foundry menggunakan load balancer **publik** sebagai gantinya: izinkan TCP 443 ke alamat IP-nya dari tag layanan
  `AzureMachineLearning` tersebut (`AzureCloud` di East US 2 dan Sweden Central), dan jangan
  menempatkan proxy atau firewall aplikasi web yang menghentikan TLS di depannya.
- **Lalu lintas keluar.** Izinkan ekstensi AKS, Microsoft Container Registry, Microsoft Entra ID,
  registri Anda, penyimpanan snapshot sesi, telemetri, dan endpoint Foundry Anda. Jangan terapkan
  inspeksi TLS pada control plane AKS, Microsoft Container Registry, atau proses masuk Entra.
- **Memblokir endpoint ini dapat menyebabkan provisioning atau pembaruan ekstensi kehabisan waktu**, sehingga
  yang terhenti `azd provision` sering kali disebabkan oleh masalah firewall.

---

## 6. Langkah 3: Baca agen dan manifest

Sampel ini sengaja dibuat kecil agar **hosting** menjadi fokus pelajaran, bukan agennya.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** adalah agen Microsoft Agent Framework biasa yang dilayani oleh
`ResponsesHostServer`, persis seperti Pelajaran 4. Satu-satunya tambahan adalah satu alat,
`describe_runtime`, yang melaporkan fakta tentang proses yang menjawab (nama host, versi Python
dan apakah variabel layanan Kubernetes tersedia). Instruksinya meminta model untuk melaporkan
hanya mengembalikan apa yang diberikan alat, sehingga agen tidak pernah *mengklaim* berjalan di AKS tanpa bukti.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** membangun image. Image agen ter-host harus mendengarkan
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

- `agentHosting.clusterResourceId` memberi tahu `azd` cluster mana yang akan dihubungkan ke proyek Foundry.
  Tanpanya, `azd` tidak membuat koneksi tersebut. (Jika Anda membuat sumber daya Foundry di
  portal Azure dan memilih **Cluster AKS Terhubung**, portal akan membuat koneksi dan Anda
  menghapus blok ini.)
- `docker` dengan `remoteBuild: true` men-deploy sebuah **kontainer**. Tidak ada `codeConfiguration`,
  karena deployment sumber tidak didukung di AKS.
- Deployment model menggunakan `gpt-5.1`, standar kursus. Sampel resmi Microsoft menggunakan
  `gpt-oss-120b` dan mengganti pustaka klien untuk itu; sampel ini tetap menggunakan
  `FoundryChatClient` yang sama seperti bagian kursus lainnya.

> **Catatan.** Akun Foundry dan cluster AKS harus berada di **wilayah yang sama** dan
> langganan yang sama. Atur `AZURE_LOCATION` ke wilayah cluster.

---

## 7. Langkah 4: Siapkan dan deploy

Jalankan perintah ini dari `lesson-8-hosted-agents-on-aks`. Perintah ini membuat sumber daya yang dikenai biaya. Ganti
placeholder dengan nilai Anda sendiri dan **jangan pernah menyimpannya ke repositori**; `azd` menyimpan nilai lingkungan di
folder yang diabaikan oleh git `.azure/` .

**1. Aktifkan pratinjau di shell yang menjalankan `azd provision`:**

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

**3. Siapkan Foundry (akun, proyek, model, dan koneksi AKS), lalu deploy agen:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Lanjutkan ketika JSON berisi `instance_identity.principal_id`. Itulah **identitas
instans agen** dari Langkah 2.

**4. Beri agen akses ke model.** Ekstensi ini tidak menetapkan peran tersebut untuk Anda. Gunakan
principal **instans agen** , bukan identitas hosting atau beban kerja, dan tetapkan cakupannya ke
akun Foundry yang meng-host deployment model:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Periksa kesiapan dan berinteraksi dengan agen:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Jawaban kedua seharusnya menyertakan `ORCHID`, yang menunjukkan bahwa sesi Foundry mempertahankan
percakapan. `azd ai agent doctor` tidak menguji pemanggilan model, jadi pemanggilan adalah pengujian sebenarnya.
Penerapan penetapan peran mungkin memerlukan beberapa menit; jika panggilan pertama gagal dengan
kesalahan otorisasi, tunggu lalu coba lagi.

---

## 8. Langkah 5: Verifikasi dan operasikan

Gunakan perintah **hanya-baca** untuk melihat bagaimana Foundry menempatkan agen Anda. Foundry mengelola
sumber daya ini, jadi cukup lihat dan jangan mengubahnya.

Ketiga alat Kubernetes (`az aks get-credentials`, `kubelogin` dan `kubectl`) harus semuanya menggunakan
file kubeconfig yang **sama**. . Pelajaran ini menggunakan file khusus agar perintah tidak mengubah konteks cluster
lainnya, dan menetapkan `KUBECONFIG` agar setiap alat dapat menemukannya. Variabel lingkungan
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

Dalam daftar namespace, cari `foundry-system` dan namespace proyek Anda. Layanan
`foundry-router` seharusnya memiliki IP load balancer (bukan `<pending>`) dan pod-nya seharusnya
berstatus `Ready`. Folder `.azure/` diabaikan oleh git, sehingga kubeconfig tidak akan masuk ke commit.

Baca log milik agen melalui Foundry, menggunakan ID sesi yang dicetak oleh `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Di AKS, observabilitas memiliki dua lapisan. Foundry mencatat **jejak pemanggilan sisi layanan** ke sumber daya
Application Insights yang terhubung ke proyek Anda. **Anda** bertanggung jawab atas kesehatan node,
Kubernetes, jaringan, registry, dan penyimpanan, serta kolektor OpenTelemetry apa pun yang Anda jalankan.

**Pemecahan masalah**

| Gejala | Periksa |
|---|---|
| `azd provision` atau penginstalan ekstensi mengalami waktu tunggu habis | Aturan keluar untuk ekstensi AKS dan endpoint Microsoft Container Registry |
| `azd provision` gagal dengan kesalahan izin | Anda memerlukan Owner, atau Contributor ditambah Role Based Access Control Administrator. Jika tidak, minta administrator [menyiapkan sumber daya secara manual](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Pemanggilan gagal dengan kesalahan otorisasi model | Peran tersebut ditetapkan pada principal **instans agen** dan cakupannya ditetapkan ke akun **yang meng-host model**; tunggu hingga perubahan diterapkan |
| Belum ada `instance_identity.principal_id` yang terlihat | Deployment belum selesai. Tunggu, lalu jalankan ulang `azd ai agent show --output json` dan `azd ai agent doctor` |
| Foundry tidak dapat menjangkau cluster | `foundry-router` memiliki IP load balancer, aturan masuk cocok dengannya, dan wilayahnya tidak tercantum dalam daftar masalah yang diketahui |
| Pengaturan AKS tidak dikenali oleh `azd` | Anda menetapkan `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` di **shell tersebut, dan ekstensi Anda** mendukung BYO AKS `microsoft.foundry` catatan sampel resmi menyebutkan bahwa paket standar mungkin belum menyertakan kemampuan pratinjau (saat ini) |
| `kubectl` menampilkan cluster yang salah atau meminta Anda masuk | `KUBECONFIG` mengarah ke file pelajaran **di shell ini**. Jalankan `kubectl config current-context`, lalu jalankan `kubelogin convert-kubeconfig -l azurecli` sekali lagi |

Lihat
[panduan pemecahan masalah resmi](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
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

Hapus cluster AKS secara terpisah jika Anda membuatnya untuk pelajaran ini, dan hapus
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

## Uji bagian offline

Dari root repositori:

```bash
python -m unittest -v tests.test_aks_hosting
```

Pengujian memeriksa setiap prasyarat (dan memastikan setiap prasyarat dapat gagal), ejaan properti Azure CLI dan
ARM REST, bahwa laporan tidak pernah mencetak ID sumber daya, invarian manifes
(menghubungkan AKS, men-deploy kontainer, tanpa `codeConfiguration`), serta memastikan agen dimulai dan merespons
`/readiness` di dalam proses. CI juga menjalankan `azd ai agent doctor --local-only` pada manifes.

---

## Latihan praktik

1. **Temukan kesalahannya.** Simpan output dari `az aks show` untuk cluster pengujian dan jalankan pemeriksaan awal.
   Perbaiki setiap pemeriksaan yang gagal, atau jelaskan mengapa Anda tidak dapat mengubahnya pada cluster yang sudah ada.
2. **Pilih host.** Untuk (a) demo hackathon, (b) bank yang kebijakannya mewajibkan semua komputasi berada di dalam Kubernetes
   langganannya sendiri, dan (c) tim yang tidak memiliki keahlian Kubernetes, tentukan pilihan antara
   hosting yang dikelola Foundry dan cluster AKS milik Anda sendiri, lalu jelaskan alasannya.
3. **Baca manifes.** Di `azure.yaml`, temukan baris yang menentukan tempat agen dijalankan. Apa
   yang terjadi pada hal yang sama `azure.yaml` jika Anda menghapusnya?
4. **Petakan identitas.** Untuk setiap langkah (pengambilan image, snapshot sesi, pemanggilan model, penginstalan ekstensi
   Foundry), sebutkan identitas yang melakukannya.
5. **Konversi agen Lesson 4.** Apa yang harus Anda ubah di `azure.yaml` Lesson 4
   agar agennya di-deploy di AKS, dan fitur Lesson 4 mana yang akan hilang?

---

## Sumber daya

- [Agen ter-host di cluster AKS Anda sendiri (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Panduan memulai cepat: Deploy agen ter-host ke AKS (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Prasyarat dan persyaratan AKS (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arsitektur dan sumber daya (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Ketersediaan fitur dan batasan (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurasikan aturan jaringan dan firewall untuk BYO-AKS (pratinjau)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Siapkan sumber daya secara manual untuk agen ter-host di cluster AKS Anda](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Pecahkan masalah agen ter-host di cluster AKS Anda sendiri](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Sampel resmi: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Agen ter-host di Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentasi Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->