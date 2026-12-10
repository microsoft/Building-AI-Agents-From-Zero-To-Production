# Ders 2&#58; Aracı Geliştirme

“Sıfırdan Üretime Yapay Zekâ Aracısı Oluşturma Kursu”nun ikinci dersine hoş geldiniz!

Bu derste şunları ele alacağız&#58;

- Yapay Zekâ Aracılarımızı Oluşturmak için Araçlar
  
- Geliştirme Kaynaklarımız için Kurulum Talimatları

- Yapay Zekâ Aracısı Geliştirme için En İyi Uygulamalar
  
- Yapay Zekâ Aracılarımızı Oluşturmaya Yönelik Kod İncelemesi
  
Yapay Zekâ Aracılarımızı oluşturmak için kullanacağımız araçlara göz atarak başlayalım&#46;

## Araçlar ve Kurulum Talimatları

### Microsoft Foundry

Büyük Dil Modellerine erişim için (LLM&#39;ler) kullanacağız [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry)&#46; Foundry&#39;yi kullanmanın bir maliyeti vardır; bu nedenle henüz erişiminiz yoksa hesap kurulumu talimatlarını izlediğinizden emin olun&#46;

### OpenAI Modelleri

Bu kurstaki aracı kod örnekleri, OpenAI modellerini şu araç üzerinden kullanacak şekilde yapılandırılmıştır&#58; [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

Foundry kullanarak bir modeli dağıtmayı öğrenmek için bu kılavuzu kullanın&#58; [Foundry portalında Microsoft Foundry Modellerini Dağıtma](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

Bu kurs için (örneğin `gpt-5.1`) bir GPT&#45;5 serisi model seçin&#46; 2026&#39;da kullanım ömrünün sonuna ulaşacak olan GPT&#45;4o ve GPT&#45;4&#46;1 gibi kullanım dışı bırakılmış modellerden kaçının&#46;

### Microsoft Agent Framework

Daha önce belirtildiği gibi, şunları kullanacağız&#58; [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) yapay zekâ aracılarımızı hem oluşturmak hem de düzenlemek için&#46;

Şunlara ihtiyacınız olacak&#58; **Python 3&#46;12 veya üzeri**. Microsoft Agent Framework&#39;ü ve gerekli diğer paketleri yüklemek için, bu projenin kök dizinindeyken aşağıdaki komutu çalıştırın&#58;

```bash
pip install -r requirements.txt
```

### Azure&#39;da Kimlik Doğrulama

Aracılar, Microsoft Foundry&#39;de kimlik doğrulaması için Azure CLI kimlik bilgilerinizi kullanır
(`AzureCliCredential`)bu nedenle herhangi bir örneği çalıştırmadan önce oturum açmanız gerekir&#58;

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Hesabınızda **Azure AI User** rolünün (veya eşdeğerinin) Foundry
projesinde bulunduğundan emin olun; böylece model ve aracı API&#39;lerini çağırabilir&#46;

### &#46;env Değişkenlerini Ayarlama

Bu kurstaki kod örneklerini çalıştırmak için bu projenin kök dizininde bir `.env` dosya 

oluşturmanız gerekir&#46; İşleri kolaylaştırmak için sağlanan `.env.example` dosyayı kopyalayabilirsiniz&#58;

```bash
cp .env.example .env
``` 

Ardından iki değişkeni doldurun (Bu `FoundryChatClient` değerleri
otomatik olarak alır):

| Değişken | Açıklaması | Nerede bulunur |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundry **projenizin** ile biten uç noktası, `/api/projects/<project>` | Foundry portalı → projeniz → **Genel Bakış** → *Uç Noktalar* |
| `FOUNDRY_MODEL` | Aracılarınızın çalıştığı model dağıtımının adı (örneğin `gpt-5.1`) | Foundry portalı → **Modeller &#43; uç noktalar** |

### çalışan vektör deposunu oluşturun

Örneklerden biri — **Çalışan Arama Aracısı** — bir çalışan dizininde tutulan kayıtları arar
Microsoft Foundry **vektör deposunda**. Bir kez oluşturun ve yazdırdığı kimliği şuraya kopyalayın&#58; `.env`
olarak `VECTOR_STORE_ID` (deponun kök dizininden çalıştırıldığında hesabınıza ait bilgileri alır `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### Bir örneği çalıştırma

Her aracı kendi yerel DevUI&#39;sini çalıştırır&#46; Örneğin&#58;

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Ardından yazdırılan `http://localhost:<port>` URL&#39;yi tarayıcınızda açarak aracıyla sohbet edin&#46;

## Bu dersteki aracılar

Her örnek, Microsoft Agent Framework ile oluşturulmuş bağımsız bir aracıdır&#46; Birlikte
1&#46; Derste tasarladığınız senaryoları uygularlar [1&#46; Ders](../lesson-1-agent-design/README.md):

| Örnek | 1&#46; Ders senaryosu | Kullanılan araç | Bağlantı noktası |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Senaryo 1 — Çalışan Arama | Foundry&#39;de barındırılan **dosya araması** vektör deposunda | 8090 |
| `task-recommendation-agent.py` | Senaryo 2 — Görev Önerisi | **GitHub MCP** sunucusu (barındırılan MCP aracı) | 8095 |
| `azure-learning-agent.py` | Senaryo 3 — Kod Asistanı (araştırma) | **Microsoft Learn MCP** sunucusu (barındırılan MCP aracı) | 8092 |
| `coding-agent.py` | Senaryo 3 — Kod Asistanı (kod) | **Code Interpreter** | 8093 |
| `learning-recommendation-agent.py` | Destekleyici aracı | Learn MCP &#43; akıl yürütme | 8091 |
| `agent-orchestration.py` | Senaryoları bir araya getirir | Çok aracılı **devir** düzenlemesi | 8094 |

> **Görev Önerisi Aracısı hakkında not.** `task-recommendation-agent.py` ihtiyaç duyar
> `GITHUB_PERSONAL_ACCESS_TOKEN` dosyanızda `.env` (Buradan bir tane oluşturun
> <https://github.com/settings/personal-access-tokens/new>)&#46; Geliştiricinin yakın zamandaki
> GitHub etkinliğini inceler ve eşleşen 1–3 açık sorunu önerir — tam olarak 2&#46; Senaryo tasarımındaki gibi&#46;
> GitHub&#39;ı çağıran tek örnek budur; diğerlerinin yalnızca Foundry projenize ihtiyacı vardır&#46;

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->