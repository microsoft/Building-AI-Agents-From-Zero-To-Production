# Ders 1&#58; Yapay Zekâ Aracısı Tasarımı

Bu derste, bir geliştiricinin işteki ilk haftası için bir asistan tasarlayacaksınız&#46; Aracı türünü seçecek, uzmanlar arasındaki yönlendirmeden kimin sorumlu olacağına karar verecek ve her işe alıştırma görevini ihtiyaç duyduğu araçlar ve verilerle eşleştireceksiniz&#46;

> **Kursa başlamadan önce.** Bu ilk ders kavramsaldır; çalıştırılacak kod yoktur&#46;
> Ders [2](../lesson-2-agent-development/README.md) itibarıyla şunlara ihtiyacınız olacak&#58; **Azure
> aboneliği** ve **Microsoft Foundry**, erişimi olan, dağıtılmış bir **`gpt-5.1` model**
> (`gpt-5-codex` kodlama görevleri için), **Python 3.12+**, ve **Azure CLI**
> (`az login`)&#46; Tam liste ve bağlantılar için kurs README dosyasındaki [İhtiyaç Duyacaklarınız](../README.md#what-you-need) bölümüne bakın; burada tam
> liste ve bağlantılar yer alıyor&#46;

## Yapay Zekâ Aracıları Nedir?

![Yapay Zekâ Aracıları Nedir?](../../../translated_images/tr/what-are-ai-agents.47a544a1d03481ab.webp)

Bir aracı, bir görevi nasıl yerine getireceğine karar vermek için bir model ve talimatlar kullanır&#46; Örneğin, yeni bir çalışan “Ekibimi kim yönetiyor?” diye sorduğunda, çalışan aracısı tahminde bulunmak yerine yanıtı aramalıdır&#46;

- **Model ve talimatlar:** Model isteği yorumlar; talimatları ise görevini ve dizine ne zaman başvuracağını açıklar&#46;
- **Araçlar:** Bir araç, aracının dosya aramak veya açık sorunları öğrenmek için bir API&#39;ye başvurmak gibi, modelin dışında bir işlem yapmasını sağlar&#46;
- **Konuşma durumu:** Durum, turlar arasındaki bağlamı taşır&#46; Ayrı konuşmalar arasında bir şeyi hatırlamak için açık bir depolama ve alma tasarımı gerekir; bu kendiliğinden gerçekleşmez&#46;

## Aracı türü seçme

Araçları seçmeden önce, aracının ne kadarından sorumlu olmanız gerektiğine karar verin&#46; Microsoft, her platformdaki aracı
türlerini açıklar; bu nedenle Foundry istem aracısı ile Microsoft 365 bildirimsel aracısı
birbirinin yerine kullanılabilecek adlar değildir&#46; Şu üretim sorusuyla başlayın&#58; **orkestrasyon ve çalışma zamanının sahibi kim
— Microsoft mu, siz mi??** Orkestrasyon; bir sonraki model çağrısını, aracı, uzmanı veya onay adımını seçen mantıktır&#46;
Yönetilen barındırma, bu mantığın mutlaka Microsoft&#39;a ait olduğu anlamına gelmez&#58; barındırılan bir aracı, kodunuzu Foundry tarafından yönetilen altyapıda çalıştırır&#46;
mantık&#58; barındırılan bir aracı, kodunuzu Foundry tarafından yönetilen altyapıda çalıştırır&#46;

### Platform ve sahiplik sınırından başlayın

Varsayılan olarak en esnek seçeneği seçmek yerine, kontrol düzeyini işe alıştırma senaryonuzla eşleştirmek için bu genel bakışı kullanın&#46;
seçmek yerine&#46;

| Platform ve seçenek | Sağladığınız şey | Orkestrasyon ve yürütmenin sahibi kim? | Şu durumda seçin |
|---|---|---|---|
| **Foundry Agent Service&#58; istem aracısı** | Sürümlenmiş bir yapılandırma olarak kaydedilen model, talimatlar ve desteklenen araçlar | Foundry aracıyı çalıştırır, modelini ve araçlarını koordine eder; siz de Responses API üzerinden çağırırsınız | Görev için talimatlar ve desteklenen araçlar yeterlidir; özel çalışma zamanı kodu gerekmez |
| **Foundry Agent Service&#58; ses tabanlı istem aracısı** | Ses aracısının yapılandırması | Foundry orkestrasyonu yönetir; istemciler Voice Live üzerinden bağlanır | Ses orkestrasyonunu barındırmadan gerçek zamanlı konuşmalı etkileşime ihtiyaç duyarsınız |
| **Foundry Agent Service&#58; barındırılan aracı** | Kapsayıcı olarak paketlenmiş kodunuz ve çerçeveniz | Uygulama mantığının sahibi sizsiniz; Foundry uç noktayı, kimliği, ölçeklendirmeyi, oturumları ve gözlemlenebilirliği sağlar | Özel orkestrasyon, ara yazılım, durum, dallanma, insan onayları veya çok aracılı akışlara ihtiyaç duyarsınız |
| **Microsoft 365 Copilot&#58; bildirimsel aracı** | Talimatlar, bilgi ve eylemler | Copilot, ek bir altyapı barındırma motoru olmadan orkestratörünü ve modellerini sağlar | Copilot&#39;u mevcut orkestrasyonu ve Microsoft 365 denetimleri içinde genişletmek istersiniz |
| **Microsoft 365 Copilot&#58; özel motor aracısı** | Modelleriniz ve orkestrasyonunuz | Motorun sahibi sizsiniz ve barındırmayı Microsoft 365 dışında düzenlersiniz | Karmaşık veya otonom iş akışlarına ya da aracılar arası işbirliğine ihtiyaç duyarsınız |

