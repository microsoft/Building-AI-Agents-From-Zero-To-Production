# Лекција 4: Постављање агента помоћу Microsoft Foundry Hosted Agents + ChatKit

У овој лекцији приказано је како да поставите агента који користи алате у Microsoft Foundry као хостованог агента и направите предњи део заснован на ChatKit-у за интеракцију с њим.

## Архитектура

Хостовани агент је **један `DevOnboardingAgent`** (који ради на `gpt-5.1`) и одговара на питања о увођењу програмера у рад помоћу два хостована алата: алата **File Search** над векторском базом података именика запослених и алата **Microsoft Learn MCP** . React предњи део заснован на ChatKit-у комуницира са FastAPI позадинским делом, који позива агента преко Foundry **Responses API**.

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

## Предуслови

1. **Microsoft Foundry пројекат** у региону који подржава хостоване агенте и алате које користите
   (Пример у курсу користи регион North Central US; проверите [тренутну доступност](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** пријављен (`az login`)
3. **Azure Developer CLI** (`azd`) са проширењем Microsoft Foundry за препоручено постављање
4. **Python 3.13** за хостовано окружење за извршавање (ChatKit подржава и Python 3.12), као и **Node.js 22.12+** за Vite
5. Једно `gpt-5.1` постављање и векторска база података именика запослених **у истом пројекту**. По потреби користите [скрипту курса за подешавање векторске базе података](../../../setup_vector_store.py) .
6. Улога **Foundry Project Manager** за постављање, као и одговарајући приступ моделу и алатима за идентитет агента. Погледајте [дозволе за хостованог агента](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Брзи почетак

> **Зашто хостовани агент?** Агент са упитом омогућава Foundry-ју да покреће конфигурацију модела, упутстава
> и подржаних алата; хостовани агент покреће ваш код и оквир.
> Овај курс задржава власништво над оркестрацијом Microsoft Agent Framework-а, зависностима и будућим
> предајама, док Foundry управља хостовањем.
> Поступак постављања у наставку почиње једним агентом за увођење у рад који користи алате, а не целокупним вишеструким агентским
> током рада из лекција 2–3.
> Поново погледајте одељак [Избор типа агента у лекцији 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> пре него што одаберете окружење за извршавање за свој сценарио.

### 1. Подешавање променљивих окружења

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Постављање хостованог агента

**Опција A: Постављање изворног кода помоћу `azd` (препоручено; Docker и регистар нису потребни).** Започните у
`lesson-4-agentdeployment`. Манифест користи постојећи пројекат и модел; немојте обезбеђивати
нови пројекат само да бисте покренули овај пример. Уз `azd` 1.40.2 и проширење `azure.ai.agents` 1.3.1
, костур Python апликације који се генерише без интеракције подразумевано користи постављање кода. Овде је шаблон
већ изабрао ту опцију: `codeConfiguration` наводи Python 3.13 и `main.py`. `azd deploy` отпрема
изворни код за удаљену изградњу; не **гради** суседни Dockerfile. Датотека услуге
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) изузима виртуелно окружење, `.env` датотеке и
друге локалне артефакте из отпремања. Постављање и позивање могу довести до трошкова.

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

Користите нови, празан циљни директоријум за `init`; касније покрените `azd` команде и мењајте агента у тој
иницијализованој копији. За пројекат користите **ID ресурса** за `--project-id`, а не његову HTTPS API крајњу тачку.
Постављање чита `azd` окружење, **а не** лекцију `.env`. Foundry убризгава вредности модела и векторске базе података из манифеста. Сачекајте да ваша верзија прикаже статус `FOUNDRY_PROJECT_ENDPOINT`;
; манифест обезбеђује вредности модела и векторске базе података. Сачекајте да ваша верзија прикаже статус
**активно**, па затим подесите `HOSTED_AGENT_NAME` у лекцији `.env` на **име постављеног агента**
из `show`. Ако поново употребите име туђег агента, направићете његову верзију.
За преглед крајње тачке, датотека сесија и евиденција погледајте [Управљање постављеним хостованим
агентом](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Погледајте [хостовање помоћу Agent Framework-а](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Опција B: Регистровање сопственог Linux контејнера.** Користите постојећи регистар. Потребан вам је приступ за отпремање
а управљаном идентитету пројекта Foundry потребна је улога **AcrPull** (или **Container Registry Repository
Reader** у регистру са омогућеним ABAC-ом). Погледајте [захтеве и дозволе за контејнер](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Подесите `IMAGE_URI` у лекцији `.env` на сервер за пријаву у регистар, спремиште и јединствену ознаку.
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

Foundry аутоматски обезбеђује сваку регистровану верзију. Опциони [Bicep за регистар](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
креира само ACR и групу ресурса; не конфигурише Foundry нити додељује улоге у регистру.

### 3. Покретање позадинског дела ChatKit-а

У **новом терминалу у корену спремишта**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Сервер учитава `../.env`. Посетите `http://127.0.0.1:8001/health` да бисте проверили локалну спремност
без позивања Foundry-ја. Када пошаљете поруку, користи ваш идентитет програмера и подразумевано издање именованог агента
. ChatKit чува сопствени локални SQLite транскрипт и шаље недавне поруке
уз сваки потез.

### 4. Покретање предњег дела ChatKit-а

У другом **новом терминалу у корену спремишта**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Отворите `http://localhost:3000`. Vite прослеђује захтеве `/chatkit` на `127.0.0.1:8001`; ако промените порт позадинског дела, подесите
при покретању Vite-а. Оба сервера су `BACKEND_URL` демонстрације за једног корисника у локалном окружењу **Захтеви**.
Позадински део прихвата `/chatkit` само са тачно наведеног порекла прегледача
`http://localhost:3000` и `application/json` типа садржаја. Захтеви са недостајућим,
`null`или другачијим Origin-ом се одбијају, укључујући API позиве из командне линије без порекла.
Ове провере захтева прегледача не представљају потврду идентитета.
Немојте излагати прокси или позадински део другим корисницима. За продукционо окружење потребни су потврда идентитета, контекст складишта специфичан за корисника,
рута истог порекла `/chatkit` и регистровани јавни `VITE_CHATKIT_API_DOMAIN_KEY`
у тренутку изградње предњег дела. Прегледачу је такође потребан приступ OpenAI ChatKit CDN-у.

### 5. Тестирање апликације

Отворите `http://localhost:3000` у прегледачу и испробајте следеће упите:

**Претрага запослених:**
- „Тек сам почео овде! Да ли је неко радио у Microsoft-у?“
- „Ко има искуства са Azure Functions?“

**Ресурси за учење:**
- „Направи план учења за Kubernetes“
- „Које сертификате треба да стекнем за архитектуру у облаку?“

**Помоћ у програмирању:**
- „Помози ми да напишем Python код за повезивање са CosmosDB-ом“
- „Покажи ми како да направим Azure Function“

**Питања која обухватају два алата:**
- „Почињем као инжењер за облак. С ким би требало да се повежем и шта треба да научим?“

## Структура пројекта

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

## Агент и његови алати

Хостовани агент је **један агент** (`DevOnboardingAgent`, дефинисан у `hosted-agent/main.py`) који обрађује три области увођења у рад. Уместо да оркестрира засебне подагенте, он излаже сваку могућност као алат (или се ослања директно на модел):

| Могућност | Начин обраде | Алат |
|-----------|------------------|------|
| **Претрага запослених и повезивање** | Хостовани Foundry File Search над векторском базом података именика запослених | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Учење и обука** | Microsoft Learn MCP сервер (хостовани MCP алат) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Помоћ у програмирању** | Обрађује је `gpt-5.1` сам модел — без спољног алата | — |

Агент се креира помоћу `Agent(client=client, ...)` и покреће на порту 8088 помоћу
`ResponsesHostServer(agent).run()`. Адаптер хоста обрађује историју Responses; унутрашњи клијент модела
не чува и дупликат транскрипта.

> **Напомена о дизајну.** Раније верзије ове лекције користиле су `HandoffBuilder` вишеструки агентски ток рада (Тријажа → специјалисти). Испоручени агент је један агент који користи алате, што је једноставније за постављање и разумевање при питањима у вези са увођењем у рад. Пример оркестрације више агената и предаја потражите у лекцијама 2 и 3.

## Провера рада хостованог агента (CI капија)

Успешно постављање хостованог агента само доказује да је контролна раван прихватила
дефиницију — оно **не** доказује да агент заиста одговара. Недостајућа зависност,
погрешно усмеравање модела или истекла веза могу оставити агента који приказује зелени статус, али не одговара.

Ова лекција садржи лагани **тест дима** који служи као брза и јефтина провера након постављања
. Он користи радњу GitHub-а [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
за слање POST упита агенту на Foundry **Responses** крајњу тачку
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
и проверу враћеног текста. За неколико секунди открива неисправна постављања, проблеме са потврдом идентитета,
одступања системског упита и проблеме са нитима.

> Тестови дима **нису** замена за потпуне процене из
> [лекције 3](../lesson-3-agent-evals/README.md) — они их допуњују. Тестови дима одговарају на питање
> да ли *"је агент доступан, да ли одговара и да ли поштује основна очекивања од упита?"*;
> а процене одговарају на питање *"колико је добар одговор?"*. . Покрените јефтину проверу при сваком постављању.

### Шта се тестира

Каталог се налази у [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
и обухвата три области агента, као и придржавање упутстава и вишеструке потезе у разговору:

| Тест | Шта проверава |
|------|------------------|
| `reachability` | Агент одговара текстом који није празан и одговара теми |
| `employee-search` | Област претраге датотека враћа исправан `200` (одговор зависи од података) |
| `learning-path` | Област учења помиње тему и даје одговор у облику путање учења |
| `coding-assistance` | Област програмирања враћа одговор у облику Python кода |
| `prompt-adherence-offtopic` | Одговор избегава одређене изразе који се односе на рецепт за торту; ово је посредна провера, а не процена квалитета |
| `threading-turn-1/2` | Стање разговора се чува између потеза помоћу `previous_response_id` |

### Покретање у CI-ју

Ток рада [за валидацију курса Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
проверава понашање Python кода, изградњу предњег дела, паковање за постављање и документацију без
налога. Погледајте [Валидација примера](../README.md#validate-the-samples) за локалне команде.
Тест дима повезан са Azure-ом је засебан: у Actions изаберите **Foundry course validation → Run workflow
ток рада** за `main`, изаберите `hosted` и наведите постојећег агента. Шаље упите који се наплаћују;
не поставља ресурсе.

Конфигуришите следеће **променљиве** и **тајне** спремишта за задатак тестирања дима:

| Врста | Назив | Вредност |
|------|------|-------|
| Променљива | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Променљива | `HOSTED_AGENT_NAME` | Име постављеног агента (нпр. `dev-onboarding` — мора да се подудара са вашим постављањем) |
| Тајна | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Федеративни идентитет OIDC-а за `azure/login` |

Идентитету покретача је потребна улога **Foundry User** на нивоу опсега **пројекта Foundry** за операције Responses и conversation у овом
примеру. Ова улога се раније звала **Azure AI User**;
њен ID улоге није промењен. Користите ID улоге током преласка на нови назив:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Локално покретање

Исти каталог можете покренути пре слања измена. Добавите токен за равну података са опсегом
`https://ai.azure.com/` и усмерите покретач на своје постављање:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Излазни кодови: `0` све је прошло, `1` провера није успела, `2` грешка покретача (неисправан каталог / токен).

## Шта је проверено

Проверено 10. децембра 2026. на привременом пројекту Microsoft Foundry са постављањем `gpt-5.1` .

| Корак | Резултат |
|------|--------|
| `setup_vector_store.py` чека индексирање, па агент одговара на питања о именику запослених | Покренуто уживо |
| Покретање хостованог агента локално: утемељен одговор из именика и одговор за програмирање | Покренуто уживо |
| Постављање изворног кода по опцији A, `show`, `doctor`, два позива у једној сесији који призивају први потез | Покренуто уживо са ранијом верзијом проширења `azure.ai.agents` проширења (beta.22) и поново са `azd` 1.40.2 и `azure.ai.agents` 1.3.1 |
| Случајеви тестирања у `hosted-agent/tests/smoke-tests.json` над постављеним агентом | Прво покретање је прошло 6 од 7 провера јер је агент одговорио на захтев ван теме. Упутства за одређивање опсега у `main.py` су пооштрена и поновљено тестирање је прошло 7 од 7 провера на оба скупа алата |
| ChatKit позадински систем према распоређеном агенту: стримовани одговор, поновна репродукција разговора након поновног покретања | Покренуто уживо само са претходном верзијом проширења. Фронтенд је изграђен, али није тестиран у прегледачу |
| `azd ai agent delete --force` | Покренуто уживо; агент и његове верзије су уклоњени |
| Тестови ван мреже (`hosted-agent` 2, `chatkit-server` 4), изградња контејнера и `/readiness` пробна провера | Тестови и изградња контејнера успешно пролазе локално; `/readiness` враћа HTTP 200 и Docker провера исправности пролази. Ово је подешено као CI провере захтева за повлачење; измењени ток рада још није покренут на GitHub-у |

**Није покренуто:** Опција Б (`deploy.py` слање у сопствени регистар и регистровање слике), као ни
ручни GitHub Actions задатак за пробну проверу и изградња CI контејнера на GitHub-у.

## Решавање проблема

### Агент не одговара
- Проверите да ли је хостовани агент распоређен и покренут у Microsoft Foundry-ју
- Проверите да ли `HOSTED_AGENT_NAME` одговара вашем распоређивању и да ли је верзија издања **активна**

### Грешке векторске базе
- Уверите се да је `VECTOR_STORE_ID` исправно подешено
- Проверите да ли векторска база садржи податке о запосленима

### Грешке при потврди идентитета
- Покрените `az login` да бисте освежили акредитиве
- Уверите се да имате приступ пројекту Microsoft Foundry

## Ресурси

- [Хостовани агенти Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Примери за самостално хостовање OpenAI ChatKit-а](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHub акција за AI пробну проверу](https://github.com/marketplace/actions/ai-smoke-test)
- [Пробна провера агената Microsoft Foundry помоћу GitHub Actions-а (блог)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Преглед услуге Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенти са упитима у Foundry Agent Service-у](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Коришћење Microsoft Copilot оквира за извршавање са агентима са упитима (преглед)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Најава Microsoft Copilot оквира за извршавање и отпорност хостованих агената](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенти засновани на Microsoft Copilot оквиру за извршавање у Copilot Studio-у](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Поређење декларативних агената и агената са прилагођеним механизмом за Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Интеграција Microsoft Agent Framework-а са Foundry Agent Service-ом](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Контрола приступа заснована на улогама у Microsoft Foundry-ју](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Следећи кораци

За **наменског тестног агента**, покрените `azd ai agent show --output json` у иницијализованој копији
и потврдите име пре покретања `azd ai agent delete --force`. Овим се бришу **све верзије**
и прекидају сесије агента. Уклоните све пробне разговоре, векторску базу са подацима о запосленима
векторску базу **и њену засебно отпремљену изворну датотеку** само ако сте их направили за ову вежбу.
Уклоните све слике које сте направили. Избришите наменску лабораторијску
групу ресурса тек након што потврдите да не садржи дељене пројекте, моделе или податке. Зауставите
локалне сервере и избришите `chatkit-server/chatkit_onboarding.db` ако вам више није потребан његов транскрипт.

Ваш агент ради на инфраструктури којом управља Microsoft. Да бисте га користили у продукционом окружењу предузећа —
уз контролу над локацијом чувања његових података (суверенитет података, приватно умрежавање, сопствени Azure
Cosmos DB / Storage / AI Search) и управљање његовим алатима — наставите на
**[Лекција 5: Хостовани агенти за продукционо окружење](../lesson-5-hosted-agents-production/README.md)**, која
објашњава кључну разлику између **хостованих агената** и **хостова могућности**.

Када се агент распореди, можете и да га [покрећете по распореду помоћу рутина](../lesson-10-routines/README.md)
(преглед) и да га [надгледате у продукционом окружењу](../lesson-12-production-monitoring/README.md).
Да бисте проверили измене тестовима дима и евалуацијама, а затим унапредили тестирану верзију, погледајте
[Лекција 13: CI/CD за агенте](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->