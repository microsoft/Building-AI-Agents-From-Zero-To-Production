# Разработка агента. Урок 2

В уроке 1 вы сопоставили вопросы при адаптации новых сотрудников с инструментами. Здесь вы настроите своего первого локального агента, проверите ответ по справочнику сотрудников и увидите, как координатор передаёт запрос специализированному агенту.

## Инструменты и инструкции по настройке

### Microsoft Foundry

Примеры выполняются в процессе Python и используют [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) для инференса моделей и размещённых инструментов. Открытие их DevUI не развёртывает агента. Отправка сообщений и хранение файлов могут повлечь расходы.

### Модели OpenAI

Примеры кода агентов в этом курсе настроены на использование моделей OpenAI через [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Следуйте инструкциям [по настройке ресурсов Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) и разверните `gpt-5.1` для чата. Для запросов на написание кода также разверните `gpt-5-codex` в том же проекте. Запишите **имена развёртываний**, которые могут не совпадать с именами моделей.

### Microsoft Agent Framework

Как упоминалось ранее, мы будем использовать [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) как для создания наших ИИ-агентов, так и для организации их взаимодействия.

В корневой папке репозитория создайте виртуальное окружение с **Python 3.12 или более поздней версии** и активируйте его. Затем установите зафиксированные версии пакетов курса:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Аутентификация в Azure

Для аутентификации в Microsoft Foundry агенты используют учётные данные Azure CLI
(`AzureCliCredential`), поэтому перед запуском любого примера необходимо войти в систему:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Убедитесь, что вашей учётной записи назначена роль **Foundry User** в проекте Foundry, чтобы она могла создавать
и тестировать агентов. Ранее эта роль называлась **Azure AI User**; её идентификатор и основные
разрешения не изменились. См. раздел [«Управление доступом на основе ролей в Foundry»](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
если во время перехода на новое название на портале всё ещё отображается старое.

### Настройка переменных .env

Чтобы запускать примеры кода из этого курса, необходимо создать `.env` файл в корневой папке этого проекта. 

Для удобства можно скопировать предоставленный `.env.example` файл:

```bash
cp .env.example .env
``` 

Заполните эти параметры развёртывания:

| Переменная | Описание | Где найти |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Конечная точка проекта **Foundry** оканчивающаяся на `/api/projects/<project>` | Портал Foundry → ваш проект → **Обзор** → *Конечные точки* |
| `FOUNDRY_MODEL` | Имя развёртывания модели, на которой работают агенты (например, `gpt-5.1`) | Портал Foundry → **Модели и конечные точки** |
| `FOUNDRY_CODING_MODEL` | Развёртывание, используемое для написания кода (по умолчанию — `gpt-5-codex`) | Тот же проект → **Модели и конечные точки** |

### Создание хранилища векторов сотрудников

Агент для работы с сотрудниками, процесс передачи управления и поиск в уроке 3 используют каталог сотрудников, хранящийся в
Microsoft Foundry, **векторном хранилище**. Создайте его один раз и скопируйте выведенный идентификатор в свой `.env`
как `VECTOR_STORE_ID` (запустите из корневой папки репозитория, чтобы скрипт нашёл ваш `.env`):

```bash
python setup_vector_store.py
```

Обе команды настройки загружают один и тот же [`data/employees.md`](../data/employees.md) в новое хранилище; запустите только одну из них. Если вы используете собственную учётную запись хранилища, проверьте [разрешения для поиска по файлам](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), в том числе наличие разрешения **Storage Blob Data Contributor** для загрузки файлов.

### Запуск примера

Каждый агент запускает собственный локальный DevUI. Например:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Откройте `http://localhost:8090`. Если DevUI запросит токен носителя, вставьте **локальный токен DevUI** из терминала, а не учётные данные Azure или GitHub. Спросите: «Кто руководит командой AI Engineering?» — и сверьте ответ с [`data/employees.md`](../data/employees.md). Остановите сервер сочетанием клавиш Ctrl+C. Используйте то же векторное хранилище в уроке 3; по окончании курса удалите его и загруженный файл из проекта.

## Агенты этого урока

Каждый пример — это автономный агент, созданный с помощью Microsoft Agent Framework. Вместе они
реализуют сценарии, разработанные вами в [уроке 1](../lesson-1-agent-design/README.md):

| Пример | Сценарий из урока 1 | Используемый инструмент | Порт |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Сценарий 1 — Поиск сотрудников | Размещённый в Foundry **поиск по файлам** в векторном хранилище | 8090 |
| `task-recommendation-agent.py` | Сценарий 2 — Рекомендация задач | **Сервер GitHub MCP** сервер (размещённый инструмент MCP) | 8095 |
| `azure-learning-agent.py` | Сценарий 3 — Помощник по коду (исследовательский) | **Сервер Microsoft Learn MCP** сервер (размещённый инструмент MCP) | 8092 |
| `coding-agent.py` | Сценарий 3 — Помощник по коду (написание кода) | Модель для написания кода напрямую; без инструмента Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Вспомогательный агент | Learn MCP + рассуждения | 8091 |
| `agent-orchestration.py` | Направляет запросы о людях, обучении и написании кода (не вызывает GitHub) | многоагентная **передача управления** и оркестрация | 8094 |

Чтобы проверить передачу управления, запустите `python lesson-2-agent-development/agent-orchestration.py` и откройте порт 8094. Спросите: «Покажи пример Azure Function на Python с триггером HTTP». Проследите, как триаж передаёт запрос обучающему агенту за документацией, а затем агенту по написанию кода за фрагментом. Проверьте сгенерированный код, прежде чем запускать его самостоятельно.

> **Примечание об агенте рекомендаций задач.** `task-recommendation-agent.py` требуется
> `GITHUB_PERSONAL_ACCESS_TOKEN` в вашем `.env` (создайте его на странице
> <https://github.com/settings/personal-access-tokens/new>). Он анализирует недавние
> коммиты GitHub и открытые задачи в указанном вами репозитории. Используйте краткосрочный токен с детализированными правами и доступом только для чтения к разделам
> токен с доступом только для чтения к **Contents** и **Issues** только в нужных репозиториях.
> Агент передаёт токен через Foundry в GitHub. Не вставляйте его в DevUI.

Чтобы сравнить этих агентов, работающих в процессе, с версионируемым ресурсом в Foundry, перейдите к примерам [агента с сохранённым запросом и оболочки Microsoft Copilot](./saved-agents/README.md). Чтобы пользователь мог общаться с агентом голосом, а не вводить текст, см. раздел [«Урок 11: голосовые агенты»](../lesson-11-voice-agents/README.md).

## Ресурсы

- [Обзор Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенты с запросами в Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Использование оболочки Microsoft Copilot с агентами на основе запросов (предварительная версия)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Анонс оболочки Microsoft Copilot и устойчивость размещённых агентов](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенты на основе оболочки Microsoft Copilot в Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Сравнение декларативных агентов и агентов с пользовательским движком для Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Интеграция Microsoft Agent Framework с Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Управление доступом на основе ролей в Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от ответственности**:
Этот документ был переведен с использованием сервиса машинного перевода [Co-op Translator](https://github.com/Azure/co-op-translator). Несмотря на наши усилия по обеспечению точности, имейте в виду, что автоматический перевод может содержать ошибки или неточности. Оригинальный документ на его исходном языке следует считать авторитетным источником. Для получения критически важной информации рекомендуется обратиться к профессиональному человеческому переводу. Мы не несем ответственности за любые недоразумения или неправильные толкования, возникшие в результате использования этого перевода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->