# Ders 8: Kendi AKS Kümenizde Barındırılan Aracılar (Önizleme)

Ders [Ders 4'te](../lesson-4-agentdeployment/README.md) barındırılan bir aracı dağıttınız ve Microsoft
Foundry bunu sizin için çalıştırdı. Ders [Ders 5'te](../lesson-5-hosted-agents-production/README.md) onu nasıl yöneteceğinizi
öğrendiniz. Pek çok ekip için burada durmak doğru seçimdir.

Bazı kuruluşların bir gereksinimi daha vardır: **aracı iş yükleri, hâlihazırda yönettikleri
Kubernetes sınırının içinde çalışmalıdır**, kendi ağları, ilkeleri, izleme sistemleri ve
kapasite planlamalarıyla. Foundry'nin **kendi AKS kümenizde barındırılan aracı** özelliği, diğer adıyla
**kendi AKS kümeni getir (BYO AKS)**, bu ihtiyaç için geliştirilmiştir. Aracınız, size ait bir Azure
Kubernetes Service (AKS) kümesinde çalışır ve **Foundry Agent Service, aracı
dağıttığınız, sürümünü yönettiğiniz ve çağırdığınız yer olmaya devam eder**.

> **Önizleme.** Kendi AKS kümenizde barındırılan aracı özelliği **genel önizlemededir**. Microsoft Azure Önizlemeleri için
> [Ek Kullanım Koşulları](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> geçerlidir; özellikler değişebilir ve Microsoft'un kendi örneği *olmayan* bir
> üretime hazır şablon olarak tanımlanmaktadır. Ayrıca önizleme için etkinleştirilmiş bir abonelik ve bölge gerekir. AKS düğümleri, model dağıtımı, kapsayıcı kayıt defteri, depolama ve telemetri için Azure
> ücretleri alınır
> **Azure ücretlerine tabidir**.

> **Bu depoda doğrulananlar.** Ön kontrol aracı, örnek aracı,
> manifest ve bu dersteki testler, Azure hesabı gerektirmeyen çevrimdışı CI kontrolleriyle kapsanmaktadır.
> Kapsayıcı görüntüsü yerel olarak oluşturuldu: `/readiness` HTTP 200 döndürdü ve Docker sağlık
> kontrolü başarılı oldu. GitHub tarafından barındırılan iş akışı henüz çalıştırılmadı.
> Hazırlama, dağıtım ve küme doğrulama adımları Microsoft Learn'i ve
> resmî örneği izliyor ancak bu kurs bunları **baştan sona çalıştırmadı**: bunlar, önizleme için etkinleştirilmiş bir
> abonelik ve ücretlendirilen AKS düğümleri gerektirir. Özellikle, `gpt-5.1` ile yapılan dağıtım
> `FoundryChatClient` bu kursta tercih edilen yöntemdir; resmî örnek ise `gpt-oss-120b`kullanır. Bir özelliği temel alarak plan yapmadan önce güncel durumu
> [özellik kullanılabilirliği makalesinden](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> kontrol edin.

## Öğrenme Hedefleri

Bu dersin sonunda şunları yapabileceksiniz:

- Bir aracıyı ne zaman **kendi AKS kümenizde** barındıracağınıza, ne zaman Foundry tarafından yönetilen barındırmayı kullanacağınıza karar vermek.
- Açıklamak: **kim neyi işletir** (Foundry, siz ve Azure) ve hangi **kimliklerin** işin içinde olduğunu.
- Derlemeden önce tasarımınızı etkileyen önizleme **sınırlamalarını** listelemek.
- **Çalıştırılabilir bir ön kontrol aracıyla AKS kümesinin belgelenmiş gereksinimleri** karşılayıp karşılamadığını denetlemek.
- Bir Foundry projesini kümeye bağlayan ve bir `azure.yaml` kapsayıcı **aracısı dağıtan**
  manifesti okumak.
- Aracıyı dağıtmak, çağırmak ve izlemek; hangi bölümleri kendiniz izlemeniz gerektiğini bilmek.

---

## Ön Koşullar

1. Tamamlanmış [Ders 4'ü](../lesson-4-agentdeployment/README.md) (tamamladıysanız, barındırılan aracının ne olduğunu biliyorsunuzdur)
   ve [Ders 5'i](../lesson-5-hosted-agents-production/README.md).
2. BYO AKS önizlemesi için etkinleştirilmiş bir Azure aboneliğiniz ve bölgeniz olmalıdır **BYO AKS önizlemesi için etkinleştirilmiş**. Foundry'nin destekleyici kimlikleri ve rol atamalarını oluşturabilmesi için hesabınızda
   izinleri bulunmalıdır: **Sahip**, veya
   **Katkıda Bulunan** ile birlikte **Rol Tabanlı Erişim Denetimi Yöneticisi**, abonelik üzerinde.
   Bir yönetici bunları önceden sağlayabilir; bkz.
   [kaynakları el ile hazırlama](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Global Standard dağıtımı ve AKS aracı düğüm havuzu için kota. `gpt-5.1` Yerel araçlar: Azure CLI,
4. Azure Developer CLI **1.27.1 veya üzeri (`azd`) Python 3.13,**, ve Azure
   `kubectl` Önizlemenin kullandığı uzantılar: `kubelogin`.
5. Bu dersin çevrimdışı bölümleri için

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

ön kontrol aracı ve testler (yalnızca kursun) deposunun kök dizinindeki
bağımlılıklarına ihtiyacınız var (`python -m pip install -r requirements.txt`).

---

## 1. Aracı neden kendi AKS kümenizde barındırmalısınız?

Bunu, **işlemin nerede yürütüleceğini**. seçmek olarak düşünün. Aracı kodu, Responses protokolü ve
aracıyı çağırma biçiminiz aynı kalır. Yalnızca altyapıdaki makinelerin sahibi değişir.

| Seçenek... | Ne zaman |
|---|---|
| **Foundry tarafından yönetilen barındırma** (Ders 4 ve 5) | En az operasyonel iş yükünü istiyorsanız. Barındırma altyapısını Microsoft işletir. Bu varsayılan seçenektir ve en çok özelliği sunar. |
| **Kendi AKS kümeniz** (bu ders) | İlke gereği iş yüklerinin Kubernetes sınırınız içinde çalışması gerekiyorsa; hâlihazırda AKS yönetimi, ağ, izleme ve kapasite uygulamalarınız varsa ya da aracı işlem kaynakları için müşteri tarafından yönetilen ağ, kimlikler, depolama ve kayıt defteri gerekiyorsa. |

Sorumluluk **paylaşılır**:

| Microsoft yönetir | Siz yönetirsiniz |
|---|---|
| Foundry Agent Service ve API'leri | AKS kümesi, düğüm havuzları, Kubernetes sürümleri ve düğüm görüntüleri |
| Kümenize yüklenen Foundry bileşenlerini dağıtma ve güncelleme | Sanal ağlar, DNS, yollar, güvenlik duvarları ve özel uç noktalar |
| Aracı düzenlemesi ve kimliği doğrulanmış çağrı yönlendirmesi | Yönetilen kimlikler, rol atamaları, depolama ve Azure Container Registry |
| Foundry hizmetinin durumu | Aracı kodu, kapsayıcı görüntüleri, küme kapasitesi ve kendi izleme sistemleriniz |

> **Önemli nokta:** BYO AKS, **işletim sorumluluğunu** size devreder. Ekibinizde hiç kimse düğüm görüntülerini
> yamalamak ve düğüm havuzlarının boyutunu ayarlamak istemiyorsa Foundry tarafından yönetilen barındırmayı kullanın.

---

## 2. Nasıl çalışır?

Foundry, **hizmetin giriş noktası**. olarak kalır. Aracı, kümenizdeki
özel, yalıtılmış bir düğüm havuzunda Kubernetes iş yükü olarak çalışır. Foundry tarafından yüklenen bileşenler (bir AKS uzantısı)
aracı dağıtımlarını Kubernetes kaynaklarına dönüştürür ve istekleri bu kaynaklara yönlendirir.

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

Beş kimlik, sorumlulukları birbirinden ayrı tutar. Hangisinin hangisi olduğunu bilmek, saatlerce sürebilecek
hata ayıklama işinden kurtarır:

| Kimlik | Amaç |
|---|---|
| **Siz (işletici)** | Barındırma yapılandırmasını oluşturur ve aracıları dağıtır. Çalışan aracı tarafından kullanılmaz. |
| **Barındırma yönetilen kimliği** | Foundry, kümenizdeki Foundry bileşenlerini yüklemek ve yönetmek için bu kimliği kullanır. |
| **İş yükü yönetilen kimliği** | Aracı iş yükleri tarafından oturum anlık görüntüsü depolama alanına erişmek için kullanılır. |
| **AKS kubelet kimliği** | Düğüm, aracı görüntünüzü Azure Container Registry'den çekerken kimliğini doğrular. Aracı kapsayıcısı kendi görüntüsünü çekmez. |
| **Aracı örneği kimliği** | Dağıtılan aracının kendi kimliği. Bu kimliğin **modelinize**. |

erişmesi gerekir. Aracı oturumları, her oturumun ana dizini bir
depolama hesabına **arşivlenerek askıya alınır ve sürdürülür; bu hesap size aittir**. Microsoft bu hesabın içeriğini yönetir; içerik değiştirilebilir veya silinebilir
bildirim yapılmaksızın. Burayı kendi verileriniz için değil, platform durumu için kullanın.

Ağ akışları, dahili TLS ve sertifika yönetimi hakkında bilgi için tam [mimari makalesini](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
okuyun.

---

## 3. Derlemeden önce sınırları kontrol edin

Barındırılan aracı özelliklerinin çoğu her iki barındırma seçeneğinde de aynı şekilde çalışır, ancak hepsi değil. Şu
farkları (planlarınıza dahil edin. Durum Aralık 2026 önizlemesi itibarıyladır; her zaman
[özellik kullanılabilirliği makalesini](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**yeniden kontrol edin.:**

- **Önizlemede desteklenmiyor.** Ders 4'teki `azure.yaml` özelliği `codeConfiguration`kullanır. AKS'de
  bunun yerine bir **kapsayıcı görüntüsü** sağlamanız gerekir; bu nedenle bu dersin kendine ait bir görüntüsü vardır
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot ve Teams'e doğrudan yayımlama.
- Oturum işlem komutları ve kullanıma açılan oturum bağlantı noktaları.
- Çıkış trafiği için Azure Policy yönetimi, başlangıç bellek anlık görüntüleri ve özel beceri kataloğu.
- Microsoft Copilot **harness'i**. istem aracılarının çalışma zamanıdır (bkz.
  [Ders 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ; bu nedenle burada geçerli değildir.

**Kullanılabilir, ancak farklılıklar vardır:**

- Eşzamanlı oturum sayısı **düğüm havuzunuzun kapasitesine**, bağlıdır; sabit bir platform sınırı yoktur.
- Gizli anahtarla desteklenen başlıklar hariç, ağ çıkış ilkesi kullanılabilir.
- Terraform, **bağımsız** Terraform olarak çalışır; ancak `azd`.
- üçüncü taraf kayıt defterleri ((JFrog, Harbor)) düğümlere
  yüklediğiniz bir Kubernetes kimlik bilgisi sağlayıcısı aracılığıyla çalışır.

**Bilinen sorun:** Japan West, Poland Central, Switzerland West, UK West ve West Central US bölgelerinde
Foundry'den kümenize giden trafik, özel bir sanal **ağ** kullanılsa bile
genel ağ üzerinden gider.

---

## 4. Adım 1: Kümenizi denetleyin

Neredeyse doğru yapılandırılmış bir küme, geç aşamada ve yavaşça başarısız olur. Önizleme belirli ayarlar gerektirdiğinden
önce bunları denetleyin. Bu derste [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)küçük bir araç olan
çıktısını okuyan `az aks show` ve belgelenmiş her gereksinimi şu şekilde raporlayan **GEÇTİ**, **KALDI**
veya **UYARI**.

| Alan | Gereksinim |
|---|---|
| Küme | AKS **Standard** (olmalı, Automatic olmamalı); Kubernetes **1.31 veya üzeri**, yönetilen kimlik (olmalı, hizmet sorumlusu olmamalı) |
| Ağ | **Azure CNI Overlay** veya **Azure CNI Pod Subnet**, kullanılmalı ve **ağ ilkesi** etkin olmalı (kubenet ve Azure CNI Node Subnet başarısız olur) |
| Kimlik | **OIDC veren** ve **İş Yükü Kimliği** etkin olmalı |
| Aracı havuzu | Azure Linux üzerinde **Kullanıcı** havuzu ayrılmış olmalı; **en az bir düğüm, düğüm görüntüsü** ve **`KataVmIsolation`**, veya üzeri ve etiket bulunmalı `AKSAzureLinux-V3katagen2-202608.14.0` veya üzeri olmalı ve etiket `agents.ai.azure.com/sandbox-node=true` |
| Durum | hem küme **hem de** aracı havuzu durumu `Succeeded` |
| Bölge | Küme, Foundry hesabıyla **aynı bölgede** ve aynı abonelikte olmalı |

Aracı kümenizde çalıştırın (salt okunurdur; yalnızca `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

veya Azure'a hiç erişmeden kaydedilmiş çıktı üzerinde çalıştırın:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Birkaç hatası olan bir kümenin görünümü şöyledir (bu sentetik bir örnektir):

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

Başarısız gereksinim yoksa çıkış kodu `0` olur; `1` bir gereksinim başarısızsa `2` olur; küme
okunamıyorsa ise farklı bir kod döner; böylece aracı bir işlem hattında kullanabilirsiniz. Abonelik veya kaynak kimliklerini hiçbir zaman yazdırmaz.

> **Başarılı sonuç gereklidir, ancak yeterli değildir.** Araç, ağ ve
> güvenlik duvarı kurallarını, izinleri, kotayı veya önizlemenin etkinleştirilmiş olup olmadığını denetlemez.

Uyumlu bir kümeniz yok mu? Resmî örnek deposunda
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
küme oluşturan bir `provision_aks` betik bulunur (Azure CNI Overlay, OIDC, İş Yükü Kimliği
ve Kata yalıtım havuzu)bulunur. Önce planı gözden geçirmek için `-Apply` olmadan bir kez çalıştırın, ardından
sonuç üzerinde ön kontrolü çalıştırın.

---

## 5. Adım 2: Ağ ve izinleri planlayın

Foundry'nin kümenize, aracılarınızın da bağımlılıklarına erişmesi gerekir. Şu
[ağ ve güvenlik duvarı kurallarını](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**sağlama yapmadan** önce inceleyin. En sık önem taşıyan noktalar:

- **Gelen trafik.** Foundry, kümedeki `foundry-router` hizmete erişir. Özel
  ağ kullanılıyorsa, Foundry tarafından devredilen alt ağdan TCP 443'e izin verin; (bu `/27` veya daha büyük bir alt ağ
  olmalıdır ve `Microsoft.App/environments`) iç yük dengeleyicisine devredilmelidir. Foundry
  hesabınızda özel sanal ağ ekleme kullanılmıyorsa (ve aşağıdaki bilinen sorunlu bölgelerde bulunuyorsanız),
  Foundry bunun yerine bir **genel** yük dengeleyici kullanır: TCP 443'e, IP adresine
  `AzureMachineLearning` hizmet etiketi üzerinden (`AzureCloud` East US 2 ve Sweden Central bölgelerinde izin verin)ve
  önüne TLS'yi sonlandıran bir proxy veya web uygulaması güvenlik duvarı koymayın.
- **Giden trafik.** AKS uzantısına, Microsoft Container Registry'ye, Microsoft Entra ID'ye,
  kendi kayıt defterinize, oturum anlık görüntüsü depolama alanına, telemetriye ve Foundry uç noktalarınıza izin verin. AKS denetim düzleminde, Microsoft Container Registry'de veya Entra oturum açma işleminde
  TLS denetimi uygulamayın.
- **Bu uç noktaların engellenmesi, hazırlama veya uzantı güncellemelerinin zaman aşımına uğramasına neden olabilir;**, bu nedenle
  takılı kalan `azd provision` durum çoğunlukla bir güvenlik duvarı sorunudur.

---

## 6. Adım 3: Aracıyı ve manifesti inceleyin

Örnek, **barındırmanın** dersin konusu olmasını, aracının değil, sağlamak için özellikle küçük tutulmuştur.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** Ders 4'teki gibi,
`ResponsesHostServer`tarafından sunulan normal bir Microsoft Agent Framework aracısıdır. Tek ekleme,
`describe_runtime`aracının yanıt verdiği süreç hakkındaki bilgileri bildiren bir araç olan (ana bilgisayar adı, Python sürümü
ve Kubernetes hizmet değişkenlerinin mevcut olup olmadığıdır). Talimatlar, modele bunları bildirmesini söyler
yalnızca aracın döndürdüklerini kullanır; böylece aracı asla *iddia etmez* kanıt olmadan AKS üzerinde çalıştırdığını.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** görüntüyü oluşturur. Barındırılan aracı görüntüsü şu bağlantı noktasını dinlemeli
bağlantı noktasında **8088** 8088 `/readiness`ve Lesson 4'teki gibi yanıt vermelidir.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** BYO AKS'nin devreye girdiği yerdir. Üç bölüm önemlidir:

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

- `agentHosting.clusterResourceId` şunu belirtir `azd` Foundry projesinin hangi kümeye bağlanacağını.
  Aksi takdirde, `azd` bu bağlantıyı oluşturmaz. (Foundry kaynağını şu konumda oluşturursanız
  Azure portalında ve **Bağlı AKS kümesi**, portal bağlantıyı kurar ve siz
  bu bloğu kaldırırsınız.)
- `docker` ile `remoteBuild: true` bir **kapsayıcı**. dağıtır. Çünkü `codeConfiguration`,
  kaynak kod dağıtımı AKS'de desteklenmiyor.
- Model dağıtımı `gpt-5.1`kurs standardıdır. Resmî Microsoft örneği
  `gpt-oss-120b` kullanır ve bunun için istemci kitaplıklarını değiştirir; bu örnek aynı
  `FoundryChatClient` değerini kursun geri kalanında olduğu gibi kullanır.

> **Not.** Foundry hesabı ve AKS kümesi **aynı bölgede** ve aynı
> abonelikte olmalıdır. Şunu `AZURE_LOCATION` kümenin bölgesine ayarlayın.

---

## 7. Adım 4: Kaynakları sağlama ve dağıtma

Bunları şuradan çalıştırın: `lesson-8-hosted-agents-on-aks`. Ücretli kaynaklar oluştururlar. Şunları kendi değerlerinizle değiştirin:
yer tutucuları kendi değerlerinizle değiştirin ve **bunları asla depoya göndermeyin**; `azd` ortam değerlerini şurada saklar:
git tarafından yok sayılan bir `.azure/` klasör.

**1. Çalıştırma kabuğunda önizlemeyi etkinleştirin `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Bir ortam oluşturun ve onu kümenize yönlendirin:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundry'yi sağlayın (hesap, proje, model ve AKS bağlantısı)ardından aracıyı dağıtın:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON şunu içerdiğinde devam edin: `instance_identity.principal_id`. Bu, **aracı örneği
kimliğidir** 2. adımdan.

**4. Aracıya modele erişim izni verin.** Uzantı bu rolü sizin için atamaz. Şunu kullanın:
şu **aracı örneğinin** sorumlusu; barındırma veya iş yükü kimliğini değil. Ayrıca rolü, model dağıtımını barındıran
Foundry hesabıyla sınırlayın:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Hazır olma durumunu denetleyin ve aracıyla konuşun:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

İkinci yanıt şunu içermelidir: `ORCHID`. Bu, Foundry oturumunun
konuşmayı koruduğunu gösterir. `azd ai agent doctor` model çağrılarını sınamaz; bu nedenle gerçek sınama çağrıyı gerçekleştirmektir.
Rol atamalarının yayılması birkaç dakika sürebilir; ilk çağrı bir
yetkilendirme hatasıyla başarısız olursa bekleyip yeniden deneyin.

---

## 8. Adım 5: Doğrulama ve işletim

kullanarak **salt okunur** komutlarla Foundry'nin aracınızı nasıl yerleştirdiğini görün. Foundry bu
kaynakları yönetir; bu yüzden değişiklik yapmadan inceleyin.

Üç Kubernetes aracı (`az aks get-credentials`, `kubelogin` ve `kubectl`) hepsi aynı
dosyayı kullanmalıdır: **kubeconfig dosyası**. Bu derste, komutların diğer küme bağlamlarınızı değiştirememesi için özel bir dosya kullanılır; ayrıca
ayarlanır `KUBECONFIG` böylece her araç dosyayı bulabilir. Bir ortam değişkeni
yalnızca geçerli kabuk oturumu boyunca geçerlidir; bu nedenle tüm bu komutları aynı oturumda çalıştırın.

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

Ad alanı listesinde şunları arayın: `foundry-system` ve projenizin ad alanını. Şu
`foundry-router` hizmetin yük dengeleyici IP adresi olmalıdır (değil `<pending>`) ve pod'u
durumunda olmalıdır `Ready`. `.azure/` klasörü git tarafından yok sayılır; bu nedenle kubeconfig hiçbir zaman bir commit'e eklenmez.

Foundry üzerinden aracının kendi günlüklerini, yazdırılan oturum kimliğini kullanarak okuyun: `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS'de gözlemlenebilirlik iki katmandan oluşur. Foundry şunları kaydeder: **hizmet tarafındaki çağrı izlerini** projenize bağlı
Application Insights kaynağına. **Şunlardan** düğüm,
Kubernetes, ağ, kayıt defteri ve depolama durumu ile çalıştırdığınız tüm OpenTelemetry toplayıcılarından siz sorumlusunuz.

**Sorun giderme**

| Belirti | Denetlenecekler |
|---|---|
| `azd provision` veya uzantı yüklemesi zaman aşımına uğruyor | AKS uzantısı ve Microsoft Container Registry uç noktaları için giden trafik kuralları |
| `azd provision` izin hatasıyla başarısız oluyor | Sahip rolüne veya Katkıda Bulunan rolüyle birlikte Rol Tabanlı Erişim Denetimi Yöneticisi rolüne ihtiyacınız var. Aksi durumda bir yöneticiden [kaynakları el ile hazırlamasını isteyin](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Çağrı, model yetkilendirme hatasıyla başarısız oluyor | Rol şu öğeye atanmalıdır: **aracı örneği** sorumlusu ve şu kapsamla sınırlandırılmalıdır: **modeli barındıran hesap**; yayılmasını bekleyin |
| Henüz `instance_identity.principal_id` yok | Dağıtım tamamlanmadı. Bekleyin, sonra yeniden çalıştırın: `azd ai agent show --output json` ve `azd ai agent doctor` |
| Foundry kümeye erişemiyor | `foundry-router` yük dengeleyici IP adresine sahip olduğunu, gelen kuralın bu adresle eşleştiğini ve bölgenin bilinen sorunlar listesinde olmadığını doğrulayın |
| AKS ayarı tarafından tanınmıyor `azd` | şunu ayarladınız: `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` bu **kabukta ve** uzantınız `microsoft.foundry` BYO AKS'yi destekliyor (resmî örnek, standart paketin henüz bir önizleme özelliğini içermeyebileceğini belirtiyor) |
| `kubectl` yanlış kümeyi gösteriyor veya oturum açmanızı istiyor | `KUBECONFIG` bu derse ait dosyayı gösteriyor **bu kabukta**. çalıştırın `kubectl config current-context`, ardından çalıştırın `kubelogin convert-kubeconfig -l azurecli` yeniden |

Ayrıntılı tanılama için resmî
[sorun giderme kılavuzuna](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
bakın.

Çekme isteği değerlendirme kapıları, duman testleri ve aracı sürümlerinin aşamalı olarak yükseltilmesi hakkında bilgi için bkz.
[Ders 13: Aracılar için CI/CD](../lesson-13-agent-cicd/README.md).

Çekme isteği değerlendirme kapıları, duman testleri ve aracı sürümlerinin aşamalı olarak yükseltilmesi hakkında bilgi için bkz.
[Ders 13: Aracılar için CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. Temizleme

AKS düğümleri, kayıt defteri, depolama ve model dağıtımı, siz silene kadar ücret oluşturmaya devam eder
bunları. İşiniz bittiğinde kuruluşunuzun onaylı sürecini izleyin; örneğin Foundry kaynaklarını içeren
kaynak grubunu silin:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Bu ders için oluşturduysanız AKS kümesini ayrıca silin ve yerel
kubeconfig dosyasını kaldırarak hiçbir küme kimlik bilgisinin geride kalmamasını sağlayın. Sahibi olmadığınız kaynakları silmeyin.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Çevrimdışı bölümleri sınayın

Depo kök dizininden:

```bash
python -m unittest -v tests.test_aks_hosting
```

Testler, ön koşulların her birini (ve her birinin başarısız olabileceğini)denetler; ayrıca hem Azure CLI hem de
ARM REST özellik adlarının doğruluğunu, raporun kaynak kimliklerini hiçbir zaman yazdırmadığını ve bildirim değişmezlerini denetler
(AKS'ye bağlanma, kapsayıcı dağıtma, `codeConfiguration`)olmaması ve aracının başlatılıp yanıt vermesini de denetler
`/readiness` işlem içinde. CI ayrıca `azd ai agent doctor --local-only` bildirim üzerinde çalıştırır.

---

## Uygulamalı alıştırmalar

1. **Hatayı bulun.** Şunun çıktısını kaydedin: `az aks show` bir test kümesi için ve ön denetimi çalıştırın.
   Başarısız olan her denetimi düzeltin veya mevcut bir kümede neden değişiklik yapamayacağınızı açıklayın.
2. **Bir barındırma seçeneği belirleyin.** Şu durumlar için: (a) bir hackathon demosu, (b) tüm işlem kaynaklarının kendi bünyesindeki
   aboneliğin Kubernetes'i içinde olmasını gerektiren bir bankanın politikası ve (c) Kubernetes uzmanlığı olmayan bir ekip;
   Foundry tarafından yönetilen barındırma ile kendi AKS kümeniz arasında seçim yapıp gerekçelendirin.
3. **Bildirimi okuyun.** şurada `azure.yaml`aracının nerede çalışacağına karar veren satırı bulun. Aynı
   öğesini silerseniz ne `azure.yaml` olur?
4. **Kimlikleri eşleştirin.** Her adım için (görüntüyü çekme, oturum anlık görüntüsü alma, model çağrısı yapma,
   Foundry uzantısını yükleme)işlemlerini gerçekleştiren kimliği belirtin.
5. **Ders 4 aracısını dönüştürün.** Ders 4'teki `azure.yaml` öğesini değiştirerek aracısını
   AKS'ye dağıtmak için ne yapmanız gerekir ve Ders 4'teki hangi özellikleri kaybedersiniz?

---

## Kaynaklar

- [Kendi AKS kümenizde barındırılan aracı (önizleme)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Hızlı başlangıç: Barındırılan bir aracıyı AKS'ye dağıtma (önizleme)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Ön koşullar ve AKS gereksinimleri (önizleme)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Mimari ve kaynaklar (önizleme)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Özellik kullanılabilirliği ve sınırlamalar (önizleme)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS için ağ ve güvenlik duvarı kurallarını yapılandırma (önizleme)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Kendi AKS kümenizde barındırılan aracılar için kaynakları el ile hazırlama](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Kendi AKS kümenizde barındırılan aracıların sorunlarını giderme](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Resmî örnek: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service'te barındırılan aracılar](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service belgeleri](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->