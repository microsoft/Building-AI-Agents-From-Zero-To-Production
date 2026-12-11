# AGENTS.md

إرشادات لوكلاء البرمجة بالذكاء الاصطناعي (وللمساهمين البشر) العاملين في هذا المستودع. إذا كنت
وكيلًا آليًا يُجري تغييرات هنا، فاقرأ هذا الملف أولًا واتبع إرشاداته.

## ما هذا المستودع

**بناء وكلاء الذكاء الاصطناعي من الصفر إلى مرحلة الإنتاج** هي دورة تعليمية من Microsoft. تعلّم المطورين
تصميم وكلاء الذكاء الاصطناعي وبناءهم وتقييمهم ونشرهم وتشغيلهم على **Microsoft Foundry** باستخدام
**Microsoft Agent Framework (MAF)**. المحتوى منظّم في سلسلة من الدروس، يتضمن كل منها
`README.md` وعينات Python قابلة للتشغيل.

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

مستندات الجذر: `README.md` (ابدأ من هنا), `MIGRATION-GUIDE.md` (تفاصيل ترحيل SDK), `CHANGELOG.md`.

## القواعد الأساسية

1. **لا ترفع الأسرار إلى المستودع مطلقًا.** تُتتبَّع ملفات `*.env.example` فقط؛ أما ملفات `.env` الحقيقية فمستبعدة من تتبع
   git. لا تُضمّن نقاط النهاية أو المفاتيح أو الرموز المميزة أو سلاسل الاتصال مباشرةً في العينات أو المستندات.
2. **لا تعدّل `translations/` أو `translated_images/`.** تُنشأ هذه الملفات تلقائيًا بواسطة
   إجراء GitHub للترجمة. لا تعدّلها يدويًا مطلقًا؛ بل أجرِ تغييرات المصدر في ملفات الدروس ذات المستوى الأعلى
   فقط.
