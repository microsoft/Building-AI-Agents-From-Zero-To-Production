# Lektion 12: Övervaka agenter i produktion (spårning, KQL, kontinuerlig utvärdering)

> **Status:** kontrollerad 10 december 2026. Spårning på serversidan är allmänt tillgänglig; spårning på klientsidan
> spårning, kontinuerlig utvärdering och Evaluation Alerts är **(förhandsversion)**. Steg som kördes
> mot ett aktivt Microsoft Foundry-projekt listas i **Vad som har verifierats**.

[Lektion 3](../lesson-3-agent-evals/README.md) lärde dig att utvärdera en agent före lansering och
introducerade observerbarhet. Den här lektionen handlar om **efter lanseringen**: får reda på vad riktiga användare
upplever, hur snabbt och dyrt det är, och om kvaliteten försämras, utan att läsa loggar manuellt.

## Det här får du lära dig

- Ansluta en **Application Insights** resurs baserad på en arbetsyta till ett Foundry-projekt så att varje agentkörning genererar spårningar.
- Lägga till **spårning på klientsidan** (förhandsversion) så att din egen kod och agentkörningen delar ett spårnings-ID.
- Fråga telemetrin med **KQL**: senaste körningar, latenspercentiler, felfrekvens, tokenanvändning och kostnad.
- Koppla en **regel för kontinuerlig utvärdering** (förhandsversion) så att ett urval av aktiva svar poängsätts automatiskt och läs sedan poängen.
- Veta vad `azd ai agent monitor` gör (endast värdbaserade agenter) och var aviseringar passar in.

## Förutsättningar

- Lektion 1–3 klara; ett Microsoft Foundry-projekt med en `gpt-5.1` distribution; `az login` klart.
- Python 3.12+ och `pip install -r requirements.txt` i lagringsplatsens rot, plus
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Behörighet att skapa en Application Insights-resurs och en Log Analytics-arbetsyta, **Log Analytics Reader**
  för att köra frågor mot dem, samt **Foundry User** för projektets hanterade identitet (som utvärderingsreglerna kräver).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` och fyll i platshållarna.

## 1. Anslut Application Insights till projektet

Skapa en Log Analytics-arbetsyta och en Application Insights-resurs baserad på en arbetsyta och anslut den sedan:
välj i Foundry-portalen **Drift > Administration** (eller **Skapa > Agenter > Spårningar**) och **Anslut** en
Application Insights-resurs. Spårningar på serversidan för prompt- och värdbaserade agenter börjar då flöda automatiskt;
du behöver inte lägga till någon kod.

Portalen gör detta med ett enda klick. Om du vill skripta det skapar du resurserna med `az`och lägger sedan till en projekt
anslutning av kategorin `AppInsights` (anslutningen är underordnad projektet i ARM):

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

Lägg anslutningssträngen i `.env` som `APPLICATIONINSIGHTS_CONNECTION_STRING` och komponentens ARM-ID som
`APPINSIGHTS_RESOURCE_ID`. När du skapar App Insights-resursen skapas också en *Failure Anomalies* smartdetektor
aviseringsregel i resursgruppen; kom ihåg den i [Rensa upp](#clean-up).

## 2. Skapa agenten och generera spårningar

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (spårning på klientsidan, **förhandsversion**) konfigurerar Azure Monitor-exportören, ställer tre
frågor via projektets Responses-slutpunkt och skriver ut ett **spårnings-ID**. Begäranden måste gå via
projektets slutpunkt med en `agent_reference`, annars kan kontinuerlig utvärdering inte se dem.
Prompter och svar **registreras** inte om du inte skickar med `--record-content`; använd det endast under utveckling.
`--entra-auth` exporterar med din Entra-identitet i stället för nyckeln i anslutningssträngen (inte verifierat i en livekörning).

Det tar några minuter innan telemetrin visas i Application Insights. Vänta en gång och kör sedan en fråga. Strax efter att du
ansluter Application Insights kan det ta flera minuter innan tjänsten börjar dirigera spårningar på serversidan dit:
i livekontrollen skickade de tre första körningarna direkt efter anslutningen endast spårningar på klientsidan, medan
senare körningar skickade båda. Om spårningarna på serversidan saknas kan du skicka fler frågor efter en kort väntan.

## 3. Fråga telemetrin med KQL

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

Priserna ovan är platshållare; använd de aktuella värdena från Foundrys prissida.
Agentspårningar hamnar i `dependencies` tabellen. Fälten som frågorna använder, samtliga observerade i en livekörning:

| Fält i `customDimensions` | Betydelse |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Vilken agent och version som genererade spårningen |
| `gen_ai.request.model`, `gen_ai.response.model` | Modellen som efterfrågades och modellen som svarade (svaret har ett datum som suffix) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Token per modellanrop, på `chat` spårningar |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Koppla en spårning till en konversation eller ett svar |

Två saker som brukar överraska:

- **Varje körning visas två gånger.** Tjänsten genererar `invoke_agent <name>:<version>` och, med spårning på klientsidan,
  genererar processen `invoke_agent <name>`. Tjänstespårningen har `gen_ai.agent.version`; frågorna om körningar, volym och
  fel behåller endast den för att varje körning ska räknas en gång.
- **Modellnamn har ett datum som suffix** (till exempel `gpt-5.1-2025-11-13`), så gruppera efter modell, inte efter distributionsnamn.

Observerat i livekörningen (3 frågor): `chat` p50 cirka 1,7 s, tjänstens `invoke_agent` p50 cirka 2,5 s och
266 indatatoken plus 505 utdatatoken. Fel-frågan returnerade inga rader eftersom inget misslyckades. Frågor om verktygsanrops
fel (`execute_tool`) skrivs på samma sätt, men har **inte verifierats i en livekörning**: demonstrationsagenten har inga verktyg.

## 4. Poängsätt aktiv trafik med kontinuerlig utvärdering (förhandsversion)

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

Regeln utlöses vid `responseCompleted`, samplar en procentandel av svaren (`--sampling-rate`) och begränsar kostnaden med
`--max-hourly-runs` (tjänstens standard är 100 körningar i timmen). Varje samplat svar blir en utvärderings
körning som poängsätts av utvärderarna (standard: relevans, uppgiftsföljande, våld). Använd en låg samplingsfrekvens i verklig
trafik. En `scheduled` variant (`--interval-hours`, `--max-traces`) poängsätter nyligen gjorda spårningar enligt ett schema; den är
**en förhandsversion** och har **inte verifierats i en livekörning**.

Live-resultat: tre svar gav tre slutförda körningar. Den irrelevanta begäran som agenten korrekt
vägrade poängsattes med 1,0 i relevans och klarade inte tröskelvärdet. Det påminner om att läsa misslyckanden innan du
agerar utifrån dem: en vägran kan vara det rätta beteendet.

**Vilket API?** Kursen använder `openai_client.evals.create` plus `project_client.evaluation_rules.create_or_update`
eftersom det är vad Learn-sidan om kontinuerlig utvärdering dokumenterar i dag. OpenAI SDK skriver ut ett
`DeprecationWarning` om att Evals API är föråldrat, och Learn nämner det inte. Kontrollera sidan igen
innan du bygger vidare på detta; den här lektionen gissar inte på en ersättare.

## 5. Övervaka aktiva loggar med `azd ai agent monitor`

För en **värdbaserad** agent (lektion 4, 5 och 8) kan du strömma containerloggar:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Det fungerar inte för promptagenten i den här lektionen. Flaggorna kontrollerades mot `azd ai agent monitor
--help` (azd agents 1.3.1) men kommandot har **inte verifierats i en livekörning**.

## 6. Aviseringar och instrumentpanelen (vad du kan göra härnäst)

Inte verifierat i en livekörning, förutom att när Application Insights skapas skapas också en *Failure Anomalies* aviseringsregel.
Foundrys **Skapa > Agenter > Övervaka** flik visar återkommande utvärderingar, schemalagd red teaming (förhandsversion)
och Evaluation Alerts (förhandsversion). Azure Monitor-aviseringsregler baserade på egna KQL-frågor (till exempel felfrekvens över
en tröskel) är nästa steg; skapa dem utifrån frågorna i `kql_queries.py`.

## Vad som har verifierats

Verifierat 10 december 2026 med azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 och openai 3.63.0 mot ett aktivt projekt:
skapande av resurserna, projektanslutningen, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` och `errors` med det slutliga filtret på `gen_ai.agent.version`, kontrollerat
mot en rå räkning av båda typerna av spårningar; `trace`, `latency` och `tokens` i en tidigare körning),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) och rensning.
Frågan `errors` returnerade inga rader eftersom inget misslyckades, så dess felväg testades inte i en livekörning.
**Inte verifierat i en livekörning:** den schemalagda regeln, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
frågor om verktygsanropsfel, aviseringsregler och portalvyerna. De offline-tester som finns i
`tests/test_production_monitoring.py` kräver inget nätverk.

