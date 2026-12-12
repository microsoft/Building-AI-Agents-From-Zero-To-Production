# Lektion 9: Optimera din agent med Agent Optimizer (förhandsversion)

I [Lektion 3](../lesson-3-agent-evals/README.md) mätte du en agent. Nu låter du Microsoft
Foundry **förbättra den åt dig**. Den **agentoptimeraren** kör din agent mot en liten testuppsättning,
poängsätter svaren, föreslår bättre konfigurationer, poängsätter även dem och talar om vilken som vann.
Du granskar vinnaren, tillämpar den och distribuerar på nytt.

> **Förhandsversion.** Agentoptimeraren och kommandot `azd ai agent optimize` finns i **förhandsversion**
> (Microsoft Learn kontrollerades den 10 december 2026). Det innebär att kommandon, flaggor och utdata kan
> ändras mellan versioner. Tilläggsvillkoren för användning
> [Tilläggsvillkoren för användning av Microsoft Azure-förhandsversioner](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> gäller, och din prenumeration kan behöva godkännas för tjänsten (Learn anger HTTP 400 för
> `optimize` som "prenumerationen finns inte på tillåtelselistan"). Lås dina verktygsversioner och läs om
> `azd ai agent optimize --help` innan du förlitar dig på en flagga. Varje körning **anropar dina modeller och din
> agent**, och medför därför kostnader.

> **Vad som har verifierats i den här lagringsplatsen.** Kördes live den 10 december 2026 med `azd` 1.40.2 och
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (direkta flaggor, `gpt-5.1` för båda
> modellerna, 2 kandidater), `status`, `status --candidate`, `list`, `download`, `apply`, en
> ny distribution följd av anrop av vinnaren samt rensningskommandona (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Inte verifierat live:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, och `cancel` för ett pågående jobb
> (avbrytning av ett avslutat jobb returnerar ett fel). Offline-tester kontrollerar kommandona, flaggorna och exempelfilerna.

## Lärandemål

När lektionen är slut kan du:

- Förklara vad agentoptimeraren ändrar (instruktioner, verktygsbeskrivningar, modell) och vad den
  aldrig ändrar (din kod, verktygslogik, parametertyper).
- Göra en agent som körs på en värd **redo för optimering** med `load_config()` och en `.agent_configs/baseline/` mapp.
- Skriva en liten utvärderingsdatauppsättning med kriterier på uppgiftsnivå och köra loopen: baslinje, datauppsättning,
  utvärderare, mål, kandidater, status, tillämpa eller distribuera, ladda ned, avbryta och lista.
- Läsa resultattabellen och avgöra om en poängökning är verklig.
- Välja mellan att **optimera**, **redigera instruktionerna själv** och **köra en utvärdering från lektion 3**.

---

## Förkunskaper

1. [Lektion 3](../lesson-3-agent-evals/README.md) (utvärderingar) och
   [Lektion 4](../lesson-4-agentdeployment/README.md) (distribuerade du en agent som körs på en värd från källkod).
2. Ett Microsoft Foundry-projekt i en region där
   [agenter som körs på en värd är tillgängliga](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimering av agenter som körs på en värd är tillgänglig överallt där sådana agenter finns, utom i regionen Norway East.
3. Roller: **Foundry User** för projektet (för att distribuera, anropa och köra optimeringar). Att skapa ett
   projekt eller en modelldistribution kräver ytterligare behörigheter (Owner, eller Contributor plus en roll för rolltilldelning).
4. En **`gpt-5.1` distribution** i projektet. I den här lektionen används den för agenten, *utvärderingsmodellen*
   (poängsätter svar) och *optimeringsmodellen* (skriver kandidater). Använd `gpt-5.1` för alla tre.
   Kontrollera [schemat för modellpensionering](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   innan du planerar med utgångspunkt i en modell.
5. Verktyg: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** och tillägget
   **`azure.ai.agents` 1.3.1** tillägget (`azd extension install azure.ai.agents`), Python 3.12 eller senare.
6. **Kostnad.** En körning med 8 uppgifter, 1 utvärderare och 2 kandidater utvärderar agenten på
   (1 baslinje + 2 kandidater) x 8 rader, och bedömaren poängsätter varje svar. Learn beskriver beräkningsformeln
   i [Kostnad och tokenanvändning för agentoptimeraren](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Uppskattningen och portalens siffra är inte en utgiftsgräns. Ta bort det du skapar (se
   [Rensa upp](#clean-up)).

> **Säkerheten först.** Under en körning **anropar optimeraren agentens verktyg på riktigt**, med
> agentens behörigheter. Optimera aldrig en agent vars verktyg skriver, skickar eller tar bort något i ett
> verkligt system. Verktygen i den här lektionen läser endast fiktiva data som lagras i minnet.

---

## 1. Vad optimeraren gör (och inte gör)

Du ger optimeraren en **baslinje** (konfigurationen som agenten läser in i dag), en **datauppsättning**
(uppgifter med kontroller), **utvärderare** (hur poängsättningen ska gå till) och ett **mål**. Sedan upprepar den följande steg:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Den ändrar | Den ändrar inte |
| --- | --- |
| **Instruktioner** (`instructions.md`) | din Python-kod, ditt ramverk eller din värdadapter |
| **Verktygsbeskrivningar** och parameterbeskrivningar (`tools.json`) | Verktygslogik, parametertyper, standardvärden och obligatoriska fält |
| **Färdigheter** (en `skills/` mapp, endast för agenter som körs på en värd; används inte i den här lektionen) | Dina data, kunskapskällor eller din infrastruktur |
| **Modell** (endast om du anger andra distributioner att söka bland `--target-model`) | Datauppsättningen och utvärderarna |

Agenten anropar `load_config()` vid start. När ingen körning är aktiv returneras baslinjen; under en
körning riktar tjänsten *samma kod* mot en kandidat, så du behöver aldrig redigera koden för att prova en.

### Vilken agenttyp?

Översikten i Learn anger att **promptagenter** optimeras från Foundry-portalen (på fliken **Optimera**
på fliken) och **agenter som körs på en värd** med Azure Developer CLI. I den här lektionen används CLI, så målet är
en liten **agent som körs på en värd**. Promptagenter kräver ingen kodändring, och portalen visar en kostnadsuppskattning
innan du skickar in begäran. Det är ett bra skäl att senare prova portalen för en promptagent
([Snabbstart: Optimera en promptagent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimera, redigera för hand eller utvärdera?

| Situation | Använd |
| --- | --- |
| Du vet ännu inte om agenten är bra | En [utvärdering från lektion 3](../lesson-3-agent-evals/README.md) som första steg. Att optimera utan en baslinje du litar på är slöseri med pengar. |
| Ett tydligt fel (fel ton, en regel saknas) | Redigera instruktionerna själv. Det går snabbare och kostar inget. |
| Många mindre svagheter i olika uppgifter, eller så vill du prova flera omskrivningar och modeller på ett rättvist sätt | Optimeraren: den testar varje kandidat på samma datauppsättning. |
| Svagheten ligger i verktygskoden, data eller hämtningen | Åtgärda koden eller data. Optimeraren ändrar bara det som modellen läser. |
| Agenten får redan nästan högsta poäng | Inget att vinna: enligt Learn är förbättringar under 0,03 "brus". |

---

## 2. Exemplet: en medvetet svag introduktionsagent

`onboarding-agent/` är en liten agent som körs på en värd för ett fiktivt företag (Contoso). Den har tre
skrivskyddade verktyg (hitta kollegor, hitta en utbildningsväg, hämta en checklista). Baslinjen är svag när det gäller
syftet är alltså att ge optimeraren något att förbättra:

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

`main.py` är hela integreringen:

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

Eftersom instruktionerna i baslinjen säger "högst tio ord" kan agenten inte lista en checklista eller
returnera fungerande kod, så fullständigheten i förhållande till varje uppgifts `ground_truth` kriterier är låg. Det är den luckan optimeraren fyller.

### Datauppsättningen

En datauppsättning är **JSONL**: en uppgift per rad med ett unikt `name`, en `query`och valfria kriterier på uppgiftsnivå
`criteria` (som var och en är ett `name` samt ett specifikt, testbart `instruction`). De utvärderare du väljer körs för varje
uppgift; kriterierna lägger till kontroller för varje uppgift.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Begränsa dig till 3–10 uppgifter medan du lär dig. Ta med specialfall (ett okänt ämne, en begäran utanför omfattningen
en begäran), eftersom det är där svaga instruktioner brister.

---

## 3. Praktiskt arbete

Kör allt från `lesson-9-agent-optimizer`. Använd ett **nytt, unikt agentnamn**. Foundry-agenter
är unika per namn inom ett projekt, så om du återanvänder ett namn skapas en ny version av agenten.

### Steg 1. Skapa azd-projektet och distribuera baslinjen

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

*Observerat: baslinjen svarar kortfattat, med högst tio ord.*

> Om `init` säger att du inte är inloggad eller försöker klona en mall från GitHub kör du det i
> en Git-lagringsplats (din klon av den här kursen) och försöker igen; med `--debug` lyckades det för oss när
> det vanliga anropet inte gjorde det. Det här var ett instabilt inloggningsproblem i vår miljö, inte ett dokumenterat beteende.

### Steg 2. Kör optimeraren

Den enklaste formen skickar datauppsättningen och utvärderarna direkt. `builtin.task_adherence` bedömer
om agenten gjorde det som efterfrågades; `builtin.response_completeness` jämför varje svar med
kriterierna på `ground_truth`raden, vilket avslöjar en alltför kortfattad baslinje.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Flagga | Betydelse |
| --- | --- |
| `--dataset` | En lokal JSONL-fil eller en registrerad datauppsättning som `name:version`. |
| `--evaluator` | En inbyggd eller anpassad utvärderare. Upprepa flaggan för att lägga till fler. |
| `--eval-model` | Modellen som **poängsätter** svar. |
| `--optimize-model` | Modellen som **skriver** kandidater (`gpt-5.1` i den här kursen). Krävs. |
| `--goal` | `improve_quality` (standardvärde) eller `reduce_cost`. |
| `--max-candidates` | Hur många kandidater som ska genereras. Learn: 2 tar ungefär 5–10 minuter; standardvärdet är 5. |
| `--target-model` | Andra distributioner att söka bland som serveringsmodell. Använd tillsammans med `--goal reduce_cost`. En modell som är samma som agentens nuvarande modell tas bort. |
| `--no-wait` | Skicka in och returnera åtgärds-ID:t i stället för att vänta. |

> `azd` 1.40.2 med `azure.ai.agents` 1.3.1 **avvisar den äldre agenten `eval.yaml`**. Om dina
> äldre anteckningar nämner det, skapar du en utvärdering med `azd ai eval init` (se
> [Skapa en utvärderingsdatauppsättning och utvärderare](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> och skickar `--eval <name>`, eller använder `--config` med en optimeringsbegäran i en fil.

### Steg 3. Följ körningen

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

En körning med 2 kandidater och 8 uppgifter tar ungefär 8–16 minuter. En kandidat kan visa `-`
om sökningen stannar innan valideringen är klar; körningen lyckas ändå.

### Steg 4. Granska en kandidat

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Steg 5. Tillämpa vinnaren, granska skillnaderna och distribuera på nytt

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` skriver kandidaten till `.agent_configs/<candidate-id>/` och `azd deploy` distribuerar den.
`azd ai agent optimize deploy --candidate <candidate-id>` skapar versionen direkt via
API:et utan att röra filerna. Learn rekommenderar `apply` och sedan `deploy` för allt utöver ett snabbt
test, eftersom ändringen då kan granskas och versionshanteras i källkodskontrollen.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Steg 6. Jämför baslinjen och den optimerade versionen

Anropa samma fråga igen och jämför med steg 1.

### Steg 7. Hantera körningar

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` fungerar bara medan ett jobb är köat eller pågår. `download` hämtar en fil som en kandidat
deklarerar (till exempel en rapport om spårningsanalys); hämta sökvägarna från
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Läs resultaten

Verklig körning från valideringen (8 uppgifter, 2 utvärderare, `--max-candidates 2`, ungefär 16 minuter):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Så här läser du det:

- Poängen är ett sammansatt värde från 0,0 till 1,0. Learn betraktar förbättringar under 0,03 som brus. Den här förbättringen
  (+0.28) är stor, men den gäller **8 uppgifter**, så betrakta den som en indikation, inte som ett bevis.
- **Kostnad per uppgift** spelar roll. Vinnaren kostar ungefär 2,7 gånger mer per uppgift än baslinjen.
- **Granska diffen innan du distribuerar.** Instruktionerna för vinnaren växte från en rad till ungefär 66
  och citerade namn och svar från datasetet. Det är **överanpassning till testuppsättningen**.
  Testa den tillämpade agenten igen på uppgifter som optimeraren aldrig har sett (en separat fil eller en
  utvärdering) innan du driftsätter den.
- Om alla kandidater får lägre poäng än baslinjen ska du inte distribuera någon. Det är ett giltigt resultat.
- När baslinjen redan får poängen 1,0 avbryts jobbet i förtid (”alla kandidater får redan
  perfekta poäng”). Två valideringskörningar visade detta: en baslinje som redan uppfyller bedömarens krav
  ger inte optimeraren något att förbättra, så gör datasetet svårare eller hoppa över optimeringen.

Praktiska resultat från valideringen:

- `builtin.task_adherence` ensamt fick en kortfattad baslinje poängen 1,0, eftersom agenten följde sin
  egen instruktion. Om du lägger till `builtin.response_completeness` plus en `ground_truth` per rad är det detta som
  blottade svagheten. Välj utvärderare som mäter det du vill förbättra.
- I de nedladdade resultaten per uppgift hänvisade bedömarens motiveringar inte till uppgiftens
  `criteria`, så förlita dig inte enbart på dem; använd `ground_truth` och utvärderare.
- Den kandidat som bara använde verktyg fick lägre poäng än baslinjen i en körning. Kandidater kan vara sämre.
- `apply` skriver `.agent_configs/<candidate>/`, en `baseline_opt_<job>` säkerhetskopieringsmapp och anger
  `OPTIMIZATION_CANDIDATE_ID` under tjänsten `env` i `azure.yaml`, vilket är så
  `load_config()` väljer kandidaten efter `azd deploy <service-name>`.
- CLI:n skriver om `metadata.yaml` med nyckeln `tool_file` (i singular).
- `azd ai agent init` skrev projektets slutpunkt i `azure.yaml`; håll den filen utanför versionshanteringen.

---

## Rensa upp

Optimeringskörningar lämnar resurser i projektet. Ta bort dem när du är klar:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Kör det från azd-projektmappen. `<service-name>` är nyckeln under `services:` i `azure.yaml`,
vilket kan skilja sig från den distribuerade agentens `name:`. azd avvisar ett agentnamn som inte också är ett
tjänstnamn. Behåll `--force` när agenten har anropats: utan den kan tjänsten svara med
HTTP 409 eftersom sessioner blockerar borttagningen.

Det är inte bara agenten som skapas. Varje jobb registrerar också en **utvärdering**
(`agent_optimization_eval_...`), ett `opt-inline-...` **dataset**, och ett `eval-data-<timestamp>`
dataset för varje utvärderingskörning. I valideringen för den här lektionen lämnade tre jobb efter sig 3 utvärderingar och
43 dataset (40 utvärderingskörningar). Utvärderingskommandona kommer från `azure.ai.evaluations`
tillägget och datasetkommandona från det separata `azure.ai.dataset` tillägget. Båda är
**Beta**, och `microsoft.foundry` paketet innehåller inget av dem. Installera dem och ta sedan bort
resterna från azd-projektmappen:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Om du tar bort en utvärdering tas dess körningar bort, men inte dess dataset, så ta bort båda. Prefixet `eval-data-`
används också för dataset som andra `azd ai eval` arbetsflöden lämnar efter sig, till exempel i
[Lektion 13](../lesson-13-agent-cicd/README.md). Öppna därför ett dataset och kontrollera dess rader och skapande
tid innan du tar bort något utifrån prefixet. Det finns inget `optimize delete` kommando i version 1.3.1, så jobben blir kvar i
`optimize list` historiken.

---

## Felsökning

| Symtom | Sannolik orsak | Åtgärd |
| --- | --- | --- |
| `optimize` returnerar HTTP 400 | Prenumerationen är inte tillåten för förhandsversionen | Be din Microsoft-kontakt om åtkomst (Learn). |
| `legacy optimization/eval configuration is not supported` | En äldre agent `eval.yaml` eller en `--config` fil med en nyckel på toppnivå `agent` Använd flaggor, | eller en aktuell begärandefil för optimering. `--eval`saknas |
| `a dataset is required` / `at least one evaluator is required` | eller `--dataset` Saknas `--evaluator` | Ange båda. |
| `optimization_model ... required` | Inget `--optimize-model` | Ange en distribuerad `gpt-5.1` modell. |
| Ingen konfiguration hittades vid start | `.agent_configs/baseline` är inte distribuerad | Behåll mappen bredvid `main.py` och utanför `.agentignore`. |
| Jobbet har fastnat | Problem med tjänsten | `azd ai agent optimize cancel <operation-id>` och försök igen. |
| HTTP 429 | Delad modellkvot | Vänta och försök igen; använd färre rader och kandidater. |

---

## Källor

- [Vad är agentoptimeraren?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Gör agenten redo för optimering](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimera agentinstruktioner, färdigheter, verktyg och modeller](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Skapa ett utvärderingsdataset och utvärderare](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Kostnad och tokenanvändning för agentoptimeraren](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Snabbstart: Optimera en agent som körs i en värdtjänst](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Nästa steg

- Tillbaka till [Lektion 3: Agentutvärderingar](../lesson-3-agent-evals/README.md) för att skapa bättre utvärderare.
- Vidare till [Lektion 12: Produktionsövervakning](../lesson-12-production-monitoring/README.md) för att övervaka den optimerade agenten i produktion.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->