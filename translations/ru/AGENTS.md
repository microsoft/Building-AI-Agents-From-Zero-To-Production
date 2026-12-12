# AGENTS.md

Руководство для ИИ-агентов, пишущих код (и участников, вносящих вклад) в этот репозиторий. Если вы — автоматизированный агент, вносящий здесь изменения,
сначала прочитайте этот файл и следуйте его указаниям.

## О репозитории

**«Создание ИИ-агентов с нуля до готового продукта»** — это учебный курс Microsoft. Он учит разработчиков
проектировать, создавать, оценивать, развёртывать и эксплуатировать ИИ-агентов на **Microsoft Foundry** с помощью
**Microsoft Agent Framework (MAF)**. Материал организован как последовательность уроков, каждый из которых содержит
`README.md` и исполняемые примеры на Python.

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

Основные документы: `README.md` (начните отсюда), `MIGRATION-GUIDE.md` (подробности миграции SDK), `CHANGELOG.md`.

## Основные правила

1. **Никогда не добавляйте секреты в коммиты.** Отслеживаются только `*.env.example` файлы; настоящие `.env` файлы исключены из отслеживания Git. Не указывайте в примерах или документации жёстко заданные конечные точки, ключи, токены или строки подключения.
   Не редактируйте
2. **или `translations/` Они создаются автоматически с помощью `translated_images/`.** действия GitHub для перевода. Никогда не редактируйте их вручную; вносите изменения только в исходные файлы уроков верхнего уровня.
   файлы.
   Не используйте устаревшие модели
