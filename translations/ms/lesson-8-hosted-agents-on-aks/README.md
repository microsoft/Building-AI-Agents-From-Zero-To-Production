# Pelajaran 8: Ejen Dihoskan pada Kluster AKS Anda Sendiri (Pratonton)

Dalam [Pelajaran 4](../lesson-4-agentdeployment/README.md) anda menggunakan ejen dihoskan dan Microsoft
Foundry menjalankannya untuk anda. Dalam [Pelajaran 5](../lesson-5-hosted-agents-production/README.md) anda
telah mempelajari cara mengawalnya. Bagi banyak pasukan, itu sudah memadai.

Sesetengah organisasi mempunyai satu lagi keperluan: **beban kerja ejen mesti dijalankan dalam sempadan
Kubernetes yang sedia mereka kendalikan**, dengan rangkaian, dasar, pemantauan dan perancangan kapasiti mereka sendiri. Ciri
Foundry **ejen dihoskan pada kluster AKS anda sendiri** juga dipanggil
**bawa AKS anda sendiri (BYO AKS)**, dibina untuk kes ini. Ejen anda dijalankan pada kluster
Azure Kubernetes Service (AKS) yang anda miliki, dan **Foundry Agent Service kekal sebagai tempat
anda menggunakan, membuat versi dan memanggilnya**.