## Rensa upp

Ta bort i den här ordningen. Schemalagda regler först, så att de slutar medföra kostnader:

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

## Felsökning

| Symptom | Åtgärd |
|---|---|
| Frågor returnerar inga rader | Vänta några minuter efter körningen; kontrollera tidsfönstret och `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Långsam dator; ställ in `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Utvärderingskörningar avslutas som misslyckade | Anropa agenten via projektets Responses-slutpunkt med en `agent_reference`. |
| Utvärderingsregeln nekas | Ge projektets hanterade identitet **Foundry User** på Foundry-resursen. |
| Frågan är förbjuden | Lägg till **Log Analytics Reader** (och Privileged Monitoring Data Reader för skyddade tabeller). |
| HTTP 429 från fråge-API:t | Hjälpfunktionen väntar och försöker igen; minska tidsfönstret. |
| Antalen verkar dubblerade | Du räknar både klient- och tjänstespårningar; filtrera på `gen_ai.agent.version`. |

## Källor

- [Konfigurera spårning för Foundry-agenter](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Spårning på klientsidan (förhandsversion)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Kontinuerlig och schemalagd utvärdering (förhandsversion)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Instrumentpanel för agentövervakning](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Nästa steg

- Använd de här signalerna för att förbättra agenten i [Lektion 9](../../../lesson-9-agent-optimizer).
- Styr releaser med utvärderingar och leverera säkert i [Lektion 13](../../../lesson-13-agent-cicd).
- Schemalägg återkommande eller händelsestyrda körningar med [Lektion 10: rutiner](../lesson-10-routines/README.md) (förhandsversion).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->