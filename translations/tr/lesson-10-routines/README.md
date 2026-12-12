# Ders 10: Rutinlerle aracı bir zamanlamaya veya olaya göre çalıştırma (önizleme)

> **Önizleme.** Rutinler ve `azd ai routine` uzantısı önizleme aşamasındadır ve değişebilir. Bu ders, 10 Aralık 2026'da Microsoft Learn ve canlı hizmete göre kontrol edilmiştir (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Şimdiye kadar her aracı çalıştırmayı kendiniz başlattınız. Bir **rutin** bir tetikleyici etkinleştiğinde Microsoft Foundry'ye sizin yerinize bir aracı çağırmasını söyler: belirli bir zamanda, cron zamanlamasına göre veya bir olay geldiğinde. Bu derste küçük bir "standup özeti" aracı oluşturacak, onu tek seferlik bir rutin ve cron rutiniyle çalıştıracak, çalıştırmaları inceleyecek ve her şeyi sileceksiniz.

## Doğrulananlar

| Bölüm | Durum |
|------|--------|
| Çevrimdışı testler (`tests/test_routines.py`): YAML şeması, minimum cron aralığı, yardımcı mantık, README komutları, tanımlayıcı yok | Yerel olarak başarılı; CI bunları her pull request'te çalıştırır |
| Python SDK ile aracı ve rutinleri oluşturma; tek seferlik bir rutin ve bir `*/5` cron rutini çalıştı ve tamamlandı; `enable`, `disable`, `dispatch`, `list`, `delete` | 10 Aralık 2026'da canlı olarak çalıştırıldı |
| `azd ai routine create --file`, `show`, `delete` | Canlı çalıştırma. `list` Rutinler mevcutken "No routines found" döndürdü; SDK'yı kullanın `list` (bkz. [Sorun giderme](#troubleshooting)) |
| Rutin çalıştırması için aracının yanıtını okuma | **Doğrulanmadı.** Çalıştırma kaydı bir `response_id`sağlıyor, ancak testimizde bunu Responses API'den almaya çalışınca 404 döndü |
| Olay tetikleyicileri (`github_issue`Teams `custom`) | **Çalıştırılmadı.** GitHub veya Teams bağlantısı gerekir; yalnızca Learn'den açıklanmıştır |
| `azd ai routine update`, ve `create` ile `--trigger/--at/--time-zone` bayraklar | **Canlı olarak çalıştırılmadı** |

## Öğrenme hedefleri

- Rutinin ne olduğunu ve ne olmadığını açıklayın.
- Bir tetikleyici seçin (tek seferlik, yinelenen, olay) ve sınırlarına uyun.
- Bir rutini YAML dosyası olarak yazın veya komut satırından ya da Python'dan oluşturun.
- Çalıştırma geçmişini okuyun, bir rutini duraklatın ve **silin** böylece belirteç harcamayı durdurur.

## Önkoşullar

- 1-2. dersler (istem aracısı) ve barındırılan senaryo için [4. ders](../lesson-4-agentdeployment/README.md) ve [5. ders](../lesson-5-hosted-agents-production/README.md).
- Şu özelliklere sahip bir Microsoft Foundry projesi: `gpt-5.1` dağıtım, bir [desteklenen bölgede](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North veya Norway East değil).
- Projede **Foundry User** rolü (veya daha üstü) .
- Python 3.12+, Azure CLI (`az login`) ve Azure Developer CLI (`azd`) routines uzantısıyla: `azd ext install azure.ai.routines`.

