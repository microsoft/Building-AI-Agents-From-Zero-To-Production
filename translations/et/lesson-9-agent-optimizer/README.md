# Õppetund 9: optimeeri oma agenti Agent Optimizeriga (eelvaade)

Õppetunnis [Õppetund 3](../lesson-3-agent-evals/README.md) mõõtsid agenti. Nüüd lased Microsoft
Foundry **seda sinu eest täiustada**. Agent **agendi optimeerija** käivitab su agendi väikesel testkogumil,
hindab vastuseid, pakub paremaid konfiguratsioone, hindab ka neid ja ütleb, milline neist võitis.
Vaatad võitja üle, rakendad selle ja juurutad uuesti.

> **Eelvaade.** Agendi optimeerija ja `azd ai agent optimize` käsk on **eelvaates**
> (Microsoft Learn kontrollitud 10. detsembril 2026). See tähendab sinu jaoks, et käsud, lipud ja väljund võivad
> väljalasete vahel muutuda; kehtivad
> [Microsoft Azure'i eelvaadete lisakasutustingimused](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ning sinu tellimus võib vajada selleks lubamist (Learn loetleb HTTP 400 vea aadressil
> `optimize` kujul „subscription not on allow list”). Enne lipule tuginemist lukusta tööriistaversioonid ja loe
> `azd ai agent optimize --help` uuesti läbi. Iga käivitus **kutsub sinu mudeleid ja sinu
> agenti,**, seega kaasnevad sellega tasud.

