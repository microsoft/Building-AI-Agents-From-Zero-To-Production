# পাঠ ২: এজেন্ট তৈরি

পাঠ ১-এ আপনি অনবোর্ডিংয়ের প্রশ্নগুলোকে টুলের সঙ্গে মিলিয়েছিলেন। এখানে আপনি আপনার প্রথম স্থানীয় এজেন্ট কনফিগার করবেন, কর্মী ডিরেক্টরির তথ্য দিয়ে একটি উত্তর যাচাই করবেন এবং দেখবেন কীভাবে একজন সমন্বয়কারী কোনো অনুরোধ বিশেষজ্ঞের কাছে পাঠায়।

## টুল ও সেটআপের নির্দেশনা

### Microsoft Foundry

নমুনাগুলো আপনার Python প্রক্রিয়ায় চলে এবং [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) মডেল ইনফারেন্স ও হোস্ট করা টুলের জন্য ব্যবহার করে। তাদের DevUI খুললে কোনো এজেন্ট ডেপ্লয় হয় না। বার্তা পাঠানো এবং ফাইল সংরক্ষণের জন্য খরচ হতে পারে।

### OpenAI মডেল

এই কোর্সের এজেন্ট কোডের নমুনাগুলো OpenAI মডেল ব্যবহারের জন্য সেটআপ করা হয়েছে [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

অনুসরণ করুন [Microsoft Foundry রিসোর্স সেট আপ করুন](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ডেপ্লয় করতে `gpt-5.1` চ্যাটের জন্য। কোডিংয়ের অনুরোধের ক্ষেত্রে একই প্রজেক্টে `gpt-5-codex` এটিও ডেপ্লয় করুন। লিখে রাখুন **ডেপ্লয়মেন্টের নামগুলো**, যেগুলো মডেলের নামের সঙ্গে মিলতেই হবে এমন নয়।

### Microsoft Agent Framework

আগেই উল্লেখ করা হয়েছে, আমরা ব্যবহার করব [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) আমাদের AI এজেন্ট তৈরি ও সমন্বয়—দুটির জন্যই।

রিপোজিটরির রুট থেকে একটি ভার্চুয়াল এনভায়রনমেন্ট তৈরি করুন, যাতে থাকবে **Python 3.12 বা পরবর্তী সংস্করণ** এবং সেটি সক্রিয় করুন। এরপর কোর্সের নির্দিষ্ট সংস্করণের প্যাকেজগুলো ইনস্টল করুন:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure-এ প্রমাণীকরণ করুন

এজেন্টগুলো আপনার Azure CLI পরিচয়পত্র ব্যবহার করে Microsoft Foundry-তে প্রমাণীকরণ করে
(`AzureCliCredential`)তাই কোনো নমুনা চালানোর আগে আপনাকে সাইন ইন করতে হবে:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

নিশ্চিত করুন যে আপনার অ্যাকাউন্টে Foundry প্রজেক্টে **Foundry User** ভূমিকা রয়েছে, যাতে এটি এজেন্ট তৈরি
ও পরীক্ষা করতে পারে। আগে এই ভূমিকাটির নাম ছিল **Azure AI User**; এর ভূমিকা আইডি এবং মূল
অনুমতিগুলো অপরিবর্তিত রয়েছে। দেখুন [Foundry-তে ভূমিকা-ভিত্তিক অ্যাক্সেস নিয়ন্ত্রণ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
নামের পরিবর্তন চালু হওয়ার সময় পোর্টালে পুরোনো নামটি দেখালে।

### .env ভেরিয়েবল সেটআপ

এই কোর্সের কোডের নমুনাগুলো চালাতে, আপনাকে তৈরি করতে হবে একটি `.env` ফাইল, এই প্রজেক্টের রুট ডিরেক্টরিতে। 

কাজটি সহজ করতে, দেওয়া `.env.example` ফাইলটি কপি করতে পারেন:

```bash
cp .env.example .env
``` 

এই ডেপ্লয়মেন্ট সেটিংগুলো পূরণ করুন:

| ভেরিয়েবল | এটি কী | কোথায় পাবেন |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | আপনার Foundry **প্রজেক্টের** এন্ডপয়েন্ট, যার শেষে থাকবে `/api/projects/<project>` | Foundry পোর্টাল → আপনার প্রজেক্ট → **ওভারভিউ** → *এন্ডপয়েন্ট* |
| `FOUNDRY_MODEL` | আপনার এজেন্ট যে মডেল ডেপ্লয়মেন্টে চলে তার নাম (উদাহরণস্বরূপ `gpt-5.1`) | Foundry পোর্টাল → **মডেল + এন্ডপয়েন্ট** |
| `FOUNDRY_CODING_MODEL` | কোডিংয়ের জন্য ব্যবহৃত ডেপ্লয়মেন্ট (যার ডিফল্ট মান `gpt-5-codex`) | একই প্রজেক্ট → **মডেল + এন্ডপয়েন্ট** |

### কর্মী ভেক্টর স্টোর তৈরি করুন

কর্মী এজেন্ট, হ্যান্ডঅফ ওয়ার্কফ্লো এবং পাঠ ৩—সবই একটি কর্মী ডিরেক্টরিতে অনুসন্ধান করে, যা রাখা আছে
Microsoft Foundry **ভেক্টর স্টোরে**. এটি একবার তৈরি করুন এবং প্রদর্শিত আইডিটি কপি করে বসান আপনার `.env`
এ, `VECTOR_STORE_ID` (রিপোজিটরির রুট থেকে চালান, যাতে এটি আপনার `.env`):

```bash
python setup_vector_store.py
```

উভয় সেটআপ পদ্ধতিই একই [`data/employees.md`](../data/employees.md) নতুন স্টোরে আপলোড করে; যেকোনো একটি চালান। নিজের স্টোরেজ অ্যাকাউন্ট ব্যবহার করলে যাচাই করুন [ফাইল অনুসন্ধানের অনুমতিগুলো](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)যার মধ্যে রয়েছে **Storage Blob Data Contributor** আপলোডের জন্য।

### একটি নমুনা চালান

প্রতিটি এজেন্টের নিজস্ব স্থানীয় DevUI চলে। উদাহরণস্বরূপ:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

খুলুন `http://localhost:8090`. DevUI যদি বেয়ারার টোকেন চায়, তাহলে টার্মিনাল থেকে পাওয়া **স্থানীয় DevUI টোকেন** পেস্ট করুন—আপনার Azure বা GitHub পরিচয়পত্র নয়। “Who manages the AI Engineering Team?” জিজ্ঞেস করুন এবং ডিরেক্টরির সঙ্গে উত্তরটি মিলিয়ে দেখুন। সার্ভার বন্ধ করতে Ctrl+C চাপুন। পাঠ ৩-এ ভেক্টর স্টোরটি আবার ব্যবহার করুন; কোর্স শেষ হলে প্রজেক্ট থেকে সেটি এবং আপলোড করা ফাইলটি সরিয়ে ফেলুন। [`data/employees.md`](../data/employees.md)।

## এই পাঠের এজেন্টগুলো

প্রতিটি নমুনা Microsoft Agent Framework দিয়ে তৈরি স্বতন্ত্র এজেন্ট। একসঙ্গে এগুলো
আপনার তৈরি করা পরিস্থিতিগুলো বাস্তবায়ন করে [পাঠ ১-এ](../lesson-1-agent-design/README.md):

| নমুনা | পাঠ ১-এর পরিস্থিতি | ব্যবহৃত টুল | পোর্ট |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | পরিস্থিতি ১ — কর্মী অনুসন্ধান | Foundry-তে হোস্ট করা **ফাইল অনুসন্ধান** ভেক্টর স্টোরে | 8090 |
| `task-recommendation-agent.py` | পরিস্থিতি ২ — কাজের সুপারিশ | **GitHub MCP** সার্ভার (হোস্ট করা MCP টুল) | 8095 |
| `azure-learning-agent.py` | পরিস্থিতি ৩ — কোড সহকারী (গবেষণা) | **Microsoft Learn MCP** সার্ভার (হোস্ট করা MCP টুল) | 8092 |
| `coding-agent.py` | পরিস্থিতি ৩ — কোড সহকারী (কোড) | কোডিং মডেল সরাসরি; Code Interpreter টুল নেই | 8093 |
| `learning-recommendation-agent.py` | সহায়ক এজেন্ট | Learn MCP + যুক্তি | 8091 |
| `agent-orchestration.py` | মানুষ, শেখা ও কোডিং-সংক্রান্ত প্রশ্ন পাঠায় (GitHub কল করে না) | বহু-এজেন্ট **হ্যান্ডঅফ** সমন্বয় | 8094 |

হ্যান্ডঅফ পরীক্ষা করে দেখতে, চালু করুন `python lesson-2-agent-development/agent-orchestration.py` এবং 8094 পোর্ট খুলুন। জিজ্ঞেস করুন, “HTTP-ট্রিগারযুক্ত Azure Function-এর একটি Python উদাহরণ দেখান।” দেখুন, প্রাথমিক যাচাইকারী কীভাবে ডকুমেন্টেশনের জন্য শেখার এজেন্টের কাছে, তারপর কোডের নমুনার জন্য কোডিং এজেন্টের কাছে অনুরোধটি পাঠায়। নিজে চালানোর আগে তৈরি করা কোডটি পর্যালোচনা করুন।

> **কাজের সুপারিশকারী এজেন্ট সম্পর্কে দ্রষ্টব্য.** `task-recommendation-agent.py` এর প্রয়োজন
> `GITHUB_PERSONAL_ACCESS_TOKEN` আপনার `.env` (এখানে একটি তৈরি করুন
> <https://github.com/settings/personal-access-tokens/new>)। এটি ডেভেলপারের সাম্প্রতিক
> এবং আপনার নির্দিষ্ট করা রিপোজিটরির খোলা ইস্যুগুলো পড়ে। সীমিত মেয়াদের একটি সূক্ষ্ম-নিয়ন্ত্রণযুক্ত
> শুধু-পঠন টোকেন ব্যবহার করুন, যার **বিষয়বস্তু** এবং **ইস্যু** অনুমতি থাকবে কেবল নির্দিষ্ট রিপোজিটরিগুলোতে।
> এজেন্টটি Foundry-এর মাধ্যমে টোকেনটি GitHub-এ পাঠায়। এটি DevUI-তে পেস্ট করবেন না।

Foundry-তে সংস্করণযুক্ত রিসোর্সের সঙ্গে এই প্রক্রিয়াভিত্তিক এজেন্টগুলোর তুলনা করতে, এগিয়ে যান [সংরক্ষিত প্রম্পট এজেন্ট ও Microsoft Copilot harness-এর উদাহরণগুলোতে](./saved-agents/README.md)। টাইপ না করে কোনো ব্যবহারকারীকে এজেন্টের সঙ্গে কথা বলতে দিতে, দেখুন [পাঠ ১১: ভয়েস এজেন্ট](../lesson-11-voice-agents/README.md).

## রিসোর্স

- [Foundry Agent Service-এর সারসংক্ষেপ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service-এ প্রম্পট এজেন্ট](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [প্রম্পট এজেন্টের সঙ্গে Microsoft Copilot harness ব্যবহার করুন (প্রিভিউ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness-এর ঘোষণা এবং হোস্ট করা এজেন্টের স্থিতিস্থাপকতা](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio-তে Microsoft Copilot harness-চালিত এজেন্ট](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot-এর জন্য ঘোষণামূলক ও কাস্টম ইঞ্জিন এজেন্টের তুলনা](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service-এর সঙ্গে Microsoft Agent Framework-এর সংযোগ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry-তে ভূমিকা-ভিত্তিক অ্যাক্সেস নিয়ন্ত্রণ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->