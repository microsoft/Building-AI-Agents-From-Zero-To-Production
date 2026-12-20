# পাঠ ৪: Microsoft Foundry Hosted Agents + ChatKit দিয়ে এজেন্ট স্থাপন

এই পাঠে দেখানো হয়েছে, কীভাবে টুল ব্যবহারকারী একটি এজেন্টকে Microsoft Foundry-তে হোস্টেড এজেন্ট হিসেবে স্থাপন করতে হয় এবং এর সঙ্গে যোগাযোগের জন্য ChatKit-ভিত্তিক ফ্রন্টএন্ড তৈরি করতে হয়।

## আর্কিটেকচার

হোস্টেড এজেন্টটি একটি **একক `DevOnboardingAgent`** (চলমান `gpt-5.1`) যা দুটি হোস্টেড টুল ব্যবহার করে ডেভেলপারদের অনবোর্ডিং-সংক্রান্ত প্রশ্নের উত্তর দেয়: একটি **File Search** কর্মী-ডিরেক্টরি ভেক্টর স্টোরের ওপর টুল, এবং **Microsoft Learn MCP** টুল। ChatKit React ফ্রন্টএন্ডটি FastAPI ব্যাকএন্ডের সঙ্গে যোগাযোগ করে, যা Foundry **Responses API**.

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

## পূর্বশর্ত

