# Урок 4: Разгръщане на агенти с Microsoft Foundry Hosted Agents + ChatKit

В този урок ще покажем как да разположите агент, който използва инструменти, в Microsoft Foundry като хостван агент и да създадете базиран на ChatKit интерфейс, с който да взаимодействате с него.

## Архитектура

Хостваният агент е **единствен `DevOnboardingAgent`** (изпълнява се в `gpt-5.1`) който отговаря на въпроси от нови служители, използвайки два хоствани инструмента: инструмент **File Search** върху векторното хранилище с директорията на служителите и инструмента **Microsoft Learn MCP** Фронтенд на React с ChatKit комуникира с бекенд на FastAPI, който извиква агента чрез Foundry **Responses API**.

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

## Предварителни изисквания

1. **Проект в Microsoft Foundry** в регион, който поддържа хоствани агенти и използваните от вас инструменти
   (В примера за курса се използва North Central US; проверете [текущата наличност](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** с удостоверен достъп (`az login`)
3. **Azure Developer CLI** (`azd`) с разширението за Microsoft Foundry за препоръчителното разгръщане
4. **Python 3.13** за хостваната среда за изпълнение (ChatKit поддържа и Python 3.12), както и **Node.js 22.12+** за Vite
5. Едно `gpt-5.1` разгръщане и векторно хранилище с директорията на служителите **в същия проект**. Ако е необходимо, използвайте [скрипта на курса за настройване на векторното хранилище](../../../setup_vector_store.py) .
6. Ролята **Foundry Project Manager** за разгръщане и подходящ достъп до модел и инструменти за идентичността на агента. Вижте [разрешенията за хостван агент](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Бърз старт

> **Защо хостван агент?** Агентът с подкана позволява на Foundry да изпълнява конфигурация от модел, инструкции
> и поддържани инструменти; хостваният агент изпълнява ваш собствен код и рамка.
> В този курс запазвате контрола върху оркестрацията с Microsoft Agent Framework, зависимостите и бъдещите
> предавания на управлението, а Foundry управлява хостването.
> Разгръщането по-долу започва с един агент за въвеждане в работата, който използва инструмент, а не с пълния многоагентен
> работен процес от уроци 2–3.
> Прегледайте отново [Избор на тип агент в урок 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> преди да изберете среда за изпълнение за свой сценарий.

### 1. Настройване на променливите на средата

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Разгръщане на хоствания агент

**Вариант A: Разгръщане на изходния код с `azd` (препоръчително; не са необходими Docker или регистър).** Започнете от
`lesson-4-agentdeployment`. Манифестът използва съществуващия проект и модел; не създавайте нов проект само за да изпълните тази извадка. С
създавайте нов проект само за да изпълните тази извадка. С `azd` 1.40.2 и разширението `azure.ai.agents` 1.3.1
при интерактивното изпълнение за Python по подразбиране се създава скелет с разгръщане на код. Тук шаблонът
вече го избира: `codeConfiguration` задава Python 3.13 и `main.py`. `azd deploy` качва
изходния код за отдалечено изграждане; то не **изгражда** съседния Dockerfile. Услугата
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) изключва виртуалната среда, `.env` файловете
и други локални артефакти от качването. За разгръщанията и извикванията може да се начисляват такси.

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

Използвайте нова целева директория за `init`; изпълнявайте следващите `azd` команди и правете промени в агента в това
инициализирано копие. Използвайте идентификатора на ресурса на проекта **идентификатор на ресурса** за `--project-id`, а не неговата HTTPS API крайна точка.
При разгръщането се чете променливата на `azd` средата, **а не** вашия урок `.env`. Foundry инжектира `FOUNDRY_PROJECT_ENDPOINT`;
стойностите за модела и векторното хранилище от манифеста. Изчакайте вашата версия да покаже
**активна**, и след това задайте `HOSTED_AGENT_NAME` в урока `.env` на **името на разположения агент**
от `show`. Повторното използване на името на чужд агент би създало версия на неговия агент.
За да проверите крайната точка, файловете на сесията и регистрационните файлове, вижте [Управление на разположен хостван
агент](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Вижте [хостване с Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Вариант B: Регистриране на собствен контейнер за Linux.** Използвайте съществуващ регистър. Необходими са ви права за изпращане
и управляваната идентичност на проекта във Foundry трябва да има **AcrPull** (или **Container Registry Repository
Reader** в регистър с разрешения, базирани на атрибути). Вижте [изискванията и разрешенията за контейнерите](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Задайте `IMAGE_URI` в урока `.env` на сървъра за влизане в регистъра, хранилището и уникален етикет.
От `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry автоматично подготвя всяка регистрирана версия. Незадължителният [Bicep за регистъра](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
създава само ACR и група ресурси; не конфигурира Foundry и не задава роли за регистъра.

### 3. Стартиране на бекенда на ChatKit

В **нов терминал в основната директория на хранилището**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Сървърът зарежда `../.env`. Посетете `http://127.0.0.1:8001/health` за да проверите готовността локално
без да извиквате Foundry. Когато изпратите съобщение, той използва вашата идентичност на разработчик и подразбиращата се версия на посочения агент
ChatKit съхранява локален препис в собствена SQLite база данни и изпраща последните съобщения
при всеки ход.

### 4. Стартиране на фронтенда на ChatKit

В друг **нов терминал в основната директория на хранилището**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Отворете `http://localhost:3000`. Vite препраща заявките `/chatkit` към `127.0.0.1:8001`; ако промените
порта на бекенда, задайте `BACKEND_URL` при стартиране на Vite. И двата сървъра са **локални демонстрации за един потребител**.
Не излагайте проксито или бекенда на други потребители. За производствена среда са необходими удостоверяване, контекст на хранилището, специфичен за потребителя,
маршрут от същия произход `/chatkit` и регистриран публичен `VITE_CHATKIT_API_DOMAIN_KEY`
при изграждането на фронтенда. Браузърът също трябва да има достъп до CDN на OpenAI ChatKit.

### 5. Тестване на приложението

Отворете `http://localhost:3000` в браузъра си и изпробвайте следните заявки:

**Търсене на служители:**
- „Нов съм тук! Работил ли е някой в Microsoft?“
- „Кой има опит с Azure Functions?“

**Учебни ресурси:**
- „Създай учебен план за Kubernetes“
- „Кои сертификати трябва да придобия за облачна архитектура?“

**Помощ с програмирането:**
- „Помогни ми да напиша код на Python за свързване с CosmosDB“
- „Покажи ми как да създам Azure Function“

**Въпроси, използващи два инструмента:**
- „Започвам работа като облачен инженер. С кого трябва да се свържа и какво трябва да науча?“

## Структура на проекта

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

## Агентът и неговите инструменти

Хостваният агент е **единствен агент** (`DevOnboardingAgent`, дефиниран в `hosted-agent/main.py`) който обхваща три области, свързани с въвеждането в работата. Вместо да оркестрира отделни подагенти, той предоставя всяка възможност като инструмент (или разчита директно на модела):

| Възможност | Как се обработва | Инструмент |
|-----------|------------------|------|
| **Търсене на служители и контакти** | Хостваният във Foundry File Search върху векторното хранилище с директорията на служителите | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Обучение и развитие** | Сървър Microsoft Learn MCP (хостван MCP инструмент) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Помощ при програмиране** | Обработва се директно от `gpt-5.1` модела — без външен инструмент | — |

Агентът се създава с `Agent(client=client, ...)` и се обслужва на порт 8088 с
`ResponsesHostServer(agent).run()`. Хост адаптерът обработва хронологията Responses; вътрешният клиент на модела
не съхранява втори екземпляр на преписа.

> **Бележка за проекта.** В по-ранните чернови на този урок се използваше `HandoffBuilder` многоагентен работен процес (Триаж → специализирани агенти). Доставеният агент е един агент, използващ инструменти, което улеснява разгръщането и обмислянето му за въпроси и отговори при въвеждане в работата. За пример за многоагентна оркестрация и предаване на управлението вижте уроци 2 и 3.

## Тестване на хоствания агент (в CI)

Успешното разгръщане на хостван агент доказва само, че равнината за управление е приела
дефиницията — то **не** доказва, че агентът действително отговаря. Липсваща зависимост,
неправилно насочване към модел или изтекла връзка могат да доведат до агент, който показва зелено състояние, но мълчи.

В този урок е включен олекотен **проверочен тест** който служи като бърза и евтина проверка след разгръщане
с помощта на [действието AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
в GitHub, което изпраща POST заявки с подкани до Foundry **Responses** крайната точка
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
и проверява върнатия текст. За секунди открива неработещи разгръщания, регресии в удостоверяването,
отклонения в системната подкана и проблеми с нишките.

> Проверочните тестове **не са** заместител на пълните оценки в
> [урок 3](../lesson-3-agent-evals/README.md) — те ги допълват. Проверочните тестове
> отговарят на въпроса *"достъпен ли е агентът, отговаря ли и спазва ли основните очаквания към подканите?"*;
> оценките отговарят на въпроса *"колко добър е отговорът?"*. Изпълнявайте тази евтина проверка при всяко разгръщане.

### Какво се тества

Каталогът се намира в [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
и проверява трите области на агента, както и спазването на подканите и работата с многоходови разговори:

| Тест | Какво проверява |
|------|------------------|
| `reachability` | Агентът отговаря с непразен текст по темата |
| `employee-search` | Областта за търсене на файлове връща валиден отговор `200` (отговорът зависи от данните) |
| `learning-path` | Областта за обучение отразява темата и създава отговор във формат на учебен план |
| `coding-assistance` | Областта за програмиране връща отговор на Python с форма на код |
| `prompt-adherence-offtopic` | Отговорът избягва конкретни термини за рецепти за торта; това е заместителна проверка, а не оценка на качеството |
| `threading-turn-1/2` | Състоянието на разговора се запазва между ходовете чрез `previous_response_id` |

### Изпълнение в CI

Работният процес за проверка на курса във [Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
проверява поведението на Python, изграждането на фронтенда, пакетите за разгръщане и документацията без акаунт в Azure. Вижте
Валидиране на примерите [за локалните команди.](../README.md#validate-the-samples) Проверкочният тест, свързан с Azure, е отделен: в Actions изберете
Foundry course validation → Run **workflow
на** , изберете `main`и посочете съществуващ агент. Тестът изпраща подкани, за които се начислява такса; `hosted` той не разгръща ресурси.
Конфигурирайте следните променливи на хранилището

и **секрети** за проверочната задача: **Тип** Име

| Стойност | Променлива | Променлива |
|------|------|-------|
| Разположено име на агента | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| напр. | `HOSTED_AGENT_NAME` | — трябва да съвпада с вашето разгръщане (Секрет `dev-onboarding` Федерирана идентичност OIDC за) |
| Идентичността на изпълнителя се нуждае от ролята | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Foundry User `azure/login` |

в обхвата на проекта **Foundry** за операциите Responses и разговорите на тази **извадка. Тази роля преди се наричаше** Azure AI User
идентификаторът ѝ остава непроменен. Използвайте идентификатора на ролята по време на преименуването: **Изпълнение локално**;
Можете да изпълните същия каталог преди изпращането. Вземете токен за равнината за данни, обхванат до

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### и насочете изпълнителя към вашето разгръщане:

Кодове за изход:
`https://ai.azure.com/` всичко премина успешно,

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

неуспешна проверка на твърдение, `0` грешка на изпълнителя `1` невалиден каталог `2` токен (Какво е валидирано / Проверено на 10 декември 2026 г. спрямо временен проект в Microsoft Foundry с разгръщане).

## Стъпка

Резултат `gpt-5.1` изчаква индексирането, след което агентът отговаря на въпроси за директорията на служителите

| Изпълнява се успешно | Хостваният агент, изпълнен локално: отговор за директорията, основан на данни, и отговор с код |
|------|--------|
| `setup_vector_store.py` Изпълнява се успешно | Разгръщане на изходния код, вариант A, |
| , две извиквания в една сесия, които припомнят първия ход | Изпълнява се успешно с по-ранна версия на разширението |
| бета.22 `show`, `doctor`и отново с | 1.40.2 и проверочните случаи в `azure.ai.agents` срещу разположения агент (Първото изпълнение премина с резултат 6 от 7, защото агентът отговори на заявка извън темата. Инструкциите за обхвата в) бяха уточнени, а повторното изпълнение след това премина със 7 от 7 и в двете вериги от инструменти `azd` Бекендът на ChatKit спрямо разположения агент: поточно предаван отговор, възпроизвеждане на разговора след рестартиране `azure.ai.agents` 1.3.1 |
| Изпълнено успешно само с по-ранната версия на разширението. Фронтендът беше изграден, но не беше тестван в браузър `hosted-agent/tests/smoke-tests.json` Изпълнява се успешно; агентът и версиите му бяха премахнати | Изпълнява се успешно `main.py` Разгръщането с по-ранна версия на разширението |
| Изпълнява се успешно с по-ранната версия на разширението. Фронтендът беше изграден, но не беше тестван в браузър | Изпълнява се успешно; агентът и версиите му бяха премахнати |
| `azd ai agent delete --force` | Изпълнява се успешно; агентът и версиите му бяха премахнати |
| Офлайн тестове (`hosted-agent` 2, `chatkit-server` 4), изграждането на контейнера и `/readiness` проверката | Тестовете и изграждането на контейнера преминават локално; `/readiness` връща HTTP 200 и проверката за изправност на Docker преминава. Те са конфигурирани като CI проверки за заявките за изтегляне; преработеният работен поток все още не е изпълнен в GitHub |

**Не е изпълнено:** Вариант Б (`deploy.py` изпращане към собствен регистър и регистриране на образа),
ръчната задача за smoke тест в GitHub Actions и изграждането на контейнера в CI, хоствано от GitHub.

## Отстраняване на неизправности

### Агентът не отговаря
- Проверете дали хостваният агент е внедрен и работи в Microsoft Foundry
- Проверете дали `HOSTED_AGENT_NAME` съответства на внедряването ви и дали версия на изданието е **активна**

### Грешки във векторното хранилище
- Уверете се, че `VECTOR_STORE_ID` е зададено правилно
- Проверете дали векторното хранилище съдържа данните за служителите

### Грешки при удостоверяване
- Изпълнете `az login` за обновяване на идентификационните данни
- Уверете се, че имате достъп до проекта в Microsoft Foundry

## Ресурси

- [Хоствани агенти на Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Примери за самостоятелно хостване на OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHub Action за AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Тестване на агенти на Microsoft Foundry със smoke тестове в GitHub Actions (статия)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Общ преглед на Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенти с подкани в Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Използване на Microsoft Copilot harness с агенти с подкани (предварителна версия)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Обявяване на Microsoft Copilot harness и устойчивост на хостваните агенти](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенти, задвижвани от Microsoft Copilot harness в Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Сравнение на декларативни агенти и агенти с персонализиран механизъм за Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Интегриране на Microsoft Agent Framework с Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Контрол на достъпа въз основа на роли в Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Следващи стъпки

За **специализиран тестов агент**, изпълнете `azd ai agent show --output json` в инициализираното копие
и потвърдете името, преди да го изпълните `azd ai agent delete --force`. Така се изтриват **всички версии**
и се прекратяват сесиите на агента. Премахнете всички тестови разговори, employee-directory
векторно хранилище **и отделно качения му изходен файл** само ако сте ги създали за това упражнение.
Премахнете изображенията, които сте създали. Изтрийте специализираната лабораторна
група ресурси само след като се уверите, че тя не съдържа споделени проекти, модели или данни. Спрете
локалните сървъри и изтрийте `chatkit-server/chatkit_onboarding.db` ако вече не ви е необходим преписът му.

Агентът ви работи на инфраструктура, управлявана от Microsoft. За да го внедрите в производствена корпоративна среда —
като контролирате къде се съхраняват данните му (суверенитет на данните, частна мрежа, използване на собствен Azure
Cosmos DB / Storage / AI Search) и управление на инструментите му — продължете към
**[Урок 5: Хоствани агенти за производствена среда](../lesson-5-hosted-agents-production/README.md)**, който
обяснява съществената разлика между **хостваните агенти** и **хостовете на възможности**.

След като внедрите агента, можете също да [го изпълнявате по график с помощта на процедури](../lesson-10-routines/README.md)
(предварителна версия) и [да го наблюдавате в производствена среда](../lesson-12-production-monitoring/README.md).
За да ограничавате промените чрез smoke тестове и оценки, а след това да промотирате тествана версия, вижте
[Урок 13: CI/CD за агенти](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->