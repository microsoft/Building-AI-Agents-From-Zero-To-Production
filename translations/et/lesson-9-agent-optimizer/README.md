# Õppetund 9: agendi optimeerimine Agent Optimizeriga (eelvaade)

Õppetunnis [Õppetund 3](../lesson-3-agent-evals/README.md) mõõtsid agenti. Nüüd lased Microsoftil
Foundryl **seda sinu eest täiustada**. Agendi **optimeerija** käitab sinu agenti väikesel testandmestikul,
hindab vastuseid, pakub paremaid konfiguratsioone, hindab ka neid ja annab teada, milline neist võitis.
Vaatad võitja üle, rakendad selle ja juurutad uuesti.

> **Eelvaade.** Agendi optimeerija ja `azd ai agent optimize` käsk on **eelvaates**
> (Microsoft Learn kontrollitud 10. detsembril 2026). See tähendab, et käsud, lipud ja väljund võivad
> versioonide vahel muutuda; kehtivad
> [Microsoft Azure'i eelvaadete täiendavad kasutustingimused](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ning sinu tellimusel võib olla vaja kasutusluba (Learnis on HTTP 400 viga kirjas juhul, kui
> `optimize` vastuseks kuvatakse „subscription not on allow list“). Kinnita tööriistade versioonid ja tutvu uuesti
> `azd ai agent optimize --help` enne lipu kasutamisele lootmist. Iga käituskord **kutsub välja sinu mudeleid ja sinu
> agenti**, ning sellega kaasnevad kulud.

