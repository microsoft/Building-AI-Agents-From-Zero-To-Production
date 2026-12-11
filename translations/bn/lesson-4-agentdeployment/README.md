# পাঠ ৪: Microsoft Foundry Hosted Agents + ChatKit দিয়ে এজেন্ট ডিপ্লয়মেন্ট

এই পাঠে দেখানো হয়েছে কীভাবে টুল ব্যবহারকারী একটি এজেন্টকে Microsoft Foundry-তে হোস্টেড এজেন্ট হিসেবে ডিপ্লয় করতে হয় এবং এর সঙ্গে যোগাযোগের জন্য ChatKit-ভিত্তিক ফ্রন্টএন্ড তৈরি করতে হয়।

## আর্কিটেকচার

হোস্টেড এজেন্টটি একটি **একক `DevOnboardingAgent`** (চালিত `gpt-5.1`) যা দুটি হোস্টেড টুল ব্যবহার করে ডেভেলপার অনবোর্ডিং-সংক্রান্ত প্রশ্নের উত্তর দেয়: একটি **File Search** কর্মী-ডিরেক্টরি ভেক্টর স্টোরের ওপর টুল এবং **Microsoft Learn MCP** টুল। একটি ChatKit React ফ্রন্টএন্ড FastAPI ব্যাকএন্ডের সঙ্গে যোগাযোগ করে, যা Foundry **Responses API**.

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

