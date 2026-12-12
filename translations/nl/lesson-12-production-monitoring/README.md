# Les 12: Agents in productie monitoren (tracing, KQL, doorlopende evaluatie)

> **Status:** gecontroleerd op 10 december 2026. Tracing aan de serverzijde is algemeen beschikbaar; tracing aan de clientzijde
> tracing, doorlopende evaluatie en Evaluatiealerts zijn **(preview)**. Stappen die zijn uitgevoerd
> tegen een live Microsoft Foundry-project staan vermeld in **Wat is gevalideerd**.

[Les 3](../lesson-3-agent-evals/README.md) leerde je hoe je een agent vóór de lancering evalueert en
introduceerde waarneembaarheid. Deze les gaat over **na de lancering**: wat echte gebruikers
ervaren, hoe snel en hoe duur dat is, en of de kwaliteit achteruitgaat, zonder logs handmatig te hoeven lezen.

## Wat je leert

- Een workspace-gebaseerde **Application Insights** resource verbinden met een Foundry-project, zodat elke agentuitvoering traces oplevert.
- Tracing aan de clientzijde **toevoegen** (preview) zodat je eigen code en de agentuitvoering dezelfde trace-ID delen.
- De telemetrie opvragen met **KQL**: recente uitvoeringen, latentiepercentielen, foutenpercentage, tokengebruik en kosten.
- Een regel voor **doorlopende evaluatie** (preview) koppelen, zodat een steekproef van live-antwoorden automatisch wordt beoordeeld, en vervolgens de scores bekijken.
- Weet wat `azd ai agent monitor` doet (alleen gehoste agents) en waar waarschuwingen van pas komen.

## Vereisten

- Les 1-3 afgerond; een Microsoft Foundry-project met een `gpt-5.1` implementatie; `az login` afgerond.
- Python 3.12+ en `pip install -r requirements.txt` in de hoofdmap van de repository, plus
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Rechten om een Application Insights-resource en een Log Analytics-werkruimte te maken, **Log Analytics Reader**
  op deze resources om query's uit te voeren, en **Foundry User** voor de beheerde identiteit van het project (vereist door evaluatieregels).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` en de tijdelijke aanduidingen in te vullen.

## 1. Application Insights verbinden met het project

Maak een Log Analytics-werkruimte en een workspace-gebaseerde Application Insights-resource en verbind deze vervolgens:
kies in de Foundry-portal **Bewerken > Beheer** (of **Maken > Agents > Traces**) en **Verbinden** een
Application Insights-resource. Servertraces voor prompt- en gehoste agents worden vervolgens automatisch doorgestuurd;
je hoeft geen code toe te voegen.

