# Ders 6: Microsoft Toolbox — Ajanlar için Yönetilen Araçlar

Yazan [Ders 5](../lesson-5-hosted-agents-production/README.md) barındırılan ajanınız şu ortamda çalışır:
üretimde, kuruluşunuzun ihtiyaç duyduğu depolama ve yönetişim duruşuyla. Ancak
Ders 4 ajanına geri dönün: her araç **sabit kodlanmıştı** içine `main.py` — Microsoft Learn MCP URL'si,
dosya arama vektör deposu vb. Bu tek bir ajan için işe yarar. Ancak **ölçeklenmez** onlarca ajanı ve ekibi olan bir
kuruluş için.

Bu derste **Microsoft Toolbox**: Foundry'nin seçilmiş bir araç kümesini tanımlamanızı sağlayan yöntemi tanıtılıyor:
araçları **bir kez**, yönetin **merkezi olarak**, ve bunları herhangi bir ajana bir **tek
yönetilen uç nokta üzerinden sunun**.

## Öğrenme Hedefleri

Bu dersin sonunda şunları yapabileceksiniz:

- Toolbox'ın çözdüğü araç çoğalması sorununu açıklamak.
- Şu ilkeleri açıklamak: **Oluşturma** ve **Kullanma** ve bir araç kutusunun içerebileceği araç türlerini.
- **Foundry SDK ile bir araç kutusu sürümü oluşturmak.** bir araç kutusu sürümü
- **Microsoft Agent Framework barındırılan ajanından tek bir MCP uç noktası üzerinden araç kutusu kullanmak.** bir araç kutusunu
- Ajan kodunu değiştirmeden veya yeniden dağıtmadan araç değişikliklerini yayımlamak için **sürüm oluşturmayı** kullanmak.
- Şunları içeren **yönetişimi**: RBAC, kimlik bilgisi enjeksiyonu ve koruma önlemi (RAI) ilkelerini uygulamak.

---

## Önkoşullar

1. Tamamlanmış [Ders 4](../lesson-4-agentdeployment/README.md) ve tercihen
   [Ders 5](../lesson-5-hosted-agents-production/README.md).
2. İzinle birlikte bir **Microsoft Foundry** araç kutusu kaynakları oluşturma ve yönetme projesi.
3. **Azure CLI** kimlik doğrulaması yapılmış olmalı: `az login`. Foundry araç kutusu API'leri aşağıdaki kodda gösterilen
   `https://ai.azure.com/.default` belirteç kapsamını (gerektirir).
4. **Python 3.12+** ve kurs bağımlılıkları yüklenmiş olmalı (`pip install -r ../requirements.txt`).
5. Güncel, kullanım dışı bırakılmamış bir model dağıtımı (örneğin `gpt-5.1`). Kullanım dışı bırakılmış GPT-4o'dan / ve GPT-4.1'den kaçının.

---

## 1. Sorun: araç çoğalması

Tek bir ajan; REST API'leri, MCP sunucuları, bağlayıcılar ve akışlar gibi birçok araca bağımlı olabilir; her birinin
kendi kimlik doğrulama modeli ve sorumlu ekibi vardır. Kuruluş genelinde ölçek büyüdükçe:

- Ekipler **aynı araçları yeniden uygular** bağımsız olarak.
- **Kimlik bilgileri yinelenir** ajanlar ve depolar arasında.
- **Yönetişim tutarsızlaşır** — her ajan ilkeyi kendi başına (uygular) ya da unutur.
- Araçların neler olduğu veya bunları kimin kullandığı konusunda **görünürlük çok azdır** .

Geliştiriciler takılır — modeller yetersiz olduğu için değil, **araç entegrasyonu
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

Kurumsal kuruluşlarda ağ geçitleri, kimlik bilgisi kasaları, ilkeler ve gözlemlenebilirlik gibi altyapılar zaten vardır.
Eksik olan, bunları bir araya getirip **yeniden kullanılabilir,
keşfedilebilir ve varsayılan olarak yönetilen bir yapıya dönüştüren geliştirici deneyimiydi**. İşte Toolbox budur.

---

## 2. Toolbox nedir?

Bir **Toolbox** bir **yönetilen Foundry kaynağıdır**. Seçilmiş bir araç kümesini bir kez tanımlar, bunları
Foundry'de merkezi olarak yönetir ve **MCP uyumlu tek bir uç nokta üzerinden sunarsınız** herhangi bir
ajan bunu kullanabilir. Çalışma zamanında platform **kimlik bilgilerini enjekte eder, belirteçleri yeniler ve
kurumsal ilkeleri uygular**.

Toolbox yönetilen bir kaynak olduğundan araç ekleyebilir, kaldırabilir veya yeniden yapılandırabilirsiniz; **ajanınızdaki kodu
değiştirmeden** — ajan her zaman aynı uç noktaya bağlanır.

Toolbox, araç yaşam döngüsünü dört ilkeyle kapsar; **Oluşturma** ve **Kullanma** bugün kullanılabilir:
olarak:

