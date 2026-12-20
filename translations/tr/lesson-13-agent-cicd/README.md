# Ders 13&#58; Aracı CI//CD ile yayımlama

4&#46; ve 5&#46; Derslerde Geliştirici Oryantasyonu aracısını elle dağıttınız; `azd deploy`&#46; Bu, ilk sürüm için işe yarar&#46; Onuncu sürümde işe yaramaz&#58; hangi sürümün yayında olduğunu kimse hatırlamaz, kontrolleri kimse yeniden çalıştırmaz ve hatalı bir istem değişikliği, kimse okumadan kullanıcılara ulaşır&#46;

Bu derste aynı aracının çevresine bir işlem hattı kuracaksınız&#46; Her çekme isteği değerlendirilir&#46; Her birleştirme derlenir, test edilir, hazırlama ortamına dağıtılır, duman testinden geçirilir ve yalnızca biri onayladıktan sonra üretime alınır&#46; Kopyalamaya hazır iki GitHub Actions iş akışı, dizüstü bilgisayarınızda yeniden çalıştırabileceğiniz bir duman testi dosyası, küçük bir değerlendirme ve geri alma yönergesi edinirsiniz&#46;

> **Durum:** 10 Aralık 2026&#39;da kontrol edildi&#46; `azd ai eval` komutu (uzantısının `azure.ai.evaluations` 1.0.0-beta.2) ve `microsoft/ai-agent-evals` GitHub Action&#39;ı **Beta**, ve barındırılan aracılara yönelik Learn CI/CD kılavuzunun bazı bölümleri **(önizleme)**. Komutlar ve çıktılar değişebilir&#46; Learn sayfaları şurada listelenmiştir&#58; [Kaynaklar](#sources).

> **Doğrulananlar:** içindeki çevrimdışı testler `tests/test_agent_cicd.py` ve `actionlint` her iki iş akışı şablonunu da kontrol ediyor&#46; İş akışlarının çalıştırdığı komutlar, azd 1&#46;40&#46;2 ve `azure.ai.agents` 1.3.1. **ile geçici bir Microsoft Foundry projesine karşı elle yeniden oynatıldı&#46; GitHub tarafından barındırılan bir iş akışı çalıştırılmadı ve `azd pipeline config` çalıştırılmadı.** Listenin tamamı şurada&#58; [Doğrulananlar](#what-is-validated).

## Öğrenme hedefleri

Bu dersin sonunda şunları yapabileceksiniz&#58;

- Bir aracıyı teslim etmenin sıradan bir uygulamayı teslim etmekten nasıl farklı olduğunu açıklamak&#46;
- Parolasız GitHub&#45;Azure oturum açma işlemini (OIDC)kurmak ve tam olarak neyin `azd pipeline config` oluşturduğunu bilmek&#46;
- Çekme isteklerini, değerlendirme geçiş oranına göre `azd ai eval`.
- ile denetlemek&#46;
- Test edilmemiş bir sürüme trafik göndermeden, hazırlama ortamına dağıtmak, duman testi yapmak ve onay arkasında üretime almak&#46;
- Uç noktayı bilinen iyi bir sürüme yönlendirerek geri almak&#46;

## İşlem hattını düşük maliyetli tutmak, çatallardan gelen çekme istekleri için güvenli hale getirmek ve tedarik zinciri saldırılarına karşı güçlendirmek&#46;

