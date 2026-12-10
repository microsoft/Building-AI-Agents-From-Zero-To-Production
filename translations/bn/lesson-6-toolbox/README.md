# পাঠ ৬: Microsoft Toolbox — এজেন্টের জন্য নিয়ন্ত্রিত টুল

লিখেছেন [পাঠ ৫](../lesson-5-hosted-agents-production/README.md) আপনার হোস্ট করা এজেন্ট চলে
প্রোডাকশনে, আপনার প্রতিষ্ঠানের প্রয়োজনীয় স্টোরেজ ও পরিচালনব্যবস্থাসহ। তবে
পাঠ ৪-এর এজেন্টটির কথা ভাবুন: প্রতিটি টুল ছিল **হার্ডকোড করা** ভেতরে `main.py` — Microsoft Learn MCP URL,
ফাইল-সার্চ ভেক্টর স্টোর, ইত্যাদি। একটি এজেন্টের জন্য এটি কাজ করে। কিন্তু এটি **স্কেল** করে না
যে প্রতিষ্ঠানে কয়েক ডজন এজেন্ট ও দল রয়েছে।

এই পাঠে পরিচয় করানো হয়েছে **Microsoft Toolbox-এর**: সঙ্গে; Foundry-তে এটি আপনাকে সাজানো টুলসমষ্টি
একবার **সংজ্ঞায়িত করতে**, কেন্দ্রীয়ভাবে **পরিচালনা করতে**, এবং যেকোনো এজেন্টের কাছে একটি **একক,
নিয়ন্ত্রিত এন্ডপয়েন্টের মাধ্যমে প্রকাশ করতে দেয়**.

## শেখার লক্ষ্য

এই পাঠের শেষে আপনি পারবেন:

- Toolbox যে টুল-ছড়িয়ে-পড়ার সমস্যা সমাধান করে, তা ব্যাখ্যা করতে।
- বর্ণনা করতে **নির্মাণ** ও **ব্যবহার** — এই দুই স্তম্ভ এবং Toolbox-এ থাকতে পারে এমন টুলের ধরনগুলো।
- **নির্মাণ করতে** Foundry SDK ব্যবহার করে একটি Toolbox সংস্করণ।
- **ব্যবহার করতে** একটি Microsoft Agent Framework হোস্ট করা এজেন্ট থেকে, একক MCP এন্ডপয়েন্টের মাধ্যমে, একটি Toolbox।
- ব্যবহার করতে **সংস্করণ নিয়ন্ত্রণ** এজেন্টের কোডে পরিবর্তন বা পুনরায় ডেপ্লয় না করেই টুলের পরিবর্তন প্রকাশ করতে।
- প্রয়োগ করতে **পরিচালনা**: RBAC, শংসাপত্র প্রবেশ করানো এবং গার্ডরেল (RAI) নীতিমালা।

---

## পূর্বশর্ত

1. সম্পন্ন করেছেন [পাঠ ৪](../lesson-4-agentdeployment/README.md) এবং আদর্শভাবে
   [পাঠ ৫](../lesson-5-hosted-agents-production/README.md).
2. একটি **Microsoft Foundry** প্রকল্প, যাতে Toolbox রিসোর্স তৈরি ও পরিচালনার অনুমতি আছে।
3. **Azure CLI** প্রমাণীকৃত: `az login`। Foundry Toolbox API-গুলোর জন্য দরকার
   `https://ai.azure.com/.default` টোকেন স্কোপ (যা নিচের কোডে দেখানো হয়েছে).
4. **Python 3.12+** কোর্সের নির্ভরতাগুলো ইনস্টল করা (`pip install -r ../requirements.txt`).
5. বর্তমান, অবসর না নেওয়া কোনো মডেল ডেপ্লয়মেন্ট (উদাহরণস্বরূপ `gpt-5.1`)অবসর নেওয়া GPT-4o এড়িয়ে চলুন / GPT-4.1।

---

## ১. সমস্যা: টুলের ছড়াছড়ি

একটি এজেন্ট অনেক টুলের ওপর নির্ভর করতে পারে—REST API, MCP সার্ভার, কানেক্টর এবং ফ্লো—যেগুলোর প্রত্যেকটির
নিজস্ব প্রমাণীকরণ পদ্ধতি ও দায়িত্বে থাকা দল রয়েছে। কোনো প্রতিষ্ঠানে ব্যবহারের পরিসর বাড়লে:

