# Урок 10: Изпълнение на агенти по график или при събитие с routines (предварителна версия)

> **Предварителна версия.** Routines и разширението `azd ai routine` са в предварителна версия и може да се променят. Този урок беше проверен спрямо Microsoft Learn и активната услуга на 10 декември 2026 г. (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Досега стартирахте всяко изпълнение на агент ръчно. Една **routine** казва на Microsoft Foundry да извика агент вместо вас, когато се задейства тригер: в определен час, по cron график или при получаване на събитие. В този урок създавате малък агент за „обобщение на ежедневната среща“, изпълнявате го чрез еднократна routine и cron routine, преглеждате изпълненията и изтривате всичко.

## Какво е проверено

| Част | Състояние |
|------|--------|
| Офлайн тестове (`tests/test_routines.py`): YAML схема, минимален интервал за cron, помощна логика, README команди, без идентификатори | Локално преминават успешно; CI ги изпълнява при всяка заявка за сливане |
| Създаване на агент и routines с Python SDK; еднократна routine и `*/5` cron routine бяха задействани и приключиха; `enable`, `disable`, `dispatch`, `list`, `delete` | Изпълнено на живо на 10 декември 2026 г. |
| `azd ai routine create --file`, `show`, `delete` | Изпълнението на живо. `list` върна „No routines found“, въпреки че routines съществуваха; използвайте SDK, за да `list` (видите [Отстраняване на неизправности](#troubleshooting)) |
| Четене на отговора на агента за изпълнение на routine | **Непроверено.** Записът за изпълнение съдържа `response_id`, но при опита ни извличането му от Responses API върна 404 |
| Тригери за събития (`github_issue`, Teams `custom`) | **Не е изпълнено.** За тях е необходима връзка с GitHub или Teams; описани са само въз основа на Learn |
| `azd ai routine update`, както и `create` с `--trigger/--at/--time-zone` флагове | **Не е изпълнено на живо** |

## Цели на обучението

- Обяснете какво е routine и какво не е.
- Изберете тригер (еднократен, повтарящ се или базиран на събитие) и спазвайте ограниченията му.
- Напишете routine като YAML файл или я създайте от командния ред или с Python.
- Преглеждайте хронологията на изпълненията, поставяйте routine на пауза и **я изтрийте** за да спрете изразходването на токени.

## Предварителни изисквания

- Уроци 1–2 (агент с подкана) и, за хоствания сценарий, [Урок 4](../lesson-4-agentdeployment/README.md) и [Урок 5](../lesson-5-hosted-agents-production/README.md).
- Проект в Microsoft Foundry с `gpt-5.1` разгръщане в [поддържан регион](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (не UK West, Switzerland West, Japan West, UAE North или Norway East).
- Ролята **Foundry User** или по-висока (или по-висока) в проекта.
- Python 3.12+, Azure CLI (`az login`) и Azure Developer CLI (`azd`) с разширението routines: `azd ext install azure.ai.routines`.

> **Разходи.** Routine продължава да се задейства и при всяко задействане изпълнява модела, докато не я изтриете. Изтрийте всички routines, които създавате. Разделът [Почистване](#clean-up) трябва да ви хрумне първи, а не последен.

## 1. Какво е routine

Routine е съхранено правило: **един тригер** плюс **едно действие**. Когато тригерът се задейства, Foundry извиква агента с въведените от вас данни. Routine не е:

| Това не е | Защо |
|-----------|-----|
| Извикване на [A2A](../lesson-7-multi-agent-a2a/README.md) комуникация | A2A е извикване на един агент от друг, докато чакате. При routine няма извикващ: извикващата страна е платформата, по-късно. |
| CI задача или cron на вашата машина | Тя се изпълнява в Foundry с идентичността на агента, дори когато лаптопът ви е изключен. |
| Собственият цикъл на хоствания агент | Хостваният агент изпълнява кода ви, когато бъде извикан. Routine решава *кога* да го извика. Инструментът за напомняния, достъпен само за хоствани агенти, позволява на агента вместо това сам да планира изпълненията си. |

### Тригери

| Тригер `type` | Задейства се | Ограничения |
|----------------|-------|--------|
| `schedule` | При 5-полеви cron израз | Поне 5 минути между изпълненията (услугата отхвърля `*/2 * * * *`); `time_zone` задължително (име по IANA или Windows) |
| `timer` | Еднократно, в час по ISO 8601 с UTC отместване | Еднократно; не се повтаря |
| `github_issue` | При отваряне или затваряне на задача | Изисква връзка с GitHub, собственик, хранилище и `issue_event` |
| `custom` (Teams) | При ново съобщение в канал | Изисква връзка с Teams и данни за канала |

### Действие, входни данни и идентичност

- Действието е `invoke_agent_responses_api` (протоколът Responses) или `invoke_agent_invocations_api`. Посочете целта с точно едно от `agent_name` или `agent_endpoint_id`. Работят агенти с подкана и хоствани агенти; агенти за работни процеси не се поддържат.
- `input` са данните, които получава агентът. При тригери за събития те се заменят с полезния товар на събитието.
- По подразбиране routine се изпълнява с **идентичността на агента**. `authorization.identity: creator` изпълнява я от ваше име, но можете да зададете това само при създаването на routine.
- Неуспешните изпращания се повтарят (до 5 опита). Изпълнението се маркира като завършено, когато крайната точка на агента приеме извикването с код на състояние 2xx, а не когато агентът приключи работата си.

### YAML файл или команден ред?

| Използвайте | Кога |
|-----|------|
| YAML файл (`--file`, или `manage_routines.py create FILE`) | Лесен за преглед и повторение; може да се съхранява в системата за контрол на версиите |
| Флагове (`azd ai routine create --trigger ...`) | Бърз експеримент |

**Имената на полетата се различават в зависимост от инструмента.** Файловете в [`routines/`](../../../lesson-10-routines/routines) използват имената camelCase `azd` очаква (`cronExpression`, `timeZone`, `agentName`). `azd` отхвърлено snake_case в `--file` в нашия тест. REST API и Python SDK използват snake_case (`cron_expression`), затова `manage_routines.py` извършва преобразуването вместо вас.

## 2. Създайте целевия агент

Примерният агент се състои само от инструкции: той превръща няколко бележки в обобщение на ежедневната среща с три пункта. Задайте крайната точка и го създайте.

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

## 3. Прегледайте routine, без да я изпращате

`--dry-run` валидира файла (минимален интервал за cron, часова зона, един тригер, едно поле за агент) и отпечатва тялото на заявката към SDK. Нищо не се създава.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Изпълнете я веднъж след пет минути

`--run-in-minutes` замества примерната дата във файла с „сега плюс N минути“ по UTC.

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

Веднага след създаването `runs` вече показва едно изпълнение, `Running` във фаза `queued`. Проверете отново след настъпването на зададения час: състоянието става `Finished` / `completed`, със `attempt_source` `timer_delivery`, `response_id` и `task_id`. В нашия тест изпълнението приключи около една секунда след часа на задействане.

Задействайте routine при поискване с `dispatch`; входните данни важат само за това изпълнение:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Изпълнявайте я по график, а после поставете на пауза

Създайте routine за делнични дни, изведете я в списък, после деактивирайте и отново активирайте. Деактивирана routine никога не се задейства.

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

Двата `*.disabled.yaml` файла показват routines, създадени с `enabled: false`: обобщение за петък и друга, използваща `authorization.identity: creator`. Създайте ги деактивирани, прочетете ги с `show`, а активирайте ги само когато това е желанието ви.

## 6. Същото с `azd`

`azd` чете същите файлове. За командите е необходима крайна точка на проекта (`-p`, или `azd ai project set`) и влязла в системата `az` сесия. На бавна машина първото извикване може да се провали с грешка при влизане, докато токенът на Azure CLI не бъде кеширан; изпълнете `az account get-access-token` веднъж и опитайте отново.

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

Флаговете са за бързи експерименти, например `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Типът на тригера, типът на действието и идентичността за изпращане могат да се зададат само при създаването; `update` променя останалите настройки. Изпълнете `azd ai routine create --help` за пълния списък.

## Почистване

Изтрийте **първо routines, а след това агента**. Оставена routine продължава да извиква агент, който вече не съществува, или продължава да изразходва токени, ако той все още съществува. Имена, за които нищо не е създадено, просто връщат „not found“.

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

`list` не трябва да показва нищо ваше, преди да изтриете агента.

## Тествайте офлайн частите

От основната директория на хранилището: `python -m unittest discover -v -s tests -p test_routines.py`. Не е необходим достъп до Azure.

## Отстраняване на неизправности

| Симптом | Причина и решение |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Интервалът на cron е под 5 минути. Използвайте `*/5` или по-бавен график. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | В командата `azd` за създаване сте подали snake_case файл. Използвайте camelCase или създайте го с `manage_routines.py`. |
| `azd` се проваля с `AzureDeveloperCLICredential: exit status 1` | Бавно `az` извличане на токена. Изпълнете `az account get-access-token` веднъж, а после опитайте отново. |
| `azd ai routine list` показва „No routines found“ | Наблюдавано във версия 1.0.0, въпреки че услугата имаше routines. Използвайте `python manage_routines.py list`. |
| Еднократна routine никога не се задейства | `at` е в миналото, няма UTC отместване или routine е деактивирана. |
| 404 при извличане на `response_id` | изпълнение. Наблюдавано в нашия тест; вместо това прочетете записа за изпълнение от `runs` . |
| Грешка с разрешенията | Необходима ви е роля Foundry User или по-висока в проекта. |

## Следващи стъпки

- Наблюдавайте изпълненията на routines, разходите и неуспешните изпълнения в [Урок 12: наблюдение в производствена среда](../lesson-12-production-monitoring/README.md).
- Сравнете с извикванията между агенти в [Урок 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Източници

- [Изпълнение на агенти с routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Инструмент за напомняния за хоствани агенти (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->