| Önkoşullar | Gerekenler |
| --- | --- |
| Neden | En az bir kez dağıtılmış, 4&#46; Dersteki barındırılan aracı `lesson-4-agentdeployment/hosted-agent`. |
| [3&#46; Ders](../lesson-3-agent-evals/README.md) (değerlendirmeleri) | İşlem hattı dağıtım yapar |
| Denetleyebildiğiniz, ortamları yapılandırılmış bir GitHub deposu | Ortamlar, onayları ve her aşamaya ait değişkenleri tutar&#46; GitHub Ücretsiz planında ortamlar yalnızca herkese açık depolarda kullanılabilir&#46; |
| Azure Developer CLI (`azd`) 1&#46;40&#46;2 veya üzeri | Şablonlar 1&#46;40&#46;2 sürümünü sabitler&#46; |
| Azure Developer CLI `azure.ai.agents` uzantısı (1.3.1) | Şununla yükleyin&#58; `azd extension install azure.ai.agents --version 1.3.1`. |
| Learn CI `azure.ai.evaluations` uzantısı (**Beta**, 1.0.0-beta.2) | Şununla yükleyin&#58; `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`&#46; CI `microsoft.foundry` uzantı paketi bunu içermez, bu nedenle ayrıca yükleyin&#46; |
| Python 3.13 | 4&#46; Dersteki aracının testleri CI&#39;da 3&#46;13 sürümünde çalışır&#46; |
| GitHub CLI (`gh`) | Değişkenleri ayarlar ve Action sabitlemelerini doğrular&#46; |
| `jq` ve `yq` (isteğe bağlı) | İş akışı adımlarını makinenizde yeniden oynatın&#46; Şablonlar, GitHub tarafından barındırılan çalıştırıcılarda zaten bulunan kopyaları kullanır&#46; |
| Microsoft Entra uygulama kaydı oluşturma ve Foundry projesine roller atama izni | OIDC için işlem hattına bir kimlik gerekir&#46; Bunu yapamıyorsanız bir yöneticiden yardım isteyin&#46; |

Şablonlar, model dağıtım adını `MODEL_DEPLOYMENT` değişkeninden okur; kursta sohbet için `gpt-5.1` ve değerlendirme hakemi için kullanılır&#46; Modeller yayımlanmış bir takvime göre kullanımdan kaldırılır; bu nedenle aylarca çalışacak bir işlem hattı için dağıtım seçmeden önce [model kullanım ömrü sonu takvimini](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) kontrol edin&#46;

## Aracı teslimi ile uygulama teslimi arasındaki fark

Bir aracı işlem hattı da diğerleriyle aynı aşamalara sahiptir&#58; derleme, test, dağıtım, sürüm&#46; Değişen şey, her aşamanın neyi garanti edebildiğidir&#46;

| Dikkat edilen konu | Sıradan uygulama işlem hattı | Aracı işlem hattı |
| --- | --- | --- |
| Bir testin başarılı olmasının anlamı | Aynı girdi, aynı çıktı&#46; Eşitliği doğrularsınız&#46; | Aynı istem her seferinde farklı ifadeler üretir&#46; **Duman testleri** aracının çalışır ve kapsamı içinde olduğunu kanıtlamak için gevşek, büyük/küçük harfe duyarsız alt dizeleri doğrular&#46; Bir **değerlendirme** kaliteyi puanlar&#58; bir hakem modeli, bir veri kümesindeki yanıtları derecelendirir ve eşik &#34;hepsi yeşil&#34; değil, geçiş oranıdır&#46; |
| Bir işleme olmadan değişenler | Neredeyse hiçbir şey&#58; bağımlılıklar kilitlenmiştir&#46; | Model dağıtımlarının (sürümleri kullanımdan kalkar, kota değişir), araç uç noktaları ve vektör deposu içerikleri de değişir&#46; Aynı işleme gelecek hafta farklı davranabilir; bu nedenle kontrolleri bir takvime göre de çalıştırın ([12&#46; Ders](../lesson-12-production-monitoring/README.md)). |
| Dağıtım ile sürümün yayımlanması | Dağıtım, sürümün yayımlanmasıdır&#46; | `azd deploy` yeni ve değiştirilemez bir aracı **sürümü**. oluşturur&#46; Bir sürüme sabitlemediğiniz sürece aracının uç noktası en yeni sürümü sunar&#46; Sürüm yayımlama bir yönlendirme değişikliğidir; bu nedenle önce üretimi sabitleyin&#46; |
| Geri alma | Eski derlemeyi yeniden dağıtın&#46; | Uç noktayı daha eski bir sürüme yönlendirin&#46; Sürümler siz silene kadar kalır ve sürüm numaraları asla yeniden kullanılmaz&#46; |
| Kimlikler | Tek bir dağıtım kimliği&#46; | İşlem hattı kimliği dağıtım yapar&#46; Her aracının kendi kimliği, çalışma zamanında modelleri ve araçları çağırır&#46; Her birine yalnızca ihtiyaç duyduğu rolleri verin&#46; |
| Ortamlar | Genellikle birkaç yuvaya sahip tek bir uygulama&#46; | Learn, her ortam için ayrı bir Foundry projesi önerir&#46; |
| Bir test çalıştırmasının maliyeti | CPU dakikaları&#46; | Model belirteçleri de kullanılır&#46; Beş satırlı bir değerlendirme yaklaşık 10&#45;12 bin hakem belirteci kullandı ve bu dersin yeniden oynatımında yaklaşık bir dakika sürdü&#46; |

## Bu derste neler var

| Yol | İçerik |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Şuraya gönderme `main`&#58; derleme ve test, hazırlama ortamına dağıtım, duman testi ve ardından onayla üretime alma&#46; |
| `workflows/evaluate-agent.yml` | Çekme isteği denetimi&#58; herkes için çevrimdışı kontroller, aynı depodan gelen çekme istekleri için canlı değerlendirme&#46; |
| `smoke-cases.json` | Kursta kullanılan duman testi iş akışının biçiminde, yeniden oynatılabilir beş duman testi&#46; |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Değerlendirme tanımı ve beş satırlı veri kümesi&#46; |
| `evals/evidence.jq` | Aracı yanıtlarının çalıştırma dışına çıkmaması için izin verilenler listesinden kanıt yapıtı oluşturur&#46; |
| `rollback.md` | Geri alma yönergesi&#46; |

İş akışları `.github/workflows/`içinde değil, bu klasörde bulunur; bu nedenle kurs deposunda hiçbir zaman çalışmazlar&#46; Kullanmak için kendi deponuza kopyalayın ([5&#46; adım](#step-5-copy-and-adapt-the-templates)).

## İşlem hattına genel bakış

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Denetim | Konum | Şu durumda işlem hattını durdurur&#58; |
| --- | --- | --- |
| Birim testleri | `build-test`, `offline-checks` | Herhangi bir aracı testi başarısız olursa veya aracının hiç testi yoksa&#46; |
| `azd ai agent doctor --local-only` | `build-test` | Proje tanımı ya da paketleme dosyaları bozuksa&#46; Azure oturumu açılmaz&#46; |
| Duman testleri | `deploy-staging`, `promote-production` | Dağıtılmış bir sürüm yanıt vermezse veya rolünün dışına çıkarsa&#46; |
| Değerlendirme geçiş oranı | `live-eval` | Satırların yüzde 80&#39;inden azı geçerse&#46; |
| Ortam onayı | `evaluation`, `production` | Gerekli bir inceleyen onay vermediyse&#46; |
| Sunulan sürüm kontrolü | `promote-production` | Uç nokta, az önce üretime aldığınız sürümü sunmuyorsa&#46; |

## 1&#46; Adım&#58; Kontrolleri makinenizde çalıştırın

işinin çalıştırdıklarını `build-test` çalıştırın; böylece başarısız bir işlem hattı sizi şaşırtmaz&#46;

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

Ardından çevrimdışı proje kontrolünü çalıştırın&#46; Oturum açmayı gerektirmez&#58; yer tutucu değerler Foundry projesinin yerini alır&#46;

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Komut, en az bir kontrol geçtiğinde ve hiçbiri başarısız olmadığında 0; herhangi bir kontrol başarısız olduğunda 1; tüm kontroller atlandığında 2 koduyla çıkar&#46; `azd env new` yeni ortamı varsayılan yapar; bu nedenle işiniz bittiğinde `.azure/offline` klasörünü silin ve `azd env select <your-environment>` kendi ortamınıza dönmek için çalıştırın&#46;

## 2&#46; Adım&#58; Duman testlerini yeniden oynatın

`smoke-cases.json` kursun duman testi iş akışında kullanılan dosyayla aynı biçimdedir&#46; Her test, aracının Responses uç noktasına bir istem gönderir ve yanıtı denetler&#58;

| Doğrulama | Anlamı |
| --- | --- |
| `status` | HTTP durum kodu eşleşmelidir&#46; |
| `contains_any` | Sözcüklerden en az biri görünmelidir&#46; |
| `contains_all` | Sözcüklerin tümü görünmelidir&#46; |
| `contains_none` | Sözcüklerin hiçbiri görünmemelidir&#46; |

Eşleştirme büyük/küçük harfi dikkate almaz; bu nedenle aracının yanıtı farklı biçimde ifade etmesine tolerans gösterir&#46; `save_response_id_as` ve `use_previous_response_id` iki turu zincirleyerek `threading-turn-2` aracının söylediklerinizi hatırlayıp hatırlamadığını denetler&#46;

Duman testlerini az sayıda ve düşük maliyetli tutun&#46; Bunlar aracının çalışır ve kapsamı içinde olduğunu kanıtlar&#46; Değerlendirme kaliteyi yargılar&#46;

İşlem hattı bu testleri `JFolberth/ai-smoketest` Action&#39;ı kullanarak çalıştırır&#46; Aynı çalıştırıcı betiğini, aynı işleme sabitleyerek dizüstü bilgisayarınızdan çalıştırabilirsiniz&#46; Önce aracıyı dağıtın ve oluşturduğu sürümü okuyun&#58;

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Komutun `show` çıktısı kimlikleri içerir; bu nedenle yalnızca ihtiyacınız olan alanları okuyun&#58; `name`, `version` ve `status`.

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

Yerine `--agent-version 1` bildirilen sürümü `show` kullanın&#46; Uç noktanın sunduğu sürümü test etmek için işareti eklemeyin&#46; Şunu ayarlayın&#58; `FOUNDRY_PROJECT_ENDPOINT` olarak `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`&#46; İşiniz bittiğinde `smoke-tests.py` öğesini silin&#46; Bu, indirilmiş bir kopyadır; dersin parçası değildir&#46;

## 3&#46; Adım&#58; GitHub&#39;ın Azure&#39;da gizli bilgi olmadan oturum açmasını sağlayın

OpenID Connect (OIDC) bir iş akışının kısa ömürlü bir GitHub belirtecini Azure belirteciyle değiştirmesini sağlar&#46; Parola saklamazsınız&#46; Azure, şunu belirten bir **federasyon kimliğine bilgisine** güvenir&#58; bu depodan, bu konuya sahip belirteçler bu uygulama gibi davranabilir&#46; `azure/login` Action&#39;ı bu değişimi gerçekleştirir&#46; `azd config set auth.useAzCliAuth true` ardından azd&#39;nin aynı Azure CLI oturumunu yeniden kullanmasını sağlar&#46;

Kimliği oluşturmanın iki yolu vardır&#58;

| | `azd pipeline config` | Elle (portal veya `az`) |
| --- | --- | --- |
| Çaba | Etkileşimli tek bir komut&#46; | Daha fazla adım&#46; |
| Roller | Varsayılan olarak Katkıda Bulunan ve Kullanıcı Erişimi Yöneticisi rollerini verir&#46; `--principal-role` rolleri değiştirir&#46; | Learn&#39;in listelediği rolleri siz verirsiniz&#58; **Foundry Kullanıcısı** ve **Katkıda Bulunan** rollerini Foundry projesinde&#46; |
| Federasyon kimlik bilgileri | Yalnızca dal ve çekme isteği konuları&#46; | Ortamlar da dahil olmak üzere kullandığınız her konu için bir tane&#46; |
| Değişkenler | Depo değişkenlerini yazar&#46; | Siz yazarsınız&#46; |
| Uygun olduğu yer | Korumalı alan aboneliğinde öğrenme&#46; | Paylaşılan ve üretim abonelikleri&#46; |

### Ne `azd pipeline config` yapar?

`azd pipeline config` etkileşimlidir&#46; CI&#39;da azd istem gerektirmeyen modu kendi başına etkinleştirse bile `--no-prompt`ile çalıştırılamaz&#46; Kiracınızı değiştirdiği için bu derste **çalıştırılmadı&#46;** Aşağıdaki açıklama, komut yardımından ve azd 1&#46;40&#46;2 kaynak kodundan alınmıştır&#46;

```bash
azd pipeline config
```

Komut&#58;

1. Microsoft Entra uygulama kaydı ve hizmet sorumlusu oluşturur veya yeniden kullanır (`--principal-id`, `--principal-name`)&#46;
2. Buna roller atar&#46; Varsayılan olarak aboneliğinizde Katkıda Bulunan ve Kullanıcı Erişimi Yöneticisi rolleri verilir; bu, bir dağıtım işlem hattının ihtiyaç duyduğundan çok daha fazlasıdır&#46;
3. veren federasyon kimlik bilgileri ekler `https://token.actions.githubusercontent.com` ve hedef kitleyi `api://AzureADTokenExchange`olarak ayarlar&#46; Konular şunlardır&#58; `repo:<owner>/<repo>:pull_request`, geçerli dalınız ve `main`.
4. depo **değişkenlerini ayarlar**, gizli bilgiler değil&#58; `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` ve `AZURE_CLIENT_ID`&#46; Bu kimlikler kimlik bilgisi değildir&#46; Gizli bilgiler yalnızca `pipeline.secrets` içinden gelir `azure.yaml`.
5. bir başlangıç `.github/workflows/azure-dev.yml` öğesi ekler `id-token: write`deponuzda hiçbiri yoksa&#46; Bu öğe sabitlenmemiştir ve en üst düzeyde bir «run» içerir; bu nedenle bunun yerine bu dersin şablonlarını kullanın&#46;

Bu **oluşturmaz** GitHub ortamları için federasyon kimlik bilgileri. Daha eski bir azd kullandıysanız ve Bicep veya Terraform parametreleriniz tırnak işaretleri, ters eğik çizgiler ya da yeni satırlar içeriyorsa, bu değerlerin saklanma biçimi sürümde değiştiği için azd 1.40.2'ye yükselttikten sonra komutu yeniden çalıştırın (sürüm notlarına bakın: [Kaynaklar](#sources)).

Kullanmayın `--auth-type client-credentials` bu işlem hattı için. Uzun ömürlü bir gizli anahtar oluşturur; OIDC'nin önlediği şey de tam olarak budur.

### Ortam kimlik bilgilerini ekleme

Şunu bildiren bir iş `environment:` OIDC konu değerini alır `repo:<owner>/<repo>:environment:<name>`. Şablonlardaki üç ortamın her biri için ayrı bir federasyon kimlik bilgisi gerekir:

| İş | Ortam | Konu |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Bunu şu adla kaydedin: `credential-production.json`, ardından diğer ikisi için kendi adlarını ve konu değerlerini kullanarak yineleyin. Bu adım ders için çalıştırılmadı:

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

Ardından kimliğe, kod dağıtımı için Learn'in listelediği rolleri verin: **Foundry User** ve **Contributor**, hedef Foundry projesinde. Atamayı aboneliğe değil projeye kapsamlandırın. Kapsayıcı dağıtımları, Azure Container Registry için ek roller gerektirir. Üretim için ayrı bir Foundry projesi, ideal olarak da ayrı bir kimlik kullanın.

## 4. Adım: Ortamları ve değişkenleri oluşturma

Ortamları şu bölümde oluşturun: **Ayarlar** > **Ortamlar**:

| Ortam | Kullanıldığı yer | Koruma |
| --- | --- | --- |
| `evaluation` | Çekme isteğinin canlı değerlendirmesi | Zorunlu inceleyiciler. Aynı depodaki bir çekme isteği iş akışı dosyasını düzenleyebilir; bu nedenle bu onay, incelenmemiş kodun Azure'a erişmesini önleyen denetimdir. |
| `staging` | Hazırlık ortamına dağıtma | Dağıtım dalları: `main` yalnızca. |
| `production` | Üretime yükseltme | Zorunlu inceleyiciler (en fazla altı), **Kendi kendini incelemeyi engelle**, dağıtım dalları: `main` yalnızca. |

Bir işin `environment:` hangi ortamın değişkenlerini ve gizli dizilerini okuyacağını belirler; ortam gizli dizileri de ancak onayları geçtikten sonra işe ulaşır. Bu nedenle şablonlar Foundry değerlerini her ortamdan okur. Tek istisna şudur: `AGENT_EVAL_ENABLED`: `live-eval` işinin `if:` ortamı henüz belirlenmeden değerlendirilir; bu nedenle bu anahtarın bir **depo** değişkeni olması gerekir.

Bu değişkenleri **her** ortama, o ortama ait değerlerle ekleyin. Şunu kullanın: `gh variable set` veya ayarlar sayfasını:

| Ad | Değer |
| --- | --- |
| `AZURE_CLIENT_ID` | Uygulama kaydının uygulama (istemci) kimliği. |
| `AZURE_TENANT_ID` | Entra kiracınızın kimliği. |
| `AZURE_SUBSCRIPTION_ID` | Foundry projesinin bulunduğu abonelik. |
| `AZURE_LOCATION` | Projenin bölgesi; örneğin `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Projenin Azure kaynak kimliği, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | O projedeki model dağıtımının adı; örneğin `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 aracısının aradığı vektör deposu. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Ardından canlı değerlendirmeyi etkinleştirin. Bu depo değişkenini ayarlayana kadar kapalıdır:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Gizli diziler mi, değişkenler mi?

| Değer | Şu şekilde saklayın: | Nedeni |
| --- | --- | --- |
| İstemci, kiracı ve abonelik kimlikleri | Değişken (veya kuruluşunuz tercih ediyorsa ortam gizli dizisi) | Kimliği tanımlarlar. Kimlik bilgileri değillerdir: Kimin oturum açabileceğini federasyon kimlik bilgisinin konu değeri belirler. Şablonlar şunu okur: `secrets.X || vars.X`; dolayısıyla ikisi de kullanılabilir. |
| Foundry uç noktası, proje kimliği, model adı | Değişken | Yapılandırma. |
| Parolalar, anahtarlar, istemci gizli dizileri | Hiçbir yerde. | OIDC bunları ortadan kaldırır. Bir tane eklerseniz ortam gizli dizisi olarak saklayın ve asla yazdırmayın. |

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

Göndermeden önce bunları değiştirin:

| Konum | Ne |
| --- | --- |
| `env:` her dosyanın başında | `AGENT_DIR`, `SERVICE` (şuradaki hizmet adı: `azure.yaml`), `SMOKE_CASES`, ve sabitlenmiş sürümler. |
| `paths:` filtreler | Filtreler şunu okuyamaz: `env`, bu nedenle sabit metin olarak belirtilen yolları da değiştirin. |
| `PASS_RATE`, `MAX_ROWS` | eşik değeri ve şuradaki veri kümesi boyutu sınırı: `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` ve kendi veri kümeniz. |

Şablonlardaki her eylem, sondaki bir yorumda sürümü belirtilerek tam bir commit SHA'sine sabitlenmiştir. Her sabitlemeyi kendiniz doğrulayın. Komut, etiketin işaret ettiği commit'i yazdırır:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Şunun için: `actions/checkout` şu konumda: `v7.0.1` şunu yazdırır: `3d3c42e5aac5ba805825da76410c181273ba90b1`, şablonlardaki değer.

## Dağıtım iş akışının çalışma biçimi

`deploy-hosted-agent.yml` şuna yapılan bir push'ta çalışır: `main` aracıyı, smoke test durumlarını veya iş akışını değiştiren ve isteğe bağlı çalıştırmalarda. Üst düzey `permissions` boş bırakılmıştır. Her iş yalnızca ihtiyaç duyduğu izinleri ister ve yalnızca iki dağıtım işi `id-token: write`.

### Derleme ve test

`build-test` Azure erişimi yoktur. Aracının bağımlılıklarını yükler, birim testlerini çalıştırır (ve hiç test yoksa başarısız olur; çünkü testsiz bir işlem hattı hiçbir şeyi denetleyemez)şunu doğrular: `smoke-cases.json` şununla: `jq`ardından şunu çalıştırır: `azd ai agent doctor --local-only` yer tutucu değerlerle.

### Hazırlık ortamına dağıtma

`deploy-staging` şu ortamda çalışır: `staging` aynı anda bir tane (`cancel-in-progress: false`, böylece daha yeni bir çalıştırma dağıtımı yarıda kesmek yerine bekler). OIDC ile oturum açar, ardından:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` yeni bir çalıştırıcıda çalışır; bu nedenle iş akışı aracının ihtiyaç duyduğu her değeri ayarlar: `azure.yaml` kiracı, proje uç noktası ve kimliği, model dağıtımı ve vektör deposu. İş akışı çıktıyı şu dizin altındaki bir dosyaya yazar: `show` ve yalnızca sürümü ve durumu yazdırır. Durum şu olmalıdır: `$RUNNER_TEMP` . Ardından smoke test durumları tam olarak bu sürüme karşı çalıştırılır. `active`Bu

dağıtım yapmadan önce iş akışı şundan emin olur: `azure.yaml` aracının içinde listelenmiştir: `.agentignore`. azd paketleri `azure.yaml` hariç tutmadığınız sürece kodla birlikte paketler ve üretim işi düzenler: `azure.yaml` çalıştırıcının çalışma alanında. Hariç tutma olmazsa yönlendirme değişikliği paketi değiştirir ve yeni bir sürüm oluşturur.

### Üretime yükseltme

`promote-production` bir inceleyicinin onayını bekler. İnceleyici push'tan saatler sonra onay verebilir; bu nedenle iş bir denetimle başlar: eğer `main` bu çalıştırmanın derlediğinden daha yeni bir commit içeriyorsa durur. Bunun yerine daha yeni çalıştırmayı onaylayın. Ardından:

1. **Üretimin şu anda sunduğu sürümü bulma.** Yeni bir çalıştırıcıda aracı için azd durumu bulunmadığından iş, uç noktanın hangi sürümü sunduğunu öğrenmek için Foundry REST API'sine başvurur. 404, bunun ilk sürüm olduğu anlamına gelir.
2. **Üretimi bu sürüme sabitleme.** Bir sürüm seçici başka bir şey belirtmediği sürece uç nokta en yeni sürümü izler ve `azd deploy` seçiciyi şurada uygular: `azure.yaml`. Bu nedenle iş, geçerli sürüm için yüzde 100'lük bir kuralı şuraya yazar: `azure.yaml`, ardından şunu çalıştırır: `azd ai agent endpoint update "$SERVICE" --force --no-prompt` ve sonucu şununla denetler: `azd ai agent endpoint show "$SERVICE" -o json`. Yeni sürüm oluşturulmaz.
3. **Adayı dağıtma.** `azd deploy --no-prompt` yeni sürümü oluşturur. Üretim, sabitlenmiş sürümü sunmaya devam eder.
4. **Adayı smoke test'ten geçirme** sürümü sabitlenmiş bir oturum üzerinden. Sabitlenmiş oturum, işlem gücü çalışırken aday sürümde kalır. Boşta kalma zaman aşımından sonra (varsayılan olarak 15 dakika) uç noktanın sürümüyle devam eder.
5. **Yükseltme.** Aday için yüzde 100'lük bir kural yazın ve şunu çalıştırın: `endpoint update` yeniden.
6. **Doğrulama.** Oturum içermeyen yeni bir istek, yükseltilen sürümden yanıt vermelidir. Yanıt sürümü şurada bildirir: `agent_reference.version`.
7. **İstemcilerin gördüğü biçimde yeniden smoke test yapma**, sürüm belirtmeden.
8. **Başarısızlıkta geri alma.** Yükseltme sonrasındaki herhangi bir adım başarısız olursa iş önceki sürümü yeniden sabitler. Aday sürümü hiçbir zaman silmez. Şuraya bakın: [rollback.md](rollback.md).

Üç ayrıntı önemlidir ve bu dersin yeniden oynatımında her biri gözlemlenmiştir:

- Seçici düz metindir. azd, şunun içindeki değeri genişletmez: `${VAR}` içinde `agentEndpoint`, bu nedenle iş dosyayı çalıştırıcının çalışma alanında düzenler. Düzenleme hiçbir zaman commit edilmez.
- Seçici, yüzde 100 oranında tek bir kuralı kabul eder. İki kurallı bir bölme HTTP 400 hatasıyla reddedildi; bu nedenle şablonlar tüm trafiği tek bir sürüme yönlendirir.
- İlk sürüm denetlenemez. Sabitlenecek bir şey yoktur ve varsayılan seçici en yeni sürümü sunar. Onay ve hazırlık ortamı smoke testi yine de sürümü korur.

## 6. Adım: Çekme isteklerini değerlendirmeyle denetleme

`evaluate-agent.yml` iki işten oluşur.

**`offline-checks`** çatallardan gelenler de dahil tüm çekme isteklerinde çalışır. Aracının testlerini çalıştırır, smoke test durumlarını doğrular, değerlendirme tanımında bir aracı hedefi ve en az bir değerlendirici bulunduğunu denetler ve veri kümesi boşsa, bir satırda `query`yoksa veya `MAX_ROWS` satırdan fazlası varsa başarısız olur. Hiç jeton harcamaz.

**`live-eval`** yalnızca şu koşulların tümü doğru olduğunda çalışır: depo değişkeni `AGENT_EVAL_ENABLED` şudur: `true`, çekme isteği aynı depodan gelmiştir, taslak değildir ve yazar Dependabot değildir. Çatallardan ve Dependabot'tan gelen çekme istekleri gizli dizilere ve OIDC belirtecine erişemez; bu nedenle bu işe hiçbir zaman ulaşamazlar. İş:

1. Çekme isteğinin kodunu bir **geçici aracı** şu adla `<agent>-pr<number>-<run id>`çalıştırıcının kopyasındaki hizmete yeni bir ad vererek dağıtır: `azure.yaml`. Her çekme isteği kendi kodunu sınar ve gerçek aracıya dokunmaz.
2. Geçici aracıda smoke testleri çalıştırır. Beş ucuz istek, değerlendirmenin hakem jetonları harcamasından önce dağıtımın çalıştığını kanıtlar.
3. Çalıştırmaya özgü bir adla değerlendirmeyi kaydeder, başlatır ve bekler:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Bir **kanıt** yapıtı oluşturur: `evals/evidence.jq`, işe bir özet tablosu yazar ve denetim başarısız olduğunda kontrolü başarısız kılar.
5. Başarısızlık veya iptal durumunda bile her zaman değerlendirmeyi ve geçici aracı temizler:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Geçme oranının çalışma biçimi

`--fail-on "pass-rate=0.8"` geçen satırların sayısını toplam satır sayısına böler. Başarısız, hata veren ve atlanan satırların tümü çalıştırmanın aleyhine sayılır; bu nedenle bozuk bir satır, bir yanlış yanıt kadar etki eder.

Şuradaki tanım: `evals/azure.eval.yaml` yerleşik `builtin.relevance` değerlendiricisini kullanır; bu değerlendirici her yanıtı 1 ile 5 arasında puanlar. Bir satır, puanı değerlendiricinin eşiğine ulaştığında geçer; aksi belirtilmezse bu eşik 3'tür: `initializationParameters.threshold`. Yeniden oynatım, değerlendirici başına eşik değerine uyulduğunu doğruladı. Hakem modeli şuradan gelir: `MODEL_DEPLOYMENT`, bu nedenle çalıştırma için başka bir dağıtım gerekmez.

Yeniden oynatımda iki ayrıntı zaman kaybettirdi:

- **Yanıtı şuna eşleyin: `{{sample.output_text}}`.** Varsayılan eşleme şunu gönderir: `sample.output_items`, bu da aracının barındırılan MCP aracını çağırdığı satırlarda hataya yol açar. Hata veren satırlar geçme oranının aleyhine sayılır.
- **İlk çalıştırmada kimliği değil, değerlendirme adını kullanın.** `azd ai eval run start` şunlara ihtiyaç duyar: `--eval <name>` ve `--path`. Yeni bir çalıştırıcının `create` her zaman yeni bir değerlendirme grubu oluşturur; bu nedenle her çalıştırma kendi adını alır ve grubu siler.

### Çıkış kodları

Learn, komutun kalite ihlali ve operasyonel başarısızlık durumlarında 1 ile çıktığını belirtir. Yeniden oynatımda azd 1.40.2 ve `azure.ai.evaluations` 1.0.0-beta.2 şu kodla çıktı: **2** kalite ihlali için ve **1** operasyonel hata için. İş akışı sıfır olmayan tüm çıkış kodlarını başarısızlık olarak ele alır; dolayısıyla bu farkı dikkate almaz. Kendi betikleriniz de aynı şekilde davranmalıdır.

### Kanıtların içeriği

Ham dışa aktarma, aracının tüm yanıtlarını, bir rapor bağlantısını ve kullanıcı adını içerir; bu nedenle iş akışı bunu hiçbir zaman yüklemez&#46; `evals/evidence.jq` yalnızca izin verilenler listesindeki öğeleri kopyalar&#58; geçit ayarlarını, çalıştırma durumunu ve sayıları, belirteç kullanımını ve her satır için sorguyu, aracı sürümünü, değerlendiriciyi, puanı, eşiği, etiketi ve 300 karakterle sınırlandırılmış bir yargıç gerekçesini&#46; Gerekçe, yanıttan birkaç sözcük alıntılayabilir; bu nedenle bu yapıtı hassas olarak değerlendirin&#46; 14 gün saklanır&#46; Ham dosyalar temizleme adımında silinir&#46;

### Geçidi kendiniz çalıştırın

CI&#39;ya güvenmeden önce, dağıtılmış aracınızın hedeflerine karşı geçidi çalıştırın&#46; `evals/azure.eval.yaml` hedeflerini `dev-onboarding`.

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

Çıktıdan `<run-id>` şunu alın&#58; `run start` Geçidin çıkış kodunu şuraya aktarın&#58; `--arg gate_exit`. `export.json` tam yanıtları ve bir rapor bağlantısını içerir; bu nedenle git tarafından yok sayılır&#46; İşiniz bitince silin&#46; PowerShell&#39;de şunu `"$FOUNDRY_PROJECT_ENDPOINT"` ile değiştirin `$env:FOUNDRY_PROJECT_ENDPOINT` ve şunu kullanın&#58; `cd lesson-13-agent-cicd\evals`.

### Alternatifler (Beta)

Learn ayrıca şunu da açıklıyor&#58; `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)aracı kimliklerini alır `name:version`olarak&#46; Bu **Beta**, hareketli bir etikettir ve bu derste çalıştırılmamıştır&#46; Kullanmayı benimser ve buradaki diğer tüm eylemlerde olduğu gibi incelenmiş bir commit&#39;e sabitlerseniz&#46;

