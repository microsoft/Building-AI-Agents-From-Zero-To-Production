# Leksjon 9: Optimaliser agenten din med Agent Optimizer (forhåndsversjon)

I [Leksjon 3](../lesson-3-agent-evals/README.md) målte du en agent. Nå lar du Microsoft
Foundry **forbedre den for deg**. Den **agentoptimalisatoren** kjører agenten mot et lite testsett,
vurderer svarene, foreslår bedre konfigurasjoner, vurderer også disse og forteller deg hvilken som vant.
Du gjennomgår vinneren, tar den i bruk og distribuerer på nytt.

> **Forhåndsversjon.** Agentoptimalisatoren og `azd ai agent optimize` kommandoen er i **forhåndsversjon**
> (Microsoft Learn sjekket 10. desember 2026). For deg betyr det at kommandoer, flagg og utdata kan
> endres mellom utgivelser, og
> [Supplemental Terms of Use for Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> gjelder, og abonnementet ditt må kanskje være godkjent for dette (Learn oppgir HTTP 400 på
> `optimize` som «abonnementet står ikke på tillatelseslisten»). Lås verktøyversjonene dine og les
> `azd ai agent optimize --help` på nytt før du stoler på et flagg. Hver kjøring **kaller modellene dine og
> agenten din**, så det påløper kostnader.

> **Hva som er validert i dette repositoriet.** Kjørt direkte 10. desember 2026 med `azd` 1.40.2 og
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (direkte flagg, `gpt-5.1` for begge
> modeller, 2 kandidater), `status`, `status --candidate`, `list`, `download`, `apply`, en
> ny distribusjon pluss invoke av vinneren, og oppryddingskommandoene (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Ikke verifisert ved direkte kjøring:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, og `cancel` på en kjørende jobb
> (cancel på en fullført jobb returnerer en feil). Frakoblede tester kontrollerer kommandoene, flaggene og eksempelfilene.

## Læringsmål

Når du er ferdig med denne leksjonen, kan du:

- Forklare hva agentoptimalisatoren endrer (instruksjoner, verktøybeskrivelser, modell) og hva den
  aldri endrer (koden din, verktøylogikk, parametertyper).
- Gjøre en vertet agent **klar for optimalisering** med `load_config()` og en `.agent_configs/baseline/` mappe.
- Skrive et lite evalueringsdatasett med kriterier på oppgavenivå og kjøre løkken: grunnlinje, datasett,
  evaluator, mål, kandidater, status, ta i bruk eller distribuere, laste ned, avbryte og liste opp.
- Lese resultattabellen og avgjøre om en poengøkning er reell.
- Velge mellom **optimalisering**, **å redigere instruksjonene selv** og **å kjøre en evaluering fra leksjon 3**.

---

## Forutsetninger

1. [Leksjon 3](../lesson-3-agent-evals/README.md) (evalueringer) og
   [Leksjon 4](../lesson-4-agentdeployment/README.md) (distribuerte du en vertet agent fra kildekode).
2. Et Microsoft Foundry-prosjekt i en region der
   [vertede agenter er tilgjengelige](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimalisering av vertede agenter er tilgjengelig overalt der vertede agenter er tilgjengelige, unntatt Norway East.
3. Roller: **Foundry User** på prosjektet (for å distribuere, kalle opp og kjøre optimaliseringer). Oppretting av et
   prosjekt eller en modelldistribusjon krever en rolle med mer (Owner, eller Contributor pluss en rolle for rolletildeling).
4. En **`gpt-5.1` distribusjon** i prosjektet. Denne leksjonen bruker den for agenten, *evalueringsmodellen*
   (vurderer svar) og *optimaliseringsmodellen* (skriver kandidater). Bruk `gpt-5.1` for alle tre.
   Sjekk [tidsplanen for modellavvikling](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   før du planlegger rundt en modell.
5. Verktøy: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** og
   **`azure.ai.agents` 1.3.1** utvidelsen (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Kostnader.** Én kjøring med 8 oppgaver, 1 evaluator og 2 kandidater evaluerer agenten på
   (1 grunnlinje + 2 kandidater) x 8 rader, og dommeren vurderer hvert svar. Learns formel for kostnadsanslag
   finnes i [Agent optimizer cost and token usage](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Verken anslaget eller portalens tall er en forbruksgrense. Slett det du oppretter, (se
   [Rydd opp](#clean-up)).

> **Sikkerhet først.** Under en kjøring **kaller optimalisatoren verktøyene til agenten din i virkeligheten**, med
> agentens tillatelser. Ikke optimaliser en agent med verktøy som skriver, sender eller sletter noe i et
> virkelig system. Verktøyene i denne leksjonen leser bare fiktive data i minnet.

---

## 1. Hva optimalisatoren gjør (og ikke gjør)

Du gir optimalisatoren en **grunnlinje** (konfigurasjonen agenten laster inn i dag), et **datasett**
(oppgaver med kontroller), **evaluatorer** (hvordan poeng skal gis) og et **mål**. Deretter kjører den en løkke:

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
| **Instruksjoner** (`instructions.md`) | Python-koden din, rammeverket eller vertstilpasningen |
| **Verktøybeskrivelser** og parameterbeskrivelser (`tools.json`) | Verktøylogikk, parametertyper, standardverdier og obligatoriske felt |
| **Ferdigheter** (en `skills/` mappe, kun vertede agenter; brukes ikke i denne leksjonen) | Dataene, kunnskapskildene eller infrastrukturen din |
| **Modell** (bare hvis du gir den andre distribusjoner å søke i `--target-model`) | Datasettet og evaluatorene |

Agenten din kaller `load_config()` ved oppstart. Når ingen kjøring er aktiv, returnerer den grunnlinjen; under en
kjøring peker tjenesten *den samme koden* mot en kandidat, så du redigerer aldri kode for å prøve ut en.

### Hvilken agenttype?

Oversikten i Learn sier at **prompt-agenter** optimaliseres fra Foundry-portalen (i **Optimize**
-fanen) og **vertede agenter** fra Azure Developer CLI. Denne leksjonen bruker CLI, så målet er
en liten **vertet agent**. Prompt-agenter krever ingen kodeendring, og portalen viser et kostnadsanslag
før du sender inn, noe som er en god grunn til å prøve portalen senere for en prompt-agent
([Hurtigstart: Optimaliser en prompt-agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimaliser, rediger manuelt eller evaluer?

| Situasjon | Bruk |
| --- | --- |
| Du vet ennå ikke om agenten er god | En [evaluering fra leksjon 3](../lesson-3-agent-evals/README.md) først. Optimalisering uten en grunnlinje du stoler på, er bortkastede penger. |
| Én tydelig feil (feil tone, en manglende regel) | Rediger instruksjonene selv. Det går raskere og er gratis. |
| Mange små svakheter på tvers av oppgaver, eller du vil prøve flere omskrivinger og modeller på en rettferdig måte | Optimalisatoren: den tester hver kandidat på det samme datasettet. |
| Svakheten ligger i verktøykode, data eller innhenting | Rett koden eller dataene. Optimalisatoren endrer bare det modellen leser. |
| Agenten får allerede nesten toppscore | Ingenting å hente: Learn regner gevinster under 0,03 som «støy». |

---

## 2. Eksempelet: en bevisst svak onboarding-agent

`onboarding-agent/` er en liten vertet agent for et fiktivt selskap (Contoso). Den har tre
skrivebeskyttede verktøy (finne kolleger, finne en læringssti, hente en sjekkliste). Grunnlinjen er svak med hensikt
slik at optimalisatoren har noe å rette:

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

Fordi grunnlinjeinstruksjonene sier «ti ord eller færre», kan ikke agenten vise en sjekkliste eller
returnere fungerende kode, så fullstendigheten opp mot hver oppgaves `ground_truth` er lav. Det er dette gapet optimalisatoren lukker.

### Datasettet

Et datasett er **JSONL**: én oppgave per linje med en unik `name`, en `query`, og valgfrie kriterier på oppgavenivå
`criteria` (hver av dem er en `name` pluss en spesifikk, testbar `instruction`). Evaluatorene du velger, kjøres på hver
oppgave; kriteriene legger til kontroller per oppgave.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Hold deg til 3–10 oppgaver mens du lærer. Ta med randtilfeller (et ukjent emne, en forespørsel utenfor omfanget
forespørsel), fordi det er der svake instruksjoner svikter.

---

## 3. Praktisk øvelse

Kjør alt fra `lesson-9-agent-optimizer`. Bruk et **nytt, unikt agentnavn**. Foundry-agenter
er unike etter navn i et prosjekt, så hvis du bruker et navn på nytt, opprettes en ny versjon av den agenten.

### Trinn 1. Opprett azd-prosjektet og distribuer grunnlinjen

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

*Observert: grunnlinjen svarer kortfattet, med ti ord eller færre.*

> Hvis `init` sier at du ikke er logget på, eller prøver å klone en mal fra GitHub, kjør den i
> et git-repositorium (klonen din av dette kurset) og prøv på nytt; med `--debug` fungerte det for oss da
> det vanlige kallet ikke gjorde det. Dette var en ustabil pålogging i miljøet vårt, ikke dokumentert funksjonalitet.

### Trinn 2. Kjør optimalisatoren

Den enkleste formen sender datasettet og evaluatorene direkte. `builtin.task_adherence` bedømmer
om agenten gjorde det som ble bedt om; `builtin.response_completeness` sammenligner hvert svar med
radens `ground_truth`, og det avslører en altfor kortfattet grunnlinje.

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
| `--evaluator` | En innebygd eller egendefinert evaluator. Gjenta flagget for å legge til flere. |
| `--eval-model` | Modellen som **vurderer** svar. |
| `--optimize-model` | Modellen som **skriver** kandidater (`gpt-5.1` i dette kurset). Obligatorisk. |
| `--goal` | `improve_quality` (standard) eller `reduce_cost`. |
| `--max-candidates` | Hvor mange kandidater som skal genereres. Learn: 2 tar omtrent 5 til 10 minutter; standardverdien er 5. |
| `--target-model` | Andre distribusjoner å søke i som serveringsmodell. Bruk dette sammen med `--goal reduce_cost`. En modell som er lik agentens gjeldende modell, fjernes. |
| `--no-wait` | Send inn og returner operasjons-ID-en i stedet for å vente. |

> `azd` 1.40.2 med `azure.ai.agents` 1.3.1 **avviser den eldre agenten `eval.yaml`**. Hvis de
> eldre notatene dine nevner den, oppretter du en evaluering med `azd ai eval init` (se
> [Opprett et evalueringsdatasett og evaluatorer](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> og sender `--eval <name>`, eller bruker `--config` med en optimaliseringsforespørselsfil.

### Trinn 3. Følg med på kjøringen

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

En kjøring tar omtrent 8 til 16 minutter for 2 kandidater på 8 oppgaver. En kandidat kan vise `-`
hvis søket stopper opp før valideringen er fullført; kjøringen lykkes likevel.

### Trinn 4. Gjennomgå en kandidat

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Trinn 5. Ta i bruk vinneren, gjennomgå diffen og distribuer på nytt

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` skriver kandidaten til `.agent_configs/<candidate-id>/` og `azd deploy` distribuerer den.
`azd ai agent optimize deploy --candidate <candidate-id>` oppretter versjonen direkte via
API-et uten å berøre filene dine. Learn anbefaler `apply` deretter `deploy` for alt utover en rask
test, fordi endringen da kan gjennomgås og ligger i kildekontroll.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Trinn 6. Sammenlign grunnlinjen og den optimaliserte versjonen

Kall opp det samme spørsmålet igjen og sammenlign med trinn 1.

### Trinn 7. Administrer kjøringer

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` fungerer bare mens en jobb står i kø eller pågår. `download` henter en fil en kandidat
oppgir (for eksempel en rapport om sporingsanalyse); hent banene fra
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Les resultatene

Faktisk kjøring fra valideringen (8 oppgaver, 2 evaluatorer, `--max-candidates 2`, omtrent 16 minutter):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Slik leser du den:

- Poengsummen er en sammensatt verdi fra 0,0 til 1,0. Learn regner gevinster under 0,03 som støy. Denne gevinsten
  (+0.28) er stor, men gjelder **8 oppgaver**, så betrakt den som et signal, ikke et bevis.
- **Kostnad per oppgave** er viktig. Vinneren koster omtrent 2,7 ganger mer per oppgave enn grunnlinjen.
- **Se gjennom diffen før du distribuerer.** Instruksjonene til vinneren økte fra én linje til omtrent 66
  og siterte navn og svar hentet fra datasettet. Dette er **overtilpasning til testsettet ditt**.
  Test den anvendte agenten på nytt med oppgaver optimalisereren aldri har sett (en holdt tilbake fil, eller en evaluering i leksjon 3
  evaluering) før du tar den i bruk.
- Hvis alle kandidatene får lavere poengsum enn grunnlinjen, skal du ikke distribuere. Det er et gyldig resultat.
- Når grunnlinjen allerede får 1,0 poeng, stopper jobben tidlig («alle kandidatene oppnår allerede
  perfekte poengsummer»). To valideringskjøringer viste dette: en grunnlinje som allerede tilfredsstiller evaluatoren
  gir optimalisereren ingenting å forbedre, så gjør datasettet vanskeligere eller hopp over optimaliseringen.

Praktiske funn fra valideringen:

- `builtin.task_adherence` alene ga en kortfattet grunnlinje 1,0 poeng, fordi agenten faktisk fulgte sin
  egen instruksjon. Ved å legge til `builtin.response_completeness` pluss én `ground_truth` per rad er det som
  avdekket svakheten. Velg evaluatorer som måler det du ønsker å forbedre.
- I de nedlastede resultatene per oppgave viste ikke evaluatorens begrunnelser til oppgavenivåets
  `criteria`, så ikke stol bare på dem; bruk `ground_truth` og evaluatorer.
- Den kandidatvarianten som bare brukte verktøy, fikk lavere poengsum enn grunnlinjen i én kjøring. Kandidater kan være dårligere.
- `apply` skriver `.agent_configs/<candidate>/`, en `baseline_opt_<job>` sikkerhetskopimappe og setter
  `OPTIMIZATION_CANDIDATE_ID` under tjenesten `env` i `azure.yaml`, slik
  `load_config()` velger kandidaten etter `azd deploy <service-name>`.
- CLI-en skriver om `metadata.yaml` ved hjelp av nøkkelen `tool_file` (entall).
- `azd ai agent init` skrev prosjektendepunktet ditt inn i `azure.yaml`; ikke legg den filen inn i kildekontrollen.

---

<a id="clean-up"></a>

## Rydd opp

Optimaliseringskjøringer etterlater ressurser i prosjektet. Slett dem når du er ferdig:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Kjør den fra azd-prosjektmappen. `<service-name>` er nøkkelen under `services:` i `azure.yaml`,
som kan være forskjellig fra den distribuerte agentens `name:`. azd avviser et agentnavn som ikke også er et
tjenestenavn. Behold `--force` etter at agenten er kalt opp: uten den kan tjenesten svare med
HTTP 409 fordi økter hindrer sletting.

Agenten er ikke det eneste som opprettes. Hver jobb registrerer også én **evaluering**
(`agent_optimization_eval_...`), ett `opt-inline-...` **datasett**, og ett `eval-data-<timestamp>`
datasett for hver evalueringskjøring. I valideringen for denne leksjonen etterlot tre jobber 3 evalueringer og
43 datasett (40 evalueringskjøringer). Evalueringskommandoene kommer fra `azure.ai.evaluations`
utvidelsen, og datasettkommandoene fra den separate `azure.ai.dataset` utvidelsen. Begge er
**betaversjoner**, og `microsoft.foundry` pakken inneholder ingen av dem. Installer dem, og slett deretter
restene fra azd-prosjektmappen:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Når du sletter en evaluering, fjernes kjøringene, men ikke datasettene. Slett derfor begge deler. Prefikset `eval-data-`
brukes også for datasett som andre `azd ai eval` arbeidsflyter etterlater, for eksempel i
[leksjon 13](../lesson-13-agent-cicd/README.md), så åpne et datasett og kontroller radene og opprettelsestidspunktet
før du sletter etter prefiks. Det finnes ingen `optimize delete` kommando i 1.3.1, så jobbene blir værende i
`optimize list` historikken.

---

## Feilsøking

| Symptom | Sannsynlig årsak | Løsning |
| --- | --- | --- |
| `optimize` returnerer HTTP 400 | Abonnementet har ikke tilgang til forhåndsversjonen | Be Microsoft-kontakten din om tilgang (Learn). |
| `legacy optimization/eval configuration is not supported` | En eldre agent `eval.yaml` eller en `--config` fil med en toppnivå- `agent` nøkkel | Bruk flagg, `--eval`, eller en gjeldende forespørselsfil for optimalisering. |
| `a dataset is required` / `at least one evaluator is required` | Mangler `--dataset` eller `--evaluator` | Oppgi begge. |
| `optimization_model ... required` | Ingen `--optimize-model` | Oppgi en distribuert `gpt-5.1` modell. |
| Ingen konfigurasjon funnet ved oppstart | `.agent_configs/baseline` er ikke distribuert | Behold mappen ved siden av `main.py` og utenfor `.agentignore`. |
| Jobb sitter fast | Tjenesteproblem | `azd ai agent optimize cancel <operation-id>` og prøv igjen. |
| HTTP 429 | Delt modellkvote | Vent og prøv igjen; bruk færre rader og kandidater. |

---

## Kilder

- [Hva er agentoptimalisereren?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Gjør agenten klar for optimalisering](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimaliser agentinstruksjoner, ferdigheter, verktøy og modeller](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Opprett et evalueringsdatasett og evaluatorer](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Kostnader og tokenbruk for agentoptimalisereren](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Hurtigstart: Optimaliser en driftet agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Neste steg

- Tilbake til [Leksjon 3: agentevalueringer](../lesson-3-agent-evals/README.md) for å bygge bedre evaluatorer.
- Videre til [Leksjon 12: produksjonsovervåking](../lesson-12-production-monitoring/README.md) for å følge med på den optimaliserte agenten i produksjon.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->