Bu kursta **Microsoft Foundry**. Barındırılan bir aracı; Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK veya başka bir çerçeve kullanabilir&#46; Kapsayıcı, dağıtım sınırıdır;
belirli bir orkestrasyon kitaplığını kullanma zorunluluğu değildir&#46; Barındırılan aracılar için uzun süreli dayanıklılık
28 Ekim 2026&#39;da **genel kullanıma sunuldu&#46;**. Bu kullanılabilirlik, her
uygulamanın otomatik olarak dayanıklı olduğu anlamına gelmez&#58; tasarımınızda kurtarma ve yinelenen işlem yönetimine yer verin&#46;

Başka bir seçenek de **Responses API&#39;yi doğrudan çağırmaktır;** bu durumda uygulamanız
tanımı üstlenir ve kaydedilmiş bir aracı kaynağına ihtiyaç duymaz&#46; Bu yaklaşımı, sürümlenmiş bir
istem aracısı veya barındırılan bir uygulama dağıtmakla karıştırmayın&#46; Foundry bildirimsel iş akışlarının (önizlemesi) 1 Aralık 2026&#39;da
sona erdi&#46; **Yeni özel iş akışları için**; kod tabanlı orkestrasyonla, barındırılan bir aracıda Microsoft Agent Framework&#39;ü kullanın&#46;
kod tabanlı orkestrasyonla, barındırılan bir aracıda Microsoft Agent Framework&#39;ü kullanın&#46;

### Microsoft Copilot harness&#39;ı bir çalışma zamanı seçeneği olarak değerlendirin

Microsoft tarafından yönetilen **Microsoft Copilot harness** bir aracı döngüsü sağlar&#46; İş ilerledikçe adımları seçer,
araçları çağırır, yeniden kullanılabilir becerileri uygular, korumalı alandaki dosyalarla çalışır ve
sınırları belirlenmiş işleri yerleşik alt aracılara devreder&#46; Bu, dördüncü bir Foundry aracı türü değildir&#46;

Foundry&#39;de harness, **28 Ekim 2026&#39;da genel önizlemeye girdi&#46;**. Bunu, ekibinizin döngüyü işletmesini gerektirmeden çok adımlı araç, beceri, dosya veya komut işlerine ihtiyaç duyan bir
**istem aracısı** için seçin&#46;
Kaynak, aracıya özgü Responses API uç noktası üzerinden çağrılan bir istem aracısı olarak kalır&#46; Yetenekleri arasında dosya sistemi, kabuk, web&#39;den veri alma ve alt aracı
araçları;
klasörler halinde paketlenmiş beceriler ve uyumlu MCP araçları bulunur&#46; Her konuşmanın `SKILL.md` ayrı bir korumalı alan çalışma alanı vardır&#46;
ayrı bir korumalı alan çalışma alanı vardır&#46;

> **Önemli nokta:** Foundry&#39;de Microsoft Copilot harness&#39;ını yalnızca **(önizleme)** sırasında
> aracıyı oluştururken seçin; mevcut bir aracıyı değiştirmek desteklenmez&#46; Kendi modelinizi getirme,
> bu çalışma zamanında desteklenmez&#46; Microsoft, önizlemenin üretim iş yüklerinde kullanılmasını önermez&#46;

İki çalışma zamanını, [kaydedilmiş aracı laboratuvarında](../lesson-2-agent-development/saved-agents/README.md):
karşılaştırın&#58; önce varsayılan istem aracısından bir kontrol listesi isteyin, ardından harness&#39;tan bir listeyi kaydetmesini ve sonraki turda okumasını isteyin&#46;