1. **Microsoft Foundry প্রজেক্ট** হোস্টেড এজেন্ট ও আপনার ব্যবহৃত টুলগুলো সমর্থন করে এমন অঞ্চলে
   (এই কোর্সে North Central US উদাহরণ হিসেবে ব্যবহৃত হয়েছে; দেখে নিন [বর্তমান প্রাপ্যতা](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** প্রমাণীকৃত (`az login`)
3. **Azure Developer CLI** (`azd`) প্রস্তাবিত ডিপ্লয়মেন্টের জন্য Microsoft Foundry এক্সটেনশনসহ
4. **Python 3.13** হোস্টেড রানটাইমের জন্য (ChatKit Python 3.12-ও সমর্থন করে), এবং **Node.js 22.12+** Vite-এর জন্য
5. একটি `gpt-5.1` ডিপ্লয়মেন্ট এবং কর্মী-ডিরেক্টরি ভেক্টর স্টোর **একই প্রজেক্টে**. প্রয়োজনে [কোর্সের ভেক্টর-স্টোর সেটআপ স্ক্রিপ্ট](../../../setup_vector_store.py) ব্যবহার করুন।
6. এর **Foundry Project Manager** ডিপ্লয় করার ভূমিকা এবং এজেন্টের পরিচয়ের জন্য উপযুক্ত মডেল ও টুল অ্যাক্সেস থাকতে হবে। দেখুন [হোস্টেড এজেন্টের অনুমতি](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## দ্রুত শুরু

> **হোস্টেড এজেন্ট কেন?** প্রম্পট এজেন্ট Foundry-কে মডেল, নির্দেশাবলি
> এবং সমর্থিত টুলের একটি কনফিগারেশন চালাতে দেয়; হোস্টেড এজেন্ট আপনার নিজস্ব কোড ও ফ্রেমওয়ার্ক চালায়।
> এই কোর্সে Microsoft Agent Framework-এর অর্কেস্ট্রেশন, নির্ভরতা এবং ভবিষ্যতের
> হ্যান্ডঅফের মালিকানা আপনার কাছেই থাকে, আর হোস্টিং পরিচালনা করে Foundry।
> নিচের ডিপ্লয়মেন্টটি একটি টুল-ব্যবহারকারী অনবোর্ডিং এজেন্ট দিয়ে শুরু হয়, পাঠ ২–৩-এর সম্পূর্ণ মাল্টি-এজেন্ট
> কর্মপ্রবাহ দিয়ে নয়।
> আবার দেখে নিন [পাঠ ১-এ এজেন্টের ধরন নির্বাচন](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> নিজের পরিস্থিতির জন্য রানটাইম বেছে নেওয়ার আগে।

### ১. পরিবেশের ভেরিয়েবল সেট আপ করুন

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### ২. হোস্টেড এজেন্ট ডিপ্লয় করুন

**বিকল্প A: সোর্স ডিপ্লয় করুন `azd` (প্রস্তাবিত; Docker বা রেজিস্ট্রির প্রয়োজন নেই).** শুরু করুন
`lesson-4-agentdeployment`. ম্যানিফেস্টে বিদ্যমান প্রজেক্ট ও মডেল ব্যবহার করা হয়; শুধু এই নমুনা চালানোর জন্য
নতুন প্রজেক্ট তৈরি করবেন না। `azd` 1.40.2 এবং `azure.ai.agents` 1.3.1
এক্সটেনশন ব্যবহার করে, ইন্টারঅ্যাক্টিভ নয় এমন Python স্ক্যাফোল্ডে ডিফল্ট হিসেবে কোড ডিপ্লয়মেন্ট ব্যবহৃত হয়। এখানে টেমপ্লেটটি
আগেই সেটি নির্বাচন করে রেখেছে: `codeConfiguration` Python 3.13 নির্দিষ্ট করে এবং `main.py`. `azd deploy` আপলোড করে
রিমোট বিল্ডের জন্য সোর্স; এটি **নয়** পাশের Dockerfile বিল্ড করে। সার্ভিসের
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) আপলোড থেকে ভার্চুয়াল পরিবেশ, `.env` ফাইল এবং
অন্যান্য স্থানীয় আর্টিফ্যাক্ট বাদ দেয়। ডিপ্লয়মেন্ট ও ইনভোকেশনে খরচ হতে পারে।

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

এর জন্য নতুন একটি টার্গেট ডিরেক্টরি ব্যবহার করুন `init`; পরে চালান `azd` কমান্ডগুলো এবং এজেন্টে পরিবর্তন করুন সেই
ইনিশিয়ালাইজ করা কপিতে। প্রজেক্টের **রিসোর্স আইডি** ব্যবহার করুন `--project-id`, এর HTTPS API এন্ডপয়েন্ট নয়।
ডিপ্লয়মেন্টটি পড়ে `azd` পরিবেশ থেকে, **নয়** আপনার পাঠের `.env`। Foundry যোগ করে `FOUNDRY_PROJECT_ENDPOINT`;
ম্যানিফেস্টে মডেল ও ভেক্টর-স্টোরের মান দেওয়া থাকে। আপনার সংস্করণ
**সক্রিয়**, হওয়া পর্যন্ত অপেক্ষা করুন, তারপর সেট করুন `HOSTED_AGENT_NAME` পাঠে `.env` ডিপ্লয় করা এজেন্টের **নামটি**
থেকে `show`। অন্য কারও এজেন্টের নাম পুনর্ব্যবহার করলে তাদের এজেন্টের একটি সংস্করণ তৈরি হবে।
এন্ডপয়েন্ট, সেশন ফাইল এবং লগ পরিদর্শন করতে দেখুন [ডিপ্লয় করা হোস্টেড এজেন্ট পরিচালনা
করুন](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
দেখুন [Agent Framework দিয়ে হোস্টিং](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**বিকল্প B: নিজের Linux কনটেইনার রেজিস্টার করুন.** বিদ্যমান একটি রেজিস্ট্রি ব্যবহার করুন। আপনার পুশ করার অ্যাক্সেস প্রয়োজন
এবং Foundry প্রজেক্টের ম্যানেজড আইডেন্টিটির থাকতে হবে **AcrPull** (অথবা **Container Registry Repository
Reader** ABAC-সক্ষম রেজিস্ট্রিতে). দেখুন [কনটেইনারের প্রয়োজনীয়তা ও অনুমতি](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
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

Foundry প্রতিটি রেজিস্টার করা সংস্করণ স্বয়ংক্রিয়ভাবে তৈরি করে। ঐচ্ছিক [রেজিস্ট্রি Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
শুধু একটি ACR ও রিসোর্স গ্রুপ তৈরি করে; এটি Foundry কনফিগার বা রেজিস্ট্রি ভূমিকা নির্ধারণ করে না।

### ৩. ChatKit ব্যাকএন্ড চালু করুন

একটি **রিপোজিটরির রুটে নতুন টার্মিনালে**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

সার্ভারটি লোড করে `../.env`। স্থানীয় প্রস্তুতি যাচাই করতে দেখুন `http://127.0.0.1:8001/health` Foundry-কে কল না করেই
আপনি বার্তা পাঠালে এটি আপনার ডেভেলপার পরিচয় এবং নাম দেওয়া এজেন্টের ডিফল্ট রিলিজ ব্যবহার করে।
ChatKit-এর নিজস্ব স্থানীয় SQLite ট্রান্সক্রিপ্ট থাকে এবং প্রতিটি টার্নের সঙ্গে সাম্প্রতিক বার্তাগুলো পাঠায়।
প্রতিটি টার্নের সঙ্গে।

### ৪. ChatKit ফ্রন্টএন্ড চালু করুন

আরেকটি **রিপোজিটরির রুটে নতুন টার্মিনালে**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

খুলুন `http://localhost:3000`। Vite প্রক্সি করে `/chatkit` এতে `127.0.0.1:8001`; ব্যাকএন্ডের
পোর্ট পরিবর্তন করলে Vite চালুর সময় সেট করুন `BACKEND_URL` । উভয় সার্ভারই **একক-ব্যবহারকারীর স্থানীয় ডেমো**.
প্রক্সি বা ব্যাকএন্ড অন্য ব্যবহারকারীদের জন্য উন্মুক্ত করবেন না। প্রোডাকশনের জন্য প্রমাণীকরণ, ব্যবহারকারী-নির্দিষ্ট
স্টোর প্রসঙ্গ, একই অরিজিনের `/chatkit` রুট এবং একটি নিবন্ধিত পাবলিক `VITE_CHATKIT_API_DOMAIN_KEY`
ফ্রন্টএন্ড বিল্ডের সময় প্রয়োজন। ব্রাউজার থেকেও OpenAI ChatKit CDN-এ অ্যাক্সেস থাকা দরকার।

### ৫. অ্যাপ্লিকেশন পরীক্ষা করুন

খুলুন `http://localhost:3000` ব্রাউজারে এবং এই প্রশ্নগুলো করে দেখুন:

**কর্মী খোঁজা:**
- "আমি এখানে নতুন! কেউ কি Microsoft-এ কাজ করেছে?"
- "Azure Functions নিয়ে কার অভিজ্ঞতা আছে?"

**শেখার উপকরণ:**
- "Kubernetes-এর জন্য একটি শেখার পথ তৈরি করুন"
- "ক্লাউড আর্কিটেকচারের জন্য কোন সার্টিফিকেশনগুলো নেওয়া উচিত?"

**কোডিং সহায়তা:**
- "CosmosDB-তে সংযোগের জন্য Python কোড লিখতে সাহায্য করুন"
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

## এজেন্ট ও এর টুলসমূহ

হোস্টেড এজেন্টটি একটি **একক এজেন্ট** (`DevOnboardingAgent`যা সংজ্ঞায়িত করা হয়েছে `hosted-agent/main.py`) এবং তিনটি অনবোর্ডিং ক্ষেত্র পরিচালনা করে। আলাদা সাব-এজেন্ট অর্কেস্ট্রেট করার বদলে, এটি প্রতিটি সক্ষমতাকে একটি টুল হিসেবে প্রকাশ করে (অথবা সরাসরি মডেলের ওপর নির্ভর করে):

| সক্ষমতা | যেভাবে পরিচালিত হয় | টুল |
|-----------|------------------|------|
| **কর্মী খোঁজা ও যোগাযোগ** | কর্মী-ডিরেক্টরি ভেক্টর স্টোরের ওপর Foundry-হোস্টেড File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **শেখা ও প্রশিক্ষণ** | Microsoft Learn MCP সার্ভার (হোস্টেড MCP টুল) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **কোডিং সহায়তা** | পরিচালিত হয় `gpt-5.1` সরাসরি মডেলের মাধ্যমে — কোনো বাহ্যিক টুল ছাড়া | — |

এজেন্টটি তৈরি করা হয় `Agent(client=client, ...)` এবং
`ResponsesHostServer(agent).run()`দিয়ে 8088 পোর্টে পরিবেশন করা হয়। হোস্ট অ্যাডাপ্টার Responses ইতিহাস পরিচালনা করে; ভেতরের মডেল
ক্লায়েন্ট আলাদা করে নকল ট্রান্সক্রিপ্টও সংরক্ষণ করে না।

> **নকশা-সংক্রান্ত নোট.** এই পাঠের আগের খসড়াগুলোতে ব্যবহৃত হয়েছিল একটি `HandoffBuilder` মাল্টি-এজেন্ট কর্মপ্রবাহ (ট্রায়াজ → বিশেষজ্ঞরা). প্রকাশিত এজেন্টটি একটি একক টুল-ব্যবহারকারী এজেন্ট, যা অনবোর্ডিং-ধরনের প্রশ্নোত্তরের জন্য ডিপ্লয় ও বোঝা সহজ। মাল্টি-এজেন্ট অর্কেস্ট্রেশন ও হ্যান্ডঅফের উদাহরণের জন্য পাঠ ২ ও পাঠ ৩ দেখুন।

## হোস্টেড এজেন্টের প্রাথমিক পরীক্ষা (CI গেট)

হোস্টেড এজেন্ট সফলভাবে ডিপ্লয় হয়েছে—এতে কেবল প্রমাণ হয় যে কন্ট্রোল প্লেন
সংজ্ঞাটি গ্রহণ করেছে; এটি **নয়** প্রমাণ করে যে এজেন্টটি সত্যিই উত্তর দেয়। কোনো নির্ভরতা অনুপস্থিত থাকলে,
মডেল রাউটিং ভুল হলে বা সংযোগের মেয়াদ শেষ হলে এজেন্ট সক্রিয় দেখালেও নীরব থাকতে পারে।

এই পাঠে রয়েছে একটি হালকা **স্মোক টেস্ট** যা দ্রুত ও সাশ্রয়ী পোস্ট-ডিপ্লয়
গেট হিসেবে কাজ করে। এটি ব্যবহার করে [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action, যা এজেন্টের Foundry **Responses** এন্ডপয়েন্টে প্রম্পট POST করে
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
এবং ফেরত আসা লেখার ওপর অ্যাসার্ট করে। এটি কয়েক সেকেন্ডের মধ্যেই ভাঙা ডিপ্লয়মেন্ট, প্রমাণীকরণের সমস্যা,
সিস্টেম-প্রম্পটের বিচ্যুতি এবং থ্রেডিংয়ের ত্রুটি শনাক্ত করে।

> স্মোক টেস্ট **নয়** এর পূর্ণাঙ্গ মূল্যায়নের বিকল্প
> [পাঠ ৩](../lesson-3-agent-evals/README.md) — বরং পরিপূরক। স্মোক টেস্টের উত্তর হলো,
> এজেন্টটি কি পৌঁছানো যায়, সাড়া দেয় এবং মৌলিক প্রম্পট-প্রত্যাশা অনুসরণ করে *"??"*;
> মূল্যায়নের উত্তর হলো, *"উত্তরটি কতটা ভালো?"*. প্রতিটি ডিপ্লয়মেন্টে এই সাশ্রয়ী গেট চালান।

### কী পরীক্ষা করা হয়

ক্যাটালগটি রয়েছে [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
এবং এজেন্টের তিনটি ক্ষেত্র, প্রম্পট মেনে চলা ও বহু-টার্ন থ্রেডিং পরীক্ষা করে:

| পরীক্ষা | যা যাচাই করা হয় |
|------|------------------|
| `reachability` | এজেন্ট অ-শূন্য, প্রাসঙ্গিক পরিসরের লেখা দিয়ে সাড়া দেয় |
| `employee-search` | File Search ক্ষেত্র থেকে যথাযথ `200` (উত্তর আসে; এটি ডেটা-নির্ভর) |
| `learning-path` | শেখার ক্ষেত্রটি বিষয়ের উল্লেখ করে এবং পথ-ধরনের উত্তর তৈরি করে |
| `coding-assistance` | কোডিং ক্ষেত্রটি Python কোডের আদলে উত্তর দেয় |
| `prompt-adherence-offtopic` | উত্তরে নির্দিষ্ট কেক-রেসিপির শব্দ এড়ানো হয়; এটি মান যাচাই নয়, কেবল একটি পরোক্ষ সূচক |
| `threading-turn-1/2` | টার্নজুড়ে কথোপকথনের অবস্থা `previous_response_id` |

### রানার মাধ্যমে বজায় থাকে

এটি [Foundry কোর্স যাচাইকরণ ওয়ার্কফ্লো](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure
অ্যাকাউন্ট ছাড়াই Python আচরণ, ফ্রন্টএন্ড বিল্ড, ডিপ্লয়মেন্ট প্যাকেজিং এবং ডকুমেন্টেশন পরীক্ষা করে। দেখুন [নমুনাগুলো যাচাই করুন](../README.md#validate-the-samples) স্থানীয় কমান্ডগুলোর জন্য।
Azure-সংযুক্ত স্মোক টেস্টটি আলাদা: Actions-এ বেছে নিন **Foundry course validation → Run
workflow** ব্রাঞ্চে `main`নির্বাচন করুন `hosted` এবং এটি একটি বিদ্যমান এজেন্টের সঙ্গে যুক্ত করুন। এতে বিলযোগ্য প্রম্পট পাঠানো হয়;
এটি রিসোর্স ডিপ্লয় করে না।

রিপোজিটরির এই **ভেরিয়েবলগুলো** এবং **সিক্রেটগুলো** স্মোক জবের জন্য কনফিগার করুন:

| ধরন | নাম | মান |
|------|------|-------|
| ভেরিয়েবল | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| ভেরিয়েবল | `HOSTED_AGENT_NAME` | ডিপ্লয় করা এজেন্টের নাম (যেমন `dev-onboarding` — আপনার ডিপ্লয়মেন্টের সঙ্গে মিলতে হবে) |
| সিক্রেট | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC ফেডারেটেড পরিচয় `azure/login` |

রানার পরিচয়ের জন্য প্রয়োজন **Foundry User** ভূমিকা **Foundry প্রজেক্টের পরিসরে** এই
নমুনার Responses ও conversation অপারেশনের জন্য। এই ভূমিকাটির আগের নাম ছিল **Azure AI User**;
; নাম পরিবর্তনের পর্যায়ে ভূমিকা ID অপরিবর্তিত রয়েছে। ভূমিকা ID ব্যবহার করুন:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### স্থানীয়ভাবে চালান

পুশ করার আগে একই ক্যাটালগ চালাতে পারেন।
`https://ai.azure.com/` পরিসরের ডেটা-প্লেন টোকেন সংগ্রহ করুন এবং রানারকে আপনার ডিপ্লয়মেন্টের দিকে নির্দেশ করুন:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

এক্সিট কোড: `0` সব পাস করেছে, `1` একটি অ্যাসারশন ব্যর্থ হয়েছে, `2` রানার ত্রুটি (ভুল ক্যাটালগ / টোকেন).

## যা যাচাই করা হয়েছে

১০ ডিসেম্বর ২০২৬-এ একটি অস্থায়ী Microsoft Foundry প্রজেক্টের সঙ্গে পরীক্ষা করা হয়েছে, যেখানে ছিল একটি `gpt-5.1` ডিপ্লয়মেন্ট।

| ধাপ | ফলাফল |
|------|--------|
| `setup_vector_store.py` ইনডেক্সিংয়ের জন্য অপেক্ষা করে, তারপর এজেন্ট কর্মী-ডিরেক্টরি সম্পর্কিত প্রশ্নের উত্তর দেয় | সরাসরি চালানো হয়েছে |
| স্থানীয়ভাবে হোস্টেড এজেন্ট চালানো: ডিরেক্টরি-ভিত্তিক উত্তর এবং একটি কোডিং উত্তর | সরাসরি চালানো হয়েছে |
| বিকল্প A সোর্স ডিপ্লয়মেন্ট, `show`, `doctor`একটি সেশনে দুটি ইনভোকেশন, যা প্রথম টার্নটি মনে করতে পারে | এর আগের বিল্ড ব্যবহার করে সরাসরি চালানো হয়েছে `azure.ai.agents` এক্সটেনশন (beta.22) এবং আবার চালানো হয়েছে `azd` 1.40.2 দিয়ে এবং `azure.ai.agents` 1.3.1 |
| স্মোক কেসগুলো `hosted-agent/tests/smoke-tests.json` ডিপ্লয় করা এজেন্টের বিরুদ্ধে | প্রথম রান ৭টির মধ্যে ৬টি পাস করেছিল, কারণ এজেন্টটি বিষয়বহির্ভূত অনুরোধের উত্তর দিয়েছিল। পরিসর-সংক্রান্ত নির্দেশনাগুলো `main.py` আরও কঠোর করা হয়েছিল; এরপর পুনরায় চালিয়ে উভয় টুলচেইনে ৭টির মধ্যে ৭টি পাস করে |
| ডিপ্লয় করা এজেন্টের বিরুদ্ধে ChatKit ব্যাকএন্ড: স্ট্রিম করা উত্তর, রিস্টার্টের পর কথোপকথন পুনরুদ্ধার | শুধু আগের এক্সটেনশন বিল্ড দিয়ে সরাসরি চালানো হয়েছে। ফ্রন্টএন্ড বিল্ড করা হয়েছিল, ব্রাউজারে চালিয়ে পরীক্ষা করা হয়নি |
| `azd ai agent delete --force` | সরাসরি চালানো হয়েছে; এজেন্ট ও এর সংস্করণগুলো সরিয়ে ফেলা হয়েছে |
| অফলাইন পরীক্ষা (`hosted-agent` 2, `chatkit-server` 4), কন্টেইনার বিল্ড এবং `/readiness` প্রোব | পরীক্ষা এবং কন্টেইনার বিল্ড স্থানীয়ভাবে সফল হয়; `/readiness` HTTP 200 ফেরত দেয় এবং Docker health check সফল হয়। এগুলো pull request-এর CI চেক হিসেবে কনফিগার করা আছে; পুনর্লিখিত workflow এখনও GitHub-এ চালানো হয়নি |

**চালানো হয়নি:** বিকল্প B (`deploy.py` নিজস্ব রেজিস্ট্রিতে পুশ করা এবং ইমেজটি নিবন্ধন করা),
ম্যানুয়াল GitHub Actions smoke job এবং GitHub-এ হোস্ট করা CI কন্টেইনার বিল্ড।

## সমস্যা সমাধান

### এজেন্ট সাড়া দিচ্ছে না
- যাচাই করুন যে হোস্ট করা এজেন্টটি Microsoft Foundry-তে স্থাপন করা হয়েছে এবং চলছে
- যাচাই করুন যে `HOSTED_AGENT_NAME` আপনার স্থাপনার সঙ্গে মেলে এবং একটি রিলিজ সংস্করণ **সক্রিয়**

### ভেক্টর স্টোরে ত্রুটি
- নিশ্চিত করুন যে `VECTOR_STORE_ID` সঠিকভাবে সেট করা আছে
- যাচাই করুন যে ভেক্টর স্টোরে কর্মীদের ডেটা আছে

### প্রমাণীকরণে ত্রুটি
- চালান `az login` শংসাপত্র রিফ্রেশ করতে
- নিশ্চিত করুন যে Microsoft Foundry প্রকল্পে আপনার অ্যাক্সেস আছে

## সম্পদ

- [Microsoft Foundry হোস্টেড এজেন্ট](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit স্ব-হোস্ট করা উদাহরণ](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions দিয়ে Microsoft Foundry এজেন্টের Smoke Test চালান (ব্লগ)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service-এর সংক্ষিপ্ত বিবরণ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service-এ প্রম্পট এজেন্ট](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [প্রম্পট এজেন্টের সঙ্গে Microsoft Copilot harness ব্যবহার করুন (প্রিভিউ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness-এর ঘোষণা এবং হোস্টেড এজেন্টের স্থিতিস্থাপকতা](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio-তে Microsoft Copilot harness দ্বারা চালিত এজেন্ট](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot-এর ঘোষণামূলক ও কাস্টম ইঞ্জিন এজেন্টের তুলনা](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service-এর সঙ্গে Microsoft Agent Framework-এর ইন্টিগ্রেশন](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry-তে ভূমিকা-ভিত্তিক অ্যাক্সেস নিয়ন্ত্রণ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## পরবর্তী পদক্ষেপ

একটি **নির্দিষ্ট পরীক্ষামূলক এজেন্টের**, জন্য `azd ai agent show --output json` প্রারম্ভিকীকৃত কপিতে
চালানোর আগে নামটি নিশ্চিত করুন `azd ai agent delete --force`. এতে মুছে যাবে **সব সংস্করণ**
এবং এজেন্টের সেশনগুলো বন্ধ হয়ে যাবে। পরীক্ষামূলক কথোপকথন, কর্মী-ডিরেক্টরির
ভেক্টর স্টোর **এবং আলাদাভাবে আপলোড করা এর উৎস ফাইলটি** শুধুমাত্র এই অনুশীলনের জন্য তৈরি করে থাকলে সরান।
আপনার তৈরি করা যেকোনো ইমেজ সরিয়ে ফেলুন। নির্দিষ্ট ল্যাবের
রিসোর্স গ্রুপে কোনো শেয়ার করা প্রকল্প, মডেল বা ডেটা নেই—এটি নিশ্চিত করার পরেই সেটি মুছুন। বন্ধ করুন
স্থানীয় সার্ভারগুলো এবং মুছে ফেলুন `chatkit-server/chatkit_onboarding.db` যদি এর ট্রান্সক্রিপ্ট আর প্রয়োজন না হয়।

আপনার এজেন্ট Microsoft-পরিচালিত পরিকাঠামোয় চলে। এন্টারপ্রাইজ প্রোডাকশনে নিতে —
এর ডেটা কোথায় থাকবে তা নিয়ন্ত্রণ করতে (ডেটা সার্বভৌমত্ব, ব্যক্তিগত নেটওয়ার্কিং, নিজস্ব Azure আনার সুবিধা
Cosmos DB / Storage / AI Search) এবং এর টুলগুলোর ওপর নিয়ন্ত্রণ — এগিয়ে যান
**[পাঠ ৫: প্রোডাকশন হোস্টেড এজেন্ট](../lesson-5-hosted-agents-production/README.md)**, যেখানে
এর মধ্যে গুরুত্বপূর্ণ পার্থক্য ব্যাখ্যা করা হয়েছে **Hosted Agents** এবং **Capability Hosts**.

এজেন্ট স্থাপন করার পর, আপনি এটিও করতে পারেন [রুটিন ব্যবহার করে নির্ধারিত সময়ে চালাতে](../lesson-10-routines/README.md)
(প্রিভিউ) এবং [প্রোডাকশনে এটি পর্যবেক্ষণ করতে](../lesson-12-production-monitoring/README.md).
smoke test ও মূল্যায়নের মাধ্যমে পরিবর্তন আটকে রেখে পরীক্ষিত সংস্করণ প্রচার করতে, দেখুন
[পাঠ ১৩: CI/এজেন্টদের জন্য CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->