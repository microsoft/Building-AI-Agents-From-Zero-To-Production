# Ders 7: Çoklu Aracı Düzenleme ve Aracıdan Aracıya (A2A)

Şunlar tarafından [Ders 6](../lesson-6-toolbox/README.md) yönetilen araçlar ve barındırılan aracılar oluşturabilirsiniz.
Ancak gerçek sistemlerde nadiren yalnızca **bir** aracı kullanılır. Ölçek büyüdükçe **birçok** aracıyı bir araya getirirsiniz; bazıları size
aittir, bazıları başka ekiplere aittir, bazılarıysa tamamen başka kuruluşlarda çalışır. Bu ders, aracıların
nasıl birlikte çalıştığını **anlatıyor**.

Çok aracılı tasarımın bir biçimiyle zaten
[Ders 2'deki `agent-orchestration.py`](../lesson-2-agent-development/README.md): **devir**
örüntüsünde karşılaştınız; burada bir triyaj aracısı istekleri uzmanlara yönlendirir **tek bir işlem içinde**. Bu ders sizi
bir üst düzeye çıkarıyor: **Aracıdan Aracıya (A2A)**, bağımsız olarak çalışan aracılar için açık protokole,
**ağ bağlantılı hizmetler** oluşturan ve işlem, ekip ve kuruluş sınırlarını aşarak birbirlerini çağıran aracılara

## Öğrenme Hedefleri

Bu dersin sonunda şunları yapabileceksiniz:

- Aradaki farkı açıklamak: **işlem içi düzenleme** (devir/iş akışları) ile
  **Aracıdan Aracıya (A2A)** iletişimi ve doğru olanı seçmek.
- A2A yapı taşlarını açıklamak: **Agent Card**, **beceriler**, **görevler**, ve **keşif**.
- **Bir** Microsoft Agent Framework aracısını A2A hizmeti olarak kullanıma sunmak: `A2AExecutor`.
- **Ağ bağlantılı bir eş olarak** uzak bir aracı tüketmek: `A2AAgent`.
- A2A'ya kurumsal gereksinimleri uygulamak: **güvenlik, kimlik, yönetişim, gözlemlenebilirlik ve maliyet**.

---

## Ön Koşullar

1. Tamamlanmış [Ders 2](../lesson-2-agent-development/README.md) (aracı geliştirme ve düzenleme).
2. Sunucu için **bir**, Microsoft Foundry **projesi** ve `gpt-5-codex` dağıtımı; ayrıca
   **Azure CLI** ile kimlik doğrulaması yapılmış olmalıdır `az login`. Yerel istemcinin Azure kimlik bilgilerine ihtiyacı yoktur.
3. **Python 3.12+** ve kurs bağımlılıkları yüklü olmalıdır (`python -m pip install -r requirements.txt`
   depo kök dizininden). `agent-framework-a2a` **bağdaştırıcı** ön sürümdedir; örnek
   1.x A2A Python SDK'sını ve onun `http-server` eklentisini, HTTP sunmak için de Uvicorn'u kullanır.
4. Kök dizinde `FOUNDRY_PROJECT_ENDPOINT` ayarlayın `.env`. Kodlama dağıtımınızın özel bir
   adı varsa, `FOUNDRY_CODING_MODEL` değerini bu adla ayarlayın; varsayılan değer `gpt-5-codex`.

---

## 1. Aracıların birlikte çalışmasının iki yolu

Tek bir “çok aracılı” örüntü yoktur. Kendi **sınırınıza**:

| uygun olanı seçin | Örüntü | Aracılar nerede çalışır | Nasıl bağlanırlar |
|---------|------------------|------------------|----------|
| **Şu durumda kullanın / Devir** (İş Akışı) | Ders 2 | Tek işlem, tek kod tabanı (`HandoffBuilder`, `WorkflowBuilder`) | Bellek içi grafik |
| **Tüm aracılar size aitse ve bunları birlikte dağıtıyorsanız. (Aracıdan Aracıya)** (A2A) | bu ders | Açık **A2A protokolü** HTTP üzerinden, keşif ise **Agent Card'lar aracılığıyla yapılır** | Aracılar farklı ekiplere aittir/ve kuruluşlar, bağımsız olarak ölçeklenir ya da farklı çerçevelerle yazılır. |

Devir, **bir uygulama içindeki yönlendirmeyle**. ilgilidir. A2A ise **aracıları
bağımsız hizmetler olarak** birleştirmekle ilgilidir; işlev çağrılarından mikro hizmetlere geçişin aracı karşılığıdır.

Burada oluşturduğunuz özel çok aracılı düzenleme ve ağ bağlantılı A2A eşleri, Foundry'deki
**barındırılan aracı** yoluna uyar; Microsoft 365 Copilot **özel altyapı aracıları** da
aracıdan aracıya senaryoları destekler.
Microsoft Copilot altyapısı **(önizlemesi)** Foundry'de yerleşik alt aracılara görev devredebilir, ancak
bu, bağımsız olarak dağıtılan, ağ bağlantılı A2A eşleriyle aynı sınır değildir.
Foundry'nin [yönetilen A2A aracı](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
uzak aracıları **çağırmanın** başka bir yoludur: `a2a` 1.0 protokolü için genel kullanıma sunulmuştur;
`a2a_preview` 0.3 protokolü içinse önizleme aşamasındadır. Burada **sunucuyu ve istemciyi kendiniz**;
çalıştırırsınız; örnek bunları dağıtmaz.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Bunları birleştirirler.** kullanarak oluşturduğunuz bir düzenleyici `HandoffBuilder` şunlara **uzak A2A aracılarını**
> katılımcı olarak dahil edebilir; böylece işlem içi yönlendirme, kendileri herhangi bir yerde çalışan hizmetlere ulaşır.

---

## 2. A2A yapı taşları

A2A, Microsoft'a özgü olmayan bir **açık protokoldür** (Microsoft'a özgü değildir), bu nedenle bir A2A aracısı Microsoft
Agent Framework, LangGraph, özel kod veya başka bir şirketin yığını tarafından kullanılabilir. Dört kavram önemlidir:

