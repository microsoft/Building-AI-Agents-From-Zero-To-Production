# Lektion 12: Övervaka agenter i produktion (spårning, KQL, kontinuerlig utvärdering)

> **Status:** kontrollerat 10 december 2026. Spårning på serversidan är allmänt tillgänglig; spårning på klientsidan
> spårning, kontinuerlig utvärdering och Evaluation Alerts är **(förhandsversion)**. Steg som har körts
> mot ett aktivt Microsoft Foundry-projekt listas i **Vad som har verifierats**.

[Lektion 3](../lesson-3-agent-evals/README.md) lärde dig att utvärdera en agent före lanseringen och
introducerade observerbarhet. Den här lektionen handlar om **efter lanseringen**: får reda på vad verkliga användare
upplever, hur snabbt och hur mycket det kostar samt om kvaliteten försämras, utan att läsa loggar manuellt.

## Det här får du lära dig

- Ansluta en arbetsytebaserad **Application Insights** resurs till ett Foundry-projekt så att varje agentkörning genererar spårningar.
- Lägga till **spårning på klientsidan** (förhandsversion) så att din egen kod och agentkörningen delar ett spårnings-ID.
- Fråga telemetrin med **KQL**: senaste körningar, latenspercentiler, felfrekvens, tokenanvändning och kostnad.
- Koppla en regel för **kontinuerlig utvärdering** (förhandsversion) så att ett urval av aktiva svar poängsätts automatiskt, och läs sedan poängen.
- Förstå vad `azd ai agent monitor` gör (endast värdbaserade agenter) och vilken roll aviseringar spelar.

## Förutsättningar

- Lektion 1–3 genomförda; ett Microsoft Foundry-projekt med en `gpt-5.1` distribution; `az login` genomförd.
- Python 3.12+ och `pip install -r requirements.txt` i lagringsplatsens rotkatalog, samt
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Behörighet att skapa en Application Insights-resurs och en Log Analytics-arbetsyta, **Log Analytics Reader**
  på dem för att köra frågor, och **Foundry User** för projektets hanterade identitet (som krävs för utvärderingsregler).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` och fyll i platshållarna.

## 1. Ansluta Application Insights till projektet

Skapa en Log Analytics-arbetsyta och en arbetsytebaserad Application Insights-resurs och anslut dem sedan:
välj **Drift > Administration** (eller **Skapa > Agenter > Spårningar**) och **Anslut** en
Application Insights-resurs i Foundry-portalen. Spårningar på serversidan för prompt- och värdbaserade agenter flödar sedan automatiskt;
du behöver inte lägga till någon kod.

Portalen gör detta med ett klick. Om du vill skripta det skapar du resurserna med `az`, och lägger sedan till en projekt
anslutning av kategorin `AppInsights` (anslutningen är en underordnad resurs till projektet i ARM):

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

Lägg in anslutningssträngen i `.env` som `APPLICATIONINSIGHTS_CONNECTION_STRING` och komponentens ARM-ID som
`APPINSIGHTS_RESOURCE_ID`. När du skapar App Insights-resursen skapas även en *Avvikelse för fel* smartaviseringsregel
i din resursgrupp; kom ihåg den när du [städar upp](#clean-up).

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
frågor via projektets Responses-slutpunkt och skriver ut ett **spårnings-ID**. Begäranden måste gå via projektets
slutpunkt med en `agent_reference`, annars kan kontinuerlig utvärdering inte se dem.
Prompter och svar **spelas inte** in om du inte skickar med `--record-content`; använd det bara under utveckling.
`--entra-auth` exporterar med din Entra-identitet i stället för nyckeln från anslutningssträngen (inte verifierat i en aktiv miljö).

Det tar några minuter innan telemetrin visas i Application Insights. Vänta en gång och kör sedan en fråga. Direkt efter att du
anslutit Application Insights kan det ta flera minuter innan tjänsten börjar dirigera spårningar på serversidan dit:
i den aktiva kontrollen skickades de första tre körningarna direkt efter anslutningen och genererade bara spårningar på klientsidan, medan
senare körningar genererade båda typerna. Om spårningarna på serversidan saknas kan du skicka fler frågor efter en kort väntan.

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

Priserna ovan är platshållare; använd de aktuella siffrorna från Foundrys prissida.
Agenternas spårningar hamnar i tabellen `dependencies` . Fälten som frågorna använder, alla observerade under en aktiv körning:

| Fält i `customDimensions` | Betydelse |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Vilken agent och version som genererade spårningen |
| `gen_ai.request.model`, `gen_ai.response.model` | Begärd modell och modellen som svarade (svaret innehåller ett datumssuffix) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Token per modellanrop, på `chat` spårningar |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Koppla en spårning till en konversation eller ett svar |

Två saker brukar överraska:

- **Varje körning visas två gånger.** Tjänsten genererar `invoke_agent <name>:<version>` och, med spårning på klientsidan,
  genererar din process `invoke_agent <name>`. Tjänstens spårning har `gen_ai.agent.version`; frågorna om körningar, volym och
  fel använder bara den så att varje körning räknas en gång.
- **Modellnamn har ett datumssuffix** (till exempel `gpt-5.1-2025-11-13`), så gruppera efter modell, inte efter distributionsnamn.

Observerat under den aktiva körningen (3 frågor): `chat` p50 cirka 1,7 s, tjänstens `invoke_agent` p50 cirka 2,5 s och
266 inmatningstoken plus 505 utmatningstoken. Felresultatet innehöll inga rader eftersom inget misslyckades. Frågor om verktygsanrops
fel (`execute_tool`) skrivs på samma sätt men har **inte verifierats i en aktiv miljö**: demonstrationsagenten har inga verktyg.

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
`--max-hourly-runs` (tjänstens standardinställning är 100 körningar i timmen). Varje samplat svar blir en utvärderings
körning som poängsätts av utvärderarna (standard: relevans, uppgiftsföljsamhet, våld). Använd en låg samplingsfrekvens i verklig
trafik. En `scheduled` variant (`--interval-hours`, `--max-traces`) poängsätter nyligen skapade spårningar enligt ett schema; funktionen är
**i förhandsversion** och har **inte verifierats i en aktiv miljö**.

Aktivt resultat: tre svar gav tre slutförda körningar. Den irrelevanta begäran som agenten korrekt
avvisade fick 1,0 i relevans och klarade inte den tröskeln. Det är en påminnelse om att läsa misslyckanden innan du
agerar utifrån dem: en avvisning kan vara rätt beteende.

**Vilket API?** Kursen använder `openai_client.evals.create` plus `project_client.evaluation_rules.create_or_update`
eftersom det är vad Learn-sidan om kontinuerlig utvärdering dokumenterar i dag. OpenAI SDK skriver ut ett
`DeprecationWarning` om att Evals API är föråldrat, och Learn nämner det inte. Kontrollera sidan igen
innan du bygger vidare på detta; den här lektionen gissar inte på någon ersättning.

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
--help` (azd agents 1.3.1) men kommandot har **inte verifierats i en aktiv miljö**.