- দলগুলো **একই টুল আবার তৈরি করে** স্বতন্ত্রভাবে।
- **শংসাপত্রের অনুলিপি তৈরি হয়** এজেন্ট ও রিপোজিটরিগুলোর মধ্যে।
- **পরিচালনা অসামঞ্জস্যপূর্ণ হয়ে পড়ে** — প্রত্যেক এজেন্ট নিজেই নীতি (প্রয়োগ করে) অথবা তা ভুলে যায়।
- এছাড়া **দৃশ্যমানতা খুবই কম** কোন টুল আছে বা কে সেগুলো ব্যবহার করছে, সে বিষয়ে।

ডেভেলপারদের কাজ আটকে যায়—মডেলগুলো সক্ষম নয় বলে নয়, বরং **টুল একীভূত করাই
মূল বাধা হয়ে দাঁড়ায়**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

এন্টারপ্রাইজগুলোর কাছে ইতিমধ্যেই অবকাঠামো রয়েছে—গেটওয়ে, শংসাপত্র ভল্ট, নীতি এবং পর্যবেক্ষণব্যবস্থা।
যেটির অভাব ছিল, তা হলো এমন একটি ডেভেলপার অভিজ্ঞতা, যা এসবকে একত্র করে **পুনর্ব্যবহারযোগ্য,
সহজে খুঁজে পাওয়া যায় এবং ডিফল্টভাবেই নিয়ন্ত্রিত**. সেটিই হলো Toolbox।

---

## ২. Toolbox কী

একটি **Toolbox** হলো একটি **পরিচালিত Foundry রিসোর্স**. আপনি একবার সাজানো টুলসমষ্টি সংজ্ঞায়িত করেন, সেগুলো
Foundry-তে কেন্দ্রীয়ভাবে পরিচালনা করেন এবং সেগুলো প্রকাশ করেন **একটি MCP-সামঞ্জস্যপূর্ণ এন্ডপয়েন্টের মাধ্যমে** যা যেকোনো
এজেন্ট ব্যবহার করতে পারে। রানটাইমে প্ল্যাটফর্ম সামলায় **শংসাপত্র প্রবেশ করানো, টোকেন রিফ্রেশ করা এবং
এন্টারপ্রাইজ নীতি প্রয়োগ**.

Toolbox একটি পরিচালিত রিসোর্স হওয়ায়, আপনি টুল যোগ, অপসারণ বা পুনর্বিন্যাস করতে পারেন **ছাড়াই
আপনার এজেন্টের কোড পরিবর্তন** — এজেন্ট সবসময় একই এন্ডপয়েন্টে সংযোগ করে।

Toolbox চারটি স্তম্ভের মাধ্যমে টুলের জীবনচক্র পরিচালনা করে; **নির্মাণ** এবং **ব্যবহার** এখনই উপলভ্য
:

| স্তম্ভ | অবস্থা | যা করতে দেয় |
|--------|--------|-----------------|
| **নির্মাণ** | এখনই উপলভ্য | টুল বাছাই করুন, কেন্দ্রীয়ভাবে প্রমাণীকরণ কনফিগার করুন এবং এমন পুনর্ব্যবহারযোগ্য Toolbox প্রকাশ করুন, যা যেকোনো দল ব্যবহার করতে পারে। |
| **ব্যবহার** | এখনই উপলভ্য | যেকোনো এজেন্টকে একটি MCP-সামঞ্জস্যপূর্ণ এন্ডপয়েন্টে সংযুক্ত করে Toolbox-এর সব টুল গতিশীলভাবে খুঁজে বের করে চালু করুন। |

ব্যবহারের ইন্টারফেসটি **উন্মুক্ত**: যেকোনো MCP-সামঞ্জস্যপূর্ণ রানটাইম বা ক্লায়েন্ট Toolbox ব্যবহার করতে পারে—
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio, অথবা
নিজস্ব কোড।

### Toolbox-এ থাকতে পারে এমন টুলের ধরন

