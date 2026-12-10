# পাঠ ৪: Microsoft Foundry Hosted Agents ও ChatKit দিয়ে এজেন্ট ডেপ্লয়মেন্ট

এই পাঠে দেখানো হয়েছে কীভাবে টুল ব্যবহারকারী একটি এজেন্টকে Microsoft Foundry-তে হোস্টেড এজেন্ট হিসেবে ডেপ্লয় করতে হয় এবং তার সঙ্গে যোগাযোগের জন্য ChatKit-ভিত্তিক ফ্রন্টএন্ড তৈরি করতে হয়।

## আর্কিটেকচার

হোস্টেড এজেন্টটি একটি **একক `DevOnboardingAgent`** (চলছে `gpt-5.1`) যা দুটি হোস্টেড টুল ব্যবহার করে ডেভেলপার অনবোর্ডিং-সংক্রান্ত প্রশ্নের উত্তর দেয়: কর্মী-ডিরেক্টরির ভেক্টর স্টোরের ওপর একটি **File Search** টুল এবং **Microsoft Learn MCP** টুল। একটি ChatKit React ফ্রন্টএন্ড একটি FastAPI ব্যাকএন্ডের সঙ্গে যোগাযোগ করে, যা Foundry-এর মাধ্যমে এজেন্টকে কল করে **Responses API**.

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

1. **Microsoft Foundry Project** North Central US অঞ্চলে
2. **Azure CLI** প্রমাণীকৃত (`az login`)
3. **Azure Developer CLI** (`azd`) ইনস্টল করা
4. **Python 3.12+** এবং **Node.js 18+**
5. **Vector Store** কর্মীদের তথ্য দিয়ে তৈরি

## দ্রুত শুরু

### ১. এনভায়রনমেন্ট ভেরিয়েবল সেট আপ করুন

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Edit .env with your Microsoft Foundry project details
```

### ২. হোস্টেড এজেন্ট ডেপ্লয় করুন

**বিকল্প A: Azure Developer CLI ব্যবহার করে (প্রস্তাবিত)**

```bash
cd hosted-agent
azd auth login
azd agent deploy
```

**বিকল্প B: Docker + Azure Container Registry ব্যবহার করে**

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

### ৩. ChatKit ব্যাকএন্ড চালু করুন

```bash
cd chatkit-server
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

সার্ভারটি চালু হবে `http://localhost:8001`

### ৪. ChatKit ফ্রন্টএন্ড চালু করুন

```bash
cd chatkit-server/frontend
npm install
npm run dev
```

ফ্রন্টএন্ডটি চালু হবে `http://localhost:3000`

### ৫. অ্যাপ্লিকেশনটি পরীক্ষা করুন

খুলুন `http://localhost:3000` আপনার ব্রাউজারে এবং এই প্রশ্নগুলো করে দেখুন:

**কর্মী অনুসন্ধান:**
- "আমি এখানে নতুন! এখানে কি কেউ Microsoft-এ কাজ করেছেন?"
- "Azure Functions নিয়ে কার অভিজ্ঞতা আছে?"

**শেখার রিসোর্স:**
- "Kubernetes-এর জন্য একটি শেখার রূপরেখা তৈরি করুন"
- "ক্লাউড আর্কিটেকচারের জন্য আমার কোন সার্টিফিকেশনগুলো নেওয়া উচিত?"

**কোডিং সহায়তা:**
- "CosmosDB-তে সংযোগের জন্য Python কোড লিখতে আমাকে সাহায্য করুন"
- "কীভাবে একটি Azure Function তৈরি করতে হয়, আমাকে দেখান"

**মাল্টি-এজেন্ট প্রশ্ন:**
- "আমি ক্লাউড ইঞ্জিনিয়ার হিসেবে কাজ শুরু করছি। কার সঙ্গে যোগাযোগ করা উচিত এবং কী শেখা উচিত?"

## প্রকল্পের কাঠামো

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

## এজেন্ট ও তার টুলসমূহ

হোস্টেড এজেন্টটি একটি **একক এজেন্ট** (`DevOnboardingAgent`, যার সংজ্ঞা রয়েছে `hosted-agent/main.py`) যা অনবোর্ডিংয়ের তিনটি ক্ষেত্র পরিচালনা করে। আলাদা সাব-এজেন্ট সমন্বয় করার বদলে এটি প্রতিটি সক্ষমতাকে একটি টুল হিসেবে প্রকাশ করে (অথবা সরাসরি মডেলের ওপর নির্ভর করে):

| সক্ষমতা | যেভাবে পরিচালিত হয় | টুল |
|-----------|------------------|------|
| **কর্মী অনুসন্ধান ও যোগাযোগ** | কর্মী-ডিরেক্টরির ভেক্টর স্টোরের ওপর Foundry হোস্টেড File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **শেখা ও প্রশিক্ষণ** | Microsoft Learn MCP সার্ভার (হোস্টেড MCP টুল) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **কোডিং সহায়তা** | সরাসরি পরিচালনা করে `gpt-5.1` মডেল — কোনো বাহ্যিক টুল নেই | — |