### Evals API hakkında bir not

OpenAI Python SDK, OpenAI platformunun Evals API&#39;sinin kullanımdan kaldırıldığını ve 30 Kasım 2026&#39;da kapatılacağını belirten bir bildirim yazdırıyor&#46; Bu dersteki değerlendirme çalıştırmaları 10 Aralık 2026&#39;da hâlâ başarıyla tamamlandı ve o gün kontrol edilen Learn sayfaları `azd ai eval` ve GitHub Action kullanımdan kaldırılma konusundan bahsetmiyor&#46; Bu derste `azd ai eval`kullanılıyor; Learn&#39;ın işlem hatları için belgelediği yol bu&#46; Üzerinde bir şey oluşturmadan önce [Kaynaklar](#sources) bölümündeki Learn sayfalarını yeniden okuyun ve değişiklikleri takip edin&#46;

## Dal koruması

Şunu koruyun&#58; `main` içinde **Ayarlar** > **Dallar** (veya bir kural kümesi):

- Birleştirmeden önce çekme isteği gerektirin ve Kod Sahiplerinden onay alınmasını zorunlu kılın&#46; Şunun için bir `CODEOWNERS` girdisi ekleyin&#58; `.github/workflows/` böylece iş akışı değişiklikleri, işlem hattının sahibi olan kişiler tarafından incelenmek zorunda kalır&#46;
- Durum denetimlerini zorunlu kılın **Çevrimdışı denetimler** ve **Çekme isteğinin aracını değerlendirin**.
- Birleştirmeden önce dalların güncel olmasını zorunlu kılın&#46;
- Zorla göndermeleri ve silmeleri engelleyin&#46;