3. **Используйте.** для чата **`gpt-5.1`** для оценки и/для написания кода. **`gpt-5-codex`** Не добавляйте
   устаревшие **модели** и не используйте `gpt-4o`, `gpt-4.1`или любые другие снятые с эксплуатации модели. Не используйте *GitHub Models*
   (снята с эксплуатации 30 июля 2026 года) — все модели предоставляются через Microsoft Foundry. Модели снимаются с эксплуатации согласно
   [опубликованному графику Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   по состоянию на 10 декабря 2026 года, `gpt-5-codex` снимается с эксплуатации 17 марта 2027 года, а `gpt-5.1` — 13 июля 2027 года. Еженедельный
   `check_model_lifecycle.py` запуск выдаёт предупреждение за 180 дней и завершается с ошибкой за 60 дней до снятия модели с эксплуатации. В таком случае разверните
   замену, измените значения по умолчанию, `.env.example` файлы `azure.yaml` и документацию, а затем повторно выполните проверки уроков в работающей среде
   перед слиянием изменений.
4. **Используйте актуальные возможности SDK.** В примерах используются пакеты компонентов Agent Framework, зафиксированные в `requirements.txt`
   с `FoundryChatClient` и **Responses API**. Не возвращайтесь к устаревшим
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` шаблонам.
5. **Используйте актуальную терминологию**: *Microsoft Foundry* (а не «Azure AI Foundry»), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *размещённый агент в собственном кластере AKS (BYO AKS, предварительная версия)*.

## Настройка

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Требования: **Python 3.12+**, the **Azure CLI**, и доступ к проекту **Microsoft Foundry** с
развёрнутой моделью серии GPT-5. В README каждого урока указаны собственные предварительные требования и переменные среды,
которые ему нужны (см. описание на уровне урока `.env.example` если есть).

## Запуск примеров

Большинство примеров урока 2 запускают локальный **DevUI** на отдельном порту (например, 8090–8096); сервер A2A
в уроке 7 прослушивает порт 9000. Точную команду и порт смотрите в строке документации/README каждого примера. Поскольку примеры обращаются к работающим конечным точкам Foundry, им необходимы действительные
и `.env` Проверка изменений `az login`.

## Используйте

команды проверки из README. [Запустите набор контрактных тестов Python в среде для соответствующего](./README.md#validate-the-samples).
Статическая проверка `requirements.txt`.

- **должна пройти до коммита (скомпилируйте байт-код каждого примера.):** В Windows PowerShell:
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Ссылки Markdown
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **CI проверяет все исходные файлы Markdown с помощью lychee. Проверяйте локальные якоря без подключения к сети:** и публичные ссылки с помощью
  Проверки контрактов в автономном режиме `.github/lychee.toml`.
- **прерывают сборку, если azd:** `tests/test_repository_contracts.py` указывает на отсутствующий проект, точку входа или Dockerfile, считывает переменную, не описанную ни в README, ни в
  `azure.yaml` документации, или если набор тестов отсутствует в матрице CI. Кроме того, выполняется поиск
  `.env.example` снятых с эксплуатации моделей, устаревших клиентов, конечных точек GitHub Models, а также рабочих идентификаторов и секретов. Сообщения об ошибках указывают файл и правило, но никогда не содержат найденное значение.
  Сообщения
  об ошибках содержат имя файла и правило, но не совпавшее значение.
- **Определения azd и описанные команды:** Задание `manifests` CI устанавливает расширения azd, перечисленные
  в `.github/azd-extensions.txt`, запускает `azd ai agent doctor --local-only` для каждого `azure.yaml` найденного
  и выполняет `python .github/scripts/check_azd_docs.py`, который проверяет примеры Markdown и
  блокирует в GitHub Actions `run:` команды, подкоманды и флаги, отсутствующие в установленном `azd` CLI. Для запросов на слияние используются зафиксированные версии azd и расширений; еженедельный запуск также проверяет последнюю версию
  расширений
  — так изменения выше по цепочке обнаруживаются до того, как повлияют на учащихся. Чтобы исключить намеренно приведённый пример устаревшей команды, поместите (`azd ext install
  microsoft.foundry`)в строке перед блоком кода.
  `docs-check: skip` Локально установите те же расширения и запустите скрипт из корня репозитория.
  Жизненный цикл моделей
- **По еженедельному расписанию и при ручных запусках:** но не при создании запросов на слияние, поскольку он читает (Microsoft Learn
  находит все названия моделей, используемые в исходных материалах, и сравнивает их с графиком снятия моделей с эксплуатации в Learn. Он выдаёт предупреждение за 180 дней и завершается с ошибкой за), `python .github/scripts/check_model_lifecycle.py` 60 дней до снятия модели с эксплуатации либо после снятия. Модели, запрещённые курсом, игнорируются.
  Проверка работоспособности
  может запустить существующий размещённый
- **стандартный запрос или развёртывание управляемого стенда:** `.github/workflows/smoke-test-hosted-agent.yml` на
  , OIDC (`workflow_dispatch` Для проверок запросов на слияние не требуются учётные данные Azure или развёртывания. Урок о размещении в AKS `main`(урок 8)).
  проверяется только автономно: модульные тесты и
  (CI автоматически обнаруживает) файлы и `azd ai agent doctor --local-only`.

определения, поэтому новые примеры попадают в проверки без изменения `.py` рабочего процесса. Для нового набора тестов `azure.yaml` в
папке рядом с (нужна одна запись в `tests/` матрице; контрактный тест завершается с ошибкой, пока она не добавлена. Не коммитьте код, который не проходит `requirements.txt`) Порядок оформления коммитов
`python-samples` Создавайте небольшие целенаправленные коммиты с понятными сообщениями в повелительном наклонении.
`py_compile`.

## Добавляйте трейлер соавтора в коммиты, созданные с помощью агента:

- Не добавляйте в коммиты сгенерированные кэши, виртуальные среды или
- файлы
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
все они исключены из отслеживания Git `.env` Где вносить конкретные изменения (Что менять).

## Расположение

| Описание курса | текст уроков |
|--------|----------|
| только исходники — никогда не / Исполняемый код | `lesson-*/README.md` (Зависимости `translations/`) |
| файлы | `lesson-*/**.py`, `setup_vector_store.py` |
| фиксируйте версии | `requirements.txt` . Dependabot создаёт сгруппированные обновления еженедельно; сливайте их, только если они проходят рабочий процесс проверки курса (Документация переменных среды), на уровне урока |
| CI | `.env.example`статическая проверка `.env.example` |
| Навыки курса для ИИ-ассистентов / Навыки | `.github/workflows/` |
| ИИ-ассистентов курса | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->