# AGENTS.md

Вказівки для агентів ШІ, які пишуть код (і людей, які роблять внесок) які працюють у цьому репозиторії. Якщо ви
автоматизований агент, який вносить тут зміни, спершу прочитайте цей файл і дотримуйтеся його вказівок.

## Про цей репозиторій

**Building AI Agents from Zero to Production** — це навчальний курс Microsoft. Він навчає розробників
проєктувати, створювати, оцінювати, розгортати й експлуатувати агентів ШІ на **Microsoft Foundry** за допомогою
**Microsoft Agent Framework (MAF)**. Матеріали організовано як послідовність уроків, кожен із яких містить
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

Документація в корені репозиторію: `README.md` (почніть звідси), `MIGRATION-GUIDE.md` (докладніше про міграцію SDK), `CHANGELOG.md`.

## Основні правила

1. **Ніколи не додавайте секрети до комітів.** Відстежуються лише `*.env.example` файли; справжні `.env` файли
   ігноруються Git. Не вказуйте кінцеві точки, ключі, токени чи рядки підключення безпосередньо в прикладах або документації.
2. **Не змінюйте `translations/` або `translated_images/`.** Вони генеруються автоматично за допомогою
   GitHub Action перекладу. Ніколи не редагуйте їх вручну; змінюйте лише вихідні
   файли уроків у кореневому каталозі.
