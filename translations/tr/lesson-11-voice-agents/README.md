# Ders 11: Foundry ses aracılarıyla aracınıza ses verin

> **Durum (10 Aralık 2026'da Microsoft Learn'e göre doğrulandı).** Microsoft Foundry **ses aracıları
> genel kullanıma sunuldu (GA)**. Çevrelerindeki bazı bileşenler hâlâ **önizleme aşamasında**: GPT-Live ses aracıları
> (`sub_protocol: live`), `microsoft-realtime-flash-1` modeli, SIP bağlamaları, telefon kampanyaları,
> arama sonrası teslimat, satır içi alt aracılar ve WebRTC. Bu derste yalnızca GA yolu kullanılıyor ve her
> önizleme bileşeni işaretleniyor. *Önizleme* hizmet düzeyi anlaşması olmadığı, özelliklerin değişebileceği ve Microsoft'un bunu üretim ortamında kullanmanızı
> önermediği anlamına gelir.

> **Doğrulananlar.** 10 Aralık 2026'da geçici bir Foundry projesinde çalıştırıldı:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), yönetilen
> ses aracısının oluşturulması ve `voice_client.py` ile `--text` ve `--wav` (karşılama, araç çağrısı, döküm ve ses
> geri). **Tamamlanmadı:** `azd deploy` kadar (son bölüme bakın), mikrofon istemcisi, barındırılan sarmalayıcı yolu ve oyun alanı. Çevrimdışı testler CI'da Azure hesabı olmadan çalıştırılır.
> Barındırılan sarmalayıcı yolu ve oyun alanı. Çevrimdışı testler CI'da Azure hesabı olmadan çalıştırılır.

Ders [Ders 2](../lesson-2-agent-development/README.md) metin aracıları oluşturdunuz. Gerçek kullanıcıların çoğu
yazmak istemez: eller serbest konuşmak ve bir saniyeden kısa sürede yanıt duymak ister. Bir **ses aracısı**
tam olarak bunu yapar. Bu derste tek bir `azd` komutla bir tane oluşturup dağıtacak ve Python'dan onunla bir
sohbet gerçekleştireceksiniz **mikrofon kullanmadan**.

## Öğrenecekleriniz

- Ses aracısının daha önce oluşturduğunuz metin aracılarından farkı.
- Bir aracı çalıştırmanın iki yolu: **yönetilen** (Foundry her şeyi barındırır) veya bir **barındırılan sarmalayıcı** (kodunuzun
  yanıtları oluşturduğu).
- Gerçek zamanlı model, ses, tur algılama ve döküm ayarlarının işlevleri.
- İstemcinin WebSocket üzerinden nasıl bağlandığı ve bir görüşmede gördüğünüz olayların sırası.
- Yazılmış metinle veya kaydedilmiş bir ses dosyasıyla nasıl test edileceği ve (isteğe bağlı olarak) mikrofonla nasıl kullanılacağı.
- Gecikme, maliyet, bölge ve güvenlik temelleri.

## Ön koşullar

