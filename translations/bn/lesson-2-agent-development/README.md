# পাঠ ২: এজেন্ট ডেভেলপমেন্ট

"শূন্য থেকে প্রোডাকশন পর্যন্ত AI এজেন্ট তৈরি" কোর্সের দ্বিতীয় পাঠে স্বাগতম!

এই পাঠে আমরা আলোচনা করব:

- আমাদের AI এজেন্ট তৈরির টুলগুলো
  
- আমাদের ডেভেলপমেন্ট রিসোর্স সেটআপের নির্দেশনা

- AI এজেন্ট ডেভেলপমেন্টের সেরা অনুশীলন
  
- AI এজেন্ট তৈরির কোডের বিস্তারিত পরিচিতি
  
আমাদের AI এজেন্ট তৈরির জন্য কোন টুলগুলো ব্যবহার করব, তা দেখে শুরু করা যাক।

## টুল ও সেটআপের নির্দেশনা

### Microsoft Foundry

বৃহৎ ভাষার মডেলগুলিতে অ্যাক্সেসের জন্য (LLMs) আমরা ব্যবহার করব [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry)Foundry ব্যবহার করতে খরচ হয়, তাই আপনার আগে থেকে অ্যাক্সেস না থাকলে অ্যাকাউন্ট সেটআপের নির্দেশনাগুলো অনুসরণ করতে ভুলবেন না।

### OpenAI মডেল