3. **Не використовуйте застарілі моделі.** Використовуйте **`gpt-5.1`** для чату/для оцінювання та **`gpt-5-codex`** для написання коду.
   Не **впроваджуйте** моделі `gpt-4o`, `gpt-4.1`, а також будь-які моделі, термін використання яких завершився; не використовуйте й *GitHub Models*
   (термін використання яких завершився 30 липня 2026 року) — усі моделі надаються через Microsoft Foundry. Термін використання моделей завершується згідно з
   [опублікованим графіком Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   станом на 10 грудня 2026 року, `gpt-5-codex` термін використання якої завершується 17 березня 2027 року, а `gpt-5.1` — 13 липня 2027 року. Щотижневий
   `check_model_lifecycle.py` запуск попереджає за 180 днів і завершується помилкою за 60 днів до завершення терміну. Коли це станеться, розгорніть
   заміну, змініть значення за замовчуванням, `.env.example` файли `azure.yaml` та документацію разом, а перед злиттям знову виконайте
   перевірки уроків у робочому середовищі.
4. **Використовуйте актуальні можливості SDK.** У прикладах використовуються пакети компонентів Agent Framework, версії яких зафіксовано у `requirements.txt`
   з `FoundryChatClient` та **Responses API**. Не повертайтеся до старих
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` шаблонів.
5. **Використовуйте актуальну термінологію**: *Microsoft Foundry* (а не «Azure AI Foundry»), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *розміщений агент у власному кластері AKS (BYO AKS, попередня версія)*.

## Налаштування

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Вимоги: **Python 3.12+**, інтерфейс **Azure CLI**, і доступ до проєкту **Microsoft Foundry** з розгорнутою моделлю
із серії GPT-5. У README кожного уроку наведено його вимоги та змінні середовища
які йому потрібні (див. README уроку `.env.example` якщо є).

## Запуск прикладів

Більшість прикладів уроку 2 запускають локальний **DevUI** на окремому порту (наприклад, 8090–8096);
сервер A2A з уроку 7 прослуховує порт 9000. Точну команду дивіться в рядку документації прикладу/та в README
і порту. Оскільки приклади звертаються до активних кінцевих точок Foundry, їм потрібен дійсний `.env` і `az login`.

## Перевірка змін

Скористайтеся [командами перевірки з README](./README.md#validate-the-samples).
Запускайте кожен набір контрактних тестів Python у середовищі, призначеному для його `requirements.txt`.

- **Статичні перевірки (мають пройти до коміту):** скомпілюйте байт-код усіх прикладів.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  У Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Посилання Markdown:** CI перевіряє всі вихідні файли Markdown за допомогою lychee. Перевіряйте локальні якорі офлайн
  а публічні посилання — за допомогою `.github/lychee.toml`.
- **Контрактні тести офлайн:** `tests/test_repository_contracts.py` зупиняють збірку, якщо azd
  `azure.yaml` вказує на відсутній проєкт, точку входу чи Dockerfile, читає змінну, не задокументовану в README або
  `.env.example` документації, або якщо набір тестів відсутній у матриці CI. Також вони сканують вихідні файли на наявність
  застарілих моделей, старих клієнтів, кінцевих точок GitHub Models, а також активних ідентифікаторів чи секретів. У повідомленнях
  вказано файл і правило, але не значення, яке збіглося.
- **Визначення azd і задокументовані команди:** Завдання `manifests` CI встановлює розширення azd, перелічені
  у `.github/azd-extensions.txt`, запускає `azd ai agent doctor --local-only` для кожного `azure.yaml` виявленого ним
  і запускає `python .github/scripts/check_azd_docs.py`, який перевіряє приклади Markdown і
  GitHub Actions `run:` блокує `azd` команди, підкоманди та прапорці, яких немає в установленому
  CLI. У запитах на злиття використовуються зафіксовані версії azd і
  розширень; щотижневий розклад також запускає найновіший випуск (`azd ext install
  microsoft.foundry`), тож зміни в upstream виявляються до того, як їх побачать учасники курсу. Додайте
  `docs-check: skip` на рядок перед блоком коду, щоб виключити навмисний приклад застарілої команди з перевірки.
  Для локальної роботи встановіть ті самі розширення, а потім запустіть скрипт із кореневого каталогу репозиторію.
- **Життєвий цикл моделей:** за щотижневим розкладом і під час ручних запусків (а не під час запитів на злиття, оскільки він читає
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` знаходить усі назви моделей, використані у вихідних файлах, і порівнює їх із графіком завершення терміну використання на Learn. Він попереджає за 180 днів до завершення терміну й завершується помилкою за
  60 днів до цього або після завершення терміну використання моделі. Заборонені в курсі моделі ігноруються.
  Заборонені в курсі моделі ігноруються.
- **Димовий тест:** `.github/workflows/smoke-test-hosted-agent.yml` може запускати наявне розміщене
  розгортання стандартного запиту чи керованого тестового стенда (`workflow_dispatch` на `main`, OIDC).
  Для перевірок запитів на злиття облікові дані Azure та розгортання не потрібні. Урок про розміщення в AKS
  ((урок 8)) перевіряється лише офлайн: модульними тестами та `azd ai agent doctor --local-only`.

CI автоматично знаходить `.py` файли й `azure.yaml` визначення, тому нові приклади перевіряються без змін у
робочому процесі. Для нового набору тестів (достатньо папки `tests/` поруч із `requirements.txt`) потрібен один запис у матриці; контрактний тест завершується помилкою, доки його не додано. Не додавайте коміт із кодом, який не проходить
`python-samples` перевірку.
`py_compile`.

## Правила комітів

- Робіть невеликі коміти зі зрозумілими повідомленнями, сформульованими як наказ.
- Додавайте до комітів за участю агента рядок співавторства:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Не додавайте до комітів згенеровані кеші, віртуальні середовища чи `.env` файли (усі вони ігноруються Git).

## Де вносити конкретні зміни

| Зміна | Розташування |
|--------|----------|
| Опис курсу / текст уроку | `lesson-*/README.md` (лише вихідні файли — ніколи не змінюйте `translations/`) |
| Виконуваний код | `lesson-*/**.py`, `setup_vector_store.py` |
| Залежності | `requirements.txt` файли (зафіксуйте версії). Dependabot створює згруповані щотижневі оновлення; зливайте їх лише після успішного проходження робочого процесу перевірки курсу |
| Документація змінних середовища | `.env.example`, README уроку `.env.example` |
| CI / статичні перевірки | `.github/workflows/` |
| Навички курсу для ШІ-асистентів | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Відмова від відповідальності**:
Цей документ було перекладено за допомогою сервісу штучного інтелекту для перекладу [Co-op Translator](https://github.com/Azure/co-op-translator). Хоча ми прагнемо до точності, будь ласка, майте на увазі, що автоматичні переклади можуть містити помилки або неточності. Оригінальний документ рідною мовою слід вважати авторитетним джерелом. Для критично важливої інформації рекомендується професійний людський переклад. Ми не несемо відповідальності за будь-які непорозуміння або неправильні тлумачення, що виникли внаслідок використання цього перекладу.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->