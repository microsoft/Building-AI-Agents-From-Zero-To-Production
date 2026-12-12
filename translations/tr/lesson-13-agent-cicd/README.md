# Ders 13&#58; CI/CD ile ajanları dağıtma/CD

4&#46; ve 5&#46; derslerde Geliştirici Oryantasyonu ajanını elle dağıttınız; bunu `azd deploy`&#46; ile yaptınız&#46; İlk sürüm için bu işe yarar&#46; Ancak onuncu sürümde işe yaramaz&#58; kimse hangi sürümün yayında olduğunu hatırlamaz, kontrolleri yeniden çalıştırmaz ve kötü bir istem değişikliği, kimse okumadan kullanıcılara ulaşır&#46;

Bu derste aynı ajan için bir işlem hattı kuracaksınız&#46; Her çekme isteği değerlendirilir&#46; Her birleştirme derlenir, test edilir, hazırlık ortamına dağıtılır, duman testinden geçirilir ve yalnızca bir kişi onayladıktan sonra üretime alınır&#46; Kopyalamaya hazır iki GitHub Actions iş akışı, dizüstü bilgisayarınızda yeniden oynatabileceğiniz bir duman testi dosyası, küçük bir değerlendirme ve geri alma yönergesi elde edersiniz&#46;

> **Durum:** 10 Aralık 2026&#39;da kontrol edildi&#46; `azd ai eval` command (extension `azure.ai.evaluations` 1.0.0-beta.2) ve `microsoft/ai-agent-evals` GitHub Action **Beta**, Learn CI/CD rehberinin bazı bölümleri barındırılan ajanlar için **(önizleme)**. Komutlar ve çıktılar değişebilir&#46; Learn sayfaları [Kaynaklar](#sources).

> **Doğrulananlar:** içindeki çevrimdışı testler `tests/test_agent_cicd.py` ve `actionlint` iki iş akışı şablonunu da kontrol eder&#46; İş akışlarının çalıştırdığı komutlar, azd 1&#46;40&#46;2 ve `azure.ai.agents` 1.3.1. **ile geçici bir Microsoft Foundry projesinde elle yeniden oynatıldı&#46; GitHub tarafından barındırılan hiçbir iş akışı çalıştırılmadı ve `azd pipeline config` çalıştırılmadı.** Tam liste şurada&#58; [Doğrulananlar](#what-is-validated).

## Öğrenme hedefleri

Bu dersin sonunda şunları yapabileceksiniz&#58;

- Bir ajanı sunmanın, sıradan bir uygulamayı sunmaktan nasıl farklı olduğunu açıklamak&#46;
- Parolasız GitHub&#45;Azure oturum açma işlemini (OIDC)kurmak ve tam olarak neyin `azd pipeline config` oluşturduğunu bilmek&#46;
- Çekme isteklerini, `azd ai eval`.
- ile değerlendirme geçiş oranına göre denetlemek&#46;
- Test edilmemiş bir sürüme trafik göndermeden, onay arkasında hazırlık ortamına dağıtmak, duman testi yapmak ve üretime almak&#46;
- Uç noktayı bilinen, iyi bir sürüme yönlendirerek geri almak&#46;

## İşlem hattını düşük maliyetli, çatal depolardan gelen çekme istekleri için güvenli ve tedarik zinciri saldırılarına karşı güçlendirilmiş tutmak&#46;

