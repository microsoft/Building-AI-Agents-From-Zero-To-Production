# Değişiklik Günlüğü

... ile ilgili kayda değer tüm değişiklikler **Sıfırdan Üretime Yapay Zekâ Ajanları** burada belgelenmiştir.

Biçim şu temele dayanır: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Bu kurs, sürümlendirilmiş bir yazılım paketi değil, sürekli güncellenen bir müfredattır; bu nedenle girdiler, değişikliklerin yayımlandığı tarihe
göre gruplandırılır; anlamsal sürüm numarasına göre değil.

## 11 Aralık 2026

- Herkese açık dev-container temel imajı şu sürüme güncellendi:
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, kursun
  Python 3.12 çalışma zamanı ve açıkça belirtilen imaj ana sürümü sabit tutularak.
- Tam dev container'ı oluşturan, kurulum komutunu çalıştıran, bağımlılıkları denetleyen ve kök test paketini kök olmayan
  kullanıcı olarak çalıştıran CI kapsamı eklendi. `vscode` kullanıcı.
  Çevrimdışı sözleşme testi, imaj güncellemelerinin kurs CI matrisini güncellemeden Python sürümünü
  sessizce değiştirmesini önler.

## 10 Aralık 2026

- Şu ders eklendi: [Ders 8: Kendi AKS Kümenizde Barındırılan Ajanlar](./lesson-8-hosted-agents-on-aks/README.md)
  için **önizleme** kendi AKS kümeni kullan seçeneği. Bu ders, bu seçeneğin ne zaman tercih edileceğini, paylaşılan işletim
  modelini ve kimlikleri, önizleme sınırlamalarını (kaynak kod dağıtımının olmaması da dâhil; dolayısıyla
  bir container imajı gerekir), ağ ve izinleri ve dağıtma, çağırma ve izleme
  adımlarını kapsar. İçinde, `azure.yaml` kullanan
  `agentHosting`tabanlı örnek bir ajan ve AKS kümesini `aks_preflight.py` belgelenmiş gereksinimlere göre denetleyen bir araç bulunur. Yeni bir
  beceri ve çevrimdışı testler de eklendi. Örnek `aks-hosted-agents` ajan ve container imajı, AKS dışında canlı bir
  dağıtım üzerinde çalıştırıldı. `gpt-5.1` dağıtım.
  Küme sağlama, AKS'ye dağıtım ve izleme adımları Microsoft Learn ve resmî örneği izler; ancak önizlemenin etkin olduğu bir abonelik ve
  ücretli Kata düğümleri gerektirdiklerinden baştan sona çalıştırılmadılar.
  ücretli Kata düğümleri.
- Şu öğeler eklendi: [kaydedilmiş istem ajanı ve Microsoft Copilot harness laboratuvarı](./lesson-2-agent-development/saved-agents/README.md).
  Öğrenciler sürümlendirilmiş bir istem tanımını, konuşma başına dosya çalışma alanı sağlayan bir önizleme harness'ini ve mevcut barındırılan Python çalışma zamanını karşılaştırabilir. Harness örneği, dosya okuma
  ve yazmayı etkinleştirir;/yazma
  ancak kabuk komutlarını, web'den veri almayı veya alt ajanları etkinleştirmez.
- Çalıştırılabilir örnekler uyumlu ve sürümü sabitlenmiş SDK bileşenlerine güncellendi. DevUI kaydı,
  vektör deposu indeksleme, değerlendirme girdileri, barındırılan dağıtım, ChatKit konuşma yeniden oynatımı,
  kimliği doğrulanmış Toolbox keşfi ve A2A istek/yanıtı işleme düzeltildi.
