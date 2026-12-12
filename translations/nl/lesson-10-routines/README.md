# Les 10: Agents uitvoeren volgens een schema of gebeurtenis met routines (preview)

> **Preview.** Routines en de `azd ai routine` extensie zijn in preview en kunnen veranderen. Deze les is op 10 december 2026 gecontroleerd aan de hand van Microsoft Learn en de live service (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Tot nu toe startte je elke agentuitvoering zelf. Een **routine** vertelt Microsoft Foundry dat het een agent voor je moet aanroepen zodra een trigger afgaat: op een bepaald tijdstip, volgens een cron-schema of wanneer er een gebeurtenis binnenkomt. In deze les bouw je een kleine agent voor een stand-upoverzicht, voer je deze uit met een eenmalige routine en een cron-routine, bekijk je de uitvoeringen en verwijder je alles.

## Wat is gevalideerd

| Onderdeel | Status |
|------|--------|
| Offline tests (`tests/test_routines.py`): YAML-schema, minimale cron-interval, hulplogica, README-opdrachten, geen identifiers | Lokaal geslaagd; CI voert deze uit bij elke pull request |
| De agent en routines maken met de Python-SDK; een eenmalige routine en een `*/5` cron-routine zijn allebei geactiveerd en voltooid; `enable`, `disable`, `dispatch`, `list`, `delete` | Live uitgevoerd op 10 december 2026 |
| `azd ai routine create --file`, `show`, `delete` | Live uitvoeren. `list` gaf "No routines found" terug terwijl er routines bestonden; gebruik de SDK `list` (zie [Probleemoplossing](#troubleshooting)) |
| Het antwoord van de agent voor een routine-uitvoering lezen | **Niet geverifieerd.** Het uitvoeringsrecord bevat een `response_id`, maar ophalen via de Responses API leverde in onze test een 404 op |
| Gebeurtenistriggers (`github_issue`, Teams `custom`) | **Niet uitgevoerd.** Hiervoor is een GitHub- of Teams-verbinding nodig; ze worden alleen beschreven aan de hand van Learn |
| `azd ai routine update`, en `create` met `--trigger/--at/--time-zone` flags | **Niet live uitgevoerd** |

## Leerdoelen

- Uitleggen wat een routine is en wat niet.
- Een trigger kiezen (eenmalig, terugkerend, gebeurtenis) en de beperkingen ervan respecteren.
- Een routine schrijven als YAML-bestand of deze maken vanaf de opdrachtregel of met Python.
- De uitvoeringsgeschiedenis bekijken, een routine pauzeren en **deze verwijderen** zodat er geen tokens meer worden verbruikt.

## Vereisten

- Lessen 1-2 (een promptagent) en, voor de gehoste variant, [Les 4](../lesson-4-agentdeployment/README.md) en [Les 5](../lesson-5-hosted-agents-production/README.md).
- Een Microsoft Foundry-project met een `gpt-5.1` implementatie in een [ondersteunde regio](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (niet UK West, Switzerland West, Japan West, UAE North of Norway East).
- De rol **Foundry User** of hoger (of hoger) voor het project.
- Python 3.12+, de Azure CLI (`az login`) en de Azure Developer CLI (`azd`) met de routines-extensie: `azd ext install azure.ai.routines`.

> **Kosten.** Een routine blijft afgaan en bij elke activering wordt het model uitgevoerd totdat je de routine verwijdert. Verwijder elke routine die je maakt. De [sectie Opruimen](#clean-up) hoort vooraan in je gedachten te staan, niet achteraan.

## 1. Wat een routine is

Een routine is een opgeslagen regel: **één trigger** plus **één actie**. Wanneer de trigger afgaat, roept Foundry je agent aan met de invoer die je hebt opgeslagen. Een routine is niet:

| Het is geen | Waarom |
|-----------|-----|
| Een [A2A](../lesson-7-multi-agent-a2a/README.md) aanroep | Bij A2A roept de ene agent een andere aan terwijl je wacht. Een routine heeft geen aanroeper: het platform is de aanroeper, op een later tijdstip. |
| Een CI-taak of cron op je computer | Deze wordt in Foundry uitgevoerd, met de identiteit van de agent, zelfs wanneer je laptop uitstaat. |
| De eigen lus van de gehoste agent | Een gehoste agent voert je code uit wanneer deze wordt aangeroepen. Een routine bepaalt *wanneer* de agent wordt aangeroepen. Met de herinneringstool, die alleen voor gehoste agents beschikbaar is, kan een agent zichzelf in plaats daarvan inplannen. |

### Triggers

| Trigger `type` | Wordt geactiveerd | Beperkingen |
|----------------|-------|--------|
| `schedule` | Bij een cron-expressie met 5 velden | Minimaal 5 minuten tussen uitvoeringen (de service weigert `*/2 * * * *`); `time_zone` vereiste (IANA- of Windows-naam) |
| `timer` | Eenmalig, op een ISO 8601-tijdstip met UTC-offset | Eenmalig; wordt niet herhaald |
| `github_issue` | Wanneer een issue wordt geopend of gesloten | Vereist een GitHub-verbinding, eigenaar, repository en `issue_event` |
| `custom` (Teams) | Bij een nieuw kanaalbericht | Vereist een Teams-verbinding en kanaalgegevens |

### Actie, invoer en identiteit

- De actie is `invoke_agent_responses_api` (Responses-protocol) of `invoke_agent_invocations_api`. Geef het doel op met precies één van `agent_name` of `agent_endpoint_id`. Prompt- en gehoste agents werken; workflowagents niet.
- `input` is wat de agent ontvangt. Bij gebeurtenistriggers vervangt de gebeurtenisinhoud dit.
- Standaard wordt de routine uitgevoerd als **de identiteit van de agent**. `authorization.identity: creator` voert deze uit als jou, maar je kunt dat alleen instellen wanneer je de routine maakt.
- Mislukte dispatches worden opnieuw geprobeerd (tot maximaal 5 pogingen). Een uitvoering wordt als voltooid gemarkeerd zodra het agentendpoint de aanroep accepteert met een 2xx-status, niet wanneer de agent klaar is met zijn werk.

### YAML-bestand of opdrachtregel?

| Gebruik | Wanneer |
|-----|------|
| Een YAML-bestand (`--file`, of `manage_routines.py create FILE`) | Controleerbaar, herhaalbaar, geschikt voor versiebeheer |
| Flags (`azd ai routine create --trigger ...`) | Een snel experiment |

**Veldnamen verschillen per tool.** De bestanden in [`routines/`](../../../lesson-10-routines/routines) gebruiken de camelCase-namen `azd` verwacht (`cronExpression`, `timeZone`, `agentName`). `azd` afgewezen snake_case in `--file` in onze test. De REST API en Python-SDK gebruiken snake_case (`cron_expression`), dus `manage_routines.py` zet dit voor je om.

## 2. Het doelagent maken

De voorbeeldagent bevat alleen instructies: deze zet een paar notities om in een stand-upoverzicht van drie opsommingstekens. Stel het endpoint in en maak de agent vervolgens aan.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Een routine bekijken zonder deze te verzenden

`--dry-run` valideert het bestand (minimale cron-interval, tijdzone, één trigger, één agentveld) en drukt de SDK-body af. Er wordt niets aangemaakt.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Eenmalig uitvoeren, over vijf minuten

`--run-in-minutes` vervangt de tijdelijke datum in het bestand door "nu plus N minuten" in UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Direct na het maken `runs` wordt al één uitvoering weergegeven, `Running` in de fase `queued`. Voer de routine opnieuw uit nadat het tijdstip is verstreken: deze wordt `Finished` / `completed`, met `attempt_source` `timer_delivery`, een `response_id` en een `task_id`. In onze test eindigde de uitvoering ongeveer één seconde na het triggertijdstip.

Een routine op aanvraag activeren met `dispatch`; de invoer geldt alleen voor deze uitvoering:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Volgens een schema uitvoeren en daarna pauzeren

Maak de routine voor weekdagen, geef deze weer en schakel deze vervolgens uit en weer in. Een uitgeschakelde routine wordt nooit geactiveerd.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

De twee `*.disabled.yaml` bestanden tonen routines die zijn gemaakt met `enabled: false`: een weekafsluiting op vrijdag en een met `authorization.identity: creator`. Maak ze uitgeschakeld aan, lees ze met `show`, en schakel ze alleen in als je dat echt wilt.

## 6. Hetzelfde met `azd`

`azd` leest dezelfde bestanden. Voor de opdrachten is een projectendpoint nodig (`-p`, of `azd ai project set`) en een aangemelde `az` sessie. Op een trage computer kan de eerste aanroep mislukken met een aanmeldingsfout totdat het Azure CLI-token in de cache staat; voer `az account get-access-token` een keer uit en probeer het opnieuw.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Flags zijn bedoeld voor snelle experimenten, bijvoorbeeld `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Het triggertype, actietype en de dispatch-identiteit kunnen alleen bij het maken worden ingesteld; `update` wijzigt de rest. Voer `azd ai routine create --help` uit voor de volledige lijst.

## Opruimen

Verwijder **eerst de routines en daarna de agent**. Een achtergebleven routine blijft een agent aanroepen die niet meer bestaat, of blijft tokens verbruiken als de agent nog wel bestaat. Namen waarvoor niets is aangemaakt, leveren gewoon "not found" op.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` mag niets van jou tonen voordat je de agent verwijdert.

## De offline onderdelen testen

Voer dit uit vanuit de hoofdmap van de repository: `python -m unittest discover -v -s tests -p test_routines.py`. Er is geen toegang tot Azure nodig.

## Probleemoplossing

| Symptoom | Oorzaak en oplossing |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron-interval korter dan 5 minuten. Gebruik `*/5` of langer. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Je hebt de `azd` opdracht voor het maken een snake_case bestand gegeven. Gebruik camelCase of maak het aan met `manage_routines.py`. |
| `azd` mislukt met `AzureDeveloperCLICredential: exit status 1` | Trage `az` tokenophaling. Voer `az account get-access-token` een keer uit en probeer het daarna opnieuw. |
| `azd ai routine list` geeft "No routines found" aan | Waargenomen in 1.0.0 terwijl de service wel routines had. Gebruik `python manage_routines.py list`. |
| Een eenmalige routine wordt nooit geactiveerd | `at` ligt in het verleden, heeft geen UTC-offset of de routine is uitgeschakeld. |
| 404 bij het ophalen van een uitvoering via `response_id` | Waargenomen in onze test; lees het uitvoeringsrecord in plaats daarvan via `runs` . |
| Machtigingsfout | Je hebt de rol Foundry User of hoger nodig voor het project. |

## Volgende stappen

- Bekijk uitvoeringen, kosten en fouten van routines in [Les 12: productie bewaken](../lesson-12-production-monitoring/README.md).
- Vergelijk met agent-naar-agent-aanroepen in [Les 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Bronnen

- [Agents uitvoeren met routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Herinneringstool voor gehoste agents (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->