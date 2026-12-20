# Урок 14: Дългосрочна памет и умения за многократна употреба за агенти във Foundry (предварителна версия)

> **Състояние: предварителна версия. Проверено в Learn на 10 декември 2026 г..** Хранилищата за памет, инструментът за търсене в паметта, уменията на Foundry
> и средата Microsoft Copilot са функции в предварителна версия. Имената, ограниченията и регионите могат да
> се променят. Вижте [Допълнителните условия за използване на предварителните версии на Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Какво ще научите

- Как едно **хранилище за памет** съхранява факти за потребител между разговорите и как се различава от
  съхранението на разговори в [Урок 5](../lesson-5-hosted-agents-production/README.md).
- Как да зададете обхват на паметта за всеки потребител, да я прикачите към агент с инструмента за търсене в паметта и да изтриете
  паметта на потребителя.
- Как да създадете **умение** (пакет с версии `SKILL.md` версиониран), да публикувате версия 2 и да прикачите фиксирана
  версия към агент.
- По какво уменията се различават от инструментите и MCP сървърите, чието управление разгледахте в [Урок 6](../lesson-6-toolbox/README.md).

## Предварителни изисквания

| Необходимо | Подробности |
|------|--------|
| Проект във Foundry | Проект в Microsoft Foundry в регион, който поддържа памет (и средата Copilot за стъпката по прикачване на умението). Проверете страниците в Learn в [Източници](#sources). |
| Роля | Foundry User за проекта |
| Модел за чат | Разгръщане на `gpt-5.1` модел (`FOUNDRY_MODEL`) |
| Модел за вграждания | Разгръщане на модел за вграждания в същия проект (`MEMORY_EMBEDDING_MODEL`). В примера в Learn се използва `text-embedding-3-small`. Проверете графика за извеждане от употреба на моделите, преди да изберете. |
| Инструменти | Python 3.12+, влязъл в Azure CLI (`az login`), `azd` 1.40.2 или по-нова версия с разширението `azure.ai.skills` 1.0.1 |
| Пакети | `pip install -r requirements.txt` (използва `azure-ai-projects` 2.11.0) |
| Разходи | Разгръщането на модела за вграждания, извикванията на модела и извличането на памет се таксуват. Използвайте малък капацитет и почистете ресурсите накрая. |

## 1. Основни понятия

### Памет и история на разговорите

| | Съхранение на разговори (Урок 5) | Хранилище за памет (този урок, предварителна версия) | История, която съхранявате сами |
|---|---|---|---|
| Съдържа | Всеки ход от един разговор | Обобщени факти за потребителя, резюмета и научени инструкции | Каквото проектирате |
| Срок на съхранение | Един разговор | Между разговорите, с ключ `scope` | Докато не го изтриете |
| Извличане | Няма (повторно възпроизвеждане) | Извършва се автоматично от модел за чат, след което се създават вграждания за търсене | Вие го записвате |
| Необходими са | Идентификатор на разговор | Модел за чат, модел за вграждания, обхват за всеки потребител | База данни и код за извличане |
| Изтриване | Изтрийте разговора | `delete_scope` за един потребител или изтрийте хранилището | Вашият код |

Използвайте паметта за факти, които агентът е *научил* за даден човек. Използвайте Foundry IQ или AI Search за подбрани
фирмени знания, а търсене във файлове — за собствените документи на потребителя.

### Умения, инструменти и MCP

| | Инструмент или MCP сървър ([Урок 6](../lesson-6-toolbox/README.md)) | Умение (този урок, предварителна версия) |
|---|---|---|
| Какво представлява | Извикваема крайна точка, която *извършва* някакво действие | Папка с файл `SKILL.md` който указва на модела *как* да извърши дадено действие |
| Управление на версиите | Версии на набора от инструменти | Неизменяеми версии на уменията и променлива версия по подразбиране |
| Изпълнява код | Да, на сървъра | Не, представлява инструкции (плюс незадължителни справочни файлове) |

Умение може да бъде фиксирано към агент с подсказка, който използва средата Microsoft Copilot (предварителна версия), прикачено към
набор от инструменти или изтеглено в проект на агент.

## 2. Памет

### Създаване на разгръщането на модела за вграждания

За хранилище за памет е необходимо разгръщане на модел за вграждания. Създайте такова във вашия акаунт във Foundry (разгръщанията се намират в
акаунта, а не в абонамента). За този урок е достатъчен капацитет 1. Ако `Standard` не се предлага
във вашия регион, използвайте `GlobalStandard`.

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

### Задаване на средата

Копирайте `.env.example`, попълнете и експортирайте. Пример за една сесия:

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

### Създайте хранилището и агента, след което изпълнете демонстрацията

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` създава хранилището за памет (`MemoryStoreDefaultDefinition` с вашите модели за чат и вграждания,
с включени потребителски профил и обобщение на чата) и агент с подсказка с `MemorySearchPreviewTool`. Обхватът на инструмента
е `{{$userId}}`, който Foundry попълва от `x-memory-user-id` заглавката, изпращана при всяко извикване.

`demo` изпълнява три разговора:

1. Алис казва, че е вегетарианка, обича тъмно изпечено кафе и работи с Python.
2. Скриптът изчаква **веднъж** (по подразбиране 70 s) тъй като извличането е асинхронно и се забавя чрез
   `update_delay`.
3. В изцяло нов разговор Алис пита какво да поръча. Агентът си припомня фактите за нея.
4. В нов разговор Боб задава същия въпрос. Агентът не знае нищо за него.

Наблюдаван изход (съкратено):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Проверка и изтриване на паметта на потребител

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

Петте елемента включваха факти от профила, обобщение на чата и два *процедурни* елемента (научени
инструкции). Процедурната памет е включена по подразбиране, затова очаквайте повече от въведените от вас факти.

### Поверителност и безопасност

- Хранилищата за памет съдържат лични данни. Информирайте потребителите какво се съхранява и осигурете начин да го изтрият
  (`delete_scope` за всеки потребител; изтриването на хранилището е необратимо).
- Използвайте `user_profile_details` за изключване на чувствителни данни, а `default_ttl_seconds` (се задава при създаването)
  за автоматично изтичане.
- Паметта може да бъде компрометирана чрез инжектиране на подсказки. Използвайте Content Safety и тествайте срещу злонамерени атаки.
- Ограничения: 100 обхвата на хранилище и 10 000 спомена на обхват. Не се поддържа с VNet.

## 3. Умения

Двете версии на умението в тази папка са `skills/dev-onboarding/v1` и `v2`. Версия 2 добавя
задължителна стъпка за обучение по сигурност. Всяка папка съдържа файл `SKILL.md` със `name` и `description` метаданни
във front matter (и двете без кавички; името съдържа малки латински букви, цифри и тирета и е с дължина до 64 знака).

### С azd

Групата от команди е `azd ai skill` (в единствено число). Стойността във front matter `name` трябва да съвпада с името на умението,
затова използвайте копие на папката, чийто `name` съвпада с умението, което създавате.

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

`update` никога не променя съществуваща версия; създава следващата. `--set-default-version` премества
версията по подразбиране за връщане към предишна версия.

### С SDK

`manage_skill.py` използва `project.beta.skills`. Той архивира папката (със `SKILL.md` в корена на архива
папката), проверява името и я качва.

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

Качването на версия я направи и версията по подразбиране, затова изпълнете `default` когато искате да се върнете към предишна версия.

### Прикачване към агент и отправяне на въпрос

Прикачването изисква регион и проект, които поддържат средата Microsoft Copilot (предварителна версия). Фиксирайте
версия, така че агентът да не се променя при смяна на версията по подразбиране:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Отговорът следваше контролния списък на умението, включително стъпката за сигурност от версия 2. Агентите в средата са
достъпни само чрез собствената си крайна точка на агент и изискват разговор при всяко извикване, което
`ask` обработва.

## 4. Почистване

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Изтрийте агента на умението чрез API за агенти (`force`), а след това изтрийте разгръщането на модела за вграждания:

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

## Отстраняване на неизправности

| Симптом | Корекция |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Използвайте `--sku-name GlobalStandard`. |
| Втората сесия на Алис не припомня | Извличането е асинхронно. Изчакайте повече от `MEMORY_UPDATE_DELAY`или увеличете `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` завършва с грешка при удостоверяване | azd използва собствено влизане: изпълнете `azd auth login`. Скриптът на SDK използва `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Използвайте `get_openai_client(agent_name=...)` като `manage_skill.py ask` също. |
| `conversation parameter is required` | Първо създайте разговор и подайте неговия идентификатор. |
| Качването на умението е отхвърлено | Без кавички `name` и `description`, името съвпада с името на умението, до 512 файла. |

## Какво е проверено

**На живо (10 декември 2026 г., временен проект, North Central US):** създаване на разгръщането на модела за вграждания,
хранилище за памет и агент; припомняне между разговори за един потребител и изолиране на данните за друг;
`search_memories`, `delete_scope`, изтриване на хранилището и агента; създаване на умение чрез SDK, втора версия, изброяване на
версии, смяна на версията по подразбиране, прикачване към агент в средата Copilot, едно `ask`и изтриване на разгръщането на модела за вграждания
.

**Не е проверено на живо:** командите `azd ai skill` на (Удостоверяването на azd е неуспешно в тестовата
среда, затова командите са проверени офлайн само спрямо помощната информация на CLI), `azd ai skill download`, както и
прикачването на умение към набор от инструменти.

**Офлайн:** `tests/test_memory_and_skills.py` проверява front matter и версиите на умението, командите в README
и помощните функции в примерите без мрежова връзка.

## Източници

- [Памет в Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Създаване и използване на памет](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Умения](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Използване на инструменти и умения със средата Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [График за извеждане от употреба на модели](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Формат Agent Skills](https://agentskills.io)

## Следващи стъпки

Върнете се към [Урок 5](../lesson-5-hosted-agents-production/README.md) за съхранение на разговори или
преминете към [Урок 6](../lesson-6-toolbox/README.md) за управление на инструментите и прикачване на умения към набор от инструменти.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->