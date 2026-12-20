# Ders 8: Kendi AKS Kümenizde Barındırılan Aracılar (Önizleme)

Ders [Ders 4](../lesson-4-agentdeployment/README.md) bölümünde barındırılan bir aracı dağıttınız ve Microsoft
Foundry sizin için çalıştırdı. [Ders 5](../lesson-5-hosted-agents-production/README.md) bölümünde onu nasıl yöneteceğinizi
öğrendiniz. Pek çok ekip için burada durmak doğru seçimdir.

Bazı kuruluşların bir gereksinimi daha vardır: **aracı iş yükleri, halihazırda yönettikleri
Kubernetes sınırının içinde çalışmalıdır**, kendi ağları, ilkeleri, izleme sistemleri ve
kapasite planlamalarıyla birlikte. Foundry'nin **kendi AKS kümenizde barındırılan aracı** özelliği, aynı zamanda
**kendi AKS kümenizi kullanın (BYO AKS)**, olarak da adlandırılır ve bu senaryo için tasarlanmıştır. Aracınız, size ait bir Azure
Kubernetes Service (AKS) kümesinde çalışır ve **Foundry Agent Service, aracınızı dağıttığınız, sürümlediğiniz ve çağırdığınız yer olmaya
devam eder**.

> **Önizleme.** Kendi AKS kümenizde barındırılan aracı özelliği **genel önizlemededir**. Bu özellik için
> [Microsoft Azure Önizlemeleri Ek Kullanım Koşulları](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> geçerlidir; özellikler değişebilir ve Microsoft'un kendi örneği *üretime* hazır bir
> şablon olarak tanımlanmamıştır. Ayrıca önizleme için etkinleştirilmiş bir abonelik ve bölge gerekir. AKS düğümleri, model dağıtımı, kapsayıcı kayıt defteri, depolama ve telemetri için
> Azure ücretleri uygulanır
> **Azure ücretlerine tabidir**.

> **Bu depoda doğrulananlar.** Ön kontrol aracı, örnek aracı,
> manifest ve bu dersteki testler, Azure hesabı gerektirmeyen çevrimdışı CI denetimleriyle kapsanır.
> Kapsayıcı görüntüsü yerel olarak oluşturuldu: `/readiness` HTTP 200 döndürdü ve Docker sağlık
> denetimi başarılı oldu. GitHub tarafından barındırılan iş akışı henüz çalıştırılmadı.
> Sağlama, dağıtım ve küme doğrulama adımları Microsoft Learn'i ve
> resmî örneği izliyor; ancak bu kurs bunları **uçtan uca çalıştırmadı**: bu adımlar için önizleme etkinleştirilmiş bir
> abonelik ve ücretlendirilen AKS düğümleri gerekiyor. Özellikle `gpt-5.1` ile dağıtım
> `FoundryChatClient` bu kursta tercih edilen yöntemdir; resmî örnek ise `gpt-oss-120b`kullanır. Bir özelliğe göre plan yapmadan önce güncel durumu öğrenmek için
> [özellik kullanılabilirliği makalesini](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> kontrol edin.

## Öğrenme Hedefleri

Bu dersin sonunda şunları yapabileceksiniz:

- Bir aracı **kendi AKS kümenizde** barındırmanın Foundry tarafından yönetilen barındırma yerine ne zaman tercih edileceğine karar vermek.
- Kimlerin neyi yönettiğini **açıklamak** (Foundry, siz ve Azure) ve hangi **kimliklerin** devrede olduğunu belirlemek.
- Önizlemenin tasarımınızı oluşturmadan önce etkileyebilecek **sınırlamalarını** sıralamak.
- **Çalıştırılabilir bir ön kontrol aracıyla AKS kümesini belgelenmiş gereksinimlere göre** denetlemek.
- Bir Foundry projesini kümeye bağlayan ve bir `azure.yaml` kapsayıcı **aracısı dağıtan**
  dosyayı okumak.
- Aracıyı dağıtmak, çağırmak ve izlemek; ayrıca hangi bölümleri kendiniz izlemeniz gerektiğini bilmek.

---

## Önkoşullar

1. Tamamladınız [Ders 4'ü](../lesson-4-agentdeployment/README.md) (ve barındırılan aracının ne olduğunu biliyorsunuz)
   ve [Ders 5'i](../lesson-5-hosted-agents-production/README.md).
2. BYO AKS önizlemesi için etkinleştirilmiş bir Azure aboneliği ve bölge **gereklidir**. Foundry'nin destekleyici kimlikleri ve rol atamalarını oluşturabilmesi için
   hesabınızda şu izinler bulunmalıdır: **Owner**, veya
   **Contributor** ile birlikte **Role Based Access Control Administrator**, abonelik üzerinde.
   Bunlar bir yönetici tarafından önceden de sağlanabilir; bkz.
   [kaynakları elle hazırlama](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. bir `gpt-5.1` Global Standard dağıtımı ve AKS aracı düğüm havuzu için kota.
4. Yerel araçlar: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 veya üzeri**, Python 3.13,
   `kubectl` ve Azure `kubelogin`.
5. Önizlemenin kullandığı uzantılar:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Bu dersin çevrimdışı bölümleri için (ön kontrol aracı ve testler) yalnızca kursun
depo kökündeki bağımlılıklarına ihtiyacınız var (`python -m pip install -r requirements.txt`).

---

## 1. Aracı neden kendi AKS kümenizde barındırmalısınız?

Bunu, **işlem kaynaklarının nerede bulunacağını seçmek**. olarak düşünün. Aracı kodu, Responses protokolü ve
aracıyı çağırma yönteminiz aynı kalır. Yalnızca alttaki makinelerin sahibi değişir.

| Şunu seçin... | Ne zaman |
|---|---|
| **Foundry tarafından yönetilen barındırma** (Ders 4 ve 5) | En az operasyonel iş yükünü istiyorsanız. Barındırma altyapısını Microsoft çalıştırır. Bu varsayılan seçenektir ve en fazla özelliği sunar. |
| **Kendi AKS kümeniz** (bu ders) | İlke gereği iş yüklerinin Kubernetes sınırınız içinde çalışması gerekiyorsa; AKS yönetimi, ağ, izleme ve kapasite uygulamalarınız zaten varsa veya aracı işlem kaynakları için müşteri tarafından yönetilen ağ, kimlikler, depolama ve kayıt defteri gerekiyorsa. |

Sorumluluk **paylaşılır**:

| Microsoft yönetir | Siz yönetirsiniz |
|---|---|
| Foundry Agent Service ve API'leri | AKS kümesi, düğüm havuzları, Kubernetes sürümleri ve düğüm görüntüleri |
| Kümenize yüklenen Foundry bileşenlerini dağıtma ve güncelleme | Sanal ağlar, DNS, yollar, güvenlik duvarları ve özel uç noktalar |
| Aracı düzenleme ve kimliği doğrulanmış çağrı yönlendirmesi | Yönetilen kimlikler, rol atamaları, depolama ve Azure Container Registry |
| Foundry hizmetinin durumu | Aracı kodu, kapsayıcı görüntüleri, küme kapasitesi ve kendi izleme sisteminiz |

> **Önemli nokta:** BYO AKS, **operasyonları** size devreder. Ekibinizden hiç kimse düğüm
> görüntülerini yamalamak ve düğüm havuzlarının boyutunu ayarlamak istemiyorsa Foundry tarafından yönetilen barındırmayı tercih edin.

---

## 2. Nasıl çalışır?

Foundry, **hizmetin giriş noktası**. olarak kalır. Aracı, kümenizdeki
özel, yalıtılmış bir düğüm havuzunda Kubernetes iş yükü olarak çalışır. Foundry tarafından yüklenen bileşenler (bir AKS uzantısı)
aracı dağıtımlarını Kubernetes kaynaklarına dönüştürür ve istekleri bunlara yönlendirir.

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

Beş kimlik sorumlulukları birbirinden ayrı tutar. Hangisinin hangisi olduğunu bilmek,
hata ayıklarken saatler kazandırır:

| Kimlik | Amaç |
|---|---|
| **Siz (işletici)** | Barındırma yapılandırmasını oluşturur ve aracıları dağıtır. Çalışan aracı tarafından kullanılmaz. |
| **Barındırma yönetilen kimliği** | Foundry, kümenizdeki Foundry bileşenlerini yüklemek ve yönetmek için bunu kullanır. |
| **İş yükü yönetilen kimliği** | Aracı iş yükleri tarafından oturum anlık görüntüsü depolama alanına erişmek için kullanılır. |
| **AKS kubelet kimliği** | Azure Container Registry'den aracı görüntünüzü çekerken düğümün kimliğini doğrular. Aracı kapsayıcısı kendi görüntüsünü çekmez. |
| **Aracı örneği kimliği** | Dağıtılan aracının kendi kimliği. Bu kimliğin **modelinize**. |

erişmesi gerekir. Aracı oturumları, her oturumun ana dizini bir
depolama hesabına **arşivlenerek askıya alınır ve sürdürülür; bu hesap**. size aittir. Microsoft bu hesabın içeriğini yönetir; içerik değiştirilebilir veya silinebilir
önceden haber verilmeksizin. Burayı kendi verileriniz için değil, platform durumu için kullanılan bir alan olarak değerlendirin.

Ağ akışları, dahili TLS ve sertifika işlemleri için [mimari makalesinin tamamını](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
okuyun.

---

## 3. Oluşturmadan önce sınırları kontrol edin

Barındırılan aracı özelliklerinin çoğu her iki barındırma seçeneğinde de aynı şekilde çalışır, ancak hepsi değil. Planınızı
bu farklılıklara göre (Aralık 2026 önizlemesinin durumuna göre yapın; her zaman
[özellik kullanılabilirliği makalesini](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**yeniden kontrol edin.:**

- **Önizlemede desteklenmiyor.** Ders 4'teki `azure.yaml` kaynak kodundan dağıtım `codeConfiguration`kullanılır. AKS'de
  bunun yerine bir **kapsayıcı görüntüsü** sağlamanız gerekir; bu nedenle bu derste kendine ait bir örnek
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot ve Teams'e doğrudan yayımlama.
- Oturum işlem komutları ve kullanıma açılan oturum bağlantı noktaları.
- Giden trafik için Azure Policy yönetimi, başlangıç bellek anlık görüntüleri ve özel beceri kataloğu.
- Microsoft Copilot **düzenleyicisi**. istem aracılarının çalışma zamanıdır; (bkz.
  [Ders 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  bu nedenle burada geçerli değildir.

**Farklılıklarla birlikte kullanılabilir:**

- Eşzamanlı oturum sayısı, **düğüm havuzunuzun kapasitesine**, bağlıdır; sabit bir platform sınırı yoktur.
- Gizli bilgi destekli üstbilgiler dışında, giden ağ trafiği ilkesi kullanılabilir.
- Terraform, **bağımsız** Terraform olarak çalışır, ancak `azd`.
- üçüncü taraf kayıt defterleriyle ((JFrog, Harbor)) küme kimlik bilgisi sağlayıcısı aracılığıyla çalışır; bu sağlayıcıyı
  düğümlere yüklemeniz gerekir.

**Bilinen sorun:** Japan West, Poland Central, Switzerland West, UK West ve West Central US bölgelerinde,
Foundry'den kümenize giden trafik **genel** ağı kullanır; özel bir sanal
ağ olsa bile.

---

## 4. 1. adım: Kümenizi denetleyin

Neredeyse doğru yapılandırılmış bir küme, geç aşamada ve yavaşça başarısız olur. Önizleme belirli ayarlar gerektirir; bu nedenle
önce bunları kontrol edin. Bu derste [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)adlı küçük bir araç
bulunur. Bu araç `az aks show` çıktısını okur **PASS**, **FAIL**
veya **WARN**.

| olarak her belgelenmiş gereksinimin durumunu bildirir. | Alan |
|---|---|
| Gereksinim | Küme **AKS** (Standard)(Automatic değil), Kubernetes **1.31 veya üzeri**, yönetilen kimlik ((hizmet sorumlusu değil)) |
| Ağ | **Azure CNI Overlay** veya **Azure CNI Pod Subnet**, ve **ağ ilkesi** etkin (olmalı; kubenet ve Azure CNI Node Subnet başarısız olur) |
| Kimlik | **OIDC veren** ve **Workload Identity** etkin |
| olmalı | Aracı havuzu **Azure Linux üzerinde** User **türünde özel bir havuz** olmalı ve **`KataVmIsolation`**, en az bir düğüm, düğüm görüntüsü `AKSAzureLinux-V3katagen2-202608.14.0` veya üzeri ve etiket `agents.ai.azure.com/sandbox-node=true` |
| durumu | Küme **ve** aracı havuzunun ikisi de `Succeeded` |
| Bölge | Küme, Foundry hesabıyla **aynı bölgede** ve aynı abonelikte olmalı |

Aracı kümenizde çalıştırın (salt okunur; yalnızca `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

komutunu çağırır. Ya da Azure erişimi olmadan, kaydedilmiş çıktı üzerinde çalıştırın:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Birkaç hatası olan bir küme şöyle görünür (bu, sentetik bir örnektir):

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

Çıkış kodu, `0` hiçbir başarısızlık olmadığında `1` , bir gereksinim başarısız olduğunda `2` ve küme
okunamadığında farklı olur; böylece bunu bir işlem hattında kullanabilirsiniz. Abonelik veya kaynak kimliklerini hiçbir zaman yazdırmaz.

> **Başarılı sonuç gerekli olsa da yeterli değildir.** Araç ağ ve
> güvenlik duvarı kurallarını, izinleri, kotayı veya önizlemenin etkinleştirilip etkinleştirilmediğini denetlemez.

Uyumlu bir kümeniz yok mu? Resmî örnek deposunda
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
bir `provision_aks` küme oluşturan betik ((Azure CNI Overlay, OIDC, Workload Identity
ve Kata yalıtımlı havuzu))bulunur. Önce `-Apply` olmadan çalıştırıp planı inceleyin, ardından
sonuç üzerinde ön kontrolü çalıştırın.

---

## 5. 2. adım: Ağı ve izinleri planlayın

Foundry'nin kümenize, aracılarınızın da bağımlılıklarına erişmesi gerekir. Önce
[ağ ve güvenlik duvarı kurallarını](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**sağlama işleminden** önce gözden geçirin. En sık önem taşıyan noktalar:

- **Gelen trafik.** Foundry, kümedeki `foundry-router` hizmete erişir. Özel
  ağ kullanıldığında, Foundry'ye ayrılmış alt ağdan TCP 443'e izin verin (; `/27` veya daha büyük bir alt ağı
  şuraya `Microsoft.App/environments`) ayırın: hizmetin iç yük dengeleyicisine. Foundry
  hesabı özel sanal ağ ekleme özelliğini kullanmıyorsa (ve aşağıdaki bilinen sorun bölgelerindeyse,),
  Foundry bunun yerine **genel** yük dengeleyici kullanır: ilgili IP'ye TCP 443 erişimini
  `AzureMachineLearning` hizmet etiketi (`AzureCloud` East US 2 ve Sweden Central bölgelerinde)üzerinden açın; ayrıca
  önüne TLS sonlandıran bir proxy veya web uygulaması güvenlik duvarı koymayın.
- **Giden trafik.** AKS uzantısına, Microsoft Container Registry'ye, Microsoft Entra ID'ye,
  kendi kayıt defterinize, oturum anlık görüntüsü depolama alanına, telemetriye ve Foundry uç noktalarınıza izin verin. AKS denetim düzleminde, Microsoft Container Registry'de veya Entra oturum açma işleminde
  TLS incelemesi uygulamayın.
- **Bu uç noktaların engellenmesi, sağlama veya uzantı güncellemelerinin zaman aşımına uğramasına neden olabilir;**, bu nedenle
  takılı kalan `azd provision` durumlar genellikle güvenlik duvarı sorunlarından kaynaklanır.

---

## 6. 3. adım: Aracıyı ve manifesti okuyun

Örnek, **barındırmanın** dersin konusu, aracının kendisinin değil, olması için özellikle küçük tutulmuştur.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** normal bir Microsoft Agent Framework aracısıdır ve
`ResponsesHostServer`ile sunulur; tıpkı Ders 4'teki gibi. Tek ekleme,
`describe_runtime`yanıt veren süreçle ilgili bilgileri bildiren bir araçtır: (ana makine adı, Python sürümü
ve Kubernetes hizmet değişkenlerinin mevcut olup olmadığı). Talimatlar, modele şunları bildirmesini söyler.
yalnızca aracın döndürdüğü şeyi, böylece aracı hiçbir zaman *çalıştığını iddia etmez* kanıt olmadan AKS üzerinde.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** görüntüyü oluşturur. Barındırılan aracı görüntüsü şu bağlantı noktasında dinlemelidir
bağlantı noktasında **8088** ve yanıt vermelidir `/readiness`, Lesson 4'teki gibi.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** BYO AKS'nin göründüğü yerdir. Üç bölüm önemlidir:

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

- `agentHosting.clusterResourceId` belirtir `azd` Foundry projesinin hangi kümeye bağlanacağını.
  Bu olmadan, `azd` bu bağlantıyı oluşturmaz. (Foundry kaynağını
  Azure portalında oluşturup **Connected AKS cluster**, portal bağlantıyı kurar ve siz
  bu bloğu kaldırırsınız.)
- `docker` ile `remoteBuild: true` bir **kapsayıcı**. yoktur `codeConfiguration`,
  çünkü AKS'de kaynak dağıtımı desteklenmez.
- Model dağıtımı `gpt-5.1`, kurs standardıdır. Resmî Microsoft örneği
  `gpt-oss-120b` kullanır ve bunun için istemci kitaplıklarını değiştirir; bu örnek, kursun geri kalanıyla aynı
  `FoundryChatClient` yaklaşımını sürdürür.

> **Not.** Foundry hesabı ve AKS kümesi **aynı bölgede** ve aynı
> abonelikte olmalıdır. Ayarlayın `AZURE_LOCATION` kümenin bölgesine.

---

## 7. Adım 4: Sağlama ve dağıtım

Bunları şu konumdan çalıştırın: `lesson-8-hosted-agents-on-aks`. Bunlar ücretlendirilen kaynaklar oluşturur. Şunları kendi değerlerinizle değiştirin:
yer tutucuları ve **bunları asla depoya kaydetmeyin**; `azd` ortam değerlerini şu konumda saklar:
git tarafından yok sayılan bir `.azure/` klasör.

**1. Şunu çalıştıran kabukta önizlemeyi etkinleştirin: `azd provision`:**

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

**3. Foundry'yi sağlayın (hesabı, projesi, modeli ve AKS bağlantısı), ardından aracıyı dağıtın:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON şunu içerdiğinde devam edin: `instance_identity.principal_id`. Bu, **aracı örneğinin
kimliğidir** 2. Adım'dan.

**4. Aracıya modele erişim izni verin.** Uzantı bu rolü sizin için atamaz. Şunu kullanın:
aracı **örneğinin** sorumlusu; barındırma veya iş yükü kimliğini değil. Kapsam olarak da model dağıtımını barındıran
Foundry hesabını belirtin:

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

İkinci yanıt şunu içermelidir: `ORCHID`, bu da Foundry oturumunun
konuşmayı koruduğunu gösterir. `azd ai agent doctor` model çağrılarını sınamaz; bu nedenle gerçek sınama invoke işlemidir.
Rol atamalarının yayılması birkaç dakika sürebilir; ilk çağrı bir
yetkilendirme hatasıyla başarısız olursa bekleyip yeniden deneyin.

---

## 8. Adım 5: Doğrulama ve işletim

Foundry'nin aracınızı nasıl yerleştirdiğini görmek için **salt okunur** komutları kullanın. Bu kaynakları Foundry yönetir; dolayısıyla yalnızca inceleyin, değiştirmeyin.
kaynakları yönetir; bu yüzden inceleyin ama değiştirmeyin.

Üç Kubernetes aracı (`az aks get-credentials`, `kubelogin` ve `kubectl`) tümü şunu kullanmalıdır:
aynı **kubeconfig dosyası**. Bu derste özel bir dosya kullanılır; böylece komutlar diğer küme bağlamlarınızı değiştiremez ve
ayarlanır; `KUBECONFIG` böylece her araç bu dosyayı bulabilir. Bir ortam değişkeni
yalnızca geçerli kabuk oturumu boyunca geçerlidir; bu nedenle bu komutların tümünü tek oturumda çalıştırın.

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

Ad alanları listesinde şunları arayın: `foundry-system` ve projenizin ad alanı. Şu
`foundry-router` hizmetin bir yük dengeleyici IP adresi olmalıdır (değil `<pending>`) ve pod'u
şu durumda olmalıdır: `Ready`. `.azure/` klasörü git tarafından yok sayılır; bu nedenle kubeconfig hiçbir zaman bir commit'e girmez.

Aracının kendi günlüklerini, yazdırılan oturum kimliğini kullanarak Foundry üzerinden okuyun: `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS'de gözlemlenebilirlik iki katmandan oluşur. Foundry şunları kaydeder: **hizmet tarafındaki çağrı izlerini** projenize bağlı
Application Insights kaynağına. **Şunlardan** düğüm,
Kubernetes, ağ, kayıt defteri ve depolama durumunun yanı sıra çalıştırdığınız tüm OpenTelemetry toplayıcılarının sağlığından siz sorumlusunuz.

**Sorun giderme**

| Belirti | Denetlenecekler |
|---|---|
| `azd provision` veya uzantı yüklemesi zaman aşımına uğruyor | AKS uzantısı ve Microsoft Container Registry uç noktaları için giden kurallar |
| `azd provision` izin hatasıyla başarısız oluyor | Owner veya Contributor ile birlikte Role Based Access Control Administrator rolüne ihtiyacınız var. Aksi takdirde bir yöneticiden [kaynakları el ile hazırlamasını isteyin](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Çağrı, model yetkilendirme hatasıyla başarısız oluyor | Rol şu hesaba atanmıştır: **aracı örneği** sorumlusu ve kapsamı şu hesapla sınırlandırılmıştır: **modeli barındıran hesap**; yayılmasını bekleyin |
| Henüz `instance_identity.principal_id` yok | Dağıtım henüz tamamlanmadı. Bekleyin, ardından yeniden çalıştırın: `azd ai agent show --output json` ve `azd ai agent doctor` |
| Foundry kümeye erişemiyor | `foundry-router` yük dengeleyici IP adresi olduğunu, gelen kuralın bu adresle eşleştiğini ve bölgenin bilinen sorunlar listesinde bulunmadığını doğrulayın |
| AKS ayarı şu araç tarafından tanınmıyor: `azd` | Şunu ayarladınız: `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` şu **kabukta** ve `microsoft.foundry` uzantınız BYO AKS'yi destekliyor (resmî örnek, standart paketin henüz bir önizleme özelliğini içermeyebileceğini belirtiyor) |
| `kubectl` yanlış kümeyi gösteriyor veya oturum açmanızı istiyor | `KUBECONFIG` bu derse ait dosyayı gösteriyor **bu kabukta**. Şunu çalıştırın: `kubectl config current-context`, ardından şunu çalıştırın: `kubelogin convert-kubeconfig -l azurecli` yeniden |

Daha ayrıntılı tanılama için resmî
[sorun giderme kılavuzuna](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
bakın.

Çekme isteği değerlendirme kapıları, duman testleri ve aracı sürümlerinin aşamalı olarak kullanıma alınması için bkz.
[Ders 13: Aracılar için CI/CD](../lesson-13-agent-cicd/README.md).

Çekme isteği değerlendirme kapıları, duman testleri ve aracı sürümlerinin aşamalı olarak kullanıma alınması için bkz.
[Ders 13: Aracılar için CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. Temizleme

AKS düğümleri, kayıt defteri, depolama ve model dağıtımı, siz silene kadar maliyet oluşturmaya devam eder
bunları. İşiniz bittiğinde kuruluşunuzun onaylı sürecini izleyin; örneğin Foundry kaynaklarını barındıran
kaynak grubunu silin:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Bu ders için oluşturduysanız AKS kümesini ayrıca silin ve yerel
kubeconfig dosyasını kaldırarak geride hiçbir küme kimlik bilgisi bırakmayın. Sahibi olmadığınız kaynakları silmeyin.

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

Testler, önkoşulların her birini (ve her birinin başarısız olabileceğini)denetler; ayrıca hem Azure CLI hem de
ARM REST özellik adlarını, raporun kaynak kimliklerini hiçbir zaman yazdırmadığını ve manifest değişmezlerini denetler.
(AKS'ye bağlanma, bir kapsayıcı dağıtma, `codeConfiguration`)yok ve aracının başlatılıp yanıt verdiğini
`/readiness` işlem içinde. CI ayrıca `azd ai agent doctor --local-only` manifest üzerinde çalışır.

---

## Uygulamalı alıştırmalar

1. **Hatayı bulun.** Şunun çıktısını kaydedin: `az aks show` bir test kümesi için ve ön denetimi çalıştırın.
   Başarısız olan her denetimi düzeltin veya mevcut bir kümede neden değiştiremeyeceğinizi açıklayın.
2. **Bir barındırma seçeneği belirleyin.** Şunlar için: (a)) bir hackathon demosu, (b)) tüm işlemlerin kendi Kubernetes'inde çalışmasını zorunlu kılan bir bankanın ilkesi
   kendi aboneliği içindeki küme ve (c)) Kubernetes uzmanlığı olmayan bir ekip;
   Foundry tarafından yönetilen barındırma ile kendi AKS kümeniz arasında seçim yapıp gerekçelendirin.
3. **Manifesti okuyun.** Şurada `azure.yaml`, aracının nerede çalışacağına karar veren satırı bulun. Aynı
   öğesine `azure.yaml` onu silerseniz ne olur?
4. **Kimlikleri eşleştirin.** Her adım için (görüntü çekme, oturum anlık görüntüsü, model çağrısı, Foundry uzantısını yükleme
   işlemini)gerçekleştiren kimliği belirtin.
5. **Lesson 4'teki bir aracıyı dönüştürün.** Lesson 4'ün `azure.yaml` dosyasında AKS'ye dağıtmak için neyi değiştirmeniz gerekir?
   aracısını AKS üzerinde ve Lesson 4'ün hangi özelliklerini kaybedersiniz?

---

## Kaynaklar

- [Kendi AKS kümenizde barındırılan aracı (önizleme)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Hızlı başlangıç: AKS'ye barındırılan bir aracı dağıtma (önizleme)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Önkoşullar ve AKS gereksinimleri (önizleme)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Mimari ve kaynaklar (önizleme)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Özelliklerin kullanılabilirliği ve sınırlamalar (önizleme)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS için ağ ve güvenlik duvarı kurallarını yapılandırma (önizleme)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Kendi AKS kümenizde barındırılan aracılar için kaynakları el ile hazırlama](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Kendi AKS kümenizde barındırılan aracıların sorunlarını giderme](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Resmî örnek: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service'teki barındırılan aracılar](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service belgeleri](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->