> **Maliyet.** Bir rutin, siz silene kadar çalışmaya devam eder ve her çalıştırma modeli yürütür. Oluşturduğunuz her rutini silin. [Temizleme](#clean-up) bölümü aklınızda önce, en sonda değil, yer almalı.

## 1. Rutin nedir?

Rutin, kaydedilmiş bir kuraldır: **bir tetikleyici** artı **bir eylem**. Tetikleyici etkinleştiğinde Foundry, kaydettiğiniz girdiyi kullanarak aracınızı çağırır. Rutin şunlar değildir:

| Şu değildir | Nedeni |
|-----------|-----|
| Bir [A2A](../lesson-7-multi-agent-a2a/README.md) çağrısı | A2A, siz beklerken bir aracının diğerini çağırmasıdır. Rutinin çağıranı yoktur: daha sonra çağıran platformdur. |
| Makinenizdeki bir CI işi veya cron | Dizüstü bilgisayarınız kapalıyken bile Foundry'de, aracının kimliğiyle çalışır. |
| Barındırılan aracının kendi döngüsü | Barındırılan bir aracı, çağrıldığında kodunuzu çalıştırır. Rutin, onu ne zaman çağıracağını belirler *ne zaman* çağıracağını belirler. Yalnızca barındırılan aracılara yönelik anımsatıcı aracı ise bir aracının kendisi için zamanlama oluşturmasını sağlar. |

### Tetikleyiciler

| Tetikleyici `type` | Tetiklenme durumu | Sınırlar |
|----------------|-------|--------|
| `schedule` | 5 alanlı cron ifadesinde | Çalıştırmalar arasında en az 5 dakika (hizmet tarafından reddedilir `*/2 * * * *`); `time_zone` gerekli (IANA veya Windows adı) |
| `timer` | UTC farkı içeren ISO 8601 zamanında bir kez | Tek seferliktir; yinelenmez |
| `github_issue` | Bir sorun açıldığında veya kapatıldığında | GitHub bağlantısı, sahip, depo ve `issue_event` |
| `custom` (Teams) | Yeni bir kanal iletisinde | Teams bağlantısı ve kanal ayrıntıları gerekir |

### Eylem, girdi ve kimlik

- Eylem `invoke_agent_responses_api` (Responses protokolüdür) veya `invoke_agent_invocations_api`. Hedefi tam olarak şu değerlerden biriyle adlandırın: `agent_name` veya `agent_endpoint_id`. İstem ve barındırılan aracılar çalışır; iş akışı aracıları çalışmaz.
- `input` aracının aldığı şeydir. Olay tetikleyicilerinde olay yükü onun yerini alır.
- Varsayılan olarak rutin, **aracının kimliğiyle**. `authorization.identity: creator` çalıştırılır; ancak bunu yalnızca rutini oluştururken ayarlayabilirsiniz.
- Başarısız gönderimler yeniden denenir (en fazla 5 deneme). Aracı işini bitirdiğinde değil, aracı uç noktası çağrıyı 2xx durumuyla kabul ettiğinde çalıştırma tamamlandı olarak işaretlenir.

### YAML dosyası mı, komut satırı mı?

| Kullanım | Şu durumlarda |
|-----|------|
| Bir YAML dosyası (`--file`veya `manage_routines.py create FILE`) | İncelenebilir, yinelenebilir, kaynak denetimine eklenebilir |
| Bayraklar (`azd ai routine create --trigger ...`) | Hızlı bir deneme |

**Alan adları araçlara göre farklılık gösterir.** Şuradaki dosyalar [`routines/`](../../../lesson-10-routines/routines) camelCase adlarını kullanır `azd` bekler (`cronExpression`, `timeZone`, `agentName`). `azd` reddedildi snake_case içinde `--file` testimizde. REST API ve Python SDK snake_case (`cron_expression`)kullanır, bu nedenle `manage_routines.py` sizin için dönüştürür.

## 2. Hedef aracıyı oluşturma

Örnek aracı yalnızca yönergelerden oluşur: birkaç notu üç maddelik bir standup özetine dönüştürür. Uç noktayı ayarlayın, ardından aracı oluşturun.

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

## 3. Rutin göndermeden önizleme

`--dry-run` dosyayı doğrular (minimum cron aralığını, saat dilimini, tek tetikleyiciyi ve tek aracı alanını) ve SDK gövdesini yazdırır. Hiçbir şey oluşturulmaz.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Şu andan beş dakika sonrası için bir kez çalıştırma

`--run-in-minutes` dosyanın yer tutucu tarihini UTC'de "şu andan N dakika sonrası" ile değiştirir.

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

Oluşturmanın hemen ardından, `runs` zaten bir çalıştırma gösterir, `Running` aşamasında `queued`. Zaman geçtikten sonra tekrar çalıştırın: durum `Finished` / `completed`olur ve `attempt_source` `timer_delivery`, bir `response_id` ve bir `task_id`içerir. Testimizde çalıştırma, tetiklenme zamanından yaklaşık bir saniye sonra sona erdi.

Bir rutini isteğe bağlı olarak `dispatch`ile tetikleyin; girdi yalnızca bu çalıştırma için geçerlidir:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Zamanlamaya göre çalıştırma, ardından duraklatma

Hafta içi rutinini oluşturun, listeleyin, ardından devre dışı bırakıp yeniden etkinleştirin. Devre dışı bırakılmış bir rutin asla tetiklenmez.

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

İki `*.disabled.yaml` dosyası, şu araçlarla oluşturulan rutinleri gösterir: `enabled: false`: bir cuma kapanış özeti ve `authorization.identity: creator`kullanan bir rutin. Bunları devre dışı durumda oluşturun, `show`ile okuyun ve yalnızca istediğinizde etkinleştirin.

## 6. Aynı işlemi şu araçla yapma: `azd`

`azd` aynı dosyaları okur. Komutlar için bir proje uç noktası (`-p`veya `azd ai project set`) ve oturum açılmış bir `az` oturumu gerekir. Yavaş bir makinede Azure CLI belirteci önbelleğe alınana kadar ilk çağrı oturum açma hatası verebilir; bir kez çalıştırın `az account get-access-token` ve yeniden deneyin.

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

Bayraklar, örneğin `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`gibi hızlı denemeler içindir. Tetikleyici türü, eylem türü ve gönderim kimliği yalnızca oluşturma sırasında ayarlanabilir; `update` geri kalanını değiştirir. Tüm liste için `azd ai routine create --help` komutunu çalıştırın.

## Temizleme

Önce **rutinleri, ardından aracıyı silin**. Geride bırakılan bir rutin, artık mevcut olmayan bir aracıyı çağırmaya devam eder veya aracı varsa belirteç harcamayı sürdürür. Hiç oluşturulmamış adlar yalnızca "not found" bildirir.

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

`list` Aracıyı silmeden önce size ait hiçbir şey göstermemelidir.

## Çevrimdışı bölümleri test etme

Depo kök dizininden: `python -m unittest discover -v -s tests -p test_routines.py`. Azure erişimi gerekmez.

## Sorun giderme

| Belirti | Neden ve çözüm |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron aralığı 5 dakikadan kısa. Şunu veya `*/5` daha uzun bir aralığı kullanın. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Şunu `azd` oluşturma komutuna verdiniz: snake_case dosyası. camelCase kullanın veya şu araçla oluşturun: `manage_routines.py`. |
| `azd` şu hatayla başarısız oluyor: `AzureDeveloperCLICredential: exit status 1` | Yavaş `az` belirteç alma. Bir kez `az account get-access-token` çalıştırın, ardından yeniden deneyin. |
| `azd ai routine list` "No routines found" diyor | Hizmette rutinler varken 1.0.0'da görüldü. Şunu kullanın: `python manage_routines.py list`. |
| Tek seferlik rutin hiç tetiklenmiyor | `at` geçmişte bir zamanı gösteriyor, UTC farkı içermiyor veya rutin devre dışı bırakılmış. |
| Bir çalıştırmayı alırken 404 `response_id` | Testimizde görüldü; çalıştırma kaydını şuradan okuyun: `runs` yerine. |
| İzin hatası | Projede Foundry User veya daha üstü rolüne sahip olmanız gerekir. |

## Sonraki adımlar

- Rutin çalıştırmalarını, maliyeti ve hataları şu bölümde izleyin: [Ders 12: üretim izleme](../lesson-12-production-monitoring/README.md).
- Aracıdan aracıya çağrılarla şu bölümde karşılaştırın: [Ders 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Kaynaklar

- [Aracıları rutinlerle çalıştırma (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Barındırılan aracılar için anımsatıcı aracı (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->