# سبق 4: Microsoft Foundry Hosted Agents + ChatKit کے ساتھ ایجنٹ کی تعیناتی

یہ سبق دکھاتا ہے کہ ٹولز استعمال کرنے والے ایجنٹ کو Microsoft Foundry میں hosted agent کے طور پر کیسے تعینات کیا جائے، اور اس کے ساتھ تعامل کے لیے ChatKit پر مبنی فرنٹ اینڈ کیسے بنایا جائے۔

## آرکیٹیکچر

Hosted agent ایک **واحد `DevOnboardingAgent`** (پر چلنے والا ایجنٹ ہے `gpt-5.1`) جو دو hosted tools استعمال کرکے ڈویلپرز کی آن بورڈنگ سے متعلق سوالات کے جواب دیتا ہے: ایک **File Search** ٹول جو ملازمین کی ڈائریکٹری کے ویکٹر اسٹور پر کام کرتا ہے، اور **Microsoft Learn MCP** ٹول۔ ChatKit React فرنٹ اینڈ، FastAPI بیک اینڈ سے بات کرتا ہے، جو Foundry کے ذریعے ایجنٹ کو کال کرتا ہے **Responses API**.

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

## ضروریات

1. **Microsoft Foundry پروجیکٹ** ایسے خطے میں جہاں hosted agents اور آپ کے استعمال کردہ ٹولز کی معاونت ہو
   (کورس میں North Central US مثال کے طور پر استعمال ہوتا ہے؛ دیکھیں [موجودہ دستیابی](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** تصدیق شدہ (`az login`)
3. **Azure Developer CLI** (`azd`) تجویز کردہ تعیناتی کے لیے Microsoft Foundry ایکسٹینشن کے ساتھ
4. **Python 3.13** hosted runtime کے لیے (ChatKit Python 3.12 کو بھی سپورٹ کرتا ہے)، اور **Node.js 22.12+** Vite کے لیے
5. ایک `gpt-5.1` تعیناتی اور ملازمین کی ڈائریکٹری کا ویکٹر اسٹور **اسی پروجیکٹ میں**. ضرورت پڑنے پر استعمال کریں [کورس کا ویکٹر اسٹور سیٹ اپ اسکرپٹ](../../../setup_vector_store.py) .
6. ایجنٹ کی شناخت کے لیے تعیناتی اور مناسب ماڈل اور ٹول تک رسائی کی خاطر **Foundry Project Manager** کردار۔ دیکھیں [hosted agent کی اجازتیں](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## فوری آغاز

> **Hosted agent کیوں؟?** Prompt agent کے ذریعے Foundry ماڈل، ہدایات
> اور معاونت یافتہ ٹولز کی ترتیب چلاتا ہے؛ hosted agent آپ کا اپنا کوڈ اور فریم ورک چلاتا ہے۔
> اس کورس میں Microsoft Agent Framework کی آرکیسٹریشن، انحصارات اور مستقبل کے
> handoffs کی ملکیت آپ کے پاس رہتی ہے، جبکہ Foundry ہوسٹنگ سنبھالتا ہے۔
> ذیل کی تعیناتی ایک ٹول استعمال کرنے والے آن بورڈنگ ایجنٹ سے شروع ہوتی ہے، اس مکمل ملٹی ایجنٹ
> ورک فلو سے نہیں جو اسباق 2–3 میں ہے۔
> دوبارہ دیکھیں [سبق 1 میں ایجنٹ کی قسم کا انتخاب](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> اپنے منظرنامے کے لیے runtime منتخب کرنے سے پہلے۔

### 1. ماحول کے متغیرات سیٹ اپ کریں

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Hosted Agent تعینات کریں

**آپشن A: سورس کو اس کے ذریعے تعینات کریں `azd` (تجویز کردہ؛ Docker یا registry درکار نہیں).** شروع کریں
`lesson-4-agentdeployment`. منشور موجودہ پروجیکٹ اور ماڈل استعمال کرتا ہے؛ صرف اس نمونے کو چلانے کے لیے
نیا پروجیکٹ نہ بنائیں۔ `azd` 1.40.2 اور `azure.ai.agents` 1.3.1
ایکسٹینشن کے ساتھ، غیر تعاملی Python scaffold بطورِ طے شدہ کوڈ تعیناتی استعمال کرتا ہے۔ یہاں ٹیمپلیٹ
پہلے ہی اسے منتخب کرتا ہے: `codeConfiguration` Python 3.13 بتاتا ہے اور `main.py`. `azd deploy` اپ لوڈ کرتا ہے
ریموٹ build کے لیے سورس؛ یہ **نہیں** ساتھ موجود Dockerfile کو build کرتا۔ سروس کا
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) ورچوئل ماحول، `.env` فائلوں اور
دیگر مقامی اجزا کو اپ لوڈ سے خارج کرتا ہے۔ تعیناتیوں اور invocation پر چارجز لگ سکتے ہیں۔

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

کے لیے نئی ہدف ڈائریکٹری استعمال کریں `init`؛ بعد کے `azd` کمانڈز چلائیں اور اسی
ابتدائی کاپی میں ایجنٹ کی تبدیلیاں کریں۔ پروجیکٹ کا **resource ID** استعمال کریں `--project-id`کے لیے، اس کے HTTPS API endpoint کے بجائے۔
تعیناتی یہ پڑھتی ہے `azd` ماحول، **نہ کہ** آپ کا سبق `.env`. Foundry inject کرتا ہے `FOUNDRY_PROJECT_ENDPOINT`;
منشور ماڈل اور ویکٹر اسٹور کی قدریں فراہم کرتا ہے۔ انتظار کریں، یہاں تک کہ آپ کا ورژن یہ دکھائے
**فعال**, پھر سیٹ کریں `HOSTED_AGENT_NAME` سبق میں `.env` کو **تعینات کردہ ایجنٹ کا نام**
سے `show`. کسی اور کا ایجنٹ نام دوبارہ استعمال کرنے سے اس کے ایجنٹ کا ایک ورژن بن جائے گا۔
endpoint، session فائلوں اور لاگز کا معائنہ کرنے کے لیے دیکھیں [تعینات کردہ hosted agent چلائیں
ایجنٹ](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
دیکھیں [Agent Framework کے ساتھ ہوسٹنگ](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**آپشن B: اپنا Linux کنٹینر رجسٹر کریں.** موجودہ registry استعمال کریں۔ آپ کو push رسائی درکار ہے
اور Foundry پروجیکٹ کی managed identity کو یہ اجازت درکار ہے **AcrPull** (یا **Container Registry Repository
Reader** ABAC فعال registry پر). دیکھیں [کنٹینر کی ضروریات اور اجازتیں](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
سیٹ کریں `IMAGE_URI` سبق میں `.env` کو registry login server، repository اور منفرد tag پر۔
سے `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry ہر رجسٹر کردہ ورژن خودکار طور پر فراہم کرتا ہے۔ اختیاری [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
صرف ACR اور resource group بناتا ہے؛ یہ Foundry کو کنفیگر نہیں کرتا اور نہ ہی registry کے کردار تفویض کرتا ہے۔

### 3. ChatKit بیک اینڈ شروع کریں

ایک **repository کی جڑ میں نئے ٹرمینل**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

سرور لوڈ کرتا ہے `../.env`. مقامی تیاری جانچنے کے لیے ملاحظہ کریں `http://127.0.0.1:8001/health` ،
Foundry کو کال کیے بغیر۔ پیغام بھیجنے پر یہ آپ کی ڈویلپر شناخت اور نام زد ایجنٹ کی ڈیفالٹ ریلیز استعمال کرتا ہے
۔ ChatKit اپنی مقامی SQLite گفتگو کی نقل رکھتا ہے اور ہر دور کے ساتھ حالیہ پیغامات بھیجتا ہے۔
ہر دور کے ساتھ۔

### 4. ChatKit فرنٹ اینڈ شروع کریں

ایک اور **repository کی جڑ میں نئے ٹرمینل**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

کھولیں `http://localhost:3000`. Vite پراکسی کرتا ہے `/chatkit` کو `127.0.0.1:8001`؛ اگر آپ
بیک اینڈ پورٹ تبدیل کریں تو Vite شروع کرتے وقت سیٹ کریں `BACKEND_URL` . دونوں سرورز **صرف ایک صارف کے لیے مقامی ڈیمو ہیں**.
پراکسی یا بیک اینڈ کو دوسرے صارفین کے لیے دستیاب نہ کریں۔ پروڈکشن کے لیے توثیق، صارف کے لیے مخصوص
اسٹور سیاق، same-origin `/chatkit` روٹ، اور رجسٹرڈ عوامی `VITE_CHATKIT_API_DOMAIN_KEY`
فرنٹ اینڈ build کے وقت درکار ہے۔ براؤزر کو OpenAI ChatKit CDN تک رسائی بھی چاہیے۔

### 5. ایپلیکیشن آزمائیں

کھولیں `http://localhost:3000` اپنے براؤزر میں اور یہ سوالات آزمائیں:

**ملازمین کی تلاش:**
- "میں یہاں نیا ہوں! کیا کسی نے Microsoft میں کام کیا ہے؟"
- "کسے Azure Functions کا تجربہ ہے؟"

**سیکھنے کے وسائل:**
- "Kubernetes کے لیے سیکھنے کا راستہ بنائیں"
- "کلاؤڈ آرکیٹیکچر کے لیے مجھے کون سے سرٹیفیکیشن لینے چاہییں؟"

**کوڈنگ میں مدد:**
- "CosmosDB سے منسلک ہونے کے لیے Python کوڈ لکھنے میں میری مدد کریں"
- "مجھے Azure Function بنانے کا طریقہ دکھائیں"

**دو ٹولز پر مشتمل سوالات:**
- "میں کلاؤڈ انجینئر کے طور پر کام شروع کر رہا ہوں۔ مجھے کس سے رابطہ کرنا چاہیے اور کیا سیکھنا چاہیے؟"

## پروجیکٹ کی ساخت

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

## ایجنٹ اور اس کے ٹولز

Hosted agent ایک **واحد ایجنٹ** (`DevOnboardingAgent`ہے، جس کی تعریف `hosted-agent/main.py`) میں کی گئی ہے اور جو آن بورڈنگ کے تین شعبوں کو سنبھالتا ہے۔ الگ ذیلی ایجنٹس کی آرکیسٹریشن کرنے کے بجائے، یہ ہر صلاحیت کو بطور ٹول فراہم کرتا ہے (یا براہِ راست ماڈل پر انحصار کرتا ہے):

| صلاحیت | اسے کیسے سنبھالا جاتا ہے | ٹول |
|-----------|------------------|------|
| **ملازمین کی تلاش اور رابطے** | ملازمین کی ڈائریکٹری کے ویکٹر اسٹور پر Foundry hosted File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **تعلیم اور تربیت** | Microsoft Learn MCP سرور (hosted MCP ٹول) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **کوڈنگ میں معاونت** | اسے سنبھالتا ہے `gpt-5.1` ماڈل براہِ راست — کوئی بیرونی ٹول نہیں | — |

ایجنٹ بنایا گیا ہے `Agent(client=client, ...)` اور اسے 8088 پورٹ پر چلایا جاتا ہے، اس کے ساتھ
`ResponsesHostServer(agent).run()`. ہوسٹ اڈاپٹر Responses کی ہسٹری سنبھالتا ہے؛ اندرونی ماڈل
کلائنٹ بھی الگ نقل محفوظ نہیں کرتا۔

> **ڈیزائن نوٹ.** اس سبق کے ابتدائی مسودوں میں `HandoffBuilder` ملٹی ایجنٹ ورک فلو (Triage → ماہرین)استعمال کیا گیا تھا۔ جاری کردہ ایجنٹ ایک واحد ٹول استعمال کرنے والا ایجنٹ ہے، جو آن بورڈنگ طرز کے سوال و جواب کے لیے تعینات کرنا اور اس کے رویے کو سمجھنا آسان بناتا ہے۔ ملٹی ایجنٹ آرکیسٹریشن اور handoffs کی مثال کے لیے سبق 2 اور سبق 3 دیکھیں۔

## Hosted Agent کی ابتدائی جانچ (CI گیٹ)

Hosted agent کو "کامیابی سے" تعینات کرنے سے صرف یہ ثابت ہوتا ہے کہ کنٹرول پلین نے
تعریف قبول کر لی—اس سے **یہ** ثابت نہیں ہوتا کہ ایجنٹ حقیقتاً جواب دیتا ہے۔ کوئی گم شدہ انحصار،
غلط ماڈل routing، یا میعاد ختم شدہ کنکشن ایجنٹ کو بظاہر کامیاب مگر خاموش بنا سکتا ہے۔

اس سبق میں ایک ہلکا پھلکا **smoke test** شامل ہے، جو تعیناتی کے بعد تیز اور کم خرچ
گیٹ کے طور پر کام کرتا ہے۔ یہ [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action استعمال کرکے ایجنٹ کے Foundry **Responses** endpoint پر POST کے ذریعے prompts بھیجتا ہے
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
اور واپس آنے والے متن کی پڑتال کرتا ہے۔ یہ ٹوٹی ہوئی تعیناتیوں، توثیق کی خرابیوں،
system-prompt میں غیر ارادی تبدیلی اور threading کی خرابیوں کو چند سیکنڈ میں پکڑ لیتا ہے۔

> Smoke tests **نہیں ہیں** میں مکمل evaluations کا متبادل
> [سبق 3](../lesson-3-agent-evals/README.md) — بلکہ ان کے ساتھ معاون ہیں۔ Smoke tests یہ
> جواب دیتے ہیں کہ *"کیا ایجنٹ دستیاب ہے، جواب دے رہا ہے، اور بنیادی prompt توقعات پر پورا اترتا ہے?"*;
> جبکہ evaluations یہ جواب دیتی ہیں کہ *"جواب کتنا اچھا ہے?"*. یہ کم خرچ گیٹ ہر تعیناتی پر چلائیں۔

### کیا ٹیسٹ کیا جاتا ہے

کیٹلاگ یہاں موجود ہے [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
اور ایجنٹ کے تینوں شعبوں کے ساتھ prompt کی پابندی اور متعدد ادوار کی threading کو آزماتا ہے:

| ٹیسٹ | یہ کیا جانچتا ہے |
|------|------------------|
| `reachability` | ایجنٹ غیر خالی، موضوع سے متعلق متن کے ساتھ جواب دیتا ہے |
| `employee-search` | File-search شعبہ درست `200` (جواب دیتا ہے (جواب کا انحصار ڈیٹا پر ہے)) |
| `learning-path` | تعلیمی شعبہ موضوع دہراتا ہے اور راستے کی طرز کا جواب دیتا ہے |
| `coding-assistance` | کوڈنگ شعبہ Python کے کوڈ جیسا جواب دیتا ہے |
| `prompt-adherence-offtopic` | جواب میں کیک کی ترکیب کی مخصوص اصطلاحات نہیں آتیں؛ یہ معیار کی جانچ نہیں بلکہ ایک بالواسطہ پیمانہ ہے |
| `threading-turn-1/2` | گفتگو کی حالت ادوار کے دوران برقرار رہتی ہے، بذریعہ `previous_response_id` |

### اسے CI میں چلائیں

یہ [Foundry کورس کی تصدیقی ورک فلو](../../../.github/workflows/smoke-test-hosted-agent.yml)
Python کے رویے، فرنٹ اینڈ builds، تعیناتی کی پیکیجنگ اور دستاویزات کی جانچ Azure
اکاؤنٹ کے بغیر کرتا ہے۔ دیکھیں [نمونوں کی توثیق](../README.md#validate-the-samples) مقامی کمانڈز کے لیے۔
Azure سے منسلک smoke test الگ ہے: Actions میں منتخب کریں **Foundry کورس کی توثیق → ورک فلو چلائیں
ورک فلو** پر `main`منتخب کریں `hosted` اور اسے کسی موجودہ ایجنٹ کی طرف بھیجیں۔ یہ قابلِ بلنگ prompts بھیجتا ہے؛
یہ وسائل تعینات نہیں کرتا۔

اس repository کے **متغیرات** اور **راز** smoke job کے لیے کنفیگر کریں:

| قسم | نام | قدر |
|------|------|-------|
| متغیر | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| متغیر | `HOSTED_AGENT_NAME` | تعینات کردہ ایجنٹ کا نام (مثلاً `dev-onboarding` — اسے آپ کی تعیناتی سے مطابقت رکھنا چاہیے) |
| راز | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC فیڈریٹڈ شناخت برائے `azure/login` |

Runner کی شناخت کو یہ کردار درکار ہے **Foundry User** پر **Foundry پروجیکٹ کے دائرۂ کار میں** اس
نمونے کی Responses اور conversation کارروائیوں کے لیے۔ پہلے اس کردار کا نام **Azure AI User**;
تھا؛ اس کا role ID تبدیل نہیں ہوا۔ نام کی تبدیلی کے دوران role ID استعمال کریں:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### اسے مقامی طور پر چلائیں

push کرنے سے پہلے یہی کیٹلاگ چلایا جا سکتا ہے۔ data-plane token حاصل کریں جس کا دائرۂ کار
`https://ai.azure.com/` ہو، اور runner کو اپنی تعیناتی کی طرف بھیجیں:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Exit codes: `0` سب کامیاب، `1` ایک assertion ناکام، `2` runner میں خرابی (غلط کیٹلاگ / token).

## کیا چیز توثیق کی گئی ہے

10 دسمبر 2026 کو ایک عارضی Microsoft Foundry پروجیکٹ کے خلاف جانچ کی گئی، جس میں `gpt-5.1` تعیناتی تھی۔

| مرحلہ | نتیجہ |
|------|--------|
| `setup_vector_store.py` انڈیکسنگ کا انتظار کرتا ہے، پھر ایجنٹ ملازمین کی ڈائریکٹری سے متعلق سوالات کے جواب دیتا ہے | لائیو چلائیں |
| مقامی طور پر Hosted agent چلائیں: ڈائریکٹری سے مستند جواب اور کوڈنگ کا جواب | لائیو چلائیں |
| آپشن A سورس تعیناتی، `show`, `doctor`, ایک session میں دو invocations جو پہلی باری کی بات یاد رکھتے ہیں | کے پہلے build کے ساتھ لائیو چلائیں `azure.ai.agents` ایکسٹینشن (beta.22) اور پھر `azd` 1.40.2 کے ساتھ، اور `azure.ai.agents` 1.3.1 |
| میں smoke cases `hosted-agent/tests/smoke-tests.json` تعینات کردہ ایجنٹ کے خلاف | پہلی بار 7 میں سے 6 ٹیسٹ کامیاب ہوئے کیونکہ ایجنٹ نے موضوع سے ہٹ کر درخواست کا جواب دیا۔ دائرۂ کار سے متعلق ہدایات `main.py` کو مزید سخت کیا گیا، پھر دوبارہ چلانے پر دونوں toolchains میں 7 میں سے 7 کامیاب ہوئے |
| تعینات کردہ ایجنٹ کے خلاف ChatKit بیک اینڈ: streamed جواب، دوبارہ شروع کرنے کے بعد گفتگو کی بحالی | صرف پہلے ایکسٹینشن build کے ساتھ لائیو چلائیں۔ فرنٹ اینڈ build کیا گیا، براؤزر کے ذریعے نہیں چلایا گیا |
| `azd ai agent delete --force` | لائیو چلائیں؛ ایجنٹ اور اس کے ورژن ہٹا دیے گئے |
| آف لائن ٹیسٹس (`hosted-agent` 2, `chatkit-server` 4)، کنٹینر بلڈ اور `/readiness` پروب | ٹیسٹس اور کنٹینر بلڈ مقامی طور پر کامیاب ہوتے ہیں؛ `/readiness` HTTP 200 واپس کرتا ہے اور Docker ہیلتھ چیک کامیاب ہوتا ہے۔ یہ پل ریکویسٹ CI چیکس کے طور پر کنفیگر ہیں؛ دوبارہ لکھی گئی ورک فلو ابھی GitHub پر نہیں چلی |

**نہیں چلایا گیا:** آپشن B (`deploy.py` اپنی رجسٹری میں امیج پش کرنا اور اسے رجسٹر کرنا)،
دستی GitHub Actions اسموک جاب، اور GitHub پر ہوسٹ کردہ CI کنٹینر بلڈ۔

## مسائل کا حل

### ایجنٹ جواب نہیں دے رہا
- تصدیق کریں کہ hosted agent تعینات ہے اور Microsoft Foundry میں چل رہا ہے
- چیک کریں کہ `HOSTED_AGENT_NAME` آپ کی deployment سے مطابقت رکھتا ہے اور release version **فعال**

### ویکٹر اسٹور کی خرابیاں
- یقینی بنائیں کہ `VECTOR_STORE_ID` درست طور پر سیٹ ہے
- تصدیق کریں کہ ویکٹر اسٹور میں ملازمین کا ڈیٹا موجود ہے

### تصدیق کاری کی خرابیاں
- چلائیں `az login` اسناد تازہ کرنے کے لیے
- یقینی بنائیں کہ آپ کو Microsoft Foundry پروجیکٹ تک رسائی حاصل ہے

## وسائل

- [Microsoft Foundry کے hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit کے self-hosted نمونے](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions کے ساتھ Microsoft Foundry Agents کا اسموک ٹیسٹ (بلاگ)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service کا جائزہ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service میں پرامپٹ ایجنٹس](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [پرامپٹ ایجنٹس کے ساتھ Microsoft Copilot harness استعمال کریں (پیش نظارہ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness کا اعلان اور hosted agents کی لچک](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio میں Microsoft Copilot harness سے تقویت یافتہ ایجنٹس](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot کے لیے declarative اور custom engine ایجنٹس کا موازنہ کریں](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service کے ساتھ Microsoft Agent Framework کا انضمام](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry میں کردار پر مبنی رسائی کا کنٹرول](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## اگلے اقدامات

کسی **مخصوص ٹیسٹ ایجنٹ**, چلانے کے لیے `azd ai agent show --output json` ابتدائی طور پر تیار کردہ کاپی میں
چلانے سے پہلے نام کی تصدیق کریں `azd ai agent delete --force`۔ یہ حذف کرتا ہے **تمام ورژنز**
اور ایجنٹ کے سیشن ختم کر دیتا ہے۔ کسی بھی ٹیسٹ گفتگو، employee-directory
ویکٹر اسٹور **اور اس کی علیحدہ اپ لوڈ کردہ سورس فائل کو** صرف اسی صورت میں ہٹائیں اگر آپ نے انہیں اس مشق کے لیے بنایا ہو۔
اپنی بنائی ہوئی کوئی بھی تصاویر ہٹا دیں۔ مخصوص لیب
ریسورس گروپ صرف اس بات کی تصدیق کے بعد حذف کریں کہ اس میں کوئی مشترکہ پروجیکٹ، ماڈل یا ڈیٹا موجود نہیں ہے۔
مقامی سرورز بند کریں اور حذف کریں `chatkit-server/chatkit_onboarding.db` اگر آپ کو اس کا ٹرانسکرپٹ درکار نہ ہو۔

آپ کا ایجنٹ Microsoft کے زیر انتظام انفراسٹرکچر پر چلتا ہے۔ اسے انٹرپرائز پروڈکشن میں لے جانے کے لیے —
یہ کنٹرول کرتے ہوئے کہ اس کا ڈیٹا کہاں محفوظ ہے (ڈیٹا کی خودمختاری، نجی نیٹ ورکنگ، اپنا Azure ساتھ لانا
Cosmos DB / Storage / AI Search) اور اس کے ٹولز کا نظم و نسق — آگے جاری رکھیں
**[سبق 5: پروڈکشن Hosted Agents](../lesson-5-hosted-agents-production/README.md)**, جو
کے درمیان اہم فرق واضح کرتا ہے **Hosted Agents** اور **Capability Hosts**.

ایجنٹ تعینات ہونے کے بعد، آپ اسے [routines کے ذریعے مقررہ شیڈول پر بھی چلا سکتے ہیں](../lesson-10-routines/README.md)
(پیش نظارہ) اور [پروڈکشن میں اس کی نگرانی کر سکتے ہیں](../lesson-12-production-monitoring/README.md).
اسموک ٹیسٹس اور evaluations کے ذریعے تبدیلیوں کو جانچنے، پھر آزمودہ ورژن کو آگے بڑھانے کے لیے دیکھیں
[سبق 13: CI/ایجنٹس کے لیے CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->