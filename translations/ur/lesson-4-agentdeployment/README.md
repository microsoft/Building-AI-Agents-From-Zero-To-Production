# سبق 4: Microsoft Foundry Hosted Agents + ChatKit کے ساتھ ایجنٹ کی تعیناتی

یہ سبق دکھاتا ہے کہ ٹول استعمال کرنے والے ایجنٹ کو Microsoft Foundry پر hosted agent کے طور پر کیسے تعینات کیا جائے اور اس کے ساتھ تعامل کے لیے ChatKit پر مبنی فرنٹ اینڈ کیسے بنایا جائے۔

## آرکیٹیکچر

Hosted agent ایک **واحد `DevOnboardingAgent`** (پر چلنے والا ایجنٹ ہے `gpt-5.1`) جو دو hosted ٹولز استعمال کرکے ڈویلپرز کی آن بورڈنگ سے متعلق سوالات کے جواب دیتا ہے: ایک **File Search** ٹول، جو ملازمین کی ڈائریکٹری کے ویکٹر اسٹور پر کام کرتا ہے، اور **Microsoft Learn MCP** ٹول۔ ChatKit React فرنٹ اینڈ ایک FastAPI بیک اینڈ سے رابطہ کرتا ہے، جو Foundry کے ذریعے ایجنٹ کو کال کرتا ہے **Responses API**.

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

## پیشگی تقاضے

