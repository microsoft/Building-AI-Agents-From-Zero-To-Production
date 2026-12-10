# Ders 5: Üretim Ortamında Barındırılan Aracılar — Depolama, Bellek ve Yönetişim

Ders [Ders 4'te](../lesson-4-agentdeployment/README.md) Geliştirici Oryantasyonu
Aracısını bir **Microsoft Foundry Barındırılan Aracısı** olarak dağıttınız ve önüne bir ChatKit ön yüzü koydunuz. Bu
ders şu soruyu yanıtladı: *"bir aracıyı nasıl kullanıma sunarım?"*. Bu ders, sıradaki soruları yanıtlıyor:
bir kuruluşta: **Aracımın verileri nerede depolanıyor? Bunları kim denetliyor? Uyumluluk,
ağ ve yönetişim gereksinimlerini nasıl karşılarım?**

Bu dersteki en önemli fikir, **Barındırılan Aracı** ile
**Yetenek Ana Bilgisayarı** arasındaki farktır — kolayca karıştırılabilen ancak birbirinden tamamen farklı
sorunları çözen iki kavram.

## Öğrenme Hedefleri

Bu dersin sonunda şunları yapabileceksiniz:

- Bir **Barındırılan Aracının** neler sağladığını (Microsoft tarafından yönetilen yürütme ortamını) ve neleri **sağlamadığını açıklamak**.
- Bir **Yetenek Ana Bilgisayarının** ne olduğunu ve tam olarak ne zaman gerektiğini açıklamak.
- Şunlar arasında seçim yapmak: **temel aracı kurulumu** (Microsoft tarafından yönetilen depolama) ve **standart aracı kurulumu**
  (kendi Azure kaynaklarınızı kullanma).
- Şunların nasıl **konuşma geçmişi, dosya yüklemeleri ve vektör depolarının** kalıcı olarak saklandığını ve bunları kendi Azure Cosmos DB, Azure Storage ve Azure AI Search kaynaklarınıza
  nasıl yönlendireceğinizi anlamak.
- Yönetişim denetimlerini uygulamak: veri egemenliği, özel ağ iletişimi ve **Barındırılan MCP aracı onayı**.

---

## Ön Koşullar

1. Tamamlanan [Ders 4](../lesson-4-agentdeployment/README.md) — barındırılan bir aracıyı dağıtmış olmanız gerekir.
2. Bir **Microsoft Foundry** projesi ve kaynak oluşturma iznine sahip bir Azure hesabı
   (Cosmos DB, Storage, Azure AI Search) ve abonelikte roller atama/kaynak grubu.
3. **Azure CLI** kimlik doğrulaması yapılmış: `az login` (ve `az account set --subscription <id>` birden fazla
   aboneliğiniz varsa).
4. **Azure Developer CLI** (`azd`) kurulu olmalı — standart kurulum sağlama akışı için kullanılır.
5. **Python 3.12+** ve kurs bağımlılıkları yüklenmiş olmalı (`pip install -r ../requirements.txt`).
6. Güncel, kullanım dışı bırakılmamış bir model dağıtımı (örneğin `gpt-5.1`). Kullanımdan kaldırılmış GPT-4o'dan kaçının / GPT-4.1.

> Bu ders ağırlıklı olarak kavramsaldır ve denetim düzlemine odaklanır. Herhangi bir kaynak
> sağlamadan baştan sona okuyabilir, ardından yapılandırmaya hazır olduğunuzda uygulamalı alıştırmaları
> standart kurulum için kullanabilirsiniz.

---

## 1. Barındırılan Aracılar: Foundry sizin için neleri yönetir

Bir **Barındırılan Aracı** yürütme ortamı *tamamen* Microsoft tarafından yönetilen
Foundry Aracı Hizmeti'ndeki bir aracıdır. Barındırılan bir aracıyı (Ders 4'te yaptığınız gibi)dağıttığınızda Foundry şunları sağlar:

