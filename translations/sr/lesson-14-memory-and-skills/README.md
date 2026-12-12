# Лекција 14: Дугорочна меморија и вештине за вишекратну употребу за Foundry агенте (прегледна верзија)

> **Статус: прегледна верзија. Проверено 10. децембра 2026..** Складишта меморије, алатка за претрагу меморије, Foundry
> вештине и Microsoft Copilot окружење за агенте су функције у прегледној верзији. Називи, ограничења и региони могу да се
> промене. Погледајте [Допунске услове коришћења за Microsoft Azure услуге у прегледној верзији](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Шта ћете научити

- Како **складиште меморије** чува чињенице о кориснику између разговора и по чему се то разликује од
  складишта разговора у [лекцији 5](../lesson-5-hosted-agents-production/README.md).
- Како да ограничите меморију на једног корисника, прикључите је агенту помоћу алатке за претрагу меморије и избришете
  меморије корисника.
- Како да направите **вештину** (верзионисани `SKILL.md` пакет), објавите верзију 2 и прикључите фиксну
  верзију агенту.
- По чему се вештине разликују од алатки и MCP сервера којима сте управљали у [лекцији 6](../lesson-6-toolbox/README.md).

## Предуслови

| Потребно | Детаљи |
|------|--------|
| Foundry пројекат | Microsoft Foundry пројекат у региону који подржава меморију (и Copilot окружење за корак прикључивања вештине). Проверите Learn странице у одељку [Извори](#sources). |
| Улога | Foundry User у пројекту |
| Модел за ћаскање | Примена `gpt-5.1` модела (`FOUNDRY_MODEL`) |
| Модел за уграђивање | Примена модела за уграђивање у истом пројекту (`MEMORY_EMBEDDING_MODEL`). Пример на Learn-у користи `text-embedding-3-small`. Проверите распоред повлачења модела пре него што изаберете. |
| Алатке | Python 3.12+, пријављен Azure CLI (`az login`), `azd` 1.40.2 или новија верзија са проширењем `azure.ai.skills` 1.0.1 |
| Пакети | `pip install -r requirements.txt` (користи `azure-ai-projects` 2.11.0) |
| Трошкови | Примена модела за уграђивање, позиви модела и издвајање меморије се наплаћују. Одржавајте капацитет малим и очистите ресурсе на крају. |

## 1. Појмови

### Меморија у односу на историју разговора

| | Складиште разговора (лекција 5) | Складиште меморије (ова лекција, прегледна верзија) | Историја коју сами складиштите |
|---|---|---|---|
| Садржи | Сваки обрт у једном разговору | Сажете чињенице о кориснику, резимеи и научена упутства | Шта год да осмислите |
| Трајање | Један разговор | Између разговора, повезано са `scope` | Док је не избришете |
| Издвајање | Нема (поновни приказ) | Аутоматски обавља модел за ћаскање, а затим се уграђује за претрагу | Пишете је ви |
| Потребно је | ИД разговора | Модел за ћаскање, модел за уграђивање, опсег за сваког корисника | База података и код за преузимање |
| Брисање | Избришите разговор | `delete_scope` за једног корисника или избришите складиште | Ваш код |

Користите меморију за чињенице које је агент *научио* о особи. За проверено
знање компаније користите Foundry IQ или AI Search, а за личне документе корисника претрагу датотека.

### Вештине у односу на алатке и MCP

| | Алатка или MCP сервер ([лекција 6](../lesson-6-toolbox/README.md)) | Вештина (ова лекција, прегледна верзија) |
|---|---|---|
| Шта је то | Позивна крајња тачка која *обавља* нешто | Фасцикла са датотеком `SKILL.md` која моделу говори *како* да нешто уради |
| Верзионисање | Верзије скупа алатки | Непроменљиве верзије вештина и променљива подразумевана верзија |
| Извршава код | Да, на серверу | Не, то су упутства (и опционалне референтне датотеке) |

Вештина може да се фиксира у агенту са упитом који користи Microsoft Copilot окружење за агенте (прегледна верзија), да се прикључи
скупу алатки или преузме у пројекат агента.

## 2. Меморија

### Креирајте примену модела за уграђивање

Складишту меморије је потребна примена модела за уграђивање. Креирајте је у свом Foundry налогу (примене се налазе на
налогу, а не у претплати). Капацитет 1 је довољан за ову лекцију. Ако `Standard` није доступна
у вашем региону, користите `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Подесите окружење

Копирајте `.env.example`, попуните податке и извезите их. Пример за једну сесију:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Креирајте складиште и агента, па покрените демонстрацију

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` креира складиште меморије (`MemoryStoreDefaultDefinition` са вашим моделима за ћаскање и уграђивање,
са омогућеним корисничким профилом и резимеом ћаскања) и агента са упитом `MemorySearchPreviewTool`. Опсег алатке је
, односно `{{$userId}}`, а Foundry га попуњава из `x-memory-user-id` заглавља које шаљете уз сваки позив.

`demo` покреће три разговора:

1. Алиса каже да је вегетаријанка, воли тамно пржену кафу и ради у Python-у.
2. Скрипта чека **једном** (подразумевано 70 секунди) јер је издвајање асинхроно, а позиви се обједињују помоћу
   `update_delay`.
3. У потпуно новом разговору, Алиса пита шта да наручи. Агент се присећа чињеница о њој.
4. У новом разговору, Боб поставља исто питање. Агент о њему ништа не зна.

Уочени излаз (скраћено):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Прегледајте и избришите меморије корисника

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Пет ставки обухватало је чињенице из профила, резиме ћаскања и две *процедуралне* ставке (научена
упутства). Процедурална меморија је подразумевано укључена, па очекујте више од чињеница које сте унели.

### Приватност и безбедност

- Складишта меморије садрже личне податке. Обавестите кориснике шта се чува и омогућите им да то избришу
  (`delete_scope` за сваког корисника; брисање складишта је неповратно).
- Користите `user_profile_details` да бисте изузели осетљиве податке, а `default_ttl_seconds` (подешавање при креирању)
  за аутоматски истек.
- Меморија може бити отрована убризгавањем упита. Користите Content Safety и тестирајте је у непријатељским условима.
- Ограничења: 100 опсега по складишту и 10.000 меморија по опсегу. Није подржано уз VNet.

## 3. Вештине

Две верзије вештине у овој фасцикли су `skills/dev-onboarding/v1` и `v2`. Верзија 2 додаје
обавезан корак обуке из безбедности. Свака фасцикла има датотеку `SKILL.md` са `name` и `description` предњим
делом (оба без наводника; назив садржи мала слова, цифре и цртице, највише 64 знака).

### Помоћу azd

Група команди је у `azd ai skill` (једнини). Поље у предњем делу `name` мора да буде исто као назив вештине,
зато користите копију фасцикле чији `name` одговара вештини коју креирате.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` никада не мења постојећу верзију; креира следећу. `--set-default-version` поставља
подразумевану верзију ради враћања на претходну.

### Помоћу SDK-а

`manage_skill.py` користи `project.beta.skills`. Компресује фасциклу (са `SKILL.md` у корену архиве
датотеком), проверава назив и отпрема је.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

Отпремање верзије је такође поставило ту верзију као подразумевану, зато покрените `default` када желите да се вратите на претходну верзију.

### Прикључите агенту и поставите питање

За прикључивање су потребни регион и пројекат који подржавају Microsoft Copilot окружење за агенте (прегледну верзију). Фиксирајте
верзију како се агент не би мењао када се промени подразумевана верзија:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Одговор је следио контролни списак вештине, укључујући безбедносни корак из верзије 2. Агенти окружења су
доступни само преко сопствене крајње тачке агента и захтевају разговор при сваком позиву, чиме управља
`ask` .

## 4. Чишћење

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Избришите агента вештине помоћу API-ја за агенте (`force`), а затим избришите примену модела за уграђивање:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Решавање проблема

| Симптом | Решење |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Користите `--sku-name GlobalStandard`. |
| Алисина друга сесија не враћа меморије | Издвајање је асинхроно. Сачекајте дуже од `MEMORY_UPDATE_DELAY`или повећајте `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` не успева са грешком потврде идентитета | azd има засебну пријаву: покрените `azd auth login`. Скрипта SDK-а користи `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Користите `get_openai_client(agent_name=...)` као `manage_skill.py ask` што и ради. |
| `conversation parameter is required` | Прво креирајте разговор и проследите његов ИД. |
| Отпремање вештине је одбијено | Без наводника `name` и `description`, назив је исти као назив вештине, највише 512 датотека. |

## Шта је проверено

**Уживо (10. децембра 2026, привремени пројекат, North Central US):** креирање примене модела за уграђивање,
складишта меморије и агента; присећање чињеница између разговора за једног корисника и изоловање података другог;
`search_memories`, `delete_scope`, брисање складишта и агента; креирање вештине помоћу SDK-а, друге верзије, листање
верзија, промена подразумеване верзије, прикључивање агенту Copilot окружења, један `ask`и брисање примене
модела.

**Није проверено уживо:** команде `azd ai skill` за (потврда идентитета azd-а није успела у тестном
окружењу, па су проверене ван мреже само у односу на помоћ CLI-ја), `azd ai skill download`, као и
прикључивање вештине скупу алатки.

**Ван мреже:** `tests/test_memory_and_skills.py` проверавају предњи део вештине и верзије, команде из датотеке README
и помоћне примере, без мрежне везе.

## Извори

- [Меморија у Foundry Agent Service-у](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Креирање и коришћење меморије](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Вештине](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Коришћење алатки и вештина уз Copilot окружење](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Распоред повлачења модела](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Формат Agent Skills](https://agentskills.io)

## Следећи кораци

Вратите се на [лекцију 5](../lesson-5-hosted-agents-production/README.md) за складиште разговора или пређите
на [лекцију 6](../lesson-6-toolbox/README.md) да бисте управљали алаткама и прикључили вештине скупу алатки.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->