# AGENTS.md

Посібник для агентів кодування зі штучним інтелектом (і людей, які долучаються) до роботи в цьому репозиторії. Якщо ви
автоматизований агент, що вносить тут зміни, спочатку прочитайте цей файл і дотримуйтеся його вказівок.

## Про цей репозиторій

**Створення агентів ШІ: від нуля до виробничого середовища** — це навчальний курс Microsoft. Він навчає розробників
проєктувати, створювати, оцінювати, розгортати й експлуатувати агентів ШІ на **Microsoft Foundry** за допомогою
**Microsoft Agent Framework (MAF)**. Матеріали організовано у вигляді послідовності уроків, кожен з яких містить
`README.md` і готові до запуску приклади Python.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Документація в корені: `README.md` (почніть звідси), `MIGRATION-GUIDE.md` (докладніше про міграцію SDK), `CHANGELOG.md`.

## Основні правила

1. **Ніколи не додавайте до комітів секрети.** Лише `*.env.example` файли відстежуються; справжні `.env` файли
   ігноруються Git. Не вказуйте кінцеві точки, ключі, токени чи рядки підключення безпосередньо в прикладах або документації.
2. **Не змінюйте `translations/` або `translated_images/`.** Вони генеруються автоматично
   дією GitHub Actions для перекладу. Ніколи не редагуйте їх вручну; змінюйте вихідні файли лише в каталогах уроків верхнього рівня
   файли.