- Genişletildi: [kurs CI kapsamı](./README.md#validate-the-samples) bayt derleme ve değiştirilen belge
  bağlantılarından çalışma zamanı sözleşme testlerine, ön yüz denetimlerine, Ders 4'teki barındırılan ajanı ve Ders 8'deki AKS ajanını başlatan container derlemelerine, azd tanımı denetimlerine ve bakımı yapılan tüm Markdown dosyalarına
  geçildi.
  Çekme istekleri ve haftalık çalıştırmalar Azure kimlik bilgisi gerektirmez. Ayrı bir elle çalıştırılan duman testi mevcut barındırılan, varsayılan istem veya yönetilen harness dağıtımını hedefleyebilir. GitHub Actions
  iş akışları, Ders 13 dağıtım ve değerlendirme şablonları da dâhil olmak üzere actionlint ile lint denetiminden geçirilir.
  iş akışları.
  GitHub'da barındırılan ilk çalıştırma, yerel çalıştırmaların ortaya çıkaramadığı iki kusur buldu: lychee 0.24 arşivini yeniden paketledi; bu nedenle bağlantı denetleyicisi
  2.9.0 sürümüne geçirildi ve container yoklamaları `lychee-action` artık tüm bağlantı hatalarında yeniden deniyor; çünkü Linux'taki Docker, container içindeki sunucu dinlemeye başlayana kadar yayımlanmış bağlantı noktasına yapılan bağlantıyı sıfırlıyor.
  container içindeki sunucu dinleyene kadar yayımlanmış bağlantı noktasına yapılan bağlantıyı sıfırlıyor.
  container içindeki sunucu dinleyene kadar.
- Dependabot, GitHub Actions'ın yanı sıra sürümü sabitlenmiş yedi Python gereksinim grubuna, ChatKit
  ön yüzüne ve container temel imajlarına da genişletildi. Güncellemeler, kurs doğrulama iş akışının birleştirilmeden önce bunları sınaması için yedi günlük bekleme süresinin ardından haftalık çekme istekleri hâlinde gruplandırılır.
  birleştirilmeden önce kurs doğrulama iş akışının bunları sınaması için.
- Doğrulanmış araç zinciri şu sürümlere geçirildi: **azd 1.40.2** ve **Foundry agents uzantısı 1.3.1**
  (önceden kullanılan sürümlerin yerine. Çekme istekleri bu sabitlenmiş sürümleri sınar. Haftalık çalıştırma ayrıca `1.0.0-beta.22`)derslerin öğrettiği kurulum yolu olan en yeni azd ve
  sürümlerini de sınar; `azd ext install microsoft.foundry`böylece yeni bir üst sürüm, öğrencilere ulaşmadan önce burada görünür. Kurulum
  paketi Beta evaluations uzantısını içermez; bu uzantı
  `microsoft.foundry` tarafından kullanılır
  (`azure.ai.evaluations`, ayrıca Beta dataset uzantısını da içermez; bu uzantı `azd ai eval`) tarafından kullanılır
  (`azure.ai.dataset`; bu uzantılara ihtiyaç duyan dersler bunları açıkça yükler. `azd ai dataset`); ihtiyaç duyan dersler bunları açıkça yükler.
  Temiz kurulum çalıştırmasında, Ders 9'daki temizleme komutlarının, ilgili uzantı sabitlenene kadar
  belge denetimini geçemediği görüldü.
- Çevrimdışı depo sözleşme testleri eklendi (`tests/test_repository_contracts.py`). CI
  denetiminin kasıtlı olarak bozuk bir manifest üzerinde çalıştırılması, `azd ai agent doctor --local-only` komutunun
  kod dağıtımına yönelik bir giriş noktası bulunduğunu doğrulamadığını gösterdi; bu nedenle testler her azd tanımının proje
  klasörünü, giriş noktasını, Dockerfile dosyasını ve belgelenmiş değişkenlerini denetler. Ayrıca bir test paketinin CI'ya
  bağlanmamış olması durumunda başarısız olur ve kaynak kodda kullanımdan kaldırılmış modelleri, eski istemcileri, canlı tanımlayıcıları veya gizli bilgileri tarar.
  Her kuralın, eşleşen değeri yazdırmadan, eklenmiş bir ihlal durumunda başarısız olduğu doğrulandı.
- Bir belge denetimi eklendi: `.github/scripts/check_azd_docs.py`, bu denetim `azd` içindeki komutları
  Markdown örneklerinde ve GitHub Actions `run:` bloklarında çözümler ve yüklü CLI'nın `--help`sürümüne göre bilinmeyen bir alt komut veya bayrak
  varsa başarısız olur. CI'da, uzantı sürümleri sabitlenmiş olarak
  `.github/azd-extensions.txt`üzerinde; haftalık çalıştırmada ise en yeni sürümle çalışır. Böylece yeniden adlandırılan bir bayrak,
  öğrencinin karşısına çıkmadan önce yakalanır. Yalnızca
  sabitlenmiş uzantıların bulunduğu temiz bir azd yapılandırmasında gerçekleştirilen son yerel çalıştırma, 337 komutu denetledi; (64 farklı) komut güncel değildi. Altı kasıtlı hata içeren önceki bir deneme
  belgesindeki altı hatanın tümünü bildirdi.
- Model yaşam döngüsü belgelendi ve haftalık bir koruma denetimi eklendi. Microsoft Learn, `gpt-5-codex` modelinin kullanımdan kaldırılacağını
  17 Mart 2027'de, `gpt-5.1` modelinin ise 13 Temmuz 2027'de duyuruyor; bu nedenle kök README ve `AGENTS.md` bu tarihleri artık belirtiyor ve
  daha yeni bir modele nasıl geçileceğini açıklıyor. `.github/scripts/check_model_lifecycle.py` Learn'ün
  kullanımdan kaldırma takvimini okur, kaynaklarda adı geçen tüm modelleri bulur ve kullanımdan kaldırılmadan 180 gün önce uyarı verir;
  60 gün kala ise başarısız olur. Çekme isteklerinde değil, haftalık zamanlamayla çalışır. Kurs modellerinin
  kendileri değiştirilmedi ve bu tarihlerden önce hâlâ bir karar verilmesi gerekiyor.
- Ders 1–7, canlı bir Microsoft Foundry projesinde çalıştırıldı (`gpt-5.1`) ve bu sırada bulunan sorunlar düzeltildi.
  Ders 7'nin istemcisi artık sunucuyu çağırmadan önce A2A Agent Card'ı okuyor ve sunucu artık son yanıtı
  tekrarlamıyor. Ders 4'teki barındırılan ajanın ilk canlı duman testinde konu dışı bir isteğe yanıt vermesi üzerine kapsam talimatları sıkılaştırıldı ve tüm duman testi grubu artık başarılı. Kişisel GitHub belirteci gerektiren Ders 2 örneği
  çalıştırılmadı; Ders 5'in kendi depolama alanını ve yetenek sunucusunu kullanma adımları canlı ortamda
  çalıştırılmadı.
  canlı ortamda çalıştırılmadı.
- Şu ders eklendi: [Ders 9: Ajan İyileştirici](./lesson-9-agent-optimizer/README.md) (önizleme), şu özelliklerle:
  değerlendirme odaklı optimizasyon ve aday inceleme döngüsü. Canlı ortamda kazanan yöntem ölçülen
  puanı iyileştirdi ancak küçük veri kümesine aşırı uyum sağladı; bu nedenle ders, kullanımdan önce ayrılmış bir değerlendirme kümesinde değerlendirme yapılmasını şart koşuyor.
- Şu ders eklendi: [Ders 10: Rutinler](./lesson-10-routines/README.md) (önizleme), zamanlanmış ve
  olay tetiklemeli ajan çalıştırmaları, çalıştırma geçmişi, yaşam döngüsü yönetimi ve temizleme özellikleriyle. Tek seferlik ve beş dakikalık
  cron rutinleri canlı ortamda denendi; olay tetiklemeli yollar belgelenmiş ancak doğrulanmamış durumda.
- Şu ders eklendi: [Ders 11: Sesli Ajanlar](./lesson-11-voice-agents/README.md), GA kapsamındaki yönetilen ses
  yolu ile gerçek zamanlı, telefon ve ilgili özelliklerin önizleme sınırlarını ele alıyor. Yazılı metin ve WAV
  istemcileri canlı ortamda denendi; temiz bir `azd deploy` ve mikrofon girdisi henüz doğrulanmadı.
- Şu ders eklendi: [Ders 12: Üretim İzleme](./lesson-12-production-monitoring/README.md),
  Application Insights izlerini, KQL'yi ve sürekli değerlendirmeyi ele alıyor. Son filtrelenmiş çalıştırmalar ile hacim ve
  hatalar sorguları canlı ortamda yeniden çalıştırıldı ve sunucu tarafındaki ajan aralıklarını bir kez saydığı doğrulandı.
- Şu ders eklendi: [Ders 13: Ajanlar için CI/CD](./lesson-13-agent-cicd/README.md)çevrimdışı çekme isteği denetimleri, hazırlık ortamı duman testleri, değerlendirme eşikleri, sürüm yükseltme ve geri alma için GitHub Actions şablonlarıyla
  birlikte.
  Komutlar geçici bir projede yeniden oynatıldı; ne GitHub'da barındırılan bir çalıştırma ne de
  `azd pipeline config` gerçekleştirildi.
- Şu ders eklendi: [Ders 14: Bellek ve Beceriler](./lesson-14-memory-and-skills/README.md) (önizleme), şu konuları kapsıyor:
  konuşmalar arası bellek, kullanıcı yalıtımı, bellek silme ve sürümlendirilmiş yeniden kullanılabilir beceriler. SDK iş akışları canlı ortamda denendi;
  CLI işlemleri `azd ai skill` henüz doğrulanmadı.

## 2 Aralık 2026

### Eklendi
- **Ajan türü seçimi** Ders 1'e: Foundry istem, ses tabanlı istem ve barındırılan ajanlar;
  doğrudan Responses API çağrıları; Microsoft 365 Copilot bildirimsel ve özel altyapı ajanları; ayrıca
  başka bir ajan türü değil, bir çalışma zamanı seçeneği olarak Microsoft Copilot harness'i.
- Ders 4–7'ye, Developer Onboarding Agent'ın neden barındırılan bir ajan kullandığını, araç kutularının ajan türleri arasında nasıl çalıştığını ve yerleşik alt ajanların ağ üzerinden bağlanan A2A eşlerinden nasıl farklı olduğunu açıklayan kısa bağlantılar eklendi.
  Ders 5'e üretim karşılaştırması, çalışma zamanı yönetişimi kontrol listesi öğesi ve senaryo sınıflandırma alıştırması eklendi; ayrıca her dersteki kaynak bağlantıları güncellendi.
- Ders 5'e güncel kaynak bağlantıları eklendi.
  ve her dersteki güncel kaynak bağlantıları.

### Değiştirildi
- Güncelleme, Microsoft belgelerine göre doğrulandı: **2 Aralık 2026**. Microsoft
  Foundry'deki Copilot harness'i hâlâ **(önizleme aşamasında)**, yalnızca oluşturma sırasında seçim yapılabiliyor;
  kendi modelini kullanma desteği yok ve üretimde kullanılması önerilmiyor.
- Copilot Studio'nun yükseltme **(önizlemesi)**, standart bir ajandan yeni bir harness ajanı oluştururken
  Foundry'nin yalnızca oluşturma sırasında yapılan çalışma zamanı seçeneğinden ayrıştırıldı.
- Eski yönlendirmeler düzeltildi: **Azure AI User → Foundry User**, ücretsiz/her zaman açık izleme →
  ücret doğurabilecek, açıkça yapılandırılmış telemetri; geçiş sürecindeki örnek → zaten
  taşınmış örnek; Code Interpreter iddiaları → yayımlanmış, yalnızca model kullanan kodlama örneği.
- Özel ağ iletişimi, temel/standart depolama seçeneğinden ayrıştırıldı: Kendi sanal ağınızı kullanma
  her ikisini de destekler. Barındırılan Ajan ile Yetenek Sunucusu arasındaki ayrım korundu.
- Daha önceki Toolbox SDK alıntıları tarihî veya açıklayıcı olarak işaretlendi ve kod örnekleri ya da sabitlenmiş bağımlılıklar değiştirilmeden güncel yönetim
  yönergelerine bağlantı verildi. Geçiş kılavuzunun güncel bağımlılık sürümlerini değil, Temmuz ayındaki SDK imzalarını
  kaydettiği açıklandı.
- Kök README'deki gelecekteki barındırma seçenekleri yer tutucusu ajan türleri genel bakışıyla değiştirildi ve GitHub Models'ın kullanımdan kaldırılmasına ilişkin yönerge geçmiş zamana çevrildi.
  GitHub Models'ın kullanımdan kaldırılmasına ilişkin yönerge geçmiş zamana çevrildi.
- Taşınmış ChatKit ve A2A kaynak bağlantıları düzeltildi, programlı uç nokta yerine Learn MCP belgelerine bağlantı verildi ve Ders 4'te bulunmayan uygulama planı girdisi kaldırıldı.
  Ders 4'teki bulunmayan uygulama planı girdisi kaldırıldı.

### Kullanımdan kaldırıldı / Kaldırıldı
- **Foundry bildirimsel iş akışları (önizlemesi) 1 Aralık 2026'da kullanımdan kaldırıldı.** Kod tabanlı
  orkestrasyon için, barındırılan bir ajanda Microsoft Agent Framework kullanın. Bu değişiklik Agent
  Framework iş akışlarını kullanımdan kaldırmaz. Bkz. [hizmet geçişi yönergeleri](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` bir hizmet değişikliği kılavuzu değil, Temmuz 2026 tarihli bir SDK başvuru kaynağı olmaya devam ediyor.

## 13 Temmuz 2026

### Eklendi
- **Herkese açık paylaşım için depo hijyeni** — özel bir `.gitignore` bölümüyle güçlendirildi
  Python / notebooks / gizli bilgiler / işletim sistemi bölümü (env dosyası varyantları, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`); tüm `*.env.example`
  izlenen dosyalar korunurken. Bu `CHANGELOG.md`değişiklik günlüğü ve bir `AGENTS.md` katkıda bulunanlar/ajan kılavuzu ve kurs becerisi
  dosyaları eklendi.

### Değiştirildi
- Kişisel ve canlı ortam tanımlayıcıları yayımlanmış belgelerden temizlenerek depo herkese açık paylaşım için hazırlandı:
  (hesap, proje, kaynak grubu ve kimlik adları) ; dahili
  modernizasyon/açık analizi raporu depodan çıkarıldı (ve öğrencilere yönelik özeti bu
  değişiklik günlüğünde yer alıyor).

## [2026 Foundry modernisation]

Kursu şu platformla uyumlu hâle getiren kapsamlı bir teknik, terminolojik ve müfredat yenilemesi:
**Microsoft Foundry 2026** platformu. Bkz. `MIGRATION-GUIDE.md` kod düzeyindeki geçiş ayrıntıları.

### Eklendi
- **Ders 5 – Üretim Ortamında Barındırılan Ajanlar** (`lesson-5-hosted-agents-production/`): Barındırılan Ajanlar ile
  Yetenek Sunucularını, kendi Cosmos DB'nizi kullanmayı, / depolamayı, / AI Search'ü, belleği ve iş parçacığı kalıcılığını,
  barındırılan MCP onay iş akışlarını ve yönetişim kontrol listesini kapsar.
- **Ders 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): araçları bir kez tanımlayıp merkezi olarak yönetin; ayrıca
  çalıştırılabilir bir tüketim örneğiyle (`toolbox_agent.py`) tek bir
  MCP uç noktası üzerinden araç kutusuna erişin.
