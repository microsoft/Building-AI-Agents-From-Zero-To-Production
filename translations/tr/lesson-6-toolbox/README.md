# Ders 6: Microsoft Toolbox — Aracılar için yönetilen araçlar

Bu aşamada, [Ders 5](../lesson-5-hosted-agents-production/README.md) barındırılan aracınız ... içinde çalışır
üretim ortamında, kuruluşunuzun ihtiyaç duyduğu depolama ve yönetim yaklaşımıyla çalışır. Ancak
Ders 4 aracına bakın: her araç **sabit kodlanmıştı** şunun içine: `main.py` — Microsoft Learn MCP URL'si,
dosya arama vektör deposu ve benzerleri. Bu, tek bir aracı için işe yarar. Ancak **ölçeklenmez** bir
düzine kadar aracı ve ekibi olan kuruluş için.

Bu derste **Microsoft Toolbox**: Foundry'nin seçilmiş bir araç kümesini tanımlamanızı sağlayan yöntemi
araçları **bir kez**, yönetip **merkezi olarak**, herhangi bir aracıya tek bir **yönetilen uç nokta
üzerinden sunma**. Yazılımın [Toolbox hizmeti genel kullanıma sunulmuştur](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
tek tek araçların ve istemci tümleştirmelerinin yayın durumu farklı olabilir.

## Öğrenme hedefleri

Bu dersin sonunda şunları yapabileceksiniz:

- Toolbox'ın çözdüğü araç dağınıklığı sorununu açıklamak.
- Toolbox araçlarının nasıl oluşturulacağını, bulunacağını, kullanılacağını ve yönetileceğini açıklamak.
- **Oluşturma** Foundry SDK'sıyla bir toolbox sürümü.
- **Kullanma** tek bir MCP uç noktası aracılığıyla yerel Microsoft Agent Framework aracısından toolbox.
- Araç değişikliklerini aracı kodunu değiştirmeden veya yeniden dağıtmadan sunmak için **sürüm oluşturmayı** kullanma.
- Uygulama **yönetimini**: RBAC, kimlik bilgisi ekleme ve koruma önlemi (RAI) ilkeleri.

---

## Ön koşullar

1. Tamamlanmış [Ders 4](../lesson-4-agentdeployment/README.md) ve tercihen
   [Ders 5](../lesson-5-hosted-agents-production/README.md).
2. Bir **Microsoft Foundry** toolbox kaynakları oluşturma ve yönetme iznine sahip proje.
3. **Azure CLI** kimlik doğrulaması yapılmış: `az login`. Örnek, belirteçleri almak için
   `https://ai.azure.com/.default` geliştirici kimliğinizi kullanır.
4. **Python 3.12+** kurs bağımlılıkları yüklenmiş olarak (`python -m pip install -r requirements.txt`
   depo kök dizininden).
5. Bir model dağıtımı (örneğin `gpt-5.1`). Kök dizinde `.env`şunu ayarlayın: `FOUNDRY_PROJECT_ENDPOINT`
   proje uç noktanız olarak `FOUNDRY_MODEL` ve **dağıtım adı olarak**.

---

## 1. Sorun: araç dağınıklığı

Tek bir aracı; REST API'leri, MCP sunucuları, bağlayıcılar ve akışlar gibi birçok araca bağımlı olabilir ve her birinin
kendi kimlik doğrulama modeli ve sorumlu ekibi vardır. Kuruluş genelinde ölçeği büyüttükçe:

- Ekipler **aynı araçları yeniden uygular** birbirinden bağımsız olarak.
- **Kimlik bilgileri yinelenir** aracılar ve depolar arasında.
- **Yönetim tutarsızlaşır** — her aracı, (uygular ya da unutur) ilkeleri kendi başına.
- Ayrıca **görünürlük çok azdır** hangi araçların mevcut olduğu veya bunları kimin kullandığı konusunda.

Geliştiriciler tıkanır — modeller yetersiz olduğu için değil, **araç tümleştirmesi
darboğaz hâline geldiği için**.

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

Kuruluşlarda ağ geçitleri, kimlik bilgisi kasaları, ilkeler ve gözlemlenebilirlik gibi altyapılar zaten bulunur.
Eksik olan, bunları **yeniden kullanılabilir,
keşfedilebilir ve varsayılan olarak yönetilen bir pakette sunan geliştirici deneyimiydi**. İşte Toolbox bunu sağlar.

---

## 2. Toolbox nedir?

Bir **Toolbox** bir **yönetilen Foundry kaynağıdır**. Seçilmiş araç kümesini bir kez tanımlar, bunları
Foundry'de merkezi olarak yönetir ve **MCP uyumlu tek bir uç nokta üzerinden sunarsınız** herhangi bir
aracının kullanabileceği. Çalışma zamanında platform; **kimlik bilgilerini ekleme, belirteç yenileme ve
kurumsal ilkeleri uygulama işlerini yürütür**.

Toolbox yönetilen bir kaynak olduğundan araçları ekleyebilir, kaldırabilir veya yeniden yapılandırabilirsiniz **şunları
aracınızın kodunu değiştirmeden** — aracı her zaman aynı uç noktaya bağlanır.

Bu [Toolbox genel bakışı](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
araçlarla çalışmanın dört yolunu açıklar:

| Temel alan | Sağladığı olanak |
|--------|-----------------|
| **Oluşturma** | Araçları seçin, bağlantılarını yapılandırın ve bir sürüm yayımlayın. |
| **Keşfetme** | Her model isteğinde tüm tanımları listelemek zorunda kalmadan ilgili araçları bulmak için araç aramayı kullanın. |
| **Kullanma** | Araçları keşfetmek ve çağırmak için aracıyı MCP uyumlu tek bir uç noktaya bağlayın. |
| **Yönetim** | Erişimi, ilkeleri ve sürüm yükseltmelerini merkezi olarak yönetin. |

Kullanım arayüzü **açıktır:**: MCP uyumlu tüm çalışma zamanları veya istemciler bir toolbox kullanabilir —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio veya
özel kod.

Toolbox'lar barındırılan aracılara ayrılmış değildir; farklı aracı türleri arasında paylaşılabilir.
Microsoft Copilot harness kullanan bir prompt aracısı **(önizleme)** toolbox çağırabilir; ancak aracının kendi
örnek kimliğinin **Foundry User** rolüne ayrıca sahip olması gerekir. Bu, kullanıcı rolünüzden bağımsızdır.
Bu rolü yalnızca aracı oluşturulduktan sonra atayın; bkz.
[harness kimliği ön koşulları](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox'ın içerebileceği araç türleri

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Aracıdan Aracıya
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill başvuruları (önizleme), ayrıca toolbox katmanında uygulanan bir
**Koruma önlemi (RAI) ilkesi** .

> **İpucu:** Modelin benzer araçları ayırt edebilmesi için farklı adlar ve açık açıklamalar kullanın.
> Desteklenen araç, bölge, model ve istemci bilgileri için [toolbox kılavuzuna](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> bakın.

---

## 3. Toolbox oluşturma

Kursun `azure-ai-projects` paketini kullanarak `project.toolboxes.create_version` ve araca özgü bir
araç sınıfıyla salt okunur
Microsoft Learn belgelerinde arama yapan bir sürüm yayımlayın. **Bu işlemi çalıştırmak Foundry projenize yazar.**. Zaten bir toolbox'ınız
varsa bu adımı atlayıp tüketici uç noktasını kullanın.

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
Foundry'de bir bağlantı **yapılandırın** ve bağlantıyı `project_connection_id`kullanarak belirtin; aracınıza API
anahtarı koymayın. Toolbox'ları REST API ile de yönetebilirsiniz: `azd`veya Foundry Toolkit ile.

---

## 4. Aracınızdan toolbox kullanma

Toolbox bir **MCP uç noktası sunar**. İki kullanım kalıbı vardır:

| Rol | Uç nokta | Kullanım amacı |
|------|----------|-------------|
| **Toolbox tüketicisi** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Aracıları bağlar. Her zaman **varsayılan sürümü sunar**. |
| **Toolbox geliştiricisi** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Yükseltmeden önce belirli bir sürümü test eder. |

> **Aracıları *tüketici* uç noktasına bağlayın.** Her zaman varsayılan sürümü sunduğundan,
> yeni sürümleri yükseltebilir **aracı kodunu değiştirmeden veya yeniden dağıtmadan**.

### Yerel aracıyı bağlayın

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) şunu kullanır: `FoundryToolbox`, bu da
ön sürüm `agent-framework-foundry-hosting` paketinde sağlanır. Model hizmetinin çağırdığı barındırılan bir MCP aracından farklı olarak
bu bağdaştırıcı aracı sürecinizde çalışır. Kimlik doğrulamasını **hem** araç keşfi hem de araç çağrıları için yapar
ve toolbox'ın araç başına onay ayarlarını Agent Framework onay isteklerine eşler.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Bu değişkenleri kök dizininizde ayarlayın: `.env`. Kendi toolbox'ınızın güvenilir HTTPS uç noktasını kullanın:
bağdaştırıcı bu URL'ye Foundry bearer belirteci gönderir.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Önce doğrulayın.** Kimlik doğrulaması yapılmış bir MCP istemcisi kullanarak **sürüme özgü** uç noktayı ve
> `tools/list` araç adlarını inceleyin. Listeleme, keşfin gerçekleştiğini kanıtlar; alt hizmete erişimi kanıtlamaz: sürümü yükseltmeden önce
> salt okunur bir araç çağrısını test edin.

### Kullanım örneğini çalıştırın

Depo kök dizininden:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Port için yazdırılan yerel DevUI URL'sini açın: **8096**. İstenirse terminalinizde yazdırılan DevUI belirtecini kullanın;
bu yalnızca yerel oturum içindir. Yukarıdaki örnek için “Foundry toolbox ön koşulları için Microsoft Learn'de
arama yap” diye sorun. Aramayı onaylamadan önce araç adını ve bağımsız değişkenlerini inceleyin. Keşif veya çağrı
şunu döndürürse: `401` ya da `403`, toolbox'a hangi kimliğin eriştiğini ve ayrıca hangi bağlantının
alt hizmetine eriştiğini kontrol edin.

Örnek bağlantılarını **Azure kullanmadan**, denetlemek için şunu çalıştırın: `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Bu örnek, Foundry projesi yerine yerel döngü geri döngüsü MCP sunucusu ve sentetik belirteç kullanır.

---

## 5. Sürüm oluşturma: araç değişikliklerini güvenle sunma

Toolbox sürüm oluşturma, değişikliklerin ne zaman devreye gireceğini açıkça denetlemenizi sağlar:

1. **Oluşturun:** güncellenmiş araç kümesini içeren yeni bir toolbox sürümü.
2. **Test edin:** sürüme özgü (geliştirici) uç noktasında.
3. **Yükseltin:** hazır olduğunuzda `default_version` sürümüne.

Şuraya yönlendirilmiş her aracı: **tüketici** uç noktası, yükseltilen sürümü otomatik olarak kullanır — **hiçbir
kod değişikliği veya yeniden dağıtım gerekmez**. (Oluşturduğunuz ilk sürüm otomatik olarak varsayılana yükseltilir.)

Bu, araç yönetimindeki mavi/yeşil dağıtım yaklaşımına denktir: değişikliği yalıtılmış biçimde doğrular,
ardından tüm tüketiciler için varsayılanı aynı anda değiştirirsiniz.

---

## 6. Yönetim: Toolbox denetimi nasıl iyileştirir?

Toolbox **varsayılan olarak yönetilir**. Bilmeniz gereken yönetim araçları:

- **RBAC.** Atayın **Foundry User** rolünü toolbox'ın projesinde **sürümleri yöneten** geliştiriciye
  ve OAuth akışlarında kimliği vekil olarak kullanılan her **son kullanıcıya** .
  Prompt aracılarının kendi örnek kimliklerine de bu rol atanmalıdır. Barındırılan aracılarda,
  geliştirici izinlerinizin çalışma zamanına aktarılacağını varsaymak yerine çağıran kimliği ve bağlantının kimlik doğrulama gereksinimlerini
  doğrulayın.
- **Merkezi kimlik bilgileri.** Araç kimlik bilgileri Foundry **bağlantılarında**, saklanır; aracı kodunda
  veya `.env` dosyalarda değil. Platform, çalışma zamanında bunları ekler ve belirteçleri yeniler.
- **Koruma önlemleri (RAI ilkesi).** Adlandırılmış bir sorumlu AI ilkesini şunun üzerinden toolbox sürümüne ekleyin:
  `policies.rai_config.rai_policy_name`. Bu ilke **toolbox katmanında**, herhangi bir
  model düzeyindeki içerik filtresinden bağımsız olarak çalışır ve araç girdileriyle çıktılarını tarar.
- **MCP onayı.** `tools/list` araç başına ilkeyi bildirir. Toolbox uç noktası **engelleme**
  uygulamaz `tools/call` şunun yerine: `require_approval="always"`aracı çalışma zamanı **kullanıcının kararını beklemeli** ve her çağrıdan önce duraklamalıdır.
  Bağdaştırıcının meta veri ilkesini genel bir “asla onay isteme” ayarıyla geçersiz kılmayın. Bkz.
  Araç onayını uygulama [Araç onayını uygulama](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Özel ağ iletişimi.** Toolbox, kuruluşların
  trafiği kendi ağlarında tutmasını sağlayan sanal ağ yapılandırmalarını destekler.
- **Görünürlük.** Araçlar merkezi olarak kataloglandığından, artık hangi araçların
  mevcut olduğunu ve bunları kimin kullandığını görebilirsiniz.

---

## Uygulamalı alıştırmalar

1. **Ders 4'ü yeniden düzenleyin.** Ders 4 aracısı, Microsoft Learn MCP aracını sabit kodlar. Bu aracı
   bir toolbox'a taşıyıp `agent-tools` şunun yönünü toolbox tüketici `main.py` uç noktasına çevirmeyi
   nasıl yapacağınızı tasarlayın. Neler değişir `main.py`? Orada artık neler bulunmaz?
2. **Sürüm yükseltmesi tasarlayın.** Beş aracı tarafından kullanılan canlı bir toolbox'a Web Search aracı eklemeniz gerekiyor.
   Oluşturma → test etme → yükseltme sırasını açıklayın ve beş aracının hiçbirinin neden
   yeniden dağıtılmasının gerekmediğini belirtin.
3. **Kimlik doğrulama kimliklerini seçin.** OAuth tabanlı bir MCP aracısını
   toolbox üzerinden çağıran barındırılan bir aracı için hangi kimliklerin **Foundry User** rolüne ihtiyaç duyduğunu ve nedenini listeleyin.
4. **Koruma önleminin yeri.** Model düzeyindeki içerik filtresiyle
   toolbox koruma önlemi arasındaki farkı açıklayın ve özellikle toolbox koruma önlemine ihtiyaç duyulan bir senaryo verin.

---

## İlgili konu: beceriler

Toolbox'lar **araçları** (aracının çağırabileceği şeyleri)paylaşır. Bir **beceri** ise **talimatları** (aracının izlediği, sürümlenmiş bir bilgi paketi). [paylaşır. Ders 14](../lesson-14-memory-and-skills/README.md) (önizleme) bu ikisini karşılaştırır ve bir becerinin nasıl oluşturulacağını ve sürümleneceğini gösterir.

---

## Kaynaklar

- [Foundry'de toolbox oluşturma, test etme ve dağıtma](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Araç kataloğu — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry sağlayıcısı (araçlar)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Koruma önlemlerine genel bakış](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code'da Foundry'yi kullanmaya başlama (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service'e genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'te prompt aracıları](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt aracılarıyla Microsoft Copilot harness kullanma (önizleme)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness duyurusu ve barındırılan aracı dayanıklılığı](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio'da Microsoft Copilot harness tarafından desteklenen aracılar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot için bildirimsel ve özel motor aracılarını karşılaştırın](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework'ün Foundry Agent Service ile tümleştirilmesi](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Önceki:** [Ders 5 — Üretim Ortamında Barındırılan Ajanlar](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Sonraki:** [Çoklu Ajan ve A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->