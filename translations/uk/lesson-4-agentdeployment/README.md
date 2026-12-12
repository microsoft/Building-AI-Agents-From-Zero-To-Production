# Урок 4: Розгортання агента за допомогою Microsoft Foundry Hosted Agents + ChatKit

У цьому уроці показано, як розгорнути агента, що використовує інструменти, у Microsoft Foundry як розміщеного агента та створити інтерфейс на основі ChatKit для взаємодії з ним.

## Архітектура

Розміщений агент — це **одиночний `DevOnboardingAgent`** (який працює на `gpt-5.1`) і відповідає на запитання про адаптацію розробників за допомогою двох розміщених інструментів: **File Search** для пошуку у векторному сховищі каталогу працівників і **Microsoft Learn MCP** Інтерфейс ChatKit на React взаємодіє з серверною частиною FastAPI, яка викликає агента через Foundry **Responses API**.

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

## Передумови

1. **Проєкт Microsoft Foundry** у регіоні, де підтримуються розміщені агенти та потрібні вам інструменти
   (У прикладі курсу використовується North Central US; перевірте [поточну доступність](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** з автентифікацією (`az login`)
3. **Azure Developer CLI** (`azd`) із розширенням Microsoft Foundry для рекомендованого розгортання
4. **Python 3.13** для розміщеного середовища виконання (ChatKit також підтримує Python 3.12), а **Node.js 22.12+** для Vite
5. Розгортання `gpt-5.1` і векторне сховище каталогу працівників **у тому самому проєкті**. За потреби скористайтеся [скриптом налаштування векторного сховища курсу](../../../setup_vector_store.py) .
6. Роль **Foundry Project Manager** для розгортання, а також належний доступ агента до моделей та інструментів. Див. [дозволи розміщеного агента](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Швидкий початок

> **Навіщо потрібен розміщений агент?** Агент із підказками дає Foundry змогу запускати конфігурацію моделі, інструкцій
> і підтримуваних інструментів; розміщений агент запускає ваш власний код і середовище розробки.
> У цьому курсі ви зберігаєте контроль над оркестрацією Microsoft Agent Framework, залежностями та майбутніми
> передаваннями керування, а Foundry керує розміщенням.
> Наведене нижче розгортання починається з одного агента для адаптації, який використовує інструменти, а не з повного багатоагентного
> робочого процесу з уроків 2–3.
> Перегляньте розділ [Вибір типу агента в уроці 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> перш ніж вибирати середовище виконання для свого сценарію.

### 1. Налаштування змінних середовища

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Розгортання розміщеного агента

**Варіант A: розгорнути вихідний код за допомогою `azd` (рекомендовано; Docker і реєстр не потрібні).** Почніть із
`lesson-4-agentdeployment`. Маніфест використовує наявний проєкт і модель; не створюйте
новий проєкт лише для запуску цього прикладу. У версіях `azd` 1.40.2 і `azure.ai.agents` 1.3.1
розширення інтерактивний шаблон Python за замовчуванням використовує розгортання коду. У цьому випадку шаблон
вже вибирає його: `codeConfiguration` задає Python 3.13 і `main.py`. `azd deploy` завантажує
вихідний код для віддаленої збірки; він **не** збирає сусідній Dockerfile. Служба
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) виключає віртуальне середовище, `.env` файли та
інші локальні артефакти із завантаження. За розгортання та виклики може стягуватися плата.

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

Використовуйте нову цільову папку для `init`; подальші `azd` команди виконуйте та змінюйте агента в цій
ініціалізованій копії. Для проєкту використовуйте **ідентифікатор ресурсу** для `--project-id`, а не його HTTPS-адресу API.
Розгортання зчитує `azd` середовище, **а не** ваш урок `.env`. Foundry підставляє значення, `FOUNDRY_PROJECT_ENDPOINT`;
а маніфест указує модель і векторне сховище. Дочекайтеся, поки ваша версія отримає стан
**active**, а потім у `HOSTED_AGENT_NAME` уроці задайте `.env` значенням **ім’я розгорнутого агента**
з `show`. Використання імені агента іншого користувача створить версію його агента.
Див. розділ про перегляд кінцевої точки, файлів сеансу та журналів: [Керування розгорнутим розміщеним
агентом](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Див. [розміщення за допомогою Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Варіант B: зареєструвати власний контейнер Linux.** Використовуйте наявний реєстр. Вам потрібен доступ на надсилання образів,
а керованій ідентичності проєкту Foundry потрібна роль **AcrPull** (або **Container Registry Repository
Reader** у реєстрі з підтримкою ABAC). Див. [вимоги до контейнера та дозволи](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
У `IMAGE_URI` уроці задайте `.env` ім’я сервера входу до реєстру, репозиторій і унікальний тег.
На основі `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry автоматично готує кожну зареєстровану версію. Необов’язковий [Bicep-файл реєстру](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
створює лише ACR і групу ресурсів; він не налаштовує Foundry і не призначає ролі реєстру.

### 3. Запуск серверної частини ChatKit

У **новому терміналі в кореневій папці репозиторію**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Сервер завантажує `../.env`. Перейдіть за адресою `http://127.0.0.1:8001/health` щоб перевірити готовність локального середовища
без виклику Foundry. Коли ви надсилаєте повідомлення, він використовує ідентичність розробника та версію агента за замовчуванням
із зазначеним ім’ям. ChatKit зберігає власну локальну історію в SQLite і надсилає останні повідомлення
разом із кожним ходом діалогу.

### 4. Запуск інтерфейсу ChatKit

В іншому **новому терміналі в кореневій папці репозиторію**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Відкрийте `http://localhost:3000`. Vite проксирує запити `/chatkit` до `127.0.0.1:8001`; якщо зміните порт
серверної частини, задайте `BACKEND_URL` під час запуску Vite. Обидва сервери — це **локальні демонстраційні середовища для одного користувача**.
Не відкривайте проксі або серверну частину для інших користувачів. Для виробничого використання потрібні автентифікація, контекст сховища для конкретного
користувача, маршрут `/chatkit` з того самого джерела й зареєстрований публічний `VITE_CHATKIT_API_DOMAIN_KEY`
під час збирання інтерфейсу. Браузеру також потрібен доступ до CDN OpenAI ChatKit.

### 5. Тестування застосунку

Відкрийте `http://localhost:3000` у браузері та спробуйте такі запити:

**Пошук працівників:**
- «Я тут новачок! Чи працював хтось у Microsoft?»
- «Хто має досвід роботи з Azure Functions?»

**Навчальні ресурси:**
- «Створи навчальний план із Kubernetes»
- «Які сертифікати варто отримати для архітектури хмарних рішень?»

**Допомога з програмуванням:**
- «Допоможи написати код Python для підключення до CosmosDB»
- «Покажи, як створити функцію Azure»

**Запитання, що охоплюють два інструменти:**
- «Я починаю працювати хмарним інженером. З ким мені варто познайомитися і що вивчити?»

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

Розміщений агент — це **один агент** (`DevOnboardingAgent`, визначений у `hosted-agent/main.py`) який працює у трьох сферах адаптації. Замість оркестрації окремих субагентів він надає кожну можливість як інструмент (або покладається безпосередньо на модель):

| Можливість | Реалізація | Інструмент |
|-----------|------------------|------|
| **Пошук працівників і контактів** | Розміщений у Foundry File Search для векторного сховища каталогу працівників | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Навчання та підготовка** | Сервер Microsoft Learn MCP (розміщений інструмент MCP) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Допомога з програмуванням** | Обробляється `gpt-5.1` безпосередньо моделлю — зовнішній інструмент не потрібен | — |

Агент створюється за допомогою `Agent(client=client, ...)` і обслуговується на порту 8088 за допомогою
`ResponsesHostServer(agent).run()`. Адаптер хоста обробляє історію Responses; внутрішній клієнт моделі
також не зберігає дубльовану історію.

> **Примітка щодо проєктування.** У попередніх версіях цього уроку використовувався `HandoffBuilder` багатоагентний робочий процес (Тріаж → спеціалізовані агенти). У готовому варіанті використовується один агент, що працює з інструментами. Його простіше розгортати й аналізувати для запитань про адаптацію. Приклад багатоагентної оркестрації та передавання керування див. в уроках 2 і 3.

## Перевірка працездатності розміщеного агента (Контрольний етап CI)

«Успішне» розгортання розміщеного агента лише підтверджує, що площина керування прийняла
визначення — воно **не** доводить, що агент справді відповідає. Відсутня залежність,
неправильне маршрутизування моделі або прострочене підключення можуть призвести до того, що агент працюватиме, але мовчатиме.

У цьому уроці є легкий **тест працездатності** для швидкої та недорогої перевірки після розгортання
. Він використовує дію GitHub [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
для надсилання POST-запитів із підказками до агента через Foundry **Responses** кінцеву точку
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
і перевіряє отриманий текст. За лічені секунди він виявляє несправні розгортання, регресії автентифікації,
зміни системної підказки та проблеми з потоками діалогу.

> Тести працездатності **не є** заміною повним оцінюванням з
> [уроку 3](../lesson-3-agent-evals/README.md) — вони доповнюють його. Тести працездатності
> відповідають на запитання: *"чи доступний агент, чи відповідає він і чи дотримується базових очікувань щодо підказок?"*;
> оцінювання відповідає на запитання: *"наскільки якісна відповідь?"*. Запускайте цей дешевий контрольний етап під час кожного розгортання.

### Що тестується

Каталог міститься в [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
і перевіряє три сфери роботи агента, дотримання підказок і багатокроковий діалог:

| Тест | Що перевіряється |
|------|------------------|
| `reachability` | Агент відповідає текстом, який не порожній і відповідає темі |
| `employee-search` | Сфера пошуку у файлах повертає коректну `200` (відповідь залежить від даних) |
| `learning-path` | У відповіді в навчальній сфері згадується тема та наводиться план навчання |
| `coding-assistance` | У відповіді в програмній сфері повертається текст Python, схожий на код |
| `prompt-adherence-offtopic` | У відповіді немає конкретних термінів, пов’язаних із рецептами тортів; це непряма перевірка, а не оцінювання якості |
| `threading-turn-1/2` | Стан розмови зберігається між ходами за допомогою `previous_response_id` |

### Запуск у CI

Робочий процес [перевірки курсу Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
перевіряє поведінку Python, збирання інтерфейсу, пакування для розгортання та документацію без облікового
запису Azure. Див. [Перевірка прикладів](../README.md#validate-the-samples) щоб переглянути локальні команди.
Тест працездатності з підключенням до Azure запускається окремо: у Actions виберіть **Foundry course validation → Run
workflow** для `main`, виберіть `hosted` і вкажіть наявного агента. За запити стягується плата;
ресурси не розгортаються.

Налаштуйте ці **змінні** репозиторію та **секрети** для завдання перевірки працездатності:

| Тип | Назва | Значення |
|------|------|-------|
| Змінна | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Змінна | `HOSTED_AGENT_NAME` | Ім’я розгорнутого агента (наприклад, `dev-onboarding` — має збігатися з вашим розгортанням) |
| Секрет | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Об’єднана ідентичність OIDC для `azure/login` |

Ідентичності виконавця потрібна роль **Foundry User** на рівні **проєкту Foundry** для операцій Responses і роботи з розмовами цього
прикладу. Раніше ця роль називалася **Azure AI User**;
її ідентифікатор ролі не змінився. Під час розгортання перейменування використовуйте ідентифікатор ролі:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Локальний запуск

Перед надсиланням змін можна запустити той самий каталог. Отримайте токен площини даних із дозволом на
`https://ai.azure.com/` і вкажіть виконавцю своє розгортання:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Коди завершення: `0` усі перевірки пройшли, `1` не пройшла перевірка твердження, `2` помилка виконавця (пошкоджений каталог / токен).

## Що перевірено

Перевірено 10 грудня 2026 року на тимчасовому проєкті Microsoft Foundry з розгортанням `gpt-5.1` .

| Етап | Результат |
|------|--------|
| `setup_vector_store.py` очікує індексації, після чого агент відповідає на запитання про каталог працівників | Запущено наживо |
| Локальний запуск розміщеного агента: обґрунтована відповідь за каталогом і відповідь із програмування | Запущено наживо |
| Розгортання вихідного коду, варіант A, `show`, `doctor`, два виклики в межах одного сеансу із відтворенням інформації з першого ходу | Запущено наживо з попередньою збіркою `azure.ai.agents` розширення (beta.22) і повторно з `azd` 1.40.2 та `azure.ai.agents` 1.3.1 |
| Випадки тестування в `hosted-agent/tests/smoke-tests.json` для розгорнутого агента | Під час першого запуску пройшло 6 із 7 перевірок, оскільки агент відповів на запит не за темою. Інструкції щодо сфери дії в `main.py` було уточнено, після чого повторний запуск пройшов 7 із 7 перевірок в обох наборах інструментів |
| Серверна частина ChatKit із розгорнутим агентом: потокова відповідь, відтворення розмови після перезапуску | Запущено наживо лише з попередньою збіркою розширення. Інтерфейс було зібрано, але не перевірено в браузері |
| `azd ai agent delete --force` | Запущено наживо; агента та його версії видалено |
| Офлайн-тести (`hosted-agent` 2, `chatkit-server` 4), збірка контейнера та `/readiness` перевірка доступності | Перевірки та збірка контейнера проходять локально; `/readiness` повертає HTTP 200, а перевірка працездатності Docker проходить успішно. Це налаштовано як перевірки CI для запитів на злиття; переписаний робочий процес ще не запускався на GitHub |

**Не виконано:** Варіант B (`deploy.py` завантаження до власного реєстру та реєстрація образу), а
ручне завдання перевірки працездатності в GitHub Actions і збірка контейнера в CI на GitHub

## Усунення несправностей

### Агент не відповідає
- Переконайтеся, що розміщений агент розгорнуто й запущено в Microsoft Foundry
- Переконайтеся, що `HOSTED_AGENT_NAME` відповідає вашому розгортанню, а версія випуску є **активною**

### Помилки векторного сховища
- Переконайтеся, що `VECTOR_STORE_ID` налаштовано правильно
- Переконайтеся, що векторне сховище містить дані співробітників

### Помилки автентифікації
- Виконайте `az login` щоб оновити облікові дані
- Переконайтеся, що маєте доступ до проєкту Microsoft Foundry

## Ресурси

- [Розміщені агенти Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Приклади самостійного розміщення OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Дія GitHub для перевірки працездатності ШІ](https://github.com/marketplace/actions/ai-smoke-test)
- [Перевірка працездатності агентів Microsoft Foundry за допомогою GitHub Actions (блог)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Огляд Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенти на основі промптів у Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Використання Microsoft Copilot harness з агентами на основі промптів (попередня версія)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Оголошення Microsoft Copilot harness і відмовостійкість розміщених агентів](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенти на базі Microsoft Copilot harness у Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Порівняння декларативних агентів і агентів на власному рушії для Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Інтеграція Microsoft Agent Framework із Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Керування доступом на основі ролей у Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Наступні кроки

Для **окремого тестового агента**, виконайте `azd ai agent show --output json` в ініціалізованій копії
і перевірте назву перед запуском `azd ai agent delete --force`. Це видалить **усі версії**
і завершить сеанси агента. Видаліть усі тестові розмови та дані каталогу співробітників у
векторному сховищі **і його окремо завантажений вихідний файл** лише якщо ви створили їх для цієї вправи.
Видаліть створені вами образи. Видаляйте виділену для лабораторної роботи
групу ресурсів лише після того, як переконаєтеся, що вона не містить спільних проєктів, моделей або даних. Зупиніть
локальні сервери та видаліть `chatkit-server/chatkit_onboarding.db` якщо вам більше не потрібен його транскрипт.

Ваш агент працює в інфраструктурі, якою керує Microsoft. Щоб перейти до корпоративного виробничого середовища —
контролюючи, де зберігаються його дані (суверенітет даних, приватна мережа, використання власних служб Azure —
Cosmos DB / Storage / AI Search) і керування його інструментами — перейдіть до
**[Урок 5: Розміщені агенти у виробничому середовищі](../lesson-5-hosted-agents-production/README.md)**, де
пояснено ключову різницю між **Hosted Agents** і **Capability Hosts**.

Після розгортання агента ви також можете [запускати його за розкладом за допомогою процедур](../lesson-10-routines/README.md)
(попередня версія) та [стежити за ним у виробничому середовищі](../lesson-12-production-monitoring/README.md).
Щоб контролювати зміни за допомогою перевірок працездатності й оцінювань, а потім просувати перевірену версію, дивіться
[Урок 13: CI/CD для агентів](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->