- **Ders 7 – Çoklu Ajan ve A2A** (`lesson-7-multi-agent-a2a/`): açık
  Agent-to-Agent (A2A) protokolü üzerinden bir ajanı kullanıma açın (`a2a_server.py`) ve uzak bir ajanı eş olarak kullanın
  (`a2a_client.py`). Canlı ortamda baştan sona doğrulandı.
- **Görev Öneri Aracısı** (`lesson-2-agent-development/task-recommendation-agent.py`):
  GitHub uzak MCP sunucusunu bir araç olarak kullanarak Ders 1 Senaryo 2'yi uygular.
- **Vektör deposu kurulum betiği** (`setup_vector_store.py`): vektör deposunu oluşturur ve verilerle doldurur
  çalışan arama aracısının bağlı olduğu (daha önce başvurulmuş ancak eksik olan).
- **CI duman testi + statik denetim** (`.github/workflows/smoke-test-hosted-agent.yml`): bir `static` işi çalıştırır
  `py_compile` ve her PR'da markdown-link-check'i/push; bir `smoke` işi AI Smoke Test
  eylemini dağıtılmış, barındırılan bir aracı üzerinde çalıştırır (OIDC, `workflow_dispatch`).
- **Ön koşullar ve kurulum yönergeleri** her derse ve kök README'ye eklendi
  (Python 3.12+, `az login`, model yönergeleri, maliyet ve temizlik).
