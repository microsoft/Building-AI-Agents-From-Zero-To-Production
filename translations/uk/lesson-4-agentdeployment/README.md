# Урок 4: Розгортання агента за допомогою розміщених агентів Microsoft Foundry + ChatKit

У цьому уроці показано, як розгорнути агента, що використовує інструменти, у Microsoft Foundry як розміщеного агента та створити інтерфейс на основі ChatKit для взаємодії з ним.

## Архітектура

Розміщений агент — це **один `DevOnboardingAgent`** (на `gpt-5.1`) який відповідає на запитання про адаптацію розробників за допомогою двох розміщених інструментів: **File Search** інструмент над векторним сховищем каталогу співробітників і **Microsoft Learn MCP** інструмент. Інтерфейс на React із ChatKit взаємодіє з серверною частиною FastAPI, яка викликає агента через Foundry **Responses API**.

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

## Попередні вимоги

1. **Проєкт Microsoft Foundry** у регіоні, який підтримує розміщених агентів і потрібні вам інструменти
   (У прикладі курсу використовується North Central US; перевірте [поточну доступність](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** з автентифікацією (`az login`)
3. **Azure Developer CLI** (`azd`) із розширенням Microsoft Foundry для рекомендованого розгортання
4. **Python 3.13** для розміщеного середовища виконання (ChatKit також підтримує Python 3.12), а **Node.js 22.12+** для Vite
5. Розгорнутий `gpt-5.1` проєкт і векторне сховище каталогу співробітників **у тому самому проєкті**. За потреби скористайтеся [скриптом налаштування векторного сховища курсу](../../../setup_vector_store.py) .
6. Роль **Foundry Project Manager** для розгортання, а також відповідний доступ до моделі та інструментів для ідентичності агента. Див. [дозволи розміщеного агента](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Швидкий початок

> **Навіщо потрібен розміщений агент?** Агент на основі запиту дає Foundry змогу запускати конфігурацію моделі, інструкцій
> і підтримуваних інструментів; розміщений агент запускає ваш власний код і фреймворк.
> У цьому курсі оркестрація Microsoft Agent Framework, залежності та майбутні
> передавання керування залишаються під вашим контролем, а Foundry керує розміщенням.
> Наведене нижче розгортання починається з одного агента адаптації, що використовує інструменти, а не з повного багатоагентного
> робочого процесу з уроків 2–3.
> Перш ніж вибирати середовище виконання для власного сценарію, перегляньте розділ [Вибір типу агента в уроці 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Налаштування змінних середовища

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Розгортання розміщеного агента

**Варіант A: розгорніть вихідний код за допомогою `azd` (рекомендовано; Docker або реєстр не потрібні).** Почніть із
`lesson-4-agentdeployment`. Маніфест використовує наявний проєкт і модель; не створюйте
новий проєкт лише для запуску цього прикладу. З версіями `azd` 1.40.2 і `azure.ai.agents` 1.3.1
розширенням неінтерактивний шаблон Python за замовчуванням використовує розгортання коду. У цьому випадку шаблон
вже вибирає цей варіант: `codeConfiguration` визначає Python 3.13 і `main.py`. `azd deploy` завантажує
вихідний код для віддаленої збірки; він **не** збирає сусідній Dockerfile. Файл служби
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) виключає з вивантаження віртуальне середовище, `.env` файли
та інші локальні артефакти. Розгортання та виклики можуть тарифікуватися.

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

Для `init`використовуйте новий цільовий каталог; подальші `azd` команди виконуйте та зміни агента вносьте в цій
ініціалізованій копії. Для проєкту використовуйте **ідентифікатор ресурсу** для `--project-id`, а не його кінцеву точку HTTPS API.
Розгортання зчитує `azd` середовище **, а** не файл уроку `.env`. Foundry додає `FOUNDRY_PROJECT_ENDPOINT`;
значення моделі та векторного сховища в маніфест. Дочекайтеся, поки ваша версія отримає стан
**active**, і задайте `HOSTED_AGENT_NAME` в уроці `.env` як **ім’я розгорнутого агента**
з `show`. Повторне використання імені чужого агента створить його нову версію.
Докладніше про перегляд кінцевої точки, файлів сеансу та журналів див. у розділі [Експлуатація розгорнутого розміщеного
агента](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Див. [Розміщення за допомогою Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Варіант B: зареєструйте власний контейнер Linux.** Використовуйте наявний реєстр. Вам потрібен доступ на передавання образів
і керованій ідентичності проєкту Foundry потрібна роль **AcrPull** (або **Container Registry Repository
Reader** у реєстрі з підтримкою ABAC). Див. [вимоги до контейнера та дозволи](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Задайте `IMAGE_URI` в уроці `.env` як сервер входу в реєстр, репозиторій і унікальний тег.
З `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry автоматично готує кожну зареєстровану версію. Необов’язковий файл [Bicep для реєстру](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
лише створює ACR і групу ресурсів; він не налаштовує Foundry і не призначає ролі реєстру.

### 3. Запуск серверної частини ChatKit

У **новому терміналі в кореневому каталозі репозиторію**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Сервер завантажує `../.env`. Відкрийте `http://127.0.0.1:8001/health` для перевірки готовності локального середовища
без виклику Foundry. Коли ви надсилаєте повідомлення, він використовує вашу ідентичність розробника та випуск агента за замовчуванням
. ChatKit зберігає власну локальну стенограму SQLite і надсилає останні повідомлення
з кожним ходом.

### 4. Запуск інтерфейсу ChatKit

В іншому **новому терміналі в кореневому каталозі репозиторію**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Відкрийте `http://localhost:3000`. Vite перенаправляє запити `/chatkit` до `127.0.0.1:8001`; якщо ви зміните порт
серверної частини, задайте `BACKEND_URL` під час запуску Vite. Обидва сервери — це **локальні демонстраційні приклади для одного користувача**.
Серверна частина приймає `/chatkit` запити лише з точної адреси джерела браузера
`http://localhost:3000` із `application/json` типом вмісту. Запити без заголовка Origin, із
`null`іншим значенням або з відмінним Origin відхиляються, зокрема виклики API командного рядка без джерела.
Ці перевірки браузерних запитів не є автентифікацією.
Не надавайте іншим користувачам доступ до проксі-сервера чи серверної частини. Для робочого середовища потрібні автентифікація, контекст сховища для кожного
користувача, маршрут із тим самим джерелом `/chatkit` і зареєстрований публічний `VITE_CHATKIT_API_DOMAIN_KEY`
під час збирання інтерфейсу. Браузеру також потрібен доступ до CDN OpenAI ChatKit.

### 5. Тестування застосунку

Відкрийте `http://localhost:3000` у браузері та спробуйте такі запити:

**Пошук співробітників:**
- «Я тут новачок! Хтось працював у Microsoft?»
- «Хто має досвід роботи з Azure Functions?»

**Навчальні ресурси:**
- «Створи план навчання з Kubernetes»
- «Які сертифікати варто здобути для архітектури хмарних рішень?»

**Допомога з програмуванням:**
- «Допоможи написати код Python для підключення до CosmosDB»
- «Покажи, як створити функцію Azure»

**Запитання, що охоплюють два інструменти:**
- «Я починаю працювати хмарним інженером. З ким мені познайомитися і що варто вивчити?»

## Структура проєкту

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

## Агент і його інструменти

Розміщений агент — це **один агент** (`DevOnboardingAgent`, визначений у `hosted-agent/main.py`) який працює з трьома сферами адаптації. Замість оркестрації окремих субагентів він надає кожну можливість як інструмент (або покладається безпосередньо на модель):

| Можливість | Як реалізовано | Інструмент |
|-----------|------------------|------|
| **Пошук співробітників і контактів** | Розміщений у Foundry File Search над векторним сховищем каталогу співробітників | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Навчання й підготовка** | Сервер Microsoft Learn MCP (розміщений інструмент MCP) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Допомога з програмуванням** | Обробляється `gpt-5.1` безпосередньо моделлю — зовнішній інструмент не потрібен | — |

Агент створюється за допомогою `Agent(client=client, ...)` і обслуговується на порту 8088 із
`ResponsesHostServer(agent).run()`. Адаптер хоста обробляє історію Responses; внутрішній
клієнт моделі не зберігає додаткову копію стенограми.

> **Примітка щодо проєктування.** У попередніх версіях цього уроку використовувався `HandoffBuilder` багатоагентний робочий процес (Тріаж → спеціалізовані агенти). У випущеній версії використовується один агент, що застосовує інструменти; його простіше розгорнути й аналізувати для запитань і відповідей про адаптацію. Приклад оркестрації кількох агентів і передавання керування див. в уроках 2 і 3.

## Перевірка розміщеного агента (у межах CI)

Успішне розгортання розміщеного агента лише доводить, що площина керування прийняла
визначення — воно **не** доводить, що агент справді відповідає. Відсутня залежність,
неправильна маршрутизація моделі чи прострочене підключення можуть призвести до того, що агент працюватиме без відповіді, попри успішний статус.

У цьому уроці є легкий **димовий тест** який слугує швидкою й недорогою перевіркою після розгортання. Він використовує дію GitHub
для тестування ШІ [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
щоб надсилати запити POST агенту через Foundry **Responses** кінцеву точку
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
і перевіряти текст у відповіді. За лічені секунди він виявляє несправні розгортання, регресії автентифікації,
відхилення від системного запиту та помилки роботи з потоками.

> Димові тести **не є** заміною повних оцінювань з
> [уроку 3](../lesson-3-agent-evals/README.md) — вони доповнюють їх. Димові тести відповідають на запитання:
> чи *"доступний агент, чи відповідає він і чи дотримується базових очікувань щодо запитів?"*;
> а оцінювання відповідає на запитання: *"наскільки якісна відповідь?"*. Запускайте цю недорогу перевірку під час кожного розгортання.

### Що перевіряється

Каталог розташовано в [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
і він перевіряє три сфери агента, а також дотримання запитів і роботу з кількома ходами:

| Тест | Що перевіряє |
|------|------------------|
| `reachability` | Агент відповідає непорожнім текстом по темі |
| `employee-search` | Домен пошуку у файлах повертає коректну `200` (відповідь, залежну від даних) |
| `learning-path` | Навчальний домен повторює тему та формує відповідь у вигляді плану |
| `coding-assistance` | Домен програмування повертає відповідь у вигляді коду Python |
| `prompt-adherence-offtopic` | Відповідь не містить конкретних термінів, пов’язаних із рецептами тортів; це непряма перевірка, а не оцінювання якості |
| `threading-turn-1/2` | Стан розмови зберігається між ходами за допомогою `previous_response_id` |

### Запуск у CI

Робочий процес [перевірки курсу Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
перевіряє поведінку Python, збирання інтерфейсу, пакування розгортання та документацію без облікового запису
Azure. Див. [Перевірка прикладів](../README.md#validate-the-samples) щодо команд для локального запуску.
Димовий тест із підключенням до Azure запускається окремо: у Actions виберіть **Перевірка курсу Foundry → Запустити
робочий процес** для `main`, виберіть `hosted` і вкажіть наявного агента. Надсилання запитів тарифікується;
ресурси не розгортаються.

Налаштуйте ці **змінні** репозиторію та **секрети** для завдання димового тестування:

| Тип | Ім’я | Значення |
|------|------|-------|
| Змінна | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Змінна | `HOSTED_AGENT_NAME` | Ім’я розгорнутого агента (наприклад, `dev-onboarding` — має збігатися з вашим розгортанням) |
| Секрет | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Об’єднана ідентичність OIDC для `azure/login` |

Ідентичність виконавця має мати роль **Foundry User** на рівні **області проєкту Foundry** для операцій Responses і розмов у цьому
прикладі. Раніше ця роль називалася **Azure AI User**;
її ідентифікатор ролі не змінився. Під час перейменування використовуйте ідентифікатор ролі:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Запуск локально

Ви можете запустити той самий каталог до надсилання змін. Отримайте маркер рівня площини даних для
`https://ai.azure.com/` і вкажіть розгорнутий агент для виконавця:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Коди завершення: `0` усі перевірки пройшли, `1` перевірка тверджень не пройшла, `2` помилка виконавця (некоректний каталог / маркер).

## Що перевірено

Перевірено 10 грудня 2026 року на тимчасовому проєкті Microsoft Foundry з розгортанням `gpt-5.1` .

| Крок | Результат |
|------|--------|
| `setup_vector_store.py` очікує завершення індексування, після чого агент відповідає на запитання про каталог співробітників | Успішно |
| Запуск розміщеного агента локально: обґрунтована відповідь про каталог і відповідь із кодом | Успішно |
| Розгортання вихідного коду, варіант A, `show`, `doctor`, два виклики в одному сеансі з пригадуванням першого ходу | Успішно з попередньою збіркою `azure.ai.agents` розширення (бета-версія .22) і повторно з `azd` 1.40.2 та `azure.ai.agents` 1.3.1 |
| Сценарії димового тестування в `hosted-agent/tests/smoke-tests.json` для розгорнутого агента | Перший запуск пройшов 6 із 7 перевірок, оскільки агент відповів на запит не по темі. Інструкції щодо сфери застосування у `main.py` було уточнено, і повторний запуск пройшов усі 7 із 7 перевірок на обох наборах інструментів |
| Бекенд ChatKit із розгорнутим агентом: потокова відповідь, відтворення розмови після перезапуску | Запуск у реальному середовищі лише з попередньою збіркою розширення. Фронтенд було зібрано, але не перевірено в браузері |
| `azd ai agent delete --force` | Запуск у реальному середовищі; агент і його версії видалено |
| Офлайн-тести (`hosted-agent` 2, `chatkit-server` 4), збірка контейнера та `/readiness` probe | Тести й збірка контейнера проходять локально; `/readiness` повертає HTTP 200, а перевірка працездатності Docker проходить успішно. Це налаштовано як перевірки CI для запитів на злиття; оновлений робочий процес ще не запускався на GitHub |

**Не запускалося:** Варіант B (`deploy.py` надсилання до власного реєстру та реєстрація образу), ручне завдання
smoke-тесту в GitHub Actions і збірка контейнера CI на GitHub

## Усунення несправностей

### Агент не відповідає
- Переконайтеся, що розміщений агент розгорнуто та запущено в Microsoft Foundry
- Перевірте, що `HOSTED_AGENT_NAME` відповідає вашому розгортанню, а версія випуску **активна**

### Помилки векторного сховища
- Переконайтеся, що `VECTOR_STORE_ID` налаштовано правильно
- Переконайтеся, що у векторному сховищі є дані про працівників

### Помилки автентифікації
- Виконайте `az login` щоб оновити облікові дані
- Переконайтеся, що маєте доступ до проєкту Microsoft Foundry

## Ресурси

- [Розміщені агенти Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Приклади самостійного розміщення OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Дія GitHub для smoke-тестування ШІ](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoke-тестування агентів Microsoft Foundry за допомогою GitHub Actions (блог)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Огляд Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенти на основі запитів у Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Використання засобу оркестрації Microsoft Copilot з агентами на основі запитів (попередня версія)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Оголошення Microsoft Copilot harness і стійкість розміщених агентів](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенти на базі Microsoft Copilot harness у Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Порівняння декларативних агентів і агентів із власним рушієм для Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Інтеграція Microsoft Agent Framework із Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Керування доступом на основі ролей у Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Наступні кроки

Для **спеціального тестового агента**, запустіть `azd ai agent show --output json` у ініціалізованій копії
і перед запуском перевірте назву `azd ai agent delete --force`. Це видаляє **усі версії**
і завершує сеанси агента. Видаліть усі тестові розмови, векторне сховище каталогу працівників
векторне сховище **і окремо завантажений вихідний файл** лише якщо ви створили їх для цієї вправи.
Видаліть усі створені вами образи. Видаляйте спеціальну лабораторну
групу ресурсів, лише переконавшись, що вона не містить спільних проєктів, моделей або даних. Зупиніть
локальні сервери та видаліть `chatkit-server/chatkit_onboarding.db` якщо вам більше не потрібна його стенограма.

Ваш агент працює в інфраструктурі під керуванням Microsoft. Щоб використовувати його в корпоративному виробничому середовищі —
контролюючи місце зберігання його даних (суверенітет даних, приватна мережа та власні служби Azure
Cosmos DB / Storage / AI Search) і керування його інструментами — перейдіть до
**[Уроку 5: Розміщені агенти для виробничого середовища](../lesson-5-hosted-agents-production/README.md)**, де
пояснюється ключова відмінність між **Hosted Agents** і **Capability Hosts**.

Після розгортання агента ви також можете [запускати його за розкладом за допомогою процедур](../lesson-10-routines/README.md)
(попередня версія) та [відстежувати його в робочому середовищі](../lesson-12-production-monitoring/README.md).
Щоб блокувати зміни за результатами smoke-тестів і оцінювань, а потім розгортати перевірену версію, дивіться
[Урок 13: CI/CD для агентів](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->