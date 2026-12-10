# AGENTS.md

Руководство для ИИ-агентов по разработке (и участников-людей) работающих в этом репозитории. Если вы
автоматизированный агент, вносящий здесь изменения, сначала прочитайте этот файл и следуйте ему.

## Что представляет собой этот репозиторий

**Building AI Agents from Zero to Production** — учебный курс Microsoft. Он учит разработчиков
проектировать, создавать, оценивать, развёртывать и эксплуатировать ИИ-агентов на платформе **Microsoft Foundry** с использованием
**Microsoft Agent Framework (MAF)**. Материалы организованы в виде последовательности уроков, каждый из которых содержит
`README.md` и запускаемые примеры на Python.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Документы в корне репозитория: `README.md` (начните здесь), `MIGRATION-GUIDE.md` (подробности миграции SDK), `CHANGELOG.md`.

## Золотые правила

1. **Никогда не коммитьте секреты.** Отслеживаются только `*.env.example` файлы; настоящие `.env` файлы
   игнорируются Git. Не прописывайте конечные точки, ключи, токены или строки подключения напрямую в примерах или документации.
2. **Не изменяйте `translations/` или `translated_images/`.** Они создаются автоматически с помощью
   GitHub Action для перевода. Никогда не редактируйте их вручную; вносите изменения только в исходные
   файлы уроков верхнего уровня.
3. **Никаких устаревших моделей.** Используйте **`gpt-5.1`** для чата/оценки и **`gpt-5-codex`** для написания кода.
   Обязательно **не** используйте `gpt-4o`, `gpt-4.1`, а также любые модели, выведенные из эксплуатации, и не используйте *GitHub Models*
   (выводится из эксплуатации 30 июля 2026 года) — все модели доступны через Microsoft Foundry.
4. **Используйте актуальный интерфейс SDK.** Примеры рассчитаны на `agent-framework` (версия зафиксирована в `requirements.txt`)
   с `FoundryChatClient` и **Responses API**. Не возвращайтесь к старым
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` шаблонам.
5. **Используйте актуальную терминологию**: *Microsoft Foundry* (не "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Настройка

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Требования: **Python 3.12+**, интерфейс **Azure CLI**, и доступ к проекту **Microsoft Foundry** с
развёрнутой моделью серии GPT-5. В README каждого урока перечислены необходимые для него предварительные условия и переменные окружения,
которые ему требуются (см. файл `.env.example` на уровне урока, если он есть).

## Запуск примеров

Большинство примеров урока 2 запускают локальный **DevUI** на выделенном порту (например, 8090–8096); сервер A2A
в уроке 7 прослушивает порт 9000. Точную команду/README каждого примера
и порт см. в docstring. Поскольку примеры обращаются к действующим конечным точкам Foundry, им необходимы действительные `.env` и `az login`.

## Проверка изменений

Набора модульных тестов нет; проверка включает статический анализ и проверку в реальной среде:

- **Статическая проверка (должна пройти до коммита):** скомпилируйте все примеры в байт-код.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  В Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Ссылки Markdown:** задача CI `static` запускает `markdown-link-check`
  (конфигурация: `.github/workflows/markdown-link-check-config.json`). Убедитесь, что все новые внешние ссылки
  работают (HTTP 200).
- **Дымовой тест:** `.github/workflows/smoke-test-hosted-agent.yml` запускает действие AI Smoke Test
  для развёрнутого размещённого агента (`workflow_dispatch`, OIDC). Для запуска агента в реальной среде требуется доступ к Azure.

CI (`static` задача) автоматически обнаруживает `.py` файлы, поэтому новые примеры включаются в проверку без редактирования
рабочего процесса. Не коммитьте код, который не проходит `py_compile`.

## Правила коммитов

- Создавайте коммиты с чёткой областью изменений и понятными сообщениями в повелительном наклонении.
- Добавляйте строку соавтора в коммиты, созданные с помощью агента:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Не коммитьте сгенерированные кэши, виртуальные окружения или `.env` файлы (все они игнорируются Git).

## Где вносить конкретные изменения

| Изменение | Расположение |
|--------|----------|
| Основное содержание курса / текст уроков | `lesson-*/README.md` (только исходные файлы — никогда не `translations/`) |
| Исполняемый код | `lesson-*/**.py`, `setup_vector_store.py` |
| Зависимости | `requirements.txt` (сохраняйте фиксированные версии) |
| Документация по переменным окружения | `.env.example`, на уровне урока `.env.example` |
| CI / статическая проверка | `.github/workflows/` |
| Навыки курса для ИИ-ассистентов | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->