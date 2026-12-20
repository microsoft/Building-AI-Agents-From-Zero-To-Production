# AGENTS.md

إرشادات لوكلاء البرمجة بالذكاء الاصطناعي (والمساهمين البشريين) العاملين في هذا المستودع. إذا كنت
وكيلاً آلياً يُجري تغييرات هنا، فاقرأ هذا الملف أولاً واتبع تعليماته.

## ما هذا المستودع؟

**بناء وكلاء الذكاء الاصطناعي من الصفر إلى مرحلة الإنتاج** دورة تعليمية من Microsoft. وهي تعلّم المطورين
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

## القواعد الذهبية

1. **لا تُضمّن أسراراً في الالتزامات.** لا تُتتبّع سوى `*.env.example` ؛ أما الملفات الحقيقية `.env` فتكون
   مستثناة من Git. لا تضع نقاط النهاية أو المفاتيح أو الرموز المميزة أو سلاسل الاتصال بشكل ثابت في العينات أو المستندات.
2. **لا تعدّل `translations/` أو `translated_images/`.** تُنشأ هذه الملفات تلقائياً بواسطة
   إجراء ترجمة GitHub. لا تعدّلها يدوياً أبداً؛ أجرِ تغييرات المصدر في ملفات الدروس ذات المستوى الأعلى
   فقط.
