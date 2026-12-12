# Урок 14: Долговременная память и повторно используемые навыки для агентов Foundry (предварительная версия)

> **Статус: предварительная версия. Проверено в Learn 10 декабря 2026 г..** Хранилища памяти, средство поиска по памяти, навыки Foundry
> и оболочка Microsoft Copilot — все это функции предварительной версии. Названия, ограничения и регионы могут
> измениться. См. [Дополнительные условия использования предварительных версий Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Чему вы научитесь

- Как **хранилище памяти** сохраняет сведения о пользователе между беседами и чем оно отличается от
  хранения беседы в [уроке 5](../lesson-5-hosted-agents-production/README.md).
- Как ограничить память отдельным пользователем, подключить ее к агенту с помощью средства поиска по памяти и удалить
  воспоминания пользователя.
- Как создать **навык** (с версионируемым `SKILL.md` пакетом), опубликовать версию 2 и подключить к агенту закрепленную
  версию.
- Чем навыки отличаются от средств и серверов MCP, которыми вы управляли в [уроке 6](../lesson-6-toolbox/README.md).

## Предварительные требования

| Требование | Подробности |
|------|--------|
| Проект Foundry | Проект Microsoft Foundry в регионе, поддерживающем память (и оболочку Copilot для подключения навыка). Проверьте страницы Learn в разделе [Источники](#sources). |
| Роль | Foundry User в проекте |
| Модель чата | Развертывание `gpt-5.1` модели (`FOUNDRY_MODEL`) |
| Модель эмбеддингов | Развертывание модели эмбеддингов в том же проекте (`MEMORY_EMBEDDING_MODEL`). В примере Learn используется `text-embedding-3-small`. Перед выбором проверьте график вывода моделей из эксплуатации. |
| Средства | Python 3.12+, выполнен вход в Azure CLI (`az login`), `azd` 1.40.2 или более поздняя версия с расширением `azure.ai.skills` 1.0.1 |
| Пакеты | `pip install -r requirements.txt` (использует `azure-ai-projects` 2.11.0) |
| Стоимость | Развертывание модели эмбеддингов, вызовы моделей и извлечение памяти тарифицируются. Используйте небольшую емкость и очистите ресурсы в конце. |

## 1. Основные понятия

### Память и история беседы

| | Хранение беседы (урок 5) | Хранилище памяти (этот урок, предварительная версия) | История, которую вы храните самостоятельно |
|---|---|---|---|
| Содержимое | Каждый ход одной беседы | Обобщенные сведения о пользователе, краткие сводки и усвоенные инструкции | Все, что вы спроектируете |
| Срок хранения | Одна беседа | В разных беседах, с привязкой к `scope` | Пока вы не удалите |
| Извлечение | Отсутствует (повторное воспроизведение) | Выполняется за вас моделью чата, затем данные индексируются для поиска | Вы пишете код |
| Требуется | Идентификатор беседы | Модель чата, модель эмбеддингов и область действия для каждого пользователя | База данных и код для извлечения данных |
| Удаление | Удалить беседу | `delete_scope` для одного пользователя или удалить хранилище | Ваш код |

Используйте память для сведений, которые агент *усвоил* о человеке. Для тщательно отобранных материалов используйте Foundry IQ или AI Search, а для поиска по
собственным документам пользователя — поиск по файлам.

### Навыки, средства и MCP

| | Средство или сервер MCP ([урок 6](../lesson-6-toolbox/README.md)) | Навык (этот урок, предварительная версия) |
|---|---|---|
| Что это такое | Вызываемая конечная точка, которая *выполняет* какое-либо действие | Папка с файлом `SKILL.md` с инструкциями для модели о том, *как* выполнить какое-либо действие |
| Версионирование | Версии набора средств | Неизменяемые версии навыка и изменяемая версия по умолчанию |
| Выполняет код | Да, на сервере | Нет, это инструкции (и необязательные справочные файлы) |

Навык можно закрепить в агенте с подсказками, использующем оболочку Microsoft Copilot (предварительная версия), подключить к
набору средств или скачать в проект агента.

## 2. Память

### Создание развертывания модели эмбеддингов

Для хранилища памяти требуется развертывание модели эмбеддингов. Создайте его в своей учетной записи Foundry (развертывания находятся в
учетной записи, а не в подписке). Для этого урока достаточно емкости 1. Если `Standard` недоступно
в вашем регионе, используйте `GlobalStandard`.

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

### Настройка среды

Скопируйте `.env.example`, заполните и экспортируйте. Пример для одного сеанса:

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

### Создание хранилища и агента, затем запуск демонстрации

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` создает хранилище памяти (`MemoryStoreDefaultDefinition` с вашими моделями чата и эмбеддингов,
включенными профилем пользователя и сводкой чата,) а также агента с подсказками и `MemorySearchPreviewTool`. Область действия средства
— `{{$userId}}`, которую Foundry заполняет из `x-memory-user-id` заголовка, передаваемого при каждом вызове.

`demo` запускает три беседы:

1. Алиса говорит, что она вегетарианка, любит кофе темной обжарки и работает с Python.
2. Сценарий ждет **один раз** (по умолчанию 70 с) , поскольку извлечение выполняется асинхронно и с задержкой
   `update_delay`.
3. В новой беседе Алисы агент спрашивает, что заказать. Агент вспоминает сведения о ней.
4. В новой беседе Боба задается тот же вопрос. Агент ничего о нем не знает.

Наблюдаемый результат (сокращен):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Просмотр и удаление воспоминаний пользователя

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

Среди пяти элементов были сведения из профиля, сводка чата и два *процедурных* элемента (с усвоенными
инструкциями). Процедурная память включена по умолчанию, поэтому ожидайте увидеть больше, чем просто введенные вами сведения.

### Конфиденциальность и безопасность

- Хранилища памяти содержат персональные данные. Сообщите пользователям, что сохраняется, и предоставьте им возможность удалить данные
  (`delete_scope` отдельного пользователя; удаление хранилища необратимо).
- Используйте `user_profile_details` для исключения конфиденциальных данных и `default_ttl_seconds` (устанавливается при создании)
  для автоматического истечения срока действия.
- Память может быть отравлена с помощью внедрения подсказок. Используйте Content Safety и проводите состязательное тестирование.
- Ограничения: 100 областей действия на хранилище и 10 000 воспоминаний на область. Работа через VNet не поддерживается.

## 3. Навыки

Две версии навыка в этой папке — `skills/dev-onboarding/v1` и `v2`. В версии 2 добавлен
обязательный этап обучения по безопасности. В каждой папке есть файл `SKILL.md` с полем `name` и полем `description` в
заголовке (оба значения должны быть без кавычек; имя состоит из строчных букв, цифр и дефисов и содержит не более 64 символов).

### С помощью azd

Группа команд называется `azd ai skill` (в единственном числе). Значение в заголовке `name` должно совпадать с именем навыка,
поэтому используйте копию папки, где `name` совпадает с создаваемым навыком.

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

`update` не изменяет существующую версию, а создает следующую. `--set-default-version` переключает
версию по умолчанию для отката.

### С помощью SDK

`manage_skill.py` использует `project.beta.skills`. Он архивирует папку (с `SKILL.md` в корне архива
и)проверяет имя и загружает ее.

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

Загрузка версии также сделала ее версией по умолчанию, поэтому выполните `default` , если хотите выполнить откат.

### Подключение к агенту и проверка

Для подключения требуется регион и проект, поддерживающие оболочку Microsoft Copilot (предварительная версия). Закрепите
версию, чтобы агент не менялся при смене версии по умолчанию:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Ответ следовал контрольному списку навыка, включая этап обеспечения безопасности из версии 2. Агенты Harness
доступны только через собственную конечную точку агента и требуют беседы при каждом вызове; это обрабатывает
`ask` средство.

## 4. Очистка

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Удалите агента навыка с помощью API агентов (`force`), затем удалите развертывание модели эмбеддингов:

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

## Устранение неполадок

| Проблема | Решение |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Используйте `--sku-name GlobalStandard`. |
| Во второй беседе Алисы агент не вспоминает сведения | Извлечение выполняется асинхронно. Подождите дольше, чем `MEMORY_UPDATE_DELAY`, или увеличьте `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` сбой с ошибкой проверки подлинности | azd выполняет вход отдельно: запустите `azd auth login`. В сценарии SDK используется `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Используйте `get_openai_client(agent_name=...)` как `manage_skill.py ask` и требуется. |
| `conversation parameter is required` | Сначала создайте беседу и передайте ее идентификатор. |
| Загрузка навыка отклонена | Без кавычек `name` и `description`, имя совпадает с именем навыка, не более 512 файлов. |

## Что проверено

**Проверено в рабочей среде (10 декабря 2026 г., временный проект, регион North Central US):** создание развертывания модели эмбеддингов,
хранилища памяти и агента; воспроизведение сведений между беседами для одного пользователя и изоляция данных другого пользователя;
`search_memories`, `delete_scope`, удаление хранилища и агента; создание навыка через SDK, вторая версия, просмотр списка,
версии, переключение версии по умолчанию, подключение к агенту Copilot Harness, один `ask`и удаление развертывания модели
эмбеддингов.

**Не проверено в рабочей среде:** команды `azd ai skill` не удалось проверить (проверка подлинности azd завершилась ошибкой в тестовой
среде, поэтому они проверены только в автономном режиме по справке CLI), `azd ai skill download`, а также
подключение навыка к набору средств.

**Автономно:** `tests/test_memory_and_skills.py` проверяются заголовок и версии навыка, команды README
и вспомогательные примеры без подключения к сети.

## Источники

- [Память в Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Создание и использование памяти](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Навыки](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Использование средств и навыков с оболочкой Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [График вывода моделей из эксплуатации](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Формат Agent Skills](https://agentskills.io)

## Дальнейшие шаги

Вернитесь к [уроку 5](../lesson-5-hosted-agents-production/README.md) о хранении бесед или перейдите
к [уроку 6](../lesson-6-toolbox/README.md) об управлении средствами и подключении навыков к набору средств.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->