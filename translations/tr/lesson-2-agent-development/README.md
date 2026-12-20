# Ders 2: Ajan Geliştirme

Ders 1'de işe alım sorularını araçlarla eşleştirdiniz. Burada ilk yerel ajanınızı yapılandıracak, bir yanıtı çalışan dizinine göre doğrulayacak ve bir koordinatörün isteği bir uzmana nasıl yönlendirdiğini göreceksiniz.

## Araçlar ve Kurulum Talimatları

### Microsoft Foundry

Örnekler Python işleminizde çalışır ve [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) model çıkarımı ve barındırılan araçlar için kullanılır. DevUI'larını açmak bir ajanı dağıtmaz. Mesaj göndermek ve dosya depolamak ücret doğurabilir.

### OpenAI Modelleri

Bu kurstaki ajan kodu örnekleri, OpenAI modellerini şu hizmet aracılığıyla kullanacak şekilde ayarlanmıştır: [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Şu adımları izleyin: [Microsoft Foundry kaynaklarını ayarlama](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) dağıtmak için `gpt-5.1` sohbet için. Kodlama istekleri için aynı projede `gpt-5-codex` da dağıtın. Şu değerleri not edin: **dağıtım adları**, bunların model adlarıyla aynı olması gerekmez.

### Microsoft Agent Framework

Daha önce belirtildiği gibi, [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) yapay zekâ ajanlarımızı hem oluşturmak hem de düzenlemek için kullanacağız.

Depo kök dizininden başlayarak şu sürümle bir sanal ortam oluşturun: **Python 3.12 veya üzeri** ve etkinleştirin. Ardından sabitlenmiş kurs paketlerini yükleyin:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure'da Kimlik Doğrulaması Yapın

Ajanlar Microsoft Foundry'de Azure CLI kimlik bilgilerinizi kullanarak kimlik doğrulaması yapar
(`AzureCliCredential`), bu nedenle herhangi bir örneği çalıştırmadan önce oturum açmanız gerekir:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Hesabınızın Foundry projesinde **Foundry Kullanıcısı** rolüne sahip olduğundan emin olun; böylece ajanlar oluşturup
test edebilir. Bu rolün önceki adı **Azure AI Kullanıcısı**; idi; rol kimliği ve temel
izinleri değişmedi. Yeniden adlandırma sürecinde portal hâlâ eski adı gösteriyorsa [Foundry rol tabanlı erişim denetimi](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
sayfasına bakın.

### .env Değişkenlerini Ayarlama

Bu kurstaki kod örneklerini çalıştırmak için projenin kök dizininde bir `.env` dosyası oluşturmanız gerekir. 

İşinizi kolaylaştırmak için sağlanan `.env.example` dosyasını kopyalayabilirsiniz:

```bash
cp .env.example .env
``` 

Bu dağıtım ayarlarını doldurun:

| Değişken | Açıklama | Bulunduğu yer |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundry **proje** uç noktası; sonu `/api/projects/<project>` | Foundry portalı → projeniz → **Genel Bakış** → *Uç Noktalar* |
| `FOUNDRY_MODEL` | Ajanlarınızın çalıştığı model dağıtımının adı (örneğin `gpt-5.1`) | Foundry portalı → **Modeller + uç noktalar** |
| `FOUNDRY_CODING_MODEL` | Kodlama için kullanılan dağıtım (varsayılan olarak `gpt-5-codex`) | Aynı proje → **Modeller + uç noktalar** |

### Çalışan vektör deposunu oluşturun

Çalışan ajanı, devir iş akışı ve Ders 3, bir
Microsoft Foundry **vektör deposunda tutulan çalışan dizininde arama yapar**. Bir kez oluşturun ve yazdırdığı kimliği şu değişkene kopyalayın: `.env`
olarak `VECTOR_STORE_ID` (depo kök dizininden çalıştırın; böylece şu ayarı algılar: `.env`):

```bash
python setup_vector_store.py
```

Her iki kurulum giriş noktası da aynı dosyayı yükler: [`data/employees.md`](../data/employees.md) yeni bir depoya; yalnızca birini çalıştırın. Kendi depolama hesabınızı kullanıyorsanız [dosya arama izinlerini](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)kontrol edin; bunlara **Storage Blob Data Contributor** yükleme izni de dahildir.

### Bir örneği çalıştırın

Her ajan kendi yerel DevUI'sini çalıştırır. Örneğin:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Açın `http://localhost:8090`. DevUI bir taşıyıcı belirteci isterse Azure veya GitHub kimlik bilgileriniz yerine terminaldeki **yerel DevUI belirtecini** yapıştırın. “AI Engineering Team'i kim yönetiyor?” diye sorun ve yanıtı şuraya göre kontrol edin: [`data/employees.md`](../data/employees.md). Sunucuyu Ctrl+C ile durdurun. Ders 3 için vektör deposunu yeniden kullanın; kursu bitirdiğinizde depoyu ve yüklenen dosyayı projeden kaldırın.

## Bu dersteki ajanlar

Her örnek, Microsoft Agent Framework ile oluşturulmuş bağımsız bir ajandır. Birlikte
tasarladığınız senaryoları [Ders 1'de](../lesson-1-agent-design/README.md):

| Örnek | Ders 1 senaryosu | Kullanılan araç | Bağlantı noktası |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Senaryo 1 — Çalışan Arama | Foundry tarafından barındırılan **dosya arama** vektör deposunda | 8090 |
| `task-recommendation-agent.py` | Senaryo 2 — Görev Önerisi | **GitHub MCP** sunucusu (barındırılan MCP aracı) | 8095 |
| `azure-learning-agent.py` | Senaryo 3 — Kod Asistanı (araştırma) | **Microsoft Learn MCP** sunucusu (barındırılan MCP aracı) | 8092 |
| `coding-agent.py` | Senaryo 3 — Kod Asistanı (kod) | Kodlama modeli doğrudan; Code Interpreter aracı yok | 8093 |
| `learning-recommendation-agent.py` | Destekleyici ajan | Learn MCP + akıl yürütme | 8091 |
| `agent-orchestration.py` | Kişi, öğrenme ve kodlama sorularını yönlendirir (GitHub'ı çağırmaz) | Çok ajanlı **devir** orkestrasyonu | 8094 |

Bir devri denemek için şunu başlatın: `python lesson-2-agent-development/agent-orchestration.py` ve 8094 bağlantı noktasını açın. “HTTP tetiklemeli bir Azure Function için Python örneği göster” diye sorun. Önce belgeler için öğrenme ajanına, ardından bir kod parçacığı için kodlama ajanına yönlendirme yapıldığını gözlemleyin. Oluşturulan kodu kendiniz çalıştırmadan önce inceleyin.

> **Görev Önerisi Ajanı Hakkında Not.** `task-recommendation-agent.py` bir
> `GITHUB_PERSONAL_ACCESS_TOKEN` hesabınızda bulunması gerekir: `.env` (şurada oluşturun:
> <https://github.com/settings/personal-access-tokens/new>). Belirttiğiniz depodaki bir geliştiricinin son
> GitHub işlemelerini ve açık sorunlarını okur. Salt okunur erişimli, ayrıntılı izinlere sahip ve kısa ömürlü bir
> belirteç kullanın; yalnızca istediğiniz depolara **İçerikler** ve **Sorunlar** erişimi verin.
> Ajan, belirteci Foundry üzerinden GitHub'a iletir. DevUI'ye yapıştırmayın.

Bu işlem içi ajanları Foundry'deki sürümlendirilmiş bir kaynakla karşılaştırmak için şu bölüme geçin: [kaydedilmiş istem ajanı ve Microsoft Copilot harness örnekleri](./saved-agents/README.md). Kullanıcının yazmak yerine bir ajanla konuşmasını sağlamak için şu bölüme bakın: [Ders 11: sesli ajanlar](../lesson-11-voice-agents/README.md).

## Kaynaklar

- [Foundry Agent Service'e genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'teki istem ajanları](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [İstem ajanlarıyla Microsoft Copilot harness'ini kullanma (önizleme)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness duyurusu ve barındırılan ajan dayanıklılığı](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio'da Microsoft Copilot harness tarafından desteklenen ajanlar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot için bildirim temelli ve özel motorlu ajanları karşılaştırma](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework'ün Foundry Agent Service ile tümleştirilmesi](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry'de rol tabanlı erişim denetimi](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->