| İlke | Durum | Sağladığı olanak |
|--------|--------|-----------------|
| **Oluşturma** | Bugün kullanılabilir | Araçları seçin, kimlik doğrulamayı merkezi olarak yapılandırın ve her ekibin kullanabileceği yeniden kullanılabilir bir araç kutusu yayımlayın. |
| **Kullanma** | Bugün kullanılabilir | Herhangi bir ajanı, araç kutusundaki tüm araçları dinamik olarak keşfedip çağırmak için tek bir MCP uyumlu uç noktaya bağlayın. |

Kullanım yüzeyi **açıktır**: MCP uyumlu herhangi bir çalışma zamanı veya istemci araç kutusunu kullanabilir —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio veya
özel kod.

### Bir araç kutusunun içerebileceği araç türleri

Web Araması · MCP · Azure AI Search · Kod Yorumlayıcısı · Dosya Arama · OpenAPI · **Ajandan Ajana
(A2A)** · Fabric IQ · Araç Arama · Work IQ · Tarayıcı Otomasyonu · Beceri başvuruları ve ayrıca
**Koruma önlemi (RAI) ilkesi** araç kutusu katmanında uygulanır.

> **İpucu:** Bir `description` ekleyin **her** araca; böylece model doğru aracı seçebilir. Bir araç kutusu
> en fazla **her türden bir adsız araca izin verir** — aynı türdeki her ek örneğe
> benzersiz `name`bir ad verin, aksi hâlde `invalid_payload` hata alırsınız.

---

## 3. Araç kutusu oluşturma

Araç kutuları Foundry SDK'larıyla yönetilir: (Python/.NET/JavaScript), REST API `azd`ve
**VS Code için Microsoft Foundry Toolkit**. Python (`azure-ai-projects`) yaklaşımı şöyledir:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

Şunu fark edin: **yapmazsınız** : ajanda hiçbir gizli bilgi bulunmaz. Kimlik bilgileri bir Foundry
**bağlantısında** (`project_connection_id`) tutulur ve çağrı sırasında platform tarafından enjekte edilir.

> **Önizleme notu.** Toolbox **yönetimi** (oluşturma/ve sürümleri güncelleme) önizleme özelliğidir.
> Yukarıda gösterilen `project.toolboxes.*` işlemler önizleme SDK derlemelerinde ve REST API'de sunulur; `azd`,
> ayrıca **VS Code için Foundry Toolkit'te** bulunur — ancak **yer almaz** bu kursta sabitlenmiş `azure-ai-projects` SDK'de
> başka yerlerde kullanılıyor. Yukarıdaki kod parçacığını Oluşturma adımının genel biçimi olarak değerlendirin; tıklayarak ilerlemek için araç kutusunu
> Foundry portalında **veya** Foundry Toolkit'te **oluşturun.**. Aşağıdaki
> **Kullanma** adımı, kursta sabitlenen SDK ile bugün çalışır.

---

## 4. Ajanınızdan araç kutusu kullanma

Bir araç kutusu bir **MCP uç noktası**. sunar. İki yaklaşım vardır:

| Rol | Uç nokta | Kullanım amacı |
|------|----------|-------------|
| **Araç kutusu tüketicisi** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Ajanları bağlayın. Her zaman **varsayılan sürümü sunar**. |
| **Araç kutusu geliştiricisi** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Yükseltmeden önce belirli bir sürümü test edin. |

> **Ajanları *tüketici* uç noktasına bağlayın.** Her zaman varsayılan sürümü sunduğundan
> yeni sürümleri yükseltebilirsiniz **ajan kodunu değiştirmeden veya yeniden dağıtmadan**.

### Microsoft Agent Framework barındırılan ajanıyla tümleştirme

Ders 4'teki ajanın, sabit kodlanmış tek bir MCP aracı eklediğini hatırlayın: `client.get_mcp_tool(...)`. Toolbox ile
bunun yerine **tek bir** `MCPStreamableHTTPTool` araç kutusu uç noktasına yönlendirirsiniz — böylece ajan
elde eder **araç kutusundaki** her aracı, merkezi yönetişim altında:

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