3. **لا تستخدم نماذج متقادمة.** استخدم **`gpt-5.1`** للمحادثة/والتقييم و **`gpt-5-codex`** للبرمجة.
   لا **تُدخل** النموذج `gpt-4o`, `gpt-4.1`أو أي نموذج متقاعد آخر، ولا تستخدم *GitHub Models*
   (الذي انتهى دعمه في 30 يوليو 2026) — تُقدَّم جميع النماذج عبر Microsoft Foundry. تتقاعد النماذج وفق
   [الجدول الزمني المنشور على Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   اعتبارًا من 10 ديسمبر 2026، `gpt-5-codex` يتقاعد في 17 مارس 2027، و `gpt-5.1` في 13 يوليو 2027. يُصدر الفحص الأسبوعي
   `check_model_lifecycle.py` تحذيرًا قبل 180 يومًا، ويفشل قبل 60 يومًا. عند حدوث ذلك، انشر
   البديل، وغيّر القيم الافتراضية وملفات `.env.example` والتوثيق `azure.yaml` معًا، وأعِد إجراء
   الفحوصات المباشرة للدروس قبل الدمج.
4. **استخدم واجهة SDK الحالية.** تستهدف العينات حزم مكونات Agent Framework المثبّتة في `requirements.txt`
   مع `FoundryChatClient` وواجهة **Responses API**. لا تُعِد استخدام الأنماط القديمة
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` من جديد.
5. **حافظ على حداثة المصطلحات**: *Microsoft Foundry* (وليس "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *وكيل مستضاف على مجموعة AKS الخاصة بك (BYO AKS، إصدار أولي)*.

## الإعداد

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

المتطلبات: **Python 3.12+**, و **Azure CLI**, وإمكانية الوصول إلى مشروع **Microsoft Foundry** منشور
مع نموذج منشور من سلسلة GPT-5. يسرد ملف README لكل درس متطلباته المسبقة ومتغيرات البيئة
التي يحتاج إليها (راجع على مستوى الدرس `.env.example` إن وُجد).

## تشغيل العينات

تشغّل معظم عينات الدرس 2 واجهة **DevUI** محلية على منفذ مخصص (مثل 8090–8096)؛ أما
خادم الدرس 7 فيستمع على المنفذ 9000. راجع سلسلة التوثيق في كل عينة/في ملف README لمعرفة الأمر والمنفذ الدقيقين
ولأن العينات تستدعي نقاط نهاية Foundry مباشرةً، فهي تحتاج إلى `.env` صالح و `az login`.

## التحقق من صحة التغييرات

استخدم [أوامر التحقق الواردة في ملف README](./README.md#validate-the-samples).
شغّل مجموعة اختبارات العقد لكل Python في بيئتها الخاصة `requirements.txt`.

- **اجتياز الفحص الثابت (شرطٌ أساسي قبل الإيداع):** ترجمة كل عينة إلى بايت كود.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  في Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **روابط Markdown:** يتحقق CI من كل ملفات Markdown المصدر باستخدام lychee. تحقّق من المراسي المحلية دون اتصال
  ومن الروابط العامة باستخدام `.github/lychee.toml`.
- **اختبارات العقد دون اتصال:** `tests/test_repository_contracts.py` تفشل عملية البناء عندما يشير azd
  `azure.yaml` إلى مشروع أو نقطة دخول أو Dockerfile غير موجود، أو يقرأ متغيرًا لا يوثقه ملف README أو
  `.env.example` توثّقه، أو عندما لا تكون مجموعة اختبارات مدرجة في مصفوفة CI. كما تفحص الاختبارات المصادر بحثًا عن النماذج المتقاعدة والعملاء القديمة ونقاط نهاية GitHub Models والمعرّفات الحية أو الأسرار. وتذكر
  رسائلها الملف والقاعدة، لا القيمة المطابقة مطلقًا.
  —
- **تعريفات azd والأوامر الموثّقة:** تقوم `manifests` مهمة CI بتثبيت إضافات azd المدرجة
  في `.github/azd-extensions.txt`وتشغّل `azd ai agent doctor --local-only` على كل `azure.yaml` ما
  تعثر عليه، كما تشغّل `python .github/scripts/check_azd_docs.py`الذي يتحقق من أمثلة Markdown و
  إجراءات GitHub `run:` تحظر `azd` الأوامر والأوامر الفرعية والخيارات غير الموجودة في إصدار CLI المثبّت. تستخدم طلبات السحب إصدارات azd و
  الإضافات المثبّتة؛ كما يشغّل الجدول الأسبوعي أحدث إصدار
  ، لذا يظهر أي تغيير من جهة المصدر هناك قبل وصوله إلى المتعلمين. أضف (`azd ext install
  microsoft.foundry`)في السطر السابق لكتلة التعليمات البرمجية لاستثناء مثال مقصود على أمر متقاعد.
  `docs-check: skip` ثبّت الإضافات نفسها محليًا، ثم شغّل النص البرمجي من جذر المستودع.
  دورة حياة النماذج
- **وفق الجدول الأسبوعي والتشغيل اليدوي:** وليس عند طلبات السحب، لأن ذلك يقرأ (Microsoft Learn
  ويعثر على كل اسم نموذج مستخدم في), `python .github/scripts/check_model_lifecycle.py` المصادر ويقارنه بجدول التقاعد المنشور على Learn. يصدر تحذيرًا قبل التقاعد بـ180 يومًا، ويفشل
  قبل 60 يومًا، أو بعد تقاعد النموذج. تُستثنى النماذج التي تحظرها الدورة.
  اختبار الدخان
- **يمكنه استدعاء عملية استضافة موجودة، أو:** `.github/workflows/smoke-test-hosted-agent.yml` موجّه افتراضي، أو نشر مشغّل مُدار
  على (`workflow_dispatch` ، باستخدام OIDC `main`. لا تتطلب فحوصات طلبات السحب بيانات اعتماد Azure أو عمليات نشر. أما درس استضافة AKS).
  (الدرس 8)
  (فيُغطّى دون اتصال فقط: باختبارات الوحدة و) . `azd ai agent doctor --local-only`.

يكتشف CI تلقائيًا ملفات `.py` وتعريفات `azure.yaml` ، لذا تُغطّى العينات الجديدة من دون تعديل سير العمل. وتتطلب مجموعة اختبارات جديدة
في (مجلد `tests/` بجوار `requirements.txt`) إدخالًا واحدًا في
`python-samples` المصفوفة؛ يفشل اختبار العقد إلى أن يُضاف. لا تُودع تعليمات برمجية تفشل
`py_compile`.

## اصطلاحات الإيداع

- اكتب إيداعات محددة النطاق برسائل واضحة بصيغة الأمر.
- أدرج تذييل المؤلف المشارك في الإيداعات التي ساعد فيها وكيل:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- لا ترفع إلى المستودع ذاكرات التخزين المؤقت المُنشأة أو البيئات الافتراضية أو ملفات `.env` ، (فكلها مستبعدة من تتبع git.).

## مواضع إجراء تغييرات محددة

| التغيير | الموقع |
|--------|----------|
| سرد الدورة / نص الدرس | `lesson-*/README.md` (المصدر فقط — لا تعدّل مطلقًا `translations/`) |
| التعليمات البرمجية القابلة للتشغيل | `lesson-*/**.py`, `setup_vector_store.py` |
| التبعيات | `requirements.txt` الملفات (أبقِ الإصدارات مثبّتة). يفتح Dependabot تحديثات أسبوعية مجمّعة؛ فلا تدمجها إلا بعد اجتياز سير عمل التحقق الخاص بالدورة |
| توثيق متغيرات البيئة | `.env.example`وتوثيق على مستوى الدرس `.env.example` |
| CI / الفحص الثابت | `.github/workflows/` |
| مهارات الدورة لمساعدي الذكاء الاصطناعي | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->