# Лекција 4: Примена агента помоћу Microsoft Foundry Hosted Agents + ChatKit

Ова лекција показује како да примените агента који користи алате у Microsoft Foundry као хостованог агента и направите фронтенд заснован на ChatKit-у за интеракцију са њим.

## Архитектура

Хостовани агент је **један `DevOnboardingAgent`** (који ради на `gpt-5.1`) који одговара на питања о увођењу програмера у посао користећи два хостована алата: **Претрага датотека** алат над векторским складиштем директоријума запослених и **Microsoft Learn MCP** алат. React фронтенд заснован на ChatKit-у комуницира са FastAPI позадинским сервером, који позива агента преко Foundry-јевог **Responses API**.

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
   (У примеру курса користи се North Central US; проверите [тренутну доступност](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** са аутентификацијом (`az login`)
3. **Azure Developer CLI** (`azd`) са проширењем Microsoft Foundry за препоручену примену
4. **Python 3.13** за хостовано окружење за извршавање (ChatKit подржава и Python 3.12), а **Node.js 22.12+** за Vite
5. Једна `gpt-5.1` примена и векторско складиште директоријума запослених **у истом пројекту**. Ако је потребно, користите [скрипту курса за подешавање векторског складишта](../../../setup_vector_store.py) .
6. Улога **Foundry Project Manager** за примену, као и одговарајући приступ моделу и алатима за идентитет агента. Погледајте [дозволе хостованог агента](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Брзи почетак

> **Зашто хостовани агент?** Агент са упитом омогућава Foundry-ју да покрене конфигурацију модела, упутстава
> и подржаних алата; хостовани агент покреће ваш сопствени код и оквир.
> Овај курс задржава контролу над оркестрацијом Microsoft Agent Framework-а, зависностима и будућим
> предајама управљања, док Foundry управља хостовањем.
> Примена у наставку почиње једним агентом за увођење у посао који користи алате, а не целокупним вишепроцесним
> током рада из лекција 2–3.
> Поново погледајте [Избор типа агента у лекцији 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> пре него што изаберете окружење за извршавање за сопствени сценарио.

### 1. Подесите променљиве окружења

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Примените хостованог агента

**Опција A: Примените изворни код помоћу `azd` (препоручено; Docker и регистар нису потребни).** Почните у
`lesson-4-agentdeployment`. Манифест користи постојећи пројекат и модел; немојте да обезбеђујете
нови пројекат само да бисте покренули овај пример. Са `azd` 1.40.2 и `azure.ai.agents` 1.3.1
проширењем, Python основни пројекат који се прави без интеракције подразумевано користи примену кода. Овде је шаблон
већ подешен за то: `codeConfiguration` одређује Python 3.13 и `main.py`. `azd deploy` отпрема
изворни код за удаљену изградњу; он не **прави** придружену Dockerfile датотеку. Услуга
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) изузима виртуелно окружење, `.env` датотеке и
друге локалне артефакте из отпремања. Примене и позиви могу да доведу до трошкова.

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

Користите нови циљни директоријум за `init`; касније покрените `azd` команде и мењајте агента у тој
иницијализованој копији. Користите ID ресурса пројекта **ресурса** за `--project-id`, а не његову HTTPS API крајњу тачку.
Примена чита `azd` окружење, **а не** лекцију `.env`. Foundry убацује `FOUNDRY_PROJECT_ENDPOINT`;
манифест обезбеђује вредности модела и векторског складишта. Сачекајте да ваша верзија пријави стање
**активно**, па затим подесите `HOSTED_AGENT_NAME` у лекцији `.env` на **име примењеног агента**
из `show`. Поновном употребом туђег имена агента направили бисте верзију њиховог агента.
За преглед крајње тачке, датотека сесија и евиденција погледајте [Управљање примењеним хостованим
агентом](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Погледајте [хостовање помоћу Agent Framework-а](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Опција B: Региструјте сопствени Linux контејнер.** Користите постојећи регистар. Потребан вам је приступ за отпремање
а управљаном идентитету Foundry пројекта потребна је улога **AcrPull** (или **Container Registry Repository
Reader** у регистру са омогућеним ABAC-ом). Погледајте [услове и дозволе за контејнер](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Подесите `IMAGE_URI` у лекцији `.env` на сервер за пријављивање у регистар, спремиште и јединствену ознаку.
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
само креира ACR и групу ресурса; не конфигурише Foundry нити додељује улоге регистра.

### 3. Покрените ChatKit позадински сервер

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
ChatKit чува сопствени локални SQLite транскрипт и шаље недавне поруке
при сваком потезу.

### 4. Покрените ChatKit фронтенд

У другом **новом терминалу у корену спремишта**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Отворите `http://localhost:3000`. Vite прослеђује захтеве са `/chatkit` на `127.0.0.1:8001`; ако промените порт
позадинског сервера, подесите `BACKEND_URL` при покретању Vite-а. Оба сервера су **локалне демонстрације за једног корисника**.
Не излажите прокси нити позадински сервер другим корисницима. За продукцију су потребни аутентификација, контекст складишта специфичан за корисника, рута истог порекла
, као и регистровани јавни `/chatkit` у време изградње фронтенда. Прегледачу је такође потребан приступ OpenAI ChatKit CDN-у. `VITE_CHATKIT_API_DOMAIN_KEY`
у време изградње фронтенда. Прегледачу је такође потребан приступ OpenAI ChatKit CDN-у.

### 5. Тестирајте апликацију

Отворите `http://localhost:3000` у прегледачу и испробајте ове упите:

**Претрага запослених:**
- „Овде сам нов/нова! Да ли је неко радио у Microsoft-у?“
- „Ко има искуства са Azure Functions?“

**Ресурси за учење:**
- „Направи путању учења за Kubernetes“
- „Које сертификате би требало да стекнем за архитектуру облака?“

**Помоћ око програмирања:**
- „Помози ми да напишем Python код за повезивање са CosmosDB-ом“
- „Покажи ми како да направим Azure функцију“

**Питања која обухватају два алата:**
- „Почињем да радим као инжењер за облак. Са ким би требало да се повежем и шта би требало да учим?“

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

Хостовани агент је **један агент** (`DevOnboardingAgent`, дефинисан у `hosted-agent/main.py`) који обрађује три домена увођења у посао. Уместо оркестрације засебних подагената, сваки капацитет излаже као алат (или се ослања непосредно на модел):

| Могућност | Начин обраде | Алат |
|-----------|------------------|------|
| **Претрага запослених и контаката** | Foundry хостована претрага датотека над векторским складиштем директоријума запослених | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Учење и обука** | Microsoft Learn MCP сервер (хостовани MCP алат) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Помоћ при програмирању** | Обрађује га `gpt-5.1` непосредно модел — без спољног алата | — |

Агент се креира помоћу `Agent(client=client, ...)` и служи на порту 8088 уз
`ResponsesHostServer(agent).run()`. Адаптер хоста управља историјом Responses; унутрашњи клијент модела
не чува и дуплирани транскрипт.

> **Напомена о дизајну.** У ранијим нацртима ове лекције коришћен је `HandoffBuilder` вишепроцесни ток рада (тријажа → специјалисти). Испоручени агент је један агент који користи алате, што олакшава примену и разумевање за питања у стилу увођења у посао. Пример вишепроцесне оркестрације и предаја управљања потражите у лекцијама 2 и 3.

## Провера хостованог агента (у CI-ју)

Успешна примена хостованог агента само доказује да је контролна раван прихватила
дефиницију — она **не** доказује да агент заиста одговара. Недостајућа зависност,
погрешно усмеравање модела или истекла веза могу оставити агента који је наизглед активан, али не одговара.

Ова лекција садржи лагани **тест исправности** који служи као брза и јефтина провера после примене
. Користи [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action за слање POST упита агенту преко Foundry-јеве крајње тачке **Responses** и проверу враћеног текста.
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
За неколико секунди открива неисправне примене, регресије аутентификације,
одступање системског упита и проблеме са нитима.

> Тестови исправности **нису** замена за потпуна вредновања из
> [лекције 3](../lesson-3-agent-evals/README.md) — већ их допуњују. Тестови исправности
> проверавају *"да ли је агент доступан, да ли одговара и да ли поштује основна очекивања у вези са упитом?"*;
> а вредновања проверавају *"колико је одговор добар?"*. Покрећите јефтину проверу при свакој примени.

### Шта се тестира

Каталог се налази у [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
и проверава три домена агента, као и придржавање упутстава и разговор у више потеза:

| Тест | Шта проверава |
|------|------------------|
| `reachability` | Агент одговара текстом који није празан и који је у оквиру теме |
| `employee-search` | Домен претраге датотека враћа исправан `200` (одговор зависи од података) |
| `learning-path` | Домен учења понавља тему и даје одговор у облику путање |
| `coding-assistance` | Домен програмирања враћа одговор у облику Python кода |
| `prompt-adherence-offtopic` | Одговор избегава конкретне изразе из рецепта за торту; ово је замена за процену, а не процена квалитета |
| `threading-turn-1/2` | Стање разговора се задржава између потеза помоћу `previous_response_id` |

### Покретање у CI-ју

Ток рада [за проверу курса Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
проверава понашање Python-а, изградњу фронтенда, паковање примене и документацију без
Azure налога. Погледајте [Провера примера](../README.md#validate-the-samples) за локалне команде.
Тест исправности повезан са Azure-ом се покреће засебно: у Actions изаберите **Foundry course validation → Run
workflow** на `main`, изаберите `hosted` и наведите постојећег агента. Шаљу се упити који се наплаћују;
ресурси се не примењују.

Конфигуришите следеће **променљиве** и **тајне** спремишта за тест исправности:

| Врста | Назив | Вредност |
|------|------|-------|
| Променљива | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Променљива | `HOSTED_AGENT_NAME` | Име примењеног агента (нпр. `dev-onboarding` — мора да се подудара са вашом применом) |
| Тајна | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Федеративни идентитет OIDC-а за `azure/login` |

Идентитет извршиоца захтева улогу **Foundry User** на нивоу **обима Foundry пројекта** за операције Responses и разговоре у овом
примеру. Ова улога се раније звала **Azure AI User**;
њен ID улоге је непромењен. Током увођења новог назива користите ID улоге:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Локално покретање

Исти каталог можете покренути пре слања измена. Набавите токен за равни података са опсегом
`https://ai.azure.com/` и усмерите покретач на своју примену:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Излазни кодови: `0` све је прошло, `1` потврда није успела, `2` грешка покретача (неисправан каталог / токен).

## Шта је потврђено

Проверено 10. децембра 2026. у привременом Microsoft Foundry пројекту са применом `gpt-5.1` .

| Корак | Резултат |
|------|--------|
| `setup_vector_store.py` чека да се индексирање заврши, а затим агент одговара на питања о директоријуму запослених | Покретање уживо |
| Локално покретање хостованог агента: утемељен одговор о директоријуму и одговор о програмирању | Покретање уживо |
| Примена изворног кода, опција A, `show`, `doctor`, два позива у једној сесији који памте први потез | Покретање уживо са ранијом верзијом `azure.ai.agents` проширења (beta.22) и поново са `azd` 1.40.2 и `azure.ai.agents` 1.3.1 |
| Случајеви тестирања у `hosted-agent/tests/smoke-tests.json` над примењеним агентом | Прво покретање је прошло 6 од 7 тестова јер је агент одговорио на захтев који није био у теми. Упутства о обиму у `main.py` су пооштрена, па је поновљено покретање затим прошло 7 од 7 тестова на оба ланца алата |
| ChatKit позадински сервер са примењеним агентом: стримовани одговор, поновно учитавање разговора после поновног покретања | Покретање уживо само са ранијом верзијом проширења. Фронтенд је изграђен, али није тестиран у прегледачу |
| `azd ai agent delete --force` | Покретање уживо; агент и његове верзије су уклоњени |
| Офлајн тестови (`hosted-agent` 2, `chatkit-server` 4), изградња контејнера и `/readiness` провера | Тестови и изградња контејнера локално пролазе; `/readiness` враћа HTTP 200 и Docker провера исправности пролази. Ово је подешено као CI провере за захтеве за повлачење; измењени ток рада још није покренут на GitHub-у |

**Није покренуто:** Опција Б (`deploy.py` отпремање у сопствени регистар и регистровање слике), а
ручни пробни задатак GitHub Actions-а и изградња CI контејнера коју хостује GitHub.

## Решавање проблема

### Агент не реагује
- Проверите да ли је хостовани агент примењен и да ли је покренут у Microsoft Foundry
- Проверите да ли `HOSTED_AGENT_NAME` одговара вашој имплементацији и да ли је верзија издања **активна**

### Грешке векторског спремишта
- Уверите се да је `VECTOR_STORE_ID` исправно подешен
- Проверите да ли векторско спремиште садржи податке о запосленима

### Грешке при потврди идентитета
- Покрените `az login` да бисте освежили акредитиве
- Уверите се да имате приступ пројекту Microsoft Foundry

## Ресурси

- [Хостовани агенти Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Примери за самостално хостовање OpenAI ChatKit-а](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHub Action AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Пробно тестирање агената Microsoft Foundry помоћу GitHub Actions-а (блог)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Преглед услуге Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенти на основу промпта у Foundry Agent Service-у](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Коришћење Microsoft Copilot harness-а са агентима на основу промпта (верзија за преглед)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Најава Microsoft Copilot harness-а и отпорност хостованих агената](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенти засновани на Microsoft Copilot harness-у у услузи Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Поређење декларативних агената и агената са прилагођеним механизмом за Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Интеграција Microsoft Agent Framework-а са Foundry Agent Service-ом](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Контрола приступа заснована на улогама у Microsoft Foundry-у](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Следећи кораци

За **наменског тестног агента**, покрените `azd ai agent show --output json` у иницијализованој копији
и потврдите име пре покретања `azd ai agent delete --force`. Тиме се бришу **све верзије**
и прекидају сесије агента. Уклоните све тестне разговоре, спремиште
векторских података employee-directory **и засебно отпремљену изворну датотеку тог спремишта** само ако сте их направили за ову вежбу.
Уклоните све слике које сте направили. Избришите наменску лабораторијску
групу ресурса тек пошто потврдите да не садржи дељене пројекте, моделе или податке. Зауставите
локалне сервере и избришите `chatkit-server/chatkit_onboarding.db` ако вам више није потребан њен транскрипт.

Ваш агент ради на инфраструктури којом управља Microsoft. Да бисте га пустили у продукционо окружење предузећа —
уз контролу над местом чувања његових података (суверенитет података, приватно умрежавање и коришћење сопствених услуга Azure
Cosmos DB / Storage / AI Search) и управљање његовим алатима — наставите на
**[Лекција 5: Хостовани агенти за продукционо окружење](../lesson-5-hosted-agents-production/README.md)**, која
објашњава кључну разлику између **Hosted Agents** и **Capability Hosts**.

Када примените агента, можете и да га [покрећете по распореду помоћу рутина](../lesson-10-routines/README.md)
(верзија за преглед) и да га [надгледате у продукционом окружењу](../lesson-12-production-monitoring/README.md).
Да бисте промене проверили пробним тестовима и евалуацијама, а затим унапредили тестирану верзију, погледајте
[Лекција 13: CI/CD за агенте](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->