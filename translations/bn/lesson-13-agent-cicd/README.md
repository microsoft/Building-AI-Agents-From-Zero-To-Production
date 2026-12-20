# পাঠ ১৩: CI/CD দিয়ে এজেন্ট প্রকাশ/CI/CD

পাঠ ৪ ও ৫-এ আপনি Developer Onboarding এজেন্টটি হাতে স্থাপন করেছিলেন `azd deploy`.

এই পাঠে আপনি একই এজেন্টকে ঘিরে একটি পাইপলাইন তৈরি করবেন। প্রতিটি পুল রিকোয়েস্ট মূল্যায়ন করা হবে। প্রতিটি মার্জ বিল্ড, পরীক্ষা, স্টেজিংয়ে স্থাপন, স্মোক পরীক্ষা এবং কোনো ব্যক্তি অনুমোদন দেওয়ার পরই প্রোডাকশনে উন্নীত করা হবে। আপনি পাবেন কপি করে ব্যবহার করার মতো দুটি GitHub Actions ওয়ার্কফ্লো, ল্যাপটপে পুনরায় চালাতে পারবেন এমন একটি স্মোক-পরীক্ষার ফাইল, একটি ছোট মূল্যায়ন এবং রোলব্যাকের নির্দেশিকা।

> **স্থিতি:** ১০ ডিসেম্বর ২০২৬-এ যাচাই করা হয়েছে। `azd ai eval` কমান্ড (এক্সটেনশন `azure.ai.evaluations` 1.0.0-beta.2) এবং `microsoft/ai-agent-evals` GitHub Action-টি **বেটা**, এবং Learn-এর CI/হোস্ট করা এজেন্টের জন্য CD নির্দেশিকার কিছু অংশ **(প্রিভিউ)**. কমান্ড এবং আউটপুট বদলাতে পারে। Learn-এর পৃষ্ঠাগুলো [সূত্র](#sources).

> **যা যাচাই করা হয়েছে:** এর অফলাইন পরীক্ষাগুলো `tests/test_agent_cicd.py` এবং `actionlint` দুটি ওয়ার্কফ্লো টেমপ্লেটই যাচাই করে। ওয়ার্কফ্লোতে চালানো কমান্ডগুলো azd 1.40.2 এবং `azure.ai.agents` 1.3.1. **কোনো GitHub-hosted ওয়ার্কফ্লো চালানো হয়নি, এবং `azd pipeline config` চালানো হয়নি.** সম্পূর্ণ তালিকা রয়েছে [যা যাচাই করা হয়েছে](#what-is-validated).

## শেখার লক্ষ্য

এই পাঠ শেষে আপনি পারবেন:

- এজেন্ট সরবরাহ করা আর সাধারণ অ্যাপ সরবরাহ করার মধ্যে পার্থক্য ব্যাখ্যা করতে।
- পাসওয়ার্ড ছাড়াই GitHub থেকে Azure-এ সাইন-ইন সেট আপ করতে (OIDC)এবং ঠিক কী `azd pipeline config` তৈরি করে তা জানতে।
- মূল্যায়নের পাসের হার দিয়ে পুল রিকোয়েস্ট আটকে দিতে `azd ai eval`.
- স্টেজিংয়ে স্থাপন করতে, স্মোক পরীক্ষা চালাতে এবং অনুমোদনের পর প্রোডাকশনে উন্নীত করতে—পরীক্ষা না-করা সংস্করণে ট্র্যাফিক না পাঠিয়ে।
- এন্ডপয়েন্টকে আগে থেকে যাচাই করা সংস্করণের দিকে নির্দেশ করে রোলব্যাক করতে।
- পাইপলাইনের খরচ কম রাখতে, ফর্ক পুল রিকোয়েস্টের জন্য নিরাপদ রাখতে এবং সাপ্লাই-চেইন আক্রমণের বিরুদ্ধে সুরক্ষিত করতে।

## পূর্বশর্ত

| আপনার প্রয়োজন | কেন |
| --- | --- |
| পাঠ ৪-এর হোস্ট করা এজেন্ট, অন্তত একবার স্থাপন করা হয়েছে | পাইপলাইনটি স্থাপন করে `lesson-4-agentdeployment/hosted-agent`. |
| [পাঠ ৩-এর](../lesson-3-agent-evals/README.md) (মূল্যায়ন) | গেটে বিচারক-স্কোর করা মূল্যায়কের ধারণাটি পুনর্ব্যবহার করা হয়েছে। |
| পরিবেশসহ এমন একটি GitHub রিপোজিটরি, যেটি আপনি পরিচালনা করতে পারেন | পরিবেশে অনুমোদন এবং প্রতিটি ধাপের ভেরিয়েবল রাখা হয়। GitHub Free প্ল্যানে পরিবেশ কেবল পাবলিক রিপোজিটরির জন্য উপলভ্য। |
| Azure Developer CLI (`azd`) 1.40.2 বা পরবর্তী সংস্করণ | টেমপ্লেটগুলোতে 1.40.2 নির্দিষ্ট করা আছে। |
| এর `azure.ai.agents` এক্সটেনশন (1.3.1) | এটি দিয়ে ইনস্টল করুন `azd extension install azure.ai.agents --version 1.3.1`. |
| এর `azure.ai.evaluations` এক্সটেনশন (**বেটা**, 1.0.0-beta.2) | এটি দিয়ে ইনস্টল করুন `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. `microsoft.foundry` এক্সটেনশন প্যাকেজে এটি নেই, তাই আলাদাভাবে ইনস্টল করুন। |
| Python 3.13 | পাঠ ৪-এর এজেন্টের পরীক্ষা CI-তে 3.13-এ চলে। |
| GitHub CLI (`gh`) | ভেরিয়েবল সেট করে এবং অ্যাকশনের পিন যাচাই করে। |
| `jq` এবং `yq` (ঐচ্ছিক) | আপনার মেশিনে ওয়ার্কফ্লোর ধাপগুলো পুনরায় চালান। টেমপ্লেটগুলোতে GitHub-hosted runner-এ আগে থেকেই থাকা কপিগুলো ব্যবহার করা হয়। |
| Microsoft Entra অ্যাপ রেজিস্ট্রেশন তৈরি করতে এবং Foundry প্রজেক্টে ভূমিকা বরাদ্দ করার অনুমতি | OIDC-এর জন্য পাইপলাইনের একটি পরিচয় দরকার। আপনি না পারলে কোনো প্রশাসকের সাহায্য নিন। |

টেমপ্লেটগুলো মডেল ডিপ্লয়মেন্টের নাম পড়ে `MODEL_DEPLOYMENT` ভেরিয়েবল থেকে, এবং কোর্সে ব্যবহার করা হয় `gpt-5.1` চ্যাটের জন্য এবং মূল্যায়নের বিচারকের জন্য। মডেল নির্ধারিত সময়সূচি অনুযায়ী অবসর নেওয়ায়, পাইপলাইনে কোনো ডিপ্লয়মেন্ট বেছে নেওয়ার আগে [মডেল অবসরের সময়সূচি](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) দেখে নিন—বিশেষত সেটি কয়েক মাস চলবে এমন হলে।

## অ্যাপ সরবরাহের সঙ্গে এজেন্ট সরবরাহের পার্থক্য

এজেন্ট পাইপলাইনেও অন্য যেকোনো পাইপলাইনের মতো একই ধাপ থাকে: বিল্ড, পরীক্ষা, স্থাপন, রিলিজ। বদলায় প্রতিটি ধাপ কী নিশ্চয়তা দিতে পারে।

| বিবেচ্য বিষয় | সাধারণ অ্যাপের পাইপলাইন | এজেন্টের পাইপলাইন |
| --- | --- | --- |
| একটি পাস করা পরীক্ষার অর্থ | একই ইনপুট, একই আউটপুট। আপনি সমতা যাচাই করেন। | একই প্রম্পট প্রতিবার ভিন্নভাবে বলা উত্তর তৈরি করে। **স্মোক পরীক্ষার কেস** এজেন্ট সচল এবং নির্ধারিত পরিধির মধ্যে আছে—এটি নিশ্চিত করতে আলগাভাবে, বড়-ছোট অক্ষর উপেক্ষা করে, সাবস্ট্রিং মেলে কি না যাচাই করে। একটি **মূল্যায়ন** গুণমানের স্কোর দেয়: একটি বিচারক মডেল ডেটাসেটের উত্তরগুলোকে রেট করে, আর গেটটি নির্ধারিত হয় পাসের হারে, “সব সবুজ” হওয়ার শর্তে নয়। |
| কমিট ছাড়া কী বদলায় | প্রায় কিছুই না: নির্ভরতাগুলো লক করা থাকে। | মডেল ডিপ্লয়মেন্টের (সংস্করণগুলোর মেয়াদ শেষ হয়, কোটা বদলায়), টুলের এন্ডপয়েন্ট এবং ভেক্টর স্টোরের বিষয়বস্তুও বদলায়। একই কমিট পরের সপ্তাহে ভিন্ন আচরণ করতে পারে, তাই সময়সূচি মেনেও পরীক্ষা চালান ([পাঠ ১২](../lesson-12-production-monitoring/README.md)). |
| স্থাপন বনাম রিলিজ | স্থাপন করাই রিলিজ। | `azd deploy` একটি নতুন, অপরিবর্তনীয় এজেন্ট **সংস্করণ**. নির্মাণ করে। নির্দিষ্ট করে না দিলে এজেন্টের এন্ডপয়েন্ট সর্বশেষ সংস্করণটি পরিবেশন করে। তাই রিলিজ হলো রাউটিং পরিবর্তন—প্রথমে প্রোডাকশনের সংস্করণ নির্দিষ্ট করুন। |
| রোলব্যাক | পুরোনো বিল্ডটি আবার স্থাপন করুন। | এন্ডপয়েন্টকে পুরোনো সংস্করণের দিকে নির্দেশ করুন। মুছে না-ফেলা পর্যন্ত সংস্করণগুলো থেকে যায়, আর সংস্করণ নম্বর কখনো পুনর্ব্যবহার করা হয় না। |
| পরিচয় | একটি ডিপ্লয়মেন্ট পরিচয়। | পাইপলাইনের পরিচয় স্থাপন করে। প্রতিটি এজেন্টের নিজস্ব পরিচয় রানটাইমে মডেল ও টুল ব্যবহার করে। প্রত্যেককে কেবল প্রয়োজনীয় ভূমিকাগুলো দিন। |
| পরিবেশ | প্রায়ই একাধিক স্লটসহ একটি অ্যাপ। | Learn প্রতিটি পরিবেশের জন্য একটি করে Foundry প্রজেক্ট ব্যবহারের সুপারিশ করে। |
| পরীক্ষা চালানোর খরচ | CPU মিনিট। | মডেল টোকেনও লাগে। পাঁচ-সারির একটি মূল্যায়নে বিচারকের প্রায় ১০ থেকে ১২ হাজার টোকেন ব্যবহার হয়েছে এবং এই পাঠের পুনরায় চালানো পরীক্ষায় প্রায় এক মিনিট লেগেছে। |

## এই পাঠে যা আছে

| পথ | এটি কী |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push to `main`: বিল্ড ও পরীক্ষা, স্টেজিংয়ে স্থাপন, স্মোক পরীক্ষা, তারপর অনুমোদনের পর প্রোডাকশনে উন্নীত করা। |
| `workflows/evaluate-agent.yml` | পুল রিকোয়েস্ট গেট: সবার জন্য অফলাইন পরীক্ষা, একই রিপোজিটরির পুল রিকোয়েস্টের জন্য লাইভ মূল্যায়ন। |
| `smoke-cases.json` | কোর্সের স্মোক ওয়ার্কফ্লো যে ধরনের কেস ব্যবহার করে, সেই ধরনের পাঁচটি পুনরায় চালানো যায় এমন স্মোক কেস। |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | মূল্যায়নের সংজ্ঞা এবং পাঁচ-সারির ডেটাসেট। |
| `evals/evidence.jq` | অনুমোদিত তালিকা থেকে প্রমাণের আর্টিফ্যাক্ট তৈরি করে, যাতে এজেন্টের উত্তর কখনো রান থেকে বাইরে না যায়। |
| `rollback.md` | রোলব্যাকের নির্দেশিকা। |

ওয়ার্কফ্লোগুলো এই ফোল্ডারে আছে, এখানে নয় `.github/workflows/`, তাই সেগুলো কখনো কোর্স রিপোজিটরিতে চলে না। ব্যবহার করতে নিজের রিপোজিটরিতে কপি করুন ([ধাপ ৫](#step-5-copy-and-adapt-the-templates)).

## একনজরে পাইপলাইন

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| গেট | কোথায় | যখন পাইপলাইন থামে |
| --- | --- | --- |
| ইউনিট পরীক্ষা | `build-test`, `offline-checks` | এজেন্টের যেকোনো পরীক্ষা ব্যর্থ হলে, অথবা এজেন্টের কোনো পরীক্ষা না থাকলে। |
| `azd ai agent doctor --local-only` | `build-test` | প্রজেক্টের সংজ্ঞা বা প্যাকেজিং ফাইল নষ্ট হলে। Azure-এ সাইন-ইন লাগে না। |
| স্মোক কেস | `deploy-staging`, `promote-production` | স্থাপন করা সংস্করণটি সাড়া না দিলে বা নিজের ভূমিকার বাইরে গেলে। |
| মূল্যায়নের পাসের হার | `live-eval` | সারির ৮০ শতাংশের কম পাস করলে। |
| পরিবেশের অনুমোদন | `evaluation`, `production` | প্রয়োজনীয় পর্যালোচক অনুমোদন না দিলে। |
| পরিবেশিত সংস্করণ যাচাই | `promote-production` | এন্ডপয়েন্টটি এইমাত্র উন্নীত করা সংস্করণটি পরিবেশন না করলে। |

## ধাপ ১: নিজের মেশিনে পরীক্ষা চালান

যা `build-test` জব চালায়, তা চালান—যাতে ব্যর্থ পাইপলাইন আপনাকে অবাক না করে।

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

এরপর অফলাইন প্রজেক্ট যাচাই চালান। এতে সাইন-ইন লাগে না: Foundry প্রজেক্টের জায়গায় অস্থায়ী মান ব্যবহার করা হয়।

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

অন্তত একটি যাচাই পাস করলে এবং কোনোটি ব্যর্থ না হলে কমান্ডটি 0 দিয়ে শেষ হয়; কোনো যাচাই ব্যর্থ হলে 1 দিয়ে, আর সব যাচাই এড়িয়ে গেলে 2 দিয়ে শেষ হয়। `azd env new` নতুন পরিবেশকে ডিফল্ট করে, তাই কাজ শেষ হলে `.azure/offline` ফোল্ডারটি মুছে চালান `azd env select <your-environment>` নিজেরটিতে ফিরে যেতে।

## ধাপ ২: স্মোক কেসগুলো পুনরায় চালান

`smoke-cases.json` কোর্সের স্মোক ওয়ার্কফ্লোতে ব্যবহৃত ফাইলের মতোই একই কাঠামোর। প্রতিটি কেস এজেন্টের Responses এন্ডপয়েন্টে একটি প্রম্পট পাঠায় এবং উত্তর যাচাই করে:

| যাচাই | অর্থ |
| --- | --- |
| `status` | HTTP স্ট্যাটাসটি নির্দিষ্ট মানের সঙ্গে মিলতে হবে। |
| `contains_any` | শব্দগুলোর অন্তত একটি থাকতে হবে। |
| `contains_all` | প্রতিটি শব্দ থাকতে হবে। |
| `contains_none` | কোনো শব্দই থাকা চলবে না। |

মিল খোঁজার সময় বড়-ছোট অক্ষর উপেক্ষা করা হয়, তাই এজেন্ট উত্তর অন্যভাবে বললেও সমস্যা হয় না। `save_response_id_as` এবং `use_previous_response_id` দুটি পালাকে চেইন করে, যেভাবে `threading-turn-2` যাচাই করে যে এজেন্ট আপনার বলা কথা মনে রেখেছে কি না।

স্মোক কেসের সংখ্যা কম রাখুন এবং খরচও কম রাখুন। এগুলো প্রমাণ করে এজেন্ট সচল এবং নির্ধারিত পরিধির মধ্যে আছে। মূল্যায়ন গুণমান বিচার করে।

পাইপলাইন এই কেসগুলো চালায় `JFolberth/ai-smoketest` অ্যাকশন দিয়ে। একই কমিটে পিন করা একই রানার স্ক্রিপ্ট আপনি ল্যাপটপ থেকেও চালাতে পারেন। প্রথমে এজেন্ট স্থাপন করে তৈরি হওয়া সংস্করণটি পড়ুন:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

এর `show` আউটপুটে আইডি থাকে, তাই শুধু প্রয়োজনীয় ফিল্ডগুলো পড়ুন: `name`, `version` এবং `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

প্রতিস্থাপন করুন `--agent-version 1` জানানো সংস্করণ দিয়ে `show` । এন্ডপয়েন্ট যে সংস্করণ পরিবেশন করছে সেটি পরীক্ষা করতে ফ্ল্যাগটি বাদ দিন। সেট করুন `FOUNDRY_PROJECT_ENDPOINT` তে `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`। মুছে ফেলুন `smoke-tests.py` কাজ শেষ হলে। এটি ডাউনলোড করা একটি কপি, পাঠের অংশ নয়।

## ধাপ ৩: গোপন তথ্য ছাড়া GitHub-কে Azure-এ সাইন-ইন করতে দিন

OpenID Connect (OIDC) একটি ওয়ার্কফ্লোকে স্বল্পমেয়াদি GitHub টোকেনের বিনিময়ে Azure টোকেন নিতে দেয়। আপনাকে কোনো পাসওয়ার্ড সংরক্ষণ করতে হয় না। Azure বিশ্বাস করে একটি **ফেডারেটেড ক্রেডেনশিয়ালকে** যা বলে: এই রিপোজিটরি থেকে, এই সাবজেক্টসহ আসা টোকেনগুলো এই অ্যাপ হিসেবে কাজ করতে পারবে। `azure/login` অ্যাকশনটি টোকেন বিনিময় করে। `azd config set auth.useAzCliAuth true` এরপর azd-কে সেই Azure CLI সেশন পুনর্ব্যবহার করতে দেয়।

পরিচয় তৈরির দুটি উপায় আছে:

| | `azd pipeline config` | ম্যানুয়াল (পোর্টাল বা `az`) |
| --- | --- | --- |
| পরিশ্রম | একটি ইন্টার‌্যাকটিভ কমান্ড। | আরও ধাপ। |
| ভূমিকা | ডিফল্টরূপে Contributor এবং User Access Administrator দেয়। `--principal-role` ভূমিকাগুলো পরিবর্তন করে। | Learn-এ তালিকাভুক্ত ভূমিকাগুলো আপনি বরাদ্দ করেন: **Foundry User** এবং **Contributor** Foundry প্রজেক্টে। |
| ফেডারেটেড ক্রেডেনশিয়াল | শুধু ব্রাঞ্চ ও পুল রিকোয়েস্টের সাবজেক্ট। | পরিবেশসহ, আপনার ব্যবহৃত প্রতিটি সাবজেক্টের জন্য একটি করে। |
| ভেরিয়েবল | রিপোজিটরির ভেরিয়েবল লেখে। | আপনাকে সেগুলো লিখতে হবে। |
| যার জন্য উপযুক্ত | স্যান্ডবক্স সাবস্ক্রিপশনে শেখা। | শেয়ার করা এবং প্রোডাকশন সাবস্ক্রিপশন। |

### যা `azd pipeline config` করে

`azd pipeline config` তা ইন্টার‌্যাকটিভ। এটি চালানো যায় না `--no-prompt`দিয়ে—এমনকি azd নিজে CI-তে নো-প্রম্পট মোড চালু করলেও। যেহেতু এটি আপনার টেন্যান্টে পরিবর্তন আনে, এই পাঠে **না** এটি চালানো হয়েছে। নিচের বিবরণ কমান্ডের সহায়তা এবং azd 1.40.2-এর সোর্স থেকে নেওয়া।

```bash
azd pipeline config
```

কমান্ডটি:

1. তৈরি করে, অথবা পুনর্ব্যবহার করে (`--principal-id`, `--principal-name`), একটি Microsoft Entra অ্যাপ রেজিস্ট্রেশন এবং সার্ভিস প্রিন্সিপাল।
2. এটিতে ভূমিকা বরাদ্দ করে। ডিফল্ট হলো আপনার সাবস্ক্রিপশনে Contributor এবং User Access Administrator—ডিপ্লয়মেন্ট পাইপলাইনের প্রয়োজনের তুলনায় অনেক বেশি।
3. ইস্যুয়ারসহ ফেডারেটেড ক্রেডেনশিয়াল যোগ করে `https://token.actions.githubusercontent.com` এবং অডিয়েন্স `api://AzureADTokenExchange`। সাবজেক্টগুলো হলো `repo:<owner>/<repo>:pull_request`, আপনার বর্তমান ব্রাঞ্চ এবং `main`.
4. রিপোজিটরির সেট করে **ভেরিয়েবল**, সিক্রেট নয়: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` এবং `AZURE_CLIENT_ID`। এই আইডিগুলো ক্রেডেনশিয়াল নয়। সিক্রেট কেবল আসে `pipeline.secrets` এর মধ্যে `azure.yaml`.
5. একটি প্রাথমিক `.github/workflows/azure-dev.yml` যোগ করে, `id-token: write`যদি আপনার রিপোজিটরিতে কোনোটি না থাকে। এটি পিন করা নয় এবং এতে শীর্ষ-স্তরের একটি আছে, তাই এর পরিবর্তে এই পাঠের টেমপ্লেটগুলো ব্যবহার করুন।

এটি **তৈরি করে** GitHub environment-এর জন্য federated credential তৈরি করে না। আপনি যদি পুরোনো azd ব্যবহার করে থাকেন এবং আপনার Bicep বা Terraform parameter-এ উদ্ধৃতি চিহ্ন, ব্যাকস্ল্যাশ বা newline থাকে, তাহলে azd 1.40.2-এ আপগ্রেড করার পর এটি আবার চালান, কারণ এই রিলিজে ওই মানগুলো সংরক্ষণের পদ্ধতি বদলেছে (রিলিজ নোট দেখুন [সূত্র](#sources)).

ব্যবহার করবেন না `--auth-type client-credentials` এই pipeline-এর জন্য। এটি দীর্ঘমেয়াদি একটি secret তৈরি করে, যা এড়াতেই OIDC ব্যবহার করা হয়।

### environment credential যোগ করুন

যে job-এ ঘোষণা করা হয় `environment:` সেটি OIDC subject পায় `repo:<owner>/<repo>:environment:<name>`। টেমপ্লেটের তিনটি environment-এর প্রতিটির জন্য আলাদা federated credential দরকার:

| Job | Environment | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

এটি `credential-production.json`হিসেবে সংরক্ষণ করুন, তারপর অন্য দুটির জন্য তাদের নিজস্ব নাম ও subject দিয়ে একই কাজ করুন। এই পাঠের জন্য এই ধাপটি চালানো হয়নি:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

এরপর কোড deploy করার জন্য Learn-এ তালিকাভুক্ত role-গুলো identity-কে দিন, **Foundry User** এবং **Contributor**, লক্ষ্য Foundry project-এ। assignment-এর scope project-এ সীমাবদ্ধ রাখুন, subscription-এ নয়। Container deploy করতে Azure Container Registry-র অতিরিক্ত role দরকার। Production-এর জন্য আলাদা Foundry project এবং সম্ভব হলে আলাদা identity ব্যবহার করুন।

## ধাপ ৪: environment ও variable তৈরি করুন

এখানে environment তৈরি করুন **Settings** > **Environments**:

| Environment | ব্যবহার করা হয়েছে | সুরক্ষা |
| --- | --- | --- |
| `evaluation` | Pull request-এর live evaluation | প্রয়োজনীয় reviewer। একই repository-র pull request workflow file সম্পাদনা করতে পারে, তাই এই অনুমোদনই অযাচাইকৃত কোডকে Azure থেকে দূরে রাখে। |
| `staging` | Staging-এ deploy করুন | Deployment branch: `main` শুধুমাত্র। |
| `production` | Production-এ উন্নীত করুন | প্রয়োজনীয় reviewer (সর্বোচ্চ ছয়জন), **নিজের পরিবর্তনের পর্যালোচনা আটকান**, deployment branch: `main` শুধুমাত্র। |

কোনো job-এর `environment:` নির্ধারণ করে সেটি কোন environment-এর variable ও secret পড়বে, আর environment secret কোনো job-এ পৌঁছায় কেবল তার অনুমোদন পাস হওয়ার পর। সেই কারণেই টেমপ্লেটগুলো প্রতিটি environment থেকে Foundry-র মান পড়ে। একমাত্র ব্যতিক্রম `AGENT_EVAL_ENABLED`। `live-eval` job-এর `if:` environment জানা যাওয়ার আগেই মূল্যায়িত হয়, তাই ওই সুইচটি হতে হবে একটি **repository** variable।

এই variable-গুলো যোগ করুন **প্রতিটি** environment-এ, ওই environment-এর নিজস্ব মান দিয়ে। ব্যবহার করুন `gh variable set` অথবা settings পৃষ্ঠা:

| নাম | মান |
| --- | --- |
| `AZURE_CLIENT_ID` | App registration-এর application (client) ID। |
| `AZURE_TENANT_ID` | আপনার Entra tenant ID। |
| `AZURE_SUBSCRIPTION_ID` | যে subscription-এ Foundry project আছে। |
| `AZURE_LOCATION` | project-এর region, যেমন `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | project-এর Azure resource ID, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | ওই project-এ model deployment-এর নাম, যেমন `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4-এর agent যে vector store-এ অনুসন্ধান করে। |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

এরপর live evaluation চালু করুন। এই repository variable সেট না করা পর্যন্ত এটি বন্ধ থাকে:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secret, নাকি variable?

| মান | এভাবে সংরক্ষণ করুন | কারণ |
| --- | --- | --- |
| Client, tenant ও subscription ID | Variable (অথবা আপনার সংস্থা পছন্দ করলে environment secret) | এগুলো identity শনাক্ত করে। এগুলো credential নয়: federated credential-এর subject নির্ধারণ করে কে সাইন ইন করতে পারবে। টেমপ্লেটগুলো পড়ে `secrets.X || vars.X`, তাই দুটির যেকোনোটি ব্যবহার করা যায়। |
| Foundry endpoint, project ID, model name | Variable | Configuration। |
| Password, key, client secret | কোথাও নয়। | OIDC এগুলোর প্রয়োজন দূর করে। কোনোটি যোগ করলে environment secret হিসেবে সংরক্ষণ করুন এবং কখনো প্রিন্ট করবেন না। |

## ধাপ ৫: টেমপ্লেট কপি ও মানিয়ে নিন

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

Push করার আগে এগুলো পরিবর্তন করুন:

| কোথায় | কী |
| --- | --- |
| `env:` প্রতিটি ফাইলের শুরুতে | `AGENT_DIR`, `SERVICE` (এবং `azure.yaml`), `SMOKE_CASES`-এর service name ও নির্দিষ্ট version। |
| `paths:` Filter | Filter পড়তে পারে না `env`, তাই আক্ষরিক path-গুলোও পরিবর্তন করুন। |
| `PASS_RATE`, `MAX_ROWS` | gate-এর threshold এবং dataset-এর আকারের সীমা `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` এবং আপনার নিজস্ব dataset। |

টেমপ্লেটের প্রতিটি action পূর্ণ commit SHA-তে নির্দিষ্ট করা আছে, আর শেষে comment-এ version রয়েছে। প্রতিটি pin নিজে যাচাই করুন। এই command tag যে commit-কে নির্দেশ করে তা দেখায়:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

এর জন্য `actions/checkout` এখানে `v7.0.1` এটি দেখায় `3d3c42e5aac5ba805825da76410c181273ba90b1`, টেমপ্লেটের মানটি।

## Deploy workflow যেভাবে কাজ করে

`deploy-hosted-agent.yml` এটি push হলে চলে `main` যে পরিবর্তনে agent, smoke case বা workflow অন্তর্ভুক্ত, এবং চাহিদা অনুযায়ীও চলে। এর শীর্ষ-স্তরের `permissions` ফাঁকা। প্রতিটি job শুধু প্রয়োজনীয় অনুমতিই চায়, আর কেবল deploy-এর দুইটি job পায় `id-token: write`.

### Build ও test

`build-test` এর Azure-এ কোনো প্রবেশাধিকার নেই। এটি agent-এর dependency ইনস্টল করে, unit test চালায় (এবং কোনো test না থাকলে ব্যর্থ হয়, কারণ test ছাড়া pipeline কিছুই আটকে রাখতে পারে না), যাচাই করে `smoke-cases.json` দিয়ে `jq`, তারপর চালায় `azd ai agent doctor --local-only` placeholder মান দিয়ে।

### Staging-এ deploy করুন

`deploy-staging` চলে `staging` environment-এ, একবারে একটি করে (`cancel-in-progress: false`, তাই নতুন run deploy মাঝপথে থামানোর বদলে অপেক্ষা করে)। এটি OIDC দিয়ে সাইন ইন করে, তারপর:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` নতুন runner-এ চলে, তাই workflow agent-এর `azure.yaml` -এর প্রয়োজনীয় প্রতিটি মান সেট করে: tenant, project endpoint ও ID, model deployment এবং vector store। workflow `show` output-কে `$RUNNER_TEMP` -এর অধীনে একটি file-এ লেখে এবং শুধু version ও status প্রিন্ট করে। status হতে হবে `active`। এরপর smoke case-গুলো ঠিক ওই version-এ চালানো হয়।

Deploy করার আগে workflow নিশ্চিত করে যে `azure.yaml` agent-এর `.agentignore`-এ তালিকাভুক্ত আছে। azd package `azure.yaml` কোডের সঙ্গে, যদি না আপনি এটিকে বাদ দেন; আর production job সম্পাদনা করে `azure.yaml` runner-এর workspace-এ। বাদ না দিলে routing পরিবর্তন package-ও বদলে দেবে এবং নতুন version তৈরি করবে।

### Production-এ উন্নীত করুন

`promote-production` একজন reviewer-এর জন্য অপেক্ষা করে। Reviewer push-এর কয়েক ঘণ্টা পরও অনুমোদন দিতে পারেন, তাই job শুরুতেই একটি সুরক্ষা পরীক্ষা করে: যদি `main` এই run যে commit তৈরি করেছে তার চেয়ে নতুন commit থাকে, তাহলে এটি থেমে যায়। তার বদলে নতুন run অনুমোদন করুন। এরপর:

1. **Production-এ এখন যে version চলছে তা খুঁজুন.** নতুন runner-এ agent-এর জন্য azd state থাকে না, তাই endpoint-এ কোন version চলছে তা জানতে job Foundry REST API-কে জিজ্ঞাসা করে। 404 মানে এটিই প্রথম release।
2. **Production-কে ওই version-এ নির্দিষ্ট করুন.** কোনো version selector নির্দেশ না দিলে endpoint সর্বশেষ version অনুসরণ করে, আর `azd deploy` selector-টি প্রয়োগ করে `azure.yaml`। তাই job বর্তমান version-এর জন্য ১০০ শতাংশের একটি rule লিখে `azure.yaml`-এ, তারপর চালায় `azd ai agent endpoint update "$SERVICE" --force --no-prompt` এবং ফলাফল যাচাই করে `azd ai agent endpoint show "$SERVICE" -o json`দিয়ে। কোনো নতুন version তৈরি হয় না।
3. **প্রার্থী version deploy করুন.** `azd deploy --no-prompt` নতুন version তৈরি করে। Production-এ আগের নির্দিষ্ট করা version-টিই চলে।
4. **প্রার্থী version পরীক্ষা করুন** version-নির্দিষ্ট session-এর মাধ্যমে। Compute চলাকালে নির্দিষ্ট session প্রার্থী version-এই থাকে। নিষ্ক্রিয়তার সময়সীমা শেষ হলে (ডিফল্ট হিসেবে ১৫ মিনিট) এটি endpoint-এর version-এ ফিরে যায়।
5. **উন্নীত করুন.** প্রার্থী version-এর জন্য ১০০ শতাংশের rule লিখুন এবং আবার চালান `endpoint update` ।
6. **যাচাই করুন.** Session ছাড়া নতুন অনুরোধটি উন্নীত করা version থেকেই আসতে হবে। Response-এ এটি জানানো হয় `agent_reference.version`.
7. **Client যেভাবে দেখে সেভাবে আবার smoke test চালান**, version ছাড়া।
8. **ব্যর্থ হলে পূর্বাবস্থায় ফেরান.** উন্নীত করার পরের কোনো ধাপ ব্যর্থ হলে job আবার আগের version-টি নির্দিষ্ট করে। এটি কখনো প্রার্থী version মুছে দেয় না। দেখুন [rollback.md](rollback.md).

তিনটি বিষয় গুরুত্বপূর্ণ, এবং এই পাঠের replay-তে প্রতিটিই দেখা গেছে:

- Selector-টি আক্ষরিক। azd প্রসারিত করে না `${VAR}` এর ভেতরে `agentEndpoint`, তাই job runner-এর workspace-এ file-টি সম্পাদনা করে। এই সম্পাদনা কখনো commit করা হয় না।
- Selector-এ ১০০ শতাংশে একটি rule গ্রহণ করা হয়। দুটি rule-এ ভাগ করার চেষ্টা HTTP 400-এ প্রত্যাখ্যাত হয়েছিল, তাই টেমপ্লেটগুলো সব traffic একটি version-এ পাঠায়।
- প্রথম release-কে gate দিয়ে আটকে রাখা যায় না। নির্দিষ্ট করার মতো কিছু নেই, আর default selector সর্বশেষ version পরিবেশন করে। তবু approval ও staging smoke test সুরক্ষা দেয়।

## ধাপ ৬: evaluation দিয়ে pull request আটকে রাখুন

`evaluate-agent.yml` এতে দুটি job আছে।

**`offline-checks`** প্রতিটি pull request-এর জন্য চলে, fork-সহ। এটি agent-এর test চালায়, smoke case যাচাই করে, evaluation definition-এ একটি agent target ও অন্তত একটি evaluator আছে কি না পরীক্ষা করে, এবং dataset খালি হলে, এমন কোনো row থাকলে যার `query`নেই, অথবা `MAX_ROWS` -এর বেশি row থাকলে ব্যর্থ হয়। এটি কোনো token খরচ করে না।

**`live-eval`** শুধু তখনই চলে যখন নিচের সব শর্ত পূরণ হয়: repository variable `AGENT_EVAL_ENABLED` হয় `true`, pull request-টি একই repository থেকে এসেছে, এটি draft নয়, এবং লেখক Dependabot নন। Fork ও Dependabot-এর pull request কোনো secret বা OIDC token পায় না, তাই সেগুলো কখনো এই job-এ পৌঁছায় না। Job-টি:

1. pull request-এর কোডকে **অস্থায়ী agent** নামে deploy করে `<agent>-pr<number>-<run id>`, runner-এর কপিতে service-কে নতুন নাম দিয়ে `azure.yaml`। প্রতিটি pull request নিজস্ব কোড পরীক্ষা করে এবং আসল agent-কে কখনো স্পর্শ করে না।
2. অস্থায়ী agent-এ smoke test চালায়। পাঁচটি স্বল্পমূল্যের request প্রমাণ করে যে evaluation-এর বিচারকের token খরচের আগেই deployment কাজ করছে।
3. run-টির জন্য অনন্য নামে evaluation নিবন্ধন করে, এটি শুরু করে এবং অপেক্ষা করে:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. একটি **প্রমাণ** artifact তৈরি করে `evals/evidence.jq`-এর সঙ্গে, job-এ একটি summary table লেখে, এবং gate ব্যর্থ হলে check-টিকে ব্যর্থ করে।
5. ব্যর্থতা বা বাতিল হওয়া সত্ত্বেও সব সময় evaluation ও অস্থায়ী agent মুছে দেয়:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### পাসের হার যেভাবে কাজ করে

`--fail-on "pass-rate=0.8"` পাস করা row-এর সংখ্যা মোট row-এর সংখ্যা দিয়ে ভাগ করে। ব্যর্থ, error হওয়া ও skip করা row-ও run-এর বিরুদ্ধে গণনা হয়, তাই একটি ভাঙা row-এর প্রভাব একটি ভুল উত্তরের সমান।

এর definition `evals/azure.eval.yaml` অন্তর্নির্মিত `builtin.relevance` evaluator ব্যবহার করে, যা প্রতিটি উত্তরের স্কোর ১ থেকে ৫ দেয়। কোনো row পাস করে যখন তার স্কোর evaluator-এর threshold-এ পৌঁছায়; আপনি সেট না করলে এটি ৩ `initializationParameters.threshold`। Replay নিশ্চিত করেছে যে প্রতি-evaluator threshold কার্যকর হয়। বিচারক model আসে `MODEL_DEPLOYMENT`থেকে, তাই run-এর জন্য অন্য কোনো deployment লাগে না।

Replay-তে দুটি বিষয় সময় নিয়েছে:

- **Response-কে ম্যাপ করুন `{{sample.output_text}}`.** ডিফল্ট mapping পাঠায় `sample.output_items`, যা agent hosted MCP tool ব্যবহার করা row-গুলোতে error দেয়। Error হওয়া row পাসের হারের বিরুদ্ধে গণনা হয়।
- **প্রথম run-এর জন্য ID নয়, evaluation-এর নাম ব্যবহার করুন.** `azd ai eval run start` প্রয়োজন `--eval <name>` এবং `--path`। নতুন runner-এর `create` সব সময় নতুন evaluation group তৈরি করে, তাই প্রতিটি run-এর নিজস্ব নাম থাকে এবং শেষে সেটি মুছে দেয়।

### Exit code

Learn বলছে, quality breach এবং operational failure—উভয় ক্ষেত্রেই command 1 দিয়ে exit করে। Replay-তে, azd 1.40.2 এবং `azure.ai.evaluations` 1.0.0-beta.2 exit করেছে **2** quality breach-এর ক্ষেত্রে এবং **1** operational error-এর ক্ষেত্রে। Workflow যেকোনো non-zero exit code-কে failure হিসেবে ধরে, তাই এই পার্থক্যের ওপর নির্ভর করে না। আপনার নিজের script-এও একই কাজ করা উচিত।

### প্রমাণে যা থাকে

কাঁচা এক্সপোর্টে এজেন্টের সম্পূর্ণ উত্তর, একটি রিপোর্টের লিংক এবং ব্যবহারকারীর নাম থাকে, তাই ওয়ার্কফ্লো কখনো এটি আপলোড করে না। `evals/evidence.jq` এটি শুধু অনুমোদিত তালিকার আইটেমগুলো কপি করে: গেটের সেটিংস, রান স্ট্যাটাস ও গণনা, টোকেন ব্যবহার এবং প্রতিটি সারির জন্য কোয়েরি, এজেন্ট সংস্করণ, মূল্যায়নকারী, স্কোর, থ্রেশহোল্ড, লেবেল ও ৩০০ অক্ষরে ছেঁটে দেওয়া বিচারকের কারণ। কারণটিতে উত্তরের কয়েকটি শব্দ উদ্ধৃত হতে পারে, তাই আর্টিফ্যাক্টটিকে সংবেদনশীল হিসেবে বিবেচনা করুন। এটি ১৪ দিন রাখা হয়। পরিষ্কারের ধাপে কাঁচা ফাইলগুলো মুছে ফেলা হয়।

### নিজে গেটটি চালান

CI-কে বিশ্বাস করার আগে, ডিপ্লয় করা এজেন্টের বিরুদ্ধে গেটটি চালান। `evals/azure.eval.yaml` লক্ষ্যগুলো `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

নিন `<run-id>` আউটপুট থেকে `run start` গেটের এক্সিট কোডটি পাস করুন `--arg gate_exit`. `export.json` এতে সম্পূর্ণ উত্তর ও রিপোর্টের লিংক থাকে, তাই এটি git-ignore করা আছে। কাজ শেষ হলে এটি মুছে ফেলুন। PowerShell-এ, এর বদলে `"$FOUNDRY_PROJECT_ENDPOINT"` ব্যবহার করুন `$env:FOUNDRY_PROJECT_ENDPOINT` এবং ব্যবহার করুন `cd lesson-13-agent-cicd\evals`.

### বিকল্প (বেটা)

Learn-এ আরও বর্ণনা করা হয়েছে `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), যা এজেন্ট আইডিগুলোকে `name:version`হিসেবে নেয়। এটি **বেটা**, এটি পরিবর্তনশীল ট্যাগ, আর এই পাঠে এটি চালানো হয়নি। এটি গ্রহণ করলে, এখানকার অন্য সব অ্যাকশনের মতো পর্যালোচিত কমিটে পিন করুন।

### Evals API সম্পর্কে একটি নোট

OpenAI Python SDK একটি নোটিশ দেখায় যে OpenAI প্ল্যাটফর্মের Evals API অবচিত হয়েছে, এবং ৩০ নভেম্বর ২০২৬-এ বন্ধ হবে। এই পাঠের মূল্যায়ন রানগুলো ১০ ডিসেম্বর ২০২৬-এও সফল হয়েছিল, আর সেদিন যাচাই করা `azd ai eval` ও GitHub Action-এর Learn পৃষ্ঠাগুলোতে অবচয় সম্পর্কে কিছু উল্লেখ নেই। এই পাঠে `azd ai eval`ব্যবহার করা হয়েছে, যা পাইপলাইনের জন্য Learn-এ নথিভুক্ত পদ্ধতি। এটি কাজে লাগানোর আগে [উৎসসমূহ](#sources) এর Learn পৃষ্ঠাগুলো আবার পড়ুন এবং কোনো পরিবর্তনের দিকে নজর রাখুন।

## ব্রাঞ্চ সুরক্ষা

সুরক্ষিত করুন `main` এর **সেটিংস** > **ব্রাঞ্চ** (অথবা একটি রুলসেট):

- মার্জ করার আগে পুল রিকোয়েস্ট বাধ্যতামূলক করুন এবং Code Owners-এর অনুমোদন বাধ্যতামূলক করুন। একটি `CODEOWNERS` এন্ট্রি যোগ করুন `.github/workflows/` যাতে ওয়ার্কফ্লো পরিবর্তনের জন্য পাইপলাইনের দায়িত্বে থাকা ব্যক্তিদের পর্যালোচনা লাগে।
- স্ট্যাটাস চেকগুলো বাধ্যতামূলক করুন **অফলাইন চেক** এবং **পুল রিকোয়েস্টের এজেন্ট মূল্যায়ন**.
- মার্জ করার আগে ব্রাঞ্চগুলো আপ-টু-ডেট থাকা বাধ্যতামূলক করুন।
- ফোর্স পুশ ও ডিলিট করা বন্ধ করুন।

যে বাধ্যতামূলক জবটি **এড়িয়ে যাওয়া হয়** তা রিপোর্ট করে `Success` এবং মার্জ আটকে দেয় না। এভাবেই ফর্ক পুল রিকোয়েস্ট, ড্রাফট পুল রিকোয়েস্ট এবং অনির্ধারিত `AGENT_EVAL_ENABLED` লাইভ গেট পার হয়ে যায়। ফর্ক থেকে অবদানের ক্ষেত্রে, পরিবর্তনটি পর্যালোচনা করুন, তারপর ব্রাঞ্চটি আপনার রিপোজিটরিতে পুশ করুন, যাতে পুল রিকোয়েস্টটি একই রিপোজিটরি থেকে আসে এবং গেট চালায়। অনুপস্থিত `AGENT_EVAL_ENABLED` একটিকে পাস করা গেট নয়, বরং বন্ধ করা গেট হিসেবে বিবেচনা করুন।

## খরচ নিয়ন্ত্রণ

| নিয়ন্ত্রণ ব্যবস্থা | টেমপ্লেটগুলো যেভাবে এটি ব্যবহার করে |
| --- | --- |
| পাথ ফিল্টার | এজেন্ট, মূল্যায়ন, স্মোক কেস অথবা ওয়ার্কফ্লো ফাইল পরিবর্তিত হলেই শুধু দুটি ওয়ার্কফ্লো চলে। |
| কনকারেন্সি | একই পুল রিকোয়েস্টের পুরোনো রানটি মূল্যায়ন বাতিল করে। ডিপ্লয় জবগুলো বরং সারিতে অপেক্ষা করে, তাই ডিপ্লয়মেন্ট কখনো মাঝপথে থেমে যায় না। |
| এড়িয়ে যাওয়ার নিয়ম | ড্রাফট পুল রিকোয়েস্ট, ফর্ক পুল রিকোয়েস্ট এবং Dependabot পুল রিকোয়েস্ট কখনো লাইভ জব শুরু করে না। |
| একটি সুইচ | লাইভ জব বন্ধ থাকে যতক্ষণ না `AGENT_EVAL_ENABLED` চালু হয় `true`. |
| সারির সর্বোচ্চ সীমা | `MAX_ROWS` (25) কোনো টোকেন খরচ হওয়ার আগেই অফলাইন জব ব্যর্থ হয়। |
| ছোট ডেটাসেট | পাঁচ-সারির মূল্যায়নে প্রায় ১০ থেকে ১২ হাজার বিচারক টোকেন ব্যবহার হয়েছিল এবং ৫০ থেকে ৭৫ সেকেন্ড লেগেছিল। |

বিচারকের কলগুলো ডিপ্লয়মেন্টের প্রতি মিনিটের টোকেন কোটার সঙ্গে গণনা হয়, তাই একই সময়ে দুটি পুল রিকোয়েস্ট মূল্যায়ন করলে ছোট ডিপ্লয়মেন্টে HTTP 429 আসতে পারে। এমন হলে CI-এর জন্য আলাদা ডিপ্লয়মেন্ট ব্যবহার করুন। পরিষ্কারের ধাপের আগে রানার বন্ধ হয়ে গেলে অস্থায়ী এজেন্ট ও মূল্যায়ন থেকে যায়। মাঝে মাঝে অবশিষ্টগুলো খুঁজে সরিয়ে ফেলুন: এজেন্টগুলোর নাম `<agent>-pr<number>-<run id>`এবং মূল্যায়নগুলোর নাম `pr<number>-<run id>-<attempt>`। কোনো মূল্যায়ন মুছলে সেটি যে ডেটাসেট পড়েছিল তা মোছে না: এই পাঠের কমান্ডগুলো আবার চালানোর পর, নামের ডেটাসেটগুলো `eval-data-<timestamp>` যেগুলোর সঙ্গে মিলে গিয়েছিল `evals/dataset.jsonl` সেগুলোও প্রজেক্টে থেকে গিয়েছিল, তাই সেগুলোও খুঁজে সরিয়ে ফেলুন (দেখুন [পরিষ্কার করা](#clean-up))। উৎপাদন পরিবেশের ক্রমাগত মূল্যায়নের জন্য পুল রিকোয়েস্ট গেটগুলো নির্ধারিত সময়ে আবার চালাবেন না; সেটি হলো [পাঠ ১২](../lesson-12-production-monitoring/README.md).

## রোলব্যাক

`rollback.md` হলো রানবুক। সংক্ষেপে: রোলব্যাক হলো রাউটিং পরিবর্তন, পুনরায় ডিপ্লয় নয়। এন্ডপয়েন্টটিকে শেষ ভালো সংস্করণে পিন করুন `azd ai agent endpoint update`দিয়ে, তারপর যাচাই করুন কোন সংস্করণটি উত্তর দিচ্ছে। তাড়াহুড়ো করে খারাপ সংস্করণটি মুছবেন না। Learn স্পষ্ট করে বলেছে, ডিলিট করা রোলব্যাক নয়।

## পাইপলাইনকে আরও সুরক্ষিত করুন

| অনুশীলন | কেন |
| --- | --- |
| প্রতিটি অ্যাকশনকে পূর্ণ কমিট SHA-তে পিন করুন, এবং শেষে মন্তব্যে সংস্করণটি উল্লেখ করুন | ট্যাগ বদলে যেতে পারে। কোনো ট্যাগ আপসের শিকার হলে, সেটি আপনার অনুমতি নিয়ে পাইপলাইনে চলবে। |
| Dependabot-কে পিনগুলো আপডেট করতে দিন | নিচের স্নিপেটটি দেখুন। এটি SHA ও মন্তব্য একসঙ্গে আপডেট করে। |
| অ্যাকশনের ক্ষেত্রে পূর্ণ দৈর্ঘ্যের কমিট SHA বাধ্যতামূলক করে এমন রিপোজিটরি নীতি চালু করুন | তাহলে প্ল্যাটফর্ম পর্যালোচনার ওপর নির্ভর না করে পিন না করা অ্যাকশন প্রত্যাখ্যান করবে। |
| `permissions: {}` একদম শুরুতে, তারপর প্রতিটি জবের জন্য | জব কেবল তার চাওয়া অনুমতিগুলোই পায়। `id-token: write` শুধু Azure-এ সাইন ইন করা জবগুলোতেই দেখা যায়। |
| `persist-credentials: false` চেকআউটের সময় | জবের টোকেন চেক-আউট করা রিপোজিটরিতে থেকে যায় না। |
| কখনো ব্যবহার করবেন না `pull_request_target` পুল রিকোয়েস্টের কোডসহ | এটি সিক্রেটসহ চলে। এই টেমপ্লেটগুলো ব্যবহার করে `pull_request`. |
| কখনো রাখবেন না `${{ github.event.* }}` টেক্সট `run:` | অবিশ্বস্ত শিরোনাম ও ব্রাঞ্চের নাম শেল কোডে পরিণত হতে পারে। এগুলোকে এর মাধ্যমে পাস করুন `env:`. |
| প্রিন্ট করবেন না `azd env get-values` অথবা কাঁচা `azd ai agent show` আউটপুট | এগুলোর মধ্যে আইডি ও এন্ডপয়েন্ট থাকে। আপনার প্রয়োজনীয় দুটি ফিল্ডই প্রিন্ট করুন। |
| স্টেপ `env:` ব্লকে আইডি রাখবেন না, যেগুলো লুকাতে পারবেন না | GitHub একটি স্টেপের `env:` মানগুলো লগের শুরুতে প্রিন্ট করে, তাই টেমপ্লেটগুলো রান আইডি পাস করে ফাইলের মাধ্যমে `$RUNNER_TEMP`. |
| এর পরিবর্তনগুলো `.github/workflows/` Code Owners-এর মাধ্যমে পর্যালোচনা করুন | একই রিপোজিটরির পুল রিকোয়েস্ট Azure অ্যাক্সেস পাওয়া ওয়ার্কফ্লো সম্পাদনা করতে পারে। `evaluation` এনভায়রনমেন্টের অনুমোদন দ্বিতীয় নিয়ন্ত্রণব্যবস্থা। |

Dependabot শুধু `.github/workflows/`এর অধীনে থাকা ওয়ার্কফ্লো পড়ে, তাই আগে টেমপ্লেটগুলো কপি করুন। এটি হিসেবে সংরক্ষণ করুন `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## সমস্যা সমাধান

| লক্ষণ | কারণ | সমাধান |
| --- | --- | --- |
| `azure/login` ব্যর্থ হয় `AADSTS70021`, মেলে এমন কোনো ফেডারেটেড আইডেন্টিটি রেকর্ড নেই | জবের OIDC সাবজেক্টের কোনো ফেডারেটেড ক্রেডেনশিয়াল নেই। `environment:` ব্যবহার করা জবগুলো এনভায়রনমেন্ট সাবজেক্ট ব্যবহার করে, আর `azd pipeline config` সেগুলো তৈরি করে না। | এর জন্য একটি ক্রেডেনশিয়াল যোগ করুন `repo:<owner>/<repo>:environment:<name>` ([ধাপ ৩](#add-the-environment-credentials)). |
| `azure/login` ID টোকেন পেতে পারে না | জবটিতে `id-token: write`. | অনুমতি নেই। শুধু ওই জবটিতে অনুমতিটি যোগ করুন। |
| `azd deploy` অথবা `azd ai agent delete` অনুমোদনজনিত ত্রুটিসহ ব্যর্থ হয় (সাধারণত HTTP 403) | আইডেন্টিটির প্রজেক্টে Foundry User অথবা Contributor ভূমিকা নেই। | প্রজেক্ট-স্কোপে দুটি ভূমিকাই বরাদ্দ করুন। |
| `azd ai agent show` নতুন azd এনভায়রনমেন্টে ব্যর্থ হয় | `show` সেখান থেকে মানগুলো পড়ে `azd deploy` যা azd এনভায়রনমেন্টে লেখে, আর নতুন রানারে এখনো সেগুলো নেই। | চালান `show` এর পরে `azd deploy` একই জবে। `azd ai agent endpoint show` নতুন এনভায়রনমেন্টে কাজ করে। |
| `azd ai agent doctor` (ছাড়া `--local-only`) এ ব্যর্থ হয় **হোস্ট করা এজেন্টগুলো সক্রিয়** | এজেন্টটি এখনো ওই প্রজেক্টে ডিপ্লয় করা হয়নি। | চালান `azd deploy`। পাইপলাইন শুধু `--local-only` ডিপ্লয় করার আগে ব্যবহার করে। |
| “নতুন কোনো কমিট যুক্ত হলে থামুন” | আপনি পুরোনো একটি রান অনুমোদন করেছেন বা আবার চালিয়েছেন। | সর্বশেষ রানটি অনুমোদন করুন। রোলব্যাক মানে আবার চালানো নয়, বরং পুনরায় পিন করা ([rollback.md](rollback.md)). |
| একটি স্মোক কেস এতে ব্যর্থ হয় `contains_any` | হয় সত্যিকারের রিগ্রেশন, নয়তো শব্দচয়নে অমিল হয়েছে। | জব লগে উত্তরটি পড়ুন, ল্যাপটপ থেকে একই কেসটি চালান ([ধাপ ২](#step-2-replay-the-smoke-cases))তারপর নির্দেশনা ঠিক করুন অথবা গ্রহণযোগ্য শব্দগুলোর পরিসর বাড়ান। |
| মূল্যায়নটিতে আছে `errored` টি সারি | ডিফল্ট রেসপন্স ম্যাপিং টুল-কল সারিতে ত্রুটি দেখায়। | ম্যাপ করুন `response` থেকে `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` ব্যর্থ হয় | প্রথম রানটির জন্য মূল্যায়নের নাম এবং `--path`. | প্রয়োজন। ওয়ার্কফ্লো যেভাবে করে, সেভাবে নামটি পাস করুন। |
| গেট ধাপটি ২ এক্সিট কোড দেয় | গুণমানের সীমা লঙ্ঘন (দেখুন [এক্সিট কোড](#exit-codes)). | জবের সারাংশ টেবিলটি পড়ুন, তারপর এজেন্ট বা থ্রেশহোল্ড ঠিক করুন। |
| `azd ai eval` সতর্ক করে যে এক্সটেনশনের অবস্থা পড়া যায়নি | `delete` azd প্রজেক্টের বাইরে চালানো হয়েছে। সতর্কতাটি ক্ষতিকর নয়। | এটি উপেক্ষা করুন। মূল্যায়নটি মুছে গেছে কি না যাচাই করুন। |
| মূল্যায়ন HTTP 429 পায় | বিচারক ডিপ্লয়মেন্টের কোটা শেষ হয়ে গেছে। | অপেক্ষা করে আবার চালান, কোটা বাড়ান, অথবা CI-এর জন্য আলাদা ডিপ্লয়মেন্ট ব্যবহার করুন। |
| “কোনো পরীক্ষা নেই/test_*.py” ত্রুটি | এজেন্টটির কোনো ইউনিট টেস্ট নেই। | টেস্ট যোগ করুন। টেস্ট ছাড়া পাইপলাইন কোনো কিছুর গেট হিসেবে কাজ করে না। |
| নামে অবশিষ্ট এজেন্ট `<agent>-pr<number>-<run id>` | পরিষ্কারের ধাপটি চলেনি। | Foundry পোর্টাল থেকে সেগুলো মুছে ফেলুন। |

## পরিষ্কার করা

অনুশীলনের জন্য বাস্তব পাইপলাইন তৈরি করে থাকলে, আপনার তৈরি করা জিনিসগুলো সরিয়ে ফেলুন:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

প্রথম কমান্ডটি এজেন্টটি মুছে দেয়, যেটির `dev-onboarding` সার্ভিসটি `azure.yaml` বর্ণনা করেছে—এর সব সংস্করণসহ। এজেন্ট ফোল্ডারে এটি চালান: azd-তে সার্ভিসের নাম খোঁজা হয় `azure.yaml`থেকে, তাই সার্ভিসের নামের সঙ্গে না মেলা এজেন্টের নাম প্রত্যাখ্যান করা হয়। যোগ করুন `--version <number>` একটি সংস্করণ মুছতে। `azd ai eval delete` মূল্যায়ন ও এর রানগুলো মুছে দেয়, এটি যে ডেটাসেট পড়েছিল তা নয়। নামের ডেটাসেটগুলো `eval-data-<timestamp>` যেগুলোর সারির সঙ্গে আপনার `evals/dataset.jsonl` মিলে যায়, সেগুলো প্রজেক্টে থেকে যায়, তাই সেগুলোর তালিকা করে সেগুলোও মুছুন। ডেটাসেট কমান্ডগুলো আলাদা বেটা `azure.ai.dataset` এক্সটেনশন থেকে আসে, আর [পাঠ ৯](../lesson-9-agent-optimizer/README.md#clean-up) এটি কীভাবে ইনস্টল করতে হয়, কমান্ডগুলো কী এবং প্রিফিক্স দিয়ে মুছবার আগে ডেটাসেটের সারি কেন পরীক্ষা করতে হয় তা দেখায়। এরপর **সেটিংস** > **এনভায়রনমেন্ট** এ থাকা `AGENT_EVAL_ENABLED` ভেরিয়েবলটি মুছে ফেলুন এবং কপি করা ওয়ার্কফ্লোগুলো সরিয়ে দিন। অ্যাপ রেজিস্ট্রেশন মুছলে এর ফেডারেটেড ক্রেডেনশিয়ালগুলোও মুছে যায়।

## যা যাচাই করা হয়েছে

১০ ডিসেম্বর ২০২৬-এ azd 1.40.2, `azure.ai.agents` 1.3.1 এবং `azure.ai.evaluations` 1.0.0-beta.2 দিয়ে পরীক্ষা করা হয়েছে (**বেটা**).

**লাইভ রান** একটি অস্থায়ী Microsoft Foundry প্রজেক্টের বিরুদ্ধে, ওয়ার্কফ্লোতে চালানো কমান্ডগুলো ডেভেলপার আইডেন্টিটি ব্যবহার করে হাতে চালিয়ে:

- পাঠ ৪-এর `azure.yaml` একটি অস্থায়ী ফোল্ডারে গ্রহণ করা, সঙ্গে `azd ai agent init --template`, তারপর `azd deploy --no-prompt`.
- পাঁচটি স্মোক কেস (৫টির ৫টিই পাস করেছে), দুটোভাবেই—এর রানার স্ক্রিপ্টের মাধ্যমে [ধাপ ২](#step-2-replay-the-smoke-cases) এবং সাধারণ রিকোয়েস্ট হিসেবে [`rollback.md`](rollback.md)-এ, bash ও PowerShell-এ।
- এন্ডপয়েন্টকে একটি সংস্করণে পিন করা, নতুন সংস্করণ ডিপ্লয় করা, সেটিকে প্রমোট করা, `agent_reference.version`এর মাধ্যমে পরিবেশিত সংস্করণ পরীক্ষা করা, রোলব্যাক করা এবং `azd ai agent delete --version`.
- এর `.agentignore` পরিবর্তন: পাঠ ৪-এর নিজস্ব `.agentignore`, `azd package` কোড প্যাকেজে `azure.yaml` রাখে। `azure.yaml` বাদ দিয়ে, সংস্করণ নির্বাচক বদলে আবার `azd deploy --no-prompt` চালালে নতুন কোনো সংস্করণ তৈরি হয়নি।
- মূল্যায়ন গেট: `create`, `run start`, `run show --wait --fail-on`, `run output export`এবং `delete`, যার মধ্যে প্রমাণ ফিল্টার, প্রতি মূল্যায়নকারীর থ্রেশহোল্ড এবং এক্সিট কোডও ছিল।
- প্রতি পুল রিকোয়েস্টের জন্য অস্থায়ী এজেন্ট তৈরির প্রবাহ, পরিষ্কার করাসহ।
- `azd ai agent doctor --local-only` (৭টি পাস, ০টি ব্যর্থ, ৮টি এড়িয়ে যাওয়া).

**অফলাইনে যাচাই করা হয়েছে:** `tests/test_agent_cicd.py` উভয় ওয়ার্কফ্লো পার্স করে এবং এই README-তে থাকা পিন, অনুমতি, ট্রিগার, স্মোক টেস্ট, মূল্যায়নের ফাইল, এভিডেন্স ফিল্টার, কমান্ড ও ফ্ল্যাগ যাচাই করে। `actionlint` ShellCheck-সহ 1.7.12 সংস্করণে কোনো টেমপ্লেটের জন্যই কিছু রিপোর্ট করেনি।

**চালানো হয়নি:**

- GitHub-এ হোস্ট করা ওয়ার্কফ্লো রান; তাই এনভায়রনমেন্ট অনুমোদন, রানার থেকে OIDC সাইন-ইন, অনুমোদনের অপেক্ষায় থাকা অবস্থায় কাজের কনকারেন্সি আচরণ এবং আর্টিফ্যাক্ট আপলোড পরীক্ষা করা হয়নি।
- `azd pipeline config` এবং `az ad app federated-credential create`. এগুলোর বিবরণ এসেছে হেল্প টেক্সট ও azd সোর্স থেকে।
- দ্য `microsoft/ai-agent-evals` অ্যাকশন।
- Azure রোলের ন্যূনতম সেট। রিপ্লেতে ডেভেলপার পরিচয় ব্যবহার করা হয়েছে।
- কোনো এজেন্ট মুছে ফেললে তার Entra এজেন্ট পরিচয়ও মুছে যায় কি না।
- আলাদা স্টেজিং ও প্রোডাকশন প্রজেক্ট। রিপ্লেতে উভয় স্টেজের জন্য একটি প্রজেক্ট ব্যবহার করা হয়েছে।

## উৎসসমূহ

- [CI সেট আপ করুন/Azure Developer CLI দিয়ে হোস্টেড এজেন্টের CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (প্রিভিউ)
- [CI সেট আপ করুন/একটি হোস্টেড এজেন্টের CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action-এ কীভাবে মূল্যায়ন চালাবেন](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (প্রিভিউ)
- [azd CLI দিয়ে এজেন্টের মূল্যায়ন চালান](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (প্রিভিউ)
- [Microsoft Foundry মূল্যায়ন এক্সটেনশনের সারসংক্ষেপ](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI দিয়ে হোস্টেড এজেন্টকে প্রোডাকশনে উন্নীত করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [হোস্টেড এজেন্ট পরিচালনা করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry-এ এজেন্ট উন্নয়নের জীবনচক্র](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service-এ হোস্টেড এজেন্ট](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [মডেল অবসরের সময়সূচি](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect ব্যবহার করে GitHub Actions থেকে Azure-এ প্রমাণীকরণ করুন](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI-এর জন্য Azure Developer CLI সমর্থন দেখুন/CD পাইপলাইন](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2-এর রিলিজ নোট](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect দিয়ে নিরাপত্তা জোরদার করা সম্পর্কে](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [ডিপ্লয়মেন্টের জন্য এনভায়রনমেন্ট পরিচালনা](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [নিরাপদ ব্যবহারের রেফারেন্স](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot দিয়ে আপনার অ্যাকশনগুলো হালনাগাদ রাখা](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [কাজের সম্পাদন নিয়ন্ত্রণে শর্ত ব্যবহার করা](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) এবং [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## পরবর্তী ধাপ

- রিলিজের পর এজেন্টের ওপর নজর রাখুন: [পাঠ ১২: প্রোডাকশন পর্যবেক্ষণ](../lesson-12-production-monitoring/README.md).
- পরবর্তী রিলিজের আগে এজেন্টের ট্রেস থেকে উন্নতি করুন: [পাঠ ৯: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- আপনার এজেন্টের জন্য নির্ধারিত কাজ চালান: [পাঠ ১০: রুটিন](../lesson-10-routines/README.md).
- এজেন্টকে মেমরি ও দক্ষতা দিন: [পাঠ ১৪: মেমরি ও দক্ষতা](../lesson-14-memory-and-skills/README.md).
- ডিপ্লয়মেন্টটি আবার পর্যালোচনা করুন: [পাঠ ৪](../lesson-4-agentdeployment/README.md) এবং [পাঠ ৫](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->