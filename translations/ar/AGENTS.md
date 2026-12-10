# AGENTS.md

إرشادات لوكلاء البرمجة بالذكاء الاصطناعي (والمساهمين البشريين) الذين يعملون في هذا المستودع. إذا كنت وكيلاً
آليًا يجري تغييرات هنا، فاقرأ هذا الملف أولاً واتبع إرشاداته.

## ما هذا المستودع

**بناء وكلاء الذكاء الاصطناعي من الصفر إلى الإنتاج** هو مقرر تعليمي من Microsoft. يعلّم المطورين
تصميم وكلاء الذكاء الاصطناعي وبناءهم وتقييمهم ونشرهم وتشغيلهم على **Microsoft Foundry** باستخدام
**Microsoft Agent Framework (MAF)**. المحتوى منظّم كسلسلة من الدروس، يضم كل منها
`README.md` وعينات Python قابلة للتشغيل.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

مستندات الجذر: `README.md` (ابدأ من هنا), `MIGRATION-GUIDE.md` (تفاصيل ترحيل SDK), `CHANGELOG.md`.

## القواعد الذهبية

1. **لا تضع الأسرار في المستودع مطلقًا.** لا يُتتبَّع سوى `*.env.example` ملفات؛ أما ملفات `.env` فهي مستثناة من تتبع Git. لا تضع نقاط النهاية أو المفاتيح أو الرموز أو سلاسل الاتصال مباشرةً في العينات أو المستندات.
   وتُستثنى من تتبع Git. لا تضع نقاط النهاية أو المفاتيح أو الرموز أو سلاسل الاتصال مباشرةً في العينات أو المستندات.
2. **لا تعدّل `translations/` أو `translated_images/`.** يُنشئها تلقائيًا إجراء GitHub للترجمة. لا تعدّلها يدويًا مطلقًا؛ أجرِ التغييرات على المصدر في ملفات الدروس الموجودة في المستوى الأعلى فقط.
   إجراء GitHub للترجمة. لا تعدّلها يدويًا مطلقًا؛ أجرِ التغييرات على المصدر في ملفات الدروس الموجودة في المستوى الأعلى
   فقط.
3. **لا تستخدم نماذج متوقفة.** استخدم **`gpt-5.1`** للمحادثة/للتقييم و **`gpt-5-codex`** للبرمجة.
   لا **تُدخل** نماذج `gpt-4o`, `gpt-4.1`، أو أي نموذج متقاعد، ولا تستخدم *GitHub Models*
   (الذي سيتوقف في 30 يوليو 2026) — تُقدَّم جميع النماذج عبر Microsoft Foundry.
4. **استخدم واجهة SDK الحالية.** تستهدف العينات `agent-framework` (المثبت في `requirements.txt`)
   مع `FoundryChatClient` وواجهة **Responses API**. لا تُعِد استخدام واجهات
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` القديمة.
5. **حافظ على حداثة المصطلحات**: *Microsoft Foundry* (وليس "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## الإعداد

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

المتطلبات: **Python 3.12+**, و **Azure CLI**, والوصول إلى مشروع **Microsoft Foundry** مع
نموذج من سلسلة GPT-5 منشور. يسرد ملف README لكل درس متطلباته المسبقة ومتغيرات البيئة
التي يحتاج إليها (راجع على مستوى الدرس `.env.example` إن وُجد).

## تشغيل العينات

تشغّل معظم عينات الدرس 2 واجهة **DevUI** محلية على منفذ مخصص (مثلًا 8090–8096)؛ أما
الخادم في الدرس 7 فيستمع على المنفذ 9000. تحقّق من سلسلة التوثيق في كل عينة/ومن ملف README لمعرفة الأمر الدقيق
والمنفذ. وبما أن العينات تستدعي نقاط نهاية Foundry مباشرة، فإنها تحتاج إلى `.env` صالح و `az login`.

## التحقق من التغييرات

لا توجد مجموعة اختبارات وحدات؛ فالتحقق ثابت ومباشر:

- **اجتياز الفحص الثابت (شرطٌ قبل الإيداع):** ترجم كل عينة برمجيًا إلى بايت كود.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  في Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **روابط Markdown:** تشغّل مهمة CI `static` إجراء `markdown-link-check`
  (التحقق من الإعداد: `.github/workflows/markdown-link-check-config.json`)تحقّق من أن الروابط الخارجية الجديدة
  تعمل وتعيد (HTTP 200).
- **اختبار التحقق السريع:** `.github/workflows/smoke-test-hosted-agent.yml` يشغّل إجراء اختبار AI Smoke Test
  على وكيل مستضاف منشور (`workflow_dispatch`، وOIDC). تتطلب عمليات تشغيل الوكلاء مباشرةً إمكانية الوصول إلى Azure.

مهمة CI (`static` تكتشف تلقائيًا) تكتشف تلقائيًا `.py` الملفات، لذا تُغطّى العينات الجديدة دون تعديل
سير العمل. لا تضع في المستودع شيفرةً لا تجتاز `py_compile`.

## اصطلاحات الإيداع

- اكتب عمليات إيداع مركّزة برسائل واضحة بصيغة الأمر.
- أضف تذييل المؤلف المشارك إلى عمليات الإيداع التي ساعد فيها وكيل:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- لا تضع في المستودع ذاكرات التخزين المؤقت المُنشأة أو البيئات الافتراضية أو `.env` الملفات (فكلها مستثناة من تتبع Git.).

## مواضع إجراء تغييرات محددة

| التغيير | الموقع |
|--------|----------|
| سرد المقرر / نص الدرس | `lesson-*/README.md` (المصدر فقط — لا تعدّل أبدًا `translations/`) |
| الشيفرة القابلة للتشغيل | `lesson-*/**.py`, `setup_vector_store.py` |
| التبعيات | `requirements.txt` (ثبّت الإصدارات) |
| توثيق متغيرات البيئة | `.env.example`، على مستوى الدرس `.env.example` |
| CI / الفحص الثابت | `.github/workflows/` |
| مهارات المقرر لمساعدي الذكاء الاصطناعي | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->