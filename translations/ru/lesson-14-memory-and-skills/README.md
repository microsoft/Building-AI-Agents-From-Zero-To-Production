# Урок 14: Долговременная память и повторно используемые навыки для агентов Foundry (предварительная версия)

> **Состояние: предварительная версия. Сведения проверены 10 декабря 2026 г..** Хранилища памяти, инструмент поиска по памяти, навыки Foundry
> и Microsoft Copilot harness — это функции предварительной версии. Названия, ограничения и регионы могут
> измениться. См. [Дополнительные условия использования предварительных версий Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Чему вы научитесь

- Как **хранилище памяти** сохраняет сведения о пользователе между беседами и чем это отличается от
  хранилища бесед из [урока 5](../lesson-5-hosted-agents-production/README.md).
- Как настроить область памяти для каждого пользователя, подключить её к агенту с помощью инструмента поиска по памяти и удалить
  воспоминания пользователя.
- Как создать **навык** (— пакет с версиями `SKILL.md` — опубликовать версию 2 и подключить к агенту закреплённую)версию.
  Как навыки отличаются от инструментов и серверов MCP, которыми вы управляли в
- уроке 6 [урока 6](../lesson-6-toolbox/README.md).

## Предварительные требования

| Требование | Описание |
|------|--------|
| Проект Foundry | Проект Microsoft Foundry в регионе, поддерживающем память (и Copilot harness для этапа подключения навыка). См. страницы Learn в разделе [Источники](#sources). |
| Роль | Foundry User в проекте |
| Модель чата | Развёртывание `gpt-5.1` развёртывание (`FOUNDRY_MODEL`) |
| Модель эмбеддингов | Развёртывание модели эмбеддингов в том же проекте (`MEMORY_EMBEDDING_MODEL`). В примере Learn используется `text-embedding-3-small`. Перед выбором проверьте график вывода моделей из эксплуатации. |
| Инструменты | Python 3.12+, выполнен вход в Azure CLI (`az login`), `azd` версии 1.40.2 или новее с расширением `azure.ai.skills` 1.0.1 |
| Пакеты | `pip install -r requirements.txt` (использует `azure-ai-projects` 2.11.0) |
| Стоимость | За развёртывание модели эмбеддингов, вызовы модели и извлечение памяти взимается плата. Используйте небольшую ёмкость и удалите ресурсы по завершении. |

## 1. Основные понятия

### Память и история бесед

| | Хранилище бесед (урок 5) | Хранилище памяти (этот урок, предварительная версия) | История, которую вы храните самостоятельно |
|---|---|---|---|
| Содержит | Каждую реплику одной беседы | Обобщённые сведения о пользователе, краткие содержания и усвоенные инструкции | Всё, что вы спроектируете |
| Срок хранения | Одна беседа | В разных беседах, с привязкой к `scope` | Пока вы не удалите её |
| Извлечение | Нет (повторное воспроизведение) | Выполняется за вас моделью чата, затем данные индексируются для поиска | Вы пишете её |
| Требуется | Идентификатор беседы | Модель чата, модель эмбеддингов и область для каждого пользователя | База данных и код поиска |
| Удаление | Удалить беседу | `delete_scope` для одного пользователя или удалить хранилище | Ваш код |

Используйте память для фактов, которые агент *усвоил* о человеке. Для тщательно отобранных данных
компании используйте Foundry IQ или AI Search, а для собственных документов пользователя — поиск по файлам.

### Навыки, инструменты и MCP

| | Инструмент или сервер MCP ([урок 6](../lesson-6-toolbox/README.md)) | Навык (этот урок, предварительная версия) |
|---|---|---|
| Что это такое | Вызываемая конечная точка, которая *выполняет* какое-либо действие | Папка с файлом `SKILL.md` содержащим указания модели *как* выполнить какое-либо действие |
| Управление версиями | Версии набора инструментов | Неизменяемые версии навыка и изменяемая версия по умолчанию |
| Выполняет код | Да, на сервере | Нет, это инструкции (и дополнительные справочные файлы) |

Навык можно закрепить в агенте на основе prompt, использующем Microsoft Copilot harness (предварительная версия), подключить к
набору инструментов или загрузить в проект агента.

## 2. Память

### Создание развёртывания модели эмбеддингов

Для хранилища памяти требуется развёртывание модели эмбеддингов. Создайте его в своей учётной записи Foundry (развёртывания находятся в
учётной записи, а не в подписке). Для этого урока достаточно ёмкости 1. Если `Standard` недоступно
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

Скопируйте `.env.example`, заполните и экспортируйте значения. Пример для одного сеанса:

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

`setup` создаёт хранилище памяти (`MemoryStoreDefaultDefinition` с вашими моделями чата и эмбеддингов,
с включёнными профилем пользователя и кратким содержанием беседы) и prompt-агентом с `MemorySearchPreviewTool`. Область действия инструмента
задаётся как `{{$userId}}`, значение которой Foundry получает из `x-memory-user-id` заголовка, передаваемого вами при каждом вызове.

`demo` запускает три беседы:

1. Алиса говорит, что она вегетарианка, любит кофе тёмной обжарки и работает с Python.
2. Сценарий ожидает **один раз** (по умолчанию 70 с) поскольку извлечение выполняется асинхронно и с задержкой для объединения запросов
   `update_delay`.
3. В совершенно новой беседе Алиса спрашивает, что заказать. Агент вспоминает сведения о ней.
4. В новой беседе Боб задаёт тот же вопрос. Агент ничего о нём не знает.

Полученный результат (сокращён):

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

Пять элементов включали сведения профиля, краткое содержание беседы и две *процедурные* записи (усвоенные
инструкции). Процедурная память включена по умолчанию, поэтому ожидайте больше записей, чем только введённые вами факты.

### Конфиденциальность и безопасность

- В хранилищах памяти содержатся персональные данные. Сообщите пользователям, что сохраняется, и предоставьте им возможность удалить данные
  (`delete_scope` для каждого пользователя; удаление хранилища необратимо).
- Используйте `user_profile_details` для исключения конфиденциальных данных и `default_ttl_seconds` (задайте при создании)
  автоматический срок хранения.
- Память можно отравить с помощью внедрения промптов. Используйте Content Safety и проверяйте систему на состязательных примерах.
- Ограничения: 100 областей на хранилище и 10 000 воспоминаний на область. Не поддерживается с VNet.

## 3. Навыки

В этой папке находятся две версии навыка: `skills/dev-onboarding/v1` и `v2`. В версии 2 добавлен
обязательный этап обучения безопасности. В каждой папке есть файл `SKILL.md` с `name` и `description` передней
частью (оба значения должны быть без кавычек; имя состоит из строчных букв, цифр и дефисов, не более 64 символов).

### С помощью azd

Группа команд называется `azd ai skill` (в единственном числе). Значение в передней части `name` должно совпадать с именем навыка,
поэтому используйте копию папки, чьё значение `name` совпадает с именем создаваемого навыка.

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

`update` не изменяет существующую версию, а создаёт следующую. `--set-default-version` переключает
версию по умолчанию для отката.

### С помощью SDK

`manage_skill.py` использует `project.beta.skills`. Он архивирует папку в ZIP (с `SKILL.md` в корне архива
и)проверяет имя и загружает архив.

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

Загрузка версии также сделала её версией по умолчанию, поэтому выполните `default` для отката.

### Подключение к агенту и проверка

Для подключения требуется регион и проект, поддерживающие Microsoft Copilot harness (предварительная версия). Закрепите
версию, чтобы агент не переключился вместе с изменением версии по умолчанию:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Ответ следовал контрольному списку навыка, включая этап обеспечения безопасности из версии 2. Агенты Harness
доступны только через собственную конечную точку агента, и для каждого вызова им нужна беседа; это
`ask` обрабатывается.

## 4. Очистка

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Удалите агент навыка с помощью API агентов (`force`), затем удалите развёртывание модели эмбеддингов:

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
| Во втором сеансе Алиса не вспоминает сведения | Извлечение выполняется асинхронно. Подождите дольше, чем `MEMORY_UPDATE_DELAY`, или увеличьте `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` сбой с ошибкой аутентификации | azd использует собственный вход: выполните `azd auth login`. В сценарии SDK используется `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Используйте `get_openai_client(agent_name=...)` в качестве `manage_skill.py ask` выполняет. |
| `conversation parameter is required` | Сначала создайте беседу и передайте её идентификатор. |
| Не удалось загрузить навык | Без кавычек `name` и `description`, имя должно совпадать с именем навыка, не более 512 файлов. |

## Что проверено

**Проверено в рабочей среде (10 декабря 2026 г., временный проект, регион North Central US):** создание развёртывания модели эмбеддингов,
хранилища памяти и агента; вызов воспоминаний из разных бесед для одного пользователя и изоляция данных другого пользователя;
`search_memories`, `delete_scope`, удаление хранилища и агента; создание навыка через SDK, вторая версия, список
версий, переключение версии по умолчанию, подключение к агенту Copilot harness, одна `ask`и удаление развёртывания модели эмбеддингов
.

**Не проверено в рабочей среде:** команды `azd ai skill` команд (сбой аутентификации azd в тестовой
среде, поэтому проверено только офлайн по справке CLI), `azd ai skill download`, а также
подключение навыка к набору инструментов.

**Офлайн-проверка:** `tests/test_memory_and_skills.py` проверяет переднюю часть навыка и версии, команды README
и вспомогательные функции примера без подключения к сети.

## Источники

- [Память в Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Создание и использование памяти](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Навыки](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Использование инструментов и навыков с Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [График вывода моделей из эксплуатации](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Формат Agent Skills](https://agentskills.io)

## Дальнейшие действия

Вернитесь к [уроку 5](../lesson-5-hosted-agents-production/README.md) о хранении бесед или перейдите
к [уроку 6](../lesson-6-toolbox/README.md) об управлении инструментами и подключении навыков к набору инструментов.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->