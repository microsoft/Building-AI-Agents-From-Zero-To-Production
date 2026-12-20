# Ders 4: Microsoft Foundry Hosted Agents + ChatKit ile Aracı Dağıtma

Bu derste, araç kullanan bir aracının Microsoft Foundry'ye barındırılan aracı olarak nasıl dağıtılacağı ve bununla etkileşim kurmak için ChatKit tabanlı bir ön ucun nasıl oluşturulacağı gösterilir.

## Mimari

Barındırılan aracı, **tek bir `DevOnboardingAgent`** (üzerinde çalışan ve `gpt-5.1`) iki barındırılan araç kullanarak geliştirici oryantasyonu sorularını yanıtlayan bir **File Search** çalışan dizin vektör deposu üzerinde ve **Microsoft Learn MCP** aracıdır. ChatKit React ön ucu, aracıyı Foundry **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Ön Koşullar

1. **Microsoft Foundry projesi** barındırılan aracıları ve kullandığınız araçları destekleyen bir bölgede
   (Kurs örneğinde North Central US kullanılır; güncel durumu [geçerli kullanılabilirlik](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** kimlik doğrulaması yapılmış (`az login`)
3. **Azure Developer CLI** (`azd`) önerilen dağıtım için Microsoft Foundry uzantısıyla
4. **Python 3.13** barındırılan çalışma zamanı için (ChatKit, Python 3.12'yi de destekler)ve **Node.js 22.12+** Vite için
5. Aynı projede bir `gpt-5.1` dağıtım ve çalışan dizin vektör deposu **gereklidir**. Gerekirse [kursun vektör deposu kurulum betiğini](../../../setup_vector_store.py) kullanın.
6. Dağıtım için **Foundry Project Manager** rolü ve aracının kimliği için uygun model ve araç erişimi gerekir. Bkz. [barındırılan aracı izinleri](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Hızlı Başlangıç

> **Neden barındırılan aracı??** İstem aracısı, Foundry'nin model, talimatlar
> ve desteklenen araçlardan oluşan bir yapılandırmayı çalıştırmasını sağlar; barındırılan aracı ise kendi kodunuzu ve çerçevenizi çalıştırır.
> Bu kursta Microsoft Agent Framework orkestrasyonunun, bağımlılıkların ve gelecekteki
> devirlerin sahipliği sizde kalırken barındırma Foundry tarafından yönetilir.
> Aşağıdaki dağıtım, 2. ve 3. Derslerdeki tam çok aracılı iş akışını değil, araç kullanan tek bir oryantasyon aracısını
> kullanır.
> Kendi senaryonuz için çalışma zamanı seçmeden önce [1. Derste aracılık türü seçme](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> bölümüne göz atın.

### 1. Ortam Değişkenlerini Ayarlama

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Barındırılan Aracıyı Dağıtma

**A Seçeneği: Kaynağı şununla dağıtın: `azd` (önerilir; Docker veya kayıt defteri gerekmez).** Şununla başlayın:
`lesson-4-agentdeployment`. Manifest mevcut projeyi ve modeli kullanır; yalnızca bu örneği çalıştırmak için
yeni bir proje sağlamayın. Şununla `azd` 1.40.2 ve `azure.ai.agents` 1.3.1
uzantısıyla etkileşimsiz bir Python iskeleti varsayılan olarak kod dağıtımını seçer. Bu şablon zaten bunu seçiyor:
Python 3.13 belirtir ve `codeConfiguration` uzak derleme için `main.py`. `azd deploy` kaynağı yükler;
yanındaki Dockerfile'ı **derlemez.** Hizmetin
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) yükleme dışında sanal ortamı, `.env` dosyalarını ve
diğer yerel yapıtları tutar. Dağıtımlar ve çağrılar ücretlendirmeye tabi olabilir.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Şunun için yeni bir hedef dizin kullanın: `init`; sonraki `azd` komutları çalıştırın ve aracı değişikliklerini bu
başlatılmış kopyada yapın. Proje **kaynak kimliğini** şunun için kullanın: `--project-id`, HTTPS API uç noktasını değil.
Dağıtım, `azd` ortam değişkenini **kullanmaz;** dersinizdekini kullanır. Foundry `.env`model ve vektör deposu değerlerini manifestten alır. Sürümünüzün `FOUNDRY_PROJECT_ENDPOINT`;
etkin
**olduğunu bildirmesini bekleyin; ardından derste**, değişkenini `HOSTED_AGENT_NAME` şu değere ayarlayın: `.env` dağıtılan aracının **adı**
değerini `show`alanından alın. Başkasının aracı adını kullanmak, onun aracısının yeni bir sürümünü oluşturur.
Uç noktayı, oturum dosyalarını ve günlükleri incelemek için bkz. [Dağıtılan barındırılan aracıyı
çalıştırma](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Ayrıca bkz. [Agent Framework ile barındırma](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**B Seçeneği: Kendi Linux kapsayıcınızı kaydedin.** Mevcut bir kayıt defterini kullanın. Görüntü gönderebilmeniz gerekir;
Foundry projesinin yönetilen kimliğinin ise **AcrPull** (veya **Container Registry Repository
Reader** ABAC etkin bir kayıt defterinde rolüne ihtiyacı vardır). Bkz. [kapsayıcı gereksinimleri ve izinleri](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Derste `IMAGE_URI` değişkenini `.env` kayıt defteri oturum açma sunucusuna, depoya ve benzersiz bir etikete ayarlayın.
Şuradan: `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry, kaydedilen her sürümü otomatik olarak sağlar. İsteğe bağlı [kayıt defteri Bicep'i](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
yalnızca bir ACR ve kaynak grubu oluşturur; Foundry'yi yapılandırmaz veya kayıt defteri rolleri atamaz.

### 3. ChatKit Arka Ucunu Başlatma

Depo kökünde **yeni bir terminalde**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Sunucu şunu yükler: `../.env`. Yerel hazırlık durumunu kontrol etmek için `http://127.0.0.1:8001/health` adresini ziyaret edin
Foundry'yi çağırmadan. Mesaj gönderdiğinizde geliştirici kimliğinizi ve belirtilen aracının varsayılan sürümünü
kullanır. ChatKit kendi yerel SQLite konuşma dökümünü tutar ve son mesajları
her turda gönderir.

### 4. ChatKit Ön Ucunu Başlatma

Depo kökünde başka bir **yeni terminalde**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

şunu açın: `http://localhost:3000`. Vite, `/chatkit` adresine vekillik yapar `127.0.0.1:8001`;
arka uç bağlantı noktasını değiştirirseniz Vite'ı başlatırken `BACKEND_URL` değerini ayarlayın. Her iki sunucu da **tek kullanıcılı yerel demolar**.
Arka uç, `/chatkit` isteklerini yalnızca tam tarayıcı kaynağından
`http://localhost:3000` bir `application/json` içerik türüyle kabul eder. Origin başlığı eksik,
`null`olan veya farklı Origin içeren istekler; kaynak bilgisi olmayan komut satırı API çağrıları da dahil olmak üzere reddedilir.
Bu tarayıcı isteği denetimleri kimlik doğrulama değildir.
Vekil sunucuyu veya arka ucu başka kullanıcılara açmayın. Üretim ortamında kimlik doğrulama, kullanıcıya özel bir
depo bağlamı, aynı kaynaklı bir `/chatkit` yol ve ön uç derlemesi sırasında kaydedilmiş bir genel `VITE_CHATKIT_API_DOMAIN_KEY`
gerekir. Tarayıcının ayrıca OpenAI ChatKit CDN'sine erişebilmesi gerekir.

### 5. Uygulamayı Test Etme

Şunu açın: `http://localhost:3000` tarayıcınızda ve aşağıdaki sorguları deneyin:

**Çalışan Arama:**
- "Burada yeniyim! Microsoft'ta çalışmış olan var mı?"
- "Azure Functions konusunda deneyimi olan kim var?"

**Öğrenme Kaynakları:**
- "Kubernetes için bir öğrenme yolu oluştur"
- "Bulut mimarisi için hangi sertifikaları almalıyım?"

**Kodlama Yardımı:**
- "CosmosDB'ye bağlanmak için Python kodu yazmama yardım et"
- "Azure Function oluşturmayı göster"

**İki aracı kapsayan sorular:**
- "Bulut mühendisi olarak işe başlıyorum. Kiminle bağlantı kurmalı ve ne öğrenmeliyim?"

## Proje Yapısı

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## Aracı ve Araçları

Barındırılan aracı, **tek bir aracıdır** (`DevOnboardingAgent`, şu dosyada tanımlanmıştır: `hosted-agent/main.py`) ve üç oryantasyon alanını ele alır. Ayrı alt aracıları orkestre etmek yerine, her bir özelliği bir araç olarak sunar (ya da doğrudan modele dayanır):

| Özellik | Nasıl ele alındığı | Araç |
|-----------|------------------|------|
| **Çalışan arama ve bağlantılar** | Çalışan dizini vektör deposunda Foundry barındırılan File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Öğrenme ve eğitim** | Microsoft Learn MCP sunucusu (barındırılan MCP aracı) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Kodlama desteği** | Doğrudan `gpt-5.1` model tarafından ele alınır — harici araç yok | — |

Aracı şu öğeyle oluşturulur: `Agent(client=client, ...)` ve şu öğeyle 8088 numaralı bağlantı noktasında sunulur:
`ResponsesHostServer(agent).run()`. Barındırıcı bağdaştırıcısı Responses geçmişini yönetir; iç model
istemcisi ayrıca yinelenen bir konuşma dökümü tutmaz.

> **Tasarım notu.** Bu dersin önceki taslaklarında `HandoffBuilder` çok aracılı bir iş akışı (Triage → uzmanlar)kullanılıyordu. Yayımlanan aracı, oryantasyon türündeki soru-cevap işlemleri için dağıtımı ve mantığını kavraması daha kolay olan, araç kullanan tek bir aracıdır. Çok aracılı orkestrasyon ve devir örneği için 2. ve 3. Derslere bakın.

## Barındırılan Aracıyı Duman Testiyle Sınama (CI Kapısı)

Barındırılan bir aracının başarıyla dağıtılmış olması, yalnızca kontrol düzleminin
tanımı kabul ettiğini kanıtlar; **aracının gerçekten yanıt verdiğini** kanıtlamaz. Eksik bir bağımlılık,
hatalı model yönlendirmesi veya süresi dolmuş bir bağlantı, yeşil görünüp yanıt vermeyen bir aracıya yol açabilir.

Bu ders, dağıtım sonrası hızlı ve düşük maliyetli bir **duman testi** sunar. Bu test, hızlı ve ucuz bir dağıtım sonrası
kapısı görevi görür. Aracının Foundry [Responses](https://github.com/marketplace/actions/ai-smoke-test)
uç noktasına istemler göndermek için AI Smoke Test **GitHub Action'ı** kullanır
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ve döndürülen metni doğrular. Bozuk dağıtımları, kimlik doğrulama gerilemelerini,
sistem istemi sapmalarını ve ileti dizisi sorunlarını saniyeler içinde yakalar.

> Duman testleri, **3. Dersteki** tam değerlendirmelerin
> [yerine geçmez; onları tamamlar. Duman testleri](../lesson-3-agent-evals/README.md) şunu
> yanıtlar: *"aracıya erişilebiliyor mu, aracı yanıt veriyor mu ve temel istem beklentilerini karşılıyor mu??"*;
> Değerlendirmeler ise *"yanıtın ne kadar iyi olduğunu?"*. yanıtlar. Her dağıtımda bu düşük maliyetli denetimi çalıştırın.

### Test Edilenler

Katalog şu konumda bulunur: [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ve aracının üç alanını, ayrıca istemlere uyumu ve çok turlu ileti dizisi yönetimini sınar:

| Test | Doğruladığı şey |
|------|------------------|
| `reachability` | Aracı, boş olmayan ve konuyla ilgili bir metinle yanıt verir |
| `employee-search` | Dosya arama alanı sağlıklı bir yanıt döndürür `200` (yanıt veriye bağlıdır) |
| `learning-path` | Öğrenme alanı konuyu yansıtır ve öğrenme yolu biçiminde bir yanıt üretir |
| `coding-assistance` | Kodlama alanı kod biçiminde bir Python yanıtı döndürür |
| `prompt-adherence-offtopic` | Yanıtta belirli kek tarifi terimleri bulunmaz; bu bir kalite değerlendirmesi değil, vekil bir ölçüttür |
| `threading-turn-1/2` | Konuşma durumu, `previous_response_id` |

### aracılığıyla turlar arasında korunur

CI'da Çalıştırma [Foundry kursu doğrulama iş akışı](../../../.github/workflows/smoke-test-hosted-agent.yml)
Python davranışını, ön uç derlemelerini, dağıtım paketlemeyi ve belgeleri bir Azure
hesabı olmadan denetler. Bkz. [örnekleri doğrulama](../README.md#validate-the-samples) yerel komutlar için.
Azure bağlantılı duman testi ayrıdır: Actions'ta **Foundry kursu doğrulama → İş akışını çalıştır
seçeneğini** seçin `main`, ardından `hosted` öğesini seçip mevcut bir aracı belirtin. Ücretlendirilebilir istemler gönderir;
kaynakları dağıtmaz.

Duman testi işi için bu depo **değişkenlerini** ve **gizli dizilerini** yapılandırın:

| Tür | Ad | Değer |
|------|------|-------|
| Değişken | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Değişken | `HOSTED_AGENT_NAME` | Dağıtılan aracı adı (ör. `dev-onboarding` — dağıtımınızdakiyle eşleşmelidir) |
| Gizli dizi | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC federasyonlu kimlik `azure/login` |

Çalıştırıcı kimliğinin, bu **Foundry User** rolüne **Foundry projesi kapsamındaki** şu
örneğin Responses ve konuşma işlemleri için ihtiyacı vardır. Bu rolün önceki adı **Azure AI User**;
idi; rol kimliği değişmemiştir. Yeniden adlandırma sürecinde rol kimliğini kullanın:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Yerel Olarak Çalıştırma

Aynı kataloğu göndermeden önce çalıştırabilirsiniz. Kapsamı
`https://ai.azure.com/` olan bir veri düzlemi belirteci edinin ve çalıştırıcıyı dağıtımınıza yönlendirin:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Çıkış kodları: `0` tüm testler geçti, `1` bir doğrulama başarısız oldu, `2` çalıştırıcı hatası (hatalı katalog / belirteç).

## Doğrulananlar

10 Aralık 2026'da, şu öğeye sahip geçici bir Microsoft Foundry projesinde denetlendi: `gpt-5.1` dağıtım.

| Adım | Sonuç |
|------|--------|
| `setup_vector_store.py` dizin oluşturmanın tamamlanmasını bekler; ardından aracı çalışan diziniyle ilgili soruları yanıtlar | Canlı çalıştırma |
| Barındırılan aracının yerel çalıştırması: temellendirilmiş dizin yanıtı ve kodlama yanıtı | Canlı çalıştırma |
| A Seçeneği kaynak dağıtımı, `show`, `doctor`aynı oturumda ilk turu hatırlayan iki çağrı | Şu öğenin önceki bir derlemesiyle canlı çalıştırma: `azure.ai.agents` uzantı (beta.22) ve tekrar `azd` 1.40.2 ve `azure.ai.agents` 1.3.1 |
| içindeki duman testi senaryoları `hosted-agent/tests/smoke-tests.json` dağıtılan aracıya karşı | İlk çalıştırmada 7 testten 6'sı geçti; çünkü aracı konu dışı bir isteği yanıtladı. Şuradaki kapsam talimatları: `main.py` sıkılaştırıldı ve tekrar çalıştırıldığında her iki araç zincirinde de 7 testin 7'si geçti. |
| Dağıtılan aracı kullanan ChatKit arka ucu: akış yanıtı, yeniden başlatma boyunca konuşmanın yeniden oynatılması | Yalnızca önceki uzantı derlemesiyle canlı çalıştırıldı. Ön uç derlendi, ancak tarayıcı üzerinden kullanılmadı |
| `azd ai agent delete --force` | Canlı çalıştırıldı; aracı ve sürümleri kaldırıldı |
| Çevrimdışı testler (`hosted-agent` 2, `chatkit-server` 4), kapsayıcı derlemesi ve `/readiness` yoklama | Testler ve kapsayıcı derlemesi yerel olarak başarılı; `/readiness` 200 HTTP yanıtı döndürüyor ve Docker sağlık denetimi başarılı. Bunlar çekme isteği CI denetimleri olarak yapılandırıldı; yeniden yazılan iş akışı henüz GitHub'da çalıştırılmadı |

**Çalıştırılmadı:** Seçenek B (`deploy.py` kendi kayıt defterinize gönderme ve görüntüyü kaydetme), ayrıca
manuel GitHub Actions duman testi işi ve GitHub tarafından barındırılan CI kapsayıcı derlemesi.

## Sorun giderme

### Aracı yanıt vermiyor
- Barındırılan aracının Microsoft Foundry'de dağıtıldığını ve çalıştığını doğrulayın
- Şunun `HOSTED_AGENT_NAME` dağıtımınızla eşleştiğini ve bir sürümün **etkin**

### Vektör deposu hataları
- Şunun `VECTOR_STORE_ID` doğru ayarlandığından emin olun
- Vektör deposunda çalışan verilerinin bulunduğunu doğrulayın

### Kimlik doğrulama hataları
- Kimlik bilgilerini yenilemek için `az login` komutunu çalıştırın
- Microsoft Foundry projesine erişiminiz olduğundan emin olun

## Kaynaklar

- [Microsoft Foundry tarafından barındırılan aracılar](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit'in kendi sunucunuzda barındırılan örnekleri](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions ile Microsoft Foundry Aracıları için Duman Testi (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service'e genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'teki istem aracıları](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [İstem aracılarıyla Microsoft Copilot harness'ini kullanma (önizleme)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness duyurusu ve barındırılan aracı dayanıklılığı](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio'da Microsoft Copilot harness'i tarafından desteklenen aracılar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot için bildirim temelli ve özel altyapılı aracıları karşılaştırma](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework'ün Foundry Agent Service ile tümleştirilmesi](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry'de rol tabanlı erişim denetimi](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Sonraki Adımlar

Ayrılmış bir **test aracısı için**, çalıştırın `azd ai agent show --output json` başlatılmış kopyada
ve çalıştırmadan önce adı doğrulayın `azd ai agent delete --force`. Bu işlem, **tüm sürümleri siler**
ve aracının oturumlarını sonlandırır. Test konuşmalarını, çalışan dizini
vektör deposunu **ve ayrıca yüklenen kaynak dosyasını** yalnızca bu alıştırma için oluşturduysanız kaldırın.
Oluşturduğunuz tüm görüntüleri kaldırın. Ayrılmış bir laboratuvar
kaynak grubunu yalnızca bu grupta paylaşılan projeler, modeller veya veriler bulunmadığını doğruladıktan sonra silin. Durdurun
yerel sunucuları ve silin `chatkit-server/chatkit_onboarding.db` transkriptine artık ihtiyacınız yoksa.

Aracınız Microsoft tarafından yönetilen altyapıda çalışır. Kurumsal üretime taşımak için —
verilerinin nerede tutulacağını denetleme (veri egemenliği, özel ağ, kendi Azure
Cosmos DB / Storage / AI Search) ve araçlarını yönetme konularında — şu kaynağı inceleyin
**[Ders 5: Üretim Ortamında Barındırılan Aracılar](../lesson-5-hosted-agents-production/README.md)**, bu kaynak
arasındaki önemli farkı açıklar **Barındırılan Aracılar** ile **Yetenek Ana Bilgisayarları**.

Aracı dağıttıktan sonra onu ayrıca [rutinlerle zamanlanmış olarak çalıştırabilir](../lesson-10-routines/README.md)
(önizleme) ve [üretimde izleyebilirsiniz](../lesson-12-production-monitoring/README.md).
Değişiklikleri duman testleri ve değerlendirmelerle denetlemek, ardından test edilmiş bir sürümü kullanıma almak için bkz.
[Ders 13: CI/Aracılar için CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->