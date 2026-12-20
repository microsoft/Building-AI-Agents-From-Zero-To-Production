# Розробка агентів. Урок 2

На уроці 1 ви зіставили запитання під час адаптації працівників із інструментами. Тут ви налаштуєте свого першого локального агента, перевірите відповідь за довідником працівників і побачите, як координатор передає запит спеціалізованому агенту.

## Інструменти та інструкції з налаштування

### Microsoft Foundry

Приклади запускаються у вашому процесі Python і використовують [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) для виконання моделей і розміщених інструментів. Відкриття DevUI не розгортає агента. Надсилання повідомлень і зберігання файлів може призвести до стягнення плати.

### Моделі OpenAI

У прикладах коду агентів цього курсу налаштовано використання моделей OpenAI через [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Дотримуйтеся інструкцій [Налаштуйте ресурси Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) щоб розгорнути `gpt-5.1` для чату. Для запитів на написання коду також розгорніть `gpt-5-codex` у тому самому проєкті. Запишіть **назви розгортань**, які не обов’язково збігаються з назвами моделей.

### Microsoft Agent Framework

Як згадувалося раніше, ми використовуватимемо [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) для створення та оркестрації наших агентів ШІ.

У корені репозиторію створіть віртуальне середовище з **Python 3.12 або новішою версією** та активуйте його. Потім установіть зафіксовані версії пакетів курсу:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Автентифікація в Azure

Агенти автентифікуються в Microsoft Foundry за допомогою облікових даних Azure CLI
(`AzureCliCredential`), тому перед запуском будь-якого прикладу потрібно ввійти:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Переконайтеся, що вашому обліковому запису призначено роль **Foundry User** у проєкті Foundry, щоб він міг створювати
і тестувати агентів. Раніше ця роль називалася **Azure AI User**; її ідентифікатор і основні
дозволи не змінилися. Докладніше дивіться в розділі [Керування доступом на основі ролей у Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
якщо під час поступового перейменування на порталі ще відображається стара назва.

### Налаштування змінних .env

Щоб запускати приклади коду з цього курсу, потрібно створити `.env` файл у кореневому каталозі цього проєкту. 

Для зручності можна скопіювати наданий `.env.example` файл:

```bash
cp .env.example .env
``` 

Заповніть ці параметри розгортання:

| Змінна | Що це таке | Де знайти |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Кінцева точка проєкту **Foundry** що закінчується на `/api/projects/<project>` | Портал Foundry → ваш проєкт → **Огляд** → *Кінцеві точки* |
| `FOUNDRY_MODEL` | Назва розгортання моделі, на якій працюють агенти (наприклад `gpt-5.1`) | Портал Foundry → **Моделі й кінцеві точки** |
| `FOUNDRY_CODING_MODEL` | Розгортання, що використовується для написання коду (за замовчуванням `gpt-5-codex`) | Той самий проєкт → **Моделі й кінцеві точки** |

### Створення векторного сховища працівників

Агент для роботи з працівниками, робочий процес передачі керування та урок 3 використовують довідник працівників, що зберігається у
Microsoft Foundry **векторному сховищі**. Створіть його один раз і скопіюйте надрукований ідентифікатор у свій `.env`
як `VECTOR_STORE_ID` (запустіть із кореня репозиторію, щоб він підхопив ваш `.env`):

```bash
python setup_vector_store.py
```

Обидва способи налаштування завантажують той самий [`data/employees.md`](../data/employees.md) у нове сховище; скористайтеся лише одним із них. Якщо ви використовуєте власний обліковий запис сховища, перевірте [дозволи пошуку файлів](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), зокрема **Storage Blob Data Contributor** для передавання файлів.

### Запуск прикладу

Кожен агент запускає власний локальний DevUI. Наприклад:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Відкрийте `http://localhost:8090`. Якщо DevUI запитає токен пред’явника, вставте **токен локального DevUI** з термінала, а не свої облікові дані Azure чи GitHub. Запитайте: «Хто керує командою з розробки ШІ?» — і перевірте відповідь за [`data/employees.md`](../data/employees.md). Зупиніть сервер клавішами Ctrl+C. Повторно використайте векторне сховище для уроку 3; після завершення курсу видаліть його та завантажений файл із проєкту.

## Агенти цього уроку

Кожен приклад — це автономний агент, створений за допомогою Microsoft Agent Framework. Разом вони
реалізують сценарії, які ви спроєктували на [уроці 1](../lesson-1-agent-design/README.md):

| Приклад | Сценарій з уроку 1 | Використаний інструмент | Порт |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Сценарій 1 — пошук працівників | Розміщений у Foundry **пошук файлів** у векторному сховищі | 8090 |
| `task-recommendation-agent.py` | Сценарій 2 — рекомендація завдань | **GitHub MCP** сервер (розміщений інструмент MCP) | 8095 |
| `azure-learning-agent.py` | Сценарій 3 — помічник із коду (дослідження) | **Microsoft Learn MCP** сервер (розміщений інструмент MCP) | 8092 |
| `coding-agent.py` | Сценарій 3 — помічник із коду (написання коду) | Безпосередньо модель для написання коду; без інструмента Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Допоміжний агент | Learn MCP + міркування | 8091 |
| `agent-orchestration.py` | Спрямовує запитання про людей, навчання та написання коду (не викликає GitHub) | Багатоагентна **передача керування** оркестрація | 8094 |

Щоб випробувати передачу керування, запустіть `python lesson-2-agent-development/agent-orchestration.py` і відкрийте порт 8094. Запитайте: «Покажи приклад на Python функції Azure, що запускається HTTP-запитом». Переконайтеся, що після початкового сортування запиту його передано навчальному агенту для пошуку документації, а потім агенту з написання коду для створення фрагмента коду. Перегляньте згенерований код, перш ніж запускати його самостійно.

> **Примітка щодо агента рекомендацій завдань.** `task-recommendation-agent.py` потрібен
> `GITHUB_PERSONAL_ACCESS_TOKEN` у вашому `.env` (створіть його на сторінці
> <https://github.com/settings/personal-access-tokens/new>). Він читає нещодавні
> коміти GitHub і відкриті проблеми у вказаному вами репозиторії. Використовуйте короткочасний токен із точними дозволами лише на читання
> для **вмісту** і **проблем** лише в потрібних репозиторіях.
> Агент передає токен із Foundry до GitHub. Не вставляйте його в DevUI.

Щоб порівняти цих агентів, які виконуються в тому самому процесі, з версійованим ресурсом у Foundry, перейдіть до прикладів [агента зі збереженим запитом і оболонки Microsoft Copilot](./saved-agents/README.md). Щоб користувач міг спілкуватися з агентом голосом, а не вводити текст, дивіться [урок 11: голосові агенти](../lesson-11-voice-agents/README.md).

## Ресурси

- [Огляд Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенти на основі запитів у Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Використання оболонки Microsoft Copilot з агентами на основі запитів (попередня версія)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Оголошення про оболонку Microsoft Copilot і стійкість розміщених агентів](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенти на основі оболонки Microsoft Copilot у Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Порівняння декларативних агентів і агентів на власному рушії для Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Інтеграція Microsoft Agent Framework із Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Керування доступом на основі ролей у Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->