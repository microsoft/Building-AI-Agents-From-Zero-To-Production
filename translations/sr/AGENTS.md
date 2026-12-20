# AGENTS.md

Смернице за AI агенте за кодирање (и људске сараднике) који раде у овом репозиторијуму. Ако сте
аутоматизовани агент који уноси измене овде, прво прочитајте ову датотеку и придржавајте се њених смерница.

## Шта је овај репозиторијум

**Изградња AI агената од нуле до продукције** је Microsoft курс за учење. Он учи програмере
да осмишљавају, праве, процењују, објављују и управљају AI агентима на платформи **Microsoft Foundry** користећи
**Microsoft Agent Framework (MAF)**. Садржај је организован као низ лекција, од којих свака садржи
`README.md` и Python примере који могу да се покрену.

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

Документација у корену: `README.md` (почните овде), `MIGRATION-GUIDE.md` (детаљи миграције SDK-а), `CHANGELOG.md`.

## Основна правила

1. **Никада не уносите тајне у комите.** Прате се само `*.env.example` датотеке; стварне `.env` датотеке се
   занемарују у Git-у. Немојте у примере или документацију уносити крајње тачке, кључеве, токене или ниске за повезивање.
2. **Не дирајте `translations/` нити `translated_images/`.** Ове датотеке се аутоматски генеришу помоћу
   GitHub радње за превођење. Никада их немојте ручно уређивати; уносите измене само у изворне датотеке лекција у највишем нивоу.
   датотеке.
