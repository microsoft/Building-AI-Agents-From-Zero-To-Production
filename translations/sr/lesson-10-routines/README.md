# Лекција 10: Покретање агената по распореду или догађају помоћу рутина (преглед)

> **Преглед.** Рутине и проширење `azd ai routine` су у фази прегледа и могу се мењати. Ова лекција је проверена у односу на Microsoft Learn и активну услугу 10. децембра 2026. (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

До сада сте свако покретање агента започињали сами. Једна **рутина** говори услузи Microsoft Foundry да позове агента уместо вас када се активира окидач: у одређено време, према cron распореду или када стигне догађај. У овој лекцији правите малог агента за „сажетак састанка“, покрећете га једнократном рутином и cron рутином, прегледате покретања и бришете све.

## Шта је проверено

| Део | Статус |
|------|--------|
| Тестови ван мреже (`tests/test_routines.py`): YAML шема, минимални cron интервал, помоћна логика, команде README датотеке, без идентификатора | Локално успешно; CI их покреће при сваком захтеву за повлачење |
| Креирање агента и рутина помоћу Python SDK-а; једнократна рутина и `*/5` cron рутина су се обе активирале и завршиле; `enable`, `disable`, `dispatch`, `list`, `delete` | Покретање уживо 10. децембра 2026. |
| `azd ai routine create --file`, `show`, `delete` | Покретање уживо. `list` вратило је „No routines found“ иако су рутине постојале; користите SDK `list` (погледајте [Решавање проблема](#troubleshooting)) |
| Читање одговора агента за покретање рутине | **Није проверено.** Запис покретања садржи `response_id`, али је његово преузимање из Responses API-ја у нашем тесту вратило грешку 404 |
| Окидачи догађаја (`github_issue`, Teams `custom`) | **Није покренуто.** За њих је потребна GitHub или Teams веза; описани су само на основу Learn-а |
| `azd ai routine update`, и `create` са `--trigger/--at/--time-zone` опцијама | **Није покренуто уживо** |

## Циљеви учења

- Објасните шта је рутина, а шта није.
- Изаберите окидач (једнократни, периодични, догађај) и поштујте његова ограничења.
- Напишите рутину као YAML датотеку или је направите из командне линије или помоћу Python-а.
- Прегледајте историју покретања, паузирајте рутину и **избришите је** да би престала да троши токене.

## Предуслови

- Лекције 1–2 (агент са упитом) и, за хостовани случај, [Лекција 4](../lesson-4-agentdeployment/README.md) и [Лекција 5](../lesson-5-hosted-agents-production/README.md).
- Пројекат Microsoft Foundry са `gpt-5.1` применом у [подржаном региону](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (не у UK West, Switzerland West, Japan West, UAE North или Norway East).
- Улога **Foundry User** или виша (или виша) у пројекту.
- Python 3.12+, Azure CLI (`az login`) и Azure Developer CLI (`azd`) са проширењем routines: `azd ext install azure.ai.routines`.

> **Трошкови.** Рутина се непрестано активира, а при сваком активирању покреће се модел, све док је не избришете. Избришите сваку рутину коју направите. Одељак [Чишћење](#clean-up) треба да вам буде на уму од самог почетка, а не на крају.

## 1. Шта је рутина

Рутина је сачувано правило: **један окидач** плус **једна радња**. Када се окидач активира, Foundry позива вашег агента са сачуваним уносом. Рутина није:

| Није | Зашто |
|-----------|-----|
| Позив [A2A](../lesson-7-multi-agent-a2a/README.md) позив | A2A је када један агент позове други док чекате. Рутина нема позиваоца: позивалац је сама платформа, касније. |
| CI задатак или cron на вашој машини | Покреће се у Foundry-ју, са идентитетом агента, чак и када је ваш лаптоп искључен. |
| Сопствена петља хостованог агента | Хостовани агент покреће ваш код када га позову. Рутина одлучује *када* ће га позвати. Алат за подсетнике, доступан само хостованим агентима, омогућава агенту да уместо тога сам себи закаже покретање. |

### Окидачи

| Окидач `type` | Активира се | Ограничења |
|----------------|-------|--------|
| `schedule` | Према cron изразу са 5 поља | Најмање 5 минута између покретања (услуга одбија `*/2 * * * *`); `time_zone` обавезно (IANA или Windows назив) |
| `timer` | Једном, у време формата ISO 8601 са UTC помаком | Једнократно; не понавља се |
| `github_issue` | Када се проблем отвори или затвори | Потребна је GitHub веза, власник, спремиште и `issue_event` |
| `custom` (Teams) | При новој поруци у каналу | Потребна је Teams веза и детаљи канала |

### Радња, унос и идентитет

- Радња је `invoke_agent_responses_api` (Responses протокол) или `invoke_agent_invocations_api`. Наведите циљ тачно једним од ових назива: `agent_name` или `agent_endpoint_id`. Агенти са упитом и хостовани агенти су подржани; агенти токова рада нису.
- `input` је оно што агент прима. Код окидача догађаја замењује га корисни терет догађаја.
- Рутина се подразумевано покреће као **идентитет агента**. `authorization.identity: creator` покреће је као вас, али то можете да подесите само приликом креирања рутине.
- Неуспела слања се поново покушавају (до 5 пута). Покретање се означава као завршено када крајња тачка агента прихвати позив са статусом 2xx, а не када агент заврши свој посао.

### YAML датотека или командна линија?

| Користите | Када |
|-----|------|
| YAML датотека (`--file`, или `manage_routines.py create FILE`) | Може да се прегледа и понови, чува се у систему за контролу верзија |
| Опције (`azd ai routine create --trigger ...`) | Брзи експеримент |

**Називи поља се разликују у зависности од алатке.** Датотеке у [`routines/`](../../../lesson-10-routines/routines) користе називе у camelCase облику `azd` очекује (`cronExpression`, `timeZone`, `agentName`). `azd` одбијено snake_case у `--file` у нашем тесту. REST API и Python SDK користе snake_case (`cron_expression`), па `manage_routines.py` врши конверзију уместо вас.

## 2. Направите циљни агент

Пример агента садржи само упутства: од неколико белешки прави сажетак састанка у облику три ставке. Подесите крајњу тачку, па га направите.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Прегледајте рутину без слања

`--dry-run` проверава датотеку (минимални cron интервал, временску зону, један окидач и једно поље агента) и исписује тело SDK захтева. Ништа се не креира.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Покрените једном, за пет минута

`--run-in-minutes` замењује привремени датум у датотеци временом „сада плус N минута“ у UTC-у.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Одмах након креирања, `runs` већ приказује једно покретање, `Running` у фази `queued`. Покрените је поново након што време прође: тада постаје `Finished` / `completed`, са `attempt_source` `timer_delivery`, једним `response_id` и једним `task_id`. У нашем тесту покретање је завршено отприлике једну секунду након времена активирања.

Активирајте рутину на захтев помоћу `dispatch`; унос важи само за ово покретање:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Покрените према распореду, па је паузирајте

Направите рутину за радне дане, прикажите је, па је онемогућите и поново омогућите. Онемогућена рутина се никада не активира.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Две `*.disabled.yaml` датотеке приказују рутине направљене помоћу `enabled: false`: недељни сажетак за петак и једну рутину која користи `authorization.identity: creator`. Направите их онемогућене, прочитајте помоћу `show`, па их омогућите само када то намеравате.

## 6. Исто помоћу `azd`

`azd` чита исте датотеке. Командама је потребна крајња тачка пројекта (`-p`, или `azd ai project set`) и активна `az` сесија. На спорој машини први позив може да не успе због грешке при пријављивању док се токен Azure CLI-ја не кешира; једном покрените `az account get-access-token` и покушајте поново.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Опције су намењене брзим експериментима, на пример `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Тип окидача, тип радње и идентитет за слање могу да се подесе само при креирању; `update` мења остало. Покрените `azd ai routine create --help` за потпун списак.

## Чишћење

Прво избришите **рутине, па агента**. Ако рутина остане, наставиће да позива агента који више не постоји или ће наставити да троши токене ако агент и даље постоји. За називе који никада нису направљени једноставно се приказује „not found“.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` треба да приказује само ваше ставке пре него што избришете агента.

## Тестирајте делове ван мреже

Из основног директоријума спремишта: `python -m unittest discover -v -s tests -p test_routines.py`. Није потребан приступ Azure-у.

## Решавање проблема

| Симптом | Узрок и решење |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron интервал краћи од 5 минута. Користите `*/5` или дужи интервал. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Проследили сте команди `azd` за креирање snake_case датотеку. Користите camelCase или је направите помоћу `manage_routines.py`. |
| `azd` не успева са `AzureDeveloperCLICredential: exit status 1` | Споро `az` преузимање токена. Покрените `az account get-access-token` једном, па покушајте поново. |
| `azd ai routine list` приказује „No routines found“ | Виђено у верзији 1.0.0 док су рутине постојале у услузи. Користите `python manage_routines.py list`. |
| Једнократна рутина се никада не активира | `at` је у прошлости, нема UTC помак или је рутина онемогућена. |
| 404 приликом преузимања `response_id` | покретања; виђено у нашем тесту. Уместо тога, прочитајте запис покретања из `runs` . |
| Грешка у дозволама | Потребна вам је улога Foundry User или виша у пројекту. |

## Следећи кораци

- Пратите покретања рутина, трошкове и грешке у [Лекција 12: надгледање продукционог окружења](../lesson-12-production-monitoring/README.md).
- Упоредите са позивима између агената у [Лекција 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Извори

- [Покретање агената помоћу рутина (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Алат за подсетнике за хостоване агенте (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->