# Değişiklik Günlüğü

... ile ilgili kayda değer tüm değişiklikler **Building AI Agents from Zero to Production** burada belgelenmiştir.

Biçim şu kaynağa dayanmaktadır: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Bu kurs, sürümlenen bir yazılım paketi değil, sürekli gelişen bir müfredattır; bu nedenle girdiler, değişikliklerin yayımlandığı
tarihe göre gruplanır; anlamsal sürüm numarasına göre değil.

## 10 Aralık 2026

- Eklendi [Ders 8: Kendi AKS Kümenizde Barındırılan Aracılar](./lesson-8-hosted-agents-on-aks/README.md)
  için **önizleme** kendi AKS'nizi getirme seçeneği. Bu seçenek ne zaman tercih edilmeli, ortak çalışma
  modeli ve kimlikler, önizleme sınırlamaları (kaynak kodunun dağıtılamaması da dahil; dolayısıyla bir
  konteyner görüntüsü gerekir), ağ ve izinler ile dağıtım, çağırma ve izleme
  adımlarını kapsayan bir kılavuz. İçinde, `azure.yaml` kullanan
  `agentHosting`bir konteyner tabanlı örnek aracı ve AKS kümesini `aks_preflight.py` belgelenen gereksinimlere göre denetleyen çevrimdışı bir
  aracı bulunur. Yeni bir `aks-hosted-agents` beceri ve çevrimdışı testler de eklendi.
  Örnek aracı ve konteyner görüntüsü, AKS dışında canlı bir `gpt-5.1` dağıtımda çalıştırıldı.
  Küme sağlama, AKS'ye dağıtım ve izleme adımları Microsoft Learn'i ve resmî
  örneği izlemektedir ve baştan sona çalıştırılmamıştır; çünkü bunlar önizlemenin etkin olduğu bir abonelik ve
  ücretlendirilen Kata düğümleri gerektirir.
- Eklendi: [kaydedilmiş istem aracısı ve Microsoft Copilot harness laboratuvarı](./lesson-2-agent-development/saved-agents/README.md).
  Öğrenciler sürümlenmiş bir istem tanımını, konuşma başına
  dosya çalışma alanı sunan önizleme harness'ini ve mevcut barındırılan Python çalışma zamanını karşılaştırabilir. Harness örneği, kabuk komutlarını, web'den veri almayı veya alt aracıları etkinleştirmeden dosya okuma/ve yazmayı
  sağlar.
- Çalıştırılabilir örnekler uyumlu, sabitlenmiş SDK bileşenlerine güncellendi. DevUI kaydı,
  vektör deposu dizinlemesi, değerlendirme girdileri, barındırılan dağıtım, ChatKit konuşma yeniden oynatımı,
  kimliği doğrulanmış Toolbox keşfi ve A2A istek/yanıt işleme düzeltildi.
