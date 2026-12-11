# Лекција 6: Microsoft Toolbox — управљани алати за агенте

До [Лекција 5](../lesson-5-hosted-agents-production/README.md) ваш хостовани агент ради у
продукционом окружењу са складиштењем и управљањем који су потребни вашој организацији. Али погледајте
агента из Лекције 4: сваки алат је био **хардкодован** у `main.py` — URL MCP-а за Microsoft Learn,
векторску базу за претрагу датотека и тако даље. То функционише за једног агента. Али то **не** може да се
скалира на организацију са десетинама агената и тимова.

Ова лекција уводи **Microsoft Toolbox**: начин на који Foundry омогућава да дефинишете одабран скуп
алата **једном**, управљате њима **централно**, и изложите их сваком агенту преко **једне,
управљане крајње тачке**. Појединачни [Услуга Toolbox је опште доступна](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
алати и интеграције клијената могу имати различит статус издања.

## Циљеви учења

До краја ове лекције моћи ћете да:

- Објасните проблем ширења алата који Toolbox решава.
- Опишете како да правите, откривате, користите и управљате алатима Toolbox-а.
- **Направите** верзију Toolbox-а помоћу Foundry SDK-а.
- **Користите** Toolbox из локалног Microsoft Agent Framework агента преко једне MCP крајње тачке.
- Користите **верзионисање** да бисте испоручивали измене алата без измена кода агента или поновног распоређивања.
- Примените **управљање**: RBAC, убризгавање акредитива и смернице заштитних механизама (RAI) смернице.

---

## Предуслови

1. Завршили сте [Лекцију 4](../lesson-4-agentdeployment/README.md) и, по могућству,
   [Лекцију 5](../lesson-5-hosted-agents-production/README.md).
2. Пројекат **Microsoft Foundry** за који имате дозволу да креирате ресурсе Toolbox-а и управљате њима.
3. **Azure CLI** са аутентификацијом: `az login`. Пример захтева токене за
   `https://ai.azure.com/.default` користећи идентитет програмера.
4. **Python 3.12+** са инсталираним зависностима курса (`python -m pip install -r requirements.txt`
   из основног директоријума спремишта).
5. Распоређивање модела (на пример `gpt-5.1`). У основном директоријуму `.env`, подесите `FOUNDRY_PROJECT_ENDPOINT`
   на крајњу тачку свог пројекта и `FOUNDRY_MODEL` на **назив распоређивања**.

---

## 1. Проблем: ширење алата

Један агент може да зависи од многих алата — REST API-ја, MCP сервера, конектора и токова — сваки
са сопственим моделом аутентификације и тимом који га одржава. Како се употреба шири унутар организације:

- Тимови **независно поново имплементирају исте алате** .
- **Акредитиви се дуплирају** међу агентима и репозиторијумима.
- **Управљање постаје неуједначено** — сваки агент самостално примењује (или занемарује) смернице.
- Постоји **мала видљивост** у то који алати постоје и ко их користи.

Развој се успорава — не зато што модели нису способни, већ зато што **интеграција алата постаје
уско грло**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Предузећа већ имају инфраструктуру — мрежне пролазе, трезоре акредитива, смернице и видљивост.
Недостајало је развојно окружење које све то обједињује у нешто **поново употребљиво,
што се лако открива и подразумевано има управљање**. То је Toolbox.

---

## 2. Шта је Toolbox

Toolbox **Toolbox** је **управљани ресурс у Foundry-ју**. Једном дефинишете одабран скуп алата и управљате
њима централно у Foundry-ју, а затим их излажете преко **једне крајње тачке компатибилне са MCP-ом** коју сваки
агент може да користи. Током извршавања, платформа обрађује **убризгавање акредитива, освежавање токена и
примену смерница за предузећа**.

Пошто је Toolbox управљани ресурс, можете да додајете, уклањате или поново конфигуришете алате **без
измена кода у агенту** — агент се увек повезује на исту крајњу тачку.

Преглед [прегледа Toolbox-а](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
описује четири начина рада са алатима:

| Област | Шта омогућава |
|--------|-----------------|
| **Прављење** | Изаберите алате, конфигуришите њихове везе и објавите верзију. |
| **Откривање** | Користите претрагу алата да бисте пронашли одговарајуће алате без навођења сваке дефиниције у сваком захтеву моделу. |
| **Коришћење** | Повежите агента са једном крајњом тачком компатибилном са MCP-ом да бисте откривали и позивали алате. |
| **Управљање** | Централно управљајте приступом, смерницама и унапређивањем верзија. |

Површина за коришћење је **отворена**: сваки клијент или окружење за извршавање компатибилно са MCP-ом може да користи Toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio или
прилагођени код.

Toolbox-и се деле међу типовима агената и нису резервисани само за хостоване агенте.
Агент са упитом који користи Microsoft Copilot harness **(преглед)** може да позива Toolbox, али је за његов сопствени
идентитет инстанце потребна улога **Foundry User** на пројекту, независно од улоге вашег корисника.
Доделите ту улогу тек када агент буде направљен; погледајте
[предуслове за идентитет harness-а](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Типови алата које Toolbox може да садржи

Веб претрага · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **од агента до агента
(A2A)** · Fabric IQ · Tool Search · Work IQ · аутоматизација прегледача · референце на вештине (преглед), као и
**заштитну меру (RAI) смерницу** која се примењује на нивоу Toolbox-а.

> **Савет:** Користите различите називе и јасне описе како би модел могао да разликује сличне алате.
> Погледајте [водич за Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> за подршку по алату, региону, моделу и клијенту.

---

## 3. Направите Toolbox

Помоћу `azure-ai-projects` пакета курса користите `project.toolboxes.create_version` и класу алата специфичну за Toolbox. Следећи пример објављује верзију која садржи претрагу документације
Microsoft Learn-а само за читање.
Microsoft Learn документације. **Покретањем се уписује у ваш Foundry пројекат**. Ако већ
имате Toolbox, прескочите овај корак и користите његову крајњу тачку за потрошаче.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

Јавном MCP серверу за Learn није потребан акредитив за услугу у позадини. За заштићени сервер,
конфигуришите Foundry **везу** и наведите је у пољу `project_connection_id`; немојте стављати API
кључ у агента. Toolbox-има можете управљати и помоћу REST API-ја, `azd`, или Foundry Toolkit-а.

---

## 4. Користите Toolbox из агента

Toolbox излаже **MCP крајњу тачку**. Постоје два обрасца:

| Улога | Крајња тачка | Када користити |
|------|----------|-------------|
| **Потрошач Toolbox-а** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Повежите агенте. Увек користи **подразумевану верзију**. |
| **Развијач Toolbox-а** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Тестирајте одређену верзију пре него што је унапредите. |

> **Повежите агенте са *потрошачком* крајњом тачком.** Пошто увек користи подразумевану верзију, можете
> унапредити нове верзије **без измене кода агента или поновног распоређивања**.

### Повежите локалног агента

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) користи `FoundryToolbox`, који обезбеђује
предиздајни `agent-framework-foundry-hosting` пакет. За разлику од хостованог MCP алата који позива услуга модела,
овај адаптер се извршава у процесу вашег агента. Он аутентификује **и** откривање алата и њихове позиве
и мапира подешавања одобравања за сваки алат у Toolbox-у на захтеве за одобравање у Agent Framework-у.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Подесите ове променљиве у основном директоријуму `.env`. Користите поуздану HTTPS крајњу тачку сопственог Toolbox-а:
адаптер шаље Foundry bearer токен на ту URL адресу.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Прво проверите.** Користите MCP клијент са аутентификацијом, са **верзијски специфичном** крајњом тачком и
> `tools/list` да бисте прегледали називе алата. Листинг доказује да откривање ради, али не и приступ услузи у позадини: тестирајте позив
> алата само за читање пре унапређивања верзије.

### Покрените пример коришћења

Из основног директоријума спремишта:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Отворите URL локалног DevUI-ја који је приказан за порт **8096**. Ако се то затражи, користите DevUI токен приказан у
терминалу; важи само за ову локалну сесију. За горњи пример затражите: „Претражи Microsoft
Learn и пронађи предуслове за Foundry Toolbox.“ Прегледајте назив алата и аргументе пре
него што одобрите претрагу. Ако откривање или позив врати `401` или `403`, проверите који идентитет
приступа Toolbox-у и, засебно, која веза приступа његовој услузи у позадини.

Да бисте проверили повезивање у примеру **без Azure-а**, покрените `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Он користи MCP сервер са повратном петљом и синтетички токен, а не Foundry пројекат.

---

## 5. Верзионисање: безбедно испоручивање измена алата

Верзионисање Toolbox-а вам даје изричиту контролу над тим када измене ступају на снагу:

1. **Направите** нову верзију Toolbox-а са ажурираним скупом алата.
2. **Тестирајте** је преко верзијски специфичне (развојне) крајње тачке.
3. **Унапредите** је на `default_version` када будете спремни.

Сваки агент усмерен на **потрошачку** крајњу тачку аутоматски преузима унапређену верзију — **без
измена кода и поновног распоређивања**. (Прва верзија коју направите аутоматски се унапређује у подразумевану.)

Ово је еквивалент алатима за управљање плаво/зеленим распоређивањима: измену проверавате изоловано,
а затим одједном постављате нову подразумевану верзију за све потрошаче.

---

## 6. Управљање: како Toolbox побољшава контролу

Toolbox има **управљање подразумевано укључено**. Елементи управљања које треба да познајете:

- **RBAC.** Доделите улогу **Foundry User** на пројекту Toolbox-а **развијачу** који
  управља верзијама и, за OAuth токове, сваком **крајњем кориснику** чији се идентитет посредно користи.
  Агентима са упитом је потребна и додела улоге њиховом сопственом идентитету инстанце. За хостоване агенте,
  проверите захтеве за аутентификацију позивајућег идентитета и везе уместо да претпоставите да
  се дозволе развијача преносе на окружење за извршавање.
- **Централизовани акредитиви.** Акредитиви алата се чувају у Foundry **везама,**, а не у коду агента
  или `.env` датотекама. Платформа их убризгава и освежава токене током извршавања.
- **Заштитни механизми (RAI смерница).** Приложите именовану смерницу одговорне вештачке интелигенције верзији Toolbox-а преко
  `policies.rai_config.rai_policy_name`. Она се извршава на **нивоу Toolbox-а**, независно од било ког
  филтера садржаја на нивоу модела и проверава улазе и излазе алата.
- **Одобравање MCP-а.** `tools/list` приказује смернице за сваки алат. Крајња тачка Toolbox-а **не**
  блокира позиве `tools/call` за `require_approval="always"`: **окружење за извршавање агента** мора да паузира и сачека
  одлуку корисника пре сваког позива. Немојте да замените смернице метаподатака адаптера опцијом „никада не захтевај одобрење“. Погледајте
  како [применити одобравање алата](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Приватно умрежавање.** Toolbox подржава конфигурације виртуелних мрежа за предузећа која
  задржавају саобраћај унутар своје мреже.
- **Видљивост.** Пошто су алати каталогизовани централно, коначно имате попис онога што
  постоји и ко га користи.

---

## Практичне вежбе

1. **Рефакторишите Лекцију 4.** Агент из Лекције 4 хардкодира MCP алат за Microsoft Learn. Осмислите како бисте
   преместили тај алат у `agent-tools` Toolbox и преусмерили `main.py` на потрошачку крајњу тачку
   Toolbox-а. Шта се мења у `main.py`? Шта више неће бити тамо?
2. **Осмислите унапређење верзије.** Морате да додате алат за веб претрагу у активан Toolbox који користи пет
   агената. Опишите редослед креирања → тестирања → унапређивања и објасните зашто ниједан од пет агената
   не мора поново да се распореди.
3. **Изаберите идентитете за аутентификацију.** За хостованог агента који позива MCP алат заснован на OAuth-у преко
   Toolbox-а, наведите којим идентитетима је потребна улога **Foundry User** и зашто.
4. **Постављање заштитних механизама.** Објасните разлику између филтера садржаја на нивоу модела и
   заштитног механизма Toolbox-а, и наведите пример ситуације у којој вам је потребан баш заштитни механизам Toolbox-а.

---

## Повезано: вештине

Toolbox дели **алате** (ствари које агент може да позове). **Вештина** дели **упутства** (верзионисани пакет знања који агент прати). [Лекција 14](../lesson-14-memory-and-skills/README.md) (преглед) поређује то двоје и показује како да направите и верзионишете вештину.

---

## Ресурси

- [Креирање, тестирање и распоређивање Toolbox-а у Foundry-ју](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Каталог алата — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — добављач Microsoft Foundry (алати)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Преглед заштитних механизама](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Почетак рада са Foundry-јем у VS Code-у (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Преглед услуге Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенти са упитом у Foundry Agent Service-у](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Коришћење Microsoft Copilot harness-а са агентима са упитом (преглед)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Најава Microsoft Copilot harness-а и отпорност хостованих агената](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенти засновани на Microsoft Copilot harness-у у Copilot Studio-у](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Упоредите декларативне агенте и агенте прилагођеног механизма за Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Интеграција Microsoft Agent Framework-а са Foundry Agent Service-ом](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Претходно:** [Лекција 5 — агенти хостовани у продукцији](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Следеће:** [Лекција 7 — више агената и A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->