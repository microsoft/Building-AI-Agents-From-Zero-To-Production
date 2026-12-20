# Ders 5&#58; Üretim Ortamında Barındırılan Ajanlar — Depolama, Bellek ve Yönetişim

Ders [Ders 4](../lesson-4-agentdeployment/README.md) &#39;te Geliştirici Oryantasyonu
ajanını bir **Microsoft Foundry Barındırılan Ajanı** olarak dağıttınız ve önüne bir ChatKit ön yüzü koydunuz&#46; Bu
ders şu soruyu yanıtladı&#58; *"bir ajanı nasıl kullanıma sunarım?"*. Bu derste sıradaki sorular yanıtlanıyor&#58;
bir kurumsal ortamda&#58; **Ajanımın verileri nerede depolanıyor? Bunları kim denetliyor? Uyumluluk,
ağ iletişimi ve yönetişim gereksinimlerini nasıl karşılarım?**

Bu dersteki en önemli fikir, **Barındırılan Ajan** ile
**Yetenek Barındırıcısı** arasındaki farktır — kolayca karıştırılabilen ancak tamamen farklı
sorunları çözen iki kavram&#46;

## Öğrenme Hedefleri

Bu dersin sonunda şunları yapabileceksiniz&#58;

- Bir **Barındırılan Ajanın** size ne sağladığını (Microsoft tarafından yönetilen yürütme) ve ne **sağlamadığını**.
- Orkestrasyonun kime ait olacağını seçin&#58; bir istem ajanı, Microsoft Copilot düzenleyicisi **(önizlemesi)** Foundry&#39;de
  ya da barındırılan ajan kodunuz&#46;
- Bir **Yetenek Barındırıcısının** ne olduğunu ve tam olarak ne zaman gerektiğini açıklayın&#46;
- Şunlar arasında seçim yapın&#58; **temel ajan kurulumu** (Microsoft tarafından yönetilen depolama) ve **standart ajan kurulumu**
  (kendi Azure kaynaklarınızı kullanma).
- Nasıl **konuşma geçmişinin, dosya yüklemelerinin ve vektör depolarının** kalıcı hâle getirildiğini ve bunların nasıl
  kendi Azure Cosmos DB, Azure Storage ve Azure AI Search kaynaklarınıza yönlendirileceğini anlayın&#46;
- Veri egemenliği, özel ağ iletişimi ve **Barındırılan MCP aracı onayı**.

---

## Önkoşullar

1. Tamamlanmış [Ders 4](../lesson-4-agentdeployment/README.md) — barındırılan bir ajan dağıttınız&#46;
2. Bir **Microsoft Foundry** projesi ve kaynak oluşturma iznine sahip bir Azure hesabı
   (Cosmos DB, Storage, Azure AI Search) ve abonelikte roller atama izni/kaynak grubu&#46;
3. **Azure CLI** ile kimlik doğrulaması yapılmış&#58; `az login` (ve `az account set --subscription <id>` birden fazla aboneliğiniz
   varsa).
4. İsteğe bağlı kaynak sağlama yordamını izlerseniz, **Bicep ile Azure CLI** ve seçilen model, SKU ve bölge için
   kota gerekir&#46; Bu ders için Python paketi yüklemeniz gerekmez&#46;

> Bu ders çoğunlukla kavramsal konulara ve denetim düzlemine odaklanır&#46; Hiçbir şey
> sağlamadan baştan sona okuyabilir, ardından hazır olduğunuzda uygulamalı alıştırmaları kullanarak
> standart kurulumu yapabilirsiniz&#46;

---

## 1&#46; Barındırılan Ajanlar&#58; Foundry sizin için neleri yönetir

Bir **Barındırılan Ajan,** yürütme ortamı *tamamen Microsoft tarafından yönetilen* bir ajandır&#46;
Foundry Agent Service&#46; Ders 4&#39;te yaptığınız gibi bir barındırılan ajan dağıttığınızda, (Ders 4&#39;te yaptığınız gibi)Foundry şunları sağlar&#58;

