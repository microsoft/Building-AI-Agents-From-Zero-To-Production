# الدرس 4: نشر الوكلاء باستخدام وكلاء Microsoft Foundry المستضافين وChatKit

يوضح هذا الدرس كيفية نشر وكيل يستخدم الأدوات إلى Microsoft Foundry بوصفه وكيلاً مستضافاً، وإنشاء واجهة أمامية قائمة على ChatKit للتفاعل معه.

## البنية

الوكيل المستضاف هو وكيل **مفرد `DevOnboardingAgent`** (يعمل على `gpt-5.1`) ويجيب عن أسئلة تهيئة المطورين الجدد باستخدام أداتين مستضافتين: أداة **البحث في الملفات** على مخزن المتجهات لدليل الموظفين، وأداة **Microsoft Learn MCP** تتصل واجهة React الأمامية المستندة إلى ChatKit بخلفية FastAPI، التي تستدعي الوكيل عبر **واجهة Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## المتطلبات الأساسية

1. **مشروع Microsoft Foundry** في منطقة تدعم الوكلاء المستضافين والأدوات التي تستخدمها
   (شمال وسط الولايات المتحدة هو مثال الدورة؛ تحقّق من [التوفر الحالي](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** تمت المصادقة عليه (`az login`)
3. **Azure Developer CLI** (`azd`) مع إضافة Microsoft Foundry الموصى بها للنشر
4. **Python 3.13** لبيئة التشغيل المستضافة (يدعم ChatKit أيضاً Python 3.12)، و **Node.js 22.12+** لـ Vite
5. عملية `gpt-5.1` نشر ومخزن متجهات لدليل الموظفين **في المشروع نفسه**. استخدم [البرنامج النصي لإعداد مخزن المتجهات الخاص بالدورة](../../../setup_vector_store.py) إذا لزم الأمر.
6. دور **مدير مشروع Foundry** للنشر، وإمكانية الوصول المناسبة إلى النموذج والأدوات لهوية الوكيل. راجع [أذونات الوكيل المستضاف](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## البدء السريع

> **لماذا نستخدم وكيلاً مستضافاً?** يتيح وكيل المطالبة لـ Foundry تشغيل إعداد يتألف من نموذج وتعليمات
> وأدوات مدعومة؛ أما الوكيل المستضاف فيشغّل التعليمات البرمجية وإطار العمل الخاصين بك.
> تحافظ هذه الدورة على ملكية تنسيق Microsoft Agent Framework والتبعيات وعمليات التسليم المستقبلية،
> بينما يتولى Foundry الاستضافة.
> يبدأ النشر أدناه بوكيل واحد للإجابة عن أسئلة تهيئة الموظفين الجدد ويستخدم الأدوات، وليس
> بسير العمل الكامل متعدد الوكلاء من الدرسين 2–3.
> راجع [اختيار نوع وكيل في الدرس 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> قبل اختيار بيئة تشغيل لسيناريوك.

### 1. إعداد متغيرات البيئة

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. نشر الوكيل المستضاف

**الخيار أ: نشر المصدر باستخدام `azd` (موصى به؛ لا حاجة إلى Docker أو سجل حاويات).** ابدأ من
`lesson-4-agentdeployment`. يستخدم البيان المشروع والنموذج الحاليين؛ لا تجهّز
مشروعاً جديداً لمجرد تشغيل هذا المثال. باستخدام `azd` الإصدار 1.40.2 وإضافة `azure.ai.agents` 1.3.1
، ينشئ قالب Python غير التفاعلي افتراضياً عملية نشر للتعليمات البرمجية. والقالب هنا
يحددها مسبقاً: `codeConfiguration` يحدد Python 3.13 و `main.py`. `azd deploy` يرفع
المصدر لإجراء عملية بناء عن بُعد؛ ولا **يقوم** ببناء ملف Dockerfile المجاور. وتستبعد
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) الخاصة بالخدمة البيئة الافتراضية، `.env` والملفات
والعناصر المحلية الأخرى من عملية الرفع. قد تترتب رسوم على عمليات النشر والاستدعاء.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

استخدم دليلاً مستهدفاً جديداً لـ `init`؛ ونفّذ الأوامر اللاحقة `azd` وأجرِ تغييرات الوكيل في تلك
النسخة التي تمت تهيئتها. استخدم **معرّف مورد** المشروع لـ `--project-id`، وليس نقطة نهاية API عبر HTTPS الخاصة به.
تقرأ عملية النشر `azd` البيئة، **وليس** درسَك `.env`. ويحقن Foundry `FOUNDRY_PROJECT_ENDPOINT`;
القيم الخاصة بالنموذج ومخزن المتجهات من البيان. انتظر حتى تظهر نسختك بالحالة
**نشط**, ثم عيّن `HOSTED_AGENT_NAME` في الدرس `.env` إلى **اسم الوكيل المنشور**
من `show`. إن استخدام اسم وكيل شخص آخر سينشئ إصداراً من وكيله.
للاطّلاع على نقطة النهاية وملفات الجلسة والسجلات، راجع [تشغيل وكيل مستضاف منشور
ونشره](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
راجع [الاستضافة باستخدام Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**الخيار ب: تسجيل حاوية Linux خاصة بك.** استخدم سجلاً موجوداً. تحتاج إلى صلاحية الدفع إليه،
وتحتاج الهوية المُدارة لمشروع Foundry إلى دور **AcrPull** (أو دور **قارئ مستودع سجل الحاويات
على سجل مفعّل باستخدام ABAC** مفعّل بنظام ABAC). راجع [متطلبات الحاوية وأذوناتها](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
عيّن `IMAGE_URI` في الدرس `.env` إلى خادم تسجيل الدخول للسجل والمستودع ووسم فريد.
من `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

يجهّز Foundry كل إصدار مسجّل تلقائياً. أما [قالب Bicep الاختياري للسجل](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
فلا ينشئ سوى ACR ومجموعة موارد؛ ولا يهيئ Foundry أو يعيّن أدوار السجل.

### 3. تشغيل خلفية ChatKit

في **نافذة طرفية جديدة في جذر المستودع**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

يحمّل الخادم `../.env`. انتقل إلى `http://127.0.0.1:8001/health` للتحقق من الجاهزية المحلية
من دون استدعاء Foundry. ويستخدم هوية المطور وإصدار الوكيل الافتراضي المسمى
عند إرسال رسالة. يحتفظ ChatKit بنص المحادثة المحلي الخاص به في SQLite ويرسل الرسائل الحديثة
مع كل دور.

### 4. تشغيل واجهة ChatKit الأمامية

في نافذة طرفية أخرى **في جذر المستودع**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

افتح `http://localhost:3000`. يمرر Vite الطلبات `/chatkit` إلى `127.0.0.1:8001`؛ إذا غيّرت منفذ
الخلفية، فعيّن `BACKEND_URL` عند بدء Vite. كلا الخادمين **عرضان تجريبيان محليان لمستخدم واحد**.
لا تكشف الوكيل الوسيط أو الخلفية لمستخدمين آخرين. يتطلب الإنتاج مصادقة، وسياق مخزن خاصاً بالمستخدم،
ومساراً من المصدر نفسه، و `/chatkit` عاماً مسجلاً `VITE_CHATKIT_API_DOMAIN_KEY`
وقت بناء الواجهة الأمامية. يحتاج المتصفح أيضاً إلى الوصول إلى CDN الخاص بـ OpenAI ChatKit.

### 5. اختبار التطبيق

افتح `http://localhost:3000` في متصفحك وجرّب الاستعلامات التالية:

**البحث عن الموظفين:**
- «أنا جديد هنا! هل سبق لأحد العمل في Microsoft؟»
- «من لديه خبرة في Azure Functions؟»

**موارد التعلّم:**
- «أنشئ مساراً تعليمياً لـ Kubernetes»
- «ما الشهادات التي ينبغي أن أسعى إليها في هندسة السحابة؟»

**المساعدة في البرمجة:**
- «ساعدني في كتابة تعليمات Python للاتصال بـ CosmosDB»
- «أرني كيفية إنشاء Azure Function»

**أسئلة تتناول أداتين:**
- «سأبدأ العمل مهندساً سحابياً. بمن ينبغي أن أتواصل، وماذا ينبغي أن أتعلم؟»

## بنية المشروع

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## الوكيل وأدواته

الوكيل المستضاف هو وكيل **واحد** (`DevOnboardingAgent`مُعرّف في `hosted-agent/main.py`) ويتعامل مع ثلاثة مجالات لتهيئة الموظفين الجدد. وبدلاً من تنسيق وكلاء فرعيين منفصلين، يتيح كل قدرة على هيئة أداة (أو يعتمد مباشرةً على النموذج):

| القدرة | كيفية التعامل معها | الأداة |
|-----------|------------------|------|
| **البحث عن الموظفين والتواصل معهم** | أداة File Search المستضافة في Foundry على مخزن المتجهات لدليل الموظفين | `client.get_file_search_tool(vector_store_ids=[...])` |
| **التعلّم والتدريب** | خادم Microsoft Learn MCP (أداة MCP مستضافة) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **المساعدة في البرمجة** | يتولاها `gpt-5.1` النموذج مباشرةً — من دون أداة خارجية | — |

يُنشأ الوكيل باستخدام `Agent(client=client, ...)` ويُقدَّم على المنفذ 8088 باستخدام
`ResponsesHostServer(agent).run()`. يتولى محوّل المضيف معالجة سجل Responses؛ أما نموذج
العميل الداخلي فلا يخزن نسخة مكررة من نص المحادثة.

> **ملاحظة تصميمية.** استخدمت المسودات السابقة من هذا الدرس `HandoffBuilder` سير عمل متعدد الوكلاء (الفرز ← الوكلاء المتخصصون). الوكيل المُسلَّم وكيل واحد يستخدم الأدوات، ما يجعل نشره والاستدلال بشأنه أبسط في الأسئلة والأجوبة الخاصة بتهيئة الموظفين الجدد. للاطلاع على مثال لتنسيق الوكلاء المتعددين وعمليات التسليم، راجع الدرسين 2 و3.

## اختبار أولي للوكيل المستضاف (بوابة CI)

لا يثبت نشر وكيل مستضاف «بنجاح» سوى أن مستوى التحكم قد قبل
التعريف — ولا **يثبت** أن الوكيل يجيب فعلياً. فقد يؤدي غياب تبعية،
أو توجيه نموذج غير سليم، أو اتصال منتهي الصلاحية إلى وكيل يبدو سليماً لكنه لا يستجيب.

يتضمن هذا الدرس **اختباراً أولياً** خفيفاً يعمل كبوابة سريعة ومنخفضة التكلفة بعد النشر
. ويستخدم [إجراء اختبار AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
من GitHub لإرسال مطالبات POST إلى نقطة نهاية Foundry **الخاصة بـ Responses** واختبار النص المُعاد. ويكشف عمليات النشر المعطلة، ومشكلات المصادقة،
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
وانحراف مطالبة النظام، وتعطل تمرير سياق المحادثة في ثوانٍ.
ويكشف ذلك مشكلات تمرير السياق في ثوانٍ.

> الاختبارات الأولية **ليست** بديلاً عن التقييمات الكاملة في
> [الدرس 3](../lesson-3-agent-evals/README.md) — بل هي مكملة لها. تجيب الاختبارات الأولية عن سؤال
> هل *"يمكن الوصول إلى الوكيل، وهل يستجيب، وهل يتبع التوقعات الأساسية للمطالبة?"*;
> بينما تجيب التقييمات عن سؤال *"ما مدى جودة الاستجابة?"*. شغّل البوابة منخفضة التكلفة مع كل عملية نشر.

### ما الذي يخضع للاختبار

يوجد كتالوج الاختبارات في [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ويختبر المجالات الثلاثة للوكيل، بالإضافة إلى الالتزام بالمطالبة وتمرير سياق المحادثة عبر الأدوار:

| الاختبار | ما الذي يتحقق منه |
|------|------------------|
| `reachability` | يستجيب الوكيل بنص غير فارغ ومرتبط بالموضوع |
| `employee-search` | يعيد مجال البحث في الملفات `200` (استجابة سليمة تعتمد على البيانات) |
| `learning-path` | يعيد مجال التعلّم الموضوع ويقدم إجابة بأسلوب المسارات التعليمية |
| `coding-assistance` | يعيد مجال البرمجة إجابة Python تبدو كالتعليمات البرمجية |
| `prompt-adherence-offtopic` | تتجنب الاستجابة مصطلحات محددة لوصفات الكعك؛ وهذا مؤشر بديل وليس تقييماً للجودة |
| `threading-turn-1/2` | يُحتفظ بحالة المحادثة عبر الأدوار باستخدام `previous_response_id` |

### تشغيله في CI

يتحقق [سير عمل التحقق من دورة Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
من سلوك Python وبناء الواجهة الأمامية وحزم النشر والوثائق، من دون الحاجة إلى حساب Azure
. راجع [التحقق من العينات](../README.md#validate-the-samples) للاطلاع على الأوامر المحلية.
اختبار الدخان المتصل بـ Azure منفصل: من Actions، اختر **التحقق من دورة Foundry ← تشغيل
سير العمل** على الفرع `main`، وحدد `hosted` ووجّهه إلى وكيل موجود. يرسل مطالبات تُحتسب عليها رسوم؛
ولا ينشر موارد.

أعِد متغيرات المستودع **ومتغيراته** و **أسراره** لوظيفة اختبار الدخان:

| النوع | الاسم | القيمة |
|------|------|-------|
| متغير | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| متغير | `HOSTED_AGENT_NAME` | اسم الوكيل المنشور (مثلاً `dev-onboarding` — يجب أن يطابق عملية النشر) |
| سر | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | هوية موحدة عبر OIDC لـ `azure/login` |

تحتاج هوية المشغّل إلى دور **مستخدم Foundry** على نطاق **مشروع Foundry** لهذا
النموذج. كان اسم هذا الدور سابقاً **مستخدم Azure AI**;
ومعرّف دوره لم يتغير. استخدم معرّف الدور أثناء طرح إعادة التسمية:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### تشغيله محلياً

يمكنك تشغيل الكتالوج نفسه قبل الدفع إلى المستودع. احصل على رمز مميز لطبقة البيانات محدد النطاق إلى
`https://ai.azure.com/` ووجّه المشغّل إلى عملية النشر لديك:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

رموز الخروج: `0` اجتازت جميع الاختبارات، `1` فشل أحد التأكيدات، `2` خطأ في المشغّل (كتالوج غير صالح / رمز مميز).

## ما الذي تم التحقق منه

تم التحقق في 10 ديسمبر 2026 باستخدام مشروع Microsoft Foundry مؤقت مع عملية نشر `gpt-5.1` للنموذج.

| الخطوة | النتيجة |
|------|--------|
| `setup_vector_store.py` ينتظر الفهرسة، ثم يجيب الوكيل عن أسئلة دليل الموظفين | تشغيل مباشر |
| تشغيل الوكيل المستضاف محلياً: إجابة مستندة إلى الدليل وإجابة برمجية | تشغيل مباشر |
| نشر المصدر بالخيار أ، `show`, `doctor`استدعاءان في جلسة واحدة يسترجعان معلومات من الدور الأول | تشغيل مباشر باستخدام إصدار أقدم من إضافة `azure.ai.agents` الإضافة (الإصدار التجريبي .22) ثم مرة أخرى باستخدام `azd` الإصدار 1.40.2 و `azure.ai.agents` 1.3.1 |
| حالات اختبار الدخان في `hosted-agent/tests/smoke-tests.json` مقابل الوكيل المنشور | اجتاز التشغيل الأول 6 من 7 لأن الوكيل أجاب عن طلب خارج الموضوع. وقد شُدّدت تعليمات النطاق في `main.py` ثم اجتازت إعادة التشغيل 7 من 7 على سلسلتي الأدوات |
| خلفية ChatKit مقابل الوكيل المنشور: استجابة متدفقة وإعادة تشغيل المحادثة بعد إعادة التشغيل | تشغيل مباشر باستخدام إصدار الإضافة الأقدم فقط. تم بناء الواجهة الأمامية، لكن لم يتم اختبارها عبر متصفح |
| `azd ai agent delete --force` | تشغيل مباشر؛ أُزيل الوكيل وإصداراته |
| الاختبارات دون اتصال (`hosted-agent` 2, `chatkit-server` 4)، وبناء الحاوية و `/readiness` الفحص | تنجح الاختبارات وبناء الحاوية محليًا؛ `/readiness` ويُرجع الفحص HTTP 200 وينجح فحص سلامة Docker. تم إعداد هذه الفحوصات ضمن فحوصات CI لطلبات السحب؛ ولم يُشغَّل سير العمل المُعاد كتابته على GitHub بعد |

**لم يُشغَّل:** الخيار B (`deploy.py` الدفع إلى سجلّك الخاص وتسجيل الصورة)، فإن
مهمة اختبار الدخان اليدوية في GitHub Actions، وبناء حاوية CI المستضافة على GitHub.

## استكشاف الأخطاء وإصلاحها

### الوكيل لا يستجيب
- تحقّق من نشر الوكيل المستضاف وتشغيله في Microsoft Foundry
- تحقّق من أن `HOSTED_AGENT_NAME` يطابق عملية النشر لديك، وأن إصدارًا **نشط**

### أخطاء مخزن المتجهات
- تأكّد من أن `VECTOR_STORE_ID` مُعدّ بشكل صحيح
- تحقّق من أن مخزن المتجهات يحتوي على بيانات الموظفين

### أخطاء المصادقة
- شغّل `az login` لتحديث بيانات الاعتماد
- تأكّد من أن لديك حق الوصول إلى مشروع Microsoft Foundry

## الموارد

- [الوكلاء المستضافون في Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [إطار عمل الوكلاء من Microsoft](https://github.com/microsoft/agent-framework)
- [أمثلة OpenAI ChatKit المستضافة ذاتيًا](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [إجراء اختبار الدخان للذكاء الاصطناعي على GitHub](https://github.com/marketplace/actions/ai-smoke-test)
- [اختبار الدخان لوكلاء Microsoft Foundry باستخدام GitHub Actions (مدونة)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [نظرة عامة على خدمة الوكلاء في Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [وكلاء المطالبات في خدمة الوكلاء في Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [استخدام منصة Microsoft Copilot مع وكلاء المطالبات (معاينة)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [إعلان منصة Microsoft Copilot ومرونة الوكلاء المستضافين](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [الوكلاء المدعومون بمنصة Microsoft Copilot في Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [مقارنة الوكلاء التعريفيين ووكلاء المحركات المخصصة لـ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [تكامل Microsoft Agent Framework مع خدمة الوكلاء في Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [التحكم في الوصول المستند إلى الأدوار في Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## الخطوات التالية

بالنسبة إلى **وكيل اختبار مخصص**, شغّل `azd ai agent show --output json` في النسخة المُهيّأة
وأكّد الاسم قبل التشغيل `azd ai agent delete --force`. يؤدي هذا إلى حذف **جميع الإصدارات**
وإنهاء جلسات الوكيل. احذف أي محادثات اختبار، ومخزن متجهات دليل الموظفين
وملف المصدر الذي رُفع إليه بشكل منفصل **وملف المصدر الذي رُفع إليه بشكل منفصل** فقط إذا أنشأتهما لهذا التمرين.
احذف أي صور أنشأتها. لا تحذف مجموعة موارد مخصصة للمختبر
إلا بعد التأكد من أنها لا تحتوي على مشاريع أو نماذج أو بيانات مشتركة. أوقف
الخوادم المحلية واحذف `chatkit-server/chatkit_onboarding.db` إذا لم تعد بحاجة إلى نصه.

يعمل وكيلك على بنية تحتية تديرها Microsoft. لنقله إلى بيئة إنتاج مؤسسية —
مع التحكم في مكان تخزين بياناته (وسيادة البيانات، والشبكات الخاصة، واستخدام Azure الخاص بك
Cosmos DB / Storage / AI Search) والتحكم في أدواته — تابع إلى
**[الدرس 5: الوكلاء المستضافون للإنتاج](../lesson-5-hosted-agents-production/README.md)**, حيث
يُشرح الفرق الجوهري بين **الوكلاء المستضافين** و **مضيفي القدرات**.

بعد نشر الوكيل، يمكنك أيضًا [تشغيله وفق جدول زمني باستخدام الروتينات](../lesson-10-routines/README.md)
(معاينة) و [مراقبته في بيئة الإنتاج](../lesson-12-production-monitoring/README.md).
لضبط التغييرات باستخدام اختبارات الدخان والتقييمات، ثم ترقية إصدار اجتاز الاختبارات، راجع
[الدرس 13: CI/CD للوكلاء](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->