Karşılık gelen `.env` (not: **güncel** bir model kullanın; örneğin `gpt-5.1`, **kullanmayın** kullanım dışı bırakılmış olanı
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **Önce doğrulayın.** Ajanın tamamını bağlamadan önce bir MCP istemci SDK'sını (`pip install mcp`) şuraya
> bağlayın: **sürüme özgü** uç noktaya ve beklendiği gibi yüklendiklerini doğrulamak için araçları listeleyin.

### Kullanım örneğini çalıştırın

Bu derste çalıştırılabilir, tüketici tarafında bir örnek sunuluyor: [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). Bu örnek
Ders 2'de öğrendiğiniz `FoundryChatClient.get_mcp_tool(...)` aynı yaklaşımı kullanır, ancak tek
MCP aracını sizin **araç kutunuzun** uç noktasına yönlendirir — böylece ajan araç kutusundaki yönetilen tüm araçlara erişir:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

Yazdırılan `http://localhost:8096` URL'yi açın ve araç kutunuzdaki araçlardan birini kullanan bir soru sorun. Araç kutusuna bir araç ekleyin veya yükseltin ve tekrar sorun —
bu **kodu
değiştirmeden** — merkezi yönetişim ve sürüm oluşturmanın işleyişini görün.

---

## 5. Sürüm oluşturma: araç değişikliklerini güvenle yayımlama

Toolbox sürüm oluşturma, değişikliklerin ne zaman geçerli olacağı üzerinde açık denetim sağlar:

1. **Oluşturun** güncellenmiş araç kümesiyle yeni bir araç kutusu sürümü.
2. **Test edin** sürüme özgü (geliştirici) uç noktasında.
3. **Yükseltin** sürümü `default_version` hazır olduğunuzda.

Şuraya yönlendirilmiş her ajan **tüketici** uç noktası, yükseltilen sürümü otomatik olarak alır — **hiçbir
kod değişikliği ve yeniden dağıtım gerekmez**. (Oluşturduğunuz ilk sürüm otomatik olarak varsayılana yükseltilir.)

Bu, araç yönetişimindeki mavi/yeşil dağıtımına denktir: değişikliği yalıtılmış bir ortamda doğrular,
ardından tüm tüketiciler için varsayılanı aynı anda değiştirirsiniz.

---

## 6. Yönetişim: Toolbox denetimi nasıl iyileştirir?

Toolbox **varsayılan olarak yönetilir**. Bilmeniz gereken yönetişim denetimleri:

- **RBAC.** Her kimliğe projede **Foundry User** rolünü verin: araç kutusu sürümlerini yöneten **geliştiriciye** , araçları
  çalışma zamanında **çağıran barındırılan ajanların yönetilen kimliğine** (ve OAuth akışlarında kimliği vekil olarak kullanılan
  son kullanıcıya). **Merkezi kimlik bilgileri** Araç kimlik bilgileri Foundry
- **bağlantılarında tutulur.** ajan kodunda **değil**, veya
  dosyalarında. Platform bunları enjekte eder ve belirteçleri çalışma zamanında yeniler. `.env` Koruma önlemleri
- **RAI ilkesi (Adlandırılmış bir sorumlu yapay zekâ ilkesini bir araç kutusu sürümüne).** aracılığıyla ekleyin.
  `policies.rai_config.rai_policy_name`Bu, **araç kutusu katmanında**, herhangi bir
  model düzeyindeki içerik filtresinden bağımsız olarak çalışır ve araç girdilerini ve çıktılarını denetler.
- **MCP onayı.** Araç başına `require_approval` bir MCP aracı çağrısının onay gerektirip gerektirmediğini denetler —
  Ders 5 §7'de gördüğünüz [aynı onay iş akışı yaklaşımıdır](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **Özel ağ iletişimi.** Toolbox, şu koşulu sağlayan kurumsal kuruluşlar için sanal ağ yapılandırmalarını destekler:
  trafiği kendi ağlarının içinde tutmak.
- **Görünürlük.** Araçlar merkezi olarak kataloglandığından, sonunda hangi araçların
  var olduğunu ve bunları kimin kullandığını görebilirsiniz.

---

## Uygulamalı alıştırmalar

1. **Ders 4'ü yeniden düzenleyin.** Ders 4 ajanı, Microsoft Learn MCP aracını sabit kodlar. Bu aracı bir
   araç kutusuna nasıl `agent-tools` taşıyacağınızı ve yönlendireceğinizi tasarlayın `main.py` araç kutusu tüketicisi
   uç noktasına. Neler değişir `main.py`içinde? Artık neler orada bulunmaz?
2. **Sürüm yükseltmesi tasarlayın.** Beş ajan tarafından kullanılan canlı bir araç kutusuna Web Search aracı eklemeniz gerekiyor.
   Oluştur → test et → yükselt sırasını açıklayın ve beş ajanın hiçbirinin neden
   yeniden dağıtılmasının gerekmediğini belirtin.
3. **Kimlik doğrulama kimliklerini seçin.** OAuth tabanlı bir MCP aracını
   araç kutusu üzerinden çağıran barındırılan bir ajan için hangi kimliklerin **Foundry User** rolüne ihtiyaç duyduğunu ve nedenini listeleyin.
4. **Koruma önleminin yerleştirilmesi.** Model düzeyindeki içerik filtresiyle bir
   araç kutusu koruma önlemi arasındaki farkı açıklayın ve özellikle araç kutusu koruma önlemine ihtiyaç duyduğunuz bir senaryo örneği verin.

---

## Kaynaklar

- [Foundry'de araç kutusu oluşturma, test etme ve dağıtma](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Araç kataloğu — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry sağlayıcısı (araçlar)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Koruma önlemlerine genel bakış](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code'da Foundry'yi kullanmaya başlama (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**Önceki:** [Ders 5 — Üretim Ortamında Barındırılan Ajanlar](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Sonraki:** [Ders 7 — Çoklu Ajan ve A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->