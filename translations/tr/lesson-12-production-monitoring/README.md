# Ders 12: Üretimdeki aracıları izleme (izleme, KQL, sürekli değerlendirme)

> **Durum:** 10 Aralık 2026'da kontrol edildi. Sunucu tarafı izleme genel kullanıma açıktır; istemci tarafı
> izleme, sürekli değerlendirme ve Evaluation Alerts **(önizleme)**. çalıştırılan adımlar
> canlı bir Microsoft Foundry projesinde **Doğrulananlar**.

[Ders 3](../lesson-3-agent-evals/README.md) bir aracıyı kullanıma sunmadan önce değerlendirmeyi ve
gözlemlenebilirliği tanıtmıştı. Bu ders **kullanıma sunulduktan sonrasıyla**: gerçek kullanıcıların neler
deneyimlediğini, ne kadar hızlı ve maliyetli olduğunu ve kalite düşüşü olup olmadığını günlükleri elle okumadan öğrenmekle ilgilidir.

## Öğrenecekleriniz

- Çalışma alanı tabanlı bir **Application Insights** kaynağını Foundry projesine bağlayarak her aracı çalıştırmasının izler oluşturmasını sağlama.
- Kendi kodunuzun ve aracı çalıştırmasının aynı izleme kimliğini paylaşması için **istemci tarafı izlemeyi** (önizleme) ekleme.
- Telemetriyi şu araçla sorgulama: **KQL**: son çalıştırmalar, gecikme yüzdelikleri, hata oranı, belirteç kullanımı ve maliyet.
- Bir **sürekli değerlendirme kuralı** (önizleme) ekleyerek canlı yanıtların bir örneğini otomatik olarak puanlama ve ardından puanları inceleme.
- Nelerin `azd ai agent monitor` yaptığını (yalnızca barındırılan aracılar için) ve uyarıların nasıl devreye girdiğini öğrenme.

## Ön koşullar

- 1-3. dersleri tamamlamış olmak; bir `gpt-5.1` dağıtımı olan bir Microsoft Foundry projesi; `az login` tamamlandı.
- Python 3.12+ ve `pip install -r requirements.txt` depo kökünde bulunması; ayrıca
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights kaynağı ve Log Analytics çalışma alanı oluşturma izinleri, **Log Analytics Reader**
  sorgu çalıştırmak için bu kaynaklarda ve **Foundry User** projenin yönetilen kimliği için (değerlendirme kurallarının gerektirdiği).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ve yer tutucuları doldurun.

## 1. Application Insights'ı projeye bağlama

Bir Log Analytics çalışma alanı ve çalışma alanı tabanlı bir Application Insights kaynağı oluşturup bağlayın:
Foundry portalında şunu seçin: **İşlet > Yönetici** (veya **Oluştur > Aracılar > İzler**) ve **Bağla** bir
Application Insights kaynağı. Ardından istemler ve barındırılan aracılar için sunucu tarafı izler otomatik olarak akmaya başlar;
kod eklemeniz gerekmez.