Copilot Studio da standart harness&#39;ının yanında Microsoft Copilot harness&#39;ını sunar&#46;
Doğal dilde yazım **(önizlemesi)** açık konu yazımının yerini alır; beceriler
istem araçlarının, kancalar da yaşam döngüsü davranışları için konuların yerini alır&#46; Yerel Code Interpreter ve bellek
özelliklerini içerir; **(önizlemesi)**, kullanıma dayalı ücretlendirmeyle **Copilot Credits**.
Studio yükseltme **(önizlemesi)** standart bir aracıdan yeni bir harness aracısı oluşturabilir;
Foundry&#39;nin seçim kısıtlamalarının platformlar arasında aynı şekilde geçerli olduğunu varsaymayın&#46;

### Üretim kararlarını birbirinden ayrı tutun

Desteklenen davranış yeterliyse Microsoft tarafından yönetilen bir döngü seçin&#46; Çerçeve, orkestrasyon, ara yazılım, bağımlılıklar veya süreç modeli üzerinde
söz sahibi olmanız gerekiyorsa barındırılan bir aracı seçin&#46;
Her iki durumda da dağıtımdan önce kimlikleri, araç izinlerini, onay sınırlarını, izlemeyi ve maliyeti gözden geçirin&#46;
Yönetilen bir çalışma zamanı, araçlarınızın yaptıklarına ilişkin sorumluluğunuzu ortadan kaldırmaz&#46;

Microsoft 365 kullanıcıları için bildirimsel aracılar, Microsoft 365 güvenlik, uyumluluk ve
Sorumlu Yapay Zekâ denetimlerini devralır&#46; Özel motor aracılarında kontrol sizdedir, ancak motorunuzun güvenlik
ve uyumluluk sorumlulukları size aittir&#46; Foundry aracıları Microsoft
Teams ve Microsoft 365 Copilot&#39;ta da yayımlanabilir&#58; kullanıcıların aracıyla nerede karşılaştığı, motorunun sahibinin kim olduğunu belirlemez&#46;

> **Önemli nokta:** Karar döngüsünü Microsoft&#39;un çalıştırmasını mı istiyorsunuz? Bildirimsel aracı veya Foundry
> istem aracısını seçin; Foundry&#39;deki Copilot harness&#39;ının **(önizlemesini)** yalnızca önizleme koşullarını kabul ettikten sonra değerlendirin&#46; Bu döngünün sahibi olmanız mı gerekiyor? Özel motor aracısı veya Foundry barındırılan aracısını seçin&#46;
> Bu döngünün sahibi olmanız mı gerekiyor? Özel motor aracısı veya Foundry barındırılan aracısını seçin&#46;

### Bu kursta neden barındırılan bir aracı kullanılıyor?

Geliştirici Oryantasyon Aracınız şu sorumlulukları kapsar&#58; **Çalışan Arama,**, **Görev Önerisi** ve
**Kod Asistanı&#46;** Microsoft Agent Framework, sabit bir yönetilen döngüye bağlı kalmak yerine yönlendirme,
devirler ve çok aracılı orkestrasyon üzerinde söz sahibi olmanızı sağlar&#46; **İşte
4&#46; Derste barındırılan bir aracı dağıtılmasının nedeni bu&#46;.** Bu dağıtım, uzmanların yer aldığı iş akışının tamamıyla değil; çalışan arama, öğrenme ve kodlamayı kapsayan, araç kullanan tek bir
aracıyla başlar&#46; 2–3&#46; Derslerde devirler öğretilir, 7&#46; Derste ise ağ bağlantılı eşler eklenir&#46; Barındırılan bir aracı, özel
orkestrasyona geçiş yolunu korurken barındırma altyapısını kendiniz yönetmenizi gerektirmez&#46;
orkestrasyona geçiş yolunu korurken barındırma altyapısını kendiniz yönetmenizi gerektirmez&#46;

## Yapay Zekâ Aracısı Kullanım Senaryomuz

![Ne Geliştiriyoruz?](../../../translated_images/tr/what-are-we-building.1ff3b9a752eb8570.webp)

Bu kursta, yeni geliştiricilerin Yapay Zekâ Aracısı Geliştirme Ekibimize katılmasına yardımcı olan bir yapay zekâ aracısı uygulaması geliştireceğiz&#46;!

Herhangi bir geliştirme çalışmasına başlamadan önce, başarılı bir yapay zekâ aracısı uygulaması oluşturmanın ilk adımı, kullanıcılarımızın yapay zekâ aracılarımızla nasıl çalışmasını beklediğimize dair açık senaryolar tanımlamaktır&#46;

Bu uygulama için şu senaryolar üzerinde çalışacağız&#58;

**Senaryo 1**:  Kuruluşumuza yeni bir çalışan katılır ve katıldığı ekip ile ekiple nasıl bağlantı kurabileceği hakkında daha fazla bilgi edinmek ister&#46;

**Senaryo 2:** Yeni bir çalışan, üzerinde çalışmaya başlayabileceği en uygun ilk görevin ne olduğunu öğrenmek ister&#46;