3. **Без застарелих модела.** Користите **`gpt-5.1`** за ћаскање/за евалуацију и **`gpt-5-codex`** за кодирање.
   Немојте **уводити** нити `gpt-4o`, `gpt-4.1`било који повучени модел, и немојте користити *GitHub Models*
   (повучен 30. јула 2026.) — сви модели се испоручују преко Microsoft Foundry-ја. Модели се повлаче према
   [распореду који објављује Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   према стању од 10. децембра 2026, `gpt-5-codex` повлачи се 17. марта 2027, а `gpt-5.1` 13. јула 2027. Недељна
   `check_model_lifecycle.py` провера упозорава 180 дана унапред и пада 60 дана унапред. Када се то деси, објавите
   замену, промените подразумеване вредности, `.env.example` датотеке `azure.yaml` и документацију заједно, па поновите
   провере лекција уживо пре обједињавања измена.
4. **Користите актуелни SDK интерфејс.** Примери користе пакете компоненти Agent Framework-а, чије су верзије закључане у `requirements.txt`
   са `FoundryChatClient` и **Responses API-јем**. Немојте поново уводити старије
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` обрасце.
5. **Користите актуелну терминологију**: *Microsoft Foundry* (а не „Azure AI Foundry“), *Microsoft Agent
   Framework*, *Хостовани агенти*, *Домаћини могућности*, *Microsoft Toolbox*, *MCP / Хостовани MCP*, *A2A*,
   *хостовани агент у сопственом AKS кластеру (Сопствени AKS, верзија за преглед)*.

## Подешавање

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Предуслови: **Python 3.12+**, интерфејс **Azure CLI**, и приступ **Microsoft Foundry** пројекту
са објављеним моделом из серије GPT-5. README сваке лекције наводи сопствене предуслове и променљиве окружења
које су јој потребне (погледајте на нивоу лекције `.env.example` ако постоји).

## Покретање примера

Већина примера из лекције 2 покреће локални **DevUI** на посебном порту (на пример, 8090–8096); A2A
сервер у лекцији 7 ослушкује порт 9000. Погледајте docstring сваког примера/и README да бисте видели тачну команду
и порт. Пошто примери позивају активне крајње тачке Foundry-ја, потребан им је важећи `.env` и `az login`.

## Провера измена

Користите [команде за проверу у README-ју](./README.md#validate-the-samples).
Покрените сваки Python скуп тестова у окружењу за његов `requirements.txt`.

- **Статичка провера (мора да прође пре комитовања):** бајткодирајте сваки пример.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  У Windows PowerShell-у:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown везе:** CI проверава сав изворни Markdown помоћу lychee-а. Локална сидра проверите без мреже
  а јавне везе помоћу `.github/lychee.toml`.
- **Тестови уговора ван мреже:** `tests/test_repository_contracts.py` обарају изградњу када azd
  `azure.yaml` упућује на недостајући пројекат, улазну тачку или Dockerfile, чита променљиву коју не документује ниједан README или
  `.env.example` или када недостаје скуп тестова у CI матрици. Такође претражују изворне датотеке у потрази за
  повученим моделима, застарелим клијентима, крајњим тачкама GitHub Models-а и активним идентификаторима или тајнама. Њихове
  поруке наводе датотеку и правило, никада пронађену вредност.
- **azd дефиниције и документоване команде:** CI `manifests` CI посао инсталира azd додатке наведене
  у `.github/azd-extensions.txt`и покреће `azd ai agent doctor --local-only` за сваки `azure.yaml` који пронађе, као и
  који проверава Markdown примере и `python .github/scripts/check_azd_docs.py`GitHub Actions
  блокове за `run:` команде, подкоманде и заставице које недостају у инсталираном `azd` CLI-ју. Захтеви за повлачење користе закључане верзије azd-а и
  додатака; недељно заказано покретање користи и најновије издање
  тако да се промене узводно открију пре него што стигну до полазника. Поставите (`azd ext install
  microsoft.foundry`)у ред испред блока кода да бисте изузели намерни пример застареле команде.
  `docs-check: skip` Локално инсталирајте исте додатке, а затим покрените скрипту из корена репозиторијума.
  Животни циклус модела
- **према недељном распореду и при ручним покретањима:** не при захтевима за повлачење, јер чита (Microsoft Learn
  проналази сваки назив модела који се користи у), `python .github/scripts/check_model_lifecycle.py` изворним датотекама и пореди га са распоредом повлачења који објављује Learn. Упозорава 180 дана пре повлачења, а пада
  60 дана пре повлачења или након што је модел повучен. Занемарују се модели које курс забрањује.
  Тест димом
- **може да позове постојећу хостовану:** `.github/workflows/smoke-test-hosted-agent.yml` подразумевану упитну поруку или управљану поставку за тестирање
  на (`workflow_dispatch` ; OIDC `main`За CI провере при захтевима за повлачење нису потребни Azure акредитиви нити поставке. Лекција о хостовању на AKS-у).
  Лекција 8
  (покривена је само ван мреже: тестовима јединица и) CI аутоматски открива `azd ai agent doctor --local-only`.

датотеке и `.py` дефиниције, тако да су обухваћени и нови примери без измена `azure.yaml` радног тока. За нови скуп тестова
потребан је (фасцикла `tests/` поред `requirements.txt`) и један унос у
`python-samples` матрици; тест уговора не пролази док се унос не дода. Не комитујте код који не пролази
`py_compile`.

## Правила за комитовање

- Правите мале, усмерене комите са јасним порукама у заповедном облику.
- У комите којима је помогао агент додајте завршну напомену о коаутору:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Немојте комитовати генерисане кешеве, виртуелна окружења нити `.env` датотеке (све се занемарују у Git-у).

## Где уносити одређене измене

| Измена | Локација |
|--------|----------|
| Текст курса / текст лекције | `lesson-*/README.md` (само изворни — никада `translations/`) |
| Код који може да се покрене | `lesson-*/**.py`, `setup_vector_store.py` |
| Зависности | `requirements.txt` датотеке (верзије морају остати закључане). Dependabot отвара груписана недељна ажурирања; обједините их само када ток провере курса прође |
| Документација о променљивама окружења | `.env.example`, на нивоу лекције `.env.example` |
| CI / статичка провера | `.github/workflows/` |
| Вештине курса за AI асистенте | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->