Dit doet de portal met één klik. Als je dit wilt scripten, maak je de resources met `az`en voeg je vervolgens een project
verbinding van categorie `AppInsights` (de verbinding is een onderliggend object van het project in ARM):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Plaats de verbindingsreeks in `.env` als `APPLICATIONINSIGHTS_CONNECTION_STRING` en de ARM-id van het onderdeel als
`APPINSIGHTS_RESOURCE_ID`. Bij het maken van de App Insights-resource wordt ook een *Failure Anomalies* smart-detector-waarschuwingsregel
gemaakt in je resourcegroep; vergeet deze niet bij [Opruimen](#clean-up).

## 2. De agent maken en traces verzenden

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (tracing aan de clientzijde, **preview**) configureert de Azure Monitor-exporteur, stelt drie
vragen via het projecteindpunt Responses en drukt een **Trace-ID**. Aanvragen moeten via het
projecteindpunt lopen met een `agent_reference`, anders kan doorlopende evaluatie ze niet zien.
Prompts en antwoorden worden **niet** vastgelegd, tenzij je `--record-content`doorgeeft; gebruik dit alleen tijdens ontwikkeling.
`--entra-auth` exporteert met je Entra-identiteit in plaats van met de sleutel van de verbindingsreeks (niet live geverifieerd).

Het kan enkele minuten duren voordat telemetrie in Application Insights verschijnt. Wacht even en voer daarna een query uit. Meteen nadat je
Application Insights verbindt, kan het enkele minuten duren voordat de service servertraces ernaartoe begint door te sturen:
tijdens de livecontrole leverden de eerste drie uitvoeringen die direct na het verbinden werden gestart alleen traces aan de clientzijde op, en
latere uitvoeringen leverden beide soorten op. Als de servertraces ontbreken, stel je na een korte wachttijd nog enkele vragen.

## 3. De telemetrie opvragen met KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

De prijzen hierboven zijn tijdelijke aanduidingen; gebruik de actuele bedragen op de Foundry-prijspagina.
Agenttraces komen terecht in de `dependencies` tabel. De velden die de query's gebruiken, allemaal waargenomen tijdens een live-uitvoering:

| Veld in `customDimensions` | Betekenis |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Welke agent en versie de trace hebben geproduceerd |
| `gen_ai.request.model`, `gen_ai.response.model` | Aangevraagd model en het model dat antwoordde (het antwoord bevat een datumsuffix) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokens per modelaanroep, op `chat` traces |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Een trace koppelen aan een gesprek of antwoord |

Twee dingen die mensen verrassen:

- **Elke uitvoering verschijnt twee keer.** De service genereert `invoke_agent <name>:<version>` en met tracing aan de clientzijde genereert
  je proces `invoke_agent <name>`. De servicetrace heeft `gen_ai.agent.version`; de query's voor uitvoeringen, volume en
  fouten houden alleen die ene over, zodat elke uitvoering maar één keer wordt geteld.
- **Modelnamen bevatten een datumsuffix** (bijvoorbeeld `gpt-5.1-2025-11-13`), dus groepeer op model en niet op implementatienaam.

Waargenomen bij de live-uitvoering (3 vragen): `chat` p50 ongeveer 1,7 s, service `invoke_agent` p50 ongeveer 2,5 s, en
266 invoer- plus 505 uitvoertokens. De query voor fouten leverde geen rijen op, omdat er niets misging. Query's voor toolaanroep
fouten (`execute_tool`) worden op dezelfde manier geschreven, maar zijn **niet live geverifieerd**: de demagent heeft geen tools.

## 4. Liveverkeer scoren met doorlopende evaluatie (preview)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

De regel wordt geactiveerd bij `responseCompleted`, neemt een steekproef van een percentage van de antwoorden (`--sampling-rate`) en begrenst de kosten met
`--max-hourly-runs` (de standaardinstelling van de service is 100 uitvoeringen per uur). Elk antwoord in de steekproef wordt één evaluatie
uitvoering die wordt gescoord door de evaluatoren (standaard: relevantie, taaknaleving, geweld). Gebruik een laag steekproefpercentage bij echt
verkeer. Een `scheduled` variant (`--interval-hours`, `--max-traces`) scoort recente traces volgens een tijdschema; deze is
**preview** en is **niet live geverifieerd**.

Live resultaat: drie antwoorden leverden drie voltooide uitvoeringen op. Het niet-relevante verzoek dat de agent terecht
weigerde, kreeg een relevantiescore van 1,0 en voldeed niet aan die drempel. Dat herinnert eraan dat je fouten moet lezen voordat je
ernaar handelt: een weigering kan het juiste gedrag zijn.

**Welke API?** De cursus gebruikt `openai_client.evals.create` plus `project_client.evaluation_rules.create_or_update`
omdat dat is wat de Learn-pagina over doorlopende evaluatie momenteel documenteert. De OpenAI SDK toont een
`DeprecationWarning` dat de Evals API is afgeschaft, en Learn vermeldt dit niet. Controleer de pagina opnieuw
voordat je hierop voortbouwt; deze les gokt niet op een vervanging.

## 5. Live logboeken bekijken met `azd ai agent monitor`

Voor een **gehoste** agent (Les 4, 5 en 8) kun je containerlogboeken streamen:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Dit werkt niet voor de promptagent in deze les. De vlaggen zijn gecontroleerd met `azd ai agent monitor
--help` (azd agents 1.3.1) maar de opdracht is **niet live geverifieerd**.

## 6. Waarschuwingen en het dashboard (wat nu)

Niet live geverifieerd, behalve dat bij het maken van Application Insights ook een *Failure Anomalies* waarschuwingsregel wordt gemaakt.
Het tabblad **Maken > Agents > Monitor** in Foundry toont terugkerende evaluaties, geplande red teaming (preview)
en Evaluatiealerts (preview). Azure Monitor-waarschuwingsregels op basis van je eigen KQL (bijvoorbeeld een foutenpercentage boven
een drempelwaarde) zijn de volgende stap; bouw ze op basis van de query's in `kql_queries.py`.

## Wat is gevalideerd

Gevalideerd op 10 december 2026 met azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 en openai 3.63.0, tegen een live-project:
het maken van de resources, de projectverbinding, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` en `errors` met het uiteindelijke filter op `gen_ai.agent.version`, gecontroleerd
tegen een ruwe telling van beide soorten traces; `trace`, `latency` en `tokens` tijdens een eerdere uitvoering),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) en opruimen.
De `errors` query leverde geen rijen op omdat er niets misging, dus het foutpad is niet live getest.
**Niet live geverifieerd:** de geplande regel, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
query's voor fouten bij toolaanroepen, waarschuwingsregels en portalweergaven. De offline tests in
`tests/test_production_monitoring.py` vereisen geen netwerk.

## Opruimen

Verwijder ze in deze volgorde. Eerst de geplande regels, zodat ze geen kosten meer veroorzaken:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Probleemoplossing

| Symptoom | Oplossing |
|---|---|
| Query's leveren geen rijen op | Wacht na de uitvoering enkele minuten; controleer het tijdsvenster en `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Trage machine; stel in `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Evaluatie-uitvoeringen eindigen als mislukt | Roep de agent aan via het projecteindpunt Responses met een `agent_reference`. |
| Evaluatieregel wordt geweigerd | Geef de beheerde identiteit van het project **Foundry User** op de Foundry-resource. |
| Query is verboden | Voeg **Log Analytics Reader** (en Privileged Monitoring Data Reader toe voor beveiligde tabellen). |
| HTTP 429 van de query-API | De helper wacht en probeert het opnieuw; verklein het tijdsvenster. |
| Aantallen lijken verdubbeld | Je telt traces aan de client- én serverzijde; filter op `gen_ai.agent.version`. |

## Bronnen

- [Tracing instellen voor Foundry-agents](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Tracing aan de clientzijde (preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Doorlopende en geplande evaluatie (preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Dashboard voor het monitoren van agents](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Volgende stappen

- Gebruik deze signalen om de agent te verbeteren in [Les 9](../../../lesson-9-agent-optimizer).
- Stel evaluaties verplicht voor releases en implementeer veilig in [Les 13](../../../lesson-13-agent-cicd).
- Plan terugkerende of gebeurtenisgestuurde uitvoeringen met [Les 10: routines](../lesson-10-routines/README.md) (preview).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->