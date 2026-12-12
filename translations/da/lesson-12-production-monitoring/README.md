# Lektion 12: Overvåg agenter i produktion (sporing, KQL, løbende evaluering)

> **Status:** kontrolleret 10. december 2026. Sporing på serversiden er generelt tilgængelig; sporing på klientsiden
> sporing, løbende evaluering og Evaluation Alerts er **(forhåndsvisning)**. De trin, der blev kørt
> mod et aktivt Microsoft Foundry-projekt, er angivet i **Hvad der er valideret**.

[Lektion 3](../lesson-3-agent-evals/README.md) lærte dig at evaluere en agent før lanceringen og
introducerede observerbarhed. Denne lektion handler om **efter lanceringen**: finder du ud af, hvad rigtige brugere
oplever, hvor hurtigt det går, hvor meget det koster, og om kvaliteten forringes, uden at du behøver læse logfiler manuelt.

## Det lærer du

- Forbind en **Application Insights** ressource baseret på et arbejdsområde med et Foundry-projekt, så hvert agentkørsel genererer spor.
- Tilføj **sporing på klientsiden** (forhåndsvisning) så din egen kode og agentkørslen deler det samme sporings-id.
- Forespørg telemetrien med **KQL**: seneste kørsler, percentiler for latenstid, fejlfrekvens, tokenforbrug og omkostninger.
- Tilknyt en **regel for løbende evaluering** (forhåndsvisning) så en stikprøve af live-svar scores automatisk, og se derefter resultaterne.
- Vid, hvad `azd ai agent monitor` gør (kun for hostede agenter) og hvor alarmer passer ind.

## Forudsætninger

- Lektion 1-3 gennemført; et Microsoft Foundry-projekt med en `gpt-5.1` implementering; `az login` gennemført.
- Python 3.12+ og `pip install -r requirements.txt` i roden af lageret samt
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Rettigheder til at oprette en Application Insights-ressource og et Log Analytics-arbejdsområde, **Log Analytics Reader**
  på dem for at køre forespørgsler samt **Foundry User** til projektets administrerede identitet (som evalueringsreglerne har brug for).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` og udfyld pladsholderne.

## 1. Forbind Application Insights med projektet

Opret et Log Analytics-arbejdsområde og en Application Insights-ressource baseret på et arbejdsområde, og forbind dem derefter:
Vælg i Foundry-portalen **Operate > Admin** (eller **Build > Agents > Traces**) og **Connect** en
Application Insights-ressource. Sporing på serversiden af prompter og hostede agenter sendes derefter automatisk;
du behøver ikke tilføje kode.

Portalen gør dette med ét klik. Hvis du vil bruge et script, skal du oprette ressourcerne med `az`, og derefter tilføje en projekt
forbindelse af kategorien `AppInsights` (forbindelsen er et underordnet element til projektet i ARM):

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

Angiv forbindelsesstrengen i `.env` som `APPLICATIONINSIGHTS_CONNECTION_STRING` og komponentens ARM-id som
`APPINSIGHTS_RESOURCE_ID`. Når du opretter App Insights-ressourcen, oprettes der også en *Failure Anomalies* smartdetektor
alarmregel i din ressourcegruppe; husk den, når du [rydder op](#clean-up).

## 2. Opret agenten, og udsend spor

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (sporing på klientsiden, **forhåndsvisning**) konfigurerer Azure Monitor-eksportøren, stiller tre
spørgsmål via projektets Responses-slutpunkt og udskriver et **sporings-id**. Anmodninger skal gå gennem
projektets slutpunkt med en `agent_reference`, ellers kan løbende evaluering ikke se dem.
Prompter og svar bliver **ikke** registreret, medmindre du angiver `--record-content`; brug kun dette under udvikling.
`--entra-auth` eksporterer med din Entra-identitet i stedet for forbindelsesstrengens nøgle (ikke verificeret live).

Det tager nogle minutter, før telemetrien vises i Application Insights. Vent én gang, og kør derefter forespørgslen. Umiddelbart efter at du
har forbundet Application Insights, kan det tage flere minutter, før tjenesten begynder at dirigere spor på serversiden dertil:
I livekontrollen sendte de første tre kørsler, der blev startet lige efter forbindelsen, kun spor på klientsiden, mens
senere kørsler sendte begge typer. Hvis sporene på serversiden mangler, kan du sende flere spørgsmål efter kort tids ventetid.

## 3. Forespørg telemetrien med KQL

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

Priserne ovenfor er pladsholdere; brug de aktuelle tal fra Foundrys prisside.
Agentens spor ender i tabellen `dependencies` . Felterne, som forespørgslerne bruger, blev alle observeret under en livekørsel:

| Felt i `customDimensions` | Betydning |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Hvilken agent og version der genererede sporet |
| `gen_ai.request.model`, `gen_ai.response.model` | Den ønskede model og den model, der svarede (svaret indeholder et datosuffiks) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Token pr. modelkald på `chat` spor |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Knyt et spor til en samtale eller et svar |

To ting overrasker folk:

- **Hver kørsel vises to gange.** Tjenesten udsender `invoke_agent <name>:<version>` og med sporing på klientsiden udsender
  din proces `invoke_agent <name>`. Tjenestesporet har `gen_ai.agent.version`; forespørgslerne for kørsler, volumen og
  fejl medtager kun dette, så hver kørsel tælles én gang.
- **Modelnavne har et datosuffiks** (for eksempel `gpt-5.1-2025-11-13`), så gruppér efter model, ikke efter implementeringsnavn.

Observeret under livekørslen (3 spørgsmål): `chat` p50 omkring 1,7 s, tjeneste `invoke_agent` p50 omkring 2,5 s og
266 input- plus 505 output-token. Fejlforespørgslen returnerede ingen rækker, fordi intet mislykkedes. Værktøjskalds
fejlforespørgsler (`execute_tool`) skrives på samme måde, men blev **ikke verificeret live**: demoagenten har ingen værktøjer.

## 4. Score liveaktivitet med løbende evaluering (forhåndsvisning)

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

Reglen udløses ved `responseCompleted`, udtager en procentdel af svarene som stikprøve (`--sampling-rate`) og begrænser omkostningerne med
`--max-hourly-runs` (tjenestens standard er 100 kørsler i timen). Hvert svar, der udtages som stikprøve, bliver én evaluerings
kørsel, der scores af evaluatorerne (standard: relevans, opgaveoverholdelse, vold). Brug en lav stikprøvefrekvens i reel
trafik. En `scheduled` variant (`--interval-hours`, `--max-traces`) scorer nylige spor efter en tidsplan; den er
**forhåndsvisning** og blev **ikke verificeret live**.

Live-resultat: Tre svar gav tre gennemførte kørsler. Den forespørgsel, der var uden for emnet, og som agenten korrekt
afviste, fik 1,0 i relevans og bestod ikke den tærskel. Det er en påmindelse om at læse fejl, før du
handler på dem: En afvisning kan være den rigtige adfærd.

**Hvilket API?** Kurset bruger `openai_client.evals.create` samt `project_client.evaluation_rules.create_or_update`
fordi det er det, Learn-dokumentationen om løbende evaluering beskriver i dag. OpenAI SDK udskriver en
`DeprecationWarning` om, at Evals API er udfaset, og Learn nævner den ikke. Kontrollér siden igen
før du bygger videre på dette; denne lektion gætter ikke på en erstatning.

## 5. Overvåg live-logfiler med `azd ai agent monitor`

For en **hostet** agent (lektion 4, 5 og 8) kan du streame containerlogfiler:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Det virker ikke for promptagenten i denne lektion. Flagene blev kontrolleret mod `azd ai agent monitor
--help` (azd agents 1.3.1) men kommandoen blev **ikke verificeret live**.

## 6. Alarmer og dashboardet (hvad nu)

Ikke verificeret live, bortset fra at oprettelse af Application Insights også opretter en *Failure Anomalies* alarmregel.
Foundrys **Build > Agents > Monitor** fanen viser tilbagevendende evalueringer, planlagt red teaming (forhåndsvisning)
og Evaluation Alerts (forhåndsvisning). Azure Monitor-alarmregler baseret på din egen KQL, (for eksempel en fejlfrekvens over
en tærskel) er næste trin; opret dem ud fra forespørgslerne i `kql_queries.py`.

## Hvad der er valideret

Valideret den 10. december 2026 med azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 og openai 3.63.0 mod et aktivt projekt:
oprettelse af ressourcerne, projektforbindelsen, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` og `errors` med det endelige filter på `gen_ai.agent.version`, kontrolleret
mod en rå optælling af begge slags spor; `trace`, `latency` og `tokens` under en tidligere kørsel),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) og oprydning.
Forespørgslen `errors` returnerede ingen rækker, fordi intet mislykkedes, så dens fejlsti blev ikke afprøvet live.
**Ikke verificeret live:** den planlagte regel, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
forespørgsler efter fejl i værktøjskald, alarmregler og portalvisninger. Offline-testene i
`tests/test_production_monitoring.py` kræver ikke netværk.