Atlanan zorunlu bir iş **atlandı** olarak bildirilir `Success` ve birleştirmeyi engellemez&#46; Çatal depolardan gelen çekme isteklerinin, taslak çekme isteklerinin ve ayarlanmamış bir `AGENT_EVAL_ENABLED` öğesinin canlı geçitten geçmesinin nedeni budur&#46; Çatal katkıları için değişikliği inceleyin, ardından dalı deponuza gönderin; böylece çekme isteği aynı depodan gelir ve geçit çalışır&#46; Eksik bir öğeyi `AGENT_EVAL_ENABLED` geçit kapalı olarak değerlendirin, başarılı geçmiş olarak değil&#46;

## Maliyet denetimi

| Yöntem | Şablonların kullanımı |
| --- | --- |
| Yol filtreleri | Her iki iş akışı da yalnızca aracı, değerlendirme, duman testleri veya iş akışı dosyası değiştiğinde çalışır&#46; |
| Eşzamanlılık | Değerlendirme, aynı çekme isteğine ait daha eski bir çalıştırmayı iptal eder&#46; Dağıtım işleri bunun yerine sıraya girer; böylece dağıtım hiçbir zaman ortasında kesilmez&#46; |
| Atlama kuralları | Taslak çekme istekleri, çatal depolardan gelen çekme istekleri ve Dependabot çekme istekleri canlı işi hiçbir zaman başlatmaz&#46; |
| Bir anahtar | Canlı iş, şu ana kadar kapalı kalır&#58; `AGENT_EVAL_ENABLED` olur `true`. |
| Satır sınırı | `MAX_ROWS` (25) herhangi bir belirteç harcanmadan önce çevrimdışı işin başarısız olmasına neden olur&#46; |
| Küçük veri kümeleri | Beş satırlı bir değerlendirme yaklaşık 10 ila 12 bin yargıç belirteci kullandı ve 50 ila 75 saniye sürdü&#46; |