- **Agent Card** — aracının
  `/.well-known/agent-card.json`adresinde yayımlanan ve **adını, açıklamasını, URL'sini, sürümünü,
  becerilerini ve yeteneklerini**. bildiren küçük bir JSON belgesidir. İstemci bu sayede **keşfeder** uzak aracının neler yapabileceğini.
- **Beceriler** — aracının yapabileceklerinin beyan edilmiş hâlidir (`id`, `name`, `description`, `tags`,
  `examples`). İstemciler (ve modeller) aracıyı çağırıp çağırmayacaklarına karar vermek için bunları kullanır.
- **Görevler** — hizmet bir iletiyi doğrudan döndürebilir veya isteği bir **görev** (olarak izleyebilir: gönderildi →
  çalışıyor → tamamlandı/veya başarısız oldu). Bu sunucu görevleri bellekte izler ve aracının
  akış hâlindeki metnini bir **yapıt olarak yayımlar**: ; istemcinin tamamlanan görevden okuduğu çıktı budur.
- **Keşif** — yalnızca bir URL verilen istemci, Agent Card'ı alır ve aracıyı nasıl çağıracağını öğrenir.

---

## 3. Bir aracıyı A2A hizmeti olarak kullanıma sunma — `a2a_server.py`

oluşturma **ve/sunma** tarafı, kodlama asistanını `A2AExecutor`ile sarar. İçinde
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` iki şey yapar. İlk olarak Agent Card'ı
şunları `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`bildirir: istemci
hem iletiyi nereye göndereceğini hem de nasıl kodlayacağını öğrenir. İkinci olarak sunucu iki uç noktayı kullanıma açar:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Aracı kodunun **değişmeden** — `A2AExecutor` kaldığına dikkat edin; bağdaştırıcı mevcut aracınızı protokole uyarlar.
Örnekteki `FoundryTextExecutor` Responses akışının bir ayrıntısını korur: son
metin anlık görüntüsü **yerine geçer** ve yanıtı ikinci kez eklemek yerine akış parçalarını değiştirir.
Agent Card, aracıyı herhangi bir A2A istemcisi için **keşfedilebilir** hâle getirir.

---

## 4. Uzak bir aracıyı kullanma — `a2a_client.py`

kullanma **tarafı** uzak bir aracıya **URL üzerinden**, bağlanır, Agent Card'ını alır ve onu
yerel bir aracı gibi çağırır. Şuraya bakın: [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

Burada `url` güvenilir sunucunun temel URL'si bulunur. Yalnızca `url` adresini `A2AAgent` ile birlikte geçirmek
yayımlanmış olanı almak yerine asgari bir kart oluşturur.

A2A'nın tüm amacı budur: çağıran taraf için uzak bir aracı, diğer tüm
`agent_framework` aracılar gibi davranır; dolayısıyla başka bir işlemde, başka bir makinede ve başka bir ekibin mülkiyetinde çalışıyor olsa bile onu bir iş akışına ekleyebilir veya ona devredebilirsiniz.
başka bir işlemde, başka bir makinede ve başka bir ekibin mülkiyetinde çalışır.

### Baştan sona çalıştırın

Bu komutları **depo kök dizininden**, iki terminalde de kurs ortamını kullanarak çalıştırın.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Kodlama asistanının yanıtının A2A protokolü üzerinden geldiğini göreceksiniz. Yayımlanan Agent Card'ı görmek için tarayıcıda
`http://localhost:9000/.well-known/agent-card.json` adresini açın.
9000 numaralı bağlantı noktası meşgulse, hem `A2A_PORT` hem de `A2A_SERVER_URL` değerini `.env`içinde değiştirin. Demo'da `A2A_HOST`
kimlik doğrulaması olmadığından **döngüsel adresle sınırlı tutun**. . Sunucuyu Ctrl+C ile durdurun.