## Ryd op

Slet i denne rækkefølge. Først planlagte regler, så de holder op med at koste penge:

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

## Fejlfinding

| Symptom | Løsning |
|---|---|
| Forespørgsler returnerer ingen rækker | Vent nogle minutter efter kørslen; kontrollér tidsintervallet og `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Langsom maskine; angiv `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Evalueringskørsler ender som mislykkede | Kald agenten via projektets Responses-slutpunkt med en `agent_reference`. |
| Adgang til evalueringsregel afvises | Tildel projektets administrerede identitet **Foundry User** på Foundry-ressourcen. |
| Forespørgsel er forbudt | Tilføj **Log Analytics Reader** (og Privileged Monitoring Data Reader for beskyttede tabeller). |
| HTTP 429 fra forespørgsels-API'et | Hjælpefunktionen venter og prøver igen; reducér tidsintervallet. |
| Antallene ser fordoblede ud | Du tæller spor på både klientsiden og serversiden; filtrér på `gen_ai.agent.version`. |

## Kilder

- [Konfigurer sporing for Foundry-agenter](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Sporing på klientsiden (forhåndsvisning)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Løbende og planlagt evaluering (forhåndsvisning)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Dashboard til overvågning af agenter](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Næste trin

- Brug disse signaler til at forbedre agenten i [Lektion 9](../../../lesson-9-agent-optimizer).
- Sæt evalueringer som krav for udgivelser, og implementér sikkert i [Lektion 13](../../../lesson-13-agent-cicd).
- Planlæg tilbagevendende eller hændelsesudløste kørsler med [Lektion 10: rutiner](../lesson-10-routines/README.md) (forhåndsvisning).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->