# الدرس 4: نشر الوكلاء باستخدام Microsoft Foundry Hosted Agents + ChatKit

يوضح هذا الدرس كيفية نشر وكيل يستخدم الأدوات إلى Microsoft Foundry كوكيل مستضاف، وإنشاء واجهة أمامية قائمة على ChatKit للتفاعل معه.

## البنية

الوكيل المستضاف هو **واحد `DevOnboardingAgent`** (يعمل على `gpt-5.1`) ويجيب عن أسئلة تهيئة المطورين الجدد باستخدام أداتين مستضافتين: أداة **File Search** على مخزن المتجهات لدليل الموظفين، وأداة **Microsoft Learn MCP** تتصل واجهة React الأمامية بخلفية FastAPI، التي تستدعي الوكيل عبر **Responses API**.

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
   (منطقة North Central US هي المثال المستخدم في الدورة؛ تحقق من [التوفر الحالي](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** تمت المصادقة عليه (`az login`)
3. **Azure Developer CLI** (`azd`) مع ملحق Microsoft Foundry لنشر التوصيات
4. **Python 3.13** لبيئة التشغيل المستضافة (يدعم ChatKit أيضًا Python 3.12)، و **Node.js 22.12+** لـ Vite
5. عملية `gpt-5.1` نشر ومخزن متجهات لدليل الموظفين **في المشروع نفسه**. استخدم [البرنامج النصي لإعداد مخزن المتجهات للدورة](../../../setup_vector_store.py) عند الحاجة.
6. دور **Foundry Project Manager** للنشر، وإمكانية الوصول المناسبة إلى النموذج والأدوات لهوية الوكيل. راجع [أذونات الوكلاء المستضافين](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## البدء السريع

> **لماذا نستخدم وكيلًا مستضافًا؟?** يتيح وكيل المطالبة لـ Foundry تشغيل إعداد للنموذج والتعليمات
> والأدوات المدعومة؛ أما الوكيل المستضاف فيشغّل التعليمات البرمجية وإطار العمل الخاصين بك.
> تحافظ هذه الدورة على ملكية تنسيق Microsoft Agent Framework والتبعيات وعمليات التسليم المستقبلية،
> بينما يتولى Foundry الاستضافة.
> يبدأ النشر أدناه بوكيل واحد يستخدم الأدوات للإجابة عن أسئلة تهيئة الموظفين الجدد، وليس بسير العمل الكامل متعدد الوكلاء
> من الدرسين 2–3.
> راجع [اختيار نوع الوكيل في الدرس 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> قبل اختيار بيئة تشغيل لحالتك الخاصة.

### 1. إعداد متغيرات البيئة

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. نشر الوكيل المستضاف

**الخيار أ: نشر المصدر باستخدام `azd` (موصى به؛ لا حاجة إلى Docker أو سجل حاويات).** ابدأ في
`lesson-4-agentdeployment`. يستخدم البيان المشروع والنموذج الحاليين؛ لا تجهّز
مشروعًا جديدًا لمجرد تشغيل هذا المثال. باستخدام `azd` 1.40.2 وملحق `azure.ai.agents` 1.3.1
، يكون النشر البرمجي هو الخيار الافتراضي لمخطط Python غير التفاعلي. والقالب هنا
يحدده مسبقًا: `codeConfiguration` يحدد Python 3.13 و `main.py`. `azd deploy` يرفع
المصدر لإنشاء إصدار بعيد؛ ولا **يقوم** بإنشاء ملف Dockerfile المجاور. يستثني
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) الخاص بالخدمة البيئة الافتراضية، وملفات `.env` ، و
العناصر المحلية الأخرى من عملية الرفع. قد تترتب رسوم على عمليات النشر والاستدعاء.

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

استخدم دليلًا مستهدفًا جديدًا من أجل `init`؛ وشغّل الأوامر اللاحقة `azd` وأجرِ تغييرات الوكيل في تلك
النسخة المُهيأة. استخدم معرّف مورد المشروع **لـ** ، وليس نقطة نهاية واجهة API عبر HTTPS. `--project-id`—
تقرأ عملية النشر `azd` البيئة، **وليس** درسك `.env`. يحقن Foundry `FOUNDRY_PROJECT_ENDPOINT`;
، ويوفر البيان قيم النموذج ومخزن المتجهات. انتظر حتى تُظهر نسختك الحالة
**نشط**, ثم عيّن `HOSTED_AGENT_NAME` في الدرس `.env` إلى **اسم الوكيل المنشور**
من `show`. سيؤدي استخدام اسم وكيل شخص آخر إلى إنشاء إصدار من وكيله.
للاطلاع على نقطة النهاية وملفات الجلسات والسجلات، راجع [تشغيل وكيل مستضاف منشور
الوكيل](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
راجع [الاستضافة باستخدام Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**الخيار ب: تسجيل حاوية Linux خاصة بك.** استخدم سجلًا موجودًا. يلزم أن يكون لديك إذن الدفع
وأن تتمتع الهوية المُدارة لمشروع Foundry بدور **AcrPull** (أو **Container Registry Repository
Reader** في سجل مُمكّن باستخدام ABAC). راجع [متطلبات الحاويات والأذونات](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
عيّن `IMAGE_URI` في الدرس `.env` إلى خادم تسجيل الدخول للسجل والمستودع وعلامة فريدة.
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

يوفّر Foundry كل إصدار مسجل تلقائيًا. أما [ملف Bicep الاختياري للسجل](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
فلا ينشئ سوى ACR ومجموعة موارد؛ ولا يهيّئ Foundry أو يعيّن أدوار السجل.

### 3. تشغيل خلفية ChatKit

في **طرفية جديدة عند جذر المستودع**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

يحمّل الخادم `../.env`. تفضل بزيارة `http://127.0.0.1:8001/health` للتحقق من جاهزية التشغيل محليًا
من دون استدعاء Foundry. يستخدم هوية المطور لديك والإصدار الافتراضي للوكيل المحدد
عند إرسال رسالة. يحتفظ ChatKit بنسخة محلية من سجل المحادثة في SQLite ويرسل الرسائل الحديثة
مع كل دور.

### 4. تشغيل واجهة ChatKit الأمامية

في **طرفية جديدة أخرى عند جذر المستودع**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

افتح `http://localhost:3000`. يمرر Vite الطلبات من `/chatkit` إلى `127.0.0.1:8001`؛ وإذا غيّرت منفذ
الخلفية، فعيّن `BACKEND_URL` عند بدء Vite. كلا الخادمين **عرضان توضيحيان محليان لمستخدم واحد**.
تقبل الخلفية `/chatkit` الطلبات الواردة من أصل المتصفح المطابق تمامًا
`http://localhost:3000` مع نوع محتوى `application/json` . تُرفض الطلبات التي ينقصها Origin أو التي يحتوي على
`null`أو على قيمة Origin مختلفة، بما فيها استدعاءات API من سطر الأوامر التي لا تتضمن أصلًا.
عمليات التحقق من طلبات المتصفح هذه ليست مصادقة.
لا تعرض الوكيل أو الخلفية لمستخدمين آخرين. يتطلب الإنتاج مصادقة وسياق مخزن خاصًا بالمستخدم
ومسارًا من المصدر نفسه و `/chatkit` عامًا مسجلًا `VITE_CHATKIT_API_DOMAIN_KEY`
وقت إنشاء الواجهة الأمامية. يحتاج المتصفح أيضًا إلى إمكانية الوصول إلى CDN الخاص بـ OpenAI ChatKit.

### 5. اختبار التطبيق

افتح `http://localhost:3000` في متصفحك وجرّب الاستعلامات التالية:

**البحث عن الموظفين:**
- «أنا جديد هنا! هل سبق لأحد العمل في Microsoft؟»
- «من لديه خبرة في Azure Functions؟»

**موارد التعلم:**
- «أنشئ مسارًا تعليميًا لـ Kubernetes»
- «ما الشهادات التي ينبغي أن أسعى للحصول عليها في مجال هندسة السحابة؟»

**المساعدة في البرمجة:**
- «ساعدني في كتابة تعليمات Python للاتصال بـ CosmosDB»
- «أرني كيفية إنشاء Azure Function»

**أسئلة تستخدم أداتين:**
- «سأبدأ العمل مهندسًا سحابيًا. بمن ينبغي أن أتواصل، وما الذي ينبغي أن أتعلمه؟»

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

الوكيل المستضاف هو **وكيل واحد** (`DevOnboardingAgent`، محدد في `hosted-agent/main.py`) ويتولى ثلاثة مجالات لتهيئة الموظفين الجدد. وبدلًا من تنسيق وكلاء فرعيين منفصلين، يوفّر كل إمكانية كأداة (أو يعتمد على النموذج مباشرةً):

| الإمكانية | كيفية التعامل معها | الأداة |
|-----------|------------------|------|
| **البحث عن الموظفين والتواصل معهم** | أداة File Search المستضافة في Foundry، وتعمل على مخزن المتجهات لدليل الموظفين | `client.get_file_search_tool(vector_store_ids=[...])` |
| **التعلم والتدريب** | خادم Microsoft Learn MCP (أداة MCP مستضافة) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **المساعدة في البرمجة** | يتولاها `gpt-5.1` النموذج مباشرةً — من دون أداة خارجية | — |

يُنشأ الوكيل باستخدام `Agent(client=client, ...)` ويُقدَّم على المنفذ 8088 باستخدام
`ResponsesHostServer(agent).run()`. ويتولى محوّل المضيف معالجة سجل Responses؛ ولا يخزّن عميل النموذج الداخلي
نسخة مكررة من سجل المحادثة.

> **ملاحظة تصميمية.** استخدمت مسودات سابقة لهذا الدرس `HandoffBuilder` سير عمل متعدد الوكلاء (الفرز ← وكلاء متخصصون). الوكيل المعتمد هو وكيل واحد يستخدم الأدوات، ما يجعل نشره وفهمه أبسط في الأسئلة والأجوبة الخاصة بتهيئة الموظفين. للاطلاع على مثال لتنسيق الوكلاء المتعددين وعمليات التسليم، راجع الدرس 2 والدرس 3.

## اختبار أولي للوكيل المستضاف (بوابة CI)

إن نشر وكيل مستضاف «بنجاح» لا يثبت سوى أن مستوى التحكم قد قبل
التعريف — ولا **يثبت** أن الوكيل يجيب فعليًا. فقد يؤدي فقدان تبعية، أو
توجيه خاطئ للنموذج، أو اتصال منتهي الصلاحية إلى وكيل يبدو سليمًا لكنه لا يستجيب.

يتضمن هذا الدرس اختبارًا أوليًا **للتأكد من السلامة** يعمل كبوابة سريعة ومنخفضة التكلفة بعد النشر
. ويستخدم [إجراء AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
على GitHub لإرسال طلبات POST بمطالبات إلى نقطة نهاية Foundry **Responses** وفحص النص المعاد.
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ويكشف عمليات النشر المعطوبة وتراجعات المصادقة
وانحراف مطالبة النظام وتعطّل سلاسل المحادثة خلال ثوانٍ.

> الاختبارات الأولية **ليست** بديلًا عن التقييمات الكاملة في
> [الدرس 3](../lesson-3-agent-evals/README.md) — بل هي مكمّلة لها. تختبر الاختبارات الأولية
> ما إذا كان الوكيل *"قابلًا للوصول ويستجيب ويتبع التوقعات الأساسية للمطالبة?"*;
> أما التقييمات فتختبر *"مدى جودة الاستجابة?"*. شغّل بوابة الفحص منخفضة التكلفة عند كل عملية نشر.

### ما الذي يجري اختباره

يوجد الفهرس في [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ويختبر مجالات الوكيل الثلاثة، إضافةً إلى الالتزام بالمطالبة وسلاسل المحادثة متعددة الأدوار:

| الاختبار | ما الذي يتحقق منه |
|------|------------------|
| `reachability` | يستجيب الوكيل بنص غير فارغ ومرتبط بالموضوع |
| `employee-search` | يعيد مجال البحث عن الملفات استجابة سليمة `200` (تعتمد الاستجابة على البيانات) |
| `learning-path` | يكرر مجال التعلم الموضوع ويقدّم إجابة بأسلوب المسارات التعليمية |
| `coding-assistance` | يعيد مجال البرمجة إجابة Python بصيغة شيفرة |
| `prompt-adherence-offtopic` | تتجنب الاستجابة مصطلحات محددة لوصفات الكعك؛ وهذا مؤشر بديل لا تقييم للجودة |
| `threading-turn-1/2` | تُحفظ حالة المحادثة عبر `previous_response_id` |

### تشغيله في CI

يقوم [سير عمل التحقق من دورة Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
بالتحقق من سلوك Python وإنشاء الواجهة الأمامية وتجهيز حزمة النشر والوثائق، من دون الحاجة إلى
حساب Azure. راجع [التحقق من العينات](../README.md#validate-the-samples) للاطلاع على الأوامر المحلية.
اختبار السلامة المتصل بـ Azure منفصل: في Actions، اختر **التحقق من دورة Foundry ← تشغيل
سير العمل** على `main`، وحدد `hosted` وأشر إلى وكيل موجود. يرسل الاختبار مطالبات خاضعة للرسوم؛
ولا ينشر موارد.

هيّئ **متغيرات** المستودع هذه و **الأسرار** لمهمة الاختبار الأولي:

| النوع | الاسم | القيمة |
|------|------|-------|
| متغير | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| متغير | `HOSTED_AGENT_NAME` | اسم الوكيل المنشور (مثلًا `dev-onboarding` — يجب أن يطابق عملية النشر) |
| سر | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | هوية موحدة عبر OIDC لـ `azure/login` |

تحتاج هوية المُشغّل إلى دور **Foundry User** على نطاق **مشروع Foundry** لهذا
المثال، لعمليات Responses والمحادثات. كان اسم هذا الدور سابقًا **Azure AI User**;
ومعرّف الدور لم يتغير. استخدم معرّف الدور أثناء طرح إعادة التسمية:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### تشغيله محليًا

يمكنك تشغيل الفهرس نفسه قبل الدفع. احصل على رمز مميز لطبقة البيانات محدد النطاق إلى
`https://ai.azure.com/` ووجّه المشغّل إلى عملية النشر لديك:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

رموز الخروج: `0` نجحت جميع الاختبارات، `1` فشل أحد التأكيدات، `2` خطأ في المشغّل (فهرس غير صالح / رمز مميز).

## ما الذي جرى التحقق منه

تم التحقق في 10 ديسمبر 2026 باستخدام مشروع Microsoft Foundry مؤقت مع عملية نشر `gpt-5.1` لـ

| الخطوة | النتيجة |
|------|--------|
| `setup_vector_store.py` ينتظر اكتمال الفهرسة، ثم يجيب الوكيل عن أسئلة دليل الموظفين | تشغيل مباشر |
| تشغيل الوكيل المستضاف محليًا: إجابة مستندة إلى الدليل وإجابة برمجية | تشغيل مباشر |
| نشر المصدر بالخيار أ، `show`, `doctor`واستدعاءان في جلسة واحدة يسترجعان معلومات الدور الأول | تشغيل مباشر باستخدام إصدار أقدم من ملحق `azure.ai.agents` ، (beta.22) ثم مجددًا باستخدام `azd` 1.40.2 و `azure.ai.agents` 1.3.1 |
| حالات الاختبار الأولي في `hosted-agent/tests/smoke-tests.json` على الوكيل المنشور | نجح التشغيل الأول في 6 من 7 لأن الوكيل أجاب عن طلب خارج الموضوع. وشُدّدت تعليمات النطاق في `main.py` ثم نجحت إعادة التشغيل في 7 من 7 باستخدام سلسلتي الأدوات |
| واجهة ChatKit الخلفية مقابل الوكيل المنشور: رد متدفق، وإعادة تشغيل المحادثة بعد إعادة التشغيل | تشغيل مباشر باستخدام إصدار الإضافة السابق فقط. تم إنشاء الواجهة الأمامية، لكن لم يتم تشغيلها عبر متصفح |
| `azd ai agent delete --force` | تشغيل مباشر؛ تمت إزالة الوكيل وإصداراته |
| الاختبارات دون اتصال (`hosted-agent` 2, `chatkit-server` 4)، وإنشاء الحاوية و `/readiness` الفحص | اجتازت الاختبارات وإنشاء الحاوية محليًا؛ `/readiness` يعيد HTTP 200 وينجح فحص سلامة Docker. تم إعداد هذه العناصر كفحوصات CI لطلبات السحب؛ ولم يُشغَّل سير العمل المُعاد كتابته على GitHub بعد |

**لم يُشغَّل:** الخيار B (`deploy.py` الدفع إلى سجلّك الخاص وتسجيل الصورة)، الـ
مهمة اختبار الدخان اليدوية في GitHub Actions، وإنشاء الحاوية في CI المستضاف على GitHub.

## استكشاف الأخطاء وإصلاحها

### الوكيل لا يستجيب
- تحقّق من نشر الوكيل المستضاف وتشغيله في Microsoft Foundry
- تحقّق من أن `HOSTED_AGENT_NAME` يطابق عملية النشر لديك وأن إصدارًا **نشط**

### أخطاء مخزن المتجهات
- تأكد من أن `VECTOR_STORE_ID` مُعدّ بشكل صحيح
- تحقّق من أن مخزن المتجهات يحتوي على بيانات الموظفين

### أخطاء المصادقة
- شغّل `az login` لتحديث بيانات الاعتماد
- تأكد من أن لديك صلاحية الوصول إلى مشروع Microsoft Foundry

## الموارد

- [الوكلاء المستضافون في Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [أمثلة OpenAI ChatKit المستضافة ذاتيًا](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [إجراء اختبار الدخان للذكاء الاصطناعي على GitHub](https://github.com/marketplace/actions/ai-smoke-test)
- [اختبار الدخان لوكلاء Microsoft Foundry باستخدام GitHub Actions (مدونة)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [نظرة عامة على خدمة الوكلاء في Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [وكلاء المطالبات في خدمة الوكلاء في Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [استخدام أداة Microsoft Copilot مع وكلاء المطالبات (معاينة)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [الإعلان عن أداة Microsoft Copilot ومرونة الوكلاء المستضافين](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [الوكلاء المدعومون بأداة Microsoft Copilot في Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [مقارنة الوكلاء التعريفيين ووكلاء المحركات المخصصة لـ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [تكامل Microsoft Agent Framework مع خدمة الوكلاء في Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [التحكم في الوصول المستند إلى الأدوار في Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## الخطوات التالية

بالنسبة إلى **وكيل اختبار مخصص**, شغّل `azd ai agent show --output json` في النسخة المُهيأة
وتأكد من الاسم قبل تشغيله `azd ai agent delete --force`. يؤدي هذا إلى حذف **جميع الإصدارات**
وإنهاء جلسات الوكيل. أزل أي محادثات اختبار، ومخزن متجهات دليل الموظفين
وملفه المصدر الذي تم تحميله بشكل منفصل **وملفه المصدر الذي تم تحميله بشكل منفصل** فقط إذا أنشأتهما لهذا التمرين.
أزل أي صور أنشأتها. احذف مجموعة موارد مخصصة للمختبر
فقط بعد التأكد من أنها لا تحتوي على مشاريع أو نماذج أو بيانات مشتركة. أوقف الخوادم
المحلية واحذف `chatkit-server/chatkit_onboarding.db` إذا لم تعد بحاجة إلى نصها.

يعمل وكيلك على بنية تحتية تديرها Microsoft. لنقله إلى بيئة إنتاج مؤسسية —
والتحكم في مكان تخزين بياناته (سيادة البيانات، والشبكات الخاصة، واستخدام Azure الخاص بك
Cosmos DB / Storage / AI Search) والتحكم في أدواته — تابع إلى
**[الدرس 5: الوكلاء المستضافون لبيئة الإنتاج](../lesson-5-hosted-agents-production/README.md)**, الذي
يوضح الفرق الجوهري بين **الوكلاء المستضافين** و **مضيفات الإمكانات**.

بعد نشر الوكيل، يمكنك أيضًا [تشغيله وفق جدول زمني باستخدام الإجراءات الروتينية](../lesson-10-routines/README.md)
(معاينة) و [مراقبته في بيئة الإنتاج](../lesson-12-production-monitoring/README.md).
للتحكم في التغييرات باستخدام اختبارات الدخان والتقييمات، ثم ترقية إصدار تم اختباره، راجع
[الدرس 13: CI/CD للوكلاء](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->