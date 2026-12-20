# Aralin 9: I-optimize ang iyong agent gamit ang Agent Optimizer (preview)

Sa [Aralin 3](../lesson-3-agent-evals/README.md) sinukat mo ang isang agent. Ngayon, hahayaan mong
Foundry **pagandahin ito para sa iyo**. Ang **agent optimizer** ay nagpapatakbo sa iyong agent gamit ang maliit na test set,
binibigyan ng score ang mga sagot, nagmumungkahi ng mas mahuhusay na configuration, binibigyan din ng score ang mga iyon, at sinasabi sa iyo kung alin ang nanalo.
Susuriin mo ang napili, ilalapat ito, at muling ide-deploy.

> **Preview.** Nasa `azd ai agent optimize` ang command **preview**
> (Sinuri ng Microsoft Learn noong 10 Disyembre 2026). Para sa iyo, nangangahulugan ito na maaaring
> magbago ang mga command, flag, at output sa bawat release; nalalapat ang
> [Mga Karagdagang Tuntunin ng Paggamit para sa Mga Preview ng Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> at maaaring kailanganing payagang gamitin ito ang iyong subscription (Inililista ng Learn ang HTTP 400 sa
> `optimize` bilang “wala sa allow list ang subscription”). I-pin ang mga bersyon ng iyong mga tool at basahing muli ang
> `azd ai agent optimize --help` bago ka umasa sa isang flag. Sa bawat run, **tatawagin ang iyong mga modelo at ang iyong
> agent**, kaya magkakaroon ito ng mga singil.

> **Ano ang napatunayan sa repository na ito.** Live na pinatakbo noong 10 Disyembre 2026 gamit ang `azd` 1.40.2 at
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (mga direktang flag, `gpt-5.1` para sa dalawang
> modelo, 2 kandidato), `status`, `status --candidate`, `list`, `download`, `apply`, isang
> muling pag-deploy at pag-invoke sa napiling kandidato, at mga command para sa paglilinis (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Hindi live na napatunayan:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, at `cancel` sa isang tumatakbong job
> (nagbabalik ng error ang cancel kapag tapos na ang job). Sinusuri ng mga offline test ang mga command, flag, at sample file.

## Mga layunin sa pagkatuto

Sa pagtatapos ng araling ito, magagawa mong:

- Ipaliwanag kung ano ang binabago ng agent optimizer (mga instruction, paglalarawan ng tool, modelo) at kung ano ang
  hindi nito kailanman binabago (ang iyong code, lohika ng tool, at mga uri ng parameter).
- Gawing handa para sa **optimizer** ang isang naka-host na agent `load_config()` gamit ang `.agent_configs/baseline/` at isang folder.
- Sumulat ng maliit na evaluation dataset na may pamantayan sa antas ng gawain at patakbuhin ang proseso: baseline, dataset,
  evaluator, layunin, mga kandidato, status, paglalapat o pag-deploy, pag-download, pagkansela, at paglilista.
- Basahin ang talahanayan ng mga resulta at magpasya kung tunay ang pagtaas ng score.
- Pumili sa pagitan ng **pag-optimize**, **ikaw mismo ang mag-edit ng mga instruction** at **pagpapatakbo ng evaluation sa Aralin 3**.

---

## Mga paunang kinakailangan

1. [Aralin 3](../lesson-3-agent-evals/README.md) (mga evaluation) at
   [Aralin 4](../lesson-4-agentdeployment/README.md) (nag-deploy ka ng naka-host na agent mula sa source).
2. Isang proyekto sa Microsoft Foundry sa rehiyong may
   [mga naka-host na agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Available ang pag-optimize ng mga naka-host na agent saanman available ang mga ito, maliban sa Norway East.
3. Mga role: **Foundry User** sa proyekto (para mag-deploy, mag-invoke, at magpatakbo ng mga optimization)Ang paggawa ng
   proyekto o model deployment ay nangangailangan ng (Owner, o Contributor kasama ang role para sa pagtatalaga ng mga role).
4. Isang **`gpt-5.1` deployment** sa proyekto. Ginagamit ito sa araling ito para sa agent, sa *eval model*
   (na nagbibigay ng score sa mga sagot) at sa *optimization model* (na sumusulat ng mga kandidato). Gamitin ang `gpt-5.1` para sa tatlo.
   Tingnan ang [iskedyul ng pagretiro ng modelo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   bago ka magplano batay sa isang modelo.
5. Mga tool: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** at ang
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Gastos.** Sa isang run na may 8 gawain, 1 evaluator, at 2 kandidato, ine-evaluate ang agent sa
   (1 baseline + 2 kandidato) x 8 row, at binibigyan ng judge ng score ang bawat sagot. Nasa Learn ang pormula ng pagtatantiya
   sa [Gastos at paggamit ng token ng Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Hindi limitasyon sa paggastos ang tantya o ang halagang ipinapakita sa portal. Tanggalin ang ginawa mo (tingnan ang
   [Paglilinis](#clean-up)).

> **Kaligtasan muna.** Sa panahon ng run, **tunay na tinatawag ng optimizer ang mga tool ng iyong agent**, gamit ang
> mga pahintulot ng agent. Huwag kailanman mag-optimize ng agent na nagsusulat, nagpapadala, o nagtatanggal ng anuman sa isang
> tunay na system. Ang mga tool sa araling ito ay nagbabasa lamang ng kathang-isip na data na nasa memorya.

---

## 1. Ano ang ginagawa ng optimizer (at kung ano ang hindi nito ginagawa)

Ibibigay mo sa optimizer ang isang **baseline** (ang configuration na nilo-load ng iyong agent sa kasalukuyan), isang **dataset**
(na may mga gawain at pagsusuri), **mga evaluator** (kung paano bibigyan ng score) at isang **layunin**. Pagkatapos, paulit-ulit itong gagawa ng sumusunod:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Binabago nito ang | Hindi nito binabago ang |
| --- | --- |
| **Mga instruction** (`instructions.md`) | Iyong Python code, framework, o hosting adapter |
| **Mga paglalarawan ng tool** at mga paglalarawan ng parameter (`tools.json`) | Lohika ng tool, mga uri ng parameter, default, at kinakailangang field |
| **Mga skill** (isang `skills/` folder; para lang sa mga naka-host na agent at hindi ginagamit sa araling ito) | Iyong data, mga source ng kaalaman, o imprastraktura |
| **Modelo** (kung bibigyan mo lang ito ng iba pang deployment na mapagpipilian `--target-model`) | Ang dataset at mga evaluator |

Tinatawag ng iyong agent ang `load_config()` sa pagsisimula. Kapag walang aktibong run, ibinabalik nito ang baseline; habang may
run, itinuturo ng serbisyo ang *parehong code* sa isang kandidato, kaya hindi mo kailangang mag-edit ng code para subukan ito.

### Anong uri ng agent?

Ayon sa pangkalahatang-ideya ng Learn, ang **mga prompt agent** ay ino-optimize mula sa Foundry portal (sa **Optimize**
tab) at ang **mga naka-host na agent** ay ino-optimize mula sa Azure Developer CLI. CLI ang ginagamit sa araling ito, kaya ang target ay
isang maliit na **naka-host na agent**. Hindi kailangang baguhin ang code para sa mga prompt agent, at nagpapakita ang portal ng pagtatantiya ng gastos
bago ka magsumite; magandang dahilan ito para subukan ang portal sa ibang pagkakataon para sa isang prompt agent
([Quickstart: Pag-optimize ng prompt agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Mag-optimize, mag-edit nang mano-mano, o mag-evaluate?

| Sitwasyon | Gamitin ang |
| --- | --- |
| Hindi mo pa alam kung mahusay ang agent | Isang [evaluation sa Aralin 3](../lesson-3-agent-evals/README.md) muna. Sayang ang pera sa pag-optimize kung wala kang mapagkakatiwalaang baseline. |
| Isang malinaw na bug (maling tono, nawawalang tuntunin) | Ikaw mismo ang mag-edit ng mga instruction. Mas mabilis at libre ito. |
| Maraming maliliit na kahinaan sa iba’t ibang gawain, o gusto mong patas na sumubok ng ilang rewrite at modelo | Ang optimizer: sinusubok nito ang bawat kandidato sa iisang dataset. |
| Nasa code ng tool, data, o retrieval ang kahinaan | Ayusin ang code o data. Ang binabago lang ng optimizer ay ang binabasa ng modelo. |
| Halos pinakamataas na ang score ng agent | Walang mapapala: tinatawag ng Learn na “ingay” ang mga pagtaas na mas mababa sa 0.03. |

---

## 2. Ang sample: isang onboarding agent na sadyang mahina

`onboarding-agent/` ay isang maliit na naka-host na agent para sa isang kathang-isip na kumpanya (Contoso). Mayroon itong tatlong
tool na pangbasa lamang (para maghanap ng mga kasamahan, maghanap ng learning path, at kumuha ng checklist). Mahina ang baseline nito sa
layunin kaya may maaayos ang optimizer:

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

`main.py` ang buong integration:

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

Dahil sinasabi sa mga instruction ng baseline na “sampung salita o mas kaunti,” hindi mailista ng agent ang checklist o
makapagbalik ng gumaganang code, kaya mababa ang pagiging kumpleto nito ayon sa `ground_truth` bawat gawain. Iyan ang puwang na pinupunan ng optimizer.

### Ang dataset

Ang dataset ay **JSONL**: na may tig-isang gawain sa bawat linya at natatanging `name`, isang `query`, at mga opsyonal na
`criteria` (bawat isa ay isang `name` kasama ang tiyak at masusubok na `instruction`). Tumatakbo sa bawat gawain ang mga evaluator na pipiliin mo; nagdaragdag ang pamantayan ng mga pagsusuri para sa bawat gawain.
mga pamantayan para sa bawat gawain.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Limitahan ito sa 3 hanggang 10 gawain habang nag-aaral ka. Isama ang mga edge case (gaya ng hindi kilalang paksa o kahilingang wala sa saklaw
kahilingan), dahil dito pumapalya ang mahihinang instruction.

---

## 3. Aktuwal na pagsasanay

Patakbuhin ang lahat mula sa `lesson-9-agent-optimizer`. Gumamit ng **bago at natatanging pangalan ng agent**. Natatangi ang mga Foundry agent
ayon sa pangalan sa loob ng isang proyekto, kaya kung gagamitin mo uli ang pangalan, gagawa ito ng bagong bersyon ng agent na iyon.

### Hakbang 1. Gumawa ng azd project at i-deploy ang baseline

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

*Naobserbahan: maikli ang mga sagot ng baseline, sampung salita o mas kaunti.*

> Kung `init` sabihin nitong hindi ka naka-sign in o susubukan nitong mag-clone ng template mula sa GitHub, patakbuhin ito sa loob ng
> isang git repository (ang clone mo ng kursong ito) at subukan muli; gamit ang `--debug` nagtagumpay ito para sa amin nang
> hindi gumana ang simpleng pagtawag. Pabagu-bagong pag-sign in ito sa aming kapaligiran, hindi isang dokumentadong gawi.

### Hakbang 2. Patakbuhin ang optimizer

Sa pinakasimpleng anyo, direktang ipinapasa ang dataset at mga evaluator. `builtin.task_adherence` tumatasa
kung ginawa ng agent ang ipinagawa rito; `builtin.response_completeness` ikinukumpara
ang sagot sa bawat row sa `ground_truth`, kaya nalalantad kung masyadong maikli ang mga sagot ng baseline.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Flag | Kahulugan |
| --- | --- |
| `--dataset` | Isang lokal na JSONL file, o isang nakarehistrong dataset gaya ng `name:version`. |
| `--evaluator` | Isang built-in o custom na evaluator. Ulitin ang flag para magdagdag pa. |
| `--eval-model` | Ang modelong **nagbibigay ng score sa** mga sagot. |
| `--optimize-model` | Ang modelong **sumusulat ng** mga kandidato (`gpt-5.1` sa kursong ito). Kinakailangan. |
| `--goal` | `improve_quality` (default) o `reduce_cost`. |
| `--max-candidates` | Ilang kandidato ang bubuuin. Ayon sa Learn: humigit-kumulang 5 hanggang 10 minuto ang kailangan para sa 2; ang default ay 5. |
| `--target-model` | Iba pang deployment na hahanapan ng serving model. Gamitin ito kasama ng `--goal reduce_cost`. Inaalis ang modelong kapareho ng kasalukuyang modelo ng agent. |
| `--no-wait` | Isumite at ibalik ang operation ID sa halip na maghintay. |

> `azd` Ang 1.40.2 na may `azure.ai.agents` 1.3.1 **ay tumatanggi sa legacy agent `eval.yaml`**. Kung binabanggit ito sa
> mas lumang mga tala mo, gumawa ng evaluation gamit ang `azd ai eval init` (tingnan ang
> [Paggawa ng evaluation dataset at mga evaluator](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> at ipasa ang `--eval <name>`, o gamitin ang `--config` kasama ng optimization request file.

### Hakbang 3. Subaybayan ang run

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Tumatagal nang humigit-kumulang 8 hanggang 16 minuto ang run para sa 2 kandidato sa 8 gawain. Maaaring magpakita ang isang kandidato ng `-`
kung huminto ang paghahanap bago matapos ang validation; magtatagumpay pa rin ang run.

### Hakbang 4. Suriin ang isang kandidato

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Hakbang 5. Ilapat ang napili, suriin ang diff, at muling i-deploy

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` isinusulat ang kandidato sa `.agent_configs/<candidate-id>/` at `azd deploy` ide-deploy ito.
`azd ai agent optimize deploy --candidate <candidate-id>` direktang ginagawa ang bersyon sa pamamagitan ng
API nang hindi ginagalaw ang iyong mga file. Inirerekomenda ng Learn ang `apply` at pagkatapos ay `deploy` para sa anumang higit pa sa mabilisang
pagsubok, dahil masusuri na ang pagbabago at masusubaybayan sa source control.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Hakbang 6. Ihambing ang baseline at ang na-optimize na bersyon

I-invoke muli ang parehong tanong at ihambing sa Hakbang 1.

### Hakbang 7. Pamahalaan ang mga run

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` gagana lamang habang naka-queue o kasalukuyang tumatakbo ang isang job. `download` kumukuha ng file na
itinalaga ng kandidato (halimbawa, isang ulat ng trace analysis); kunin ang mga path mula sa
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Basahin ang mga resulta

Aktuwal na run mula sa validation (8 gawain, 2 evaluator, `--max-candidates 2`, humigit-kumulang 16 minuto):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Paano ito basahin:

- Ang score ay pinagsamang halaga mula 0.0 hanggang 1.0. Itinuturing ng Learn na ingay ang mga pagtaas na mas mababa sa 0.03. Ang pagtaas na ito
  (+0.28) ay malaki, pero nakabatay ito sa **8 gawain**, kaya ituring itong senyas, hindi patunay.
- **Gastos kada gawain** ay mahalaga. Mga 2.7 beses na mas mahal kada gawain ang nanalo kaysa sa baseline.
- **Suriin ang diff bago mo ito i-deploy.** Lumaki ang mga panalong tagubilin mula sa isang linya hanggang sa humigit-kumulang 66
  at may mga siniping pangalan at sagot na kinuha mula sa dataset. Isa itong **sobrang pag-angkop sa iyong test set**.
  Subuking muli ang inilapat na agent sa mga gawaing hindi nakita ng optimizer (isang nakalaang file, o isang pagsusuri sa Lesson 3
  pagsusuri) bago mo ito ilunsad.
- Kung mas mababa sa baseline ang score ng bawat kandidato, huwag itong i-deploy. Katanggap-tanggap na resulta iyon.
- Kapag 1.0 na ang score ng baseline, maagang matatapos ang proseso ("nakakakuha na ng
  perpektong score)ang lahat ng kandidato". Ipinakita ito ng dalawang validation run: walang maibibigay na pagbuti sa optimizer ang baseline na nakatutugon na sa pamantayan ng tagasuri
  kaya gawing mas mahirap ang dataset o laktawan ang pag-optimize.

Mga praktikal na natuklasan mula sa validation:

- `builtin.task_adherence` lang ang nakakuha ng score na 1.0 para sa maikli at payak na baseline, dahil sinunod naman ng agent ang sarili nitong
  tagubilin. Ang pagdaragdag ng `builtin.response_completeness` kasama ang `ground_truth` sa bawat row ang
  naglantad sa kahinaan. Pumili ng mga evaluator na sumusukat sa bagay na gusto mong pagbutihin.
- Sa mga na-download na resulta kada gawain, hindi binanggit sa mga paliwanag ng tagasuri ang antas ng gawain na
  `criteria`kaya huwag umasa sa mga iyon lamang; gamitin ang `ground_truth` at mga evaluator.
- Mas mababa ang score ng kandidatong tools-only kaysa sa baseline sa isang run. Maaaring mas masahol ang mga kandidato.
- `apply` sumusulat `.agent_configs/<candidate>/`, isang `baseline_opt_<job>` backup folder, at nagtatakda ng
  `OPTIMIZATION_CANDIDATE_ID` sa ilalim ng serbisyo `env` sa `azure.yaml`, na siyang paraan kung paano
  `load_config()` pinipili ang kandidato pagkatapos ng `azd deploy <service-name>`.
- Muling isinusulat ng CLI ang `metadata.yaml` gamit ang susi `tool_file` (isahan).
- `azd ai agent init` isinulat ang endpoint ng iyong proyekto sa `azure.yaml`; huwag isama ang file na iyon sa source control.

---

## Paglilinis

Nag-iiwan ng mga resource sa iyong proyekto ang mga run ng optimizer. Tanggalin ang mga ito kapag tapos ka na:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Patakbuhin ito mula sa folder ng proyekto ng azd. `<service-name>` ang susi ay nasa ilalim ng `services:` sa `azure.yaml`,
na maaaring iba sa `name:`ng naka-deploy na agent. Tinatanggihan ng azd ang pangalan ng agent kung hindi rin ito pangalan ng
serbisyo. Panatilihin ang `--force` kapag natawag na ang agent: kung wala ito, maaaring sumagot ang serbisyo ng
HTTP 409 dahil hinaharangan ng mga session ang pagtanggal.

Hindi lang agent ang nalilikha. Nagpaparehistro rin ang bawat trabaho ng isang **pagsusuri**
(`agent_optimization_eval_...`), isang `opt-inline-...` **dataset**, at isang `eval-data-<timestamp>`
dataset para sa bawat run ng pagsusuri. Sa validation para sa araling ito, nag-iwan ang tatlong trabaho ng 3 pagsusuri at
43 dataset (40 run ng pagsusuri). Galing sa extension na `azure.ai.evaluations`
ang mga utos sa pagsusuri, at sa hiwalay na extension na `azure.ai.dataset` ang mga utos sa dataset. Pareho silang
**Beta**, at walang kasama sa `microsoft.foundry` package. I-install ang mga ito, saka tanggalin ang mga
natira mula sa folder ng proyekto ng azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Tinatanggal ng pagtanggal sa isang pagsusuri ang mga run nito pero hindi ang mga dataset nito, kaya tanggalin ang pareho. Ginagamit din ang prefix na `eval-data-`
para sa mga dataset na iniiwan ng ibang `azd ai eval` workflow, halimbawa sa
[Lesson 13](../lesson-13-agent-cicd/README.md), kaya buksan ang isang dataset at tingnan ang mga row nito at ang oras ng pagkakalikha
bago ito tanggalin batay sa prefix. Walang `optimize delete` utos sa 1.3.1, kaya nananatili ang mga trabaho sa
`optimize list` history.

---

## Pag-troubleshoot

| Sintomas | Malamang na sanhi | Solusyon |
| --- | --- | --- |
| `optimize` nagbabalik ng HTTP 400 | Hindi pinapayagan ang subscription para sa preview | Humingi ng access sa iyong contact sa Microsoft (Learn). |
| `legacy optimization/eval configuration is not supported` | Isang legacy agent `eval.yaml` o isang `--config` file na may top-level na susi na `agent` key | Gumamit ng mga flag, `--eval`, o ng kasalukuyang file ng kahilingan sa pag-optimize. |
| `a dataset is required` / `at least one evaluator is required` | Walang `--dataset` o `--evaluator` | Ibigay ang dalawa. |
| `optimization_model ... required` | Walang `--optimize-model` | Magpasa ng naka-deploy na `gpt-5.1` modelo. |
| Walang nakitang config sa pagsisimula | `.agent_configs/baseline` ay hindi naka-deploy | Panatilihin ang folder sa tabi ng `main.py` at huwag isama sa `.agentignore`. |
| Natigil ang trabaho | Problema sa serbisyo | `azd ai agent optimize cancel <operation-id>` at subukang muli. |
| HTTP 429 | Ibinahaging quota ng modelo | Maghintay at subukang muli; gumamit ng mas kaunting row at kandidato. |

---

## Mga mapagkukunan

- [Ano ang agent optimizer?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Ihanda ang iyong agent para sa optimizer](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [I-optimize ang mga tagubilin, skill, tool, at modelo ng agent](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Gumawa ng evaluation dataset at mga evaluator](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Gastos at paggamit ng token ng agent optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Gabay sa mabilisang pagsisimula: Mag-optimize ng naka-host na agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Mga susunod na hakbang

- Bumalik sa [Lesson 3: Mga pagsusuri ng agent](../lesson-3-agent-evals/README.md) upang makabuo ng mas mahusay na mga evaluator.
- Magpatuloy sa [Lesson 12: Pagsubaybay sa produksyon](../lesson-12-production-monitoring/README.md) upang subaybayan ang na-optimize na agent sa produksyon.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->