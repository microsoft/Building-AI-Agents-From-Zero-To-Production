# Урок 2 Розробка агента

На уроці 1 ви зіставили запитання для адаптації нових працівників із інструментами. Тут ви налаштуєте свого першого локального агента, перевірите відповідь за довідником працівників і побачите, як координатор передає запит спеціалісту.

## Інструменти та інструкції з налаштування

### Microsoft Foundry

Зразки виконуються у вашому процесі Python і використовують [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) для інференсу моделей і хостованих інструментів. Відкриття їхнього DevUI не розгортає агента. Надсилання повідомлень і зберігання файлів може спричинити витрати.

### Моделі OpenAI

Зразки коду агента в цьому курсі налаштовано для використання моделей OpenAI через [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Дотримуйтеся вказівок у розділі [Налаштування ресурсів Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) щоб розгорнути `gpt-5.1` для чату. Для запитів на написання коду також розгорніть `gpt-5-codex` у тому самому проєкті. Запишіть **назви розгортань**, які не обов’язково мають збігатися з назвами моделей.

### Microsoft Agent Framework

Як згадувалося раніше, ми будемо використовувати [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) для створення й оркестрації наших AI агентів.

У корені репозиторію створіть віртуальне середовище за допомогою **Python 3.12 або новішої версії** і активуйте його. Потім установіть пакети курсу із зафіксованими версіями:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Аутентифікація в Azure

Агенти аутентифікуються у Microsoft Foundry, використовуючи ваші облікові дані Azure CLI
(`AzureCliCredential`), тому необхідно увійти в систему перед запуском будь-якого прикладу:

```bash
az login
# Якщо у вас є більше ніж одна підписка, виберіть ту, що містить ваш проект Foundry:
az account set --subscription "<your-subscription-id>"
```

Переконайтеся, що ваш обліковий запис має роль **Foundry User** у проєкті Foundry, щоб він міг створювати
та тестувати агентів. Раніше ця роль називалася **Azure AI User**; її ідентифікатор ролі та основні
дозволи не змінилися. Див. [керування доступом на основі ролей Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
якщо під час поетапного перейменування на порталі все ще відображається стара назва.

### Налаштування змінних .env

Щоб запускати приклади коду цього курсу, потрібно створити файл `.env` у корені цього проєкту.

Щоб спростити завдання, ви можете скопіювати наданий файл `.env.example`:

```bash
cp .env.example .env
``` 

Заповніть такі параметри розгортання:

| Змінна | Що це таке | Де це знайти |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Ендпойнт вашого Foundry **проєкту** , що закінчується на `/api/projects/<project>` | Портал Foundry → ваш проєкт → **Огляд** → *Кінцеві точки* |
| `FOUNDRY_MODEL` | Назва розгортання моделі, на якому працюють ваші агенти (наприклад `gpt-5.1`) | Портал Foundry → **Моделі + кінцеві точки** |
| `FOUNDRY_CODING_MODEL` | Розгортання, яке використовується для написання коду (за замовчуванням — `gpt-5-codex`) | Той самий проєкт → **Моделі + кінцеві точки** |

### Створення векторного сховища працівників

Агент для роботи зі співробітниками, процес передавання та урок 3 шукають каталог співробітників, що зберігається у
Microsoft Foundry **векторному сховищі**. Створіть його один раз і скопіюйте виведений ідентифікатор у ваш `.env`
як `VECTOR_STORE_ID` (запустіть із кореневого каталогу репозиторію, щоб він використовував ваш `.env`):

```bash
python setup_vector_store.py
```

Обидві точки входу налаштування завантажують той самий [`data/employees.md`](../data/employees.md) у нове сховище; запустіть лише одну. Якщо ви використовуєте власний обліковий запис сховища, перевірте [дозволи на пошук файлів](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), зокрема **Storage Blob Data Contributor** для завантаження.

### Запуск прикладу

Кожен агент запускає власний локальний DevUI. Наприклад:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Відкрийте `http://localhost:8090`. Якщо DevUI запитає токен типу Bearer, вставте **локальний токен DevUI** із термінала, а не облікові дані Azure чи GitHub. Спробуйте «Хто керує командою AI Engineering?» і звірте відповідь із [`data/employees.md`](../data/employees.md). Зупиніть сервер, натиснувши Ctrl+C. Повторно використайте векторне сховище для уроку 3; після завершення курсу видаліть його та завантажений файл із проєкту.

## Агенти в цьому уроці

Кожен приклад — це автономний агент, створений за допомогою Microsoft Agent Framework. Разом вони
реалізують сценарії, які ви розробили в [Уроці 1](../lesson-1-agent-design/README.md):

| Приклад | Сценарій уроку 1 | Використаний інструмент | Порт |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Сценарій 1 — Пошук працівників | Розміщений у Foundry **пошук файлів** на основі векторного сховища | 8090 |
| `task-recommendation-agent.py` | Сценарій 2 — Рекомендація завдань | **GitHub MCP** сервер (розміщений інструмент MCP) | 8095 |
| `azure-learning-agent.py` | Сценарій 3 — Помічник із програмування (дослідження) | **Microsoft Learn MCP** сервер (розміщений інструмент MCP) | 8092 |
| `coding-agent.py` | Сценарій 3 — Помічник із програмування (код) | Модель для програмування безпосередньо; без інструмента Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Допоміжний агент | Learn MCP + логічне міркування | 8091 |
| `agent-orchestration.py` | Маршрутизує запитання про людей, навчання та програмування (не викликає GitHub) | Багатоагентна **передача керування з** оркестрацією | 8094 |

Щоб випробувати передачу керування, запустіть `python lesson-2-agent-development/agent-orchestration.py` і відкрийте порт 8094. Попросіть: «Покажи мені приклад функції Azure на Python, що запускається HTTP-запитом». Переконайтеся, що запит передається агенту з навчання для отримання документації, а потім агенту з програмування для створення фрагмента коду. Перегляньте згенерований код, перш ніж запускати його самостійно.

> **Примітка щодо агента рекомендацій завдань.** `task-recommendation-agent.py` потрібен
> `GITHUB_PERSONAL_ACCESS_TOKEN` у вашому `.env` (створіть його тут
> <https://github.com/settings/personal-access-tokens/new>). Він читає нещодавні дані розробника про
> коміти GitHub і відкриті проблеми в указаному вами репозиторії. Використовуйте короткостроковий токен із точковими
> дозволами лише для читання до **Вмісту** і **Проблем** лише в потрібних репозиторіях.
> Агент передає токен через Foundry до GitHub. Не вставляйте його в DevUI.

Щоб порівняти цих агентів, що працюють у тому самому процесі, з версійованим ресурсом у Foundry, перейдіть до [прикладів агента зі збереженим промптом і тестового середовища Microsoft Copilot](./saved-agents/README.md). Щоб користувач міг розмовляти з агентом, а не вводити текст, див. [Урок 11: голосові агенти](../lesson-11-voice-agents/README.md).

## Ресурси

- [Огляд Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенти на основі промптів у Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Використання середовища Microsoft Copilot з агентами на основі промптів (попередня версія)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Оголошення про середовище Microsoft Copilot і стійкість розміщених агентів](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенти на основі середовища Microsoft Copilot у Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Порівняння декларативних агентів і агентів із настроюваним обробником для Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Інтеграція Microsoft Agent Framework із Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Керування доступом на основі ролей у Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->