# শূন্য থেকে প্রোডাকশন পর্যন্ত AI এজেন্ট তৈরি

![শূন্য থেকে প্রোডাকশন পর্যন্ত AI এজেন্ট তৈরি](../../translated_images/bn/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 বহু-ভাষা সমর্থন

#### অনুবাদ রক্ষণাবেক্ষণ করেন [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[আরবি](../ar/README.md) | [বাংলা](./README.md) | [বুলগেরীয়](../bg/README.md) | [বার্মিজ (মিয়ানমার)](../my/README.md) | [চীনা (সরলীকৃত)](../zh-CN/README.md) | [চীনা (ঐতিহ্যবাহী, হংকং)](../zh-HK/README.md) | [চীনা (ঐতিহ্যবাহী, ম্যাকাও)](../zh-MO/README.md) | [চীনা (ঐতিহ্যবাহী, তাইওয়ান)](../zh-TW/README.md) | [ক্রোয়েশীয়](../hr/README.md) | [চেক](../cs/README.md) | [ড্যানিশ](../da/README.md) | [ডাচ](../nl/README.md) | [এস্তোনীয়](../et/README.md) | [ফিনিশ](../fi/README.md) | [ফরাসি](../fr/README.md) | [জার্মান](../de/README.md) | [গ্রিক](../el/README.md) | [হিব্রু](../he/README.md) | [হিন্দি](../hi/README.md) | [হাঙ্গেরীয়](../hu/README.md) | [ইন্দোনেশীয়](../id/README.md) | [ইতালীয়](../it/README.md) | [জাপানি](../ja/README.md) | [কন্নড়](../kn/README.md) | [খমের](../km/README.md) | [কোরীয়](../ko/README.md) | [লিথুয়ানীয়](../lt/README.md) | [মালয়](../ms/README.md) | [মালয়ালম](../ml/README.md) | [মারাঠি](../mr/README.md) | [নেপালি](../ne/README.md) | [নাইজেরিয়ান পিজিন](../pcm/README.md) | [নরওয়েজীয়](../no/README.md) | [ফারসি (ফার্সি)](../fa/README.md) | [পোলিশ](../pl/README.md) | [পর্তুগিজ (ব্রাজিল)](../pt-BR/README.md) | [পর্তুগিজ (পর্তুগাল)](../pt-PT/README.md) | [পাঞ্জাবি (গুরুমুখী)](../pa/README.md) | [রোমানীয়](../ro/README.md) | [রুশ](../ru/README.md) | [সার্বীয় (সিরিলিক)](../sr/README.md) | [স্লোভাক](../sk/README.md) | [স্লোভেনীয়](../sl/README.md) | [স্প্যানিশ](../es/README.md) | [সোয়াহিলি](../sw/README.md) | [সুইডিশ](../sv/README.md) | [তাগালগ (ফিলিপিনো)](../tl/README.md) | [তামিল](../ta/README.md) | [তেলুগু](../te/README.md) | [থাই](../th/README.md) | [তুর্কি](../tr/README.md) | [ইউক্রেনীয়](../uk/README.md) | [উর্দু](../ur/README.md) | [ভিয়েতনামি](../vi/README.md)

> **স্থানীয়ভাবে ক্লোন করতে চান??**
>
> এই রিপোজিটরিতে ৫০টিরও বেশি ভাষায় অনুবাদ রয়েছে, যার ফলে ডাউনলোডের আকার উল্লেখযোগ্যভাবে বেড়ে যায়। অনুবাদ ছাড়া ক্লোন করতে sparse checkout ব্যবহার করুন:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> এতে অনেক দ্রুত ডাউনলোডের মাধ্যমে কোর্স সম্পন্ন করার জন্য প্রয়োজনীয় সবকিছু পাবেন।
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI এজেন্ট ডেভেলপমেন্ট লাইফসাইকেলের মৌলিক বিষয় শেখানোর একটি কোর্স

[![GitHub লাইসেন্স](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub অবদানকারী](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub ইস্যু](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub পুল রিকোয়েস্ট](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR স্বাগত](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 শুরু করা

এই কোর্সে AI এজেন্ট তৈরি ও ডিপ্লয় করার মৌলিক বিষয় নিয়ে পাঠ রয়েছে।

প্রতিটি পাঠ আগেরটির ওপর ভিত্তি করে তৈরি, তাই শুরু থেকে শুরু করে শেষ পর্যন্ত এগোনোর পরামর্শ দিচ্ছি।

AI এজেন্টের বিষয়গুলো সম্পর্কে আরও জানতে চাইলে, দেখে নিতে পারেন [নতুনদের জন্য AI এজেন্ট কোর্স](https://aka.ms/ai-agents-beginners).

### অন্য শিক্ষার্থীদের সঙ্গে পরিচিত হন, প্রশ্নের উত্তর পান

AI এজেন্ট তৈরি করতে গিয়ে আটকে গেলে বা কোনো প্রশ্ন থাকলে, আমাদের নির্দিষ্ট Discord চ্যানেলে যোগ দিন [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### আপনার যা প্রয়োজন

১ ও ৫ নম্বর পাঠে নকশা ও প্রোডাকশন-সংক্রান্ত সিদ্ধান্তের ওপর জোর দেওয়া হয়েছে। অন্য পাঠগুলোতে চালানো যায় এমন নমুনা রয়েছে। আপনি [এই রিপোটি ফর্ক করে](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) নিজের একটি কপি তৈরি করতে পারেন।

এই কোর্সে বর্তমানে যা ব্যবহার করা হয়:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — ডিপ্লয় করা **GPT-5 সিরিজের** মডেলসহ একটি প্রজেক্ট (উদাহরণস্বরূপ `gpt-5.1`). **করবেন** অবসরপ্রাপ্ত GPT-4o / GPT-4.1 মডেলগুলো ব্যবহার করবেন না।
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — চালানোর আগে `az login` দিয়ে সাইন ইন করুন
- **Python 3.12 বা পরবর্তী সংস্করণ**

শুরু করার আগে নিশ্চিত করুন যে এই পরিষেবাগুলো ব্যবহারের সুযোগ আপনার আছে।

**মডেলের জীবনচক্র:** Foundry মডেলগুলো ঘোষিত সময়সূচি অনুযায়ী অবসরে যায়। ১০ ডিসেম্বর ২০২৬ অনুযায়ী, Microsoft Learn-এ উল্লেখ আছে যে `gpt-5-codex` (কোডিং এজেন্টের মডেলটি) অবসরে যাবে **১৭ মার্চ ২০২৭-এ** এবং `gpt-5.1` অবসরে যাবে **১৩ জুলাই ২০২৭-এ**; নতুন GPT-5 ও GPT-6 মডেলগুলো সাধারণভাবে উপলভ্য। বেশিরভাগ টেক্সট-এজেন্ট নমুনা পরিবেশ ভেরিয়েবল থেকে ডিপ্লয়মেন্টের নাম পড়ে, যেমন `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` অথবা `MODEL_DEPLOYMENT`; কিছু নমুনায় এটি আবশ্যক, অন্যগুলোতে ডিফল্ট মান থাকে। নতুন মডেলে যেতে সেটি ডিপ্লয় করুন এবং নমুনার ভেরিয়েবল বা সংরক্ষিত এজেন্ট কনফিগারেশন পরিবর্তন করুন। কয়েকটি ম্যানিফেস্টে সরাসরি মডেল নির্দিষ্ট করা আছে, যার মধ্যে পাঠ ৮-এরটিও রয়েছে `azure.yaml`. শুরু করার আগে [মডেল অবসরের সময়সূচি](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) দেখে নিন। এই কোর্সে উল্লেখ করা কোনো মডেল অবসরের কাছাকাছি এলে সাপ্তাহিক CI পরীক্ষা সতর্ক করে।

### কন্টেইনারে ডেভেলপ করুন

এই [devcontainer কনফিগারেশনে](../../.devcontainer/devcontainer.json) Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`)এবং Docker CLI, Python ও Bicep
এর VS Code এক্সটেনশন রয়েছে। এটি GitHub Codespaces-এও কাজ করে।

1. স্থানীয়ভাবে ডেভেলপ করতে Docker Desktop (অথবা Docker-সামঞ্জস্যপূর্ণ অন্য কোনো রানটাইম) এবং VS Code-এর **Dev Containers** এক্সটেনশন ইনস্টল করে Docker চালু করুন।
2. VS Code-এ এই রিপোজিটরি খুলুন এবং চালান **Dev Containers: Reopen in Container** Command Palette থেকে, অথবা রিপোজিটরির জন্য একটি Codespace তৈরি করুন।
3. সেটআপ সম্পূর্ণ হলে স্বয়ংক্রিয়ভাবে নির্বাচিত Python ও নতুন টার্মিনালের জন্য রুট Python নির্ভরতাগুলো ইনস্টল হবে `/home/vscode/.venvs/course`. আপনার হোস্ট OS-এ তৈরি করা ভার্চুয়াল এনভায়রনমেন্ট সক্রিয় করবেন না।
4. রুটে একটি `.env` তৈরি করুন [`.env.example`](../../.env.example)থেকে, আগে থেকে থাকা মানগুলো অক্ষুণ্ণ রেখে Microsoft Foundry প্রজেক্ট ও মডেলের সেটিংস পূরণ করুন।
5. কন্টেইনার টার্মিনালে `az login --use-device-code`দিয়ে সাইন ইন করুন। ডিপ্লয়মেন্টের পাঠগুলোর জন্য আরও চালান `azd auth login --use-device-code`.

নমুনা চালাতে পাঠের নির্দেশনা অনুসরণ করুন। DevUI পোর্ট **8090-8096**, A2A
সার্ভার পোর্ট **9000**, এবং ChatKit পোর্ট **3000** ও **8001** স্বয়ংক্রিয়ভাবে ফরোয়ার্ড করা হয়।
কন্টেইনার সেটআপের সময় কোনো এজেন্ট চালু হয় না এবং Azure-এর কোনো রিসোর্স তৈরি করা হয় না।

পাঠ ৪-এ অতিরিক্ত ব্যাকএন্ড, হোস্টেড-এজেন্ট ও ফ্রন্টএন্ড নির্ভরতা রয়েছে। এর
[সেটআপ নির্দেশনা](./lesson-4-agentdeployment/README.md)অনুসরণ করুন এবং এর Python উপাদানগুলোর জন্য আলাদা
ভার্চুয়াল এনভায়রনমেন্ট ব্যবহার করুন, যাতে প্রতিটি নিজস্ব নির্ভরতাগুলো ব্যবহার করে।
ফ্রন্টএন্ড প্যাকেজ ইনস্টল করুন `npm ci`
এর ফ্রন্টএন্ড ডিরেক্টরি থেকে।

ডেভ কন্টেইনারের Python 3.12 দিয়ে কোর্সের নমুনা ও ChatKit চালানো যায়। তবে
হোস্টেড রানটাইমের জন্য এর Python 3.13 Dockerfile অথবা পাঠের `azd` সোর্স
ডিপ্লয়মেন্ট ব্যবহার করুন; উভয় ক্ষেত্রেই ডেভ কন্টেইনার থেকে আলাদাভাবে রানটাইম নির্বাচন করা হয়।

ব্রাউজারভিত্তিক GitHub Codespaces ব্যবহার করলে, সেই ডিরেক্টরি থেকে ফ্রন্টএন্ড চালু করার সময়
ফরোয়ার্ড করা হোস্টনেমটি স্পষ্টভাবে অনুমোদন করুন
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

কন্টেইনারটি পাঠ ৪-এর ইমেজ তৈরি করতে হোস্ট Docker ডেমন ব্যবহার করতে পারে। তাই কেবল
বিশ্বস্ত রিপোজিটরি খুলুন, কারণ Docker-এ প্রবেশাধিকার থাকলে হোস্ট ডেমন নিয়ন্ত্রণ করা যায়।
আপনার হোস্টের Azure পরিচয়পত্র কন্টেইনারে মাউন্ট করা হয় না; কন্টেইনার পুনর্নির্মাণের
পর আবার সাইন ইন করুন। আগে থেকে থাকা `.env` ফাইলগুলো কন্টেইনার সেটআপে কখনো ওভাররাইট করা হয় না।

> **💰 খরচ ও পরিষ্কার করা.** হাতে-কলমে করা পাঠগুলো প্রকৃত Azure রিসোর্স তৈরি করে—একটি Microsoft Foundry
> প্রজেক্ট, একটি মডেল ডিপ্লয়মেন্ট, একটি ভেক্টর স্টোর এবং (পাঠ ৪–৬-এ) হোস্টেড এজেন্ট ও টুলবক্স।
> এগুলো চালু থাকা অবস্থায় খরচ হতে পারে। কোনো পাঠ—বা পুরো কোর্স—শেষ হলে, আপনার আর প্রয়োজন নেই এমন
> রিসোর্স মুছে ফেলুন। সবকিছু একটি নির্দিষ্ট রিসোর্স গ্রুপে রাখাই সবচেয়ে সহজ উপায়;
> কাজ শেষে পুরো গ্রুপটি মুছে দিন:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> এছাড়াও Foundry পোর্টাল থেকে আলাদা এজেন্ট, ভেক্টর স্টোর ও টুলবক্স মুছে ফেলতে পারেন।

> **মডেল সম্পর্কে নোট.** এই কোর্সে সব মডেল পরিবেশন করা হয় **Microsoft Foundry-এর মাধ্যমে**. এটি **ব্যবহার**
> করে *GitHub Models*, যা অবসরে গেছে **৩০ জুলাই ২০২৬-এ** — Microsoft Foundry হলো
> সরকারি মাইগ্রেশন পথ। GitHub Models-কে কল করে এমন পুরোনো কোড থাকলে, সেটিকে Foundry-এর
> মডেল ডিপ্লয়মেন্টে নির্দেশ করুন।

শুরু করুন [এজেন্টের ধরন নির্বাচন](./lesson-1-agent-design/README.md#choosing-an-agent-type)
করে Foundry prompt ও hosted agent, Microsoft Copilot harness-এর **(প্রিভিউ)** তুলনা করতে
এবং Microsoft 365 Copilot agent-এর। কোর্সে Developer Onboarding Agent-এর
যুক্তি আপনার কোডেই রাখা হয়, আর Foundry এর প্রোডাকশন হোস্টিং পরিচালনা করে।

কোডে পার্থক্য দেখতে চালান [সংরক্ষিত prompt agent ও managed harness ল্যাবটি](./lesson-2-agent-development/saved-agents/README.md). ডিফল্ট prompt agent একটি অনবোর্ডিং চেকলিস্ট দেয়। harness উদাহরণটি সেটি একটি কথোপকথনের ওয়ার্কস্পেসে সংরক্ষণ করে এবং পরের ধাপে আবার পড়ে। নিজের Python প্রসেস Foundry-কে চালাতে দিতে চাইলে তার বদলে ব্যবহার করুন [পাঠ ৪](./lesson-4-agentdeployment/README.md) . মডেল, টুল বা প্রিভিউ রানটাইম বেছে নেওয়ার আগে [Foundry উপলভ্যতার টেবিল](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) দেখে নিন।

## 🗃️ পাঠসমূহ

| **পাঠ**         | **বিবরণ**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [এজেন্টের নকশা](./lesson-1-agent-design/README.md)       | আমাদের “Developer Onboarding” এজেন্ট ব্যবহারের ক্ষেত্র এবং কার্যকর এজেন্ট কীভাবে নকশা করতে হয় তার পরিচিতি  |
| [এজেন্ট ডেভেলপমেন্ট](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework ব্যবহার করে (MAF)নতুন ডেভেলপারদের অনবোর্ডিংয়ে সহায়তার জন্য বিশেষায়িত এজেন্টের একটি সেট তৈরি করুন।       |
| [এজেন্ট মূল্যায়ন](./lesson-3-agent-evals/README.md)  | Microsoft Foundry ব্যবহার করে জানুন আমাদের AI এজেন্টগুলো কতটা ভালো কাজ করছে এবং কীভাবে তাদের উন্নত করা যায়। |
| [এজেন্ট ডিপ্লয়মেন্ট](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry hosted agents ও OpenAI ChatKit ব্যবহার করে দেখুন, কীভাবে একটি AI এজেন্ট প্রোডাকশনে ডিপ্লয় করতে হয়।       |
| [প্রোডাকশন হোস্টেড এজেন্ট](./lesson-5-hosted-agents-production/README.md)   | একটি হোস্টেড এজেন্টকে এন্টারপ্রাইজ প্রোডাকশনে নিয়ে যান: Hosted Agents বনাম Capability Hosts, নিজের স্টোরেজ ব্যবহার, মেমরি ও গভর্ন্যান্স।       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | একবার টুল সংজ্ঞায়িত করে কেন্দ্রীয়ভাবে পরিচালনা করুন: একটি টুলবক্স তৈরি করুন, একটি MCP এন্ডপয়েন্টের মাধ্যমে এজেন্ট থেকে সেটি ব্যবহার করুন এবং নিরাপদে টুলের সংস্করণ নিয়ন্ত্রণ করুন।       |
| [মাল্টি-এজেন্ট ও A2A](./lesson-7-multi-agent-a2a/README.md)   | এজেন্টগুলোকে নেটওয়ার্কযুক্ত পরিষেবা হিসেবে সাজান: ওপেন Agent-to-Agent (A2A) প্রোটোকলের মাধ্যমে একটি এজেন্ট উন্মুক্ত করুন এবং দূরবর্তী এজেন্টকে সমকক্ষ হিসেবে ব্যবহার করুন।       |
| [আপনার নিজস্ব AKS-এ হোস্ট করা এজেন্ট (প্রিভিউ)](./lesson-8-hosted-agents-on-aks/README.md)   | আপনার পরিচালিত Kubernetes ক্লাস্টারে হোস্ট করা এজেন্ট চালান: নিজের AKS ব্যবহার করুন, যৌথ পরিচালন মডেল অনুসরণ করুন, ক্লাস্টারের প্রাথমিক যাচাই করুন এবং ডিপ্লয়মেন্ট নির্দেশিকা অনুসরণ করুন।       |
| [এজেন্ট অপ্টিমাইজার (প্রিভিউ)](./lesson-9-agent-optimizer/README.md)   | মূল্যায়ন-চালিত পুনরাবৃত্ত প্রক্রিয়ায় একটি এজেন্টকে উন্নত করুন: প্রাথমিক মান নির্ধারণ করুন, Agent Optimizer-কে সম্ভাব্য বিকল্প প্রস্তাব করতে দিন, তারপর সেরাটি পর্যালোচনা করে প্রয়োগ করুন।       |
| [রুটিন (প্রিভিউ)](./lesson-10-routines/README.md)   | সময়সূচি অনুযায়ী বা কোনো ইভেন্টের প্রতিক্রিয়ায় এজেন্ট চালান, চালানোর ইতিহাস দেখুন এবং টোকেন খরচ বন্ধ করতে রুটিন মুছে ফেলুন।       |
| [ভয়েস এজেন্ট](./lesson-11-voice-agents/README.md)   | এজেন্টকে কণ্ঠ দিন: পরিচালিত ভয়েস এজেন্ট তৈরি করুন, মাইক্রোফোন ছাড়াই Python থেকে তার সঙ্গে কথা বলুন এবং ইভেন্ট প্রবাহ, বিলম্ব ও নিরাপত্তা সম্পর্কে জানুন।       |
| [প্রোডাকশন পর্যবেক্ষণ](./lesson-12-production-monitoring/README.md)   | চালু করার পর এজেন্ট পরিচালনা করুন: Application Insights-এ ট্রেস পাঠান, KQL দিয়ে সেগুলো অনুসন্ধান করুন এবং ধারাবাহিক মূল্যায়নের মাধ্যমে লাইভ ট্র্যাফিকের মান নির্ধারণ করুন (প্রিভিউ).       |
| [এজেন্টদের জন্য CI/CD/এজেন্টে রিগ্রেশন ঠেকান: GitHub Actions-এ মূল্যায়ন ও স্মোক টেস্ট চালান এবং পরীক্ষিত সংস্করণ প্রোডাকশনে উন্নীত করুন।](./lesson-13-agent-cicd/README.md)   | এজেন্টদের জন্য CI/CD       |
| [মেমরি ও দক্ষতা (প্রিভিউ)](./lesson-14-memory-and-skills/README.md)   | কথোপকথনজুড়ে এজেন্টকে দীর্ঘমেয়াদি স্মৃতি দিন এবং পুনর্ব্যবহারযোগ্য, সংস্করণযুক্ত দক্ষতা প্যাকেজ করে এজেন্টের সঙ্গে যুক্ত করুন।       |


## নমুনাগুলো যাচাই করুন

এই [কোর্স যাচাইকরণ ওয়ার্কফ্লো](../../.github/workflows/smoke-test-hosted-agent.yml) পুল রিকোয়েস্ট, পুশ `main`-এ এবং সাপ্তাহিকভাবে চলে। সাপ্তাহিক রান এই রিপোজিটরির বাইরের পরিবর্তনও শনাক্ত করে, যেমন নির্ভরতা, নতুন azd বা Foundry এক্সটেনশন রিলিজ এবং স্থানান্তরিত ডকুমেন্টেশন। প্যাকেজ ইনস্টল করার জন্য এসব জবে নেটওয়ার্ক অ্যাক্সেস দরকার, তবে **কোনো Azure অ্যাকাউন্ট, মডেল ডিপ্লয়মেন্ট, PAT বা বাস্তব `.env`**.

| যাচাই | স্থানীয়ভাবে পুনরায় চালান |
| --- | --- |
| Python নমুনার আচরণ ও SDK সামঞ্জস্য | একটি **আলাদা ভার্চুয়াল এনভায়রনমেন্ট** রিপোজিটরির রুটে (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, এর রানটাইমের সঙ্গে সামঞ্জস্যপূর্ণ)এবং `lesson-4-agentdeployment/chatkit-server` (3.12)। প্রতিটিতে চালান `python -m pip install -r requirements.txt`, `python -m pip check`তারপর `python -m unittest discover -v -s tests`. |
| রিপোজিটরির চুক্তি | রুট স্যুইটের অংশ (`tests/test_repository_contracts.py`)। কোনো azd সংজ্ঞা অনুপস্থিত এন্ট্রি পয়েন্ট, Dockerfile বা প্রজেক্ট ফোল্ডার নির্দেশ করলে, অনথিভুক্ত ভেরিয়েবল পড়লে, অথবা CI যে টেস্ট স্যুট চালায় না—এমন হলে এটি ব্যর্থ হয়। এটি অবসরপ্রাপ্ত মডেল, লিগ্যাসি ক্লায়েন্ট এবং লাইভ শনাক্তকারী বা গোপন তথ্যের জন্য সোর্সও পরীক্ষা করে। |
| ChatKit ফ্রন্টএন্ড | থেকে `lesson-4-agentdeployment/chatkit-server/frontend`চালান `npm ci` এবং `npm run build` Node.js 22 ব্যবহার করে। |
| ডিপ্লয়মেন্ট প্যাকেজিং | CI ঐচ্ছিক রেজিস্ট্রি Bicep কম্পাইল করে, পিন করা প্রয়োজনীয়তা থেকে Lesson 4-এর হোস্ট করা এজেন্ট এবং Lesson 8-এর AKS এজেন্ট Docker ইমেজ তৈরি করে, এবং পরীক্ষা করে `/readiness` প্রতিটিতে। এটি চালায় `azd ai agent doctor --local-only` প্রতিটি `azure.yaml` কোর্সের (হোস্ট করা, পরিচালিত হারনেস এবং [AKS-এ হোস্ট করা](./lesson-8-hosted-agents-on-aks/README.md) বর্তমানে)। পুল রিকোয়েস্টে পিন করা azd ও এক্সটেনশন সংস্করণ ব্যবহার করা হয় (`.github/azd-extensions.txt`); সাপ্তাহিক রান সর্বশেষ সংস্করণও ইনস্টল করে `azd ext install microsoft.foundry`। এটি কোনো এজেন্ট ডিপ্লয় করে না। |
| ওয়ার্কফ্লো সিনট্যাক্স | CI কোর্সের ওয়ার্কফ্লো এবং Lesson 13-এর ডিপ্লয়মেন্ট ও মূল্যায়ন টেমপ্লেটে actionlint চালায়। স্থানীয়ভাবে চালান `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| নথিভুক্ত azd কমান্ড | `python .github/scripts/check_azd_docs.py` Markdown উদাহরণ ও GitHub Actions `run:` ব্লক পরীক্ষা করে এবং ব্যর্থ হয় যদি কোনো `azd` কমান্ড, সাবকমান্ড বা ফ্ল্যাগ ইনস্টল করা CLI-তে না থাকে। এখানে তালিকাভুক্ত এক্সটেনশনগুলো ইনস্টল করার পর এটি চালান `.github/azd-extensions.txt`; সাইন ইন করার দরকার নেই। |
| মডেলের জীবনচক্র | সাপ্তাহিক রান চলাকালে `python .github/scripts/check_model_lifecycle.py` সোর্সে উল্লেখিত প্রতিটি মডেলকে তুলনা করে [Learn-এর অবসরের সময়সূচির সঙ্গে](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)। অবসরের ১৮০ দিন আগে সতর্ক করে এবং ৬০ দিন আগে ব্যর্থ হয়। |
| ডকুমেন্টেশন ও সিনট্যাক্স | CI ট্র্যাক করা Python ফাইল কম্পাইল করে এবং সোর্স Markdown-এ স্থানীয় পাথ, অ্যাঙ্কর ও সর্বজনীন লিংক পরীক্ষা করে। তৈরি করা অনুবাদ সম্পাদনা করা হয় না। |

**যে বিষয়গুলোর জন্য Azure দরকার:** স্থানীয় যাচাই থেকে বোঝা যায় না কোনো মডেল আপনার অঞ্চলে উপলভ্য কি না, কোনো পরিচয় আপনার ডেটা পড়তে পারে কি না, বা এজেন্ট কার্যকর উত্তর দেয় কি না। বিদ্যমান কোনো **বিদ্যমান** ডিপ্লয়মেন্টের স্মোক টেস্ট চালাতে, চালান **Foundry কোর্স যাচাইকরণ → ওয়ার্কফ্লো চালান** এ `main`বেছে নিন `hosted`, `prompt`অথবা `harness` এবং সংশ্লিষ্ট এজেন্টের নাম দিন। প্রম্পট/হারনেস যাচাই সংরক্ষিত রানটাইম পরীক্ষা করে, এজেন্ট-নির্দিষ্ট Responses এন্ডপয়েন্টে প্রম্পট পাঠায়, সম্পূর্ণ হওয়া ও খালি নয় এমন লেখা আবশ্যক করে এবং কথোপকথন পরিষ্কার করে। হোস্ট করা যাচাইয়ে ব্যবহার করা হয় [Lesson 4-এর স্মোক কেসগুলো](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)। কোনো জবই এজেন্ট ডিপ্লয় করে না।

রিপোজিটরি ভেরিয়েবল কনফিগার করুন `FOUNDRY_PROJECT_ENDPOINT`এবং সিক্রেটগুলো `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` এবং `AZURE_SUBSCRIPTION_ID` এর জন্য [OIDC-ফেডারেটেড GitHub পরিচয়](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) যার রয়েছে **Foundry User** পরীক্ষামূলক প্রজেক্টে অ্যাক্সেস। মডেল ও টুল কলের জন্য খরচ হতে পারে। ব্যবহার করুন [Lesson 3](./lesson-3-agent-evals/README.md) গুণমান মূল্যায়নের জন্য; সফল স্মোক টেস্ট গুণমানের স্কোর নয়।

## 🎒 অন্যান্য কোর্স

আমাদের দল অন্যান্য কোর্সও তৈরি করে! দেখে নিন:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![নতুনদের জন্য LangChain4j](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![নতুনদের জন্য LangChain.js](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![নতুনদের জন্য LangChain](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / এজেন্ট
[![নতুনদের জন্য AZD](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![নতুনদের জন্য Edge AI](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![নতুনদের জন্য MCP](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![নতুনদের জন্য AI এজেন্ট](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### জেনারেটিভ AI সিরিজ
[![নতুনদের জন্য জেনারেটিভ AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![জেনারেটিভ AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![জেনারেটিভ AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![জেনারেটিভ AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### মূল শিক্ষা
[![নতুনদের জন্য ML](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![নতুনদের জন্য ডেটা সায়েন্স](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![নতুনদের জন্য AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![নতুনদের জন্য সাইবারসিকিউরিটি](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![নতুনদের জন্য ওয়েব ডেভেলপমেন্ট](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![নতুনদের জন্য IoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![নতুনদের জন্য XR ডেভেলপমেন্ট](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot সিরিজ
[![AI-সহযুগ্ম প্রোগ্রামিংয়ের জন্য Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C-এর জন্য Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot অ্যাডভেঞ্চার](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## অবদান রাখুন

এই প্রকল্পে অবদান ও পরামর্শ স্বাগত। অধিকাংশ অবদানের ক্ষেত্রে আপনাকে একটি
অবদানকারী লাইসেন্স চুক্তি (CLA) এ সম্মত হতে হবে, যেখানে ঘোষণা করা হয় যে আপনার অধিকার রয়েছে এবং আপনি প্রকৃতপক্ষে আমাদের
আপনার অবদান ব্যবহারের অধিকার দিচ্ছেন। বিস্তারিত জানতে দেখুন <https://cla.opensource.microsoft.com>.

আপনি পুল রিকোয়েস্ট জমা দিলে, একটি CLA বট স্বয়ংক্রিয়ভাবে নির্ধারণ করবে আপনাকে
CLA দিতে হবে কি না এবং সেই অনুযায়ী PR-এ চিহ্ন যোগ করবে (যেমন, স্ট্যাটাস চেক, মন্তব্য)। বটের দেওয়া নির্দেশনাগুলো অনুসরণ করুন
। CLA ব্যবহার করা আমাদের সব রিপোজিটরির জন্য এটি আপনাকে শুধু একবারই করতে হবে।

এই প্রকল্পে গ্রহণ করা হয়েছে [Microsoft-এর ওপেন সোর্স আচরণবিধি](https://opensource.microsoft.com/codeofconduct/).
আরও তথ্যের জন্য দেখুন [আচরণবিধি সম্পর্কিত প্রায়শই জিজ্ঞাসিত প্রশ্ন](https://opensource.microsoft.com/codeofconduct/faq/) অথবা
যোগাযোগ করুন [opencode@microsoft.com](mailto:opencode@microsoft.com) অতিরিক্ত প্রশ্ন বা মন্তব্য জানাতে।

## ট্রেডমার্ক

এই প্রকল্পে প্রকল্প, পণ্য বা পরিষেবার ট্রেডমার্ক বা লোগো থাকতে পারে। Microsoft-এর ট্রেডমার্ক
বা লোগোর অনুমোদিত ব্যবহার অবশ্যই মেনে চলতে হবে
[Microsoft-এর ট্রেডমার্ক ও ব্র্যান্ড নির্দেশিকা](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
এই প্রকল্পের পরিবর্তিত সংস্করণে Microsoft-এর ট্রেডমার্ক বা লোগো ব্যবহার করলে বিভ্রান্তি সৃষ্টি করা বা Microsoft-এর পৃষ্ঠপোষকতার ইঙ্গিত দেওয়া চলবে না।
তৃতীয় পক্ষের ট্রেডমার্ক বা লোগোর যেকোনো ব্যবহার সংশ্লিষ্ট তৃতীয় পক্ষের নীতিমালার অধীন।

## সহায়তা নিন

AI অ্যাপ তৈরি করতে গিয়ে আটকে গেলে বা কোনো প্রশ্ন থাকলে এখানে যোগ দিন:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

পণ্য সম্পর্কে মতামত জানাতে বা তৈরির সময় ত্রুটি জানাতে এখানে যান:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->