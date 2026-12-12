# AGENTS.md

Ръководство за AI агенти, които пишат код (и сътрудници) работещи в това хранилище. Ако сте
автоматизиран агент, който прави промени тук, първо прочетете този файл и го следвайте.

## Какво представлява това хранилище

**Изграждане на AI агенти от нулата до продукционна среда** е обучителен курс на Microsoft. Той учи разработчиците
да проектират, изграждат, оценяват, внедряват и оперират с AI агенти в **Microsoft Foundry** с помощта на
**Microsoft Agent Framework (MAF)**. Съдържанието е организирано като поредица от уроци, всеки с
`README.md` и изпълними примери на Python.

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

Документация в корена: `README.md` (започнете оттук), `MIGRATION-GUIDE.md` (подробности за миграцията на SDK), `CHANGELOG.md`.

## Основни правила

1. **Никога не комитвайте тайни.** Само `*.env.example` файловете се проследяват; реалните `.env` файлове се
   игнорират от git. Не задавайте крайни точки, ключове, токени или низове за връзка директно в примерите или документацията.
2. **Не променяйте `translations/` или `translated_images/`.** Те се генерират автоматично от
   действие на GitHub за превод. Никога не ги редактирайте ръчно; правете промени в изходните файлове само в директорията на урока от най-високо ниво.
   файлове.
3. **Без остарели модели.** Използвайте **`gpt-5.1`** за чат/оценяване и **`gpt-5-codex`** за програмиране.
   Не **бива** да въвеждате `gpt-4o`, `gpt-4.1`, нито който и да е оттеглен модел, и не използвайте *GitHub Models*
   (оттеглен на 30 юли 2026 г.) според публикувания график на
   [Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   към 10 декември 2026 г., `gpt-5-codex` се оттегля на 17 март 2027 г., а `gpt-5.1` на 13 юли 2027 г. Седмичната
   `check_model_lifecycle.py` проверка предупреждава 180 дни предварително и се проваля 60 дни предварително. Когато това се случи, внедрете
   заместващия модел, променете стойностите по подразбиране, `.env.example` файловете `azure.yaml` и документацията заедно, а след това повторете
   проверките в реална среда на уроците, преди да направите сливането.
4. **Използвайте актуалния интерфейс на SDK.** Примерите са насочени към пакетите на Agent Framework, фиксирани във `requirements.txt`
   с `FoundryChatClient` и **Responses API**. Не въвеждайте отново по-старите
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` шаблони.
5. **Използвайте актуалната терминология**: *Microsoft Foundry* (а не „Azure AI Foundry“), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *хостван агент в собствен AKS клъстер (BYO AKS, предварителна версия)*.

## Настройка

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Изисквания: **Python 3.12+**, интерфейса **Azure CLI**, и достъп до проект на **Microsoft Foundry** проект
с внедрен модел от серията GPT-5. README файлът на всеки урок изброява собствените си предварителни изисквания и env vars
които са му необходими (вижте README файла на ниво урок `.env.example` когато е налично).

## Изпълнение на примерите

Повечето примери от урок 2 стартират локален **DevUI** на отделен порт (например 8090–8096); сървърът A2A
в урок 7 слуша на порт 9000. Проверете docstring-а на всеки пример и/README файла за точната команда
и порт. Тъй като примерите извикват активни крайни точки на Foundry, им е необходим валиден `.env` и `az login`.

## Проверка на промените

Използвайте [командите за проверка в README файла](./README.md#validate-the-samples).
Изпълнете всеки набор от договорни тестове на Python в средата за съответния `requirements.txt`.

- **Статичната проверка (трябва да премине преди комит):** компилирайте байткода на всеки пример.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  В Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Връзки в Markdown:** CI проверява всички изходни Markdown файлове с lychee. Проверявайте локалните котви офлайн
  и публичните връзки с `.github/lychee.toml`.
- **Офлайн договорни тестове:** `tests/test_repository_contracts.py` причиняват неуспешно изграждане, когато azd
  `azure.yaml` сочи към липсващ проект, входна точка или Dockerfile, чете променлива, която никой README файл или
  `.env.example` документация не описва, или когато в матрицата на CI липсва набор от тестове. Освен това сканира изходните файлове за
  остарели модели, остарели клиенти, крайни точки на GitHub Models и активни идентификатори или тайни. Съобщенията му
  посочват файла и правилото, никога съвпадналата стойност.
- **дефиниции на azd и документирани команди:** Задачата `manifests` на CI инсталира разширенията на azd, изброени
  в `.github/azd-extensions.txt`изпълнява `azd ai agent doctor --local-only` за всеки `azure.yaml` открит от нея
  и изпълнява `python .github/scripts/check_azd_docs.py`, която проверява примерите на Markdown и
  GitHub Actions `run:` блокира за `azd` команди, подкоманди и флагове, които липсват в инсталирания
  CLI. Заявките за сливане използват фиксираните версии на azd и
  разширенията; седмичният график изпълнява и най-новото издание (`azd ext install
  microsoft.foundry`), така че промените от upstream да се появяват там, преди да достигнат до обучаемите. Поставете
  `docs-check: skip` на реда преди кодов блок, за да изключите умишлен пример за оттеглена команда.
  Локално инсталирайте същите разширения, след което изпълнете скрипта от корена на хранилището.
- **Жизнен цикъл на моделите:** при седмичния график и ръчните изпълнения (но не и при заявките за сливане, защото чете
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` открива всяко използвано име на модел в
  изходните файлове и го сравнява с графика за оттегляне на Learn. Предупреждава 180 дни преди оттеглянето и се проваля
  60 дни преди оттеглянето или след като моделът бъде оттеглен. Моделите, забранени от курса, се игнорират.
- **Тест за проверка на работата:** `.github/workflows/smoke-test-hosted-agent.yml` може да извика съществуващ хостван
  подкана по подразбиране или управлявано внедряване на harness (`workflow_dispatch` в `main`, OIDC).
  За проверките на заявките за сливане не са необходими идентификационни данни за Azure или внедрявания. Урокът за хостване в AKS
  (Урок 8) се проверява само офлайн: модулни тестове и `azd ai agent doctor --local-only`.

CI автоматично открива `.py` файлове и `azure.yaml` дефиниции, така че новите примери се проверяват, без да се редактира
работният процес. Нов набор от тестове (една `tests/` папка до `requirements.txt`) изисква един запис в
`python-samples` матрицата; договорният тест се проваля, докато записът не бъде добавен. Не комитвайте код, който не преминава
`py_compile`.

## Правила за комитване

- Правете целенасочени комити с ясни повелителни съобщения.
- Добавяйте реда за съавторство към комитите, подпомогнати от агент:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Не комитвайте генерирани кешове, виртуални среди или `.env` файлове (всички игнорирани от git).

## Къде да правите конкретни промени

| Промяна | Местоположение |
|--------|----------|
| Съдържание на курса / текст на урока | `lesson-*/README.md` (само в изходния код — никога `translations/`) |
| Изпълним код | `lesson-*/**.py`, `setup_vector_store.py` |
| Зависимости | `requirements.txt` файлове (оставяйте версиите фиксирани). Dependabot отваря групирани седмични актуализации; сливайте ги само след успешно преминаване на работния процес за проверка на курса |
| Документация за env var | `.env.example`, на ниво урок `.env.example` |
| CI / статична проверка | `.github/workflows/` |
| Умения на курса за AI асистенти | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->