এজেন্টটি তৈরি করা হয় `client.as_agent(name="DevOnboardingAgent", instructions=..., tools=[file_search_tool, learn_mcp_tool])` এবং পরিবেশন করা হয় `from_agent_framework(agent).run()`.

> **নকশা-সংক্রান্ত নোট.** এই পাঠের আগের খসড়াগুলোতে একটি ব্যবহার করা হয়েছিল `HandoffBuilder` মাল্টি-এজেন্ট ওয়ার্কফ্লো (Triage → বিশেষজ্ঞরা)। প্রকাশিত এজেন্টটি একটি একক টুল-ব্যবহারকারী এজেন্ট, যা অনবোর্ডিং ধরনের প্রশ্নোত্তরের জন্য ডেপ্লয় করা ও বোঝা সহজ। মাল্টি-এজেন্ট সমন্বয় ও হ্যান্ডঅফের উদাহরণের জন্য পাঠ ২ এবং পাঠ ৩ দেখুন।

## হোস্টেড এজেন্টের স্মোক টেস্ট (CI গেট)

একটি হোস্টেড এজেন্ট "সফলভাবে" ডেপ্লয় করা শুধু এটুকুই প্রমাণ করে যে কন্ট্রোল প্লেন
সংজ্ঞাটি গ্রহণ করেছে — এটি **প্রমাণ করে না** যে এজেন্টটি আসলেই উত্তর দেয়। অনুপস্থিত ডিপেনডেন্সি,
ভুল মডেল রাউটিং বা মেয়াদোত্তীর্ণ সংযোগের কারণে এজেন্টের অবস্থা সফল দেখালেও সেটি নীরব থাকতে পারে।

