# Barındırılan bir ajanı geri alma

Barındırılan ajan sürümleri değiştirilemez ve sürüm numaraları asla yeniden kullanılmaz. Bu nedenle geri alma bir **yönlendirme değişikliğidir**: ajan uç noktasını son sorunsuz sürüme yönlendirir. Hiçbir şey yeniden derlenmez veya dağıtılmaz ve sorunlu sürüm tanılama için kullanılabilir durumda kalır.

> **Durum:** 10 Aralık 2026'da azd 1.40.2 ve `azure.ai.agents` 1.3.1 uzantısıyla kontrol edildi. Barındırılan ajan CI/CD'sine ilişkin Learn kılavuzunun bazı bölümleri **(önizleme)**, olarak işaretlenmiştir; bu nedenle komutlar ve çıktılar değişebilir. Bu çalışma kılavuzu [Ders 13'ün](README.md).

## Başlamadan önce

Üç şeye ihtiyacınız var:

- Hizmetin **ajan adı** (içindeki `name` alanının `azure.yaml`) ve **hizmet adı** (anahtarının `services:`). Derste ikisi için de `dev-onboarding` kullanılır. Komutlarda hizmet adı kullanılır. azd, hizmet adından farklı bir ajan adı verdiğinizde `azd ai agent` hatasıyla durur `no azure.ai.agent service named '<agent-name>' found in azure.yaml` . Aşağıdaki istek URL'lerinde ajan adı kullanılır.
- Son sorunsuz **sürüm numarası**. Başarısız çalıştırmanın iş özeti bunu `Previous version`olarak listeler. Bunu Foundry portalında da görebilirsiniz.
- Düzelttiğiniz aşama için oluşturulmuş `azd env new` veya `azd env select <environment>`ile seçilmiş azd ortamı ve proje için oturum açma kimlik bilgileri.

## 1. Uç noktayı iyi sürüme sabitleyin

Sürüm seçicisi aksini belirtmediği sürece uç nokta en yeni sürümü sunar. Hizmetinize bir seçici ekleyin: `azure.yaml`. Doğrudan bir sürüm numarası, tek bir kural ve trafiğin yüzde 100'ünü kullanın. azd, `${VAR}` başvurularını bu blok içinde genişletmez.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Uygulayın. Bu yeni bir sürüm oluşturmaz:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

İşlem hattının **Önceki sürümü geri yükle** adımı, yükseltmeden sonraki bir adım başarısız olduğunda aynı işlemi otomatik olarak yapar ve bir uyarı bildirir. Bu adım yalnızca önceki sürümü geri yükler. Aday sürümü hiçbir zaman silmez.

## 2. Uç noktanın ne sunduğunu kontrol edin

Seçiciyi yeniden okuyun. Çıktıda iyi sürüm için tek bir kuralın ve yüzde 100 trafiğin gösterilmesi gerekir:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Ardından gerçek bir istekle doğrulayın. Bir istek gönderin **şunlar olmadan:** oturum; çünkü bir sürüme sabitlenmiş oturum, işlem kaynağı çalıştığı sürece o sürümde kalır. Yanıt, yanıt veren sürümü `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Son olarak, duman testlerini işlem hattının yaptığı gibi yeniden çalıştırın ([dersin 2. adımında](README.md#step-2-replay-the-smoke-cases)). Sürüm belirtmezler; dolayısıyla istemcilerinizin kullandığı rotayı test ederler.

## 3. Sorunlu sürümde hâlâ kimlerin olduğunu anlayın

- **Yeni istekler** uç noktayı izler; bu nedenle güncelleme başarılı olur olmaz iyi sürüme ulaşırlar.
- **Bir sürüme sabitlenmiş oturumlar** o sürümde çalışmaya devam eder. Boşta kalma zaman aşımından (varsayılan olarak 15 dakika) sonra böyle bir oturum, uç noktanın sürümünde devam eder.

## 4. Sorunu kalıcı olarak düzeltin

Yeniden sabitleme geçici bir çözümdür. Nedeni öğrendiğinizde düzeltmeyi işlem hattı üzerinden gönderin:

1. Değişikliği `main`üzerinde geri alın veya düzeltin. İşlem hattı daha sonra **yeni bir** sürüm dağıtır, üretimi o anda canlı olan sürüme sabitler, adayı duman testlerinden geçirir ve onaydan sonra yayına alır.
2. Daha eski bir işleme ait iş akışı çalıştırmasını yeniden çalıştırmayın. İlk adımı, `main` daha yeni bir işleme sahipse bilerek durur; böylece eski bir çalıştırma daha yeni bir sürümün üzerine asla yazamaz.
3. Sürüm numarasını ve nedeni sürüm kaydına yazın (çekme isteğine veya bir soruna). Elle yeniden sabitleme git'te saklanmaz; çünkü işlem hattı `azure.yaml` yalnızca çalıştırıcının kopyasında düzenleme yapar.

## Sorunlu sürümü yalnızca temizlik amacıyla silin

Bir sürümü silmek geri alma değildir; çünkü bu işlem uç noktanın sunduğu içeriği değiştirmez. Uç nokta güvenli biçimde sabitlendikten ve sürüme artık ihtiyaç kalmadıktan sonra yalnızca o sürümü silin:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Şunu belirtmezseniz `--version`, komut ajanın tamamını ve tüm sürümlerini siler. `--force` etkin oturumları sonlandırır ve komutu `--no-prompt`.

## ile çalıştırdığınızda onay olarak gereklidir.

| Rota değişmediğinde | Belirti | Olası neden |
| --- | --- | --- |
| `endpoint update` Ne yapılmalı | değişikliği onaylamanızı ister `--force` azd, geriye dönük uyumsuz bir değişiklik için onay ister. | onayı atlar. `--force` İletiyi okuyun, ardından değişiklik amaçladığınız değişiklikse |
| `endpoint show` parametresini iletin. | hâlâ sorunlu sürümü listeliyor `azure.yaml` Kural, azd'nin okuduğu | dosyasına kaydedilmedi. |
| Ajan klasöründe olduğunuzu ve hizmet adının eşleştiğini kontrol edin, ardından yeniden güncelleyin. | İstekler hâlâ sorunlu sürümden yanıtlanıyor | Çağıran taraf o sürüme sabitlenmiş bir oturum kullanıyor. |
| `azd ai agent show` Yeni bir oturum başlatın veya boşta kalma zaman aşımını bekleyin. | başarısız oluyor `azd deploy` azd ortamına | yazan değerleri okur ve bu ortamda henüz hiç değer yoktur. `azd ai agent endpoint show`kullanın |
| . Yeni bir ortamda çalışır. | İşlem hattı sürümü geri yüklemedi | Hata, yükseltmeden önce oluştu; dolayısıyla üretim hiç taşınmadı. |

## Yapılacak bir şey yok. Emin olmak için uç noktayı kontrol edin.

- [Ayrıca bkz./Ders 13: Ajanları CI](README.md)
- [CD ile gönderme](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Barındırılan ajanları yönetme; Azure Developer CLI ile barındırılan ajanları üretime yükseltme](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->