> **Mida selles hoidlas valideeritakse.** Reaalajas käitus 10. detsembril 2026 versioonidega `azd` 1.40.2 ja
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (otsesed lipud, `gpt-5.1` mõlema
> mudeliga, 2 kandidaati), `status`, `status --candidate`, `list`, `download`, `apply`, võitja uuesti juurutamine ja käivitamine ning puhastuskäsud
> ning (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Reaalajas kontrollimata:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ja `cancel` töötava töö puhul
> (lõpetatud töö tühistamine annab vea). Võrguühenduseta testid kontrollivad käske, lippe ja näidisfaile.

## Õpieesmärgid

Selle õppetunni lõpuks oskad:

- selgitada, mida agendi optimeerija muudab (juhised, tööriistade kirjeldused, mudel) ja mida see
  kunagi ei muuda (sinu kood, tööriista loogika, parameetrite tüübid).
- muuta majutatud agenti **optimeerimiseks valmis** kasutades `load_config()` ja `.agent_configs/baseline/` kausta.
- Kirjutada väikese hindamisandmestiku ülesandepõhiste kriteeriumidega ja käivitada tsükkel: lähteversioon, andmestik,
  hindaja, eesmärk, kandidaadid, olek, rakendamine või juurutamine, allalaadimine, tühistamine ja loendamine.
- Lugeda tulemuste tabelit ja otsustada, kas tulemuse paranemine on tegelik.
- Valida **optimeerimise,**, **juhiste ise muutmise** ja **Õppetunni 3 hindamise käivitamise vahel**.

---

## Eeltingimused

1. [Õppetund 3](../lesson-3-agent-evals/README.md) (hindamised) ja
   [Õppetund 4](../lesson-4-agentdeployment/README.md) (juurutasid lähtekoodist majutatud agendi).
2. Microsoft Foundry projekt piirkonnas, kus
   [majutatud agendid on saadaval](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Majutatud agendi optimeerimine on saadaval kõikjal, kus majutatud agendidki, välja arvatud piirkonnas Norway East.
3. Rollid: **Foundry kasutaja** projektis (juurutamiseks, käivitamiseks ja optimeerimiseks).
   projekti või mudelijuurutuse loomiseks on vaja kõrgemaid õigusi: (Omanik või Kaastööline koos rollimääramise õigusega).
4. Projekti **`gpt-5.1` juurutus** . Selles õppetunnis kasutatakse seda agendi jaoks; *hindamismudel*
   (hindab vastuseid) ja *optimeerimismudel* (kirjutab kandidaadid). Kasuta `gpt-5.1` kõigi kolme jaoks.
   Enne mudeli kasutamise kavandamist vaata üle [mudelite kasutuselt kõrvaldamise ajakava](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   .
5. Tööriistad: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** ja
   **`azure.ai.agents` 1.3.1** laiendus (`azd extension install azure.ai.agents`), Python 3.12 või uuem.
6. **Kulud.** Ühel käivituskorral, kus on 8 ülesannet, 1 hindaja ja 2 kandidaati, hinnatakse agenti järgmise arvu põhjal:
   (1 lähteversioon + 2 kandidaati) × 8 rida; hindaja hindab iga vastuse. Learni hinnangu arvutusvalem
   on saadaval jaotises [Agendi optimeerija kulu ja tokenikasutus](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Hinnang ega portaalis kuvatav näit pole kululimiit. Kustuta loodud ressursid (vt
   [Puhastamine](#clean-up)).

> **Ohutus ennekõike.** Käivitamise ajal **kutsub optimeerija päriselt välja sinu agendi tööriistad**, agendi
> õigustega. Ära kunagi optimeeri agenti, mille tööriistad kirjutavad päris
> süsteemi andmeid, saadavad seal sõnumeid või kustutavad neid. Selles õppetunnis kasutatavad tööriistad loevad ainult väljamõeldud mälusiseseid andmeid.

---

## 1. Mida optimeerija teeb (ja mida mitte)

Annad optimeerijale **lähteversiooni** (konfiguratsiooni, mille sinu agent praegu laadib), **andmestiku**
(kontrollidega ülesanded), **hindajad** (hindamise viisi) ja **eesmärgi**. Seejärel alustab see tsüklit:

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
| **Juhised** (`instructions.md`) | Sinu Pythoni koodi, raamistikku ega majutusadapterit |
| **Tööriistade kirjeldused** ja parameetrite kirjeldused (`tools.json`) | Tööriista loogikat, parameetrite tüüpe, vaikeväärtusi ega kohustuslikke välju |
| **Oskused** (kaust `skills/` — ainult majutatud agentide puhul; selles õppetunnis ei kasutata) | Sinu andmeid, teadmiste allikaid ega taristut |
| **Mudel** (ainult juhul, kui annad sellele otsimiseks teisi juurutusi `--target-model`) | Andmestikku ega hindajaid |

Sinu agent kutsub `load_config()` käivitamisel. Kui käivitust ei toimu, tagastab see lähteversiooni; käivituse ajal suunab teenus
sama *koodi* kandidaadile, nii et kandidaadi proovimiseks ei pea sa kunagi koodi muutma.

### Millist tüüpi agent?

Learni ülevaates öeldakse, et **viipagente** optimeeritakse Foundry portaalis (vahekaardil **Optimize**
() ) **ja majutatud agente** Azure Developer CLI abil. Selles õppetunnis kasutatakse CLI-d, seega on sihtmärk
väike **majutatud agent**. Viipagendid ei vaja koodimuudatusi ning portaal kuvab enne esitamist kuluhinnangu
— hea põhjus proovida hiljem viipagendi puhul portaali
([Kiirjuhend: viipagendi optimeerimine](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimeerida, käsitsi muuta või hinnata?

| Olukord | Kasuta |
| --- | --- |
| Sa ei tea veel, kas agent on hea | Kõigepealt [Õppetunni 3](../lesson-3-agent-evals/README.md) hindamine. Optimeerimine ilma usaldusväärse lähteversioonita raiskab raha. |
| Üks selge viga (vale toon, puuduv reegel) | Muuda juhiseid ise. See on kiirem ja tasuta. |
| Palju väiksemaid puudujääke ülesannete lõikes või soovid mitut ümbersõnastust ja mudelit võrdselt katsetada | optimeerija: see testib kõiki kandidaate sama andmestikuga. |
| Puudujääk on tööriista koodis, andmetes või otsingus | Paranda kood või andmed. Optimeerija muudab ainult seda, mida mudel loeb. |
| Agent saab juba peaaegu maksimumilähedase tulemuse | Pole midagi võita: Learn nimetab alla 0,03 suurust paranemist „müraks“. |

---

## 2. Näidis: tahtlikult nõrk sisseelamisagent

`onboarding-agent/` on väljamõeldud ettevõtte jaoks loodud väike majutatud agent (Contoso). Sellel on kolm
kirjutuskaitstud tööriista (kolleegide otsimine, õpitee leidmine ja kontrollnimekirja hankimine). Selle lähteversioon on meelega nõrk
— nii on optimeerijal midagi parandada:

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

`main.py` moodustab kogu integratsiooni:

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

Kuna lähteversiooni juhistes öeldakse „kümme sõna või vähem“, ei saa agent kontrollnimekirja loetleda ega
töötavat koodi tagastada, mistõttu on iga ülesande `ground_truth` põhjalikkus väike. Selle puudujäägi optimeerija kõrvaldabki.

### Andmestik

Andmestik on **JSONL-fail**: kus igal real on üks ülesanne ja kordumatu `name`, `query`ning valikuline ülesandepõhine
`criteria` (— igaüks neist on `name` koos konkreetse, testitava `instruction`)ga. Valitud hindajad käivitatakse iga
ülesande puhul; kriteeriumid lisavad ülesandepõhised kontrollid.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Õppimise ajal piira andmestik 3–10 ülesandega. Lisa äärejuhtumeid (näiteks tundmatu teema või teemaväline
päring), sest just sellistes olukordades tulevad nõrgad juhised esile.

---

## 3. Praktiline harjutus

Käivita kõik käsud kataloogist `lesson-9-agent-optimizer`. Kasuta **uut ja kordumatut agendi nime**. Foundry agendid
on projektis nime järgi kordumatud, nii et sama nime kasutamine loob sellest agendist uue versiooni.

### 1. samm. Loo azd-projekt ja juuruta lähteversioon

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

*Täheldatud tulemus: lähteversioon vastab napilt, kümne või vähema sõnaga.*

> Kui `init` annab teada, et sa pole sisse logitud, või üritab GitHubist malli kloonida, käivita see
> giti hoidlas (— selle kursuse kloonis —) ja proovi uuesti; käsuga `--debug` õnnestus see meil siis, kui
> tavaline käsk ei õnnestunud. Meie keskkonnas oli sisselogimine tõrgetega; see pole dokumenteeritud käitumine.

### 2. samm. Käivita optimeerija

Lihtsaimal juhul edastatakse andmestik ja hindajad otse. `builtin.task_adherence` hindab
kas agent tegi seda, mida paluti; `builtin.response_completeness` võrdleb iga vastust vastava
rea `ground_truth`ga, tuues nii esile lähteversiooni liigse napisõnalisuse.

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
| `--dataset` | Kohalik JSONL-fail või registreeritud andmestik kujul `name:version`. |
| `--evaluator` | Sisseehitatud või kohandatud hindaja. Lisa rohkem hindajaid, korrates lippu. |
| `--eval-model` | Mudel, mis **hindab** vastuseid. |
| `--optimize-model` | Mudel, mis **kirjutab** kandidaadid (`gpt-5.1` sellel kursusel). Kohustuslik. |
| `--goal` | `improve_quality` (vaikimisi) või `reduce_cost`. |
| `--max-candidates` | Mitu kandidaati luua. Learni järgi võtab 2 kandidaati umbes 5–10 minutit; vaikeväärtus on 5. |
| `--target-model` | Teised juurutused, mille hulgast teenindusmudelit otsida. Kasuta koos lipuga `--goal reduce_cost`. Agendi praeguse mudeliga võrdne mudel jäetakse välja. |
| `--no-wait` | Esita töö ja tagasta toimingu ID ootamise asemel. |

> `azd` Versioonis 1.40.2 `azure.ai.agents` 1.3.1 **lükatakse tagasi pärandagent `eval.yaml`**. Kui sinu
> vanemates märkmetes seda mainitakse, loo hindamine käsuga `azd ai eval init` (vt
> [Hindamisandmestiku ja hindajate loomine](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ning edasta `--eval <name>`või kasuta `--config` optimeerimispäringu failiga.

### 3. samm. Jälgi käivitust

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Kahe kandidaadi käivitamine 8 ülesandega võtab ligikaudu 8–16 minutit. Kandidaadi olekuks võib ilmuda `-`
kui otsing peatub enne valideerimise lõppu; käivitus õnnestub sellest hoolimata.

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
`azd ai agent optimize deploy --candidate <candidate-id>` loob versiooni otse API kaudu, muutmata sinu faile. Learn soovitab
ning seejärel `apply` kasutada `deploy` kiirest
testist põhjalikuma töö puhul, sest nii saab muudatuse üle vaadata ja lähtekoodihoidlas säilitada.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6. samm. Võrdle lähteversiooni ja optimeeritud versiooni

Käivita sama küsimus uuesti ja võrdle tulemust 1. sammuga.

### 7. samm. Halda käivitusi

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` toimib ainult siis, kui töö on järjekorras või käimas. `download` laadib alla faili, mille kandidaat
määrab (näiteks jäljeanalüüsi aruande); hangi failide teed käsuga
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Tulemuste lugemine

Valideerimisel saadud tegelik käivitus (8 ülesannet, 2 hindajat, `--max-candidates 2`umbes 16 minutit):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Kuidas tulemust lugeda:

- Skoor on koondtulemus vahemikus 0,0 kuni 1,0. Learn käsitleb alla 0,03 jäävat paranemist mürana. See paranemine
  (+0.28) on suur, kuid põhineb **8 ülesandel**, seega käsitle seda signaalina, mitte tõendina.
- **Kulu ülesande kohta** on oluline. Võitja maksab ülesande kohta umbes 2,7 korda rohkem kui baastasemel lahendus.
- **Vaata muudatused enne juurutamist üle.** Võitnud juhised kasvasid ühest reast umbes 66 reani
  ning andmestikust võetud nimede ja vastusteni. See on **ülesobitamine sinu testandmestikule**.
  Testi rakendatud agenti uuesti ülesannetega, mida optimeerija pole näinud (eraldi hoitud failiga või Lesson 3
  hindamisega) enne selle juurutamist.
- Kui iga kandidaat saab baastasemel lahendusest madalama skoori, ära juuruta seda. Ka see on kehtiv tulemus.
- Kui baastasemel lahenduse skoor on juba 1,0, peatub töö enneaegselt ("kõik kandidaadid saavutavad juba
  täiusliku skoori"). Seda näitasid kaks valideerimiskäiku: kui baastasemel lahendus vastab juba hindaja nõuetele
  pole optimeerijal midagi paremaks muuta, seega muuda andmestik keerulisemaks või jäta optimeerimine vahele.

Valideerimise praktilised tähelepanekud:

- `builtin.task_adherence` üksi andis napisõnalisele baastasemel lahendusele skooriks 1,0, sest agent järgis oma
  juhist. Lisades `builtin.response_completeness` ja `ground_truth` iga rea kohta, tuli nõrkus
  ilmsiks. Vali hindajad, mis mõõdavad seda, mida soovid paremaks muuta.
- Allalaaditud ülesandepõhistes tulemustes ei viidanud hindaja põhjendused ülesande taseme
  `criteria`le, seega ära toetu ainult neile; kasuta `ground_truth` ja hindajaid.
- Ühes käigus sai ainult tööriistu sisaldav kandidaat baastasemel lahendusest madalama skoori. Kandidaadid võivad olla kehvemad.
- `apply` kirjutab `.agent_configs/<candidate>/`, loob `baseline_opt_<job>` varukausta ja määrab
  `OPTIMIZATION_CANDIDATE_ID` teenuse all `env` failis `azure.yaml`, mistõttu
  `load_config()` valib kandidaadi pärast `azd deploy <service-name>`.
- CLI kirjutab üle `metadata.yaml` võtmega `tool_file` (ainsuses).
- `azd ai agent init` kirjutas sinu projekti lõpp-punkti faili `azure.yaml`; ära lisa seda faili lähtekoodihoidlasse.

---

## Puhastamine

Optimeerija käivitused jätavad sinu projekti ressursse. Kustuta need, kui oled lõpetanud:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Käivita see azd-projekti kaustast. `<service-name>` on võti asukohas `services:` failis `azure.yaml`,
mis võib erineda juurutatud agendi omast `name:`. azd lükkab tagasi agendi nime, mis pole ühtlasi ka
teenuse nimi. Hoia alles `--force` pärast agendi käivitamist: ilma selleta võib teenus vastata
HTTP 409-ga, sest seansid takistavad kustutamist.

Luuakse ka muud peale agendi. Iga töö registreerib ka ühe **hindamise**
(`agent_optimization_eval_...`), ühe `opt-inline-...` **andmestiku**, ja ühe `eval-data-<timestamp>`
andmestiku iga hindamiskäivituse kohta. Selle õppetunni valideerimisel jätsid kolm tööd alles 3 hindamist ja
43 andmestikku (40 hindamiskäivitust). Hindamiskäsud pärinevad `azure.ai.evaluations`
laiendusest ja andmestikukäsud eraldi `azure.ai.dataset` laiendusest. Mõlemad on
**beetaversioonis**, ja `microsoft.foundry` pakett ei sisalda kumbagi. Paigalda need ja kustuta seejärel
järelejäänud ressursid azd-projekti kaustast:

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
[Lesson 13](../lesson-13-agent-cicd/README.md); seepärast ava andmestik ja kontrolli selle ridu ning loomise
aega, enne kui kustutad prefiksi alusel. Versioonis 1.3.1 puudub `optimize delete` käsk, seega jäävad tööd
`optimize list` ajalukku.

---

## Tõrkeotsing

| Sümptom | Tõenäoline põhjus | Lahendus |
| --- | --- | --- |
| `optimize` tagastab HTTP 400 | Tellimus pole eelversiooni jaoks lubatud | Küsi ligipääsu oma Microsofti kontaktisikult (Learn). |
| `legacy optimization/eval configuration is not supported` | Pärandagent `eval.yaml` või `--config` fail, mille ülataseme võti on `agent` võti | Kasuta lippe, `--eval`või ajakohast optimeerimispäringu faili. |
| `a dataset is required` / `at least one evaluator is required` | Puudub `--dataset` või `--evaluator` | Edasta mõlemad. |
| `optimization_model ... required` | Puudub `--optimize-model` | Edasta juurutatud `gpt-5.1` mudel. |
| Käivitamisel konfiguratsiooni ei leitud | `.agent_configs/baseline` pole juurutatud | Hoia kaust samas kohas kui `main.py` ja eemal asukohast `.agentignore`. |
| Töö on takerdunud | Teenuse tõrge | `azd ai agent optimize cancel <operation-id>` ja proovi uuesti. |
| HTTP 429 | Jagatud mudeli kvoot | Oota ja proovi uuesti; kasuta vähem ridu ja kandidaate. |

---

## Allikad

- [Mis on agendi optimeerija?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Valmista agent ette optimeerimiseks](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimeeri agendi juhiseid, oskusi, tööriistu ja mudeleid](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Loo hindamisandmestik ja hindajad](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Agendi optimeerija kulu ja tokenite kasutus](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Kiirstart: majutatud agendi optimeerimine](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Järgmised sammud

- Tagasi kursusele [Lesson 3: Agendi hindamised](../lesson-3-agent-evals/README.md) tugevamate hindajate loomiseks.
- Edasi kursusele [Lesson 12: Tootmiskeskkonna seire](../lesson-12-production-monitoring/README.md) optimeeritud agendi tootmiskeskkonnas jälgimiseks.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->