ওয়েব সার্চ · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **এজেন্ট-থেকে-এজেন্ট
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill রেফারেন্স, পাশাপাশি একটি
**গার্ডরেল (RAI) নীতি** যা Toolbox স্তরে প্রয়োগ করা হয়।

> **পরামর্শ:** একটি `description` যোগ করুন **প্রতিটি** টুলে, যাতে মডেলটি সঠিক টুলটি বেছে নিতে পারে। Toolbox-এ
> সর্বোচ্চ অনুমোদিত **প্রতি ধরনের একটি নামহীন টুল** — একই ধরনের অতিরিক্ত প্রতিটি ইনস্ট্যান্সকে দিন একটি
> স্বতন্ত্র নাম `name`, নইলে `invalid_payload` ত্রুটি হবে।

---

## ৩. একটি Toolbox তৈরি করুন

Foundry SDK দিয়ে Toolbox পরিচালনা করা হয় (Python/.NET/JavaScript), REST API `azd`, এবং
**VS Code-এর জন্য Microsoft Foundry Toolkit**. এখানে Python (`azure-ai-projects`) পদ্ধতিটি দেখানো হয়েছে:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

লক্ষ্য করুন, আপনি কী **করেন** না: এজেন্টে কোনো গোপন তথ্য থাকে না। শংসাপত্র রাখা হয় Foundry
**কানেকশনে** (`project_connection_id`) এবং কল করার সময় প্ল্যাটফর্ম সেগুলো প্রবেশ করায়।

> **প্রিভিউ-সংক্রান্ত নোট.** Toolbox **পরিচালনা** (তৈরি করা/সংস্করণ হালনাগাদ করা) একটি প্রিভিউ সুবিধা।
> উপরের `project.toolboxes.*` অপারেশনগুলো প্রিভিউ SDK বিল্ড, REST API `azd`,
> এবং **VS Code-এর Foundry Toolkit-এ** পাওয়া যায়—এগুলো **নেই** এই কোর্সের অন্যত্র `azure-ai-projects` ব্যবহৃত পিন করা SDK-তে।
> উপরের কোডটিকে Build ধাপের নমুনা হিসেবে ধরুন; ক্লিক করে করার পদ্ধতির জন্য Toolbox তৈরি করুন
> Foundry **পোর্টালে** অথবা **Foundry Toolkit-এ।**. নিচের
> **ব্যবহার** ধাপটি আজই কোর্সের পিন করা SDK দিয়ে কাজ করে।

---

## ৪. আপনার এজেন্ট থেকে Toolbox ব্যবহার করুন

একটি Toolbox একটি **MCP এন্ডপয়েন্ট**. প্রকাশ করে। দুটি পদ্ধতি আছে:

| ভূমিকা | এন্ডপয়েন্ট | কখন ব্যবহার করবেন |
|------|----------|-------------|
| **Toolbox ব্যবহারকারী** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | এজেন্ট সংযুক্ত করুন। সবসময় পরিবেশন করে **ডিফল্ট সংস্করণ**. |
| **Toolbox ডেভেলপার** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | প্রমোট করার আগে একটি নির্দিষ্ট সংস্করণ পরীক্ষা করুন। |

> **এজেন্ট সংযুক্ত করুন *ব্যবহারকারী* এন্ডপয়েন্টে.** যেহেতু এটি সবসময় ডিফল্ট সংস্করণ পরিবেশন করে, তাই আপনি
> নতুন সংস্করণ প্রমোট করতে পারেন **এজেন্টের কোড পরিবর্তন বা পুনরায় ডেপ্লয় না করেই**.

### Microsoft Agent Framework-এ হোস্ট করা এজেন্টের সঙ্গে একীভূত করা

মনে করুন, পাঠ ৪-এর এজেন্টে একটি হার্ডকোড করা MCP টুল যোগ করা হয়েছিল `client.get_mcp_tool(...)`। এর বদলে
Toolbox-এ আপনি নির্দেশ করেন **একটি** `MCPStreamableHTTPTool` Toolbox এন্ডপয়েন্টে—আর এজেন্টটি
পায় **প্রতিটি** Toolbox-এর টুল, যা কেন্দ্রীয়ভাবে নিয়ন্ত্রিত:

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