এই পাঠে একটি হালকা **স্মোক টেস্ট** রয়েছে, যা ডেপ্লয়মেন্ট-পরবর্তী দ্রুত ও কম খরচের
গেট হিসেবে কাজ করে। এটি ব্যবহার করে [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action, যাতে এজেন্টের Foundry **Responses** এন্ডপয়েন্টে প্রম্পট POST করা যায়
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
এবং ফেরত আসা টেক্সট যাচাই করা যায়। এটি কয়েক সেকেন্ডের মধ্যে ভাঙা ডেপ্লয়মেন্ট, প্রমাণীকরণের রিগ্রেশন,
সিস্টেম-প্রম্পটের বিচ্যুতি এবং থ্রেডিংয়ের ত্রুটি শনাক্ত করে।

> স্মোক টেস্ট **বিকল্প নয়** এখানে বর্ণিত পূর্ণ মূল্যায়নের
> [পাঠ ৩](../lesson-3-agent-evals/README.md) — এগুলো তার পরিপূরক। স্মোক টেস্ট
> উত্তর দেয় *"এজেন্টে পৌঁছানো যাচ্ছে কি, সেটি সাড়া দিচ্ছে কি এবং মৌলিক প্রম্পট প্রত্যাশা অনুসরণ করছে কি?"*;
> মূল্যায়ন উত্তর দেয় *"উত্তরটি কতটা ভালো?"*. প্রতিটি ডেপ্লয়মেন্টে কম খরচের গেটটি চালান।

### কী পরীক্ষা করা হয়

ক্যাটালগটি রয়েছে [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
এবং এজেন্টের তিনটি ক্ষেত্রের পাশাপাশি প্রম্পট অনুসরণ ও একাধিক টার্নের থ্রেডিং পরীক্ষা করে:

| পরীক্ষা | যা যাচাই করে |
|------|------------------|
| `reachability` | এজেন্ট ফাঁকা নয় এমন প্রাসঙ্গিক টেক্সট দিয়ে সাড়া দেয় |
| `employee-search` | ফাইল-অনুসন্ধান ক্ষেত্রটি একটি স্বাভাবিক ফলাফল ফেরত দেয় `200` (উত্তরটি তথ্যের ওপর নির্ভরশীল) |
| `learning-path` | শেখার ক্ষেত্রটি বিষয়টি পুনরুল্লেখ করে এবং রূপরেখার মতো উত্তর দেয় |
| `coding-assistance` | কোডিং ক্ষেত্রটি কোডের মতো দেখতে Python উত্তর দেয় |
| `prompt-adherence-offtopic` | প্রসঙ্গবহির্ভূত অনুরোধের বিস্তারিত উত্তর না দিয়ে তা অন্যদিকে পরিচালিত হয় |
| `threading-turn-1/2` | কথোপকথনের অবস্থা বিভিন্ন টার্নে ধরে রাখা হয় এর মাধ্যমে `previous_response_id` |

### CI-তে এটি চালান

এখানে থাকা ওয়ার্কফ্লোতে [`.github/workflows/smoke-test-hosted-agent.yml`](../../../.github/workflows/smoke-test-hosted-agent.yml)
দুটি জব আছে:

- **`static`** — একটি দ্রুত, Azure-নিরপেক্ষ গেট, যা প্রতিটি পুল রিকোয়েস্ট ও পুশে চলে:
  এটি সব Python সোর্স কম্পাইল করে (`py_compile`) এবং Markdown লিংক পরীক্ষা করে। কোনো সিক্রেট
  প্রয়োজন হয় না, তাই এটি ফর্কের পুল রিকোয়েস্টেও কাজ করে।
- **`smoke`** — নিচের Azure-সংযুক্ত স্মোক টেস্ট। এটি চাহিদামতো চালানো যায়
  (Actions → **Agent CI (static + smoke)** → Run workflow) এবং আপনার ওয়ার্কফ্লোর পরে ধারাবাহিকভাবে চালানো যায়
  ডেপ্লয় করার।

রিপোজিটরির এই **ভেরিয়েবল** এবং **সিক্রেট** স্মোক জবের জন্য কনফিগার করুন:

| ধরন | নাম | মান |
|------|------|-------|
| ভেরিয়েবল | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| ভেরিয়েবল | `HOSTED_AGENT_NAME` | ডেপ্লয় করা এজেন্টের নাম (যেমন `dev-onboarding` — আপনার ডেপ্লয়মেন্টের সঙ্গে মিলতে হবে) |
| সিক্রেট | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC ফেডারেটেড পরিচয়, যার জন্য `azure/login` |

রানার পরিচয়ের প্রয়োজন **`Azure AI User`** ভূমিকা **Foundry প্রকল্পের পরিসরে** যাতে সেটি
Responses (এবং conversations) ডেটা-প্লেন এন্ডপয়েন্ট কল করতে পারে। এটি দিন এভাবে:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "Azure AI User" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### লোকালি চালান

পুশ করার আগে একই ক্যাটালগ চালাতে পারেন। এই পরিসরের জন্য একটি ডেটা-প্লেন টোকেন সংগ্রহ করুন
`https://ai.azure.com/` এবং রানারকে আপনার ডেপ্লয়মেন্টের দিকে নির্দেশ করুন:

```bash
# Audience MUST be https://ai.azure.com/ (cognitiveservices.azure.com tokens are rejected)
export FOUNDRY_TOKEN=$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)

git clone https://github.com/JFolberth/ai-smoketest && cd ai-smoketest
python runner.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file ../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

এক্সিট কোড: `0` সব পাস করেছে, `1` একটি যাচাই ব্যর্থ হয়েছে, `2` রানার ত্রুটি (ত্রুটিপূর্ণ ক্যাটালগ / টোকেন).

## সমস্যা সমাধান

### এজেন্ট সাড়া দিচ্ছে না
- হোস্টেড এজেন্টটি Microsoft Foundry-তে ডেপ্লয় করা হয়েছে এবং চলছে কি না যাচাই করুন
- পরীক্ষা করুন `HOSTED_AGENT_NAME` এবং `HOSTED_AGENT_VERSION` আপনার ডেপ্লয়মেন্টের সঙ্গে মেলে কি না

### ভেক্টর স্টোরের ত্রুটি
- নিশ্চিত করুন `VECTOR_STORE_ID` সঠিকভাবে সেট করা আছে
- ভেক্টর স্টোরে কর্মীদের তথ্য আছে কি না যাচাই করুন

### প্রমাণীকরণের ত্রুটি
- চালান `az login` ক্রেডেনশিয়াল রিফ্রেশ করতে
- নিশ্চিত করুন যে আপনার Microsoft Foundry প্রকল্পে অ্যাক্সেস আছে

## রিসোর্স

- [Microsoft Foundry Hosted Agents ডকুমেন্টেশন](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [ChatKit ইন্টিগ্রেশনের নমুনা](https://github.com/microsoft/agent-framework/tree/main/python/samples/demos/chatkit-integration)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions দিয়ে Microsoft Foundry Agents-এর স্মোক টেস্ট (ব্লগ)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)

---

## পরবর্তী ধাপ

আপনার এজেন্ট Microsoft-পরিচালিত অবকাঠামোতে চলে। এটিকে এন্টারপ্রাইজ প্রোডাকশনে নিতে —
এর তথ্য কোথায় থাকে তা নিয়ন্ত্রণ করতে (ডেটা সার্বভৌমত্ব, প্রাইভেট নেটওয়ার্কিং, নিজস্ব Azure
Cosmos DB / Storage / AI Search) এবং এর টুলগুলো নিয়ন্ত্রণ করতে — এগিয়ে যান
**[পাঠ ৫: প্রোডাকশন হোস্টেড এজেন্ট](../lesson-5-hosted-agents-production/README.md)**, যেখানে
এই দুটির মধ্যে গুরুত্বপূর্ণ পার্থক্য ব্যাখ্যা করা হয়েছে: **Hosted Agents** এবং **Capability Hosts**.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->