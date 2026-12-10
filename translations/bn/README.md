# শূন্য থেকে প্রোডাকশন পর্যন্ত AI এজেন্ট তৈরি

![শূন্য থেকে প্রোডাকশন পর্যন্ত AI এজেন্ট তৈরি](../../translated_images/bn/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 বহু-ভাষা সমর্থন

#### অনুবাদ রক্ষণাবেক্ষণ করেন [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[আরবি](../ar/README.md) | [বাংলা](./README.md) | [বুলগেরীয়](../bg/README.md) | [বার্মিজ (মিয়ানমার)](../my/README.md) | [চীনা (সরলীকৃত)](../zh-CN/README.md) | [চীনা (ঐতিহ্যবাহী, হংকং)](../zh-HK/README.md) | [চীনা (ঐতিহ্যবাহী, ম্যাকাও)](../zh-MO/README.md) | [চীনা (ঐতিহ্যবাহী, তাইওয়ান)](../zh-TW/README.md) | [ক্রোয়েশীয়](../hr/README.md) | [চেক](../cs/README.md) | [ড্যানিশ](../da/README.md) | [ডাচ](../nl/README.md) | [এস্তোনীয়](../et/README.md) | [ফিনিশ](../fi/README.md) | [ফরাসি](../fr/README.md) | [জার্মান](../de/README.md) | [গ্রিক](../el/README.md) | [হিব্রু](../he/README.md) | [হিন্দি](../hi/README.md) | [হাঙ্গেরীয়](../hu/README.md) | [ইন্দোনেশীয়](../id/README.md) | [ইতালীয়](../it/README.md) | [জাপানি](../ja/README.md) | [কন্নড়](../kn/README.md) | [খমের](../km/README.md) | [কোরীয়](../ko/README.md) | [লিথুয়ানীয়](../lt/README.md) | [মালয়](../ms/README.md) | [মালয়ালম](../ml/README.md) | [মারাঠি](../mr/README.md) | [নেপালি](../ne/README.md) | [নাইজেরীয় পিজিন](../pcm/README.md) | [নরওয়েজীয়](../no/README.md) | [ফারসি (ফারসি)](../fa/README.md) | [পোলিশ](../pl/README.md) | [পর্তুগিজ (ব্রাজিল)](../pt-BR/README.md) | [পর্তুগিজ (পর্তুগাল)](../pt-PT/README.md) | [পাঞ্জাবি (গুরুমুখী)](../pa/README.md) | [রোমানীয়](../ro/README.md) | [রুশ](../ru/README.md) | [সার্বীয় (সিরিলিক)](../sr/README.md) | [স্লোভাক](../sk/README.md) | [স্লোভেনীয়](../sl/README.md) | [স্প্যানিশ](../es/README.md) | [সোয়াহিলি](../sw/README.md) | [সুইডিশ](../sv/README.md) | [তাগালগ (ফিলিপিনো)](../tl/README.md) | [তামিল](../ta/README.md) | [তেলুগু](../te/README.md) | [থাই](../th/README.md) | [তুর্কি](../tr/README.md) | [ইউক্রেনীয়](../uk/README.md) | [উর্দু](../ur/README.md) | [ভিয়েতনামী](../vi/README.md)

> **স্থানীয়ভাবে ক্লোন করতে চান??**
>
> এই রিপোজিটরিতে ৫০টিরও বেশি ভাষার অনুবাদ রয়েছে, ফলে ডাউনলোডের আকার উল্লেখযোগ্যভাবে বেড়ে যায়। অনুবাদ ছাড়া ক্লোন করতে sparse checkout ব্যবহার করুন:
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
> এতে আপনি কোর্স সম্পন্ন করার জন্য প্রয়োজনীয় সবকিছু পাবেন, আর ডাউনলোড হবে অনেক দ্রুত।
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI এজেন্ট ডেভেলপমেন্ট লাইফসাইকেলের মৌলিক বিষয় শেখানোর একটি কোর্স

[![GitHub লাইসেন্স](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![GitHub অবদানকারী](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub ইস্যু](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub পুল রিকোয়েস্ট](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![পুল রিকোয়েস্ট স্বাগত](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 শুরু করা

এই কোর্সে AI এজেন্ট তৈরি ও ডেপ্লয় করার মৌলিক বিষয় নিয়ে পাঠ রয়েছে।

প্রতিটি পাঠ আগেরটির ওপর ভিত্তি করে তৈরি, তাই শুরু থেকে শুরু করে শেষ পর্যন্ত এগোনোর পরামর্শ দিই।

AI এজেন্টের বিষয়গুলো সম্পর্কে আরও জানতে চাইলে দেখে নিতে পারেন [নতুনদের জন্য AI এজেন্ট কোর্স](https://aka.ms/ai-agents-beginners).

### অন্যান্য শিক্ষার্থীর সঙ্গে পরিচিত হন, প্রশ্নের উত্তর পান

AI এজেন্ট তৈরি করতে গিয়ে আটকে গেলে বা কোনো প্রশ্ন থাকলে, আমাদের নির্দিষ্ট Discord চ্যানেলে যোগ দিন [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### আপনার যা যা লাগবে

প্রতিটি পাঠে একটি করে কোড নমুনা রয়েছে, যা আপনি স্থানীয়ভাবে চালাতে পারবেন। আপনি [এই রিপোজিটরির একটি ফর্ক তৈরি করতে পারেন](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) নিজের কপি তৈরি করার জন্য।

এই কোর্সে বর্তমানে ব্যবহার করা হয়:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — একটি প্রজেক্ট, যেখানে ডেপ্লয় করা আছে **GPT-5 সিরিজের** মডেল (উদাহরণস্বরূপ `gpt-5.1`). ব্যবহার করবেন **না** অবসরে পাঠানো GPT-4o / GPT-4.1 মডেল।
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — চালানোর আগে সাইন ইন করুন `az login` যেকোনো নমুনা চালানোর আগে
- **Python 3.12 বা পরবর্তী সংস্করণ**

শুরু করার আগে এই পরিষেবাগুলো ব্যবহারের সুযোগ আছে কি না নিশ্চিত করুন।

> **💰 খরচ ও পরিষ্কার করা.** হাতে-কলমে করা পাঠগুলো Azure-এর বাস্তব রিসোর্স তৈরি করে — একটি Microsoft Foundry
> প্রজেক্ট, একটি মডেল ডেপ্লয়মেন্ট, একটি ভেক্টর স্টোর এবং (৪–৬ নম্বর পাঠে) হোস্ট করা এজেন্ট ও টুলবক্স।
> এগুলো চালু থাকলে খরচ হতে পারে। কোনো পাঠ—বা পুরো কোর্স—শেষ হলে মুছে ফেলুন
> যেসব রিসোর্স আর প্রয়োজন নেই। সবচেয়ে সহজ উপায় হলো সবকিছু একটি নির্দিষ্ট রিসোর্স
> গ্রুপে রাখা এবং কাজ শেষ হলে পুরো গ্রুপটি মুছে ফেলা:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> এছাড়াও Foundry পোর্টাল থেকে পৃথক এজেন্ট, ভেক্টর স্টোর ও টুলবক্স মুছে ফেলতে পারেন।

> **মডেল সম্পর্কে দ্রষ্টব্য.** এই কোর্সে সব মডেল পরিবেশন করা হয় **Microsoft Foundry-এর মাধ্যমে**. এটি **ব্যবহার করে**
> না *GitHub Models*, যেটি অবসরে পাঠানো হচ্ছে **৩০ জুলাই, ২০২৬** — Microsoft Foundry হলো
> সরকারি মাইগ্রেশন পথ। GitHub Models ব্যবহার করে এমন পুরোনো কোড থাকলে, সেটিকে Foundry-এর
> মডেল ডেপ্লয়মেন্টে নির্দেশ করুন।

মডেল হোস্টিং ও পরিষেবা নিয়ে আরও বিকল্প শিগগিরই আসছে। 

## 🗃️ পাঠসমূহ

| **পাঠ**         | **বিবরণ**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [এজেন্ট ডিজাইন](./lesson-1-agent-design/README.md)       | আমাদের “ডেভেলপার অনবোর্ডিং” এজেন্ট ব্যবহারের ক্ষেত্রের পরিচিতি এবং কার্যকর এজেন্ট কীভাবে ডিজাইন করতে হয়  |
| [এজেন্ট ডেভেলপমেন্ট](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework ব্যবহার করে (MAF)নতুন ডেভেলপারদের অনবোর্ড করতে সাহায্যের জন্য বিশেষায়িত এজেন্টের একটি সেট তৈরি করুন।       |
| [এজেন্ট মূল্যায়ন](./lesson-3-agent-evals/README.md)  | Microsoft Foundry ব্যবহার করে জানুন, আমাদের AI এজেন্টগুলো কতটা ভালো কাজ করছে এবং কীভাবে সেগুলোর উন্নতি করা যায়। |
| [এজেন্ট ডেপ্লয়মেন্ট](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry-এ হোস্ট করা এজেন্ট ও OpenAI ChatKit ব্যবহার করে AI এজেন্ট কীভাবে প্রোডাকশনে ডেপ্লয় করতে হয় দেখুন।       |
| [প্রোডাকশনে হোস্ট করা এজেন্ট](./lesson-5-hosted-agents-production/README.md)   | হোস্ট করা এজেন্টকে এন্টারপ্রাইজ প্রোডাকশনে নিয়ে যান: Hosted Agents বনাম Capability Hosts, নিজের স্টোরেজ ব্যবহার, মেমরি এবং পরিচালনা।       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | একবার টুল নির্ধারণ করে কেন্দ্রীয়ভাবে পরিচালনা করুন: একটি টুলবক্স তৈরি করুন, একটি MCP এন্ডপয়েন্টের মাধ্যমে এজেন্ট থেকে সেটি ব্যবহার করুন এবং নিরাপদে টুলের সংস্করণ পরিচালনা করুন।       |
| [বহু-এজেন্ট ও A2A](./lesson-7-multi-agent-a2a/README.md)   | এজেন্টগুলোকে নেটওয়ার্কভিত্তিক পরিষেবা হিসেবে একত্র করুন: একটি এজেন্টকে উন্মুক্ত Agent-to-Agent প্রোটোকলের মাধ্যমে প্রকাশ করুন (A2A) প্রোটোকল এবং দূরবর্তী এজেন্টকে সমকক্ষ হিসেবে ব্যবহার করুন।       |


## 🎒 অন্যান্য কোর্স

আমাদের দল আরও কোর্স তৈরি করে! দেখে নিন:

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
 
### মূল বিষয় শেখা
[![নতুনদের জন্য ML](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![নতুনদের জন্য ডেটা সায়েন্স](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![নতুনদের জন্য AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![নতুনদের জন্য সাইবার নিরাপত্তা](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![নতুনদের জন্য ওয়েব ডেভেলপমেন্ট](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![নতুনদের জন্য IoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![নতুনদের জন্য XR ডেভেলপমেন্ট](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot সিরিজ
[![AI-সহায়তায় জোড়ায় প্রোগ্রামিংয়ের জন্য Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C-এর জন্য Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot অ্যাডভেঞ্চার](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## অবদান

এই প্রজেক্টে অবদান ও পরামর্শ স্বাগত। অধিকাংশ অবদানের ক্ষেত্রে আপনাকে সম্মত হতে হবে
অবদানকারী লাইসেন্স চুক্তিতে (CLA) যেখানে ঘোষণা করা হয় যে আপনার অবদান ব্যবহারের অধিকার আপনাকে রয়েছে এবং আপনি সত্যিই আমাদের সেই অধিকার
দিচ্ছেন। বিস্তারিত জানতে দেখুন <https://cla.opensource.microsoft.com>.

আপনি পুল রিকোয়েস্ট জমা দিলে, একটি CLA বট স্বয়ংক্রিয়ভাবে নির্ধারণ করবে যে আপনাকে
একটি CLA দিতে হবে কি না এবং সেই অনুযায়ী PR-কে চিহ্নিত করবে (যেমন, স্ট্যাটাস চেক বা মন্তব্য)। শুধু নির্দেশনাগুলো অনুসরণ করুন
যা বট দেবে। আমাদের CLA ব্যবহার করা সব রিপোজিটরির জন্য এটি আপনাকে মাত্র একবারই করতে হবে।

এই প্রজেক্টে গ্রহণ করা হয়েছে [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
আরও তথ্যের জন্য দেখুন [Code of Conduct-এর প্রায়শই জিজ্ঞাসিত প্রশ্নাবলি](https://opensource.microsoft.com/codeofconduct/faq/) অথবা
যোগাযোগ করুন [opencode@microsoft.com](mailto:opencode@microsoft.com) অতিরিক্ত প্রশ্ন বা মন্তব্য জানাতে।

## ট্রেডমার্ক

এই প্রজেক্টে প্রজেক্ট, পণ্য বা পরিষেবার ট্রেডমার্ক বা লোগো থাকতে পারে। Microsoft-এর ট্রেডমার্ক বা লোগোর অনুমোদিত ব্যবহার
Microsoft-এর ট্রেডমার্ক বা লোগো Microsoft-এর অধীন এবং অবশ্যই অনুসরণ করতে হবে
[Microsoft-এর ট্রেডমার্ক ও ব্র্যান্ড নির্দেশিকা](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
এই প্রকল্পের পরিবর্তিত সংস্করণে Microsoft-এর ট্রেডমার্ক বা লোগো ব্যবহার করলে বিভ্রান্তি সৃষ্টি করা বা Microsoft-এর পৃষ্ঠপোষকতার ইঙ্গিত দেওয়া চলবে না।
তৃতীয় পক্ষের ট্রেডমার্ক বা লোগোর যেকোনো ব্যবহার সেই তৃতীয় পক্ষগুলোর নীতিমালার অধীন।

## সহায়তা পান

AI অ্যাপ তৈরি করতে গিয়ে আটকে গেলে বা কোনো প্রশ্ন থাকলে, যোগ দিন:

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

পণ্য সম্পর্কে মতামত জানাতে বা অ্যাপ তৈরির সময় কোনো ত্রুটির সম্মুখীন হলে এখানে যান:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->