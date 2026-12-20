# Ders 1: Yapay Zekâ Aracısı Tasarımı

Bu derste, bir geliştiricinin işteki ilk haftası için bir asistan tasarlayacaksınız. Aracı türünü seçecek, uzmanlar arasındaki yönlendirmeyi kimin yöneteceğine karar verecek ve her işe alıştırma görevini ihtiyaç duyduğu araçlar ve verilerle eşleştireceksiniz.

> **Kursa başlamadan önce.** Bu ilk ders kavramsaldır; çalıştırılacak kod yoktur.
> Şu dersten [Ders 2](../lesson-2-agent-development/README.md) itibaren şunlara ihtiyacınız olacak: **Azure
> aboneliği** ve buna erişim: **Microsoft Foundry**, dağıtılmış bir **`gpt-5.1` model**
> (`gpt-5-codex` kodlama görevleri için), **Python 3.12+**, ve **Azure CLI**
> (`az login`). Tam liste ve bağlantılar için bkz. [İhtiyaçlarınız](../README.md#what-you-need) bölümü, kursun README dosyasında
> yer alır.

## Yapay Zekâ Aracıları Nedir?

![Yapay Zekâ Aracıları Nedir?](../../../translated_images/tr/what-are-ai-agents.47a544a1d03481ab.webp)

Bir aracı, bir görevi nasıl yerine getireceğine karar vermek için model ve talimatlar kullanır. Örneğin, yeni bir çalışan “Ekibimi kim yönetiyor?” diye sorduğunda, çalışan aracısı yanıtı tahmin etmek yerine aramalıdır.

- **Model ve talimatlar:** Model isteği yorumlar; talimatları ise görevini ve dizine ne zaman başvuracağını açıklar.
- **Araçlar:** Bir araç, aracının model dışında dosya aramak veya bir API'den açık sorunları istemek gibi bir işlem yapmasını sağlar.
- **Konuşma durumu:** Durum, konuşma turları arasında bağlamı taşır. Ayrı konuşmalar arasında bir şeyi hatırlamak, açıkça tasarlanmış bir depolama ve geri alma mekanizması gerektirir; bu otomatik olarak gerçekleşmez.

## Aracı türü seçimi

Araçları seçmeden önce aracının ne kadarını sizin yönetmeniz gerektiğine karar verin. Microsoft, aracı
türlerini her platform içinde tanımlar; dolayısıyla Foundry istem aracısı ile Microsoft 365 bildirimsel aracısı
birbirinin yerine kullanılabilecek adlar değildir. Şu üretim sorusuyla başlayın: **orkestrasyonu
ve çalışma zamanını kim yönetiyor: Microsoft mu, siz mi?** Orkestrasyon, sıradaki model çağrısını,
aracı, uzmanı veya onay adımını seçen mantıktır. Yönetilen barındırma, bu mantığın mutlaka Microsoft tarafından
yönetildiği anlamına gelmez: barındırılan bir aracı, kodunuzu Foundry tarafından yönetilen altyapıda çalıştırır.

### Platform ve yönetim sınırıyla başlayın

Varsayılan olarak en esnek seçeneği seçmek yerine, bu genel bakışı kullanarak kontrol düzeyini
işe alıştırma senaryonuzla eşleştirin.

| Platform ve seçenek | Sizin sağladıklarınız | Orkestrasyonu ve yürütmeyi kim yönetir? | Şu durumlarda seçin |
|---|---|---|---|
| **Foundry Agent Service: istem aracısı** | Sürümlenmiş bir yapılandırma olarak kaydedilen model, talimatlar ve desteklenen araçlar | Foundry aracıyı çalıştırır, modelini ve araçlarını koordine eder; siz aracıyı Responses API üzerinden çağırırsınız | Görev, özel çalışma zamanı kodu olmadan talimatlar ve desteklenen araçlarla karşılanabiliyorsa |
| **Foundry Agent Service: ses tabanlı istem aracısı** | Ses aracısının yapılandırması | Foundry orkestrasyonu yönetir; istemciler Voice Live üzerinden bağlanır | Ses orkestrasyonunu barındırmadan gerçek zamanlı sesli etkileşime ihtiyacınız varsa |
| **Foundry Agent Service: barındırılan aracı** | Kapsayıcı olarak paketlenmiş kodunuz ve çerçeveniz | Uygulama mantığını siz yönetirsiniz; Foundry uç nokta, kimlik, ölçeklendirme, oturumlar ve gözlemlenebilirlik sağlar | Özel orkestrasyon, ara yazılım, durum, dallanma, insan onayları veya çok aracılı akışlara ihtiyacınız varsa |
| **Microsoft 365 Copilot: bildirimsel aracı** | Talimatlar, bilgi ve eylemler | Copilot, ek motor barındırma gerektirmeden kendi orkestratörünü ve modellerini sağlar | Copilot'u mevcut orkestrasyonu ve Microsoft 365 kontrolleri dahilinde genişletmek istiyorsanız |
| **Microsoft 365 Copilot: özel motor aracısı** | Modelleriniz ve orkestrasyonunuz | Motoru siz yönetir ve Microsoft 365 dışında barındırılmasını sağlarsınız | Karmaşık veya otonom iş akışlarına ya da aracılar arası iş birliğine ihtiyacınız varsa |

Bu kurs şunu kullanır: **Microsoft Foundry**. Barındırılan bir aracı Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK veya başka bir çerçeve kullanabilir; kapsayıcı dağıtım sınırıdır,
belirli bir orkestrasyon kitaplığını kullanma zorunluluğu değildir. Barındırılan aracılar için uzun süreli
dayanıklılık şu tarihte genel kullanıma sunuldu: **28 Ekim 2026**. Bu özelliğin sunulması her
uygulamayı otomatik olarak dayanıklı hâle getirmez: kurtarma ve yinelenen eylemlerin ele alınmasını tasarımınızda tutun.

Şunu çağırmak: **Responses API'yi doğrudan** uygulamanız tanımı
yönetiyor ve kaydedilmiş bir aracı kaynağına ihtiyaç duymuyorsa başka bir seçenektir. Bu yaklaşımı
sürümlenmiş bir istem aracısı veya barındırılan bir uygulama dağıtmakla karıştırmayın. Foundry bildirimsel iş akışları (önizleme) kullanımdan kaldırıldı
şu tarihte: **1 Aralık 2026**; yeni özel iş akışları için Microsoft
Agent Framework ile barındırılan bir aracıda kod tabanlı orkestrasyon kullanın.

### Microsoft Copilot harness'i bir çalışma zamanı seçeneği olarak değerlendirin

Şu bileşen: **Microsoft Copilot harness** Microsoft tarafından yönetilen bir aracı döngüsü sağlar. İş
ilerledikçe adımları seçer, araçları çağırır, yeniden kullanılabilir becerileri uygular, korumalı alandaki dosyalarla çalışır ve
sınırları belirlenmiş işleri yerleşik alt aracılara devreder. Dördüncü bir Foundry aracı türü değildir.

Foundry'de bu bileşen şu aşamaya geçti: **28 Ekim 2026'da genel önizleme**. Bunu şu tür için seçin:
**istem aracısı** ekibinizin döngüyü işletmesine gerek kalmadan birden çok adımda araç, beceri, dosya veya komut işlemleri
yapması gereken bir aracı. Kaynak, kendisine özgü Responses API
uç noktası üzerinden çağrılan bir istem aracısı olarak kalır. Yetenekleri arasında dosya sistemi, kabuk, web'den veri alma ve alt aracı
araçları, şu klasörlerde paketlenmiş beceriler: `SKILL.md` ve uyumlu MCP araçları bulunur. Her konuşmanın
ayrı bir korumalı çalışma alanı vardır.

> **Önemli nokta:** Foundry'de Microsoft Copilot harness'i **(önizleme)** yalnızca şu sırada seçin:
> aracıyı oluştururken; mevcut bir aracının değiştirilmesi desteklenmez. Kendi modelinizi getirme seçeneği bu
> çalışma zamanıyla desteklenmez. Microsoft, önizlemeyi üretim iş yükleri için önermez.

İki çalışma zamanını şu laboratuvarda karşılaştırın: [kaydedilmiş aracı laboratuvarı](../lesson-2-agent-development/saved-agents/README.md):
önce varsayılan bir istem aracısından kontrol listesi isteyin, ardından harness'ten bir liste kaydetmesini ve sonraki turda okumasını isteyin.

Copilot Studio da standart harness'in yanı sıra Microsoft Copilot harness'i sunar.
Doğal dilde oluşturma **(önizleme)** açık konu oluşturmanın yerini alır; beceriler
istem araçlarının, kancalar ise yaşam döngüsü davranışı için konuların yerini alır. Yerel Code
Interpreter ve bellek içerir **(önizleme)**, kullanıma dayalı faturalandırma birimi: **Copilot Credits**.
Studio'nun yükseltme özelliği **(önizleme)** standart bir aracıdan yeni bir harness aracısı oluşturabilir; Foundry'nin seçim
sınırlarının tüm platformlarda aynı şekilde geçerli olduğunu varsaymayın.

### Üretim kararlarını ayrı değerlendirin

Desteklenen davranış yeterliyse Microsoft tarafından yönetilen bir döngü seçin. Çerçeveyi,
orkestrasyonu, ara yazılımı, bağımlılıkları veya süreç modelini yönetmeniz gerekiyorsa barındırılan bir aracı seçin.
Her iki durumda da dağıtımdan önce kimlikleri, araç izinlerini, onay sınırlarını, izlemeyi ve maliyeti
gözden geçirin. Yönetilen bir çalışma zamanı, araçlarınızın yaptıklarına ilişkin sorumluluğunuzu ortadan kaldırmaz.

Microsoft 365 kullanıcıları için bildirimsel aracılar, Microsoft 365 güvenlik, uyumluluk ve
Sorumlu Yapay Zekâ kontrollerini devralır. Özel motor aracıları size kontrol sağlar ancak motorunuzun güvenlik
ve uyumluluk sorumluluklarını size bırakır. Foundry aracıları Microsoft
Teams ve Microsoft 365 Copilot'a da yayımlanabilir: kullanıcıların bir aracıyla nerede karşılaştığı, motorunu kimin yönettiğini belirlemez.

> **Önemli nokta:** Karar döngüsünü Microsoft'un çalıştırmasını mı istiyorsunuz? Bildirimsel bir aracı veya Foundry
> istem aracısı seçin; Copilot harness'i **(önizleme)** Foundry'de yalnızca
> önizleme koşullarını kabul ettikten sonra değerlendirin. Bu döngüyü yönetmeniz mi gerekiyor? Özel motor aracısı veya Foundry barındırılan aracısı seçin.

### Bu kurs neden barındırılan bir aracı kullanıyor?

Developer Onboarding Agent aracınız şu sorumlulukları kapsar: **Çalışan Arama**, **Görev Önerisi** ve
**Kod Asistanı** Microsoft Agent Framework, sabit bir yönetilen döngüye bağlı kalmak yerine bunların yönlendirmesini,
devirlerini ve çok aracılı orkestrasyonunu sizin yönetmenizi sağlar. **İşte
Ders 4'te barındırılan bir aracının dağıtılmasının nedeni budur.** Bu dağıtım, tam uzman iş akışı yerine çalışan arama,
öğrenme ve kodlamayı kapsayan tek bir araç kullanan aracıyla bilinçli olarak başlar; Ders 2–3
devirleri öğretir ve Ders 7 ağa bağlı eşleri ekler. Barındırılan bir aracı, barındırma altyapısını
kendiniz yönetmenizi gerektirmeden özel orkestrasyona giden bu yolu açık tutar.

## Yapay Zekâ Aracısı Kullanım Örneğimiz

![Ne Geliştiriyoruz?](../../../translated_images/tr/what-are-we-building.1ff3b9a752eb8570.webp)

Bu kursta, yeni geliştiricilerin Yapay Zekâ Aracısı Geliştirme Ekibimize katılım sürecine yardımcı olan bir yapay zekâ aracısı uygulaması geliştireceğiz!

Herhangi bir geliştirme çalışmasına başlamadan önce, başarılı bir yapay zekâ aracısı uygulaması oluşturmanın ilk adımı, kullanıcılarımızın aracılarımızla nasıl çalışmasını beklediğimize ilişkin net senaryolar tanımlamaktır.

Bu uygulama için şu senaryolarla çalışacağız:

**Senaryo 1**:  Kuruluşumuza katılan yeni bir çalışan, katıldığı ekip ve ekiple nasıl iletişim kurabileceği hakkında daha fazla bilgi edinmek istiyor.

**Senaryo 2:** Yeni bir çalışan, çalışmaya başlamak için kendisine en uygun ilk görevin ne olduğunu öğrenmek istiyor.

**Senaryo 3:** Yeni bir çalışan, bu görevi tamamlamaya başlamasına yardımcı olacak öğrenme kaynakları ve kod örnekleri toplamak istiyor.

## Araçları ve Hizmetleri Belirleme

Artık bu senaryoları oluşturduğumuza göre, sonraki adım bunları yapay zekâ aracılarımızın görevleri tamamlamak için ihtiyaç duyacağı araç ve hizmetlerle eşleştirmektir.

Bu süreç, Bağlam Mühendisliği kategorisine girer; çünkü yapay zekâ aracılarımızın görevleri tamamlamak için doğru zamanda doğru bağlama sahip olmasını sağlamaya odaklanacağız.

Bunu senaryo senaryo ele alalım ve her aracının görevini, araçlarını ve istenen sonuçlarını listeleyerek iyi bir aracısal tasarım yapalım.

![Aracı Tasarımı](../../../translated_images/tr/agent-design.07edb7ae37f47803.webp)

### Senaryo 1 - Çalışan Arama Aracısı

**Görev** - Kuruluştaki çalışanlar hakkında işe giriş tarihi, mevcut ekip, konum ve son pozisyon gibi soruları yanıtlamak.

**Araçlar** - Güncel çalışan listesi ve organizasyon şeması veri deposu

**Sonuçlar** - Kuruluş hakkındaki genel soruları ve çalışanlarla ilgili özel soruları yanıtlamak için veri deposundan bilgi alabilmek.

### Senaryo 2 - Görev Önerisi Aracısı

**Görev** - Yeni çalışanın geliştirici deneyimine dayanarak üzerinde çalışabileceği 1-3 sorun önermek.

**Araçlar** - Açık sorunları almak ve geliştirici profili oluşturmak için GitHub MCP Server

**Sonuçlar** - Bir geliştiricinin son görünür commit'lerini, belirttiği bir depodaki açık sorunlarla eşleştirmek. Kullanılabilir geçmiş öneride bulunmak için çok kısaysa eksik olanları açıklamak.

### Senaryo 3 - Kod Asistanı Aracısı

**Görev** - "Görev Önerisi" Aracısı tarafından önerilen açık sorunlara dayanarak çalışana yardımcı olacak kaynakları araştırıp sunmak ve kod parçacıkları oluşturmak.

**Araçlar** - Kaynakları bulmak için Microsoft Learn MCP; özel kod parçacıkları oluşturmak için bir kodlama modeli.

**Sonuçlar** - Ek kodlama yardımı isterseniz iş akışı, kaynakları bulmak için Microsoft Learn MCP'yi
kullanır, ardından açıklamalı kod parçacıkları oluşturması için işi Coding Agent'a devreder.
Sunulan kodlama örneği, modelle kod oluşturur; bu kodu Code
Interpreter'da çalıştırmaz.

## Aracı Uygulamamızın Mimarisini Tasarlama

Artık aracılarımızın her birini tanımladığımıza göre, göreve bağlı olarak her aracının birlikte ve ayrı ayrı nasıl çalışacağını anlamamıza yardımcı olacak bir mimari diyagramı oluşturalım:

![Aracı Mimarisi](../../../translated_images/tr/agent-architecture.4fd5efa371e77a3c.webp)

Ders 2'de GitHub görev önericisi ayrı çalışır. Önerilen bir sorunu araştırmak veya kodlamak için yardım istiyorsanız onu işe alıştırma iş akışına kopyalayın. İş akışının kendisi çalışan, öğrenme ve kodlama uzmanları arasında yönlendirme yapar.

## Sonraki Adımlar

Artık her aracıyı ve aracısal sistemimizi tasarladığımıza göre, bu aracıların her birini geliştireceğimiz sonraki derse geçelim!

## Kaynaklar

- [Foundry Agent Service'e genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'te istem aracıları](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot harness'i istem aracılarıyla kullanma (önizleme)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness duyurusu ve barındırılan aracı dayanıklılığı](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio'da Microsoft Copilot harness tarafından desteklenen aracılar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot için bildirimsel ve özel motor aracılarını karşılaştırma](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework'ün Foundry Agent Service ile tümleştirilmesi](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry bildirimsel iş akışlarının kullanımdan kaldırılması ve geçiş](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Uzun süre çalışan barındırılan aracılar için dayanıklılık](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Sonraki:** [Ders 2 — Aracı Geliştirme](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->