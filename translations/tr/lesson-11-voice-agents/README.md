# Ders 11: Foundry ses aracılarıyla aracınıza bir ses verin

> **Durum (10 Aralık 2026'da Microsoft Learn bilgileriyle doğrulandı).** Microsoft Foundry **ses aracıları
> genel kullanıma açık (GA)**. Çevrelerindeki bazı bileşenler hâlâ **önizleme**: GPT-Live ses aracıları
> (`sub_protocol: live`), `microsoft-realtime-flash-1` model, SIP bağlamaları, telefon kampanyaları,
> arama sonrası teslimat, satır içi alt aracılar ve WebRTC. Bu derste yalnızca GA yolu kullanılıyor ve her
> önizleme bileşeni işaretleniyor. *Önizleme* hizmet düzeyi sözleşmesi olmadığı, özelliklerin değişebileceği ve Microsoft'un
> üretimde kullanılmasını önermediği anlamına gelir.

> **Doğrulananlar.** 10 Aralık 2026'da geçici bir Foundry projesinde canlı olarak çalıştırıldı:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), yönetilen
> ses aracısının oluşturulması ve `voice_client.py` ile `--text` ve `--wav` (karşılama mesajı, araç çağrısı, transkript ve ses
> dönüşü). **Tamamlanmadı:** `azd deploy` çalıştırma (son bölüme bakın), mikrofon istemcisi,
> barındırılan sarmalayıcı yolu ve oyun alanı. Çevrimdışı testler CI'da Azure hesabı olmadan çalışıyor.

Ders [2'de](../lesson-2-agent-development/README.md) metin aracıları oluşturdunuz. Gerçek kullanıcıların çoğu
yazmak istemez: eller serbest konuşmak ve bir saniyeden kısa sürede yanıt duymak ister. Bir **ses aracısı**
tam olarak bunu yapar. Bu derste tek bir `azd` komutla bir tane oluşturup dağıtacak ve Python'dan onunla bir
mikrofon olmadan **konuşma gerçekleştireceksiniz**.

## Öğrenecekleriniz

- Ses aracısının daha önce oluşturduğunuz metin aracılarından farkı.
- Bir aracı çalıştırmanın iki yolu: **yönetilen** (Foundry her şeyi barındırır) veya **barındırılan sarmalayıcı** (kodunuz
  yanıtları oluşturur).
- Gerçek zamanlı model, ses, konuşma sırası algılama ve döküm ayarlarının işlevleri.
- İstemcinin WebSocket üzerinden nasıl bağlandığı ve konuşmada göreceğiniz olayların sırası.
- Yazılmış metin veya kaydedilmiş bir ses dosyasıyla test etme ve (isteğe bağlı olarak) mikrofonla test etme.
- Gecikme, maliyet, bölge ve güvenliğin temelleri.

## Ön koşullar

1. [Ders 2'yi tamamlamış olmanız](../lesson-2-agent-development/README.md) (aracının, talimatların ve aracın ne olduğunu bilmeniz).
2. Ses aracılarının kullanılabildiği bir bölgedeki Microsoft Foundry projesi (bkz.
   [desteklenen bölgeler](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   ve projenizin **Modeller** sayfası).
3. Projede **Foundry Kullanıcısı** rolü (bu rol, aracı oluşturmanıza ve çağırmanıza olanak tanır).
4. Oturum açılmış Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 veya üzeri** ve
   `azure.ai.agents` uzantı **1.0.0 veya üzeri** (ders azd 1.40.2 ve 1.3.1 uzantısıyla çalıştırıldı)ve
   **Python 3.12 veya üzeri**.
5. **Maliyet notu.** Ses aracıları, gerçek zamanlı model giriş ve çıkışları için (ses belirteçleri), transkript için konuşma
   tanıma ve eklediğiniz telefon veya avatar özellikleri üzerinden ücretlendirilir. Kısa bir test konuşması
   birkaç sent tutar; oturumu açık bırakmak tutmaz. Bkz.
   [Ses tabanlı aracılar için fiyatlandırma](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Ders klasöründen Python'ı ayarlayın:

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
istek ve yanıt alışverişi değildir. Ses, açık tek bir bağlantı üzerinden her iki yönde de akar. Foundry
oturumu **Voice Live**, aracılığıyla çalıştırır. Bu hizmet konuşma tanımayı, **konuşma sırası yönetimini** (yani
konuşmayı ne zaman bıraktığınızı), modeli ve konuşma sentezini yönetir.

| | Metin aracısı (Ders 2) | Ses aracısı |
|---|---|---|
| Giriş ve çıkış | Metin, bir istek ve bir yanıt | Her iki yönde de ses akışı (metin de kullanılabilir) |
| Bağlantı | HTTPS (Responses API) | Her konuşma için bir WebSocket |
| Konuşma sırasının ne zaman bittiğine kim karar verir? | Siz (bir ileti gönderirsiniz) | Hizmet (konuşma sırası algılama) |
| Kullanıcı araya girebilir mi? | Hayır | Evet (araya girme) |
| Şununla test edin `azd ai agent invoke` | Evet | **Hayır.** Bu bir ses istemcisi değildir. Oyun alanını veya bu dersteki gibi bir Voice Live istemcisini kullanın |
| Etkileşim modu | Değiştirilebilir | **Oluşturma sırasında sabitlenir.** Değiştirmek için başka bir aracı oluşturun |

İki **mimari** vardır. Hizmet, seçtiğiniz modele göre birini belirler:

| Mimari | Akış | Şu durumda seçin |
|---|---|---|
| **Yerel konuşmadan konuşmaya** (gerçek zamanlı model) | ses girişi, model, ses çıkışı | En doğal ve en düşük gecikmeli konuşmayı istiyorsunuz. Bu derste bu mimari kullanılıyor |
| **Kademeli** | konuşma tanıma, metin modeli, konuşma sentezi | Metin modeli ve döküm üzerinde tam denetim gerekiyor ve daha yüksek gecikmeyi kabul ediyorsunuz |

## 2. Yönetilen mi, barındırılan sarmalayıcı mı?

| Seçenek | Mantığınızın çalıştığı yer | Durum | Şu durumda kullanın |
|---|---|---|---|
| **Yönetilen ses aracısı** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Kod yok, kapsayıcı yok, **kendi model dağıtımınız yok** | GA | Talimatlar ve araçlar yeterlidir. **Bu ders** |
| Kendi modelinizle yönetilen ses aracısı (`modelType: self_deployed`) | Oluşturduğunuz dağıtımda Foundry | GA | Kendi dağıtımınızı kullanmanız gerekir (kota, uyumluluk, kademeli metin modeli) |
| **Barındırılan ses sarmalayıcısı** (`conversationEngine: { type: hosted_agent }`) | Barındırılan aracınız ([Ders 4](../lesson-4-agentdeployment/README.md)) yanıt metnini oluşturur; ses sarmalayıcısı konuşma ekler | Learn makalesini kontrol edin: bazı bölümleri önizleme olarak işaretlenmiştir | Mantığınız çerçeve veya özel verilere erişim gibi özel kod gerektirir |

Her iki yönetilen seçenekte de istemci deneyimi aynıdır. Barındırılan sarmalayıcı, iki hizmeti tek bir
`azure.yaml` (barındırılan hedef ve ona işaret eden bir ses sarmalayıcısı olarak ekler: `conversationEngine`). Bu ders
bunu dağıtmaz; başlangıç için
[Learn kılavuzunu](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Konuşmayı şekillendiren ayarlar

| Ayar | İşlevi | Bu derste |
|---|---|---|
| **Model** (`model.id`) | Gerçek zamanlı konuşma modeli. Şununla `modelType: managed`, **hizmet** barındırır | `gpt-realtime-2.1` |
| **Ses** (`voice`veya `audio.output.voice`) | Aracının nasıl ses çıkardığı. Azure standart sesleri, örneğin `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Konuşma sırası algılama** (`audio.input.turnDetection`) | Arayan kişinin konuşmasını ne zaman bitirdiğini belirler. Varsayılan olarak açıktır. Türleri arasında şunlar bulunur: `server_vad` (sessizliğe dayalı), `semantic_vad` ve Azure anlamsal türleri | Varsayılan |
| **Döküm** (`audio.input.transcription`) | Arayan kişinin söylediklerinin günlükler ve görüntüleme için metni. Model *adı* örneğin `azure-speech`, dağıtım değil | Varsayılan |
| **Karşılama mesajı** (`greeting`) | Oturum başladığında aracının söylediği | Bir şablon |
| **Talimatlar** | Sesli istemler kısa olur: kişilik, ortam ("bir aramada"), ton, hedef ve koruma önlemleri | Bkz. `azure.yaml` |
| **Araçlar** (`tools`) | Aracının çağırabileceği işlevler. İstemciniz bir `function` aracı çalıştırır ve sonucu geri gönderir | `get_onboarding_checklist` |
| **Ses biçimi** | Varsayılan olarak 24 kHz, 16 bit mono PCM | Aynı |

Açın `azure.yaml` bu klasörde. Yukarıda ayarladığınız her şey kod içermeyen tek bir hizmet bloğudur.
Learn, gelişmiş alanların tam listesini çağırır
[Ses aracısını yapılandırma](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Modeli seçerken kullanımdan kaldırılma takvimini açık tutun.** Gerçek zamanlı modeller, yayımlanmış bir
> takvime göre kullanımdan kaldırılır. Learn'de 10 Aralık 2026'da şu bilgiler listeleniyordu: `gpt-realtime` (2025-08-28) 2 Mart 2027'de kullanımdan kaldırılıyor (yerine geçecek model
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15 Haziran 2027'de (yerine geçecek model `gpt-realtime-2.1-mini`) ve
> `gpt-live-1` 10 Eylül 2027'de (yerine geçecek model `gpt-live-1.1`). `azd` yardım sayfasında hâlâ varsayılan olarak gösteriliyor
> `gpt-realtime` ; bu nedenle bu derste açıkça `gpt-realtime-2.1` ayarlanıyor. Kontrol edin:
> [modelin kullanımdan kaldırılma takvimi](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> derlemeden önce. Metin aracılarına yönelik ders ilkesi `gpt-5.1` gerçek zamanlı modeller için geçerli değildir. Bunlar
> kendi tarihleri olan ayrı model aileleridir.

## 4. Ses aracısını oluşturma ve dağıtma

`azd ai agent init --kind prompt-voice` bildirim dosyasını sizin için oluşturur. Bu depoda Dev Buddy'nin talimatlarını, karşılama mesajını ve aracını içeren
sonuç zaten bulunduğundan, bu adımı atlayıp `init` olduğu gibi `azure.yaml` kullanabilirsiniz.
komutunun `init` ne oluşturduğunu görmek için boş bir geçici klasörde çalıştırın:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Komut şunları yazar: `kind: prompt-voice`, `modelType: managed`, `model.id` ve `voice`. `--voice`
bayrağı yalnızca **yeni** ses aracıları içindir: sesi daha sonra değiştirmek için `azure.yaml`düzenleyin. Şunu unutmayın: `init` mevcut bir projeye karşı çalıştırıldığında proje uç noktasını da
dosyasına yazar. Gerçek `azure.yaml`uç noktanızı içeren bu dosyayı
işlemeye eklemeyin.

Bu dersteki aracıyı dağıtmak için `azure.yaml` boş bir klasöre kopyalayın, ardından `azd ai agent init`
çalıştırıp projenizi seçin veya zaten oluşturduğunuz bir projeyi belirtin. Aşağıdaki adımlarda
klasörünün içinde olduğunuz ve `azure.yaml` dosyasının `dev-onboarding-voice` hizmetini ve bir azd ortamını tanımladığı varsayılıyor:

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

`azd provision` yalnızca proje henüz yoksa gerekir; var olan bir projeyi yeniden kullanıyorsanız
bu adımı atlayın. Uç nokta çıktısında şununla biten `endpoints.voice` değerini bulun: `/endpoint/protocols/voice?api-version=v1`.
Bu, ses protokolünün WebSocket adresidir.

## 5. Mikrofonsuz olarak Python'dan bağlanma

`voice_client.py` Foundry SDK'sını kullanarak aracınıza bir Voice Live WebSocket açar
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) ve kendi oturum açma bilgilerinizi kullanır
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

İstemci karşılama mesajını yazdırır, sorunuzu çalıştırır, araç çağrılarını yerel olarak yanıtlar ve transkripti,
geri gelen ses miktarını, ilk sesin gelme süresini ve aldığı olay türlerini yazdırır. Kaydedilmiş bir
soruyu mikrofondan geliyormuş gibi algılaması için 24 kHz, 16 bit, mono WAV dosyasını `--wav question.wav`ile iletin; istemci
dosyayı gerçek zamanlı hızda, konuşma sırası algılamanın durduğunuzu fark etmesi için bir saniyelik sessizlikle birlikte akış olarak gönderir.

### Olay akışı

Protokolü ezberlemeniz gerekmez, ancak sıralamayı bilmek hata ayıklamanıza yardımcı olur:

| Adım | Olay (aksi belirtilmedikçe sunucudan istemciye) | Anlamı |
|---|---|---|
| 1 | `session.created`, `session.updated` | Oturum aracınızın ayarlarıyla açıldı |
| 2 | `response.created`ardından `response.output_audio.delta` ve `response.output_audio_transcript.*` | karşılama mesajı çalınır |
| 3 | `conversation.item.create` ve `response.create` (istemciden sunucuya) | Yazılı bir konuşma sırası gönderirsiniz. Ses kullanırken bunun yerine `input_audio_buffer.append` gönderin |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Konuşma sırası algılama, konuşmaya başladığınızı ve bitirdiğinizi algıladı (yalnızca ses) |
| 5 | `conversation.item.input_audio_transcription.completed` | Söylediklerinizin metni |
| 6 | `response.function_call_arguments.done` | Aracı, aracınızı istiyor. Bir `function_call_output` öğesiyle yanıt verirsiniz ve `response.create` |
| 7 | `response.output_audio.delta` (çok sayıda), `response.output_audio_transcript.done` | Söylenen yanıt, geldikçe oynatabileceğiniz küçük parçalar hâlinde |
| 8 | `response.done` | Konuşma sırası sona erdi. `status` şudur `completed`veya neden olmadığını belirtir |

Her şey tek bir WebSocket üzerinden JSON metnidir; ses, içinde base64 olarak bulunur `delta`. Tarayıcıda
aynı olayları kullanırsınız; bu nedenle SDK bunları türlendirilmiş nesneler olarak sunar.

## 6. İsteğe bağlı: mikrofon kullanma

`voice_mic.py` mikrofonunuzu ajana aktarır ve yanıtı oynatır; siz konuştuğunuzda araya girme özelliğiyle (konuşmaya başladığınızda
kuyruğa alınmış ses düşürülür). Ajanın kendi sesini duymaması için kulaklık kullanın.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Bu adım **isteğe bağlıdır ve bu kursta doğrulanmamıştır** çünkü test makinesinde ses donanımı yoktu. Eğer
> sorun çıkarırsa, aynı ajanı Foundry portalındaki oyun alanında test ederek (**Oluştur > Ajanlar >** ajanınız **> Aç
> oyun alanında**) istemci sorununu ajan sorunundan ayırabilirsiniz.

## 7. Gecikme, maliyet, bölgeler ve güvenlik

- **Gecikme.** Doğal bir konuşma için ilk sesin bir saniyeden çok daha kısa sürede gelmesi gerekir. İstemci şunu yazdırır:
  *ilk sesin gelme süresi*. Araç çağrıları bu süreyi artırır; bu nedenle araçları hızlı tutun ve yavaş olanlar için ara yanıt kullanın (kısa bir
  "bir dakika") ifadesi. Aşamalı bir mimari, her aşama için bir geçiş daha ekler.
- **Maliyet.** Ücretler ses belirteçlerine ve konuşma hizmetlerine bağlıdır; bu nedenle uzun süre sessiz kalan bir oturum bile
  maliyete yol açar. Artık gerek duymadığınız oturumları kapatın. `response.done` olayı, istemcinin yazdırdığı tahmini bir maliyet içerebilir
  . Bunu fatura değil, tahmin olarak değerlendirin.
- **Bölgeler ve modeller.** Kullanılabilirlik; projenin bölgesine, modele, sese ve aboneliğe bağlıdır.
  Portalın **Modeller** sayfasını kontrol edin; yalnızca bu derse bakmayın.
- **Güvenlik.** Anahtarları veya belirteçleri asla bir web sayfasına ya da mobil uygulamaya koymayın. Python istemcisi şu kimlikle oturum açar:
  Microsoft Entra ID kimliğiniz. Tarayıcı uygulaması, kısa ömürlü bir kimlik bilgisi almalıdır **kendi
  arka ucunuzdan**, ; bu arka uç kimliği ve Foundry User rolünü tutar. Tam ses kayıtlarını veya dökümleri günlüğe kaydetmeyin: bir
  ses bir kişiyi tanımlayabilir; bu nedenle `.gitignore` hariç tutulur `*.wav`.
- **Güvenlik önlemleri.** Talimatlarınızda ajanın parola veya belirteç istememesi gerektiğini belirtin; bu
  dersteki talimatlarda yapıldığı gibi, ayrıca şuradaki gibi bir içerik güvenliği ilkesi ekleyin: [Ders 5](../lesson-5-hosted-agents-production/README.md).

## 8. Temizleme

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Ekle `--force` çünkü canlı veya yakın tarihli oturumları olan bir ajan, aksi takdirde silinmez. Yerel
`reply.wav` dosyaları silin. Eğer `azd` sizin için özel bir proje oluşturduysa, `azd down` tüm **kaynak
grubunu**: bunu asla paylaştığınız bir projede çalıştırmayın.

## Sorun giderme

| Belirti | Neden | Çözüm |
|---|---|---|
| `azd ai agent invoke` sesli konuşma başlatamadığını söylüyor | Sesli ajanlar metin ajanı değildir | kullanın `voice_client.py` veya oyun alanını |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Değişken eksik | Değişkeni proje uç noktasına ayarlayın (ile `/api/projects/<project>`) |
| `Could not get an access token` | Oturum açılmamış | Çalıştırın `az login` |
| `403` veya bağlantıda izin hatası | Rol eksik | Şunu isteyin: **Foundry User** proje üzerinde |
| Model veya ses dağıtım sırasında reddediliyor | Bölgenizde kullanılamıyor | Portalın **Modeller** sayfasından başka bir model veya ses ya da başka bir bölge seçin |
| `needs 24 kHz, 16-bit, mono PCM` | WAV biçimi yanlış | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Ajan ses üretmeden tamamlıyor | Ses çıkışı modalitesi kaldırılmış | Varsayılan olarak bırakın `outputModalities` veya bunu ekleyin `audio` |
| Söylediklerinizin dökümü yok | Döküm devre dışı | Şunu ayarlayın: `audio.input.transcription.model` olarak `azure-speech` |
| Ajan sürekli kendine yanıt veriyor | Hoparlörler mikrofona ses iletiyor | Kulaklık takın |
| `Timed out waiting for the agent` | Yavaş araç veya kapasite | Artırın `--timeout`, aracı kontrol edin |

## Doğrulananlar

Canlı olarak kontrol edildi; `azure-ai-projects` 2.11.0 ve yönetilen modelle `gpt-realtime-2.1` (model
dağıtımını kendiniz yapmanız gerekmedi):

- **`azd ai agent init`** ile `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  burada kullanılan bildirim biçimini üretti (`modelType: managed`, `model.id`, üst düzey `voice`). Gerçek proje uç noktanızı oluşturulan dosyaya yazar
  ; bu nedenle bu dosyayı `azure.yaml`kaynak denetimine eklemeyin.
- **`azd deploy`** bildirimi kabul etti ve "Deploying voice agent" aşamasına ulaştı, ancak test makinesinde
  üç kez şu hatayla başarısız oldu: `AzureDeveloperCLICredential: exit status 1`: yavaş bir `az` belirteç isteği, azd'nin kısa oturum açma zaman aşımını aştı. Bunun yerine Python SDK'sıyla aynı ajan sürümünü
  oluşturduk
  (`agents.create_version` ; aynı model, talimatlar, karşılama mesajı ve araçla). Bu hatayı görürseniz, önce
  ile hazırlık yapın `az account get-access-token`, ardından yeniden deneyin. Bu kursta başarılı bir azd dağıtımı doğrulanmadı.
- **`--text "What should I do on day two?"`**: karşılama mesajı ses olarak geldi (yaklaşık 9 sn sonra)ajan şu aracı çağırdı:
  `get_onboarding_checklist` ile `{"day": 2}`, üç öğeyi okuyup geri aktardı ve yaklaşık 14 sn ses akışı gönderdi
  dökümle birlikte. Araç çağrısı dahil ilk ses 0,78 sn'de geldi. Yaklaşık 120 olay vardı; çoğunlukla
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` ve `response.output_item.added`. Hizmet yaklaşık
  bu tur için 0,013 USD (tahmini).
- **`--wav`** 24 kHz mono dosya gerçek zamanlı olarak aktarılırken ajan yanıt verdi ve aracı çağırdı
  (ilk ses 1,5 sn'de geldi), ancak istemci şunu yazdırdı: `Heard: (nothing)`; bu nedenle o çalıştırmada giriş dökümü dönmedi
  . Kendi konuşmanızın dökümünü doğrulanmamış kabul edin.
- Temizleme: ajan zorla silindi ve sonrasında yapılan listelemede geride hiçbir şey kalmadığı görüldü.

## Kaynaklar

- [Hızlı başlangıç: Ses tabanlı bir istem ajanı oluşturma](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Ses ajanını yapılandırma](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Microsoft Foundry'deki ajanlar (ses ajanları, genel kullanıma sunulan ve önizleme özellikleri)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Barındırılan bir ses ajanı dağıtma](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Ses tabanlı ajanların fiyatlandırması](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Desteklenen bölgeler ve sınırlar](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Model kullanımdan kaldırma takvimi](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Sonraki adımlar

- Geri dön: [Ders 2: ajan oluşturma](../lesson-2-agent-development/README.md).
- Sırada, [Ders 12: üretimdeki ajanları izleme](../lesson-12-production-monitoring/README.md). Ses
  bağlantı gecikmesi gibi grafikleri için Application Insights gerekir.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->