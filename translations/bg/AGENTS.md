# AGENTS.md

Ръководство за AI агенти за програмиране (и човешки сътрудници) в това хранилище. Ако сте
автоматизиран агент, който прави промени тук, първо прочетете този файл и спазвайте указанията му.

## Какво представлява това хранилище

**Изграждане на AI агенти от нулата до готов за продукционна среда продукт** е учебен курс на Microsoft. Той учи разработчиците
да проектират, изграждат, оценяват, внедряват и управляват AI агенти в **Microsoft Foundry** с помощта на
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

1. **Никога не записвайте тайни в хранилището.** Проследяват се само `*.env.example` файлове; истинските `.env` файлове са
   игнорирани от git. Не задавайте твърдо крайни точки, ключове, токени или низове за връзка в примерите или документацията.
2. **Не променяйте `translations/` или `translated_images/`.** Те се генерират автоматично от
   GitHub Action за превод. Никога не ги редактирайте ръчно; правете промени в изходния код само във файловете на уроците на най-горно ниво
   .
3. **Не използвайте остарели модели.** Използвайте **`gpt-5.1`** за чат/за оценяване и **`gpt-5-codex`** за програмиране.
   Не **въвеждайте** модели `gpt-4o`, `gpt-4.1`, нито други вече спрени модели, и не използвайте *GitHub Models*
   (спряна на 30 юли 2026 г.) — всички модели се предоставят чрез Microsoft Foundry. Моделите се спират според
   [публикувания от Learn график](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   към 10 декември 2026 г., `gpt-5-codex` се спира на 17 март 2027 г., а `gpt-5.1` на 13 юли 2027 г. Седмичното изпълнение
   `check_model_lifecycle.py` предупреждава 180 дни предварително и се проваля 60 дни предварително. Когато това се случи, внедрете
   заместващия модел, променете стойностите по подразбиране, `.env.example` файловете `azure.yaml` и документацията едновременно, а преди сливането повторете
   проверките в реална среда на уроците.
4. **Използвайте актуалния интерфейс на SDK.** Примерите използват пакетите на Agent Framework, фиксирани във `requirements.txt`
   с `FoundryChatClient` и **Responses API**. Не въвеждайте отново по-старите
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` модели на използване.
5. **Поддържайте терминологията актуална**: *Microsoft Foundry* (а не „Azure AI Foundry“), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *хостван агент в собствен клъстер на AKS (собствен AKS, предварителна версия)*.

## Настройка

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Изисквания: **Python 3.12+**, интерфейсът **Azure CLI**, и достъп до **проект в Microsoft Foundry** с внедрен модел от серията GPT-5. В README на всеки урок са посочени собствените му предварителни изисквания и променливите на средата
които
са му необходими (вижте README на съответния урок `.env.example` ако има такъв).

## Изпълнение на примерите

Повечето примери от урок 2 стартират локален **DevUI** на отделен порт (например 8090–8096); A2A
сървърът в урок 7 слуша на порт 9000. Проверете docstring-а на всеки пример/и README файла за точната команда
и порт. Тъй като примерите извикват активни крайни точки на Foundry, им е необходим валиден `.env` и `az login`.

## Проверка на промените

Използвайте [командите за проверка в README](./README.md#validate-the-samples).
Изпълнете всеки набор от тестове за договорите на Python в предназначената за него среда `requirements.txt`.

- **Статичната проверка (трябва да премине преди commit):** компилирайте байткод за всеки пример.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  В Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Връзки в Markdown:** CI проверява всички изходни Markdown файлове с lychee. Проверявайте локалните препратки офлайн
  и публичните връзки с `.github/lychee.toml`.
- **Офлайн тестовете за договори:** `tests/test_repository_contracts.py` компилацията се проваля, ако azd
  `azure.yaml` сочи към липсващ проект, входна точка или Dockerfile, чете променлива, която не е документирана в README или
  `.env.example` документира, или ако в матрицата на CI липсва набор от тестове. Освен това сканира изходните файлове за
  спрени модели, стари клиенти, крайни точки на GitHub Models и активни идентификатори или тайни. Съобщенията му
  посочват файла и правилото, но никога намерената стойност.
- **Дефиниции на azd и документирани команди:** CI заданието `manifests` инсталира разширенията на azd, посочени
  в `.github/azd-extensions.txt`, изпълнява `azd ai agent doctor --local-only` за всяко `azure.yaml` открито
  и изпълнява `python .github/scripts/check_azd_docs.py`, което проверява примерите в Markdown и
  блоковете на GitHub Actions `run:` за `azd` команди, подкоманди и флагове, които липсват в инсталирания
  CLI. Заявките за сливане използват фиксираните версии на azd и
  разширенията; седмичният график използва и най-новата версия (`azd ext install
  microsoft.foundry`), така че промяна от upstream се открива там, преди да достигне до обучаемите. Поставете
  `docs-check: skip` на реда преди кодов блок, за да изключите умишлен пример с остаряла команда от проверката.
  Локално инсталирайте същите разширения, след което изпълнете скрипта от корена на хранилището.
- **Жизнен цикъл на моделите:** при седмичното изпълнение и ръчните изпълнения (не при заявките за сливане, защото чете
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` намира всички имена на модели, използвани в
  изходните файлове, и ги сравнява с графика за спиране на Learn. Издава предупреждение 180 дни преди спирането и се проваля
  60 дни преди това или след спирането на даден модел. Моделите, забранени за курса, се игнорират.
- **Тест за работоспособност:** `.github/workflows/smoke-test-hosted-agent.yml` може да извика съществуващо хоствано внедряване с
  подкана по подразбиране или управляван тестов набор (`workflow_dispatch` в `main`, OIDC).
  За проверките на заявките за сливане не са необходими идентификационни данни или внедрявания в Azure. Урокът за хостване в AKS
  (Урок 8) се покрива само офлайн: с модулни тестове и `azd ai agent doctor --local-only`.

CI автоматично открива `.py` файлове и `azure.yaml` дефиниции, така че новите примери се покриват без промяна на
работния поток. За нов набор от тестове (в `tests/` папка до даден `requirements.txt`) е необходим един запис в
`python-samples` матрицата; тестът за договори се проваля, докато той не бъде добавен. Не записвайте код, който не преминава
`py_compile`.

## Правила за commit

- Правете целенасочени commit-и с ясни глаголни съобщения в повелително наклонение.
- Добавяйте trailer за съавторство към commit-и с помощта на агент:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Не записвайте генерирани кешове, виртуални среди или `.env` файлове (всички те се игнорират от git).

## Къде да правите конкретни промени

| Промяна | Местоположение |
|--------|----------|
| Разказ на курса / текст на урока | `lesson-*/README.md` (само изходния код — никога `translations/`) |
| Изпълним код | `lesson-*/**.py`, `setup_vector_store.py` |
| Зависимости | `requirements.txt` файлове (поддържайте версиите фиксирани). Dependabot отваря групирани седмични актуализации; сливайте ги само когато работният поток за проверка на курса премине успешно |
| Документация за променливите на средата | `.env.example`, на ниво урок `.env.example` |
| CI / статична проверка | `.github/workflows/` |
| Умения на курса за AI асистенти | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->