# Урок 14: Довготривала пам’ять і повторно використовувані навички для агентів Foundry (попередня версія)

> **Стан: попередня версія. Перевірено в Learn 10 грудня 2026 року.** Сховища пам’яті, інструмент пошуку пам’яті, Foundry
> навички та середовище Microsoft Copilot — це функції попередньої версії. Назви, обмеження й регіони можуть
> змінитися. Див. [Додаткові умови використання попередніх версій Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Чого ви навчитеся

- Як **сховище пам’яті** зберігає відомості про користувача між розмовами та чим це відрізняється від
  зберігання розмов з [уроку 5](../lesson-5-hosted-agents-production/README.md).
- Як визначати область пам’яті для кожного користувача, підключати її до агента за допомогою інструмента пошуку пам’яті та видаляти
  спогади користувача.
- Як створити **навичку** (версійований `SKILL.md` пакет), опублікувати версію 2 і підключити закріплену
  версію до агента.
- Чим навички відрізняються від інструментів і серверів MCP, які ви налаштовували в [уроці 6](../lesson-6-toolbox/README.md).

## Попередні вимоги

| Потрібно | Докладніше |
|------|--------|
| Проєкт Foundry | Проєкт Microsoft Foundry у регіоні, де підтримується пам’ять (і середовище Copilot для кроку підключення навички). Перевірте сторінки Learn у розділі [Джерела](#sources). |
| Роль | Користувач Foundry у проєкті |
| Модель чату | Розгортання `gpt-5.1` моделі (`FOUNDRY_MODEL`) |
| Модель вбудовування | Розгортання моделі вбудовування в тому самому проєкті (`MEMORY_EMBEDDING_MODEL`). У прикладі Learn використовується `text-embedding-3-small`. Перед вибором перевірте графік виведення моделей з експлуатації. |
| Інструменти | Python 3.12+, вхід в Azure CLI (`az login`), `azd` 1.40.2 або новішої версії з розширенням `azure.ai.skills` 1.0.1 |
| Пакети | `pip install -r requirements.txt` (використовує `azure-ai-projects` 2.11.0) |
| Вартість | Розгортання моделі вбудовування, виклики моделі та вилучення пам’яті оплачуються. Використовуйте невелику потужність і очистьте ресурси наприкінці. |

## 1. Основні поняття

### Пам’ять і журнал розмов

| | Зберігання розмов (урок 5) | Сховище пам’яті (цей урок, попередня версія) | Історія, яку ви зберігаєте самостійно |
|---|---|---|---|
| Містить | Кожен хід однієї розмови | Узагальнені відомості про користувача, зведення та засвоєні інструкції | Усе, що ви спроєктуєте |
| Тривалість зберігання | Одна розмова | Між розмовами, з ключем `scope` | Поки ви не видалите її |
| Вилучення | Немає (повторне відтворення) | Виконується автоматично моделлю чату, а потім вбудовується для пошуку | Ви пишете її |
| Потрібно | ідентифікатор розмови | Модель чату, модель вбудовування, область для кожного користувача | База даних і код отримання даних |
| Видалення | Видаліть розмову | `delete_scope` для одного користувача або видаліть сховище | Ваш код |

Використовуйте пам’ять для відомостей, які агент *засвоїв* про людину. Для підібраних матеріалів використовуйте Foundry IQ або AI Search, а для пошуку у файлах —
документи самого користувача.

### Навички, інструменти й MCP

| | Інструмент або сервер MCP ([урок 6](../lesson-6-toolbox/README.md)) | Навичка (цей урок, попередня версія) |
|---|---|---|
| Що це таке | Викликаний кінцевий вузол, який *виконує* певну дію | Папка з файлом `SKILL.md` який вказує моделі *як* щось зробити |
| Керування версіями | Версії набору інструментів | Незмінні версії навички та змінювана версія за замовчуванням |
| Виконує код | Так, на сервері | Ні, це інструкції (і додаткові довідкові файли) |

Навичку можна закріпити в агенті промпту, який використовує середовище Microsoft Copilot (попередня версія), підключити до
набору інструментів або завантажити в проєкт агента.

## 2. Пам’ять

### Створення розгортання моделі вбудовування

Для сховища пам’яті потрібне розгортання моделі вбудовування. Створіть його у своєму обліковому записі Foundry (розгортання розташовані в
обліковому записі, а не в підписці). Для цього уроку достатньо потужності 1. Якщо `Standard` недоступне
у вашому регіоні, скористайтеся `GlobalStandard`.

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

### Налаштування середовища

Скопіюйте `.env.example`, заповніть і експортуйте. Приклад для одного сеансу:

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

### Створення сховища й агента та запуск демонстрації

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` створює сховище пам’яті (`MemoryStoreDefaultDefinition` із зазначеними моделями чату та вбудовування,
з увімкненими профілем користувача й зведенням чату) та агентом промпту з `MemorySearchPreviewTool`. Область
інструмента — `{{$userId}}`, її Foundry заповнює зі `x-memory-user-id` заголовка, який ви надсилаєте з кожним викликом.

`demo` виконує три розмови:

1. Аліса каже, що вона вегетаріанка, любить каву темного обсмажування й працює з Python.
2. Сценарій чекає **один раз** (за замовчуванням — 70 с) оскільки вилучення асинхронне й виконується з затримкою
   `update_delay`.
3. У новій розмові Алісі запитують, що замовити. Агент пригадує відомості про неї.
4. У новій розмові Боба запитують те саме. Агент нічого про нього не знає.

Отриманий результат (скорочено):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Перегляд і видалення спогадів користувача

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

П’ять записів містили відомості профілю, зведення чату та два *процедурні* записи (засвоєні
інструкції). Процедурна пам’ять увімкнена за замовчуванням, тож записів буде більше, ніж введених вами фактів.

### Конфіденційність і безпека

- У сховищах пам’яті зберігаються персональні дані. Повідомте користувачам, що саме зберігається, і надайте їм спосіб видалення
  (`delete_scope` для кожного користувача; видалення сховища незворотне).
- Використовуйте `user_profile_details` для виключення конфіденційних даних і `default_ttl_seconds` (налаштуйте під час створення)
  автоматичне завершення строку зберігання.
- Пам’ять можна отруїти за допомогою ін’єкції промпту. Використовуйте Content Safety і тестуйте систему на зловмисні запити.
- Обмеження: 100 областей на сховище та 10 000 спогадів на область. VNet не підтримується.

## 3. Навички

Дві версії навички в цій папці — це `skills/dev-onboarding/v1` і `v2`. У версії 2 додано
обов’язковий етап навчання з безпеки. У кожній папці є файл `SKILL.md` із `name` і `description` передніми
метаданими (обидва значення без лапок; ім’я складається з малих літер, цифр і дефісів, не більше ніж 64 символи).

### За допомогою azd

Група команд має `azd ai skill` (форму однини). Метадані на початку файла `name` мають збігатися з назвою навички,
тому скористайтеся копією папки, чия назва `name` відповідає створюваній навичці.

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

`update` ніколи не змінює наявну версію, а створює наступну. `--set-default-version` перемикає
версію за замовчуванням для відкочування.

### За допомогою SDK

`manage_skill.py` використовує `project.beta.skills`. Він архівує папку (з `SKILL.md` у корені архіву
корені), перевіряє назву й завантажує її.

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

Завантаження версії також зробило її версією за замовчуванням, тож виконайте `default` , якщо потрібно відкотитися.

### Підключення до агента й надсилання запиту

Для підключення потрібні регіон і проєкт, які підтримують середовище Microsoft Copilot (попередня версія). Закріпіть
версію, щоб агент не переходив на іншу, коли змінюється версія за замовчуванням:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Відповідь відповідала контрольному списку навички, зокрема етапу з безпеки у версії 2. До агентів середовища можна
звертатися лише через власну кінцеву точку агента; для кожного виклику потрібна розмова, яку
`ask` обробляє.

## 4. Очищення

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Видаліть агента навички за допомогою API агентів (`force`), а потім видаліть розгортання моделі вбудовування:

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

## Усунення неполадок

| Проблема | Виправлення |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Використайте `--sku-name GlobalStandard`. |
| У другому сеансі Аліса не пригадує інформацію | Вилучення асинхронне. Зачекайте довше, ніж `MEMORY_UPDATE_DELAY`, або збільште `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` завершується помилкою автентифікації | azd використовує власний вхід: виконайте `azd auth login`. У сценарії SDK використовується `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Використайте `get_openai_client(agent_name=...)` як `manage_skill.py ask` і робить. |
| `conversation parameter is required` | Спочатку створіть розмову й передайте її ідентифікатор. |
| Завантаження навички відхилено | Без лапок `name` і `description`, назва збігається з назвою навички, не більше ніж 512 файлів. |

## Що перевірено

**Перевірено наживо (10 грудня 2026 року, тимчасовий проєкт, Північна Центральна частина США):** створення розгортання моделі вбудовування,
сховища пам’яті й агента; відтворення спогадів між розмовами для одного користувача та ізоляція для іншого;
`search_memories`, `delete_scope`, видалення сховища й агента; створення навички за допомогою SDK, друга версія, список
версій, перемикання версії за замовчуванням, підключення до агента середовища Copilot, один `ask`, а також видалення
розгортання.

**Не перевірено наживо:** команди `azd ai skill` команди (у тестовому середовищі не вдалося автентифікувати azd
тому їх перевірено лише офлайн за довідкою CLI), `azd ai skill download`, а також
підключення навички до набору інструментів.

**Офлайн:** `tests/test_memory_and_skills.py` перевіряє метадані й версії навичок, команди README
і допоміжні приклади без мережевого підключення.

## Джерела

- [Пам’ять у Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Створення та використання пам’яті](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Навички](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Використання інструментів і навичок із середовищем Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Графік виведення моделей з експлуатації](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Формат Agent Skills](https://agentskills.io)

## Наступні кроки

Поверніться до [уроку 5](../lesson-5-hosted-agents-production/README.md) щодо зберігання розмов або
перейдіть до [уроку 6](../lesson-6-toolbox/README.md) щоб налаштувати інструменти й підключити навички до набору інструментів.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->