1. **Microsoft Foundry প্রজেক্ট** হোস্টেড এজেন্ট এবং আপনার ব্যবহৃত টুল সমর্থন করে এমন অঞ্চলে
   (কোর্সের উদাহরণে North Central US ব্যবহার করা হয়েছে; দেখে নিন [বর্তমান প্রাপ্যতা](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** প্রমাণীকৃত (`az login`)
3. **Azure Developer CLI** (`azd`) প্রস্তাবিত স্থাপনার জন্য Microsoft Foundry এক্সটেনশনসহ
4. **Python 3.13** হোস্টেড রানটাইমের জন্য (ChatKit Python 3.12-ও সমর্থন করে)এবং **Node.js 22.12+** Vite-এর জন্য
5. একটি `gpt-5.1` স্থাপনা এবং কর্মী-ডিরেক্টরি ভেক্টর স্টোর **একই প্রজেক্টে**. প্রয়োজনে ব্যবহার করুন [কোর্সের ভেক্টর-স্টোর সেটআপ স্ক্রিপ্ট](../../../setup_vector_store.py) ।
6. এজেন্টের পরিচয়ের জন্য স্থাপন এবং উপযুক্ত মডেল ও টুল ব্যবহারের অনুমতিসহ **Foundry Project Manager** ভূমিকা। দেখুন [হোস্টেড এজেন্টের অনুমতি](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## দ্রুত শুরু

> **হোস্টেড এজেন্ট কেন?** প্রম্পট এজেন্ট Foundry-কে মডেল, নির্দেশাবলি
> ও সমর্থিত টুলের একটি কনফিগারেশন চালাতে দেয়; হোস্টেড এজেন্ট আপনার নিজস্ব কোড ও ফ্রেমওয়ার্ক চালায়।
> এই কোর্সে Microsoft Agent Framework-এর অর্কেস্ট্রেশন, নির্ভরতা এবং ভবিষ্যতের
> হ্যান্ডঅফের ওপর আপনার নিয়ন্ত্রণ বজায় থাকে, আর Foundry হোস্টিং পরিচালনা করে।
> নিচের স্থাপনাটি একটি টুল-ব্যবহারকারী অনবোর্ডিং এজেন্ট দিয়ে শুরু হয়; পাঠ ২–৩-এর সম্পূর্ণ বহু-এজেন্ট
> কর্মপ্রবাহ দিয়ে নয়।
> আবার দেখে নিন [পাঠ ১-এ এজেন্টের ধরন নির্বাচন](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> নিজের পরিস্থিতির জন্য রানটাইম বেছে নেওয়ার আগে।

### ১. পরিবেশ ভেরিয়েবল সেট আপ করুন

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### ২. হোস্টেড এজেন্ট স্থাপন করুন

**বিকল্প A: সোর্স স্থাপন করুন `azd` (প্রস্তাবিত; Docker বা রেজিস্ট্রি দরকার নেই).** শুরু করুন
`lesson-4-agentdeployment`। ম্যানিফেস্টে বিদ্যমান প্রজেক্ট ও মডেল ব্যবহার করা হয়েছে; এই নমুনা চালানোর জন্য
নতুন প্রজেক্ট তৈরি করবেন না। `azd` 1.40.2 এবং `azure.ai.agents` 1.3.1
এক্সটেনশন ব্যবহার করলে, নন-ইন্টারঅ্যাক্টিভ Python স্ক্যাফোল্ড ডিফল্টভাবে কোড স্থাপন নির্বাচন করে। এখানে টেমপ্লেটটি
আগেই সেটি নির্বাচন করেছে: `codeConfiguration` Python 3.13 নির্দিষ্ট করে এবং `main.py`. `azd deploy` আপলোড করে
রিমোট বিল্ডের জন্য সোর্স; এটি পাশের Dockerfile **তৈরি** করে না। সার্ভিসের
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) ভার্চুয়াল এনভায়রনমেন্ট, `.env` ফাইল এবং
অন্যান্য স্থানীয় আর্টিফ্যাক্ট আপলোড থেকে বাদ দেয়। স্থাপন ও ইনভোকেশনে খরচ হতে পারে।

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

এর জন্য নতুন একটি লক্ষ্য ডিরেক্টরি `init`ব্যবহার করুন; পরের `azd` কমান্ড চালান এবং এজেন্টে পরিবর্তন করুন সেই
ইনিশিয়ালাইজ করা কপিতে। প্রজেক্টের **রিসোর্স আইডি** ব্যবহার করুন `--project-id`এর
HTTPS API এন্ডপয়েন্ট নয়। স্থাপনা `azd` পরিবেশটি পড়ে, **নয়** আপনার পাঠের `.env`। Foundry ইনজেক্ট করে `FOUNDRY_PROJECT_ENDPOINT`;
ম্যানিফেস্টে মডেল ও ভেক্টর-স্টোরের মান দেওয়া আছে। আপনার সংস্করণে
**সক্রিয়**, দেখানো পর্যন্ত অপেক্ষা করুন, তারপর সেট করুন `HOSTED_AGENT_NAME` পাঠে `.env` এ **স্থাপিত এজেন্টের নাম**
থেকে `show`। অন্য কারও এজেন্টের নাম পুনর্ব্যবহার করলে তার এজেন্টের একটি সংস্করণ তৈরি হবে।
এন্ডপয়েন্ট, সেশন ফাইল এবং লগ পরিদর্শন করতে দেখুন [স্থাপিত হোস্টেড এজেন্ট
পরিচালনা](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
দেখুন [Agent Framework দিয়ে হোস্টিং](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**বিকল্প B: নিজের Linux কনটেইনার নিবন্ধন করুন.** বিদ্যমান রেজিস্ট্রি ব্যবহার করুন। আপনার পুশ করার অনুমতি লাগবে
এবং Foundry প্রজেক্টের পরিচালিত পরিচয়ের দরকার **AcrPull** (অথবা **Container Registry Repository
Reader** ABAC-সক্ষম রেজিস্ট্রিতে)। দেখুন [কনটেইনারের আবশ্যকতা ও অনুমতি](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
সেট করুন `IMAGE_URI` পাঠে `.env` রেজিস্ট্রির লগইন সার্ভার, রিপোজিটরি এবং একটি অনন্য ট্যাগে।
থেকে `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry প্রতিটি নিবন্ধিত সংস্করণ স্বয়ংক্রিয়ভাবে প্রস্তুত করে। ঐচ্ছিক [রেজিস্ট্রি Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
শুধু ACR এবং রিসোর্স গ্রুপ তৈরি করে; এটি Foundry কনফিগার করে না বা রেজিস্ট্রির ভূমিকা বরাদ্দ করে না।

### ৩. ChatKit ব্যাকএন্ড চালু করুন

একটি **রিপোজিটরির রুটে নতুন টার্মিনালে**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

সার্ভারটি লোড করে `../.env`। স্থানীয় প্রস্তুতি যাচাই করতে যান `http://127.0.0.1:8001/health` Foundry-কে কল না করেই
আপনি বার্তা পাঠালে এটি আপনার ডেভেলপার পরিচয় এবং নামযুক্ত এজেন্টের ডিফল্ট রিলিজ ব্যবহার করে।
ChatKit নিজের স্থানীয় SQLite ট্রান্সক্রিপ্ট সংরক্ষণ করে এবং প্রতিটি টার্নের সঙ্গে সাম্প্রতিক বার্তাগুলো পাঠায়।
প্রতিটি টার্নের সঙ্গে।

### ৪. ChatKit ফ্রন্টএন্ড চালু করুন

আরেকটি **রিপোজিটরির রুটে নতুন টার্মিনালে**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

খুলুন `http://localhost:3000`। Vite প্রক্সি করে `/chatkit` এ `127.0.0.1:8001`; ব্যাকএন্ড পোর্ট পরিবর্তন করলে
সেট করুন `BACKEND_URL` Vite চালানোর সময়। উভয় সার্ভারই **একক-ব্যবহারকারীর স্থানীয় ডেমো**.
ব্যাকএন্ড গ্রহণ করে `/chatkit` শুধু নির্দিষ্ট ব্রাউজার অরিজিন থেকে আসা অনুরোধ
`http://localhost:3000` যাতে আছে `application/json` কনটেন্ট টাইপ। অরিজিন অনুপস্থিত,
`null`ভিন্ন, অথবা অন্য অরিজিনের অনুরোধ প্রত্যাখ্যান করা হয়; অরিজিনবিহীন কমান্ড-লাইন API কলও এর অন্তর্ভুক্ত।
এই ব্রাউজার অনুরোধ যাচাইগুলো প্রমাণীকরণ নয়।
প্রক্সি বা ব্যাকএন্ড অন্য ব্যবহারকারীদের জন্য উন্মুক্ত করবেন না। প্রোডাকশনে প্রয়োজন প্রমাণীকরণ, ব্যবহারকারী-নির্দিষ্ট
স্টোর প্রসঙ্গ, একই-অরিজিনের `/chatkit` রুট এবং ফ্রন্টএন্ড বিল্ডের সময় নিবন্ধিত একটি পাবলিক `VITE_CHATKIT_API_DOMAIN_KEY`
। ব্রাউজারটির OpenAI ChatKit CDN-এও প্রবেশাধিকার থাকা দরকার।

### ৫. অ্যাপ্লিকেশন পরীক্ষা করুন

খুলুন `http://localhost:3000` আপনার ব্রাউজারে এবং এই প্রশ্নগুলো করে দেখুন:

**কর্মী অনুসন্ধান:**
- "আমি এখানে নতুন! Microsoft-এ কি কেউ কাজ করেছেন?"
- "কার Azure Functions নিয়ে অভিজ্ঞতা আছে?"

**শেখার রিসোর্স:**
- "Kubernetes-এর জন্য একটি শেখার পথ তৈরি করুন"
- "ক্লাউড আর্কিটেকচারের জন্য কোন সার্টিফিকেশন নেওয়া উচিত?"

**কোডিং সহায়তা:**
- "CosmosDB-তে সংযোগ করার জন্য Python কোড লিখতে সাহায্য করুন"
- "Azure Function কীভাবে তৈরি করতে হয় দেখান"

**দুটি টুলজুড়ে বিস্তৃত প্রশ্ন:**
- "আমি ক্লাউড ইঞ্জিনিয়ার হিসেবে কাজ শুরু করছি। কার সঙ্গে যোগাযোগ করা উচিত এবং কী শেখা উচিত?"

## প্রজেক্টের কাঠামো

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

## এজেন্ট এবং এর টুলগুলো

হোস্টেড এজেন্টটি একটি **একক এজেন্ট** (`DevOnboardingAgent`যা সংজ্ঞায়িত করা হয়েছে `hosted-agent/main.py`) এবং অনবোর্ডিংয়ের তিনটি ক্ষেত্র সামলায়। আলাদা সাব-এজেন্ট অর্কেস্ট্রেট করার পরিবর্তে এটি প্রতিটি সক্ষমতাকে একটি টুল হিসেবে দেয় (অথবা সরাসরি মডেলের ওপর নির্ভর করে):

| সক্ষমতা | যেভাবে পরিচালিত হয় | টুল |
|-----------|------------------|------|
| **কর্মী অনুসন্ধান ও যোগাযোগ** | কর্মী-ডিরেক্টরি ভেক্টর স্টোরে Foundry-হোস্টেড File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **শেখা ও প্রশিক্ষণ** | Microsoft Learn MCP সার্ভার (হোস্টেড MCP টুল) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **কোডিং সহায়তা** | পরিচালনা করে `gpt-5.1` মডেল সরাসরি—বাহ্যিক কোনো টুল নেই | — |

এজেন্টটি তৈরি করা হয় `Agent(client=client, ...)` এবং 8088 পোর্টে পরিবেশন করা হয়
`ResponsesHostServer(agent).run()`। হোস্ট অ্যাডাপ্টার Responses ইতিহাস সামলায়; ভেতরের মডেল
ক্লায়েন্ট আলাদা করে আরেকটি ট্রান্সক্রিপ্ট সংরক্ষণ করে না।

> **নকশা-সংক্রান্ত নোট.** এই পাঠের আগের খসড়াগুলোতে ব্যবহৃত হয়েছিল একটি `HandoffBuilder` বহু-এজেন্ট কর্মপ্রবাহ (ট্রায়াজ → বিশেষজ্ঞ)। প্রকাশিত এজেন্টটি একটি একক টুল-ব্যবহারকারী এজেন্ট, যা অনবোর্ডিং-ধরনের প্রশ্নোত্তরের জন্য স্থাপন ও বোঝা সহজ। বহু-এজেন্ট অর্কেস্ট্রেশন ও হ্যান্ডঅফের উদাহরণের জন্য পাঠ ২ এবং পাঠ ৩ দেখুন।

## হোস্টেড এজেন্টের স্মোক টেস্ট (CI গেট)

একটি হোস্টেড এজেন্ট সফলভাবে স্থাপন হয়েছে—এতে শুধু প্রমাণ হয় যে কন্ট্রোল প্লেন
সংজ্ঞাটি গ্রহণ করেছে; এটি **প্রমাণ** করে না যে এজেন্টটি সত্যিই উত্তর দেয়। কোনো নির্ভরতা অনুপস্থিত থাকলে,
মডেল রাউটিং ভুল হলে বা সংযোগের মেয়াদ শেষ হলে—সবুজ সংকেত দেখালেও এজেন্ট নীরব থাকতে পারে।

এই পাঠে রয়েছে একটি হালকা **স্মোক টেস্ট** যা স্থাপনার পর দ্রুত ও স্বল্প-ব্যয়ের
গেট হিসেবে কাজ করে। এটি ব্যবহার করে [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action, যা এজেন্টের Foundry **Responses** এন্ডপয়েন্টে প্রম্পট POST করে
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
এবং ফেরত আসা টেক্সট যাচাই করে। এটি কয়েক সেকেন্ডে ত্রুটিপূর্ণ স্থাপনা, প্রমাণীকরণে রিগ্রেশন,
সিস্টেম-প্রম্পটের বিচ্যুতি এবং থ্রেডিংয়ের সমস্যা শনাক্ত করে।

> স্মোক টেস্ট **নয়** সম্পূর্ণ মূল্যায়নের বিকল্প
> [পাঠ ৩-এ](../lesson-3-agent-evals/README.md) — বরং পরিপূরক। স্মোক টেস্টের
> প্রশ্ন *"এজেন্টে পৌঁছানো যাচ্ছে কি, এটি সাড়া দিচ্ছে কি এবং প্রাথমিক প্রম্পটের প্রত্যাশা মেনে চলছে কি না?"*;
> আর মূল্যায়ন যাচাই করে *"উত্তরটি কতটা ভালো?"*. প্রতিটি স্থাপনার পর এই কম-খরচের গেট চালান।

### কী পরীক্ষা করা হয়

ক্যাটালগটি আছে এখানে [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
এবং এজেন্টের তিনটি ক্ষেত্রের পাশাপাশি প্রম্পট মেনে চলা ও বহু-টার্ন থ্রেডিং যাচাই করে:

| পরীক্ষা | যা যাচাই করে |
|------|------------------|
| `reachability` | এজেন্ট অ-শূন্য, প্রসঙ্গ-সংশ্লিষ্ট টেক্সট দিয়ে উত্তর দেয় |
| `employee-search` | ফাইল-অনুসন্ধান ক্ষেত্র একটি সুস্থ `200` (উত্তর দেয়, যা ডেটার ওপর নির্ভরশীল) |
| `learning-path` | শেখার ক্ষেত্র বিষয়টি উল্লেখ করে এবং শেখার পথধর্মী উত্তর দেয় |
| `coding-assistance` | কোডিং ক্ষেত্র কোড-আকৃতির Python উত্তর দেয় |
| `prompt-adherence-offtopic` | উত্তরে নির্দিষ্ট কেক-রেসিপির শব্দ এড়ানো হয়; এটি মান যাচাই নয়, কেবল একটি প্রক্সি |
| `threading-turn-1/2` | কথোপকথনের অবস্থা টার্নজুড়ে বজায় থাকে `previous_response_id` |

### CI-তে চালান

এই [Foundry কোর্স যাচাইকরণ কর্মপ্রবাহ](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure
অ্যাকাউন্ট ছাড়াই Python-এর আচরণ, ফ্রন্টএন্ড বিল্ড, স্থাপনা প্যাকেজিং এবং ডকুমেন্টেশন যাচাই করে। দেখুন [নমুনাগুলো যাচাই করুন](../README.md#validate-the-samples) স্থানীয় কমান্ডগুলোর জন্য।
Azure-সংযুক্ত স্মোক টেস্টটি আলাদা: Actions-এ নির্বাচন করুন **Foundry course validation → Run
কর্মপ্রবাহ** -এ `main`নির্বাচন করুন `hosted` এবং সেটিকে বিদ্যমান কোনো এজেন্টের নির্দেশ দিন। এতে বিলযোগ্য প্রম্পট পাঠানো হয়;
এটি রিসোর্স স্থাপন করে না।

এই রিপোজিটরির কনফিগার করুন **ভেরিয়েবলগুলো** এবং **সিক্রেটগুলো** স্মোক জবের জন্য:

| ধরন | নাম | মান |
|------|------|-------|
| ভেরিয়েবল | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| ভেরিয়েবল | `HOSTED_AGENT_NAME` | স্থাপিত এজেন্টের নাম (যেমন `dev-onboarding` — আপনার স্থাপনার সঙ্গে মিলতে হবে) |
| সিক্রেট | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC ফেডারেটেড পরিচয় `azure/login` |

রানারের পরিচয়ের প্রয়োজন **Foundry User** ভূমিকা, এই পরিসরে **Foundry প্রজেক্টের** এর জন্য
নমুনার Responses এবং কথোপকথন-সংক্রান্ত কার্যক্রম। এই ভূমিকার আগের নাম ছিল **Azure AI User**;
এর ভূমিকা আইডি অপরিবর্তিত। নাম পরিবর্তনের পর্যায়ে ভূমিকা আইডি ব্যবহার করুন:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### স্থানীয়ভাবে চালান

পুশ করার আগেই একই ক্যাটালগ চালাতে পারেন। ডেটা-প্লেন টোকেন নিন, যার স্কোপ
`https://ai.azure.com/` এবং রানারকে আপনার স্থাপনার দিকে নির্দেশ করুন:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

এক্সিট কোড: `0` সবগুলো পাস করেছে, `1` একটি অ্যাসারশন ব্যর্থ হয়েছে, `2` রানারের ত্রুটি (ভুল ক্যাটালগ / টোকেন).

## কী যাচাই করা হয়েছে

১০ ডিসেম্বর ২০২৬ তারিখে একটি অস্থায়ী Microsoft Foundry প্রজেক্টে যাচাই করা হয়েছে, যেখানে ছিল একটি `gpt-5.1` স্থাপনা।

| ধাপ | ফলাফল |
|------|--------|
| `setup_vector_store.py` ইনডেক্সিংয়ের জন্য অপেক্ষা করে, তারপর এজেন্ট কর্মী-ডিরেক্টরি-সংক্রান্ত প্রশ্নের উত্তর দেয় | সরাসরি চালান |
| স্থানীয়ভাবে হোস্টেড এজেন্ট চালানো: নির্ভরযোগ্য ডিরেক্টরি-উত্তর এবং কোডিং-সংক্রান্ত উত্তর | সরাসরি চালান |
| বিকল্প A সোর্স স্থাপন, `show`, `doctor`এক সেশনে দুটি ইনভোকেশন, যেখানে প্রথম টার্নের কথা মনে রাখা হয় | এর আগের বিল্ড দিয়ে সরাসরি চালান `azure.ai.agents` এক্সটেনশন (beta.22) এবং আবার চালান `azd` 1.40.2 ও `azure.ai.agents` 1.3.1 |
| স্মোক কেসগুলো `hosted-agent/tests/smoke-tests.json` স্থাপিত এজেন্টের বিরুদ্ধে | প্রথমবার ৭টির মধ্যে ৬টি পাস করেছিল, কারণ এজেন্টটি প্রসঙ্গবহির্ভূত অনুরোধের উত্তর দিয়েছিল। এর মধ্যে স্কোপ নির্দেশাবলি `main.py` আরও কঠোর করা হয়েছিল এবং পুনরায় চালিয়ে উভয় টুলচেইনেই ৭টির মধ্যে ৭টি পাস করেছিল |
| ডিপ্লয় করা এজেন্টের বিরুদ্ধে ChatKit ব্যাকএন্ড: স্ট্রিম করা উত্তর, রিস্টার্টের পর কথোপকথন পুনরায় চালানো | শুধু আগের এক্সটেনশন বিল্ড নিয়ে সরাসরি চালান। ফ্রন্টএন্ড বিল্ড করা হয়েছিল, কিন্তু ব্রাউজারের মাধ্যমে ব্যবহার করে পরীক্ষা করা হয়নি |
| `azd ai agent delete --force` | সরাসরি চালান; এজেন্ট এবং এর সংস্করণগুলো সরিয়ে ফেলা হয়েছে |
| অফলাইন পরীক্ষা (`hosted-agent` 2, `chatkit-server` 4), কনটেইনার বিল্ড এবং `/readiness` প্রোব | পরীক্ষা এবং কনটেইনার বিল্ড স্থানীয়ভাবে সফল হয়; `/readiness` HTTP 200 ফেরত দেয় এবং Docker হেলথ চেক পাস করে। এগুলো পুল-রিকোয়েস্ট CI চেক হিসেবে কনফিগার করা হয়েছে; পুনর্লিখিত ওয়ার্কফ্লোটি এখনো GitHub-এ চালানো হয়নি |

**চালানো হয়নি:** বিকল্প B (`deploy.py` নিজের রেজিস্ট্রিতে পুশ করা এবং ইমেজটি নিবন্ধন করা),
ম্যানুয়াল GitHub Actions স্মোক জব এবং GitHub-হোস্টেড CI কনটেইনার বিল্ড।

## সমস্যা সমাধান

### এজেন্ট সাড়া দিচ্ছে না
- যাচাই করুন যে হোস্টেড এজেন্টটি Microsoft Foundry-তে ডিপ্লয় করা এবং চালু আছে
- যাচাই করুন যে `HOSTED_AGENT_NAME` আপনার ডিপ্লয়মেন্টের সঙ্গে মেলে এবং একটি রিলিজ সংস্করণ **সক্রিয়**

### ভেক্টর স্টোরে ত্রুটি
- নিশ্চিত করুন যে `VECTOR_STORE_ID` সঠিকভাবে সেট করা আছে
- যাচাই করুন যে ভেক্টর স্টোরে কর্মীদের ডেটা আছে

### প্রমাণীকরণে ত্রুটি
- চালান `az login` শংসাপত্র রিফ্রেশ করতে
- নিশ্চিত করুন যে Microsoft Foundry প্রজেক্টে আপনার অ্যাক্সেস আছে

## সম্পদ

- [Microsoft Foundry হোস্টেড এজেন্ট](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit স্ব-হোস্টেড উদাহরণ](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions দিয়ে Microsoft Foundry Agents স্মোক টেস্ট করুন (ব্লগ)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service-এর সংক্ষিপ্ত পরিচিতি](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service-এ প্রম্পট এজেন্ট](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [প্রম্পট এজেন্টের সঙ্গে Microsoft Copilot harness ব্যবহার করুন (প্রিভিউ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness-এর ঘোষণা এবং হোস্টেড এজেন্টের স্থিতিস্থাপকতা](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio-তে Microsoft Copilot harness দ্বারা চালিত এজেন্ট](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot-এর জন্য ঘোষণামূলক ও কাস্টম ইঞ্জিন এজেন্টের তুলনা](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service-এর সঙ্গে Microsoft Agent Framework ইন্টিগ্রেশন](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry-তে ভূমিকা-ভিত্তিক অ্যাক্সেস নিয়ন্ত্রণ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## পরবর্তী ধাপ

একটি **নির্দিষ্ট পরীক্ষামূলক এজেন্টের জন্য**, চালান `azd ai agent show --output json` প্রাথমিকভাবে প্রস্তুত করা কপিতে
এবং চালানোর আগে নামটি নিশ্চিত করুন `azd ai agent delete --force`. এতে মুছে যায় **সব সংস্করণ**
এবং এজেন্টের সেশনগুলো বন্ধ হয়ে যায়। পরীক্ষামূলক কথোপকথন, কর্মী-ডিরেক্টরির
ভেক্টর স্টোর **এবং আলাদাভাবে আপলোড করা এর উৎস ফাইলটি সরিয়ে ফেলুন** শুধুমাত্র যদি এই অনুশীলনের জন্য সেগুলো তৈরি করে থাকেন।
আপনার তৈরি করা যেকোনো ইমেজ সরিয়ে ফেলুন। নির্দিষ্ট ল্যাব
রিসোর্স গ্রুপটি কেবল এটি নিশ্চিত করার পর মুছুন যে এতে কোনো শেয়ার করা প্রজেক্ট, মডেল বা ডেটা নেই।
স্থানীয় সার্ভারগুলো বন্ধ করুন এবং মুছে ফেলুন `chatkit-server/chatkit_onboarding.db` যদি এর ট্রান্সক্রিপ্ট আর প্রয়োজন না হয়।

আপনার এজেন্ট Microsoft-পরিচালিত অবকাঠামোতে চলে। এটিকে এন্টারপ্রাইজ প্রোডাকশনে নিতে —
এর ডেটা কোথায় থাকে তা নিয়ন্ত্রণ করা (ডেটা সার্বভৌমত্ব, প্রাইভেট নেটওয়ার্কিং, নিজস্ব Azure
Cosmos DB / Storage / AI Search) এবং এর টুলগুলো নিয়ন্ত্রণ করার বিষয়ে — এগিয়ে যান
**[পাঠ ৫: প্রোডাকশন হোস্টেড এজেন্ট](../lesson-5-hosted-agents-production/README.md)**, যা
এর মধ্যে গুরুত্বপূর্ণ পার্থক্য ব্যাখ্যা করে **হোস্টেড এজেন্ট** এবং **ক্যাপাবিলিটি হোস্ট।**.

এজেন্ট ডিপ্লয় হয়ে গেলে, আপনি আরও [রুটিন ব্যবহার করে নির্ধারিত সময়সূচিতে এটি চালাতে পারেন](../lesson-10-routines/README.md)
(প্রিভিউ) এবং [প্রোডাকশনে এটি পর্যবেক্ষণ করতে পারেন](../lesson-12-production-monitoring/README.md).
স্মোক টেস্ট ও মূল্যায়নের মাধ্যমে পরিবর্তনগুলো যাচাই করে, তারপর পরীক্ষিত সংস্করণ চালু করতে, দেখুন
[পাঠ ১৩: CI/এজেন্টের জন্য CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->