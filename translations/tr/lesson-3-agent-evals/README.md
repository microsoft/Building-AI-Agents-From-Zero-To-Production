# Ders 3: Microsoft Foundry ile Agent Değerlendirmeleri

... kursunun üçüncü dersine hoş geldiniz **"Sıfırdan Üretime Yapay Zekâ Agent'ları Oluşturma"** kursuna!

Ders [Ders 2'de](../lesson-2-agent-development/README.md) agent'lar oluşturdunuz. Bu derste
çok daha zor bir soruya yanıt vermeyi **işe yarıyorlar mı?** öğreneceksiniz?
Çalışan bir agent'ı kullanıma sunmak kolaydır; doğru yönlendirme yapıp yapmadığını, verilerinize bağlı kalıp kalmadığını ve
araçlarını doğru kullanıp kullanmadığını bilmek, bir demoyu üretim sisteminden ayıran şeydir.

Bu derste şunları ele alacağız:

- Agent değerlendirmesinin neden önemli olduğu ve geleneksel testlerden farkı
- Arasındaki fark **gözlemlenebilirlik**, **duman testleri**, ve **değerlendirmeler**
- Ölçeceğimiz çoklu agent iş akışı
- Yerleşik **Microsoft Foundry değerlendiricileri** (ilgililik, temellendirilmişlik, araç çağrısı doğruluğu, araç çıktısının kullanımı)
- Değerlendirme işlem hattının adım adım açıklaması: [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Nasıl çalıştırılır ve sonuçlar nasıl okunur

---

## Agent'ları neden değerlendirmeliyiz?

Geleneksel birim testi, şunu doğrular: `add(2, 2) == 4`. Agent'lar böyle çalışmaz — aynı
istem her çalıştırmada farklı ifadeler üretebilir, araçlar farklı sıralarda çağrılabilir ve
"doğru" yanıt çoğu zaman ikili değil, derece meselesidir. Tam dizeler üzerinde doğrulama yapamazsınız.

Bunun yerine agent'ları **kalite boyutları** temelinde, model tabanlı *değerlendiriciler* ((diğer adıyla
"LLM-as-a-judge") olarak da bilinir) ve araç kullanımına yönelik deterministik kontrollerle değerlendirirsiniz. Bu sayede şunları öğrenirsiniz:

- Yanıt soruyu gerçekten ele aldı mı? (**ilgililik**)
- Yanıt, alınan verilerle destekleniyor mu, yoksa agent halüsinasyon mu gördü? (**temellendirilmişlik**)
- Agent doğru aracı doğru bağımsız değişkenlerle çağırdı mı? (**araç çağrısı doğruluğu**)
- Agent, aracın döndürdüğü sonuçları gerçekten kullandı mı? (**araç çıktısının kullanımı**)

### Birbirini tamamlayan üç kalite katmanı

Bunlar birbiriyle yarışan teknikler değildir — üretim ortamındaki bir agent üçünü de kullanır:

| Katman | Yanıtladığı soru | Maliyet | Çalıştırılma zamanı | Bu derste ele alınıyor |
|-------|--------------------|------|--------------|------------|
| **Gözlemlenebilirlik / izleme** | *Agent adım adım ne yaptı??* | Ücretsiz (her zaman açık) | Üretimde sürekli | Bu ders |
| **Duman testleri** | *Agent'a erişilebiliyor mu ve temel istemini izliyor mu??* | Ucuz, saniyeler sürer | Her dağıtımda | [Ders 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Değerlendirmeler** | *Yanıtlar ne kadar **iyi** ??* | Daha yavaş, model kullanımına göre ücretlendirilir | İsteğe bağlı / gecelik / yayın öncesi | Bu ders |

Duman testleri "bozuldu mu?" sorusunu, değerlendirmeler ise "iyi mi?" sorusunu yanıtlar. İkisine de ihtiyacınız var.

---

## Ön koşullar

