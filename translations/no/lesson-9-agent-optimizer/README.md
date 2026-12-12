# Leksjon 9: Optimaliser agenten din med Agent Optimizer (forhåndsvisning)

I [Leksjon 3](../lesson-3-agent-evals/README.md) målte du en agent. Nå lar du Microsoft
Foundry **forbedre den for deg**. Den **agentoptimaliseringen** kjører agenten din mot et lite testsett,
gir svarene poeng, foreslår bedre konfigurasjoner, gir også dem poeng og forteller deg hvilken som vant.
Du vurderer vinneren, bruker den og distribuerer på nytt.

> **Forhåndsvisning.** Agentoptimaliseringen og `azd ai agent optimize` -kommandoen er i **forhåndsvisning**
> (Microsoft Learn kontrollert 10. desember 2026). For deg betyr det at kommandoer, flagg og utdata kan
> endres mellom utgivelser,
> [tilleggsvilkårene for bruk av forhåndsversjoner av Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> gjelder, og at abonnementet ditt kanskje må godkjennes for dette (Learn oppgir HTTP 400 for
> `optimize` som «abonnementet er ikke på tillatelseslisten»). Lås verktøyversjonene dine, og les
> `azd ai agent optimize --help` på nytt før du stoler på et flagg. Hver kjøring **kaller modellene dine og
> agenten din**, og påfører deg dermed kostnader.

> **Dette er validert i dette repositoriet.** Kjørt live 10. desember 2026 med `azd` 1.40.2 og
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (direkte flagg, `gpt-5.1` for begge
> modeller, 2 kandidater), `status`, `status --candidate`, `list`, `download`, `apply`, en
> ny distribusjon og invoke av vinneren, samt oppryddingskommandoene (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Ikke verifisert live:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, og `cancel` på en kjørende jobb
> (returnerer cancel på en fullført jobb en feil). Frakoblede tester kontrollerer kommandoene, flaggene og eksempelfilene.

## Læringsmål

Når du har fullført denne leksjonen, kan du:

- Forklare hva agentoptimaliseringen endrer (instruksjoner, verktøybeskrivelser, modell) og hva den
  aldri endrer (koden din, verktøylogikken, parametertypene).
- Klargjøre en vertet agent for **optimalisering** med `load_config()` og en `.agent_configs/baseline/` mappe.
- Skrive et lite evalueringsdatasett med kriterier på oppgavenivå og kjøre løkken: baseline, datasett,
  evaluering, mål, kandidater, status, bruk eller distribuer, last ned, avbryt og vis liste.
- Lese resultattabellen og avgjøre om en poengøkning er reell.
- Velge mellom **optimalisering**, **å redigere instruksjonene selv** og **å kjøre en evaluering fra leksjon 3**.

---

## Forutsetninger

1. [Leksjon 3](../lesson-3-agent-evals/README.md) (evalueringer) og
   [Leksjon 4](../lesson-4-agentdeployment/README.md) (du distribuerte en vertet agent fra kildekode).
2. Et Microsoft Foundry-prosjekt i en region der
   [vertede agenter er tilgjengelige](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimalisering av vertede agenter er tilgjengelig overalt der vertede agenter er tilgjengelige, unntatt Norway East.
3. Roller: **Foundry User** for prosjektet (for å distribuere, kalle opp og kjøre optimaliseringer). Opprettelse av et
   prosjekt eller en modelldistribusjon krever en ekstra (Owner, eller Contributor pluss en rolle for rolletildeling).
4. En **`gpt-5.1` distribusjon** i prosjektet. Denne leksjonen bruker den for agenten, *evalueringsmodellen*
   (gir svarene poeng) og *optimaliseringsmodellen* (skriver kandidater). Bruk `gpt-5.1` for alle tre.
   Sjekk [tidsplanen for avvikling av modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   før du planlegger å bruke en modell.
5. Verktøy: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** og
   **`azure.ai.agents` 1.3.1** utvidelsen (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Kostnader.** Én kjøring med 8 oppgaver, 1 evaluator og 2 kandidater evaluerer agenten på
   (1 baseline + 2 kandidater) x 8 rader, og dommeren gir hvert svar poeng. Learn sin estimeringsformel
   finnes i [Agent optimizer-kostnader og tokenbruk](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Verken estimatet eller tallet i portalen er en utgiftsgrense. Slett det du oppretter; (se
   [Rydd opp](#clean-up)).

> **Sikkerheten først.** Under en kjøring **kaller optimaliseringen agentens verktøy i virkeligheten**, med
> agentens tillatelser. Optimaliser aldri en agent med verktøy som skriver, sender eller sletter noe i et
> virkelig system. Verktøyene i denne leksjonen leser bare fiktive data i minnet.

---

## 1. Hva optimaliseringen gjør (og ikke gjør)

Du gir optimaliseringen en **baseline** (konfigurasjonen agenten laster inn i dag), et **datasett**
(oppgaver med kontroller), **evalueringer** (hvordan poeng skal gis) og et **mål**. Deretter gjentar den følgende løkke:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Den endrer | Den endrer ikke |
| --- | --- |
| **Instruksjoner** (`instructions.md`) | Python-koden, rammeverket eller vertsadapteren din |
| **Verktøybeskrivelser** og parameterbeskrivelser (`tools.json`) | Verktøylogikk, parametertyper, standardverdier og obligatoriske felt |
| **Ferdigheter** (en `skills/` mappe, bare vertede agenter; brukes ikke i denne leksjonen) | Dataene, kunnskapskildene eller infrastrukturen din |
| **Modell** (bare hvis du gir den andre distribusjoner den kan søke i `--target-model`) | Datasettet og evaluatorene |

Agenten din kaller `load_config()` ved oppstart. Når ingen kjøring er aktiv, returnerer den baseline; under en
kjøring peker tjenesten *den samme koden* mot en kandidat, slik at du aldri trenger å redigere kode for å prøve en.

### Hvilken agenttype?

Oversikten i Learn sier at **promptagenter** optimaliseres fra Foundry-portalen (via **Optimize-**
fanen) og **vertede agenter** via Azure Developer CLI. Denne leksjonen bruker CLI, så målet er
en liten **vertet agent**. Promptagenter krever ingen kodeendring, og portalen viser et kostnadsestimat
før du sender inn, noe som er en god grunn til å prøve portalen for en promptagent senere
([Hurtigstart: Optimaliser en promptagent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimalisere, redigere manuelt eller evaluere?

| Situasjon | Bruk |
| --- | --- |
| Du vet ennå ikke om agenten er god | En [evaluering fra leksjon 3](../lesson-3-agent-evals/README.md) først. Optimalisering uten en baseline du stoler på, er bortkastede penger. |
| Én tydelig feil (feil tone, en manglende regel) | Rediger instruksjonene selv. Det går raskere og er gratis. |
| Mange små svakheter på tvers av oppgaver, eller du vil prøve flere omskrivinger og modeller på en rettferdig måte | Optimaliseringen: Den tester hver kandidat på det samme datasettet. |
| Svakheten ligger i verktøykoden, dataene eller gjenfinningen | Rett opp koden eller dataene. Optimaliseringen endrer bare det modellen leser. |
| Agenten får allerede nesten toppscore | Ingenting å vinne: Learn omtaler gevinster under 0.03 som «støy». |

---

## 2. Eksempelet: en bevisst svak onboarding-agent

`onboarding-agent/` er en liten vertet agent for et fiktivt selskap (Contoso). Den har tre
skrivebeskyttede verktøy (finn kolleger, finn en læringssti, hent en sjekkliste). Baseline-instruksjonene er svake med vilje
slik at optimaliseringen har noe å rette opp:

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

`main.py` er hele integrasjonen:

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

Fordi baseline-instruksjonene sier «ti ord eller færre», kan ikke agenten vise en sjekkliste eller
returnere fungerende kode, så fullstendigheten målt mot hver oppgaves `ground_truth` er lav. Det er dette gapet optimaliseringen lukker.

### Datasettet

Et datasett er **JSONL**: én oppgave per linje med en unik `name`, en `query`, og valgfrie kriterier på oppgavenivå
`criteria` (som hver er en `name` pluss et konkret, testbart `instruction`). Evaluatorene du velger, kjøres for hver
oppgave; kriteriene legger til kontroller per oppgave.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Begrens deg til 3–10 oppgaver mens du lærer. Ta med grensetilfeller (et ukjent emne, en forespørsel utenfor
omfanget), fordi det er der svake instruksjoner svikter.

---

## 3. Praktisk øvelse

Kjør alt fra `lesson-9-agent-optimizer`. Bruk et **nytt og unikt agentnavn**. Foundry-agenter
har unike navn i hvert prosjekt, så gjenbruk av et navn oppretter en ny versjon av den agenten.

### Trinn 1. Opprett azd-prosjektet og distribuer baseline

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

*Observert: Baseline-agenten svarer kortfattet, med ti ord eller færre.*

> Hvis `init` sier at du ikke er logget på, eller prøver å klone en mal fra GitHub, kjør den i
> et git-repositorium (klonen din av dette kurset) og prøv på nytt; med `--debug` fungerte det for oss da
> det vanlige kallet ikke fungerte. Dette var en ustabil pålogging i miljøet vårt, ikke en dokumentert virkemåte.

### Trinn 2. Kjør optimaliseringen

Den enkleste formen sender datasettet og evaluatorene direkte. `builtin.task_adherence` vurderer
om agenten gjorde det den ble bedt om; `builtin.response_completeness` sammenligner hvert svar med
radens `ground_truth`, og avdekker dermed en altfor kortfattet baseline.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Flagg | Betydning |
| --- | --- |
| `--dataset` | En lokal JSONL-fil eller et registrert datasett som `name:version`. |
| `--evaluator` | En innebygd evaluator eller en egendefinert evaluator. Gjenta flagget for å legge til flere. |
| `--eval-model` | Modellen som **gir** svarene poeng. |
| `--optimize-model` | Modellen som **skriver** kandidater (`gpt-5.1` i dette kurset). Obligatorisk. |
| `--goal` | `improve_quality` (standard) eller `reduce_cost`. |
| `--max-candidates` | Hvor mange kandidater som skal genereres. Ifølge Learn tar 2 omtrent 5–10 minutter; standardverdien er 5. |
| `--target-model` | Andre distribusjoner som skal søkes gjennom som betjeningsmodell. Bruk dette sammen med `--goal reduce_cost`. En modell som er identisk med agentens nåværende modell, fjernes. |
| `--no-wait` | Send inn og returner operasjons-ID-en i stedet for å vente. |

> `azd` 1.40.2 med `azure.ai.agents` 1.3.1 **avviser den eldre agenten `eval.yaml`**. Hvis de
> eldre notatene dine nevner den, oppretter du en evaluering med `azd ai eval init` (se
> [Opprett et evalueringsdatasett og evaluatorer](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> og sender inn `--eval <name>`, eller bruker `--config` sammen med en forespørselsfil for optimalisering.

### Trinn 3. Følg med på kjøringen

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

En kjøring med 2 kandidater på 8 oppgaver tar omtrent 8–16 minutter. En kandidat kan vise `-`
hvis søket stopper opp før valideringen er fullført; kjøringen lykkes likevel.

### Trinn 4. Gå gjennom en kandidat

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Trinn 5. Bruk vinneren, gå gjennom diffen og distribuer på nytt

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` skriver kandidaten til `.agent_configs/<candidate-id>/` og `azd deploy` sender den ut.
`azd ai agent optimize deploy --candidate <candidate-id>` oppretter versjonen direkte via
API-et uten å berøre filene dine. Learn anbefaler `apply` deretter `deploy` for alt som er mer enn en rask
test, fordi endringen da kan gjennomgås og lagres i kildekontrollen.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Trinn 6. Sammenlign baseline og optimalisert agent

Kall opp den samme forespørselen på nytt, og sammenlign med trinn 1.

### Trinn 7. Administrer kjøringer

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` fungerer bare mens en jobb står i kø eller er i gang. `download` henter en fil som en kandidat
oppgir (for eksempel en rapport om sporingsanalyse); hent banene fra
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Les resultatene

Virkelig kjøring fra valideringen (8 oppgaver, 2 evaluatorer, `--max-candidates 2`, omtrent 16 minutter):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Slik leser du resultatene:

- Poengsummen er en sammensatt verdi fra 0,0 til 1,0. Learn regner gevinster under 0,03 som støy. Denne gevinsten
  (+0.28) er stor, men gjelder **8 oppgaver**, så betrakt den som et signal, ikke et bevis.
- **Kostnad per oppgave** er viktig. Vinneren koster omtrent 2,7 ganger mer per oppgave enn grunnlinjen.
- **Se gjennom diffen før du distribuerer.** Vinnerinstruksjonene vokste fra én linje til omtrent 66
  og siterte navn og svar hentet fra datasettet. Det er **overtilpasning til testsettet ditt**.
  Test den anvendte agenten på nytt med oppgaver som optimalisatoren aldri så (en holdt tilbake fil eller en evaluering i leksjon 3
  evaluering) før du lanserer den.
- Hvis alle kandidatene får lavere poengsum enn grunnlinjen, må du ikke distribuere. Det er et gyldig resultat.
- Når grunnlinjen allerede får 1,0, stopper jobben tidlig («alle kandidatene oppnår allerede
  perfekte poengsummer»). To valideringskjøringer viste dette: en grunnlinje som allerede oppfyller kravene fra dommeren
  gir ikke optimalisatoren noe å forbedre, så gjør datasettet vanskeligere eller hopp over optimaliseringen.

Praktiske funn fra valideringen:

- `builtin.task_adherence` alene ga en knapp grunnlinje 1,0, fordi agenten faktisk fulgte sin egen
  instruksjon. Ved å legge til `builtin.response_completeness` pluss en `ground_truth` per rad ble svakheten
  avslørt. Velg evaluatorer som måler det du ønsker å forbedre.
- I de nedlastede resultatene per oppgave viste dommerens begrunnelser ikke til oppgavenivåets
  `criteria`, så ikke stol på dem alene; bruk `ground_truth` og evaluatorer.
- Verktøy-kandidaten fikk lavere poengsum enn grunnlinjen i én kjøring. Kandidater kan være dårligere.
- `apply` skriver `.agent_configs/<candidate>/`, en `baseline_opt_<job>` sikkerhetskopimappe og angir
  `OPTIMIZATION_CANDIDATE_ID` under tjenesten `env` i `azure.yaml`, som er slik
  `load_config()` velger kandidaten etter `azd deploy <service-name>`.
- CLI-en skriver om `metadata.yaml` med nøkkelen `tool_file` (singular).
- `azd ai agent init` skrev prosjektendepunktet ditt inn i `azure.yaml`; ikke legg den filen inn i kildekontroll.

---

## Rydd opp

Optimaliseringskjøringer etterlater ressurser i prosjektet ditt. Slett dem når du er ferdig:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Kjør den fra azd-prosjektmappen. `<service-name>` er nøkkelen under `services:` i `azure.yaml`,
som kan være forskjellig fra den distribuerte agentens `name:`. azd avviser et agentnavn som ikke også er et
tjenestenavn. Behold `--force` når agenten er blitt kalt opp: uten den kan tjenesten svare med
HTTP 409 fordi økter hindrer sletting.

Agenten er ikke det eneste som opprettes. Hver jobb registrerer også en **evaluering**
(`agent_optimization_eval_...`), én `opt-inline-...` **datasett**, og ett `eval-data-<timestamp>`
datasett for hver evalueringskjøring. I valideringen i denne leksjonen etterlot tre jobber 3 evalueringer og
43 datasett (40 evalueringskjøringer)Evalueringskommandoene kommer fra `azure.ai.evaluations`
utvidelsen, og datasettkommandoene fra den separate `azure.ai.dataset` utvidelsen. Begge er
**betaversjoner**, og `microsoft.foundry` pakken inkluderer ingen av dem. Installer dem, og slett deretter
restene fra azd-prosjektmappen:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Når du sletter en evaluering, fjernes kjøringene, men ikke datasettene, så slett begge deler. Prefikset `eval-data-`
brukes også for datasett som andre `azd ai eval` arbeidsflyter etterlater, for eksempel i
[Leksjon 13](../lesson-13-agent-cicd/README.md), så åpne et datasett og sjekk radene og opprettelsestidspunktet
før du sletter etter prefiks. Det finnes ingen `optimize delete` kommando i 1.3.1, så jobbene blir liggende i
`optimize list` historikken.

---

## Feilsøking

| Symptom | Sannsynlig årsak | Løsning |
| --- | --- | --- |
| `optimize` returnerer HTTP 400 | Abonnementet har ikke tilgang til forhåndsversjonen | Be Microsoft-kontakten din om tilgang (Learn). |
| `legacy optimization/eval configuration is not supported` | En eldre agent `eval.yaml` eller en `--config` fil med en nøkkel på toppnivå `agent` nøkkel | Bruk flagg, `--eval`eller en oppdatert fil med optimaliseringsforespørsel. |
| `a dataset is required` / `at least one evaluator is required` | Mangler `--dataset` eller `--evaluator` | Oppgi begge. |
| `optimization_model ... required` | Ingen `--optimize-model` | Oppgi en distribuert `gpt-5.1` modell. |
| Ingen konfigurasjon funnet ved oppstart | `.agent_configs/baseline` er ikke distribuert | Behold mappen ved siden av `main.py` og utenfor `.agentignore`. |
| Jobben står fast | Tjenesteproblem | `azd ai agent optimize cancel <operation-id>` og prøv på nytt. |
| HTTP 429 | Delt modellkvote | Vent og prøv på nytt; bruk færre rader og kandidater. |

---

## Kilder

- [Hva er agentoptimalisatoren?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Gjør agenten klar for optimalisering](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimaliser agentinstruksjoner, ferdigheter, verktøy og modeller](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Opprett et evalueringsdatasett og evaluatorer](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Kostnader og tokenbruk for agentoptimalisatoren](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Hurtigstart: Optimaliser en agent som driftes eksternt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Neste trinn

- Tilbake til [Leksjon 3: Agent-evalueringer](../lesson-3-agent-evals/README.md) for å lage bedre evaluatorer.
- Videre til [Leksjon 12: Produksjonsovervåking](../lesson-12-production-monitoring/README.md) for å overvåke den optimaliserte agenten i produksjon.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->