Yargıç çağrıları dağıtımın dakikadaki belirteç kotasına dahildir; bu nedenle aynı anda değerlendirme yapan iki çekme isteği, küçük bir dağıtımda HTTP 429 hatası alabilir&#46; Böyle bir durumda CI için ayrı bir dağıtım kullanın&#46; Bir çalıştırıcı temizleme adımından önce kapanırsa geçici aracı ve değerlendirme orada kalır&#46; Arada sırada artakalanları temizleyin&#58; aracı adları `<agent>-pr<number>-<run id>`şeklindedir, değerlendirmeler ise `pr<number>-<run id>-<attempt>`şeklindedir&#46; Bir değerlendirmeyi silmek, okuduğu veri kümesini silmez&#58; bu dersin komutları yeniden çalıştırıldıktan sonra, `eval-data-<timestamp>` ile eşleşen satırlara sahip `evals/dataset.jsonl` adlı veri kümeleri projede kalmıştı; bunları da temizleyin (bkz&#46; [Temizleme](#clean-up))bölümü&#46; Çekme isteği geçitlerini zamanlamaya göre yeniden çalıştırmayın&#46; Üretimin sürekli değerlendirilmesi [12&#46; Ders](../lesson-12-production-monitoring/README.md).

## Geri alma

`rollback.md` bir çalışma kılavuzudur&#46; Kısaca&#58; geri alma, yeniden dağıtım değil yönlendirme değişikliğidir&#46; Uç noktayı son iyi sürüme sabitlemek için `azd ai agent endpoint update`kullanın, ardından hangi sürümün yanıt verdiğini doğrulayın&#46; Kötü sürümü aceleyle silmeyin&#46; Learn, silmenin geri alma olmadığını açıkça belirtiyor&#46;