Portal bunu tek tıklamayla yapar. Betikle yapmak için kaynakları `az`ile oluşturun, ardından bir proje
bağlantısı ekleyin; kategori `AppInsights` (bağlantı ARM'de projenin alt öğesidir):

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

Bağlantı dizesini `.env` içine `APPLICATIONINSIGHTS_CONNECTION_STRING` olarak, bileşenin ARM kimliğini ise
`APPINSIGHTS_RESOURCE_ID`olarak girin. App Insights kaynağı oluşturulduğunda kaynak grubunuzda bir *Failure Anomalies* akıllı algılayıcı
uyarı kuralı da oluşturulur; bunu [Temizleme](#clean-up).

## 2. Aracıyı oluşturma ve izler gönderme

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (istemci tarafı izleme, **önizleme**) Azure Monitor dışa aktarıcısını yapılandırır,
soru sorar, proje Responses uç noktası üzerinden yanıtları alır ve bir **İzleme Kimliği**. yazdırır. İstekler
uç noktası üzerinden, bir `agent_reference`ile gönderilmelidir; aksi takdirde sürekli değerlendirme bunları göremez.
İstemler ve yanıtlar **kaydedilmez** iletmediğiniz sürece `--record-content`; bunu yalnızca geliştirme sırasında kullanın.
`--entra-auth` bağlantı dizesi anahtarı yerine Entra kimliğinizle dışa aktarır (canlı ortamda doğrulanmadı).

Telemetrinin Application Insights'ta görünmesi birkaç dakika sürebilir. Bir kez bekleyip ardından sorgulayın. Application Insights'ı
bağladıktan hemen sonra hizmetin sunucu tarafı aralıklarını buraya yönlendirmeye başlaması birkaç dakika sürebilir:
canlı kontrolde, bağlantıdan hemen sonra gönderilen ilk üç çalıştırma yalnızca istemci tarafı aralıklarını oluşturdu; daha sonra gönderilen
çalıştırmalar ise her ikisini de oluşturdu. Sunucu tarafı aralıkları eksikse kısa bir süre bekleyip birkaç soru daha gönderin.

## 3. Telemetriyi KQL ile sorgulama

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

Yukarıdaki fiyatlar yer tutucudur; Foundry fiyatlandırma sayfasındaki güncel değerleri kullanın.
Aracı aralıkları şu tabloya yazılır: `dependencies` sorgularda kullanılan ve canlı çalıştırmada gözlemlenen alanlar:

| Şuradaki alan: `customDimensions` | Anlamı |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Aralığı hangi aracının ve hangi sürümün oluşturduğu |
| `gen_ai.request.model`, `gen_ai.response.model` | İstenen ve yanıtı oluşturan model (yanıtta bir tarih son eki bulunur) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Şu öğede model çağrısı başına belirteç sayısı: `chat` aralıklar |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Bir izlemeyi konuşma veya yanıtla ilişkilendirme |

Şaşırtıcı gelebilecek iki nokta:

- **Her çalıştırma iki kez görünür..** Hizmet şu öğeyi oluşturur: `invoke_agent <name>:<version>` ve istemci tarafı izleme açıkken
  sizin işleminiz şu öğeyi oluşturur: `invoke_agent <name>`. Hizmet aralığında `gen_ai.agent.version`bulunur; çalıştırma, hacim ve
  hata sorguları her çalıştırmayı yalnızca bir kez saymak için hizmet aralığını kullanır.
- **Model adlarının sonunda tarih eki bulunur** (örneğin `gpt-5.1-2025-11-13`); bu nedenle dağıtım adına göre değil, modele göre gruplandırın.

Canlı çalıştırmada gözlemlenen sonuç: (3 soru): `chat` p50 yaklaşık 1,7 sn, hizmet `invoke_agent` p50 yaklaşık 2,5 sn ve
266 giriş belirteci ile 505 çıkış belirteci. Hiçbir hata oluşmadığı için hata sorgusu satır döndürmedi. Araç çağrısı
hata sorguları (`execute_tool`) aynı şekilde yazılır ancak **canlı ortamda doğrulanmadı**: tanıtım aracısında araç yok.

## 4. Sürekli değerlendirmeyle canlı trafiği puanlama (önizleme)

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

Kural şu durumda tetiklenir: `responseCompleted`, yanıtların belirli bir yüzdesini örnekler (`--sampling-rate`) ve maliyeti şu değerle sınırlar:
`--max-hourly-runs` (hizmet varsayılanı saatte 100 çalıştırmadır). Örneklenen her yanıt, tek bir değerlendirme
çalıştırması hâline gelir ve değerlendiriciler tarafından puanlanır (varsayılan: alaka, göreve bağlılık, şiddet). Gerçek
trafikte düşük bir örnekleme oranı kullanın. Bir `scheduled` varyant (`--interval-hours`, `--max-traces`) yakın zamandaki izlemeleri zamanlanmış aralıklarla puanlar; bu özellik
**önizlemedir** ve **canlı ortamda doğrulanmamıştır**.

Canlı sonuç: Üç yanıt, tamamlanan üç çalıştırma oluşturdu. Aracının doğru şekilde
reddettiği konu dışı istek, alaka düzeyinden 1,0 puan aldı ve bu eşiği geçemedi. Bu, harekete
geçmeden önce başarısızlıkları incelemeniz gerektiğini hatırlatır: reddetmek doğru davranış olabilir.

**Hangi API??** Kurs şu API'yi kullanıyor: `openai_client.evals.create` ve `project_client.evaluation_rules.create_or_update`
çünkü Learn sürekli değerlendirme sayfası bugün bunu belgeliyor. OpenAI SDK'sı,
`DeprecationWarning` Evals API'sinin kullanımdan kaldırıldığını belirten bir uyarı yazdırıyor ve Learn bundan söz etmiyor. Bu ders bir alternatif tahmininde bulunmadığından,
bunu temel alarak geliştirmeye başlamadan önce sayfayı yeniden kontrol edin.

## 5. Canlı günlükleri şu araçla izleme: `azd ai agent monitor`

Bir **barındırılan** aracı için (4., 5. ve 8. derslerde) kapsayıcı günlüklerini akış olarak alabilirsiniz:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Bu, bu dersteki istem aracısında çalışmaz. Bayraklar şu sürümle kontrol edildi: `azd ai agent monitor
--help` (azd agents 1.3.1) ancak komut **canlı ortamda doğrulanmadı**.

## 6. Uyarılar ve pano (sonraki adım)

Application Insights oluşturulurken bir *Failure Anomalies* uyarı kuralının da oluşturulması dışında canlı ortamda doğrulanmadı.
Foundry **Oluştur > Aracılar > İzle** sekmesi yinelenen değerlendirmeleri ve zamanlanmış kırmızı takım testlerini (önizleme)
ve Evaluation Alerts'ı gösterir (önizleme). Kendi KQL sorgularınızla Azure Monitor uyarı kuralları oluşturmak; (örneğin hata oranının
bir eşiği aşması) sonraki adımdır; bunları `kql_queries.py`.

## Doğrulananlar

10 Aralık 2026'da azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 ve openai 3.63.0 ile canlı bir projede doğrulandı:
kaynakların ve proje bağlantısının oluşturulması, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` ve `errors` son filtrenin şu değer üzerinde olması: `gen_ai.agent.version`, kontrol edildi
iki tür aralığın ham sayısıyla; `trace`, `latency` ve `tokens` önceki bir çalıştırmada),
`create_evaluation_rule.py` (değerlendiriciler, sürekli değerlendirme, listeleme, sonuçlar, duraklatma, sürdürme, silme) ve temizleme.
Şu `errors` sorgu, hiçbir hata oluşmadığı için satır döndürmedi; dolayısıyla hata yolu canlı ortamda sınanmadı.
**Canlı ortamda doğrulanmadı:** zamanlanmış kural, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
araç çağrısı hata sorguları, uyarı kuralları ve portal görünümleri. Şu konumdaki çevrimdışı testler
`tests/test_production_monitoring.py` ağ bağlantısı gerektirmez.

## Temizleme

Aşağıdaki sırayla silin. Faturalandırmayı durdurmak için önce zamanlanmış kuralları silin:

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

| Belirti | Çözüm |
|---|---|
| Sorgular satır döndürmüyor | Çalıştırmadan sonra birkaç dakika bekleyin; zaman aralığını ve `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | yavaş makineyi doğrulayın; şunu ayarlayın: `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Değerlendirme çalıştırmaları başarısız oluyor | Aracıyı bir `agent_reference`. |
| ile proje Responses uç noktası üzerinden çağırın. | Değerlendirme kuralı için izin reddediliyor **Projenin yönetilen kimliğine Foundry kaynağında** Foundry User |
| rolünü verin. | Sorgu yasaklandı **Şunu ekleyin:** (ve korumalı tablolar için Privileged Monitoring Data Reader). |
| Sorgu API'sinden HTTP 429 hatası | Yardımcı yeniden dener ve beklemeler uygular; zaman aralığını daraltın. |
| Sayılar iki kat görünüyor | İstemci ve hizmet aralıklarını birlikte sayıyorsunuz; şu değere göre filtreleyin: `gen_ai.agent.version`. |

## Kaynaklar

- [Foundry aracıları için izlemeyi ayarlama](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [İstemci tarafı izleme (önizleme)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Sürekli ve zamanlanmış değerlendirme (önizleme)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Aracıları izleme panosu](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Sonraki adımlar

- Aracıyı geliştirmek için bu sinyalleri [9. derste](../../../lesson-9-agent-optimizer).
- değerlendirmelerle sürümleri denetleyin ve güvenle yayımlayın: [13. derste](../../../lesson-13-agent-cicd).
- yinelenen veya olay tetiklemeli çalıştırmaları zamanlayın: [10. ders: rutinler](../lesson-10-routines/README.md) (önizleme).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->