**Senaryo 3:** Yeni bir çalışan, bu görevi tamamlamaya başlamak için öğrenme kaynakları ve kod örnekleri edinmek ister&#46;

## Araç ve Hizmetleri Belirleme

Bu senaryoları oluşturduğumuza göre, sıradaki adım bunları yapay zekâ aracılarımızın görevleri tamamlamak için ihtiyaç duyacağı araç ve hizmetlerle eşleştirmektir&#46;

Bu süreç, Bağlam Mühendisliği kapsamına girer; çünkü yapay zekâ aracılarımızın görevleri tamamlamak için doğru bağlama doğru zamanda sahip olmasını sağlamaya odaklanacağız&#46;

Bunu senaryo senaryo ele alalım ve her aracının görevini, araçlarını ve istenen sonuçlarını listeleyerek iyi bir aracı tasarımı uygulayalım&#46;

![Aracı Tasarımı](../../../translated_images/tr/agent-design.07edb7ae37f47803.webp)

### Senaryo 1 &#45; Çalışan Arama Aracısı

**Görev** &#45; Kuruluştaki çalışanlar hakkında işe başlama tarihi, mevcut ekip, konum ve son pozisyon gibi soruları yanıtlamak&#46;

**Araçlar** &#45; Mevcut çalışan listesi ve kuruluş şeması veri deposu

**Sonuçlar** &#45; Genel kuruluşla ilgili soruları ve çalışanlara ilişkin özel soruları yanıtlamak için veri deposundan bilgi alabilmek&#46;

### Senaryo 2 &#45; Görev Önerisi Aracısı

**Görev** &#45; Yeni çalışanın geliştirici deneyimine dayanarak, üzerinde çalışabileceği 1–3 sorun belirlemek&#46;

**Araçlar** &#45; Açık sorunları almak ve geliştirici profili oluşturmak için GitHub MCP Server

**Sonuçlar** &#45; Geliştiricinin yakın zamanda görünür olan commit&#39;lerini, belirttiği depodaki açık sorunlarla eşleştirmek&#46; Mevcut geçmiş öneri sunmak için çok kısaysa, eksik olanı açıklamak&#46;

### Senaryo 3 &#45; Kod Asistanı Aracısı

**Görev** &#45; “Görev Önerisi” aracısının önerdiği açık sorunları temel alarak, çalışanı destekleyecek kaynakları araştırmak, sunmak ve kod parçacıkları oluşturmak&#46;

**Araçlar** &#45; Kaynak bulmak için Microsoft Learn MCP; özel kod parçacıkları oluşturmak için bir kodlama modeli&#46;

**Sonuçlar** &#45; Ek kodlama yardımı istediğinizde iş akışı, kaynakları bulmak için Microsoft Learn MCP&#39;yi kullanır,
ardından açıklamalarla birlikte kod parçacıkları oluşturması için Kodlama Aracısına devreder&#46;
Sunulan kodlama örneği, modelle kod oluşturur; bu kodu Code
Interpreter&#39;da çalıştırmaz&#46;

## Aracı Uygulamamızın Mimarisini Tasarlama

Artık aracılarımızın her birini tanımladığımıza göre, her aracının göreve bağlı olarak birlikte ve ayrı ayrı nasıl çalışacağını anlamamıza yardımcı olacak bir mimari diyagram oluşturalım&#58;

![Aracı Mimarisi](../../../translated_images/tr/agent-architecture.4fd5efa371e77a3c.webp)

2&#46; Derste GitHub görev önericisi ayrı çalışır&#46; Önerilen bir sorunu araştırma veya kodlama konusunda yardım istiyorsanız bunu işe alıştırma iş akışına kopyalayın&#46; İş akışının kendisi çalışan, öğrenme ve kodlama uzmanları arasında yönlendirme yapar&#46;

## Sonraki Adımlar

Artık her aracıyı ve aracı sistemimizi tasarladığımıza göre, bu aracıların her birini geliştireceğimiz sonraki derse geçelim&#46;!

## Kaynaklar

- [Foundry Agent Service&#39;a genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service&#39;te istem aracıları](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [İstem aracılarıyla Microsoft Copilot harness&#39;ını kullanma (önizleme)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness duyurusu ve barındırılan aracılarda dayanıklılık](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio&#39;da Microsoft Copilot harness destekli aracılar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot için bildirimsel ve özel motor aracılarını karşılaştırma](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework&#39;ün Foundry Agent Service ile tümleştirilmesi](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry bildirimsel iş akışlarının kullanımdan kaldırılması ve geçiş](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Uzun süre çalışan barındırılan aracılarda dayanıklılık](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Sonraki:** [Ders 2 — Aracı Geliştirme](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->