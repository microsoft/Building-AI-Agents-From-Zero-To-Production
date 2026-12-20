# পাঠ ৮: আপনার নিজস্ব AKS ক্লাস্টারে হোস্ট করা এজেন্ট (প্রিভিউ)

পাঠ [পাঠ ৪](../lesson-4-agentdeployment/README.md) -এ আপনি একটি হোস্ট করা এজেন্ট ডেপ্লয় করেছিলেন এবং Microsoft
Foundry সেটি আপনার হয়ে চালিয়েছিল। [পাঠ ৫](../lesson-5-hosted-agents-production/README.md) -এ আপনি
এটি কীভাবে পরিচালনা করতে হয় তা শিখেছেন। অনেক দলের জন্য এটাই থামার উপযুক্ত জায়গা।

কিছু প্রতিষ্ঠানের আরও একটি প্রয়োজন রয়েছে: **এজেন্ট ওয়ার্কলোডগুলো অবশ্যই তাদের পরিচালিত
Kubernetes সীমারেখার ভেতরে চলতে হবে**, নিজস্ব নেটওয়ার্কিং, নীতি, মনিটরিং এবং
সক্ষমতা পরিকল্পনাসহ। Foundry-এর **আপনার নিজস্ব AKS ক্লাস্টারে হোস্ট করা এজেন্ট** বৈশিষ্ট্যটি, যা
**নিজস্ব AKS নিয়ে আসুন (BYO AKS)**, নামেও পরিচিত, এই পরিস্থিতির জন্য তৈরি। আপনার এজেন্ট চলে আপনার মালিকানাধীন একটি Azure
Kubernetes Service (AKS) ক্লাস্টারে, আর **Foundry Agent Service-ই থাকে সেই জায়গা যেখানে
আপনি এটি ডেপ্লয়, সংস্করণায়ন এবং আহ্বান করেন**.

