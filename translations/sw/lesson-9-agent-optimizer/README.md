# Somo la 9: Boresha wakala wako kwa Agent Optimizer (hakiki)

Katika [Somo la 3](../lesson-3-agent-evals/README.md) ulimpima wakala. Sasa unaruhusu Microsoft
Foundry **kuuboresha kwa ajili yako**. ya **kiboresha wakala** huendesha wakala wako dhidi ya seti ndogo ya majaribio,
hupima majibu, hupendekeza usanidi bora zaidi, hupima usanidi huo pia, na kukuambia ni upi umeshinda.
Unakagua ulioshinda, unautumia, na unausambaza upya.

> **Hakiki.** Kiboresha wakala na amri ya `azd ai agent optimize` zimo katika **hakiki**
> (Microsoft Learn iliikagua tarehe 10 Desemba 2026). Hii ina maana kwamba kwako: amri, bendera na matokeo yanaweza
> kubadilika kati ya matoleo;
> [Masharti ya Ziada ya Matumizi ya Hakiki za Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> yanatumika, na huenda usajili wako ukahitaji kuidhinishwa ili utumie huduma hii (Learn inaorodhesha hitilafu ya HTTP 400 kwenye
> `optimize` kama "usajili haupo kwenye orodha ya walioidhinishwa"). Funga matoleo ya zana zako na usome tena
> `azd ai agent optimize --help` kabla ya kutegemea bendera fulani. Kila uendeshaji **hutumia miundo yako na
> wakala wako**, kwa hiyo hutoza gharama.

> **Mambo yaliyothibitishwa katika hazina hii.** Imeendeshwa moja kwa moja tarehe 10 Desemba 2026 kwa kutumia `azd` 1.40.2 na
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (bendera za moja kwa moja, `gpt-5.1` kwa miundo yote miwili
> miundo, watahiniwa 2), `status`, `status --candidate`, `list`, `download`, `apply`,
> kusambaza upya pamoja na kuomba wakala aliyeshinda, na amri za kusafisha (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Haijathibitishwa kwa uendeshaji wa moja kwa moja:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, na `cancel` kwenye kazi inayoendelea
> (kughairi kazi iliyokamilika husababisha hitilafu). Majaribio ya nje ya mtandao hukagua amri, bendera na faili za sampuli.

## Malengo ya kujifunza

Kufikia mwisho wa somo hili utaweza:

- Kueleza kile ambacho kiboresha wakala hubadilisha (maelekezo, maelezo ya zana, modeli) na kile ambacho
  hakibadilishi kamwe (msimbo wako, mantiki ya zana, aina za vigezo).
- Kuandaa wakala unaopangishwa ili **uwe tayari kwa optimizer** kwa kutumia `load_config()` na folda ya `.agent_configs/baseline/` .
- Kuandika seti ndogo ya data ya tathmini yenye vigezo vya kiwango cha kazi na kuendesha mzunguko: msingi, seti ya data,
  mtathmini, lengo, watahiniwa, hali, kutumia au kusambaza, kupakua, kughairi na kuorodhesha.
- Kusoma jedwali la matokeo na kuamua ikiwa ongezeko la alama ni la kweli.
- Kuchagua kati ya **kuboresha**, **kuhariri maelekezo mwenyewe** na **kuendesha tathmini ya Somo la 3**.

---

## Mahitaji ya awali

1. [Somo la 3](../lesson-3-agent-evals/README.md) (tathmini) na
   [Somo la 4](../lesson-4-agentdeployment/README.md) (ulisambaza wakala unaopangishwa kutoka kwenye chanzo).
2. Mradi wa Microsoft Foundry katika eneo ambako
   [mawakala wanaopangishwa wanapatikana](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Uboreshaji wa mawakala wanaopangishwa unapatikana kila mahali mawakala hao wanapopatikana, isipokuwa Norway East.
3. Majukumu: **Mtumiaji wa Foundry** kwenye mradi (ili kusambaza, kuomba na kuendesha uboreshaji). Kuunda
   mradi au usambazaji wa modeli kunahitaji jukumu la ziada la (Mmiliki, au Mchangiaji pamoja na jukumu la kukabidhi majukumu).
4. Usambazaji wa **`gpt-5.1` modeli** katika mradi. Somo hili huitumia kwa wakala, *modeli ya tathmini*
   (hupima majibu) na *modeli ya uboreshaji* (huandika watahiniwa). Tumia `gpt-5.1` kwa vyote vitatu.
   Angalia [ratiba ya kustaafishwa kwa modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   kabla ya kupanga kutumia modeli fulani.
5. Zana: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** na kiendelezi cha
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12 au toleo jipya zaidi.
6. **Gharama.** Uendeshaji mmoja wenye kazi 8, mtathmini 1 na watahiniwa 2 humtathmini wakala kwa kutumia
   (msingi 1 + watahiniwa 2) x mistari 8, na mwamuzi hupima kila jibu. Fomula ya makadirio ya Learn
   ipo katika [Gharama na matumizi ya tokeni za kiboresha wakala](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Makadirio wala kiasi kinachoonyeshwa kwenye portal si kikomo cha matumizi. Futa vitu unavyounda; (tazama
   [Kusafisha](#clean-up)).

> **Usalama kwanza.** Wakati wa uendeshaji, kiboresha wakala **hutumia zana za wakala wako kwa vitendo**, kwa kutumia
> ruhusa za wakala. Usiboreshe kamwe wakala ambaye zana zake huandika, hutuma au hufuta chochote katika
> mfumo halisi. Zana za somo hili husoma tu data ya kubuni iliyo kwenye kumbukumbu.

---

## 1. Kazi ya kiboresha (na visivyohusika nayo)

Unakipa kiboresha **usanidi wa msingi** (usanidi ambao wakala wako hupakia leo), **seti ya data**
(kazi zenye ukaguzi), **watathmini** (jinsi ya kupima) na **lengo**. Kisha huendesha mzunguko:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Hubadilisha | Hakibadilishi |
| --- | --- |
| **Maelekezo** (`instructions.md`) | Msimbo wako wa Python, mfumo au adapta ya upangishaji |
| **Maelezo ya zana** na maelezo ya vigezo (`tools.json`) | Mantiki ya zana, aina za vigezo, thamani chaguomsingi na sehemu zinazohitajika |
| **Ujuzi** (folda ya `skills/` , kwa mawakala wanaopangishwa pekee; haitumiki katika somo hili) | Data, vyanzo vya maarifa au miundombinu yako |
| **Modeli** (ikiwa tu utaipa usambazaji mwingine wa modeli ili itafute `--target-model`) | Seti ya data na watathmini |

Wakala wako huita `load_config()` wakati wa kuanza. Hakuna uendeshaji unaoendelea, hurudisha usanidi wa msingi; wakati wa
uendeshaji, huduma huelekeza *msimbo uleule* kwenye mtahiniwa, kwa hiyo huhitaji kuhariri msimbo ili kumjaribu.

### Aina gani ya wakala?

Muhtasari wa Learn unasema **mawakala wa prompt** huboreshwa kupitia portal ya Foundry (kwa kutumia kichupo cha **Optimize**
na) mawakala wanaopangishwa **kupitia Azure Developer CLI. Somo hili linatumia CLI, kwa hiyo lengwa ni** wakala mdogo
anayepangishwa **Mawakala wa prompt hawahitaji mabadiliko ya msimbo na portal huonyesha makadirio ya gharama**. kabla hujaituma, hivyo ni sababu nzuri ya kujaribu portal baadaye kwa wakala wa prompt
Mwongozo wa haraka: Boresha wakala wa prompt
([Boresha, hariri mwenyewe, au tathmini?](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Hali

| Tumia | Bado hujui kama wakala ni mzuri |
| --- | --- |
| Tathmini ya | Somo la 3 [kwanza. Kuboresha bila kuwa na usanidi wa msingi unaouamini ni kupoteza pesa.](../lesson-3-agent-evals/README.md) Hitilafu moja iliyo wazi |
| sauti isiyofaa, kanuni iliyokosekana (Hariri maelekezo mwenyewe. Ni haraka na bila malipo.) | Udhaifu mwingi mdogo katika kazi mbalimbali, au unataka kujaribu uandishi upya na modeli kadhaa kwa haki |
| Kiboresha: hupima kila mtahiniwa kwa kutumia seti ileile ya data. | Udhaifu unatokana na msimbo wa zana, data au urejeshaji |
| Rekebisha msimbo au data. Kiboresha hubadilisha tu kile ambacho modeli husoma. | Wakala tayari anapata alama karibu na ya juu zaidi |
| Hakuna cha kupata: Learn huita ongezeko lililo chini ya 0.03 "kelele". | 2. Sampuli: wakala dhaifu kimakusudi wa kuwakaribisha watumiaji |

---

## ni wakala mdogo anayepangishwa kwa kampuni ya kubuni

`onboarding-agent/` Contoso (. Ana zana tatu za)kusoma pekee
kutafuta wafanyakazi wenza, kutafuta njia ya kujifunza, kupata orodha ya ukaguzi (. Usanidi wake wa msingi ni dhaifu)kimakusudi ili kiboresha kiwe na kitu cha kurekebisha:
ndicho kiunganishi kizima:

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

`main.py` Kwa sababu maelekezo ya msingi yanasema "maneno kumi au machache", wakala hawezi kuorodhesha orodha ya ukaguzi au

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

kurudisha msimbo unaofanya kazi, kwa hiyo ukamilifu kulingana na kila kigezo cha
kazi `ground_truth` ni mdogo. Hilo ndilo pengo ambalo kiboresha huziba.

### Seti ya data

Seti ya data ni **JSONL**: kazi moja kwa kila mstari yenye kitambulisho cha kipekee `name`, `query`, na vigezo vya hiari vya kiwango cha kazi
`criteria` (kila kimoja kikiwa `name` pamoja na kigezo mahususi kinachoweza kupimwa `instruction`). Watathmini unaowachagua huendeshwa kwa kila
kazi; vigezo huongeza ukaguzi wa kila kazi.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Weka kazi 3 hadi 10 unapojifunza. Jumuisha hali za ukingoni (mada isiyojulikana, ombi lisilo ndani ya wigo
la), kwa kuwa hapo ndipo maelekezo dhaifu hushindwa.

---

## 3. Mazoezi ya vitendo

Endesha kila kitu kutoka `lesson-9-agent-optimizer`. Tumia jina la wakala **jipya na la kipekee**. Mawakala wa Foundry
ni wa kipekee kwa jina ndani ya mradi, kwa hiyo kutumia jina tena huunda toleo jipya la wakala huyo.

### Hatua ya 1. Unda mradi wa azd na usambaze usanidi wa msingi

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

*Kilichoonekana: wakala wa msingi hujibu kwa ufupi, kwa maneno kumi au machache.*

> Ikiwa `init` inasema hujaingia au inajaribu kuiga kiolezo kutoka GitHub, iendeshe ndani ya
> hazina ya git (nakala yako ya kozi hii) na ujaribu tena; kwa kutumia `--debug` ilitufanyia kazi
> wakati amri ya kawaida haikufanya kazi. Hili lilikuwa tatizo la kuingia lisilotabirika katika mazingira yetu, si tabia iliyoandikwa kwenye nyaraka.

### Hatua ya 2. Endesha kiboresha

Njia rahisi zaidi ni kupitisha seti ya data na watathmini moja kwa moja. `builtin.task_adherence` huhukumu
kama wakala alifanya kile kilichoombwa; `builtin.response_completeness` hulinganisha kila jibu na
la mstari `ground_truth`, jambo linalodhihirisha msingi wenye majibu mafupi mno.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Bendera | Maana |
| --- | --- |
| `--dataset` | Faili ya JSONL ya ndani, au seti ya data iliyosajiliwa kama `name:version`. |
| `--evaluator` | Mtathmini uliojengewa ndani au maalum. Rudia bendera ili kuongeza wengine. |
| `--eval-model` | Modeli inay **opima** majibu. |
| `--optimize-model` | Modeli inay **oandika** watahiniwa (`gpt-5.1` katika kozi hii). Inahitajika. |
| `--goal` | `improve_quality` (chaguomsingi) au `reduce_cost`. |
| `--max-candidates` | Idadi ya watahiniwa wa kuzalisha. Learn: 2 huchukua takriban dakika 5 hadi 10; chaguomsingi ni 5. |
| `--target-model` | Usambazaji mwingine wa modeli wa kutafuta kama modeli ya kutoa huduma. Itumie pamoja na `--goal reduce_cost`. Modeli inayofanana na modeli ya sasa ya wakala huondolewa. |
| `--no-wait` | Wasilisha na urudishe kitambulisho cha operesheni badala ya kusubiri. |

> `azd` 1.40.2 yenye `azure.ai.agents` 1.3.1 **hukataa wakala wa zamani `eval.yaml`**. Ikiwa
> madokezo ya zamani yanaitaja, unda tathmini kwa kutumia `azd ai eval init` (tazama
> [Unda seti ya data ya tathmini na watathmini](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> na upitishe `--eval <name>`, au tumia `--config` pamoja na faili ya ombi la uboreshaji.

### Hatua ya 3. Fuatilia uendeshaji

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Uendeshaji wa watahiniwa 2 kwa kazi 8 huchukua takriban dakika 8 hadi 16. Mtahiniwa anaweza kuonyesha `-`
ikiwa utafutaji utakwama kabla ya kumaliza uthibitishaji; uendeshaji bado hufaulu.

### Hatua ya 4. Kagua mtahiniwa

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Hatua ya 5. Tumia mshindi, kagua tofauti, sambaza upya

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` huandika mtahiniwa kwenye `.agent_configs/<candidate-id>/` na `azd deploy` huisambaza.
`azd ai agent optimize deploy --candidate <candidate-id>` huunda toleo moja kwa moja kupitia
API bila kugusa faili zako. Learn inapendekeza `apply` kisha `deploy` kwa chochote zaidi ya
jaribio la haraka, kwa sababu mabadiliko yanaweza kukaguliwa na yanakuwa kwenye udhibiti wa matoleo ya chanzo.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Hatua ya 6. Linganisha matokeo ya msingi na yaliyoboreshwa

Omba jibu la swali lilelile tena na ulilinganishe na Hatua ya 1.

### Hatua ya 7. Dhibiti uendeshaji

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` hufanya kazi tu wakati kazi imepangwa foleni au inaendelea. `download` hupakua faili ambayo mtahiniwa
hutaja (kwa mfano ripoti ya uchanganuzi wa ufuatiliaji); pata njia kutoka kwenye
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Soma matokeo

Uendeshaji halisi kutoka kwenye uthibitishaji (kazi 8, watathmini 2, `--max-candidates 2`, takriban dakika 16):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Jinsi ya kuyasoma:

- Alama ni mchanganyiko wa thamani kuanzia 0.0 hadi 1.0. Learn huchukulia ongezeko lolote lililo chini ya 0.03 kuwa kelele. Ongezeko hili
  (+0.28) ni kubwa, lakini linatokana na **kazi 8**, kwa hivyo lichukulie kama ishara, si uthibitisho.
- **Gharama kwa kila kazi** ni muhimu. Mshindi hugharimu takriban mara 2.7 zaidi kwa kila kazi kuliko msingi.
- **Kagua tofauti kabla ya kusambaza.** Maelekezo yaliyoshinda yalikua kutoka mstari mmoja hadi takriban mistari 66
  na majina pamoja na majibu yaliyonukuliwa kutoka kwenye seti ya data. Huku ni **kuzoea kupita kiasi seti yako ya majaribio**.
  Jaribu tena agent iliyotumika kwa kazi ambazo kiboreshaji hakijawahi kuziona (faili iliyotengwa, au tathmini ya Somo la 3
  tathmini) kabla ya kuisambaza.
- Ikiwa kila mgombea atapata alama chini ya msingi, usimsambaze. Hilo ni matokeo halali.
- Ikiwa msingi tayari una alama 1.0, kazi hukoma mapema ("wagombea wote tayari wanapata
  alama kamili"). Majaribio mawili ya uthibitishaji yalionyesha hili: msingi ambao tayari unakidhi masharti ya hakimu
  hauachi chochote ambacho kiboreshaji kinaweza kuboresha, kwa hivyo fanya seti ya data iwe ngumu zaidi au ruka uboreshaji.

Matokeo ya vitendo kutoka kwenye uthibitishaji:

- `builtin.task_adherence` peke yake ilipata alama 1.0 kwa msingi mfupi, kwa sababu agent kweli ilifuata maagizo yake
  yenyewe. Kuongeza `builtin.response_completeness` pamoja na `ground_truth` kwa kila safu ndiko
  kulikofichua udhaifu. Chagua wakadiriaji wanaopima jambo unalotaka kuboresha.
- Katika matokeo yaliyopakuliwa ya kila kazi, sababu za hukumu hazikutaja
  `criteria`ya kiwango cha kazi, kwa hivyo usizitegemee pekee; tumia `ground_truth` na wakadiriaji.
- Mgombea wa zana pekee katika jaribio moja alipata alama ya chini kuliko msingi. Wagombea wanaweza kuwa wabaya zaidi.
- `apply` huandika `.agent_configs/<candidate>/`, folda ya `baseline_opt_<job>` chelezo, na huweka
  `OPTIMIZATION_CANDIDATE_ID` chini ya huduma `env` kwenye `azure.yaml`, ambako ndiko
  `load_config()` huchagua mgombea baada ya `azd deploy <service-name>`.
- CLI huandika upya `metadata.yaml` kwa kutumia ufunguo `tool_file` (umoja).
- `azd ai agent init` iliandika endpoint ya mradi wako kwenye `azure.yaml`; usiweke faili hiyo kwenye udhibiti wa matoleo ya chanzo.

---

## Kusafisha

Uendeshaji wa kiboreshaji huacha rasilimali kwenye mradi wako. Zifute ukimaliza:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Iendeshe kutoka kwenye folda ya mradi wa azd. `<service-name>` ndio ufunguo ulio chini ya `services:` kwenye `azure.yaml`,
ambayo inaweza kutofautiana na ile ya agent iliyosambazwa `name:`. azd hukataa jina la agent ambalo si pia jina la
huduma. Hifadhi `--force` baada ya agent kuitwa: bila hiyo huduma inaweza kujibu kwa
HTTP 409 kwa sababu vipindi huzuia ufutaji.

Agent si kitu pekee kinachoundwa. Kila kazi pia husajili **tathmini**
(`agent_optimization_eval_...`), `opt-inline-...` **seti ya data**, moja na `eval-data-<timestamp>`
seti ya data kwa kila uendeshaji wa tathmini. Katika uthibitishaji wa somo hili, kazi tatu ziliacha tathmini 3 na
seti za data 43 (uendeshaji 40 wa tathmini). Amri za tathmini hutoka kwenye kiendelezi cha `azure.ai.evaluations`
na amri za seti ya data hutoka kwenye kiendelezi tofauti cha `azure.ai.dataset` . Vyote viwili ni
**Beta**, na kifurushi cha `microsoft.foundry` hakijumuishi chochote kati ya hivyo. Visakinishe, kisha futa
vilivyosalia kutoka kwenye folda ya mradi wa azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Kufuta tathmini huondoa uendeshaji wake lakini hakuondoi seti zake za data, kwa hivyo futa vyote viwili. Kiambishi awali cha `eval-data-`
pia hutumiwa kwa seti za data zinazoachwa na mitiririko mingine ya `azd ai eval` kazi, kwa mfano katika
[Somo la 13](../lesson-13-agent-cicd/README.md), kwa hivyo fungua seti ya data na uangalie safu zake pamoja na muda wa kuundwa
kabla ya kufuta kwa kutumia kiambishi awali. Hakuna amri ya `optimize delete` katika 1.3.1, kwa hivyo kazi hubaki kwenye
`optimize list` historia.

---

## Utatuzi wa matatizo

| Dalili | Sababu inayowezekana | Suluhisho |
| --- | --- | --- |
| `optimize` inarudisha HTTP 400 | Usajili hauruhusiwi kwa toleo la hakikisho | Omba ufikiaji kwa mtu wako wa mawasiliano wa Microsoft (Learn). |
| `legacy optimization/eval configuration is not supported` | Agent ya zamani `eval.yaml` au faili ya `--config` iliyo na ufunguo wa kiwango cha juu wa `agent` tumia | bendera, `--eval`, au faili ya sasa ya ombi la uboreshaji. |
| `a dataset is required` / `at least one evaluator is required` | Hakuna `--dataset` au `--evaluator` | Pitisha vyote viwili. |
| `optimization_model ... required` | Hakuna `--optimize-model` | Pitisha modeli iliyosambazwa. `gpt-5.1` modeli. |
| Hakuna usanidi uliopatikana wakati wa kuanzisha | `.agent_configs/baseline` haijasambazwa | Weka folda kando ya `main.py` na nje ya `.agentignore`. |
| Kazi imekwama | Tatizo la huduma | `azd ai agent optimize cancel <operation-id>` na ujaribu tena. |
| HTTP 429 | Kiwango cha pamoja cha matumizi ya modeli | Subiri kisha ujaribu tena; tumia safu na wagombea wachache. |

---

## Vyanzo

- [Kiboreshaji cha agent ni nini?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Fanya agent yako iwe tayari kwa kiboreshaji](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Boresha maelekezo, ujuzi, zana na modeli za agent](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Unda seti ya data ya tathmini na wakadiriaji](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Gharama na matumizi ya tokeni ya kiboreshaji cha agent](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Mwongozo wa haraka: Boresha agent iliyopangishwa](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Hatua zinazofuata

- Rudi kwenye [Somo la 3: Tathmini za agent](../lesson-3-agent-evals/README.md) ili kuunda wakadiriaji imara zaidi.
- Endelea hadi [Somo la 12: Ufuatiliaji wa uzalishaji](../lesson-12-production-monitoring/README.md) ili kufuatilia agent iliyoboreshwa kwenye mazingira ya uzalishaji.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->