1. [Ders 2'de](../lesson-2-agent-development/README.md) (aracının, yönergelerin ve bir aracın ne olduğunu biliyorsunuz).
2. Ses aracılarının kullanılabildiği bir bölgedeki Microsoft Foundry projesi (bkz.
   [desteklenen bölgeler](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   ve projenizin **Modeller** sayfası).
3. Projede **Foundry Kullanıcısı** rolü (bu rol aracılar oluşturmanıza ve çağırmanıza olanak tanır).
4. Azure CLI'da oturum açılmış olmalı (`az login`), **Azure Developer CLI (`azd`) 1.37.0 veya üzeri** ve
   `azure.ai.agents` uzantısı **1.0.0 veya üzeri** (ders azd 1.40.2 ve 1.3.1 uzantısıyla çalıştırıldı), ayrıca
   **Python 3.12 veya üzeri**.
5. **Maliyet notu.** Ses aracıları, gerçek zamanlı modelin giriş ve çıkışını (ses belirteçleriyle)ve konuşma
   dökümü için tanıma işlemiyle, ayrıca eklediğiniz telefon veya avatar özellikleriyle faturalandırılır. Kısa bir test görüşmesi
   birkaç sent tutar; oturumu açık bırakmak tutmaz. Bkz.
   [Ses tabanlı aracılar için fiyatlandırma](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Ders klasöründen Python'u ayarlayın:

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 1. Ses aracısı mı, metin aracısı mı?

Bir **ses aracısı** çalışma zamanı canlı bir **konuşmadan konuşmaya** oturumu olan bir Foundry aracısıdır;
istek ve yanıt yerine. Ses, açık olan tek bir bağlantı üzerinden her iki yönde de akar. Foundry,
oturumu **Voice Live**, konuşma tanıma işlemini gerçekleştiren hizmet üzerinden yürütür; **sıra alma** (konuşmayı ne zaman bıraktığınızı
anlama), model ve konuşma sentezi.

| | Metin aracısı (Ders 2) | Ses aracısı |
|---|---|---|
| Girdi ve çıktı | Metin, her seferinde bir istek ve bir yanıt | Her iki yönde de ses akışı (metin de kullanılabilir) |
| Bağlantı | HTTPS (Responses API) | Her görüşme için bir WebSocket |
| Bir turun ne zaman biteceğine kim karar verir | Siz (bir ileti gönderirsiniz) | Hizmet (tur algılama) |
| Kullanıcı araya girebilir mi? | Hayır | Evet (araya girme) |
| Şununla test edin `azd ai agent invoke` | Evet | **Hayır.** Bu bir ses istemcisi değildir. Bu dersin oyun alanını veya bunun gibi bir Voice Live istemcisini kullanın: |
| Etkileşim modu | Değiştirilebilir | **Oluşturma sırasında sabitlenir.** Değiştirmek için başka bir aracı oluşturun |

İki **mimari** vardır. Hizmet, seçtiğiniz modele göre birini belirler:

| Mimari | Akış | Şu durumda tercih edin |
|---|---|---|
| **Yerel konuşmadan konuşmaya** (gerçek zamanlı model) | ses girişi, model, ses çıkışı | En doğal ve en düşük gecikmeli görüşmeyi istiyorsunuz. Bu derste bu mimari kullanılıyor |
| **Kademeli** | konuşma tanıma, metin modeli, konuşma sentezi | Bir metin modeline, döküm üzerinde tam denetime veya Azure seslerine ihtiyacınız var ve daha yüksek gecikmeyi kabul ediyorsunuz |

## 2. Yönetilen mi, barındırılan sarmalayıcı mı?

| Seçenek | Mantığınızı ne çalıştırıyor | Durum | Şu durumda kullanın |
|---|---|---|---|
| **Yönetilen ses aracısı** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Kod veya kapsayıcı gerekmez, **kendi model dağıtımınız da gerekmez** | GA | Yönergeler ve araçlar yeterlidir. **Bu ders** |
| Kendi modelinizi kullanan yönetilen ses aracısı (`modelType: self_deployed`) | Oluşturduğunuz bir dağıtım üzerinden Foundry | GA | Kendi dağıtımınızı kullanmanız gerekir (kota, uyumluluk, kademeli metin modeli) |
| **Barındırılan ses sarmalayıcısı** (`conversationEngine: { type: hosted_agent }`) | Barındırılan aracınız ([Ders 4](../lesson-4-agentdeployment/README.md)) yanıt metnini oluşturur; ses sarmalayıcısı konuşmayı ekler | Learn makalesini inceleyin: bazı bölümleri önizleme olarak işaretlenmiştir | Mantığınız çerçeve veya özel verilere erişim gibi özel kod gerektiriyor |

Her iki yönetilen seçenek de aynı istemci deneyimini sunar. Barındırılan sarmalayıcı, tek bir
`azure.yaml` (barındırılan hedef ve ona işaret eden bir ses sarmalayıcısı olmak üzere iki hizmet ekler: `conversationEngine`). Bu ders
bunu dağıtmaz;
[Learn kılavuzundan](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## başlayın

| Ayar | Ne işe yarar | Bu derste |
|---|---|---|
| **Model** (`model.id`) | Gerçek zamanlı konuşma modeli. Şu ayarla `modelType: managed`, **hizmet** modeli barındırır | `gpt-realtime-2.1` |
| **Ses** (`voice`veya `audio.output.voice`) | Aracının nasıl duyulduğu. Azure standart sesleri, örneğin `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Tur algılama** (`audio.input.turnDetection`) | Arayanın konuşmayı ne zaman bitirdiği. Varsayılan olarak açıktır. Türleri arasında `server_vad` (sessizliğe dayalı), `semantic_vad` ve Azure anlamsal türleri bulunur | Varsayılan |
| **Döküm** (`audio.input.transcription`) | Arayanın söylediklerinin günlükler ve görüntüleme için kullanılan metni. Bir model *adı* örneğin `azure-speech`, dağıtım adı değil | Varsayılan |
| **Karşılama** (`greeting`) | Oturum başladığında aracının söyledikleri | Bir şablon |
| **Yönergeler** | Sesli yönergeler kısadır: kişilik, ortam ("bir görüşmede"), ton, amaç, güvenlik sınırları | Bkz. `azure.yaml` |
| **Araçlar** (`tools`) | Aracının çağırabileceği işlevler. İstemciniz bir `function` aracı çalıştırır ve sonucu geri gönderir | `get_onboarding_checklist` |
| **Ses biçimi** | Varsayılan olarak 24 kHz, 16 bit, mono PCM | Aynı |

Bu klasördeki `azure.yaml` dosyayı açın. Yukarıda ayarladığınız her şey, kod gerektirmeyen tek bir hizmet bloğudur.
Learn, gelişmiş alanların tam listesini çağırır
[Ses aracısını yapılandırma](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Modeli kullanım dışı bırakılma takvimi açıkken seçin.** Gerçek zamanlı modeller, yayımlanmış bir
> takvime göre kullanım dışı bırakılır. 10 Aralık 2026'da Learn'de listelenen `gpt-realtime` (2025-08-28) modelin kullanım dışı bırakılma tarihi 2 Mart 2027'ydi (yerine geçecek model
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15 Haziran 2027'de (yerine geçecek model `gpt-realtime-2.1-mini`) ve
> `gpt-live-1` 10 Eylül 2027'de (yerine geçecek model `gpt-live-1.1`). `azd` yardım sayfasında hâlâ varsayılan olarak gösteriliyor
> `gpt-realtime` bu nedenle bu derste açıkça ayarlanıyor `gpt-realtime-2.1` .
> [Modelin kullanım dışı bırakılma takvimini](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> oluşturmadan önce kontrol edin. Metin aracılarına yönelik kurs politikası `gpt-5.1` gerçek zamanlı modeller için geçerli değildir. Bunlar
> kendi tarihlerine sahip ayrı model aileleridir.

## 4. Ses aracısını oluşturma ve dağıtma

`azd ai agent init --kind prompt-voice` manifesti sizin için oluşturur. Bu depoda Dev Buddy'nin yönergelerini, karşılamasını ve aracını içeren
sonuç zaten bulunduğundan, `init` adımını atlayıp `azure.yaml` olduğu gibi kullanabilirsiniz.
komutunun neler `init` oluşturduğunu görmek için boş bir geçici klasörde çalıştırın:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Komut şunları yazar: `kind: prompt-voice`, `modelType: managed`, `model.id` ve `voice`. `--voice`
bayrağı yalnızca **yeni** ses aracıları içindir: sesi daha sonra değiştirmek için `azure.yaml`dosyasını düzenleyin. Şunu unutmayın: `init` mevcut bir projede
kullanıldığında, proje uç noktasını da `azure.yaml`dosyasına yazar.
Gerçek uç noktanızı içeren bu dosyayı kaydetme işlemine dahil etmeyin.

Bu dersteki aracıyı dağıtmak için `azure.yaml` dosyasını boş bir klasöre kopyalayın, ardından `azd ai agent init`
komutunu çalıştırıp projenizi seçin veya zaten sahip olduğunuz bir projeyi belirtin. Aşağıdaki adımlarda,
klasöründe olduğunuz ve `azure.yaml` dosyasının `dev-onboarding-voice` hizmetini ve bir azd ortamını tanımladığı varsayılır:

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` yalnızca proje henüz yoksa gerekir; mevcut bir projeyi yeniden kullanıyorsanız
bu adımı atlayın. Uç nokta çıktısında şununla biten `endpoints.voice` değerini bulun: `/endpoint/protocols/voice?api-version=v1`.
Bu, ses protokolünün WebSocket adresidir.

## 5. Mikrofonsuz olarak Python'dan bağlanma

`voice_client.py` Foundry SDK'sını kullanarak aracınıza bir Voice Live WebSocket'i açar
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) ve kendi oturum açma bilgilerinizle kimlik doğrular
(`DefaultAzureCredential`). Yalnızca proje uç noktası ve aracı adı gerekir:

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

İstemci karşılamayı yazdırır, sorunuzu iletir, araç çağrısını yerel olarak yanıtlar ve dökümü,
gelen ses miktarını, ilk sese kadar geçen süreyi ve aldığı olay türlerini yazdırır. Kaydedilmiş bir soruyu mikrofondan gelmiş gibi
duyması için 24 kHz, 16 bit, mono bir WAV dosyasını `--wav question.wav`ile iletin; istemci
dosyayı gerçek zamanlı hızda aktarır ve tur algılamanın konuşmayı bıraktığınızı fark etmesi için ardından bir saniye sessizlik gönderir.

### Olay akışı

Protokolü ezberlemeniz gerekmez ancak sıralamayı bilmek hata ayıklamanıza yardımcı olur:

| Adım | Olay (aksi belirtilmedikçe sunucudan istemciye) | Anlamı |
|---|---|---|
| 1 | `session.created`, `session.updated` | Oturum, aracınızın ayarlarıyla açıldı |
| 2 | `response.created`ardından `response.output_audio.delta` ve `response.output_audio_transcript.*` | karşılama çalınır |
| 3 | `conversation.item.create` ve `response.create` (istemciden sunucuya) | Yazılı bir tur gönderirsiniz. Ses kullanırken bunun yerine `input_audio_buffer.append` gönderin |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Tur algılama konuşmaya başladığınızı ve bitirdiğinizi algıladı (yalnızca ses) |
| 5 | `conversation.item.input_audio_transcription.completed` | Söylediklerinizin metni |
| 6 | `response.function_call_arguments.done` | Aracı, aracınızı istiyor. Bir `function_call_output` öğesiyle yanıt verirsiniz ve `response.create` |
| 7 | `response.output_audio.delta` (birçok), `response.output_audio_transcript.done` | Konuşulan yanıt, geldikçe çalabileceğiniz küçük parçalar hâlinde |
| 8 | `response.done` | Tur sona erdi. `status` şudur `completed`veya neden olmadığını söyler |

Tek bir WebSocket üzerindeki her şey JSON metnidir; ses içeride base64 olarak `delta`. Tarayıcıda
aynı olayları kullanırsınız; bu nedenle SDK bunları türlendirilmiş nesneler olarak sunar.

## 6. İsteğe bağlı: mikrofon kullanma

`voice_mic.py` mikrofonunuzdan ajana ses aktarır ve yanıtı oynatır; araya girip konuştuğunuzda (konuşmaya başladığınızda,
kuyruğa alınmış ses atılır). Ajanın kendi sesini duymaması için kulaklık kullanın.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Bu adım **isteğe bağlıdır ve doğrulanmamıştır** bu kursta: test makinesinde ses donanımı yoktu. Eğer
> beklendiği gibi çalışmazsa, aynı ajanı Foundry portalındaki deneme alanında test edin (**Oluştur > Ajanlar >** ajanınızı **> Aç
> deneme alanında**) bir istemci sorununu ajan sorunundan ayırmak için.

## 7. Gecikme, maliyet, bölgeler ve güvenlik

- **Gecikme.** Doğal bir konuşmada ilk sesin bir saniyeden çok daha kısa sürede gelmesi gerekir. İstemci şunları yazdırır:
  *ilk sesin gelme süresi*. Araç çağrıları bu süreyi artırır; bu yüzden araçları hızlı tutun ve yavaş olanlar için bir ara yanıt kullanın: (kısa bir
  "bir dakika") ifadesi. Aşamalı mimari, her aşamada bir ek geçişe neden olur.
- **Maliyet.** Ücretler ses belirteçlerine ve konuşma hizmetlerine göre belirlenir; bu nedenle uzun süre sessiz kalan bir oturum bile
  maliyet oluşturur. Artık ihtiyacınız olmayan oturumları kapatın. `response.done` olayı tahmini bir maliyet içerebilir; istemci bunu
  yazdırır. Bunu fatura olarak değil, tahmin olarak değerlendirin.
- **Bölgeler ve modeller.** Kullanılabilirlik proje bölgesine, modele, sese ve aboneliğe bağlıdır.
  Yalnızca bu derse değil, portalın **Modeller** sayfasına bakın.
- **Güvenlik.** Web sayfasına veya mobil uygulamaya asla anahtar ya da belirteç koymayın. Python istemcisi oturum açmak için
  Microsoft Entra ID kimliğinizi kullanır. Tarayıcı uygulaması kısa ömürlü bir kimlik bilgisi almalıdır: **kendi
  arka ucunuzdan**, kimliği ve Foundry User rolünü burada tutun. Sesin tamamını veya dökümleri günlüğe kaydetmeyin:
  bir ses kişiyi tanımlayabilir; bu nedenle `.gitignore` şunları dışarıda bırakır `*.wav`.
- **Güvenlik önlemleri.** Ajanın parola veya belirteç istememesi gerektiğini talimatlarınızda belirtin; bu
  dersteki talimatlarda da yapıldığı gibi, ayrıca [5. Derste](../lesson-5-hosted-agents-production/README.md).

## 8. Temizleme

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Ekleyin `--force` çünkü etkin veya yakın zamanda kullanılmış oturumları olan bir ajan aksi durumda silinmez. Yerel
`reply.wav` dosyaları silin. Eğer `azd` sizin için özel bir proje oluşturduysa, `azd down` tüm kaynak **grubunu
siler;**: bunu asla paylaştığınız bir projede çalıştırmayın.

## Sorun giderme

| Belirti | Neden | Çözüm |
|---|---|---|
| `azd ai agent invoke` sesli konuşma başlatamadığını söylüyor | Ses ajanları metin ajanı değildir | şunu kullanın: `voice_client.py` veya deneme alanını |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Değişken eksik | Değişkeni proje uç noktasına ayarlayın (ile `/api/projects/<project>`) |
| `Could not get an access token` | Oturum açılmamış | Şunu çalıştırın: `az login` |
| `403` veya bağlantı sırasında izin hatası | Rol eksik | Şunu isteyin: **Foundry User** proje üzerinde |
| Model veya ses dağıtım sırasında reddediliyor | Bölgenizde kullanılamıyor | Portalın **Modeller** sayfasından başka bir model veya ses ya da başka bir bölge seçin |
| `needs 24 kHz, 16-bit, mono PCM` | Yanlış WAV biçimi | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Ajan ses üretmeden tamamlıyor | Ses çıkışı modalitesi kaldırılmış | Varsayılan olarak tutun ya da ekleyin `outputModalities` olarak `audio` |
| Söylediklerinizin dökümü yok | Döküm devre dışı | Şunu ayarlayın: `audio.input.transcription.model` olarak `azure-speech` |
| Ajan durmadan kendisine yanıt veriyor | Hoparlörler mikrofona ses veriyor | Kulaklık takın |
| `Timed out waiting for the agent` | Yavaş araç veya kapasite | Şunu artırın: `--timeout`, araç ayarını kontrol edin |

## Doğrulananlar

Canlı olarak denetlendi; `azure-ai-projects` 2.11.0 ve yönetilen model kullanıldı `gpt-realtime-2.1` (model
dağıtımı gerekmedi):

- **`azd ai agent init`** ile `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  burada kullanılan bildirim yapısını oluşturdu (`modelType: managed`, `model.id`, üst düzey `voice`). Gerçek proje uç noktanızı oluşturulan dosyaya yazar
  ; bu nedenle dosyayı `azure.yaml`sürüm denetimine eklemeyin.
- **`azd deploy`** bildirimi kabul etti ve "Deploying voice agent" aşamasına ulaştı; ancak test makinesinde
  üç kez şu hatayla başarısız oldu: `AzureDeveloperCLICredential: exit status 1`yavaş bir `az` belirteç isteği
  azd'nin kısa oturum açma zaman aşımını aştı. Bunun yerine aynı ajan sürümünü Python SDK ile oluşturduk
  (`agents.create_version` aynı model, talimatlar, karşılama mesajı ve araçla). Bu hatayı görürseniz,
  önce şunu çalıştırarak `az account get-access-token`ısındırın, ardından yeniden deneyin. Bu kursta temiz bir azd dağıtımı doğrulanmadı.
- **`--text "What should I do on day two?"`**: karşılama mesajı ses olarak geldi (yaklaşık 9 saniyede), ajan şu aracı çağırdı:
  `get_onboarding_checklist` ile `{"day": 2}`, üç öğeyi okuyup tekrar etti ve yaklaşık 14 saniyelik sesi akış olarak iletti
  dökümle birlikte. Araç çağrısı dâhil ilk ses 0,78 saniyede geldi. Yaklaşık 120 olay vardı; bunların çoğu
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` ve `response.output_item.added`. Hizmet yaklaşık
  bu tur için 0,013 USD (tahmin etti).
- **`--wav`** gerçek zamanlı olarak akışa alınan 24 kHz mono dosyayla: ajan yanıt verdi ve aracı çağırdı
  (ilk ses 1,5 saniyede geldi), ancak istemci şunu yazdırdı: `Heard: (nothing)`, dolayısıyla bu çalıştırmada giriş dökümü alınmadı
  . Kendi konuşmanızın dökümünü doğrulanmamış kabul edin.
- Temizleme: ajan force seçeneğiyle silindi ve ardından yapılan listelemede geride hiçbir ajan kalmadığı görüldü.

## Kaynaklar

- [Hızlı başlangıç: Ses tabanlı istem ajanı oluşturma](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Ses ajanı yapılandırma](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Microsoft Foundry'deki ajanlar (ses ajanları, GA ve önizleme özellikleri)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Barındırılan bir ses ajanı dağıtma](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Ses tabanlı ajanlar için fiyatlandırma](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Desteklenen bölgeler ve sınırlar](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Model kullanımdan kaldırma takvimi](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Sonraki adımlar

- Geri dön: [2. Ders: ajan oluşturma](../lesson-2-agent-development/README.md).
- Sonraki: [12. Ders: üretimdeki ajanları izleme](../lesson-12-production-monitoring/README.md). Ses
  bağlantı gecikmesi gibi grafikleri için Application Insights gerekir.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->