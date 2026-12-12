# Aralin 9: I-optimize ang iyong agent gamit ang Agent Optimizer (preview)

Sa [Aralin 3](../lesson-3-agent-evals/README.md) sinukat mo ang isang agent. Ngayon, hahayaan mong
Foundry **pagandahin ito para sa iyo**. Ang **agent optimizer** ay nagpapatakbo sa iyong agent gamit ang maliit na test set,
sinusuri ang mga sagot, nagmumungkahi ng mas mahuhusay na configuration, sinusuri rin ang mga iyon, at ipinapaalam sa iyo kung alin ang pinakamahusay.
Susuriin mo ang pinakamahusay, ilalapat ito, at muling ide-deploy.

> **Preview.** Ang agent optimizer at ang `azd ai agent optimize` command ay nasa **preview**
> (Sinuri ng Microsoft Learn noong 10 Disyembre 2026). Para sa iyo, nangangahulugan ito na maaaring
> magbago ang mga command, flag, at output sa iba’t ibang release; nalalapat ang
> [Mga Karagdagang Tuntunin ng Paggamit para sa Mga Preview ng Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> , at maaaring kailangang bigyan ng pahintulot ang iyong subscription para magamit ito (Inililista ng Learn ang HTTP 400 sa
> `optimize` bilang “wala sa allow list ang subscription”). I-pin ang mga bersyon ng iyong mga tool at basahing muli ang
> `azd ai agent optimize --help` bago umasa sa isang flag. Bawat run ay **tumatawag sa iyong mga modelo at sa iyong
> agent**, kaya may kaakibat itong singil.

> **Ano ang na-validate sa repository na ito.** Live na pinatakbo noong 10 Disyembre 2026 gamit ang `azd` 1.40.2 at
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (mga direktang flag, `gpt-5.1` para sa parehong
> modelo, 2 kandidato), `status`, `status --candidate`, `list`, `download`, `apply`, muling pag-deploy at invoke ng pinakamahusay, at mga command para maglinis
> muling pag-deploy at invoke ng pinakamahusay, at mga command para maglinis (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Hindi na-verify nang live:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, at `cancel` sa isang tumatakbong trabaho
> (nagbabalik ng error ang cancel sa natapos nang trabaho). Sinusuri ng mga offline na test ang mga command, flag, at sample file.

## Mga layunin sa pagkatuto

Sa pagtatapos ng araling ito, magagawa mong:

- Ipaliwanag kung ano ang binabago ng agent optimizer (mga instruction, paglalarawan ng tool, modelo) at kung ano ang
  hindi nito kailanman binabago (ang iyong code, lohika ng tool, at mga uri ng parameter).
- Gawing handa para sa **optimizer** ang isang naka-host na agent `load_config()` gamit ang `.agent_configs/baseline/` at isang folder.
- Sumulat ng maliit na evaluation dataset na may pamantayan sa antas ng gawain at patakbuhin ang loop: baseline, dataset,
  evaluator, layunin, mga kandidato, status, ilapat o i-deploy, i-download, kanselahin, at ilista.
- Basahin ang talahanayan ng mga resulta at magpasya kung tunay ang pagtaas ng score.
- Pumili sa pagitan ng **pag-optimize**, **pag-edit ng mga instruction nang ikaw mismo** at **pagpapatakbo ng evaluation sa Aralin 3**.

---

## Mga paunang kailangan

1. [Aralin 3](../lesson-3-agent-evals/README.md) (mga evaluation) at
   [Aralin 4](../lesson-4-agentdeployment/README.md) (nag-deploy ka ng naka-host na agent mula sa source).
2. Isang proyekto ng Microsoft Foundry sa rehiyong
   [may magagamit na mga naka-host na agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Magagamit ang pag-optimize ng naka-host na agent sa lahat ng lugar kung saan magagamit ang mga naka-host na agent, maliban sa Norway East.
3. Mga tungkulin: **Foundry User** sa proyekto (para mag-deploy, mag-invoke, at magpatakbo ng mga optimization). Ang paggawa ng
   proyekto o deployment ng modelo ay nangangailangan ng higit pang pahintulot (Owner, o Contributor kasama ng tungkuling makapagtalaga ng mga tungkulin).
4. Isang **`gpt-5.1` deployment** sa proyekto. Ginagamit ito ng araling ito para sa agent, sa *modelo ng evaluation*
   (na sumusuri sa mga sagot) at sa *modelo ng optimization* (na sumusulat ng mga kandidato). Gamitin ang `gpt-5.1` para sa tatlo.
   Tingnan ang [iskedyul ng pagretiro ng modelo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   bago magplano batay sa isang modelo.
5. Mga tool: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** at ang extension
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Gastos.** Sa isang run na may 8 gawain, 1 evaluator, at 2 kandidato, susuriin ang agent sa
   (1 baseline + 2 kandidato) x 8 row, at bibigyan ng evaluator ng score ang bawat sagot. Nasa Learn ang pormula ng pagtatantiya
   sa [Gastos at paggamit ng token ng Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Hindi limitasyon sa paggastos ang pagtatantiya o ang bilang na ipinapakita sa portal. Tanggalin ang mga ginawa mo (tingnan ang
   [Paglilinis](#clean-up)).

> **Kaligtasan muna.** Habang tumatakbo ang optimizer, **tunay nitong tinatawag ang mga tool ng iyong agent**, gamit ang
> mga pahintulot ng agent. Huwag kailanman mag-optimize ng agent na may mga tool na sumusulat, nagpapadala, o nagtatanggal ng anuman sa isang
> tunay na sistema. Nagbabasa lamang ng kathang-isip na data na nasa memorya ang mga tool sa araling ito.

---

## 1. Ano ang ginagawa ng optimizer (at kung ano ang hindi nito ginagawa)

Binibigyan mo ang optimizer ng **baseline** (ang configuration na nilo-load ng iyong agent sa kasalukuyan), isang **dataset**
(mga gawain na may mga pagsusuri), **mga evaluator** (kung paano magbibigay ng score) at isang **layunin**. Pagkatapos, inuulit nito ang prosesong ito:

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
| **Mga paglalarawan ng tool** at mga paglalarawan ng parameter (`tools.json`) | Lohika ng tool, mga uri at default ng parameter, at mga kinakailangang field |
| **Mga skill** (isang `skills/` folder; para lamang sa mga naka-host na agent, at hindi ginagamit sa araling ito) | Iyong data, mga pinagmumulan ng kaalaman, o imprastraktura |
| **Modelo** (kung bibigyan mo lamang ito ng iba pang deployment na maaaring pagpilian `--target-model`) | Ang dataset at mga evaluator |

Tinatawag ng iyong agent ang `load_config()` sa pagsisimula. Kapag walang aktibong run, ibinabalik nito ang baseline; habang may
run, itinuturo ng serbisyo ang *parehong code* sa isang kandidato, kaya hindi mo kailangang mag-edit ng code para subukan ito.

### Aling uri ng agent?

Sinasabi sa pangkalahatang-ideya ng Learn na ang **mga prompt agent** ay ino-optimize mula sa portal ng Foundry (gamit ang **tab na**
Optimize) at ang **mga naka-host na agent** ay ino-optimize mula sa Azure Developer CLI. CLI ang ginagamit sa araling ito, kaya ang tina-target ay
isang maliit na **naka-host na agent**. Hindi kailangang baguhin ang code ng mga prompt agent, at nagpapakita ang portal ng pagtatantiya sa gastos
bago ka magsumite; kaya magandang subukan ang portal sa susunod para sa isang prompt agent
([Quickstart: Mag-optimize ng prompt agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Mag-optimize, mag-edit nang mano-mano, o magsagawa ng evaluation?

| Sitwasyon | Gamitin ang |
| --- | --- |
| Hindi mo pa alam kung mahusay ang agent | Isang [evaluation sa Aralin 3](../lesson-3-agent-evals/README.md) muna. Sayang sa pera ang pag-optimize kung wala kang mapagkakatiwalaang baseline. |
| Isang malinaw na bug (maling tono, nawawalang tuntunin) | Ikaw mismo ang mag-edit ng mga instruction. Mas mabilis ito at libre. |
| Maraming maliliit na kahinaan sa iba’t ibang gawain, o gusto mong patas na subukan ang ilang bersyon at modelo | Ang optimizer: sinusubok nito ang bawat kandidato gamit ang parehong dataset. |
| Nasa code ng tool, data, o retrieval ang kahinaan | Ayusin ang code o data. Ang binabago lang ng optimizer ay ang nababasa ng modelo. |
| Halos pinakamataas na ang score ng agent | Walang mapapala: tinatawag ng Learn na “ingay” ang mga pagtaas na mas mababa sa 0.03. |

---

## 2. Ang sample: isang sadyang mahinang onboarding agent

`onboarding-agent/` ay isang maliit na naka-host na agent para sa kathang-isip na kompanya (Contoso). Mayroon itong tatlong
tool na nagbabasa lamang (maghanap ng mga kasamahan, maghanap ng learning path, kumuha ng checklist). Mahina ang baseline nito sa
layunin, kaya may maaayos ang optimizer:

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

Dahil sinasabi sa mga baseline instruction na “sampu o mas kaunting salita,” hindi maililista ng agent ang checklist o
makapagbabalik ng gumaganang code, kaya mababa ang pagiging kumpleto nito batay sa bawat gawain `ground_truth` . Iyan ang puwang na pinupunan ng optimizer.

### Ang dataset

Ang dataset ay **JSONL**: na may isang gawain sa bawat linya at natatanging `name`, isang `query`, at opsyonal na pamantayan sa antas ng gawain
`criteria` (na bawat isa ay `name` kasama ng tiyak at masusubok na `instruction`). Tumatakbo ang mga pinili mong evaluator sa bawat
gawain; nagdaragdag ang mga pamantayan ng mga pagsusuri para sa bawat gawain.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Limitahan muna sa 3 hanggang 10 gawain habang nag-aaral ka. Magsama ng mga edge case (gaya ng hindi kilalang paksa o kahilingang wala sa saklaw
kahilingan), dahil dito nabibigo ang mahihinang instruction.

---

## 3. Aktuwal na pagsasanay

Patakbuhin ang lahat mula sa `lesson-9-agent-optimizer`. Gumamit ng **bago at natatanging pangalan ng agent**. Natatangi ang mga Foundry agent
batay sa pangalan sa loob ng isang proyekto, kaya gagawa ng bagong bersyon ng agent ang paggamit muli ng pangalan.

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

*Napansin: maikli ang sagot ng baseline, na may sampu o mas kaunting salita.*

> Kung `init` ay nagsasabing hindi ka naka-sign in o sinusubukang mag-clone ng template mula sa GitHub, patakbuhin ito sa loob ng
> isang git repository (iyong clone ng kursong ito) at subukan muli; gamit ang `--debug` nagtagumpay ito para sa amin nang
> hindi gumana ang karaniwang tawag. Hindi matatag ang pag-sign in sa aming kapaligiran; hindi ito dokumentadong asal.

### Hakbang 2. Patakbuhin ang optimizer

Sa pinakasimpleng anyo, direktang ipinapasa ang dataset at mga evaluator. `builtin.task_adherence` sinusuri
kung ginawa ng agent ang ipinagawa rito; `builtin.response_completeness` ikinukumpara
ng bawat row ang sagot nito sa `ground_truth`pamantayan nito, na siyang naglalantad sa sobrang ikling sagot ng baseline.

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
| `--dataset` | Isang lokal na JSONL file, o nakarehistrong dataset gaya ng `name:version`. |
| `--evaluator` | Isang built-in o custom na evaluator. Ulitin ang flag para magdagdag pa. |
| `--eval-model` | Ang modelong **nagbibigay ng score sa** mga sagot. |
| `--optimize-model` | Ang modelong **sumusulat ng mga** kandidato (`gpt-5.1` sa kursong ito). Kinakailangan. |
| `--goal` | `improve_quality` (default) o `reduce_cost`. |
| `--max-candidates` | Ilang kandidato ang bubuuin. Ayon sa Learn, tumatagal nang humigit-kumulang 5 hanggang 10 minuto ang 2; 5 ang default. |
| `--target-model` | Iba pang deployment na maaaring pagpilian bilang serving model. Gamitin ito kasama ng `--goal reduce_cost`. Inaalis ang modelong kapareho ng kasalukuyang modelo ng agent. |
| `--no-wait` | Isumite at ibalik ang operation ID sa halip na maghintay. |

> `azd` Sa 1.40.2, `azure.ai.agents` 1.3.1 **tinatanggihan ang legacy agent `eval.yaml`**. Kung binabanggit ito sa
> mas matatandang tala mo, gumawa ng evaluation gamit ang `azd ai eval init` (tingnan ang
> [Gumawa ng evaluation dataset at mga evaluator](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> at ipasa ang `--eval <name>`, o gamitin ang `--config` kasama ng optimization request file.

### Hakbang 3. Subaybayan ang run

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Tumatagal nang humigit-kumulang 8 hanggang 16 minuto ang run para sa 2 kandidato sa 8 gawain. Maaaring magpakita ang isang kandidato ng `-`
kung natigil ang paghahanap bago nito matapos ang validation; matagumpay pa rin ang run.

### Hakbang 4. Suriin ang isang kandidato

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Hakbang 5. Ilapat ang pinakamahusay, suriin ang pagkakaiba, at muling i-deploy

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` isusulat ang kandidato sa `.agent_configs/<candidate-id>/` at `azd deploy` ide-deploy ito.
`azd ai agent optimize deploy --candidate <candidate-id>` direktang gumagawa ng bersyon sa pamamagitan ng
API nang hindi ginagalaw ang iyong mga file. Inirerekomenda ng Learn ang `apply` pagkatapos ay `deploy` para sa anumang lampas sa mabilisang
pagsubok, dahil masusuri na ang pagbabago at mapananatili sa source control.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Hakbang 6. Ihambing ang baseline at ang na-optimize

I-invoke muli ang parehong tanong at ihambing sa Hakbang 1.

### Hakbang 7. Pamahalaan ang mga run

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` gumagana lamang habang naka-queue o kasalukuyang tumatakbo ang isang trabaho. `download` kumukuha ng file na
idineklara ng isang kandidato (halimbawa, ulat ng pagsusuri sa trace); kunin ang mga path mula sa
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Basahin ang mga resulta

Tunay na run mula sa validation (8 gawain, 2 evaluator, `--max-candidates 2`, humigit-kumulang 16 minuto):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Paano ito basahin:

- Ang score ay pinagsamang halaga mula 0.0 hanggang 1.0. Itinuturing ng Learn na ingay ang mga pagtaas na mas mababa sa 0.03. Ang pagtaas na ito
  (+0.28) ay malaki, pero nasa **8 gawain**, kaya ituring itong palatandaan, hindi patunay.
- **Gastos bawat gawain** mahalaga. Mga 2.7 beses na mas mahal bawat gawain ang nanalo kaysa sa baseline.
- **Suriin ang diff bago ito i-deploy.** lumaki ang mga nanalong tagubilin mula sa isang linya hanggang sa humigit-kumulang 66
  at may mga siniping pangalan at sagot na kinuha mula sa dataset. Isa itong **sobrang pag-angkop sa iyong test set**.
  Subuking muli ang inilapat na agent sa mga gawaing hindi nakita ng optimizer (isang nakalaang file, o isang pagsusuri sa Lesson 3
  pagsusuri) bago mo ito ilabas.
- Kung mas mababa sa baseline ang score ng bawat kandidato, huwag itong i-deploy. Katanggap-tanggap na resulta iyon.
- Kapag 1.0 na ang score ng baseline, maagang humihinto ang gawain ("nakakakuha na ng perpektong score ang lahat ng kandidato
  "). Ipinakita ito ng dalawang validation run: kapag natutugunan na ng baseline ang pamantayan ng evaluator
  walang mapagbubuti ang optimizer, kaya gawing mas mahirap ang dataset o laktawan ang pag-optimize.

Mga praktikal na natuklasan mula sa validation:

- `builtin.task_adherence` lang ang nakakuha ng score na 1.0 para sa maikling baseline, dahil sinunod nga ng agent ang sarili nitong
  tagubilin. Ang pagdaragdag ng `builtin.response_completeness` kasama ang `ground_truth` sa bawat row ang siyang
  naglantad sa kahinaan. Pumili ng mga evaluator na sumusukat sa bagay na gusto mong pagbutihin.
- Sa mga na-download na resulta para sa bawat gawain, hindi binanggit sa mga katuwiran ng evaluator ang antas-ng-gawain na
  `criteria`, kaya huwag umasa sa mga ito lamang; gumamit ng `ground_truth` at mga evaluator.
- Mas mababa ang score ng kandidato na mga tool lang ang laman kaysa sa baseline sa isang run. Posibleng mas masahol ang mga kandidato.
- `apply` gumagawa ng `.agent_configs/<candidate>/`, isang `baseline_opt_<job>` backup na folder, at nagtatakda ng
  `OPTIMIZATION_CANDIDATE_ID` sa ilalim ng serbisyo `env` sa `azure.yaml`, na siyang dahilan kung paano
  `load_config()` pinipili ng kandidato pagkatapos ng `azd deploy <service-name>`.
- Muling isinusulat ng CLI ang `metadata.yaml` gamit ang susi `tool_file` (isahan).
- `azd ai agent init` isinulat ang endpoint ng iyong proyekto sa `azure.yaml`; huwag isama ang file na iyon sa source control.

---

## Paglilinis

Nag-iiwan ng mga resource sa iyong proyekto ang mga run ng optimizer. Tanggalin ang mga ito kapag tapos ka na:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Patakbuhin ito mula sa folder ng proyektong azd. `<service-name>` ang susi sa ilalim ng `services:` sa `azure.yaml`,
na maaaring iba sa `name:`ng naka-deploy na agent. Tinatanggihan ng azd ang pangalan ng agent na hindi rin pangalan ng
serbisyo. Panatilihin ang `--force` kapag natawag na ang agent: kung wala ito, maaaring sumagot ang serbisyo ng
HTTP 409 dahil hinaharang ng mga session ang pagtanggal.

Hindi lang ang agent ang nalilikha. Nagpaparehistro rin ang bawat trabaho ng isang **pagsusuri**
(`agent_optimization_eval_...`), isang `opt-inline-...` **dataset**, at isang `eval-data-<timestamp>`
dataset para sa bawat run ng pagsusuri. Sa validation ng araling ito, nag-iwan ang tatlong trabaho ng 3 pagsusuri at
43 dataset (40 run ng pagsusuri). Galing sa extension na `azure.ai.evaluations`
ang mga command para sa pagsusuri, at sa hiwalay na extension na `azure.ai.dataset` ang mga command para sa dataset. Pareho silang
**Beta**, at hindi kasama sa `microsoft.foundry` package. I-install ang mga ito, pagkatapos ay tanggalin ang mga
natira mula sa folder ng proyektong azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Tinatanggal ng pagtanggal sa isang pagsusuri ang mga run nito, pero hindi ang mga dataset nito, kaya tanggalin ang dalawa. Ginagamit din ang prefix na `eval-data-`
para sa mga dataset na naiwan ng iba pang `azd ai eval` workflow, halimbawa sa
[Lesson 13](../lesson-13-agent-cicd/README.md), kaya buksan ang isang dataset at tingnan ang mga row at oras ng pagkakagawa
bago magtanggal batay sa prefix. Walang `optimize delete` command sa 1.3.1, kaya nananatili ang mga trabaho sa
`optimize list` kasaysayan.

---

## Pag-troubleshoot

| Sintomas | Posibleng sanhi | Solusyon |
| --- | --- | --- |
| `optimize` nagbabalik ng HTTP 400 | Hindi pinapayagan ang subscription para sa preview | Humingi ng access sa iyong contact sa Microsoft (Learn). |
| `legacy optimization/eval configuration is not supported` | Isang legacy na agent `eval.yaml` o isang `--config` file na may top-level na `agent` susi | Gumamit ng mga flag, `--eval`, o ng kasalukuyang request file para sa pag-optimize. |
| `a dataset is required` / `at least one evaluator is required` | Nawawala ang `--dataset` o `--evaluator` | Ibigay ang pareho. |
| `optimization_model ... required` | Walang `--optimize-model` | Ipasa ang isang naka-deploy na `gpt-5.1` modelo. |
| Walang nahanap na config sa pagsisimula | `.agent_configs/baseline` ay hindi naka-deploy | Panatilihin ang folder sa tabi ng `main.py` at huwag itong ilagay sa `.agentignore`. |
| Natigil ang trabaho | Problema sa serbisyo | `azd ai agent optimize cancel <operation-id>` at subukang muli. |
| HTTP 429 | Nakabahaging quota ng modelo | Maghintay at subukang muli; gumamit ng mas kaunting row at kandidato. |

---

## Mga Sanggunian

- [Ano ang agent optimizer?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Ihanda ang iyong agent para sa optimizer](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [I-optimize ang mga tagubilin, kakayahan, tool, at modelo ng agent](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Gumawa ng evaluation dataset at mga evaluator](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Gastos at paggamit ng token ng agent optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Gabay sa pagsisimula: I-optimize ang isang naka-host na agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Mga susunod na hakbang

- Bumalik sa [Lesson 3: Mga pagsusuri ng agent](../lesson-3-agent-evals/README.md) upang makabuo ng mas mahuhusay na evaluator.
- Magpatuloy sa [Lesson 12: Pagsubaybay sa production](../lesson-12-production-monitoring/README.md) upang subaybayan sa production ang na-optimize na agent.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->