- **İşlem gücü** — aracı kodunuzu ve araçlarınızı çalıştıran çalışma zamanı.
- **Ölçeklendirme** — yük arttıkça veya azaldıkça çoğaltmalar ölçeklenir (bkz. `agent.yaml` `scale` Ders 4).
- **Kimlik** — aracının Azure'da gizli bilgiler olmadan kimlik doğrulaması yapmasını sağlayan yönetilen kimlik.
- **Gözlemlenebilirlik** — izleme ve telemetri (bkz. Ders 3'ün gözlemlenebilirlik bölümü).
- **Oturum yönetimi** — iş parçacıkları/konuşmalar; böylece çok turlu sohbetler önceki turları "hatırlar".

> **Önemli nokta:** Bir **Yetenek Ana Bilgisayarı** yapılandırmanız gerekmez; yalnızca bir *Barındırılan* Aracıyı çalıştırmak için
> . Barındırılan bir aracı, Microsoft tarafından yönetilen altyapıda kutudan çıktığı gibi çalışır.

---

## 2. Barındırılan Aracılar ve Yetenek Ana Bilgisayarları

**Barındırılan Aracılar ile Yetenek Ana Bilgisayarları farklı sorunları çözer.**

**Barındırılan Aracılar** işlem gücü, ölçeklendirme,
kimlik, gözlemlenebilirlik ve oturum yönetimi dâhil olmak üzere Microsoft tarafından yönetilen yürütme ortamını sağlar. Bunları çalıştırmak için **bir** Barındırılan Aracı
yeterlidir; Yetenek Ana Bilgisayarlarına gerek yoktur.

**Yetenek Ana Bilgisayarları** yalnızca Aracı Hizmeti'nin **müşteriye ait
kaynakları** Microsoft tarafından yönetilen depolama yerine kullanmasını istediğinizde gerekir. Varsayılan
Microsoft tarafından yönetilen depolama, vektör araması ve konuşma kalıcılığı sizin için uygunsa, **Yetenek Ana Bilgisayarı
yapılandırmanız gerekmez.**

Kuruluşunuzun **veri egemenliği, özel ağ iletişimi, uyumluluk denetimleri veya
verilerin kendi Azure Cosmos DB, Azure Storage Hesabı ve Azure AI Search kaynaklarınızda depolanması**, gerekiyorsa,
Aracı Hizmeti'ni bu kaynaklara bağlamak için Yetenek Ana Bilgisayarlarını yapılandırırsınız.

Tek cümleyle:

> Bir **Barındırılan Aracı** aracınızın *nerede çalıştığıyla ilgilidir*. Bir **Yetenek Ana Bilgisayarı** ise aracınızın verilerinin *nerede
> bulunduğuyla ilgilidir*.

| Konu | Barındırılan Aracı | Yetenek Ana Bilgisayarı |
|---------|--------------|-----------------|
| İşlem gücü / ölçeklendirme / kimlik | ✅ Sağlanır | — |
| Gözlemlenebilirlik / izleme | ✅ Sağlanır | — |
| Konuşma ve iş parçacığı oturum yönetimi | ✅ Sağlanır | Depolandığı konumu *yönlendirir* |
| Konuşma geçmişinin depolandığı yer | Varsayılan olarak Microsoft tarafından yönetilir | Azure Cosmos DB'niz |
| Yüklenen dosyaların depolandığı yer | Varsayılan olarak Microsoft tarafından yönetilir | Azure Storage Hesabınız |
| Vektör katıştırmalarının depolandığı yer | Varsayılan olarak Microsoft tarafından yönetilir | Azure AI Search'ünüz |
| Aracı çalıştırmak için gerekli mi? | ✅ Evet (aracı *barındıran* ana bilgisayardır) | ❌ Hayır — isteğe bağlı |
| Veri egemenliği için gerekli mi? / Kendi depolamanızı kullanma? | ❌ Tek başına yeterli değil | ✅ Evet |

---

## 3. Temel ve standart aracı kurulumu

Foundry, iki veri yapılandırmasını **temel** ve **standart** aracı kurulumu olarak tanımlar.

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

### Temel kurulumda kalmanız gereken durumlar (Yetenek Ana Bilgisayarı gerekmez)

- Geliştirme, prototip oluşturma ve test.
- Microsoft tarafından yönetilen depolamanın veri işleme politikanıza uyduğu iç araçlar.
- En az altyapıyla çalışan bir araca en hızlı şekilde ulaşmak istiyorsunuz.

### Standart kuruluma ihtiyaç duyduğunuz durumlar (Yetenek Ana Bilgisayarları)

- **Veri egemenliği** — tüm aracı verileri Azure aboneliğinizde/ve bölgenizde kalmalıdır.
- **Güvenlik denetimi** — kendi depolama hesaplarınızı, veritabanlarınızı ve arama hizmetlerinizi kullanmalısınız.
- **Uyumluluk** — verilerin nerede bulunduğuna ilişkin mevzuat veya kuruluş gereksinimleriniz vardır.
- **Özel ağ iletişimi** — trafik sanal ağınızın içinde kalmalıdır (Kendi sanal ağınızı kullanma).

> **Microsoft'un önerisi:** standart ve *temel* kurulumlar için ayrı Foundry hesapları/ve projeleri
> kullanın. Aynı Foundry hesabında farklı kurulum türlerini karıştırmaktan kaçının.

---

## 4. Yetenek Ana Bilgisayarları nasıl çalışır

Bir **Yetenek Ana Bilgisayarı** şu kapsamların **ikisinde**: de yapılandırdığınız bir alt kaynaktır: Foundry **hesabı**
ve Foundry **projesi.**. Aracı Hizmeti'ne aracı verilerinin nerede depolanacağını ve işleneceğini bildirir:
konuşma geçmişi, dosya yüklemeleri ve vektör depoları.

En önemli iki kural:

1. **Önce hesap, sonra proje.** Hesap düzeyinde bir yetenek ana bilgisayarı zaten yoksa proje yetenek ana bilgisayarı oluşturamazsınız.
   önce bir hesap düzeyinde yetenek ana bilgisayarı bulunmalıdır.
2. **Yapılandırma devralınmaz.** Aracı Hizmeti'nin **proje** yetenek ana bilgisayarını
   hangi depolama, konuşma ve/vektör/kaynaklarını kullanacağına karar vermek için gerçekten okuduğunu unutmayın. Hesap düzeyindeki
   bağlantılar *otomatik olarak* bir proje tarafından kullanılmaz — proje yetenek ana bilgisayarı bunlara açıkça
   başvurmalıdır.

### Standart kurulum için gereken bağlantılar

Yetenek ana bilgisayarları, Foundry hesabınızda **oluşturulan ve** (Foundry hesabınızda/veya projenizde bulunan) Azure kaynaklarını gösteren bağlantılara
başvurur:

| Yetenek ana bilgisayarı özelliği | Depoladığı veriler | Azure kaynağınız |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Aracı tanımları + konuşma geçmişi | Azure Cosmos DB |
| `storageConnections` | Dosya yüklemeleri / blob depolama | Azure Storage Hesabı |
| `vectorStoreConnections` | Bilgi getirme için vektör katıştırmaları/arama | Azure AI Search |
| `aiServicesConnections` *(isteğe bağlı)* | Kendi model dağıtımlarınız | Azure OpenAI |

Her bağlantıda şu bilgiler bulunmalıdır: `authType`, `category`, `target` (hizmetin **uç nokta URL'si**, kaynak
kimliği değil)ve `metadata.ResourceId` (tam Azure kaynak kimliği) doldurulmalıdır; aksi hâlde Aracı Hizmeti
çalışma zamanında kaynağı bulamaz.

### Yetenek ana bilgisayarlarını yapılandırma (denetim düzlemi)

Yetenek ana bilgisayarları şu anda **Azure Resource Manager REST API** (aracılığıyla yönetilmektedir; henüz yetenek ana bilgisayarı yönetimi için bir
SDK yoktur). Önce **hesap** yetenek ana bilgisayarını oluşturun:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Ardından bağlantılarınıza başvuran **proje** yetenek ana bilgisayarını oluşturun:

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

> **Hatırlanması gereken kısıtlamalar:**
> - **Her kapsam için bir yetenek ana bilgisayarı.** Aynı kapsamda ikinci bir tane oluşturma girişimi şu sonucu verir: `409 Conflict`.
> - **Güncelleme yapılamaz.** Yapılandırmayı değiştirmek için yetenek ana bilgisayarını **silip yeniden oluşturmanız** gerekir.
> - **Silme işlemi yıkıcıdır.** Bir yetenek ana bilgisayarını silmek, aracıların işaret ettiği dosyalara,
>   konuşmalara ve vektör depolarına erişimini kaldırır.

### Çalıştığını doğrulayın

Yapılandırmadan sonra bir test konuşması yapın ve şunları doğrulayın:

- Konuşmalar **Azure Cosmos DB'nizde görünür.**.
- Yüklenen dosyalar **Azure Storage hesabınızda görünür.**.
- Vektör verileri **Azure AI Search dizininizde görünür.**.

---

## 5. Bellek ve bağlam yönetimi

"Oturum yönetimi" (Barındırılan Aracı özelliğidir;) "iş parçacıklarının depolandığı yer" ise (Yetenek Ana Bilgisayarı
konusudur; bu ikisi) bir araya gelerek aracınıza **bellek**:

- kazandırır. **Bir** (konuşma) iş parçacığı, sohbetin turlarını sıralı biçimde tutar. Responses API, çağrıları iş parçacıklarında
  bir araya getirir; `previous_response_id` (bunu Ders 4'teki duman testlerinde gördünüz).
- Temel **kurulumda**, iş parçacığı/konuşma durumu Microsoft tarafından yönetilen depolamada bulunur.
- Standart **kurulumda**, aynı durum **Azure Cosmos DB'nizde** şu aracılığıyla kalıcı olarak saklanır:
  `threadStorageConnections` — böylece dayanıklı, sorgulanabilir ve egemenliğiniz altındaki bir konuşma geçmişine sahip olursunuz.

Bu, "bir oturum içinde hatırlayan" bir aracı ile her konuşmanın kendi uyumluluk sınırlarınız içinde saklandığı bir kurumsal
sistem arasındaki farktır.

---

## 6. Yönetişim ve güvenlik kontrol listesi

Barındırılan bir aracıyı prototip aşamasından üretime geçirirken bu kontrol listesini kullanın:

- [ ] **Temel ve standart kurulum arasında karar verin** §3'teki soruları kullanarak — kararınızı belgeleyin.
- [ ] **Veri egemenliği:** gerekiyorsa, konuşma geçmişini depolamak üzere Yetenek Ana Bilgisayarlarını yapılandırın:
      (Cosmos DB'ye)dosyaları (Storage'a)ve vektörleri (AI Search'e) yönlendirin; veriler aboneliğinizin/bölgesinde kalmalıdır.
- [ ] **Özel ağ iletişimi:** standart kurulumda, Kendi Sanal Ağınızı Getirin özelliğiyle trafiği kısıtlayın
      böylece veriler ağınızın dışına çıkamaz (veri sızmasını önlemeye yardımcı olur).
- [ ] **RBAC:** en az ayrıcalık ilkesini uygulayın. Yetenek ana bilgisayarları oluşturmak için **Katkıda Bulunan** rolü
      Foundry hesabında gerekir; Azure kaynaklarınıza erişim atamak için **Kullanıcı Erişimi Yöneticisi**
      veya **Sahip**.
- [ ] **rolü gerekir.:** Barındırılan MCP aracı yönetişimi
      **onay modunu** (gözden geçirin)her MCP sunucusu için
- [ ] **ve aracınızın çağırabileceği tüm MCP sunucularını denetleyin. İncelenmemiş harici araçları üretim aracısına asla açmayın.:** Gözlemlenebilirlik/izlemenin ve (telemetrinin açık olduğunu doğrulayın) Ders 3'teki gibi; böylece araç çağrılarını denetleyebilirsiniz.
- [ ] **Maliyet:** Kendi kaynaklarınızı kullanma (Cosmos DB, AI Search, Storage) faturalandırılır; *kendi* aboneliğinizden —
      kapasitelerini ayarlayıp izleyin. Temel kurulumda depolama yönetilen hizmete dâhildir.

---

## 7. Barındırılan MCP araçları ve onay iş akışları

Ders 4'teki Geliştirici Oryantasyonu Aracısı zaten bir **Barındırılan MCP aracı** kullanıyor —
[Microsoft Learn MCP sunucusu](https://learn.microsoft.com/api/mcp) şu yöntemle eklenmiştir:

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model **Bağlam Protokolü ((MCP))** bir aracının tek tip bir arayüz üzerinden
harici araçları keşfetmesine ve çağırmasına olanak tanıyan açık bir standarttır. **Barındırılan MCP araçları** Foundry'nin bir MCP sunucusunu aracının
adına çağırmasına olanak tanır. Üretimde iki yönetişim denetimi önemlidir:

- **`approval_mode`** — bir insan/kullanıcının her araç çağrısını onaylamasının gerekip gerekmediğini denetler.
  - `never_require` Microsoft Learn gibi güvenilir, salt okunur bir sunucu için kullanışlıdır.
  - Yazma işlemi yapabilen **veya** hassas sistemlere erişebilen sunucular için, çağrının yürütülmeden önce
    incelenmesini sağlamak üzere onay isteyin. Bu, **onay iş akışınızdır**.
- **Sunucu izin listesi** — yalnızca incelediğiniz ve güvendiğiniz MCP sunucularına bağlanın. Bir MCP
  URL'sini diğer tüm üretim bağımlılıkları gibi değerlendirin.

> **Deneyin:** Ders 4'teki aracının ayarını değiştirerek `approval_mode` onay gerektirmesini sağlayın, yeniden dağıtın ve
> çalıştırılmadan önce araç çağrılarının onay için nasıl beklediğini gözlemleyin.

---

## Uygulamalı alıştırmalar

1. **Bir senaryoyu sınıflandırın.** Aşağıdakilerin her biri için *temel* mi yoksa *standart* kurulum mu gerektiğine karar verin ve gerekçelendirin:
   (a)) bir hackathon demosu, (b)) kişisel verileri işleyen bir sağlık hizmetleri oryantasyon asistanı, (c)) bir kurum içi
   SSS botu, (d)) tüm verileri bölge içinde tutması gereken bir banka aracısı.
