# Somo la 9: Boresha wakala wako kwa Agent Optimizer (hakiki)

Katika [Somo la 3](../lesson-3-agent-evals/README.md) ulipima wakala. Sasa unamruhusu Microsoft
Foundry **kuuboresha kwa ajili yako**. Kipengele cha **agent optimizer** huendesha wakala wako dhidi ya seti ndogo ya majaribio,
hukadiria majibu, hupendekeza usanidi bora, hukadiria na hizo pia, na kukuambia ni upi umeshinda.
Unakagua mshindi, unautumia, kisha unasambaza upya.

> **Hakiki.** Agent optimizer na amri ya `azd ai agent optimize` zinapatikana katika **hakiki**
> (Microsoft Learn ilikaguliwa tarehe 10 Desemba 2026). Kwako hii inamaanisha: amri, bendera na matokeo vinaweza
> kubadilika kati ya matoleo, na
> [Masharti ya Ziada ya Matumizi kwa Hakiki za Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> yanatumika, na huenda usajili wako ukahitaji kuidhinishwa kwa matumizi yake (Learn inaorodhesha hitilafu ya HTTP 400 kwenye
> `optimize` kama “usajili haupo kwenye orodha ya ruhusa”). Funga matoleo ya zana zako na usome tena
> `azd ai agent optimize --help` kabla ya kutegemea bendera fulani. Kila uendeshaji **huita modeli zako na
> wakala wako**, kwa hiyo utatozwa.

> **Kilichothibitishwa katika hazina hii.** Imeendeshwa moja kwa moja tarehe 10 Desemba 2026 kwa kutumia `azd` 1.40.2 na
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (bendera za moja kwa moja, `gpt-5.1` kwa
> modeli zote mbili, wagombea 2), `status`, `status --candidate`, `list`, `download`, `apply`,
> kusambaza mshindi upya na kumwita, pamoja na amri za kusafisha (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Hakukuthibitishwa kwa uendeshaji wa moja kwa moja:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, na `cancel` kwenye kazi inayoendelea
> (kughairi kazi iliyokamilika kunarudisha hitilafu). Majaribio ya nje ya mtandao hukagua amri, bendera na faili za sampuli.

## Malengo ya kujifunza

Mwisho wa somo hili utaweza:

- Kueleza kile ambacho agent optimizer hubadilisha (maelekezo, maelezo ya zana, modeli) na kile ambacho
  haibadilishi kamwe (msimbo wako, mantiki ya zana, aina za vigezo).
- Kuandaa wakala uliopangishwa ili **uwe tayari kwa optimizer** kwa kutumia `load_config()` na folda ya `.agent_configs/baseline/` .
- Kuandika seti ndogo ya data ya tathmini yenye vigezo vya kiwango cha kazi na kuendesha mzunguko: msingi, seti ya data,
  kitathmini, lengo, wagombea, hali, kutumia au kusambaza, kupakua, kughairi na kuorodhesha.
- Kusoma jedwali la matokeo na kuamua kama ongezeko la alama ni la kweli.
- Kuchagua kati ya **kuboresha**, **kuhariri maelekezo wewe mwenyewe** na **kuendesha tathmini ya Somo la 3**.

---

## Mahitaji ya awali

1. [Somo la 3](../lesson-3-agent-evals/README.md) (tathmini) na
   [Somo la 4](../lesson-4-agentdeployment/README.md) (ulisambaza wakala uliopangishwa kutoka kwenye msimbo chanzo).
2. Mradi wa Microsoft Foundry katika eneo ambako
   [mawakala waliopangishwa wanapatikana](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Uboreshaji wa mawakala waliopangishwa unapatikana kila mahali ambako mawakala waliopangishwa wanapatikana, isipokuwa Norway East.
3. Majukumu: **Foundry User** kwenye mradi (kwa ajili ya kusambaza, kuita na kuendesha maboresho). Kuunda
   mradi au usambazaji wa modeli kunahitaji zaidi ya (Owner, au Contributor pamoja na jukumu la kukabidhi majukumu).
4. Usambazaji wa **`gpt-5.1` modeli** katika mradi. Somo hili linaitumia kwa wakala, *modeli ya tathmini*
   (hukadiria majibu) na *modeli ya uboreshaji* (huandika wagombea). Tumia `gpt-5.1` kwa vyote vitatu.
   Angalia [ratiba ya kustaafu kwa modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   kabla ya kupanga kwa kutegemea modeli fulani.
5. Zana: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** na kiendelezi cha
   **`azure.ai.agents` 1.3.1** cha (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Gharama.** Uendeshaji mmoja wenye kazi 8, kitathmini 1 na wagombea 2 humtathmini wakala kwa
   (msingi 1 + wagombea 2) x safu 8, na mwamuzi hukadiria kila jibu. Fomula ya makadirio ya Learn
   ipo katika [Gharama na matumizi ya tokeni ya agent optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Makadirio wala takwimu za portal si kikomo cha matumizi. Futa vitu ulivyounda (tazama
   [Kusafisha](#clean-up)).

> **Usalama kwanza.** Wakati wa uendeshaji, optimizer **huita zana za wakala wako kwa vitendo**, kwa kutumia
> ruhusa za wakala. Usiboreshe kamwe wakala ambaye zana zake huandika, hutuma au hufuta chochote katika
> mfumo halisi. Zana za somo hili husoma tu data ya kubuni iliyohifadhiwa kwenye kumbukumbu.

---

## 1. Kazi ya optimizer (na isiyofanywa nayo)

Unaipa optimizer **usanidi msingi** (usanidi ambao wakala wako hupakia kwa sasa), **seti ya data**
(kazi zenye ukaguzi), **vitathmini** (jinsi ya kukadiria) na **lengo**. Kisha hurudia mzunguko huu:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Hubadilisha | Haibadilishi |
| --- | --- |
| **Maelekezo** (`instructions.md`) | Msimbo wako wa Python, mfumo au adapta ya upangishaji |
| **Maelezo ya zana** na maelezo ya vigezo (`tools.json`) | Mantiki ya zana, aina za vigezo, thamani chaguomsingi na sehemu zinazohitajika |
| **Ujuzi** (folda ya `skills/` , kwa mawakala waliopangishwa pekee; haitumiki katika somo hili) | Data yako, vyanzo vya maarifa au miundombinu |
| **Modeli** (ikiwa tu utampa usambazaji mwingine wa kutafuta `--target-model`) | Seti ya data na vitathmini |

Wakala wako huita `load_config()` wakati wa kuanza. Hakuna uendeshaji unaoendelea, hurudisha usanidi msingi; wakati wa
uendeshaji, huduma huelekeza *msimbo uleule* kwenye mgombea, kwa hiyo huhariri msimbo kamwe ili kujaribu mgombea.

### Aina ipi ya wakala?

Muhtasari wa Learn unasema kwamba **mawakala wa prompt** huboreshwa kupitia portal ya Foundry (kwenye kichupo cha **Optimize**
na) kwamba **mawakala waliopangishwa** huboreshwa kupitia Azure Developer CLI. Somo hili linatumia CLI, kwa hiyo lengo ni
wakala mdogo **aliyepangishwa**. Mawakala wa prompt hawahitaji mabadiliko ya msimbo na portal huonyesha makadirio ya gharama
kabla ya kutuma ombi, jambo ambalo ni sababu nzuri ya kujaribu portal kwa wakala wa prompt baadaye
([Mwongozo wa haraka: Boresha wakala wa prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Kuboresha, kuhariri mwenyewe, au kutathmini?

| Hali | Tumia |
| --- | --- |
| Bado hujui kama wakala ni mzuri | Tathmini ya [Somo la 3](../lesson-3-agent-evals/README.md) kwanza. Kuboresha bila msingi unaouamini ni kupoteza pesa. |
| Hitilafu moja iliyo wazi (toni isiyofaa, kanuni inayokosekana) | Hariri maelekezo mwenyewe. Ni haraka na bila malipo. |
| Udhaifu mwingi mdogo katika kazi mbalimbali, au unataka kujaribu uandishi upya na modeli kadhaa kwa usawa | Optimizer: hujaribu kila mgombea kwenye seti ileile ya data. |
| Udhaifu uko kwenye msimbo wa zana, data au urejeshaji | Rekebisha msimbo au data. Optimizer hubadilisha tu kile ambacho modeli husoma. |
| Wakala tayari anapata alama karibu na kiwango cha juu | Hakuna cha kupata: Learn huchukulia ongezeko la chini ya 0.03 kuwa “kelele”. |

---

## 2. Sampuli: wakala wa uanzishaji aliye dhaifu kimakusudi

`onboarding-agent/` ni wakala mdogo aliyepangishwa wa kampuni ya kubuni (Contoso). Ana zana tatu za
kusoma tu (kutafuta wafanyakazi wenzake, kutafuta njia ya kujifunza, kupata orodha ya ukaguzi). Msingi wake una udhaifu wa
makusudi ili optimizer iwe na kitu cha kurekebisha:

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

`main.py` ndiyo muunganisho wote:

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

Kwa kuwa maelekezo ya msingi yanasema “maneno kumi au chini ya hapo”, wakala hawezi kuorodhesha vipengee vya ukaguzi au
kurudisha msimbo unaofanya kazi, kwa hiyo ukamilifu kulingana na kila `ground_truth` kazi uko chini. Hilo ndilo pengo ambalo optimizer hufunga.

### Seti ya data

Seti ya data ni **JSONL**: kazi moja kwa kila mstari yenye `name`ya kipekee, `query`na vigezo vya kiwango cha kazi vya hiari
`criteria` (kila kimoja kikiwa `name` pamoja na kigezo mahususi kinachoweza kupimwa `instruction`). Vitathmini unavyochagua huendeshwa kwa kila
kazi; vigezo huongeza ukaguzi kwa kila kazi.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Iweke kwenye kazi 3 hadi 10 unapojifunza. Jumuisha hali za pembeni (mada isiyojulikana, ombi lisilo ndani ya wigo
la), kwa sababu hapo ndipo maelekezo dhaifu hushindwa.

---

## 3. Mazoezi ya vitendo

Endesha kila kitu kutoka `lesson-9-agent-optimizer`. Tumia jina la wakala **jipya na la kipekee**. Mawakala wa Foundry
huwa na majina ya kipekee ndani ya mradi, kwa hiyo kutumia tena jina huunda toleo jipya la wakala huyo.

### Hatua ya 1. Unda mradi wa azd na usambaze usanidi msingi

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

*Kilichoonekana: wakala wa msingi hujibu kwa ufupi, kwa maneno kumi au chini ya hapo.*

> Ikiwa `init` inasema kuwa hujaingia au inajaribu kuiga kiolezo kutoka GitHub, iendeshe ndani ya
> hazina ya git (nakala yako ya kozi hii) na ujaribu tena; kwa kutumia `--debug` ilifanikiwa kwetu wakati
> mwito wa kawaida haukufanikiwa. Hili lilikuwa tatizo lisilotabirika la kuingia katika mazingira yetu, si tabia iliyoandikwa kwenye nyaraka.

### Hatua ya 2. Endesha optimizer

Njia rahisi zaidi hupitisha seti ya data na vitathmini moja kwa moja. `builtin.task_adherence` hukagua
kama wakala alifanya kile alichoombwa; `builtin.response_completeness` hulinganisha kila jibu na
ya safu husika `ground_truth`, jambo linalofichua kuwa usanidi msingi una majibu mafupi mno.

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
| `--evaluator` | Kitathmini kilichojengewa ndani au maalum. Rudia bendera ili kuongeza vingine. |
| `--eval-model` | Modeli inayokadiria **alama za** majibu. |
| `--optimize-model` | Modeli inayoandika **wagombea** wa (`gpt-5.1` kozi hii). Inahitajika. |
| `--goal` | `improve_quality` (chaguomsingi) au `reduce_cost`. |
| `--max-candidates` | Idadi ya wagombea wa kuzalisha. Learn: 2 huchukua takriban dakika 5 hadi 10; chaguomsingi ni 5. |
| `--target-model` | Usambazaji mwingine wa kutafuta kama modeli ya kutoa huduma. Itumie pamoja na `--goal reduce_cost`. Modeli inayofanana na ile ya sasa ya wakala huondolewa. |
| `--no-wait` | Wasilisha na urudishe kitambulisho cha operesheni badala ya kusubiri. |

> `azd` Toleo 1.40.2 pamoja na `azure.ai.agents` 1.3.1 **hukataa wakala wa zamani `eval.yaml`**. Ikiwa
> maelezo yako ya zamani yanaitaja, unda tathmini ukitumia `azd ai eval init` (tazama
> [Unda seti ya data ya tathmini na vitathmini](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> kisha upitishe `--eval <name>`, au tumia `--config` pamoja na faili ya ombi la uboreshaji.

### Hatua ya 3. Fuatilia uendeshaji

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Uendeshaji huchukua takriban dakika 8 hadi 16 kwa wagombea 2 kwenye kazi 8. Mgombea anaweza kuonyesha `-`
ikiwa utafutaji utakwama kabla ya kukamilisha uthibitishaji; uendeshaji bado hufaulu.

### Hatua ya 4. Kagua mgombea

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Hatua ya 5. Tumia mshindi, kagua tofauti, sambaza upya

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` huandika mgombea kwenye `.agent_configs/<candidate-id>/` na `azd deploy` huisambaza.
`azd ai agent optimize deploy --candidate <candidate-id>` huunda toleo moja kwa moja kupitia
API bila kugusa faili zako. Learn inapendekeza `apply` kisha `deploy` kwa chochote kinachozidi
jaribio la haraka, kwa sababu mabadiliko hayo yanaweza kukaguliwa na huwa kwenye udhibiti wa matoleo ya msimbo.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Hatua ya 6. Linganisha msingi na ulioboreshwa

Iite tena kwa swali lilelile na ulinganishe na Hatua ya 1.

### Hatua ya 7. Simamia uendeshaji

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` hufanya kazi tu wakati kazi iko kwenye foleni au inaendelea. `download` hupata faili ambayo mgombea
ametangaza (kwa mfano ripoti ya uchanganuzi wa ufuatiliaji); pata njia za faili kutoka
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Soma matokeo

Uendeshaji halisi kutoka kwenye uthibitishaji (kazi 8, vitathmini 2, `--max-candidates 2`, takriban dakika 16):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Jinsi ya kuyasoma:

- Alama ni kipimo-jumuishi kati ya 0.0 na 1.0. Learn huchukulia ongezeko chini ya 0.03 kuwa kelele. Ongezeko hili
  (+0.28) ni kubwa, lakini limepatikana kwenye **majukumu 8**, kwa hiyo lichukulie kama ishara, si uthibitisho.
- **Gharama kwa kila jukumu** ni muhimu. Mshindi hugharimu takriban mara 2.7 zaidi kwa kila jukumu kuliko kiwango cha msingi.
- **Kagua tofauti kabla ya kusambaza.** Maelekezo yaliyoshinda yalikua kutoka mstari mmoja hadi takriban mistari 66
  na majina na majibu yaliyonukuliwa kutoka kwenye seti ya data. Huo ni **uendanishaji kupita kiasi kwa seti yako ya majaribio**.
  Jaribu tena wakala uliotumia kwenye majukumu ambayo kiboreshaji hakijawahi kuyaona (faili iliyotengwa, au tathmini ya Somo la 3
  ya) kabla ya kuisambaza.
- Ikiwa kila toleo litapata alama chini ya kiwango cha msingi, usilisambaze. Hilo ni tokeo halali.
- Wakati kiwango cha msingi tayari kinapata alama 1.0, kazi husimama mapema ("matoleo yote tayari yanapata alama
  kamili"). Majaribio mawili ya uthibitishaji yalionyesha hili: kiwango cha msingi ambacho tayari kinakidhi masharti ya hakimu
  hakiupi kiboreshaji chochote cha kuboresha, kwa hiyo fanya seti ya data iwe ngumu zaidi au ruka uboreshaji.

Matokeo ya vitendo kutoka kwenye uthibitishaji:

- `builtin.task_adherence` peke yake ilipata alama 1.0 kwa kiwango cha msingi kifupi, kwa sababu wakala ulifuata
  maelekezo yake yenyewe. Kuongeza `builtin.response_completeness` pamoja na `ground_truth` kwa kila mstari ndiko
  kulikofichua udhaifu. Chagua vitathmini vinavyopima kile unachotaka kuboresha.
- Katika matokeo yaliyopakuliwa ya kila jukumu, sababu za hakimu hazikutaja kiwango cha jukumu
  `criteria`, `ground_truth` na vitathmini.
- Toleo lililotumia zana pekee lilipata alama chini ya kiwango cha msingi katika jaribio moja. Matoleo yanaweza kuwa mabaya zaidi.
- `apply` huandika `.agent_configs/<candidate>/`, folda ya `baseline_opt_<job>` chelezo, na huweka
  `OPTIMIZATION_CANDIDATE_ID` chini ya huduma `env` katika `azure.yaml`, ambavyo ndivyo
  `load_config()` huchagua toleo baada ya `azd deploy <service-name>`.
- CLI huandika upya `metadata.yaml` kwa kutumia ufunguo `tool_file` (umoja).
- `azd ai agent init` iliandika sehemu ya mwisho ya mradi wako kwenye `azure.yaml`; usiweke faili hiyo kwenye udhibiti wa matoleo.

---

## Usafishaji

Uendeshaji wa kiboreshaji huacha rasilimali kwenye mradi wako. Zifute ukimaliza:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Iendeshe kutoka kwenye folda ya mradi wa azd. `<service-name>` ndilo jina muhimu chini ya `services:` katika `azure.yaml`,
ambalo linaweza kutofautiana na la wakala uliosambazwa `name:`. azd hukataa jina la wakala ambalo pia si jina la
huduma. Hifadhi `--force` baada ya wakala kuitwa: bila hilo huduma inaweza kujibu
HTTP 409 kwa sababu vipindi huzuia ufutaji.

Wakala si kitu pekee kinachoundwa. Kila kazi pia husajili **tathmini**
(`agent_optimization_eval_...`), moja `opt-inline-...` **seti ya data**, na moja `eval-data-<timestamp>`
ya kila uendeshaji wa tathmini. Katika uthibitishaji wa somo hili, kazi tatu ziliacha tathmini 3 na
seti za data 43 (uendeshaji wa tathmini 40). Amri za tathmini hutoka kwenye kiendelezi cha `azure.ai.evaluations`
na amri za seti ya data hutoka kwenye kiendelezi tofauti cha `azure.ai.dataset` . Vyote ni
**Beta**, na `microsoft.foundry` kifurushi hakijumuishi chochote kati ya hivyo. Visakinishe, kisha futa vilivyosalia
kutoka kwenye folda ya mradi wa azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Kufuta tathmini huondoa uendeshaji wake lakini si seti zake za data, kwa hiyo futa vyote viwili. Kiambishi awali cha `eval-data-`
pia hutumika kwa seti za data ambazo `azd ai eval` mifumo ya kazi huacha, kwa mfano katika
[Somo la 13](../lesson-13-agent-cicd/README.md), kwa hiyo fungua seti ya data na ukague safu zake na muda wa kuundwa
kabla ya kuifuta kwa kutumia kiambishi awali. Hakuna amri ya `optimize delete` katika toleo la 1.3.1, kwa hiyo kazi hubaki kwenye
`optimize list` historia.

---

## Utatuzi wa matatizo

| Dalili | Sababu inayowezekana | Suluhisho |
| --- | --- | --- |
| `optimize` hurejesha HTTP 400 | Usajili hauruhusiwi kwa toleo la hakikisho | Omba ufikiaji kutoka kwa mwakilishi wako wa Microsoft (Learn). |
| `legacy optimization/eval configuration is not supported` | Wakala wa zamani `eval.yaml` au faili ya `--config` yenye ufunguo wa kiwango cha juu `agent` tumia | Alama `--eval`, au faili ya sasa ya ombi la uboreshaji. |
| `a dataset is required` / `at least one evaluator is required` | Kukosekana kwa `--dataset` au `--evaluator` | Pitisha vyote viwili. |
| `optimization_model ... required` | Hakuna `--optimize-model` | Pitisha `gpt-5.1` iliyotumika. |
| Hakuna usanidi uliopatikana wakati wa kuwasha | `.agent_configs/baseline` haijasambazwa | Weka folda karibu na `main.py` na nje ya `.agentignore`. |
| Kazi imekwama | Tatizo la huduma | `azd ai agent optimize cancel <operation-id>` kisha ujaribu tena. |
| HTTP 429 | Kiwango cha pamoja cha matumizi ya modeli | Subiri kisha ujaribu tena; tumia safu na matoleo machache zaidi. |

---

## Vyanzo

- [Kiboreshaji cha wakala ni nini?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Fanya wakala wako uwe tayari kwa uboreshaji](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Boresha maelekezo, stadi, zana na modeli za wakala](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Unda seti ya data ya tathmini na vitathmini](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Gharama na matumizi ya tokeni ya kiboreshaji cha wakala](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Mwongozo wa haraka: Boresha wakala uliopangishwa](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Hatua zinazofuata

- Rudi kwenye [Somo la 3: Tathmini za wakala](../lesson-3-agent-evals/README.md) ili kuunda vitathmini bora zaidi.
- Nenda kwenye [Somo la 12: Ufuatiliaji wa uzalishaji](../lesson-12-production-monitoring/README.md) ili kufuatilia wakala ulioboreshwa katika mazingira ya uzalishaji.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->