1. **Microsoft Foundry پروجیکٹ** ایسے ریجن میں جو hosted agents اور آپ کے زیرِ استعمال ٹولز کو سپورٹ کرتا ہو
   (اس کورس کی مثال میں North Central US استعمال کیا گیا ہے؛ [موجودہ دستیابی](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** میں توثیق شدہ (`az login`)
3. **Azure Developer CLI** (`azd`) تجویز کردہ تعیناتی کے لیے Microsoft Foundry ایکسٹینشن کے ساتھ
4. **Python 3.13** hosted runtime کے لیے (ChatKit Python 3.12 کو بھی سپورٹ کرتا ہے)، اور **Node.js 22.12+** Vite کے لیے
5. ایک `gpt-5.1` تعیناتی اور ملازمین کی ڈائریکٹری کا ویکٹر اسٹور **اسی پروجیکٹ میں**. اگر ضرورت ہو تو [کورس کی ویکٹر اسٹور سیٹ اپ اسکرپٹ](../../../setup_vector_store.py) استعمال کریں۔
6. آپ کو **Foundry Project Manager** رول درکار ہے تاکہ تعیناتی کی جا سکے، نیز ایجنٹ کی شناخت کے لیے مناسب ماڈل اور ٹول تک رسائی بھی۔ دیکھیں [hosted agent کی اجازتیں](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## فوری آغاز

> **Hosted agent کیوں؟?** Prompt agent، Foundry کو ماڈل، ہدایات
> اور معاون ٹولز کی ترتیب چلانے دیتا ہے؛ جبکہ hosted agent آپ کا اپنا کوڈ اور فریم ورک چلاتا ہے۔
> یہ کورس Microsoft Agent Framework کی آرکیسٹریشن، انحصارات اور مستقبل کے
> ہینڈ آفس پر اپنا اختیار برقرار رکھتا ہے، جبکہ میزبانی Foundry کے زیرِ انتظام ہوتی ہے۔
> ذیل کی تعیناتی کا آغاز ایک ٹول استعمال کرنے والے آن بورڈنگ ایجنٹ سے ہوتا ہے، نہ کہ اس مکمل ملٹی ایجنٹ
> ورک فلو سے جو اسباق 2–3 میں ہے۔
> اپنے منظرنامے کے لیے رن ٹائم منتخب کرنے سے پہلے [سبق 1 میں ایجنٹ کی قسم کا انتخاب](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> دوبارہ دیکھیں۔

### 1. ماحول کے متغیرات ترتیب دیں

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Hosted Agent تعینات کریں

**آپشن A: سورس کو `azd` (کے ساتھ تعینات کریں؛ Docker یا رجسٹری کی ضرورت نہیں).** آغاز کریں
`lesson-4-agentdeployment`. مینی فیسٹ موجودہ پروجیکٹ اور ماڈل استعمال کرتا ہے؛ صرف اس نمونے کو چلانے کے لیے
نیا پروجیکٹ فراہم نہ کریں۔ `azd` 1.40.2 اور `azure.ai.agents` 1.3.1
ایکسٹینشن کے ساتھ، غیر تعاملی Python اسکیفولڈ بطورِ ڈیفالٹ کوڈ کی تعیناتی اختیار کرتا ہے۔ یہاں ٹیمپلیٹ
پہلے ہی اسے منتخب کرتا ہے: `codeConfiguration` Python 3.13 متعین کرتا ہے اور `main.py`. `azd deploy` اپ لوڈ کرتا ہے
ریموٹ بلڈ کے لیے سورس؛ یہ ساتھ موجود Dockerfile کو **نہیں** بناتا۔ سروس کی
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) اپ لوڈ سے ورچوئل انوائرمنٹ، `.env` فائلوں اور
دیگر مقامی اجزا کو خارج کرتی ہے۔ تعیناتیوں اور انووکیشنز پر چارجز لگ سکتے ہیں۔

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

کے لیے ایک نئی ٹارگٹ ڈائریکٹری استعمال کریں `init`؛ بعد میں `azd` کمانڈز چلائیں اور ایجنٹ میں تبدیلیاں اسی
ابتدائی طور پر ترتیب دی گئی نقل میں کریں۔ پروجیکٹ کا **ریسورس ID** استعمال کریں `--project-id`، اس کا HTTPS API اینڈ پوائنٹ نہیں۔
تعیناتی `azd` ماحول کو پڑھتی ہے، **نہ کہ** آپ کے سبق کے `.env`. Foundry شامل کرتا ہے `FOUNDRY_PROJECT_ENDPOINT`;
مینی فیسٹ ماڈل اور ویکٹر اسٹور کی قدریں فراہم کرتا ہے۔ انتظار کریں کہ آپ کا ورژن یہ حالت دکھائے
**فعال**, پھر سبق میں `HOSTED_AGENT_NAME` کو اس پر سیٹ کریں `.env` تعینات کردہ ایجنٹ کے **نام**
سے `show`. کسی اور کا ایجنٹ نام دوبارہ استعمال کرنے سے اس کے ایجنٹ کا نیا ورژن بن جائے گا۔
اینڈ پوائنٹ، سیشن فائلوں اور لاگز کا معائنہ کرنے کے لیے دیکھیں [تعینات شدہ hosted
ایجنٹ کو چلانا](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
دیکھیں [Agent Framework کے ساتھ میزبانی](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**آپشن B: اپنا Linux کنٹینر رجسٹر کریں.** موجودہ رجسٹری استعمال کریں۔ آپ کو پُش کی اجازت درکار ہے
اور Foundry پروجیکٹ کی managed identity کو **AcrPull** (یا **Container Registry Repository
Reader** ایک ABAC فعال رجسٹری پر). دیکھیں [کنٹینر کے تقاضے اور اجازتیں](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
سبق میں `IMAGE_URI` کو رجسٹری کے لاگ اِن سرور، ریپوزٹری اور منفرد ٹیگ پر سیٹ کریں۔ `.env` سے
Foundry ہر رجسٹر شدہ ورژن خودکار طور پر فراہم کرتا ہے۔ اختیاری `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

رجسٹری Bicep [صرف ACR اور ریسورس گروپ بناتا ہے؛ یہ Foundry کو ترتیب یا رجسٹری کے رولز تفویض نہیں کرتا۔](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
3. ChatKit بیک اینڈ شروع کریں

### ریپوزٹری کی روٹ میں ایک

نئے ٹرمینل میں **سرور لوڈ کرتا ہے**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

. مقامی تیاری جانچنے کے لیے `../.env`ملاحظہ کریں `http://127.0.0.1:8001/health` ، جو Foundry کو کال نہیں کرتا
جب آپ کوئی پیغام بھیجیں گے تو یہ آپ کی ڈویلپر شناخت اور نامزد ایجنٹ کی ڈیفالٹ ریلیز استعمال کرتا ہے۔
ChatKit اپنا مقامی SQLite ٹرانسکرپٹ رکھتا ہے اور ہر ٹرن کے ساتھ حالیہ پیغامات بھیجتا ہے۔
4. ChatKit فرنٹ اینڈ شروع کریں

### ایک اور

نئے ٹرمینل میں **ریپوزٹری کی روٹ پر**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

کھولیں `http://localhost:3000`. Vite پراکسی کرتا ہے `/chatkit` کو `127.0.0.1:8001`؛ اگر آپ
بیک اینڈ پورٹ تبدیل کریں تو Vite شروع کرتے وقت سیٹ کریں `BACKEND_URL` . دونوں سرور **صرف ایک صارف کے لیے مقامی ڈیمو ہیں**.
بیک اینڈ صرف عین اسی براؤزر اوریجن سے `/chatkit` درخواستیں قبول کرتا ہے
`http://localhost:3000` کے ساتھ `application/json` مواد کی قسم۔ غائب،
`null`، یا مختلف Origin والی درخواستیں مسترد کر دی جاتی ہیں، بشمول اوریجن کے بغیر کمانڈ لائن API کالز۔
براؤزر کی یہ درخواست جانچیں توثیق نہیں ہیں۔
پراکسی یا بیک اینڈ کو دوسرے صارفین کے لیے دستیاب نہ کریں۔ پروڈکشن میں توثیق، صارف کے لیے مخصوص
اسٹور کا سیاق و سباق، same-origin `/chatkit` روٹ، اور فرنٹ اینڈ کی تعمیر کے وقت رجسٹر شدہ عوامی `VITE_CHATKIT_API_DOMAIN_KEY`
درکار ہے۔ براؤزر کو OpenAI ChatKit CDN تک رسائی بھی چاہیے۔

### 5. ایپلیکیشن کی جانچ کریں

کھولیں `http://localhost:3000` اپنے براؤزر میں اور یہ سوالات آزمائیں:

**ملازم کی تلاش:**
- "میں یہاں نیا ہوں! کیا کسی نے Microsoft میں کام کیا ہے؟"
- "Azure Functions کا تجربہ کس کے پاس ہے؟"

**سیکھنے کے وسائل:**
- "Kubernetes کے لیے سیکھنے کا راستہ بنائیں"
- "کلاؤڈ آرکیٹیکچر کے لیے مجھے کون سے سرٹیفیکیشن حاصل کرنے چاہییں؟"

**کوڈنگ میں مدد:**
- "CosmosDB سے رابطہ قائم کرنے کے لیے Python کوڈ لکھنے میں میری مدد کریں"
- "مجھے دکھائیں کہ Azure Function کیسے بناتے ہیں"

**دو ٹولز پر محیط سوالات:**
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

Hosted agent ایک **واحد ایجنٹ** (`DevOnboardingAgent`ہے، جس کی تعریف `hosted-agent/main.py`) میں کی گئی ہے اور جو آن بورڈنگ کے تین شعبوں کو سنبھالتا ہے۔ الگ ذیلی ایجنٹس کی آرکیسٹریشن کرنے کے بجائے، یہ ہر صلاحیت کو ایک ٹول کے طور پر فراہم کرتا ہے (یا براہِ راست ماڈل پر انحصار کرتا ہے):

| صلاحیت | اسے کیسے سنبھالا جاتا ہے | ٹول |
|-----------|------------------|------|
| **ملازمین کی تلاش اور رابطے** | ملازمین کی ڈائریکٹری کے ویکٹر اسٹور پر Foundry کا hosted File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **سیکھنا اور تربیت** | Microsoft Learn MCP سرور (hosted MCP ٹول) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **کوڈنگ میں مدد** | اسے براہِ راست `gpt-5.1` ماڈل سنبھالتا ہے — کوئی بیرونی ٹول نہیں | — |

ایجنٹ کو بنایا گیا ہے `Agent(client=client, ...)` اور اسے پورٹ 8088 پر چلایا جاتا ہے، ساتھ
`ResponsesHostServer(agent).run()`. ہوسٹ اڈاپٹر Responses کی ہسٹری سنبھالتا ہے؛ اندرونی ماڈل
کلائنٹ علیحدہ نقل شدہ ٹرانسکرپٹ محفوظ نہیں کرتا۔

> **ڈیزائن نوٹ.** اس سبق کے ابتدائی مسودوں میں `HandoffBuilder` ملٹی ایجنٹ ورک فلو (استعمال کیا گیا تھا۔ ٹریائیج → ماہرین). جاری کردہ ایجنٹ ایک واحد ٹول استعمال کرنے والا ایجنٹ ہے، جسے آن بورڈنگ طرز کے سوال و جواب کے لیے تعینات کرنا اور سمجھنا آسان ہے۔ ملٹی ایجنٹ آرکیسٹریشن اور ہینڈ آفس کی مثال کے لیے سبق 2 اور سبق 3 دیکھیں۔

## Hosted Agent کی ابتدائی جانچ (CI گیٹ)

Hosted agent کی "کامیاب" تعیناتی صرف یہ ثابت کرتی ہے کہ کنٹرول پلین نے
تعریف قبول کی — یہ **ثابت** نہیں کرتی کہ ایجنٹ حقیقتاً جواب دیتا ہے۔ کوئی غائب انحصار،
غلط ماڈل روٹنگ، یا منقضی کنکشن ایک ایسے ایجنٹ کا باعث بن سکتا ہے جو کامیاب نظر آئے مگر خاموش ہو۔

اس سبق میں ایک ہلکا پھلکا **اسموک ٹیسٹ** شامل ہے، جو تعیناتی کے بعد تیز اور کم خرچ
گیٹ کے طور پر کام کرتا ہے۔ یہ [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action کے ذریعے ایجنٹ کے Foundry **Responses** اینڈ پوائنٹ پر POST پرامپٹس بھیجتا ہے
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
اور واپس آنے والے متن کی تصدیق کرتا ہے۔ یہ خراب تعیناتیوں، توثیق کی خرابیوں،
سسٹم پرامپٹ میں تبدیلی اور تھریڈنگ کی خرابی کو چند سیکنڈ میں پکڑ لیتا ہے۔

> اسموک ٹیسٹ **نہیں** ہیں اور
> [سبق 3](../lesson-3-agent-evals/README.md) میں موجود مکمل جائزوں کا متبادل نہیں — بلکہ ان کی تکمیل کرتے ہیں۔ اسموک ٹیسٹ
> یہ جانچتے ہیں *"کہ آیا ایجنٹ تک رسائی ممکن ہے، وہ جواب دیتا ہے، اور بنیادی پرامپٹ توقعات پر عمل کرتا ہے?"*;
> جبکہ جائزے یہ جانچتے ہیں *"کہ جواب کتنا اچھا ہے?"*. ہر تعیناتی پر یہ کم خرچ گیٹ چلائیں۔

### کیا جانچا جاتا ہے

کیٹلاگ یہاں موجود ہے [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
اور ایجنٹ کے تینوں شعبوں کے ساتھ پرامپٹ کی پابندی اور متعدد ٹرنز پر مشتمل تھریڈنگ کی جانچ کرتا ہے:

| ٹیسٹ | یہ کیا تصدیق کرتا ہے |
|------|------------------|
| `reachability` | ایجنٹ غیر خالی اور موضوع سے متعلق متن کے ساتھ جواب دیتا ہے |
| `employee-search` | فائل سرچ ڈومین صحت مند `200` (جواب دیتا ہے، جو ڈیٹا پر منحصر ہوتا ہے) |
| `learning-path` | سیکھنے کا ڈومین موضوع دہراتا ہے اور راستے کے انداز میں جواب تیار کرتا ہے |
| `coding-assistance` | کوڈنگ ڈومین ایسا Python جواب دیتا ہے جو کوڈ جیسا ہو |
| `prompt-adherence-offtopic` | جواب میں کیک کی مخصوص ترکیبوں کی اصطلاحات سے گریز کیا جاتا ہے؛ یہ معیار کی جانچ نہیں بلکہ ایک متبادل پیمانہ ہے |
| `threading-turn-1/2` | گفتگو کی حالت ٹرنز کے دوران برقرار رہتی ہے، اس کے ذریعے `previous_response_id` |

### اسے CI میں چلائیں

یہ [Foundry کورس کی توثیق کا ورک فلو](../../../.github/workflows/smoke-test-hosted-agent.yml)
Python کے رویّے، فرنٹ اینڈ بلڈز، تعیناتی کی پیکیجنگ اور دستاویزات کو Azure
اکاؤنٹ کے بغیر جانچتا ہے۔ دیکھیں [نمونوں کی توثیق](../README.md#validate-the-samples) مقامی کمانڈز کے لیے۔
Azure سے منسلک اسموک ٹیسٹ الگ ہے: Actions میں **Foundry course validation → Run
workflow** پر `main`منتخب کریں، `hosted` اور اسے کسی موجودہ ایجنٹ کی طرف بھیجیں۔ یہ بل کے قابل پرامپٹس بھیجتا ہے؛
یہ ریسورسز تعینات نہیں کرتا۔

اسموک جاب کے لیے ریپوزٹری کے یہ **متغیرات** اور **راز** ترتیب دیں:

| قسم | نام | قدر |
|------|------|-------|
| متغیر | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| متغیر | `HOSTED_AGENT_NAME` | تعینات کردہ ایجنٹ کا نام (مثلاً `dev-onboarding` — تعیناتی سے مطابقت رکھنا ضروری ہے) |
| راز | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC فیڈریٹڈ شناخت برائے `azure/login` |

رنر کی شناخت کو یہ رول درکار ہے **Foundry User** اس مقام پر **Foundry پروجیکٹ کا دائرۂ کار** اس
نمونے کے Responses اور گفتگو کی کارروائیوں کے لیے۔ اس رول کو پہلے **Azure AI User**;
کہا جاتا تھا؛ اس کی رول ID تبدیل نہیں ہوئی۔ نام کی تبدیلی کے عبوری مرحلے میں رول ID استعمال کریں:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### اسے مقامی طور پر چلائیں

آپ پُش کرنے سے پہلے یہی کیٹلاگ چلا سکتے ہیں۔ ڈیٹا پلین کے لیے مختص ٹوکن حاصل کریں
`https://ai.azure.com/` اور رنر کو اپنی تعیناتی کی طرف بھیجیں:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

ایگزٹ کوڈز: `0` سب کامیاب، `1` ایک دعویٰ ناکام، `2` رنر کی خرابی (غلط کیٹلاگ / ٹوکن).

## کیا توثیق کی گئی

10 دسمبر 2026 کو عارضی Microsoft Foundry پروجیکٹ کے خلاف جانچ کی گئی، جس میں ایک `gpt-5.1` تعیناتی تھی۔

| مرحلہ | نتیجہ |
|------|--------|
| `setup_vector_store.py` انڈیکسنگ مکمل ہونے کا انتظار کرتا ہے، پھر ایجنٹ ملازمین کی ڈائریکٹری سے متعلق سوالات کے جواب دیتا ہے | لائیو چلایا گیا |
| Hosted agent مقامی طور پر چلایا گیا: ڈائریکٹری سے مستند جواب اور کوڈنگ کا جواب | لائیو چلایا گیا |
| آپشن A کی سورس تعیناتی، `show`, `doctor`، ایک ہی سیشن میں دو انووکیشنز جو پہلے ٹرن کو یاد رکھتی ہیں | کے پہلے والے بلڈ کے ساتھ لائیو چلایا گیا `azure.ai.agents` ایکسٹینشن (beta.22) اور دوبارہ `azd` 1.40.2 کے ساتھ، اور `azure.ai.agents` 1.3.1 |
| میں موجود اسموک کیسز `hosted-agent/tests/smoke-tests.json` تعینات کردہ ایجنٹ کے خلاف | پہلی بار 7 میں سے 6 ٹیسٹ پاس ہوئے کیونکہ ایجنٹ نے غیر متعلقہ درخواست کا جواب دیا۔ اس میں دائرۂ کار سے متعلق ہدایات کو `main.py` مزید سخت کیا گیا اور پھر دونوں ٹول چینز پر دوبارہ چلانے سے 7 میں سے 7 ٹیسٹ پاس ہوئے |
| ChatKit backend کو deployed agent کے خلاف: streamed جواب، restart کے بعد conversation replay | صرف پہلے والے extension build کے ساتھ live چلائیں۔ فرنٹ اینڈ بنایا گیا تھا، اسے browser کے ذریعے نہیں چلایا گیا |
| `azd ai agent delete --force` | Live چلائیں؛ agent اور اس کے versions ہٹا دیے گئے |
| آف لائن ٹیسٹس (`hosted-agent` 2, `chatkit-server` 4)، container build اور `/readiness` probe | ٹیسٹس اور container build مقامی طور پر کامیاب ہوتے ہیں؛ `/readiness` HTTP 200 لوٹاتا ہے اور Docker health check کامیاب ہوتا ہے۔ یہ pull-request CI checks کے طور پر configure ہیں؛ دوبارہ لکھا گیا workflow ابھی GitHub پر نہیں چلا |

**نہیں چلایا گیا:** آپشن B (`deploy.py` اپنی registry پر push کرنا اور image کو register کرنا)، نیز
manual GitHub Actions smoke job، اور GitHub-hosted CI container build۔

## خرابیوں کا ازالہ

### Agent جواب نہیں دے رہا
- تصدیق کریں کہ hosted agent Microsoft Foundry میں deploy اور چل رہا ہے
- چیک کریں کہ `HOSTED_AGENT_NAME` آپ کے deployment سے مطابقت رکھتا ہے اور release version **فعال ہے**

### Vector store کی خرابیاں
- یقینی بنائیں کہ `VECTOR_STORE_ID` درست طور پر set ہے
- تصدیق کریں کہ vector store میں ملازمین کا ڈیٹا موجود ہے

### توثیق کی خرابیاں
- چلائیں `az login` اسناد تازہ کرنے کے لیے
- یقینی بنائیں کہ آپ کو Microsoft Foundry project تک رسائی حاصل ہے

## وسائل

- [Microsoft Foundry hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit کے self-hosted نمونے](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions کے ساتھ Microsoft Foundry Agents کا Smoke Test (بلاگ)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service کا جائزہ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service میں Prompt agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt agents کے ساتھ Microsoft Copilot harness استعمال کریں (پیش نظارہ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness کا اعلان اور hosted-agent resilience](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio میں Microsoft Copilot harness سے تقویت یافتہ agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot کے لیے declarative اور custom engine agents کا موازنہ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service کے ساتھ Microsoft Agent Framework کا انضمام](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry میں کردار پر مبنی رسائی کنٹرول](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## اگلے اقدامات

کسی مخصوص **test agent**, چلائیں `azd ai agent show --output json` initialized copy میں
اور چلانے سے پہلے نام کی تصدیق کریں `azd ai agent delete --force`۔ اس سے حذف ہو جائیں گے **تمام versions**
اور agent کے sessions ختم ہو جائیں گے۔ کوئی بھی test conversations اور employee-directory
vector store **اور اس کی الگ سے اپ لوڈ کی گئی source file** صرف اسی صورت میں ہٹائیں اگر آپ نے انہیں اس مشق کے لیے بنایا ہو۔
اپنی بنائی ہوئی کوئی بھی images ہٹا دیں۔ ایک مخصوص lab
resource group صرف اس بات کی تصدیق کے بعد حذف کریں کہ اس میں کوئی مشترکہ projects، models یا data نہیں ہے۔ بند کریں
مقامی servers اور حذف کریں `chatkit-server/chatkit_onboarding.db` اگر آپ کو اس کا transcript مزید درکار نہ ہو۔

آپ کا agent Microsoft کے زیر انتظام infrastructure پر چلتا ہے۔ اسے enterprise production میں لے جانے کے لیے —
یہ کنٹرول کرتے ہوئے کہ اس کا ڈیٹا کہاں محفوظ ہے (data sovereignty، private networking، اپنی Azure
Cosmos DB / Storage / AI Search) اور اس کے tools کو govern کرنے کے لیے — آگے جاری رکھیں
**[سبق 5: Production Hosted Agents](../lesson-5-hosted-agents-production/README.md)**, جو
کے درمیان اہم فرق کی وضاحت کرتا ہے **Hosted Agents** اور **Capability Hosts**.

Agent deploy ہونے کے بعد، آپ اسے یہ بھی [routines کے ساتھ شیڈول پر چلا سکتے ہیں](../lesson-10-routines/README.md)
(پیش نظارہ) اور [production میں مانیٹر کریں](../lesson-12-production-monitoring/README.md).
تبدیلیوں کو smoke tests اور evaluations سے جانچنے اور پھر آزمودہ version کو promote کرنے کے لیے، دیکھیں
[سبق 13: CI/Agents کے لیے CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->