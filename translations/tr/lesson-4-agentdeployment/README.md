# Ders 4: Microsoft Foundry Hosted Agents + ChatKit ile Ajan Dağıtımı

Bu derste, araç kullanan bir ajanın Microsoft Foundry'ye barındırılan ajan olarak nasıl dağıtılacağı ve ajanla etkileşim kurmak için ChatKit tabanlı bir ön ucun nasıl oluşturulacağı gösterilir.

## Mimari

Barındırılan ajan, **tek `DevOnboardingAgent`** (üzerinde çalışan `gpt-5.1`) iki barındırılan araç kullanarak geliştirici oryantasyonu sorularını yanıtlar: **File Search** çalışan bir araç ve **Microsoft Learn MCP** aracı. ChatKit React ön ucu, Foundry **Responses API**.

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

## Ön koşullar

1. **Microsoft Foundry projesi** North Central US bölgesinde
2. **Azure CLI** kimlik doğrulaması yapılmış (`az login`)
3. **Azure Developer CLI** (`azd`) yüklü
4. **Python 3.12+** ve **Node.js 18+**
5. **Vektör deposu** çalışan verileriyle oluşturulmuş

## Hızlı Başlangıç

### 1. Ortam Değişkenlerini Ayarlama

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Edit .env with your Microsoft Foundry project details
```

### 2. Barındırılan Ajanı Dağıtma

**Seçenek A: Azure Developer CLI kullanarak (Önerilen)**

```bash
cd hosted-agent
azd auth login
azd agent deploy
```

**Seçenek B: Docker + Azure Container Registry kullanarak**

```bash
cd hosted-agent

# Build the container
docker build -t developer-onboarding-agent:latest .

# Tag for ACR
docker tag developer-onboarding-agent:latest <your-acr>.azurecr.io/developer-onboarding-agent:latest

# Push to ACR
az acr login --name <your-acr>
docker push <your-acr>.azurecr.io/developer-onboarding-agent:latest

# Deploy via Microsoft Foundry portal or SDK
```

### 3. ChatKit Arka Ucunu Başlatma

```bash
cd chatkit-server
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Sunucu şu adreste başlatılır: `http://localhost:8001`

### 4. ChatKit Ön Ucunu Başlatma

```bash
cd chatkit-server/frontend
npm install
npm run dev
```

Ön uç şu adreste başlatılır: `http://localhost:3000`

### 5. Uygulamayı Test Etme

Tarayıcınızda `http://localhost:3000` adresini açın ve şu sorguları deneyin:

**Çalışan Arama:**
- "Burada yeniyim! Microsoft'ta çalışan olmuş mu?"
- "Azure Functions deneyimi olan kim var?"

**Öğrenme Kaynakları:**
- "Kubernetes için bir öğrenme yolu oluştur"
- "Bulut mimarisi için hangi sertifikaları almalıyım?"

**Kodlama Yardımı:**
- "CosmosDB'ye bağlanmak için Python kodu yazmama yardım et"
- "Bana bir Azure Function oluşturmayı göster"

**Çok Ajanlı Sorgular:**
- "Bulut mühendisi olarak işe başlıyorum. Kiminle iletişim kurmalı ve ne öğrenmeliyim?"

## Proje Yapısı

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── implementation-plan.md       # Detailed implementation guide
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Multi-agent workflow implementation
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   └── agent.yaml              # Agent deployment configuration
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

## Ajan ve Araçları

Barındırılan ajan, **tek bir ajandır** (`DevOnboardingAgent`, burada tanımlanmıştır: `hosted-agent/main.py`) ve üç oryantasyon alanını ele alır. Ayrı alt ajanları düzenlemek yerine, her bir yeteneği bir araç olarak sunar (ya da doğrudan modele güvenir):

| Yetenek | Nasıl ele alınıyor | Araç |
|-----------|------------------|------|
| **Çalışan arama ve bağlantılar** | Çalışan dizini vektör deposunda Foundry tarafından barındırılan File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Öğrenme ve eğitim** | Microsoft Learn MCP sunucusu (barındırılan MCP aracı) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Kodlama yardımı** | Doğrudan `gpt-5.1` model tarafından ele alınır — harici araç yok | — |

Ajan şu bileşenle oluşturulur: `client.as_agent(name="DevOnboardingAgent", instructions=..., tools=[file_search_tool, learn_mcp_tool])` ve şu bileşenle sunulur: `from_agent_framework(agent).run()`.

> **Tasarım notu.** Bu dersin önceki taslaklarında `HandoffBuilder` çok ajanlı bir iş akışı (Triage → uzmanlar). Yayımlanan ajan, araç kullanan tek bir ajandır; bu da oryantasyon tarzı soru-cevap için dağıtımı ve işleyişini anlamayı kolaylaştırır. Çok ajanlı düzenleme ve devir örneği için Ders 2 ve Ders 3'e bakın.

## Barındırılan Ajanın Duman Testi (CI Kapısı)

Barındırılan bir ajanın "başarıyla" dağıtılması, yalnızca kontrol düzleminin
tanımı kabul ettiğini kanıtlar; **ajanın gerçekten yanıt verdiğini** kanıtlamaz. Eksik bir bağımlılık,
hatalı model yönlendirmesi veya süresi dolmuş bağlantı, yeşil görünen ama sessiz kalan bir ajana yol açabilir.

