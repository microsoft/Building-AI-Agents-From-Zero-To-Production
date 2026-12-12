# AGENTS.md

এই রিপজিটরিতে কাজ করা AI কোডিং এজেন্ট এবং মানব সহযোগীদের জন্য নির্দেশনা। আপনি যদি একজন
স্বয়ংক্রিয় এজেন্ট হন যিনি এখানে পরিবর্তন করছেন, তাহলে প্রথমে এই ফাইলটি পড়ুন এবং তা অনুসরণ করুন।

## এই রিপজিটরিটি কী

**শূন্য থেকে উৎপাদনে AI এজেন্ট তৈরি করা** একটি মাইক্রোসফট শেখার কোর্স। এটি বিকাশকারীদের শেখায়
কিভাবে ডিজাইন, নির্মাণ, মূল্যায়ন, মোতায়েন এবং পরিচালনা করতে হয় AI এজেন্টগুলি **Microsoft Foundry** ব্যবহার করে
**Microsoft Agent Framework (MAF)** এর সাহায্যে। বিষয়বস্তু একটি পাঠ্যক্রম হিসেবে সংগঠিত,
প্রতিটির সাথে একটি `README.md` এবং চালানোর উপযোগী পাইথন নমুনা রয়েছে।

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

মূল ডকুমেন্ট: `README.md` (এখান থেকেই শুরু করুন), `MIGRATION-GUIDE.md` (SDK মাইগ্রেশন বিস্তারিত), `CHANGELOG.md`।

## স্বর্ণকিয়া নিয়মাবলি

1. **কখনো গোপন তথ্য কমিট করবেন না.** শুধু `*.env.example` ফাইলগুলো ট্র্যাক করা হয়; প্রকৃত `.env` ফাইলগুলো
   git-ignored। নমুনা বা ডকুমেন্টেশনে এন্ডপয়েন্ট, কী, টোকেন বা সংযোগ স্ট্রিং হার্ডকোড করবেন না।
2. **স্পর্শ করবেন না `translations/` অথবা `translated_images/`.** এগুলো স্বয়ংক্রিয়ভাবে তৈরি হয় একটি
   অনুবাদ GitHub Action-এর মাধ্যমে। এগুলো কখনো হাতে সম্পাদনা করবেন না; সোর্স পরিবর্তন শুধু টপ-লেভেলের lesson
   ফাইলগুলোতেই করুন।
