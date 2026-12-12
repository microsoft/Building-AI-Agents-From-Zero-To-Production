# Leksjon 12: Overvåk agenter i produksjon (sporing, KQL, kontinuerlig evaluering)

> **Status:** kontrollert 10. desember 2026. Sporing på serversiden er generelt tilgjengelig; sporing på klientsiden
> sporing, kontinuerlig evaluering og Evaluation Alerts er **(forhåndsvisning)**. Trinn som ble kjørt
> mot et aktivt Microsoft Foundry-prosjekt, er oppført under **Hva som er validert**.

[Leksjon 3](../lesson-3-agent-evals/README.md) lærte deg å evaluere en agent før lansering og
introduserte observerbarhet. Denne leksjonen handler om **etter lansering**: finner ut hva ekte brukere
opplever, hvor raskt og hvor kostbart det er, og om kvaliteten svekkes, uten å lese logger manuelt.

## Dette lærer du

- Koble en arbeidsområdebasert **Application Insights** -ressurs til et Foundry-prosjekt, slik at hver agentkjøring genererer spor.
- Legg til **sporing på klientsiden** (forhåndsvisning) slik at din egen kode og agentkjøringen deler én sporings-ID.
- Spør etter telemetridataene med **KQL**: for nylige kjøringer, latenspersentiler, feilrate, tokenbruk og kostnader.
- Knytt til en regel for **kontinuerlig evaluering** (forhåndsvisning) slik at et utvalg av aktive svar vurderes automatisk, og les deretter resultatene.
- Vit hva `azd ai agent monitor` gjør (bare vertsbaserte agenter) og hvor varsler passer inn.

## Forutsetninger

- Leksjon 1–3 fullført; et Microsoft Foundry-prosjekt med en `gpt-5.1` distribusjon; `az login` fullført.
- Python 3.12+ og `pip install -r requirements.txt` i rotmappen til repositoriet, samt
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Rettigheter til å opprette en Application Insights-ressurs og et Log Analytics-arbeidsområde, **Log Analytics Reader**
  på dem for å kjøre spørringer, og **Foundry User** for prosjektets administrerte identitet (som evalueringsreglene trenger).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` og fylle ut plassholderne.

## 1. Koble Application Insights til prosjektet

Opprett et Log Analytics-arbeidsområde og en arbeidsområdebasert Application Insights-ressurs, og koble dem deretter til:
Velg følgende i Foundry-portalen: **Drift > Administrasjon** (eller **Bygg > Agenter > Spor**) og **Koble til** en
Application Insights-ressurs. Spor på serversiden for ledetekst- og vertsbaserte agenter sendes deretter automatisk;
du trenger ikke å legge til kode.

Portalen gjør dette med ett klikk. Hvis du vil bruke skript, oppretter du ressursene med `az`, og legger deretter til en prosjekt
tilkobling av kategorien `AppInsights` (tilkoblingen er et underordnet objekt av prosjektet i ARM):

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

Legg tilkoblingsstrengen i `.env` som `APPLICATIONINSIGHTS_CONNECTION_STRING` og ressursens ARM-ID som
`APPINSIGHTS_RESOURCE_ID`. Når du oppretter App Insights-ressursen, opprettes også en *Failure Anomalies* smartdetektor
varslingsregel i ressursgruppen. Husk den når du [rydder opp](#clean-up).

## 2. Opprett agenten og generer spor

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (sporing på klientsiden, **forhåndsvisning**) konfigurerer Azure Monitor-eksportøren, stiller tre
spørsmål via prosjektets Responses-endepunkt og skriver ut en **sporings-ID**. Forespørsler må gå via
prosjektendepunktet med en `agent_reference`, ellers kan ikke kontinuerlig evaluering se dem.
Ledetekster og svar **blir ikke** registrert med mindre du oppgir `--record-content`. Bruk dette bare under utvikling.
`--entra-auth` eksporterer med Entra-identiteten din i stedet for nøkkelen i tilkoblingsstrengen (ikke verifisert i en aktiv kjøring).

Det tar noen minutter før telemetridataene vises i Application Insights. Vent litt, og kjør deretter spørringen. Rett etter at du
kobler til Application Insights, kan det ta flere minutter før tjenesten begynner å sende spor på serversiden dit:
i den aktive kontrollen sendte de tre første kjøringene etter tilkoblingen bare spor på klientsiden, mens
senere kjøringer sendte begge typer. Hvis sporene på serversiden mangler, sender du flere spørsmål etter en kort ventetid.

## 3. Spør etter telemetridataene med KQL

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

Prisene ovenfor er plassholdere. Bruk de gjeldende tallene fra Foundry-prissiden.
Agentens spor havner i `dependencies` -tabellen. Feltene som brukes i spørringene, ble alle observert i en aktiv kjøring:

| Felt i `customDimensions` | Betydning |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Hvilken agent og versjon som opprettet sporet |
| `gen_ai.request.model`, `gen_ai.response.model` | Modellen det ble bedt om, og modellen som svarte (svaret har et datosuffiks) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokener per modellkall, på `chat` spor |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Koble et spor til en samtale eller et svar |

To ting som overrasker folk:

- **Hver kjøring vises to ganger.** Tjenesten genererer `invoke_agent <name>:<version>` og, med sporing på klientsiden,
  genererer prosessen din `invoke_agent <name>`. Tjenestesporet har `gen_ai.agent.version`. Spørringene for kjøringer, volum og
  feil beholder bare dette sporet, slik at hver kjøring telles én gang.
- **Modellnavn har et datosuffiks** (for eksempel `gpt-5.1-2025-11-13`), så grupper etter modell, ikke etter distribusjonsnavn.

Observert i den aktive kjøringen (3 spørsmål): `chat` p50 på omtrent 1,7 s, tjeneste `invoke_agent` p50 på omtrent 2,5 s, og
266 inndatatokener pluss 505 utdatatokener. Feilspørringen returnerte ingen rader fordi ingenting mislyktes. Spørringer for verktøykall
for feil (`execute_tool`) skrives på samme måte, men ble **ikke verifisert i en aktiv kjøring**: demonstrasjonsagenten har ingen verktøy.

## 4. Vurder aktiv trafikk med kontinuerlig evaluering (forhåndsvisning)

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

Regelen utløses på `responseCompleted`, tar et utvalg av en prosentandel av svarene (`--sampling-rate`) og begrenser kostnadene med
`--max-hourly-runs` (standardgrensen for tjenesten er 100 kjøringer i timen). Hvert svar i utvalget blir én evaluerings
kjøring som vurderes av evaluatorene (standard: relevans, oppgaveetterlevelse, vold). Bruk en lav utvalgsrate i reell
trafikk. En `scheduled` variant (`--interval-hours`, `--max-traces`) vurderer nylige spor etter en tidsplan; den er
**en forhåndsvisning** og ble **ikke verifisert i en aktiv kjøring**.

Resultat fra aktiv kjøring: Tre svar ga tre fullførte kjøringer. Den irrelevante forespørselen som agenten korrekt
avviste, fikk 1,0 i relevans og besto ikke denne terskelen. Det minner oss om å lese feilene før du
handler på dem: En avvisning kan være riktig atferd.

**Hvilket API?** Kurset bruker `openai_client.evals.create` pluss `project_client.evaluation_rules.create_or_update`
fordi det er det Learn-dokumentasjonen for kontinuerlig evaluering beskriver i dag. OpenAI SDK skriver ut en
`DeprecationWarning` melding om at Evals API er avviklet, og Learn nevner det ikke. Sjekk siden på nytt
før du bygger videre på dette; denne leksjonen gjetter ikke på en erstatning.

## 5. Følg aktive logger med `azd ai agent monitor`

For en **vertsbasert** agent (leksjon 4, 5 og 8) kan du strømme beholderlogger:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Dette fungerer ikke for ledetekstagenten i denne leksjonen. Flaggene ble kontrollert mot `azd ai agent monitor
--help` (azd agents 1.3.1) men kommandoen ble **ikke verifisert i en aktiv kjøring**.

## 6. Varsler og instrumentbordet (hva nå)

Ikke verifisert i en aktiv kjøring, bortsett fra at oppretting av Application Insights også oppretter en *Failure Anomalies* varslingsregel.
Foundry-fanen **Bygg > Agenter > Overvåk** viser gjentakende evalueringer, planlagt red-teaming (forhåndsvisning)
og Evaluation Alerts (forhåndsvisning). Azure Monitor-varslingsregler basert på dine egne KQL-spørringer (for eksempel en feilrate over
en terskel) er neste trinn. Opprett dem fra spørringene under `kql_queries.py`.

## Hva som er validert

Validert 10. desember 2026 med azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 og openai 3.63.0, mot et aktivt prosjekt:
oppretting av ressursene, prosjekttilkoblingen, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` og `errors` med det endelige filteret på `gen_ai.agent.version`, kontrollert
mot en rå opptelling av begge sportypene; `trace`, `latency` og `tokens` i en tidligere kjøring),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) og opprydding.
Spørringen `errors` returnerte ingen rader fordi ingenting mislyktes, så feilbanen ble ikke testet i en aktiv kjøring.
**Ikke verifisert i en aktiv kjøring:** den planlagte regelen, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
spørringer for verktøykallfeil, varslingsregler og portalvisningene. De frakoblede testene i
`tests/test_production_monitoring.py` krever ikke nettverk.

