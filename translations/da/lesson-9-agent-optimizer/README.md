# Lektion 9: Optimér din agent med Agent Optimizer (forhåndsvisning)

I [Lektion 3](../lesson-3-agent-evals/README.md) målte du en agent. Nu lader du Microsoft
Foundry **forbedre den for dig**. Den **agentoptimering** kører din agent mod et lille testsæt,
bedømmer svarene, foreslår bedre konfigurationer, bedømmer også dem og fortæller dig, hvilken der vandt.
Du gennemgår vinderen, anvender den og genudruller.

> **Forhåndsvisning.** Agentoptimeringen og `azd ai agent optimize` kommandoen er i **forhåndsvisning**
> (Microsoft Learn kontrolleret 10. december 2026). For dig betyder det: Kommandoer, flag og output kan
> ændre sig mellem udgivelser,
> [Supplerende vilkår for brug af Microsoft Azure-forhåndsvisninger](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> gælder, og dit abonnement skal muligvis godkendes til det (Learn angiver en HTTP 400 for
> `optimize` som "abonnementet er ikke på tilladelseslisten"). Fastlås dine værktøjsversioner, og læs
> `azd ai agent optimize --help` igen, før du stoler på et flag. Hver kørsel **bruger dine modeller og din
> agent**, og medfører derfor omkostninger.

> **Hvad der er valideret i dette lager.** Kørt live den 10. december 2026 med `azd` 1.40.2 og
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (direkte flag, `gpt-5.1` for begge
> modeller, 2 kandidater), `status`, `status --candidate`, `list`, `download`, `apply`, en
> genudrulning plus invoke af vinderen samt oprydningskommandoerne (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Ikke verificeret live:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, og `cancel` på et igangværende job
> (annullering af et afsluttet job giver en fejl). Offline-tests kontrollerer kommandoerne, flagene og eksempelfilerne.

## Læringsmål

Når du er færdig med denne lektion, kan du:

- Forklare, hvad agentoptimeringen ændrer (instruktioner, værktøjsbeskrivelser, model) og hvad den
  aldrig ændrer (din kode, værktøjslogik, parametertyper).
- Gøre en hostet agent **klar til optimering** med `load_config()` og en `.agent_configs/baseline/` mappe.
- Skrive et lille evalueringsdatasæt med kriterier på opgaveniveau og køre løkken: baseline, datasæt,
  evaluering, mål, kandidater, status, anvend eller udrul, download, annullér og vis liste.
- Læse resultattabellen og afgøre, om en scoreforbedring er reel.
- Vælge mellem **optimering**, **selv at redigere instruktionerne** og **at køre en evaluering fra Lektion 3**.

---

## Forudsætninger

1. [Lektion 3](../lesson-3-agent-evals/README.md) (evalueringer) og
   [Lektion 4](../lesson-4-agentdeployment/README.md) (udrullede du en hostet agent fra kildekode).
2. Et Microsoft Foundry-projekt i en region, hvor
   [hostede agenter er tilgængelige](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimering af hostede agenter er tilgængelig alle steder, hvor hostede agenter er, undtagen Norway East.
3. Roller: **Foundry-bruger** på projektet (til at udrulle, kalde og køre optimeringer). Oprettelse af et
   projekt eller en modeludrulning kræver mere (Ejer eller Bidragyder samt en rolle til rolletildeling).
4. En **`gpt-5.1` udrulning** i projektet. Denne lektion bruger den til agenten, *evalueringsmodellen*
   (bedømmer svar) og *optimeringsmodellen* (skriver kandidater). Brug `gpt-5.1` til alle tre.
   Tjek [planen for udfasning af modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   før du planlægger at bruge en model.
5. Værktøjer: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** og udvidelsen
   **`azure.ai.agents` 1.3.1** udvidelse (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Omkostninger.** Én kørsel med 8 opgaver, 1 evaluering og 2 kandidater evaluerer agenten på
   (1 baseline + 2 kandidater) x 8 rækker, og dommeren bedømmer hvert svar. Learns formel til beregning af
   findes i [Agent Optimizer: omkostninger og tokenforbrug](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Hverken estimatet eller portalens tal er en forbrugsgrænse. Slet det, du opretter (se
   [Ryd op](#clean-up)).

> **Sikkerhed først.** Under en kørsel **kalder optimeringen agentens værktøjer i virkeligheden**, med
> agentens tilladelser. Optimér aldrig en agent, hvis værktøjer skriver, sender eller sletter noget i et
> rigtigt system. Værktøjerne i denne lektion læser kun fiktive data, der ligger i hukommelsen.

---

## 1. Hvad optimeringen gør (og ikke gør)

Du giver optimeringen en **baseline** (den konfiguration, som din agent indlæser i dag), et **datasæt**
(opgaver med kontroller), **evalueringer** (hvordan der skal scores) og et **mål**. Derefter gentager den følgende løkke:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Den ændrer | Den ændrer ikke |
| --- | --- |
| **Instruktioner** (`instructions.md`) | Din Python-kode, dit framework eller din hostingadapter |
| **Værktøjsbeskrivelser** og parameterbeskrivelser (`tools.json`) | Værktøjslogik, parametertyper, standardværdier og obligatoriske felter |
| **Kompetencer** (en `skills/` mappe, kun for hostede agenter; bruges ikke i denne lektion) | Dine data, videnskilder eller infrastruktur |
| **Model** (kun hvis du giver den andre udrulninger at søge blandt `--target-model`) | Datasættet og evalueringerne |

Din agent kalder `load_config()` ved opstart. Når ingen kørsel er aktiv, returnerer den baselinen; under en
kørsel retter tjenesten den *samme kode* mod en kandidat, så du behøver aldrig at redigere koden for at prøve en kandidat.

### Hvilken agenttype?

Oversigten i Learn siger, at **promptagenter** optimeres fra Foundry-portalen (via fanen **Optimér**
fanen) og **hostede agenter** via Azure Developer CLI. Denne lektion bruger CLI'et, så målet er
en lille **hostet agent**. Promptagenter kræver ingen kodeændringer, og portalen viser et omkostningsestimat
før du sender anmodningen, hvilket er en god grund til senere at prøve portalen til en promptagent
([Hurtigstart: Optimér en promptagent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimér, redigér manuelt eller evaluér?

| Situation | Brug |
| --- | --- |
| Du ved endnu ikke, om agenten er god | En [evaluering fra Lektion 3](../lesson-3-agent-evals/README.md) først. Optimering uden en baseline, du har tillid til, spilder penge. |
| Én tydelig fejl (forkert tone, en manglende regel) | Redigér instruktionerne selv. Det er hurtigere og gratis. |
| Mange mindre svagheder på tværs af opgaver, eller du vil afprøve flere omskrivninger og modeller på en retfærdig måde | Optimeringen: Den tester hver kandidat på det samme datasæt. |
| Svagheden ligger i værktøjskode, data eller hentning | Ret koden eller dataene. Optimeringen ændrer kun det, modellen læser. |
| Agenten scorer allerede næsten maksimalt | Intet at vinde: Learn betegner forbedringer under 0.03 som "støj". |

---

## 2. Eksemplet: en bevidst svag onboardingagent

`onboarding-agent/` er en lille hostet agent til en fiktiv virksomhed (Contoso). Den har tre
skrivebeskyttede værktøjer (find kolleger, find en læringssti, hent en tjekliste). Dens baseline er svag med vilje,
så optimeringen har noget at rette:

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

`main.py` er hele integrationen:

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

Fordi baselineinstruktionerne siger "ti ord eller færre", kan agenten ikke vise en tjekliste eller
returnere brugbar kode, så fuldstændigheden i forhold til hvert opgaves `ground_truth` kriterier er lav. Det er denne mangel, optimeringen afhjælper.

### Datasættet

Et datasæt er **JSONL**: én opgave pr. linje med et entydigt `name`, en `query`og valgfri
`criteria` (hver med en `name` samt et specifikt, testbart `instruction`). De evalueringer, du vælger, køres for hver
opgave; kriterierne tilføjer kontroller for hver enkelt opgave.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Begræns det til 3 til 10 opgaver, mens du lærer. Medtag randtilfælde (et ukendt emne, en anmodning uden for området
anmodning), for det er dér, svage instruktioner fejler.

---

## 3. Praktisk øvelse

Kør alt fra `lesson-9-agent-optimizer`. Brug et **nyt, entydigt agentnavn**. Foundry-agenter
har unikke navne i hvert projekt, så hvis du genbruger et navn, oprettes der en ny version af den agent.

### Trin 1. Opret azd-projektet, og udrul baselinen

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

*Observeret: Baselinen svarer kortfattet med ti ord eller færre.*

> Hvis `init` siger, at du ikke er logget ind, eller forsøger at klone en skabelon fra GitHub, skal du køre den i
> et git-lager (din klon af dette kursus) og prøve igen; med `--debug` lykkedes det for os, da
> det almindelige kald ikke gjorde. Dette var en ustabil logon i vores miljø, ikke en dokumenteret adfærd.

### Trin 2. Kør optimeringen

Den enkleste form angiver datasættet og evalueringerne direkte. `builtin.task_adherence` bedømmer
om agenten gjorde det, der blev bedt om; `builtin.response_completeness` sammenligner hvert svar med
rækkens `ground_truth`, hvilket afslører en for kortfattet baseline.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Flag | Betydning |
| --- | --- |
| `--dataset` | En lokal JSONL-fil eller et registreret datasæt som `name:version`. |
| `--evaluator` | En indbygget eller brugerdefineret evaluering. Gentag flaget for at tilføje flere. |
| `--eval-model` | Den model, der **bedømmer** svar. |
| `--optimize-model` | Den model, der **skriver** kandidater (`gpt-5.1` i dette kursus). Påkrævet. |
| `--goal` | `improve_quality` (standard) eller `reduce_cost`. |
| `--max-candidates` | Hvor mange kandidater der skal genereres. Learn: 2 tager cirka 5 til 10 minutter; standarden er 5. |
| `--target-model` | Andre udrulninger, der skal søges blandt som den model, der leverer tjenesten. Brug dette sammen med `--goal reduce_cost`. En model, der er den samme som agentens nuværende model, fjernes. |
| `--no-wait` | Send anmodningen, og returnér operations-id'et i stedet for at vente. |

> `azd` 1.40.2 med `azure.ai.agents` 1.3.1 **afviser den ældre agent `eval.yaml`**. Hvis dine
> ældre noter nævner det, skal du oprette en evaluering med `azd ai eval init` (se
> [Opret et evalueringsdatasæt og evalueringer](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> og angive `--eval <name>`, eller bruge `--config` med en optimeringsanmodningsfil.

### Trin 3. Følg kørslen

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

En kørsel tager cirka 8 til 16 minutter for 2 kandidater på 8 opgaver. En kandidat kan vise `-`
hvis søgningen går i stå, før valideringen er færdig; kørslen lykkes stadig.

### Trin 4. Gennemgå en kandidat

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Trin 5. Anvend vinderen, gennemgå forskellene, og genudrul

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` skriver kandidaten til `.agent_configs/<candidate-id>/` og `azd deploy` udruller den.
`azd ai agent optimize deploy --candidate <candidate-id>` opretter versionen direkte via
API'et uden at ændre dine filer. Learn anbefaler `apply` derefter `deploy` til alt ud over en hurtig
test, fordi ændringen så kan gennemgås og findes i kildekontrol.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Trin 6. Sammenlign baseline og optimeret version

Kald det samme spørgsmål igen, og sammenlign med trin 1.

### Trin 7. Administrer kørsler

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` virker kun, mens et job er sat i kø eller er i gang. `download` henter en fil, som en kandidat
angiver (for eksempel en rapport om sporingsanalyse); hent stierne fra
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Læs resultaterne

Reel kørsel fra valideringen (8 opgaver, 2 evalueringer, `--max-candidates 2`, cirka 16 minutter):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Sådan læses den:

- Scoren er en samlet værdi fra 0,0 til 1,0. Learn betragter gevinster under 0,03 som støj. Denne gevinst
  (+0.28) er stor, men den bygger på **8 opgaver**, så betragt den som et signal, ikke et bevis.
- **Omkostning pr. opgave** har betydning. Vinderen koster cirka 2,7 gange så meget pr. opgave som baseline.
- **Gennemgå ændringerne, før du implementerer.** Instruktionerne, der vandt, voksede fra én linje til omkring 66
  og citerede navne og svar hentet fra datasættet. Det er **overtilpasning til dit testsæt**.
  Test den anvendte agent igen på opgaver, som optimizeren aldrig har set (en holdt-ude-fil eller en evaluering i lektion 3
  evaluering) før du sender den ud.
- Hvis alle kandidater scorer lavere end baseline, skal du ikke implementere dem. Det er et gyldigt resultat.
- Når baseline allerede scorer 1,0, afsluttes jobbet tidligt ("alle kandidater opnår allerede
  perfekte scorer"). To valideringskørsler viste dette: En baseline, der allerede opfylder dommerens krav,
  giver optimizeren intet at forbedre, så gør datasættet sværere, eller spring optimeringen over.

Praktiske resultater fra valideringen:

- `builtin.task_adherence` alene gav en kortfattet baseline en score på 1,0, fordi agenten fulgte sin
  egen instruktion. Tilføjelse af `builtin.response_completeness` plus en `ground_truth` pr. række var det, der
  afslørede svagheden. Vælg evaluatorer, der måler det, du ønsker at forbedre.
- I de downloadede resultater pr. opgave henviste dommerens begrundelser ikke til opgaveniveauets
  `criteria`, så stol ikke udelukkende på dem; brug `ground_truth` og evaluatorer.
- Den kandidat, der kun brugte værktøjer, fik i én kørsel en lavere score end baseline. Kandidater kan være dårligere.
- `apply` skriver `.agent_configs/<candidate>/`, en sikkerhedskopimappe og angiver `baseline_opt_<job>` under tjenesten
  `OPTIMIZATION_CANDIDATE_ID` i `env` , hvilket er sådan `azure.yaml`vælger kandidaten efter
  `load_config()` . `azd deploy <service-name>`.
- CLI'en omskriver `metadata.yaml` med nøglen `tool_file` (i ental).
- `azd ai agent init` skrev dit projekts endpoint ind i `azure.yaml`; hold den fil ude af versionsstyringen.

---

<a id="clean-up"></a>

## Ryd op

Optimizeren efterlader ressourcer i dit projekt. Slet dem, når du er færdig:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Kør den fra azd-projektmappen. `<service-name>` er nøglen under `services:` i `azure.yaml`,
, som kan være en anden end den udrullede agents `name:`. azd afviser et agentnavn, der ikke også er et
tjenestenavn. Behold `--force` når agenten er blevet kaldt: Uden det kan tjenesten svare med
HTTP 409, fordi sessioner blokerer sletningen.

Agenten er ikke det eneste, der oprettes. Hvert job registrerer også en **evaluering**
(`agent_optimization_eval_...`), ét `opt-inline-...` **datasæt**, og ét `eval-data-<timestamp>`
datasæt for hver evalueringskørsel. I valideringen til denne lektion efterlod tre job 3 evalueringer og
43 datasæt (40 evalueringskørsler). Evalueringskommandoerne kommer fra `azure.ai.evaluations`
udvidelsen, og datasætkommandoerne fra den separate `azure.ai.dataset` udvidelse. Begge er
**beta**, og `microsoft.foundry` pakken indeholder ingen af dem. Installer dem, og slet derefter
resterne fra azd-projektmappen:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Når du sletter en evaluering, fjernes dens kørsler, men ikke dens datasæt, så slet begge dele. Præfikset `eval-data-`
bruges også til datasæt, som andre `azd ai eval` arbejdsforløb efterlader, for eksempel i
[Lektion 13](../lesson-13-agent-cicd/README.md), så åbn et datasæt, og kontrollér dets rækker og oprettelses
tidspunkt, før du sletter efter præfiks. Der er ingen `optimize delete` kommando i 1.3.1, så job forbliver i
`optimize list` historikken.

---

## Fejlfinding

| Symptom | Sandsynlig årsag | Løsning |
| --- | --- | --- |
| `optimize` returnerer HTTP 400 | Abonnementet har ikke adgang til forhåndsvisningen | Bed din Microsoft-kontakt om adgang (Learn). |
| `legacy optimization/eval configuration is not supported` | En ældre agent `eval.yaml` eller en `--config` fil med en `agent` nøgle på øverste niveau | Brug flag, `--eval`eller en aktuel anmodningsfil til optimering. |
| `a dataset is required` / `at least one evaluator is required` | Mangler `--dataset` eller `--evaluator` | Angiv begge. |
| `optimization_model ... required` | Ingen `--optimize-model` | Angiv en udrullet `gpt-5.1` model. |
| Ingen konfiguration fundet ved opstart | `.agent_configs/baseline` er ikke udrullet | Behold mappen ved siden af `main.py` og uden for `.agentignore`. |
| Jobbet sidder fast | Problem med tjenesten | `azd ai agent optimize cancel <operation-id>` og prøv igen. |
| HTTP 429 | Delt modelkvote | Vent, og prøv igen; brug færre rækker og kandidater. |

---

## Kilder

- [Hvad er agentoptimizeren?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Gør din agent klar til optimering](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimer agentinstruktioner, færdigheder, værktøjer og modeller](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Opret et evalueringsdatasæt og evaluatorer](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Omkostninger og tokenforbrug for agentoptimizeren](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Hurtig start: Optimér en hostet agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Næste trin

- Tilbage til [Lektion 3: Agent-evalueringer](../lesson-3-agent-evals/README.md) for at opbygge stærkere evaluatorer.
- Videre til [Lektion 12: Produktionsovervågning](../lesson-12-production-monitoring/README.md) for at overvåge den optimerede agent i produktion.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->