# Урок 4. Развертывание агента с помощью Microsoft Foundry Hosted Agents и ChatKit

В этом уроке показано, как развернуть агента, использующего инструменты, в Microsoft Foundry в качестве размещенного агента и создать интерфейс на основе ChatKit для взаимодействия с ним.

## Архитектура

Размещенный агент — это **одиночный `DevOnboardingAgent`** (на основе `gpt-5.1`) который отвечает на вопросы о вводе разработчиков в курс дела с помощью двух размещенных инструментов: **File Search** для поиска по векторному хранилищу справочника сотрудников и **Microsoft Learn MCP** Интерфейс ChatKit на React взаимодействует с серверной частью FastAPI, которая вызывает агента через Foundry **Responses API**.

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

## Предварительные требования

1. **Проект Microsoft Foundry** в регионе, поддерживающем размещенных агентов и используемые вами инструменты
   (В примере курса используется регион «Центрально-северная часть США»; проверьте [текущую доступность](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** с выполненной аутентификацией (`az login`)
3. **Azure Developer CLI** (`azd`) с расширением Microsoft Foundry для рекомендуемого развертывания
4. **Python 3.13** для размещенной среды выполнения (ChatKit также поддерживает Python 3.12), а также **Node.js 22.12+** для Vite
5. Развертывание `gpt-5.1` и векторное хранилище справочника сотрудников **в том же проекте**. При необходимости используйте [скрипт настройки векторного хранилища курса](../../../setup_vector_store.py) .
6. Роль **Foundry Project Manager** для развертывания, а также соответствующий доступ к модели и инструментам для удостоверения агента. См. [разрешения для размещенного агента](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Быстрый старт

> **Зачем нужен размещенный агент?** Агент на основе запросов позволяет Foundry выполнять конфигурацию модели, инструкций
> и поддерживаемых инструментов; размещенный агент запускает ваш собственный код и платформу.
> В этом курсе сохраняется контроль над оркестрацией Microsoft Agent Framework, зависимостями и будущими
> передачами управления, а размещением управляет Foundry.
> Развертывание ниже начинается с одного агента для ввода сотрудников в курс дела, использующего инструменты, а не с полного многоагентного
> рабочего процесса из уроков 2–3.
> Перед выбором среды выполнения для своего сценария ознакомьтесь с разделом [«Выбор типа агента» в уроке 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Настройка переменных среды

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Развертывание размещенного агента

**Вариант A. Развертывание исходного кода с помощью `azd` (рекомендуется; Docker и реестр не требуются).** Начните с
`lesson-4-agentdeployment`. Манифест использует существующие проект и модель; не создавайте новый проект только для запуска этого примера. При использовании
1.40.2 и `azd` расширения `azure.ai.agents` 1.3.1
неинтерактивная заготовка Python по умолчанию использует развертывание кода. Здесь шаблон уже выбирает его:
задает Python 3.13 и `codeConfiguration` загружает `main.py`. `azd deploy` исходный код для удаленной сборки; при этом
не **собирается соседний Dockerfile. Файл** в службе
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) исключает виртуальную среду, `.env` файлы и
другие локальные артефакты из загрузки. Развертывание и вызовы могут повлечь расходы.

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

Для `init`используйте новую целевую папку; последующие `azd` команды выполняйте и изменяйте агента в этой
инициализированной копии. Для проекта используйте **идентификатор ресурса** вместо `--project-id`его HTTPS-конечной точки API.
При развертывании считываются `azd` переменные среды, **а не** ваши значения из урока `.env`. Foundry задает `FOUNDRY_PROJECT_ENDPOINT`;
значения модели и векторного хранилища из манифеста. Дождитесь, пока ваша версия получит состояние
**active**, затем укажите `HOSTED_AGENT_NAME` в уроке `.env` имя **развернутого агента**
из `show`. Использование имени чужого агента создаст версию этого агента.
Сведения о просмотре конечной точки, файлов сеанса и журналов см. в разделе [«Эксплуатация развернутого размещенного агента»
агента](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
См. [«Размещение с помощью Agent Framework»](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Вариант B. Регистрация собственного контейнера Linux.** Используйте существующий реестр. Вам необходимы права на отправку образов,
а управляемому удостоверению проекта Foundry нужна роль **AcrPull** (или **Container Registry Repository
Reader** для реестра с поддержкой ABAC). См. [требования к контейнеру и разрешения](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Укажите `IMAGE_URI` в уроке `.env` имя сервера входа в реестр, репозиторий и уникальный тег.
Из `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry автоматически подготавливает каждую зарегистрированную версию. Необязательный файл [Bicep для реестра](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
создает только ACR и группу ресурсов; он не настраивает Foundry и не назначает роли реестра.

### 3. Запуск серверной части ChatKit

В **новом терминале в корне репозитория**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Сервер загружает `../.env`. Перейдите по адресу `http://127.0.0.1:8001/health` для проверки готовности локальной среды
без обращения к Foundry. При отправке сообщения используются удостоверение разработчика и выпуск по умолчанию указанного агента.
ChatKit сохраняет локальную историю переписки в SQLite и отправляет последние сообщения
при каждом ходе.

### 4. Запуск интерфейса ChatKit

В другом **новом терминале в корне репозитория**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Откройте `http://localhost:3000`. Vite перенаправляет запросы `/chatkit` на `127.0.0.1:8001`; если изменить порт
серверной части, укажите `BACKEND_URL` при запуске Vite. Оба сервера предназначены для **локальных демонстраций для одного пользователя**.
Серверная часть принимает `/chatkit` запросы только от точного источника браузера
`http://localhost:3000` с типом содержимого `application/json` . Запросы с отсутствующим,
`null`или отличающимся значением Origin отклоняются, в том числе запросы к API из командной строки без источника.
Эти проверки запросов браузера не являются аутентификацией.
Не предоставляйте доступ к прокси или серверной части другим пользователям. Для рабочей среды необходимы аутентификация, пользовательский
контекст хранилища, маршрут `/chatkit` того же источника и зарегистрированный общедоступный `VITE_CHATKIT_API_DOMAIN_KEY`
во время сборки интерфейса. Браузеру также необходим доступ к CDN OpenAI ChatKit.

### 5. Тестирование приложения

Откройте `http://localhost:3000` в браузере и попробуйте выполнить следующие запросы:

**Поиск сотрудников:**
- «Я здесь новенький.! Кто-нибудь работал в Microsoft?»
- «У кого есть опыт работы с Azure Functions?»

**Учебные ресурсы:**
- «Составь план обучения Kubernetes»
- «Какие сертификаты стоит получить для облачной архитектуры?»

**Помощь с программированием:**
- «Помоги написать код на Python для подключения к CosmosDB»
- «Покажи, как создать функцию Azure»

**Вопросы, охватывающие два инструмента:**
- «Я начинаю работать облачным инженером. С кем мне связаться и чему стоит научиться?»

## Структура проекта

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

## Агент и его инструменты

Размещенный агент — это **одиночный агент** (`DevOnboardingAgent`, определенный в `hosted-agent/main.py`) и охватывающий три области ввода сотрудников в курс дела. Вместо оркестрации отдельных субагентов он предоставляет каждую возможность как инструмент (или полагается непосредственно на модель):

| Возможность | Как реализована | Инструмент |
|-----------|------------------|------|
| **Поиск сотрудников и установление связей** | Размещенный в Foundry File Search по векторному хранилищу справочника сотрудников | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Обучение и повышение квалификации** | Сервер Microsoft Learn MCP (размещенный инструмент MCP) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Помощь с программированием** | Обрабатывается `gpt-5.1` непосредственно моделью — внешний инструмент не используется | — |

Агент создается с помощью `Agent(client=client, ...)` и обслуживается на порту 8088 с помощью
`ResponsesHostServer(agent).run()`. Адаптер хоста обрабатывает историю Responses; внутренняя
модель не сохраняет еще одну копию истории переписки.

> **Примечание о проектировании.** В ранних черновиках этого урока использовался `HandoffBuilder` многоагентный рабочий процесс (Триаж → специализированные агенты). В опубликованной версии используется один агент с инструментами — его проще развертывать и анализировать для ответов на вопросы при вводе сотрудников в курс дела. Пример многоагентной оркестрации и передачи управления см. в уроках 2 и 3.

## Проверка работоспособности размещенного агента (Этап CI)

«Успешное» развертывание размещенного агента лишь подтверждает, что плоскость управления приняла
определение — оно **не** подтверждает, что агент действительно отвечает. Отсутствующая зависимость,
неправильная маршрутизация модели или истекшее подключение могут привести к тому, что агент формально работает, но молчит.

В этом уроке предусмотрен облегченный **тест работоспособности** для быстрой и недорогой проверки после развертывания
с помощью [действия AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub, которое отправляет POST-запросы с подсказками на конечную точку Foundry **Responses** агента
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
и проверяет полученный текст. Тест за секунды выявляет ошибки развертывания, регрессии аутентификации,
изменения системного запроса и нарушения работы потоков.

> Тесты работоспособности **не являются** заменой полным оцениваниям из
> [урока 3](../lesson-3-agent-evals/README.md) — они дополняют их. Тесты работоспособности
> отвечают на вопросы: *"доступен ли агент, отвечает ли он и соблюдает ли базовые ожидания от запроса?"*;
> а оценивания отвечают на вопрос: *"насколько хорош ответ?"*. . Запускайте эту недорогую проверку при каждом развертывании.

### Что тестируется

Каталог находится в [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
и проверяет три области работы агента, а также соблюдение запросов и поддержку многоходовых диалогов:

| Тест | Что проверяется |
|------|------------------|
| `reachability` | Агент отвечает непустым текстом по теме |
| `employee-search` | Область поиска по файлам возвращает корректный ответ `200` (ответ зависит от данных) |
| `learning-path` | В ответе по обучению упоминается тема и предлагается план обучения |
| `coding-assistance` | В ответе по программированию приводится пример кода на Python |
| `prompt-adherence-offtopic` | В ответе не используются конкретные термины, связанные с рецептами тортов; это косвенная проверка, а не оценка качества |
| `threading-turn-1/2` | Состояние диалога сохраняется между ходами с помощью `previous_response_id` |

### Запуск в CI

Рабочий процесс проверки курса в [Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
проверяет поведение Python, сборку интерфейса, упаковку развертывания и документацию без учетной записи Azure. См.
раздел [«Проверка примеров»](../README.md#validate-the-samples) для команд локального запуска.
Проверка работоспособности с подключением к Azure выполняется отдельно: в Actions выберите **Foundry course validation → Run workflow
и запустите** для `main`, выберите `hosted` и укажите существующего агента. При этом отправляются платные запросы;
ресурсы не развертываются.

Настройте в репозитории следующие **переменные** и **секреты** для задания проверки работоспособности:

| Тип | Имя | Значение |
|------|------|-------|
| Переменная | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Переменная | `HOSTED_AGENT_NAME` | Имя развернутого агента (например, `dev-onboarding` — должно совпадать с развертыванием) |
| Секрет | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Федеративное удостоверение OIDC для `azure/login` |

Удостоверению исполнителя необходима роль **Foundry User** на уровне **проекта Foundry** для выполнения этим
примером операций Responses и conversation. Ранее эта роль называлась **Azure AI User**;
; ее идентификатор роли не изменился. Во время переименования используйте идентификатор роли:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Локальный запуск

Тот же каталог можно запустить перед отправкой изменений. Получите токен уровня плоскости данных для
`https://ai.azure.com/` и укажите для исполнителя свое развертывание:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Коды завершения: `0` все проверки пройдены, `1` проверка утверждения не пройдена, `2` ошибка исполнителя (неверный каталог / токен).

## Что проверено

Проверено 10 декабря 2026 года на временном проекте Microsoft Foundry с развертыванием `gpt-5.1` .

| Этап | Результат |
|------|--------|
| `setup_vector_store.py` ожидает индексации, затем агент отвечает на вопросы о справочнике сотрудников | Успешный запуск |
| Локальный запуск размещенного агента: ответ по справочнику с опорой на данные и ответ с кодом | Успешный запуск |
| Развертывание исходного кода, вариант A, `show`, `doctor`, два вызова в одном сеансе с воспоминанием о первом ходе | Успешный запуск с более ранней сборкой `azure.ai.agents` расширения (beta.22) и повторно с `azd` 1.40.2 и `azure.ai.agents` 1.3.1 |
| Проверки работоспособности в `hosted-agent/tests/smoke-tests.json` для развернутого агента | Первый запуск прошел 6 из 7 проверок, так как агент ответил на не относящийся к теме запрос. Инструкции по ограничению области `main.py` были уточнены, и повторный запуск прошел все 7 проверок в обеих цепочках инструментов |
| Бэкенд ChatKit для развернутого агента: потоковый ответ, воспроизведение диалога после перезапуска | Запуск в реальном времени только с предыдущей сборкой расширения. Фронтенд был собран, но не запускался в браузере |
| `azd ai agent delete --force` | Запуск в реальном времени; агент и его версии удалены |
| Офлайн-тесты (`hosted-agent` 2, `chatkit-server` 4), сборка контейнера и `/readiness` проверка | Локально проходят тесты и сборка контейнера; `/readiness` возвращает HTTP 200, а проверка работоспособности Docker проходит. Они настроены как проверки CI для pull request; обновленный рабочий процесс еще не запускался на GitHub |

**Не запускалось:** Вариант B (`deploy.py` отправка в собственный реестр и регистрация образа),
ручное тестирование GitHub Actions и сборка контейнера в CI на GitHub.

## Устранение неполадок

### Агент не отвечает
- Убедитесь, что размещенный агент развернут и работает в Microsoft Foundry
- Убедитесь, что `HOSTED_AGENT_NAME` соответствует вашему развертыванию и что версия выпуска **активна**

### Ошибки векторного хранилища
- Убедитесь, что `VECTOR_STORE_ID` настроено правильно
- Убедитесь, что в векторном хранилище есть данные о сотрудниках

### Ошибки аутентификации
- Выполните `az login` для обновления учетных данных
- Убедитесь, что у вас есть доступ к проекту Microsoft Foundry

## Ресурсы

- [Размещенные агенты Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Примеры самостоятельного размещения OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Действие GitHub для дымового тестирования ИИ](https://github.com/marketplace/actions/ai-smoke-test)
- [Дымовое тестирование агентов Microsoft Foundry с помощью GitHub Actions (блог)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Обзор службы агентов Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенты на основе промптов в службе агентов Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Использование оболочки Microsoft Copilot с агентами на основе промптов (предварительная версия)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Объявление об оболочке Microsoft Copilot и отказоустойчивости размещенных агентов](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенты на основе оболочки Microsoft Copilot в Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Сравнение декларативных агентов и агентов с пользовательским движком для Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Интеграция Microsoft Agent Framework со службой агентов Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Управление доступом на основе ролей в Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Следующие шаги

Для **выделенного тестового агента**, выполните `azd ai agent show --output json` в инициализированной копии
и подтвердите имя перед запуском `azd ai agent delete --force`. При этом удаляются **все версии**
и завершаются сеансы агента. Удалите тестовые беседы, векторное хранилище каталога сотрудников
векторное хранилище **и отдельно загруженный исходный файл** только если вы создали их для этого упражнения.
Удалите созданные вами образы. Удаляйте выделенную лабораторную
группу ресурсов только после того, как убедитесь, что в ней нет общих проектов, моделей или данных. Остановите
локальные серверы и удалите `chatkit-server/chatkit_onboarding.db` если расшифровка вам больше не нужна.

Ваш агент работает в инфраструктуре, управляемой Microsoft. Чтобы перейти к корпоративной эксплуатации —
контролируя, где хранятся его данные (суверенитет данных, частные сети, собственные службы Azure
Cosmos DB / Storage / AI Search) и управляя его инструментами, — перейдите к
**[Уроку 5: Размещенные агенты для промышленной эксплуатации](../lesson-5-hosted-agents-production/README.md)**, где
объясняется важное различие между **размещенными агентами** и **средами выполнения возможностей**.

После развертывания агента вы также можете [запускать его по расписанию с помощью процедур](../lesson-10-routines/README.md)
(предварительная версия) и [отслеживать его в промышленной среде](../lesson-12-production-monitoring/README.md).
Чтобы блокировать изменения с помощью дымовых тестов и оценок, а затем продвигать проверенную версию, см.
[Урок 13: CI/CD для агентов](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->