## Rydd opp

Slett i denne rekkefølgen. Planlagte regler først, slik at de slutter å påløpe kostnader:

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

## Feilsøking

| Symptom | Løsning |
|---|---|
| Spørringene returnerer ingen rader | Vent noen minutter etter kjøringen. Kontroller tidsintervallet og `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Treg maskin; angi `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Evalueringskjøringer avsluttes med feil | Kall agenten via prosjektets Responses-endepunkt med en `agent_reference`. |
| Evalueringsregelen blir avvist | Gi prosjektets administrerte identitet rollen **Foundry User** på Foundry-ressursen. |
| Spørringen er forbudt | Legg til **Log Analytics Reader** (og Privileged Monitoring Data Reader for beskyttede tabeller). |
| HTTP 429 fra spørrings-API-et | Hjelpefunksjonen venter før den prøver på nytt. Reduser tidsintervallet. |
| Antallet ser doblet ut | Du teller både spor fra klienten og tjenesten; filtrer på `gen_ai.agent.version`. |

## Kilder

- [Konfigurer sporing for Foundry-agenter](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Sporing på klientsiden (forhåndsvisning)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Kontinuerlig og planlagt evaluering (forhåndsvisning)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Instrumentbord for agentovervåking](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Neste trinn

- Bruk disse signalene til å forbedre agenten i [Leksjon 9](../../../lesson-9-agent-optimizer).
- Sett evalueringer som krav før utgivelser, og distribuer trygt i [Leksjon 13](../../../lesson-13-agent-cicd).
- Planlegg gjentakende eller hendelsesutløste kjøringer med [Leksjon 10: rutiner](../lesson-10-routines/README.md) (forhåndsvisning).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->