3. **لا تستخدم نماذج متقاعدة.** استخدم **`gpt-5.1`** للمحادثة/للتقييم و **`gpt-5-codex`** للبرمجة.
   لا **تُدخل** استخدام `gpt-4o`, `gpt-4.1`أو أي نموذج متقاعد، ولا تستخدم *GitHub Models*
   (أُحيلت إلى التقاعد في 30 يوليو 2026) — تُقدَّم جميع النماذج عبر Microsoft Foundry. وتتقاعد النماذج وفقاً لجدول
   [التقاعد المنشور على Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   اعتباراً من 10 ديسمبر 2026، يتقاعد `gpt-5-codex` في 17 مارس 2027 و `gpt-5.1` في 13 يوليو 2027. ويحذّر التشغيل الأسبوعي قبل 180 يوماً
   `check_model_lifecycle.py` ويُخفق قبل 60 يوماً. عند حدوث ذلك، انشر
   البديل، وغيّر الإعدادات الافتراضية وملفات `.env.example` معاً، وكذلك `azure.yaml` المستندات، وأعد إجراء
   الفحوصات الحية للدروس قبل الدمج.
4. **استخدم واجهة SDK الحالية.** تستهدف العينات حزم مكوّنات Agent Framework المثبّتة في `requirements.txt`
   باستخدام `FoundryChatClient` وواجهة **Responses API**. لا تُعِد استخدام أنماط
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` القديمة.
5. **حافظ على حداثة المصطلحات**: *Microsoft Foundry* (وليس «Azure AI Foundry»), *Microsoft Agent
   Framework*, *الوكلاء المستضافون*, *مضيفو الإمكانات*, *Microsoft Toolbox*, *MCP / MCP المستضاف*, *A2A*,
   *وكيل مستضاف على مجموعة AKS الخاصة بك (إحضار AKS الخاص بك، إصدار أولي)*.

## الإعداد

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

المتطلبات: **Python 3.12+**, و **Azure CLI**, وإمكانية الوصول إلى مشروع **Microsoft Foundry** يحتوي
على نموذج من سلسلة GPT-5 منشور. يسرد ملف README لكل درس متطلباته المسبقة ومتغيرات البيئة
التي يحتاج إليها (راجع ملف `.env.example` على مستوى الدرس، إن وُجد).

## تشغيل العينات

تشغّل معظم عينات الدرس 2 واجهة **DevUI** محلية على منفذ مخصّص (مثل 8090–8096)؛ ويستمع خادم A2A
في الدرس 7 على المنفذ 9000. تحقّق من سلسلة توثيق كل عينة/في ملف README لمعرفة الأمر الدقيق
والمنفذ. نظراً إلى أن العينات تستدعي نقاط نهاية Foundry مباشرة، فهي تحتاج إلى `.env` و `az login`.

## التحقق من صحة التغييرات

استخدم [أوامر التحقق الواردة في ملف README](./README.md#validate-the-samples).
شغّل كل مجموعة اختبارات تعاقدية لـ Python في البيئة الخاصة بها `requirements.txt`.

- **بوابة الفحوصات الثابتة (يجب اجتيازها قبل الالتزام):** تحقّق من صحة الصياغة البرمجية لكل عينة.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  في Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **روابط Markdown:** يفحص CI كل ملفات Markdown المصدرية باستخدام lychee. تحقّق من المراسي المحلية دون اتصال
  ومن الروابط العامة باستخدام `.github/lychee.toml`.
- **اختبارات التحقق التعاقدي دون اتصال:** `tests/test_repository_contracts.py` تُخفق عملية البناء إذا كان إعداد azd
  `azure.yaml` يشير إلى مشروع أو نقطة دخول أو Dockerfile غير موجود، أو يقرأ متغيراً لا يوثّقه أي ملف README أو
  `.env.example` ملف توثيق، أو إذا كانت مجموعة اختبارات غير مدرجة في مصفوفة CI. كما تفحص المصادر بحثاً عن
  النماذج المتقاعدة والعملاء القديمة ونقاط نهاية GitHub Models والمعرّفات الحية أو الأسرار. وتذكر رسائلها
  اسم الملف والقاعدة، ولا تذكر أبداً القيمة المطابقة.
- **تعريفات azd والأوامر الموثّقة:** تقوم `manifests` مهمة CI بتثبيت إضافات azd المدرجة
  في `.github/azd-extensions.txt`وتشغّل `azd ai agent doctor --local-only` كل `azure.yaml` ما
  تعثر عليه، وتشغّل `python .github/scripts/check_azd_docs.py`الذي يتحقق من أمثلة Markdown و
  وإجراءات GitHub `run:` للتأكد من عدم وجود `azd` أوامر أو أوامر فرعية أو خيارات غير متوفرة في
  CLI المثبّت. تستخدم طلبات السحب إصدارات azd و
  الإضافات المثبّتة؛ كما يشغّل الجدول الأسبوعي أحدث إصدار (`azd ext install
  microsoft.foundry`)حتى يظهر أي تغيير من الجهة المورّدة هناك قبل وصوله إلى المتعلمين. أضف
  `docs-check: skip` في السطر السابق لمقطع التعليمات البرمجية لاستثناء مثال مقصود لأمر متقاعد.
  محلياً، ثبّت الإضافات نفسها، ثم شغّل البرنامج النصي من جذر المستودع.
- **دورة حياة النموذج:** وفق الجدول الأسبوعي وعند التشغيل اليدوي (وليس عند فتح طلبات السحب، لأنه يقرأ
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ويعثر على كل اسم نموذج مستخدم في
  المصادر ويقارنه بجدول التقاعد في Learn. ويصدر تحذيراً قبل 180 يوماً من التقاعد، ويُخفق قبل
  60 يوماً من التقاعد أو عند تقاعد النموذج. ويتم تجاهل النماذج التي تحظرها الدورة التعليمية.
- **اختبار التحقق السريع:** `.github/workflows/smoke-test-hosted-agent.yml` يمكنه استدعاء نشر مستضاف موجود، أو
  موجّه افتراضي، أو نشر مُدار لأداة الاختبار (`workflow_dispatch` على `main`، عبر OIDC).
  لا تتطلب فحوصات طلبات السحب بيانات اعتماد Azure أو عمليات نشر. ويُغطّى درس استضافة AKS
  (الدرس 8) دون اتصال فقط: باختبارات الوحدات و `azd ai agent doctor --local-only`.

يكتشف CI تلقائياً ملفات `.py` العينات وتعريفات `azure.yaml` ، لذا تشمل التغطية العينات الجديدة دون الحاجة إلى تعديل
سير العمل. وتتطلب مجموعة الاختبارات الجديدة (إدخالاً في `tests/` المجلد المجاور لـ `requirements.txt`) المصفوفة؛
`python-samples` ويُخفق الاختبار التعاقدي إلى أن يُضاف الإدخال. لا تلتزم بشيفرة تُخفق في
`py_compile`.

## قواعد الالتزام

- اكتب التزامات محددة برسائل واضحة بصيغة الأمر.
- أضف سطر المؤلف المشارك إلى الالتزامات التي أُنجزت بمساعدة وكيل:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- لا تلتزم بذاكرات التخزين المؤقت المُنشأة أو البيئات الافتراضية أو ملفات `.env` البيئة (فكلها مستثناة من Git).

## أين تُجري تغييرات محددة

| التغيير | الموقع |
|--------|----------|
| محتوى الدورة التعليمية / نص الدرس | `lesson-*/README.md` (في المصدر فقط — لا تعدّل أبداً `translations/`) |
| الشيفرة القابلة للتشغيل | `lesson-*/**.py`, `setup_vector_store.py` |
| التبعيات | `requirements.txt` الملفات (أبقِ الإصدارات مثبّتة). يفتح Dependabot تحديثات أسبوعية مجمّعة؛ ولا تدمجها إلا بعد اجتياز سير عمل التحقق للدورة التعليمية |
| توثيق متغيرات البيئة | `.env.example`على مستوى الدرس، `.env.example` |
| بوابة الفحوصات الثابتة في CI / الفحوصات الثابتة | `.github/workflows/` |
| مهارات الدورة التعليمية لمساعدي الذكاء الاصطناعي | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->