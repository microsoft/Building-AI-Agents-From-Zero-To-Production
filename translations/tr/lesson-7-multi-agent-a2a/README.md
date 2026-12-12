# Ders 7: Çoklu Aracı Orkestrasyonu ve Aracıdan Aracıya (A2A)

Şunları tamamladıktan sonra: [Ders 6](../lesson-6-toolbox/README.md) yönetilen araçlar ve barındırılan aracılar oluşturabilirsiniz.
Ancak gerçek sistemlerde nadiren **tek** bir aracı kullanılır. Ölçek büyüdükçe **birçok** aracıyı bir araya getirirsiniz — bazıları
size, bazıları diğer ekiplere, bazılarıysa tamamen farklı kuruluşlara aittir. Bu ders, aracıların nasıl
birlikte çalıştığıyla **ilgilidir.**.

Çok aracılı tasarımın bir türünü zaten
[Ders 2'deki `agent-orchestration.py`](../lesson-2-agent-development/README.md)şu kavramla tanıdınız: **devir**
deseni; bu desende bir triyaj aracısı, uzmanlara yönlendirme yapar **tek bir süreç içinde**. Bu ders, bir üst
düzeye çıkarak **Aracıdan Aracıya ((A2A))**, bağımsız olarak çalışan aracılar için açık protokolü ele alır; bu aracılar
**ağ bağlantılı hizmetlerdir** ve süreç, ekip ve kuruluş sınırlarını aşarak birbirlerini çağırırlar.

## Öğrenme Hedefleri

Bu dersin sonunda şunları yapabileceksiniz:

- Aradaki farkı açıklamak: **süreç içi orkestrasyon** (devir/iş akışları) ile
  **Aracıdan Aracıya ((A2A))** iletişimi ve doğru olanı seçmek.
- A2A yapı taşlarını açıklamak: **Aracı Kartı**, **beceriler**, **görevler**, ve **keşif**.
- **Bir** Microsoft Agent Framework aracısını A2A hizmeti olarak kullanıma sunmak `A2AExecutor`.
- **Bir** uzak aracıyı ağ bağlantılı bir eş olarak kullanmak `A2AAgent`.
- A2A'ya kurumsal gereksinimleri uygulamak: **güvenlik, kimlik, yönetişim, gözlemlenebilirlik ve maliyet**.

---

## Önkoşullar

1. Tamamlanmış [Ders 2](../lesson-2-agent-development/README.md) (aracı geliştirme ve orkestrasyon).
2. Sunucu için **sunucu**, bir **Microsoft Foundry** projesi ve bir `gpt-5-codex` dağıtımı; ayrıca
   **Azure CLI** ile kimlik doğrulaması yapılmış olmalı `az login`. Yerel istemcinin Azure kimlik bilgilerine ihtiyacı yoktur.
3. **Python 3.12+** ve ders bağımlılıkları yüklenmiş olmalı (`python -m pip install -r requirements.txt`
   depo kök dizininden). `agent-framework-a2a` **bağdaştırıcı** ön sürümdedir; örnekte
   1.x A2A Python SDK'sı, SDK'nın `http-server` ekstra paketi ve HTTP sunmak için Uvicorn kullanılır.
4. Kök dizinde `FOUNDRY_PROJECT_ENDPOINT` değerini ayarlayın `.env`. Kodlama dağıtımınızın özel bir
   adı varsa `FOUNDRY_CODING_MODEL` değerini o ada ayarlayın; varsayılan değer `gpt-5-codex`.

---

## 1. Aracıların birlikte çalışmasının iki yolu

Tek bir “çok aracılı” desen yoktur. Kendi **sınırınıza**:

| uygun olanı seçin | Aracıların çalıştığı yer | Bağlantı biçimleri | Kullanım durumu |
|---------|------------------|------------------|----------|
| **Devir / İş akışı** (Ders 2) | Tek süreç, tek kod tabanı | Bellek içi grafik (`HandoffBuilder`, `WorkflowBuilder`) | Tüm aracılar size aittir ve birlikte dağıtılır. |
| **Aracıdan Aracıya (A2A)** (bu ders) | Ayrı hizmetler, ayrı yaşam döngüleri | Açık **A2A protokolü** HTTP üzerinden; keşif, şu öğeler aracılığıyla yapılır: **Aracı Kartları** | Aracılar farklı ekiplere veya/kuruluşlara aittir, bağımsız ölçeklenir ya da farklı çatılarda yazılmıştır. |

Devir, **bir uygulama içindeki yönlendirmeyle**. A2A ise **aracıları bağımsız
hizmetler olarak** bir araya getirmekle ilgilidir — aracıların işlev çağrılarından mikro hizmetlere geçişine benzer.

Burada oluşturduğunuz özel çok aracılı orkestrasyon ve ağ bağlantılı A2A eşleri, Foundry'deki
**barındırılan aracı** yoluna uyar; Microsoft 365 Copilot **özel altyapı aracıları** da
aracıdan aracıya senaryoları destekler.
Foundry'deki Microsoft Copilot altyapısı **(önizleme sürümünde)** yerleşik alt aracılara iş devredebilir; ancak
bu, bağımsız dağıtılmış, ağ bağlantılı A2A eşlerinin sınırlarıyla aynı değildir.
Foundry'nin [yönetilen A2A aracı](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
uzak aracıları **çağırmanın** ayrı bir yoludur: `a2a` protokol 1.0 için genel kullanıma sunulmuştur;
`a2a_preview` protokol 0.3 içinse önizleme aşamasındadır. Burada **sunucuyu ve istemciyi kendiniz çalıştırırsınız**;
örnekte ikisi de dağıtılmaz.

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

> **Birlikte çalışırlar.** ile oluşturduğunuz bir orkestratör `HandoffBuilder` şunları **uzak A2A aracılarını**
> katılımcı olarak kullanabilir — süreç içi yönlendirme, istedikleri yerde çalışan hizmetlere yapılır.

---

## 2. A2A yapı taşları

A2A, Microsoft'a özgü olmayan **açık bir protokoldür** (Microsoft'a özgü değildir); dolayısıyla bir A2A aracısını Microsoft
Agent Framework, LangGraph, özel kod veya başka bir şirketin teknoloji yığını kullanabilir. Dört kavram önemlidir:

