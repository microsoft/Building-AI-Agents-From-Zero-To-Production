# একই অনবোর্ডিং কাজ দুটি Foundry প্রম্পট রানটাইমে চালান

একটি [সংরক্ষিত প্রম্পট এজেন্টের](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) আপনার Foundry প্রজেক্টে একটি নাম ও সংস্করণ থাকে। Foundry এর নির্দেশনা চালায়। এটি Lesson 2-এর DevUI নমুনা থেকে আলাদা, যেখানে Python মডেল কলগুলো পরিচালনা করে; আবার [Lesson 4-এর হোস্ট করা এজেন্ট থেকেও আলাদা](../../lesson-4-agentdeployment/README.md), যেখানে Foundry চালায় **আপনার কোড**.

| এটি চেষ্টা করুন | যা খেয়াল করবেন |
| --- | --- |
| [ডিফল্ট প্রম্পট রানটাইম](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | সংস্করণযুক্ত এজেন্ট একটি চেকলিস্ট-সংক্রান্ত প্রশ্নের উত্তর দেয়। কোনো কনটেইনার, কাস্টম অর্কেস্ট্রেশন বা হারনেস টুল লাগে না। |
| [Microsoft Copilot হারনেস (প্রিভিউ)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | এটি এখনও একটি প্রম্পট এজেন্ট। এটি চেকলিস্টটি তার পরিচালিত ওয়ার্কস্পেসে লিখতে পারে এবং পরের টার্নে সেটি পড়তে পারে। চালানোর জন্য কোনো Docker ইমেজ বা স্থানীয় হারনেস লাগে না। |

## ১. একটি ডিফল্ট প্রম্পট এজেন্ট তৈরি করুন

ইনস্টল করুন [রুটের আবশ্যক প্যাকেজগুলো](../../../../requirements.txt)দিয়ে সাইন ইন করুন `az login`এবং কপি করুন [`.env.example`](../../../../.env.example) এতে `.env` রিপোজিটরির রুটে। সেট করুন `FOUNDRY_PROJECT_ENDPOINT` এবং `FOUNDRY_MODEL` আপনার **প্রজেক্টের** এন্ডপয়েন্ট ও **ডিপ্লয়মেন্টের নাম**. আপনার পরিচয়ের জন্য প্রয়োজন **Foundry User** ওই প্রজেক্টে অ্যাক্সেস।

রিপোজিটরির রুট থেকে:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

এমন একটি ফলাফল খুঁজুন `Created onboarding-…, version …` এর পরে একটি খালি নয় এমন চেকলিস্ট থাকবে। স্ক্রিপ্টটি একটি স্বতন্ত্র নামে এজেন্ট তৈরি করে, একটি কথোপকথন শুরু করে, এজেন্টের Responses এন্ডপয়েন্টে কল করে এবং শেষ হলে কথোপকথন ও নমুনা এজেন্ট মুছে দেয়। SDK-এর `allow_preview=True` সক্ষম করে **এজেন্ট-নির্দিষ্ট ক্লায়েন্ট**; এটি Copilot হারনেস সক্রিয় করে না। এই কলের জন্য মডেল ব্যবহার বাবদ খরচ হবে। পরিষ্কার করার আগে প্রক্রিয়াটি বন্ধ করে দিলে, Foundry-তে শুধু মুদ্রিত নমুনা এজেন্টটিই মুছুন।

## ২. পরিচালিত Copilot হারনেস ব্যবহার করে দেখুন (সর্বজনীন প্রিভিউ)

ব্যবহার করুন একটি **নতুন এজেন্টের নাম**: এই প্রিভিউ চলাকালে বিদ্যমান এজেন্ট সংস্করণ পরিবর্তন করে হারনেস যোগ বা সরানো যাবে না। আগে দেখে নিন [সমর্থিত অঞ্চল ও মডেলগুলো](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) ডিপ্লয়মেন্টে রিজনিং ও টুল কলিং সমর্থিত হতে হবে; নিজের মডেল নিয়ে আসা ডিপ্লয়মেন্ট সমর্থিত নয়। এই প্রিভিউতে কোনো প্রোডাকশন SLA নেই।

ব্যবহার করুন একটি **বিদ্যমান লার্নিং প্রজেক্ট** ও মডেল ডিপ্লয়মেন্ট। ইনস্টল করুন [azd ও Foundry এক্সটেনশনগুলো](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)দিয়ে সাইন ইন করুন `azd auth login`এবং টার্মিনালে খুলুন `managed-harness` । সেই শেলের জন্য প্রিভিউ সক্রিয় করুন:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash-এ ব্যবহার করুন `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`। azd পরিবেশটি স্পষ্টভাবে সেট করুন: এটি রিপোজিটরির Python পরিবেশ থেকে আলাদা `.env`। নিচের প্লেসহোল্ডারগুলো আপনার বিদ্যমান মান দিয়ে প্রতিস্থাপন করুন। যদি `onboarding-checklist` ইতিমধ্যে ব্যবহৃত হয়ে থাকে, তাহলে সার্ভিসের `name` মানটি `azure.yaml` ডিপ্লয় করার আগে নতুন একটি নামে পরিবর্তন করুন।

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

প্রকাশিত সংস্করণটি পরীক্ষা করুন: এর সংজ্ঞায় থাকতে হবে `kind: prompt`, `harness.type: microsoft_copilot_preview`এবং হারনেস টুলসেটে শুধু ফাইল পড়া/ও লেখার অনুমতি সক্রিয় থাকবে। এই উদাহরণে শেল, ওয়েব অ্যাক্সেস, সাবএজেন্ট বা টুল সংযোগের প্রয়োজন নেই।

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

শুধু ফাইল লেখার দাবি নয়, রেসপন্স ট্রেসে ফাইল অপারেশনগুলো খুঁজুন। SDK আউটপুটে, এগুলো হলো `function_call` এর মতো আইটেম `create` এবং `view`; প্রতিটির পরে একটি `function_call_output`থাকে **একই কথোপকথন**. নতুন কথোপকথনে আলাদা ওয়ার্কস্পেস তৈরি হয় এবং সেখানে ফাইলটি দেখা যায় না; এটি স্থায়ী নথি সংরক্ষণের ব্যবস্থা নয়। SDK কোডে ব্যবহার করুন **এজেন্টের** Responses এন্ডপয়েন্ট এবং প্রতিটি অনুরোধে একটি স্পষ্ট কথোপকথন। এখানে প্রজেক্ট-স্তরের Responses এন্ডপয়েন্ট এর বিকল্প নয়।

চেকলিস্টটি লেখা হিসেবে আবার পড়া আর ডাউনলোডযোগ্য ফাইল ফেরত দেওয়া এক বিষয় নয়। তৈরি করা ফাইল ফেরত দিতে বা Toolbox ব্যবহার করতে **এজেন্টের পরিচয়ের** প্রজেক্টে Foundry User ভূমিকাও থাকতে হবে; শুধু ডেভেলপারকে এই অনুমতি দিলেই যথেষ্ট নয়। এই ল্যাবে এই দুই সক্ষমতার কোনোটিই দরকার নেই।

কাজ শেষ হলে চালান `azd ai agent delete` এই উদাহরণের ডিরেক্টরিতে। নিশ্চিতকরণ প্রম্পটে লক্ষ্য নামটি যাচাই করুন; **কখনোই** শেয়ার করা প্রজেক্ট বা রিসোর্স গ্রুপ মুছবেন না। স্ক্রিপ্টে, `--no-prompt` এরও প্রয়োজন `--force` স্পষ্ট সম্মতি হিসেবে। দেখুন [Copilot হারনেস ব্যবহার করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) বর্তমান টুল, ফাইল, পরিচয় ও প্রিভিউ সীমাবদ্ধতার জন্য।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->