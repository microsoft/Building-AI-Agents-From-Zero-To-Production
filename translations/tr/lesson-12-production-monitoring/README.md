# Ders 12: Aracıları üretimde izleme (izleme, KQL, sürekli değerlendirme)

> **Durum:** 10 Aralık 2026'da kontrol edildi. Sunucu tarafı izleme genel kullanıma sunuldu; istemci tarafı
> izleme, sürekli değerlendirme ve Değerlendirme Uyarıları **(önizleme)**. Gerçekleştirilen adımlar
> canlı bir Microsoft Foundry projesinde **Doğrulananlar**.

[Ders 3](../lesson-3-agent-evals/README.md) bir aracıyı kullanıma sunmadan önce değerlendirmeyi ve
gözlemlenebilirliği tanıttı. Bu ders **kullanıma sunulduktan sonrasını**: gerçek kullanıcıların neler
deneyimlediğini, bunun ne kadar hızlı ve maliyetli olduğunu ve günlükleri elle okumadan kalitenin düşüp düşmediğini öğrenmenizi sağlar.

## Öğrenecekleriniz

- Çalışma alanı tabanlı bir **Application Insights** kaynağını Foundry projesine bağlayarak her aracı çalıştırmasının iz oluşturmasını sağlayın.
- İstemci tarafı **izlemeyi** (önizleme) ekleyerek kendi kodunuzla aracı çalıştırmasının aynı izleme kimliğini paylaşmasını sağlayın.
- Telemetriyi şu araçla sorgulayın: **KQL**: son çalıştırmalar, gecikme yüzdelikleri, hata oranı, belirteç kullanımı ve maliyet.
- Bir **sürekli değerlendirme kuralı** (önizleme) ekleyerek canlı yanıtların bir örneğinin otomatik olarak puanlanmasını sağlayın ve ardından puanları inceleyin.
- Nelerin `azd ai agent monitor` yaptığını (yalnızca barındırılan aracılar için) ve uyarıların nerede devreye girdiğini öğrenin.

## Önkoşullar

- 1-3. dersler tamamlandı; Microsoft Foundry projesinde bir `gpt-5.1` dağıtım; `az login` tamamlandı.
- Python 3.12+ ve `pip install -r requirements.txt` depo kökünde; ayrıca
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights kaynağı ve Log Analytics çalışma alanı oluşturma yetkisi, **Log Analytics Reader**
  sorgu çalıştırmak için bu kaynaklarda ve **Foundry User** projenin yönetilen kimliği için (değerlendirme kurallarının gerektirdiği).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ve yer tutucuları doldurun.

## 1. Application Insights'ı projeye bağlama

Bir Log Analytics çalışma alanı ve çalışma alanı tabanlı bir Application Insights kaynağı oluşturun, ardından bunları bağlayın:
Foundry portalında şunları seçin: **İşlet > Yönetim** (veya **Oluştur > Aracılar > İzler**) ve **Bağlan** bir
Application Insights kaynağı. İstemler ve barındırılan aracılar için sunucu tarafı izleri otomatik olarak buraya akar;
kod eklemeniz gerekmez.

