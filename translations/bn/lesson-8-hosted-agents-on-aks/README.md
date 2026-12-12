# পাঠ ৮: আপনার নিজের AKS ক্লাস্টারে হোস্টেড এজেন্ট (প্রিভিউ)

এ [পাঠ ৪](../lesson-4-agentdeployment/README.md) আপনি একটি হোস্টেড এজেন্ট স্থাপন করেছিলেন এবং Microsoft
Foundry এটি আপনার হয়ে চালিয়েছিল। [পাঠ ৫](../lesson-5-hosted-agents-production/README.md) -এ আপনি
এটিকে কীভাবে পরিচালনা করতে হয় তা শিখেছিলেন। অনেক দলের জন্য সেখানেই থামা সঠিক সিদ্ধান্ত।

কিছু প্রতিষ্ঠানের আরও একটি শর্ত থাকে: **এজেন্টের ওয়ার্কলোড অবশ্যই চলতে হবে
তারা আগে থেকেই পরিচালনা করে এমন Kubernetes সীমানার মধ্যে**, নিজস্ব নেটওয়ার্কিং, নীতি, পর্যবেক্ষণ এবং
সক্ষমতা পরিকল্পনাসহ। Foundry-এর **আপনার নিজের AKS ক্লাস্টারে হোস্টেড এজেন্ট** বৈশিষ্ট্যটি, যা
**নিজের AKS ব্যবহার করুন (BYO AKS)**, নামেও পরিচিত, এই ব্যবহারের জন্য তৈরি। আপনার এজেন্ট চলে এমন একটি Azure
Kubernetes Service (AKS) ক্লাস্টারে, যার মালিক আপনি, আর **Foundry Agent Service-ই থেকে যায় সেই জায়গা, যেখানে
আপনি এজেন্ট স্থাপন, সংস্করণ নিয়ন্ত্রণ এবং আহ্বান করেন**.