> **Mida selles hoidlas valideeritakse.** Reaalajas kontrollitud 10. detsembril 2026 versioonidega `azd` 1.40.2 ja
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (otsesed lipud, `gpt-5.1` mõlema
> mudeli jaoks, 2 kandidaati), `status`, `status --candidate`, `list`, `download`, `apply`, kandidaadi
> uuesti juurutamine ja võitja käivitamine ning puhastuskäsud (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Reaalajas kontrollimata:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ja `cancel` töötava töö puhul
> (lõpetatud töö tühistamine tagastab vea). Võrguühenduseta testid kontrollivad käske, lippe ja näidisfaile.

## Õpieesmärgid

Selle õppetunni lõpuks oskad:

- Selgitada, mida agendi optimeerija muudab (juhised, tööriistade kirjeldused, mudeli) ja mida see
  kunagi ei muuda (sinu koodi, tööriistaloogikat ega parameetritüüpe).
- Muuta majutatud agendi **optimeerimiseks valmis** kasutades `load_config()` ja `.agent_configs/baseline/` kausta.
- Kirjutada väikese hindamisandmestiku ülesandetaseme kriteeriumitega ja käivitada tsükkel: lähteolek, andmestik,
  hindaja, eesmärk, kandidaadid, olek, rakendamine või juurutamine, allalaadimine, tühistamine ja loetlemine.
- Lugeda tulemuste tabelit ja otsustada, kas skoori tõus on tegelik.
- Valida **optimeerimise,**, **juhiste ise muutmise** ja **Õppetund 3 hindamise käivitamise vahel**.

---

## Eeltingimused

1. [Õppetund 3](../lesson-3-agent-evals/README.md) (hindamised) ja
   [Õppetund 4](../lesson-4-agentdeployment/README.md) (juurutasid lähtekoodist majutatud agendi).
2. Microsoft Foundry projekt piirkonnas, kus
   [majutatud agendid on saadaval](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Majutatud agendi optimeerimine on saadaval kõikjal, kus majutatud agendidki, välja arvatud Norway Easti piirkonnas.
3. Rollid: **Foundry User** projektis (juurutamiseks, käivitamiseks ja optimeerimiseks). Projekti või mudelijuurutuse loomine nõuab kõrgemat õigust:
   projekti või mudelijuurutuse loomine nõuab kõrgemat õigust: (Owner või Contributor koos rollide määramise õigusega).
4. Projekti **`gpt-5.1` juurutus** . Selles õppetunnis kasutatakse seda agendi jaoks; *hindamismudel*
   (hindab vastuseid) ja *optimeerimismudel* (kirjutab kandidaadid). Kasuta kõigi kolme jaoks `gpt-5.1` seda.
   Enne mudelile tuginemist kontrolli [mudelite kasutuselt kõrvaldamise ajakava](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   .
5. Tööriistad: Azure CLI, (`az login`), **Azure Developer CLI (`azd`) 1.40.2** ja laiendus
   **`azure.ai.agents` 1.3.1** ; (`azd extension install azure.ai.agents`)Python 3.12 või uuem.
6. **Maksumus.** Üks käivitus 8 ülesande, 1 hindaja ja 2 kandidaadiga hindab agenti järgmiste alusel:
   (1 lähteolek + 2 kandidaati) × 8 rida; hindaja hindab iga vastust. Learni hinnangu valem
   asub jaotises [Agendi optimeerija maksumus ja tokenite kasutus](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Ei hinnang ega portaali näit ole kululimiit. Kustuta loodud ressursid; (vaata jaotist
   [Puhastamine](#clean-up)).

> **Ohutus ennekõike.** Käivituse ajal optimeerija **kutsub päriselt sinu agendi tööriistu,**, kasutades
> agendi õigusi. Ära kunagi optimeeri agenti, mille tööriistad kirjutavad, saadavad või kustutavad midagi
> päris süsteemis. Selle õppetunni tööriistad loevad ainult väljamõeldud mälusiseseid andmeid.

---

## 1. Mida optimeerija teeb (ja mida mitte)

Annad optimeerijale **lähteoleku,** (konfiguratsiooni, mille sinu agent praegu laadib), ning **andmestiku,**
(ülesanded kontrollidega,), **hindajad,** (kuidas skoori arvutada,) ja **eesmärgi.**. Seejärel käivitab see tsükli:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| See muudab | See ei muuda |
| --- | --- |
| **juhiseid** (`instructions.md`) | sinu Pythoni koodi, raamistikku ega majutamisadapterit |
| **tööriistade kirjeldusi** ja parameetrite kirjeldusi (`tools.json`) | tööriistaloogikat, parameetritüüpe, vaikeväärtusi ega kohustuslikke välju |
| **oskusi** (kausta, `skills/` ainult majutatud agentide puhul; selles õppetunnis ei kasutata) | sinu andmeid, teadmisteallikaid ega taristut |
| **mudelit** (ainult siis, kui annad sellele otsimiseks teisi juurutusi `--target-model`) | andmestikku ja hindajaid |

Sinu agent kutsub `load_config()` käivitamisel. Kui ükski käivitus pole aktiivne, tagastab see lähteoleku; käivituse ajal suunab teenus
sama *koodi* kandidaadi juurde, nii et sa ei muuda kunagi koodi kandidaadi proovimiseks.

### Millist tüüpi agent?

Learni ülevaate järgi **prompt-agente** optimeeritakse Foundry portaalist (vahekaardi **Optimize**
kaudu) ning **majutatud agente** Azure Developer CLI kaudu. Selles õppetunnis kasutatakse CLI-d, seega on siht
väike **majutatud agent.**. Prompt-agendid ei vaja koodimuudatusi ja portaal näitab enne esitamist kuluhinnangut
, mis on hea põhjus proovida hiljem prompt-agendi puhul portaali
([Kiirjuhend: prompt-agendi optimeerimine](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimeerida, käsitsi muuta või hinnata?

| Olukord | Kasuta |
| --- | --- |
| Sa ei tea veel, kas agent on hea | Esmalt [Õppetunni 3](../lesson-3-agent-evals/README.md) hindamine. Optimeerimine ilma usaldusväärse lähtehindamiseta raiskab raha. |
| Üks selge viga (vale toon, puuduv reegel) | Muuda juhiseid ise. See on kiirem ja tasuta. |
| Mitu väikest puudust eri ülesannetes või soovid proovida mitut ümberkirjutust ja mudelit õiglaselt | Optimeerija: see testib kõiki kandidaate sama andmestikuga. |
| Puudus on tööriista koodis, andmetes või otsingus | Paranda koodi või andmeid. Optimeerija muudab ainult seda, mida mudel loeb. |
| Agent saab juba peaaegu maksimumskoori | Pole midagi võita: Learn nimetab alla 0,03 jäävaid tõuse müraks. |

---

## 2. Näidis: teadlikult nõrk sisseelamisagent

`onboarding-agent/` on väike majutatud agent väljamõeldud ettevõtte jaoks (Contoso). Sellel on kolm
kirjutuskaitstud tööriista: (kolleegide otsimine, õpitee leidmine, kontroll-loendi hankimine). Selle lähteolek on teadlikult nõrk
, et optimeerijal oleks midagi parandada:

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

`main.py` on kogu integratsioon:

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

Kuna lähtejuhised ütlevad „kümme sõna või vähem”, ei saa agent loetleda kontroll-loendit ega
tagastada toimivat koodi, mistõttu iga ülesande `ground_truth` kriteeriumidele vastavus on madal. Selle puudujäägi optimeerija kõrvaldab.

### Andmestik

Andmestik on **JSONL-fail:**: üks ülesanne real kordumatu `name`ja `query`ning valikulised ülesandetaseme
`criteria` (kriteeriumid, millest igaüks on `name` ning konkreetne, testitav `instruction`). Valitud hindajad käivitatakse iga
ülesande puhul; kriteeriumid lisavad ülesandepõhised kontrollid.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Õppimise ajal piira see 3–10 ülesandega. Kaasa äärejuhtumid: (tundmatu teema, teemaväline
päring), sest nõrgad juhised veavad just sellistes olukordades alt.

---

## 3. Praktiline osa

Käivita kõik käsud asukohast `lesson-9-agent-optimizer`. Kasuta **uut kordumatut agendinime**. Foundry agendid
on projektis nime järgi unikaalsed, seega sama nime taaskasutamine loob sellest agendist uue versiooni.

### 1. samm. Loo azd-projekt ja juuruta lähteolek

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

*Täheldatud: lähteoleku agent vastab napisõnaliselt, kümne sõnaga või vähem.*

> Kui `init` ütleb, et sa pole sisse logitud, või proovib GitHubist malli kloonida, käivita see
> git-hoidlas, (selle kursuse kloonis,) ja proovi uuesti; käsuga `--debug` see õnnestus meil,
> kuigi lihtne käsk ei õnnestunud. Meie keskkonnas oli see ebaühtlane sisselogimine, mitte dokumenteeritud käitumine.

### 2. samm. Käivita optimeerija

Lihtsaim viis on anda andmestik ja hindajad otse ette. `builtin.task_adherence` hindab
kas agent tegi seda, mida paluti; `builtin.response_completeness` võrdleb iga vastust
rea `ground_truth`kriteeriumidega, mis toob esile liiga napisõnalise lähteoleku.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Lipp | Tähendus |
| --- | --- |
| `--dataset` | Kohalik JSONL-fail või registreeritud andmestik, näiteks `name:version`. |
| `--evaluator` | Sisseehitatud või kohandatud hindaja. Rohkemate lisamiseks korda lippu. |
| `--eval-model` | Mudel, mis **hindab** vastuseid. |
| `--optimize-model` | Mudel, mis **kirjutab** kandidaate (`gpt-5.1` sellel kursusel). Kohustuslik. |
| `--goal` | `improve_quality` (vaikeväärtus) või `reduce_cost`. |
| `--max-candidates` | Genereeritavate kandidaatide arv. Learn: 2 kandidaati võtab umbes 5–10 minutit; vaikeväärtus on 5. |
| `--target-model` | Muud juurutused, mida teenindusmudelina otsida. Kasuta seda koos lipuga `--goal reduce_cost`. Agent kasutab oma praegusega võrdset mudelit ei arvestata. |
| `--no-wait` | Esita päring ja tagasta toimingu ID ootamise asemel. |

> `azd` Versioonis 1.40.2 `azure.ai.agents` 1.3.1 **lükatakse tagasi pärandagent `eval.yaml`**. Kui sinu
> vanemates märkmetes on see mainitud, loo hindamine käsuga `azd ai eval init` (vaata jaotist
> [Hindamisandmestiku ja hindajate loomine](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ja edasta `--eval <name>`või kasuta `--config` optimeerimispäringufaili.

### 3. samm. Jälgi käivitust

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Kahe kandidaadi käivitamine 8 ülesandel võtab umbes 8–16 minutit. Kandidaadi olek võib olla `-`
, kui otsing takerdub enne valideerimise lõpetamist; käivitus õnnestub siiski.

### 4. samm. Vaata kandidaat üle

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5. samm. Rakenda võitja, vaata muudatused üle ja juuruta uuesti

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` kirjutab kandidaadi faili `.agent_configs/<candidate-id>/` ja `azd deploy` juurutab selle.
`azd ai agent optimize deploy --candidate <candidate-id>` loob versiooni otse
API kaudu sinu faile muutmata. Learn soovitab kasutada `apply` ja seejärel `deploy` kõige muu kui kiire
testi puhul, sest siis saab muudatuse üle vaadata ja see on lähtekontrollis.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6. samm. Võrdle lähteolekut ja optimeeritud varianti

Käivita sama küsimus uuesti ja võrdle 1. sammuga.

### 7. samm. Halda käivitusi

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` töötab ainult siis, kui töö on järjekorras või pooleli. `download` hangib faili, mille kandidaat
deklareerib, (näiteks jäljeanalüüsi aruande); hangi failiteed käsuga
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Tulemuste lugemine

Valideerimise ajal tehtud päris käivitus: (8 ülesannet, 2 hindajat, `--max-candidates 2`umbes 16 minutit):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Kuidas tulemusi lugeda:

- Hinne on koondnäitaja vahemikus 0,0–1,0. Learn käsitleb alla 0,03 suuruseid tõuse mürana. See kasv
  (+0.28) on suur, kuid see põhineb **8 ülesandel**, seega käsitle seda signaalina, mitte tõestusena.
- **Kulu ülesande kohta** on oluline. Võitja kulu ülesande kohta on lähtevariandist umbes 2,7 korda suurem.
- **Vaata muudatused enne juurutamist üle.** Võitnud juhised kasvasid ühest reast umbes 66 sõnani
  ning sisaldasid andmestikust võetud nimede ja vastuste tsitaate. See on **testandmestikule ülemäärane kohandamine**.
  Testi rakendatud agenti uuesti ülesannetega, mida optimeerija pole kunagi näinud (eraldi hoitud faili või 3. õppetüki
  hindamist) enne selle kasutuselevõttu.
- Kui ükski kandidaat ei saa lähtevariandist paremat tulemust, ära juuruta seda. Ka see on kehtiv tulemus.
- Kui lähtevariant saab juba hindeks 1,0, peatub töö varakult („kõik kandidaadid saavutavad juba
  täiuslikud tulemused“). Seda näitasid kaks valideerimiskäiku: lähtevariant, mis juba täidab hindaja nõuded,
  ei jäta optimeerijale midagi parandada, seega tee andmestik keerulisemaks või jäta optimeerimine vahele.

Valideerimise praktilised järeldused:

- `builtin.task_adherence` üksi andis lakoonilisele lähtevariandile hindeks 1,0, sest agent järgis tõepoolest oma
  enda juhist. Lisades `builtin.response_completeness` ning `ground_truth` iga rea kohta paljastas nõrkuse. Vali hindajad, mis mõõdavad seda, mida soovid parandada.
  Vali hindajad, mis mõõdavad seda, mida soovid parandada.
- Allalaaditud ülesandepõhistes tulemustes ei viidanud hindaja põhjendused ülesande taseme
  `criteria`elementidele, seega ära toetu ainult neile; kasuta `ground_truth` ja hindajaid.
- Ühes käivituses sai ainult tööriistu sisaldav kandidaat lähtevariandist madalama tulemuse. Kandidaadid võivad olla halvemad.
- `apply` kirjutab `.agent_configs/<candidate>/`, loob `baseline_opt_<job>` varunduskausta ja määrab
  `OPTIMIZATION_CANDIDATE_ID` teenuse all `env` asukoha `azure.yaml`, mille järgi
  `load_config()` valib kandidaat pärast `azd deploy <service-name>`.
- CLI kirjutab ümber `metadata.yaml` võtit kasutades `tool_file` (ainsuses).
- `azd ai agent init` kirjutas teie projekti lõpp-punkti faili `azure.yaml`; ära lisa seda faili lähtekoodihoidlasse.

---

## Puhastamine

Optimeerija käivitused jätavad teie projekti ressursse. Kustuta need, kui oled lõpetanud:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Käivita see azd projekti kaustast. `<service-name>` on võti, mis asub `services:` failis `azure.yaml`,
mis võib erineda juurutatud agendi omast `name:`. azd lükkab tagasi agendi nime, mis pole samal ajal ka
teenuse nimi. Hoia `--force` alles pärast agendi käivitamist: ilma selleta võib teenus vastata
HTTP 409-ga, sest seansid takistavad kustutamist.

Agent pole ainus loodud asi. Iga töö registreerib ka ühe **hindamise**
(`agent_optimization_eval_...`), ühe `opt-inline-...` **andmestiku**, ja ühe `eval-data-<timestamp>`
andmestiku iga hindamiskäivituse kohta. Selle õppetüki valideerimisel jätsid kolm tööd maha 3 hindamist ja
43 andmestikku (40 hindamiskäivitust). Hindamiskäsud pärinevad `azure.ai.evaluations`
laiendusest ja andmestikukäsud eraldi `azure.ai.dataset` laiendusest. Mõlemad on
**beetaversioonis**, ja `microsoft.foundry` pakett ei sisalda kumbagi. Paigalda need ja kustuta
ülejäänud ressursid azd projekti kaustast:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Hindamise kustutamine eemaldab selle käivitused, kuid mitte andmestikke, seega kustuta mõlemad. Prefiksit `eval-data-`
kasutatakse ka andmestike puhul, mille jätavad maha muud `azd ai eval` töövood, näiteks
[13. õppetükis](../lesson-13-agent-cicd/README.md), seega ava andmestik ning kontrolli selle ridu ja loomise
aega enne prefiksi alusel kustutamist. Versioonis 1.3.1 puudub `optimize delete` käsk, mistõttu tööd jäävad
`optimize list` ajalukku.

---

## Tõrkeotsing

| Sümptom | Tõenäoline põhjus | Lahendus |
| --- | --- | --- |
| `optimize` annab HTTP 400 | Tellimusel pole eelversiooni kasutamiseks õigust | Küsi oma Microsofti kontaktisikult juurdepääsu (Learn). |
| `legacy optimization/eval configuration is not supported` | Pärandagent `eval.yaml` või `--config` fail, mille ülemise taseme `agent` võti | Kasuta lippe, `--eval`või kehtivat optimeerimispäringu faili. |
| `a dataset is required` / `at least one evaluator is required` | Puudub `--dataset` või `--evaluator` | Määra mõlemad. |
| `optimization_model ... required` | Puudub `--optimize-model` | Anna ette juurutatud `gpt-5.1` mudel. |
| Käivitamisel ei leitud konfiguratsiooni | `.agent_configs/baseline` pole juurutatud | Hoia kausta samas kohas kui `main.py` ja väljaspool `.agentignore`. |
| Töö on kinni jäänud | Teenuse probleem | `azd ai agent optimize cancel <operation-id>` ja proovi uuesti. |
| HTTP 429 | Jagatud mudeli kvoot | Oota ja proovi uuesti; kasuta vähem ridu ja kandidaate. |

---

## Allikad

- [Mis on agendi optimeerija?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Valmista agent ette optimeerimiseks](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimeeri agendi juhiseid, oskusi, tööriistu ja mudeleid](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Loo hindamisandmestik ja hindajad](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Agendi optimeerija kulu ja tokenite kasutus](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Alustamisjuhend: majutatud agendi optimeerimine](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Järgmised sammud

- Tagasi: [3. õppetükk: agendi hindamised](../lesson-3-agent-evals/README.md) paremate hindajate loomiseks.
- Edasi: [12. õppetükk: tootmiskeskkonna seire](../lesson-12-production-monitoring/README.md) optimeeritud agendi tootmiskeskkonnas jälgimiseks.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->