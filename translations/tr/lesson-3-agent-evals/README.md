# Ders 3: Microsoft Foundry ile Ajan Değerlendirmeleri

Şu kursun üçüncü dersine hoş geldiniz: **"Sıfırdan Üretime Yapay Zekâ Ajanları Oluşturma"** kursu!

Ders [2. Derste](../lesson-2-agent-development/README.md) ajanlar oluşturdunuz. Bu derste
çok daha zor bir soruyu yanıtlamayı öğreneceksiniz: **iyi iş çıkarıyorlar mı?** Çalışan bir ajanı
yayına almak kolaydır; doğru yönlendirme yapıp yapmadığını, verilerinize bağlı kalıp kalmadığını ve
araçlarını doğru kullanıp kullanmadığını bilmek, bir demoyu üretim sisteminden ayıran şeydir.

Bu derste şunları ele alacağız:

- Ajan değerlendirmesinin neden önemli olduğu ve geleneksel testlerden farkı
- Arasındaki fark **gözlemlenebilirlik**, **duman testleri**, ve **değerlendirmeler**
- Ölçeceğimiz çok ajanlı iş akışı
- Yerleşik **Microsoft Foundry değerlendiricileri** (ilgililik, temellendirilmişlik, araç çağrısı doğruluğu, araç çıktısından yararlanma)
- Değerlendirme işlem hattının adım adım açıklaması [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Nasıl çalıştırılacağı ve sonuçların nasıl okunacağı

---

## Ajanlar neden değerlendirilmelidir?

Geleneksel birim testi, şunu doğrular: `add(2, 2) == 4`. Ajanlar böyle çalışmaz — aynı
istem her çalıştırmada farklı ifadeler üretebilir, araçlar farklı sırayla çağrılabilir ve
"doğru" olmak çoğu zaman ikili bir sonuçtan ziyade bir derece meselesidir. Tam dizeler üzerinde doğrulama yapamazsınız.

Bunun yerine ajanları şu boyutlar boyunca değerlendirirsiniz: **kalite boyutları** model tabanlı *değerlendiriciler kullanarak* (; bunlar ayrıca
"LLM-as-a-judge" olarak da adlandırılır) ve araç kullanımına ilişkin belirleyici kontrollerle birlikte kullanılır. Böylece şu tür soruların yanıtlarını alırsınız:

- Yanıt gerçekten soruyu yanıtladı mı? (**ilgililik**)
- Yanıt, alınan verilerle destekleniyor mu, yoksa ajan halüsinasyon mu gördü? (**temellendirilmişlik**)
- Ajan doğru aracı doğru bağımsız değişkenlerle çağırdı mı? (**araç çağrısı doğruluğu**)
- Ajan, aracın döndürdüğü verileri gerçekten kullandı mı? (**araç çıktısından yararlanma**)

### Birbirini tamamlayan üç kalite katmanı

Bunlar birbiriyle rekabet eden teknikler değildir — üretim ortamındaki bir ajan üçünü de kullanır:

| Katman | Yanıtladığı soru | Maliyet | Çalıştırıldığı zaman | Ele alındığı yer |
|-------|--------------------|------|--------------|------------|
| **Gözlemlenebilirlik / izleme** | *Ajan adım adım ne yaptı??* | Telemetri alımı ve saklanması ücret doğurabilir | Yapılandırıldıktan sonra üretim ortamında sürekli | Bu ders |
| **Duman testleri** | *Ajana erişilebiliyor mu ve temel istemini izliyor mu??* | Bir veya daha fazla canlı model çağrısı | Bu kursta dağıtımdan sonra elle | [Ders 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Değerlendirmeler** | *Yanıtlar ne kadar **iyi** ??* | Daha yavaş, model kullanımına göre ücretlendirilir | İsteğe bağlı / gecelik / yayın öncesi | Bu ders |

Duman testleri "bozuldu mu?" sorusunu; değerlendirmeler ise "iyi mi?" sorusunu yanıtlar. İkisine de ihtiyacınız var.

---

## Ön koşullar

1. Tamamlanmış [Ders 2](../lesson-2-agent-development/README.md) (ajanlar + vektör deposu).
2. Bir **Microsoft Foundry** projesi; projede **Foundry User** rolü ve değerlendirici için bir sohbet dağıtımı olmalıdır. Şuradaki [bulut değerlendirmesi ön koşullarını](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** ile kimlik doğrulaması yapmış olun: `az login`.
4. **Python 3.12+** ve Ders 2 sanal ortamı etkinleştirilmiş olmalı. Depo kök dizininden:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Depo kök dizinindeki mevcut `.env`:

   | Değişken | Amaç |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Foundry proje uç noktanız (`https://<account>.services.ai.azure.com/api/projects/<project>`). Ajanların `FoundryChatClient` **ve** değerlendirme yardımcı programının okuduğu değer. |
   | `FOUNDRY_MODEL` | Ajanların çalıştığı **modellerin** dağıtımı (ör. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Kodlama istekleri için dağıtım (varsayılan olarak kullanılır `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Ders 2'de oluşturulan çalışan dizini vektör deposu |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Değerlendiricilerin kullandığı model dağıtımı **tarafından** (varsayılan olarak kullanılır `FOUNDRY_MODEL`, ardından `gpt-5.1`) |

> Değerlendiricilerin kendileri de bir modelle çalışır; bu nedenle `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> hangi dağıtımın değerlendirme yapacağını belirler — ajanlarınızın kullandığı modelle aynı olması gerekmez.
> ajanlarınız kullanır.

---

## Değerlendireceğimiz iş akışı

Bir şeyi değerlendirmek için önce onu çalıştırmanız gerekir. Bu derste **Geliştirici Oryantasyonu**
çok ajanlı iş akışı yeniden kullanılır: bir **yönlendirme** koordinatörü, üç uzmana iş devreder.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

İş akışı, Microsoft Agent Framework'ün **devir** orkestrasyonu ile oluşturulmuştur. Değerlendirme açısından temel
fikir şudur: **her ajanın turu sunucu tarafında kalıcı olarak saklanır** ve bir
`response_id`ile tanımlanır. Değerlendirme hizmetine ilettiğimiz kimlikler bunlardır.

---

## Değerlendirme işlem hattı, adım adım

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) altı adımlı bir işlem hattı uygular. Her adımın ne yaptığını
ve nedenini burada bulabilirsiniz.

### 1. Adım — İş akışını çalıştırın ve yanıt kimliklerini izleyin

Örnek, `store=True` her ajanın varsayılan seçeneklerine ekler ve `workflow.run(query, stream=True)`çalıştırır. Her ajan için farklı `AgentResponseUpdate.response_id`değerlerin her birini kaydeder. Bir yanıt kimliği, tüm bir konuşmayı değil, saklanmış tek bir model yanıtını tanımlar. Kalıcı olarak saklanan yanıtlar, değerlendirmenin ham
malzemesidir — değerlendirilenler *gerçek* üretim koşullarını yansıtan yanıtlar olur; yeniden oluşturulmuş
yanıtlar değil.

### 2. Adım — Yakalananları özetleyin

Hızlı bir özet, her ajanın kaç yanıt ürettiğini gösterir; böylece iş akışının
puanlamayı amaçladığınız ajanları gerçekten çalıştırdığını doğrulayabilirsiniz.

### 3. Adım — Son yanıtları alın

Her ajan için son `response_id` yanıt, projenin OpenAI uyumlu
istemcisi aracılığıyla alınır; (`project_client.get_openai_client().responses.retrieve(...)`) böylece değerlendirilecek
metni önizleyebilirsiniz.

### 4. Adım — Değerlendirmeyi oluşturun

Değerlendirme, yerleşik dört **Foundry değerlendiricisiyle**:

| Değerlendirici | `evaluator_name` | Ölçtüğü şey |
|-----------|------------------|------------------|
| İlgililik | `builtin.relevance` | Yanıt, kullanıcının isteğini karşılıyor mu? |
| Temellendirilmişlik | `builtin.groundedness` | Yanıt, alınan verilerle destekleniyor mu/araç verileri (yoksa halüsinasyon mu?)? |
| Araç çağrısı doğruluğu | `builtin.tool_call_accuracy` | Doğru araçlar, doğru bağımsız değişkenlerle çağrıldı mı? |
| Araç çıktısından yararlanma | `builtin.tool_output_utilization` | Ajan, yanıtında araç sonuçlarını gerçekten kullandı mı? |

Her değerlendirici, belirtilen dağıtım kullanılarak başlatılır: `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Bu dört ölçüt neden??** İlgililik ve temellendirilmişlik, *yanıt kalitesini*; iki araç
> değerlendiricisi ise *ajan davranışını* ölçer — geleneksel NLP ölçümlerinin tamamen gözden kaçırdığı kısmı. Araç
> kullanan çok ajanlı bir sistemde, gerçek gerilemeler çoğunlukla araç ölçümlerinde gizlidir.

### 5. Adım — Değerlendirmeyi çalıştırın

Yakalanan `response_id`değerler, `evals.runs.create(...)` veri kaynağı olarak iletilir. Ardından
hizmet, saklanan her yanıtı tüm değerlendiricilerden yeniden geçirir.

### 6. Adım — İzleyin ve sonuçları okuyun

İşlem tamamlandığında örnek, sonuç sayılarını ve
**`report_url`** yazdırır — ölçüm başına puanları,
başarılı/ve başarısız sayılarını ve ayrı ayrı değerlendirilen yanıtları inceleyebileceğiniz Foundry portalına doğrudan bağlantıyı. Başarısız veya iptal edilmiş bir çalıştırma hata oluşturur. Örnek 15 dakika sonra yoklamayı durdurur; bu işlem buluttaki çalıştırmayı **iptal** etmez. Portalda kontrol etmek için yazdırılan kimliği kullanın.

---

## Çalıştırın

```bash
python lesson-3-agent-evals/agent-evals.py
```

Varsayılan olarak ilk örnek sorguyu değerlendirir
(`"I'm new here! Has anyone worked at Microsoft here?"`). Öğrenme ve kodlama için iki örnek sorgu daha
dosyasında yer alır `run_evaluation_workflow()` — yönlendirme senaryolarını denemek için `query` değişkenini değiştirin
böylece tek bir çalıştırmada daha fazla ajanı devreye sokabilirsiniz.

Beklenen konsol akışı:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Gözlemlenebilirlik ve izleme

Değerlendirmeler yanıtların *ne kadar iyi* olduğunu söyler; **gözlemlenebilirlik** ise onları üretmek için *ne olduğunu*
açıklar. Değerlendirme betiği, saklanan yanıt kimliklerini kullanır ve izlemeyi etkinleştirmez ya da Application Insights kaynağı gerektirmez. İsteğe bağlı olarak Application Insights'ı projeye bağlayın, sanal ortamınıza isteğe bağlı dışa aktarıcıyı yükleyin ve bir kez etkinleştirin: `create_agents`, oluşturduktan hemen sonra `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Kötü bir puanı araştırmak için izlemeyi kullanın: örneğin, çalışan ajanı dosya aramasını hiç çağırdı mı? Gerçek çalışan verileri için hassas içerik kaydını kapalı tutun. Telemetri alımı ve saklanması ücret doğurabilir.

---

## "Çalıştırma"dan "iyi"ye: bunu uygulamada kullanma

- **Yayın öncesi geçit.** Yeni bir istemi veya modeli
  yayımlamadan önce sabit ve temsili bir sorgu kümesi üzerinde değerlendirmeler çalıştırın. Puanları önceki sürümle karşılaştırın — düşüşü bir
  gerileme olarak değerlendirin.
- **Gecelik kalite sinyali.** Verilerdeki veya bağımlılıklardaki
  değişikliklerden kaynaklanan sapmaları yakalamak için değerlendirmeyi zamanlayın.
- **Duman testleriyle birlikte kullanın.** Dağıtılmış bir uç noktada [Ders 4 duman testini](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  çalıştırın. Daha derin bir kalite kontrolü için değerlendirmeleri bir zamanlamaya göre veya yayından önce kullanın; bu kursta iki canlı kontrol de her birleştirme işleminde otomatik olarak çalışmaz.

---

## SDK uyumluluğu notu

Örnek, proje kapsamlı OpenAI istemcisini ve [saklanan yanıt değerlendirme sözleşmesini](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)kullanır. Açıklamayı izlerken kursun sabitlenmiş bağımlılıklarını koruyun. Araca özgü bir ölçümün puanı yoksa, yanıtın gerçekten bir araç çağrısı veya araç çıktısı içerip içermediğini kontrol edin; yalnızca devir içeren bir yanıt, tamamlanmış bir yanıt değildir.

OpenAI istemci kitaplığı, OpenAI Evals API'si hakkında kullanımdan kaldırma uyarısı verebilir. Bu örnek **Foundry projenizin uç noktasını**, kullanır, `api.openai.com`kullanmaz; Azure hizmet sözleşmesi için yukarıdaki Microsoft Foundry kılavuzunu kullanın.

---

## Sonraki adım

Değerlendirme, yayına alındıktan sonra da devam eder. [Ders 12](../lesson-12-production-monitoring/README.md) sürekli değerlendirmeyle canlı trafiği puanlar, [Ders 9](../lesson-9-agent-optimizer/README.md) bir ajanı otomatik olarak iyileştirmek için bir değerlendirme veri kümesi kullanır (önizlemesiyle)ve [Ders 13](../lesson-13-agent-cicd/README.md) değerlendirmeleri ve duman testlerini çekme isteği geçitlerine dönüştürür.

---

## Kaynaklar

- [Üretken yapay zekâ modellerini ve uygulamalarını değerlendirme (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Üretken yapay zekâ için yerleşik değerlendiriciler](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry'de gözlemlenebilirlik](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Ajan devri orkestrasyonu](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service'e genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'te istem ajanları](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [İstem ajanlarıyla Microsoft Copilot harness'i kullanma (önizleme)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness duyurusu ve barındırılan ajan dayanıklılığı](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio'da Microsoft Copilot harness'i tarafından desteklenen ajanlar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot için bildirim temelli ve özel motorlu ajanları karşılaştırma](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework'ün Foundry Agent Service ile tümleştirilmesi](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ajan izlemeye genel bakış ve maliyet değerlendirmeleri](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->