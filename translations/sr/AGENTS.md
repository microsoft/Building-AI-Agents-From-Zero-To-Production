# AGENTS.md

Упутства за AI агенте за програмирање (и људске сараднике) који раде у овом репозиторијуму. Ако сте
аутоматизовани агент који овде уноси измене, прво прочитајте ову датотеку и придржавајте се њених упутстава.

## Шта је овај репозиторијум

**Изградња AI агената од нуле до продукције** је Microsoft курс за учење. Он учи програмере
да дизајнирају, праве, процењују, постављају и управљају AI агентима у **Microsoft Foundry** користећи
**Microsoft Agent Framework (MAF)**. Садржај је организован као низ лекција, од којих свака садржи
`README.md` и узорке за Python које можете покренути.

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

Документација у корену репозиторијума: `README.md` (почните овде), `MIGRATION-GUIDE.md` (детаљи о миграцији SDK-а), `CHANGELOG.md`.

## Основна правила

1. **Никада не предајте тајне у комите.** Прате се само `*.env.example` датотеке; стварне `.env` датотеке се
   игноришу у git-у. Не уносите крајње тачке, кључеве, токене или ниске везе директно у узорке или документацију.
2. **Не дирајте `translations/` нити `translated_images/`.** Ове датотеке се аутоматски генеришу помоћу GitHub Action-а за превођење. Никада их не мењајте ручно; измене у изворном коду уносите само у датотеке лекција на највишем нивоу.
   датотеке
   само.
3. **Без застарелих модела.** Користите **`gpt-5.1`** за разговор/процену и **`gpt-5-codex`** за програмирање.
   Немојте **да** уводите `gpt-4o`, `gpt-4.1`, нити било који повучени модел, и немојте користити *GitHub Models*
   (повучен 30. јула 2026.) — сви модели се нуде преко Microsoft Foundry. Модели се повлаче према
   [објављеном распореду на Learn-у](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   ажурном на дан 10. децембра 2026, `gpt-5-codex` се повлачи 17. марта 2027, а `gpt-5.1` 13. јула 2027. Недељна
   `check_model_lifecycle.py` провера упозорава 180 дана унапред и пада 60 дана унапред. Када се то деси, поставите
   замену, промените подразумеване вредности, `.env.example` датотеке, `azure.yaml` и документацију заједно, па поновите
   провере уживо у лекцијама пре спајања.
4. **Користите актуелни интерфејс SDK-а.** Узорци користе пакете компоненти Agent Framework чије су верзије фиксиране у `requirements.txt`
   са `FoundryChatClient` и **Responses API**. Не уводите поново старије
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` обрасце.
5. **Користите актуелну терминологију**: *Microsoft Foundry* (не „Azure AI Foundry“), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *хостовани агент у сопственом AKS кластеру (BYO AKS, прегледна верзија)*.

## Подешавање

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Предуслови: **Python 3.12+**, и **Azure CLI**, и приступ **Microsoft Foundry** пројекту
са постављеним моделом из серије GPT-5. У README-у сваке лекције наведени су посебни предуслови и променљиве окружења
које су јој потребне (погледајте README на нивоу лекције `.env.example` ако постоји).

## Покретање узорака

Већина узорака из лекције 2 покреће локални **DevUI** на наменском порту (на пример 8090–8096); A2A
сервер у лекцији 7 слуша на порту 9000. Проверите docstring узорка/и README за тачну команду
и порт. Пошто узорци позивају активне крајње тачке Foundry, потребан им је важећи `.env` и `az login`.

## Провера измена

Користите [команде за проверу у README-у](./README.md#validate-the-samples).
Покрените сваки Python уговорни скуп тестова у окружењу за његов `requirements.txt`.

- **Статичка провера (мора да прође пре комита):** компајлирајте бајткод за сваки узорак.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  У Windows PowerShell-у:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown везе:** CI проверава сав изворни Markdown помоћу lychee. Проверите локална сидра ван мреже
  и јавне везе помоћу `.github/lychee.toml`.
- **Уговорни тестови ван мреже:** `tests/test_repository_contracts.py` неуспешно завршавају изградњу ако azd
  `azure.yaml` упућује на пројекат, улазну тачку или Dockerfile који недостаје, чита променљиву коју не документује ниједан README или
  `.env.example` документује, или ако недостаје тестни скуп у CI матрици. Такође претражује изворе у потрази за
  повученим моделима, застарелим клијентима, крајњим тачкама GitHub Models и активним идентификаторима или тајнама. Његове
  поруке наводе датотеку и правило, никада пронађену вредност.
- **Дефиниције azd-а и документоване команде:** CI `manifests` посао инсталира проширења azd-а наведена
  у `.github/azd-extensions.txt`и покреће `azd ai agent doctor --local-only` за сваку пронађену `azure.yaml` ставку
  и покреће `python .github/scripts/check_azd_docs.py`, који проверава Markdown примере и
  GitHub Actions `run:` блокира због `azd` команди, подкоманди и заставица које недостају у инсталираном
  CLI-ју. Захтеви за повлачење користе фиксиране верзије azd-а и
  верзије проширења; недељни распоред покреће и најновије издање (`azd ext install
  microsoft.foundry`), тако да се промене узводно открију пре него што стигну до полазника. Ставите
  `docs-check: skip` у ред пре блока кода да бисте изузели намерни пример повучене команде.
  Локално инсталирајте иста проширења, а затим покрените скрипту из корена репозиторијума.
- **Животни циклус модела:** у недељном распореду и при ручном покретању (не при захтевима за повлачење, јер чита
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` проналази сва имена модела која се користе у
  изворима и пореди их са распоредом повлачења на Learn-у. Упозорава 180 дана пре повлачења и пада
  60 дана пре повлачења или када модел буде повучен. Модели које курс забрањује се занемарују.
- **Тест основне функционалности:** `.github/workflows/smoke-test-hosted-agent.yml` може да позове постојеће хостовано,
  подразумевани упит или распоређивање управљаног харнеса (`workflow_dispatch` на `main`, OIDC).
  За PR провере нису потребни Azure акредитиви нити распоређивања. Лекција о AKS хостовању
  (Лекција 8) покривена је само ван мреже: јединичним тестовима и `azd ai agent doctor --local-only`.

CI аутоматски открива `.py` датотеке и `azure.yaml` дефиниције, па су нови узорци обухваћени без измене
тестни скуп (захтева један унос за `tests/` директоријум поред `requirements.txt`) матрице; уговорни тест не пролази док се унос не дода. Не предајте код који не пролази
`python-samples` провере.
`py_compile`.

## Правила за комите

- Правите комите са јасним, императивним порукама усмереним на конкретну измену.
- Укључите co-author trailer у комите уз помоћ агента:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Не предајте генерисане кешеве, виртуелна окружења нити `.env` датотеке (које git игнорише).

## Где уносити одређене измене

| Измена | Локација |
|--------|----------|
| Наратив курса / текст лекције | `lesson-*/README.md` (само изворни код — никада `translations/`) |
| Код који се може покренути | `lesson-*/**.py`, `setup_vector_store.py` |
| Зависности | `requirements.txt` датотеке (задржите фиксиране верзије). Dependabot отвара груписана недељна ажурирања; спајајте их само када ток рада за проверу курса прође |
| Документација променљивих окружења | `.env.example`, на нивоу лекције `.env.example` |
| CI / статичка провера | `.github/workflows/` |
| Вештине курса за AI асистенте | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->