# Ders 6: Microsoft Toolbox — Aracılar için yönetilen araçlar

Hazırlayan: [Ders 5](../lesson-5-hosted-agents-production/README.md) şunları kullanarak barındırılan aracınızı çalıştırır:
kuruluşunuzun ihtiyaç duyduğu depolama ve yönetişim yapısıyla üretimde. Ancak
Ders 4 aracına **sabit kodlanmıştı** — Microsoft Learn MCP URL'si, `main.py` dosya arama vektör deposu vb. Bu, tek bir aracı için işe yarar. Ancak
ölçeklenmez; **bir** kuruluşta onlarca aracı ve ekip olduğunda
yetersiz kalır.

Bu derste **Microsoft Toolbox**: tanıtılıyor: Foundry'nin seçkin bir
araç kümesini **bir kez**, merkezi olarak yönetmenizi **ve**, tek bir **yönetilen uç nokta
aracılığıyla herhangi bir aracıya sunmanızı sağlayan yöntem.**. Toolbox hizmeti [genel kullanıma sunulmuştur](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
ancak tek tek araçların ve istemci tümleştirmelerinin sürüm durumu farklı olabilir.

## Öğrenme Hedefleri

Bu dersin sonunda şunları yapabileceksiniz:

- Toolbox'ın çözdüğü araç dağınıklığı sorununu açıklamak.
- Toolbox araçlarının nasıl oluşturulacağını, keşfedileceğini, kullanılacağını ve yönetileceğini açıklamak.
- **Oluşturmak** Foundry SDK ile bir toolbox sürümü.
- **Kullanmak** tek bir MCP uç noktası aracılığıyla yerel Microsoft Agent Framework aracısından bir toolbox'ı.
- Kullanmak **sürüm oluşturmayı** aracı kodunda değişiklik veya yeniden dağıtım yapmadan araç güncellemeleri yayımlamak için.
- Uygulamak **yönetişim**: RBAC, kimlik bilgisi ekleme ve koruma önlemi (RAI) ilkelerini.

---

## Ön koşullar

1. Tamamlanmış [Ders 4](../lesson-4-agentdeployment/README.md) ve ideal olarak
   [Ders 5](../lesson-5-hosted-agents-production/README.md).
2. İzinle araç kutusu kaynakları oluşturup yönetebileceğiniz bir **Microsoft Foundry** projesi.
3. **Azure CLI** kimlik doğrulaması yapılmış olmalı: `az login`. Örnek, şu amaçla belirteç ister:
   `https://ai.azure.com/.default` geliştirici kimliğinizi kullanarak.
4. **Python 3.12+** kurs bağımlılıkları yüklenmiş olarak (`python -m pip install -r requirements.txt`
   depo kök dizininden).
5. Bir model dağıtımı (örneğin `gpt-5.1`). Kök dizindeki `.env`değişkenini `FOUNDRY_PROJECT_ENDPOINT`
   proje uç noktanıza, `FOUNDRY_MODEL` değişkenini ise **dağıtım adına**.

---

## 1. Sorun: araç dağınıklığı

Tek bir aracı; REST API'leri, MCP sunucuları, bağlayıcılar ve akışlar gibi birçok araca bağımlı olabilir ve bunların her biri
kendi kimlik doğrulama modeline ve sorumlu ekibine sahiptir. Kuruluş genelinde ölçek büyüdükçe:

- Ekipler **aynı araçları yeniden uygular** ve bunu bağımsız şekilde yapar.
- **Kimlik bilgileri yinelenir** ve aracılarla depolar arasında kopyalanır.
- **Yönetişim tutarsızlaşır** — her aracı (ilkeleri uygular) ya da kendi başına göz ardı eder.
- Araçların varlığı veya kimlerin kullandığı konusunda **görünürlük azdır** .

Geliştiriciler tıkanır; bunun nedeni modellerin yetersizliği değil, **araç tümleştirmesinin
darboğaz oluşturmasıdır**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Kurumsal kuruluşlarda ağ geçitleri, kimlik bilgisi kasaları, ilkeler ve gözlemlenebilirlik gibi altyapılar zaten bulunur.
Eksik olan, tüm bunları **yeniden kullanılabilir,
keşfedilebilir ve varsayılan olarak yönetilen bir yapıda paketleyen geliştirici deneyimiydi**. İşte Toolbox bunu sağlar.

---

## 2. Toolbox nedir?

Bir **Toolbox** şudur: **yönetilen bir Foundry kaynağıdır**. Seçkin bir araç kümesini bir kez tanımlarsınız; bunları
Foundry'de merkezi olarak yönetir ve **MCP uyumlu tek bir uç nokta üzerinden sunarsınız** böylece herhangi bir
aracı kullanabilir. Çalışma zamanında platform; **kimlik bilgilerini ekleme, belirteç yenileme ve
kurumsal ilke uygulama işlemlerini yönetir**.

Toolbox yönetilen bir kaynak olduğundan, araçları **aracı kodunu
değiştirmeden** ekleyebilir, kaldırabilir veya yeniden yapılandırabilirsiniz; aracı her zaman aynı uç noktaya bağlanır.

Toolbox'a [genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
araçlarla çalışmanın dört yolunu açıklar:

| Temel unsur | Sağladığı olanak |
|--------|-----------------|
| **Oluşturma** | Araçları seçin, bağlantılarını yapılandırın ve bir sürüm yayımlayın. |
| **Keşfetme** | Her model isteğinde tüm tanımları listelemeden ilgili araçları bulmak için araç aramayı kullanın. |
| **Kullanma** | Araçları keşfedip çağırmak için bir aracıyı tek bir MCP uyumlu uç noktaya bağlayın. |
| **Yönetişim** | Erişimi, ilkeleri ve sürüm yükseltmelerini merkezi olarak yönetin. |

Kullanım yüzeyi **açıktır;**: herhangi bir MCP uyumlu çalışma zamanı veya istemci Toolbox kullanabilir:
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio veya
özel kod.

Toolbox'lar yalnızca barındırılan aracılara ayrılmaz; farklı aracı türleri arasında paylaşılabilir.
Microsoft Copilot harness kullanan bir prompt aracı **(önizleme)** bir Toolbox'ı çağırabilir, ancak kendi
örnek kimliğinin **Foundry User** rolüne ayrıca, kullanıcı rolünüzden bağımsız olarak projede sahip olması gerekir.
Bu rolü yalnızca aracı oluşturulduktan sonra atayın; bkz.
[harness kimliği ön koşulları](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox'ın içerebileceği araç türleri

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Aracıdan Aracıya
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill başvuruları (önizleme), ayrıca
**Koruma Önlemi (RAI) ilkesi** toolbox katmanında uygulanır.

> **İpucu:** Modelin benzer araçları ayırt edebilmesi için farklı adlar ve açıklayıcı tanımlar kullanın.
> Araç desteği, bölge, model ve istemci bilgileri için [toolbox kılavuzuna](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> bakın.

---

## 3. Toolbox oluşturma

Kursun `azure-ai-projects` paketini kullanarak `project.toolboxes.create_version` ve toolbox'a özgü bir araç sınıfıyla çalışın. Aşağıdaki örnek, salt okunur
Microsoft Learn belgeleri aramasını içeren bir sürüm yayımlar.
Çalıştırıldığında Foundry projenize yazma işlemi yapar. **Çalıştırılması Foundry projenize yazar.**. Zaten bir toolbox'ınız
varsa bu adımı atlayın ve onun tüketici uç noktasını kullanın.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

Genel Learn MCP sunucusu için alt hizmet kimlik bilgisi gerekmez. Korumalı bir sunucu için
bir Foundry bağlantısı **yapılandırın** ve bağlantıya başvurun; `project_connection_id`API
anahtarını aracınıza koymayın. Toolbox'ları REST API ile de yönetebilirsiniz; `azd`ya da Foundry Toolkit'i kullanabilirsiniz.

---

## 4. Aracınızdan Toolbox kullanma

Bir Toolbox, bir **MCP uç noktası**. sunar. İki kullanım modeli vardır:

| Rol | Uç nokta | Kullanım amacı |
|------|----------|-------------|
| **Toolbox tüketicisi** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Aracıları bağlayın. Her zaman **varsayılan sürümü**. |
| **Toolbox geliştiricisi** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Yükseltmeden önce belirli bir sürümü test edin. |

> **Aracıları *tüketici* uç noktasına bağlayın.** Bu uç nokta her zaman varsayılan sürümü sunduğundan,
> yeni sürümleri yükseltebilirsiniz **ve aracı kodunu değiştirmeden ya da yeniden dağıtmadan kullanabilirsiniz**.

### Yerel aracıyı bağlayın

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) kullanımı için `FoundryToolbox`ön sürüm paketinin sağladığı
ön sürüm `agent-framework-foundry-hosting` paketi gerekir. Model hizmeti tarafından çağrılan barındırılan bir MCP aracından farklı olarak,
bu bağdaştırıcı aracı sürecinizde çalışır. Hem **araç keşfini** hem de araç çağrılarını doğrular
ve toolbox'ın araç başına onay ayarlarını Agent Framework onay isteklerine dönüştürür.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Bu değişkenleri kök dizininizde ayarlayın: `.env`. Kendi toolbox'ınızın güvenilir HTTPS uç noktasını kullanın:
bağdaştırıcı bu URL'ye bir Foundry taşıyıcı belirteci gönderir.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Önce doğrulayın.** Kimliği doğrulanmış bir MCP istemcisiyle **sürüme özgü** uç noktayı ve
> `tools/list` araç adlarını inceleyin. Listeleme, keşfin çalıştığını kanıtlar; alt hizmet erişimini değil: sürümü yükseltmeden önce
> salt okunur bir araç çağrısını test edin.

### Kullanım örneğini çalıştırma

Depo kök dizininden:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

8096 bağlantı noktası için yazdırılan yerel DevUI URL'sini açın. **8096**. İstenirse terminalinizde yazdırılan DevUI belirtecini kullanın; bu belirteç yalnızca bu yerel oturum içindir. Yukarıdaki örnek için “Microsoft
Learn'de Foundry toolbox ön koşullarını ara.” deyin. Aramayı onaylamadan önce araç adını ve bağımsız değişkenleri inceleyin.
Keşif veya çağrı şu yanıtı verirse
ya da `401` , hangi kimliğin `403`toolbox'a eriştiğini ve ayrı olarak hangi bağlantının onun alt hizmetine eriştiğini denetleyin.
Örnek yapılandırmasını kontrol etmek için

Azure kullanmadan **şunu çalıştırın:**, Bu örnek, bir Foundry projesi yerine geri döngü MCP sunucusu ve sentetik belirteç kullanır. `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Bu örnek, Foundry projesi değil, geri döngü MCP sunucusu ve sentetik belirteç kullanır.

---

## 5. Sürüm oluşturma: araç değişikliklerini güvenle yayımlama

Toolbox sürüm oluşturma, değişikliklerin ne zaman yürürlüğe gireceğini açıkça denetlemenizi sağlar:

1. **Oluşturun** güncellenmiş araç kümesini içeren yeni bir toolbox sürümü.
2. **Test edin** sürüme özgü (geliştirici) uç noktasında.
3. **Yükseltin** sürümü `default_version` hazır olduğunuzda.

Şuna işaret eden her aracı **tüketici** uç noktası yükseltilen sürümü otomatik olarak kullanır; **hiçbir
kod değişikliği veya yeniden dağıtım gerekmez**. (Oluşturduğunuz ilk sürüm otomatik olarak varsayılana yükseltilir.)

Bu, araç yönetişimindeki mavi/yeşil dağıtıma benzer: değişikliği yalıtılmış biçimde doğrular,
ardından varsayılanı tüm tüketiciler için aynı anda değiştirirsiniz.

---

## 6. Yönetişim: Toolbox denetimi nasıl geliştirir?

Toolbox **varsayılan olarak yönetilir**. Bilmeniz gereken yönetişim araçları:

- **RBAC.** Araç geliştiricisine **Foundry User** rolünü toolbox'ın projesinde verin; bu geliştirici **sürümleri** yönetir ve OAuth akışlarında kimliği vekâleten kullanılan her
  son kullanıcıya **da ilgili rolü verin.** Prompt aracılarının kendi örnek kimliklerine de bu atama gerekir. Barındırılan aracılarda,
  geliştirici izinlerinizin çalışma zamanına aktarılacağını varsaymak yerine, çağıran kimliği ve bağlantının kimlik doğrulama gereksinimlerini
  doğrulayın.
  Merkezi kimlik bilgileri
- **Araç kimlik bilgileri Foundry.** bağlantılarında tutulur **ve aracı kodunda**, değil;
  platform bunları ekler ve çalışma zamanında belirteçleri yeniler. `.env` Koruma önlemleri
- **RAI ilkesi (Adlandırılmış bir sorumlu yapay zekâ ilkesini).** aracılığıyla bir toolbox sürümüne ekleyin. İlke,
  `policies.rai_config.rai_policy_name`toolbox katmanında **herhangi bir**, model düzeyindeki içerik filtresinden bağımsız olarak
  çalışır ve araç girdileriyle çıktılarını tarar.
- **MCP onayı.** `tools/list` araç başına ilke bilgisini bildirir. Toolbox uç noktası **engelleme yapmaz**
  ; `tools/call` için `require_approval="always"`aracı çalışma zamanı **her çağrıdan önce duraklamalı ve** kullanıcının kararını
  beklemelidir. Bağdaştırıcının meta veri ilkesini genel bir “hiçbir zaman isteme” ayarıyla geçersiz kılmayın. Bkz.
  Araç onayını uygulama [Özel ağ iletişimi](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Toolbox, ağ trafiğini kendi ağı içinde tutmak.** isteyen kuruluşlar için sanal ağ yapılandırmalarını destekler.
  Görünürlük
- **Araçlar merkezi olarak kataloglandığından, sonunda hangi araçların.** var olduğunu ve kimlerin kullandığını gösteren bir envanter elde edersiniz.
  Uygulamalı alıştırmalar

---

## Ders 4'ü yeniden düzenleme

1. **Ders 4'teki aracı, Microsoft Learn MCP aracını sabit kodlar. Bu aracı.** bir toolbox'a nasıl taşıyacağınızı ve
   öğesini toolbox tüketici `agent-tools` uç noktasına nasıl yönlendireceğinizi tasarlayın. Neler değişir `main.py` ? Artık neler burada yer almaz?
   Sürüm yükseltmesi tasarlama `main.py`Canlı bir toolbox'a Web Search aracı eklemeniz gerekiyor; bu toolbox'ı beş
2. **aracı kullanıyor. Oluşturma → test etme → yükseltme sırasını açıklayın ve beş aracının hiçbirini neden.** yeniden dağıtmanız gerekmediğini belirtin.
   Kimlik doğrulama kimliklerini seçme
   OAuth tabanlı bir MCP aracısını bir
3. **toolbox üzerinden çağıran barındırılan bir aracı için, hangi kimliklerin.** Foundry User
   rolüne neden ihtiyaç duyduğunu listeleyin. **Koruma önleminin yerleştirilmesi** Model düzeyindeki içerik filtresiyle
4. **toolbox koruma önlemi arasındaki farkı açıklayın ve özellikle toolbox koruma önlemine ihtiyaç duyduğunuz bir duruma örnek verin..** İlgili konu: beceriler
   Bir toolbox, aracının çağırabileceği öğeler olan

---

## araçları

paylaşır. Bir **beceri** (ise)bir aracının izlediği, sürümlendirilmiş bilgi birikimini **içeren yönergeleri paylaşır.** Ders 14 **önizleme** (ikisini karşılaştırır ve bir becerinin nasıl oluşturulup sürümlendirileceğini gösterir.). [Kaynaklar](../lesson-14-memory-and-skills/README.md) (Foundry'de toolbox oluşturma, test etme ve dağıtma) Araç kataloğu — Foundry Agent Service

---

## Microsoft Agent Framework — Microsoft Foundry sağlayıcısı

- [araçlar](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Koruma önlemlerine genel bakış](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [VS Code'da Foundry'yi kullanmaya başlama (Foundry Toolkit)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Model Context Protocol](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Foundry Agent Service'e genel bakış (Foundry Agent Service'te prompt aracılar)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Prompt aracılarla Microsoft Copilot harness kullanma](https://modelcontextprotocol.io/)
- [önizleme](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Microsoft Copilot harness duyurusu ve barındırılan aracı dayanıklılığı](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot harness tarafından desteklenen Copilot Studio aracıları (Kaynaklar)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness'i kullanmaya başlayın](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot harness'i kullanan aracılar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot için bildirimsel ve özel altyapı aracılarını karşılaştırma](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework'ün Foundry Agent Service ile entegrasyonu](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Önceki:** [Ders 5 — Üretim Ortamında Barındırılan Ajanlar](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Sonraki:** [Ders 7 — Çoklu Ajan ve A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->