3. **Не використовуйте застарілі моделі.** Використовуйте **`gpt-5.1`** для чату/оцінювання та **`gpt-5-codex`** для кодування.
   Не **слід** додавати `gpt-4o`, `gpt-4.1`, а також будь-яку зняту з підтримки модель; не використовуйте *GitHub Models*
   (знято з підтримки 30 липня 2026 року) — усі моделі надаються через Microsoft Foundry. Моделі знімають з підтримки за
   [опублікованим графіком Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   станом на 10 грудня 2026 року, `gpt-5-codex` буде знято з підтримки 17 березня 2027 року, а `gpt-5.1` — 13 липня 2027 року. Щотижневий
   `check_model_lifecycle.py` запуск попереджає за 180 днів і завершується помилкою за 60 днів до зняття з підтримки. Коли це станеться, розгорніть
   заміну, змініть значення за замовчуванням, `.env.example` файли `azure.yaml` і документацію разом, а потім повторно виконайте
   перевірки уроків у реальному середовищі перед злиттям.
4. **Використовуйте актуальний інтерфейс SDK.** Приклади розраховані на пакети компонентів Agent Framework, версії яких зафіксовано в `requirements.txt`
   з `FoundryChatClient` і **Responses API**. Не повертайтеся до старих
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` шаблонів.
5. **Використовуйте актуальну термінологію**: *Microsoft Foundry* (а не «Azure AI Foundry»), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *розміщений агент у власному кластері AKS (власний AKS, попередня версія)*.

## Налаштування

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Вимоги: **Python 3.12+**, інтерфейс **Azure CLI**, і доступ до проєкту **Microsoft Foundry** проєкту
із розгорнутою моделлю серії GPT-5. У README кожного уроку наведено власні попередні вимоги та змінні середовища
які йому потрібні (див. на рівні уроку `.env.example` якщо є).

## Запуск прикладів

Більшість прикладів уроку 2 запускають локальний **DevUI** на виділеному порту (наприклад, 8090–8096); сервер A2A
в уроці 7 прослуховує порт 9000. Перевірте рядок документації кожного прикладу/у README, щоб дізнатися точну команду
та порт. Оскільки приклади звертаються до активних кінцевих точок Foundry, їм потрібен дійсний `.env` і `az login`.

## Перевірка змін

Використовуйте [команди перевірки з README](./README.md#validate-the-samples).
Запускайте набір контрактних тестів Python для кожного середовища, у якому він призначений працювати `requirements.txt`.

- **Статична перевірка (має пройти перед комітом):** скомпілюйте байт-код усіх прикладів.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  У Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Посилання в Markdown:** CI перевіряє всі вихідні файли Markdown за допомогою lychee. Перевіряйте локальні якорі в автономному режимі
  а публічні посилання — за допомогою `.github/lychee.toml`.
- **Автономні контрактні тести:** `tests/test_repository_contracts.py` завершує збірку помилкою, якщо azd
  `azure.yaml` посилається на відсутній проєкт, точку входу або Dockerfile, читає змінну, не задокументовану в README чи
  `.env.example` файлах, або якщо набір тестів відсутній у матриці CI. Також сканує вихідні файли на наявність
  знятих з підтримки моделей, застарілих клієнтів, кінцевих точок GitHub Models і активних ідентифікаторів чи секретів. У повідомленнях
  зазначаються файл і правило, але не значення, яке збіглося.
- **Визначення azd і задокументовані команди:** Завдання `manifests` CI встановлює розширення azd, перелічені
  у `.github/azd-extensions.txt`, запускає `azd ai agent doctor --local-only` для кожного знайденого `azure.yaml` ним
  і запускає `python .github/scripts/check_azd_docs.py`, який перевіряє приклади Markdown і
  блоки GitHub Actions `run:` на наявність `azd` команд, підкоманд і прапорців, відсутніх у встановленому
  CLI. Для запитів на злиття використовуються зафіксовані версії azd і
  розширень; щотижневий розклад також запускає найновіший випуск (`azd ext install
  microsoft.foundry`), тож зміни з боку upstream з’являються там, перш ніж дійдуть до тих, хто навчається. Додайте
  `docs-check: skip` у рядок перед блоком коду, щоб не перевіряти навмисно наведений приклад застарілої команди.
  Локально встановіть ті самі розширення, а потім запустіть скрипт із кореня репозиторію.
- **Життєвий цикл моделей:** за щотижневим розкладом і під час ручних запусків (не для запитів на злиття, оскільки він зчитує дані з
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` знаходить усі назви моделей, використані у вихідних
  файлах, і порівнює їх із графіком зняття з підтримки Learn. Він попереджає за 180 днів до зняття моделі з підтримки та завершується помилкою за
  60 днів до цього або після зняття моделі з підтримки. Моделі, заборонені курсом, ігноруються.
- **Димове тестування:** `.github/workflows/smoke-test-hosted-agent.yml` може викликати наявне розміщене середовище,
  типовий запит або розгортання керованого тестового середовища (`workflow_dispatch` на `main`, OIDC).
  Для перевірок запитів на злиття не потрібні облікові дані Azure чи розгортання. Урок із розміщенням на AKS
  (Урок 8) охоплено лише автономними перевірками: модульними тестами та `azd ai agent doctor --local-only`.

CI автоматично знаходить `.py` файли та `azure.yaml` визначення, тож нові приклади перевіряються без редагування
робочого процесу. Для нового набору тестів (у `tests/` папці поруч із `requirements.txt`) потрібен один запис у
`python-samples` матриці; контрактний тест завершується помилкою, доки цей запис не додано. Не додавайте до коміту код, який не проходить
`py_compile`.

## Правила комітів

- Робіть невеликі цілеспрямовані коміти з чіткими повідомленнями у наказовій формі.
- Додавайте до комітів за сприяння агента рядок зі співавтором:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Не додавайте до комітів згенеровані кеші, віртуальні середовища чи `.env` файли (усі вони ігноруються Git).

## Де вносити конкретні зміни

| Що змінювати | Розташування |
|--------|----------|
| Опис курсу / текст уроків | `lesson-*/README.md` (лише вихідні файли — ніколи не `translations/`) |
| Виконуваний код | `lesson-*/**.py`, `setup_vector_store.py` |
| Залежності | `requirements.txt` файли (зафіксуйте версії залежностей). Dependabot щотижня відкриває згруповані запити на оновлення; зливайте їх, лише якщо робочий процес перевірки курсу проходить успішно |
| Документація змінних середовища | `.env.example`, на рівні уроку `.env.example` |
| CI / статична перевірка | `.github/workflows/` |
| Навички курсу для помічників ШІ | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->