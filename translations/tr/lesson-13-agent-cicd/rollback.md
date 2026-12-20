# Barındırılan aracıyı geri alma

Barındırılan bir aracının sürümü değiştirilemez ve sürüm numaraları asla yeniden kullanılmaz. Bu nedenle geri alma bir **yönlendirme değişikliğidir:**: aracının uç noktasını sorunsuz çalışan son sürüme yönlendirir. Hiçbir şey yeniden derlenmez veya dağıtılmaz ve hatalı sürüm tanılama için kullanılabilir durumda kalır.

> **Durum:** 10 Aralık 2026'da azd 1.40.2 ve `azure.ai.agents` 1.3.1 uzantısıyla denetlendi. Barındırılan aracı CI/CD için Learn yönergelerinin bazı bölümleri **(önizleme)**, olarak işaretlidir; bu nedenle komutlar ve çıktılar değişebilir. Bu çalışma kılavuzu [Ders 13'ün](README.md).

## Başlamadan önce

Üç şeye ihtiyacınız var:

- Aracının **adı** ((hizmetin `name` ad alanı `azure.yaml`) ve **hizmet adı** ((altındaki anahtar `services:`). Derste her ikisi de `dev-onboarding` için aynıdır. `azd ai agent` Komutlar hizmet adını kullanır. azd, şu hatayla durur: `no azure.ai.agent service named '<agent-name>' found in azure.yaml` aracı adı hizmet adından farklı olduğunda. Aşağıdaki istek URL'leri aracı adını kullanır.
- Hatalı çalıştırmanın iş özeti, **sorunsuz çalışan son sürüm numarasını**. şu şekilde listeler: `Previous version`. Bu bilgiyi Foundry portalında da okuyabilirsiniz.
- Düzelttiğiniz aşama için oluşturulmuş `azd env new` veya `azd env select <environment>`ile seçilmiş azd ortamı ve proje için oturum açmış kimlik bilgileri.

## 1. Uç noktayı sorunsuz çalışan sürüme sabitleyin

Sürüm seçicisi başka bir değer belirtmediği sürece uç nokta en yeni sürümü sunar. Hizmet için seçici ekleyin `azure.yaml`. Gerçek bir sürüm numarası, tek bir kural ve trafiğin yüzde 100'ünü kullanın. azd, bu blok içindeki `${VAR}` başvuruları genişletmez.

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

İş hattının **Önceki sürümü geri yükle** adımı da yükseltme sonrasındaki bir adım başarısız olduğunda aynı işlemi otomatik olarak yapar ve bir uyarı bildirir. Bu adım yalnızca önceki sürümü geri yükler. Aday sürümü asla silmez.

## 2. Uç noktanın ne sunduğunu denetleyin

Seçiciyi yeniden okuyun. Çıktıda, sorunsuz çalışan sürüm için yüzde 100 oranında tek bir kural görünmelidir:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Ardından gerçek bir istekle doğrulayın. Oturum içermeyen bir **istek** gönderin; çünkü bir sürüme sabitlenmiş oturum, işlem gücü çalıştığı sürece o sürümde kalır. Yanıt, isteği karşılayan sürümü şu alanda belirtir: `agent_reference.version`:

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

Son olarak, duman testlerini iş hattının yaptığı gibi yeniden oynatın: ([Dersin 2. adımı](README.md#step-2-replay-the-smoke-cases)). Sürüm belirtmedikleri için istemcilerinizin kullandığı yönlendirmeyi test ederler.

## 3. Hatalı sürümde kimlerin kaldığını anlayın

- **Yeni istekler** uç noktayı izler; bu nedenle güncelleme başarılı olur olmaz sorunsuz çalışan sürüme ulaşırlar.
- **Bir sürüme sabitlenmiş oturumlar** o sürümde çalışmaya devam eder. Boşta kalma zaman aşımından (varsayılan olarak 15 dakika) sonra böyle bir oturum uç noktanın sürümünde devam eder.

## 4. Sorunu kalıcı olarak düzeltin

Yeniden sabitleme geçici bir çözümdür. Nedeni öğrendiğinizde düzeltmeyi iş hattı üzerinden gönderin:

1. Değişikliği geri alın veya düzeltmeyi `main`üzerinde yapın. İş hattı daha sonra **yeni bir** sürüm dağıtır, üretimi o anda canlı olan sürüme sabitler, aday sürümde duman testleri yapar ve onaydan sonra sürümü yükseltir.
2. Daha eski bir işleme ait iş akışı çalıştırmasını yeniden başlatmayın. İlk adımı, `main` daha yeni bir işleme sahipse bilerek durur; bu nedenle eski bir çalıştırma daha yeni bir sürümün üzerine asla yazamaz.
3. Sürüm numarasını ve nedenini sürüm kaydına yazın (çekme isteğine veya bir soruna). Elle yeniden sabitleme git'te saklanmaz; çünkü iş hattı `azure.yaml` yalnızca çalıştırıcının kopyasında düzenleme yapar.

## Hatalı bir sürümü yalnızca temizlik amacıyla silin

Bir sürümü silmek geri alma değildir; çünkü bu işlem uç noktanın sunduğu sürümü değiştirmez. Uç nokta güvenli bir şekilde sabitlendikten ve sürüme artık ihtiyaç kalmadıktan sonra yalnızca o sürümü silin:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Şu seçenek olmadan `--version`, komut aracının tamamını ve tüm sürümlerini siler. `--force` etkin oturumları sonlandırır ve `--no-prompt`.

## Yönlendirme değişmediğinde

| Belirti | Olası neden | Yapılacak işlem |
| --- | --- | --- |
| `endpoint update` değişikliği onaylamanızı ister | azd, geriye dönük uyumsuz bir değişiklik için onay ister. `--force` onay istemini atlar. | Mesajı okuyun, ardından değişiklik istediğiniz değişiklikse `--force` seçeneğini iletin. |
| `endpoint show` hatalı sürümü hâlâ listeliyor | Kural, azd'nin okuduğu `azure.yaml` dosyaya kaydedilmedi. | Aracı klasöründe olduğunuzu ve hizmet adının eşleştiğini kontrol edin, ardından yeniden güncelleyin. |
| İstekler hâlâ hatalı sürümden geliyor | Çağıran taraf, o sürüme sabitlenmiş bir oturum kullanıyor. | Yeni bir oturum başlatın veya boşta kalma zaman aşımını bekleyin. |
| `azd ai agent show` başarısız oluyor | azd ortamına yazmak için `azd deploy` değerlerini okur ve bu ortamda henüz bu değerler yoktur. | komutunu kullanın `azd ai agent endpoint show`. Yeni oluşturulmuş bir ortamda çalışır. |
| İş hattı sürümü geri yüklemedi | Başarısızlık yükseltme öncesinde gerçekleşti; bu nedenle üretim hiçbir zaman taşınmadı. | Yapılacak bir şey yok. Emin olmak için uç noktayı denetleyin. |

## Ayrıca bkz.

- [Ders 13: Aracı CI/CD ile dağıtma](README.md)
- [Barındırılan aracıları yönetme](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Azure Developer CLI ile barındırılan aracıları üretime yükseltme](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->