# درس ۴: استقرار عامل با عامل‌های میزبانی‌شده Microsoft Foundry + ChatKit

این درس نشان می‌دهد چگونه یک عاملِ استفاده‌کننده از ابزار را به‌صورت عامل میزبانی‌شده در Microsoft Foundry مستقر کنید و یک رابط کاربری مبتنی بر ChatKit برای تعامل با آن بسازید.

## معماری

عامل میزبانی‌شده یک **تک‌عامل `DevOnboardingAgent`** (که روی `gpt-5.1`) اجرا می‌شود و با استفاده از دو ابزار میزبانی‌شده به پرسش‌های آشنایی توسعه‌دهندگان با سازمان پاسخ می‌دهد: یک ابزار **جست‌وجوی فایل** روی مخزن برداری دایرکتوری کارکنان، و ابزار **MCP مایکروسافت لرن** رابط کاربری React مبتنی بر ChatKit با یک بک‌اند FastAPI ارتباط می‌گیرد و بک‌اند از طریق Foundry با عامل تماس می‌گیرد، با استفاده از **Responses API**.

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

## پیش‌نیازها

1. **پروژه Microsoft Foundry** در منطقه‌ای که از عامل‌های میزبانی‌شده و ابزارهای مورد استفاده‌تان پشتیبانی می‌کند
   (منطقه North Central US نمونهٔ این دوره است؛ [دسترسی کنونی](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** احراز هویت‌شده (`az login`)
3. **Azure Developer CLI** (`azd`) به‌همراه افزونهٔ Microsoft Foundry برای استقرار پیشنهادی
4. **Python 3.13** برای محیط اجرای میزبانی‌شده (ChatKit از Python 3.12 نیز پشتیبانی می‌کند)، و **Node.js 22.12+** برای Vite
5. یک `gpt-5.1` استقرار و یک مخزن برداری دایرکتوری کارکنان **در همان پروژه**. در صورت نیاز از [اسکریپت راه‌اندازی مخزن برداری دوره](../../../setup_vector_store.py) استفاده کنید.
6. نقش **مدیر پروژه Foundry** برای استقرار، و دسترسی مناسب به مدل و ابزارها برای هویت عامل. ببینید [مجوزهای عامل میزبانی‌شده](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## شروع سریع

> **چرا عامل میزبانی‌شده؟?** یک عامل مبتنی بر اعلان به Foundry امکان می‌دهد پیکربندی‌ای از مدل، دستورالعمل‌ها
> و ابزارهای پشتیبانی‌شده را اجرا کند؛ عامل میزبانی‌شده کد و چارچوب خودتان را اجرا می‌کند.
> در این دوره، مالکیت هماهنگ‌سازی Microsoft Agent Framework، وابستگی‌ها و تحویل‌های آتی حفظ می‌شود
> و در همین حال Foundry میزبانی را مدیریت می‌کند.
> استقرار زیر با یک عامل آشنایی با سازمانِ استفاده‌کننده از ابزار آغاز می‌شود، نه جریان کاری کامل چندعاملی
> درس‌های ۲ تا ۳.
> پیش از انتخاب محیط اجرا برای سناریوی خود، [انتخاب نوع عامل در درس ۱](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> را دوباره بررسی کنید.

### ۱. تنظیم متغیرهای محیطی

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### ۲. استقرار عامل میزبانی‌شده

**گزینهٔ الف: استقرار کد منبع با `azd` (پیشنهاد می‌شود؛ نیازی به Docker یا رجیستری نیست).** از
`lesson-4-agentdeployment`شروع کنید. مانیفست از پروژه و مدل موجود استفاده می‌کند؛ فقط برای اجرای این نمونه
پروژهٔ تازه‌ای نسازید. با `azd` نسخهٔ 1.40.2 و افزونهٔ `azure.ai.agents` 1.3.1
Microsoft Foundry، الگوی غیرتعاملی Python به‌طور پیش‌فرض روی استقرار کد تنظیم می‌شود. در اینجا الگو
از پیش همین گزینه را انتخاب کرده است: `codeConfiguration` Python 3.13 را مشخص می‌کند و `main.py`. `azd deploy` کد منبع را
برای ساخت از راه دور بارگذاری می‌کند؛ فایل Dockerfile مجاور را **نمی‌سازد** . فایل
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) سرویس، محیط مجازی، `.env` فایل‌ها و
دیگر مصنوعات محلی را از بارگذاری حذف می‌کند. استقرارها و فراخوانی‌ها ممکن است هزینه داشته باشند.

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

برای `init`از یک پوشهٔ مقصد تازه استفاده کنید؛ دستورهای بعدی را اجرا کنید `azd` و تغییرات عامل را در همان کپی
مقداردهی اولیه‌شده انجام دهید. از **شناسهٔ منبع** پروژه برای `--project-id`استفاده کنید، نه از نشانی پایانهٔ API آن.
استقرار، متغیر `azd` محیط را می‌خواند، **نه** درس شما را `.env`. Foundry متغیرهای `FOUNDRY_PROJECT_ENDPOINT`;
مدل و مخزن برداری را از مانیفست دریافت می‌کند. صبر کنید تا نسخهٔ شما وضعیت
**فعال**, را نشان دهد، سپس در درس مقدار `HOSTED_AGENT_NAME` را تنظیم کنید `.env` تا برابر با **نام عامل مستقرشده**
موجود در `show`باشد. استفادهٔ مجدد از نام عامل شخص دیگری، نسخه‌ای از عامل او ایجاد می‌کند.
برای بررسی نقطهٔ پایانی، فایل‌های نشست و گزارش‌ها، ببینید [مدیریت یک عامل میزبانی‌شدهٔ مستقرشده
عامل](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
همچنین ببینید [میزبانی با Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**گزینهٔ ب: ثبت کانتینر Linux خودتان.** از یک رجیستری موجود استفاده کنید. باید مجوز ارسال داشته باشید
و هویت مدیریت‌شدهٔ پروژهٔ Foundry باید مجوز **AcrPull** (یا **خوانندهٔ مخزن Container Registry
را داشته باشد** در یک رجیستری دارای ABAC). ببینید [الزامات و مجوزهای کانتینر](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
در درس مقدار `IMAGE_URI` را تنظیم کنید `.env` تا نشانی سرور ورود به رجیستری، مخزن و یک برچسب یکتا باشد.
از `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

، Foundry هر نسخهٔ ثبت‌شده را به‌طور خودکار آماده‌سازی می‌کند. فایل اختیاری [Bicep رجیستری](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
فقط یک ACR و گروه منابع ایجاد می‌کند؛ Foundry را پیکربندی نمی‌کند و نقش‌های رجیستری را هم اختصاص نمی‌دهد.

### ۳. راه‌اندازی بک‌اند ChatKit

در یک **پایانهٔ تازه در ریشهٔ مخزن**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

سرور این موارد را بارگذاری می‌کند `../.env`. برای بررسی آماده‌به‌کاری محلی، به `http://127.0.0.1:8001/health` مراجعه کنید
بدون تماس با Foundry. هنگام ارسال پیام، سرور از هویت توسعه‌دهندهٔ شما و نسخهٔ پیش‌فرض عامل نام‌برده استفاده می‌کند
. ChatKit رونوشت محلی خود را در SQLite نگه می‌دارد و پیام‌های اخیر را
همراه هر نوبت ارسال می‌کند.

### ۴. راه‌اندازی رابط کاربری ChatKit

در یک **پایانهٔ تازهٔ دیگر در ریشهٔ مخزن**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

این نشانی را باز کنید `http://localhost:3000`. Vite درخواست‌ها را به `/chatkit` پراکسی می‌کند `127.0.0.1:8001`؛ اگر
درگاه بک‌اند را تغییر دادید، هنگام راه‌اندازی Vite مقدار `BACKEND_URL` را تنظیم کنید. هر دو سرور، نمونه‌های محلی **تک‌کاربره**.
هستند. پراکسی یا بک‌اند را در معرض کاربران دیگر قرار ندهید. محیط عملیاتی به احراز هویت، زمینهٔ مخزن مختص هر کاربر، یک مسیر
هم‌مبدأ `/chatkit` و یک مورد ثبت‌شدهٔ عمومی `VITE_CHATKIT_API_DOMAIN_KEY`
در زمان ساخت رابط کاربری نیاز دارد. مرورگر نیز باید به CDN مربوط به OpenAI ChatKit دسترسی داشته باشد.

### ۵. آزمایش برنامه

این نشانی را `http://localhost:3000` در مرورگر باز کنید و این پرس‌وجوها را امتحان کنید:

**جست‌وجوی کارکنان:**
- «من تازه به اینجا آمده‌ام! آیا کسی در Microsoft کار کرده است؟»
- «چه کسی در Azure Functions تجربه دارد؟»

**منابع یادگیری:**
- «یک مسیر یادگیری برای Kubernetes ایجاد کن»
- «برای معماری ابری چه گواهی‌نامه‌هایی را دنبال کنم؟»

**کمک برنامه‌نویسی:**
- «برای اتصال به CosmosDB کمکم کن کد Python بنویسم»
- «نحوهٔ ایجاد یک Azure Function را نشانم بده»

**پرسش‌هایی که دو ابزار را دربرمی‌گیرند:**
- «به‌عنوان مهندس ابر کارم را شروع می‌کنم. با چه کسی ارتباط بگیرم و چه چیزی یاد بگیرم؟»

## ساختار پروژه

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

## عامل و ابزارهای آن

عامل میزبانی‌شده یک **عامل منفرد** (`DevOnboardingAgent`است که در `hosted-agent/main.py`) تعریف شده و سه حوزهٔ آشنایی با سازمان را مدیریت می‌کند. به‌جای هماهنگ‌سازی عامل‌های فرعی جداگانه، هر قابلیت را به‌صورت ابزاری در دسترس می‌گذارد (یا مستقیماً به مدل متکی است):

| قابلیت | نحوهٔ مدیریت | ابزار |
|-----------|------------------|------|
| **جست‌وجوی کارکنان و ارتباط‌گیری** | جست‌وجوی فایل میزبانی‌شدهٔ Foundry روی مخزن برداری دایرکتوری کارکنان | `client.get_file_search_tool(vector_store_ids=[...])` |
| **یادگیری و آموزش** | سرور MCP مایکروسافت لرن (ابزار MCP میزبانی‌شده) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **کمک برنامه‌نویسی** | به‌طور مستقیم توسط `gpt-5.1` مدل انجام می‌شود — بدون ابزار خارجی | — |

عامل با `Agent(client=client, ...)` ایجاد و روی درگاه 8088 با
`ResponsesHostServer(agent).run()`ارائه می‌شود. مبدل میزبان، تاریخچهٔ Responses را مدیریت می‌کند؛ کلاینت مدل داخلی
نیز رونوشت تکراری ذخیره نمی‌کند.

> **یادداشت طراحی.** در نسخه‌های پیشین این درس از یک `HandoffBuilder` جریان کاری چندعاملی (تریاژ ← متخصصان)استفاده می‌شد. عامل نهایی‌شده، عاملی منفرد و استفاده‌کننده از ابزار است که استقرار و استدلال دربارهٔ آن برای پرسش‌وپاسخ‌های آشنایی با سازمان ساده‌تر است. برای نمونه‌ای از هماهنگ‌سازی و تحویل میان عامل‌های متعدد، درس ۲ و درس ۳ را ببینید.

## آزمایش سریع عامل میزبانی‌شده (دروازهٔ CI)

استقرار موفق یک عامل میزبانی‌شده فقط ثابت می‌کند که صفحهٔ کنترل،
تعریف را پذیرفته است — اما **ثابت** نمی‌کند که عامل واقعاً پاسخ می‌دهد. وابستگیِ مفقود،
مسیریابی نادرست مدل یا اتصال منقضی‌شده می‌تواند عاملی سبز اما خاموش به‌جا بگذارد.

این درس یک **آزمایش دود** سبک ارائه می‌کند که به‌عنوان دروازه‌ای سریع و کم‌هزینه پس از استقرار
عمل می‌کند. این آزمایش از [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action برای ارسال درخواست‌های POST حاوی اعلان به پایانهٔ **Responses** عامل Foundry
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
و بررسی متن بازگشتی استفاده می‌کند. این آزمون استقرارهای خراب، پس‌رفت‌های احراز هویت،
انحراف اعلان سیستمی و خرابی رشته‌بندی را در چند ثانیه شناسایی می‌کند.

> آزمایش‌های دود **جایگزین** ارزیابی‌های کامل درس ۳
> [نیستند](../lesson-3-agent-evals/README.md) — بلکه مکمل آن‌ها هستند. آزمایش‌های دود به این پرسش پاسخ می‌دهند که
> آیا *"عامل در دسترس است، پاسخ می‌دهد و انتظارات پایهٔ اعلان را رعایت می‌کند?"*;
> ؛ ارزیابی‌ها می‌پرسند *"پاسخ تا چه اندازه خوب است?"*. . این دروازهٔ کم‌هزینه را هنگام هر استقرار اجرا کنید.

### چه مواردی آزمایش می‌شوند

فهرست آزمون‌ها در [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
قرار دارد و سه حوزهٔ عامل، پیروی از اعلان و رشته‌بندی چندنوبتی را آزمایش می‌کند:

| آزمون | آنچه بررسی می‌کند |
|------|------------------|
| `reachability` | عامل پاسخی غیرخالی و مرتبط با موضوع برمی‌گرداند |
| `employee-search` | حوزهٔ جست‌وجوی فایل پاسخی سالم برمی‌گرداند `200` (پاسخ وابسته به داده است) |
| `learning-path` | حوزهٔ یادگیری موضوع را بازتاب می‌دهد و پاسخی به‌شکل مسیر یادگیری تولید می‌کند |
| `coding-assistance` | حوزهٔ برنامه‌نویسی پاسخی به‌شکل کد Python برمی‌گرداند |
| `prompt-adherence-offtopic` | پاسخ از اصطلاح‌های مشخص مربوط به دستور پخت کیک پرهیز می‌کند؛ این یک شاخص جایگزین است، نه ارزیابی کیفیت |
| `threading-turn-1/2` | وضعیت گفتگو با استفاده از `previous_response_id` |

### در نوبت‌های پیاپی حفظ می‌شود

آن را در CI اجرا کنید [جریان کاری اعتبارسنجی دورهٔ Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
رفتار Python، ساخت رابط کاربری، بسته‌بندی استقرار و مستندات را بدون نیاز به حساب Azure بررسی می‌کند. برای فرمان‌های محلی،
ببینید [اعتبارسنجی نمونه‌ها](../README.md#validate-the-samples) .
آزمایش دود متصل به Azure جداگانه است: در Actions، گزینهٔ **اعتبارسنجی دورهٔ Foundry → اجرای
جریان کاری** را انتخاب کنید `main`، مورد `hosted` را برگزینید و آن را به یک عامل موجود ارجاع دهید. این کار اعلان‌های هزینه‌دار ارسال می‌کند؛
منابعی را مستقر نمی‌کند.

متغیرهای **مخزن** و **اسرار** زیر را برای کار آزمایش دود پیکربندی کنید:

| نوع | نام | مقدار |
|------|------|-------|
| متغیر | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| متغیر | `HOSTED_AGENT_NAME` | نام عامل مستقرشده (برای مثال `dev-onboarding` — باید با استقرار شما مطابقت داشته باشد) |
| راز | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | هویت فدراتیو OIDC برای `azure/login` |

هویت اجراکننده به نقش **کاربر Foundry** در محدودهٔ **پروژهٔ Foundry** برای این
نمونه و عملیات Responses و گفتگو نیاز دارد. نام این نقش قبلاً **کاربر Azure AI**;
بود؛ شناسهٔ نقش آن تغییری نکرده است. هنگام تغییر نام، از شناسهٔ نقش استفاده کنید:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### اجرای محلی

می‌توانید همین فهرست آزمون را پیش از ارسال تغییرات اجرا کنید. توکن صفحهٔ داده را با محدودهٔ
`https://ai.azure.com/` مناسب دریافت کنید و اجراکننده را به استقرار خود ارجاع دهید:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

کدهای خروج: `0` همه موفق بودند، `1` یک گزاره ناموفق بود، `2` خطای اجراکننده (فهرست آزمون نامعتبر / توکن).

## موارد اعتبارسنجی‌شده

در ۱۰ دسامبر ۲۰۲۶ با یک پروژهٔ آزمایشی Microsoft Foundry و یک استقرار `gpt-5.1` بررسی شد.

| مرحله | نتیجه |
|------|--------|
| `setup_vector_store.py` منتظر نمایه‌سازی می‌ماند، سپس عامل به پرسش‌های مربوط به دایرکتوری کارکنان پاسخ می‌دهد | اجرای زنده |
| اجرای عامل میزبانی‌شده به‌صورت محلی: پاسخ مستندشده از دایرکتوری و پاسخ برنامه‌نویسی | اجرای زنده |
| استقرار کد منبعِ گزینهٔ الف، `show`, `doctor`دو فراخوانی در یک نشست که نوبت نخست را به یاد می‌آورند | اجرای زنده با نسخهٔ پیشین افزونهٔ `azure.ai.agents` Microsoft Foundry (بتا.۲۲) و دوباره با `azd` نسخهٔ 1.40.2 و `azure.ai.agents` 1.3.1 |
| موارد آزمایش دود در `hosted-agent/tests/smoke-tests.json` روی عامل مستقرشده | اجرای نخست ۶ مورد از ۷ مورد را با موفقیت گذراند، زیرا عامل به درخواستی خارج از موضوع پاسخ داد. دستورالعمل‌های تعیین محدوده در `main.py` سخت‌گیرانه‌تر شدند و اجرای دوباره پس از آن، در هر دو زنجیرهٔ ابزار ۷ مورد از ۷ مورد را با موفقیت گذراند |
| بک‌اند ChatKit در برابر عامل مستقرشده: پاسخ جریانی، بازپخش گفتگو پس از راه‌اندازی مجدد | فقط با نسخهٔ پیشین افزونه اجرای زنده شد. رابط کاربری ساخته شد، اما در مرورگر آزمایش نشد |
| `azd ai agent delete --force` | اجرای زنده؛ عامل و نسخه‌هایش حذف شدند |
| آزمون‌های آفلاین (`hosted-agent` 2, `chatkit-server` 4)، ساخت کانتینر و `/readiness` پروب | آزمون‌ها و ساخت کانتینر به‌صورت محلی با موفقیت انجام می‌شوند؛ `/readiness` پاسخ HTTP 200 برمی‌گرداند و بررسی سلامت Docker هم با موفقیت انجام می‌شود. این موارد به‌عنوان بررسی‌های CI درخواست‌های ادغام پیکربندی شده‌اند؛ گردش‌کار بازنویسی‌شده هنوز در GitHub اجرا نشده است |

**اجرا نشده:** گزینه B (`deploy.py` بارگذاری در رجیستری خودتان و ثبت تصویر)، کار
کار دستی آزمایشی GitHub Actions و ساخت کانتینر CI میزبانی‌شده در GitHub.

## عیب‌یابی

### عامل پاسخ نمی‌دهد
- بررسی کنید که عامل میزبانی‌شده در Microsoft Foundry مستقر و در حال اجرا باشد
- بررسی کنید که `HOSTED_AGENT_NAME` با استقرار شما مطابقت داشته باشد و نسخه‌ای از آن **فعال باشد**

### خطاهای مخزن برداری
- مطمئن شوید که `VECTOR_STORE_ID` به‌درستی تنظیم شده است
- بررسی کنید که مخزن برداری شامل داده‌های کارمندان باشد

### خطاهای احراز هویت
- اجرا کنید `az login` تا اعتبارنامه‌ها را تازه‌سازی کنید
- مطمئن شوید که به پروژه Microsoft Foundry دسترسی دارید

## منابع

- [عامل‌های میزبانی‌شده Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [نمونه‌های خودمیزبان OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [آزمایش دودزای عامل‌های Microsoft Foundry با GitHub Actions (مقاله)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [نمای کلی Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [عامل‌های مبتنی بر اعلان در Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [استفاده از مهار Microsoft Copilot با عامل‌های مبتنی بر اعلان (پیش‌نمایش)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [معرفی مهار Microsoft Copilot و تاب‌آوری عامل‌های میزبانی‌شده](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [عامل‌های مبتنی بر مهار Microsoft Copilot در Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [مقایسه عامل‌های اعلانی و موتور سفارشی برای Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [یکپارچه‌سازی Microsoft Agent Framework با Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [کنترل دسترسی مبتنی بر نقش در Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## گام‌های بعدی

برای یک **عامل آزمایشی اختصاصی**, اجرا کنید `azd ai agent show --output json` در نسخهٔ مقداردهی‌شده
و پیش از اجرا، نام آن را تأیید کنید `azd ai agent delete --force`. این کار همهٔ **نسخه‌ها**
را حذف می‌کند و نشست‌های عامل را پایان می‌دهد. هر گفت‌وگوی آزمایشی، مخزن برداری فهرست کارکنان
مخزن برداری **و فایل منبع جداگانه بارگذاری‌شدهٔ آن را حذف کنید** فقط در صورتی که آن‌ها را برای این تمرین ایجاد کرده‌اید.
هر تصویری را که ایجاد کرده‌اید حذف کنید. یک گروه منابع آزمایشگاهی اختصاصی را
فقط پس از اطمینان از اینکه هیچ پروژه، مدل یا دادهٔ مشترکی در آن نیست حذف کنید. سرورهای محلی را متوقف کنید و
حذف کنید `chatkit-server/chatkit_onboarding.db` اگر دیگر به رونوشت آن نیاز ندارید.

عامل شما روی زیرساخت مدیریت‌شده توسط Microsoft اجرا می‌شود. برای بردن آن به محیط عملیاتی سازمانی—
کنترل محل نگهداری داده‌های آن (حاکمیت داده، شبکه‌سازی خصوصی، استفاده از Azure خودتان
Cosmos DB / Storage / AI Search) و حاکمیت بر ابزارهای آن—ادامه دهید و
**[درس ۵: عامل‌های میزبانی‌شدهٔ عملیاتی](../lesson-5-hosted-agents-production/README.md)**, که
تفاوت اساسی میان **عامل‌های میزبانی‌شده** و **میزبان‌های قابلیت**.

پس از استقرار عامل، می‌توانید همچنین [آن را با روال‌ها طبق برنامه اجرا کنید](../lesson-10-routines/README.md)
(پیش‌نمایش) و [آن را در محیط عملیاتی پایش کنید](../lesson-12-production-monitoring/README.md).
برای محدود کردن تغییرات با آزمون‌های دودزا و ارزیابی‌ها و سپس ارتقای نسخهٔ آزمایش‌شده، ببینید
[درس ۱۳: CI/CD برای عامل‌ها](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->