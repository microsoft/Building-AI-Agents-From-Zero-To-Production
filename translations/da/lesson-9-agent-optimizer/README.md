# Lektion 9: Optimér din agent med Agent Optimizer (forhåndsvisning)

I [Lektion 3](../lesson-3-agent-evals/README.md) målte du en agent. Nu lader du Microsoft
Foundry **forbedre den for dig**. Den **agentoptimering** kører din agent mod et lille testsæt,
bedømmer svarene, foreslår bedre konfigurationer, bedømmer også dem og fortæller dig, hvilken der vandt.
Du gennemgår vinderen, anvender den og udruller igen.

> **Forhåndsvisning.** Agent Optimizer og `azd ai agent optimize` kommandoen er i **forhåndsvisning**
> (Microsoft Learn blev kontrolleret den 10. december 2026). Det betyder for dig, at kommandoer, flag og output kan
> ændre sig mellem udgivelser, at
> [Supplerende vilkår for brug af Microsoft Azure-forhåndsvisninger](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> gælder, og at dit abonnement muligvis skal være godkendt til brugen (Learn angiver en HTTP 400-fejl på
> `optimize` som "abonnementet er ikke på tilladelseslisten"). Fastlås dine værktøjsversioner, og læs
> `azd ai agent optimize --help` igen, før du stoler på et flag. Hver kørsel **bruger dine modeller og din
> agent**, og medfører derfor omkostninger.

> **Hvad der er valideret i dette lager.** Kørt live den 10. december 2026 med `azd` 1.40.2 og
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (direkte flag, `gpt-5.1` for begge
> modeller, 2 kandidater), `status`, `status --candidate`, `list`, `download`, `apply`, en
> genudrulning efterfulgt af invoke af vinderen samt oprydningskommandoerne (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Ikke live-verificeret:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, og `cancel` på et igangværende job
> (annullering af et afsluttet job returnerer en fejl). Offline-test kontrollerer kommandoerne, flagene og eksempelfilerne.

## Læringsmål

Når du har gennemført denne lektion, kan du:

- Forklare, hvad agentoptimeringen ændrer (instruktioner, værktøjsbeskrivelser, model) og hvad den
  aldrig ændrer (din kode, værktøjslogik, parametertyper).
- Gøre en hostet agent **klar til optimering** med `load_config()` og en `.agent_configs/baseline/` mappe.
- Skrive et lille evalueringsdatasæt med kriterier på opgaveniveau og køre løkken: baseline, datasæt,
  evaluering, mål, kandidater, status, anvendelse eller udrulning, download, annullering og oversigt.
- Læse resultattabellen og afgøre, om en forbedring af scoren er reel.
- Vælge mellem **optimering**, **selv at redigere instruktionerne** og **at køre en evaluering fra Lektion 3**.

---

## Forudsætninger

1. [Lektion 3](../lesson-3-agent-evals/README.md) (evalueringer) og
   [Lektion 4](../lesson-4-agentdeployment/README.md) (udrullede du en hostet agent fra kildekoden).
2. Et Microsoft Foundry-projekt i et område, hvor
   [hostede agenter er tilgængelige](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimering af hostede agenter er tilgængelig overalt, hvor hostede agenter er tilgængelige, bortset fra Norway East.
3. Roller: **Foundry User** i projektet (til udrulning, kald og kørsel af optimeringer). Oprettelse af et
   projekt eller en modeludrulning kræver desuden (Owner eller Contributor samt en rolle til rolletildeling).
4. En **`gpt-5.1` udrulning** i projektet. Denne lektion bruger den til agenten, *evalueringsmodellen*
   (bedømmer svar) og *optimeringsmodellen* (skriver kandidater). Brug `gpt-5.1` til alle tre.
   Se [planen for udfasning af modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   før du planlægger med udgangspunkt i en model.
5. Værktøjer: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** og udvidelsen
   **`azure.ai.agents` 1.3.1** udvidelsen (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Omkostninger.** Én kørsel med 8 opgaver, 1 evaluator og 2 kandidater evaluerer agenten på
   (1 baseline + 2 kandidater) x 8 rækker, og bedømmeren scorer hvert svar. Learns formel til beregning af omkostninger
   findes i [Omkostninger og tokenforbrug for Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Hverken estimatet eller tallet i portalen er en forbrugsgrænse. Slet det, du opretter (se
   [Ryd op](#clean-up)).

> **Sikkerheden først.** Under en kørsel **bruger optimeringen agentens værktøjer i praksis**, med
> agentens tilladelser. Optimér aldrig en agent, hvis værktøjer skriver, sender eller sletter noget i et
> reelt system. Værktøjerne i denne lektion læser kun fiktive data, der ligger i hukommelsen.

---

## 1. Hvad optimeringen gør (og ikke gør)

Du giver optimeringen en **baseline** (den konfiguration, som agenten indlæser i dag), et **datasæt**
(med opgaver og kontroller), **evalueringer** (til bedømmelse) og et **mål**. Derefter kører den i en løkke:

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
| **Færdigheder** (en `skills/` mappe, kun for hostede agenter; bruges ikke i denne lektion) | Dine data, videnskilder eller din infrastruktur |
| **Model** (kun hvis du giver den andre udrulninger, den kan søge i `--target-model`) | Datasættet og evalueringerne |

Din agent kalder `load_config()` ved opstart. Når ingen kørsel er aktiv, returnerer den baselinen; under en
kørsel retter tjenesten den *samme kode* mod en kandidat, så du aldrig behøver at redigere kode for at afprøve en.

### Hvilken agenttype?

Oversigten i Learn siger, at **prompt-agenter** optimeres fra Foundry-portalen (under fanen **Optimér**
og) hostede agenter **via Azure Developer CLI. Denne lektion bruger CLI'en, så målet er** en lille
hostet agent **Prompt-agenter kræver ingen kodeændringer, og portalen viser et omkostningsestimat**. før du sender anmodningen, hvilket er en god grund til senere at prøve portalen til en prompt-agent
Hurtigstart: Optimér en prompt-agent
([Optimér, redigér manuelt eller evaluér?](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Situation

| Brug | Du ved endnu ikke, om agenten er god |
| --- | --- |
| En | evaluering fra Lektion 3 [først. Optimering uden en baseline, du har tillid til, er spild af penge.](../lesson-3-agent-evals/README.md) Én tydelig fejl |
| forkert tone, en manglende regel (Redigér instruktionerne selv. Det er hurtigere og gratis.) | Mange mindre svagheder på tværs af opgaver, eller du vil sammenligne flere omskrivninger og modeller på en fair måde |
| Optimeringen: Den tester alle kandidater på det samme datasæt. | Svagheden ligger i værktøjskoden, dataene eller hentningen |
| Ret koden eller dataene. Optimeringen ændrer kun det, modellen læser. | Agenten scorer allerede tæt på toppen |
| Intet at vinde: Learn betragter forbedringer under 0.03 som "støj". | 2. Eksemplet: en bevidst svag onboarding-agent |

---

## er en lille hostet agent for en fiktiv virksomhed

`onboarding-agent/` Contoso (. Den har tre)skrivebeskyttede værktøjer
find kolleger, find et læringsforløb, hent en tjekliste (. Dens baseline er svag med hensyn til)formål, så optimeringen har noget at rette:
udgør hele integrationen:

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

`main.py` Fordi baselineinstruktionerne siger "ti ord eller færre", kan agenten ikke vise en tjekliste eller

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

returnere fungerende kode, så fuldstændigheden i forhold til hvert opgaves
kriterier `ground_truth` er lav. Det er denne mangel, optimeringen afhjælper.

### Datasættet

Et datasæt er **JSONL**: med én opgave pr. linje og et unikt `name`, et `query`og eventuelt kriterier på opgaveniveau
`criteria` (hver et `name` samt et specifikt, testbart `instruction`). De evalueringer, du vælger, køres på hver
opgave; kriterierne tilføjer kontroller for den enkelte opgave.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Begræns dig til 3 til 10 opgaver, mens du lærer. Medtag grænsetilfælde (et ukendt emne, en anmodning uden for området
anmodning), fordi det er dér, svage instruktioner fejler.

---

## 3. Praktisk øvelse

Kør alt fra `lesson-9-agent-optimizer`. Brug et **nyt, unikt agentnavn**. Foundry-agenter
har unikke navne inden for et projekt, så hvis du genbruger et navn, oprettes der en ny version af agenten.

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
> et Git-lager (din klon af dette kursus) og prøve igen; med `--debug` lykkedes det for os, da
> det almindelige kald ikke gjorde. Dette skyldtes en ustabil loginproces i vores miljø, ikke dokumenteret funktionsmåde.

### Trin 2. Kør optimeringen

Den enkleste form angiver datasættet og evalueringerne direkte. `builtin.task_adherence` bedømmer
om agenten gjorde det, der blev bedt om; `builtin.response_completeness` sammenligner hvert svar med rækkens
kriterier `ground_truth`, og afslører dermed en baseline, der svarer for kortfattet.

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
| `--evaluator` | En indbygget eller brugerdefineret evaluator. Gentag flaget for at tilføje flere. |
| `--eval-model` | Modellen, der **bedømmer** svar. |
| `--optimize-model` | Modellen, der **skriver** kandidater (`gpt-5.1` i dette kursus). Påkrævet. |
| `--goal` | `improve_quality` (standard) eller `reduce_cost`. |
| `--max-candidates` | Hvor mange kandidater der skal genereres. Learn: 2 tager cirka 5 til 10 minutter; standardværdien er 5. |
| `--target-model` | Andre udrulninger, der skal afsøges som serving-model. Brug den sammen med `--goal reduce_cost`. En model, der er identisk med agentens aktuelle model, fjernes. |
| `--no-wait` | Send anmodningen, og returnér operationens ID i stedet for at vente. |

> `azd` 1.40.2 med `azure.ai.agents` 1.3.1 **afviser den ældre agent `eval.yaml`**. Hvis dine
> ældre noter nævner det, skal du oprette en evaluering med `azd ai eval init` (se
> [Opret et evalueringsdatasæt og evalueringer](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> og angive `--eval <name>`, eller bruge `--config` sammen med en optimeringsanmodningsfil.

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

### Trin 5. Anvend vinderen, gennemgå forskellen, og udrul igen

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` skriver kandidaten til `.agent_configs/<candidate-id>/` og `azd deploy` udruller den.
`azd ai agent optimize deploy --candidate <candidate-id>` opretter versionen direkte via
API'et uden at ændre dine filer. Learn anbefaler `apply` derefter `deploy` til alt ud over en hurtig
test, fordi ændringen så kan gennemgås og findes i kildekontrollen.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Trin 6. Sammenlign baseline og optimeret version

Kald agenten med det samme spørgsmål igen, og sammenlign med trin 1.

### Trin 7. Administrer kørsler

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` fungerer kun, mens et job står i kø eller er i gang. `download` henter en fil, som en kandidat
angiver (for eksempel en rapport om trace-analyse); hent stierne fra
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Læs resultaterne

Reel kørsel fra valideringen (8 opgaver, 2 evalueringer, `--max-candidates 2`cirka 16 minutter):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Sådan læser du den:

- Scoren er et sammensat tal fra 0,0 til 1,0. Learn betragter gevinster under 0,03 som støj. Denne gevinst
  (+0.28) er stor, men den er baseret på **8 opgaver**, så betragt den som et signal, ikke et bevis.
- **Omkostning pr. opgave** er vigtig. Vinderen koster omkring 2,7 gange mere pr. opgave end baseline.
- **Gennemgå diffen, før du udruller.** De vindende instruktioner voksede fra én linje til omkring 66
  og citerede navne og svar fra datasættet. Det er **overtilpasning til dit testsæt**.
  Test den anvendte agent igen på opgaver, som optimeringsværktøjet aldrig har set (en holdt-ude-fil eller en evaluering fra Lektion 3
  evaluering) før du udruller den.
- Hvis alle kandidater scorer lavere end baseline, skal du ikke udrulle. Det er et gyldigt resultat.
- Når baseline allerede scorer 1,0, stopper jobbet tidligt ("alle kandidater opnår allerede
  perfekte scorer"). To valideringskørsler viste dette: en baseline, der allerede opfylder bedømmerens krav
  giver ikke optimeringsværktøjet noget at forbedre, så gør datasættet sværere, eller undlad at optimere.

Praktiske resultater fra valideringen:

- `builtin.task_adherence` alene gav en kortfattet baseline 1,0, fordi agenten faktisk fulgte sin
  egen instruktion. Tilføjelse af `builtin.response_completeness` plus en `ground_truth` pr. række er det, der
  afslørede svagheden. Vælg evaluatorer, der måler det, du vil forbedre.
- I de downloadede resultater pr. opgave henviste dommerens begrundelser ikke til opgaveniveauets
  `criteria`, så stol ikke på dem alene; brug `ground_truth` og evaluatorer.
- Kandidaten med kun værktøjer scorede lavere end baseline i én kørsel. Kandidater kan være dårligere.
- `apply` skriver `.agent_configs/<candidate>/`, en `baseline_opt_<job>` sikkerhedskopimappe og angiver
  `OPTIMIZATION_CANDIDATE_ID` under tjenesten `env` i `azure.yaml`, sådan
  `load_config()` vælger kandidaten efter `azd deploy <service-name>`.
- CLI'en omskriver `metadata.yaml` med nøglen `tool_file` (ental).
- `azd ai agent init` skrev dit projekts endepunkt til `azure.yaml`; hold den fil uden for kildekontrol.

---

## Ryd op

Optimeringskørsler efterlader ressourcer i dit projekt. Slet dem, når du er færdig:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Kør den fra azd-projektmappen. `<service-name>` er nøglen under `services:` i `azure.yaml`,
som kan afvige fra den udrullede agents `name:`. azd afviser et agentnavn, der ikke også er et
tjenestenavn. Behold `--force` når agenten er blevet kaldt: uden den kan tjenesten svare med
HTTP 409, fordi sessioner blokerer sletningen.

Agenten er ikke det eneste, der oprettes. Hvert job registrerer også en **evaluering**
(`agent_optimization_eval_...`), ét `opt-inline-...` **datasæt**, og ét `eval-data-<timestamp>`
datasæt for hver evalueringskørsel. I valideringen til denne lektion efterlod tre job 3 evalueringer og
43 datasæt (40 evalueringskørsler). Evalueringskommandoerne kommer fra `azure.ai.evaluations`
udvidelsen, og datasætkommandoerne fra den separate `azure.ai.dataset` udvidelse. Begge er
**beta**, og `microsoft.foundry` pakken indeholder ingen af dem. Installér dem, og slet derefter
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
bruges også til datasæt, som andre `azd ai eval` arbejdsgange efterlader, for eksempel i
[Lektion 13](../lesson-13-agent-cicd/README.md), så åbn et datasæt, og kontrollér dets rækker og oprettelses-
tidspunkt, før du sletter efter præfiks. Der findes ingen `optimize delete` kommando i 1.3.1, så job forbliver i
`optimize list` historikken.

---

## Fejlfinding

| Symptom | Sandsynlig årsag | Løsning |
| --- | --- | --- |
| `optimize` returnerer HTTP 400 | Abonnementet er ikke tilladt til forhåndsvisningen | Bed din Microsoft-kontakt om adgang (Learn). |
| `legacy optimization/eval configuration is not supported` | En ældre agent `eval.yaml` eller en `--config` fil med en topniveau- `agent` nøgle | Brug flag, `--eval`eller en aktuel fil med en optimeringsanmodning. |
| `a dataset is required` / `at least one evaluator is required` | Mangler `--dataset` eller `--evaluator` | Angiv begge. |
| `optimization_model ... required` | Ingen `--optimize-model` | Angiv en udrullet `gpt-5.1` model. |
| Ingen konfiguration fundet ved opstart | `.agent_configs/baseline` er ikke udrullet | Behold mappen ved siden af `main.py` og uden for `.agentignore`. |
| Jobbet sidder fast | Problem med tjenesten | `azd ai agent optimize cancel <operation-id>` og prøv igen. |
| HTTP 429 | Delt modelkvote | Vent, og prøv igen; brug færre rækker og kandidater. |

---

## Kilder

- [Hvad er agentoptimeringsværktøjet?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Gør din agent klar til optimering](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimér agentinstruktioner, færdigheder, værktøjer og modeller](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Opret et evalueringsdatasæt og evaluatorer](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Omkostninger og tokenforbrug for agentoptimeringsværktøjet](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Hurtigstart: Optimér en hostet agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Næste trin

- Tilbage til [Lektion 3: Agent-evalueringer](../lesson-3-agent-evals/README.md) for at bygge stærkere evaluatorer.
- Videre til [Lektion 12: Produktionsovervågning](../lesson-12-production-monitoring/README.md) for at overvåge den optimerede agent i produktion.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->