3. **অবচয়িত মডেল ব্যবহার করবেন না.** ব্যবহার করুন **`gpt-5.1`** চ্যাটের জন্য/ইভ্যাল এবং **`gpt-5-codex`** কোডিংয়ের জন্য।
   করবেন **না** প্রবর্তন `gpt-4o`, `gpt-4.1`, অথবা কোনো অবসরপ্রাপ্ত মডেল, এবং ব্যবহার করবেন না *GitHub Models*
   (৩০ জুলাই ২০২৬-এ অবসর নিয়েছে) — সব মডেল Microsoft Foundry-এর মাধ্যমে পরিবেশিত হয়। মডেলগুলো অবসর নেয়
   [Learn-এর প্রকাশিত সময়সূচি](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   ১০ ডিসেম্বর ২০২৬ অনুযায়ী, `gpt-5-codex` ১৭ মার্চ ২০২৭-এ অবসর নেবে এবং `gpt-5.1` ১৩ জুলাই ২০২৭-এ। সাপ্তাহিক
   `check_model_lifecycle.py` রানটি ১৮০ দিন আগে সতর্ক করে এবং ৬০ দিন আগে ব্যর্থ হয়। এমন হলে,
   প্রতিস্থাপনটি ডেপ্লয় করুন, ডিফল্টগুলো পরিবর্তন করুন, `.env.example` ফাইলগুলো, `azure.yaml` এবং ডকুমেন্টেশন একসঙ্গে, এবং পুনরায় চালান
   মার্জ করার আগে lesson-গুলোর লাইভ যাচাইগুলো।
4. **বর্তমান SDK API-সারফেস ব্যবহার করুন.** নমুনাগুলো Agent Framework-এর কম্পোনেন্ট প্যাকেজগুলো ব্যবহার করে, যেগুলোর সংস্করণ নির্ধারিত আছে `requirements.txt`
   সহ `FoundryChatClient` এবং **Responses API**. পুরোনো
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` প্যাটার্নগুলো পুনরায় চালু করবেন না।
5. **পরিভাষা হালনাগাদ রাখুন**: *Microsoft Foundry* ("Azure AI Foundry" নয়), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *আপনার নিজের AKS ক্লাস্টারে হোস্ট করা এজেন্ট (BYO AKS, প্রিভিউ)*.

## সেটআপ

```bash
python -m venv .venv
# উইন্ডোজ:  .venv\Scripts\Activate.ps1
# ম্যাকওএস/লিনাক্স:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # নমুনাগুলি আপনার ডেভেলপার পরিচয় দিয়ে প্রমাণীকরণ করে
cp .env.example .env         # তারপর আপনার Foundry প্রকল্পের এন্ডপয়েন্ট + মডেল পূরণ করুন
```

প্রয়োজনীয়তা: **Python 3.12+**, **Azure CLI**, এবং একটি **Microsoft Foundry** প্রকল্প
যেখানে GPT-5-সিরিজ মডেল মোতায়েন আছে। প্রতিটি পাঠের README তার নিজস্ব প্রয়োজনীয়তা এবং প্রয়োজনীয় এনভি ভেরিয়েবল তালিকাভুক্ত করে
(যেখানে থাকে, সেই পাঠ স্তরের `.env.example` দেখুন)।

## নমুনা চালানো

বেশিরভাগ লেসন-২ নমুনা একটি স্থানীয় **DevUI** চালু করে একটি নির্দিষ্ট পোর্টে (যেমন ৮০৯০–৮০৯৬); লেসন ৭ এর A2A
সার্ভার পোর্ট ৯০০০ এ শুনে। সঠিক কমান্ড এবং পোর্টের জন্য প্রতিটি নমুনার ডক্সস্ট্রিং/README দেখুন।
যেহেতু নমুনাগুলি লাইভ Foundry এন্ডপয়েন্ট কল করে, তাই একটি বৈধ `.env` এবং `az login` প্রয়োজন।

## পরিবর্তন যাচাই

ব্যবহার করুন [README-তে থাকা যাচাইকরণ কমান্ডগুলি](./README.md#validate-the-samples).
প্রতিটি Python কন্ট্রাক্ট স্যুটকে তার নিজস্ব পরিবেশে চালান `requirements.txt`.

- **স্ট্যাটিক গেট (কমিটের আগে অবশ্যই পাস করতে হবে):** প্রতিটি নমুনা বাইট-কম্পাইল করে।
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell-এ:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown লিংক:** CI lychee ব্যবহার করে সব উৎস Markdown পরীক্ষা করে। স্থানীয় অ্যাঙ্করগুলো অফলাইনে পরীক্ষা করুন
  এবং সর্বজনীন লিংকগুলো পরীক্ষা করুন `.github/lychee.toml`.
- **অফলাইন কন্ট্র্যাক্ট টেস্ট:** `tests/test_repository_contracts.py` কোনো azd
  `azure.yaml` অনুপস্থিত প্রজেক্ট, এন্ট্রি পয়েন্ট বা Dockerfile নির্দেশ করলে, README-তে নেই এমন কোনো ভেরিয়েবল পড়লে বা
  `.env.example` ডকুমেন্টে উল্লেখ না থাকলে, অথবা CI ম্যাট্রিক্সে কোনো টেস্ট স্যুট না থাকলে বিল্ড ব্যর্থ করে। এটি উৎসগুলোতে আরও খোঁজে
  অবসরে নেওয়া মডেল, লিগ্যাসি ক্লায়েন্ট, GitHub Models এন্ডপয়েন্ট এবং সক্রিয় শনাক্তকারী বা সিক্রেট। এর
  বার্তাগুলোতে ফাইল ও নিয়মের নাম উল্লেখ করা হয়, মিলে যাওয়া মানটি কখনোই নয়।
- **azd সংজ্ঞা ও নথিভুক্ত কমান্ড:** এই `manifests` CI জবটি তালিকাভুক্ত azd এক্সটেনশনগুলো ইনস্টল করে
  এ `.github/azd-extensions.txt`চালায় `azd ai agent doctor --local-only` প্রতিটি `azure.yaml` এটি
  খুঁজে পায়, এবং চালায় `python .github/scripts/check_azd_docs.py`যা Markdown উদাহরণ ও
  GitHub Actions `run:` ব্লকগুলোতে `azd` ইনস্টল করা CLI-তে অনুপস্থিত কমান্ড, সাবকমান্ড ও ফ্ল্যাগ
  পুল রিকোয়েস্টে পিন করা azd এবং
  এক্সটেনশন সংস্করণ ব্যবহার করা হয়; সাপ্তাহিক সময়সূচিতে সর্বশেষ রিলিজও চালানো হয় (`azd ext install
  microsoft.foundry`)তাই, upstream-এ কোনো পরিবর্তন হলে তা শিক্ষার্থীদের কাছে পৌঁছানোর আগেই এখানে দেখা যায়। লিখুন
  `docs-check: skip` অবসরে নেওয়া কমান্ডের ইচ্ছাকৃত উদাহরণ বাদ দিতে কোড ব্লকের ঠিক আগের লাইনে।
  স্থানীয়ভাবে একই এক্সটেনশনগুলো ইনস্টল করুন, তারপর রিপোজিটরির রুট থেকে স্ক্রিপ্টটি চালান।
- **মডেলের জীবনচক্র:** সাপ্তাহিক সময়সূচি ও ম্যানুয়াল রানগুলোতে (পুল রিকোয়েস্টে নয়, কারণ এটি পড়ে
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` উৎসগুলোতে ব্যবহৃত প্রতিটি মডেলের নাম খুঁজে বের করে
  এবং Learn-এর অবসরের সময়সূচির সঙ্গে তুলনা করে। অবসরের ১৮০ দিন আগে এটি সতর্ক করে এবং
  অবসরের ৬০ দিন আগে, অথবা কোনো মডেল অবসরে গেলে, ব্যর্থ হয়। কোর্সে নিষিদ্ধ মডেলগুলো উপেক্ষা করা হয়।
- **স্মোক টেস্ট:** `.github/workflows/smoke-test-hosted-agent.yml` একটি বিদ্যমান হোস্টেড
  ডিফল্ট প্রম্পট বা পরিচালিত harness ডেপ্লয়মেন্ট চালু করতে পারে (`workflow_dispatch` এ `main`, OIDC).
  PR চেকের জন্য Azure ক্রেডেনশিয়াল বা ডেপ্লয়মেন্টের প্রয়োজন নেই। AKS হোস্টিং পাঠটি
  (পাঠ ৮) শুধু অফলাইনে কভার করা হয়: ইউনিট টেস্ট এবং `azd ai agent doctor --local-only`.

CI স্বয়ংক্রিয়ভাবে শনাক্ত করে `.py` ফাইল এবং `azure.yaml` সংজ্ঞাগুলো, তাই নতুন নমুনাগুলো সম্পাদনা ছাড়াই পরীক্ষার আওতায় আসে
ওয়ার্কফ্লো। একটি নতুন টেস্ট স্যুট (একটি `tests/` ফোল্ডারটির পাশে একটি `requirements.txt`) এর জন্য একটি এন্ট্রি দরকার
`python-samples` ; এটি যোগ না করা পর্যন্ত কন্ট্রাক্ট টেস্ট ব্যর্থ হয়। ব্যর্থ হয় এমন কোড কমিট করবেন না
`py_compile`.

## কমিট রীতি

- স্পষ্ট, আদেশমূলক বার্তা সহ ফোকাসড কমিট লিখুন।
- এজেন্ট সাহায্যপ্রাপ্ত কমিটে কো-অথর ট্রেইলার অন্তর্ভুক্ত করুন:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- জেনারেটেড ক্যাশ, ভার্চুয়াল এনভায়রনমেন্ট, বা `.env` ফাইল (সব গিট-অগ্রাহ্য) কমিট করবেন না।

## নির্দিষ্ট পরিবর্তন কোথায় করবেন

| পরিবর্তন | অবস্থান |
|--------|----------|
| কোর্সের বিবরণ / পাঠের লেখা | `lesson-*/README.md` (শুধু সোর্স—কখনোই নয় `translations/`) |
| চালানো যায় এমন কোড | `lesson-*/**.py`, `setup_vector_store.py` |
| নির্ভরতা | `requirements.txt` ফাইল (সংস্করণগুলো নির্দিষ্ট করে রাখুন). Dependabot প্রতি সপ্তাহে দলবদ্ধ আপডেট খোলে; কোর্সের যাচাইকরণ কর্মপ্রবাহ সফল হলেই কেবল সেগুলো মার্জ করুন |
| পরিবেশ ভেরিয়েবলের নথিপত্র | `.env.example`, পাঠ-স্তরের `.env.example` |
| CI / স্থির যাচাই-ধাপ | `.github/workflows/` |
| AI সহকারীদের জন্য কোর্সের দক্ষতা | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->