- **Yeni amiral gemisi belgesi**: `MIGRATION-GUIDE.md`.

### Değişiklikler
- **Yeniden markalama**: *Azure AI Foundry* → **Microsoft Foundry** kurs genelinde.
- **SDK geçişi** güncel Microsoft Agent Framework arayüzüne — örnekler artık şunları kullanıyor:
  `agent-framework` `1.2.0` ile `FoundryChatClient` ve **Responses API**, önceki kalıpların yerine geçen
  önceki `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` kalıplar.
- **Sabitlenmiş bağımlılıklar**: `requirements.txt` artık sabitliyor `agent-framework`, `agent-framework-foundry`
  ve sabitlenmemiş ön sürümleri yüklemek yerine ilgili paketleri kullanarak örneklerin tekrarlanabilir olmasını sağlıyor.
- **Ortam değişkenleri** şunlar arasında uyumlu hâle getirildi: `deploy.py`, `agent.yaml`, `main.py` ve
  `.env.example` dosyaları.
- README mimari diyagramları ve aracının/senaryo kataloğu, yayımlanan kodla eşleşecek şekilde yeniden yazıldı.

### Düzeltildi
- Ders 4'e giden bozuk kök README bağlantısı düzeltildi (`lesson-4-agentdeployment`).
- daha önce boş olan Ders 3 README'si yazıldı (değerlendirme + gözlemlenebilirlik).
- Kullanımdan kaldırılmış `asyncio.get_event_loop().run_until_complete` kalıbı,
  öğrenme önerisi aracısında.

### Kullanımdan kaldırıldı / Kaldırıldı
- artık kullanılmayan şu modelin tüm kullanımları kaldırıldı: **GPT-4o / GPT-4.1** modelleri. Sohbet ve değerlendirme örnekleri artık şunları kullanıyor:
  **gpt-5.1**; kodlama örnekleri şunu kullanıyor: **gpt-5-codex**.
- Şu bilgi belgelendi: **GitHub Models** kullanımdan kaldırılıyor (30 Temmuz 2026); kurstaki tüm modeller
  Microsoft Foundry üzerinden sunulur ve GitHub Models'e bağlı değildir.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->