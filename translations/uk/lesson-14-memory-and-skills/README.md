# Урок 14: Довготривала пам’ять і повторно використовувані навички для агентів Foundry (попередня версія)

> **Стан: попередня версія. Перевірено 10 грудня 2026 року.** Сховища пам’яті, інструмент пошуку в пам’яті, навички Foundry
> і Microsoft Copilot harness — це функції попередньої версії. Назви, обмеження та регіони можуть
> змінюватися. Див. [Додаткові умови використання для попередніх версій Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Чого ви навчитеся

- Як **сховище пам’яті** зберігає факти про користувача між розмовами та чим це відрізняється від
  зберігання розмов у [Уроці 5](../lesson-5-hosted-agents-production/README.md).
- Як обмежити пам’ять окремим користувачем, підключити її до агента за допомогою інструмента пошуку в пам’яті та видалити
  спогади користувача.
- Як створити **навичку** (пакет із версіями `SKILL.md` пакет), опублікувати версію 2 і підключити закріплену
  версію до агента.
- Чим навички відрізняються від інструментів і серверів MCP, якими ви керували в [Уроці 6](../lesson-6-toolbox/README.md).

## Передумови

| Потрібно | Докладно |
|------|--------|
| Проєкт Foundry | Проєкт Microsoft Foundry у регіоні з підтримкою пам’яті (і Copilot harness для підключення навички). Перевірте сторінки Learn у розділі [Джерела](#sources). |
| Роль | Foundry User у проєкті |
| Модель чату | Розгортання `gpt-5.1` моделі (`FOUNDRY_MODEL`) |
| Модель вбудовування | Розгортання моделі вбудовування в тому самому проєкті (`MEMORY_EMBEDDING_MODEL`). У прикладі Learn використовується `text-embedding-3-small`. Перш ніж вибирати модель, перевірте графік її виведення з експлуатації. |
| Інструменти | Python 3.12+, вхід до Azure CLI (`az login`), `azd` версії 1.40.2 або новішої з розширенням `azure.ai.skills` 1.0.1 |
| Пакети | `pip install -r requirements.txt` (використовує `azure-ai-projects` 2.11.0) |
| Вартість | За розгортання моделі вбудовування, виклики моделі та вилучення спогадів стягується плата. Залиште мінімальну потужність і очистьте ресурси наприкінці. |

## 1. Поняття

### Пам’ять і журнал розмов

| | Зберігання розмов (Урок 5) | Сховище пам’яті (цей урок, попередня версія) | Журнал, який ви зберігаєте самостійно |
|---|---|---|---|
| Містить | Кожен хід однієї розмови | Узагальнені факти про користувача, підсумки та засвоєні інструкції | Усе, що ви спроєктуєте |
| Тривалість зберігання | Одна розмова | Між розмовами, із прив’язкою до `scope` | Доки ви не видалите |
| Вилучення | Немає (повторне відтворення) | Автоматично виконується моделлю чату, а потім вбудовується для пошуку | Ви пишете код |
| Потрібно | Ідентифікатор розмови | Модель чату, модель вбудовування, область дії для кожного користувача | База даних і код отримання даних |
| Видалення | Видаліть розмову | `delete_scope` для одного користувача або видаліть сховище | Ваш код |

Використовуйте пам’ять для фактів, які агент *засвоїв* про людину. Використовуйте Foundry IQ або AI Search для впорядкованих
корпоративних знань, а пошук файлів — для власних документів користувача.

### Навички, інструменти та MCP

| | Інструмент або сервер MCP ([Урок 6](../lesson-6-toolbox/README.md)) | Навичка (цей урок, попередня версія) |
|---|---|---|
| Що це | Виклична кінцева точка, яка *виконує* певну дію | Папка з файлом `SKILL.md` який повідомляє моделі *як* виконати певну дію |
| Керування версіями | Версії набору інструментів | Незмінні версії навички та змінна версія за замовчуванням |
| Виконує код | Так, на сервері | Ні, це інструкції (і необов’язкові довідкові файли) |

Навичку можна закріпити в агенті на основі запиту, який використовує Microsoft Copilot harness (попередня версія), підключити до
набору інструментів або завантажити в проєкт агента.

## 2. Пам’ять

### Створення розгортання моделі вбудовування

Для сховища пам’яті потрібне розгортання моделі вбудовування. Створіть його у своєму обліковому записі Foundry (розгортання розміщуються в обліковому записі
а не в передплаті). Для цього уроку достатньо потужності 1. Якщо `Standard` недоступне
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

`setup` створює сховище пам’яті (`MemoryStoreDefaultDefinition` із моделями чату та вбудовування,
увімкненими профілем користувача й підсумком розмови) і агентом на основі запиту з `MemorySearchPreviewTool`. Інструмент використовує
область дії `{{$userId}}`, яку Foundry заповнює з `x-memory-user-id` заголовка, надісланого під час кожного виклику.

`demo` виконує три розмови:

1. Аліса каже, що вона вегетаріанка, любить каву темного обсмаження й працює з Python.
2. Скрипт чекає **один раз** (за замовчуванням 70 с) оскільки вилучення виконується асинхронно з затримкою для об’єднання запитів
   `update_delay`.
3. У новій розмові Алісу запитують, що замовити. Агент пригадує факти про неї.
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

Серед п’яти елементів були факти профілю, підсумок розмови та два *процедурні* елементи (засвоєні
інструкції). Процедурна пам’ять увімкнена за замовчуванням, тож очікуйте побачити більше, ніж введені вами факти.

### Конфіденційність і безпека

- У сховищах пам’яті зберігаються персональні дані. Повідомте користувачам, що саме зберігається, і надайте їм спосіб видалити ці дані
  (`delete_scope` для кожного користувача; видалення сховища незворотне).
- Використовуйте `user_profile_details` для виключення конфіденційних даних, а `default_ttl_seconds` (задайте під час створення)
  для автоматичного видалення після закінчення строку.
- Пам’ять може бути отруєна через ін’єкцію запитів. Використовуйте Content Safety і тестуйте захист від зловмисних атак.
- Обмеження: 100 областей дії на сховище та 10 000 спогадів на область. Не підтримується з VNet.

## 3. Навички

Дві версії навички в цій папці — це `skills/dev-onboarding/v1` і `v2`. У версії 2 додано
обов’язковий етап навчання з безпеки. У кожній папці є файл `SKILL.md` із `name` і `description` метаданими
на початку (обидва значення мають бути без лапок; ім’я складається з малих літер, цифр і дефісів, до 64 символів).

### За допомогою azd

Група команд має форму `azd ai skill` (однини). Значення у front matter `name` має збігатися з назвою навички,
тому використовуйте копію папки, у якій `name` збігається з навичкою, яку ви створюєте.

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
версію за замовчуванням для відкату.

### За допомогою SDK

`manage_skill.py` використовує `project.beta.skills`. Він архівує папку (разом із `SKILL.md` у корені архіву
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

Завантаження версії також зробило її версією за замовчуванням, тож запустіть `default` , якщо потрібно відкотити зміни.

### Підключення до агента й надсилання запиту

Для підключення потрібні регіон і проєкт із підтримкою Microsoft Copilot harness (попередня версія). Закріпіть
версію, щоб агент не переходив на іншу, коли зміниться версія за замовчуванням:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Відповідь дотримувалася контрольного списку навички, зокрема етапу безпеки з версії 2. До агентів harness
можна звертатися лише через їхню власну кінцеву точку агента, і для кожного виклику їм потрібна розмова; це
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

## Усунення несправностей

| Ознака | Виправлення |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Скористайтеся `--sku-name GlobalStandard`. |
| У другому сеансі Аліси спогади не відтворюються | Вилучення виконується асинхронно. Зачекайте довше, ніж `MEMORY_UPDATE_DELAY`, або збільште `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` завершується помилкою автентифікації | azd використовує власний вхід: виконайте `azd auth login`. У скрипті SDK використовується `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Скористайтеся `get_openai_client(agent_name=...)` як `manage_skill.py ask` робить. |
| `conversation parameter is required` | Спочатку створіть розмову й передайте її ідентифікатор. |
| Не вдалося завантажити навичку | Без лапок `name` і `description`, назва збігається з назвою навички, не більше 512 файлів. |

## Що перевірено

**Практична перевірка (10 грудня 2026 року, тимчасовий проєкт, Північний центральний регіон США):** створення розгортання моделі вбудовування,
сховища пам’яті й агента; пригадування між розмовами для одного користувача та ізоляція для іншого;
`search_memories`, `delete_scope`, видалення сховища й агента; створення навички SDK, другої версії, перегляд
версій, перемикання версії за замовчуванням, підключення до агента Copilot harness, одного `ask`, а також видалення розгортання моделі вбудовування
.

**Не перевірено наживо:** команди `azd ai skill` команди (У тестовому
середовищі не вдалося автентифікувати azd, тому команди перевірено офлайн лише за довідкою CLI), `azd ai skill download`, а також
підключення навички до набору інструментів.

**Офлайн-перевірка:** `tests/test_memory_and_skills.py` перевіряє front matter і версії навички, команди README
і допоміжні приклади без підключення до мережі.

## Джерела

- [Пам’ять у Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Створення й використання пам’яті](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Навички](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Використання інструментів і навичок із Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Графік виведення моделей з експлуатації](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Формат Agent Skills](https://agentskills.io)

## Наступні кроки

Поверніться до [Уроку 5](../lesson-5-hosted-agents-production/README.md) щоб дізнатися про зберігання розмов, або
перейдіть до [Уроку 6](../lesson-6-toolbox/README.md) щоб керувати інструментами й підключати навички до набору інструментів.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->