**Azure olmadan:** çalıştırın `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A
testi kullanılabilir bir döngüsel bağlantı noktasında sunucu başlatır, Agent Card'ı keşfeder ve gerçek bir
JSON-RPC isteğini `A2AAgent`üzerinden gönderir. Model destekli aracının yerine belirleyici bir aracı kullanılır.

---

## 5. Kurumsal gereksinimler

Aracıları ağ bağlantılı hizmetlere dönüştürmek, her dağıtık sistemde bulunan kaygıları beraberinde getirir;
bunlara yapay zekâya özgü birkaç kaygı da eklenir:

- **Kimlik ve kimlik doğrulama.** Agent Card'daki `security_schemes` ve `security_requirements`
  **tanımlar;**, ancak kimlik doğrulamayı zorunlu kılmaz. Dağıtımdan önce kimlik doğrulamayı zorunlu kılın ve
  her çağıranın görev ve bağlam kimliklerini yetkilendirin. İstemciler kimlik bilgilerini bir
  `auth_interceptor`aracılığıyla ekleyebilir; ağ bağlantılı eşler için HTTPS ve güvenilir aracı URL'leri kullanın.
- **Yönetişim.** A2A'yı [Ders 6'daki Toolbox](../lesson-6-toolbox/README.md)ile birleştirin: uzak bir
  aracı, yönetilen bir **A2A aracı** olarak yayımlanabilir
  ve RBAC, kimlik bilgisi ekleme ile koruyucu ilke uygulamaları merkezi olarak geçerli olur.
- **Gözlemlenebilirlik.** İstek artık işlem sınırlarını aştığından, çağrı boyunca izleme bilgilerini aktarın.
  Etkinleştirin [Foundry Gözlemlenebilirliği'ni / OpenTelemetry'yi](../lesson-3-agent-evals/README.md) üzerinde **her ikisinde de** hem
  düzenleyicide hem de her uzak aracıda kullanarak uçtan uca tek bir iz elde edin.
- **Sürüm oluşturma.** Agent Card'da bir `version`bulunur. Ona bir API gibi yaklaşın: geriye dönük uyumlu eklemeler güvenlidir;
  bir becerinin sözleşmesinde geriye dönük uyumsuz değişiklikler yapmak yeni bir sürüm ve tüketiciler için geçiş dönemi gerektirir.
- **Güvenilirlik.** Uzak aracılar bağımsız olarak başarısız olabilir. Zaman aşımları ayarlayın (`A2AAgent(timeout=...)`) ve
  kısmi hataları ele alın. `InMemoryTaskStore` yeniden başlatıldığında görevleri kaybeder; üretim kopyaları için
  sahiplik denetimleri olan paylaşımlı, kalıcı bir depolama alanı gerekir.
- **Maliyet.** Uzak bir aracı sıfır, bir veya birkaç model çağrısı yapabilir. İstekleri birden çok aracıya dağıtmak belirteç
  harcamasını artırabilir; birçok aracıya yayın yapmak yerine **tek bir** uygun aracıya yönlendirmeyi tercih edin.

Bir eş aracıyı hemen çağırmak yerine zamanlamaya veya olaya göre daha sonra çalışması gereken bir aracı için
[Ders 10: rutinler](../lesson-10-routines/README.md) (önizleme).

---

## Uygulamalı Alıştırmalar

1. **İkinci bir hizmet ekleyin.** Kopyalayın `a2a_server.py` ve **employee-search** aracısını kendi Agent Card'ı ve becerileriyle
   9001 numaralı bağlantı noktasında kullanıma sunun. İkisini de çalıştırın ve bir istemcinin her birini çağırmasını sağlayın.
2. **Uzak eşleri düzenleyin.** Küçük bir `HandoffBuilder` (veya basit yönlendirici) oluşturun; katılımcıları
   iki `A2AAgent`hizmetinize işaret eden s öğesini
3. **içersin. Bir sorguyu doğru aracıya yönlendirin..** Güvenceye alın `auth_interceptor` İstemciye bir
   ekleyin ve sunucuda bearer token zorunlu kılın.
4. **Token eksikse ne bozulur? Üretimde token'ı nerede saklarsınız?.** Devir ve A2A
   Şu iki kısa paragrafı yazın: Ders 2'deki işlem içi devri ne zaman kullanmaya devam edersiniz, A2A'nın getirdiği ek karmaşıklık ne zaman haklı çıkar? Her biri için somut bir örnek verin.

---

## Kaynaklar

- [A2A aracılarını kendi sunucunuzda barındırma — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [İş akışı özellikleri ve çok aracılı düzenleme — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A protokol belirtimi](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service'ten bir A2A uç noktasına bağlanma](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service'e genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'te istem aracılar](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot altyapısını istem aracılarla kullanma (önizleme)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot altyapısı duyurusu ve barındırılan aracı dayanıklılığı](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio'da Microsoft Copilot altyapısıyla desteklenen aracılar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot için bildirim temelli ve özel altyapı aracılarını karşılaştırma](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework'ün Foundry Agent Service ile tümleştirilmesi](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Agent Framework ile uzak A2A aracılarına bağlanma](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Önceki:** [Ders 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->