| Ön koşullar | Gerekenler |
| --- | --- |
| Neden | En az bir kez dağıtılmış, 4&#46; dersteki barındırılan ajan `lesson-4-agentdeployment/hosted-agent`. |
| [İşlem hattı](../lesson-3-agent-evals/README.md) (3&#46; Ders) | değerlendirmelerini |
| kullanır&#46; Denetim kapısı, jüri puanlı değerlendiriciler fikrini yeniden kullanır&#46; | Yönetici erişiminizin olduğu, ortamlar tanımlı bir GitHub deposu |
| Ortamlar onayları ve aşama başına değişkenleri barındırır&#46; GitHub Free planında ortamlar yalnızca herkese açık depolar için kullanılabilir&#46; (`azd`) Azure Developer CLI | 1&#46;40&#46;2 veya üzeri |
| Şablonlar 1&#46;40&#46;2 sürümünü sabitler&#46; `azure.ai.agents` extension (1.3.1) | Şunu kullanarak yükleyin&#58; `azd extension install azure.ai.agents --version 1.3.1`. |
| agent `azure.ai.evaluations` extension (**Beta**, 1.0.0-beta.2) | Şunu kullanarak yükleyin&#58; `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`&#46; `microsoft.foundry` extension paketi bunu içermez; bu nedenle ayrıca yükleyin&#46; |
| Python 3.13 | 4&#46; dersteki ajanın testleri CI&#39;da 3&#46;13 ile çalışır&#46; |
| GitHub CLI (`gh`) | Değişkenleri ayarlar ve eylem sabitlemelerini doğrular&#46; |
| `jq` ve `yq` (isteğe bağlı) | İş akışı adımlarını makinenizde yeniden oynatın&#46; Şablonlar, GitHub tarafından barındırılan çalıştırıcılarda önceden bulunan kopyaları kullanır&#46; |
| Microsoft Entra uygulama kaydı oluşturma ve Foundry projesine roller atama izni | OIDC için işlem hattının bir kimliğe ihtiyacı vardır&#46; Bunu yapamıyorsanız bir yöneticiden yardım isteyin&#46; |

Şablonlar model dağıtım adını `MODEL_DEPLOYMENT` değişkeninden okur; kursta sohbet için `gpt-5.1` ve değerlendirme jürisi için kullanılır&#46; Modeller, yayımlanmış bir takvime göre kullanım dışı bırakılır; bu nedenle aylarca çalışacak bir işlem hattı için dağıtım seçmeden önce [model kullanım dışı bırakma takvimini](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) kontrol edin&#46;

## Ajan dağıtımı ile uygulama dağıtımı arasındaki fark

Bir ajan işlem hattı da diğerleriyle aynı aşamalara sahiptir&#58; derleme, test, dağıtım, yayına alma&#46; Değişen, her aşamanın neyi garanti edebildiğidir&#46;

| Dikkate alınan konu | Sıradan uygulama işlem hattı | Ajan işlem hattı |
| --- | --- | --- |
| Başarılı bir testin anlamı | Aynı girdi, aynı çıktı&#46; Eşitliği doğrularsınız&#46; | Aynı istem her seferinde farklı biçimde ifade edilir&#46; **Duman testi örnekleri** ajanın çalıştığını ve kapsam içinde olduğunu kanıtlamak için gevşek, büyük/küçük harfe duyarsız alt dizeleri doğrular&#46; Bir **değerlendirme** kaliteyi puanlar&#58; bir jüri modeli veri kümesindeki yanıtları değerlendirir ve denetim kapısı, &#34;hepsi yeşil&#34; değil, geçiş oranıdır&#46; |
| Bir işleme olmadan değişenler | Neredeyse hiçbir şey&#58; bağımlılıklar kilitlenmiştir&#46; | Model dağıtım (sürümleri kullanım dışı kalır, kota değişir), araç uç noktaları ve vektör deposu içerikleri değişir&#46; Aynı işleme ertesi hafta farklı davranabilir; bu nedenle kontrolleri bir takvime göre de çalıştırın ([12&#46; Ders](../lesson-12-production-monitoring/README.md)). |
| Dağıtım ve yayına alma | Dağıtım, yayına almayla aynıdır&#46; | `azd deploy` yeni ve değişmez bir ajan **sürümü**. oluşturur&#46; Belirli bir sürümü sabitlemediğiniz sürece ajanın uç noktası en yeni sürümü sunar&#46; Yayına alma bir yönlendirme değişikliğidir; bu nedenle önce üretim sürümünü sabitleyin&#46; |
| Geri alma | Eski derlemeyi yeniden dağıtın&#46; | Uç noktayı daha eski bir sürüme yönlendirin&#46; Sürümler siz silene kadar kalır ve sürüm numaraları asla yeniden kullanılmaz&#46; |
| Kimlikler | Tek bir dağıtım kimliği&#46; | İşlem hattı kimliği dağıtım yapar&#46; Her ajanın kendi kimliği, çalışma zamanında modelleri ve araçları çağırır&#46; Her birine yalnızca ihtiyaç duyduğu rolleri verin&#46; |
| Ortamlar | Genellikle birkaç yuvaya sahip tek bir uygulama&#46; | Learn, ortam başına bir Foundry projesi önerir&#46; |
| Bir test çalıştırmasının maliyeti | CPU dakikaları&#46; | Model belirteçleri de kullanılır&#46; Bu derste beş satırlı bir değerlendirme yaklaşık 10&#45;12 bin jüri belirteci kullandı ve yeniden oynatmada yaklaşık bir dakika sürdü&#46; |

## Bu derste neler var

| Yol | İçerik |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Şuna gönderme `main`&#58; derle ve test et, hazırlık ortamına dağıt, duman testi yap, ardından onaydan sonra üretime al&#46; |
| `workflows/evaluate-agent.yml` | Çekme isteği denetim kapısı&#58; herkes için çevrimdışı kontroller, aynı depodaki çekme istekleri için canlı değerlendirme&#46; |
| `smoke-cases.json` | Kursta kullanılan duman testi iş akışının biçiminde, yeniden oynatılabilir beş duman testi örneği&#46; |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Değerlendirme tanımı ve beş satırlı veri kümesi&#46; |
| `evals/evidence.jq` | Ajan yanıtlarının çalıştırma dışına çıkmaması için izin verilenler listesinden kanıt yapıtı oluşturur&#46; |
| `rollback.md` | Geri alma yönergesi&#46; |

İş akışları `.github/workflows/`klasöründedir, ([bu nedenle kurs deposunda asla çalışmazlar&#46; Kullanmak için kendi deponuza kopyalayın](#step-5-copy-and-adapt-the-templates)).

## 5&#46; adım

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Denetim kapısı | Nerede | İşlem hattını durdurma koşulu |
| --- | --- | --- |
| Birim testleri | `build-test`, `offline-checks` | Herhangi bir ajan testi başarısız olur veya ajanın hiç testi yoktur&#46; |
| `azd ai agent doctor --local-only` | `build-test` | Proje tanımı ya da paketleme dosyaları bozuktur&#46; Azure&#39;da oturum açılmaz&#46; |
| Duman testi örnekleri | `deploy-staging`, `promote-production` | Dağıtılmış bir sürüm yanıt vermez veya rolünün dışına çıkar&#46; |
| Değerlendirme geçiş oranı | `live-eval` | Satırların yüzde 80&#39;inden azı geçer&#46; |
| Ortam onayı | `evaluation`, `production` | Gerekli bir gözden geçiren onay vermemiştir&#46; |
| Sunulan sürüm denetimi | `promote-production` | Uç nokta, az önce yayına aldığınız sürümü sunmuyordur&#46; |

## 1&#46; Adım&#58; Kontrolleri makinenizde çalıştırın

işinin `build-test` çalıştırdıklarını çalıştırın; böylece kırmızı bir işlem hattı sizi şaşırtmaz&#46;

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

Ardından çevrimdışı proje denetimini çalıştırın&#46; Oturum açma gerekmez&#58; yer tutucu değerler Foundry projesinin yerini tutar&#46;

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Komut, en az bir kontrol geçtiğinde ve hiçbir kontrol başarısız olmadığında 0; herhangi bir kontrol başarısız olduğunda 1; tüm kontroller atlandığında ise 2 koduyla çıkar&#46; `azd env new` yeni ortamı varsayılan ortam yapar; bu nedenle işleminiz bittiğinde `.azure/offline` klasörünü silin ve `azd env select <your-environment>` çalıştırarak kendi ortamınıza geri dönün&#46;

## 2&#46; Adım&#58; Duman testi örneklerini yeniden oynatın

`smoke-cases.json` kursun duman testi iş akışının kullandığı dosyayla aynı biçimdedir&#46; Her örnek, ajanın Responses uç noktasına bir istem gönderir ve yanıtı denetler&#58;

| Doğrulama | Anlamı |
| --- | --- |
| `status` | HTTP durum kodu eşleşmelidir&#46; |
| `contains_any` | Kelimelerden en az biri görünmelidir&#46; |
| `contains_all` | Tüm kelimeler görünmelidir&#46; |
| `contains_none` | Kelimelerin hiçbiri görünmemelidir&#46; |

Eşleştirme büyük/küçük harf duyarsızdır; bu nedenle ajanın yanıtı farklı biçimde ifade etmesine tolerans gösterir&#46; `save_response_id_as` ve `use_previous_response_id` iki turu zincirler; `threading-turn-2` ajanın söylediklerinizi hatırladığını böyle doğrular&#46;

Duman testi örneklerini az sayıda ve düşük maliyetli tutun&#46; Bunlar ajanın çalıştığını ve kapsam içinde olduğunu kanıtlar&#46; Değerlendirme kaliteyi yargılar&#46;

İşlem hattı bu örnekleri `JFolberth/ai-smoketest` eylemiyle çalıştırır&#46; Aynı çalıştırıcı betiğini aynı işleme sabitleyerek dizüstü bilgisayarınızdan da çalıştırabilirsiniz&#46; Önce ajanı dağıtın ve oluşturduğu sürümü okuyun&#58;

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

PowerShell `show` çıktısı kimlikleri içerir; bu nedenle yalnızca ihtiyacınız olan alanları okuyun&#58; `name`, `version` ve `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

yerine `--agent-version 1` bildirilen sürümü `show` kullanın&#46; Uç noktanın sunduğu sürümü test etmek için bu bayrağı eklemeyin&#46; Şunu `FOUNDRY_PROJECT_ENDPOINT` olarak ayarlayın&#58; `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`&#46; İşiniz bittiğinde `smoke-tests.py` öğesini silin&#46; Bu, indirilmiş bir kopyadır; dersin parçası değildir&#46;

## 3&#46; Adım&#58; GitHub&#39;ın Azure&#39;da gizli bilgi olmadan oturum açmasını sağlayın

OpenID Connect (OIDC) bir iş akışının kısa ömürlü bir GitHub belirtecini Azure belirteciyle değiştirmesini sağlar&#46; Parola saklamazsınız&#46; Azure, **federe kimlik bilgisine** güvenir&#46; Bu kimlik bilgisi, bu depodan ve bu konuyla gelen belirteçlerin bu uygulama olarak hareket edebileceğini belirtir&#46; `azure/login` eylemi bu değişimi gerçekleştirir&#46; `azd config set auth.useAzCliAuth true` ardından azd&#39;nin bu Azure CLI oturumunu yeniden kullanmasını sağlar&#46;

Kimliği oluşturmanın iki yolu vardır&#58;

| | `azd pipeline config` | Elle (portal veya `az`) |
| --- | --- | --- |
| Emek | Tek bir etkileşimli komut&#46; | Daha fazla adım&#46; |
| Roller | Varsayılan olarak Contributor ve User Access Administrator rollerini verir&#46; `--principal-role` rolleri değiştirir&#46; | Learn&#39;in belirttiği rolleri siz verirsiniz&#58; **Foundry User** ve **Contributor** Foundry projesinde&#46; |
| Federe kimlik bilgileri | Yalnızca dal ve çekme isteği konuları&#46; | Ortamlar dahil kullandığınız her konu için bir tane&#46; |
| Değişkenler | Depo değişkenlerini yazar&#46; | Bunları siz yazarsınız&#46; |
| Uygun olduğu yer | Korumalı alan aboneliğinde öğrenme&#46; | Paylaşılan ve üretim abonelikleri&#46; |

### komutu `azd pipeline config` ne

`azd pipeline config` yaparsa yapsın etkileşimlidir&#46; azd, CI&#39;da istemsiz modu kendi başına açsa bile `--no-prompt`ile çalıştırılamaz&#46; Kiracınızı değiştirdiğinden, bu ders **komutu** çalıştırmadı&#46; Aşağıdaki açıklama komut yardımından ve azd 1&#46;40&#46;2 kaynak kodundan alınmıştır&#46;

```bash
azd pipeline config
```

Komut şunları yapar&#58;

1. Bir Microsoft Entra uygulama kaydı ve hizmet sorumlusu (`--principal-id`, `--principal-name`)oluşturur veya mevcut olanı yeniden kullanır&#46;
2. Rolleri atar&#46; Varsayılan olarak aboneliğinize Contributor ve User Access Administrator rollerini atar; bunlar bir dağıtım işlem hattının ihtiyaç duyduğundan çok daha fazlasıdır&#46;
3. Yayımcı değeri `https://token.actions.githubusercontent.com` ve hedef kitlesi `api://AzureADTokenExchange`olan federe kimlik bilgileri ekler&#46; Konular `repo:<owner>/<repo>:pull_request`, geçerli dalınız ve `main`.
4. Depo **değişkenlerini**, gizli bilgiler değil, ayarlar&#58; `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` ve `AZURE_CLIENT_ID`&#46; Bu kimlikler kimlik bilgisi değildir&#46; Gizli bilgiler yalnızca `pipeline.secrets` konumundan gelir&#46; `azure.yaml`.
5. Başlangıç amaçlı bir `.github/workflows/azure-dev.yml` ekler `id-token: write`deponuzda hiç yoksa&#46; Bu sabitlenmemiştir ve en üst düzeyde bir belirteç içerir; bu nedenle bunun yerine bu dersin şablonlarını kullanın&#46;

Bu **ise** GitHub ortamları için federasyon kimlik bilgileri oluşturmaz. Daha eski bir azd sürümü kullandıysanız ve Bicep veya Terraform parametreleriniz tırnak, ters eğik çizgi ya da yeni satır içeriyorsa, bu değerlerin saklanma biçimi sürümde değiştiği için azd 1.40.2'ye yükselttikten sonra komutu yeniden çalıştırın (sürüm notlarına [Kaynaklar](#sources)).

Kullanmayın `--auth-type client-credentials` bu işlem hattı için. Uzun ömürlü bir gizli anahtar oluşturur; OIDC'nin önlediği şey tam da budur.

### Ortam kimlik bilgilerini ekleme

Şunu bildiren bir iş `environment:` OIDC konusunu alır `repo:<owner>/<repo>:environment:<name>`. Şablonlardaki üç ortamın her biri için ayrı bir federasyon kimlik bilgisi gerekir:

| İş | Ortam | Konu |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Bunu şu adla kaydedin `credential-production.json`, ardından diğer ikisi için kendi ad ve konularını kullanarak tekrarlayın. Bu adım ders için çalıştırılmadı:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

Ardından kimliğe Learn'in kod dağıtımı için listelediği rolleri verin: **Foundry Kullanıcısı** ve **Katkıda Bulunan**, hedef Foundry projesinde. Atamayı aboneliğe değil, projeye kapsamlandırın. Kapsayıcı dağıtımları için ek Azure Container Registry rolleri gerekir. Üretim için ayrı bir Foundry projesi, mümkünse ayrı bir kimlik kullanın.

## 4. Adım: Ortamları ve değişkenleri oluşturma

Ortamları şu bölümde oluşturun: **Ayarlar** > **Ortamlar**:

| Ortam | Kullanıldığı yer | Koruma |
| --- | --- | --- |
| `evaluation` | Çekme isteğinin canlı değerlendirmesi | Gerekli inceleyiciler. Aynı depodaki bir çekme isteği iş akışı dosyasını değiştirebilir; bu nedenle incelenmemiş kodun Azure'a erişmesini engelleyen kontrol bu onaydır. |
| `staging` | Hazırlama ortamına dağıt | Dağıtım dalları: `main` yalnızca. |
| `production` | Üretime yükselt | Gerekli inceleyiciler (en fazla altı), **Kendi kendini incelemeyi engelle**, dağıtım dalları: `main` yalnızca. |

Bir işin `environment:` hangi ortamın değişkenlerini ve gizli anahtarlarını okuyacağını belirler; ortam gizli anahtarları ise yalnızca onayları geçildikten sonra işe ulaşır. Şablonların Foundry değerlerini her ortamdan okumasının nedeni budur. Bunun tek istisnası `AGENT_EVAL_ENABLED`: `live-eval` işinin `if:` ortamı henüz bilinmeden değerlendirilir; bu nedenle bu anahtar bir **depo** değişkeni olmalıdır.

Bu değişkenleri şuraya ekleyin: **her** ortam ve o ortama ait değerleri kullanın. Şunu kullanın: `gh variable set` veya ayarlar sayfasını:

| Ad | Değer |
| --- | --- |
| `AZURE_CLIENT_ID` | Uygulama kaydının uygulama (istemci) kimliği. |
| `AZURE_TENANT_ID` | Entra kiracı kimliğiniz. |
| `AZURE_SUBSCRIPTION_ID` | Foundry projesinin bulunduğu abonelik. |
| `AZURE_LOCATION` | Projenin bölgesi; örneğin `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Projenin Azure kaynak kimliği, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | bu projedeki model dağıtımının adı; örneğin `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 aracısının aradığı vektör deposu. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Ardından canlı değerlendirmeyi etkinleştirin. Bu depo değişkenini ayarlayana kadar kapalıdır:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Gizli anahtarlar mı, değişkenler mi?

| Değer | Şu şekilde saklayın | Nedeni |
| --- | --- | --- |
| İstemci, kiracı ve abonelik kimlikleri | Değişken (veya kuruluşunuz tercih ederse ortam gizli anahtarı) | Bunlar kimliği tanımlar. Kimlik bilgisi değildir: kimlerin oturum açabileceğini federasyon kimlik bilgisinin konusu belirler. Şablonlar şunu okur: `secrets.X || vars.X`, dolayısıyla ikisi de kullanılabilir. |
| Foundry uç noktası, proje kimliği, model adı | Değişken | Yapılandırma. |
| Parolalar, anahtarlar, istemci gizli anahtarları | Hiçbir yerde. | OIDC bunları ortadan kaldırır. Bir tane eklerseniz ortam gizli anahtarı olarak saklayın ve asla yazdırmayın. |

## 5. Adım: Şablonları kopyalama ve uyarlama

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

İtmeden önce bunları değiştirin:

| Konum | Değiştirilecekler |
| --- | --- |
| `env:` her dosyanın en üstünde | `AGENT_DIR`, `SERVICE` (içindeki hizmet adı `azure.yaml`), `SMOKE_CASES`, sabitlenmiş sürümler. |
| `paths:` filtreler | Filtreler şunu okuyamaz: `env`, bu nedenle sabit yolları da değiştirin. |
| `PASS_RATE`, `MAX_ROWS` | şuradaki eşik ve veri kümesi boyutu sınırı: `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` ve kendi veri kümeniz. |

Şablonlardaki her eylem, sondaki yorumda sürümü belirtilerek tam bir commit SHA'sine sabitlenmiştir. Her sabitlemeyi kendiniz doğrulayın. Komut, etiketin işaret ettiği commit'i yazdırır:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Şunun için `actions/checkout` şurada `v7.0.1` şunu yazdırır: `3d3c42e5aac5ba805825da76410c181273ba90b1`, şablonlardaki değer.

## Dağıtım iş akışının çalışma biçimi

`deploy-hosted-agent.yml` aracıyı, duman testlerini veya iş akışını değiştiren bir gönderimde `main` ve isteğe bağlı olarak çalışır. Üst düzey `permissions` boştur. Her iş yalnızca ihtiyaç duyduğu izinleri ister ve yalnızca iki dağıtım işi `id-token: write`.

### Derleme ve test

`build-test` Azure erişimine sahip değildir. Aracının bağımlılıklarını yükler, birim testlerini çalıştırır (ve hiç test yoksa başarısız olur; çünkü testsiz bir işlem hattı hiçbir şeyi denetlemez); ardından doğrular `smoke-cases.json` ile `jq`, sonrasında çalıştırır `azd ai agent doctor --local-only` yer tutucu değerlerle.

### Hazırlama ortamına dağıt

`deploy-staging` şurada çalışır: `staging` ortamında, her seferinde bir tane (`cancel-in-progress: false`, böylece yeni bir çalıştırma dağıtımı yarıda kesmek yerine bekler). OIDC ile oturum açar, ardından:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` yeni bir çalıştırıcıda çalışır; bu nedenle iş akışı aracının ihtiyaç duyduğu tüm değerleri ayarlar: kiracı, proje uç noktası ve kimliği, model dağıtımı ve vektör deposu. İş akışı, `azure.yaml` çıktısını şu dizindeki bir dosyaya yazar: `show` ve yalnızca sürümü ve durumu yazdırır. Durumun şu olması gerekir: `$RUNNER_TEMP` . Ardından duman testleri tam olarak bu sürüme karşı çalıştırılır. `active`Dağıtımdan önce iş akışı,

aracının içinde listelendiğinden emin olur `azure.yaml` . azd paketler `.agentignore`hariç tutmadığınız sürece kodla birlikte `azure.yaml` üretim işi ise çalıştırıcının çalışma alanında düzenler. Hariç tutma olmazsa yönlendirme değişikliği paketi değiştirir ve yeni bir sürüm oluşturur. `azure.yaml` Üretime yükselt

### bir inceleyicinin onayını bekler. İnceleyici gönderimden saatler sonra onay verebilir; bu nedenle iş bir korumayla başlar: eğer

`promote-production` bu çalıştırmanın derlediğinden daha yeni bir commit içeriyorsa durur. Bunun yerine daha yeni çalıştırmayı onaylayın. Ardından: `main` Üretimde şu anda sunulan sürümü bulur

1. **Yeni bir çalıştırıcıda aracı için azd durumu bulunmaz; bu nedenle iş, uç noktanın sunduğu sürümü Foundry REST API'sine sorar. 404 yanıtı bunun ilk sürüm olduğu anlamına gelir..** Üretimi bu sürüme sabitler
2. **Bir sürüm seçicisi belirtilmediği sürece uç nokta en yeni sürümü izler ve.** seçiciyi şurada uygular: `azd deploy` . Bu nedenle iş, geçerli sürüm için yüzde 100'lük bir kuralı şuraya yazar: `azure.yaml`, ardından çalıştırır `azure.yaml`ve sonucu şununla denetler: `azd ai agent endpoint update "$SERVICE" --force --no-prompt` . Yeni sürüm oluşturulmaz. `azd ai agent endpoint show "$SERVICE" -o json`Adayı dağıt
3. **yeni sürümü oluşturur. Üretim hâlâ sabitlenen sürümü sunar..** `azd deploy --no-prompt` Adayı duman testinden geçir
4. **sürümü sabitlenmiş bir oturum üzerinden. Sabitlenmiş oturum, işlem kaynağı çalıştığı sürece aday sürümde kalır. Boşta kalma zaman aşımından sonra** varsayılan olarak 15 dakika (uç noktanın sürümüyle devam eder.) Yükselt
5. **Aday için yüzde 100'lük bir kural yazın ve yeniden çalıştırın.** . `endpoint update` Doğrula
6. **Oturum kullanılmadan yapılan yeni bir isteğin, yükseltilen sürümden yanıt alması gerekir. Yanıt sürümü şu alanda bildirir:.** İstemcilerin gördüğü biçimde yeniden duman testi yap `agent_reference.version`.
7. **sürüm belirtmeden.**, Başarısızlıkta geri al
8. **Yükseltme sonrasındaki herhangi bir adım başarısız olursa iş önceki sürümü yeniden sabitler. Adayı asla silmez. Bkz..** rollback.md [.](rollback.md).

Üç ayrıntı önemlidir ve bu ders için yapılan tekrarların her birinde bunlar gözlemlendi:

- Seçici sabit bir değerdir. azd, `${VAR}` içindeki `agentEndpoint`değerini genişletmez; bu nedenle iş, çalıştırıcının çalışma alanındaki dosyayı düzenler. Değişiklik hiçbir zaman commit edilmez.
- Seçici, yüzde 100'lük tek bir kuralı kabul eder. İki kurallı bölünme HTTP 400 hatasıyla reddedildi; bu nedenle şablonlar tüm trafiği tek bir sürüme yönlendirir.
- İlk sürüm için bir kapı uygulanamaz. Sabitlenecek bir sürüm yoktur ve varsayılan seçici en yeni sürümü sunar. Onay ve hazırlama duman testi yine de koruma sağlar.

## 6. Adım: Çekme isteklerini değerlendirmeyle denetleme

`evaluate-agent.yml` iki işi vardır.

**`offline-checks`** çatal depolardan gelenler de dâhil her çekme isteği için çalışır. Aracının testlerini çalıştırır, duman testlerini doğrular, değerlendirme tanımında bir aracı hedefi ve en az bir değerlendirici bulunduğunu denetler ve veri kümesi boşsa, `query`olmayan bir satır içeriyorsa veya `MAX_ROWS` satırdan fazlasına sahipse başarısız olur. Hiç token harcamaz.

**`live-eval`** yalnızca şu koşulların tümü karşılandığında çalışır: depo değişkeni `AGENT_EVAL_ENABLED` değeri `true`olduğunda, çekme isteği aynı depodan geldiğinde, taslak olmadığında ve yazar Dependabot olmadığında. Çatal depolardan ve Dependabot'tan gelen çekme istekleri gizli anahtarları ve OIDC token'ını almaz; dolayısıyla bu işe asla ulaşmazlar. İş:

1. Çekme isteğinin kodunu geçici bir **aracı olarak dağıtır; adı** olur. Bunun için çalıştırıcının kopyasındaki hizmete yeni bir ad verir `<agent>-pr<number>-<run id>`. Her çekme isteği kendi kodunu test eder ve gerçek aracıya hiçbir zaman dokunmaz. `azure.yaml`Geçici aracıyı duman testinden geçirir. Beş düşük maliyetli istek, değerlendirme hakem token'ları harcamadan önce dağıtımın çalıştığını doğrular.
2. Değerlendirmeyi çalıştırmaya özgü benzersiz bir adla kaydeder, başlatır ve bekler:
3. Bir

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. kanıt **yapıtı oluşturur;** ile `evals/evidence.jq`, işe bir özet tablosu yazar ve eşik başarısız olduğunda denetimi başarısız kılar.
5. Başarısızlık veya iptal durumunda bile her zaman değerlendirmeyi ve geçici aracıyı siler:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Geçme oranının çalışma biçimi

`--fail-on "pass-rate=0.8"` geçen satırları toplam satır sayısına böler. Başarısız, hata veren ve atlanan satırların tümü çalıştırmanın aleyhine sayılır; dolayısıyla bozuk bir satır, yanlış bir yanıt kadar maliyetlidir.

Şuradaki tanım `evals/azure.eval.yaml` yerleşik `builtin.relevance` değerlendiricisini kullanır; bu değerlendirici her yanıtı 1 ile 5 arasında puanlar. Puanı değerlendiricinin eşiğine ulaşan bir satır geçer; siz ayarlamazsanız bu eşik 3'tür `initializationParameters.threshold`. Tekrar, değerlendirici başına belirlenen bir eşiğin dikkate alındığını doğruladı. Hakem modeli şuradan gelir: `MODEL_DEPLOYMENT`, bu nedenle çalıştırma için başka bir dağıtım gerekmez.

Tekrarda iki ayrıntı zaman kaybettirdi:

- **Yanıtı şuna eşleyin: `{{sample.output_text}}`.** Varsayılan eşleme şunu gönderir: `sample.output_items`, bu da aracının barındırılan MCP aracını çağırdığı satırlarda hata verir. Hata veren satırlar geçme oranını düşürür.
- **İlk çalıştırmada kimlik yerine değerlendirme adını kullanın.** `azd ai eval run start` şunu gerektirir: `--eval <name>` ve `--path`. Yeni bir çalıştırıcının `create` her zaman yeni bir değerlendirme grubu oluşturur; bu nedenle her çalıştırmanın kendine ait bir adı vardır ve grup silinir.

### Çıkış kodları

Learn, komutun hem kalite eşiği aşımında hem de operasyonel hatada 1 ile çıktığını belirtir. Tekrarda, `azure.ai.evaluations` ile azd 1.40.2 **2** kalite eşiği aşımında **1** ve operasyonel hatada çıkış kodunu verdi. İş akışı sıfırdan farklı herhangi bir çıkış kodunu başarısızlık sayar; dolayısıyla bu ayrımın ne olduğuna bağlı değildir. Kendi betikleriniz de aynı şekilde davranmalıdır.

### Kanıtların içeriği

Ham dışa aktarma, aracının tüm yanıtlarını, bir rapor bağlantısını ve kullanıcı adını içerir; bu nedenle iş akışı bunu hiçbir zaman yüklemez. `evals/evidence.jq` yalnızca izin verilenler listesindekileri kopyalar: geçit ayarlarını, çalıştırma durumunu ve sayıları, belirteç kullanımını ve her satır için sorguyu, aracı sürümünü, değerlendiriciyi, puanı, eşiği, etiketi ve 300 karakterle sınırlandırılmış değerlendirici gerekçesini. Gerekçe yanıttan birkaç sözcüğü alıntılayabilir; bu nedenle yapıtı hassas kabul edin. 14 gün saklanır. Ham dosyalar temizleme adımında silinir.

### Geçidi kendiniz çalıştırın

CI'ya güvenmeden önce geçidi dağıtılmış aracınız üzerinde çalıştırın. `evals/azure.eval.yaml` hedefleri `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

Alın `<run-id>` çıktısından `run start` Geçidin çıkış kodunu şuraya iletin: `--arg gate_exit`. `export.json` tam yanıtları ve bir rapor bağlantısını içerir; bu nedenle git tarafından yok sayılır. İşiniz bitince silin. PowerShell'de şunu değiştirin: `"$FOUNDRY_PROJECT_ENDPOINT"` şununla `$env:FOUNDRY_PROJECT_ENDPOINT` ve şunu kullanın: `cd lesson-13-agent-cicd\evals`.

### Alternatifler (Beta)

Learn ayrıca şunu da açıklar: `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)aracı kimliklerini argüman olarak alır `name:version`Bu **Beta**, değişebilen bir etikettir ve bu derste çalıştırılmamıştır. Benimserseniz buradaki diğer tüm eylemlerde olduğu gibi incelenmiş bir commit'e sabitleyin.

### Evals API hakkında bir not

OpenAI Python SDK, OpenAI platformunun Evals API'sinin kullanımdan kaldırıldığını ve 30 Kasım 2026'da kapatılacağını belirten bir bildirim yazdırıyor. Bu ders için değerlendirme çalıştırmaları 10 Aralık 2026'da hâlâ başarıyla tamamlandı ve o gün kontrol edilen `azd ai eval` ve GitHub Action için Learn sayfalarında kullanımdan kaldırılma durumundan söz edilmiyor. Bu derste `azd ai eval`Learn'in işlem hatları için belgelediği yol kullanılıyor. Üzerinde çalışmaya başlamadan önce [Kaynaklar](#sources) bölümündeki Learn sayfalarını yeniden okuyun ve değişiklik olup olmadığını takip edin.

## Dal koruması

Şunu koruyun: `main` bölümünde **Settings** > **Branches** (veya bir kural kümesi):

- Birleştirmeden önce çekme isteği açılmasını zorunlu tutun ve Code Owners onayını gerekli kılın. Şunun için bir `CODEOWNERS` girdisi ekleyin: `.github/workflows/` böylece iş akışı değişikliklerinin işlem hattından sorumlu kişilerce incelenmesi gerekir.
- Durum denetimlerini zorunlu tutun: **Çevrimdışı denetimler** ve **Çekme isteğinin aracısını değerlendirin**.
- Birleştirmeden önce dalların güncel olmasını zorunlu tutun.
- Zorla gönderimleri ve silmeleri engelleyin.

Şu durumda olan zorunlu bir iş: **atlandı** şeklinde raporlanır `Success` ve birleştirmeyi engellemez. Çataldan gelen çekme istekleri, taslak çekme istekleri ve ayarlanmamış bir `AGENT_EVAL_ENABLED` canlı geçitten bu şekilde geçer. Çatal katkıları için değişikliği inceleyin, ardından dalı kendi deponuza gönderin; böylece çekme isteği aynı depodan gelir ve geçit çalışır. Eksik bir `AGENT_EVAL_ENABLED` geçit devre dışı bırakılmış demektir; başarılı olduğu anlamına gelmez.

## Maliyet denetimi

| Yöntem | Şablonların kullanımı |
| --- | --- |
| Yol filtreleri | Her iki iş akışı da yalnızca aracı, değerlendirme, duman testleri veya iş akışı dosyası değiştiğinde çalışır. |
| Eşzamanlılık | Değerlendirme, aynı çekme isteğine ait eski bir çalıştırmayı iptal eder. Dağıtım işleri ise sıraya alınır; böylece dağıtım hiçbir zaman yarıda kesilmez. |
| Atlama kuralları | Taslak çekme istekleri, çataldan gelen çekme istekleri ve Dependabot çekme istekleri canlı işi hiçbir zaman başlatmaz. |
| Bir anahtar | Canlı iş şu ana kadar kapalı kalır: `AGENT_EVAL_ENABLED` oluncaya dek `true`. |
| Satır sınırı | `MAX_ROWS` (25) herhangi bir belirteç harcanmadan önce çevrimdışı işi başarısız kılar. |
| Küçük veri kümeleri | Beş satırlı bir değerlendirmede yaklaşık 10-12 bin değerlendirici belirteci kullanıldı ve işlem 50-75 saniye sürdü. |

Değerlendirici çağrıları dağıtımın dakikadaki belirteç kotasına dahildir; bu nedenle aynı anda değerlendirme yapan iki çekme isteği küçük bir dağıtımda HTTP 429 hatası alabilir. Böyle bir durumda CI için ayrı bir dağıtım kullanın. Bir çalıştırıcı temizleme adımından önce kapanırsa geçici aracı ve değerlendirme geride kalır. Artıkları ara sıra temizleyin: aracılar şu adla, değerlendirmeler ise şu adla adlandırılır: `<agent>-pr<number>-<run id>`; değerlendirmeler `pr<number>-<run id>-<attempt>`. Bir değerlendirmeyi silmek, okuduğu veri kümesini silmez: bu dersin komutları yeniden çalıştırıldıktan sonra adı `eval-data-<timestamp>` ile eşleşen `evals/dataset.jsonl` veri kümeleri projede kalmıştı; bunları da temizleyin (bkz. [Temizleme](#clean-up)). Çekme isteği geçitlerini zamanlanmış biçimde yeniden çalıştırmayın. Üretimin sürekli değerlendirilmesi [Ders 12](../lesson-12-production-monitoring/README.md).

## Geri alma

`rollback.md` çalıştırma kılavuzudur. Kısaca: geri alma, yeniden dağıtım değil bir yönlendirme değişikliğidir. Uç noktayı şu komutla son iyi sürüme sabitleyin: `azd ai agent endpoint update`ardından hangi sürümün yanıt verdiğini doğrulayın. Kötü sürümü aceleyle silmeyin. Learn, silmenin geri alma olmadığını açıkça belirtiyor.

## İşlem hattını sağlamlaştırın

| Uygulama | Neden |
| --- | --- |
| Her eylemi, sürümü sondaki yorumda belirtilen tam bir commit SHA'sine sabitleyin | Etiketler değişebilir. Ele geçirilmiş bir etiket, işlem hattınızda sizin izinlerinizle çalışır. |
| Dependabot'un sabitlemeleri güncellemesine izin verin | Aşağıdaki kod parçasına bakın. SHA'yı ve yorumu birlikte günceller. |
| Depoda, eylemler için tam uzunluktaki commit SHA'lerini zorunlu kılan politikayı etkinleştirin | Böylece platform, incelemeye güvenmek yerine sabitlenmemiş bir eylemi reddeder. |
| `permissions: {}` en üstte, ardından her işte | Bir iş, istemediği hiçbir şeyi almaz. `id-token: write` yalnızca Azure'da oturum açan işlerde görünür. |
| `persist-credentials: false` checkout sırasında | İşin belirteci, checkout yapılan depoda bırakılmaz. |
| Asla şunu kullanmayın: `pull_request_target` çekme isteğindeki kodla birlikte | Gizli dizilerle çalışır. Bu şablonlar şunu kullanır: `pull_request`. |
| Şunu asla koymayın: `${{ github.event.* }}` metnini şunun içine: `run:` | Güvenilmeyen başlıklar ve dal adları kabuk koduna dönüşebilir. Bunları şu yolla iletin: `env:`. |
| Şunu yazdırmayın: `azd env get-values` veya ham `azd ai agent show` çıktıyı | Bunlar kimlikleri ve uç noktaları içerir. İhtiyacınız olan iki alanı yazdırın. |
| Kimlikleri şu adımlardan uzak tutun: `env:` gizleyemediğiniz bloklar | GitHub, bir adımın değerlerini günlüğünün en üstünde yazdırır; bu nedenle şablonlar çalıştırma kimliklerini şu konumdaki dosyalardan iletir: `env:` değerlerini günlüğünün en üstünde yazdırır; bu nedenle şablonlar çalıştırma kimliklerini şu konumdaki dosyalardan iletir: `$RUNNER_TEMP`. |
| Şuradaki değişiklikleri inceleyin: `.github/workflows/` Code Owners aracılığıyla | Aynı depodan gelen bir çekme isteği, Azure erişimi alan iş akışını düzenleyebilir. Ortamın onayı ikinci denetimdir. `evaluation` ortamının onayı ikinci denetimdir. |

Dependabot iş akışlarını yalnızca şurada okur: `.github/workflows/`; bu nedenle önce şablonları kopyalayın. Bunu şu adla kaydedin: `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Sorun giderme

| Belirti | Neden | Çözüm |
| --- | --- | --- |
| `azure/login` şu hatayla başarısız oluyor: `AADSTS70021`, eşleşen federe kimlik kaydı yok | İşin OIDC konusu için federe kimlik bilgisi yok. Şunu kullanan işler: `environment:` ortam konusu kullanır ve `azd pipeline config` bunları oluşturmaz. | Şunun için kimlik bilgisi ekleyin: `repo:<owner>/<repo>:environment:<name>` ([3. adım](#add-the-environment-credentials)). |
| `azure/login` kimlik belirteci alamıyor | İşte şu izin yok: `id-token: write`. | İzni yalnızca o işe ekleyin. |
| `azd deploy` veya `azd ai agent delete` yetkilendirme hatasıyla başarısız oluyor (genellikle HTTP 403) | Kimlikte projede Foundry User veya Contributor rolü yok. | Her iki rolü de proje kapsamına atayın. |
| `azd ai agent show` yeni bir azd ortamında başarısız oluyor | `show` şunun yazdığı değerleri okuyor: `azd deploy` azd ortamına yazar; yeni bir çalıştırıcıda ise bu değerler henüz yoktur. | Çalıştırın: `show` şunun ardından: `azd deploy` aynı işte. `azd ai agent endpoint show` yeni ortamda çalışır. |
| `azd ai agent doctor` (olmadan `--local-only`) şurada başarısız oluyor: **Barındırılan aracılar etkin** | Aracı henüz bu projeye dağıtılmadı. | Çalıştırın: `azd deploy`. İşlem hattı yalnızca şunu kullanır: `--local-only` dağıtımdan önce. |
| "Daha yeni bir commit geldiyse durdur" | Daha eski bir çalıştırmayı onayladınız veya yeniden çalıştırdınız. | En yeni çalıştırmayı onaylayın. Geri alma, yeniden çalıştırma değil yeniden sabitlemedir ([rollback.md](rollback.md)). |
| Duman testi şu hatayla başarısız oluyor: `contains_any` | Gerçek bir gerileme olabilir veya ifade değişmiş olabilir. | İş günlüğündeki yanıtı okuyun, aynı durumu dizüstü bilgisayarınızdan çalıştırın ([2. adım](#step-2-replay-the-smoke-cases)); ardından yönergeleri düzeltin veya kabul edilen ifadeleri genişletin. |
| Değerlendirmede şu sayıda `errored` satır var | Varsayılan yanıt eşlemesi, araç çağrısı içeren satırlarda hata veriyor. | Şunu eşleyin: `response` şuna `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` başarısız oluyor | İlk çalıştırmada değerlendirme adı ve şu gerekir: `--path`. | İş akışının yaptığı gibi adı iletin. |
| Geçit adımı 2 çıkış koduyla sonlanıyor | Kalite eşiği aşıldı (bkz. [Çıkış kodları](#exit-codes)). | İş özeti tablosunu okuyun, ardından aracıyı veya eşiği düzeltin. |
| `azd ai eval` uzantı durumunun okunamadığına dair uyarı veriyor | `delete` azd projesinin dışında çalıştırıldı. Uyarı zararsızdır. | Yok sayın. Değerlendirmenin silindiğini doğrulayın. |
| Değerlendirme HTTP 429 hatası alıyor | Değerlendirici dağıtımının kotası tükenmiştir. | Bekleyip yeniden çalıştırın, kotayı artırın veya CI için ayrı bir dağıtım kullanın. |
| "Test yok/test_*.py" hatası | Aracının birim testleri yok. | Test ekleyin. Test içermeyen bir işlem hattı hiçbir şeyi denetlemez. |
| Şu adla artakalan aracılar: `<agent>-pr<number>-<run id>` | Temizleme adımı çalışmadı. | Bunları Foundry portalından silin. |

## Temizleme

Alıştırma için gerçek bir işlem hattı oluşturduysanız, oluşturduklarınızı kaldırın:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

İlk komut, şunun sildiği aracıyı siler: `dev-onboarding` şu konumundaki hizmet: `azure.yaml` tüm sürümleriyle birlikte açıklar. Komutu aracı klasöründe çalıştırın: azd, hizmet adını şurada arar: `azure.yaml`; bu nedenle hizmet adından farklı bir aracı adı reddedilir. Tek bir sürümü silmek için şunu ekleyin: `--version <number>` bir sürümü silmek için. `azd ai eval delete` değerlendirmeyi ve çalıştırmalarını kaldırır, ancak okuduğu veri kümesini kaldırmaz. Adı `eval-data-<timestamp>` satırları sizinle eşleşen `evals/dataset.jsonl` veri kümeleri projede kalır; bu nedenle onları da listeleyip silin. Veri kümesi komutları ayrı Beta `azure.ai.dataset` uzantısından gelir ve [Ders 9](../lesson-9-agent-optimizer/README.md#clean-up) bu uzantının nasıl yükleneceğini, komutları ve bir veri kümesini önekine göre silmeden önce satırlarını kontrol etmenin neden önemli olduğunu açıklar. Ardından şu konumdaki ortamları silin: **Settings** > **Environments** ve `AGENT_EVAL_ENABLED` değişkenini silin; kopyalanan iş akışlarını da kaldırın. Uygulama kaydını silmek, federe kimlik bilgilerini de kaldırır.

## Doğrulananlar

10 Aralık 2026'da azd 1.40.2, `azure.ai.agents` 1.3.1 ve `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Canlı çalıştırma** geçici bir Microsoft Foundry projesinde, iş akışlarının çalıştırdığı komutları geliştirici kimliğiyle elle çalıştırarak:

- Ders 4'ün benimsenmesi `azure.yaml` şunu kullanarak geçici bir klasöre: `azd ai agent init --template`ardından `azd deploy --no-prompt`.
- Beş duman testi (5 testten 5'i geçti), hem şuradaki çalıştırıcı betiğiyle [2. Adım](#step-2-replay-the-smoke-cases) hem de şuradaki düz istek olarak [`rollback.md`](rollback.md), bash ve PowerShell'de.
- Uç noktayı bir sürüme sabitleme, yeni bir sürüm dağıtma, sürümü yükseltme, sunulan sürümü şunun üzerinden denetleme: `agent_reference.version`, geri alma ve `azd ai agent delete --version`.
- Şu `.agentignore` değişikliği: Ders 4'ün kendi `.agentignore`, `azd package` kodu paketine şunu koyar: `azure.yaml` hariç tutulduğunda, sürüm seçicisini değiştirmek ve `azure.yaml` yeniden çalıştırmak `azd deploy --no-prompt` yeni bir sürüm oluşturmadı.
- Değerlendirme geçidi: `create`, `run start`, `run show --wait --fail-on`, `run output export`ve `delete`, kanıt filtresi, değerlendirici başına eşik ve çıkış kodları dahil.
- Her çekme isteği için geçici aracı akışı ve temizleme.
- `azd ai agent doctor --local-only` (7 başarılı, 0 başarısız, 8 atlandı).

**Çevrimdışı denetlendi:** `tests/test_agent_cicd.py` her iki iş akışını ayrıştırır ve sabitlemeleri, izinleri, tetikleyicileri, duman testlerini, değerlendirme dosyalarını, kanıt filtresini ve bu README'deki komutları ve bayrakları denetler. `actionlint` ShellCheck 1.7.12, her iki şablon için de herhangi bir sorun bildirmedi.

**Çalıştırılmadı:**

- GitHub tarafından barındırılan bir iş akışı çalıştırması; bu nedenle ortam onayları, bir çalıştırıcıdan OIDC ile oturum açma, bir iş onay beklerken eşzamanlılık davranışı ve yapıt yükleme test edilmedi.
- `azd pipeline config` ve `az ad app federated-credential create`. Açıklamaları yardım metninden ve azd kaynak kodundan alınmıştır.
- Eylem. `microsoft/ai-agent-evals` Eylemi.
- Azure rollerinin asgari kümesi. Yeniden oynatma için bir geliştirici kimliği kullanıldı.
- Bir aracının silinmesinin Entra aracı kimliğini de silip silmediği.
- Aşamalandırma ve üretim için ayrı projeler. Yeniden oynatma için her iki aşamada da tek bir proje kullanıldı.

## Kaynaklar

- [CI'yi ayarlama/Azure Developer CLI ile barındırılan aracılar için CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (önizleme)
- [CI'yi ayarlama/barındırılan bir aracı için CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action'da değerlendirme çalıştırma](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (önizleme)
- [azd CLI ile aracı değerlendirmelerini çalıştırma](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (önizleme)
- [Microsoft Foundry değerlendirmeleri uzantısına genel bakış](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI ile barındırılan aracıları üretime alma](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Barındırılan aracıları yönetme](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry'de aracı geliştirme yaşam döngüsü](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service'te barındırılan aracılar](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Model kullanım dışı bırakma takvimi](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect kullanarak GitHub Actions'tan Azure'da kimlik doğrulama](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI/CD için Azure Developer CLI desteğini keşfetme/CD işlem hatları](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 sürüm notları](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect ile güvenliği güçlendirme hakkında](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Dağıtım ortamlarını yönetme](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Güvenli kullanım başvuru kaynağı](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot ile eylemlerinizi güncel tutma](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [İş yürütmesini denetlemek için koşulları kullanma](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) ve [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Sonraki adımlar

- Sürümden sonra aracıyı izleyin: [Ders 12: üretim izleme](../lesson-12-production-monitoring/README.md).
- Bir sonraki sürümden önce izlerinden yararlanarak aracıyı geliştirin: [Ders 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Aracınızda zamanlanmış işleri çalıştırın: [Ders 10: rutinler](../lesson-10-routines/README.md).
- Aracıya bellek ve beceriler kazandırın: [Ders 14: bellek ve beceriler](../lesson-14-memory-and-skills/README.md).
- Dağıtımı yeniden gözden geçirin: [Ders 4](../lesson-4-agentdeployment/README.md) ve [Ders 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->