Bu ders, hafif bir **duman testi** sunar. Bu test, dağıtım sonrası hızlı ve düşük maliyetli bir
kapı işlevi görür. Ajanın Foundry [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action'ını kullanarak ajana istemler POST eder ve ajanın Foundry **Responses** uç noktasından dönen metin üzerinde doğrulama yapar. Bozuk dağıtımları, kimlik doğrulama gerilemelerini,
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
sistem istemi sapmalarını ve iş parçacığı sorunlarını saniyeler içinde yakalar.
.

> Duman testleri, **tamamının** yerini tutmaz;
> [Ders 3'teki](../lesson-3-agent-evals/README.md) değerlendirmelere tamamlayıcıdır. Duman testleri şu soruları
> yanıtlar: *"Ajan erişilebilir mi, yanıt veriyor mu ve temel istem beklentilerini karşılıyor mu?"*;
> değerlendirmeler ise şunu yanıtlar: *"Yanıt ne kadar iyi?"*. Her dağıtımda düşük maliyetli kapıyı çalıştırın.

### Test edilenler

Katalog burada bulunur: [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ve ajanın üç alanını, ayrıca istemlere bağlılığı ve çok turlu iş parçacığı kullanımını sınar:

| Test | Doğruladığı şey |
|------|------------------|
| `reachability` | Ajan, kapsam dahilinde ve boş olmayan bir metinle yanıt veriyor |
| `employee-search` | Dosya arama alanı sağlıklı bir `200` (yanıt döndürür; yanıt verilere bağlıdır) |
| `learning-path` | Öğrenme alanı konuyu yansıtır ve yol biçiminde bir yanıt üretir |
| `coding-assistance` | Kodlama alanı, kod biçiminde bir Python yanıtı döndürür |
| `prompt-adherence-offtopic` | Konu dışı istek ayrıntılı yanıtlanmak yerine başka yöne yönlendirilir |
| `threading-turn-1/2` | Konuşma durumu, turlar arasında şu bileşen aracılığıyla korunur: `previous_response_id` |

### CI'da çalıştırma

Buradaki iş akışının [`.github/workflows/smoke-test-hosted-agent.yml`](../../../.github/workflows/smoke-test-hosted-agent.yml)
iki işi vardır:

- **`static`** — her çekme isteğinde ve push işleminde çalışan, Azure gerektirmeyen hızlı bir kapı:
  tüm Python kaynaklarını derler (`py_compile`) ve Markdown bağlantılarını denetler. Gizli bilgi
  gerekmez; bu nedenle çatallanmış depolardaki PR'larda da çalışır.
- **`smoke`** — aşağıdaki Azure bağlantılı duman testi. İsteğe bağlı olarak çalışır:
  (Actions → **Agent CI (statik + duman testi)** → İş akışını çalıştır) ve dağıtım
  iş akışınızdan sonra zincirleme çalıştırılabilir.

Duman testi işi için bu depo **değişkenlerini** ve **gizli değerlerini** yapılandırın:

| Tür | Ad | Değer |
|------|------|-------|
| Değişken | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Değişken | `HOSTED_AGENT_NAME` | Dağıtılan ajan adı (örn. `dev-onboarding` — dağıtımınızla eşleşmelidir) |
| Gizli değer | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC federasyonlu kimlik `azure/login` |

Çalıştırıcı kimliği, **`Azure AI User`** rolüne **Foundry projesi kapsamı düzeyinde** sahip olmalıdır; böylece
Responses (ve konuşmalar) veri düzlemi uç noktalarını çağırabilir. Şu komutla bu rolü verin:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "Azure AI User" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Yerel olarak çalıştırma

Aynı kataloğu push etmeden önce çalıştırabilirsiniz. Kapsamı şu şekilde belirlenmiş bir veri düzlemi belirteci edinin:
`https://ai.azure.com/` ve çalıştırıcıyı dağıtımınıza yönlendirin:

```bash
# Audience MUST be https://ai.azure.com/ (cognitiveservices.azure.com tokens are rejected)
export FOUNDRY_TOKEN=$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)

git clone https://github.com/JFolberth/ai-smoketest && cd ai-smoketest
python runner.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file ../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Çıkış kodları: `0` tümü başarılı, `1` bir doğrulama başarısız oldu, `2` çalıştırıcı hatası (hatalı katalog / belirteç).

## Sorun Giderme

### Ajan yanıt vermiyor
- Barındırılan ajanın Microsoft Foundry'de dağıtıldığını ve çalıştığını doğrulayın
- öğesini denetleyin `HOSTED_AGENT_NAME` ve `HOSTED_AGENT_VERSION` dağıtımınızla eşleştiğinden emin olun

### Vektör deposu hataları
- öğesinin `VECTOR_STORE_ID` doğru ayarlandığından emin olun
- Vektör deposunda çalışan verilerinin bulunduğunu doğrulayın

### Kimlik doğrulama hataları
- komutunu çalıştırarak `az login` kimlik bilgilerini yenileyin
- Microsoft Foundry projesine erişiminiz olduğundan emin olun

## Kaynaklar

- [Microsoft Foundry Hosted Agents belgeleri](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [ChatKit tümleştirme örneği](https://github.com/microsoft/agent-framework/tree/main/python/samples/demos/chatkit-integration)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions ile Microsoft Foundry Ajanlarına Duman Testi Uygulama (blog yazısı)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)

---

## Sonraki Adımlar

Ajanınız Microsoft tarafından yönetilen altyapıda çalışır. Kurumsal üretim ortamına taşımak için —
verilerinin nerede bulunduğunu kontrol etme, (veri egemenliği, özel ağ oluşturma, kendi Azure kaynaklarınızı kullanma
Cosmos DB / Storage / AI Search) ve araçlarını yönetme konularında bilgi edinmek için şu derse devam edin:
**[Ders 5: Üretim Ortamında Barındırılan Ajanlar](../lesson-5-hosted-agents-production/README.md)**, bu ders
arasındaki temel farkı **Hosted Agents** ve **Capability Hosts**.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->