2. **Depolamayı eşleştirin.** Ders 4'teki aracı için, hangi yetenek ana bilgisayarı özelliğinin şunları depolayacağını listeleyin:
   aracının (a)) sohbet geçmişi, (b)) yüklenen çalışan dosyaları, (c)) vektör katıştırmaları.
3. **Bir onay iş akışı tasarlayın.** Aracıya varsayımsal bir "Jira bileti oluştur" MCP aracı ekleyin.
   Hangi `approval_mode` ayarı kullanırdınız ve neden?
4. **Maliyet dengesi.** Yoğun trafikli bir aracı temel kurulumdan
   standart kuruluma geçirmenin maliyet etkileri hakkında iki veya üç cümle yazın.

---

## Kaynaklar

- [Yetenek ana bilgisayarları — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standart aracı kurulumu (yerleşik kurumsal kullanıma hazır olma özellikleri)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Kendi kaynaklarınızı kullanın](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Ajan ortamınızı ayarlayın (temel ve standart karşılaştırması)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Foundry Agent Service için özel ağı ayarlayın](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Projenize bağlantı ekleyin](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP sunucusu](https://learn.microsoft.com/training/support/mcp)
- [Model Bağlamı Protokolü](https://modelcontextprotocol.io/)

---

**Önceki:** [Ders 4 — Ajan dağıtımı](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Sonraki:** [Ders 6 — Microsoft araç kutusu](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->