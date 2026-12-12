# Ders 2: Agent Geliştirme

Ders 1'de işe alım sorularını araçlarla eşleştirdiniz. Burada ilk yerel agent'ınızı yapılandıracak, bir yanıtı çalışan dizinine göre doğrulayacak ve bir koordinatörün isteği bir uzmana nasıl devrettiğini göreceksiniz.

## Araçlar ve Kurulum Talimatları

### Microsoft Foundry

Örnekler Python sürecinizde çalışır ve [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) model çıkarımı ve barındırılan araçlar için kullanılır. DevUI'larını açmak bir agent dağıtımı yapmaz. Mesaj göndermek ve dosya depolamak ücret doğurabilir.

### OpenAI Modelleri

Bu kurstaki agent kodu örnekleri, OpenAI modellerini şu aracılığıyla kullanacak şekilde ayarlanmıştır: [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Şu adımları izleyin: [Microsoft Foundry kaynaklarını ayarlama](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) dağıtmak için `gpt-5.1` sohbet için. Kodlama istekleri için aynı projede ayrıca `gpt-5-codex` dağıtın. Şunları not edin: **dağıtım adları**, bunların model adlarıyla aynı olması gerekmez.

### Microsoft Agent Framework

Daha önce belirtildiği gibi, [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) AI agent'larımızı hem oluşturmak hem de düzenlemek için kullanacağız.

Depo kök dizininde, şu sürümü içeren bir sanal ortam oluşturun: **Python 3.12 veya üzeri** ve etkinleştirin. Ardından sabitlenmiş kurs paketlerini yükleyin:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure'da kimlik doğrulama

Agent'lar, Microsoft Foundry'de kimlik doğrulaması için Azure CLI kimlik bilgilerinizi kullanır
(`AzureCliCredential`); bu nedenle herhangi bir örneği çalıştırmadan önce oturum açmanız gerekir:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Hesabınızın Foundry projesinde şu role sahip olduğundan emin olun: **Foundry User** agent'lar oluşturabilmesi
ve test edebilmesi için. Bu rolün önceki adı **Azure AI User**; idi; rol kimliği ve temel
izinler değişmedi. Yeniden adlandırma sürecinde portalda hâlâ eski ad gösteriliyorsa [Foundry rol tabanlı erişim denetimi](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
bölümüne bakın.

### .env Değişkenlerini Ayarlama

Bu kurstaki kod örneklerini çalıştırmak için projenin kök dizininde bir `.env` dosya oluşturmanız gerekir. 

İşinizi kolaylaştırmak için sağlanan `.env.example` dosyayı kopyalayabilirsiniz:

```bash
cp .env.example .env
``` 

Şu dağıtım ayarlarını doldurun:

| Değişken | Açıklama | Nerede bulunur |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundry **proje** endpoint'i; şu ifadeyle biter: `/api/projects/<project>` | Foundry portalı → projeniz → **Genel Bakış** → *Endpoint'ler* |
| `FOUNDRY_MODEL` | Agent'larınızın çalışacağı model dağıtımının adı (örneğin `gpt-5.1`) | Foundry portalı → **Modeller + endpoint'ler** |
| `FOUNDRY_CODING_MODEL` | Kodlama için kullanılan dağıtım (varsayılan olarak `gpt-5-codex`) | Aynı proje → **Modeller + endpoint'ler** |

### Çalışan vektör deposunu oluşturma

Çalışan agent'ı, devir iş akışı ve Ders 3, bir yerde tutulan çalışan dizininde arama yapar:
Microsoft Foundry **vektör deposu**. Bir kez oluşturun ve yazdırılan kimliği şuraya kopyalayın: `.env`
olarak `VECTOR_STORE_ID` (depo kök dizininden çalıştırın; böylece `.env`):

```bash
python setup_vector_store.py
```

Her iki kurulum giriş noktası da aynı dosyayı [`data/employees.md`](../data/employees.md) yeni bir depoya yükler; yalnızca birini çalıştırın. Kendi depolama hesabınızı kullanıyorsanız [dosya arama izinlerini](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)kontrol edin; buna **Storage Blob Data Contributor** yüklemeler için izni de dahildir.

### Bir örneği çalıştırma

Her agent kendi yerel DevUI'ını çalıştırır. Örneğin:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Açın `http://localhost:8090`. DevUI bir taşıyıcı belirteci isterse Azure veya GitHub kimlik bilgileriniz yerine terminaldeki **yerel DevUI belirtecini** yapıştırın. “AI Engineering Team'i kim yönetiyor?” diye sorun ve yanıtı şuraya göre kontrol edin: [`data/employees.md`](../data/employees.md). Sunucuyu Ctrl+C ile durdurun. Ders 3 için vektör deposunu yeniden kullanın; kursu bitirdiğinizde depoyu ve yüklenen dosyayı projeden kaldırın.

## Bu dersteki agent'lar

Her örnek, Microsoft Agent Framework ile oluşturulmuş bağımsız bir agent'tır. Birlikte
şurada tasarladığınız senaryoları uygularlar: [Ders 1](../lesson-1-agent-design/README.md):

| Örnek | Ders 1 senaryosu | Kullanılan araç | Bağlantı noktası |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Senaryo 1 — Çalışan Arama | Foundry'de barındırılan **dosya arama** bir vektör deposunda | 8090 |
| `task-recommendation-agent.py` | Senaryo 2 — Görev Önerisi | **GitHub MCP** sunucusu (barındırılan MCP aracı) | 8095 |
| `azure-learning-agent.py` | Senaryo 3 — Kod Asistanı (araştırma) | **Microsoft Learn MCP** sunucusu (barındırılan MCP aracı) | 8092 |
| `coding-agent.py` | Senaryo 3 — Kod Asistanı (kod) | Doğrudan kodlama modeli; Code Interpreter aracı yok | 8093 |
| `learning-recommendation-agent.py` | Destekleyici agent | Learn MCP + akıl yürütme | 8091 |
| `agent-orchestration.py` | Kişi, öğrenme ve kodlama sorularını yönlendirir (GitHub'ı çağırmaz) | Çoklu agent **devir** düzenlemesi | 8094 |

Bir devri denemek için şunu başlatın: `python lesson-2-agent-development/agent-orchestration.py` ve 8094 bağlantı noktasını açın. “HTTP tetiklemeli bir Azure Function için Python örneği göster” diye sorun. Önce belgelere erişmek için öğrenme agent'ına, ardından bir kod parçacığı için kodlama agent'ına yönlendirme yapıldığını gözlemleyin. Oluşturulan kodu kendiniz çalıştırmadan önce gözden geçirin.

> **Görev Önerisi Agent'ı hakkında not.** `task-recommendation-agent.py` şuna ihtiyaç duyar:
> `GITHUB_PERSONAL_ACCESS_TOKEN` kendi hesabınızda `.env` (şuradan bir tane oluşturun:
> <https://github.com/settings/personal-access-tokens/new>). Belirttiğiniz depodaki bir geliştiricinin son
> GitHub commit'lerini ve açık sorunlarını okur. Yalnızca istenen depolara salt okunur
> erişimi olan, kısa ömürlü bir belirteç kullanın: **Contents** ve **Issues** erişimi.
> Agent, belirteci Foundry üzerinden GitHub'a iletir. DevUI'a yapıştırmayın.

Bu süreç içi agent'ları Foundry'deki sürümlenmiş bir kaynakla karşılaştırmak için şu bölüme geçin: [kaydedilmiş prompt agent'ı ve Microsoft Copilot harness örnekleri](./saved-agents/README.md). Kullanıcının yazmak yerine bir agent'la konuşmasını sağlamak için şuraya bakın: [Ders 11: sesli agent'lar](../lesson-11-voice-agents/README.md).

## Kaynaklar

- [Foundry Agent Service'e genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'deki prompt agent'ları](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt agent'larıyla Microsoft Copilot harness'ini kullanma (önizleme)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness duyurusu ve barındırılan agent dayanıklılığı](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio'da Microsoft Copilot harness tarafından desteklenen agent'lar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot için bildirim temelli ve özel motorlu agent'ları karşılaştırma](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework'ün Foundry Agent Service ile tümleştirilmesi](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry'de rol tabanlı erişim denetimi](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->