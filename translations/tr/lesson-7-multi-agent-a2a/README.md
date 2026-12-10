# Ders 7: Çoklu Ajan Orkestrasyonu ve Ajandan Ajana (A2A)

Hazırlayan [Ders 6](../lesson-6-toolbox/README.md) yönetilen araçlar ve barındırılan ajanlar oluşturabilirsiniz.
Ancak gerçek sistemlerde nadiren **tek** ajan kullanılır. Ölçek büyüdükçe **birçok** ajanı bir araya getirirsiniz; bazılarına siz
sahip olursunuz, bazıları başka ekiplere, bazılarıysa tamamen başka kuruluşlara aittir. Bu ders,
ajanların nasıl **birlikte çalıştığı**.

Çoklu ajan tasarımının bir biçimiyle zaten
[Ders 2'deki `agent-orchestration.py`](../lesson-2-agent-development/README.md): **devretme**
bir triyaj ajanının uzmanlara yönlendirme yaptığı örüntü **tek bir süreç içinde**. Bu ders bir
seviye yukarı çıkarak **Ajandan Ajana (A2A)**, bağımsız olarak çalışan ajanlar için açık protokolü ele alır; bu ajanlar
**ağ bağlantılı hizmetlerdir** ve süreç, ekip ve kuruluş sınırlarını aşarak birbirlerini çağırırlar.

## Öğrenme Hedefleri

Bu dersin sonunda şunları yapabileceksiniz:

- Aradaki farkı açıklamak: **süreç içi orkestrasyon** (devretme/iş akışları) ile
  **Ajandan Ajana (A2A)** iletişimi ve doğru olanı seçmek.
- A2A yapı taşlarını açıklamak: **Agent Card**, **beceriler**, **görevler**, ve **keşif**.
- **Bir Microsoft Agent Framework ajanını** A2A hizmeti olarak kullanıma sunmak `A2AExecutor`.
- **Uzak bir ajanı** ağ bağlantılı bir eş olarak kullanmak `A2AAgent`.
- A2A'ya kurumsal gereksinimleri uygulamak: **güvenlik, kimlik, yönetişim, gözlemlenebilirlik ve maliyet**.

---

## Ön Koşullar

1. Tamamlamış olmak: [Ders 2'yi](../lesson-2-agent-development/README.md) (ajan geliştirme ve orkestrasyon).
2. Bir **Microsoft Foundry** projesi ve güncel bir model dağıtımı (örneğin `gpt-5.1`, ve
   `gpt-5-codex` kodlama örneği için). Kullanımdan kaldırılmış GPT-4o'dan kaçının / GPT-4.1.
3. **Azure CLI** ile kimlik doğrulaması yapılmış: `az login`.
4. **Python 3.12+** dersin bağımlılıkları yüklenmiş olarak (`pip install -r ../requirements.txt`).
   Ders 7'de önizleme `agent-framework-a2a`, `a2a-sdk`ve `uvicorn` paketleri ekleniyor.
5. `FOUNDRY_PROJECT_ENDPOINT` ve `FOUNDRY_MODEL` belirtilmiş olmalı `.env` (dersin README dosyasına bakın).

---

## 1. Ajanların birlikte çalışmasının iki yolu

Tek bir "çoklu ajan" örüntüsü yoktur. Size uygun olanı seçin **sınıra**:

| Örüntü | Ajanların çalıştığı yer | Bağlantı biçimleri | Kullanım durumu |
|---------|------------------|------------------|----------|
| **Devretme / İş Akışı** (Ders 2) | Tek süreç, tek kod tabanı | Bellek içi grafik (`HandoffBuilder`, `WorkflowBuilder`) | Tüm ajanlar size aittir ve birlikte dağıtılır. |
| **Ajandan Ajana (A2A)** (bu ders) | Ayrı hizmetler, ayrı yaşam döngüleri | Açık **A2A protokolü** HTTP üzerinden; keşif şu yolla yapılır: **Agent Card'lar** | Ajanlar farklı ekiplere aittir/kuruluşlar arasında yer alır, bağımsız olarak ölçeklenir veya farklı çerçevelerde yazılır. |

Devretme, **bir uygulama içindeki yönlendirmeyle**. A2A ise **ajanları şu şekilde bir araya getirmekle ilgilidir:
bağımsız hizmetler** — işlev çağrılarından mikro hizmetlere geçişin ajan karşılığı.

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

> **Bir araya getirilebilirler.** ile oluşturduğunuz bir düzenleyici `HandoffBuilder` şunlara sahip olabilir: **uzak A2A ajanları**
> katılımcılar olarak — süreç içi yönlendirmeyle, her yerde çalışabilen hizmetlere.

---

## 2. A2A yapı taşları

A2A, **açık bir protokoldür** (Microsoft'a özgü değildir), dolayısıyla bir A2A ajanı Microsoft
Agent Framework, LangGraph, özel kod veya başka bir şirketin yığını tarafından kullanılabilir. Dört kavram önemlidir:

- **Agent Card** — şu adreste yayımlanan küçük bir JSON belgesi:
  `/.well-known/agent-card.json`, ajanın **adını, açıklamasını, URL'sini, sürümünü,
  becerilerini ve yeteneklerini**. Bir istemci bu sayede **keşfeder** uzak bir ajanın neler yapabileceğini.
- **Beceriler** — ajanın yapabileceği beyan edilmiş işler (`id`, `name`, `description`, `tags`,
  `examples`). İstemciler (ve modeller) ajanı çağırıp çağırmamaya karar vermek için bunları kullanır.
- **Görevler** — bir A2A ajanına yapılan çağrı bir **görevdir** ve bir yaşam döngüsü vardır (gönderildi → çalışıyor →
  tamamlandı/başarısız oldu). Sunucu, görevleri bir **görev deposunda**; izler; akış halinde güncellemeler desteklenir.
- **Keşif** — yalnızca URL verilen bir istemci, Agent Card'ı alır ve ajanı nasıl çağıracağını öğrenir.

---

## 3. Bir ajanı A2A hizmeti olarak kullanıma sunma — `a2a_server.py`

Sarmalayıcı **oluşturma/sunma** tarafı, herhangi bir Microsoft Agent Framework ajanını şu bileşenle sarar: `A2AExecutor` ve bunu bağlar
bir A2A HTTP uygulamasına. Bkz. [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py). Temel bağlantı düzeni:

```python
from agent_framework.a2a import A2AExecutor
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

agent = client.as_agent(name="coding-assistant", instructions="...")

agent_card = AgentCard(
    name="Coding Assistant",
    description="Generates runnable code samples...",
    url="http://localhost:9000/",
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text"],
    default_output_modes=["text"],
    skills=[AgentSkill(id="generate-code", name="Generate code",
                       description="Write a runnable code snippet.", tags=["code"])],
)

request_handler = DefaultRequestHandler(
    agent_executor=A2AExecutor(agent),
    task_store=InMemoryTaskStore(),
)
app = A2AStarletteApplication(agent_card=agent_card, http_handler=request_handler).build()
# served with uvicorn on port 9000
```

Ajan kodunun **değişmediğine** — `A2AExecutor` dikkat edin; bu bileşen mevcut ajanınızı protokole uyarlar.
Agent Card, onu **keşfedilebilir** kılan ve herhangi bir A2A istemcisinin erişmesini sağlayan unsurdur.

---

## 4. Uzak bir ajanı kullanma — `a2a_client.py`

İstemci **kullanma** tarafı, uzak bir ajana **URL üzerinden bağlanır**, Agent Card'ını alır ve onu çağırır
tıpkı yerel bir ajan gibi. Bkz. [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

A2A'nın bütün amacı budur: çağıran taraf açısından uzak bir ajan, başka herhangi bir
`agent_framework` ajan gibi davranır; dolayısıyla farklı bir süreçte, farklı bir makinede ve farklı bir ekibin mülkiyetinde çalışsa bile onu bir iş akışına ekleyebilir veya işi ona devredebilirsiniz.
farklı bir süreçte, farklı bir makinede ve farklı bir ekibin mülkiyetinde çalışır.

### Baştan sona çalıştırın

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

Kodlama asistanının yanıtının A2A protokolü üzerinden geldiğini göreceksiniz. Yayımlanmış Agent Card'ı görmek için tarayıcıda
`http://localhost:9000/.well-known/agent-card.json` açın.

---

## 5. Kurumsal konular

Ajanları ağ bağlantılı hizmetlere dönüştürmek, dağıtık sistemlerdeki aynı konuları gündeme getirir —
bunlara yapay zekâya özgü birkaç konu da eklenir:

- **Kimlik ve kimlik doğrulama.** Bir A2A ajanını asla kimlik doğrulaması olmadan kullanıma sunmayın. Agent Card şu bilgiyi taşır:
  `security` / `security_schemes`, ve `A2AAgent` bir `auth_interceptor` kabul eder; böylece çağıranlar
  kimlik bilgilerini (OAuth bearer token'ları, API anahtarları). Entra ID kullanın / yönetilen kimliklerini
  üretimde hizmetler arası kimlik doğrulama için; hizmeti bir ağ geçidinin arkasına yerleştirin.
- **Yönetişim.** A2A'yı şu bileşenle birleştirin: [Ders 6'nın Araç Kutusu](../lesson-6-toolbox/README.md): uzak bir
  ajan şu şekilde yayımlanabilir: **A2A aracı** yönetilen bir araç kutusunun içinde; böylece RBAC, kimlik bilgisi ekleme
  ve koruma ilkeleri merkezi olarak uygulanır.
- **Gözlemlenebilirlik.** Bir istek artık süreç sınırlarını aşıyor; bu nedenle çağrı boyunca izleme bilgilerini aktarın.
  Etkinleştirin: [Foundry Gözlemlenebilirliği / OpenTelemetry](../lesson-3-agent-evals/README.md) hem **hem de** üzerinde
  düzenleyici ve her bir uzak ajan için etkinleştirerek uçtan uca tek bir iz elde edin.
- **Sürüm oluşturma.** Agent Card bir `version`içerir. Ona bir API gibi davranın: geriye dönük uyumlu eklemeler güvenlidir;
  bir becerinin sözleşmesini bozan değişiklikler için yeni bir sürüm ve tüketicilere geçiş süresi gerekir.
- **Güvenilirlik.** Uzak ajanlar birbirlerinden bağımsız olarak başarısız olabilir. Zaman aşımı belirleyin (`A2AAgent(timeout=...)`), ve
  kısmi hataları yönetin; yavaş bir eşin tüm orkestrasyonu engellemesine izin vermeyin.
- **Maliyet.** Her uzak ajan çağrısı ayrı bir model çağrısıdır. Çağrıları çoğaltmak token harcamasını artırır —
  bunu bütçelendirin ve birçok ajana yayın yapmak yerine **en iyi** ajana yönlendirmeyi tercih edin.

---

## Uygulamalı alıştırmalar

1. **İkinci bir hizmet ekleyin.** Kopyalayın `a2a_server.py` hizmeti, **employee-search** ajanını şu bağlantı noktasında kullanıma sunacak şekilde:
   kendi Agent Card'ı ve becerileriyle 9001. Her ikisini de çalıştırın ve bir istemcinin her birini çağırmasını sağlayın.
2. **Uzak eşleri orkestre edin.** Küçük bir `HandoffBuilder` (veya basit bir yönlendirici) oluşturun; katılımcıları
   iki `A2AAgent`s içererek iki hizmetinize yönlendirsin. Bir sorguyu doğru olana yönlendirin.
3. **Güvenli hâle getirin.** Bir `auth_interceptor` istemciye ekleyin ve sunucuda bearer token isteyin.
   Token eksikse ne bozulur? Üretimde token'ı nerede saklarsınız?
4. **Devretme ve A2A.** İki kısa paragraf yazın: Ders 2'deki süreç içi
   devretmeyi hangi durumda kullanırdınız; A2A'nın getirdiği ek karmaşıklık hangi durumda haklı çıkar? Her biri için somut bir örnek verin.

---

## Kaynaklar

- [Ajandan Ajana (A2A) — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [Çoklu ajan orkestrasyonu — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [A2A protokol belirtimi](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service — çoklu ajan örüntüleri](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**Önceki:** [Ders 6 — Microsoft Araç Kutusu](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->