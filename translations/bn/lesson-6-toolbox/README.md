# পাঠ ৬: Microsoft Toolbox — এজেন্টদের জন্য নিয়ন্ত্রিত টুল

লেখক [পাঠ ৫](../lesson-5-hosted-agents-production/README.md) এ চলবে
প্রোডাকশনে
পাঠ ৪-এর এজেন্টে প্রতিটি টুল ছিল **হার্ডকোড করা** এর মধ্যে `main.py` — Microsoft Learn MCP URL,
ফাইল-সার্চ ভেক্টর স্টোর ইত্যাদি। একটি এজেন্টের জন্য এটি কাজ করে। কিন্তু এটি **নয়** এমন একটি
প্রতিষ্ঠানে যেখানে কয়েক ডজন এজেন্ট ও দল রয়েছে।

এই পাঠে পরিচয় করানো হয়েছে **Microsoft Toolbox-এর**: Foundry-তে কিউরেট করা টুলের একটি সেট নির্ধারণ করার পদ্ধতি
একবার **পরিচালনা করা**, কেন্দ্রীয়ভাবে **এবং যেকোনো এজেন্টের কাছে উন্মুক্ত করা**, একটি **একক,
নিয়ন্ত্রিত এন্ডপয়েন্টের মাধ্যমে**. এই [Toolbox পরিষেবাটি সাধারণভাবে উপলভ্য](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
পৃথক টুল এবং ক্লায়েন্ট ইন্টিগ্রেশনের রিলিজ স্ট্যাটাস ভিন্ন হতে পারে।

## শিক্ষণ-উদ্দেশ্য

এই পাঠ শেষে আপনি পারবেন:

- Toolbox যে টুল-ছড়িয়ে পড়ার সমস্যার সমাধান করে, তা ব্যাখ্যা করতে।
- Toolbox টুল কীভাবে তৈরি, খুঁজে বের, ব্যবহার ও নিয়ন্ত্রণ করতে হয়, তা বর্ণনা করতে।
- **তৈরি করতে** Foundry SDK দিয়ে একটি toolbox সংস্করণ।
- **ব্যবহার করতে** একটি স্থানীয় Microsoft Agent Framework এজেন্ট থেকে এক MCP এন্ডপয়েন্টের মাধ্যমে toolbox।
- ব্যবহার করতে **সংস্করণ নিয়ন্ত্রণ** এজেন্ট কোডে পরিবর্তন বা পুনরায় ডিপ্লয় না করেই টুলের পরিবর্তন প্রকাশ করতে।
- প্রয়োগ করতে **নিয়ন্ত্রণ**: RBAC, শংসাপত্র ইনজেকশন এবং গার্ডরেল (RAI) নীতিমালা।

---

## পূর্বশর্ত

1. সম্পন্ন করেছেন [পাঠ ৪](../lesson-4-agentdeployment/README.md) এবং সম্ভব হলে
   [পাঠ ৫](../lesson-5-hosted-agents-production/README.md).
2. একটি **Microsoft Foundry** প্রকল্প, যেখানে toolbox রিসোর্স তৈরি ও পরিচালনার অনুমতি আছে।
3. **Azure CLI** প্রমাণীকৃত: `az login`. নমুনাটি টোকেনের অনুরোধ করে
   `https://ai.azure.com/.default` আপনার ডেভেলপার পরিচয় ব্যবহার করে।
4. **Python 3.12+** কোর্সের নির্ভরতা ইনস্টল করা আছে (`python -m pip install -r requirements.txt`
   রিপোজিটরির মূল ডিরেক্টরিতে).
5. একটি মডেল ডিপ্লয়মেন্ট (যেমন `gpt-5.1`). মূল ডিরেক্টরির `.env`এ, সেট করুন `FOUNDRY_PROJECT_ENDPOINT`
   আপনার প্রকল্পের এন্ডপয়েন্টে এবং `FOUNDRY_MODEL` এ **ডিপ্লয়মেন্টের নাম**.

---

## ১. সমস্যা: টুলের ছড়াছড়ি

একটি এজেন্ট অনেক টুলের ওপর নির্ভর করতে পারে — REST API, MCP সার্ভার, কানেক্টর এবং ফ্লো — প্রতিটির
নিজস্ব প্রমাণীকরণ পদ্ধতি ও দায়িত্বপ্রাপ্ত দল রয়েছে। একটি প্রতিষ্ঠানে ব্যবহারের পরিসর বাড়লে:

- দলগুলো **একই টুল আবার তৈরি করে** স্বাধীনভাবে।
- **শংসাপত্রের নকল কপি তৈরি হয়** বিভিন্ন এজেন্ট ও রিপোজিটরিতে।
- **নিয়ন্ত্রণে অসামঞ্জস্য দেখা দেয়** — প্রত্যেক এজেন্ট নিজে (নীতি প্রয়োগ করে) অথবা তা উপেক্ষা করে।
- এছাড়া **দৃশ্যমানতা খুবই কম** কোন টুল আছে বা কারা সেগুলো ব্যবহার করছে, সে বিষয়ে।

ডেভেলপারদের কাজ থমকে যায় — মডেল সক্ষম নয় বলে নয়, বরং **টুল ইন্টিগ্রেশনই হয়ে ওঠে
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

এন্টারপ্রাইজে ইতিমধ্যেই পরিকাঠামো রয়েছে — গেটওয়ে, শংসাপত্র ভল্ট, নীতিমালা, পর্যবেক্ষণযোগ্যতা।
যেটির অভাব ছিল, তা হলো এমন একটি ডেভেলপার অভিজ্ঞতা যা এগুলোকে প্যাকেজ করে **পুনর্ব্যবহারযোগ্য,
সহজে খুঁজে পাওয়া যায় এবং ডিফল্টভাবেই নিয়ন্ত্রিত**. এটাই Toolbox।

---

## ২. Toolbox কী

একটি **Toolbox** হলো একটি **পরিচালিত Foundry রিসোর্স**. আপনি একবার কিউরেট করা টুলের একটি সেট নির্ধারণ করে সেগুলো পরিচালনা করেন
Foundry-তে কেন্দ্রীয়ভাবে, এবং সেগুলো উন্মুক্ত করেন **একটি MCP-সামঞ্জস্যপূর্ণ এন্ডপয়েন্টের মাধ্যমে** যা যেকোনো
এজেন্ট ব্যবহার করতে পারে। রানটাইমে প্ল্যাটফর্ম সামলায় **শংসাপত্র ইনজেকশন, টোকেন রিফ্রেশ এবং
এন্টারপ্রাইজ নীতি প্রয়োগ**.

Toolbox একটি পরিচালিত রিসোর্স হওয়ায়, আপনি টুল যোগ, সরানো বা পুনরায় কনফিগার করতে পারেন **ছাড়াই
আপনার এজেন্টের কোড পরিবর্তন** — এজেন্টটি সব সময় একই এন্ডপয়েন্টে সংযুক্ত হয়।

এই [Toolbox-এর সংক্ষিপ্ত পরিচিতি](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
টুল নিয়ে কাজ করার চারটি পদ্ধতি বর্ণনা করে:

| স্তম্ভ | যে সুবিধা দেয় |
|--------|-----------------|
| **তৈরি** | টুল নির্বাচন করুন, সংযোগ কনফিগার করুন এবং একটি সংস্করণ প্রকাশ করুন। |
| **খুঁজে বের করা** | প্রতিটি মডেল অনুরোধে সব সংজ্ঞা না দেখিয়ে প্রাসঙ্গিক টুল খুঁজতে টুল সার্চ ব্যবহার করুন। |
| **ব্যবহার** | টুল খুঁজে বের করতে ও কল করতে একটি MCP-সামঞ্জস্যপূর্ণ এন্ডপয়েন্টে এজেন্ট সংযুক্ত করুন। |
| **নিয়ন্ত্রণ** | অ্যাক্সেস, নীতি ও সংস্করণ প্রচার কেন্দ্রীয়ভাবে পরিচালনা করুন। |

ব্যবহারের ইন্টারফেসটি **উন্মুক্ত**: যেকোনো MCP-সামঞ্জস্যপূর্ণ রানটাইম বা ক্লায়েন্ট একটি toolbox ব্যবহার করতে পারে —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio অথবা
কাস্টম কোড।

Toolbox বিভিন্ন ধরনের এজেন্টের মধ্যে ভাগ করে ব্যবহার করা যায়; এটি শুধু হোস্ট করা এজেন্টের জন্য নয়।
Microsoft Copilot harness ব্যবহার করা একটি প্রম্পট এজেন্ট **(প্রিভিউ)** একটি toolbox কল করতে পারে, তবে তার নিজস্ব
ইনস্ট্যান্স পরিচয়ের জন্য প্রকল্পে **Foundry User** ভূমিকা প্রয়োজন, যা আপনার ব্যবহারকারী ভূমিকা থেকে আলাদা।
এজেন্ট তৈরি হওয়ার পরেই এই ভূমিকা বরাদ্দ করুন; দেখুন
[harness পরিচয়ের পূর্বশর্ত](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### একটি toolbox-এ যে ধরনের টুল থাকতে পারে

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **এজেন্ট-টু-এজেন্ট
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill রেফারেন্স (প্রিভিউ), এবং একটি
**গার্ডরেল (RAI) নীতি** যা toolbox স্তরে প্রয়োগ করা হয়।

> **পরামর্শ:** মডেলকে কাছাকাছি ধরনের টুল আলাদা করে চিনতে সাহায্য করতে স্বতন্ত্র নাম ও স্পষ্ট বর্ণনা ব্যবহার করুন।
> দেখুন [toolbox নির্দেশিকা](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> টুল, অঞ্চল, মডেল ও ক্লায়েন্টভিত্তিক সমর্থনের তথ্যের জন্য।

---

## ৩. একটি toolbox তৈরি করুন

কোর্সের `azure-ai-projects` প্যাকেজ ব্যবহার করে, ব্যবহার করুন `project.toolboxes.create_version` এবং একটি
toolbox-নির্দিষ্ট টুল ক্লাস। নিচের উদাহরণটি শুধু-পঠনযোগ্য
Microsoft Learn ডকুমেন্টেশন সার্চ-সহ একটি সংস্করণ প্রকাশ করে। **এটি চালালে আপনার Foundry প্রকল্পে লেখা হয়**. যদি আপনার আগে থেকেই
একটি toolbox থাকে, তাহলে এই ধাপটি বাদ দিয়ে সেটির ভোক্তা এন্ডপয়েন্ট ব্যবহার করুন।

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

পাবলিক Learn MCP সার্ভারের জন্য নিম্নবর্তী কোনো শংসাপত্রের প্রয়োজন নেই। সুরক্ষিত সার্ভারের ক্ষেত্রে,
একটি Foundry **সংযোগ** কনফিগার করুন এবং সেটির `project_connection_id`উল্লেখ করুন; আপনার এজেন্টে API
কী রাখবেন না। আপনি REST API দিয়েও toolbox পরিচালনা করতে পারেন, `azd`অথবা Foundry Toolkit ব্যবহার করতে পারেন।

---

## ৪. আপনার এজেন্ট থেকে toolbox ব্যবহার করুন

একটি toolbox উন্মুক্ত করে একটি **MCP এন্ডপয়েন্ট**. দুটি পদ্ধতি আছে:

| ভূমিকা | এন্ডপয়েন্ট | কখন ব্যবহার করবেন |
|------|----------|-------------|
| **Toolbox ভোক্তা** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | এজেন্ট সংযুক্ত করুন। সব সময় পরিবেশন করে **ডিফল্ট সংস্করণ**. |
| **Toolbox ডেভেলপার** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | প্রচার করার আগে নির্দিষ্ট একটি সংস্করণ পরীক্ষা করুন। |

> **এজেন্টকে সংযুক্ত করুন *ভোক্তা* এন্ডপয়েন্টে.** এটি সব সময় ডিফল্ট সংস্করণ পরিবেশন করে বলে, আপনি
> নতুন সংস্করণ প্রচার করতে পারেন **এজেন্ট কোড পরিবর্তন বা পুনরায় ডিপ্লয় না করেই**.

### স্থানীয় এজেন্ট সংযুক্ত করুন

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) ব্যবহার করে `FoundryToolbox`, যা সরবরাহ করা হয়েছে
প্রি-রিলিজ `agent-framework-foundry-hosting` প্যাকেজে। মডেল সার্ভিসের মাধ্যমে আহ্বান করা হোস্টেড MCP টুলের বিপরীতে,
এই অ্যাডাপ্টারটি আপনার এজেন্ট প্রসেসে চলে। এটি প্রমাণীকরণ করে **দুটিই** টুল খোঁজা এবং টুল কল করা
এবং প্রতিটি টুলের অনুমোদন সেটিংকে Agent Framework-এর অনুমোদন অনুরোধে রূপান্তর করে।

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

আপনার মূল `.env`এ এই ভেরিয়েবলগুলো সেট করুন। আপনার নিজের toolbox-এর বিশ্বস্ত HTTPS এন্ডপয়েন্ট ব্যবহার করুন:
অ্যাডাপ্টারটি ওই URL-এ একটি Foundry bearer token পাঠায়।

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **আগে যাচাই করুন.** একটি প্রমাণীকৃত MCP ক্লায়েন্ট ব্যবহার করুন **নির্দিষ্ট সংস্করণের** এন্ডপয়েন্ট দিয়ে এবং
> `tools/list` টুলের নাম পরীক্ষা করতে। তালিকা পাওয়া মানে টুল খুঁজে পাওয়া প্রমাণিত হয়, নিম্নবর্তী অ্যাক্সেস নয়: সংস্করণ প্রচারের আগে একটি
> শুধু-পঠনযোগ্য টুল কল পরীক্ষা করুন।

### ব্যবহার নমুনাটি চালান

রিপোজিটরির মূল ডিরেক্টরি থেকে:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

পোর্টের জন্য দেখানো স্থানীয় DevUI URL খুলুন **8096**. অনুরোধ করা হলে,
আপনার টার্মিনালে দেখানো DevUI টোকেন ব্যবহার করুন; এটি শুধু এই স্থানীয় সেশনের জন্য। ওপরের উদাহরণে জিজ্ঞাসা করুন, “Microsoft Learn-এ Foundry toolbox-এর পূর্বশর্ত খুঁজুন।” অনুমোদন করার আগে টুলের নাম ও আর্গুমেন্ট পর্যালোচনা করুন।
সার্চ অনুমোদন করার আগে। টুল খুঁজে পাওয়া বা কলের ফলাফলে
ফিরে এলে `401` অথবা `403`ত্রুটি, তবে কোন পরিচয়
toolbox-এ অ্যাক্সেস করছে এবং আলাদাভাবে কোন সংযোগ নিম্নবর্তী পরিষেবায় অ্যাক্সেস করছে, তা যাচাই করুন।

নমুনার সংযোগ পরীক্ষা করতে **Azure ছাড়া**, চালান `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
এটি Foundry প্রকল্পের বদলে একটি loopback MCP সার্ভার ও কৃত্রিম টোকেন ব্যবহার করে।

---

## ৫. সংস্করণ নিয়ন্ত্রণ: নিরাপদে টুলের পরিবর্তন প্রকাশ করুন

Toolbox সংস্করণ নিয়ন্ত্রণের মাধ্যমে পরিবর্তন কখন কার্যকর হবে, তা স্পষ্টভাবে নিয়ন্ত্রণ করতে পারবেন:

1. **তৈরি করুন** আপডেট করা টুল-সেট-সহ একটি নতুন toolbox সংস্করণ।
2. **পরীক্ষা করুন** সেটিকে সংস্করণ-নির্দিষ্ট (ডেভেলপার) এন্ডপয়েন্টে।
3. **প্রচার করুন** সেটিকে `default_version` আপনি প্রস্তুত হলে।

প্রতিটি এজেন্ট, যা **ভোক্তা** এন্ডপয়েন্টে যুক্ত, স্বয়ংক্রিয়ভাবে প্রচারিত সংস্করণ পেয়ে যায় — **কোনো
কোড পরিবর্তন বা পুনরায় ডিপ্লয় ছাড়াই**. (আপনার তৈরি করা প্রথম সংস্করণটি স্বয়ংক্রিয়ভাবে ডিফল্ট হিসেবে প্রচারিত হয়।)

এটি টুল-নিয়ন্ত্রণের ক্ষেত্রে blue/green deploy-এর সমতুল্য: আপনি পরিবর্তনটি আলাদাভাবে যাচাই করেন,
তারপর একবারেই সব ভোক্তার জন্য ডিফল্ট বদলে দেন।

---

## ৬. নিয়ন্ত্রণ: Toolbox কীভাবে নিয়ন্ত্রণ উন্নত করে

Toolbox **ডিফল্টভাবেই নিয়ন্ত্রিত**. নিয়ন্ত্রণের যে বিষয়গুলো আপনার জানা উচিত:

- **RBAC.** বরাদ্দ করুন **Foundry User** ভূমিকা toolbox-এর প্রকল্পে **ডেভেলপারকে** যিনি
  সংস্করণ পরিচালনা করেন এবং OAuth ফ্লোর ক্ষেত্রে, প্রত্যেক **শেষ ব্যবহারকারীকে** যার পরিচয় প্রক্সি করা হয়।
  প্রম্পট এজেন্টের নিজস্ব ইনস্ট্যান্স পরিচয়ের জন্যও এই বরাদ্দ প্রয়োজন। হোস্টেড এজেন্টের ক্ষেত্রে,
  ধরে না নিয়ে যাচাই করুন যে কলকারী পরিচয় ও সংযোগের প্রমাণীকরণ-সংক্রান্ত শর্তগুলো
  আপনার ডেভেলপার অনুমতি রানটাইমেও প্রযোজ্য হবে।
- **কেন্দ্রীয় শংসাপত্র.** টুলের শংসাপত্র Foundry **সংযোগে থাকে,**, এজেন্ট কোডে নয়
  অথবা `.env` ফাইলে। প্ল্যাটফর্ম রানটাইমে সেগুলো ইনজেক্ট করে এবং টোকেন রিফ্রেশ করে।
- **গার্ডরেল (RAI নীতি).** একটি toolbox সংস্করণে নামযুক্ত দায়িত্বশীল-AI নীতি যুক্ত করুন
  `policies.rai_config.rai_policy_name`এর মাধ্যমে। এটি চলে **toolbox স্তরে**, যেকোনো
  মডেল-স্তরের কনটেন্ট ফিল্টার থেকে স্বাধীনভাবে; এটি টুলের ইনপুট ও আউটপুট পরীক্ষা করে।
- **MCP অনুমোদন.** `tools/list` প্রতিটি টুলের নীতির তথ্য জানায়। toolbox এন্ডপয়েন্ট **নিজে থেকে**
  আটকে দেয় `tools/call` এর জন্য `require_approval="always"`নয়: **এজেন্ট রানটাইমকে** থামতে হবে এবং অপেক্ষা করতে হবে
  প্রতিটি কলের আগে ব্যবহারকারীর সিদ্ধান্তের জন্য। অ্যাডাপ্টারের মেটাডেটা নীতির বদলে একটি
  সবার জন্য “কখনোই প্রয়োজন হবে না” সেটিং দেবেন না। দেখুন [টুল অনুমোদন কার্যকর করা](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **ব্যক্তিগত নেটওয়ার্কিং.** এন্টারপ্রাইজের জন্য Toolbox ভার্চুয়াল নেটওয়ার্ক কনফিগারেশন সমর্থন করে, যাতে তারা
  ট্র্যাফিক নিজেদের নেটওয়ার্কের মধ্যে রাখতে পারে।
- **দৃশ্যমানতা.** টুলগুলো কেন্দ্রীয়ভাবে ক্যাটালগভুক্ত থাকায়, অবশেষে আপনি তালিকা পেতে পারেন—কী কী
  আছে এবং কারা সেগুলো ব্যবহার করে।

---

## হাতে-কলমে অনুশীলন

1. **পাঠ ৪ পুনর্গঠন করুন.** পাঠ ৪-এর এজেন্টে Microsoft Learn MCP টুলটি হার্ডকোড করা আছে। কীভাবে আপনি
   সেই টুলটিকে একটি `agent-tools` toolbox-এ সরিয়ে এবং পুনরায় নির্দেশ করবেন `main.py` toolbox ভোক্তা
   এন্ডপয়েন্টে। কী পরিবর্তন হবে `main.py`? আর কী আর সেখানে থাকবে না?
2. **সংস্করণ আপডেটের পরিকল্পনা করুন.** পাঁচটি এজেন্ট ব্যবহার করে এমন একটি লাইভ toolbox-এ আপনাকে Web Search টুল যোগ করতে হবে।
   তৈরি → পরীক্ষা → প্রচারের ধাপগুলো বর্ণনা করুন এবং ব্যাখ্যা করুন কেন ওই পাঁচটি এজেন্টের কোনোটিই
   পুনরায় ডিপ্লয় করার দরকার নেই।
3. **প্রমাণীকরণ পরিচয় নির্বাচন করুন.** OAuth-ভিত্তিক MCP টুল কল করে এমন একটি হোস্টেড এজেন্টের ক্ষেত্রে,
   একটি **Foundry User** ভূমিকা কোন কোন পরিচয়ের দরকার এবং কেন, তা তালিকাভুক্ত করুন।
4. **গার্ডরেল কোথায় বসবে.** মডেল-স্তরের কনটেন্ট ফিল্টার এবং একটি
   toolbox গার্ডরেলের পার্থক্য ব্যাখ্যা করুন, এবং এমন একটি পরিস্থিতির উদাহরণ দিন যেখানে বিশেষভাবে toolbox গার্ডরেল প্রয়োজন।

---

## সম্পর্কিত: স্কিল

একটি toolbox ভাগ করে দেয় **টুল—** (যে জিনিসগুলো কোনো এজেন্ট কল করতে পারে)। একটি **স্কিল** ভাগ করে দেয় **নির্দেশনা—** (এজেন্ট যে জ্ঞান অনুসরণ করে তার একটি সংস্করণযুক্ত প্যাকেজ). [পাঠ ১৪](../lesson-14-memory-and-skills/README.md) (প্রিভিউ) দুটির তুলনা করে এবং স্কিল তৈরি ও সংস্করণ নিয়ন্ত্রণের পদ্ধতি দেখায়।

---

## রিসোর্স

- [Foundry-তে toolbox তৈরি, পরীক্ষা ও ডিপ্লয় করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [টুল ক্যাটালগ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry প্রদানকারী (টুল)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [গার্ডরেলের সংক্ষিপ্ত পরিচিতি](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code-এ Foundry ব্যবহার শুরু করুন (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service-এর সংক্ষিপ্ত পরিচিতি](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service-এ প্রম্পট এজেন্ট](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [প্রম্পট এজেন্টের সঙ্গে Microsoft Copilot harness ব্যবহার করুন (প্রিভিউ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ঘোষণা এবং হোস্টেড-এজেন্টের স্থিতিস্থাপকতা](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio-তে Microsoft Copilot harness-চালিত এজেন্ট](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot-এর ডিক্লারেটিভ ও কাস্টম ইঞ্জিন এজেন্টের তুলনা করুন](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service-এর সঙ্গে Microsoft Agent Framework-এর ইন্টিগ্রেশন](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**পূর্ববর্তী:** [পাঠ ৫ — প্রোডাকশন-হোস্টেড এজেন্ট](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **পরবর্তী:** [পাঠ ৭ — মাল্টি-এজেন্ট ও A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->