> **প্রিভিউ.** নিজের AKS ক্লাস্টারে হোস্টেড এজেন্ট **পাবলিক প্রিভিউতে রয়েছে**. এক্ষেত্রে
> [Microsoft Azure প্রিভিউগুলোর সম্পূরক ব্যবহারের শর্তাবলি](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> প্রযোজ্য; বৈশিষ্ট্যসমূহ পরিবর্তিত হতে পারে, এবং Microsoft-এর নিজস্ব নমুনাটিকে *নয়* এমন
> একটি উৎপাদনের জন্য প্রস্তুত টেমপ্লেট হিসেবে বর্ণনা করা হয়েছে। এ ছাড়া, এটির জন্য প্রয়োজন এমন সাবস্ক্রিপশন ও অঞ্চল, যেগুলো
> প্রিভিউয়ের জন্য সক্রিয় করা হয়েছে। AKS নোড, মডেল স্থাপন, কনটেইনার রেজিস্ট্রি, স্টোরেজ এবং টেলিমেট্রির জন্য সবকিছুর
> **Azure চার্জ প্রযোজ্য**.

> **এই রিপোজিটরিতে যা যাচাই করা হয়েছে.** প্রিফ্লাইট টুল, নমুনা এজেন্ট,
> ম্যানিফেস্ট এবং এই পাঠের পরীক্ষাগুলো Azure অ্যাকাউন্ট ছাড়াই অফলাইন CI যাচাইয়ের আওতায় রয়েছে।
> কনটেইনার ইমেজটি স্থানীয়ভাবে তৈরি করা হয়েছিল: `/readiness` HTTP 200 ফেরত দিয়েছে এবং Docker হেলথ
> চেক সফল হয়েছে। GitHub-এ হোস্ট করা ওয়ার্কফ্লোটি এখনো চালানো হয়নি।
> প্রভিশনিং, স্থাপন এবং ক্লাস্টার যাচাইয়ের ধাপগুলো Microsoft Learn ও
> সরকারি নমুনা অনুসরণ করে, তবে এই কোর্সে **এগুলো শুরু থেকে শেষ পর্যন্ত চালানো হয়নি**: এসবের জন্য প্রিভিউ-সক্রিয়
> সাবস্ক্রিপশন এবং বিলযোগ্য AKS নোড দরকার। বিশেষ করে, `gpt-5.1` দিয়ে স্থাপন
> `FoundryChatClient` এই কোর্সের পছন্দ; সরকারি নমুনায় ব্যবহৃত হয় `gpt-oss-120b`। কোনো বৈশিষ্ট্যের ওপর নির্ভর করে পরিকল্পনা করার আগে বর্তমান অবস্থা জানতে
> [বৈশিষ্ট্যের উপলভ্যতা বিষয়ক নিবন্ধ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> দেখুন।

## শিক্ষণ-উদ্দেশ্য

এই পাঠ শেষে আপনি যা করতে পারবেন:

- কখন এজেন্ট হোস্ট করবেন তা নির্ধারণ করুন **নিজের AKS ক্লাস্টারে** Foundry-পরিচালিত হোস্টিংয়ের পরিবর্তে।
- ব্যাখ্যা করুন **কে কোন কাজ পরিচালনা করে** (Foundry, আপনি এবং Azure) এবং কোন **পরিচয়গুলো** জড়িত।
- প্রিভিউয়ের **সীমাবদ্ধতাগুলো** তালিকাভুক্ত করুন, যেগুলো নির্মাণের আগে আপনার নকশায় প্রভাব ফেলে।
- **একটি AKS ক্লাস্টার** চালানো যায় এমন প্রিফ্লাইট টুল দিয়ে নথিভুক্ত শর্তাবলির সঙ্গে মিলিয়ে পরীক্ষা করুন।
- পড়ুন এমন একটি `azure.yaml` যা Foundry প্রজেক্টকে ক্লাস্টারের সঙ্গে সংযুক্ত করে এবং **কনটেইনার**
  হোস্টেড এজেন্ট স্থাপন করে।
- এজেন্ট স্থাপন, আহ্বান এবং পর্যবেক্ষণ করুন, আর জানুন কোন অংশগুলো আপনাকে নিজে পর্যবেক্ষণ করতে হবে।

---

## পূর্বশর্ত

1. সম্পন্ন [পাঠ ৪](../lesson-4-agentdeployment/README.md) (আপনি জানেন হোস্টেড এজেন্ট কী)
   এবং পড়েছেন [পাঠ ৫](../lesson-5-hosted-agents-production/README.md).
2. একটি Azure সাবস্ক্রিপশন ও অঞ্চল **যেখানে BYO AKS প্রিভিউ সক্রিয় করা হয়েছে**. Foundry-কে এর সহায়ক
   পরিচয় ও ভূমিকা-বরাদ্দ তৈরি করতে দিতে, আপনার অ্যাকাউন্টে দরকার **Owner**, অথবা
   **Contributor** এবং **Role Based Access Control Administrator**, সাবস্ক্রিপশনে।
   একজন প্রশাসক চাইলে এগুলো আগে থেকে প্রভিশন করতে পারেন; দেখুন
   [ম্যানুয়ালি রিসোর্স প্রস্তুত করা](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. একটি `gpt-5.1` Global Standard স্থাপন এবং AKS এজেন্ট নোড পুলের জন্য কোটা।
4. স্থানীয় টুল: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 বা পরবর্তী সংস্করণ**, Python 3.13,
   `kubectl` এবং Azure `kubelogin`.
5. প্রিভিউতে ব্যবহৃত এক্সটেনশনগুলো:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

এই পাঠের অফলাইন অংশগুলোর জন্য (প্রিফ্লাইট টুল এবং পরীক্ষাগুলো) আপনার শুধু কোর্সের
রিপোজিটরির রুট থেকে নেওয়া নির্ভরতাগুলোই লাগবে (`python -m pip install -r requirements.txt`).

---

## ১. কেন নিজের AKS ক্লাস্টারে এজেন্ট হোস্ট করবেন?

এটিকে সিদ্ধান্ত হিসেবে ভাবুন— **কম্পিউট কোথায় থাকবে**. এজেন্ট কোড, Responses প্রোটোকল এবং
এজেন্টকে কল করার পদ্ধতি একই থাকে। শুধু অন্তর্নিহিত মেশিনগুলোর মালিকানা বদলায়।

| এটি বেছে নিন... | যখন |
|---|---|
| **Foundry-পরিচালিত হোস্টিং** (পাঠ ৪ ও ৫) | আপনি সর্বনিম্ন পরিচালনাগত কাজ চান। Microsoft হোস্টিং অবকাঠামো চালায়। এটিই ডিফল্ট এবং এতে সবচেয়ে বেশি বৈশিষ্ট্য রয়েছে। |
| **আপনার নিজের AKS ক্লাস্টার** (এই পাঠ) | নীতিমালায় ওয়ার্কলোডগুলোকে আপনার Kubernetes সীমানার মধ্যে চালানো বাধ্যতামূলক; আপনার আগে থেকেই AKS পরিচালনা, নেটওয়ার্কিং, পর্যবেক্ষণ এবং সক্ষমতা ব্যবস্থাপনার রীতি রয়েছে; অথবা এজেন্ট কম্পিউটের জন্য আপনার গ্রাহক-পরিচালিত নেটওয়ার্কিং, পরিচয়, স্টোরেজ ও রেজিস্ট্রি দরকার। |

দায়িত্ব **যৌথ**:

| Microsoft পরিচালনা করে | আপনি পরিচালনা করেন |
|---|---|
| Foundry Agent Service এবং এর API | AKS ক্লাস্টার, নোড পুল, Kubernetes সংস্করণ এবং নোড ইমেজ |
| আপনার ক্লাস্টারে ইনস্টল করা Foundry উপাদান স্থাপন ও হালনাগাদ করা | ভার্চুয়াল নেটওয়ার্ক, DNS, রুট, ফায়ারওয়াল এবং প্রাইভেট এন্ডপয়েন্ট |
| এজেন্ট অর্কেস্ট্রেশন এবং প্রমাণীকৃত আহ্বান রাউটিং | ম্যানেজড আইডেন্টিটি, ভূমিকা-বরাদ্দ, স্টোরেজ এবং Azure Container Registry |
| Foundry সার্ভিসের স্বাস্থ্য | এজেন্ট কোড, কনটেইনার ইমেজ, ক্লাস্টারের সক্ষমতা এবং আপনার নিজস্ব পর্যবেক্ষণ |

> **মূল কথা:** BYO AKS **পরিচালনার দায়িত্ব** আপনার ওপর দেয়। আপনার দলের কেউ যদি নোড
> ইমেজ প্যাচ করা এবং নোড পুলের আকার নির্ধারণ করতে না চান, তাহলে Foundry-পরিচালিত হোস্টিং ব্যবহার করুন।

---

## ২. এটি কীভাবে কাজ করে

Foundry-ই থাকে **সার্ভিসে প্রবেশের মূল পথ**. এজেন্টটি আপনার ক্লাস্টারের একটি
বিশেষায়িত, স্যান্ডবক্স করা নোড পুলে Kubernetes ওয়ার্কলোড হিসেবে চলে। Foundry-ইনস্টল করা উপাদানগুলো (একটি AKS এক্সটেনশন)
এজেন্ট স্থাপনকে Kubernetes রিসোর্সে রূপান্তর করে এবং সেগুলোতে অনুরোধ পাঠায়।

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

পাঁচটি পরিচয় দায়িত্বগুলো আলাদা রাখে। কোনটি কোন পরিচয় তা জানলে
ডিবাগিংয়ে ঘণ্টার পর ঘণ্টা সময় বাঁচে:

| পরিচয় | উদ্দেশ্য |
|---|---|
| **আপনি (অপারেটর)** | হোস্টিং কনফিগারেশন তৈরি করে এবং এজেন্ট স্থাপন করে। চলমান এজেন্ট এটি ব্যবহার করে না। |
| **হোস্টিং ম্যানেজড আইডেন্টিটি** | আপনার ক্লাস্টারে Foundry উপাদান ইনস্টল ও পরিচালনা করতে Foundry এটি ব্যবহার করে। |
| **ওয়ার্কলোড ম্যানেজড আইডেন্টিটি** | এজেন্ট ওয়ার্কলোড সেশন স্ন্যাপশট স্টোরেজে পৌঁছাতে এটি ব্যবহার করে। |
| **AKS kubelet পরিচয়** | Azure Container Registry থেকে আপনার এজেন্ট ইমেজ টানার সময় নোডের প্রমাণীকরণ করে। এজেন্ট কনটেইনার নিজে নিজের ইমেজ টানে না। |
| **এজেন্ট ইনস্ট্যান্স পরিচয়** | স্থাপন করা এজেন্টের নিজস্ব পরিচয়। এটির আপনার **মডেলে**. |

প্রবেশাধিকার প্রয়োজন। প্রতিটি সেশনের হোম ডিরেক্টরি আর্কাইভ করে
স্টোরেজ অ্যাকাউন্টে **যেটির মালিক আপনি**. এজেন্ট সেশন স্থগিত ও পুনরায় চালু করা হয়। Microsoft এর বিষয়বস্তু পরিচালনা করে; সেগুলো পরিবর্তিত বা মুছে যেতে পারে
কোনো বিজ্ঞপ্তি ছাড়াই। এটিকে প্ল্যাটফর্মের অবস্থা হিসেবে বিবেচনা করুন, নিজের ডেটা রাখার জায়গা হিসেবে নয়।

সম্পূর্ণ [আর্কিটেকচার নিবন্ধটি](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
পড়ুন—এতে নেটওয়ার্ক প্রবাহ, অভ্যন্তরীণ TLS এবং সার্টিফিকেট পরিচালনার কথা রয়েছে।

---

## ৩. নির্মাণের আগে সীমাবদ্ধতাগুলো যাচাই করুন

হোস্টেড এজেন্টের অনেক বৈশিষ্ট্য দুই ধরনের হোস্টিংয়েই একইভাবে কাজ করে, তবে সবগুলো নয়। এই
পার্থক্যগুলো মাথায় রেখে (পরিকল্পনা করুন (অবস্থা ডিসেম্বর ২০২৬-এর প্রিভিউ অনুসারে); সব সময় আবার যাচাই করুন
[বৈশিষ্ট্যের উপলভ্যতা বিষয়ক নিবন্ধটি](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**প্রিভিউতে সমর্থিত নয়:**

- **সোর্স কোড থেকে স্থাপন.** পাঠ ৪-এর `azure.yaml` ব্যবহার করে `codeConfiguration`। AKS-এ আপনাকে
  নিজের **কনটেইনার ইমেজ** সরবরাহ করতে হবে; সে কারণেই এই পাঠে আলাদা
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot এবং Teams-এ সরাসরি প্রকাশ।
- সেশন কম্পিউট কমান্ড এবং উন্মুক্ত সেশন পোর্ট।
- ইগ্রেসের জন্য Azure Policy পরিচালনা, স্টার্টআপ মেমরি স্ন্যাপশট এবং প্রাইভেট স্কিল ক্যাটালগ।
- এছাড়া **Microsoft Copilot হ্যারনেস**. এটি প্রম্পট এজেন্টের জন্য একটি রানটাইম। (দেখুন
  [পাঠ ৫](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  তাই এটি এখানে প্রযোজ্য নয়।

**উপলভ্য, তবে কিছু পার্থক্য আছে:**

- একসঙ্গে চলা সেশনের সংখ্যা নির্ভর করে **আপনার নোড পুলের সক্ষমতার ওপর**, প্ল্যাটফর্মের নির্দিষ্ট কোনো সীমার ওপর নয়।
- নেটওয়ার্ক ইগ্রেস নীতি উপলভ্য, তবে সিক্রেট-সমর্থিত হেডার বাদে।
- Terraform কাজ করে **স্বতন্ত্র** Terraform হিসেবে, তবে এর মাধ্যমে নয় `azd`.
- তৃতীয় পক্ষের রেজিস্ট্রি (JFrog, Harbor) একটি Kubernetes ক্রেডেনশিয়াল প্রোভাইডারের মাধ্যমে কাজ করে, যা আপনাকে
  নোডগুলোতে ইনস্টল করতে হবে।

**পরিচিত সমস্যা:** জাপান ওয়েস্ট, পোল্যান্ড সেন্ট্রাল, সুইজারল্যান্ড ওয়েস্ট, ইউকে ওয়েস্ট এবং ওয়েস্ট সেন্ট্রাল US-এ,
Foundry থেকে আপনার ক্লাস্টারে ট্র্যাফিক **পাবলিক** নেটওয়ার্ক দিয়ে যায়, এমনকি কাস্টম ভার্চুয়াল
নেটওয়ার্ক থাকলেও।

---

## ৪. ধাপ ১: আপনার ক্লাস্টার পরীক্ষা করুন

প্রায় সঠিক একটি ক্লাস্টার শেষ মুহূর্তে এবং ধীরে ব্যর্থ হয়। প্রিভিউতে নির্দিষ্ট সেটিংস প্রয়োজন, তাই
আগেই সেগুলো যাচাই করুন। এই পাঠে রয়েছে [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), একটি ছোট টুল, যা
এর আউটপুট পড়ে `az aks show` এবং নথিভুক্ত প্রতিটি শর্তের জন্য জানায় **পাস**, **ফেল**
অথবা **সতর্কতা**.

| ক্ষেত্র | শর্ত |
|---|---|
| ক্লাস্টার | AKS **Standard** (Automatic নয়); Kubernetes **1.31 বা পরবর্তী সংস্করণ**, ম্যানেজড আইডেন্টিটি (সার্ভিস প্রিন্সিপাল নয়) |
| নেটওয়ার্কিং | **Azure CNI Overlay** অথবা **Azure CNI Pod Subnet**, সহ **নেটওয়ার্ক নীতি** সক্রিয় (kubenet এবং Azure CNI Node Subnet ব্যর্থ হবে) |
| পরিচয় | **OIDC ইস্যুকারী** এবং **Workload Identity** সক্রিয় |
| এজেন্ট পুল | একটি বিশেষায়িত **User** পুল, যাতে **Azure Linux** চলে, এবং যাতে রয়েছে **`KataVmIsolation`**, অন্তত একটি নোড, নোড ইমেজ `AKSAzureLinux-V3katagen2-202608.14.0` বা তার পরবর্তী সংস্করণ, এবং লেবেল `agents.ai.azure.com/sandbox-node=true` |
| অবস্থা | ক্লাস্টার **এবং** এজেন্ট পুল—উভয়ই জানায় `Succeeded` |
| অঞ্চল | ক্লাস্টারটি রয়েছে **একই অঞ্চলে** Foundry অ্যাকাউন্টের সঙ্গে, একই সাবস্ক্রিপশনে |

আপনার ক্লাস্টারে চালান (শুধু-পঠনযোগ্য; এটি কেবল কল করে `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

অথবা Azure-এ কোনো প্রবেশাধিকার ছাড়াই সংরক্ষিত আউটপুটে চালান:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

কয়েকটি ভুলসহ ক্লাস্টার দেখতে এ রকম (এটি একটি কৃত্রিম উদাহরণ):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

প্রস্থান কোড হলো `0` যখন কোনো কিছু ব্যর্থ হয় না, `1` যখন কোনো শর্ত ব্যর্থ হয় এবং `2` যখন ক্লাস্টার
পড়া যায় না; তাই এটি পাইপলাইনে ব্যবহার করতে পারবেন। এটি কখনো সাবস্ক্রিপশন বা রিসোর্স আইডি প্রকাশ করে না।

> **সফল ফলাফল প্রয়োজনীয়, তবে যথেষ্ট নয়.** টুলটি নেটওয়ার্কিং এবং
> ফায়ারওয়াল নিয়ম, অনুমতি, কোটা বা প্রিভিউ সক্রিয়করণ যাচাই করে না।

উপযুক্ত ক্লাস্টার নেই? সরকারি নমুনা রিপোজিটরিতে
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
একটি `provision_aks` ক্লাস্টার তৈরি করার স্ক্রিপ্ট (Azure CNI Overlay, OIDC, Workload Identity
এবং একটি Kata স্যান্ডবক্স পুল)রয়েছে। প্রথমে `-Apply` না দিয়ে একবার চালান,
যাতে আগে পরিকল্পনাটি পর্যালোচনা করতে পারেন; এরপর ফলাফলে প্রিফ্লাইট চালান।

---

## ৫. ধাপ ২: নেটওয়ার্কিং ও অনুমতির পরিকল্পনা করুন

Foundry-কে আপনার ক্লাস্টারে পৌঁছাতে হবে এবং আপনার এজেন্টগুলোকে তাদের নির্ভরতায় পৌঁছাতে হবে। এগুলো নিয়ে কাজ করুন
[নেটওয়ার্ক ও ফায়ারওয়াল নিয়মগুলো](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**প্রভিশন** করার আগে। যেসব বিষয় প্রায়ই গুরুত্বপূর্ণ হয়:

- **ইনবাউন্ড.** Foundry ক্লাস্টারের `foundry-router` সার্ভিসে পৌঁছায়। প্রাইভেট
  নেটওয়ার্কিংয়ের ক্ষেত্রে, Foundry-নির্ধারিত সাবনেট থেকে TCP 443 অনুমোদন করুন (একটি `/27` বা তার চেয়ে বড় সাবনেট
  নির্ধারিত `Microsoft.App/environments`) এর অভ্যন্তরীণ লোড ব্যালান্সারে। আপনার Foundry
  অ্যাকাউন্টে প্রাইভেট ভার্চুয়াল নেটওয়ার্ক ইনজেকশন ব্যবহার না করা হলে (এবং নিচে উল্লিখিত পরিচিত-সমস্যার অঞ্চলগুলোতে),
  Foundry এর পরিবর্তে একটি **পাবলিক** লোড ব্যালান্সার ব্যবহার করে: এর IP-তে TCP 443 অনুমোদন করুন, উৎস হবে
  `AzureMachineLearning` সার্ভিস ট্যাগ (`AzureCloud` ইস্ট US 2 এবং সুইডেন সেন্ট্রালে); এবং এর সামনে TLS সমাপ্ত করে এমন কোনো
  প্রক্সি বা ওয়েব অ্যাপ্লিকেশন ফায়ারওয়াল বসাবেন না।
- **আউটবাউন্ড.** AKS এক্সটেনশন, Microsoft Container Registry, Microsoft Entra ID,
  আপনার রেজিস্ট্রি, সেশন স্ন্যাপশট স্টোরেজ, টেলিমেট্রি এবং Foundry এন্ডপয়েন্টে প্রবেশের অনুমতি দিন।
  AKS কন্ট্রোল প্লেন, Microsoft Container Registry বা Entra সাইন-ইনে TLS পরিদর্শন চালু করবেন না।
- **এই এন্ডপয়েন্টগুলো বন্ধ করলে প্রভিশনিং বা এক্সটেনশন আপডেটের সময়সীমা পেরিয়ে যেতে পারে**, তাই
  আটকে থাকা `azd provision` প্রায়ই ফায়ারওয়ালের সমস্যার লক্ষণ।

---

## ৬. ধাপ ৩: এজেন্ট ও ম্যানিফেস্ট পড়ুন

নমুনাটি ইচ্ছাকৃতভাবে ছোট রাখা হয়েছে, যাতে **হোস্টিং** পাঠের বিষয় হয়, এজেন্ট নয়।

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** একটি সাধারণ Microsoft Agent Framework এজেন্ট, যা পরিবেশিত হয়
`ResponsesHostServer`দিয়ে—পাঠ ৪-এর মতোই। একমাত্র সংযোজন হলো একটি টুল,
`describe_runtime`যা প্রক্রিয়া সম্পর্কে তথ্য জানায় এবং উত্তর দেয় (হোস্টের নাম, Python সংস্করণ
এবং Kubernetes সার্ভিস ভেরিয়েবল উপস্থিত আছে কি না)নির্দেশনাগুলো মডেলকে প্রতিবেদন করতে বলে
টুলটি যা ফেরত দেয়, শুধু সেটুকুই; তাই এজেন্ট কখনো *দাবি করে* প্রমাণ ছাড়া AKS-এ চলে

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** ইমেজটি তৈরি করে। হোস্টেড-এজেন্টের ইমেজকে শুনতে হবে
পোর্টে **8088** এবং সাড়া দিতে হবে `/readiness`যেমন Lesson 4-এরটি করে।

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** এখানেই BYO AKS-এর ব্যবহার দেখা যায়। তিনটি অংশ গুরুত্বপূর্ণ:

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` নির্দেশ করে `azd` কোন ক্লাস্টারের সঙ্গে Foundry প্রজেক্টটি সংযুক্ত করতে হবে।
  এটি না থাকলে, `azd` সংযোগটি তৈরি হয় না। (আপনি যদি
  Azure portal-এ Foundry রিসোর্স তৈরি করে **Connected AKS cluster**, নির্বাচন করেন, তাহলে পোর্টালই সংযোগটি তৈরি করে এবং আপনি
  এই ব্লকটি সরিয়ে ফেলবেন।)
- `docker` দিয়ে `remoteBuild: true` স্থাপন করে একটি **কন্টেইনার**. এখানে `codeConfiguration`,
  নেই, কারণ AKS-এ সোর্স ডিপ্লয়মেন্ট সমর্থিত নয়।
- মডেল ডিপ্লয়মেন্টটি `gpt-5.1`কোর্সের আদর্শ পদ্ধতি। Microsoft-এর অফিসিয়াল নমুনায়
  `gpt-oss-120b` ব্যবহার করা হয়েছে এবং এর জন্য ক্লায়েন্ট লাইব্রেরি বদলানো হয়েছে; এই নমুনায় কোর্সের বাকি অংশের মতো একই
  `FoundryChatClient` ব্যবহার করা হয়েছে।

> **মনে রাখবেন.** Foundry অ্যাকাউন্ট এবং AKS ক্লাস্টার একই **অঞ্চলে** এবং একই
> সাবস্ক্রিপশনে থাকতে হবে। `AZURE_LOCATION` ক্লাস্টারের অঞ্চল হিসেবে সেট করুন।

---

## ৭. ধাপ ৪: প্রভিশন ও ডিপ্লয় করুন

এগুলো চালান `lesson-8-hosted-agents-on-aks`থেকে। এগুলো বিলযোগ্য রিসোর্স তৈরি করে।
প্লেসহোল্ডারগুলো নিজের মান দিয়ে প্রতিস্থাপন করুন এবং **কখনোই সেগুলো কমিট করবেন না**; `azd` এনভায়রনমেন্টের মান সংরক্ষণ করে
Git-এ উপেক্ষিত `.azure/` ফোল্ডারে।

**১. যে শেলে `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**চলে, সেখানে প্রিভিউ চালু করুন:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**২. একটি এনভায়রনমেন্ট তৈরি করে সেটিকে আপনার ক্লাস্টারের সঙ্গে যুক্ত করুন (৩. Foundry প্রভিশন করুন)অ্যাকাউন্ট, প্রজেক্ট, মডেল ও AKS সংযোগ, তারপর এজেন্ট ডিপ্লয় করুন:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON-এ `instance_identity.principal_id`থাকলে পরের ধাপে যান। এটিই **এজেন্ট ইনস্ট্যান্সের
পরিচয়** ধাপ ২ থেকে।

**৪. এজেন্টকে মডেল ব্যবহারের অনুমতি দিন.** এক্সটেনশনটি আপনার হয়ে এই ভূমিকা বরাদ্দ করে না। ব্যবহার করুন
এর **এজেন্ট ইনস্ট্যান্সের** প্রিন্সিপাল, হোস্টিং বা ওয়ার্কলোডের পরিচয় নয়; এবং এর স্কোপ নির্ধারণ করুন সেই
Foundry অ্যাকাউন্টে, যেখানে মডেল ডিপ্লয়মেন্টটি রয়েছে:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**৫. প্রস্তুতি যাচাই করুন এবং এজেন্টের সঙ্গে কথা বলুন:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

দ্বিতীয় উত্তরে `ORCHID`থাকা উচিত; এতে বোঝা যায় যে Foundry সেশনটি
কথোপকথনটি ধরে রেখেছে। `azd ai agent doctor` মডেল কল পরীক্ষা করে না, তাই ইনভোক করেই আসল পরীক্ষা হয়।
ভূমিকা বরাদ্দ কার্যকর হতে কয়েক মিনিট লাগতে পারে; প্রথম কলটি যদি
অনুমোদনজনিত ত্রুটিতে ব্যর্থ হয়, অপেক্ষা করে আবার চেষ্টা করুন।

---

## ৮. ধাপ ৫: যাচাই ও পরিচালনা

ব্যবহার করুন **শুধু-পঠনযোগ্য** কমান্ড, যাতে দেখা যায় Foundry আপনার এজেন্টকে কীভাবে স্থাপন করেছে। Foundry এই
রিসোর্সগুলো পরিচালনা করে, তাই শুধু দেখুন—পরিবর্তন করবেন না।

তিনটি Kubernetes টুল (`az aks get-credentials`, `kubelogin` এবং `kubectl`) সবগুলোকে অবশ্যই ব্যবহার করতে হবে
একই **kubeconfig ফাইল।**. এই পাঠে একটি নির্দিষ্ট ফাইল ব্যবহার করা হয়েছে, যাতে কমান্ডগুলো আপনার
অন্য ক্লাস্টার কনটেক্সট পরিবর্তন করতে না পারে; আর সেট করা হয়েছে `KUBECONFIG` যাতে প্রতিটি টুল এটি খুঁজে পায়। এনভায়রনমেন্ট ভেরিয়েবল
শুধু বর্তমান শেল পর্যন্ত কার্যকর থাকে, তাই এই সব কমান্ড একই সেশনে চালান।

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

নেমস্পেসের তালিকায় খুঁজুন `foundry-system` এবং আপনার প্রজেক্টের নেমস্পেস।
`foundry-router` সার্ভিসটিতে একটি লোড ব্যালান্সার IP থাকা উচিত (এর বদলে নয় `<pending>`) এবং এর পডটি
হওয়া উচিত `Ready`. `.azure/` ফোল্ডারটি Git-এ উপেক্ষিত, তাই kubeconfig কখনো কমিটে যুক্ত হবে না।

এর ছাপানো সেশন ID ব্যবহার করে Foundry-এর মাধ্যমে সরাসরি এজেন্টের লগ পড়ুন `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS-এ পর্যবেক্ষণযোগ্যতার দুটি স্তর আছে। Foundry রেকর্ড করে **সার্ভিস-সাইড ইনভোকেশন ট্রেস** যে
Application Insights রিসোর্সে, যা আপনার প্রজেক্টের সঙ্গে যুক্ত। **আপনার** নোড,
Kubernetes, নেটওয়ার্ক, রেজিস্ট্রি ও স্টোরেজের স্বাস্থ্য এবং আপনার চালানো যেকোনো OpenTelemetry কালেক্টরের দায়িত্ব নিতে হবে।

**সমস্যা সমাধান**

| লক্ষণ | যাচাই করুন |
|---|---|
| `azd provision` অথবা এক্সটেনশন ইনস্টল করতে গিয়ে টাইম আউট হয় | AKS এক্সটেনশন এবং Microsoft Container Registry এন্ডপয়েন্টের জন্য আউটবাউন্ড নিয়ম |
| `azd provision` অনুমতি-সংক্রান্ত ত্রুটিতে ব্যর্থ হয় | আপনার Owner, অথবা Contributor-এর সঙ্গে Role Based Access Control Administrator ভূমিকা থাকা দরকার। না হলে কোনো প্রশাসককে [রিসোর্সগুলো আগে থেকে প্রস্তুত করতে বলুন](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| মডেল অনুমোদন-সংক্রান্ত ত্রুটিতে ইনভোক ব্যর্থ হয় | ভূমিকাটি বরাদ্দ করা হয়েছে কি না **এজেন্ট ইনস্ট্যান্সের** প্রিন্সিপালকে এবং স্কোপ নির্ধারণ করা হয়েছে কি না **মডেল হোস্ট করা অ্যাকাউন্টে**; কার্যকর হওয়ার জন্য অপেক্ষা করুন |
| এখনও `instance_identity.principal_id` নেই | ডিপ্লয়মেন্ট শেষ হয়নি। অপেক্ষা করুন, তারপর আবার চালান `azd ai agent show --output json` এবং `azd ai agent doctor` |
| Foundry ক্লাস্টারে পৌঁছাতে পারে না | `foundry-router` লোড ব্যালান্সার IP আছে কি না, ইনবাউন্ড নিয়মটি সেটির সঙ্গে মেলে কি না, এবং অঞ্চলটি পরিচিত সমস্যার তালিকায় নেই কি না |
| AKS সেটিংটি চিনতে পারছে না `azd` | আপনি সেট করেছেন কি না `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` এখানে **সেই** শেলে, এবং আপনার `microsoft.foundry` এক্সটেনশনটি BYO AKS সমর্থন করে কি না (অফিসিয়াল নমুনায় বলা হয়েছে, স্ট্যান্ডার্ড বান্ডেলে প্রিভিউ সক্ষমতাটি এখনো নাও থাকতে পারে) |
| `kubectl` ভুল ক্লাস্টার দেখায় বা সাইন ইন করতে বলে | `KUBECONFIG` এই শেলের মধ্যে **পাঠের ফাইলটিকে নির্দেশ করে কি না**. চালান `kubectl config current-context`, তারপর চালান `kubelogin convert-kubeconfig -l azurecli` আবার |

আরও বিস্তারিত নির্ণয়ের জন্য দেখুন অফিসিয়াল
[সমস্যা সমাধানের নির্দেশিকা](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

পুল রিকোয়েস্ট মূল্যায়নের গেট, স্মোক টেস্ট এবং এজেন্ট সংস্করণ ধাপে ধাপে প্রমোশনের জন্য দেখুন
[পাঠ ১৩: এজেন্টদের জন্য CI/CD](../lesson-13-agent-cicd/README.md).

পুল রিকোয়েস্ট মূল্যায়নের গেট, স্মোক টেস্ট এবং এজেন্ট সংস্করণ ধাপে ধাপে প্রমোশনের জন্য দেখুন
[পাঠ ১৩: এজেন্টদের জন্য CI/CD](../lesson-13-agent-cicd/README.md).

---

## ৯. পরিষ্কার করুন

AKS নোড, রেজিস্ট্রি, স্টোরেজ এবং মডেল ডিপ্লয়মেন্ট মুছে না ফেলা পর্যন্ত খরচ হতে থাকবে
সেগুলোর জন্য। কাজ শেষ হলে, উদাহরণস্বরূপ Foundry রিসোর্সগুলো থাকা
রিসোর্স গ্রুপ মুছে দিয়ে, আপনার প্রতিষ্ঠানের অনুমোদিত প্রক্রিয়া অনুসরণ করুন:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

এই পাঠের জন্য AKS ক্লাস্টারটি তৈরি করে থাকলে সেটিও আলাদাভাবে মুছে ফেলুন, এবং স্থানীয়
kubeconfig সরিয়ে ফেলুন, যাতে কোনো ক্লাস্টার ক্রেডেনশিয়াল থেকে না যায়। আপনার মালিকানাধীন নয় এমন রিসোর্স মুছবেন না।

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## অফলাইন অংশগুলো পরীক্ষা করুন

রিপোজিটরির রুট থেকে:

```bash
python -m unittest -v tests.test_aks_hosting
```

পরীক্ষাগুলো প্রতিটি প্রি-ফ্লাইটের শর্ত যাচাই করে (এবং প্রতিটি শর্ত ব্যর্থ হতে পারে কি না)—Azure CLI ও
ARM REST প্রপার্টির বানান, রিপোর্টে কখনো রিসোর্স ID ছাপা না হওয়া, ম্যানিফেস্টের অপরিবর্তনীয় শর্তগুলো
(AKS-কে সংযুক্ত করে, একটি কন্টেইনার ডিপ্লয় করে, `codeConfiguration`)নেই, এবং এজেন্ট চালু হয়ে উত্তর দেয় কি না
`/readiness` প্রসেসের মধ্যেই। CI আরও চালায় `azd ai agent doctor --local-only` ম্যানিফেস্টের ওপর

---

## হাতে-কলমে অনুশীলন

1. **ভুলটি খুঁজুন.** এর আউটপুট সংরক্ষণ করুন `az aks show` একটি পরীক্ষামূলক ক্লাস্টারের জন্য এবং প্রি-ফ্লাইট চালান।
   প্রতিটি ব্যর্থ যাচাই ঠিক করুন, অথবা ব্যাখ্যা করুন কেন বিদ্যমান ক্লাস্টারে সেটি পরিবর্তন করতে পারবেন না।
2. **একটি হোস্ট বেছে নিন.** এর জন্য (ক) একটি হ্যাকাথন ডেমো, (খ) এমন একটি ব্যাংক, যার নীতিতে সব কম্পিউটিং
   নিজস্ব সাবস্ক্রিপশনের Kubernetes-এর ভেতরে থাকা বাধ্যতামূলক, এবং (গ) Kubernetes-এ দক্ষতা নেই এমন একটি দলের জন্য, বেছে নিন
   Foundry-পরিচালিত হোস্টিং নাকি নিজস্ব AKS ক্লাস্টার; এবং সিদ্ধান্তের কারণ ব্যাখ্যা করুন।
3. **ম্যানিফেস্ট পড়ুন.** এ `azure.yaml`এজেন্ট কোথায় চলবে তা নির্ধারণকারী লাইনটি খুঁজুন।
   একই `azure.yaml` মুছে ফেললে কী হবে?
4. **পরিচয়গুলো নির্ধারণ করুন.** প্রতিটি ধাপের জন্য (ইমেজ পুল, সেশন স্ন্যাপশট, মডেল কল, Foundry এক্সটেনশন ইনস্টল
   করার সময়)কোন পরিচয়টি কাজটি করে তা উল্লেখ করুন।
5. **Lesson 4-এর এজেন্ট রূপান্তর করুন.** Lesson 4-এর `azure.yaml` কী পরিবর্তন করতে হবে
   এর এজেন্টকে AKS-এ ডিপ্লয় করতে, এবং Lesson 4-এর কোন বৈশিষ্ট্যগুলো হারাবেন?

---

## রিসোর্স

- [নিজস্ব AKS ক্লাস্টারে হোস্টেড এজেন্ট (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [দ্রুত শুরু: AKS-এ হোস্টেড এজেন্ট ডিপ্লয় করুন (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [পূর্বশর্ত এবং AKS-এর আবশ্যকতা (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [আর্কিটেকচার ও রিসোর্স (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [বৈশিষ্ট্যের উপলভ্যতা ও সীমাবদ্ধতা (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS-এর জন্য নেটওয়ার্ক ও ফায়ারওয়াল নিয়ম কনফিগার করুন (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [আপনার AKS ক্লাস্টারে হোস্টেড এজেন্টের জন্য রিসোর্স ম্যানুয়ালি প্রস্তুত করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [নিজস্ব AKS ক্লাস্টারে হোস্টেড এজেন্টের সমস্যা সমাধান](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [অফিসিয়াল নমুনা: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service-এ হোস্টেড এজেন্ট](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service-এর ডকুমেন্টেশন](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->