সংশ্লিষ্ট `.env` (নোট: ব্যবহার করুন **বর্তমান** যেমন কোনো মডেল `gpt-5.1`, **নয়** অবসর নেওয়া
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **আগে যাচাই করুন.** পুরো এজেন্ট যুক্ত করার আগে, একটি MCP ক্লায়েন্ট SDK দিয়ে সংযোগ করুন (`pip install mcp`) এর
> সংস্করণ-নির্দিষ্ট **এন্ডপয়েন্টে** এবং প্রত্যাশামতো লোড হচ্ছে কি না নিশ্চিত করতে টুলের তালিকা দেখুন।

### ব্যবহারের নমুনাটি চালান

এই পাঠে ব্যবহারকারীর দিকের একটি চালানো যায় এমন নমুনা দেওয়া হয়েছে, [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py)। এতে ব্যবহৃত হয়েছে
একই `FoundryChatClient.get_mcp_tool(...)` পাঠ ২-এ শেখা পদ্ধতি, তবে একটি
MCP টুলকে আপনার **Toolbox** এন্ডপয়েন্টে নির্দেশ করে—ফলে এজেন্ট Toolbox-এর প্রতিটি নিয়ন্ত্রিত টুল পায়:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

প্রিন্ট করা `http://localhost:8096` URL খুলুন এবং আপনার কোনো একটি টুল ব্যবহার করে এমন প্রশ্ন করুন। Toolbox-এ টুল যোগ করুন বা আপগ্রেড করুন, তারপর আবার প্রশ্ন করুন—
এই **কোড
পরিবর্তন না করেই** — কেন্দ্রীয় নিয়ন্ত্রণ ও সংস্করণ ব্যবস্থাপনা কার্যকরভাবে দেখতে।

---

## ৫. সংস্করণ ব্যবস্থাপনা: নিরাপদে টুলের পরিবর্তন প্রকাশ করুন

Toolbox-এর সংস্করণ ব্যবস্থাপনার মাধ্যমে পরিবর্তন কখন কার্যকর হবে, তা স্পষ্টভাবে নিয়ন্ত্রণ করতে পারেন:

1. **তৈরি করুন** হালনাগাদ করা টুলসমষ্টিসহ Toolbox-এর একটি নতুন সংস্করণ।
2. **পরীক্ষা করুন** সেটি সংস্করণ-নির্দিষ্ট (ডেভেলপার) এন্ডপয়েন্টে।
3. **প্রমোট করুন** সেটিকে `default_version` যখন প্রস্তুত হবেন।

প্রতিটি এজেন্ট, যা নির্দেশ করে **ব্যবহারকারী** এন্ডপয়েন্টে, প্রমোট করা সংস্করণটি স্বয়ংক্রিয়ভাবে পায়— **কোনো
কোড পরিবর্তন বা পুনরায় ডেপ্লয় ছাড়াই**. (আপনার তৈরি করা প্রথম সংস্করণটি স্বয়ংক্রিয়ভাবে ডিফল্ট হিসেবে প্রমোট হয়।)

এটি টুল-পরিচালনার ক্ষেত্রে ব্লু-/গ্রিন ডেপ্লয়ের সমতুল্য: পরিবর্তনটি আলাদা করে যাচাই করুন,
তারপর একই সঙ্গে সব ব্যবহারকারীর জন্য ডিফল্ট বদলে দিন।

---

## ৬. পরিচালনা: Toolbox কীভাবে নিয়ন্ত্রণ বাড়ায়

Toolbox **ডিফল্টভাবেই নিয়ন্ত্রিত**. আপনার জানা উচিত এমন পরিচালন-নিয়ন্ত্রণগুলো:

- **RBAC.** প্রতিটি পরিচয়কে প্রকল্পে **Foundry User** ভূমিকা দিন: **ডেভেলপারকে** যিনি
  Toolbox-এর সংস্করণ পরিচালনা করেন; **এজেন্টের পরিচালিত পরিচয়কে** (যারা হোস্ট করা এজেন্টের হয়ে টুল চালায়
  রানটাইমে), এবং OAuth ফ্লোর ক্ষেত্রে **শেষ ব্যবহারকারীকে** যার পরিচয় প্রক্সি হিসেবে ব্যবহৃত হয়।
- **কেন্দ্রীভূত শংসাপত্র.** টুলের শংসাপত্র Foundry-র **কানেকশনে থাকে**, এজেন্টের কোডে নয়
  বা `.env` ফাইলে। প্ল্যাটফর্ম সেগুলো প্রবেশ করায় এবং রানটাইমে টোকেন রিফ্রেশ করে।
- **গার্ডরেল (RAI নীতি).** এর মাধ্যমে Toolbox-এর একটি সংস্করণে নামযুক্ত দায়িত্বশীল-AI নীতি যুক্ত করুন
  `policies.rai_config.rai_policy_name`। এটি চলে **Toolbox স্তরে**, যেকোনো
  মডেল-স্তরের কনটেন্ট ফিল্টার থেকে স্বতন্ত্রভাবে, টুলের ইনপুট ও আউটপুট যাচাই করে।
- **MCP অনুমোদন.** প্রতি টুলের `require_approval` নিয়ন্ত্রণ নির্ধারণ করে MCP টুল কলের জন্য অনুমোদন দরকার কি না—
  একই অনুমোদন-প্রবাহের ধারণা, যা আপনি দেখেছিলেন [পাঠ ৫ §৭-এ](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **ব্যক্তিগত নেটওয়ার্কিং.** Toolbox এন্টারপ্রাইজের জন্য ভার্চুয়াল-নেটওয়ার্ক কনফিগারেশন সমর্থন করে, যাদের
  ট্র্যাফিক নিজেদের নেটওয়ার্কের ভেতরে রাখতে হয়।
- **দৃশ্যমানতা.** টুলগুলো কেন্দ্রীয়ভাবে তালিকাভুক্ত থাকায়, অবশেষে আপনি জানতে পারবেন
  কী আছে এবং কে সেগুলো ব্যবহার করে।

---

## ব্যবহারিক অনুশীলন

1. **পাঠ ৪ পুনর্গঠন করুন.** পাঠ ৪-এর এজেন্টে Microsoft Learn MCP টুলটি হার্ডকোড করা আছে। কীভাবে
   আপনি সেই টুলটিকে একটি `agent-tools` Toolbox-এ সরিয়ে এজেন্টকে নির্দেশ করবেন `main.py` Toolbox ব্যবহারকারী
   এন্ডপয়েন্টে। কী পরিবর্তন হবে `main.py`? সেখানে আর কী থাকবে না?
2. **সংস্করণ উন্নীত করার পরিকল্পনা করুন.** পাঁচটি এজেন্ট ব্যবহার করছে এমন একটি সচল Toolbox-এ আপনাকে Web Search টুল যোগ করতে হবে।
   তৈরি → পরীক্ষা → প্রমোট করার ধাপগুলো বর্ণনা করুন এবং ব্যাখ্যা করুন কেন পাঁচটি এজেন্টের কোনোটিকেই
   পুনরায় ডেপ্লয় করতে হবে না।
3. **প্রমাণীকরণের পরিচয়গুলো বাছুন.** একটি হোস্ট করা এজেন্ট যখন OAuth-ভিত্তিক MCP টুলে কল করে
   Toolbox-এর মাধ্যমে, তখন তালিকা করুন কোন পরিচয়গুলোর **Foundry User** ভূমিকা দরকার এবং কেন।
4. **গার্ডরেল কোথায় থাকবে.** মডেল-স্তরের কনটেন্ট ফিল্টার ও
   Toolbox গার্ডরেলের পার্থক্য ব্যাখ্যা করুন এবং এমন একটি পরিস্থিতির উদাহরণ দিন, যেখানে বিশেষভাবে Toolbox গার্ডরেল দরকার।

---

## রিসোর্স

- [Foundry-তে Toolbox তৈরি, পরীক্ষা ও ডেপ্লয় করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [টুল ক্যাটালগ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry প্রদানকারী (টুল)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [গার্ডরেল পরিচিতি](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code-এ Foundry দিয়ে শুরু করুন (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**পূর্ববর্তী:** [পাঠ ৫ — প্রোডাকশনে হোস্ট করা এজেন্ট](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **পরবর্তী:** [পাঠ ৭ — বহু-এজেন্ট ও A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->