- **İşlem gücü** — ajan kodunuzu ve araçlarınızı çalıştıran çalışma zamanı&#46;
- **İşlem gücü boyutlandırması** — Foundry korumalı alan tahsisini yönetir; Ders 4&#39;teki `azure.yaml` istekler
  her korumalı alan için CPU ve belleği belirtir&#46;
- **Kimlik** — ajana ait yönetilen bir kimlik; böylece Azure&#39;da gizli bilgiler olmadan kimlik doğrulaması yapar&#46;
- **Gözlemlenebilirlik** — izleme ve telemetri (Ders 3&#39;ün gözlemlenebilirlik bölümüne bakın).
- **Oturum yönetimi** — platform, barındırılan oturumları yönetir&#46; Çağıran tarafların yine de
  konuşmayı tanımlaması, yanıtları zincirlemesi veya sonraki tur için gereken geçmişi göndermesi gerekir&#46;

> **Önemli nokta:** Bir **Yetenek Barındırıcısı** yapılandırmanız gerekmez; yalnızca bir *Barındırılan* Ajanı çalıştırmak için&#46; Barındırılan bir ajan, Microsoft tarafından yönetilen altyapıda kutudan çıktığı gibi çalışır&#46;
> Barındırma seçeneği

> **önizleme (Varsayılan olarak Foundry işlem gücünü de çalıştırır&#46; Kuruluşunuzun ajan iş yüklerini kendi Kubernetes sınırları içinde çalıştırması gerekiyorsa Foundry, aynı kapsayıcı ajanı sizin sahip olduğunuz bir AKS kümesinde barındırabilir&#46;).** Bu durumda küme operasyonları size geçer
> ve bazı özellikler farklılık gösterir&#46; Bkz&#46;
> Ders 8 **Dağıtılmış bir barındırılan ajanı işletme**. Ders 4&#39;teki
> başlatılmış dağıtım dizininden [sürümü ve çağrılabilir uç noktasını inceleyin&#46;](../lesson-8-hosted-agents-on-aks/README.md).

### Etkin olup olmadığını bildirir;

istemcilerin ona nasıl **erişebileceğini bildirir&#46; İki komut da model isteği göndermez&#46;** Aşağıda
için döndürülen `show` değerini kullanın `endpoint show` Bash
&#46; Bu oturum

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

VM yalıtımlı bir korumalı alandır, `agent_session_id` bir döküm değildir&#46; Normalde ilk çağrı sizin için bir korumalı alan oluşturur; `create` ilk istekten önce bir dosyayı hazırlamanız gerektiğinde açıkça oluşturun&#46; `SESSION_ID` çalışan işlem gücünü serbest bırakır ve sıradan bir oturumun dosyalarını korur; (kalıcı olarak)oturumu ve dosyalarını kaldırır&#46; Bunların hiçbiri bir Responses konuşmasını silmenin yerine geçmez&#46;
Foundry ölçeği **çoğaltma başına değil,** oturum başına belirler&#58; Ders 4&#39;teki CPU ve RAM tahsisi
askıya alınana kadar boşta geçen süre de dâhil olmak üzere her etkin korumalı alan için ücretlendirilir&#46; Dağıtım bölgesi seçmeden önce

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` barındırılan ajanların bölgesel `delete` kullanılabilirliğini ve fiyatlandırmasını
kontrol edin&#46; Bu alıştırma için önizleme anahtarlarını açmanız gerekmez&#46;
Bir ajanı zamanlayıcı veya olayla otomatik olarak çağırmak için bkz&#46; **Ders 10&#58; yordamlar**, önizleme
Çekme isteği değerlendirme kapıları, duman testleri, aşamalı dağıtım ve yükseltme için bkz&#46; [Ders 13&#58; CI
ve Ajanlar için CD](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
2&#46; Barındırılan ajan, istem ajanı veya Copilot düzenleyicisi?
Ders 1&#39;de [dağıtım ayrıntılarını seçmeden önce bir ajan türü seçtiniz&#46; Bir](../lesson-10-routines/README.md) (Barındırılan Ajan).
ajanınızın
[nerede çalıştığıyla/ilgilidir; ancak](../lesson-13-agent-cicd/README.md).

---

## tür ve çalışma zamanı seçimi aynı zamanda

orkestrasyonun kime ait olduğunu [da belirler&#46;](../lesson-1-agent-design/README.md#choosing-an-agent-type)Foundry&#39;deki seçenek
Orkestrasyonun sahibi kim? **Sizin yönettiğiniz** Şu durumda tercih edin&#58; *İstem ajanı*, Foundry, yapılandırılan modeli ve desteklenen araçları koordine eder
Sürümlenmiş bir tanım&#58; model, yönergeler ve araçlar **Yapılandırma görevi karşılıyor**. Microsoft Copilot düzenleyicisine sahip istem ajanı
önizleme

| Microsoft yönetilen döngüyü, araçları, becerileri, korumalı alan çalışma alanını ve yerleşik alt ajan yetkilendirmesini çalıştırır | İstem ajanı tanımı ve incelenmiş araçlar ile beceriler | Çalışma zamanını yönetmeden çok adımlı araç, beceri, dosya veya komut işlemlerine ihtiyacınız var | Barındırılan ajan |
|---|---|---|---|
| **Çerçeveye ve uygulama denetim akışına siz sahip olursunuz; barındırmayı Foundry yönetir** | Kod, kapsayıcı, bağımlılıklar, ara yazılım ve kurtarma davranışı | Özel duruma, dallanmaya, insan onaylarına, devretmelere veya çok ajanlı orkestrasyona ihtiyacınız var | Düzenleyici, bir |
| **istem ajanı için çalışma zamanı seçeneğidir (; başka bir ajan türü değildir&#46; Düzenleyiciyle ya da düzenleyicisiz istem ajanları)** | Responses API üzerinden çağrılır&#46; Yönetilen döngüyü yapılandırmak yerine çerçeveyi, bağımlılıkları veya süreç modelini | değiştirmeniz gerekiyorsa barındırılan ajanı seçin&#46; Barındırılan ajanlar için uzun süreli çalışma dayanıklılığı | 28 Ekim 2026&#39;da |
| **genel kullanıma sunuldu;** | uygulamanızın yine de denetim noktalarına ve yinelenen eylemleri önlemeye ihtiyacı vardır&#46; | Yalnızca konuşmayı korumak bu özelliği etkinleştirmez&#46; | Önemli nokta |

Foundry&#39;deki Microsoft Copilot düzenleyicisi **önizleme aşamasındadır**, Bunu yalnızca
ajan oluştururken seçin; mevcut bir ajanı değiştirmek desteklenmez&#46; Kendi modelinizi getirme
desteklenmez ve Microsoft bu önizleme çalışma zamanının üretim iş yüklerinde kullanılmasını önermez&#46;
Veri kararını bundan ayrı tutun&#46;
**Yetenek Barındırıcıları**; seçtiğiniz ajan türünden bağımsız olarak Agent Service&#39;in desteklenen
verilerinin nerede tutulacağını belirlemeye devam eder; orkestrasyon altyapısını seçmezler&#46;

> **Düzenleyicinin konuşma çalışma alanı kalıcı çıktı depolamanın yerine geçmez ve bir:** Yetenek Barındırıcısı tüm korumalı alan dosyalarını veya harici araçların verilerini yönlendirmek için bir anahtar değildir&#46; **(Bağlı her hizmetin depolama ve onay sınırlarını inceleyin&#46;)**. Copilot Studio da standart düzenleyicisinin yanında Microsoft Copilot düzenleyicisini sunar&#46;
> Doğal dilde yazma
> önizleme aşamasındaki

beceriler, kancalar, yerel Code Interpreter ve bellek **önizleme aşamasındaki** özelliklerin ayrı destek koşulları ve kullanıma dayalı Copilot Kredisi ücretlendirmesi vardır&#46;
Studio&#39;nun yükseltme
önizlemesi
mevcut ajanı yerinde değiştirmek yerine standart bir ajandan yeni bir düzenleyici ajanı
oluşturur&#46;

Foundry&#39;nin önizleme kısıtlamalarını veya ücretlendirme varsayımlarını başka bir platforma taşımayın&#46;
3&#46; Barındırılan Ajanlar ve Yetenek Barındırıcıları **(Barındırılan Ajanlar ve Yetenek Barındırıcıları farklı sorunları çözer)**, Barındırılan Ajanlar
**(işlem gücü, ölçeklendirme,)** kimlik, gözlemlenebilirlik ve oturum yönetimi dâhil olmak üzere Microsoft tarafından yönetilen yürütme ortamını sağlar&#46; Bir
Barındırılan Ajanı çalıştırmak için **(Yetenek Barındırıcılarına)** ihtiyacınız
yoktur&#46;
Yetenek Barındırıcıları

---

## yalnızca Agent Service&#39;in

**müşteriye ait.**

**kaynakları** Microsoft tarafından yönetilen depolama yerine kullanmasını istediğinizde gereklidir&#46; Varsayılan
Microsoft tarafından yönetilen depolama, vektör arama ve konuşma kalıcılığı sizin için uygunsa **Yetenek Barındırıcısı** yapılandırmanız gerekmez&#46;
Kuruluşunuz

**veri egemenliği, uyumluluk denetimleri veya kendi** Azure Cosmos DB, Azure Storage hesabı ve Azure AI Search kaynaklarınızda depolama **gerektiriyorsa
Agent Service&#39;i bu kaynaklara bağlamak için Yetenek Barındırıcılarını yapılandırırsınız&#46;** Ağ iletişimini ayrı olarak seçin&#58; Temel veya standart kurulumda özel ağ iletişimi desteklenir;
ağ iletişimi gereksinimlerine **tabidir&#46;
Tek cümleyle&#58;.**

Bir **Barındırılan Ajan
ajanınızın**, nerede çalıştığıyla
ilgilidir&#46; Bir
Yetenek Barındırıcısı
ajanınızın verilerinin [nerede tutulduğuyla](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

ilgilidir&#46;

> Konu **Barındırılan Ajan** Yetenek Barındırıcısı *İşlem gücü*. ölçeklendirme **kimlik** ✅ Sağlanır *Gözlemlenebilirlik
> izleme*.

| ✅ Sağlanır | Konuşma ve iş parçacığı oturum yönetimi | ✅ Sağlanır |
|---------|--------------|-----------------|
| Yönlendirme / nerede depolandığı / Konuşma geçmişinin depolandığı yer | Varsayılan olarak Microsoft tarafından yönetilir | — |
| Azure Cosmos DB&#39;niz / Yüklenen dosyaların depolandığı yer | Varsayılan olarak Microsoft tarafından yönetilir | — |
| Azure Storage hesabınız | Vektör eklemelerinin depolandığı yer | Varsayılan olarak Microsoft tarafından yönetilir *Azure AI Search&#39;ünüz* |
| Ajan çalıştırmak için gerekli mi? | Yalnızca barındırılan ajan türünü seçerseniz | ❌ Hayır — isteğe bağlı |
| Veri egemenliği için gerekli mi? | Kendi depolamanızı kullanma? | ❌ Tek başına yeterli değil |
| ✅ Evet | 4&#46; Temel ve standart ajan kurulumu | Foundry, iki veri yapılandırmasını |
| temel | ve | standart |
| ajan kurulumu olarak tanımlar&#46; / Temel kurulumda kalmanız gereken durumlar | Yetenek Barındırıcısı gerekmez | Geliştirme, prototip oluşturma ve test&#46; |

---

## Microsoft tarafından yönetilen depolamanın veri işleme ilkenizi karşıladığı dahili araçlar&#46;

En az altyapıyla çalışan bir ajana en hızlı şekilde ulaşmak istiyorsunuz&#46; **Standart kuruluma ihtiyaç duyduğunuz durumlar** Yetenek Barındırıcıları **Veri egemenliği** — desteklenen Agent Service verileri Azure aboneliğinizin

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

### bölgesinde kalmalıdır&#46; (Güvenlik denetimi)

- — kendi depolama hesaplarınızı, veritabanlarınızı ve arama hizmetlerinizi kullanmalısınız&#46;
- Uyumluluk
- — verilerin nerede tutulduğuna ilişkin düzenleyici veya kurumsal gereksinimleriniz var&#46;

### Yalnızca özel ağ iletişimi standart kurulumu gerektirmez&#46; Hem temel hem standart kurulum (kendi sanal ağlarınızı kullanmayı destekler; standart kurulum ayrıca desteklenen ajan verilerini kaynaklarınıza yerleştirir&#46;)

- **Microsoft&#39;un önerisi** standart ve/temel kurulum için ayrı
- **Foundry hesapları** ve projeler kullanmaktır&#46; Depolama alanını değiştirdiğinizde mevcut ajan tanımları, dosyalar, konuşmalar ve vektör depoları
- **taşınmaz** &#46; Çalışan Ders 4 projeniz üzerinde denemeler yapmayın&#46;

5&#46; Yetenek Barındırıcıları nasıl çalışır
Bir

> **Yetenek Barındırıcısı:** iki kapsamda yapılandırdığınız bir alt kaynaktır&#58; *Foundry* hesabı/ve Foundry
> projesi **Agent Service&#39;e ajan verilerinin nerede depolanacağını ve işleneceğini söyler&#58;
> konuşma geçmişi, dosya yüklemeleri ve vektör depoları&#46;** En önemli iki kural&#58;

---

## Önce hesap, sonra proje

Hesap düzeyinde bir yetenek barındırıcısı zaten yoksa proje düzeyinde bir yetenek barındırıcısı oluşturamazsınız&#46; **Yapılandırma devralınmaz** Agent Service&#39;in hangi depolama **konuşma**: vektör kaynaklarının kullanılacağına karar vermek için **gerçekte okuduğu**
proje **yetenek barındırıcısıdır&#46; Hesap düzeyindeki**. bağlantılar
bir proje tarafından otomatik olarak kullanılmaz — proje yetenek barındırıcısı bunlara

açıkça başvurmalıdır&#46;

1. **Standart kurulum için gereken bağlantılar.** Yetenek barındırıcıları, Foundry hesabınızda
   oluşturulan ve
2. **Azure kaynaklarınıza işaret eden.** bağlantılara başvurur&#58; **Yetenek barındırıcısı özelliği** Depolanan veri
   Azure kaynağınız/Ajan tanımları ve konuşma geçmişi/Azure Cosmos DB
   Dosya yüklemeleri *blob depolama* Azure Storage hesabı
   Alma için vektör eklemeleri

### arama

Azure AI Search **isteğe bağlı** (Kendi model dağıtımlarınız/Azure OpenAI) Her bağlantıda hizmetin
uç nokta URL&#39;si

| bulunmalıdır; | kaynak kimliği | değil |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | ; ayrıca | Azure kaynağının tam kimliği |
| `storageConnections` | doldurulmalıdır; aksi takdirde Agent Service / çalışma zamanında kaynağı çözümleyemez&#46; | Yetenek barındırıcılarını yapılandırma |
| `vectorStoreConnections` | denetim düzlemi/Yeni bir test ortamı için Microsoft&#39;un | standart kurulum Bicep şablonunu |
| `aiServicesConnections` *(kullanın&#46;)* | Depolama hizmetlerini sağlar veya bunlara bağlanır, bağlantıları ve rol atamalarını yapılandırır, | ardından yetenek barındırıcılarını gereken sırayla oluşturur&#46; Şablonun parametrelerini dağıtımdan |

önce `authType`, `category`, `target` (okuyun&#58; varsayılan bir modeli kabul etmek yerine bölgeniz için desteklenen **model sürümünü ve kapasitesini**, seçin ve isteğe bağlı telemetri kaynaklarını inceleyin&#46; Ajanı kimse çağırmasa bile bu işlem ücret doğurabilir&#46; Gerekli olduğunda genel ağ şablonu yerine
özel ağ kurulumunu)kullanın&#46; `metadata.ResourceId` (&#46;) &#46;
&#46;

### &#46; (&#46;)

&#46; [&#46;](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
&#46;
&#46; **&#46;**
&#46; `gpt-5.1` &#46;
&#46;
&#46; [&#46;](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
&#46;

Aşağıdaki **Azure Resource Manager** istekleri yalnızca iki capability host
kaynağını gösterir; bunlar **oluşturmaz** arka uç hizmetlerini, izinleri veya bağlantıları. Önce
bir **hesap** capability host oluşturun ve sağlama işleminin başarıyla tamamlanmasını bekleyin:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Ardından bağlantılarınıza başvuran **proje** capability host'u oluşturun:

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

> **Unutulmaması gereken kısıtlamalar:**
> - **Kapsam başına bir capability host.** Aynı kapsamda ikinci bir tane oluşturma isteği şu hatayı döndürür: `409 Conflict`.
> - **Güncelleme yok.** Yapılandırmayı değiştirmek için **capability host'u silip yeniden oluşturmanız** gerekir.
> - **Silme işlemi yıkıcıdır.** Bir capability host'u silmek, aracıların işaret ettiği dosyalara,
>   konuşmalara ve vektör depolarına erişimini kaldırır.

### Çalıştığını doğrulayın

Yapılandırmadan sonra bir test konuşması başlatın ve şunları doğrulayın:

- Konuşmalar **Azure Cosmos DB'nizde**.
- Yüklenen dosyalar **Azure Storage hesabınızda**.
- Vektör verileri **Azure AI Search dizininizde**.

---

## 6. Bellek ve bağlam yönetimi

"Oturum yönetimi" (Barındırılan Aracı özelliği) ve "iş parçacıklarının nerede depolandığı" (Capability Host
konusu) bir araya gelerek aracınıza **bellek**:

- Bir Foundry **konuşması** sıralı sohbet öğelerini içerir. Alternatif olarak Responses API,
  çağrıları şu yöntemle zincirleyebilir: `previous_response_id`, Ders 4'teki duman testlerinde olduğu gibi. Bu, rastgele işlem durumunu depolamakla veya geçmişteki tüm sohbetleri hatırlamakla
  aynı şey değildir.
- Temel **kurulumda**, iş parçacığının/konuşma durumu Microsoft tarafından yönetilen depolamada tutulur.
- Standart **kurulumda**, aynı durum **Azure Cosmos DB'nizde** aracılığıyla kalıcı hale getirilir;
  `threadStorageConnections` böylece kalıcı, sorgulanabilir ve egemen konuşma geçmişi elde edilir.

Ders 4'teki **ChatKit iş parçacığı** arka uçtaki SQLite veritabanında ayrı bir kayıttır. Son
öğeler sonraki istekte yeniden oynatılır. Bir Capability Host **taşımaz** bu
veritabanını, izleri, MCP trafiğini veya harici araç verilerini Cosmos DB'ye. Saklama, erişim ve silme ilkelerini tasarlarken bu kopyaları
ayrı olarak hesaba katın.

**Uzun süreli bellek (önizlemesi).** Bir konuşma tek bir sohbeti hatırlar. Bir kullanıcının bilgilerini
ayrı konuşmalar arasında hatırlamak için Ders 14'te ele alınan bir Foundry bellek deposu kullanın.
[Ders 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Yönetişim ve güvenlik kontrol listesi

Barındırılan bir aracı prototipten üretime geçirirken bu kontrol listesini kullanın:

- [ ] **Aracı türünü ve çalışma zamanı seçimini belgeleyin;** üretimde
      Microsoft Copilot harness'ı **(önizlemesi)** gibi önizleme çalışma zamanlarını Foundry'de kullanmayın.
- [ ] **Temel ve standart kurulum arasında karar verin** §4'teki soruları kullanarak kararı belgeleyin.
- [ ] **Veri egemenliği:** gerekiyorsa, konuşma geçmişinin
      (Cosmos DB'de)dosyaların (Storage'da)ve vektörlerin (AI Search'te) aboneliğinizin/bölgesinde kalması için Capability Host'ları yapılandırın.
- [ ] **Özel ağ iletişimi:** temel veya standart kurulum için desteklenen bir BYO sanal ağ yapılandırması seçin
      ve tüm araç trafiğinin ağınızda kaldığını varsaymak yerine giden bağımlılıkları inceleyin.
      ağınızın içinde.
- [ ] **RBAC:** en az ayrıcalık ilkesini uygulayın. Capability Host oluşturmak için **Contributor** rolü
      Foundry hesabında gerekir; Azure kaynaklarınıza erişim atamak için **User Access Administrator**
      veya **Owner**.
- [ ] **Barındırılan MCP araçlarının yönetişimi:** aracınızın çağırabileceği her MCP sunucusunu inceleyin ve bir
      **onay modu** (bkz. §8)belirleyin. İncelenmemiş bir harici aracı üretim aracına asla açmayın.
- [ ] **Gözlemlenebilirlik:** izlemenin/telemetrisinin açık olduğunu (Ders 3'te) doğrulayın; böylece araç çağrılarını denetleyebilirsiniz.
- [ ] **Maliyet:** Kendi kaynaklarınız (Cosmos DB, AI Search ve Storage) için ücretler *kendi* aboneliğinize yansıtılır;
      kaynakları uygun boyutlandırın ve izleyin. Temel kurulumda depolama, yönetilen hizmete dahildir.

---

## 8. Barındırılan MCP araçları ve onay iş akışları

Ders 4'teki Geliştirici Oryantasyon Aracısı zaten bir **Barındırılan MCP aracı** olan
[Microsoft Learn MCP sunucusunu](https://learn.microsoft.com/en-us/training/support/mcp) şu şekilde ekleyerek kullanıyor:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **Model Bağlamı Protokolü (MCP)** açık bir standarttır ve aracının
harici araçları tek tip bir arayüz üzerinden keşfedip çağırmasını sağlar. **Barındırılan MCP araçları** Foundry'nin bir MCP sunucusunu
aracı adına çağırmasına olanak tanır. Üretimde iki yönetişim aracı önemlidir:

- **`approval_mode`** — bir insan/çağırıcının her araç çağrısını onaylamasının gerekip gerekmediğini denetler.
  - `never_require` Microsoft Learn gibi güvenilir, salt okunur bir sunucu için uygundur.
  - Yazabilen veya hassas sistemlere erişebilen **yazma** işlemleri yapabilen sunucularda, çağrının yürütülmeden önce
    incelenmesi için onay isteyin. Bu, sizin **onay iş akışınızdır**.
- **Sunucu izin listesi** — yalnızca inceleyip güvendiğiniz MCP sunucularına bağlanın. Bir MCP
  URL'sini diğer tüm üretim bağımlılıkları gibi değerlendirin.

> **Tasarım alıştırması:** ilkede kağıt üzerinde değişiklik yaparak `always_require`olarak ayarlayın. Araç adını ve bağımsız değişkenlerini nerede göstereceğinizi, inceleyeni nasıl kimlik doğrulamadan geçireceğinizi ve onayını veya reddini
> aracıya nasıl geri ileteceğinizi düşünün.
> Ders 4'ün yalnızca metin kullanan ChatKit bağdaştırıcısı bu gidiş-dönüşü **uygulamaz;** bayrağı tek başına değiştirmek bir onay arayüzü oluşturmaz.
> değiştirmek tek başına onay arayüzü oluşturmaz.

---

## Doğrulananlar

10 Aralık 2026'da `azd` 1.40.2 ve `azure.ai.agents` 1.3.1 sürümleriyle, Ders 4 aracısını kullanan geçici bir
Microsoft Foundry projesinde denetlendi.

- **Canlı olarak çalıştırıldı:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` ve `delete --force`.
- **CLI yerine SDK üzerinden canlı olarak çalıştırıldı:** oturum oluşturma, listeleme ve görüntüleme. Test makinesindeki oturum açma gecikmesi, eşdeğer
  işlemlerin `azd ai agent sessions create`, `list` ve `show` çağrılarının zaman zaman başarısız olmasına yol açtı; bu nedenle
  şu bölümdeki tam komutlar [Dağıtılmış bir barındırılan aracı çalıştırma](#operate-a-deployed-hosted-agent) bu üç alt komut için
  canlı olarak doğrulanmadı (ancak CLI yardımında yer alıyorlar).
- **Çalıştırılmadı:** Capability Host'ları içeren standart kurulum (3 ila 5. bölümler)kendi depolama kaynaklarınızı kullanma
  ve yönetişim kontrol listesi. Bu bölümleri tasarım kılavuzu olarak değerlendirin ve ortamınızda çalıştırmadan önce her komutu bağlantısı verilen
  Learn sayfasında kontrol edin.

---

## Uygulamalı alıştırmalar

1. **Bir senaryoyu sınıflandırın.** Aşağıdakilerin her biri için *temel* veya *standart* kurulumu seçip gerekçelendirin:
   (a) bir hackathon demosu, (b) kişisel tanımlayıcı bilgiler (PII) işleyen bir sağlık hizmetleri oryantasyon asistanı, (c) bir kurum içi
   SSS botu, (d) tüm verileri bölge içinde tutması gereken bir banka aracısı.
2. **Depolamayı eşleştirin.** Ders 4 aracısı için hangi capability host özelliğinin
   şunları depolayacağını listeleyin: (a) sohbet geçmişini, (b) yüklenen çalışan dosyalarını, (c) vektör gömmelerini.
3. **Bir onay iş akışı tasarlayın.** Aracıya varsayımsal bir "Jira bileti oluştur" MCP aracı ekleyin.
   Hangi `approval_mode` aracı kullanırdınız ve neden?
4. **Maliyet ödünleşimi.** Yüksek trafikli bir aracı temel kurulumdan
   standart kuruluma geçirmenin maliyet etkileri hakkında iki veya üç cümle yazın.
5. **Bir senaryoyu sınıflandırın: istem aracısı, istem aracısı + Copilot harness'ı veya barındırılan aracı.**
   Şunlar için seçim yapın: (a) desteklenen arama araçlarını kullanan bir SSS, (b) beceriler ve kabuk komutlarıyla dosyaları araştıran yalnızca önizleme aşamasındaki bir deney ve
   dosyaları beceriler ve kabuk komutlarıyla araştıran bir deney, ve (c) özel ara yazılım, onaylar ve uzmanlara devir içeren bir üretim oryantasyon iş akışı. Orkestrasyonun kime ait olduğunu ve nedenini açıklayın; ayrıca
   Microsoft Copilot harness'ının
   neden **(Foundry'de üretim için uygun bir seçenek olmadığını açıklayın.)** önizlemesi

---

## Kaynaklar

- [Standart kurulum Bicep şablonu ve ön koşullar](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Host'lar — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standart aracı kurulumu (yerleşik kurumsal hazırlık)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Kendi kaynaklarınızı kullanın](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Aracı ortamınızı ayarlayın (temel ve standart karşılaştırması)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Foundry Agent Service için özel ağ iletişimini ayarlama](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Projenize bağlantı ekleme](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP sunucusu](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service'e genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'te istem aracıları](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [İstem aracılarıyla Microsoft Copilot harness'ını kullanma (önizleme)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness'ı duyurusu ve barındırılan aracı dayanıklılığı](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio'da Microsoft Copilot harness'ı tarafından desteklenen aracılar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot için bildirim temelli ve özel motorlu aracıları karşılaştırma](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework'ün Foundry Agent Service ile tümleştirilmesi](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Uzun süre çalışan barındırılan aracılar için dayanıklılık](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service için ağ seçenekleri](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Kendi AKS kümenizde barındırılan aracı (önizleme)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — bkz. [Ders 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio'daki harness'lar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Copilot Studio'da Microsoft Copilot harness'ına yükseltme (önizleme)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Temizleme:** Özel bir laboratuvar sağladıysanız kaynaklarını inceleyin ve işiniz bittiğinde laboratuvarın
kaynak grubunu silin. Yalnızca aracıyı silmek, size ait
arama, veritabanı, depolama veya izleme kaynaklarının faturalandırılmasını durdurmaz. Paylaşılan kaynakları silmeyin.

**Önceki:** [Ders 4 — Aracı dağıtımı](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Sonraki:** [Ders 6 — Microsoft Araç Kutusu](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->