# Les 9: Optimaliseer je agent met Agent Optimizer (preview)

In [Les 3](../lesson-3-agent-evals/README.md) heb je een agent geëvalueerd. Nu laat je Microsoft
Foundry **deze voor je verbeteren**. De **agentoptimizer** voert je agent uit op een kleine testset,
beoordeelt de antwoorden, stelt betere configuraties voor, beoordeelt die ook en vertelt je welke de beste is.
Je controleert de beste configuratie, past deze toe en implementeert de agent opnieuw.

> **Preview.** De agentoptimizer en de `azd ai agent optimize` opdracht zijn in **preview**
> (Microsoft Learn gecontroleerd op 10 december 2026). Dit betekent voor jou: opdrachten, vlaggen en uitvoer kunnen
> tussen releases veranderen; de
> [Aanvullende gebruiksvoorwaarden voor Microsoft Azure-previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> zijn van toepassing en mogelijk moet je abonnement hiervoor op de toelatingslijst staan (Learn vermeldt een HTTP 400-fout bij
> `optimize` als "subscription not on allow list"). Leg je toolversies vast en lees
> `azd ai agent optimize --help` opnieuw voordat je op een vlag vertrouwt. Elke uitvoering **roept je modellen en je
> agent aan**, en brengt dus kosten met zich mee.

> **Wat in deze repository is gevalideerd.** Live uitgevoerd op 10 december 2026 met `azd` 1.40.2 en
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (directe vlaggen, `gpt-5.1` voor beide
> modellen, 2 kandidaten), `status`, `status --candidate`, `list`, `download`, `apply`, een
> herimplementatie en invoke van de beste kandidaat, en de opdrachten voor opschonen (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Niet live geverifieerd:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, en `cancel` bij een actieve taak
> (geeft cancel bij een voltooide taak een foutmelding). Offline tests controleren de opdrachten, vlaggen en voorbeeldbestanden.

## Leerdoelen

Aan het einde van deze les kun je:

- uitleggen wat de agentoptimizer wijzigt (instructies, toolbeschrijvingen, model) en wat deze
  nooit wijzigt (je code, toollogica, parametertypen).
- een gehoste agent **geschikt maken voor optimalisatie** met `load_config()` en een map `.agent_configs/baseline/` .
- een kleine evaluatiedataset met criteria op taakniveau schrijven en de cyclus uitvoeren: baseline, dataset,
  evaluator, doel, kandidaten, status, toepassen of implementeren, downloaden, annuleren en weergeven.
- de resultatentabel lezen en bepalen of een scoreverbetering echt is.
- kiezen tussen **optimaliseren**, **zelf de instructies bewerken** en **een evaluatie uit Les 3 uitvoeren**.

---

## Vereisten

1. [Les 3](../lesson-3-agent-evals/README.md) (evaluaties) en
   [Les 4](../lesson-4-agentdeployment/README.md) (heb je een gehoste agent vanuit de broncode geïmplementeerd).
2. Een Microsoft Foundry-project in een regio waar
   [gehoste agents beschikbaar zijn](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimalisatie van gehoste agents is overal beschikbaar waar gehoste agents beschikbaar zijn, behalve in Norway East.
3. Rollen: **Foundry User** voor het project (om optimalisaties te implementeren, aan te roepen en uit te voeren). Een
   project of een modelimplementatie maken vereist meer rechten: (Owner, of Contributor plus een rol voor roltoewijzing).
4. Een **`gpt-5.1` implementatie** in het project. In deze les wordt deze gebruikt voor de agent, het *evaluatiemodel*
   (beoordeelt antwoorden) en het *optimalisatiemodel* (genereert kandidaten). Gebruik `gpt-5.1` voor alle drie dezelfde.
   Controleer het [uitfaseringsschema voor modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   voordat je plannen maakt op basis van een model.
5. Hulpmiddelen: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** en de
   **`azure.ai.agents` 1.3.1** extensie (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Kosten.** Bij één uitvoering met 8 taken, 1 evaluator en 2 kandidaten wordt de agent geëvalueerd op
   (1 baseline + 2 kandidaten) x 8 rijen, en de beoordelaar scoort elk antwoord. De schattingsformule van Learn
   staat in [Kosten en tokengebruik van Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Noch de schatting, noch het portaalbedrag is een uitgavenlimiet. Verwijder wat je aanmaakt; (zie
   [Opschonen](#clean-up)).

> **Veiligheid voorop.** Tijdens een uitvoering **roept de optimizer de tools van je agent echt aan**, met de
> machtigingen van de agent. Optimaliseer nooit een agent waarvan de tools iets schrijven, verzenden of verwijderen in een
> echt systeem. De tools in deze les lezen alleen fictieve gegevens in het geheugen.

---

## 1. Wat de optimizer doet (en niet doet)

Je geeft de optimizer een **baseline** (de configuratie die je agent momenteel laadt), een **dataset**
(met taken en controles), **evaluators** (die bepalen hoe er wordt gescoord) en een **doel**. Vervolgens doorloopt deze een cyclus:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Deze wijzigt | Deze wijzigt niet |
| --- | --- |
| **Instructies** (`instructions.md`) | Je Python-code, framework of hostingadapter |
| **Toolbeschrijvingen** en parameterbeschrijvingen (`tools.json`) | Toollogica, parametertypen, standaardwaarden en verplichte velden |
| **Vaardigheden** (een `skills/` map, alleen voor gehoste agents; niet gebruikt in deze les) | Je gegevens, kennisbronnen of infrastructuur |
| **Model** (alleen als je andere implementaties opgeeft waaruit deze kan zoeken `--target-model`) | De dataset en evaluators |

Je agent roept `load_config()` aan bij het opstarten. Als er geen uitvoering actief is, retourneert deze de baseline; tijdens een
uitvoering laat de service *dezelfde code* een kandidaat gebruiken, zodat je nooit code hoeft te bewerken om er een uit te proberen.

### Welk type agent?

In het overzicht van Learn staat dat **promptagents** worden geoptimaliseerd vanuit het Foundry-portaal (via het tabblad **Optimize**
;) en **gehoste agents** via de Azure Developer CLI. Deze les gebruikt de CLI, dus het doel is
een kleine **gehoste agent**. Voor promptagents zijn geen codewijzigingen nodig en het portaal toont een kostenraming
voordat je de aanvraag indient; een goede reden om later het portaal uit te proberen voor een promptagent
([Snelstart: een promptagent optimaliseren](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimaliseren, handmatig bewerken of evalueren?

| Situatie | Gebruik |
| --- | --- |
| Je weet nog niet of de agent goed is | Eerst een evaluatie uit [Les 3](../lesson-3-agent-evals/README.md) . Optimaliseren zonder een baseline waarop je kunt vertrouwen, is geldverspilling. |
| Eén duidelijke fout (verkeerde toon, ontbrekende regel) | Bewerk de instructies zelf. Dat is sneller en gratis. |
| Veel kleine tekortkomingen in verschillende taken, of je wilt meerdere herschrijvingen en modellen eerlijk vergelijken | De optimizer: deze test elke kandidaat op dezelfde dataset. |
| De zwakke plek zit in de toolcode, gegevens of het ophalen van informatie | Herstel de code of gegevens. De optimizer wijzigt alleen wat het model leest. |
| De agent scoort al bijna maximaal | Er valt niets te winnen: Learn noemt verbeteringen onder 0.03 "ruis". |

---

## 2. Het voorbeeld: een bewust zwakke onboardingagent

`onboarding-agent/` is een kleine gehoste agent voor een fictief bedrijf (Contoso). Deze heeft drie
alleen-lezen-tools (collega's zoeken, een leertraject zoeken en een checklist ophalen). De baseline is zwak op
doelbewust, zodat de optimizer iets heeft om te verbeteren:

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

`main.py` is de volledige integratie:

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

Omdat in de baseline-instructies staat "tien woorden of minder", kan de agent geen checklist opsommen of
werkende code teruggeven; de volledigheid ten opzichte van de `ground_truth` is dus laag. Dat is de tekortkoming die de optimizer verhelpt.

### De dataset

Een dataset is **JSONL**: één taak per regel met een unieke `name`, een `query`en optionele criteria op taakniveau
`criteria` (elk een `name` plus een specifieke, testbare `instruction`). De evaluators die je kiest, worden voor elke
taak uitgevoerd; de criteria voegen controles per taak toe.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Beperk het tot 3 tot 10 taken terwijl je leert. Neem randgevallen op (een onbekend onderwerp, een verzoek buiten het toepassingsgebied
request), want daar schieten zwakke instructies tekort.

---

## 3. Praktijkoefening

Voer alles uit vanuit `lesson-9-agent-optimizer`. Gebruik een **nieuwe, unieke agentnaam**. Foundry-agents
zijn binnen een project uniek op naam, dus als je een naam opnieuw gebruikt, maak je een nieuwe versie van die agent.

### Stap 1. Maak het azd-project en implementeer de baseline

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

*Waargenomen: de baseline antwoordt bondig, in tien woorden of minder.*

> Als `init` zegt dat je niet bent aangemeld of een sjabloon uit GitHub probeert te klonen, voer het dan uit in
> een git-repository (je kloon van deze cursus) en probeer het opnieuw; met `--debug` lukte het bij ons toen
> de gewone aanroep niet werkte. Dit was een onbetrouwbare aanmelding in onze omgeving, geen gedocumenteerd gedrag.

### Stap 2. Voer de optimizer uit

De eenvoudigste vorm geeft de dataset en evaluators rechtstreeks mee. `builtin.task_adherence` beoordeelt
of de agent heeft gedaan wat werd gevraagd; `builtin.response_completeness` vergelijkt elk antwoord met de
van de rij `ground_truth`, waardoor een te beknopte baseline aan het licht komt.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Vlag | Betekenis |
| --- | --- |
| `--dataset` | Een lokaal JSONL-bestand, of een geregistreerde dataset als `name:version`. |
| `--evaluator` | Een ingebouwde of aangepaste evaluator. Herhaal de vlag om er meer toe te voegen. |
| `--eval-model` | Het model dat **antwoorden** beoordeelt. |
| `--optimize-model` | Het model dat **kandidaten** genereert (`gpt-5.1` in deze cursus). Verplicht. |
| `--goal` | `improve_quality` (standaard) of `reduce_cost`. |
| `--max-candidates` | Hoeveel kandidaten moeten worden gegenereerd. Volgens Learn duurt 2 ongeveer 5 tot 10 minuten; de standaard is 5. |
| `--target-model` | Andere implementaties waaruit je het servingmodel kunt kiezen. Gebruik dit met `--goal reduce_cost`. Een model dat gelijk is aan het huidige model van de agent, wordt weggelaten. |
| `--no-wait` | Dien de aanvraag in en retourneer de bewerkings-id in plaats van te wachten. |

> `azd` 1.40.2 met `azure.ai.agents` 1.3.1 **weigert de verouderde agent `eval.yaml`**. Als je
> in oudere notities ziet, maak dan een evaluatie met `azd ai eval init` (zie
> [Een evaluatiedataset en evaluators maken](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> en geef `--eval <name>`mee, of gebruik `--config` met een optimalisatieaanvraagbestand.

### Stap 3. Volg de uitvoering

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Voor 2 kandidaten op 8 taken duurt een uitvoering ongeveer 8 tot 16 minuten. Een kandidaat kan `-`
weergeven als de zoekactie vastloopt voordat de validatie is voltooid; de uitvoering slaagt alsnog.

### Stap 4. Beoordeel een kandidaat

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Stap 5. Pas de beste kandidaat toe, controleer de diff en implementeer opnieuw

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` schrijft de kandidaat naar `.agent_configs/<candidate-id>/` en `azd deploy` implementeert deze.
`azd ai agent optimize deploy --candidate <candidate-id>` maakt de versie rechtstreeks via de
API aan zonder je bestanden aan te passen. Learn raadt aan `apply` en daarna `deploy` te gebruiken voor alles behalve een snelle
test, omdat de wijziging dan kan worden gecontroleerd en in versiebeheer staat.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Stap 6. Vergelijk de baseline met de geoptimaliseerde versie

Roep dezelfde vraag opnieuw aan en vergelijk met stap 1.

### Stap 7. Beheer uitvoeringen

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` werkt alleen zolang een taak in de wachtrij staat of wordt uitgevoerd. `download` haalt een bestand op dat een kandidaat
aangeeft (bijvoorbeeld een trace-analyserapport); haal de paden op met
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Resultaten lezen

Echte uitvoering uit de validatie (8 taken, 2 evaluators, `--max-candidates 2`, ongeveer 16 minuten):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Zo lees je de resultaten:

- De score is een samengestelde waarde van 0,0 tot 1,0. Learn beschouwt verbeteringen onder 0,03 als ruis. Deze verbetering
  (+0.28) is groot, maar betreft **8 taken**, dus beschouw dit als een signaal, niet als bewijs.
- **Kosten per taak** zijn belangrijk. De winnaar kost ongeveer 2,7 keer zoveel per taak als de basislijn.
- **Bekijk de diff voordat je implementeert.** De winnende instructies groeiden van één regel tot ongeveer 66 woorden
  en bevatten geciteerde namen en antwoorden uit de dataset. Dat is **overfitting op je testset**.
  Test de toegepaste agent opnieuw met taken die de optimizer nooit heeft gezien (een apart gehouden bestand of een
  evaluatie van les 3) voordat je deze uitrolt.
- Als elke kandidaat lager scoort dan de basislijn, implementeer dan niets. Dat is een geldige uitkomst.
- Als de basislijn al 1,0 scoort, stopt de taak vroegtijdig (“alle kandidaten behalen al
  perfecte scores”). Twee validatieruns lieten dit zien: een basislijn die al aan de eisen van de beoordelaar voldoet
  geeft de optimizer niets om te verbeteren. Maak de dataset dus moeilijker of sla optimalisatie over.

Praktische bevindingen uit de validatie:

- `builtin.task_adherence` scoorde op zichzelf een beknopte basislijn met 1,0, omdat de agent zijn
  eigen instructie volgde. Het toevoegen van `builtin.response_completeness` plus een `ground_truth` per rij legde de zwakke plek bloot. Kies evaluatoren die meten wat je wilt verbeteren.
  Kies evaluatoren die meten wat je wilt verbeteren.
- In de gedownloade resultaten per taak verwezen de motiveringen van de beoordelaar niet naar het taakniveau
  `criteria`; vertrouw er dus niet alleen op, maar gebruik `ground_truth` en evaluatoren.
- De kandidaat met alleen tools scoorde in één run lager dan de basislijn. Kandidaten kunnen slechter zijn.
- `apply` schrijft `.agent_configs/<candidate>/`, een `baseline_opt_<job>` back-upmap en stelt
  `OPTIMIZATION_CANDIDATE_ID` in onder de service `env` in `azure.yaml`, en zo
  `load_config()` de kandidaat selecteert na `azd deploy <service-name>`.
- De CLI herschrijft `metadata.yaml` met de sleutel `tool_file` (enkelvoud).
- `azd ai agent init` schreef je projectendpoint naar `azure.yaml`; houd dat bestand buiten het versiebeheer.

---

## Opruimen

Optimalisatietaken laten resources achter in je project. Verwijder ze wanneer je klaar bent:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Voer dit uit vanuit de azd-projectmap. `<service-name>` is de sleutel onder `services:` in `azure.yaml`,
, wat kan verschillen van die van de geïmplementeerde agent `name:`. azd weigert een agentnaam die niet ook een
servicenaam is. Behoud `--force` nadat de agent is aangeroepen: zonder deze kan de service antwoorden met
HTTP 409 omdat sessies de verwijdering blokkeren.

De agent is niet het enige dat wordt aangemaakt. Elke taak registreert ook een **evaluatie**
(`agent_optimization_eval_...`), één `opt-inline-...` **dataset**, en één `eval-data-<timestamp>`
dataset voor elke evaluatierun. Bij de validatie voor deze les lieten drie taken 3 evaluaties en
43 datasets (40 evaluatieruns)achter. De evaluatieopdrachten komen uit de `azure.ai.evaluations`
extensie en de datasetopdrachten uit de afzonderlijke `azure.ai.dataset` extensie. Beide zijn
**bèta**, en het `microsoft.foundry` pakket bevat geen van beide. Installeer ze en verwijder vervolgens de
achtergebleven items vanuit de azd-projectmap:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Als je een evaluatie verwijdert, worden de runs ervan verwijderd, maar niet de datasets. Verwijder ze dus allebei. Het `eval-data-`
voorvoegsel wordt ook gebruikt voor datasets die andere `azd ai eval` workflows achterlaten, bijvoorbeeld in
[les 13](../lesson-13-agent-cicd/README.md). Open daarom een dataset en controleer de rijen en het aanmaaktijdstip
voordat je datasets op basis van het voorvoegsel verwijdert. Er is geen `optimize delete` opdracht in 1.3.1, dus blijven taken in de
`optimize list` geschiedenis staan.

---

## Probleemoplossing

| Symptoom | Waarschijnlijke oorzaak | Oplossing |
| --- | --- | --- |
| `optimize` retourneert HTTP 400 | Abonnement niet toegestaan voor de preview | Vraag je Microsoft-contactpersoon om toegang (Learn). |
| `legacy optimization/eval configuration is not supported` | Een verouderde agent `eval.yaml` of een `--config` bestand met een sleutel op het hoogste niveau `agent` Gebruik | flags, `--eval`of een actueel bestand met een optimalisatieverzoek. |
| `a dataset is required` / `at least one evaluator is required` | Ontbreekt `--dataset` of `--evaluator` | Geef beide op. |
| `optimization_model ... required` | Geen `--optimize-model` | Geef een geïmplementeerd `gpt-5.1` model op. |
| Geen configuratie gevonden bij het opstarten | `.agent_configs/baseline` is niet geïmplementeerd | Houd de map naast `main.py` en buiten `.agentignore`. |
| Taak loopt vast | Serviceprobleem | `azd ai agent optimize cancel <operation-id>` en probeer het opnieuw. |
| HTTP 429 | Gedeeld quotum voor het model | Wacht en probeer het opnieuw; gebruik minder rijen en kandidaten. |

---

## Bronnen

- [Wat is de agentoptimizer?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Maak je agent klaar voor optimalisatie](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimaliseer agentinstructies, vaardigheden, tools en modellen](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Maak een evaluatiedataset en evaluatoren](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Kosten en tokengebruik van de agentoptimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Snelstart: een gehoste agent optimaliseren](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Volgende stappen

- Terug naar [Les 3: Agent-evaluaties](../lesson-3-agent-evals/README.md) om sterkere evaluatoren te bouwen.
- Verder naar [Les 12: Productiemonitoring](../lesson-12-production-monitoring/README.md) om de geoptimaliseerde agent in productie te volgen.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->