1. Tamamlanmış [Ders 2](../lesson-2-agent-development/README.md) (agent'lar + vektör deposu).
2. Bir **Microsoft Foundry** projesi.
3. **Azure CLI** kimlik doğrulaması yapılmış: `az login`.
4. **Python 3.12+** ve kurs bağımlılıkları yüklenmiş olmalı:

   ```bash
   pip install -r ../requirements.txt
   ```

5. Ortam değişkenleri (bir `.env` dosyası oluşturun veya bunları dışa aktarın):

   | Değişken | Amaç |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Foundry proje uç noktanız (`https://<account>.services.ai.azure.com/api/projects/<project>`). Agent'ların `FoundryChatClient` **ve** değerlendirme yardımcısının okuduğu değer. |
   | `FOUNDRY_MODEL` | Agent'ların **çalıştığı** model dağıtımı (ör. `gpt-5.1`). |
   | `VECTOR_STORE_ID` | Ders 2'de oluşturulan çalışan dizini vektör deposu |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Değerlendiricilerin kullandığı **model dağıtımı** (varsayılan olarak `FOUNDRY_MODEL`değerini kullanır, ardından `gpt-5.1`) |

> Agent'lar `FoundryChatClient`yapılandırmayı `FOUNDRY_`önekli
> değişkenlerden okuyan (`FOUNDRY_PROJECT_ENDPOINT`, `FOUNDRY_MODEL`). Bulut değerlendirme yardımcısı
> SDK'sini kullanır ve `azure-ai-projects` ayarlanmadıysa `FOUNDRY_PROJECT_ENDPOINT` değerine geri döner; dolayısıyla
> `AZURE_AI_PROJECT_ENDPOINT` iki `FOUNDRY_` değişken tüm dersi çalıştırmak için yeterlidir.
> dersin tamamını çalıştırın.
>
> Değerlendiricilerin kendileri de bir modelle çalıştırılır; bu nedenle `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> hangi dağıtımın değerlendirme yapacağını belirler — agent'larınızın kullandığı modelle aynı olması gerekmez.
> Agent'larınızın kullandığı modelle aynı olması gerekmez.

---

## Değerlendirdiğimiz iş akışı

Bir şeyi değerlendirmek için önce onu çalıştırmanız gerekir. Bu derste **Geliştirici Oryantasyonu**
çoklu agent iş akışı yeniden kullanılıyor: bir **triyaj** koordinatörü, üç uzmana devrediyor.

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

İş akışı, Microsoft Agent Framework'ün **devir** orkestrasyonuyla oluşturulmuştur. Değerlendirmedeki temel
fikir, **her agent turunun sunucu tarafında kalıcı olarak saklanması** ve bir
`response_id`ile tanımlanmasıdır. Değerlendirme hizmetine ilettiğimiz kimlikler bunlardır.

---

## Değerlendirme işlem hattı, adım adım

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) altı adımlı bir işlem hattı uygular. Her adımın ne yaptığını
ve nedenini aşağıda bulabilirsiniz.

### 1. Adım — İş akışını çalıştırın ve yanıt kimliklerini izleyin

İş akışı `run_stream(...)`ile yürütülür ve olaylar akış halinde geri geldikçe kod
`response_id` ve `conversation_id` her agent tarafından üretilen kimlikleri kaydeder. Kalıcı olarak saklanan yanıtlar, değerlendirmenin ham
malzemesidir — puanladığınız şey *gerçek* üretim ortamına uygun yanıtlardır; yeniden oluşturulmuş
yanıtlar değil.

### 2. Adım — Yakalananları özetleyin

Hızlı bir özet, her agent'ın kaç yanıt ürettiğini gösterir; böylece iş akışının puanlamayı amaçladığınız agent'ları
gerçekten çalıştırdığını doğrulayabilirsiniz.

### 3. Adım — Son yanıtları alın

Her agent için son `response_id` yanıt, projenin OpenAI uyumlu
istemcisi aracılığıyla alınır (`project_client.get_openai_client().responses.retrieve(...)`) böylece değerlendirilecek
metni önizleyebilirsiniz.

### 4. Adım — Değerlendirmeyi oluşturun

Dört yerleşik Foundry **değerlendiricisiyle bir değerlendirme oluşturulur:**:

| Değerlendirici | `evaluator_name` | Ölçtüğü şey |
|-----------|------------------|------------------|
| İlgililik | `builtin.relevance` | Yanıt, kullanıcının isteğini ele alıyor mu? |
| Temellendirilmişlik | `builtin.groundedness` | Yanıt, alınan verilerle destekleniyor mu?/araç verileriyle (halüsinasyon değil mi?)? |
| Araç çağrısı doğruluğu | `builtin.tool_call_accuracy` | Doğru araçlar, doğru bağımsız değişkenlerle çağrıldı mı? |
| Araç çıktısının kullanımı | `builtin.tool_output_utilization` | Agent, yanıtında araç sonuçlarını gerçekten kullandı mı? |

Her değerlendirici, `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **ile belirtilen dağıtım kullanılarak başlatılır.?** Bu dört değerlendirici neden? *yanıt kalitesini*; İki araç
> değerlendiricisi ise *agent davranışını* ölçer — geleneksel NLP ölçümlerinin tamamen gözden kaçırdığı kısmı. Araç kullanan,
> çoklu agent'lı bir sistemde gerçek gerilemelerin saklandığı yer çoğu zaman araç ölçümleridir.

### 5. Adım — Değerlendirmeyi çalıştırın

Yakalanan `response_id`yanıtlar, `evals.runs.create(...)` veri kaynağı olarak
hizmetine aktarılır. Hizmet, saklanan her yanıtı her değerlendiriciden geçirerek yeniden oynatır.

### 6. Adım — İlerlemeyi izleyin ve sonuçları okuyun

Kod, çalıştırma `completed` veya `failed`durumuna gelene kadar yoklama yapar, ardından sonuç sayılarını ve
**`report_url`** bağlantıyı yazdırır — ölçüt başına puanları,
geçen/ve kalan sayılarını ve tek tek değerlendirilmiş yanıtları inceleyebileceğiniz Foundry portalına doğrudan gider.

---

## Çalıştırma

```bash
cd lesson-3-agent-evals
python agent-evals.py
```

Varsayılan olarak ilk örnek sorguyu değerlendirir
(`"I'm new here! Has anyone worked at Microsoft here?"`). İki çok amaçlı örnek sorgu daha
dosyasında yer alıyor `run_evaluation_workflow()` değişkenini değiştirerek tek bir çalıştırmada daha fazla agent'ı çalıştıran yönlendirme senaryolarını `query` deneyebilirsiniz.
tek çalıştırmada daha fazla agent'ı çalıştırır.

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
gösterir — her agent geçişi, araç çağrısı, belirteç sayısı ve gecikme. Microsoft Foundry'de
agent çalıştırmaları portalda görüntüleyebileceğiniz OpenTelemetry izleri üretir ve Agent Framework bunları
tek bir çağrıyla Azure Monitor / Application Insights'a aktarabilir:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient()
client.configure_azure_monitor()   # export traces + metrics to Application Insights
```

Kötü bir değerlendirme puanında hata ayıklamak için izlemeyi kullanın: **hata ayıklama** groundedness düştüğünde iz,
dosya arama aracının hiçbir şey döndürmediğini mi, yoksa agent'ın sonra görmezden geldiği verileri mi döndürdüğünü (gösterir;
araç çıktısının kullanımının puanladığı şey tam olarak budur).

---

## "Çalışıyor"dan "iyi"ye: bunu uygulamada nasıl kullanmalı?

- **Yayın öncesi geçiş koşulu.** Yeni bir istemi veya modeli
  yayına almadan önce sabit bir temsilî sorgu kümesi üzerinde değerlendirmeleri çalıştırın. Puanları önceki sürümle karşılaştırın — düşüşü bir
  gerileme olarak değerlendirin.
- **Gecelik kalite sinyali.** Veri veya bağımlılık
  değişikliklerinden kaynaklanan sapmayı yakalamak için değerlendirmeyi zamanlayın.
- **Duman testleriyle birlikte kullanın.** Ders 4'teki [duman testi](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  hızlı dağıtım başına geçiş koşulunuzdur; değerlendirmeler daha yavaş ve derin bir kalite denetimidir. Ucuz testi
  her birleştirmede, pahalı olanı ise zamanlanmış olarak veya yayından önce çalıştırın.

---

## Modernleştirme notu

Bu örnek, mevcut Microsoft Agent Framework Foundry API yüzeyine geçiriliyor
(`agent_framework.foundry`). Kodu güncelliyorsanız doğrulanmış önceki ve sonraki
[`MIGRATION-GUIDE.md`](../MIGRATION-GUIDE.md) içe aktarma ve istemci/eşlemeleri için depo kökündeki
dosyaya (örneğin `AzureAIClient` -> `FoundryChatClient`ve barındırılan araç oluşturma işlemleri için
`client.get_file_search_tool(...)` / `client.get_mcp_tool(...)`)bakın. Değerlendirme kavramları ve yukarıdaki
altı adımlı işlem hattı bu geçişten etkilenmez.

---

## Kaynaklar

- [Üretken yapay zekâ modellerini ve uygulamalarını değerlendirme (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Üretken yapay zekâ için yerleşik değerlendiriciler](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry'de gözlemlenebilirlik](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Agent devir orkestrasyonu](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->