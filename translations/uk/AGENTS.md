# AGENTS.md

Настанови для агентів кодування зі штучним інтелектом (і людей-дописувачів) які працюють у цьому репозиторії. Якщо ви
автоматизований агент, що вносить зміни, спершу прочитайте цей файл і дотримуйтеся його вказівок.

## Про цей репозиторій

**Створення агентів ШІ: від нуля до готового продукту** — навчальний курс Microsoft. Він навчає розробників
проєктувати, створювати, оцінювати, розгортати й обслуговувати агентів ШІ на платформі **Microsoft Foundry** за допомогою
**Microsoft Agent Framework (MAF)**. Матеріал організовано як послідовність уроків, кожен із яких містить
`README.md` і готові до запуску приклади Python.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Документація в корені: `README.md` (почніть звідси), `MIGRATION-GUIDE.md` (деталі міграції SDK), `CHANGELOG.md`.

## Основні правила

1. **Ніколи не додавайте до комітів секрети.** Відстежуються лише `*.env.example` файли; справжні `.env` файли
   ігноруються Git. Не вказуйте в прикладах чи документації кінцеві точки, ключі, токени або рядки підключення.
2. **Не змінюйте `translations/` або `translated_images/`.** Вони генеруються автоматично за допомогою
   GitHub Action для перекладу. Ніколи не редагуйте їх вручну; вносьте зміни у вихідні файли лише в папках уроків верхнього рівня
   лише.
3. **Не використовуйте застарілі моделі.** Використовуйте **`gpt-5.1`** для чату/для оцінювання, а **`gpt-5-codex`** для програмування.
   Не **додавайте** модель `gpt-4o`, `gpt-4.1`, а також будь-яку застарілу модель; не використовуйте *GitHub Models*
   (припиняє роботу 30 липня 2026 року) — усі моделі надаються через Microsoft Foundry.
4. **Використовуйте актуальний інтерфейс SDK.** Приклади розраховані на `agent-framework` (версію, зафіксовану у `requirements.txt`)
   з `FoundryChatClient` та **Responses API**. Не повертайтеся до старих
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` підходів.
5. **Використовуйте актуальну термінологію**: *Microsoft Foundry* (не «Azure AI Foundry»), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Налаштування

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Вимоги: **Python 3.12+**, та **Azure CLI**, і доступ до **проєкту Microsoft Foundry** із
розгорнутою моделлю серії GPT-5. У README кожного уроку наведено власні передумови та змінні середовища,
які йому потрібні (див. у матеріалах відповідного уроку `.env.example` якщо є).

## Запуск прикладів

Більшість прикладів уроку 2 запускають локальний **DevUI** на окремому порту (наприклад, 8090–8096); сервер A2A
в уроці 7 слухає порт 9000. Точну команду дивіться в рядку документації docstring/README
і порт. Оскільки приклади звертаються до робочих кінцевих точок Foundry, їм потрібен дійсний `.env` та `az login`.

## Перевірка змін

Набору модульних тестів немає; перевірка складається зі статичного аналізу й тестування в робочому середовищі:

- **Статична перевірка (має пройти до створення коміту):** скомпілюйте байт-код кожного прикладу.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  У Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Посилання в Markdown:** Завдання CI `static` запускає `markdown-link-check`
  (з конфігурацією: `.github/workflows/markdown-link-check-config.json`). Переконайтеся, що всі нові зовнішні посилання
  відкриваються з кодом відповіді (HTTP 200).
- **Димовий тест:** `.github/workflows/smoke-test-hosted-agent.yml` запускає дію AI Smoke Test
  для розгорнутого розміщеного агента (`workflow_dispatch`, OIDC). Для запуску агентів у робочому середовищі потрібен доступ до Azure.

Завдання CI (`static` автоматично) виявляє `.py` файли, тож нові приклади охоплюються без редагування
робочого процесу. Не додавайте до комітів код, який не проходить перевірки `py_compile`.

## Правила створення комітів

- Створюйте невеликі тематичні коміти з чіткими наказовими повідомленнями.
- Додавайте трейлер співавтора до комітів, створених за допомогою агента:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
Не додавайте до комітів згенеровані кеші, віртуальні середовища чи `.env` файли (усі вони ігноруються Git).

## Де вносити конкретні зміни

| Зміна | Розташування |
|--------|----------|
| Матеріали курсу / текст уроку | `lesson-*/README.md` (лише вихідний текст — ніколи не `translations/`) |
| Виконуваний код | `lesson-*/**.py`, `setup_vector_store.py` |
| Залежності | `requirements.txt` (фіксуйте версії) |
| Документація змінних середовища | `.env.example`, на рівні уроку `.env.example` |
| CI / статична перевірка | `.github/workflows/` |
| Навички курсу для помічників ШІ | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->