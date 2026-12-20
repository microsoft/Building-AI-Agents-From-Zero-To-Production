# Ders 3: Microsoft Foundry ile Ajan Değerlendirmeleri

Şu dersin üçüncü dersine hoş geldiniz: **"Yapay Z zekâ Ajanlarını Sıfırdan Üretime"** kursu!

Ders [2. Ders](../lesson-2-agent-development/README.md) ajanlar oluşturdunuz. Bu derste
çok daha zor bir soruyu nasıl yanıtlayacağınızı öğreneceksiniz: **iyi çalışıyorlar mı?** Çalışan bir ajanı
yayına almak kolaydır; ancak doğru şekilde yönlendirme yapıp yapmadığını, verilerinize bağlı kalıp kalmadığını ve
araçlarını doğru kullanıp kullanmadığını bilmek, bir demoyu üretim sisteminden ayıran şeydir.

Bu derste şunları ele alacağız:

- Ajan değerlendirmesinin neden önemli olduğu ve geleneksel testlerden farkı
- Arasındaki fark **gözlemlenebilirlik**, **duman testleri**, ve **değerlendirmeler**
- Ölçeceğimiz çoklu ajan iş akışı
- Yerleşik **Microsoft Foundry değerlendiricileri** (ilgililik, temellendirme, araç çağrısı doğruluğu, araç çıktısından yararlanma)
- Değerlendirme işlem hattının adım adım anlatımı: [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Nasıl çalıştırılır ve sonuçlar nasıl okunur

---

## Ajanları neden değerlendirmeli?

Geleneksel birim testi şunu doğrular: `add(2, 2) == 4`. Ajanlar böyle çalışmaz — aynı
istem her çalıştırmada farklı ifadeler üretebilir, araçlar farklı sıralarda çağrılabilir ve
"doğru" çoğu zaman ikili bir sonuçtan ziyade bir derece meselesidir. Tam dizeler üzerinden doğrulama yapamazsınız.

Bunun yerine ajanları **kalite boyutları** temelli model tabanlı *değerlendiricilerle* ((bunlara ayrıca
"LLM-as-a-judge" denir)) ve araç kullanımına yönelik deterministik kontrollerle değerlendirirsiniz. Bu sayede şunları öğrenirsiniz:

- Yanıt soruyu gerçekten yanıtladı mı? (**ilgililik**)
- Yanıt, alınan verilerle destekleniyor mu, yoksa ajan halüsinasyon mu gördü? (**temellendirme**)
- Ajan doğru aracı doğru bağımsız değişkenlerle çağırdı mı? (**araç çağrısı doğruluğu**)
- Ajan, aracın döndürdüğü bilgileri gerçekten kullandı mı? (**araç çıktısından yararlanma**)

### Birbirini tamamlayan üç kalite katmanı

Bunlar birbiriyle yarışan teknikler değildir — üretim ortamındaki bir ajan üçünü de kullanır:

| Katman | Yanıtladığı soru | Maliyet | Çalışma zamanı | Ele alındığı yer |
|-------|--------------------|------|--------------|------------|
| **Gözlemlenebilirlik / izleme** | *Ajan adım adım ne yaptı??* | Telemetri alımı ve saklama ücret doğurabilir | Yapılandırmadan sonra üretimde sürekli | Bu ders |
| **Duman testleri** | *Ajan erişilebilir mi ve temel istemini izliyor mu??* | Bir veya daha fazla canlı model çağrısı | Bu kursta dağıtımdan sonra elle | [4. Ders](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Değerlendirmeler** | *Yanıtlar ne kadar **iyi** ??* | Daha yavaş, model kullanımına göre ücretlendirilir | İsteğe bağlı / gecelik / yayın öncesi | Bu ders |

Duman testleri "bozuldu mu?" sorusunu; değerlendirmeler "iyi mi?" sorusunu yanıtlar. İkisine de ihtiyacınız var.

---

## Önkoşullar

1. Tamamlanmış [2. Ders](../lesson-2-agent-development/README.md) (ajanlar + vektör deposu).
2. Bir **Microsoft Foundry** projesi; projede **Foundry User** rolü ve değerlendirici için bir sohbet dağıtımı bulunmalı. Şunları inceleyin: [bulut değerlendirmesi önkoşulları](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** ile kimlik doğrulaması yapın: `az login`.
4. **Python 3.12+** ve 2. Ders'in sanal ortamını etkinleştirin. Depo kök dizininden:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Depo kökündeki mevcut `.env`:

   | Değişken | Amaç |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Foundry projenizin uç noktası (`https://<account>.services.ai.azure.com/api/projects/<project>`). Ajanların kullandığı `FoundryChatClient` **ve** değerlendirme yardımcısı tarafından okunur. |
   | `FOUNDRY_MODEL` | Şu bileşenin kullandığı model dağıtımı: **ajanlar** çalışır (ör. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Kodlama istekleri için dağıtım (varsayılan olarak kullanılır `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | 2. Derste oluşturulan çalışan dizini vektör deposu |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Değerlendiricilerin kullandığı model dağıtımı **tarafından** (varsayılan olarak kullanılır `FOUNDRY_MODEL`, ardından `gpt-5.1`) |

> Değerlendiriciler de bir modelle çalışır; bu nedenle `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> yargılamayı hangi dağıtımın yapacağını belirler — bunun ajanlarınızın kullandığı modelle aynı olması
> gerekmez.

---

## Değerlendireceğimiz iş akışı

Bir şeyi değerlendirmek için önce onu çalıştırmanız gerekir. Bu derste şu bileşen yeniden kullanılır: **Geliştirici İşe Alıştırma**
çoklu ajan iş akışı: bir **triyaj** koordinatörü, işi üç uzmana devreder.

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

İş akışı Microsoft Agent Framework'ün **devir** orkestrasyonuyla oluşturulmuştur. Değerlendirmeye ilişkin temel
fikir şudur: **her ajan turu sunucu tarafında kalıcı olarak saklanır** ve bir
`response_id`ile tanımlanır. Değerlendirme hizmetine verdiğimiz kimlikler bunlardır.

---

## Değerlendirme işlem hattı, adım adım

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) altı adımlı bir işlem hattı uygular. Her adımın ne yaptığını
ve nedenini burada bulabilirsiniz.

### 1. Adım — İş akışını çalıştırın ve yanıt kimliklerini izleyin

Örnek, her ajanın varsayılan seçeneklerine `store=True` ekler ve iş akışını çalıştırır `workflow.run(query, stream=True)`. Her ajan için her farklı `AgentResponseUpdate.response_id`kaydedilir. Yanıt kimliği, tüm bir konuşmayı değil, saklanan tek bir model yanıtını tanımlar. Kalıcı olarak saklanan yanıtlar değerlendirme için ham
malzemedir — burada *gerçek* üretim benzeri yanıtları, yeniden oluşturulmuş
yanıtları değil, puanlarsınız.

### 2. Adım — Kaydedilenleri özetleyin

Hızlı bir özet, her ajanın kaç yanıt ürettiğini gösterir; böylece iş akışının
puanlamayı amaçladığınız ajanları gerçekten çalıştırdığını doğrulayabilirsiniz.

### 3. Adım — Son yanıtları alın

Her ajan için son `response_id` yanıt, projenin OpenAI uyumlu
istemcisi aracılığıyla alınır (`project_client.get_openai_client().responses.retrieve(...)`) böylece değerlendirilecek
metni önizleyebilirsiniz.

### 4. Adım — Değerlendirmeyi oluşturun

Dört yerleşik Foundry değerlendiricisiyle bir değerlendirme **oluşturulur**:

| Değerlendirici | `evaluator_name` | Ölçtüğü şey |
|-----------|------------------|------------------|
| İlgililik | `builtin.relevance` | Yanıt, kullanıcının isteğini karşılıyor mu? |
| Temellendirme | `builtin.groundedness` | Yanıt, alınan verilerle/araç verileriyle (destekleniyor mu, yoksa halüsinasyon mu?)? |
| Araç çağrısı doğruluğu | `builtin.tool_call_accuracy` | Doğru araçlar, doğru bağımsız değişkenlerle çağrıldı mı? |
| Araç çıktısından yararlanma | `builtin.tool_output_utilization` | Ajan, yanıtında araç sonuçlarını gerçekten kullandı mı? |

Her değerlendirici, adı belirtilen dağıtımla başlatılır: `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Neden bu dört değerlendirici??** İlgililik ve temellendirme, *yanıt kalitesini*; ölçerken iki araç
> değerlendiricisi *ajan davranışını* ölçer — geleneksel NLP ölçütlerinin tamamen gözden kaçırdığı kısmı. Araç
> kullanan çoklu ajan sistemlerinde, gerçek gerilemeler genellikle araç ölçümlerinde gizlidir.

### 5. Adım — Değerlendirmeyi çalıştırın

Kaydedilen `response_id`öğeler, veri kaynağı olarak `evals.runs.create(...)` bileşenine aktarılır. Ardından
hizmeti saklanan her yanıtı tüm değerlendiricilerden geçirir.

### 6. Adım — İzleyin ve sonuçları okuyun

Tamamlandığında örnek, sonuç sayılarını ve bir
**`report_url`** yazdırır — ölçüt başına puanları,
başarılı/ve başarısız sayılarını ve tek tek değerlendirilmiş yanıtları inceleyebileceğiniz Foundry portalına derin bağlantı. Başarısız veya iptal edilmiş bir çalıştırma hata verir. Örnek 15 dakika sonra yoklamayı durdurur; bu işlem buluttaki çalıştırmayı **iptal** etmez. Portalda kontrol etmek için yazdırılan kimliği kullanın.

---

## Çalıştırın

```bash
python lesson-3-agent-evals/agent-evals.py
```

Varsayılan olarak ilk örnek sorguyu değerlendirir
(`"I'm new here! Has anyone worked at Microsoft here?"`). Öğrenme ve kodlama için iki örnek sorgu daha
içinde yer alır `run_evaluation_workflow()` — farklı yönlendirme senaryolarını denemek için `query` değişkenini değiştirin
böylece tek bir çalıştırmada daha fazla ajanı çalıştırabilirsiniz.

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

Değerlendirmeler yanıtların *ne kadar iyi* olduğunu söyler; **gözlemlenebilirlik** ise *ne olduğunu*
ve yanıtların nasıl üretildiğini söyler. Değerlendirme betiği saklanan yanıt kimliklerini kullanır; izlemeyi etkinleştirmez ve bir Application Insights kaynağı gerektirmez. İsteğe bağlı kullanmak için Application Insights'ı projeye bağlayın, isteğe bağlı dışa aktarıcıyı sanal ortamınıza yükleyin ve `create_agents`oluşturduktan hemen sonra `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

içinde bir kez etkinleştirin. Kötü bir puanı araştırmak için izlemeyi kullanın: örneğin çalışan ajanı dosya aramasını hiç çağırdı mı? Gerçek çalışan verileri için hassas içerik kaydını kapalı tutun. Telemetri alımı ve saklama ücret doğurabilir.

---

## "Çalıştırma"dan "iyi"ye: bunu pratikte kullanma

- **Yayın öncesi eşiği.** Yeni bir istemi veya modeli
  yayımlamadan önce sabit bir temsilî sorgu kümesiyle değerlendirmeleri çalıştırın. Puanları önceki sürümle karşılaştırın — düşüşü bir
  gerileme olarak değerlendirin.
- **Gecelik kalite sinyali.** Verilerden veya bağımlılıklardaki değişikliklerden kaynaklanan
  sapmaları yakalamak için değerlendirmeyi zamanlayın.
- **Duman testleriyle birlikte kullanın.** Dağıtılmış bir uç noktaya karşı [4. Ders duman testini](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  çalıştırın. Daha derin kalite kontrolü için değerlendirmeleri zamanlanmış olarak veya sürümden önce kullanın; bu kursta iki canlı kontrolden hiçbiri her birleştirmede otomatik olarak çalışmaz.

---

## SDK uyumluluğu notu

Örnek, proje kapsamındaki OpenAI istemcisini ve [saklanan yanıt değerlendirme sözleşmesini](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)kullanır. Bu anlatımı izlerken kurstaki sabitlenmiş bağımlılıkları kullanın. Araca özgü bir ölçümün puanı yoksa, ilgili yanıtın gerçekten bir araç çağrısı veya araç çıktısı içerip içermediğini kontrol edin; yalnızca devir içeren bir yanıt tamamlanmış bir yanıt değildir.

OpenAI istemci kitaplığı, OpenAI Evals API'siyle ilgili kullanım dışı bırakma uyarısı verebilir. Bu örnek **Foundry projenizin uç noktasını**, kullanır, `api.openai.com`kullanım dışı bırakılan API'yi değil; Azure hizmet sözleşmesi için yukarıdaki Microsoft Foundry kılavuzunu kullanın.

---

## Sonraki adım

Değerlendirme, yayına alındıktan sonra da devam eder. [12. Ders](../lesson-12-production-monitoring/README.md) canlı trafiği sürekli değerlendirmeyle puanlar, [9. Ders](../lesson-9-agent-optimizer/README.md) bir ajanı otomatik olarak geliştirmek için değerlendirme veri kümesi kullanır (önizlemesi)ve [13. Ders](../lesson-13-agent-cicd/README.md) değerlendirmeleri ve duman testlerini çekme isteği eşiklerine dönüştürür.

---

## Kaynaklar

- [Üretken yapay zekâ modellerini ve uygulamalarını değerlendirme (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Üretken yapay zekâ için yerleşik değerlendiriciler](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry'de gözlemlenebilirlik](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Ajan devri orkestrasyonu](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service'e genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'te istem ajanları](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [İstem ajanlarıyla Microsoft Copilot harness'ini kullanma (önizleme)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness duyurusu ve barındırılan ajan dayanıklılığı](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio'da Microsoft Copilot harness tarafından desteklenen ajanlar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot için bildirim temelli ve özel altyapı kullanan ajanları karşılaştırma](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework'ün Foundry Agent Service ile tümleştirilmesi](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ajan izlemeye genel bakış ve maliyet konuları](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->