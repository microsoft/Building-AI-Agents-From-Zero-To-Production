# একই অনবোর্ডিং কাজ দুটি Foundry প্রম্পট রানটাইমে চালান

একটি [সংরক্ষিত প্রম্পট এজেন্ট](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) আপনার Foundry প্রজেক্টে একটি নাম ও সংস্করণ থাকে। Foundry এর নির্দেশনাগুলো চালায়। এটি Lesson 2-এর DevUI নমুনা থেকে আলাদা, যেখানে Python মডেল কল পরিচালনা করে; এবং [Lesson 4-এর হোস্ট করা এজেন্ট](../../lesson-4-agentdeployment/README.md)থেকে, যেখানে Foundry চালায় **আপনার কোড**.

| এটি করে দেখুন | যা লক্ষ্য করবেন |
| --- | --- |
| [ডিফল্ট প্রম্পট রানটাইম](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | একটি সংস্করণযুক্ত এজেন্ট চেকলিস্টের প্রশ্নের উত্তর দেয়। কোনো কনটেইনার, কাস্টম অর্কেস্ট্রেশন বা হারনেস টুলের প্রয়োজন নেই। |
| [Microsoft Copilot হারনেস (প্রিভিউ)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | এটিও একটি প্রম্পট এজেন্ট। এটি চেকলিস্টটি তার পরিচালিত ওয়ার্কস্পেসে লিখতে পারে এবং পরের টার্নে সেটি পড়তে পারে। চালানোর জন্য কোনো Docker ইমেজ বা স্থানীয় হারনেস নেই। |

## ১. একটি ডিফল্ট প্রম্পট এজেন্ট তৈরি করুন

ইনস্টল করুন [রুটের প্রয়োজনীয় প্যাকেজগুলো](../../../../requirements.txt), সাইন ইন করুন `az login`, এবং কপি করুন [`.env.example`](../../../../.env.example) এখানে `.env` রিপোজিটরির রুটে। সেট করুন `FOUNDRY_PROJECT_ENDPOINT` এবং `FOUNDRY_MODEL` আপনার **প্রজেক্টে** এন্ডপয়েন্ট এবং **ডিপ্লয়মেন্টের নাম**. আপনার পরিচয়ের জন্য দরকার **Foundry User** সেই প্রজেক্টে অ্যাক্সেস।

রিপোজিটরির রুট থেকে:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

খুঁজুন `Created onboarding-…, version …` এর পরে একটি খালি নয় এমন চেকলিস্ট। স্ক্রিপ্টটি অনন্য নামের একটি এজেন্ট তৈরি করে, একটি কথোপকথন শুরু করে, এজেন্টের Responses এন্ডপয়েন্টে কল করে এবং শেষে কথোপকথন ও নমুনা এজেন্টটি মুছে দেয়। SDK-এর `allow_preview=True` সক্ষম করে **এজেন্ট-নির্দিষ্ট ক্লায়েন্টকে**; এটি Copilot হারনেস চালু করে না। এই কলের জন্য মডেল ব্যবহার গণনা করা হবে। পরিষ্কার করার আগে প্রক্রিয়াটি থামিয়ে দিলে, Foundry-তে শুধু মুদ্রিত নমুনা এজেন্টটি মুছুন।

## ২. পরিচালিত Copilot হারনেস ব্যবহার করে দেখুন (সর্বজনীন প্রিভিউ)

ব্যবহার করুন একটি **নতুন এজেন্টের নাম**: এই প্রিভিউ চলাকালে বিদ্যমান এজেন্ট সংস্করণ পরিবর্তন করে হারনেস যোগ বা সরাতে পারবেন না। আগে দেখে নিন [সমর্থিত অঞ্চল ও মডেলগুলো](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . ডিপ্লয়মেন্টে reasoning ও tool calling সমর্থিত হতে হবে; নিজস্ব মডেল ব্যবহারকারী ডিপ্লয়মেন্ট সমর্থিত নয়। এই প্রিভিউতে কোনো উৎপাদন-পর্যায়ের SLA নেই।

ব্যবহার করুন একটি **বিদ্যমান লার্নিং প্রজেক্ট** এবং মডেল ডিপ্লয়মেন্ট। ইনস্টল করুন [azd এবং Foundry এক্সটেনশনগুলো](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), সাইন ইন করুন `azd auth login`, এবং খুলুন `managed-harness` টার্মিনালে। এই শেলের জন্য প্রিভিউ চালু করুন:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash-এ, ব্যবহার করুন `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. azd পরিবেশটি স্পষ্টভাবে সেট করুন: এটি রিপোজিটরির Python থেকে আলাদা `.env`. নিচের প্লেসহোল্ডারগুলো আপনার বিদ্যমান মান দিয়ে প্রতিস্থাপন করুন। যদি `onboarding-checklist` ইতিমধ্যেই ব্যবহৃত হয়ে থাকে, তাহলে সার্ভিসের `name` এর মান `azure.yaml` ডিপ্লয় করার আগে নতুন একটি নামে পরিবর্তন করুন।

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

প্রকাশিত সংস্করণটি পরীক্ষা করুন: এর সংজ্ঞায় থাকা উচিত `kind: prompt`, `harness.type: microsoft_copilot_preview`, এবং হারনেস টুলসেটে শুধু ফাইল পড়া ও/লেখার অনুমতি চালু থাকা উচিত। উদাহরণটির জন্য শেল, ওয়েব অ্যাক্সেস, সাবএজেন্ট বা কোনো টুল সংযোগের প্রয়োজন নেই।

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

শুধু ফাইল লেখার দাবি নয়, রেসপন্স ট্রেসে ফাইল অপারেশনগুলো খুঁজুন। SDK আউটপুটে সেগুলো হলো `function_call` এর মতো আইটেম `create` এবং `view`, প্রতিটির পরে একটি `function_call_output`। দ্বিতীয় টার্নে অবশ্যই ব্যবহার করতে হবে **একই কথোপকথন**. নতুন কথোপকথনে আলাদা ওয়ার্কস্পেস তৈরি হয়, যেখানে ফাইলটি দেখা যায় না; এটি স্থায়ী নথি সংরক্ষণ নয়। SDK কোডে ব্যবহার করুন **এজেন্টের** Responses এন্ডপয়েন্ট এবং প্রতিটি অনুরোধে স্পষ্টভাবে নির্দিষ্ট করা একটি কথোপকথন। এখানে প্রজেক্ট-স্তরের Responses এন্ডপয়েন্ট এর বিকল্প নয়।

চেকলিস্টটি পড়ে শোনানো আর ডাউনলোডযোগ্য ফাইল ফেরত দেওয়া এক বিষয় নয়। তৈরি করা ফাইল ফেরত দিতে বা Toolbox ব্যবহার করতে **এজেন্ট পরিচয়ের** ও প্রজেক্টে Foundry User ভূমিকা থাকতে হবে; শুধু ডেভেলপারকে এই অনুমতি দিলেই যথেষ্ট নয়। এই ল্যাবে এই দুটির কোনোটিরই দরকার নেই।

কাজ শেষ হলে চালান `azd ai agent delete` এই উদাহরণের ডিরেক্টরিতে। নিশ্চিতকরণ প্রম্পটে লক্ষ্য নামটি যাচাই করুন; **কখনোই** শেয়ার করা প্রজেক্ট বা রিসোর্স গ্রুপ মুছবেন না। কোনো স্ক্রিপ্টে, `--no-prompt` এরও প্রয়োজন `--force` স্পষ্ট সম্মতি হিসেবে। দেখুন [Copilot হারনেস ব্যবহার করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) বর্তমান টুল, ফাইল, পরিচয় এবং প্রিভিউ-সংক্রান্ত সীমাবদ্ধতার জন্য।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->