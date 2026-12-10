# AGENTS.md

Указания за AI агенти за програмиране (и човешки сътрудници) които работят в това хранилище. Ако сте
автоматизиран агент, който прави промени тук, първо прочетете този файл и следвайте указанията му.

## Какво представлява това хранилище

**Изграждане на AI агенти — от нулата до продукционна среда** е учебен курс на Microsoft. Той учи разработчиците
да проектират, изграждат, оценяват, внедряват и поддържат AI агенти в **Microsoft Foundry** с помощта на
**Microsoft Agent Framework (MAF)**. Съдържанието е организирано като поредица от уроци, всеки от които включва
`README.md` и изпълними примери на Python.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Основни документи: `README.md` (започнете оттук), `MIGRATION-GUIDE.md` (подробности за миграцията на SDK), `CHANGELOG.md`.

## Основни правила

1. **Никога не добавяйте тайни.** Проследяват се само `*.env.example` файлове; истинските `.env` файлове се
   игнорират от Git. Не задавайте твърдо кодирани крайни точки, ключове, токени или низове за връзка в примерите или документацията.
2. **Не променяйте `translations/` или `translated_images/`.** Те се генерират автоматично от GitHub Action за превод. Никога не ги редактирайте ръчно; правете промени в изходните файлове само в уроците от най-горното ниво
   Не ги редактирайте ръчно; правете промени в изходните файлове само във файловете на уроците от най-горното ниво
   само.
3. **Без остарели модели.** Използвайте **`gpt-5.1`** за чат/за оценяване и **`gpt-5-codex`** за програмиране.
   Не **бива да** въвеждате `gpt-4o`, `gpt-4.1`, нито който и да е друг изведен от употреба модел; не използвайте и *GitHub Models*
   (чието извеждане от употреба е планирано за 30 юли 2026 г.) — всички модели се предоставят чрез Microsoft Foundry.
4. **Използвайте актуалния интерфейс на SDK.** Примерите са съвместими с `agent-framework` (фиксиран във `requirements.txt`)
   с `FoundryChatClient` и **Responses API**. Не връщайте обратно по-старите
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` подходи.
5. **Използвайте актуална терминология**: *Microsoft Foundry* (не „Azure AI Foundry“), *Microsoft Agent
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

Изисквания: **Python 3.12+**, интерфейсът на **Azure CLI**, и достъп до **проект в Microsoft Foundry** проект
с внедрен модел от серията GPT-5. В README на всеки урок са посочени неговите предпоставки и променливите на средата
които са му необходими (вижте съответния урок `.env.example` ако има такъв).

## Изпълнение на примерите

Повечето примери от урок 2 стартират локален **DevUI** на отделен порт (например 8090–8096); A2A
сървърът в урок 7 слуша на порт 9000. Точната команда е указана в docstring-а на всеки пример/и в README — проверете точната команда
и порта. Тъй като примерите изпращат заявки към активни крайни точки на Foundry, им е необходим валиден `.env` и `az login`.

## Проверка на промените

Няма набор от модулни тестове; проверките са статични и на живо:

- **Статична проверка (трябва да премине преди комит):** компилирайте байткода за всеки пример.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  В Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Връзки в Markdown:** задачата CI `static` изпълнява `markdown-link-check`
  (конфигурацията: `.github/workflows/markdown-link-check-config.json`). Уверете се, че всички нови външни връзки
  са достъпни (HTTP 200).
- **Тест за бърза проверка:** `.github/workflows/smoke-test-hosted-agent.yml` изпълнява действието AI Smoke Test
  с внедрен хостван агент (`workflow_dispatch`, OIDC). За изпълнение на агенти на живо е необходим достъп до Azure.

Задачата CI (`static` автоматично открива) автоматично открива `.py` файлове, така че новите примери се включват автоматично, без да се налага редактиране на
работния поток. Не добавяйте комит с код, който не преминава `py_compile`.

## Конвенции за комити

- Правете целенасочени комити с ясни съобщения в повелителна форма.
- Добавяйте към комитите с помощта на агент трейлър за съавтор:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Не добавяйте към комит генерирани кешове, виртуални среди или `.env` файлове (всички игнорирани от Git).

## Къде да правите конкретни промени

| Промяна | Местоположение |
|--------|----------|
| Съдържание на курса / текст на урока | `lesson-*/README.md` (само източникът — никога `translations/`) |
| Изпълним код | `lesson-*/**.py`, `setup_vector_store.py` |
| Зависимости | `requirements.txt` (фиксирайте версиите) |
| Документация за променливите на средата | `.env.example`, на ниво урок `.env.example` |
| CI / статична проверка | `.github/workflows/` |
| Умения на курса за AI асистенти | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->