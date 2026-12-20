# Урок 10: Изпълнявайте агенти по график или при събитие с рутини (предварителна версия)

> **Предварителна версия.** Рутините и `azd ai routine` разширението са в предварителна версия и може да се променят. Този урок беше проверен спрямо Microsoft Learn и активната услуга на 10 декември 2026 г. (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Досега стартирахте всяко изпълнение на агент сами. Една **рутина** указва на Microsoft Foundry да извика агент вместо вас при задействане на тригер: в определен час, по cron график или при получаване на събитие. В този урок създавате миниатюрен агент за „обобщение на сутрешната среща“, стартирате го с еднократна рутина и рутина по cron график, проверявате изпълненията и изтривате всичко.

## Какво е проверено

| Част | Състояние |
|------|--------|
| Офлайн тестове (`tests/test_routines.py`): YAML схема, минимален интервал за cron, помощна логика, команди в README, без идентификатори | Преминават локално; CI ги изпълнява при всяка заявка за сливане |
| Създаване на агента и рутините с Python SDK; еднократна рутина и `*/5` рутина по cron график бяха задействани и завършиха; `enable`, `disable`, `dispatch`, `list`, `delete` | Изпълнено на живо на 10 декември 2026 г. |
| `azd ai routine create --file`, `show`, `delete` | Изпълнение на живо. `list` върна „Не са намерени рутини“, въпреки че имаше рутини; използвайте SDK `list` (вижте [Отстраняване на проблеми](#troubleshooting)) |
| Прочитане на отговора на агента за изпълнение на рутина | **Непроверено.** Записът за изпълнение съдържа `response_id`, но извличането му от Responses API върна 404 в нашия тест |
| Тригери за събития (`github_issue`, Teams `custom`) | **Не е изпълнено.** За тях е необходима връзка с GitHub или Teams; описани са само въз основа на Learn |
| `azd ai routine update`, както и `create` с `--trigger/--at/--time-zone` флагове | **Не е изпълнено на живо** |

## Цели на обучението

- Обяснете какво е рутина и какво не е.
- Изберете тригер (еднократен, повтарящ се, за събитие) и спазвайте ограниченията му.
- Запишете рутина в YAML файл или я създайте от командния ред или с Python.
- Преглеждайте хронологията на изпълненията, поставяйте рутина на пауза и **я изтрийте** за да спре да изразходва токени.

## Предварителни изисквания

- Уроци 1–2 (агент с подкана) и, за хоствания случай, [Урок 4](../lesson-4-agentdeployment/README.md) и [Урок 5](../lesson-5-hosted-agents-production/README.md).
- Проект в Microsoft Foundry с `gpt-5.1` разполагане в [поддържан регион](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (не UK West, Switzerland West, Japan West, UAE North или Norway East).
- Ролята **Foundry User** или по-висока (или по-висока) за проекта.
- Python 3.12+, Azure CLI (`az login`) и Azure Developer CLI (`azd`) с разширението routines: `azd ext install azure.ai.routines`.

> **Разходи.** Рутината продължава да се задейства и всяко задействане изпълнява модела, докато не я изтриете. Изтрийте всяка създадена от вас рутина. Разделът [Почистване](#clean-up) трябва да ви хрумне първо, а не накрая.

## 1. Какво е рутина

Рутината е съхранено правило: **един тригер** плюс **едно действие**. При задействане на тригера Foundry извиква агента ви с входните данни, които сте съхранили. Рутината не е:

| Това не е | Защо |
|-----------|-----|
| Извикване [A2A](../lesson-7-multi-agent-a2a/README.md) то | A2A е извикване от един агент към друг, докато чакате. При рутината няма извикващ: по-късно извикващата страна е платформата. |
| CI задача или cron на вашия компютър | Тя се изпълнява в Foundry с идентичността на агента, дори когато лаптопът ви е изключен. |
| Собственият цикъл на хоствания агент | Хостваният агент изпълнява вашия код при извикване. Рутината определя *кога* да го извика. Инструментът за напомняния, наличен само за хоствани агенти, позволява на агент сам да насрочи изпълнение. |

### Тригери

| Тригер `type` | Задейства се | Ограничения |
|----------------|-------|--------|
| `schedule` | При cron израз с 5 полета | Минимум 5 минути между изпълненията (услугата отхвърля `*/2 * * * *`); `time_zone` задължително (име по IANA или Windows) |
| `timer` | Еднократно, в час по ISO 8601 с отместване спрямо UTC | Еднократно; не се повтаря |
| `github_issue` | При отваряне или затваряне на проблем | Изисква връзка с GitHub, собственик, хранилище и `issue_event` |
| `custom` (Teams) | При ново съобщение в канал | Изисква връзка с Teams и подробности за канала |

### Действие, входни данни и идентичност

- Действието е `invoke_agent_responses_api` (протоколът Responses) или `invoke_agent_invocations_api`. Посочете целта с точно едно от `agent_name` или `agent_endpoint_id`. Агентите с подкана и хостваните агенти работят; агентите на работен поток не работят.
- `input` е това, което получава агентът. При тригери за събития полезният товар на събитието го замества.
- По подразбиране рутината се изпълнява като **идентичността на агента**. `authorization.identity: creator` я изпълнява като вас, но можете да зададете това само при създаването на рутината.
- Неуспешните изпращания се повтарят (до 5 опита). Изпълнението се маркира като завършено, когато крайната точка на агента приеме извикването със състояние 2xx, а не когато агентът приключи работата си.

### YAML файл или команден ред?

| Използвайте | Кога |
|-----|------|
| YAML файл (`--file`, или `manage_routines.py create FILE`) | Лесен за преглед и повторение; може да се съхранява в системата за контрол на версиите |
| Флагове (`azd ai routine create --trigger ...`) | Бърз експеримент |

**Имената на полетата се различават според инструмента.** Файловете в [`routines/`](../../../lesson-10-routines/routines) използват имената във формат camelCase `azd` очаква (`cronExpression`, `timeZone`, `agentName`). `azd` отхвърля snake_case в `--file` в нашия тест. REST API и Python SDK използват snake_case (`cron_expression`), затова `manage_routines.py` извършва преобразуването вместо вас.

## 2. Създайте целевия агент

Примерният агент съдържа само инструкции: преобразува няколко бележки в обобщение на сутрешната среща от три точки. Задайте крайната точка, след което го създайте.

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

## 3. Прегледайте рутина, без да я изпращате

`--dry-run` проверява файла (минимален интервал за cron, часова зона, един тригер, едно поле за агент) и отпечатва тялото на заявката за SDK. Нищо не се създава.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Изпълнете веднъж след пет минути

`--run-in-minutes` замества датата-запълващ елемент във файла с „сега плюс N минути“ в UTC.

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

Веднага след създаването `runs` вече показва едно изпълнение `Running` в състояние `queued`. Проверете отново след изтичане на зададеното време: състоянието става `Finished` / `completed`, с `attempt_source` `timer_delivery`, `response_id` и `task_id`. В нашия тест изпълнението приключи около една секунда след времето на задействане.

Задействайте рутина при поискване с `dispatch`; входните данни се прилагат само за това изпълнение:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Изпълнете по график, след което поставете на пауза

Създайте рутината за делнични дни, избройте я, а след това я деактивирайте и активирайте отново. Деактивирана рутина никога не се задейства.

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

Двата `*.disabled.yaml` файла показват рутини, създадени с `enabled: false`: обобщение за петък и една, използваща `authorization.identity: creator`. Създайте ги деактивирани, прегледайте ги с `show`, и активирайте ги само когато това е желаното.

## 6. Същото с `azd`

`azd` чете същите файлове. Командите изискват крайна точка на проекта (`-p`, или `azd ai project set`) и влязла в системата `az` сесия. На бавен компютър първото извикване може да се провали с грешка при влизане, докато токенът на Azure CLI не бъде кеширан; изпълнете `az account get-access-token` веднъж и опитайте отново.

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

Първо изтрийте **рутините, а след това агента**. Оставена рутина продължава да изпраща заявки към агент, който вече не съществува, или продължава да изразходва токени, ако той съществува. За имена, които никога не са били създадени, просто се съобщава „не е намерено“.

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

`list` трябва да не показва нищо ваше, преди да изтриете агента.

## Тествайте офлайн частите

От корена на хранилището: `python -m unittest discover -v -s tests -p test_routines.py`. Не е необходим достъп до Azure.

## Отстраняване на проблеми

| Симптом | Причина и решение |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Интервалът на cron е под 5 минути. Използвайте `*/5` или по-бавен график. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | На командата `azd` за създаване сте подали snake_case файл. Използвайте camelCase или създайте го с `manage_routines.py`. |
| `azd` се проваля с `AzureDeveloperCLICredential: exit status 1` | Бавно `az` извличане на токен. Изпълнете `az account get-access-token` веднъж, след което опитайте отново. |
| `azd ai routine list` съобщава „Не са намерени рутини“ | Наблюдавано във версия 1.0.0, когато услугата разполагаше с рутини. Използвайте `python manage_routines.py list`. |
| Еднократната рутина никога не се задейства | `at` е в миналото, няма отместване спрямо UTC или рутината е деактивирана. |
| 404 при извличане на `response_id` | изпълнение. Наблюдавано в нашия тест; вместо това прочетете записа за изпълнението от `runs` . |
| Грешка с разрешенията | За проекта ви е необходима роля Foundry User или по-висока. |

## Следващи стъпки

- Наблюдавайте изпълненията на рутините, разходите и неуспешните случаи в [Урок 12: Наблюдение в продукционна среда](../lesson-12-production-monitoring/README.md).
- Сравнете с извикванията между агенти в [Урок 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Източници

- [Изпълнявайте агенти с рутини (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Инструмент за напомняния за хоствани агенти (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->