## 6. Aviseringar och instrumentpanelen (nästa steg)

Inte verifierat i en aktiv miljö, förutom att Application Insights även skapar en regel för *Avvikelse för fel* .
Fliken **Skapa > Agenter > Övervaka** i Foundry visar återkommande utvärderingar, schemalagd red teaming (förhandsversion)
och Evaluation Alerts (förhandsversion). Azure Monitor-aviseringar baserade på din egen KQL (till exempel en felfrekvens över
en tröskel) är nästa steg; skapa dem utifrån frågorna i `kql_queries.py`.

## Vad som har verifierats

Verifierat 10 december 2026 med azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 och openai 3.63.0, mot ett aktivt projekt:
skapandet av resurserna, projektanslutningen, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` och `errors` med det slutliga filtret på `gen_ai.agent.version`, kontrollerat
mot en rå räkning av båda typerna av spårningar; `trace`, `latency` och `tokens` under en tidigare körning),
`create_evaluation_rule.py` (utvärderare, kontinuerlig, lista, resultat, pausa, återuppta, ta bort) och rensa upp.
Frågan `errors` returnerade inga rader eftersom inget misslyckades, så felhanteringen testades inte i en aktiv miljö.
**Inte verifierat i en aktiv miljö:** den schemalagda regeln, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
frågor om verktygsanropsfel, aviseringsregler och portalvyer. De offlinebaserade testerna i
`tests/test_production_monitoring.py` kräver inget nätverk.

## Rensa upp

Ta bort i den här ordningen. Börja med schemalagda regler så att de slutar medföra kostnader:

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
| Frågor returnerar inga rader | Vänta några minuter efter körningen; kontrollera tidsintervallet och `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Långsam dator; ange `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Utvärderingskörningar slutar som misslyckade | Anropa agenten via projektets Responses-slutpunkt med en `agent_reference`. |
| Utvärderingsregeln nekas | Ge projektets hanterade identitet rollen **Foundry User** för Foundry-resursen. |
| Frågan nekas | Lägg till **Log Analytics Reader** (och Privileged Monitoring Data Reader för skyddade tabeller). |
| HTTP 429 från fråge-API:t | Hjälpfunktionen väntar och försöker igen; minska tidsintervallet. |
| Antalen verkar dubblerade | Du räknar både klient- och tjänstespårningar; filtrera på `gen_ai.agent.version`. |

## Källor

- [Konfigurera spårning för Foundry-agenter](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Spårning på klientsidan (förhandsversion)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Kontinuerlig och schemalagd utvärdering (förhandsversion)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Instrumentpanel för agentövervakning](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Nästa steg

- Använd dessa signaler för att förbättra agenten i [Lektion 9](../../../lesson-9-agent-optimizer).
- Kvalitetssäkra releaser med utvärderingar och lansera säkert i [Lektion 13](../../../lesson-13-agent-cicd).
- Schemalägg återkommande eller händelsestyrda körningar med [Lektion 10: rutiner](../lesson-10-routines/README.md) (förhandsversion).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->