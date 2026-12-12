# Урок 4: Развертывание агента с помощью Microsoft Foundry Hosted Agents + ChatKit

В этом уроке показано, как развернуть агента, использующего инструменты, в Microsoft Foundry в качестве размещенного агента и создать интерфейс на основе ChatKit для взаимодействия с ним.

## Архитектура

Размещенный агент — это **одиночный `DevOnboardingAgent`** (работающий `gpt-5.1`) который отвечает на вопросы о введении разработчиков в должность, используя два размещенных инструмента: **инструмент File Search** для векторного хранилища каталога сотрудников и **инструмент Microsoft Learn MCP** . Интерфейс на React с ChatKit взаимодействует с серверной частью FastAPI, которая вызывает агента через Foundry **Responses API**.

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
   (В примере курса используется регион North Central US; проверьте [текущую доступность](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** с выполненной аутентификацией (`az login`)
3. **Azure Developer CLI** (`azd`) с расширением Microsoft Foundry для рекомендуемого способа развертывания
4. **Python 3.13** для размещенной среды выполнения (ChatKit также поддерживает Python 3.12), а **Node.js 22.12+** для Vite
5. Развернутый `gpt-5.1` экземпляр и векторное хранилище каталога сотрудников **в том же проекте**. При необходимости используйте [скрипт настройки векторного хранилища курса](../../../setup_vector_store.py) .
6. Роль **Foundry Project Manager** для развертывания, а также соответствующий доступ к моделям и инструментам для удостоверения агента. См. [разрешения размещенного агента](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Быстрый запуск

> **Зачем нужен размещенный агент?** Prompt-агент позволяет Foundry запускать конфигурацию модели, инструкций
> и поддерживаемых инструментов; размещенный агент запускает ваш собственный код и фреймворк.
> В этом курсе сохраняется контроль над оркестрацией Microsoft Agent Framework, зависимостями и будущими
> передачами управления, а размещением управляет Foundry.
> Ниже развертывается один агент для введения в должность, использующий инструменты, а не полный многоагентный
> рабочий процесс из уроков 2–3.
> Прежде чем выбирать среду выполнения для своего сценария, вернитесь к разделу [«Выбор типа агента» в уроке 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Настройте переменные среды

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Разверните размещенного агента

**Вариант A: развертывание исходного кода с помощью `azd` (рекомендуется; Docker и реестр не требуются).** Начните с
`lesson-4-agentdeployment`. Манифест использует существующий проект и модель; не создавайте
новый проект только ради запуска этого примера. При использовании `azd` 1.40.2 и `azure.ai.agents` 1.3.1
расширения неинтерактивный шаблон Python по умолчанию выбирает развертывание кода. В этом случае шаблон
уже выбирает его: `codeConfiguration` указывает Python 3.13 и `main.py`. `azd deploy` загружает
исходный код для удаленной сборки; он **не** собирает расположенный рядом Dockerfile. Служба с помощью
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) исключает из загрузки виртуальное окружение, `.env` файлы и
другие локальные артефакты. За развертывания и вызовы может взиматься плата.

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

Используйте новый целевой каталог для `init`; последующие `azd` команды выполняйте и изменения агента вносите в этой
инициализированной копии. Используйте идентификатор ресурса проекта **ресурса** для `--project-id`, а не его конечную точку HTTPS API.
При развертывании считывается `azd` окружение, **а не** ваш урок `.env`. Foundry внедряет значения модели и векторного хранилища из манифеста. `FOUNDRY_PROJECT_ENDPOINT`;
Дождитесь, пока для вашей версии появится состояние
**active**, , затем задайте `HOSTED_AGENT_NAME` в уроке `.env` значение **имени развернутого агента**
из `show`. Использование имени чужого агента создаст новую версию этого агента.
Сведения о проверке конечной точки, файлов сеанса и журналов см. в разделах [«Работа с развернутым размещенным
агентом»](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
и [«Размещение с помощью Agent Framework»](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Вариант B: зарегистрируйте собственный контейнер Linux.** Используйте существующий реестр. Вам необходим доступ на отправку образов,
а управляемому удостоверению проекта Foundry требуется роль **AcrPull** (или **Container Registry Repository
Reader** в реестре с поддержкой ABAC). См. [требования к контейнерам и разрешения](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Задайте `IMAGE_URI` в уроке `.env` адрес сервера входа в реестр, репозиторий и уникальный тег.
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

### 3. Запустите серверную часть ChatKit

В **новом терминале из корневого каталога репозитория**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Сервер загружает `../.env`. Перейдите по адресу `http://127.0.0.1:8001/health` , чтобы проверить готовность локального приложения
без обращения к Foundry. При отправке сообщения используются удостоверение разработчика и выпуск агента по умолчанию
. ChatKit сохраняет локальную историю диалога в SQLite и отправляет последние сообщения
при каждом ходе.

### 4. Запустите интерфейс ChatKit

В другом **новом терминале из корневого каталога репозитория**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Откройте `http://localhost:3000`. Vite проксирует запросы `/chatkit` на `127.0.0.1:8001`; при изменении порта
серверной части задайте `BACKEND_URL` при запуске Vite. Оба сервера предназначены для локальных демонстраций с одним пользователем **Не предоставляйте доступ к прокси или серверной части другим пользователям. Для рабочей среды нужны аутентификация, контекст хранилища для конкретного пользователя,**.
маршрут с тем же источником
и зарегистрированный публичный маршрут `/chatkit` на этапе сборки интерфейса. Браузеру также необходим доступ к CDN OpenAI ChatKit. `VITE_CHATKIT_API_DOMAIN_KEY`
на этапе сборки интерфейса. Браузеру также необходим доступ к CDN OpenAI ChatKit.

### 5. Протестируйте приложение

Откройте `http://localhost:3000` в браузере и попробуйте следующие запросы:

**Поиск сотрудников:**
- «Я здесь новичок! Кто-нибудь работал в Microsoft?»
- «У кого есть опыт работы с Azure Functions?»

**Учебные ресурсы:**
- «Составь план обучения Kubernetes»
- «Какие сертификаты мне стоит получить по архитектуре облачных решений?»

**Помощь с программированием:**
- «Помоги написать код на Python для подключения к CosmosDB»
- «Покажи, как создать Azure Function»

**Вопросы, затрагивающие два инструмента:**
- «Я начинаю работать облачным инженером. С кем мне стоит познакомиться и что изучить?»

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

Размещенный агент — это **один агент** (`DevOnboardingAgent`, определенный в `hosted-agent/main.py`) , который охватывает три области введения в должность. Вместо оркестрации отдельных подагентов он предоставляет каждую возможность в виде инструмента (или полагается непосредственно на модель):

| Возможность | Реализация | Инструмент |
|-----------|------------------|------|
| **Поиск сотрудников и установление контактов** | Размещенный в Foundry File Search для векторного хранилища каталога сотрудников | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Обучение и повышение квалификации** | Сервер Microsoft Learn MCP (размещенный инструмент MCP) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Помощь с программированием** | Обрабатывается `gpt-5.1` непосредственно моделью — без внешнего инструмента | — |

Агент создается с помощью `Agent(client=client, ...)` и обслуживается на порту 8088 с помощью
`ResponsesHostServer(agent).run()`. Адаптер хоста обрабатывает историю Responses; внутренний клиент
модели также не сохраняет дублирующую историю диалога.

> **Примечание о проектировании.** В ранних версиях этого урока использовался `HandoffBuilder` многоагентный рабочий процесс (Триаж → специализированные агенты). В опубликованном варианте используется один агент с инструментами: его проще развертывать и анализировать для ответов на вопросы о введении в должность. Пример многоагентной оркестрации и передачи управления см. в уроках 2 и 3.

## Дымовое тестирование размещенного агента (этап CI)

Успешное развертывание размещенного агента доказывает лишь то, что плоскость управления приняла
определение, но **не** то, что агент действительно отвечает. Отсутствующая зависимость,
неверная маршрутизация модели или истекшее подключение могут привести к тому, что агент будет числиться исправным, но молчать.

В этом уроке предусмотрен облегченный **дымовой тест** , который служит быстрым и недорогим этапом проверки после развертывания
. В нем используется действие GitHub [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
для отправки POST-запросов с промптами агенту на конечную точку Foundry **Responses** и проверки возвращенного текста
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
. За секунды он выявляет ошибки развертывания, проблемы аутентификации,
отклонения системного промпта и сбои в работе потоков.

> Дымовые тесты **не** заменяют полную оценку из
> [урока 3](../lesson-3-agent-evals/README.md) — они дополняют ее. Дымовые тесты отвечают на вопрос:
> «Доступен ли *"агент, отвечает ли он и соблюдает ли базовые ожидания от промпта?»?"*;
> Оценка отвечает на вопрос: *"«Насколько хорош ответ?»?"*. Запускайте недорогую проверку при каждом развертывании.

### Что тестируется

Каталог находится в [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
и проверяет три области работы агента, соблюдение промптов и обработку нескольких ходов диалога:

| Тест | Что проверяется |
|------|------------------|
| `reachability` | Агент возвращает непустой текст по теме |
| `employee-search` | В ответе для области поиска по файлам есть содержательные данные `200` (ответ зависит от данных) |
| `learning-path` | В ответе по обучению повторяется тема и формируется план обучения |
| `coding-assistance` | В области программирования возвращается ответ на Python, похожий на код |
| `prompt-adherence-offtopic` | В ответе не используются конкретные термины из рецептов тортов; это косвенная проверка, а не оценка качества |
| `threading-turn-1/2` | Состояние диалога сохраняется между ходами с помощью `previous_response_id` |

### Запуск в CI

Рабочий процесс проверки курса [Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
проверяет поведение Python, сборку интерфейса, упаковку развертывания и документацию без учетной записи Azure. См.
раздел [«Проверка примеров»](../README.md#validate-the-samples) для команд локального запуска.
Дымовой тест с подключением к Azure выполняется отдельно: в Actions выберите **«Проверка курса Foundry → Запустить
рабочий процесс»** для ветки `main`, выберите `hosted` и укажите существующего агента. Отправка промптов тарифицируется;
ресурсы не развертываются.

Настройте для репозитория следующие **переменные** и **секреты** для задания дымового тестирования:

| Тип | Имя | Значение |
|------|------|-------|
| Переменная | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Переменная | `HOSTED_AGENT_NAME` | Имя развернутого агента (например, `dev-onboarding` — должно совпадать с именем развернутого агента) |
| Секрет | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Федеративное удостоверение OIDC для `azure/login` |

Удостоверению исполнителя нужна роль **Foundry User** в области действия **проекта Foundry** для операций с Responses и диалогами в этом
примере. Ранее эта роль называлась **Azure AI User**;
; ее идентификатор не изменился. Во время перехода на новое название используйте идентификатор роли:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Локальный запуск

Тот же каталог можно запустить до отправки изменений. Получите токен плоскости данных с областью действия
`https://ai.azure.com/` и укажите развертывание для запуска тестов:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Коды завершения: `0` все проверки пройдены, `1` утверждение не выполнено, `2` ошибка запуска (некорректный каталог / токен).

## Что проверено

Проверено 10 декабря 2026 года в тестовом проекте Microsoft Foundry с развертыванием `gpt-5.1` .

| Этап | Результат |
|------|--------|
| `setup_vector_store.py` ожидает индексации, затем агент отвечает на вопросы о каталоге сотрудников | Выполнено в рабочей среде |
| Локальный запуск размещенного агента: обоснованный ответ о каталоге и ответ с кодом | Выполнено в рабочей среде |
| Развертывание исходного кода, вариант A, `show`, `doctor`, два вызова в одном сеансе с воспоминанием о первом ходе | Выполнено в рабочей среде с предыдущей сборкой расширения `azure.ai.agents` расширения (beta.22) и повторно с `azd` 1.40.2 и `azure.ai.agents` 1.3.1 |
| Сценарии дымового тестирования в `hosted-agent/tests/smoke-tests.json` для развернутого агента | Первый запуск прошел 6 из 7 проверок, поскольку агент ответил на запрос не по теме. Инструкции по ограничению области действия в `main.py` были уточнены, после чего повторный запуск прошел все 7 из 7 проверок в обоих наборах инструментов |
| Серверная часть ChatKit с развернутым агентом: потоковый ответ и воспроизведение диалога после перезапуска | Запуск в рабочей среде только с предыдущей сборкой расширения. Интерфейс был собран, но не проверялся в браузере |
| `azd ai agent delete --force` | Выполнено в рабочей среде; агент и его версии удалены |
| Офлайн-тесты (`hosted-agent` 2, `chatkit-server` 4), сборка контейнера и `/readiness` проверка | Тесты и сборка контейнера проходят локально; `/readiness` возвращает HTTP 200, а проверка работоспособности Docker проходит успешно. Они настроены как проверки CI для запросов на включение изменений; переписанный рабочий процесс ещё не запускался на GitHub |

**Не запускалось:** Вариант B (`deploy.py` загрузка образа в собственный реестр и регистрация образа), а также
ручное задание проверки GitHub Actions и сборка контейнера в CI на GitHub.

## Устранение неполадок

### Агент не отвечает
- Убедитесь, что размещённый агент развёрнут и работает в Microsoft Foundry
- Убедитесь, что `HOSTED_AGENT_NAME` соответствует вашему развёртыванию и что версия выпуска **активна**

### Ошибки векторного хранилища
- Убедитесь, что `VECTOR_STORE_ID` настроен правильно
- Убедитесь, что в векторном хранилище содержатся данные о сотрудниках

### Ошибки аутентификации
- Выполните `az login` для обновления учётных данных
- Убедитесь, что у вас есть доступ к проекту Microsoft Foundry

## Ресурсы

- [Размещённые агенты Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Примеры самостоятельного размещения OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Действие GitHub AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Проверка агентов Microsoft Foundry с помощью GitHub Actions (блог)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Обзор Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенты на основе запросов в Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Использование среды Microsoft Copilot с агентами на основе запросов (предварительная версия)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Объявление о среде Microsoft Copilot и устойчивости размещённых агентов](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенты на основе среды Microsoft Copilot в Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Сравнение декларативных агентов и агентов с пользовательским движком для Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Интеграция Microsoft Agent Framework с Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Управление доступом на основе ролей в Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Дальнейшие шаги

Для **выделенного тестового агента**, выполните `azd ai agent show --output json` в инициализированной копии
и подтвердите имя перед запуском `azd ai agent delete --force`. Это удалит **все версии**
и завершит сеансы агента. Удалите все тестовые диалоги и векторное хранилище каталога сотрудников
векторное хранилище **и отдельно загруженный исходный файл** только если вы создали их для этого упражнения.
Удалите все созданные вами образы. Удаляйте выделенную для лабораторной работы
группу ресурсов, только убедившись, что в ней нет общих проектов, моделей или данных. Остановите
локальные серверы и удалите `chatkit-server/chatkit_onboarding.db` если вам больше не нужна его расшифровка.

Ваш агент работает в инфраструктуре под управлением Microsoft. Чтобы подготовить его к промышленной эксплуатации в организации —
контролируя, где хранятся его данные ((суверенитет данных, частные сети, использование собственных ресурсов Azure
Cosmos DB / Storage / AI Search) и управляя его инструментами — перейдите к
**[Урок 5: Размещённые агенты для промышленной эксплуатации](../lesson-5-hosted-agents-production/README.md)**, где
объясняется важное различие между **Hosted Agents** и **Capability Hosts**.

После развёртывания агента вы также можете [запускать его по расписанию с помощью процедур](../lesson-10-routines/README.md)
(предварительная версия) и [отслеживать его работу в промышленной среде](../lesson-12-production-monitoring/README.md).
Чтобы проверять изменения с помощью дымовых тестов и оценок, а затем продвигать протестированную версию, см.
[Урок 13: CI/CD для агентов](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->