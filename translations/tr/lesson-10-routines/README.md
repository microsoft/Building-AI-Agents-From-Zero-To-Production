# Ders 10: Aracı rutinlerle bir zamanlamaya veya olaya göre çalıştırma (önizleme)

> **Önizleme.** Routines ve `azd ai routine` uzantısı önizleme aşamasındadır ve değişebilir. Bu ders 10 Aralık 2026'da Microsoft Learn ve canlı hizmet karşılaştırılarak kontrol edilmiştir (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Şimdiye kadar her aracı çalıştırmasını kendiniz başlattınız. Bir **rutin** Microsoft Foundry'ye bir tetikleyici çalıştığında sizin yerinize bir aracı çağırmasını söyler: belirli bir zamanda, cron zamanlamasında veya bir olay geldiğinde. Bu derste küçük bir "stand-up özeti" aracısı oluşturacak, tek seferlik bir rutin ve cron rutiniyle çalıştıracak, çalıştırmaları inceleyecek ve her şeyi sileceksiniz.

## Doğrulananlar

| Bölüm | Durum |
|------|--------|
| Çevrimdışı testler (`tests/test_routines.py`): YAML şeması, cron minimum süresi, yardımcı mantığı, README komutları, tanımlayıcı yok | Yerel olarak başarılı; CI bunları her çekme isteğinde çalıştırır |
| Python SDK ile aracının ve rutinlerin oluşturulması; tek seferlik bir rutin ve bir `*/5` cron rutini çalıştı ve tamamlandı; `enable`, `disable`, `dispatch`, `list`, `delete` | 10 Aralık 2026'da canlı çalıştırma |
| `azd ai routine create --file`, `show`, `delete` | Canlı çalıştırma. `list` rutinler mevcutken "No routines found" yanıtını verdi; SDK'yi kullanın `list` (bkz. [Sorun giderme](#troubleshooting)) |
| Rutin çalıştırmasında aracının yanıtını okuma | **Doğrulanmadı.** Çalıştırma kaydı bir `response_id`veriyor, ancak testimizde bunu Responses API'den getirmek 404 döndürdü |
| Olay tetikleyicileri (`github_issue`, Teams `custom`) | **Çalıştırılmadı.** GitHub veya Teams bağlantısı gerekir; yalnızca Learn belgelerine dayanarak açıklanmıştır |
| `azd ai routine update`, ve `create` ile `--trigger/--at/--time-zone` bayraklar | **Canlı olarak çalıştırılmadı** |

## Öğrenme hedefleri

- Rutinin ne olduğunu ve ne olmadığını açıklayın.
- Bir tetikleyici seçin (tek seferlik, yinelenen, olay) ve sınırlarına uyun.
- Bir rutini YAML dosyası olarak yazın veya komut satırından ya da Python'dan oluşturun.
- Çalıştırma geçmişini okuyun, bir rutini duraklatın ve **silin** böylece belirteç harcamayı durdurur.

## Ön koşullar

- 1-2. dersler (bir istem aracısı) ve barındırılan senaryo için [4. ders](../lesson-4-agentdeployment/README.md) ve [5. ders](../lesson-5-hosted-agents-production/README.md).
- Bir Microsoft Foundry projesi ve `gpt-5.1` dağıtımı; şu [desteklenen bölgelerden birinde](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North veya Norway East değil).
- Projede **Foundry User** rolüne (veya daha üstüne) sahip olmalısınız.
- Python 3.12+, Azure CLI (`az login`) ve rutinler uzantısına sahip Azure Developer CLI: (`azd`) ile birlikte: `azd ext install azure.ai.routines`.