> **প্রিভিউ.** আপনার নিজস্ব AKS ক্লাস্টারে হোস্ট করা এজেন্ট এখন **পাবলিক প্রিভিউতে**. প্রযোজ্য হয়
> [Microsoft Azure প্রিভিউর সম্পূরক ব্যবহারের শর্তাবলি](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> প্রযোজ্য, বৈশিষ্ট্যসমষ্টি পরিবর্তিত হতে পারে, এবং Microsoft-এর নিজস্ব নমুনাটিকে *নয়* একটি
> উৎপাদন-প্রস্তুত টেমপ্লেট। এটির জন্য প্রিভিউতে সক্রিয় একটি সাবস্ক্রিপশন ও অঞ্চলও প্রয়োজন। AKS নোড, মডেল ডেপ্লয়মেন্ট, কনটেইনার রেজিস্ট্রি, স্টোরেজ এবং টেলিমেট্রির জন্য
> Azure-এ খরচ হয়
> **খরচ হয়**.

> **এই রিপোজিটরিতে যা যাচাই করা হয়েছে.** প্রিফ্লাইট টুল, নমুনা এজেন্ট,
> ম্যানিফেস্ট এবং এই পাঠের পরীক্ষাগুলো কোনো Azure অ্যাকাউন্ট ছাড়াই অফলাইন CI পরীক্ষার আওতায় রয়েছে।
> কনটেইনার ইমেজটি স্থানীয়ভাবে তৈরি করা হয়েছিল: `/readiness` HTTP 200 ফেরত দিয়েছে এবং Docker-এর হেলথ
> চেক সফল হয়েছে। GitHub-এ হোস্ট করা ওয়ার্কফ্লোটি এখনো চালানো হয়নি।
> প্রভিশনিং, ডেপ্লয়মেন্ট এবং ক্লাস্টার যাচাইয়ের ধাপগুলো Microsoft Learn ও
> অফিশিয়াল নমুনা অনুসরণ করে, তবে এই কোর্স **সেগুলো শুরু থেকে শেষ পর্যন্ত চালায়নি**: এগুলোর জন্য প্রিভিউ-সক্রিয়
> সাবস্ক্রিপশন ও বিলযোগ্য AKS নোড প্রয়োজন। বিশেষ করে, `gpt-5.1` দিয়ে ডেপ্লয়মেন্ট
> `FoundryChatClient` এই কোর্সের পছন্দ; অফিসিয়াল নমুনায় ব্যবহৃত হয় `gpt-oss-120b`. কোনো বৈশিষ্ট্যের ওপর নির্ভর করে পরিকল্পনা করার আগে বর্তমান অবস্থা জানতে
> [বৈশিষ্ট্যের উপলভ্যতা সংক্রান্ত নিবন্ধটি](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> দেখুন।

## শেখার লক্ষ্য

এই পাঠের শেষে আপনি যা করতে পারবেন:

- কখন কোনো এজেন্টকে **আপনার নিজস্ব AKS ক্লাস্টারে** Foundry-পরিচালিত হোস্টিংয়ের বদলে হোস্ট করতে হবে তা সিদ্ধান্ত নিন।
- ব্যাখ্যা করুন, **কে কী পরিচালনা করে** (Foundry, আপনি এবং Azure) এবং কোন **পরিচয়গুলো** জড়িত।
- প্রিভিউয়ের **সীমাবদ্ধতাগুলো** তালিকাভুক্ত করুন, যেগুলো নির্মাণ শুরুর আগে আপনার নকশাকে প্রভাবিত করে।
- **একটি AKS ক্লাস্টার** চালানো যায় এমন প্রিফ্লাইট টুল দিয়ে নথিভুক্ত শর্তগুলোর সঙ্গে যাচাই করুন।
- পড়ুন একটি `azure.yaml` যা Foundry প্রজেক্টকে ক্লাস্টারের সঙ্গে সংযুক্ত করে এবং **কনটেইনার**
  হোস্ট করা এজেন্ট ডেপ্লয় করে।
- এজেন্ট ডেপ্লয়, আহ্বান ও মনিটর করুন এবং কোন অংশগুলো আপনাকে নিজে মনিটর করতে হবে তা জানুন।

---

## পূর্বশর্ত

1. সম্পন্ন [পাঠ ৪](../lesson-4-agentdeployment/README.md) (শেষ করলে আপনি জানেন হোস্ট করা এজেন্ট কী)
   এবং পড়েছেন [পাঠ ৫](../lesson-5-hosted-agents-production/README.md).
2. একটি Azure সাবস্ক্রিপশন ও অঞ্চল **BYO AKS প্রিভিউয়ের জন্য সক্রিয় থাকতে হবে**. Foundry-কে তার সহায়ক
   পরিচয় ও ভূমিকা বরাদ্দ তৈরি করতে দিতে আপনার অ্যাকাউন্টে থাকতে হবে **Owner**, অথবা
   **Contributor** এর পাশাপাশি সাবস্ক্রিপশনে **Role Based Access Control Administrator**, অনুমতি।
   একজন প্রশাসক এগুলো আগে থেকে তৈরি করে দিতে পারেন; দেখুন
   [ম্যানুয়ালি রিসোর্স প্রস্তুত করা](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. একটি `gpt-5.1` Global Standard ডেপ্লয়মেন্ট এবং AKS এজেন্ট নোড পুলের জন্য কোটা।
4. স্থানীয় টুল: Azure CLI, **Azure Developer CLI (`azd`) ১.২৭.১ বা পরবর্তী সংস্করণ**, Python 3.13,
   `kubectl` এবং Azure `kubelogin`.
5. প্রিভিউতে ব্যবহৃত এক্সটেনশনগুলো:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

এই পাঠের অফলাইন অংশগুলোর জন্য (প্রিফ্লাইট টুল ও পরীক্ষাগুলো) আপনার শুধু কোর্সের
রিপোজিটরির মূল ডিরেক্টরির নির্ভরতাগুলো প্রয়োজন (`python -m pip install -r requirements.txt`).

---

## ১. কেন নিজের AKS ক্লাস্টারে এজেন্ট হোস্ট করবেন?

এটিকে বেছে নেওয়া হিসেবে ভাবুন **কম্পিউট কোথায় থাকে**. এজেন্ট কোড, Responses প্রোটোকল এবং
এজেন্টকে কল করার পদ্ধতি একই থাকে। শুধু অন্তর্নিহিত মেশিনগুলোর মালিকানা বদলায়।

| বেছে নিন... | কখন |
|---|---|
| **Foundry-পরিচালিত হোস্টিং** (পাঠ ৪ ও ৫) | আপনি সর্বনিম্ন পরিচালনাগত কাজ চান। Microsoft হোস্টিং অবকাঠামো চালায়। এটি ডিফল্ট বিকল্প এবং এতে সবচেয়ে বেশি বৈশিষ্ট্য রয়েছে। |
| **আপনার নিজস্ব AKS ক্লাস্টার** (এই পাঠ) | নীতিতে ওয়ার্কলোডগুলো আপনার Kubernetes সীমারেখার ভেতরে চালানোর শর্ত রয়েছে; আপনার আগে থেকেই AKS পরিচালনা, নেটওয়ার্কিং, মনিটরিং ও সক্ষমতা-সংক্রান্ত চর্চা রয়েছে; অথবা এজেন্ট কম্পিউটের জন্য গ্রাহক-পরিচালিত নেটওয়ার্কিং, পরিচয়, স্টোরেজ ও রেজিস্ট্রি দরকার। |

দায়িত্ব **যৌথ**:

| Microsoft পরিচালনা করে | আপনি পরিচালনা করেন |
|---|---|
| Foundry Agent Service ও এর API | AKS ক্লাস্টার, নোড পুল, Kubernetes সংস্করণ এবং নোড ইমেজ |
| আপনার ক্লাস্টারে ইনস্টল করা Foundry উপাদানগুলো ডেপ্লয় ও আপডেট করা | ভার্চুয়াল নেটওয়ার্ক, DNS, রুট, ফায়ারওয়াল এবং প্রাইভেট এন্ডপয়েন্ট |
| এজেন্ট অর্কেস্ট্রেশন এবং প্রমাণীকৃত আহ্বান রাউটিং | পরিচালিত পরিচয়, ভূমিকা বরাদ্দ, স্টোরেজ এবং Azure Container Registry |
| Foundry পরিষেবার স্বাস্থ্য | এজেন্ট কোড, কনটেইনার ইমেজ, ক্লাস্টারের সক্ষমতা এবং আপনার নিজস্ব মনিটরিং |

> **মূল কথা:** BYO AKS **পরিচালনার দায়িত্ব** আপনার ওপর দেয়। আপনার দলের কেউ যদি নোড
> ইমেজ প্যাচ করতে ও নোড পুলের আকার নির্ধারণ করতে না চান, তাহলে Foundry-পরিচালিত হোস্টিং ব্যবহার করুন।

---

## ২. এটি কীভাবে কাজ করে

Foundry-ই থাকে **পরিষেবায় প্রবেশের প্রবেশদ্বার**. এজেন্টটি আপনার ক্লাস্টারের একটি
নির্দিষ্ট, স্যান্ডবক্সযুক্ত নোড পুলে Kubernetes ওয়ার্কলোড হিসেবে চলে। Foundry-ইনস্টল করা উপাদানগুলো— (একটি AKS এক্সটেনশন—)
এজেন্ট ডেপ্লয়মেন্টকে Kubernetes রিসোর্সে রূপান্তর করে এবং সেগুলোতে অনুরোধ রাউট করে।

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

দায়িত্বগুলো আলাদা রাখতে পাঁচটি পরিচয় ব্যবহৃত হয়। কোনটি কোন কাজে লাগে জানা থাকলে ঘণ্টার পর ঘণ্টা
ডিবাগিংয়ের সময় বাঁচে:

| পরিচয় | উদ্দেশ্য |
|---|---|
| **আপনি (অপারেটর)** | হোস্টিং কনফিগারেশন তৈরি করেন এবং এজেন্ট ডেপ্লয় করেন। চলমান এজেন্ট এটি ব্যবহার করে না। |
| **হোস্টিং পরিচালিত পরিচয়** | Foundry আপনার ক্লাস্টারে Foundry উপাদান ইনস্টল ও পরিচালনা করতে এটি ব্যবহার করে। |
| **ওয়ার্কলোড পরিচালিত পরিচয়** | এজেন্ট ওয়ার্কলোড সেশন স্ন্যাপশট স্টোরেজে পৌঁছাতে এটি ব্যবহার করে। |
| **AKS kubelet পরিচয়** | Azure Container Registry থেকে আপনার এজেন্ট ইমেজ টানার সময় নোডকে প্রমাণীকরণ করে। এজেন্ট কনটেইনার নিজে তার ইমেজ টানে না। |
| **এজেন্ট ইনস্ট্যান্স পরিচয়** | ডেপ্লয় করা এজেন্টটির পরিচয়। এর আপনার **মডেলে**. |

প্রতিটি সেশনের হোম ডিরেক্টরি আর্কাইভ করে এজেন্ট সেশন স্থগিত ও পুনরায় চালু করা হয়
একটি স্টোরেজ অ্যাকাউন্টে **যেটির মালিক আপনি**. Microsoft এর বিষয়বস্তু পরিচালনা করে, যা পরিবর্তিত বা মুছে ফেলা হতে পারে
কোনো বিজ্ঞপ্তি ছাড়াই। এটিকে প্ল্যাটফর্মের অবস্থা হিসেবে বিবেচনা করুন, নিজের ডেটা রাখার জায়গা হিসেবে নয়।

সম্পূর্ণ [আর্কিটেকচার নিবন্ধটি](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
পড়ুন; এতে নেটওয়ার্ক ফ্লো, অভ্যন্তরীণ TLS এবং সার্টিফিকেট পরিচালনার বিবরণ রয়েছে।

---

## ৩. নির্মাণের আগে সীমাবদ্ধতাগুলো যাচাই করুন

হোস্ট করা এজেন্টের অনেক বৈশিষ্ট্য উভয় হোস্টিং বিকল্পেই একইভাবে কাজ করে, তবে সবগুলো নয়। এই
পার্থক্যগুলো মাথায় রেখে পরিকল্পনা করুন (ডিসেম্বর ২০২৬-এর প্রিভিউ অবস্থা অনুযায়ী; সব সময় আবার যাচাই করুন
[বৈশিষ্ট্যের উপলভ্যতা সংক্রান্ত নিবন্ধটি](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**প্রিভিউতে অসমর্থিত:**

- **সোর্স কোড থেকে ডেপ্লয়.** পাঠ ৪-এর `azure.yaml` ব্যবহার করে `codeConfiguration`. AKS-এ আপনাকে
  নিজেকেই দিতে হবে একটি **কনটেইনার ইমেজ** এর বদলে; তাই এই পাঠে রয়েছে নিজস্ব
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot ও Teams-এ সরাসরি প্রকাশ।
- সেশন কম্পিউট কমান্ড এবং প্রকাশিত সেশন পোর্ট।
- ইগ্রেসের জন্য Azure Policy পরিচালনা, স্টার্টআপ মেমরির স্ন্যাপশট এবং প্রাইভেট স্কিল ক্যাটালগ।
- এছাড়া **Microsoft Copilot harness**. এটি প্রম্পট এজেন্টের রানটাইম (দেখুন
  [পাঠ ৫](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  তাই এটি এখানে প্রযোজ্য নয়।

**উপলভ্য, তবে কিছু পার্থক্য আছে:**

- সমসাময়িক সেশনের সংখ্যা নির্ভর করে **আপনার নোড-পুলের সক্ষমতার ওপর**, প্ল্যাটফর্মের নির্দিষ্ট কোনো সীমার ওপর নয়।
- নেটওয়ার্ক ইগ্রেস নীতি উপলভ্য, তবে সিক্রেট-সমর্থিত হেডার বাদে।
- Terraform কাজ করে **স্বতন্ত্র** Terraform হিসেবে, তবে এর মাধ্যমে নয় `azd`.
- তৃতীয় পক্ষের রেজিস্ট্রিগুলো (JFrog, Harbor) Kubernetes ক্রেডেনশিয়াল প্রোভাইডারের মাধ্যমে কাজ করে, যা আপনাকে
  নোডগুলোতে ইনস্টল করতে হবে।

**জ্ঞাত সমস্যা:** Japan West, Poland Central, Switzerland West, UK West এবং West Central US-এ
Foundry থেকে আপনার ক্লাস্টারে ট্র্যাফিক যায় **পাবলিক** নেটওয়ার্ক দিয়ে, কাস্টম ভার্চুয়াল
নেটওয়ার্ক ব্যবহার করলেও।

---

## ৪. ধাপ ১: আপনার ক্লাস্টার যাচাই করুন

প্রায় সঠিক একটি ক্লাস্টারও কাজের শেষ দিকে ধীরগতিতে ব্যর্থ হয়। প্রিভিউতে নির্দিষ্ট সেটিংস দরকার, তাই
আগে সেগুলো যাচাই করুন। এই পাঠে রয়েছে [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), একটি ছোট টুল, যা
এর আউটপুট পড়ে `az aks show` এবং নথিভুক্ত প্রতিটি শর্তের জন্য জানায় **পাস**, **ব্যর্থ**
অথবা **সতর্কতা**.

| বিষয় | শর্ত |
|---|---|
| ক্লাস্টার | AKS **Standard** (Automatic নয়), Kubernetes **১.৩১ বা পরবর্তী সংস্করণ**, পরিচালিত পরিচয় (সার্ভিস প্রিন্সিপাল নয়) |
| নেটওয়ার্কিং | **Azure CNI Overlay** অথবা **Azure CNI Pod Subnet**, সহ **নেটওয়ার্ক নীতি** সক্রিয় (kubenet এবং Azure CNI Node Subnet ব্যর্থ হয়) |
| পরিচয় | **OIDC issuer** এবং **Workload Identity** সক্রিয় |
| এজেন্ট পুল | একটি নির্দিষ্ট **User** পুল, যার অপারেটিং সিস্টেম **Azure Linux** এবং এতে থাকতে হবে **`KataVmIsolation`**, অন্তত একটি নোড, নোড ইমেজ `AKSAzureLinux-V3katagen2-202608.14.0` বা পরবর্তী সংস্করণ, এবং লেবেল `agents.ai.azure.com/sandbox-node=true` |
| অবস্থা | ক্লাস্টার **এবং** এজেন্ট পুল—উভয়ের প্রতিবেদন `Succeeded` |
| অঞ্চল | ক্লাস্টারটি রয়েছে **একই অঞ্চলে** যেখানে Foundry অ্যাকাউন্ট, একই সাবস্ক্রিপশনে |

আপনার ক্লাস্টারের বিরুদ্ধে এটি চালান (শুধু-পঠন, এটি কেবল কল করে `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

অথবা Azure-এ কোনো অ্যাক্সেস ছাড়াই সংরক্ষিত আউটপুটের ওপর চালান:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

কয়েকটি ভুলসহ একটি ক্লাস্টার দেখতে এমন হয় (এটি একটি কৃত্রিম উদাহরণ):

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

এক্সিট কোড হলো `0` কোনো ব্যর্থতা না থাকলে, `1` শর্ত ব্যর্থ হলে এবং `2` ক্লাস্টার
পড়া না গেলে; তাই আপনি এটি পাইপলাইনে ব্যবহার করতে পারবেন। এটি কখনো সাবস্ক্রিপশন বা রিসোর্স ID দেখায় না।

> **সব পরীক্ষায় উত্তীর্ণ হওয়া জরুরি, তবে তা যথেষ্ট নয়.** টুলটি নেটওয়ার্কিং এবং
> ফায়ারওয়াল নিয়ম, অনুমতি, কোটা বা প্রিভিউ সক্রিয়করণ যাচাই করে না।

সামঞ্জস্যপূর্ণ ক্লাস্টার নেই? অফিসিয়াল নমুনা রিপোজিটরি
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
এতে আছে একটি `provision_aks` স্ক্রিপ্ট, যা ক্লাস্টার তৈরি করে (Azure CNI Overlay, OIDC, Workload Identity
এবং Kata স্যান্ডবক্স পুল). প্রথমে পরিকল্পনাটি পর্যালোচনা করতে এটি একবার `-Apply` ছাড়া চালান, তারপর চালান
ফলাফলের ওপর প্রিফ্লাইট।

---

## ৫. ধাপ ২: নেটওয়ার্কিং ও অনুমতির পরিকল্পনা করুন

Foundry-কে আপনার ক্লাস্টারে পৌঁছাতে হবে এবং এজেন্টদের তাদের নির্ভরতাগুলোতে পৌঁছাতে হবে। এগুলো নিয়ে কাজ করুন
[নেটওয়ার্ক ও ফায়ারওয়াল নিয়মগুলো](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**প্রভিশন** করার আগে। যে বিষয়গুলো প্রায়ই সবচেয়ে গুরুত্বপূর্ণ হয়:

- **ইনবাউন্ড.** Foundry ক্লাস্টারের `foundry-router` পরিষেবায় পৌঁছায়। প্রাইভেট
  নেটওয়ার্কিংয়ে, Foundry delegated subnet থেকে TCP 443 অনুমোদন করুন (একটি `/27` বা তার চেয়ে বড় সাবনেট
  যা ডেলিগেট করা হয়েছে `Microsoft.App/environments`) এর ইন্টারনাল লোড ব্যালান্সারে। আপনার Foundry
  অ্যাকাউন্টে প্রাইভেট ভার্চুয়াল নেটওয়ার্ক ইনজেকশন ব্যবহার না হলে (এবং নিচে উল্লিখিত জ্ঞাত-সমস্যাযুক্ত অঞ্চলগুলোতে),
  Foundry একটি **পাবলিক** লোড ব্যালান্সার ব্যবহার করে: সেখানকার IP-তে TCP 443 অনুমোদন করুন
  `AzureMachineLearning` সার্ভিস ট্যাগ (`AzureCloud` East US 2 এবং Sweden Central-এ), এবং এর সামনে TLS সমাপ্ত করে এমন
  প্রক্সি বা ওয়েব অ্যাপ্লিকেশন ফায়ারওয়াল বসাবেন না।
- **আউটবাউন্ড.** AKS এক্সটেনশন, Microsoft Container Registry, Microsoft Entra ID,
  আপনার রেজিস্ট্রি, সেশন স্ন্যাপশট স্টোরেজ, টেলিমেট্রি এবং Foundry এন্ডপয়েন্টে যাওয়ার অনুমতি দিন। প্রয়োগ করবেন না
  AKS কন্ট্রোল প্লেন, Microsoft Container Registry বা Entra সাইন-ইনে TLS পরিদর্শন।
- **এই এন্ডপয়েন্টগুলো ব্লক করলে প্রভিশনিং বা এক্সটেনশন আপডেটের সময়সীমা শেষ হয়ে যেতে পারে**, তাই
  আটকে থাকা `azd provision` প্রায়ই ফায়ারওয়ালের সমস্যার ইঙ্গিত দেয়।

---

## ৬. ধাপ ৩: এজেন্ট ও ম্যানিফেস্ট পড়ুন

নমুনাটি ইচ্ছাকৃতভাবে ছোট রাখা হয়েছে, যাতে **হোস্টিং** এই পাঠের বিষয় হয়, এজেন্টটি নয়।

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** একটি সাধারণ Microsoft Agent Framework এজেন্ট, যা পরিবেশিত হয়
`ResponsesHostServer`, ঠিক পাঠ ৪-এর মতোই। একমাত্র সংযোজন হলো একটি টুল,
`describe_runtime`, যা (হোস্টের নাম, Python সংস্করণ
এবং Kubernetes সার্ভিস ভেরিয়েবল উপস্থিত আছে কি না—প্রক্রিয়াটি সম্পর্কে তথ্য জানায়). নির্দেশনাগুলো মডেলকে প্রতিবেদন করতে বলে
টুলটি যা ফেরত দেয় শুধু সেটুকুই, তাই এজেন্ট কখনো *দাবি করে* প্রমাণ ছাড়া AKS-এ চলে।

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** ইমেজটি তৈরি করে। হোস্টেড-এজেন্ট ইমেজকে শুনতে হবে
পোর্টে **8088** এবং উত্তর দিতে হবে `/readiness`যেমন Lesson 4-এরটি করে।

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** এখানেই BYO AKS আসে। তিনটি অংশ গুরুত্বপূর্ণ:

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

- `agentHosting.clusterResourceId` বলে দেয় `azd` Foundry প্রজেক্টকে কোন ক্লাস্টারের সঙ্গে সংযুক্ত করতে হবে।
  এটি ছাড়া, `azd` সেই সংযোগ তৈরি করে না। (আপনি যদি
  Azure portal-এ Foundry রিসোর্স তৈরি করে **Connected AKS cluster**, নির্বাচন করেন, তাহলে পোর্টাল সংযোগটি তৈরি করে এবং আপনি
  এই ব্লকটি সরিয়ে দেবেন।)
- `docker` সহ `remoteBuild: true` একটি **কনটেইনার**. এখানে কোনো `codeConfiguration`,
  নেই, কারণ AKS-এ সোর্স ডিপ্লয়মেন্ট সমর্থিত নয়।
- মডেল ডিপ্লয়মেন্টটি `gpt-5.1`—এটাই কোর্সের মানদণ্ড। Microsoft-এর অফিসিয়াল নমুনায়
  `gpt-oss-120b` ব্যবহার করা হয়েছে এবং এর জন্য ক্লায়েন্ট লাইব্রেরি বদলানো হয়েছে; এই নমুনায় কোর্সের বাকি অংশের মতো একই
  `FoundryChatClient` ব্যবহার করা হয়েছে।

> **দ্রষ্টব্য.** Foundry অ্যাকাউন্ট এবং AKS ক্লাস্টার একই **অঞ্চলে** এবং একই
> সাবস্ক্রিপশনে থাকতে হবে। সেট করুন `AZURE_LOCATION` ক্লাস্টারের অঞ্চলে।

---

## ৭. ধাপ ৪: প্রভিশন ও ডিপ্লয়

এগুলো চালান `lesson-8-hosted-agents-on-aks`। এগুলো বিলযোগ্য রিসোর্স তৈরি করে। প্রতিস্থাপন করুন
প্লেসহোল্ডারগুলো নিজের মান দিয়ে এবং **সেগুলো কখনো কমিট করবেন না**; `azd` পরিবেশের মানগুলো সংরক্ষণ করে
Git-এ উপেক্ষিত `.azure/` ফোল্ডারে।

**১. যে শেলে `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**চলে সেখানে প্রিভিউ সক্রিয় করুন:**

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

JSON-এ `instance_identity.principal_id`থাকলে পরবর্তী ধাপে যান। সেটিই **এজেন্ট ইনস্ট্যান্সের
পরিচয়** ধাপ ২ থেকে।

**৪. এজেন্টকে মডেলে অ্যাক্সেস দিন.** এক্সটেনশনটি আপনার হয়ে এই ভূমিকা বরাদ্দ করে না। ব্যবহার করুন
এর **এজেন্ট ইনস্ট্যান্সের** প্রিন্সিপাল, হোস্টিং বা ওয়ার্কলোড পরিচয় নয়; এবং এর স্কোপ দিন সেই
Foundry অ্যাকাউন্টে, যেখানে মডেল ডিপ্লয়মেন্টটি হোস্ট করা আছে:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**৫. প্রস্তুতি যাচাই করে এজেন্টের সঙ্গে কথা বলুন:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

দ্বিতীয় উত্তরে `ORCHID`থাকা উচিত, যা দেখায় যে Foundry সেশনটি
কথোপকথনটি ধরে রেখেছে। `azd ai agent doctor` মডেল কল পরীক্ষা করে না, তাই invoke-ই প্রকৃত পরীক্ষা।
ভূমিকা বরাদ্দ কার্যকর হতে কয়েক মিনিট লাগতে পারে; প্রথম কলটি যদি
অনুমোদনজনিত ত্রুটিতে ব্যর্থ হয়, অপেক্ষা করে আবার চেষ্টা করুন।

---

## ৮. ধাপ ৫: যাচাই ও পরিচালনা

ব্যবহার করুন **শুধু-পঠনযোগ্য** কমান্ড দিয়ে দেখুন Foundry কীভাবে আপনার এজেন্ট স্থাপন করেছে। Foundry এই
রিসোর্সগুলো পরিচালনা করে, তাই দেখুন, কিন্তু পরিবর্তন করবেন না।

তিনটি Kubernetes টুল (`az aks get-credentials`, `kubelogin` এবং `kubectl`) সবগুলোকেই ব্যবহার করতে হবে
একই **kubeconfig ফাইল**. এই পাঠে একটি নির্দিষ্ট ফাইল ব্যবহার করা হয়েছে, যাতে কমান্ডগুলো আপনার
অন্য ক্লাস্টার কনটেক্সট পরিবর্তন করতে না পারে; এবং সেট করা হয়েছে `KUBECONFIG` যাতে প্রতিটি টুল এটি খুঁজে পায়। একটি এনভায়রনমেন্ট ভেরিয়েবল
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
`foundry-router` সার্ভিসে একটি লোড ব্যালান্সার IP থাকা উচিত (নয় `<pending>`) এবং এর পডের অবস্থা হওয়া উচিত
হচ্ছে `Ready`। `.azure/` ফোল্ডারটি Git-এ উপেক্ষিত, তাই kubeconfig কখনো কমিটে যুক্ত হবে না।

প্রিন্ট করা সেশন ID ব্যবহার করে Foundry-এর মাধ্যমে এজেন্টের নিজস্ব লগ পড়ুন `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS-এ পর্যবেক্ষণযোগ্যতার দুটি স্তর রয়েছে। Foundry রেকর্ড করে **সার্ভিস-সাইড ইনভোকেশন ট্রেস** সংযুক্ত
আপনার প্রজেক্টের Application Insights রিসোর্সে। **আপনিই** নোড,
Kubernetes, নেটওয়ার্ক, রেজিস্ট্রি ও স্টোরেজের স্বাস্থ্য এবং আপনার চালানো যেকোনো OpenTelemetry কালেক্টরের দায়িত্বে থাকবেন।

**সমস্যা সমাধান**

| উপসর্গ | যাচাই করুন |
|---|---|
| `azd provision` অথবা এক্সটেনশন ইনস্টল করতে সময়সীমা পেরিয়ে যায় | AKS এক্সটেনশন এবং Microsoft Container Registry এন্ডপয়েন্টের জন্য আউটবাউন্ড নিয়ম |
| `azd provision` অনুমতি-সংক্রান্ত ত্রুটিতে ব্যর্থ হয় | আপনার Owner, অথবা Role Based Access Control Administrator-সহ Contributor ভূমিকা প্রয়োজন। তা না হলে একজন প্রশাসককে বলুন [রিসোর্সগুলো ম্যানুয়ালি প্রস্তুত করতে](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| মডেল অনুমোদনজনিত ত্রুটিতে Invoke ব্যর্থ হয় | ভূমিকাটি বরাদ্দ করা হয়েছে কি না দেখুন **এজেন্ট ইনস্ট্যান্সের** প্রিন্সিপালে এবং স্কোপ দেওয়া হয়েছে কি না **মডেল-হোস্টিং অ্যাকাউন্টে**; কার্যকর হওয়ার জন্য অপেক্ষা করুন |
| এখনো `instance_identity.principal_id` নেই | ডিপ্লয়মেন্ট শেষ হয়নি। অপেক্ষা করুন, তারপর আবার চালান `azd ai agent show --output json` এবং `azd ai agent doctor` |
| Foundry ক্লাস্টারে পৌঁছাতে পারে না | `foundry-router` লোড ব্যালান্সারের IP আছে, ইনবাউন্ড নিয়মটি সেটির সঙ্গে মেলে এবং অঞ্চলটি পরিচিত সমস্যার তালিকায় নেই |
| AKS সেটিংটি চিনতে পারে না `azd` | আপনি সেট করেছেন কি না `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` এখানে **সেই** শেলে, এবং আপনার `microsoft.foundry` এক্সটেনশনে BYO AKS সমর্থিত কি না (অফিসিয়াল নমুনায় বলা হয়েছে যে স্ট্যান্ডার্ড বান্ডেলে এখনো প্রিভিউ সক্ষমতা নাও থাকতে পারে) |
| `kubectl` ভুল ক্লাস্টার দেখায় অথবা সাইন ইন করতে বলে | `KUBECONFIG` এই শেলের পাঠের ফাইলটিতে নির্দেশ করে **এই শেলে**. চালান `kubectl config current-context`, তারপর চালান `kubelogin convert-kubeconfig -l azurecli` আবার |

আরও বিস্তারিত নির্ণয়ের জন্য অফিসিয়াল
[সমস্যা সমাধানের নির্দেশিকা](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
দেখুন।

পুল-রিকোয়েস্ট মূল্যায়ন গেট, স্মোক টেস্ট এবং এজেন্ট সংস্করণের ধাপে ধাপে প্রমোশনের জন্য দেখুন
[পাঠ ১৩: CI/এজেন্টদের জন্য CD](../lesson-13-agent-cicd/README.md).

পুল-রিকোয়েস্ট মূল্যায়ন গেট, স্মোক টেস্ট এবং এজেন্ট সংস্করণের ধাপে ধাপে প্রমোশনের জন্য দেখুন
[পাঠ ১৩: CI/এজেন্টদের জন্য CD](../lesson-13-agent-cicd/README.md).

---

## ৯. পরিষ্কার করুন

আপনি মুছে না ফেলা পর্যন্ত AKS নোড, রেজিস্ট্রি, স্টোরেজ এবং মডেল ডিপ্লয়মেন্টের খরচ চলতেই থাকবে
এগুলো। কাজ শেষ হলে আপনার প্রতিষ্ঠানের অনুমোদিত প্রক্রিয়া অনুসরণ করুন, যেমন মুছে ফেলা
Foundry রিসোর্সগুলো থাকা রিসোর্স গ্রুপটি:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

এই পাঠের জন্য তৈরি করে থাকলে AKS ক্লাস্টারটি আলাদাভাবে মুছে ফেলুন এবং স্থানীয়
kubeconfig সরিয়ে ফেলুন, যাতে কোনো ক্লাস্টার ক্রেডেনশিয়াল অবশিষ্ট না থাকে। আপনার মালিকানাধীন নয় এমন রিসোর্স মুছবেন না।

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

পরীক্ষাগুলো প্রতিটি প্রিফ্লাইট শর্ত যাচাই করে (এবং প্রতিটি শর্তে ব্যর্থ হওয়া যায় কি না); Azure CLI ও
ARM REST প্রপার্টির বানান, রিপোর্টে কখনো রিসোর্স ID প্রকাশ না পাওয়া, ম্যানিফেস্টের অপরিবর্তনীয় শর্ত
(AKS সংযুক্ত করে, একটি কনটেইনার ডিপ্লয় করে, কোনো `codeConfiguration`)নেই, এবং এজেন্ট শুরু হয়ে উত্তর দেয় কি না
`/readiness` ইন-প্রসেসে। CI আরও চালায় `azd ai agent doctor --local-only` ম্যানিফেস্টের ওপর।

---

## হাতে-কলমে অনুশীলন

1. **ভুলটি খুঁজুন.** এর আউটপুট সংরক্ষণ করুন `az aks show` একটি পরীক্ষামূলক ক্লাস্টারের জন্য এবং প্রিফ্লাইট চালান।
   প্রতিটি ব্যর্থ যাচাই ঠিক করুন, অথবা ব্যাখ্যা করুন কেন বিদ্যমান ক্লাস্টারে এটি পরিবর্তন করতে পারবেন না।
2. **একটি হোস্ট বেছে নিন.** ক্ষেত্রে (একটি) হ্যাকাথন ডেমোর জন্য, (একটি) যে ব্যাংকের নীতিতে সব কম্পিউট
   নিজস্ব সাবস্ক্রিপশনের Kubernetes-এর ভেতরে রাখতে হয়, এবং (একটি) যে দলের Kubernetes বিষয়ে দক্ষতা নেই, তাদের জন্য বেছে নিন
   Foundry-পরিচালিত হোস্টিং নাকি নিজস্ব AKS ক্লাস্টার, এবং আপনার সিদ্ধান্তের কারণ ব্যাখ্যা করুন।
3. **ম্যানিফেস্ট পড়ুন.** এ `azure.yaml`এজেন্ট কোথায় চলে তা নির্ধারণকারী লাইনটি খুঁজুন। এটি মুছে ফেললে একই
   এর কী `azure.yaml` হবে?
4. **পরিচয়গুলো শনাক্ত করুন.** প্রতিটি ধাপের জন্য (ইমেজ পুল, সেশন স্ন্যাপশট, মডেল কল, Foundry এক্সটেনশন ইনস্টল করা
   —)কোন পরিচয়টি কাজটি সম্পাদন করে তা বলুন।
5. **Lesson 4-এর এজেন্ট রূপান্তর করুন.** Lesson 4-এর `azure.yaml` কী পরিবর্তন করতে হবে
   তার এজেন্টকে AKS-এ ডিপ্লয় করতে, এবং Lesson 4-এর কোন বৈশিষ্ট্যগুলো হারাবেন?

---

## রিসোর্স

- [নিজস্ব AKS ক্লাস্টারে হোস্টেড এজেন্ট (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [দ্রুত শুরু: AKS-এ হোস্টেড এজেন্ট ডিপ্লয় করুন (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [পূর্বশর্ত ও AKS-এর প্রয়োজনীয়তা (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [আর্কিটেকচার ও রিসোর্স (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [বৈশিষ্ট্যের প্রাপ্যতা ও সীমাবদ্ধতা (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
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