- **Aracı Kartı** — aracının
  `/.well-known/agent-card.json`adresinde yayımlanan ve şu bilgileri duyuran küçük bir JSON belgesidir: **ad, açıklama, URL, sürüm,
  beceriler ve yetenekler**. İstemci bu sayede **keşfeder** uzak aracının neler yapabileceğini.
- **Beceriler** — aracının yapabildiği ve beyan ettiği işlerdir (`id`, `name`, `description`, `tags`,
  `examples`). İstemciler (ve modeller) aracıyı çağırıp çağırmayacaklarına karar vermek için bunları kullanır.
- **Görevler** — hizmet doğrudan bir ileti döndürebilir veya isteği bir **görev** (olarak izleyebilir; görev sırasıyla gönderildi →
  çalışıyor → tamamlandı/veya başarısız oldu durumlarına geçer). Bu sunucu görevleri bellekte izler ve aracının
  akış halinde ilettiği metni bir **çıktı öğesi**: olarak yayımlar; istemci tamamlanan görevden bu çıktıyı okur.
- **Keşif** — yalnızca URL verilen bir istemci Aracı Kartı'nı getirir ve aracıyı nasıl çağıracağını öğrenir.

---

## 3. Bir aracıyı A2A hizmeti olarak kullanıma sunma — `a2a_server.py`

Oluşturma **oluşturma/sunma** tarafı, kodlama asistanını `A2AExecutor`ile sarmalar. İçinde
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` iki şey yapar. İlk olarak Aracı Kartı
bildirimde bulunur `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: istemci
hem iletiyi nereye göndereceğini hem de nasıl kodlayacağını öğrenir. İkinci olarak sunucu iki uç nokta ekler:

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

Aracı kodunun **değişmediğine** — `A2AExecutor` dikkat edin; mevcut aracınızı protokole
uyarlar. Örnekteki `FoundryTextExecutor` Responses akışının bir ayrıntısını
korur: son **metin anlık görüntüsü** yanıtı ikinci kez eklemek yerine akış parçalarının yerini alır.
Aracı Kartı, onu her A2A istemcisi tarafından **keşfedilebilir** kılan şeydir.

---

## 4. Uzak bir aracıyı kullanma — `a2a_client.py`