> **Maliyet.** Bir rutini silene kadar rutin tetiklenmeye devam eder ve her tetiklenmede model çalışır. Oluşturduğunuz tüm rutinleri silin. [Temizleme](#clean-up) bölümü aklınıza ilk gelen, en son değil.

## 1. Rutin nedir?

Rutin, saklanan bir kuraldır: **bir tetikleyici** artı **bir eylem**. Tetikleyici çalıştığında Foundry, sakladığınız girdiyle aracınızı çağırır. Rutin şunlar değildir:

| Şu değildir | Nedeni |
|-----------|-----|
| Bir [A2A](../lesson-7-multi-agent-a2a/README.md) çağrısı | A2A, siz beklerken bir aracının diğerini çağırmasıdır. Rutinin çağıranı yoktur: çağıran platformdur ve bunu daha sonra yapar. |
| Bilgisayarınızdaki bir CI işi veya cron | Foundry'de, dizüstü bilgisayarınız kapalıyken bile aracının kimliğiyle çalışır. |
| Barındırılan aracının kendi döngüsü | Barındırılan bir aracı, çağrıldığında kodunuzu çalıştırır. Rutin ise onu *ne zaman* çağıracağına karar verir. Yalnızca barındırılan aracılara yönelik hatırlatıcı aracı, bir aracının kendisi için zamanlama oluşturmasını sağlar. |

### Tetikleyiciler

| Tetikleyici `type` | Çalışma şekli | Sınırlar |
|----------------|-------|--------|
| `schedule` | 5 alanlı bir cron ifadesiyle | Çalıştırmalar arasında en az 5 dakika olmalıdır (hizmet isteği reddeder `*/2 * * * *`); `time_zone` zorunludur (IANA veya Windows adı) |
| `timer` | UTC farkı içeren bir ISO 8601 zamanında bir kez | Tek seferliktir; yinelenmez |
| `github_issue` | Bir sorun açıldığında veya kapatıldığında | GitHub bağlantısı, sahip, depo ve `issue_event` |
| `custom` (Teams) | Yeni bir kanal mesajı geldiğinde | Teams bağlantısı ve kanal ayrıntıları gerekir |

### Eylem, girdi ve kimlik

- Eylem `invoke_agent_responses_api` (Responses protokolüdür) veya `invoke_agent_invocations_api`. Hedefi tam olarak şu seçeneklerden biriyle adlandırın: `agent_name` veya `agent_endpoint_id`. İstem ve barındırılan aracılar çalışır; iş akışı aracıları çalışmaz.
- `input` aracının aldığı şeydir. Olay tetikleyicilerinde olay yükü bunun yerini alır.
- Varsayılan olarak rutin, **aracının kimliğiyle**. `authorization.identity: creator` aracı sizin kimliğinizle çalıştırır; ancak bunu yalnızca rutini oluştururken ayarlayabilirsiniz.
- Başarısız dağıtımlar yeniden denenir (en fazla 5 deneme). Bir çalıştırma, aracı uç noktası çağrıyı 2xx durumuyla kabul ettiğinde tamamlandı olarak işaretlenir; aracının işini bitirmesi beklenmez.

### YAML dosyası mı, komut satırı mı?

| Şunu kullanın: | Şu durumda |
|-----|------|
| YAML dosyası (`--file`veya `manage_routines.py create FILE`) | İncelenebilir, yinelenebilir, kaynak denetimine alınabilir |
| Bayraklar (`azd ai routine create --trigger ...`) | Hızlı bir deneme |

**Alan adları araca göre değişir.** içindeki dosyalar [`routines/`](../../../lesson-10-routines/routines) camelCase adlarını kullanır `azd` bekler (`cronExpression`, `timeZone`, `agentName`). `azd` reddedildi snake_case şeklinde `--file` testimizde snake_case. REST API ve Python SDK snake_case (`cron_expression`)kullandığından `manage_routines.py` sizin için dönüştürür.

## 2. Hedef aracıyı oluşturun

Örnek aracı yalnızca talimatlardan oluşur: birkaç notu üç maddelik bir stand-up özetine dönüştürür. Uç noktayı ayarlayın ve ardından aracıyı oluşturun.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Göndermeden bir rutini önizleyin

`--dry-run` dosyayı doğrular (cron minimum süresi, saat dilimi, tek tetikleyici, tek aracı alanı) ve SDK gövdesini yazdırır. Hiçbir şey oluşturulmaz.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Beş dakika sonrasına bir kez çalıştırın

`--run-in-minutes` dosyadaki yer tutucu tarihi UTC olarak "şu andan N dakika sonrası" ile değiştirir.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Oluşturmanın hemen ardından, `runs` zaten bir çalıştırma gösterir; `Running` aşamasında `queued`. Süre geçtikten sonra yeniden çalıştırın: durumu `Finished` / `completed`olur; burada `attempt_source` `timer_delivery`, bir `response_id` ve bir `task_id`bulunur. Testimizde çalıştırma, tetikleme zamanından yaklaşık bir saniye sonra sona erdi.

İsteğe bağlı olarak bir rutini `dispatch`ile tetikleyin; girdi yalnızca bu çalıştırmaya uygulanır:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Zamanlamaya göre çalıştırın, ardından duraklatın

Hafta içi rutinini oluşturun, listeleyin, ardından devre dışı bırakıp yeniden etkinleştirin. Devre dışı bırakılmış bir rutin hiç tetiklenmez.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

İki `*.disabled.yaml` dosyası, şu yöntemlerle oluşturulan rutinleri gösterir: `enabled: false`: bir cuma özeti ve `authorization.identity: creator`kullanan bir rutin. Bunları devre dışı olarak oluşturun, şu komutla okuyun: `show`ve yalnızca kullanmaya hazır olduğunuzda etkinleştirin.

## 6. Aynısını `azd`

`azd` aynı dosyaları okur. Komutlar için bir proje uç noktası (`-p`veya `azd ai project set`) ve oturum açılmış bir `az` oturumu gerekir. Yavaş bir bilgisayarda Azure CLI belirteci önbelleğe alınana kadar ilk çağrı oturum açma hatasıyla başarısız olabilir; bir kez çalıştırıp `az account get-access-token` yeniden deneyin.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Bayraklar, örneğin `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`gibi hızlı denemeler içindir. Tetikleyici türü, eylem türü ve dağıtım kimliği yalnızca oluşturma sırasında ayarlanabilir; `update` diğer ayarları değiştirir. Tüm liste için `azd ai routine create --help` komutunu çalıştırın.

## Temizleme

Önce **rutinleri, ardından aracıyı silin**. Geride bırakılan bir rutin, artık mevcut olmayan bir aracıyı çağırmayı sürdürür veya aracı varsa belirteç harcamaya devam eder. Hiç oluşturulmamış adlar yalnızca "not found" bildirir.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` Aracıyı silmeden önce, yalnızca size ait hiçbir şey göstermemelidir.

## Çevrimdışı bölümleri test edin

Depo kök dizininden: `python -m unittest discover -v -s tests -p test_routines.py`. Azure erişimi gerekmez.

## Sorun giderme

| Belirti | Neden ve çözüm |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron aralığı 5 dakikadan kısa. Şunu kullanın: `*/5` veya daha uzun. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Şu komuta `azd` bir snake_case dosyası verdiniz. camelCase kullanın veya şu komutla oluşturun: `manage_routines.py`. |
| `azd` şu hatayla başarısız oluyor: `AzureDeveloperCLICredential: exit status 1` | Yavaş `az` belirteç alma. Bir kez `az account get-access-token` çalıştırın, ardından yeniden deneyin. |
| `azd ai routine list` "No routines found" diyor | Hizmette rutinler varken 1.0.0 sürümünde görüldü. Şunu kullanın: `python manage_routines.py list`. |
| Tek seferlik rutin hiç tetiklenmiyor | `at` geçmişte kalmış, UTC farkı içermiyor veya rutin devre dışı bırakılmış. |
| Bir çalıştırmanın `response_id` | alınırken 404 hatası: testimizde görüldü; çalıştırma kaydını bunun yerine `runs` üzerinden okuyun. |
| İzin hatası | Projede Foundry User veya daha üstü rolüne ihtiyacınız var. |

## Sonraki adımlar

- Rutin çalıştırmalarını, maliyeti ve hataları şu yerde izleyin: [Ders 12: üretim izleme](../lesson-12-production-monitoring/README.md).
- Aracılar arası çağrılarla şu derste karşılaştırın: [Ders 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Kaynaklar

- [Rutinlerle aracı çalıştırma (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Barındırılan aracılar için hatırlatıcı aracı (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->