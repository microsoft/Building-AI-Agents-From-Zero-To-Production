# Урок 4: Разгръщане на агенти с Microsoft Foundry Hosted Agents + ChatKit

В този урок се показва как да разгърнете агент, който използва инструменти, в Microsoft Foundry като хостван агент и да създадете интерфейс с ChatKit, с който да взаимодействате с него.

## Архитектура

Хостваният агент е **единичен `DevOnboardingAgent`** (който работи на `gpt-5.1`) и отговаря на въпроси от нови служители и разработчици, като използва два хоствани инструмента: **търсене във файлове** — инструмент за векторното хранилище с данни за служителите — и инструмента **Microsoft Learn MCP** . React интерфейс с ChatKit комуникира с бекенд на FastAPI, който извиква агента чрез **Responses API**.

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

1. **Проект в Microsoft Foundry** в регион, който поддържа хоствани агенти и инструментите, които използвате
   (В примера в курса се използва North Central US; проверете [текущата наличност](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** с удостоверена сесия (`az login`)
3. **Azure Developer CLI** (`azd`) с разширението за Microsoft Foundry за препоръчвания начин на разгръщане
4. **Python 3.13** за хостваната среда за изпълнение (ChatKit поддържа и Python 3.12), а **Node.js 22.12+** за Vite
5. Разгръщане `gpt-5.1` и векторно хранилище с данни за служителите **в същия проект**. Ако е необходимо, използвайте [скрипта на курса за настройка на векторното хранилище](../../../setup_vector_store.py) .
6. Роля **Foundry Project Manager** за разгръщане, както и подходящ достъп до модели и инструменти за самоличността на агента. Вижте [разрешенията за хоствани агенти](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Бърз старт

> **Защо хостван агент?** Prompt агентът позволява на Foundry да изпълнява конфигурация от модел, инструкции
> и поддържани инструменти; хостваният агент изпълнява собствен код и рамка.
> В този курс запазваме контрола върху оркестрацията чрез Microsoft Agent Framework, зависимостите и бъдещите
> предавания на управлението, а Foundry се грижи за хостването.
> Разгръщането по-долу започва с един агент за въвеждане в работата, който използва инструменти, а не с пълния многоагентен
> работен поток от уроци 2–3.
> Преди да изберете среда за изпълнение за своя сценарий, прегледайте [Избор на тип агент в урок 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Настройте променливите на средата

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Разгърнете хоствания агент

**Вариант А: Разгърнете изходния код с `azd` (препоръчва се; не са необходими Docker или регистър).** Започнете от
`lesson-4-agentdeployment`. Манифестът използва съществуващия проект и модел; не създавайте нов проект само за да изпълните този пример. С
1.40.2 и разширението `azd` разширението `azure.ai.agents` 1.3.1
шаблонът за Python, изпълняван без интерактивен режим, по подразбиране създава конфигурация за разгръщане на код. Тук шаблонът вече избира тази конфигурация:
посочва Python 3.13 и `codeConfiguration` качва `main.py`. `azd deploy` изходния код за отдалечено компилиране; той
не **компилира Dockerfile в същата папка. Настройката на услугата** изключва виртуалната среда,
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) файловете `.env` и
другите локални артефакти от качването. Разгръщането и извикванията може да доведат до такси.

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

Използвайте нова целева директория за `init`; изпълнявайте следващите `azd` команди и променяйте агента в това
инициализирано копие. За **използвайте идентификатора на ресурса** на проекта `--project-id`, а не неговата HTTPS крайна точка на API.
Разгръщането чете `azd` средата **—** а не вашия урок `.env`. Foundry задава `FOUNDRY_PROJECT_ENDPOINT`;
стойностите за модела и векторното хранилище се предоставят от манифеста. Изчакайте, докато версията ви отчете състояние
**active**, и след това задайте `HOSTED_AGENT_NAME` в урока `.env` името на **разгърнатия агент**
от `show`. Повторното използване на името на чужд агент ще създаде версия на неговия агент.
За да проверите крайната точка, файловете на сесията и регистрационните файлове, вижте [Управление на разгърнат
агент](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Вижте [хостване с Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Вариант Б: Регистрирайте собствен Linux контейнер.** Използвайте съществуващ регистър. Трябва да имате разрешение за качване,
а управляваната самоличност на проекта Foundry трябва да има ролята **AcrPull** (или **Container Registry Repository
Reader** в регистър с активиран ABAC). Вижте [изискванията за контейнера и разрешенията](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Задайте `IMAGE_URI` в урока `.env` сървъра за влизане в регистъра, хранилището и уникален маркер.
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

Foundry автоматично подготвя всеки регистриран вариант. Незадължителният [Bicep за регистъра](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
създава само ACR и група ресурси; той не конфигурира Foundry и не задава роли в регистъра.

### 3. Стартирайте бекенда на ChatKit

В **нов терминал в главната директория на хранилището**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Сървърът зарежда `../.env`. Посетете `http://127.0.0.1:8001/health` за да проверите готовността на локалната среда
без да извиквате Foundry. При изпращане на съобщение се използва вашата самоличност на разработчик и версията по подразбиране на агента с посоченото име.
ChatKit съхранява собствена локална SQLite стенограма и изпраща последните съобщения
при всеки ход.

### 4. Стартирайте интерфейса на ChatKit

В друг **нов терминал в главната директория на хранилището**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Отворете `http://localhost:3000`. Vite препраща заявки `/chatkit` към `127.0.0.1:8001`; ако промените порта на
бекенда, задайте `BACKEND_URL` при стартиране на Vite. И двата сървъра са **локални демонстрации за един потребител**.
Бекендът приема `/chatkit` заявки само от точния източник на браузъра
`http://localhost:3000` с тип съдържание `application/json` . Заявките с липсващ
`null`, или различен Origin се отхвърлят, включително API извиквания от командния ред без Origin.
Тези проверки на браузърните заявки не са удостоверяване.
Не излагайте прокси сървъра или бекенда на други потребители. За продукционна среда са необходими удостоверяване, специфичен за потребителя
контекст на хранилището, маршрут от същия източник `/chatkit` и регистриран публичен `VITE_CHATKIT_API_DOMAIN_KEY`
по време на компилацията на интерфейса. Браузърът трябва да има достъп и до CDN на OpenAI ChatKit.

### 5. Тествайте приложението

Отворете `http://localhost:3000` в браузъра си и изпробвайте следните заявки:

**Търсене на служители:**
- „Току-що започнах работа тук! Работил ли е някой в Microsoft?“
- „Кой има опит с Azure Functions?“

**Учебни ресурси:**
- „Създай учебен план за Kubernetes“
- „Кои сертификати трябва да получа за облачна архитектура?“

**Помощ с програмирането:**
- „Помогни ми да напиша Python код за свързване с CosmosDB“
- „Покажи ми как да създам Azure Function“

**Въпроси, обхващащи два инструмента:**
- „Започвам работа като облачен инженер. С кого да се свържа и какво да науча?“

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

Хостваният агент е **един агент** (`DevOnboardingAgent`, дефиниран в `hosted-agent/main.py`) който обхваща три области от въвеждането в работата. Вместо да оркестрира отделни подагенти, той предоставя всяка възможност като инструмент (или разчита директно на модела):

| Възможност | Начин на обработка | Инструмент |
|-----------|------------------|------|
| **Търсене на служители и контакти** | Хостваното във Foundry търсене във файлове върху векторното хранилище с данни за служителите | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Обучение и квалификация** | Сървър Microsoft Learn MCP (хостван MCP инструмент) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Помощ при програмиране** | Обработва се директно от `gpt-5.1` модела — без външен инструмент | — |

Агентът се създава с `Agent(client=client, ...)` и се предоставя на порт 8088 чрез
`ResponsesHostServer(agent).run()`. Хост адаптерът обработва историята в Responses; вътрешният клиент на модела
не съхранява допълнително дублирана стенограма.

> **Бележка за дизайна.** В по-ранни чернови на този урок се използваше `HandoffBuilder` многоагентен работен поток (Триаж → специализирани агенти). Публикуваният агент е единичен агент, който използва инструменти; това улеснява разгръщането и разбирането му при въпроси от типа на въвеждането в работата. За пример за многоагентна оркестрация и предавания на управлението вижте урок 2 и урок 3.

## Проверка на работата на хоствания агент (Проверка в CI)

Успешното разгръщане на хостван агент доказва само, че управляващата равнина е приела
дефиницията — то **не** доказва, че агентът действително отговаря. Липсваща зависимост,
неправилно маршрутизиране на модела или изтекла връзка може да доведе до агент, който отчита успех, но не отговаря.

В този урок има лека **проверка на работата** за бърза и евтина проверка след разгръщането
. Тя използва [действието AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub, за да изпрати заявки POST с подкани до крайната точка на Foundry **Responses** и да провери върнатия текст. За секунди открива неработещи разгръщания, регресии в удостоверяването,
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
отклонения в системната подкана
и проблеми с нишките.

> Проверките на работата **не** заместват пълните оценки в
> [урок 3](../lesson-3-agent-evals/README.md) — те са допълнение. Проверките на работата
> отговарят на въпроса *"„Достъпен ли е агентът, отговаря ли и спазва ли основните очаквания към подканата?“?"*;
> Оценките отговарят на въпроса *"„Колко добър е отговорът?“?"*. Изпълнявайте евтината проверка при всяко разгръщане.

### Какво се тества

Каталогът се намира в [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
и проверява трите области на агента, както и спазването на подканата и работата с нишки от няколко хода:

| Тест | Какво проверява |
|------|------------------|
| `reachability` | Агентът отговаря с непразен текст по темата |
| `employee-search` | Заявката за търсене във файлове връща валиден `200` (отговорът зависи от данните) |
| `learning-path` | Отговорът в областта на обучението повтаря темата и създава отговор във формат на учебен план |
| `coding-assistance` | Отговорът в областта на програмирането съдържа Python код |
| `prompt-adherence-offtopic` | Отговорът не включва конкретни термини от рецепти за торта; това е заместител на проверката, а не оценка на качеството |
| `threading-turn-1/2` | Състоянието на разговора се запазва между ходовете чрез `previous_response_id` |

### Изпълнение в CI

Работният поток за [проверка на курса по Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
проверява поведението на Python, компилацията на интерфейса, пакетирането за разгръщане и документацията, без да изисква
акаунт в Azure. Вижте [Проверка на примерите](../README.md#validate-the-samples) за локалните команди.
Проверката на работата, свързана с Azure, се изпълнява отделно: в Actions изберете **Проверка на курса по Foundry → Run
workflow** в `main`Actions, изберете `hosted` и посочете съществуващ агент. Заявките се таксуват;
ресурси не се разгръщат.

Конфигурирайте следните **променливи** и **тайни** на хранилището за задачата за проверка:

| Тип | Име | Стойност |
|------|------|-------|
| Променлива | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Променлива | `HOSTED_AGENT_NAME` | Име на разгърнатия агент (напр. `dev-onboarding` — трябва да съвпада с разгръщането ви) |
| Тайна | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Федеративна самоличност с OIDC за `azure/login` |

Самоличността на изпълнителя се нуждае от ролята **Foundry User** на ниво обхват на **проекта Foundry** за операциите на този
пример с Responses и разговори. Преди това тази роля се наричаше **Azure AI User**;
идентификаторът ѝ на роля не се е променил. Използвайте идентификатора на ролята по време на преименуването:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Локално изпълнение

Можете да изпълните същия каталог и преди качването. Получете токен за равнината за данни с обхват
`https://ai.azure.com/` и насочете изпълнителя към разгръщането си:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Кодове за изход: `0` всички тестове са преминали, `1` неуспешна проверка, `2` грешка на изпълнителя (невалиден каталог / или токен).

## Какво е проверено

Проверено на 10 декември 2026 г. спрямо временен проект в Microsoft Foundry с разгръщане на `gpt-5.1` модел.

| Стъпка | Резултат |
|------|--------|
| `setup_vector_store.py` изчаква индексирането, след което агентът отговаря на въпроси за служителите | Изпълнено на живо |
| Локално изпълнение на хостван агент: отговор за служителите, обоснован с данни, и отговор с код | Изпълнено на живо |
| Разгръщане на изходния код, вариант А, `show`, `doctor`, две извиквания в една сесия, при които първият ход се припомня | Изпълнено на живо с по-ранна версия на `azure.ai.agents` разширението (beta.22) и отново с `azd` 1.40.2 и `azure.ai.agents` 1.3.1 |
| Случаи за проверка в `hosted-agent/tests/smoke-tests.json` спрямо разгърнатия агент | Първият опит премина 6 от 7 теста, защото агентът отговори на заявка извън темата. Инструкциите за обхвата в `main.py` бяха уточнени и повторното изпълнение премина 7 от 7 теста и с двата инструментариума |
| Бекендът на ChatKit срещу внедрения агент: поточно предаван отговор, възпроизвеждане на разговор след рестартиране | Изпълнение на живо само с предишната компилация на разширението. Фронтендът беше компилиран, но не беше тестван в браузър |
| `azd ai agent delete --force` | Изпълнение на живо; агентът и версиите му бяха премахнати |
| Офлайн тестове (`hosted-agent` 2, `chatkit-server` 4), изграждане на контейнер и `/readiness` проверка | Тестовете и изграждането на контейнера преминават локално; `/readiness` връща HTTP 200 и проверката за изправност на Docker преминава. Те са конфигурирани като CI проверки за pull request; пренаписаният работен поток все още не е изпълняван в GitHub |

**Не е изпълнявано:** Вариант Б (`deploy.py` да изпратите образа в собственото си хранилище и да го регистрирате), ръчната
smoke задача в GitHub Actions и изграждането на CI контейнер, хоствано в GitHub.

## Отстраняване на неизправности

### Агентът не отговаря
- Проверете дали хостваният агент е внедрен и работи в Microsoft Foundry
- Проверете дали `HOSTED_AGENT_NAME` съответства на внедряването ви и дали версията на изданието е **активна**

### Грешки във векторното хранилище
- Уверете се, че `VECTOR_STORE_ID` е зададено правилно
- Проверете дали векторното хранилище съдържа данните за служителите

### Грешки при удостоверяване
- Изпълнете `az login` за да обновите идентификационните данни
- Уверете се, че имате достъп до проекта в Microsoft Foundry

## Ресурси

- [Хоствани агенти в Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Примери за самостоятелно хостване на OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHub Action за AI smoke тестове](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoke тестване на агентите в Microsoft Foundry с GitHub Actions (блог)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Общ преглед на Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенти с подкани в Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Използване на Microsoft Copilot harness с агенти с подкани (предварителна версия)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Съобщение за Microsoft Copilot harness и устойчивостта на хостваните агенти](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенти, базирани на Microsoft Copilot harness, в Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Сравнение на декларативни агенти и агенти с персонализиран механизъм за Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Интеграция на Microsoft Agent Framework с Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Контрол на достъпа въз основа на роли в Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Следващи стъпки

За **специализиран тестов агент**, изпълнете `azd ai agent show --output json` в инициализираното копие
и потвърдете името преди изпълнение `azd ai agent delete --force`. Така се изтриват **всички версии**
и се прекратяват сесиите на агента. Премахнете всички тестови разговори, векторното хранилище с указателя на служителите
векторно хранилище **и отделно качения му изходен файл** само ако сте ги създали за това упражнение.
Премахнете всички създадени от вас образи. Изтрийте специализирана лабораторна
група ресурси само след като потвърдите, че тя не съдържа споделени проекти, модели или данни. Спрете
локалните сървъри и изтрийте `chatkit-server/chatkit_onboarding.db` ако вече не ви е нужен неговият транскрипт.

Агентът ви работи на инфраструктура, управлявана от Microsoft. За да го подготвите за корпоративна продукционна среда —
като контролирате къде се съхраняват данните му (суверенитет на данните, частна мрежа, използване на собствените ви Azure услуги
Cosmos DB / Storage / AI Search) и управление на инструментите му — продължете към
**[Урок 5: Хоствани агенти за продукционна среда](../lesson-5-hosted-agents-production/README.md)**, който
обяснява ключовата разлика между **хостваните агенти** и **хостовете на възможности**.

След като внедрите агента, можете също така да [го изпълнявате по график с routines](../lesson-10-routines/README.md)
(предварителна версия) и [да го наблюдавате в продукционна среда](../lesson-12-production-monitoring/README.md).
За да проверявате промените със smoke тестове и оценки, а след това да промотирате тествана версия, вижте
[Урок 13: CI/CD за агенти](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->