## İşlem hattını sağlamlaştırın

| Uygulama | Neden |
| --- | --- |
| Her eylemi, sondaki bir yorumda sürümü belirterek tam bir commit SHA&#39;sına sabitleyin | Etiketler değişebilir&#46; Ele geçirilmiş bir etiket, işlem hattınızda izinlerinizle çalışır&#46; |
| Sabitlemeleri Dependabot&#39;un güncellemesine izin verin | Aşağıdaki parçacığa bakın&#46; SHA&#39;yı ve yorumu birlikte günceller&#46; |
| Eylemler için tam uzunlukta commit SHA&#39;larını zorunlu kılan depo ilkesini etkinleştirin | Böylece platform, incelemeye güvenmek yerine sabitlenmemiş bir eylemi reddeder&#46; |
| `permissions: {}` en üstte, ardından her işte | Bir iş, talep etmediği hiçbir şeye erişemez&#46; `id-token: write` yalnızca Azure&#39;da oturum açan işlerde görünür&#46; |
| `persist-credentials: false` checkout sırasında | İşin belirteci, checkout yapılan depoda bırakılmaz&#46; |
| Asla kullanmayın `pull_request_target` çekme isteğindeki kodla birlikte | Gizli değerlerle çalışır&#46; Bu şablonlar `pull_request`. |
| Asla şunu koymayın&#58; `${{ github.event.* }}` metnini `run:` | Güvenilmeyen başlıklar ve dal adları kabuk koduna dönüşebilir&#46; Bunları şunun üzerinden aktarın&#58; `env:`. |
| Şunu yazdırmayın&#58; `azd env get-values` veya ham `azd ai agent show` çıktıyı | Kimlikleri ve uç noktaları içerirler&#46; İhtiyacınız olan iki alanı yazdırın&#46; |
| Kimlikleri adım `env:` gizleyemediğiniz bloklardan uzak tutun | GitHub, bir adımın değerlerini `env:` günlüğünün en üstünde yazdırır; bu nedenle şablonlar çalıştırma kimliklerini şu konumdaki dosyalar üzerinden aktarır&#58; `$RUNNER_TEMP`. |
| Şuradaki değişiklikleri inceleyin&#58; `.github/workflows/` Kod Sahipleri aracılığıyla | Aynı depodaki bir çekme isteği, Azure erişimi alan iş akışını düzenleyebilir&#46; Ortamın `evaluation` onayı ikinci denetimdir&#46; |