- Genişletildi: [kurs CI süreci](./README.md#validate-the-samples) bayt derlemesi ve değiştirilen belge
  bağlantılarının ötesine geçerek çalışma zamanı sözleşme testleri, ön uç denetimleri, Ders 4'ün barındırılan aracısını
  ve Ders 8'in AKS aracısını başlatan konteyner derlemeleri, azd tanım denetimleri ve bakımı yapılan tüm Markdown dosyalarının denetimi eklendi.
  Çekme istekleri ve haftalık çalıştırmalar Azure kimlik bilgisi gerektirmez. Ayrı bir elle yapılan duman testi, mevcut bir barındırılan, varsayılan istem veya yönetilen harness dağıtımını
  hedefleyebilir. GitHub Actions
  iş akışları, Ders 13'ün dağıtım ve değerlendirme şablonları da dahil olmak üzere actionlint ile lint işleminden geçirilir.
  İlk GitHub tarafından barındırılan çalıştırmada yerel çalıştırmaların bulamadığı iki hata ortaya çıktı: lychee 0.24 arşivi yeniden paketledi,
  bu nedenle bağlantı denetleyicisi `lychee-action` 2.9.0 sürümüne geçirildi; konteyner denetimleri
  artık tüm bağlantı hatalarında yeniden deniyor; çünkü Linux'taki Docker, konteyner içindeki sunucu dinlemeye başlayana kadar yayımlanmış bir bağlantı noktasına olan bağlantıyı sıfırlıyor.
  olabilir.
- Dependabot, GitHub Actions'ın yanı sıra sabitlenmiş yedi Python gereksinim kümesini, ChatKit
  ön ucunu ve temel konteyner görüntülerini de kapsayacak şekilde genişletildi. Güncellemeler,
  yedi günlük bekleme süresinin ardından haftalık çekme isteklerinde gruplanır; böylece birleştirilmeden önce kurs doğrulama iş akışı tarafından test edilir.
- Doğrulanmış araç zinciri şu sürümlere geçirildi: **azd 1.40.2** ve **Foundry agents extension 1.3.1**
  (önceki sürümler. Çekme istekleri bu sabitlenmiş sürümleri test eder. Haftalık çalıştırma ayrıca `1.0.0-beta.22`)derslerde öğretilen kurulum yolu olan
  azd'nin en yeni sürümünü ve `azd ext install microsoft.foundry`sürümünü de test eder; böylece yeni bir üst sürüm, öğrencilere ulaşmadan önce burada görünür. Bu
  paket
  `microsoft.foundry` Beta evaluations uzantısını içermez; bu uzantı
  (`azure.ai.evaluations`tarafından kullanılır `azd ai eval`) veya Beta dataset uzantısını; bu uzantı
  (`azure.ai.dataset`tarafından kullanılır `azd ai dataset`); bunlara ihtiyaç duyan dersler uzantıları açıkça yükler.
  Temiz kurulum çalıştırması, Ders 9'daki temizlik komutlarının, bu uzantı sabitlenene kadar
  belge denetimini geçemediğini gösterdi.
- Çevrimdışı depo sözleşme testleri eklendi (`tests/test_repository_contracts.py`). CI
  denetiminin kasıtlı olarak bozulmuş bir bildirim dosyasına karşı çalıştırılması, `azd ai agent doctor --local-only` aracının
  kod dağıtım giriş noktasının varlığını doğrulamadığını gösterdi; bu nedenle testler her azd tanımının proje
  klasörünü, giriş noktasını, Dockerfile dosyasını ve belgelenmiş değişkenlerini denetler. Ayrıca bir test paketi CI'ya
  bağlanmamışsa başarısız olur ve kaynak kodunu kullanımdan kaldırılmış modeller, eski istemciler, canlı tanımlayıcılar veya gizli bilgiler açısından tarar.
  Her kuralın, eşleşen değeri yazdırmadan, eklenmiş bir ihlal karşısında başarısız olduğu doğrulandı.
- Bir belge denetimi eklendi; `.github/scripts/check_azd_docs.py`bu denetim `azd` komutlarını
  Markdown örneklerinde ve GitHub Actions `run:` bloklarında yüklü CLI'nın `--help`karşısında çözümler ve
  bilinmeyen bir alt komut veya bayrakla karşılaşıldığında başarısız olur. CI'da
  `.github/azd-extensions.txt`sabitlenmiş uzantı sürümleriyle, haftalık olarak da en yeni sürümle çalışır; böylece yeniden adlandırılan bir bayrak
  öğrenciyle karşılaşmadan önce yakalanır. Yalnızca
  sabitlenmiş uzantıları içeren temiz bir azd yapılandırmasında yapılan son yerel çalıştırmada 337 komut (ve 64 farklı) eski komut olmadan denetlendi. Daha önce, altı eklenmiş hata içeren bir deneme
  belgesinde altı hatanın tamamı bildirildi.
- Model yaşam döngüsü belgelendi ve haftalık bir koruma denetimi eklendi. Microsoft Learn, `gpt-5-codex` kullanımdan kaldırılacağını
  17 Mart 2027'de ve `gpt-5.1` 13 Temmuz 2027'de kullanımdan kaldırılacağını listeliyor; bu nedenle kök README ve `AGENTS.md` artık bunu belirtiyor ve
  daha yeni bir modele nasıl geçileceğini açıklıyor. `.github/scripts/check_model_lifecycle.py` Learn'in
  kullanımdan kaldırma takvimini okur, kaynaklarda adı geçen tüm modelleri bulur, kullanımdan kaldırılmadan 180 gün önce uyarır ve
  60 gün kala başarısız olur. Çekme isteklerinde değil, haftalık zamanlamayla çalışır. Kurs modellerinin
  kendileri değiştirilmedi; bu tarihlerden önce hâlâ bir karar verilmesi gerekiyor.
- 1–7. Dersler canlı bir Microsoft Foundry projesinde çalıştırıldı (`gpt-5.1`) ve bu sırada bulunan sorunlar düzeltildi.
  Ders 7'nin istemcisi artık sunucuyu çağırmadan önce A2A Agent Card'ı okuyor ve sunucu artık son yanıtı
  tekrarlamıyor. Ders 4'ün barındırılan aracısına yönelik ilk canlı duman testi, konu dışı bir isteğe yanıt verdi; bu nedenle kapsam talimatları sıkılaştırıldı ve tüm duman testi grubu artık başarılı oluyor. Bir
  canlı duman testi grubu artık başarılı oluyor. Bir
  kişisel GitHub belirteci gerektiren Ders 2 örneği çalıştırılmadı; Ders 5'in kendi depolamanızı ve
  yetenek sunucusunu getirme adımları canlı ortamda çalıştırılmadı.
- Eklendi [Ders 9: Aracı İyileştirici](./lesson-9-agent-optimizer/README.md) (önizlemesi), beraberinde
  değerlendirme odaklı bir iyileştirme ve aday inceleme döngüsüyle. Canlı ortamda kazanan sürüm ölçülen
  puanı artırdı ancak küçük veri kümesine aşırı uyum gösterdi; bu nedenle ders, kullanımdan önce ayrılmış bir değerlendirme kümesiyle değerlendirme yapılmasını zorunlu kılıyor.
- Eklendi [Ders 10: Rutinler](./lesson-10-routines/README.md) (önizlemesi), zamanlanmış ve
  olay tetiklemeli aracı çalıştırmaları, çalıştırma geçmişi, yaşam döngüsü yönetimi ve temizleme ile. Tek seferlik ve beş dakikalık
  cron rutinleri canlı ortamda denendi; olay tetiklemeli yollar belgelendi ancak doğrulanmadı.
- Eklendi [Ders 11: Sesli Aracılar](./lesson-11-voice-agents/README.md), GA yönetilen ses
  yolunu ve gerçek zamanlı iletişim, telefon ve ilgili özelliklere ilişkin önizleme sınırlarını kapsıyor. Yazılı metin ve WAV
  istemcileri canlı ortamda denendi; temiz bir `azd deploy` kurulum ve mikrofon girişi hâlâ doğrulanmadı.
- Eklendi [Ders 12: Üretim İzleme](./lesson-12-production-monitoring/README.md),
  Application Insights izlerini, KQL'yi ve sürekli değerlendirmeyi kapsıyor. Son filtrelenmiş çalıştırmalar, hacim ve
  hata sorguları canlı ortamda yeniden çalıştırıldı ve sunucu tarafındaki aracı izlerini bir kez saydığı doğrulandı.
- Eklendi [Ders 13: Aracılar için CI/CD](./lesson-13-agent-cicd/README.md), GitHub Actions şablonlarıyla
  çevrimdışı çekme isteği denetimleri, hazırlık ortamı duman testleri, değerlendirme eşikleri, terfi ve geri alma için.
  Komutlar geçici bir projede yeniden çalıştırıldı; ne GitHub tarafından barındırılan bir çalıştırma ne de
  `azd pipeline config` çalıştırıldı.
- Eklendi [Ders 14: Bellek ve Beceriler](./lesson-14-memory-and-skills/README.md) (önizlemesi),
  konuşmalar arası belleği, kullanıcı yalıtımını, bellek silmeyi ve sürümlenmiş, yeniden kullanılabilir becerileri kapsıyor. SDK iş akışları canlı ortamda denendi;
  CLI işlemleri `azd ai skill` henüz doğrulanmadı.

## 2 Aralık 2026

### Eklendi
- **Aracı türü seçimi** Ders 1'e: Foundry istemi, ses tabanlı istem ve barındırılan aracılar;
  doğrudan Responses API çağrıları; Microsoft 365 Copilot bildirim temelli ve özel motorlu aracılar; ayrıca
  başka bir aracı türü değil, çalışma zamanı seçeneği olarak Microsoft Copilot harness'i.
- Ders 4–7'ye, Developer Onboarding Agent'ın neden barındırılan bir
  aracı kullandığını, araç kutularının aracı türlerini nasıl kapsadığını ve yerleşik alt aracıların ağ üzerinden bağlanan A2A eşlerinden nasıl ayrıldığını açıklayan kısa bağlantılar.
- Ders 5'e üretim karşılaştırması, çalışma zamanı yönetişimi kontrol listesi maddesi ve senaryo sınıflandırma alıştırması
  eklendi; her derse güncel kaynak bağlantıları da eklendi.

### Değiştirildi
- Güncelleme, Microsoft belgelerine göre doğrulandı; belgeler **2 Aralık 2026 tarihinde incelendi.**. Microsoft
  Copilot harness'i Foundry'de hâlâ **(önizleme aşamasında)**, ve yalnızca oluşturma sırasında seçilebilir;
  kendi modelinizi getirme desteği ve üretim kullanımı önerisi yoktur.
- Copilot Studio'nun yükseltme **(önizlemesi)**, bir
  standart aracısından yeni bir harness aracısı oluşturur; bu, Foundry'nin yalnızca oluşturma sırasında kullanılabilen çalışma zamanı seçeneğinden farklıdır.
- Eski kılavuz düzeltildi: **Azure AI User → Foundry User**, ücretsiz/her zaman açık izleme →
  olası ücretlerle açıkça yapılandırılan telemetri, geçiş sürüyor → hâlihazırda
  geçirilmiş örnek ve Code Interpreter iddiaları → yayımlanmış, yalnızca model kullanan kodlama örneği.
- Özel ağı temel/standart depolama seçeneğinden ayırdı: kendi sanal ağınızı getirme seçeneği
  her ikisini de destekler. Barındırılan Aracı ile Yetenek Sunucusu arasındaki ayrım korundu.
- Önceki Toolbox SDK alıntıları tarihsel veya açıklayıcı olarak işaretlendi ve güncel yönetim
  kılavuzuna bağlantı eklendi; kod örnekleri veya sabitlenmiş bağımlılıklar değiştirilmedi. Geçiş kılavuzunun
  güncel bağımlılık sürümlerini değil, Temmuz ayındaki SDK imzalarını kaydettiği açıklandı.
- Kök README'deki gelecekteki barındırma seçenekleri yer tutucusu, aracı türlerine genel bakışla değiştirildi ve
  GitHub Models'ın kullanımdan kaldırılmasına ilişkin kılavuz geçmiş zamanla güncellendi.
- Taşınmış ChatKit ve A2A kaynak bağlantıları onarıldı, programatik uç nokta yerine Learn MCP belgelerine bağlantı verildi ve
  Ders 4'ten mevcut olmayan bir uygulama planı girdisi kaldırıldı.

### Kullanımdan kaldırıldı / Kaldırıldı
- **Foundry bildirim temelli iş akışları (önizlemesi) 1 Aralık 2026'da kullanımdan kaldırıldı..** Microsoft Agent Framework ile barındırılan bir aracıda kod tabanlı
  orkestrasyon kullanın. Bu, Agent
  Framework iş akışlarının kullanımdan kaldırıldığı anlamına gelmez. Bkz. [hizmet geçişi kılavuzu](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` Temmuz 2026 tarihli bir SDK başvurusu olmaya devam ediyor; hizmet değişikliği kılavuzu değil.

## 13 Temmuz 2026

### Eklendi
- **Depoyu herkese açık paylaşım için hazırlama** — şu bölümler güçlendirildi: `.gitignore` özel bir
  Python / not defterleri / gizli bilgiler / işletim sistemi bölümü (ortam dosyası varyantları, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)izlenen tüm dosyalar korunurken. Bu `*.env.example`
  ek olarak eklendi `CHANGELOG.md`, bir `AGENTS.md` katkıda bulunanlar/aracı kılavuzu ve kurs becerisi
  dosyaları da eklendi.

### Değiştirildi
- Depo herkese açık paylaşım için hazırlandı: yayımlanmış belgelerdeki kişisel ve canlı ortama ait tanımlayıcılar
  ((hesap, proje, kaynak grubu ve kimlik adları) temizlendi) ve dahili
  modernizasyon/boşluk analizi raporu depodan çıkarıldı (; öğrencilere yönelik özeti bu
  değişiklik günlüğünde yer alıyor).

## [2026 Foundry modernisation]

Kursu
**Microsoft Foundry 2026** platformuyla uyumlu hâle getiren kapsamlı teknik, terminoloji ve müfredat yenilemesi. Bkz. `MIGRATION-GUIDE.md` kod düzeyindeki geçiş ayrıntıları.

### Eklendi
- **Ders 5 – Üretim için Barındırılan Aracılar** (`lesson-5-hosted-agents-production/`): Barındırılan Aracılar ile
  Yetenek Sunucuları, kendi Cosmos DB'nizi getirme / depolama / ve AI Search, bellek ve iş parçacığı kalıcılığı,
  barındırılan MCP onay iş akışları ve yönetişim kontrol listesi.
- **Ders 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): araçları bir kez tanımlayın ve merkezi olarak yönetin
  ; ayrıca çalıştırılabilir bir tüketim örneği (`toolbox_agent.py`) bir araç kutusuna
  tek bir MCP uç noktası üzerinden erişir.
- **Ders 7 – Çoklu Aracı ve A2A** (`lesson-7-multi-agent-a2a/`): açık
  Aracıdan Aracıya (A2A) protokolü üzerinden bir aracıyı kullanıma sunun (`a2a_server.py`) ve uzak bir aracıyı eş olarak kullanın
  (`a2a_client.py`). Baştan sona canlı ortamda doğrulandı.
- **Görev Öneri Aracısı** (`lesson-2-agent-development/task-recommendation-agent.py`):
  Ders 1 Senaryo 2'yi bir araç olarak GitHub uzak MCP sunucusunu kullanarak uygular.
- **Vektör deposu kurulum betiği** (`setup_vector_store.py`): vektör deposunu oluşturur ve verilerle doldurur
  ; çalışan arama aracısının buna bağımlı olduğu (daha önce belirtilmiş ancak eksikti.).
- **CI duman testi + statik denetim kapısı** (`.github/workflows/smoke-test-hosted-agent.yml`): bir `static` işi çalıştırır
  `py_compile` ve her PR'da markdown-link-check/push'ında; bir `smoke` işi AI Smoke Test
  eylemini dağıtılmış, barındırılan bir aracı üzerinde çalıştırır (OIDC, `workflow_dispatch`).
- **Ön koşullar ve kurulum yönergeleri** her derse ve kök README'ye eklendi
  (Python 3.12+, `az login`, model yönergeleri, maliyet ve temizleme).
- **Yeni amiral gemisi belge**: `MIGRATION-GUIDE.md`.

### Değiştirildi
- **Marka değişikliği**: *Azure AI Foundry* → **Microsoft Foundry** kurs boyunca.
- **SDK geçişi** güncel Microsoft Agent Framework arayüzüne; örnekler artık
  `agent-framework` `1.2.0` ile `FoundryChatClient` ve **Responses API**, önceki
  eski `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` kalıplarının yerini alıyor.
- **Sabitlenmiş bağımlılıklar**: `requirements.txt` artık sürümlerini sabitler `agent-framework`, `agent-framework-foundry`
  ve ilgili paketleri, sabitlenmemiş ön sürümleri yüklemek yerine sabitler; böylece örnekler yeniden üretilebilir olur.
- **Ortam değişkenleri** şu dosyalarda tutarlı hâle getirildi: `deploy.py`, `agent.yaml`, `main.py` ve
  `.env.example` dosyaları.
- README mimari diyagramları ve aracı/senaryo kataloğu, yayımlanan kodla eşleşecek şekilde yeniden yazıldı.

### Düzeltildi
- kök README'deki bozuk Ders 4 bağlantısı düzeltildi (`lesson-4-agentdeployment`).
- önceden boş olan Ders 3 README'si yazıldı (değerlendirmeler + gözlemlenebilirlik).
- Kullanımdan kaldırılmış `asyncio.get_event_loop().run_until_complete` kalıbı,
  öğrenme önerisi aracısında değiştirildi.

### Kullanımdan kaldırıldı / Kaldırıldı
- Artık kullanılmayan **GPT-4o / GPT-4.1** modellerinin tüm kullanımı kaldırıldı. Sohbet ve değerlendirme örnekleri artık
  **gpt-5.1**; kodlama örnekleri ise **gpt-5-codex**.
- Şu bilgi belgelendi: **GitHub Models** kullanımdan kaldırılıyor (30 Temmuz 2026'da); kurs tüm modelleri sunar
  Microsoft Foundry aracılığıyla ve GitHub Models'e bağlı değildir.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->