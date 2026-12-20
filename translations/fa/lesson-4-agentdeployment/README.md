# درس ۴: استقرار عامل با عامل‌های میزبانی‌شده Microsoft Foundry و ChatKit

این درس نشان می‌دهد چگونه عاملی با قابلیت استفاده از ابزارها را به‌صورت عامل میزبانی‌شده در Microsoft Foundry مستقر کنید و یک فرانت‌اند مبتنی بر ChatKit بسازید تا با آن تعامل داشته باشید.

## معماری

عامل میزبانی‌شده یک **عامل منفرد `DevOnboardingAgent`** (در حال اجرا `gpt-5.1`) است که با استفاده از دو ابزار میزبانی‌شده به پرسش‌های مربوط به معارفه توسعه‌دهندگان پاسخ می‌دهد: ابزار **جست‌وجوی فایل** روی مخزن برداری فهرست کارکنان، و ابزار **MCP مایکروسافت لرن** فرانت‌اند React مبتنی بر ChatKit با یک بک‌اند FastAPI ارتباط برقرار می‌کند و آن بک‌اند از طریق Foundry، عامل را فراخوانی می‌کند؛ **API پاسخ‌ها**.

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
   (در مثال درس از منطقه North Central US استفاده شده است؛ [دسترس‌پذیری فعلی را بررسی کنید](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **‏Azure CLI** احراز هویت‌شده (`az login`)
3. **‏Azure Developer CLI** (`azd`) به‌همراه افزونه Microsoft Foundry برای استقرار پیشنهادی
4. **‏Python 3.13** برای محیط اجرای میزبانی‌شده (ChatKit از Python 3.12 هم پشتیبانی می‌کند)، و **‏Node.js 22.12+** برای Vite
5. یک `gpt-5.1` استقرار و یک مخزن برداری فهرست کارکنان **در همان پروژه**. در صورت نیاز از [اسکریپت راه‌اندازی مخزن برداری دوره](../../../setup_vector_store.py) استفاده کنید.
6. نقش **‏Foundry Project Manager** برای استقرار، و دسترسی مناسب به مدل و ابزارها برای هویت عامل. ببینید [مجوزهای عامل میزبانی‌شده](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## شروع سریع

> **چرا عامل میزبانی‌شده؟?** عامل مبتنی بر اعلان به Foundry اجازه می‌دهد پیکربندی مدل، دستورالعمل‌ها
> و ابزارهای پشتیبانی‌شده را اجرا کند؛ عامل میزبانی‌شده کد و چارچوب خودتان را اجرا می‌کند.
> در این دوره، مدیریت هماهنگ‌سازی Microsoft Agent Framework، وابستگی‌ها و واگذاری‌های آینده در اختیار شما باقی می‌ماند
> و Foundry میزبانی را مدیریت می‌کند.
> استقرار زیر با یک عامل معارفه که از یک ابزار استفاده می‌کند آغاز می‌شود، نه با گردش‌کار چندعاملی کامل
> درس‌های ۲ و ۳.
> پیش از انتخاب محیط اجرا برای سناریوی خود، دوباره به [انتخاب نوع عامل در درس ۱](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> مراجعه کنید.

### ۱. تنظیم متغیرهای محیطی

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### ۲. استقرار عامل میزبانی‌شده

**گزینهٔ الف: استقرار کد منبع با `azd` (پیشنهادی؛ نیازی به Docker یا رجیستری نیست).** از
`lesson-4-agentdeployment`شروع کنید. مانیفست از پروژه و مدل موجود استفاده می‌کند؛ فقط برای اجرای این نمونه، پروژهٔ جدیدی ایجاد نکنید. با
نسخهٔ `azd` ‏1.40.2 و `azure.ai.agents` 1.3.1
افزونه، داربست Python در حالت غیرتعاملی به‌طور پیش‌فرض استقرار مبتنی بر کد را انتخاب می‌کند. در اینجا قالب از پیش همین گزینه را انتخاب کرده است:
مشخص می‌کند که از Python 3.13 استفاده شود و `codeConfiguration` کد منبع را `main.py`. `azd deploy` برای ساخت از راه دور بارگذاری می‌کند؛
این کار **فایل Dockerfile مجاور را** نمی‌سازد. فایل
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) از محیط مجازی، `.env` فایل‌های
دیگر و موارد محلی را از بارگذاری مستثنا می‌کند. استقرارها و فراخوانی‌ها ممکن است هزینه داشته باشند.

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

برای `init`از یک پوشهٔ مقصد تازه استفاده کنید؛ دستورهای بعدی را اجرا کنید `azd` و تغییرات عامل را در همان نسخهٔ مقداردهی‌شده
انجام دهید. از **شناسهٔ منبع** پروژه برای `--project-id`استفاده کنید، نه از نقطهٔ پایانی API با HTTPS آن.
استقرار متغیرهای `azd` محیطی را می‌خواند، **نه** درس شما را. Foundry مقدارهای مدل و مخزن برداری را از مانیفست دریافت می‌کند. منتظر بمانید تا نسخهٔ شما وضعیت `.env`فعال `FOUNDRY_PROJECT_ENDPOINT`;
را گزارش کند؛ سپس در درس،
**را روی**, نام عامل مستقرشده `HOSTED_AGENT_NAME` تنظیم کنید که از `.env` به دست آمده است. استفادهٔ دوباره از نام عامل شخص دیگری، نسخه‌ای از عامل او ایجاد می‌کند. **برای بررسی نقطهٔ پایانی، فایل‌های نشست و گزارش‌ها، ببینید**
نحوهٔ کار با یک عامل میزبانی‌شدهٔ مستقرشده `show`به
مراجعه کنید. [میزبانی با Agent Framework
را ببینید](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
گزینهٔ ب: ثبت کانتینر Linux خودتان [از یک رجیستری موجود استفاده کنید. به دسترسی ارسال نیاز دارید](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**و هویت مدیریت‌شدهٔ پروژهٔ Foundry باید نقش.** ‏AcrPull
یا **‏Container Registry Repository** (‏Reader **را در رجیستری دارای ABAC داشته باشد. ببینید
الزامات و مجوزهای کانتینر** ‏Set)را در درس روی سرور ورود رجیستری، مخزن و یک برچسب یکتای رجیستری تنظیم کنید. [از](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
شروع کنید. Foundry هر نسخهٔ ثبت‌شده را به‌طور خودکار فراهم می‌کند. گزینهٔ اختیاری `IMAGE_URI` ‏registry Bicep `.env` فقط ACR و گروه منابع ایجاد می‌کند؛ Foundry را پیکربندی نمی‌کند و نقش‌های رجیستری را هم اختصاص نمی‌دهد.
۳. راه‌اندازی بک‌اند ChatKit `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

در یک [پنجرهٔ ترمینال جدید در ریشهٔ مخزن](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
سرور،

### را بارگذاری می‌کند. برای بررسی آمادگی محلی، به

مراجعه کنید **بدون فراخوانی Foundry. هنگام ارسال پیام، از هویت توسعه‌دهندهٔ شما و نسخهٔ پیش‌فرض عامل نام‌برده‌شده استفاده می‌کند. ChatKit رونوشت محلی SQLite خود را نگه می‌دارد و پیام‌های اخیر را**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

همراه هر نوبت ارسال می‌کند. `../.env`۴. راه‌اندازی فرانت‌اند ChatKit `http://127.0.0.1:8001/health` در یک پنجرهٔ ترمینال
دیگر در ریشهٔ مخزن
‏Open
را باز کنید. Vite درخواست‌ها را به

### پروکسی می‌کند

؛ اگر پورت بک‌اند را تغییر دادید، هنگام راه‌اندازی Vite، **را تنظیم کنید. هر دو سرور**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

نسخه‌های نمایشی محلی تک‌کاربره هستند. `http://localhost:3000`بک‌اند فقط درخواست‌های `/chatkit` را از مبدأ دقیق مرورگر می‌پذیرد `127.0.0.1:8001`که دارای نوع محتوای
باشند. درخواست‌هایی که مبدأ ندارند، `BACKEND_URL` دارند یا مبدأ متفاوتی دارند، از جمله فراخوانی‌های API خط فرمان بدون مبدأ، رد می‌شوند. **این بررسی‌های درخواست مرورگر، احراز هویت نیستند.**.
پروکسی یا بک‌اند را در دسترس کاربران دیگر قرار ندهید. محیط عملیاتی به احراز هویت، زمینهٔ مخزن مختص هر کاربر، `/chatkit` مسیر
`http://localhost:3000` هم‌مبدأ و یک `application/json` ثبت‌شده هنگام ساخت فرانت‌اند نیاز دارد. مرورگر همچنین باید به CDN مربوط به OpenAI ChatKit دسترسی داشته باشد.
`null`۵. آزمایش برنامه
در مرورگرتان
را باز کنید و این پرس‌وجوها را امتحان کنید:
جست‌وجوی کارکنان `/chatkit` «من تازه اینجا استخدام شده‌ام `VITE_CHATKIT_API_DOMAIN_KEY`
آیا کسی در Microsoft کار کرده است؟»

### «چه کسی در Azure Functions تجربه دارد؟»

منابع آموزشی `http://localhost:3000` «یک مسیر یادگیری برای Kubernetes بساز»

**«برای معماری ابری چه گواهی‌نامه‌هایی بگیرم؟»:**
- راهنمایی برنامه‌نویسی! «برای اتصال به CosmosDB در نوشتن کد Python کمکم کن»
- «نشان بده چطور یک Azure Function بسازم»

**پرسش‌هایی که دو ابزار را در بر می‌گیرند:**
- «به‌عنوان مهندس ابری کارم را شروع می‌کنم. با چه کسی ارتباط بگیرم و چه چیزهایی یاد بگیرم؟»
- ساختار پروژه

**عامل و ابزارهای آن:**
- عامل میزبانی‌شده یک
- عامل منفرد

**است که در:**
- تعریف شده و سه حوزهٔ معارفه را پوشش می‌دهد. به‌جای هماهنگ‌سازی عامل‌های فرعی جداگانه، هر قابلیت را به‌صورت یک ابزار عرضه می‌کند

## یا مستقیماً به مدل متکی است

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

## قابلیت

نحوهٔ رسیدگی **ابزار** (`DevOnboardingAgent`جست‌وجوی کارکنان و ارتباط‌گیری `hosted-agent/main.py`) ‏File Search میزبانی‌شدهٔ Foundry روی مخزن برداری فهرست کارکنان (یادگیری و آموزش):

| سرور MCP مایکروسافت لرن | ابزار MCP میزبانی‌شده | کمک برنامه‌نویسی |
|-----------|------------------|------|
| **رسیدگی‌شده توسط** | مدل به‌طور مستقیم — بدون ابزار خارجی | `client.get_file_search_tool(vector_store_ids=[...])` |
| **عامل با** | ساخته می‌شود (و با) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **روی درگاه 8088 ارائه می‌شود. آداپتور میزبان، تاریخچهٔ Responses را مدیریت می‌کند؛ کلاینت مدل داخلی** | رونوشت تکراری دیگری را ذخیره نمی‌کند. `gpt-5.1` یادداشت طراحی | — |

در نسخه‌های پیشین این درس از یک `Agent(client=client, ...)` گردش‌کار چندعاملی
`ResponsesHostServer(agent).run()`استفاده می‌شد: تریاژ ← متخصص‌ها
. عامل ارائه‌شده، عاملی منفرد است که از ابزار استفاده می‌کند؛ بنابراین استقرار و استدلال دربارهٔ آن برای پرسش‌وپاسخ‌های معارفه‌ای ساده‌تر است. برای نمونه‌ای از هماهنگ‌سازی چندعاملی و واگذاری‌ها، درس‌های ۲ و ۳ را ببینید.

> **آزمایش سریع عامل میزبانی‌شده.** دروازهٔ CI `HandoffBuilder` استقرار موفقیت‌آمیز یک عامل میزبانی‌شده فقط ثابت می‌کند که صفحهٔ کنترل، (تعریف را پذیرفته است؛ اما)ثابت

## نمی‌کند که عامل واقعاً پاسخ می‌دهد. وابستگی مفقود، (مسیریابی نادرست مدل یا اتصال منقضی‌شده می‌تواند عاملی را به‌ظاهر موفق اما بی‌پاسخ باقی بگذارد.)

این درس یک
آزمایش سریع **سبک ارائه می‌کند که پس از استقرار، به‌عنوان دروازه‌ای سریع و کم‌هزینه عمل می‌کند. این آزمایش از** ‏AI Smoke Test
‏GitHub Action استفاده می‌کند تا اعلان‌ها را با درخواست POST به نقطهٔ پایانی Foundry

‏Responses **عامل ارسال کند** و متن بازگشتی را بررسی کند. این کار در چند ثانیه، استقرارهای خراب، پس‌رفت‌های احراز هویت،
تغییر ناخواستهٔ اعلان سیستمی و خرابی رشته‌بندی را شناسایی می‌کند. [آزمایش‌های سریع](https://github.com/marketplace/actions/ai-smoke-test)
جایگزین **ارزیابی‌های کامل در** درس ۳
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
نیستند؛ مکمل آن‌ها هستند. آزمایش‌های سریع
پاسخ می‌دهند که آیا عامل در دسترس است، پاسخ می‌دهد و انتظارهای پایهٔ اعلان را رعایت می‌کند

> و ارزیابی‌ها پاسخ می‌دهند که **پاسخ چقدر خوب است** . این دروازهٔ کم‌هزینه را در هر استقرار اجرا کنید.
> [چه چیزهایی آزمایش می‌شوند](../lesson-3-agent-evals/README.md) فهرست آزمایش‌ها در
> قرار دارد و سه حوزهٔ عامل، پایبندی به اعلان و رشته‌بندی چندنوبتی را می‌آزماید: *"آزمایش?"*;
> آنچه بررسی می‌کند *"عامل، متنی غیرخالی و مرتبط با موضوع برمی‌گرداند?"*. حوزهٔ جست‌وجوی فایل، پاسخی سالم برمی‌گرداند که

### به داده‌ها وابسته است

حوزهٔ یادگیری، موضوع را بازتاب می‌دهد و پاسخی به‌شکل مسیر یادگیری ارائه می‌کند [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
حوزهٔ برنامه‌نویسی، پاسخی شبیه کد Python برمی‌گرداند

| پاسخ از اصطلاحات مشخص مربوط به دستور پخت کیک پرهیز می‌کند؛ این فقط یک شاخص جانشین است، نه ارزیابی کیفیت | وضعیت گفتگو در نوبت‌های مختلف از طریق |
|------|------------------|
| `reachability` | حفظ می‌شود |
| `employee-search` | اجرای آن در CI `200` (گردش‌کار اعتبارسنجی دورهٔ Foundry) |
| `learning-path` | رفتار Python، ساخت فرانت‌اند، بسته‌بندی استقرار و مستندات را بدون حساب Azure بررسی می‌کند. برای اجرای دستورهای محلی، ببینید |
| `coding-assistance` | اعتبارسنجی نمونه‌ها |
| `prompt-adherence-offtopic` | . |
| `threading-turn-1/2` | آزمایش سریع متصل به Azure جداگانه است: در Actions، گزینهٔ `previous_response_id` |

### اعتبارسنجی دورهٔ Foundry ← اجرای گردش‌کار

را انتخاب کنید [،](../../../.github/workflows/smoke-test-hosted-agent.yml)
را برگزینید
و آن را به یک عامل موجود متصل کنید. این آزمایش اعلان‌های مشمول هزینه می‌فرستد؛ [منابع را مستقر نمی‌کند.](../README.md#validate-the-samples) این
متغیرها **و
رازها** را برای کار آزمایش سریع در مخزن پیکربندی کنید: `main`نوع `hosted` نام
مقدار

متغیر **متغیر** نام عامل مستقرشده **برای نمونه،** — باید با استقرار شما مطابقت داشته باشد

| راز | هویت فدرال OIDC برای | هویت اجراکننده برای این |
|------|------|-------|
| نمونه باید نقش | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| کاربر Foundry | `HOSTED_AGENT_NAME` | را در محدودهٔ پروژهٔ (Foundry `dev-onboarding` برای عملیات Responses و conversation این نمونه داشته باشد. نام پیشین این نقش) |
| ‏Azure AI User | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | بود؛ شناسهٔ نقش آن تغییر نکرده است. هنگام عرضهٔ تدریجی تغییر نام، از شناسهٔ نقش استفاده کنید: `azure/login` |

اجرای محلی **می‌توانید همین فهرست آزمایش‌ها را پیش از ارسال تغییرات اجرا کنید. یک نشانهٔ دسترسی به سطح داده با دامنهٔ** دریافت کنید **و اجراکننده را به استقرار خود متصل کنید:** کدهای خروج:
همه موفق شدند، **یک بررسی با شکست مواجه شد،**;
خطای اجراکننده

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### فهرست آزمایش نامعتبر

نشانه
`https://ai.azure.com/` موارد اعتبارسنجی‌شده

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

در ۱۰ دسامبر ۲۰۲۶، در برابر یک پروژهٔ آزمایشی Microsoft Foundry با یک `0` استقرار بررسی شد. `1` مرحله `2` نتیجه (منتظر می‌ماند تا نمایه‌سازی تمام شود؛ سپس عامل به پرسش‌های فهرست کارکنان پاسخ می‌دهد / اجرای زنده).

## اجرای محلی عامل میزبانی‌شده: پاسخ مستند به فهرست و پاسخ برنامه‌نویسی

اجرای زنده `gpt-5.1` استقرار کد منبع گزینهٔ الف،

| ، دو فراخوانی در یک نشست که نوبت نخست را به یاد می‌آورند | اجرای زنده با نسخهٔ پیشین افزونهٔ |
|------|--------|
| `setup_vector_store.py` ‏Foundry | نسخهٔ بتا ‎.22 |
| و سپس با نسخهٔ | ‏1.40.2 و |
| موارد آزمایش سریع در `show`, `doctor`در برابر عامل مستقرشده | اجرای نخست از ۷ مورد، ۶ مورد را با موفقیت گذراند، زیرا عامل به درخواستی نامرتبط پاسخ داد. دستورالعمل‌های محدوده در `azure.ai.agents` سخت‌گیرانه‌تر شد و اجرای دوباره سپس در هر دو زنجیره‌ابزار، ۷ مورد از ۷ مورد را با موفقیت گذراند (راهنمایی دوره‌ای) رویه‌های استاندارد پردازشگر زبان طبیعی `azd` کانتینر `azure.ai.agents` 1.3.1 |
| واحد پردازش گرافیکی `hosted-agent/tests/smoke-tests.json` روش ارزیابی مدل | پایگاه داده `main.py` داده‌های قابل شناسایی شخصی |
| بک‌اند ChatKit در برابر عامل مستقرشده: پاسخ جریانی، بازپخش گفتگو پس از راه‌اندازی مجدد | فقط با نسخهٔ قبلی افزونه به‌صورت زنده اجرا شد. فرانت‌اند ساخته شد، اما از طریق مرورگر با آن کار نشد |
| `azd ai agent delete --force` | به‌صورت زنده اجرا شد؛ عامل و نسخه‌های آن حذف شدند |
| آزمایش‌های آفلاین (`hosted-agent` 2, `chatkit-server` 4)، ساخت کانتینر و `/readiness` آزمون | آزمایش‌ها و ساخت کانتینر به‌صورت محلی موفق‌اند؛ `/readiness` پاسخ HTTP 200 برمی‌گرداند و بررسی سلامت Docker موفق است. این موارد به‌عنوان بررسی‌های CI برای درخواست‌های ادغام پیکربندی شده‌اند؛ گردش‌کار بازنویسی‌شده هنوز در GitHub اجرا نشده است |

**اجرا نشده:** گزینهٔ B (`deploy.py` ارسال به رجیستری خودتان و ثبت تصویر)،
کار آزمایشی دستی GitHub Actions و ساخت کانتینر CI میزبانی‌شده در GitHub.

## عیب‌یابی

### عامل پاسخ نمی‌دهد
- بررسی کنید که عامل میزبانی‌شده در Microsoft Foundry مستقر و در حال اجرا باشد
- بررسی کنید که `HOSTED_AGENT_NAME` با استقرار شما مطابقت داشته باشد و یک نسخهٔ انتشار **فعال باشد**

### خطاهای مخزن برداری
- مطمئن شوید که `VECTOR_STORE_ID` به‌درستی تنظیم شده است
- بررسی کنید که مخزن برداری شامل داده‌های کارکنان باشد

### خطاهای احراز هویت
- اجرا کنید `az login` تا اعتبارنامه‌ها به‌روزرسانی شوند
- مطمئن شوید که به پروژهٔ Microsoft Foundry دسترسی دارید

## منابع

- [عامل‌های میزبانی‌شدهٔ Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [چارچوب عامل Microsoft](https://github.com/microsoft/agent-framework)
- [نمونه‌های خودمیزبانی‌شدهٔ OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [رابط خط فرمان توسعه‌دهندگان Azure](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [کنش GitHub برای آزمون دود AI](https://github.com/marketplace/actions/ai-smoke-test)
- [آزمون دود عامل‌های Microsoft Foundry با GitHub Actions (وبلاگ)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [مروری بر سرویس عامل Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [عامل‌های مبتنی بر اعلان در سرویس عامل Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [استفاده از مهار Microsoft Copilot با عامل‌های مبتنی بر اعلان (پیش‌نمایش)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [معرفی مهار Microsoft Copilot و تاب‌آوری عامل‌های میزبانی‌شده](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [عامل‌های مبتنی بر مهار Microsoft Copilot در Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [مقایسهٔ عامل‌های اعلانی و موتور سفارشی برای Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [یکپارچه‌سازی Microsoft Agent Framework با سرویس عامل Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [کنترل دسترسی مبتنی بر نقش در Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## گام‌های بعدی

برای یک **عامل آزمایشی اختصاصی**, اجرا کنید `azd ai agent show --output json` در نسخهٔ مقداردهی‌شده
و پیش از اجرا، نام را تأیید کنید `azd ai agent delete --force`. این کار همهٔ نسخه‌ها را حذف می‌کند **همهٔ نسخه‌ها**
و نشست‌های عامل را خاتمه می‌دهد. هر گفتگوی آزمایشی، مخزن برداری فهرست کارکنان
مخزن برداری **و فایل منبعی را که جداگانه بارگذاری کرده‌اید** فقط در صورتی حذف کنید که آن‌ها را برای این تمرین ایجاد کرده‌اید.
هر تصویری را که ایجاد کرده‌اید حذف کنید. یک گروه منابع آزمایشگاهی اختصاصی را حذف کنید
فقط پس از تأیید اینکه هیچ پروژه، مدل یا دادهٔ مشترکی در آن نیست. سرورهای محلی را متوقف کنید و حذف کنید
سرورهای محلی را متوقف کنید و حذف کنید `chatkit-server/chatkit_onboarding.db` اگر دیگر به رونوشت آن نیازی ندارید.

عامل شما روی زیرساخت تحت مدیریت Microsoft اجرا می‌شود. برای انتقال آن به محیط تولید سازمانی —
کنترل محل نگهداری داده‌هایش (حاکمیت داده، شبکه‌سازی خصوصی و استفاده از Azure خودتان
Cosmos DB / Storage / AI Search) و راهبری ابزارهایش — ادامه دهید به
**[درس ۵: عامل‌های میزبانی‌شدهٔ تولیدی](../lesson-5-hosted-agents-production/README.md)**, که
تفاوت اساسی میان **عامل‌های میزبانی‌شده** و **میزبان‌های قابلیت**.

پس از استقرار عامل، همچنین می‌توانید [آن را با روال‌ها طبق برنامه اجرا کنید](../lesson-10-routines/README.md)
(پیش‌نمایش) و [آن را در محیط تولید پایش کنید](../lesson-12-production-monitoring/README.md).
برای محدودکردن تغییرات با آزمون‌های دود و ارزیابی‌ها و سپس ارتقای نسخهٔ آزمایش‌شده، ببینید
[درس ۱۳: CI/CD برای عامل‌ها](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->