Kullanma **kullanma** tarafı, uzak bir aracıya **URL üzerinden**, bağlanır, Aracı Kartı'nı getirir ve aracı çağırır
tıpkı yerel bir aracı gibi. Bkz. [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Burada `url` güvenilir sunucunun temel URL'si bulunur. Yalnızca `url` iletmek `A2AAgent` yayımlanmış kartı getirmek yerine
en yalın kartı oluştururdu.

A2A'nın bütün amacı budur: çağıran taraf açısından uzak bir aracı, diğer tüm aracılar gibi davranır
`agent_framework` ; dolayısıyla onu bir iş akışına ekleyebilir veya ona iş devredebilirsiniz — başka bir süreçte, başka bir makinede, başka bir ekibin mülkiyetinde çalışsa bile.
farklı bir ekibe aittir.

### Baştan sona çalıştırma

Bu komutları **depo kök dizininden**, her iki terminalde de ders ortamını kullanarak çalıştırın.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Kodlama asistanının yanıtının A2A protokolü üzerinden geldiğini göreceksiniz. Yayımlanan Aracı Kartı'nı görmek için tarayıcıda
`http://localhost:9000/.well-known/agent-card.json` adresini açın.
9000 numaralı bağlantı noktası meşgulse hem `A2A_PORT` hem de `A2A_SERVER_URL` değiştirin `.env`. `A2A_HOST`
değerini döngüsel bağlantıda tutun: demoda **kimlik doğrulama yoktur**. Sunucuyu Ctrl+C ile durdurun.

**Azure kullanmadan:** çalıştırın `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A
testi kullanılabilir bir döngüsel bağlantı noktasında sunucu başlatır, Aracı Kartı'nı keşfeder ve gerçek bir
JSON-RPC isteği gönderir `A2AAgent`. Yalnızca model kullanan aracının yerine belirleyici bir aracı kullanılır.

---

## 5. Kurumsal gereksinimler

Aracıları ağ bağlantılı hizmetlere dönüştürmek, her dağıtık sistemde görülen gereksinimleri beraberinde getirir —
bunlara yapay zekâya özgü birkaç gereksinim de eklenir:

- **Kimlik ve kimlik doğrulama.** Aracı Kartı'ndaki `security_schemes` ve `security_requirements`
  **öğeleri kimlik doğrulamayı**, açıklar, ancak zorunlu kılmaz. Dağıtımdan önce kimlik doğrulamayı zorunlu kılın ve
  her çağıranın görev ve bağlam kimlikleri için yetkilendirme yapın. İstemciler kimlik bilgilerini bir
  `auth_interceptor`aracılığıyla ekleyebilir; ağ bağlantılı eşler için HTTPS ve güvenilir aracı URL'leri kullanın.
- **Yönetişim.** A2A'yı [Ders 6'daki Toolbox](../lesson-6-toolbox/README.md)ile birleştirin: uzak bir
  aracı, yönetilen bir araç kutusu içinde **A2A aracı** olarak yayımlanabilir; böylece RBAC, kimlik bilgisi ekleme
  ve korkuluk ilkeleri merkezi olarak uygulanır.
- **Gözlemlenebilirlik.** İstek artık süreç sınırlarını aştığından, çağrı boyunca izleme verilerini aktarın.
  Şunu etkinleştirin: [Foundry Gözlemlenebilirliği / OpenTelemetry](../lesson-3-agent-evals/README.md) üzerinde **hem** orkestratörde
  hem de her uzak aracıda; böylece uçtan uca tek bir iz elde edersiniz.
- **Sürüm oluşturma.** Aracı Kartı bir `version`öğesine sahiptir. Bunu bir API gibi değerlendirin: geriye dönük uyumlu eklemeler güvenlidir;
  bir becerinin sözleşmesini bozan değişiklikler için yeni bir sürüm ve tüketicilere geçiş süresi gerekir.
- **Güvenilirlik.** Uzak aracılar birbirlerinden bağımsız olarak başarısız olabilir. Zaman aşımları belirleyin (`A2AAgent(timeout=...)`) ve
  kısmi başarısızlıkları yönetin. `InMemoryTaskStore` yeniden başlatıldığında görevleri kaybeder; üretim çoğaltmaları için
  sahiplik denetimleri olan paylaşımlı, kalıcı bir depolama alanı gerekir.
- **Maliyet.** Uzak bir aracı hiç, bir veya birden fazla model çağrısı yapabilir. İstekleri çok sayıda aracıya dağıtmak belirteç
  harcamasını artırabilir; birçok aracıya yayın göndermek yerine **tek** uygun aracıya yönlendirmeyi tercih edin.

Bir eş aracıyı hemen çağırmak yerine bir programa veya olaya göre daha sonra çalışması gereken bir aracı için bkz.
[Ders 10: rutinler](../lesson-10-routines/README.md) (önizleme).

---

## Uygulamalı alıştırmalar

1. **İkinci bir hizmet ekleyin.** Kopyalayın: `a2a_server.py` şu aracıyı kullanıma sunmak için **employee-search** aracısını, kendine ait Aracı Kartı ve becerileriyle
   9001 numaralı bağlantı noktasında çalıştırın. İkisini de başlatıp bir istemcinin her birini çağırmasını sağlayın.
2. **Uzak eşleri orkestre edin.** Küçük bir `HandoffBuilder` (veya basit bir yönlendirici) oluşturun; katılımcıları
   iki `A2AAgent`s hizmetini işaret etsin. Bir sorguyu doğru olana yönlendirin.
3. **Güvenli hale getirin.** İstemciye bir `auth_interceptor` ekleyin ve sunucuda bir bearer token isteyin.
   Token eksikse ne bozulur? Üretimde token'ı nerede saklarsınız?
4. **Devir ve A2A.** İki kısa paragraf yazın: Ders 2'deki süreç içi
   devri ne zaman tercih edersiniz, A2A'nın ek karmaşıklığı ne zaman gerekçelendirilir? Her biri için somut bir örnek verin.

---

## Kaynaklar

- [A2A aracılarını kendi ortamınızda barındırma — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [İş akışı özellikleri ve çok aracılı orkestrasyon — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A protokol belirtimi](https://a2a-protocol.org/)
- [A2A Python SDK'sı (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service'ten A2A uç noktasına bağlanma](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service'e genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'teki istem aracıları](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [İstem aracılarıyla Microsoft Copilot altyapısını kullanma (önizleme)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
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