Dependabot yalnızca şu konumdaki iş akışlarını okur&#58; `.github/workflows/`bu nedenle önce şablonları kopyalayın&#46; Bunu şu adla kaydedin&#58; `.github/dependabot.yml`:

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
| `azure/login` şu hatayla başarısız oluyor&#58; `AADSTS70021`eşleşen federasyon kimliği kaydı yok | İşin OIDC konusu için federasyon kimlik bilgisi yok&#46; Şunu kullanan işler&#58; `environment:` bir ortam konusu kullanır ve `azd pipeline config` bunları oluşturmaz&#46; | Şunun için bir kimlik bilgisi ekleyin&#58; `repo:<owner>/<repo>:environment:<name>` ([3&#46; adım](#add-the-environment-credentials)). |
| `azure/login` kimlik belirteci alamıyor | İşte şu izin yok&#58; `id-token: write`. | Bu izni yalnızca ilgili işe ekleyin&#46; |
| `azd deploy` veya `azd ai agent delete` yetkilendirme hatasıyla başarısız oluyor (genellikle HTTP 403) | Kimliğin projede Foundry User veya Contributor rolü yok&#46; | Her iki rolü de proje kapsamında atayın&#46; |
| `azd ai agent show` yeni bir azd ortamında başarısız oluyor | `show` şunun yazdığı değerleri okur&#58; `azd deploy` azd ortamına yazar; yeni bir çalıştırıcıda ise bu değerler henüz yoktur&#46; | Şunu çalıştırın&#58; `show` şundan sonra&#58; `azd deploy` aynı işte&#46; `azd ai agent endpoint show` yeni bir ortamda çalışır&#46; |
| `azd ai agent doctor` (olmadan `--local-only`) şunda başarısız oluyor&#58; **Barındırılan aracılar etkin** | Aracı henüz o projeye dağıtılmadı&#46; | Şunu çalıştırın&#58; `azd deploy`&#46; İşlem hattı yalnızca şunu kullanır&#58; `--local-only` dağıtımdan önce&#46; |
| &#34;Daha yeni bir commit geldiyse dur&#34; | Daha eski bir çalıştırmayı onayladınız veya yeniden çalıştırdınız&#46; | En yeni çalıştırmayı onaylayın&#46; Geri alma, yeniden çalıştırma değil yeniden sabitlemedir ([rollback.md](rollback.md)). |
| Duman testi şu hatayla başarısız oluyor&#58; `contains_any` | Gerçek bir gerileme olabilir ya da ifade değişmiş olabilir&#46; | İş günlüğündeki yanıtı okuyun, aynı durumu dizüstü bilgisayarınızdan çalıştırın ([2&#46; adım](#step-2-replay-the-smoke-cases))ve ardından yönergeleri düzeltin veya sözcükleri genişletin&#46; |
| Değerlendirmede şu kadar `errored` satır var | Varsayılan yanıt eşlemesi, araç çağrısı satırlarında hata verir&#46; | Eşleyin&#58; `response` şuraya&#58; `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` başarısız oluyor | İlk çalıştırmada değerlendirme adı ve `--path`. | gerekir&#46; İş akışının yaptığı gibi adı aktarın&#46; |
| Geçit adımı 2 çıkış koduyla çıkıyor | Kalite eşiği ihlali (bkz&#46; [Çıkış kodları](#exit-codes)). | İş özeti tablosunu okuyun, ardından aracı veya eşiği düzeltin&#46; |
| `azd ai eval` uzantı durumu okunamadı uyarısı veriyor | `delete` bir azd projesinin dışında çalıştırıldı&#46; Uyarı zararsızdır&#46; | Yok sayın&#46; Değerlendirmenin silinmiş olduğunu doğrulayın&#46; |
| Değerlendirme HTTP 429 hatası alıyor | Yargıç dağıtımının kotası tükendi&#46; | Bekleyip yeniden çalıştırın, kotayı artırın veya CI için ayrı bir dağıtım kullanın&#46; |
| &#34;Test yok/test_*.py&#34; hatası | Aracının birim testi yok&#46; | Test ekleyin&#46; Testi olmayan bir işlem hattı hiçbir şeyi denetleyemez&#46; |
| Şu adla artakalan aracılar&#58; `<agent>-pr<number>-<run id>` | Temizleme adımı çalışmadı&#46; | Bunları Foundry portalında silin&#46; |

## Temizleme

Uygulama için gerçek bir işlem hattı oluşturduysanız, oluşturduklarınızı kaldırın&#58;

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

İlk komut, şu hizmetin `dev-onboarding` içindeki aracıyı siler&#58; `azure.yaml` tüm sürümleriyle birlikte açıklar&#46; Bunu aracı klasöründe çalıştırın&#58; azd, hizmet adını şurada arar&#58; `azure.yaml`bu nedenle hizmet adından farklı olan bir aracı adı reddedilir&#46; Tek bir sürümü silmek için `--version <number>` ekleyin&#46; `azd ai eval delete` değerlendirmeyi ve çalıştırmalarını siler, okuduğu veri kümesini değil&#46; Şu adlı veri kümeleri&#58; `eval-data-<timestamp>` satırları sizin `evals/dataset.jsonl` projede kalır; bu nedenle onları da listeleyip silin&#46; Veri kümesi komutları ayrı Beta `azure.ai.dataset` uzantısından gelir ve [9&#46; Ders](../lesson-9-agent-optimizer/README.md#clean-up) uzantının nasıl kurulacağını, komutları ve bir veri kümesini önekiyle silmeden önce satırlarını kontrol etmenin nedenini gösterir&#46; Ardından şu konumdaki ortamları silin&#58; **Ayarlar** > **Ortamlar** ve `AGENT_EVAL_ENABLED` değişkenini silin, ayrıca kopyaladığınız iş akışlarını kaldırın&#46; Uygulama kaydını silmek, federasyon kimlik bilgilerini de kaldırır&#46;

## Doğrulananlar

10 Aralık 2026&#39;da azd 1&#46;40&#46;2, `azure.ai.agents` 1&#46;3&#46;1 ve `azure.ai.evaluations` 1&#46;0&#46;0&#45;beta&#46;2 ile denetlendi (**Beta**).

**Canlı çalıştırma** geçici bir Microsoft Foundry projesinde; iş akışlarının çalıştırdığı komutları geliştirici kimliğiyle elle çalıştırarak&#58;

- 4&#46; Ders&#39;i `azure.yaml` ile geçici bir klasöre alma, ardından `azd ai agent init --template`ve sonra `azd deploy --no-prompt`.
- Beş duman testi durumu (5 testten 5&#39;i geçti), hem şuradaki çalıştırıcı betiğiyle [2&#46; Adım](#step-2-replay-the-smoke-cases) hem de şuradaki düz istek olarak [`rollback.md`](rollback.md), bash ve PowerShell&#39;de&#46;
- Uç noktayı bir sürüme sabitleme, yeni bir sürüm dağıtma, onu yükseltme, sunulan sürümü şuradan doğrulama `agent_reference.version`, geri alma ve `azd ai agent delete --version`.
- şu `.agentignore` değişikliği&#58; 4&#46; Ders&#39;in kendi `.agentignore`, `azd package` şunu koyar&#58; `azure.yaml` kod paketinde&#46; Şunu `azure.yaml` hariç tutup sürüm seçicisini değiştirerek yeniden çalıştırmak `azd deploy --no-prompt` yeni bir sürüm oluşturmadı&#46;
- Değerlendirme geçidi&#58; `create`, `run start`, `run show --wait --fail-on`, `run output export`ve `delete`, kanıt filtresi, değerlendirici başına eşik ve çıkış kodları dahil&#46;
- Her çekme isteği için geçici aracı akışı ve temizleme&#46;
- `azd ai agent doctor --local-only` (7 geçti, 0 başarısız, 8 atlandı).

**Çevrimdışı denetlendi:** `tests/test_agent_cicd.py` her iki iş akışını ayrıştırır ve bu README'deki pin'leri, izinleri, tetikleyicileri, duman testlerini, değerlendirme dosyalarını, kanıt filtresini ve komutlarla bayrakları denetler. `actionlint` 1.7.12 ile ShellCheck her iki şablonda da sorun bildirmedi.

**Çalıştırılmadı:**

- GitHub tarafından barındırılan bir iş akışı çalıştırması; dolayısıyla ortam onayları, bir çalıştırıcıdan OIDC ile oturum açma, iş onay beklerken eşzamanlılık davranışı ve yapıt yükleme test edilmedi.
- `azd pipeline config` ve `az ad app federated-credential create`. Açıklamaları yardım metninden ve azd kaynak kodundan alınmıştır.
- Eylem `microsoft/ai-agent-evals` Eylemi.
- Azure rollerinin asgari kümesi. Yeniden oynatma bir geliştirici kimliği kullandı.
- Bir aracıyı silmenin Entra aracı kimliğini de silip silmediği.
- Ayrı hazırlık ve üretim projeleri. Yeniden oynatma her iki aşama için tek bir proje kullandı.

## Kaynaklar

- [CI/Barındırılan ajanlar için Azure Developer CLI ile CD'yi ayarlama](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (önizleme)
- [Barındırılan bir ajan için CI/CD'yi ayarlama/CI/CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action'da değerlendirme çalıştırma](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (önizleme)
- [azd CLI ile ajan değerlendirmelerini çalıştırma](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (önizleme)
- [Microsoft Foundry değerlendirmeleri uzantısına genel bakış](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI ile barındırılan ajanları üretime alma](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Barındırılan ajanları yönetme](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry'de ajan geliştirme yaşam döngüsü](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service'te barındırılan ajanlar](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Model kullanımdan kaldırma takvimi](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect ile GitHub Actions'tan Azure'da kimlik doğrulama](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI/CD işlem hatları için Azure Developer CLI desteğini keşfetme/CI desteği](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 sürüm notları](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect ile güvenliği güçlendirme hakkında](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Dağıtım ortamlarını yönetme](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Güvenli kullanım başvuru kaynağı](https://docs.github.com/en/actions/reference/security/secure-use)
- [Eylemlerinizi Dependabot ile güncel tutma](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [İş yürütmesini denetlemek için koşulları kullanma](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) ve [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Sonraki adımlar

- Yayınlandıktan sonra ajanı izleyin: [Ders 12: üretim izleme](../lesson-12-production-monitoring/README.md).
- Bir sonraki sürümden önce izlerinden yararlanarak ajanı iyileştirin: [Ders 9: Ajan İyileştirici](../lesson-9-agent-optimizer/README.md).
- Ajanınızda zamanlanmış işleri çalıştırın: [Ders 10: rutinler](../lesson-10-routines/README.md).
- Ajana bellek ve beceriler kazandırın: [Ders 14: bellek ve beceriler](../lesson-14-memory-and-skills/README.md).
- Dağıtımın kendisini yeniden gözden geçirin: [Ders 4](../lesson-4-agentdeployment/README.md) ve [Ders 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->