> **Pratonton.** Ejen dihoskan pada kluster AKS anda sendiri berada dalam **pratonton awam**. Terma
> [Terma Penggunaan Tambahan untuk Pratonton Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> terpakai, set ciri boleh berubah, dan sampel Microsoft sendiri diterangkan sebagai *bukan* templat
> yang sedia untuk pengeluaran. Ia juga memerlukan langganan dan rantau yang didayakan untuk
> pratonton. Nod AKS, penggunaan model, pendaftaran kontena, storan dan telemetri semuanya
> **melibatkan caj Azure**.

> **Perkara yang disahkan dalam repositori ini.** Alat prapenerbangan, ejen sampel,
> manifest dan ujian dalam pelajaran ini diliputi oleh semakan CI luar talian tanpa akaun Azure.
> Imej kontena dibina secara setempat: `/readiness` mengembalikan HTTP 200 dan pemeriksaan kesihatan Docker
> lulus. Aliran kerja yang dihoskan GitHub masih belum dijalankan. Langkah-langkah
> penyediaan, penggunaan dan pengesahan kluster mengikut Microsoft Learn dan
> sampel rasmi, tetapi kursus ini **belum menjalankannya dari hujung ke hujung**: ia memerlukan
> langganan dan nod AKS yang dikenakan bayaran. Khususnya, `gpt-5.1` penggunaan dengan
> `FoundryChatClient` ialah pilihan kursus ini; sampel rasmi menggunakan `gpt-oss-120b`. Semak
> [artikel ketersediaan ciri](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> untuk mendapatkan status terkini sebelum merancang berdasarkan ciri ini.

## Objektif Pembelajaran

Pada akhir pelajaran ini, anda akan dapat:

- Memutuskan bila hendak mengehoskan ejen pada **kluster AKS anda sendiri** dan bukannya pada pengehosan yang diuruskan Foundry.
- Menerangkan **siapa menguruskan apa** (Foundry, anda dan Azure) serta **identiti** yang terlibat.
- Menyenaraikan **batasan pratonton** yang mempengaruhi reka bentuk anda sebelum anda membinanya.
- **Menyemak kluster AKS** berdasarkan keperluan yang didokumenkan menggunakan alat prapenerbangan yang boleh dijalankan.
- Membaca `azure.yaml` yang menghubungkan projek Foundry kepada kluster dan menggunakan **kontena**
  ejen dihoskan.
- Menggunakan, memanggil dan memantau ejen, serta mengetahui bahagian yang perlu anda pantau sendiri.

---

## Prasyarat

1. Telah menamatkan [Pelajaran 4](../lesson-4-agentdeployment/README.md) (anda tahu maksud ejen dihoskan)
   dan telah membaca [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).
2. Langganan dan rantau Azure **yang didayakan untuk pratonton BYO AKS**. Untuk membolehkan Foundry mencipta
   identiti sokongan dan penetapan peranannya, akaun anda memerlukan **Owner**, atau
   **Contributor** serta **Role Based Access Control Administrator**, pada langganan tersebut.
   Pentadbir boleh menyediakan sumber ini terlebih dahulu; lihat
   [menyediakan sumber secara manual](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kuota untuk penggunaan `gpt-5.1` Global Standard dan kumpulan nod ejen AKS.
4. Alat setempat: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 atau lebih baharu**, Python 3.13,
   `kubectl` serta Azure `kubelogin`.
5. Sambungan yang digunakan oleh pratonton:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Untuk bahagian luar talian pelajaran ini (alat prapenerbangan dan ujian) anda hanya memerlukan
kebergantungan kursus daripada akar repositori (`python -m pip install -r requirements.txt`).

---

## 1. Mengapa mengehoskan ejen pada kluster AKS anda sendiri?

Anggaplah ini sebagai memilih **tempat pengiraan dijalankan**. Kod ejen, protokol Responses dan
cara anda memanggil ejen kekal sama. Hanya pemilik mesin yang mendasarinya berubah.

| Pilih... | Bila |
|---|---|
| **Pengehosan diuruskan Foundry** (Pelajaran 4 dan 5) | Anda mahukan kerja operasi yang paling minimum. Microsoft menjalankan infrastruktur pengehosan. Ini ialah pilihan lalai dan mempunyai ciri yang paling banyak. |
| **Kluster AKS anda sendiri** (pelajaran ini) | Dasar menghendaki beban kerja dijalankan dalam sempadan Kubernetes anda; anda sudah mempunyai tadbir urus AKS, amalan rangkaian, pemantauan dan kapasiti; atau anda memerlukan rangkaian, identiti, storan dan pendaftaran yang diuruskan pelanggan untuk pengiraan ejen. |

Tanggungjawab adalah **dikongsi**:

| Microsoft mengurus | Anda mengurus |
|---|---|
| Foundry Agent Service dan APInya | Kluster AKS, kumpulan nod, versi Kubernetes dan imej nod |
| Penggunaan dan pengemaskinian komponen Foundry yang dipasang dalam kluster anda | Rangkaian maya, DNS, laluan, tembok api dan titik akhir peribadi |
| Orkestrasi ejen dan penghalaan seruan yang disahkan | Identiti terurus, penetapan peranan, storan dan Azure Container Registry |
| Kesihatan perkhidmatan Foundry | Kod ejen, imej kontena, kapasiti kluster dan pemantauan anda sendiri |

> **Perkara penting:** BYO AKS memindahkan **operasi** kepada anda. Jika tiada sesiapa dalam pasukan anda mahu menampal
> imej nod dan menentukan saiz kumpulan nod, kekal dengan pengehosan diuruskan Foundry.

---

## 2. Cara ia berfungsi

Foundry kekal sebagai **titik masuk perkhidmatan**. Ejen dijalankan sebagai beban kerja Kubernetes dalam
kumpulan nod khusus dan terpencil dalam kluster anda. Komponen yang dipasang oleh Foundry (sambungan AKS)
menukarkan penggunaan ejen kepada sumber Kubernetes dan menghalakan permintaan kepadanya.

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

Lima identiti memastikan tanggungjawab diasingkan. Mengetahui identiti yang mana satu dapat menjimatkan berjam-jam
nyahpepijat:

| Identiti | Tujuan |
|---|---|
| **Anda (pengendali)** | Mencipta konfigurasi pengehosan dan menggunakan ejen. Tidak digunakan oleh ejen yang sedang berjalan. |
| **Identiti terurus pengehosan** | Foundry menggunakannya untuk memasang dan mengurus komponen Foundry dalam kluster anda. |
| **Identiti terurus beban kerja** | Digunakan oleh beban kerja ejen untuk mengakses storan syot kilat sesi. |
| **Identiti kubelet AKS** | Mengesahkan nod apabila ia menarik imej ejen anda daripada Azure Container Registry. Kontena ejen tidak menarik imejnya sendiri. |
| **Identiti tika ejen** | Identiti ejen yang digunakan. Ia memerlukan akses kepada **model**. |

Sesi ejen digantung dan disambung semula dengan mengarkibkan direktori rumah setiap sesi ke
akaun storan **yang anda miliki**. Microsoft mengurus kandungannya, yang boleh diubah atau dipadamkan
tanpa notis. Anggapnya sebagai keadaan platform, bukan tempat untuk data anda sendiri.

Baca artikel seni bina [lengkap](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
untuk aliran rangkaian, TLS dalaman dan pengendalian sijil.

---

## 3. Semak had sebelum anda membina

Banyak ciri ejen dihoskan berfungsi dengan cara yang sama bagi kedua-dua pilihan pengehosan, tetapi bukan semuanya. Rancang
berdasarkan perbezaan ini (status setakat pratonton Disember 2026; sentiasa semak semula
[artikel ketersediaan ciri](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Tidak disokong dalam pratonton:**

- **Gunakan daripada kod sumber.** Pelajaran 4 `azure.yaml` menggunakan `codeConfiguration`. Pada AKS, anda
  mesti menyediakan **imej kontena** sebaliknya; sebab itulah pelajaran ini mempunyai
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Penerbitan terus ke Microsoft 365 Copilot dan Teams.
- Perintah pengiraan sesi dan port sesi yang didedahkan.
- Tadbir urus Azure Policy untuk trafik keluar, syot kilat memori semasa permulaan dan katalog kemahiran peribadi.
- Persekitaran **Microsoft Copilot**. Ia ialah masa jalan untuk ejen gesaan (lihat
  [Pelajaran 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  jadi ia tidak terpakai di sini.

**Tersedia, dengan perbezaan:**

- Sesi serentak bergantung pada **kapasiti kumpulan nod anda**, dan bukannya had tetap platform.
- Dasar trafik keluar rangkaian tersedia, kecuali pengepala yang disokong rahsia.
- Terraform berfungsi sebagai **Terraform kendiri** tetapi bukan melalui `azd`.
- Pendaftaran pihak ketiga (JFrog, Harbor) berfungsi melalui penyedia kelayakan Kubernetes yang anda
  pasang pada nod.

**Isu yang diketahui:** di Japan West, Poland Central, Switzerland West, UK West dan West Central US,
trafik daripada Foundry ke kluster anda menggunakan rangkaian **awam** walaupun menggunakan rangkaian maya tersuai
.

---

## 4. Langkah 1: Semak kluster anda

Kluster yang hampir memenuhi keperluan akan gagal lewat dan mengambil masa lama. Pratonton memerlukan tetapan khusus, jadi
semak tetapan itu dahulu. Pelajaran ini menyertakan [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), alat kecil yang
membaca output `az aks show` dan melaporkan setiap keperluan yang didokumenkan sebagai **LULUS**, **GAGAL**
atau **AMARAN**.

| Bidang | Keperluan |
|---|---|
| Kluster | AKS **Standard** (bukan Automatic), Kubernetes **1.31 atau lebih baharu**, identiti terurus (bukan prinsipal perkhidmatan) |
| Rangkaian | **Azure CNI Overlay** atau **Azure CNI Pod Subnet**, dengan **dasar rangkaian** didayakan (kubenet dan Azure CNI Node Subnet tidak memenuhi syarat) |
| Identiti | **penerbit OIDC** dan **Workload Identity** didayakan |
| Kumpulan ejen | Kumpulan **Pengguna** khusus pada **Azure Linux** dengan **`KataVmIsolation`**, sekurang-kurangnya satu nod, imej nod `AKSAzureLinux-V3katagen2-202608.14.0` atau lebih baharu, dan label `agents.ai.azure.com/sandbox-node=true` |
| Keadaan | Kluster **dan** kumpulan ejen kedua-duanya melaporkan `Succeeded` |
| Rantau | Kluster berada di **rantau yang sama** dengan akaun Foundry, dalam langganan yang sama |

Jalankannya terhadap kluster anda (dalam mod baca sahaja; alat ini hanya memanggil `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Atau jalankannya pada output yang disimpan, tanpa sebarang akses Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Beginilah rupa kluster yang mempunyai beberapa kesilapan (ini ialah contoh sintetik):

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

Kod keluar ialah `0` apabila tiada kegagalan, `1` apabila keperluan gagal dan `2` apabila kluster
tidak dapat dibaca, jadi anda boleh menggunakannya dalam saluran paip. Alat ini tidak sekali-kali mencetak ID langganan atau sumber.

> **Keputusan lulus perlu, tetapi tidak mencukupi.** Alat ini tidak menyemak rangkaian dan
> peraturan tembok api, kebenaran, kuota atau pengaktifan pratonton.

Tiada kluster yang serasi? Repositori sampel rasmi,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
menyertakan `provision_aks` skrip yang mencipta kluster (Azure CNI Overlay, OIDC, Workload Identity
dan kumpulan kotak pasir Kata). Jalankannya sekali tanpa `-Apply` untuk menyemak pelan dahulu, kemudian jalankan
prapenerbangan pada hasilnya.

---

## 5. Langkah 2: Rancang rangkaian dan kebenaran

Foundry mesti dapat mencapai kluster anda dan ejen anda mesti dapat mencapai kebergantungannya. Teliti
[peraturan rangkaian dan tembok api](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**sebelum** anda membuat peruntukan. Perkara yang paling kerap penting:

- **Masuk.** Foundry mencapai `foundry-router` perkhidmatan dalam kluster. Dengan rangkaian peribadi, benarkan TCP 443 daripada subnet terwakil Foundry
  rangkaian, benarkan TCP 443 daripada subnet terwakil Foundry (yang `/27` atau subnet yang lebih besar
  diwakilkan kepada `Microsoft.App/environments`) pengimbang beban dalamannya. Jika akaun Foundry anda
  tidak menggunakan suntikan rangkaian maya peribadi (dan berada di rantau yang diketahui mengalami isu seperti di bawah,),
  Foundry menggunakan pengimbang beban **awam** sebaliknya: benarkan TCP 443 ke IPnya daripada
  `AzureMachineLearning` tag perkhidmatan (`AzureCloud` di East US 2 dan Sweden Central), dan jangan
  letakkan proksi atau tembok api aplikasi web yang menamatkan TLS di hadapannya.
- **Keluar.** Benarkan sambungan AKS, Microsoft Container Registry, Microsoft Entra ID,
  pendaftaran anda, storan syot kilat sesi, telemetri dan titik akhir Foundry anda. Jangan gunakan
  pemeriksaan TLS pada satah kawalan AKS, Microsoft Container Registry atau log masuk Entra.
- **Menyekat titik akhir ini boleh menyebabkan penyediaan atau kemas kini sambungan tamat masa**, jadi
  yang tersekat `azd provision` selalunya menandakan masalah tembok api.

---

## 6. Langkah 3: Baca ejen dan manifest

Sampel ini sengaja dibuat ringkas supaya **pengehosan** menjadi fokus pelajaran, bukannya ejen.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ialah ejen Microsoft Agent Framework biasa yang disediakan melalui
`ResponsesHostServer`, sama seperti Pelajaran 4. Satu-satunya tambahan ialah satu alat,
`describe_runtime`, yang melaporkan fakta tentang proses yang menjawab (nama hos, versi Python
dan sama ada pemboleh ubah perkhidmatan Kubernetes tersedia). Arahan meminta model melaporkan fakta itu
hanya perkara yang dikembalikan oleh alat, jadi ejen tidak pernah *mendakwa* berjalan pada AKS tanpa bukti.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** membina imej. Imej ejen terhos mesti mendengar
pada port **8088** dan menjawab `/readiness`, seperti yang dilakukan oleh Lesson 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** ialah tempat BYO AKS muncul. Tiga bahagian penting:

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

- `agentHosting.clusterResourceId` menentukan `azd` kluster yang hendak disambungkan dengan projek Foundry.
  Tanpanya, `azd` tidak mewujudkan sambungan itu. (Jika anda mencipta sumber Foundry dalam
  portal Azure dan memilih **Kluster AKS Bersambung**, portal akan membuat sambungan dan anda
  mengalih keluar blok ini.)
- `docker` dengan `remoteBuild: true` melaksanakan **bekas**. Tiada `codeConfiguration`,
  kerana pelaksanaan sumber tidak disokong pada AKS.
- Pelaksanaan model ialah `gpt-5.1`, standard kursus ini. Sampel rasmi Microsoft menggunakan
  `gpt-oss-120b` dan menukar pustaka klien untuknya; sampel ini mengekalkan
  `FoundryChatClient` yang sama seperti bahagian lain dalam kursus.

> **Nota.** Akaun Foundry dan kluster AKS mestilah berada dalam **rantau yang sama** serta
> langganan yang sama. Tetapkan `AZURE_LOCATION` kepada rantau kluster.

---

## 7. Langkah 4: Sediakan dan laksanakan

Jalankan arahan ini daripada `lesson-8-hosted-agents-on-aks`. Arahan ini mencipta sumber berbayar. Gantikan
pemegang tempat dengan nilai anda sendiri dan **jangan sekali-kali komitkannya**; `azd` menyimpan nilai persekitaran dalam
folder yang diabaikan oleh git `.azure/` .

**1. Aktifkan pratonton dalam shell yang menjalankan `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Cipta persekitaran dan halakannya ke kluster anda:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Sediakan Foundry (akaun, projek, model dan sambungan AKS), kemudian laksanakan ejen:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Teruskan apabila JSON mengandungi `instance_identity.principal_id`. Itulah **identiti tika
ejen** daripada Langkah 2.

**4. Berikan ejen akses kepada model.** Sambungan itu tidak memberikan peranan ini untuk anda. Gunakan
prinsipal **identiti tika** ejen, bukan identiti pengehosan atau beban kerja, dan tetapkan skopnya kepada
akaun Foundry yang mengehoskan pelaksanaan model:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Semak kesediaan dan berbual dengan ejen:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Jawapan kedua sepatutnya mengandungi `ORCHID`, yang menunjukkan bahawa sesi Foundry mengekalkan
perbualan. `azd ai agent doctor` tidak menguji panggilan model, jadi seruan ialah ujian sebenar.
Penetapan peranan mungkin mengambil masa beberapa minit untuk disebarkan; jika panggilan pertama gagal dengan ralat
kebenaran, tunggu dan cuba lagi.

---

## 8. Langkah 5: Sahkan dan kendalikan

Gunakan arahan **baca sahaja** untuk melihat cara Foundry meletakkan ejen anda. Foundry mengurus sumber-sumber ini,
jadi lihat sahaja dan jangan ubah apa-apa.

Ketiga-tiga alat Kubernetes (`az aks get-credentials`, `kubelogin` serta `kubectl`) mesti menggunakan
fail **kubeconfig yang sama**. Pelajaran ini menggunakan fail khusus supaya arahan tidak dapat mengubah konteks kluster
anda yang lain, dan menetapkan `KUBECONFIG` supaya setiap alat dapat mencarinya. Pemboleh ubah persekitaran
hanya kekal untuk shell semasa, jadi jalankan semua arahan ini dalam satu sesi.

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

Dalam senarai ruang nama, cari `foundry-system` dan ruang nama projek anda. Perkhidmatan
`foundry-router` sepatutnya mempunyai IP pengimbang beban (bukan `<pending>`) dan podnya sepatutnya
berstatus `Ready`. Folder `.azure/` diabaikan oleh git, jadi kubeconfig tidak akan dimasukkan ke dalam komit.

Baca log ejen itu sendiri melalui Foundry, menggunakan ID sesi yang dicetak oleh `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Pada AKS, kebolehcerapan mempunyai dua lapisan. Foundry merekodkan **jejak seruan pada bahagian perkhidmatan** ke
sumber Application Insights yang disambungkan kepada projek anda. **Anda** bertanggungjawab terhadap kesihatan nod,
Kubernetes, rangkaian, registri dan storan, serta mana-mana pengumpul OpenTelemetry yang anda jalankan.

**Penyelesaian masalah**

| Gejala | Semakan |
|---|---|
| `azd provision` atau pemasangan sambungan tamat masa | Peraturan keluar untuk sambungan AKS dan titik akhir Microsoft Container Registry |
| `azd provision` gagal dengan ralat kebenaran | Anda memerlukan Owner, atau Contributor bersama Role Based Access Control Administrator. Jika tidak, minta pentadbir [menyediakan sumber secara manual](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Seruan gagal dengan ralat kebenaran model | Peranan itu ditetapkan kepada prinsipal **identiti tika** ejen dan skopnya ditetapkan kepada akaun **yang mengehoskan model**; tunggu sehingga perubahan disebarkan |
| Belum ada `instance_identity.principal_id` lagi | Pelaksanaan belum selesai. Tunggu, kemudian jalankan semula `azd ai agent show --output json` dan `azd ai agent doctor` |
| Foundry tidak dapat mencapai kluster | `foundry-router` mempunyai IP pengimbang beban, peraturan masuk sepadan dengannya, dan rantau itu tiada dalam senarai isu yang diketahui |
| Tetapan AKS tidak dikenali oleh `azd` | Anda menetapkan `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` dalam **shell itu, dan sambungan anda** menyokong BYO AKS `microsoft.foundry` (nota sampel rasmi menyatakan bahawa himpunan standard mungkin belum menyertakan keupayaan pratonton) (sampel rasmi menyatakan bahawa himpunan standard mungkin belum menyertakan keupayaan pratonton) |
| `kubectl` menunjukkan kluster yang salah atau meminta anda log masuk | `KUBECONFIG` menunjuk kepada fail pelajaran **dalam shell ini**. Jalankan `kubectl config current-context`, kemudian jalankan `kubelogin convert-kubeconfig -l azurecli` sekali lagi |

Lihat
[panduan penyelesaian masalah rasmi](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
untuk diagnostik yang lebih mendalam.

Untuk gerbang penilaian permintaan tarik, ujian asap dan promosi berperingkat bagi versi ejen, lihat
[Lesson 13: CI/CD untuk Ejen](../lesson-13-agent-cicd/README.md).

Untuk gerbang penilaian permintaan tarik, ujian asap dan promosi berperingkat bagi versi ejen, lihat
[Lesson 13: CI/CD untuk Ejen](../lesson-13-agent-cicd/README.md).

---

## 9. Bersihkan sumber

Nod AKS, registri, storan dan pelaksanaan model terus menelan kos sehingga anda memadamkan
semuanya. Apabila selesai, ikut proses yang diluluskan oleh organisasi anda, contohnya dengan memadamkan
kumpulan sumber yang menyimpan sumber Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Padamkan kluster AKS secara berasingan jika anda menciptanya untuk pelajaran ini, dan alih keluar
kubeconfig setempat supaya tiada kelayakan kluster yang tertinggal. Jangan padamkan sumber yang bukan milik anda.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Uji bahagian luar talian

Dari akar repositori:

```bash
python -m unittest -v tests.test_aks_hosting
```

Ujian menyemak setiap keperluan prasyarat (dan sama ada setiap satunya boleh gagal), ejaan sifat Azure CLI dan
ARM REST, laporan tidak pernah mencetak ID sumber, invarian manifes
(menyambungkan AKS, melaksanakan bekas, tiada `codeConfiguration`), serta ejen dimulakan dan menjawab
`/readiness` dalam proses. CI juga menjalankan `azd ai agent doctor --local-only` pada manifes.

---

## Latihan amali

1. **Kenal pasti kesilapan.** Simpan output daripada `az aks show` untuk kluster ujian dan jalankan semakan prasyarat.
   Betulkan setiap semakan yang gagal, atau jelaskan sebab anda tidak dapat mengubahnya pada kluster sedia ada.
2. **Pilih hos.** Untuk (a) demo hackathon, (b) bank yang polisinya mewajibkan semua pengiraan dijalankan dalam
   Kubernetes milik langganannya sendiri, dan (c) pasukan tanpa kepakaran Kubernetes, tentukan pilihan antara
   pengehosan terurus Foundry dengan kluster AKS anda sendiri, dan berikan justifikasi.
3. **Baca manifes.** Dalam `azure.yaml`, cari baris yang menentukan tempat ejen dijalankan. Apakah
   yang berlaku kepada `azure.yaml` yang sama jika anda memadamkannya?
4. **Petakan identiti.** Bagi setiap langkah (pengambilan imej, petikan sesi, panggilan model, pemasangan sambungan Foundry
   dan), namakan identiti yang melaksanakannya.
5. **Tukarkan ejen Lesson 4.** Apakah yang perlu anda ubah dalam `azure.yaml` Lesson 4
   untuk melaksanakan ejennya pada AKS, dan ciri Lesson 4 yang manakah akan hilang?

---

## Sumber

- [Ejen terhos pada kluster AKS anda sendiri (pratonton)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Panduan ringkas: Laksanakan ejen terhos pada AKS (pratonton)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Prasyarat dan keperluan AKS (pratonton)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Seni bina dan sumber (pratonton)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Ketersediaan ciri dan had (pratonton)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Konfigurasikan peraturan rangkaian dan tembok api untuk BYO-AKS (pratonton)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Sediakan sumber secara manual untuk ejen terhos pada kluster AKS anda](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Selesaikan masalah ejen terhos pada kluster AKS anda sendiri](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Sampel rasmi: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Ejen terhos dalam Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentasi Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->