Portal bunu tek tıklamayla yapar. Komut dosyası kullanmak için kaynakları şu araçla oluşturun: `az`, ardından bir proje
kategorisinde bağlantı ekleyin `AppInsights` (bağlantı, ARM'de projenin alt öğesidir):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Bağlantı dizesini şuraya koyun: `.env` olarak `APPLICATIONINSIGHTS_CONNECTION_STRING` ve bileşenin ARM kimliğini şuraya koyun:
`APPINSIGHTS_RESOURCE_ID`. App Insights kaynağının oluşturulması, kaynak grubunuzda bir *Hata Anormallikleri* akıllı algılayıcı
uyarı kuralı da oluşturur; bunu şu bölümde temizlemeyi unutmayın: [Temizleme](#clean-up).

## 2. Aracıyı oluşturma ve izleri gönderme

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (istemci tarafı izleme, **önizleme**) Azure Monitor dışa aktarıcısını yapılandırır,
soruya proje Responses uç noktası üzerinden yanıt ister ve bir **İzleme Kimliği**. yazdırır. İstekler
uç noktası üzerinden gönderilmelidir; aksi takdirde sürekli değerlendirme bunları göremez. `agent_reference`ile birlikte
İstemler ve yanıtlar **değil** aktarıcı seçeneğini iletmediğiniz sürece kaydedilmez; bunu yalnızca geliştirme sırasında kullanın. `--record-content`bağlantı dizesi anahtarı yerine Entra kimliğinizle dışa aktarır
`--entra-auth` canlı olarak doğrulanmadı (Telemetrinin Application Insights'ta görünmesi birkaç dakika sürebilir. Bir kez bekleyin, ardından sorgulayın. Application Insights'ı).

bağladıktan hemen sonra hizmetin sunucu tarafı aralıklarını buraya yönlendirmeye başlaması birkaç dakika sürebilir:
canlı kontrolde, bağlantıdan hemen sonra gönderilen ilk üç çalıştırmada yalnızca istemci tarafı aralıkları vardı ve
daha sonra gönderilen çalıştırmalarda her iki tür de vardı. Sunucu tarafı aralıkları eksikse kısa bir süre bekledikten sonra daha fazla soru gönderin.
3. Telemetriyi KQL ile sorgulama

## Yukarıdaki fiyatlar yer tutucudur; Foundry fiyatlandırma sayfasındaki güncel değerleri kullanın.

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

Aracı aralıkları şu tabloya kaydedilir:
tablo. Sorguların kullandığı ve canlı çalıştırmada gözlemlenen alanlar: `dependencies` Alan:

| Anlamı `customDimensions` | Hangi aracının ve sürümünün aralığı oluşturduğu |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | İstenen model ve yanıt veren model |
| `gen_ai.request.model`, `gen_ai.response.model` | yanıt bir tarih son eki içeriyor (Her model çağrısındaki belirteçler, şu türdeki) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | aralıklar `chat` Bir izlemeyi konuşmaya veya yanıta bağlama |
| `gen_ai.conversation.id`, `gen_ai.response.id` | İnsanları şaşırtan iki şey: |

Her çalıştırma iki kez görünür

- **Hizmet şunu üretir:.** ve istemci tarafı izleme etkinse, `invoke_agent <name>:<version>` işleminiz şunu üretir:
  . Hizmet aralığında `invoke_agent <name>`bulunur; çalıştırma, hacim ve `gen_ai.agent.version`hata sorguları, her çalıştırmanın yalnızca bir kez sayılması için yalnızca bu aralığı tutar.
  Model adlarında tarih son eki bulunur
- **örneğin** (, bu nedenle dağıtım adına göre değil, modele göre gruplandırın. `gpt-5.1-2025-11-13`)Canlı çalıştırmada gözlemlenen

3 soru (p50 yaklaşık 1,7 sn, hizmet): `chat` p50 yaklaşık 2,5 sn ve `invoke_agent` 266 giriş belirteci ile 505 çıkış belirteci. Hiçbir şey başarısız olmadığından hata sorgusu satır döndürmedi. Araç çağrısı
hata sorguları
aynı şekilde yazılır ancak (`execute_tool`) canlı olarak doğrulanmadı **demo aracısında araç yok.**: 4. Sürekli değerlendirmeyle canlı trafiği puanlama

## önizleme (Kural şu durumda tetiklenir:)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

, yanıtların belirli bir yüzdesini örnekler `responseCompleted`ve maliyeti şu ayarla sınırlar: (`--sampling-rate`) hizmet varsayılanı saatte 100 çalıştırmadır
`--max-hourly-runs` (. Örneklenen her yanıt, değerlendiriciler tarafından puanlanan bir değerlendirme)çalıştırmasına dönüşür
varsayılan: ilgi düzeyi, göreve bağlılık, şiddet (. Gerçek)trafikte düşük bir örnekleme oranı kullanın. Bir
varyant `scheduled` son izleri zamanlanmış aralıklarla puanlar; bu özellik (`--interval-hours`, `--max-traces`) önizleme
**durumundadır ve** canlı olarak doğrulanmadı **Canlı sonuç: üç yanıt, tamamlanmış üç çalıştırma oluşturdu. Aracının doğru biçimde**.

reddettiği konu dışı istek, ilgi düzeyinden 1,0 puan aldı ve bu eşiği karşılayamadı. Bu, sonuçlara
göre harekete geçmeden önce başarısızlıkları incelemeniz gerektiğini hatırlatır: ret, doğru davranış olabilir.
Hangi API

**Kurs,?** ve `openai_client.evals.create` kullanıyor; çünkü Learn sürekli değerlendirme sayfasında şu anda belgelenen API bu. OpenAI SDK'sı, Evals API'sinin kullanımdan kaldırıldığını belirten bir `project_client.evaluation_rules.create_or_update`
yazdırıyor ve Learn bundan söz etmiyor. Bu ders bir alternatif tahmin etmediğinden, bu özellik üzerine geliştirme yapmadan önce
`DeprecationWarning` sayfayı yeniden kontrol edin.
5. Canlı günlükleri şu araçla izleme:

## Bir `azd ai agent monitor`

barındırılan **aracı** için (4, 5 ve 8. derslerde) kapsayıcı günlüklerini akış olarak alabilirsiniz:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Bu, bu dersteki istem aracısı için çalışmaz. Bayraklar `azd ai agent monitor
--help` (azd agents 1.3.1) sürümüne göre kontrol edildi, ancak komut **canlı olarak doğrulanmadı**.

## 6. Uyarılar ve pano (sonraki adım)

Application Insights oluşturulmasının bir *Hata Anormallikleri* uyarı kuralı oluşturması dışında canlı olarak doğrulanmadı.
Foundry'deki **Oluştur > Aracılar > İzleme** sekmesinde yinelenen değerlendirmeler, zamanlanmış kırmızı takım testleri (önizleme)
ve Değerlendirme Uyarıları (önizleme)gösterilir. Kendi KQL sorgularınıza dayalı Azure Monitor uyarı kuralları (örneğin hata oranının
bir eşiği aşması) sonraki adımdır; bunları şu bölümdeki sorgulardan oluşturun: `kql_queries.py`.

## Doğrulananlar

10 Aralık 2026'da azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 ve openai 3.63.0 ile canlı bir projede doğrulandı:
kaynakları ve proje bağlantısını oluşturma, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` ve `errors` son filtreyle `gen_ai.agent.version`, kontrol edildi
her iki aralık türünün ham sayımıyla; `trace`, `latency` ve `tokens` daha önceki bir çalıştırmada),
`create_evaluation_rule.py` (değerlendiriciler, sürekli, listele, sonuçlar, duraklat, sürdür, sil) ve temizleme.
Sorgu `errors` hiçbir şey başarısız olmadığından satır döndürmedi; bu nedenle hata yolu canlı olarak sınanmadı.
**Canlı olarak doğrulanmadı:** zamanlanmış kural, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
araç çağrısı hata sorguları, uyarı kuralları ve portal görünümleri. Şu konumdaki çevrimdışı testler
`tests/test_production_monitoring.py` ağ bağlantısı gerektirmez.

## Temizleme

Şu sırayla silin. Faturalandırmayı durdurmak için önce zamanlanmış kuralları silin:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Sorun giderme

| Belirti | Düzeltme |
|---|---|
| Sorgular satır döndürmüyor | Çalıştırmadan sonra birkaç dakika bekleyin; zaman aralığını ve şunu doğrulayın: `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Makine yavaş; şunu ayarlayın: `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Değerlendirme çalıştırmaları başarısız olarak tamamlanıyor | Aracıyı bir `agent_reference`. |
| proje Responses uç noktası üzerinden, bir | kullanarak çağırın. Değerlendirme kuralına izin verilmiyor **Proje yönetilen kimliğine Foundry kaynağında** Foundry User |
| rolünü verin. | Sorgu yasaklandı **Şunları ekleyin:** (ve korumalı tablolar için Privileged Monitoring Data Reader). |
| Sorgu API'sinden HTTP 429 | Yardımcı işlev bekleyip yeniden dener; zaman aralığını kısaltın. |
| Sayılar iki kat görünüyor | İstemci ve hizmet aralıklarını sayıyorsunuz; şu değere göre filtreleyin: `gen_ai.agent.version`. |

## Kaynaklar

- [Foundry aracı izlemeyi ayarlama](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [İstemci tarafı izleme (önizleme)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Sürekli ve zamanlanmış değerlendirme (önizleme)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Aracı izleme panosu](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Sonraki adımlar

- Aracıyı iyileştirmek için bu sinyalleri [Ders 9'da](../../../lesson-9-agent-optimizer).
- değerlendirmeleri yayınlama ölçütü olarak kullanın ve güvenle dağıtım yapmayı [Ders 13'te](../../../lesson-13-agent-cicd).
- yinelenen veya olay odaklı çalıştırmaları şu araçla zamanlayın: [Ders 10: rutinler](../lesson-10-routines/README.md) (önizleme).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->