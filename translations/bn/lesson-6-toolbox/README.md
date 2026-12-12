# পাঠ ৬: Microsoft Toolbox — এজেন্টদের জন্য নিয়ন্ত্রিত টুল

লিখেছেন [পাঠ ৫](../lesson-5-hosted-agents-production/README.md) এতে চলে
প্রোডাকশনে, আপনার প্রতিষ্ঠানের প্রয়োজনীয় স্টোরেজ ও গভর্ন্যান্স ব্যবস্থাসহ। তবে
পাঠ ৪-এর এজেন্টটির কথা ভাবুন: প্রতিটি টুল ছিল **হার্ডকোড করা** এর মধ্যে `main.py` — Microsoft Learn MCP URL,
ফাইল-সার্চ ভেক্টর স্টোর ইত্যাদি। একটি এজেন্টের জন্য এটি কাজ করে। কিন্তু এটি **নয়** এমন একটি
প্রতিষ্ঠানের জন্য, যেখানে কয়েক ডজন এজেন্ট ও দল রয়েছে।

এই পাঠে পরিচয় করানো হয়েছে **Microsoft Toolbox-এর**: Foundry-তে টুলের একটি বাছাই করা সেট সংজ্ঞায়িত করার পদ্ধতি
একবার **এবং সেগুলো পরিচালনা করা**, কেন্দ্রীয়ভাবে **যেকোনো এজেন্টের কাছে সেগুলো প্রকাশ করা**, একটি **একক,
নিয়ন্ত্রিত এন্ডপয়েন্টের মাধ্যমে**. এই [Toolbox পরিষেবাটি সাধারণভাবে উপলভ্য](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
আলাদা টুল ও ক্লায়েন্ট ইন্টিগ্রেশনের রিলিজের অবস্থা ভিন্ন হতে পারে।

## শিক্ষণ-উদ্দেশ্য

এই পাঠ শেষে আপনি পারবেন:

- Toolbox যে টুলের অগোছালো বিস্তারের সমস্যা সমাধান করে, তা ব্যাখ্যা করতে।
- Toolbox টুল কীভাবে তৈরি, খুঁজে পাওয়া, ব্যবহার ও নিয়ন্ত্রণ করতে হয়, তা বর্ণনা করতে।
- **তৈরি করতে** Foundry SDK দিয়ে একটি toolbox সংস্করণ।
- **ব্যবহার করতে** একটি স্থানীয় Microsoft Agent Framework এজেন্ট থেকে একটি MCP এন্ডপয়েন্টের মাধ্যমে toolbox।
- ব্যবহার করতে **সংস্করণ নিয়ন্ত্রণ** এজেন্ট কোড পরিবর্তন বা পুনরায় ডিপ্লয় না করেই টুলের পরিবর্তন প্রকাশ করতে।
- প্রয়োগ করতে **গভর্ন্যান্স**: RBAC, শংসাপত্র ইনজেকশন এবং গার্ডরেল (RAI) নীতিমালা।

---

## পূর্বশর্ত

1. সম্পন্ন করেছেন [পাঠ ৪](../lesson-4-agentdeployment/README.md) এবং আদর্শভাবে
   [পাঠ ৫](../lesson-5-hosted-agents-production/README.md).
2. একটি **Microsoft Foundry** প্রকল্প, যেখানে toolbox রিসোর্স তৈরি ও পরিচালনার অনুমতি আছে।
3. **Azure CLI** প্রমাণীকৃত: `az login`. নমুনাটি টোকেন চায়
   `https://ai.azure.com/.default` আপনার ডেভেলপার পরিচয় ব্যবহার করে।
4. **Python 3.12+** কোর্সের নির্ভরতাগুলো ইনস্টল করা (`python -m pip install -r requirements.txt`
   রিপোজিটরির রুট থেকে).
5. একটি মডেল ডিপ্লয়মেন্ট (উদাহরণস্বরূপ `gpt-5.1`). রুটে `.env`সেট করুন `FOUNDRY_PROJECT_ENDPOINT`
   আপনার প্রকল্পের এন্ডপয়েন্টে এবং `FOUNDRY_MODEL` সেট করুন **ডিপ্লয়মেন্টের নামে**.

---

## ১. সমস্যা: টুলের অগোছালো বিস্তার

একটি এজেন্ট অনেক টুলের ওপর নির্ভর করতে পারে—REST API, MCP সার্ভার, কানেক্টর ও ফ্লো—যেগুলোর প্রত্যেকটির
নিজস্ব প্রমাণীকরণ পদ্ধতি ও দায়িত্বপ্রাপ্ত দল রয়েছে। একটি প্রতিষ্ঠানজুড়ে প্রসার বাড়লে:

- দলগুলো **একই টুল আবার তৈরি করে** নিজ নিজ উদ্যোগে।
- **শংসাপত্রের নকল তৈরি হয়** বিভিন্ন এজেন্ট ও রিপোজিটরিতে।
- **গভর্ন্যান্সে অসামঞ্জস্য দেখা দেয়** — প্রতিটি এজেন্ট নিজেই (নীতি প্রয়োগ করে) অথবা তা উপেক্ষা করে।
- এছাড়া রয়েছে **সামান্য দৃশ্যমানতা** কোন টুল আছে বা কারা ব্যবহার করছে, সে বিষয়ে।

ডেভেলপারদের কাজ থমকে যায়—মডেলগুলো অক্ষম বলে নয়, বরং **টুল ইন্টিগ্রেশনই হয়ে ওঠে
প্রধান বাধা**.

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

এন্টারপ্রাইজে ইতিমধ্যেই অবকাঠামো আছে—গেটওয়ে, শংসাপত্র ভল্ট, নীতিমালা, পর্যবেক্ষণযোগ্যতা।
যেটির অভাব ছিল, তা হলো এমন একটি ডেভেলপার অভিজ্ঞতা, যা এগুলোকে একটি **পুনর্ব্যবহারযোগ্য,
সহজে খুঁজে পাওয়া যায় এমন এবং ডিফল্টভাবেই নিয়ন্ত্রিত প্যাকেজে সাজায়**. সেটিই Toolbox।

---

## ২. Toolbox কী

একটি **Toolbox** হলো একটি **পরিচালিত Foundry রিসোর্স**. আপনি একবার বাছাই করা টুলের সেট সংজ্ঞায়িত করেন, সেগুলো পরিচালনা করেন
Foundry-তে কেন্দ্রীয়ভাবে এবং সেগুলো প্রকাশ করেন **একটি MCP-সামঞ্জস্যপূর্ণ এন্ডপয়েন্টের মাধ্যমে** যা যেকোনো
এজেন্ট ব্যবহার করতে পারে। রানটাইমে প্ল্যাটফর্ম সামলায় **শংসাপত্র ইনজেকশন, টোকেন রিফ্রেশ এবং
এন্টারপ্রাইজ নীতি প্রয়োগ**.

Toolbox একটি পরিচালিত রিসোর্স হওয়ায়, আপনি টুল যোগ, অপসারণ বা পুনর্বিন্যাস করতে পারেন **ছাড়াই
আপনার এজেন্টের কোড পরিবর্তন** — এজেন্টটি সবসময় একই এন্ডপয়েন্টে সংযোগ করে।

এই [Toolbox পরিচিতি](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
টুল নিয়ে কাজ করার চারটি উপায় বর্ণনা করে:

| স্তম্ভ | এতে যা করা যায় |
|--------|-----------------|
| **তৈরি** | টুল বেছে নিন, সেগুলোর সংযোগ কনফিগার করুন এবং একটি সংস্করণ প্রকাশ করুন। |
| **খুঁজে পাওয়া** | প্রতিটি মডেল অনুরোধে সব সংজ্ঞা না দেখিয়ে প্রাসঙ্গিক টুল খুঁজতে টুল সার্চ ব্যবহার করুন। |
| **ব্যবহার** | টুল খুঁজে পেতে ও কল করতে একটি MCP-সামঞ্জস্যপূর্ণ এন্ডপয়েন্টে এজেন্ট সংযুক্ত করুন। |
| **নিয়ন্ত্রণ** | অ্যাক্সেস, নীতিমালা ও সংস্করণ প্রচার কেন্দ্রীয়ভাবে পরিচালনা করুন। |

ব্যবহারের ইন্টারফেসটি **উন্মুক্ত**: যেকোনো MCP-সামঞ্জস্যপূর্ণ রানটাইম বা ক্লায়েন্ট Toolbox ব্যবহার করতে পারে—
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio অথবা
কাস্টম কোড।

Toolbox বিভিন্ন ধরনের এজেন্টের মধ্যে শেয়ার করা যায়; এটি শুধু হোস্ট করা এজেন্টের জন্য নয়।
Microsoft Copilot harness ব্যবহারকারী একটি prompt agent **(প্রিভিউ)** Toolbox কল করতে পারে, তবে তার নিজস্ব
ইনস্ট্যান্স পরিচয়ের জন্য প্রকল্পে **Foundry User** ভূমিকা লাগবে, আপনার ব্যবহারকারী ভূমিকা থেকে আলাদাভাবে।
এজেন্ট তৈরি হওয়ার পরই এই ভূমিকা দিন; দেখুন
[harness পরিচয়ের পূর্বশর্ত](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### একটি toolbox-এ অন্তর্ভুক্ত করা যায় এমন টুলের ধরন

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **এজেন্ট-টু-এজেন্ট
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill references (প্রিভিউ), সঙ্গে রয়েছে একটি
**Guardrail (RAI) নীতি** যা toolbox স্তরে প্রয়োগ করা হয়।

> **পরামর্শ:** মডেল যাতে একই ধরনের টুলের পার্থক্য বুঝতে পারে, সে জন্য আলাদা নাম ও স্পষ্ট বিবরণ ব্যবহার করুন।
> দেখুন [toolbox নির্দেশিকা](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> টুল, অঞ্চল, মডেল ও ক্লায়েন্টভিত্তিক সমর্থনের তথ্যের জন্য।

---

## ৩. একটি toolbox তৈরি করুন

কোর্সের `azure-ai-projects` প্যাকেজ ব্যবহার করে, ব্যবহার করুন `project.toolboxes.create_version` এবং একটি
toolbox-নির্দিষ্ট টুল ক্লাস। নিচের উদাহরণে শুধু-পাঠযোগ্য
Microsoft Learn ডকুমেন্টেশন সার্চ-সহ একটি সংস্করণ প্রকাশ করা হয়েছে। **এটি চালালে আপনার Foundry প্রকল্পে লেখা হয়**. যদি আগে থেকেই
আপনার একটি toolbox থাকে, এই ধাপটি এড়িয়ে তার consumer এন্ডপয়েন্ট ব্যবহার করুন।

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

সর্বজনীন Learn MCP সার্ভারের জন্য নিচের দিকের কোনো শংসাপত্র লাগে না। সুরক্ষিত সার্ভারের ক্ষেত্রে,
একটি Foundry **সংযোগ** কনফিগার করুন এবং সেটি উল্লেখ করুন `project_connection_id`; আপনার এজেন্টে API
কী রাখবেন না। REST API ব্যবহার করেও toolbox পরিচালনা করতে পারেন, `azd`, অথবা Foundry Toolkit দিয়ে।

---

## ৪. আপনার এজেন্ট থেকে একটি toolbox ব্যবহার করুন

একটি toolbox প্রকাশ করে একটি **MCP এন্ডপয়েন্ট**. দুটি ধরন রয়েছে:

| ভূমিকা | এন্ডপয়েন্ট | কখন ব্যবহার করবেন |
|------|----------|-------------|
| **Toolbox consumer** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | এজেন্ট সংযুক্ত করে। সবসময় পরিবেশন করে **ডিফল্ট সংস্করণ**. |
| **Toolbox developer** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | প্রচার করার আগে একটি নির্দিষ্ট সংস্করণ পরীক্ষা করে। |

> **এজেন্টগুলোকে সংযুক্ত করুন *consumer* এন্ডপয়েন্টে.** এটি সবসময় ডিফল্ট সংস্করণ পরিবেশন করে বলে, আপনি
> নতুন সংস্করণ প্রচার করতে পারেন **এজেন্টের কোড পরিবর্তন বা পুনরায় ডিপ্লয় না করেই**.

### স্থানীয় এজেন্ট সংযুক্ত করুন

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) ব্যবহার করে `FoundryToolbox`, যা সরবরাহ করা হয়েছে
প্রি-রিলিজ `agent-framework-foundry-hosting` প্যাকেজে। মডেল সার্ভিসের মাধ্যমে ব্যবহৃত হোস্ট করা MCP টুলের বিপরীতে,
এই অ্যাডাপ্টারটি আপনার এজেন্ট প্রসেসে চলে। এটি প্রমাণীকরণ করে **উভয়ই—** টুল খোঁজা ও টুল কল
এবং toolbox-এর প্রতিটি টুলের অনুমোদন সেটিং Agent Framework-এর অনুমোদন অনুরোধে রূপান্তর করে।

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

আপনার রুটে এই ভেরিয়েবলগুলো সেট করুন `.env`. আপনার নিজের toolbox-এর বিশ্বস্ত HTTPS এন্ডপয়েন্ট ব্যবহার করুন:
অ্যাডাপ্টারটি সেই URL-এ Foundry bearer token পাঠায়।

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **আগে যাচাই করুন.** প্রমাণীকৃত MCP ক্লায়েন্ট ব্যবহার করে **সংস্করণ-নির্দিষ্ট** এন্ডপয়েন্টে সংযোগ করুন এবং
> `tools/list` টুলের নাম পরীক্ষা করতে। তালিকা দেখানো মানে টুল খুঁজে পাওয়া নিশ্চিত, নিচের দিকের অ্যাক্সেস নয়: প্রচারের আগে একটি
> শুধু-পাঠযোগ্য টুল কল পরীক্ষা করুন।

### ব্যবহারের নমুনাটি চালান

রিপোজিটরির রুট থেকে:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

পোর্টের জন্য দেখানো স্থানীয় DevUI URL খুলুন **8096**. অনুরোধ করা হলে,
আপনার টার্মিনালে দেখানো DevUI টোকেন ব্যবহার করুন; এটি শুধু এই স্থানীয় সেশনের জন্য। ওপরের উদাহরণে জিজ্ঞাসা করুন, “Microsoft
Learn-এ Foundry toolbox-এর পূর্বশর্তগুলো খুঁজুন।” অনুমোদনের আগে টুলের নাম ও আর্গুমেন্ট পর্যালোচনা করুন। যদি খুঁজে পাওয়া বা কল করার ফলে
ফেরত আসে `401` অথবা `403`তাহলে দেখুন কোন পরিচয়
toolbox-এ অ্যাক্সেস করছে এবং আলাদাভাবে, কোন সংযোগ এর নিচের দিকের সার্ভিসে অ্যাক্সেস করছে।

নমুনার সংযোগ যাচাই করতে **Azure ছাড়া**, চালান `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
এটি Foundry প্রকল্প নয়, বরং একটি loopback MCP সার্ভার ও কৃত্রিম টোকেন ব্যবহার করে।

---

## ৫. সংস্করণ নিয়ন্ত্রণ: টুলের পরিবর্তন নিরাপদে প্রকাশ করুন

Toolbox সংস্করণ নিয়ন্ত্রণের মাধ্যমে পরিবর্তন কখন কার্যকর হবে, তা স্পষ্টভাবে নিয়ন্ত্রণ করা যায়:

1. **তৈরি করুন** হালনাগাদ করা টুল-সেটসহ একটি নতুন toolbox সংস্করণ।
2. **পরীক্ষা করুন** নির্দিষ্ট সংস্করণের (developer) এন্ডপয়েন্টে।
3. **প্রচার করুন** এটিকে `default_version` আপনি প্রস্তুত হলে।

প্রতিটি এজেন্ট যা নির্দেশ করে **consumer** এন্ডপয়েন্টে, সেটি স্বয়ংক্রিয়ভাবে প্রচারিত সংস্করণ পায়— **কোনো
কোড পরিবর্তন বা পুনরায় ডিপ্লয় ছাড়াই**. (আপনার তৈরি করা প্রথম সংস্করণটি স্বয়ংক্রিয়ভাবে ডিফল্ট হিসেবে প্রচারিত হয়।)

এটি টুল গভর্ন্যান্সে ব্লু-/গ্রিন ডিপ্লয়ের সমতুল্য: আপনি একটি পরিবর্তন আলাদাভাবে যাচাই করেন,
তারপর একবারে সব ব্যবহারকারীর জন্য ডিফল্ট বদলে দেন।

---

## ৬. গভর্ন্যান্স: Toolbox কীভাবে নিয়ন্ত্রণ উন্নত করে

Toolbox **ডিফল্টভাবেই নিয়ন্ত্রিত**. আপনার জানা উচিত এমন গভর্ন্যান্স নিয়ন্ত্রণগুলো:

- **RBAC.** প্রদান করুন **Foundry User** টুলবক্সের প্রকল্পে সেই **ডেভেলপারকে** ভূমিকা, যিনি
  সংস্করণ পরিচালনা করেন এবং OAuth ফ্লোর ক্ষেত্রে, প্রতিটি **শেষ ব্যবহারকারীকে** যার পরিচয় প্রক্সি করা হয়।
  Prompt agent-এর নিজস্ব ইনস্ট্যান্স পরিচয়েও এই বরাদ্দ প্রয়োজন। হোস্ট করা এজেন্টের ক্ষেত্রে,
  কলকারী পরিচয় ও সংযোগের প্রমাণীকরণ-শর্ত যাচাই করুন; ধরে নেবেন না যে
  আপনার ডেভেলপার অনুমতিগুলো রানটাইমেও প্রযোজ্য।
- **কেন্দ্রীয় শংসাপত্র.** টুলের শংসাপত্র Foundry **সংযোগে**, থাকে, এজেন্ট কোডে নয়
  বা `.env` ফাইলে। প্ল্যাটফর্ম রানটাইমে সেগুলো ইনজেক্ট করে এবং টোকেন রিফ্রেশ করে।
- **গার্ডরেল (RAI নীতি).** এর মাধ্যমে একটি নামযুক্ত দায়িত্বশীল-AI নীতি toolbox সংস্করণে যুক্ত করুন
  `policies.rai_config.rai_policy_name`. এটি চলে **toolbox স্তরে**, যেকোনো
  মডেল-স্তরের কনটেন্ট ফিল্টার থেকে স্বাধীনভাবে, টুলের ইনপুট ও আউটপুট যাচাই করে।
- **MCP অনুমোদন.** `tools/list` প্রতিটি টুলের নীতি জানায়। toolbox এন্ডপয়েন্ট **বাধা দেয়**
  না `tools/call` —এর জন্য `require_approval="always"`; **এজেন্ট রানটাইমকে** প্রতিটি কলের আগে থামতে এবং অপেক্ষা করতে হবে
  ব্যবহারকারীর সিদ্ধান্তের জন্য। অ্যাডাপ্টারের মেটাডেটা নীতিকে “কখনো প্রয়োজন নেই” ধরনের সার্বিক নিয়ম দিয়ে অকার্যকর করবেন না। দেখুন
  টুল অনুমোদন প্রয়োগ করুন [টুল অনুমোদন প্রয়োগ করুন](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **ব্যক্তিগত নেটওয়ার্কিং.** Toolbox এন্টারপ্রাইজের জন্য ভার্চুয়াল-নেটওয়ার্ক কনফিগারেশন সমর্থন করে, যারা
  ট্র্যাফিক নিজেদের নেটওয়ার্কের ভেতরে রাখতে চায়।
- **দৃশ্যমানতা.** টুলগুলো কেন্দ্রীয়ভাবে ক্যাটালগভুক্ত থাকায়, অবশেষে আপনি জানতে পারেন কী কী
  আছে এবং কারা সেগুলো ব্যবহার করে।

---

## হাতে-কলমে অনুশীলন

1. **পাঠ ৪ পুনর্গঠন করুন.** পাঠ ৪-এর এজেন্টে Microsoft Learn MCP টুলটি হার্ডকোড করা আছে। কীভাবে
   আপনি টুলটিকে একটি `agent-tools` toolbox-এ সরিয়ে এবং নির্দেশ করতে `main.py` toolbox consumer
   এন্ডপয়েন্টে। এতে কী পরিবর্তন হবে `main.py`? সেখানে আর কী থাকবে না?
2. **সংস্করণ উন্নয়নের পরিকল্পনা করুন.** চালু একটি toolbox-এ ব্যবহৃত পাঁচটি
   এজেন্টের জন্য আপনাকে Web Search টুল যোগ করতে হবে। তৈরি → পরীক্ষা → প্রচারের ধাপগুলো বর্ণনা করুন এবং ব্যাখ্যা করুন কেন পাঁচটি এজেন্টের কোনোটিকেই
   পুনরায় ডিপ্লয় করতে হবে না।
3. **প্রমাণীকরণের পরিচয়গুলো নির্বাচন করুন.** OAuth-ভিত্তিক MCP টুলে
   toolbox-এর মাধ্যমে কল করা একটি হোস্ট করা এজেন্টের ক্ষেত্রে, কোন পরিচয়গুলোর **Foundry User** ভূমিকা প্রয়োজন এবং কেন, তা তালিকাভুক্ত করুন।
4. **গার্ডরেল কোথায় প্রয়োগ হবে.** মডেল-স্তরের কনটেন্ট ফিল্টার ও একটি
   toolbox গার্ডরেলের পার্থক্য ব্যাখ্যা করুন, এবং এমন একটি পরিস্থিতির উদাহরণ দিন যেখানে বিশেষভাবে toolbox গার্ডরেল দরকার।

---

## সম্পর্কিত: skills

একটি toolbox শেয়ার করে **টুল** (যে জিনিসগুলো এজেন্ট কল করতে পারে)। একটি **skill** শেয়ার করে **নির্দেশনা** (জ্ঞান-দক্ষতার একটি সংস্করণযুক্ত প্যাকেজ, যা এজেন্ট অনুসরণ করে). [পাঠ ১৪](../lesson-14-memory-and-skills/README.md) (প্রিভিউ) এই দুটির তুলনা করে এবং skill তৈরি ও সংস্করণ করার পদ্ধতি দেখায়।

---

## রিসোর্স

- [Foundry-তে toolbox তৈরি, পরীক্ষা ও ডিপ্লয় করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [টুল ক্যাটালগ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry provider (টুল)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [গার্ডরেল পরিচিতি](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code-এ Foundry ব্যবহার শুরু করুন (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service পরিচিতি](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service-এ prompt agent](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [prompt agent-এর সঙ্গে Microsoft Copilot harness ব্যবহার করুন (প্রিভিউ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness-এর ঘোষণা এবং হোস্ট করা এজেন্টের স্থিতিস্থাপকতা](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio-তে Microsoft Copilot harness দ্বারা চালিত এজেন্ট](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot-এর ঘোষণামূলক ও কাস্টম ইঞ্জিন এজেন্টের তুলনা](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service-এর সঙ্গে Microsoft Agent Framework-এর সমন্বয়](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**আগের:** [পাঠ ৫ — প্রোডাকশন-হোস্টেড এজেন্ট](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **পরবর্তী:** [পাঠ ৭ — মাল্টি-এজেন্ট ও A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->