এই কোর্সের এজেন্ট কোডের নমুনাগুলো OpenAI মডেল ব্যবহারের জন্য সেট আপ করা হয়েছে [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

Foundry ব্যবহার করে কীভাবে মডেল স্থাপন করতে হয়, তা জানতে এই নির্দেশিকাটি দেখুন: [Foundry পোর্টালে Microsoft Foundry মডেল স্থাপন করুন](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

GPT-5 সিরিজের একটি মডেল বেছে নিন (যেমন `gpt-5.1`) এই কোর্সের জন্য। GPT-4o ও GPT-4.1-এর মতো অবসরপ্রাপ্ত মডেল ব্যবহার এড়িয়ে চলুন, কারণ ২০২৬ সালে সেগুলোর জীবনচক্র শেষ হবে।

### Microsoft Agent Framework

আগেই উল্লেখ করা হয়েছে, আমরা [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) আমাদের AI এজেন্ট তৈরি ও সমন্বয়—দুটোর জন্যই ব্যবহার করব।

আপনার লাগবে **Python 3.12 বা তার পরের সংস্করণ**. Microsoft Agent Framework এবং অন্যান্য প্রয়োজনীয় প্যাকেজ ইনস্টল করতে, এই প্রজেক্টের মূল ডিরেক্টরিতে থেকে নিচের কমান্ডটি চালান:

```bash
pip install -r requirements.txt
```

### Azure-এ প্রমাণীকরণ করুন

এজেন্টগুলো আপনার Azure CLI শংসাপত্র ব্যবহার করে Microsoft Foundry-তে প্রমাণীকরণ করে
(`AzureCliCredential`)তাই কোনো নমুনা চালানোর আগে আপনাকে সাইন ইন করতে হবে:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

নিশ্চিত করুন, আপনার অ্যাকাউন্টে **Azure AI User** রোলটি (অথবা সমতুল্য কোনো রোল) Foundry
প্রজেক্টে আছে, যাতে এটি মডেল ও এজেন্ট API ব্যবহার করতে পারে।

### .env ভেরিয়েবল সেটআপ

এই কোর্সের কোডের নমুনাগুলো চালাতে, আপনাকে এই প্রজেক্টের মূল ডিরেক্টরিতে একটি `.env` ফাইল 

সহজ করার জন্য, দেওয়া `.env.example` ফাইলটি কপি করতে পারেন:

```bash
cp .env.example .env
``` 

এরপর এজেন্টরা যে দুটি ভেরিয়েবল পড়ে, সেগুলো পূরণ করুন (এটি `FoundryChatClient` এগুলো শনাক্ত করে
স্বয়ংক্রিয়ভাবে):

| ভেরিয়েবল | এর বিবরণ | কোথায় পাবেন |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | আপনার Foundry **প্রজেক্টের** endpoint, যার শেষে থাকে `/api/projects/<project>` | Foundry পোর্টাল → আপনার প্রজেক্ট → **সংক্ষিপ্ত বিবরণ** → *Endpoints* |
| `FOUNDRY_MODEL` | আপনার এজেন্টগুলো যে মডেল ডিপ্লয়মেন্টে চলে, তার নাম (যেমন `gpt-5.1`) | Foundry পোর্টাল → **মডেল ও endpoints** |

### কর্মীদের vector store তৈরি করুন

একটি নমুনা— **Employee Search Agent** —একটি কর্মী ডিরেক্টরিতে অনুসন্ধান করে, যা রাখা আছে
Microsoft Foundry **vector store-এ**. এটি একবার তৈরি করে, এতে দেখানো ID-টি কপি করে আপনার `.env`
হিসেবে `VECTOR_STORE_ID` (রিপোজিটরির মূল ডিরেক্টরি থেকে চালান, যাতে এটি আপনার `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### একটি নমুনা চালান

প্রতিটি এজেন্ট নিজস্ব স্থানীয় DevUI চালায়। যেমন:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

এরপর দেখানো `http://localhost:<port>` URL ব্রাউজারে খুলে এজেন্টের সঙ্গে চ্যাট করুন।

## এই পাঠের এজেন্টগুলো

প্রতিটি নমুনা Microsoft Agent Framework দিয়ে তৈরি একটি স্বতন্ত্র এজেন্ট। একসঙ্গে এগুলো
আপনার নকশা করা পরিস্থিতিগুলো বাস্তবায়ন করে [পাঠ ১](../lesson-1-agent-design/README.md):

| নমুনা | পাঠ ১-এর পরিস্থিতি | ব্যবহৃত টুল | পোর্ট |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | পরিস্থিতি ১ — কর্মী অনুসন্ধান | Foundry-তে হোস্ট করা **ফাইল অনুসন্ধান** একটি vector store-এ | 8090 |
| `task-recommendation-agent.py` | পরিস্থিতি ২ — কাজের সুপারিশ | **GitHub MCP** সার্ভার (হোস্ট করা MCP টুল) | 8095 |
| `azure-learning-agent.py` | পরিস্থিতি ৩ — কোড সহকারী (গবেষণা) | **Microsoft Learn MCP** সার্ভার (হোস্ট করা MCP টুল) | 8092 |
| `coding-agent.py` | পরিস্থিতি ৩ — কোড সহকারী (কোড) | **Code Interpreter** | 8093 |
| `learning-recommendation-agent.py` | সহায়ক এজেন্ট | Learn MCP + যুক্তি নির্ণয় | 8091 |
| `agent-orchestration.py` | পরিস্থিতিগুলোকে একসূত্রে গাঁথে | বহু-এজেন্ট **হস্তান্তর** সমন্বয় | 8094 |

> **Task Recommendation Agent সম্পর্কে দ্রষ্টব্য.** `task-recommendation-agent.py` এর জন্য একটি
> `GITHUB_PERSONAL_ACCESS_TOKEN` আপনার `.env` (এখানে একটি তৈরি করুন
> <https://github.com/settings/personal-access-tokens/new>)। এটি একজন ডেভেলপারের সাম্প্রতিক
> GitHub কার্যকলাপ পড়ে এবং তার সঙ্গে মেলে এমন ১–৩টি খোলা ইস্যুর সুপারিশ করে—ঠিক পরিস্থিতি ২-এর নকশা অনুযায়ী।
> এটিই একমাত্র নমুনা যা GitHub-এ কল করে; অন্যগুলোর জন্য শুধু আপনার Foundry প্রজেক্টই দরকার।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->