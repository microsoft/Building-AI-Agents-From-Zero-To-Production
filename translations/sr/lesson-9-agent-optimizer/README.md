# Лекција 9: Оптимизујте агента помоћу Agent Optimizer-а (преглед)

У [Лекцији 3](../lesson-3-agent-evals/README.md) измерили сте агента. Сада допуштате да Microsoft
Foundry **га побољша уместо вас**. „ **Agent Optimizer** покреће агента на малом тестном скупу,
оцењује одговоре, предлаже боље конфигурације, оцењује и њих и говори вам која је најбоља.
Прегледате најбољу конфигурацију, примењујете је и поново постављате агента.

> **Преглед.** Agent Optimizer и команда `azd ai agent optimize` су у **верзији за преглед**
> (Microsoft Learn је проверен 10. децембра 2026.)То за вас значи да се команде, заставице и излаз могу
> мењати између издања; примењују се
> [Додатни услови коришћења за Microsoft Azure верзије за преглед](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> а за вашу претплату ће можда бити потребно одобрење за коришћење (Learn наводи HTTP 400 за
> `optimize` са поруком „претплата није на листи дозвољених“). Фиксирајте верзије алата и поново прочитајте
> `azd ai agent optimize --help` пре него што се ослоните на неку заставицу. Свако покретање **позива ваше моделе и вашег
> агента**, и зато ствара трошкове.

> **Шта је проверено у овом репозиторијуму.** Покренуто уживо 10. децембра 2026. са `azd` 1.40.2 и
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (директне заставице, `gpt-5.1` за оба
> модела, 2 кандидата), `status`, `status --candidate`, `list`, `download`, `apply`, затим
> поновно постављање и позив најбољег кандидата, као и команде за чишћење (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Није проверено уживо:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, нити `cancel` за покренут посао
> (отказивање завршеног посла враћа грешку). Тестови ван мреже проверавају команде, заставице и примере датотека.

## Циљеви учења

До краја ове лекције моћи ћете да:

- Објасните шта Agent Optimizer мења (упутства, описе алата и модел) и шта он
  никада не мења (ваш кôд, логику алата, типове параметара).
- Припремите хостованог агента за **оптимизацију** помоћу `load_config()` и фасцикле `.agent_configs/baseline/` .
- Напишете мали скуп података за евалуацију са критеријумима на нивоу задатка и покренете циклус: основна конфигурација, скуп података,
  евалуатор, циљ, кандидати, статус, примена или постављање, преузимање, отказивање и листање.
- Прочитате табелу резултата и одлучите да ли је побољшање оцене стварно.
- Изаберете између **оптимизације**, **самосталног уређивања упутстава** и **покретања евалуације из Лекције 3**.

---

## Предуслови

1. [Лекција 3](../lesson-3-agent-evals/README.md) (евалуације) и
   [Лекција 4](../lesson-4-agentdeployment/README.md) (поставили сте хостованог агента из изворног кода).
2. Microsoft Foundry пројекат у региону у ком су доступни
   [хостовани агенти](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Оптимизација хостованих агената доступна је свуда где су доступни хостовани агенти, осим у региону Norway East.
3. Улоге: **Foundry User** у пројекту (за постављање, позивање и покретање оптимизација). За креирање
   пројекта или постављање модела потребно је више овлашћења: (Owner или Contributor уз улогу за доделу улога).
4. Поставка **`gpt-5.1` модела** у пројекту. У овој лекцији се користи за агента, *модел за евалуацију*
   (оцењује одговоре) а *модел за оптимизацију* (пише кандидате). Користите `gpt-5.1` за сва три.
   Проверите [распоред повлачења модела из употребе](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   пре него што планирате да користите неки модел.
5. Алати: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** и проширење
   **`azure.ai.agents` 1.3.1** , Python 3.12+. (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Трошкови.** Једно покретање са 8 задатака, 1 евалуатором и 2 кандидата евалуира агента на
   (1 основној конфигурацији + 2 кандидата) × 8 редова, а оцењивач оцењује сваки одговор. Learn-ова формула за процену
   налази се у одељку [Agent optimizer cost and token usage](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Ни процена ни приказ на порталу нису ограничење потрошње. Обришите ресурсе које направите; (погледајте
   [Чишћење](#clean-up)).

> **Безбедност на првом месту.** Током покретања оптимизатор **заиста позива алате вашег агента**, са
> дозволама агента. Никада не оптимизујте агента чији алати уписују, шаљу или бришу податке у
> стварном систему. Алати у овој лекцији само читају измишљене податке смештене у меморији.

---

## 1. Шта оптимизатор ради (а шта не ради)

Оптимизатору дајете **основну конфигурацију** (конфигурацију коју ваш агент тренутно учитава), **скуп података**
(задатке са проверама), **евалуаторе** (начин оцењивања) и **циљ**. Затим покреће циклус:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Мења | Не мења |
| --- | --- |
| **Упутства** (`instructions.md`) | Ваш Python кôд, оквир или адаптер за хостовање |
| **Описе алата** и описе параметара (`tools.json`) | Логику алата, типове параметара, подразумеване вредности и обавезна поља |
| **Вештине** (фасциклу `skills/` , само за хостоване агенте; не користи се у овој лекцији) | Ваше податке, изворе знања или инфраструктуру |
| **Модел** (само ако му дате друге поставке које може да претражује `--target-model`) | Скуп података и евалуаторе |

Ваш агент позива `load_config()` при покретању. Када није покренут ниједан задатак, враћа основну конфигурацију; током
покретања услуга усмерава *исти кôд* на кандидата, тако да никада не уређујете кôд да бисте испробали кандидата.

### Који тип агента?

У Learn прегледу се наводи да се **агенти засновани на упитима** оптимизују преко Foundry портала (на картици **Optimize**
„“) а **хостовани агенти** преко Azure Developer CLI-ја. Ова лекција користи CLI, па је циљ
мали **хостовани агент**. За агенте засноване на упитима није потребна промена кода, а портал приказује процену трошкова
пре слања захтева, што је добар разлог да касније испробате портал за агента заснованог на упиту
([Quickstart: Optimize a prompt agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Оптимизовати, ручно уређивати или евалуирати?

| Ситуација | Користите |
| --- | --- |
| Још не знате да ли је агент добар | Прво урадите [евалуацију из Лекције 3](../lesson-3-agent-evals/README.md) . Оптимизација без поуздане основне конфигурације је бацање новца. |
| Једна јасна грешка (погрешан тон, правило које недостаје) | Уредите упутства сами. То је брже и бесплатно. |
| Много мањих слабости у различитим задацима или желите да поштено испробате више преписаних упутстава и модела | Оптимизатор: тестира сваког кандидата на истом скупу података. |
| Слабост је у коду алата, подацима или проналажењу | Поправите кôд или податке. Оптимизатор мења само оно што модел чита. |
| Агент већ има скоро највишу оцену | Нема шта да се добије: Learn промене мање од 0,03 назива „шумом“. |

---

## 2. Пример: намерно слаб агент за увођење у посао

`onboarding-agent/` је мали хостовани агент за измишљену компанију (Contoso). Има три
алата који само читају податке (за проналажење колега, путање учења и контролног списка). Основна конфигурација је слаба у погледу
сврхе, како би оптимизатор имао шта да поправи:

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` представља целу интеграцију:

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

Пошто у упутствима основне конфигурације пише „десет речи или мање“, агент не може да наведе ставке контролног списка нити да
врати функционалан кôд, па је потпуност у односу на критеријуме сваког задатка `ground_truth` ниска. То је недостатак који оптимизатор отклања.

### Скуп података

Скуп података је **JSONL**: по један задатак у сваком реду, са јединственим `name`, једним `query`и опционим критеријумима на нивоу задатка
`criteria` (, од којих је сваки `name` уз конкретно проверљив `instruction`). Евалуатори које изаберете покрећу се за сваки
задатак; критеријуми додају провере за појединачне задатке.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

За почетак ограничите се на 3 до 10 задатака. Укључите рубне случајеве (непознату тему, захтев ван обима
надлежности), јер управо у таквим случајевима слаба упутства не успевају.

---

## 3. Практичан рад

Све покрећите из `lesson-9-agent-optimizer`. Користите **ново, јединствено име агента**. Foundry агенти
имају јединствена имена у оквиру пројекта, па се поновном употребом имена прави нова верзија тог агента.

### 1. корак. Креирајте azd пројекат и поставите основну конфигурацију

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*Уочено: агент основне конфигурације одговара сажето, са највише десет речи.*

> Ако `init` каже да нисте пријављени или покуша да клонира шаблон са GitHub-а, покрените га унутар
> git репозиторијума (свог клона овог курса) и покушајте поново; уз `--debug` успело је код нас када
> обичан позив није успео. У нашем окружењу пријављивање је било непоуздано; то није документовано понашање.

### 2. корак. Покрените оптимизатор

Најједноставнији облик прослеђује скуп података и евалуаторе директно. `builtin.task_adherence` оцењује
да ли је агент урадио оно што је тражено; `builtin.response_completeness` упоређује сваки одговор са
критеријумима реда `ground_truth`, чиме се откривају претерано сажети одговори основне конфигурације.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Заставица | Значење |
| --- | --- |
| `--dataset` | Локална JSONL датотека или регистровани скуп података као што је `name:version`. |
| `--evaluator` | Уграђени или прилагођени евалуатор. Понављајте заставицу да бисте додали још евалуатора. |
| `--eval-model` | Модел који **оцењује** одговоре. |
| `--optimize-model` | Модел који **пише** кандидате (`gpt-5.1` у овом курсу). Обавезно. |
| `--goal` | `improve_quality` (подразумевана вредност) или `reduce_cost`. |
| `--max-candidates` | Број кандидата за генерисање. Learn: 2 кандидата трају око 5 до 10 минута; подразумевана вредност је 5. |
| `--target-model` | Друге поставке које треба претражити као модел за послуживање. Користите заједно са `--goal reduce_cost`. Модел који је исти као тренутни модел агента се одбацује. |
| `--no-wait` | Пошаљите захтев и вратите ID операције уместо чекања. |

> `azd` 1.40.2 са `azure.ai.agents` 1.3.1 **одбија застарелог агента `eval.yaml`**. Ако ваше
> старије белешке помињу ту опцију, креирајте евалуацију са `azd ai eval init` (погледајте
> [Креирање скупа података за евалуацију и евалуатора](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> и проследите `--eval <name>`, или користите `--config` са датотеком захтева за оптимизацију.

### 3. корак. Пратите покретање

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Покретање за 2 кандидата на 8 задатака траје приближно 8 до 16 минута. За кандидата се може приказати `-`
ако се претрага заустави пре завршетка валидације; покретање ће и даље успети.

### 4. корак. Прегледајте кандидата

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5. корак. Примените најбољег кандидата, прегледајте разлике и поново поставите агента

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` уписује кандидата у `.agent_configs/<candidate-id>/` и `azd deploy` поставља га.
`azd ai agent optimize deploy --candidate <candidate-id>` креира верзију директно преко
API-ја, без измене ваших датотека. Learn препоручује `apply` затим `deploy` за све осим брзог
тестирања, јер се измена тада може прегледати и налази се у контроли верзија.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6. корак. Упоредите основну и оптимизовану конфигурацију

Поново позовите агента са истим питањем и упоредите са 1. кораком.

### 7. корак. Управљајте покретањима

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` ради само док је посао на чекању или у току. `download` преузима датотеку коју кандидат
наводи (на пример извештај о анализи трага); путање преузмите из
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Читање резултата

Стварно покретање из валидације (8 задатака, 2 евалуатора, `--max-candidates 2`, око 16 минута):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Како га читати:

- Оцена је сложена вредност од 0,0 до 1,0. Learn сматра добитке мање од 0,03 шумом. Овај добитак
  (+0.28) је велики, али је остварен на **8 задатака**, зато га сматрајте сигналом, а не доказом.
- **Цена по задатку** је важна. Победник кошта око 2,7 пута више по задатку од основне варијанте.
- **Прегледајте разлике пре примене.** Упутства победника порасла су са једног реда на око 66
  и садржала су цитирана имена и одговоре преузете из скупа података. То је **претерано прилагођавање тестном скупу**.
  Поново тестирајте примењеног агента на задацима које оптимизатор није видео (издвојеној датотеци или евалуацији из Лекције 3
  евалуацији) пре него што га пустите у рад.
- Ако сви кандидати имају нижу оцену од основне варијанте, немојте их примењивати. И то је ваљан резултат.
- Ако основна варијанта већ има оцену 1,0, посао се рано завршава („сви кандидати већ остварују
  савршене резултате“). То су показала два покретања валидације: основна варијанта која већ задовољава критеријуме оцењивача
  не оставља оптимизатору ништа што би могао да побољша, па отежајте скуп података или прескочите оптимизацију.

Практични налази из валидације:

- `builtin.task_adherence` самостално је дао сажетој основној варијанти оцену 1,0, јер је агент следио сопствено
  упутство. Додавање `builtin.response_completeness` и једног `ground_truth` по реду је оно што је
  открило слабост. Изаберите оцењиваче који мере оно што желите да побољшате.
- У преузетим резултатима по задацима образложења оцењивача нису наводила задатак
  `criteria`зато се немојте ослањати само на њих; користите `ground_truth` и оцењиваче.
- Кандидат који је користио само алате у једном покретању добио је нижу оцену од основне варијанте. Кандидати могу бити лошији.
- `apply` уписује `.agent_configs/<candidate>/`, прави резервну фасциклу и поставља `baseline_opt_<job>` резервну фасциклу и поставља
  `OPTIMIZATION_CANDIDATE_ID` у оквиру услуге `env` у `azure.yaml`, што је начин на који
  `load_config()` бира кандидата након `azd deploy <service-name>`.
- CLI поново уписује `metadata.yaml` користећи кључ `tool_file` (у једнини).
- `azd ai agent init` уписао је крајњу тачку вашег пројекта у `azure.yaml`; не стављајте ту датотеку у систем за контролу верзија.

---

## Чишћење

Покретања оптимизатора остављају ресурсе у вашем пројекту. Избришите их када завршите:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Покрените га из фасцикле azd пројекта. `<service-name>` је кључ испод `services:` у `azure.yaml`,
који може да се разликује од примењеног агента `name:`. azd одбија име агента које није и име
услуге. Задржите `--force` након што је агент позван: без њега услуга може да одговори грешком
HTTP 409 јер сесије спречавају брисање.

Не креира се само агент. Сваки посао такође региструје једну **евалуацију**
(`agent_optimization_eval_...`), један `opt-inline-...` **скуп података**, и један `eval-data-<timestamp>`
скуп података за свако покретање евалуације. У валидацији из ове лекције, три посла оставила су 3 евалуације и
43 скупа података (40 покретања евалуације). Команде за евалуацију долазе из `azure.ai.evaluations`
проширења, а команде за скупове података из посебног `azure.ai.dataset` проширења. Оба су
**у бета верзији**, а `microsoft.foundry` пакет не укључује ниједно. Инсталирајте их, па избришите
заостале ресурсе из фасцикле azd пројекта:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Брисањем евалуације уклањају се њена покретања, али не и скупови података, зато избришите обоје. Префикс `eval-data-`
се користи и за скупове података које остављају други `azd ai eval` токови рада, на пример у
[Лекцији 13](../lesson-13-agent-cicd/README.md), зато отворите скуп података и проверите његове редове и време
креирања пре него што га избришете према префиксу. У верзији 1.3.1 нема команде `optimize delete` , па послови остају у
`optimize list` историји.

---

## Решавање проблема

| Симптом | Могући узрок | Решење |
| --- | --- | --- |
| `optimize` враћа HTTP 400 | Претплата није дозвољена за верзију за преглед | Затражите приступ од свог контакта у Microsoft-у (Learn). |
| `legacy optimization/eval configuration is not supported` | Застарели агент `eval.yaml` или `--config` датотека са кључем највишег нивоа `agent` кључ | Користите заставице, `--eval`или актуелну датотеку захтева за оптимизацију. |
| `a dataset is required` / `at least one evaluator is required` | Недостаје `--dataset` или `--evaluator` | Наведите обоје. |
| `optimization_model ... required` | Нема `--optimize-model` | Наведите примењени `gpt-5.1` модел. |
| Конфигурација није пронађена при покретању | `.agent_configs/baseline` није примењен | Држите фасциклу поред `main.py` и ван `.agentignore`. |
| Посао је заглављен | Проблем са услугом | `azd ai agent optimize cancel <operation-id>` и покушајте поново. |
| HTTP 429 | Квота дељеног модела | Сачекајте па покушајте поново; користите мање редова и кандидата. |

---

## Извори

- [Шта је оптимизатор агента?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Припремите агента за оптимизатор](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Оптимизујте упутства, вештине, алате и моделе агента](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Направите скуп података за евалуацију и оцењиваче](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Трошкови и употреба токена оптимизатора агента](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Брзи почетак: Оптимизујте хостованог агента](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Следећи кораци

- Назад на [Лекцију 3: Евалуације агента](../lesson-3-agent-evals/README.md) да бисте направили боље оцењиваче.
- Наставите на [Лекцију 12: Надгледање продукционог окружења](../lesson-12-production-monitoring/README.md) да бисте пратили оптимизованог агента у продукцији.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->