# Ders 4: Microsoft Foundry Hosted Agents + ChatKit ile Agent Dağıtımı

Bu derste, araç kullanan bir agent'ın Microsoft Foundry'ye barındırılan agent olarak nasıl dağıtılacağı ve onunla etkileşim kurmak için ChatKit tabanlı bir ön ucun nasıl oluşturulacağı gösterilmektedir.

## Mimari

Barındırılan agent, **tek `DevOnboardingAgent`** (üzerinde çalışan `gpt-5.1`) iki barındırılan araç kullanarak geliştirici işe alıştırma sorularını yanıtlayan **File Search** çalışanı dizini vektör deposu üzerinde kullanan araç ve **Microsoft Learn MCP** aracıdır. ChatKit React ön ucu, agent'ı Foundry **Responses API**.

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

1. **Microsoft Foundry projesi** barındırılan agent'ları ve kullandığınız araçları destekleyen bir bölgede
   (Kurs örneğinde North Central US kullanılıyor; [geçerli kullanılabilirliği](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** kimlik doğrulaması yapılmış (`az login`)
3. **Önerilen dağıtım için Microsoft Foundry uzantısına sahip** (`azd`) Azure Developer CLI
4. **Python 3.13** barındırılan çalışma zamanı için (ChatKit, Python 3.12'yi de destekler), ayrıca **Node.js 22.12+** Vite için
5. Aynı projede bir `gpt-5.1` dağıtım ve çalışan dizini vektör deposu **gerekir**. Gerekirse [kursun vektör deposu kurulum betiğini](../../../setup_vector_store.py) kullanın.
6. Agent'ın kimliği için dağıtım yapmaya yönelik **Foundry Project Manager** rolü ile uygun model ve araç erişimi. Bkz. [barındırılan agent izinleri](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Hızlı Başlangıç

> **Neden barındırılan agent??** Prompt agent, Foundry'nin model, yönergeler
> ve desteklenen araçlardan oluşan bir yapılandırmayı çalıştırmasını sağlar; barındırılan agent ise kendi kodunuzu ve çerçevenizi çalıştırır.
> Bu kursta Microsoft Agent Framework düzenlemesinin, bağımlılıkların ve gelecekteki
> devirlerin denetimi sizde kalırken barındırma Foundry tarafından yönetilir.
> Aşağıdaki dağıtım, 2. ve 3. Derslerdeki çoklu agent iş akışının tamamı yerine, araç kullanan tek bir işe alıştırma agent'ıyla başlar.
> Dersler 2–3'teki
> kendi senaryonuz için çalışma zamanı seçmeden önce [Ders 1'de Agent türü seçme](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> bölümünü inceleyin.

### 1. Ortam Değişkenlerini Ayarlama

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Barındırılan Agent'ı Dağıtma

**A seçeneği: Kaynağı şu yöntemle dağıtın: `azd` (önerilir; Docker veya kayıt defteri gerekmez).** Başlangıç olarak
`lesson-4-agentdeployment`. Manifest, mevcut projeyi ve modeli kullanır; yalnızca bu örneği çalıştırmak için yeni bir proje oluşturmayın. Şu sürümle
yeni bir proje oluşturmayın. Şu sürümle `azd` 1.40.2 ve `azure.ai.agents` 1.3.1
uzantısı kullanıldığında, etkileşimsiz bir Python iskeleti varsayılan olarak kod dağıtımını seçer. Burada şablon
zaten bu seçeneği belirler: `codeConfiguration` Python 3.13'ü belirtir ve `main.py`. `azd deploy` uzak derleme için kaynağı
yükler; bitişiğindeki Dockerfile'ı derlemez. Hizmetin **şunları** yükleme dışında bırakır: sanal ortamı,
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) dosyalarını ve `.env` yerel diğer yapıtları. Dağıtım ve çağrılar ücretlendirmeye tabi olabilir.
Dağıtımlar ve çağrılar ücretlendirmeye tabi olabilir.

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

için yeni bir hedef dizin kullanın; sonraki `init`komutları burada çalıştırın `azd` ve agent değişikliklerini bu
başlatılmış kopyada yapın. Projenin **kaynak kimliğini** kullanın; `--project-id`HTTPS API uç noktasını değil.
Dağıtım, `azd` ortamını okur; **dersinizdeki** değişkeni değil `.env`. Foundry, `FOUNDRY_PROJECT_ENDPOINT`;
manifest ise model ve vektör deposu değerlerini sağlar. Sürümünüzün
**etkin**, olarak bildirildiğini bekleyin, ardından dersteki `HOSTED_AGENT_NAME` değişkenini `.env` dağıtılan agent'ın **adıyla**
değiştirin `show`. Başkasının agent adını yeniden kullanmak, onun agent'ının yeni bir sürümünü oluşturur.
Uç noktayı, oturum dosyalarını ve günlükleri incelemek için bkz. [Dağıtılmış bir barındırılan agent'ı
çalıştırma](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Ayrıca bkz. [Agent Framework ile barındırma](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**B seçeneği: Kendi Linux kapsayıcınızı kaydedin.** Mevcut bir kayıt defterini kullanın. Kayıt defterine gönderme erişiminiz olmalı
ve Foundry projesinin yönetilen kimliğinde **AcrPull** (veya **Container Registry Repository
Reader** rolü etkinleştirilmiş ABAC kayıt defterinde)bulunmalıdır. Bkz. [kapsayıcı gereksinimleri ve izinleri](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Dersteki `IMAGE_URI` değişkenini `.env` kayıt defterinin oturum açma sunucusu, deposu ve benzersiz bir etiketiyle ayarlayın.
Şuradan `lesson-4-agentdeployment`:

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

Depo kökünde açılmış **yeni bir terminalde**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Sunucu şunu yükler: `../.env`. Yerel hazırlık durumunu kontrol etmek için `http://127.0.0.1:8001/health` adresini ziyaret edin
Foundry'yi çağırmadan. Mesaj gönderdiğinizde geliştirici kimliğinizi ve belirtilen agent'ın varsayılan sürümünü kullanır. ChatKit, kendi yerel SQLite dökümünü tutar ve son mesajları
her turda gönderir.
ChatKit, kendi yerel SQLite dökümünü tutar ve son mesajları her turda gönderir.

### 4. ChatKit Ön Ucunu Başlatma

Başka bir **depo kökünde açılmış yeni terminalde**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Şunu açın: `http://localhost:3000`. Vite, `/chatkit` adresine vekillik yapar `127.0.0.1:8001`; arka uç bağlantı noktasını değiştirirseniz
Vite'ı başlatırken ayarlayın. Her iki sunucu da `BACKEND_URL` tek kullanıcılı yerel demolardır **Her iki sunucu da tek kullanıcılı yerel demolardır.**.
Vekil sunucuyu veya arka ucu başka kullanıcılara açmayın. Üretim ortamında kimlik doğrulama, kullanıcıya özel bir
depo bağlamı, aynı kaynakta bir `/chatkit` uç noktası ve derleme sırasında kaydedilmiş herkese açık bir `VITE_CHATKIT_API_DOMAIN_KEY`
gereklidir. Tarayıcının OpenAI ChatKit CDN'sine de erişebilmesi gerekir.

### 5. Uygulamayı Test Etme

Şunu açın: `http://localhost:3000` tarayıcınızda ve şu sorguları deneyin:

**Çalışan Arama:**
- "Burada yeniyim! Microsoft'ta daha önce çalışmış olan var mı?"
- "Azure Functions deneyimi olan kim var?"

**Öğrenme Kaynakları:**
- "Kubernetes için bir öğrenme yolu oluştur"
- "Bulut mimarisi için hangi sertifikaları almalıyım?"

**Kodlama Yardımı:**
- "CosmosDB'ye bağlanmak için Python kodu yazmama yardım et"
- "Bana bir Azure Function oluşturmayı göster"

**İki aracı kapsayan sorular:**
- "Bulut mühendisi olarak işe başlıyorum. Kiminle bağlantı kurmalı ve neler öğrenmeliyim?"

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

## Agent ve Araçları

Barındırılan agent, **tek bir agent'tır** (`DevOnboardingAgent`, şu dosyada tanımlanmıştır: `hosted-agent/main.py`) ve üç işe alıştırma alanını ele alır. Ayrı alt agent'ları düzenlemek yerine, her yeteneği bir araç olarak sunar (veya doğrudan modele güvenir):

| Yetenek | Nasıl ele alındığı | Araç |
|-----------|------------------|------|
| **Çalışan arama ve bağlantılar** | Çalışan dizini vektör deposunda Foundry tarafından barındırılan File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Öğrenme ve eğitim** | Microsoft Learn MCP sunucusu (barındırılan MCP aracı) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Kodlama desteği** | Doğrudan `gpt-5.1` model tarafından ele alınır — harici araç yok | — |

Agent şu yöntemle oluşturulur: `Agent(client=client, ...)` ve 8088 bağlantı noktasında şu yöntemle sunulur:
`ResponsesHostServer(agent).run()`. Barındırıcı bağdaştırıcısı Responses geçmişini yönetir; içteki model
istemcisi ayrıca yinelenen bir döküm saklamaz.

> **Tasarım notu.** Bu dersin önceki taslaklarında `HandoffBuilder` çoklu agent iş akışı (Triage → uzmanlar)kullanılıyordu. Yayımlanan agent, araç kullanan tek bir agent'tır; bu, işe alıştırma türü soru-cevap senaryolarında dağıtımı ve anlamayı kolaylaştırır. Çoklu agent düzenlemesi ve devir örneği için 2. ve 3. Derslere bakın.

## Barındırılan Agent'ı Duman Testiyle Sınama (CI Kapısı)

Barındırılan bir agent'ın "başarıyla" dağıtılması, yalnızca denetim düzleminin
tanımı kabul ettiğini kanıtlar; agent'ın gerçekten yanıt verdiğini **kanıtlamaz** . Eksik bir bağımlılık,
hatalı model yönlendirmesi veya süresi dolmuş bağlantı, başarılı görünüp yanıt vermeyen bir agent'a yol açabilir.

Bu derste hafif bir **duman testi** sunulmaktadır; dağıtım sonrasında hızlı ve düşük maliyetli bir
kapı görevi görür. Bu test [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action'ını kullanarak agent'ın Foundry **Responses** uç noktasına istemler gönderir
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ve döndürülen metni doğrular. Bozuk dağıtımları, kimlik doğrulama gerilemelerini,
sistem istemi sapmalarını ve iş parçacığı sorunlarını saniyeler içinde yakalar.

> Duman testleri **tam** yerine geçmez;
> [3. Ders'teki](../lesson-3-agent-evals/README.md) değerlendirmeleri tamamlar. Duman testleri şu soruyu
> yanıtlar: *"agent'a erişilebiliyor mu, yanıt veriyor mu ve temel istem beklentilerini karşılıyor mu??"*;
> Değerlendirmeler ise şu soruyu yanıtlar: *"yanıt ne kadar iyi??"*. Ucuz kapıyı her dağıtımda çalıştırın.

### Test edilenler

Katalog şu konumda bulunur: [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ve agent'ın üç alanını, ayrıca isteme uyumu ve çok turlu iş parçacığı yönetimini sınar:

| Test | Doğruladığı şey |
|------|------------------|
| `reachability` | Agent, kapsam dahilinde ve boş olmayan bir metinle yanıt verir |
| `employee-search` | Dosya arama alanı sağlıklı bir `200` (yanıt döndürür; yanıt verilere bağlıdır) |
| `learning-path` | Öğrenme alanı konuyu yineler ve öğrenme yolu biçiminde bir yanıt üretir |
| `coding-assistance` | Kodlama alanı kod biçiminde bir Python yanıtı döndürür |
| `prompt-adherence-offtopic` | Yanıt, belirli kek tarifi terimlerini içermez; bu bir kalite değerlendirmesi değil, vekil ölçümdür |
| `threading-turn-1/2` | Konuşma durumu, turlar arasında şu yöntemle korunur: `previous_response_id` |

### CI'da Çalıştırma

Şu [Foundry kursu doğrulama iş akışı](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure hesabı olmadan Python davranışını, ön uç derlemelerini, dağıtım paketlemesini ve belgeleri denetler. Bkz.
ayrıca bkz. [Örnekleri doğrulama](../README.md#validate-the-samples) yerel komutlar için.
Azure'a bağlı duman testi ayrıdır: Actions'ta şunu seçin: **Foundry kursu doğrulama → İş akışını
çalıştır** şu dalda: `main`, seçin `hosted` ve mevcut bir agent'ı belirtin. Ücretlendirilen istemler gönderir;
kaynak dağıtmaz.

Bu depoda şu **değişkenleri** ve **gizli dizileri** duman testi işi için yapılandırın:

| Tür | Ad | Değer |
|------|------|-------|
| Değişken | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Değişken | `HOSTED_AGENT_NAME` | Dağıtılan agent'ın adı (ör. `dev-onboarding` — dağıtımınızla eşleşmelidir) |
| Gizli dizi | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC federasyonlu kimlik `azure/login` |

Çalıştırıcı kimliğinin şu role sahip olması gerekir: **Foundry User** rolü, **Foundry projesi kapsamındaki** bu
örneğin Responses ve konuşma işlemleri için. Bu role daha önce **Azure AI User**;
adı verilmişti; rol kimliği değişmedi. Yeniden adlandırma sürecinde rol kimliğini kullanın:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Yerel Olarak Çalıştırma

Aynı kataloğu göndermeden önce çalıştırabilirsiniz. Kapsamı
`https://ai.azure.com/` olan bir veri düzlemi belirteci alın ve çalıştırıcıyı dağıtımınıza yönlendirin:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Çıkış kodları: `0` tümü başarılı, `1` bir doğrulama başarısız, `2` çalıştırıcı hatası (hatalı katalog / belirteci).

## Doğrulananlar

10 Aralık 2026'da, geçici bir Microsoft Foundry projesinde `gpt-5.1` dağıtımıyla denetlendi.

| Adım | Sonuç |
|------|--------|
| `setup_vector_store.py` dizin oluşturma işleminin tamamlanmasını bekler, ardından agent çalışan diziniyle ilgili soruları yanıtlar | Canlı çalıştırma |
| Barındırılan agent'ı yerel olarak çalıştırma: temellendirilmiş dizin yanıtı ve kodlama yanıtı | Canlı çalıştırma |
| A seçeneği kaynak dağıtımı, `show`, `doctor`, ilk turu hatırlayan tek oturumda iki çağrı | Önceki bir `azure.ai.agents` uzantı (beta.22) sürümüyle canlı çalıştırma ve ayrıca `azd` 1.40.2 ile `azure.ai.agents` 1.3.1 |
| Dağıtılan agent'a karşı `hosted-agent/tests/smoke-tests.json` içindeki duman testleri | İlk çalıştırma 7 testten 6'sını geçti; agent konu dışı bir isteği yanıtlamıştı. Kapsam yönergeleri `main.py` içinde sıkılaştırıldı ve yeniden çalıştırma her iki araç zincirinde de 7 testin 7'sini geçti |
| Dağıtılan agent'a karşı ChatKit arka ucu: akışlı yanıt, yeniden başlatma sonrasında konuşmanın yeniden oynatılması | Yalnızca önceki uzantı derlemesiyle canlı çalıştırma. Ön uç derlendi ancak tarayıcı üzerinden kullanılmadı |
| `azd ai agent delete --force` | Canlı çalıştırma; agent ve sürümleri kaldırıldı |
| Çevrimdışı testler (`hosted-agent` 2, `chatkit-server` 4), kapsayıcı derlemesi ve `/readiness` yoklama | Testler ve kapsayıcı derlemesi yerel ortamda başarılı; `/readiness` HTTP 200 döndürür ve Docker sağlık denetimi başarılı olur. Bunlar, çekme isteği CI denetimleri olarak yapılandırılmıştır; yeniden yazılan iş akışı henüz GitHub'da çalıştırılmadı |

**Çalıştırılmadı:** Seçenek B (`deploy.py` kendi kayıt defterinize gönderip görüntüyü kaydetme), ayrıca
manuel GitHub Actions duman testi işi ve GitHub tarafından barındırılan CI kapsayıcı derlemesi.

## Sorun giderme

### Aracı yanıt vermiyor
- Barındırılan aracının Microsoft Foundry'de dağıtıldığını ve çalıştığını doğrulayın
- Şu `HOSTED_AGENT_NAME` değerinin dağıtımınızla eşleştiğini ve bir sürümün **etkin**

### Vektör deposu hataları
- Şunun `VECTOR_STORE_ID` değerinin doğru ayarlandığından emin olun
- Vektör deposunda çalışan verilerinin bulunduğunu doğrulayın

### Kimlik doğrulama hataları
- Çalıştırın `az login` kimlik bilgilerini yenilemek için
- Microsoft Foundry projesine erişiminiz olduğundan emin olun

## Kaynaklar

- [Microsoft Foundry'de barındırılan aracılar](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit kendi sunucusunda barındırma örnekleri](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions ile Microsoft Foundry aracılarında duman testi (blog yazısı)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service'e genel bakış](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'teki istem aracıları](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [İstem aracılarıyla Microsoft Copilot harness'ini kullanma (önizleme)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness duyurusu ve barındırılan aracılarda dayanıklılık](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio'da Microsoft Copilot harness tarafından desteklenen aracılar](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot için bildirim temelli ve özel altyapı aracılarını karşılaştırma](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework'ün Foundry Agent Service ile tümleştirilmesi](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry'de rol tabanlı erişim denetimi](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Sonraki Adımlar

Özel bir **test aracısını**, çalıştırın `azd ai agent show --output json` başlatılmış kopyada
ve çalıştırmadan önce adını doğrulayın `azd ai agent delete --force`. Bu işlem **tüm sürümleri**
siler ve aracının oturumlarını sonlandırır. Test konuşmalarını, çalışan dizini
vektör deposunu **ve ayrıca yüklenmiş kaynak dosyasını** yalnızca bu alıştırma için oluşturduysanız kaldırın.
Oluşturduğunuz tüm görüntüleri kaldırın. Özel bir laboratuvar
kaynak grubunu yalnızca paylaşılan proje, model veya veri içermediğini doğruladıktan sonra silin. Kullanmayı bırakın
yerel sunucuları durdurun ve silin `chatkit-server/chatkit_onboarding.db` dökümüne artık ihtiyacınız yoksa.

Aracınız Microsoft tarafından yönetilen altyapıda çalışır. Kurumsal üretim ortamına taşımak için —
verilerinin nerede bulunduğunu denetlemek (veri egemenliği, özel ağ, kendi Azure
Cosmos DB / Storage / AI Search) ve araçlarını yönetmek için — şu içeriği inceleyin:
**[Ders 5: Üretim İçin Barındırılan Aracılar](../lesson-5-hosted-agents-production/README.md)**, ; bu ders
arasındaki önemli farkı **Barındırılan Aracılar** ile **Capability Hosts**.

Aracı dağıttıktan sonra, ayrıca [rutinlerle zamanlanmış şekilde çalıştırabilir](../lesson-10-routines/README.md)
(önizleme) ve [üretimde izleyebilirsiniz](../lesson-12-production-monitoring/README.md).
Değişiklikleri duman testleri ve değerlendirmelerle denetleyip ardından test edilmiş bir sürümü yayımlamak için şu içeriğe bakın:
[Ders 13: CI/Aracılar için CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->