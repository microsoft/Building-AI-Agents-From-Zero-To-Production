# Ders 5&#58; Üretimde Barındırılan Aracılar — Depolama, Bellek ve Yönetişim

Ders [4&#46; Ders](../lesson-4-agentdeployment/README.md) Geliştirici Oryantasyonu
Aracısını bir **Microsoft Foundry Hosted Agent** olarak dağıttınız ve önüne bir ChatKit ön ucu koydunuz&#46; Bu
ders, şu soruyu yanıtladı&#58; *"bir aracıyı nasıl dağıtırım?"*. Bu ders, kurumsal ortamlarda sıradaki soruları yanıtlıyor&#58;
Verilerim nerede depolanıyor? Bunları kim denetliyor? Uyumluluk, **ağ iletişimi ve yönetişim gereksinimlerini nasıl karşılarım
??**

Bu dersteki en önemli fikir, şu iki kavram arasındaki farktır&#58; **Hosted Agent** ile
**Capability Host** — kolayca karıştırılabilen, ancak birbirinden tamamen farklı sorunları çözen
iki kavram&#46;

## Öğrenme Hedefleri

Bu dersin sonunda şunları yapabileceksiniz&#58;

- Bir **Hosted Agent** ile neler elde edeceğinizi (Microsoft tarafından yönetilen yürütme) ve neleri **elde edemeyeceğinizi açıklamak&#46;**.
- Düzenlemenin kime ait olacağını seçmek&#58; istem aracısı, Microsoft Copilot düzenleme **(önizlemesi)** Foundry&#39;de
  veya barındırılan aracı kodunuz&#46;
- Bir **Capability Host&#39;un** ne olduğunu ve tam olarak ne zaman gerektiğini açıklamak&#46;
- Şunlar arasında seçim yapmak&#58; **temel aracı kurulumu** (Microsoft tarafından yönetilen depolama) ve **standart aracı kurulumu**
  (kendi Azure kaynaklarınızı kullanma).
- Şunların nasıl kalıcı hale getirildiğini anlamak&#58; **konuşma geçmişi, dosya yüklemeleri ve vektör depoları** ve bunları nasıl yönlendireceğinizi
  kendi Azure Cosmos DB, Azure Storage ve Azure AI Search kaynaklarınıza&#46;
- Yönetişim denetimlerini uygulamak&#58; veri egemenliği, özel ağ iletişimi ve **Hosted MCP aracı onayı**.

---

## Ön Koşullar

1. Tamamlanmış [4&#46; Ders](../lesson-4-agentdeployment/README.md) — barındırılan bir aracı dağıtmış olmanız gerekir&#46;
2. Bir **Microsoft Foundry** projesi ve kaynak oluşturma iznine sahip bir Azure hesabı
   (Cosmos DB, Storage, Azure AI Search) ve abonelikte rol atama/kaynak grubu&#46;
3. **Azure CLI** ile kimlik doğrulaması yapılmış olmalı&#58; `az login` (ve `az account set --subscription <id>` birden fazla aboneliğiniz
   varsa).
4. İsteğe bağlı sağlama yordamını izliyorsanız, **Bicep ile Azure CLI&#39;ya** ve seçilen
   model, SKU ve bölge için kotaya ihtiyacınız vardır&#46; Bu ders için Python paketi yüklemeniz gerekmez&#46;

> Bu ders çoğunlukla kavramsaldır ve denetim düzlemine odaklanır&#46; Herhangi bir şeyi
> sağlamadan baştan sona okuyabilir, ardından yapılandırmaya hazır olduğunuzda uygulamalı alıştırmaları
> kullanabilirsiniz&#46;

---

## 1&#46; Barındırılan Aracılar&#58; Foundry sizin için neleri yönetir?

Bir **Hosted Agent** yürütme ortamı *Microsoft tarafından tamamen yönetilen* bir aracıdır&#46;
Foundry Agent Service&#46; 4&#46; Derste yaptığınız gibi bir Hosted Agent dağıttığınızda Foundry şunları sağlar&#58; (4&#46; Derste yaptığınız gibi)Foundry şunları sağlar&#58;

- **İşlem** — aracı kodunuzu ve araçlarınızı yürüten çalışma zamanı&#46;
- **İşlem boyutlandırması** — Foundry korumalı alan tahsisini yönetir; 4&#46; Ders&#39;teki `azure.yaml` istekler
  her korumalı alan için CPU ve bellek miktarını belirtir&#46;
- **Kimlik** — aracının Azure&#39;da gizli bilgiler olmadan kimlik doğrulaması yapması için yönetilen bir kimlik&#46;
- **Gözlemlenebilirlik** — izleme ve telemetri (3&#46; Ders&#39;in gözlemlenebilirlik bölümüne bakın).
- **Oturum yönetimi** — platform barındırılan oturumları yönetir&#46; Çağıranlar yine de
  konuşmayı tanımlamalı, yanıtları zincirlemeli veya sonraki tur için gereken geçmişi göndermelidir&#46;

> **Önemli nokta:** Bir **Hosted Agent&#39;ı** çalıştırmak için bir Capability Host yapılandırmanız *gerekmez&#46;* Barındırılan bir
> aracı, Microsoft tarafından yönetilen altyapıda kutudan çıktığı gibi çalışır&#46;

> **Barındırma seçeneği (önizlemesi).** Varsayılan olarak, işlem kaynaklarını da Foundry işletir&#46; Kuruluşunuz aracı iş yüklerini kendi Kubernetes sınırları içinde çalıştırmak zorundaysa, Foundry
> aynı kapsayıcı aracısını sizin sahip olduğunuz bir AKS kümesinde barındırabilir&#46;
> Bu durumda **sahip olduğunuz AKS kümesi**. küme operasyonları size geçer
> ve özellik farklılıkları bulunur&#46; Bkz&#46; [8&#46; Ders](../lesson-8-hosted-agents-on-aks/README.md).

### Dağıtılmış bir barındırılan aracıyı çalıştırma

4&#46; Derste **başlattığınız dağıtım dizininden** sürümü ve çağrılabilir uç noktasını inceleyin&#46;
uç noktasını&#46; `show` sürümün etkin olup olmadığını bildirir; `endpoint show` istemcilerin ona nasıl
erişebildiğini bildirir&#46; İki komut da bir model isteği göndermez&#46;

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Aşağıda `agent_session_id` komutunun döndürdüğü `create` değerini `SESSION_ID` kullanın (Bash)&#46; Bu oturum
VM yalıtımlı bir korumalı alandır, **bir** döküm değildir&#46; Normalde ilk çağrı sizin için bir tane oluşturur;
ilk istekten önce bir dosya hazırlamanız gerektiğinde açıkça oluşturun&#46;

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` çalışan işlem kaynaklarını serbest bırakır ve sıradan bir oturumun dosyalarını korur; `delete` kalıcı olarak
oturumu ve dosyalarını kaldırır&#46; Bunların hiçbiri bir Responses konuşmasını silmenin yerine geçmez&#46;
Foundry, ölçeklendirmeyi **çoğaltma başına değil, oturum başına yapar&#58;**, 4&#46; Ders&#39;teki CPU ve RAM tahsisi, askıya alınana kadar geçen boşta kalma süresi de dahil olmak üzere her etkin korumalı alan için ücretlendirilir&#46; Dağıtım bölgesi seçmeden önce
barındırılan aracının bölgesel [kullanılabilirliğini ve fiyatlandırmasını
kontrol edin](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
&#46; Bu alıştırma için önizleme anahtarlarının etkinleştirilmesi gerekmez&#46;
Aracıyı bir zamanlayıcı veya olayda otomatik olarak çağırmak için bkz&#46; [10&#46; Ders&#58; rutinler](../lesson-10-routines/README.md) (önizlemesi).
Çekme isteği değerlendirme kapıları, duman testleri, aşamalı dağıtım ve yükseltme için bkz&#46;
[13&#46; Ders&#58; CI/Agents için CD](../lesson-13-agent-cicd/README.md).

---

## 2&#46; Barındırılan aracı, istem aracısı veya Copilot düzenleyicisi?

1&#46; [Ders&#39;te](../lesson-1-agent-design/README.md#choosing-an-agent-type)dağıtım ayrıntılarını seçmeden önce bir aracı türü seçtiniz&#46; Bir
Hosted Agent **aracınızın** nerede çalıştığıyla *ilgilidir,*, ancak
tür ve çalışma zamanı seçimi aynı zamanda **düzenlemenin kime ait olduğunu da belirler&#46;**. Foundry&#39;de barındırma
kodunuzun denetim akışını Foundry&#39;nin tanımladığı anlamına gelmez&#46;

| Foundry&#39;deki seçenek | Düzenleme kime ait? | Sizin yönettiğiniz | Şu durumda seçin |
|---|---|---|---|
| **İstem aracısı** | Foundry, yapılandırılmış modeli ve desteklenen araçları koordine eder | Sürümlenmiş tanım&#58; model, yönergeler ve araçlar | Yapılandırma görevi kapsıyorsa |
| **Microsoft Copilot düzenleyicili istem aracısı (önizlemesi)** | Microsoft, yönetilen döngüyü, araçları, becerileri, korumalı alan çalışma alanını ve yerleşik alt aracı devretme işlevini işletir | İstem aracısı tanımı ve incelenmiş araçlar ile beceriler | Çalışma zamanını yönetmeden çok adımlı araç, beceri, dosya veya komut işlemlerine ihtiyacınız varsa |
| **Hosted Agent** | Çerçeveyi ve uygulamanın denetim akışını siz yönetirsiniz; barındırmayı Foundry yönetir | Kod, kapsayıcı, bağımlılıklar, ara katman yazılımı ve kurtarma davranışı | Özel duruma, dallanmaya, insan onaylarına, devretmelere veya çok aracılı düzenlemeye ihtiyacınız varsa |

Düzenleyici, bir **istem aracısı için çalışma zamanı seçimidir**, başka bir aracı türü değil&#46; İstem aracıları
düzenleyiciyle veya düzenleyicisiz olarak Responses API üzerinden çağrılır&#46; Şu durumlarda barındırılan aracı seçin&#58;
yönetilen döngüyü yapılandırmak yerine çerçeveyi, bağımlılıkları veya işlem modelini
değiştirmeniz gerekiyorsa&#46; Barındırılan aracılar için uzun süreli çalışma dayanıklılığı,
**28 Ekim 2026&#39;da**; genel kullanıma sunuldu; yine de uygulamanızın denetim noktalarına ve yinelenen eylemleri önlemeye ihtiyacı vardır&#46;
Yalnızca bir konuşmayı saklamak bu özelliği etkinleştirmez&#46;

> **Önemli nokta:** Foundry&#39;deki Microsoft Copilot düzenleyicisi **(önizleme aşamasındadır&#46;)**. Yalnızca
> aracı oluşturma sırasında seçin; mevcut bir aracıyı değiştirmek desteklenmez&#46; Kendi modelinizi kullanmak desteklenmez ve Microsoft bu önizleme çalışma zamanını üretim iş yükleri için önermez&#46;
> Bu çalışma zamanı önizlemesi üretim iş yükleri için önerilmez&#46;

Veri kararını ayrı tutun&#46; **Capability Host&#39;lar** seçtiğiniz aracı türünden bağımsız olarak, desteklenen Agent Service
verilerinin nerede bulunduğuna karar verir; düzenleme altyapısını seçmez&#46;
Düzenleyicinin konuşma çalışma alanı kalıcı çıktı depolamanın yerine geçmez;
Capability Host da her korumalı alan dosyasını veya harici aracın verilerini yönlendiren bir anahtar değildir&#46;
Bağlı her hizmetin depolama ve onay sınırlarını inceleyin&#46;

Copilot Studio da standart düzenleyicisinin yanı sıra Microsoft Copilot düzenleyicisini sunar&#46;
Doğal dilde yazma **(önizlemesi)**, beceriler, kancalar, yerel Code Interpreter ve bellek
**(önizlemesi)** kendi destek koşullarına ve kullanıma dayalı Copilot Credits faturalandırmasına sahiptir&#46;
Studio&#39;nun yükseltme **(önizlemesi)** mevcut aracıyı yerinde değiştirmek yerine standart bir aracıdan yeni bir düzenleyici aracısı
oluşturur&#46;
Foundry&#39;nin önizleme kısıtlamalarını veya faturalandırma varsayımlarını başka bir platforma aktarmayın&#46;

---

## 3&#46; Barındırılan Aracılar ve Capability Host&#39;lar

**Hosted Agent&#39;lar ve Capability Host&#39;lar farklı sorunları çözer&#46;.**

**Hosted Agent&#39;lar** işlem, ölçeklendirme,
kimlik, gözlemlenebilirlik ve oturum yönetimi dahil olmak üzere Microsoft tarafından yönetilen yürütme ortamını sağlar&#46; Hosted Agent&#39;ı çalıştırmak için **Capability Host&#39;lara** ihtiyacınız
yoktur&#46;

**Capability Host&#39;lar** yalnızca Agent Service&#39;in **müşteriye ait
kaynakları** Microsoft tarafından yönetilen depolama yerine kullanmasını istediğinizde gerekir&#46; Varsayılan
Microsoft tarafından yönetilen depolama, vektör araması ve konuşma kalıcılığı sizin için uygunsa, **Capability Host
yapılandırması gerekmez&#46;.**

Kuruluşunuz **veri egemenliği, uyumluluk denetimleri veya kendi kaynaklarınızda depolama
Azure Cosmos DB, Azure Storage Account ve Azure AI Search kaynakları**, gerektiriyorsa,
Agent Service&#39;i bu kaynaklara bağlamak için Capability Host&#39;ları yapılandırırsınız&#46;
Ağ iletişimini ayrı olarak seçin&#58; temel veya standart kurulumda özel ağ iletişimi desteklenir;
aşağıdaki [ağ iletişimi gereksinimlerine](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

tabidir&#46; Tek cümleyle&#58;

> Bir **Hosted Agent** aracınızın *nerede çalıştığıyla ilgilidir&#46;*. Bir **Capability Host** aracınızın *verilerinin
> nerede bulunduğuyla ilgilidir&#46;*.

| Konu | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| İşlem / ölçeklendirme / kimlik | ✅ Sağlanır | — |
| Gözlemlenebilirlik / izleme | ✅ Sağlanır | — |
| Konuşma ve iş parçacığı oturum yönetimi | ✅ Sağlanır | Yönlendirme *depolandığı yeri* |
| Konuşma geçmişinin depolandığı yer | Varsayılan olarak Microsoft tarafından yönetilir | Azure Cosmos DB&#39;niz |
| Yüklenen dosyaların depolandığı yer | Varsayılan olarak Microsoft tarafından yönetilir | Azure Storage Account&#39;unuz |
| Vektör gömmelerinin depolandığı yer | Varsayılan olarak Microsoft tarafından yönetilir | Azure AI Search&#39;ünüz |
| Aracı çalıştırmak için gerekli mi? | Yalnızca Hosted Agent türünü seçerseniz | ❌ Hayır — isteğe bağlı |
| Veri egemenliği için gerekli mi? / Kendi depolamanızı mı kullanıyorsunuz? | ❌ Tek başına yeterli değil | ✅ Evet |

---

## 4&#46; Temel ve standart aracı kurulumu

Foundry, iki veri yapılandırmasını **temel** ve **standart** aracı kurulumu olarak tanımlar&#46;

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

### Temel kurulumun yeterli olduğu durumlar (Capability Host gerekmez)

- Geliştirme, prototip oluşturma ve test&#46;
- Microsoft tarafından yönetilen depolamanın veri işleme politikanıza uygun olduğu iç araçlar&#46;
- En az altyapıyla çalışan bir araca en hızlı şekilde ulaşmak istiyorsunuz&#46;

### Standart kurulumun gerektiği durumlar (Capability Host&#39;lar)

- **Veri egemenliği** — desteklenen Agent Service verileri Azure aboneliğinizde/ve bölgenizde kalmalıdır&#46;
- **Güvenlik denetimi** — kendi depolama hesaplarınızı, veritabanlarınızı ve arama hizmetlerinizi kullanmalısınız&#46;
- **Uyumluluk** — verilerin nerede bulunduğuna ilişkin mevzuat veya kuruluş gereksinimleriniz var&#46;

Yalnızca özel ağ iletişimi, standart kurulumu gerektirmez&#46; Hem temel hem de standart kurulum
kendi sanal ağlarınızı kullanmayı destekler; standart kurulum ayrıca desteklenen aracı verilerini kaynaklarınıza yerleştirir&#46;

> **Microsoft&#39;un önerisi:** standart ve temel kurulum için *ayrı* Foundry hesapları/ve projeler kullanın&#46; Mevcut aracı tanımları, dosyalar, konuşmalar ve vektör depoları
> depolamayı değiştirdiğinizde **taşınmaz&#46;
> Geçiş yapılmaz&#46;** Çalışan 4&#46; Ders projenizde denemeler yapmayın&#46;

---

## 5&#46; Capability Host&#39;lar nasıl çalışır?

Bir **Capability Host** şu **iki kapsamda**: yapılandırdığınız bir alt kaynaktır&#58; Foundry **hesabı**
ve Foundry **projesi&#46;**. Agent Service&#39;e aracı verilerini nerede depolayacağını ve işleyeceğini bildirir&#58;
konuşma geçmişi, dosya yüklemeleri ve vektör depoları&#46;

En önemli iki kural şunlardır&#58;

1. **Önce hesap, sonra proje.** Hesap düzeyinde bir capability host yoksa
   proje capability host&#39;u oluşturamazsınız&#46;
2. **Yapılandırma devralınmaz.** Agent Service&#39;in **hangi depolama, konuşma ve** vektör kaynaklarını kullanacağına karar verirken
   gerçekte okuduğu/proje/capability host&#39;udur&#46; Hesap düzeyindeki
   bağlantılar *otomatik olarak* bir proje tarafından kullanılmaz — proje capability host&#39;u bunlara
   açıkça başvurmalıdır&#46;

### Standart kurulumun ihtiyaç duyduğu bağlantılar

Capability host&#39;lar, Foundry hesabı **veya** (projenizde oluşturulan/bağlantılara başvurur; bu bağlantılar) şu kaynaklarınıza
yönelir&#58;

| Capability host özelliği | Depoladığı | Azure kaynağınız |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Aracı tanımları ve konuşma geçmişi | Azure Cosmos DB |
| `storageConnections` | Dosya yüklemeleri / Blob depolama | Azure Storage Account |
| `vectorStoreConnections` | Getirme için vektör gömmeleri/arama | Azure AI Search |
| `aiServicesConnections` *(isteğe bağlı)* | Kendi model dağıtımlarınız | Azure OpenAI |

Her bağlantıda hizmetin `authType`, `category`, `target` (uç nokta URL&#39;si **bulunmalı,**, kaynak
kimliği)değil; ayrıca `metadata.ResourceId` (tam Azure kaynak kimliği) doldurulmuş olmalıdır; aksi takdirde Agent Service
çalışma zamanında kaynağı bulamaz&#46;

### Capability Host&#39;ları yapılandırma (denetim düzlemi)

Yeni bir test ortamı için Microsoft&#39;un [standart kurulum Bicep şablonunu](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
kullanın&#46; Şablon depolama hizmetlerini sağlar veya bunlara bağlanır, bağlantıları ve rol atamalarını yapılandırır,
ve capability host&#39;ları gerekli sırayla oluşturur&#46; Şablonu dağıtmadan önce parametrelerini **inceleyin&#58;**
varsayılan modeli kabul etmek yerine bölgeniz için desteklenen `gpt-5.1` model sürümünü ve kapasitesini seçin ve isteğe bağlı telemetri kaynaklarını inceleyin&#46; Bu işlem,
aracıyı kimse çağırmasa bile ücret doğurabilir&#46; Gerekli olduğunda
genel ağ şablonu yerine [özel ağ kurulumunu](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
kullanın&#46;

Aşağıdaki **Azure Resource Manager** istekleri yalnızca iki capability host özelliğini gösterir
kaynakları; bunlar **oluşturmaz** arka plandaki hizmetleri, izinleri veya bağlantıları. Önce
oluşturun **hesap** capability host'unu oluşturun ve sağlama işleminin başarıyla tamamlanmasını bekleyin:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Ardından bağlantılarınıza başvuran **proje** capability host'unu oluşturun:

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

> **Akılda tutulması gereken kısıtlamalar:**
> - **Her kapsam için bir capability host.** Aynı kapsamdaki ikinci bir capability host şu yanıtı döndürür: `409 Conflict`.
> - **Güncelleme yok.** Yapılandırmayı değiştirmek için capability host'u **silip yeniden oluşturmanız** gerekir.
> - **Silme işlemi yıkıcıdır.** Bir capability host'u silmek, aracıların işaret ettiği dosyalara,
>   konuşmalara ve vektör depolarına erişimini kaldırır.

### Çalıştığını doğrulayın

Yapılandırmadan sonra bir test konuşması başlatın ve şunları doğrulayın:

- Konuşmalar şurada görünür: **Azure Cosmos DB'niz**.
- Yüklenen dosyalar şurada görünür: **Azure Storage hesabınız**.
- Vektör verileri şurada görünür: **Azure AI Search dizininiz**.

---

## 6. Bellek ve bağlam yönetimi

"Oturum yönetimi" (Hosted Agent özelliği) ve "iş parçacıklarının depolandığı yer" (bir Capability Host
bir araya gelerek aracınıza) bellek **kazandırır:**:

- Bir Foundry **konuşması** sıralı sohbet öğelerini tutar. Alternatif olarak Responses API, çağrıları
  şununla zincirleyebilir: `previous_response_id`, Lesson 4 duman testlerinde olduğu gibi. Bu, keyfi işlem durumunu depolamak veya geçmişteki tüm sohbetleri hatırlamakla
  aynı şey değildir.
- Şurada: **temel kurulumda**, iş parçacığının/konuşma durumu Microsoft tarafından yönetilen depolamada tutulur.
- Şurada: **standart kurulumda**, aynı durum şu konumda kalıcı olarak depolanır: **Azure Cosmos DB'niz** aracılığıyla
  `threadStorageConnections` — böylece kalıcı, sorgulanabilir ve egemen bir konuşma geçmişiniz olur.

Lesson 4'teki **ChatKit iş parçacığı** arka uç SQLite veritabanında ayrı bir kayıttır. Bu kaydın
son öğeleri bir sonraki istekte yeniden oynatılır. Bir Capability Host **bu** veritabanını, izleri, MCP trafiğini veya harici araç verilerini Cosmos DB'ye
taşımaz. Saklama, erişim ve silme ilkelerini tasarlarken bu kopyaları
ayrı olarak hesaba katın.

**Uzun süreli bellek (önizleme).** Bir konuşma, tek bir sohbeti hatırlar. Kullanıcı bilgilerini
ayrı konuşmalar arasında hatırlamak için Lesson 14'te ele alınan bir Foundry bellek deposu kullanın.
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Yönetişim ve güvenlik kontrol listesi

Barındırılan bir aracıyı prototipten üretime geçirirken bu kontrol listesini kullanın:

- [ ] **Aracı türünü ve çalışma zamanı seçimini belgeleyin;** Foundry'de
      Microsoft Copilot harness **(önizlemesi)** gibi önizleme çalışma zamanlarını üretimde kullanmayın.
- [ ] **Temel ve standart kurulum arasında karar verin** §4'teki soruları kullanarak kararı belgeleyin.
- [ ] **Veri egemenliği:** gerekiyorsa, konuşma geçmişinin
      (Cosmos DB'de), dosyaların (Storage'da)ve vektörlerin (AI Search'te) aboneliğinizin/bölgesinde kalması için Capability Host'ları yapılandırın.
- [ ] **Özel ağ iletişimi:** temel veya standart kurulum için desteklenen bir BYO sanal ağ yapılandırması seçin
      ve tüm araç trafiğinin ağınızın içinde kaldığını varsaymak yerine giden bağımlılıkları gözden geçirin.
      ağınızın içinde.
- [ ] **RBAC:** en az ayrıcalık ilkesini uygulayın. Capability Host oluşturmak için **Contributor** rolü
      Foundry hesabında gerekir; Azure kaynaklarınıza erişim atamak için **User Access Administrator**
      veya **Owner**.
- [ ] **Hosted MCP aracı yönetişimi:** aracınızın çağırabileceği her MCP sunucusunu gözden geçirin ve bir
      **onay modu** (belirleyin (§8'e bakın)). İncelenmemiş bir harici aracı asla üretim aracısına açmayın.
- [ ] **Gözlemlenebilirlik:** izlemenin/telemetriyle birlikte açık olduğunu doğrulayın (Lesson 3'te) araç çağrılarını denetleyebilmeniz için.
- [ ] **Maliyet:** BYO kaynakları (Cosmos DB, AI Search, Storage) şu hesaba faturalandırılır: *aboneliğiniz —* boyutlandırın ve izleyin.
      Temel kurulumda depolama, yönetilen hizmete dahildir.

---

## 8. Barındırılan MCP araçları ve onay iş akışları

Lesson 4'teki Developer Onboarding Agent zaten bir **barındırılan MCP aracı** kullanıyor:
[Microsoft Learn MCP sunucusu](https://learn.microsoft.com/en-us/training/support/mcp) — şu şekilde eklenmiş:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model **Context Protocol (MCP)** açık bir standarttır ve aracının keşfetmesine ve çağırmasına olanak tanır
harici araçları tek tip bir arayüz üzerinden. **Barındırılan MCP araçları** Foundry'nin bir MCP sunucusunu
aracı adına çağırmasını sağlar. Üretimde iki yönetişim aracı önemlidir:

- **`approval_mode`** — bir insan/çağıranın her araç çağrısını onaylamasının gerekip gerekmediğini denetler.
  - `never_require` Microsoft Learn gibi güvenilir, salt okunur bir sunucu için uygundur.
  - Şunları yapabilen sunucularda **yazma** veya hassas sistemlere erişme olanağı varsa, çağrının
    gerçekleştirilmeden önce incelenmesi için onay isteyin. Bu, sizin **onay iş akışınızdır**.
- **Sunucu izin listesi** — yalnızca incelediğiniz ve güvendiğiniz MCP sunucularına bağlanın. Bir MCP
  URL'sini diğer tüm üretim bağımlılıkları gibi değerlendirin.

> **Tasarım alıştırması:** ilkeyi kâğıt üzerinde şu şekilde değiştirin: `always_require`. Araç adını ve bağımsız değişkenleri nerede gösterir, inceleyeni nasıl doğrular ve onayını veya reddini
> aracıya nasıl geri iletirdiniz? Lesson 4'ün yalnızca metin kullanan ChatKit bağdaştırıcısı bu gidiş-dönüşü
> uygulamaz; **yalnızca** bayrağı değiştirmek bir onay kullanıcı arayüzü oluşturmaz.
> değiştirmek tek başına bir onay kullanıcı arayüzü oluşturmaz.

---

## Doğrulananlar

10 Aralık 2026'da şu sürümlerle kontrol edildi: `azd` 1.40.2 ve `azure.ai.agents` 1.3.1; Lesson 4 aracısını kullanan geçici bir
Microsoft Foundry projesinde.

- **Canlı çalıştırıldı:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` ve `delete --force`.
- **CLI yerine SDK üzerinden çalıştırıldı:** oturum oluşturma, listeleme ve gösterme. Test makinesindeki oturum açma gecikmesi, eşdeğer
  çağrıların `azd ai agent sessions create`, `list` ve `show` aralıklı olarak başarısız olmasına neden oldu; bu nedenle
  içindeki tam komutlar [Dağıtılmış bir hosted agent'ı yönetme](#operate-a-deployed-hosted-agent) bu üç alt komut için
  canlı olarak doğrulanmadı (ancak CLI yardımında yer alıyorlar).
- **Çalıştırılmadı:** Capability Host'larla standart kurulum ((3. ila 5. bölümler),)kendi depolama kaynaklarınızı kullanma ve
  yönetişim kontrol listesi. Bu bölümleri tasarım rehberi olarak değerlendirin ve ortamınızda çalıştırmadan önce her komutu bağlantısı verilen
  Learn sayfasında kontrol edin.

---

## Uygulamalı alıştırmalar

1. **Bir senaryoyu sınıflandırın.** Aşağıdakilerin her biri için *temel* veya *standart* kurulum olduğuna karar verin ve gerekçelendirin:
   (a) bir hackathon demosu, (b) KİB işleyen bir sağlık hizmetleri işe alım asistanı, (c) bir kurum içi
   SSS botu, (d) tüm verileri bölge içinde tutması gereken bir banka aracısı.
2. **Depolamayı eşleştirin.** Lesson 4 aracısı için, aşağıdakileri depolamak üzere hangi capability-host özelliğinin kullanılacağını listeleyin:
   aracının (a) sohbet geçmişi, (b) yüklenen çalışan dosyaları, (c) vektör gömmeleri.
3. **Bir onay iş akışı tasarlayın.** Aracıya varsayımsal bir "Jira bileti oluştur" MCP aracı ekleyin.
   Ne `approval_mode` kullanırdınız ve neden?
4. **Maliyet dengesi.** Yoğun trafikli bir aracı için temel kurulumdan
   standart kuruluma geçmenin maliyet etkileri hakkında iki veya üç cümle yazın.
5. **Bir senaryoyu sınıflandırın: istem aracısı, istem aracısı + Copilot harness veya barındırılan aracı.**
   Şunlar için seçim yapın: (a) desteklenen arama araçlarını kullanan bir SSS, (b) beceriler ve kabuk komutlarıyla dosyaları araştıran yalnızca önizleme aşamasındaki
   bir deneme ve (c) özel ara yazılım, onaylar ve uzmanlara devir içeren bir üretim işe alım iş akışı. Düzenlemeden kimin sorumlu olduğunu ve nedenini açıklayın;
   Microsoft Copilot harness
   önizlemesinin **(Foundry'de)** neden üretim için uygun bir seçim olmadığını belirtin.

---

## Kaynaklar

- [Standart kurulum için Bicep şablonu ve ön koşullar](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability host'lar — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standart aracı kurulumu (yerleşik kurumsal hazırlık)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Kendi kaynaklarınızı kullanın](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Aracı ortamınızı kurun (temel ve standart karşılaştırması)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Foundry Agent Service için özel ağ iletişimi ayarlama](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Projenize bağlantı ekleme](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP sunucusu](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service'e genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'te istem aracıları](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [İstem aracılarıyla Microsoft Copilot harness kullanma (önizleme)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness duyurusu ve barındırılan aracılarda dayanıklılık](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio'da Microsoft Copilot harness tarafından desteklenen aracılar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot için bildirim temelli ve özel altyapı aracılarını karşılaştırma](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework'ü Foundry Agent Service ile tümleştirme](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Uzun süre çalışan barındırılan aracılarda dayanıklılık](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service için ağ seçenekleri](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Kendi AKS kümenizde barındırılan aracı (önizleme)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — bkz. [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio'daki harness'ler](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Copilot Studio'da Microsoft Copilot harness'e yükseltme (önizleme)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Temizleme:** Özel bir laboratuvar sağladıysanız kaynaklarını gözden geçirin ve laboratuvarın
kaynak grubunu işiniz bittiğinde silin. Yalnızca aracıyı silmek, BYO
arama, veritabanı, depolama veya izleme kaynaklarının faturalandırılmasını durdurmaz. Paylaşılan kaynakları silmeyin.

**Önceki:** [Lesson 4 — Aracı dağıtımı](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Sonraki:** [Lesson 6 — Microsoft Araç Kutusu](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->