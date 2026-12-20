# Leksjon 12: Overvåk agenter i produksjon (sporing, KQL, kontinuerlig evaluering)

> **Status:** kontrollert 10. desember 2026. Sporing på serversiden er generelt tilgjengelig; sporing på klientsiden
> sporing, kontinuerlig evaluering og evalueringsvarsler er **(forhåndsversjon)**. Trinn som ble kjørt
> mot et aktivt Microsoft Foundry-prosjekt, er oppført i **Dette er validert**.

[Leksjon 3](../lesson-3-agent-evals/README.md) lærte deg å evaluere en agent før lansering og
introduserte observerbarhet. Denne leksjonen handler om **etter lansering**: du finner ut hva faktiske brukere
opplever, hvor raskt og kostbart det er, og om kvaliteten svekkes, uten å lese logger manuelt.

## Dette lærer du

- Koble en **Application Insights-ressurs** basert på et arbeidsområde, til et Foundry-prosjekt, slik at hver agentkjøring genererer spor.
- Legg til **sporing på klientsiden** (forhåndsversjon) slik at din egen kode og agentkjøringen deler én sporings-ID.
- Spørr i telemetrien med **KQL**: for nylige kjøringer, latenspersentiler, feilrate, tokenbruk og kostnader.
- Knytt en **regel for kontinuerlig evaluering** (forhåndsversjon) til prosjektet, slik at et utvalg av aktive svar poengsettes automatisk, og les deretter av poengene.
- Vit hva `azd ai agent monitor` gjør (bare for vertsbaserte agenter) og hvor varsler passer inn.

## Forutsetninger

- Leksjon 1–3 fullført; et Microsoft Foundry-prosjekt med en `gpt-5.1` distribusjon; `az login` fullført.
- Python 3.12+ og `pip install -r requirements.txt` i roten av repositoriet, samt
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- rettigheter til å opprette en Application Insights-ressurs og et Log Analytics-arbeidsområde, **Log Analytics Reader**
  for å kjøre spørringer på dem, og **Foundry User** for prosjektets administrerte identitet (som evalueringsreglene trenger).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` og fylle ut plassholderne.

## 1. Koble Application Insights til prosjektet

Opprett et Log Analytics-arbeidsområde og en Application Insights-ressurs basert på et arbeidsområde, og koble dem deretter til:
Velg **Drift > Administrasjon** (eller **Bygg > Agenter > Spor**) og **Koble til** en
Application Insights-ressurs i Foundry-portalen. Serversidespor for ledetekst- og vertsbaserte agenter sendes deretter automatisk;
du trenger ikke å legge til kode.

Portalen gjør dette med ett klikk. Hvis du vil bruke skript, oppretter du ressursene med `az`, og legger deretter til en prosjekt
tilkobling i kategorien `AppInsights` (tilkoblingen er et underordnet element av prosjektet i ARM):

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

Legg tilkoblingsstrengen i `.env` som `APPLICATIONINSIGHTS_CONNECTION_STRING` og komponentens ARM-ID som
`APPINSIGHTS_RESOURCE_ID`. Når du oppretter App Insights-ressursen, opprettes også en smartvarslingsregel for *feilanomalier* i ressursgruppen. Husk dette under
Opprydding [Rydd opp](#clean-up).

## 2. Opprett agenten og generer spor

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (sporing på klientsiden, **forhåndsversjon**) konfigurerer Azure Monitor-eksportøren, stiller tre
spørsmål gjennom prosjektets Responses-endepunkt og skriver ut en **sporings-ID**. Forespørsler må gå gjennom prosjektets
endepunkt med en `agent_reference`, ellers kan ikke kontinuerlig evaluering se dem.
Ledetekster og svar blir **ikke** registrert med mindre du sender inn `--record-content`. Bruk dette bare under utvikling.
`--entra-auth` eksporterer med Entra-identiteten din i stedet for nøkkelen fra tilkoblingsstrengen (ikke verifisert direkte).

Det tar noen minutter før telemetrien vises i Application Insights. Vent litt, og kjør deretter spørringen. Rett etter at du
kobler til Application Insights, kan det ta flere minutter før tjenesten begynner å rute serversidespenn til den:
i den direkte kontrollen ga de tre første kjøringene, som ble sendt rett etter tilkoblingen, bare klientsidespenn, mens
senere kjøringer ga begge typer. Hvis serversidespennene mangler, kan du sende flere spørsmål etter en kort ventetid.

## 3. Spørr telemetrien med KQL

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

Prisene ovenfor er plassholdere; bruk de gjeldende tallene fra Foundry-prissiden.
Agent-spenn havner i `dependencies` tabellen. Feltene som brukes i spørringene, ble alle observert i en direkte kjøring:

| Felt i `customDimensions` | Betydning |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Hvilken agent og versjon som genererte spennet |
| `gen_ai.request.model`, `gen_ai.response.model` | Modellen det ble bedt om, og modellen som svarte (svaret har et datosuffiks) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Token per modellkall, på `chat` spenn |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Koble et spor til en samtale eller et svar |

To ting som ofte overrasker:

- **Hver kjøring vises to ganger..** Tjenesten sender ut `invoke_agent <name>:<version>` og, med sporing på klientsiden,
  sender prosessen din ut `invoke_agent <name>`. Tjenestespennet har `gen_ai.agent.version`. Spørringene for kjøringer, volum og
  feil bruker bare dette, slik at hver kjøring telles én gang.
- **Modellnavn har datosuffiks** (for eksempel `gpt-5.1-2025-11-13`), så grupper etter modell, ikke etter distribusjonsnavn.

Observert i den direkte kjøringen (3 spørsmål): `chat` p50 på omtrent 1,7 s, tjeneste `invoke_agent` p50 på omtrent 2,5 s, og
266 inndatatokener pluss 505 utdatatokener. Feilspørringen ga ingen rader fordi ingenting mislyktes. Spørringer etter verktøykall
for feil (`execute_tool`) skrives på samme måte, men ble **ikke verifisert direkte**: demonstrasjonsagenten har ingen verktøy.

## 4. Poengsett aktiv trafikk med kontinuerlig evaluering (forhåndsversjon)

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

Regelen utløses ved `responseCompleted`, tar et utvalg av en prosentandel av svarene (`--sampling-rate`) og setter en kostnadsgrense med
`--max-hourly-runs` (tjenestens standard er 100 kjøringer i timen). Hvert svar som tas med i utvalget, blir én evaluerings
kjøring som poengsettes av evaluatorene (standard: relevans, oppgaveetterlevelse, vold). Bruk en lav utvalgsrate for faktisk
trafikk. En `scheduled` variant (`--interval-hours`, `--max-traces`) poengsetter nylige spor etter en tidsplan; den er
**en forhåndsversjon** og ble **ikke verifisert direkte**.

Direkte resultat: tre svar ga tre fullførte kjøringer. Den irrelevante forespørselen som agenten avviste på riktig måte,
fikk 1,0 i relevans og falt under terskelen. Det minner oss på å lese feil før du
handler på dem: Det kan være riktig å avvise.

**Hvilket API?** Kurset bruker `openai_client.evals.create` pluss `project_client.evaluation_rules.create_or_update`
fordi det er dette dokumentasjonen for kontinuerlig evaluering i Learn beskriver i dag. OpenAI SDK skriver ut en
`DeprecationWarning` om at Evals API er avviklet, og Learn nevner det ikke. Kontroller siden på nytt
før du bygger videre på dette; denne leksjonen gjetter ikke på en erstatning.

## 5. Følg aktive logger med `azd ai agent monitor`

For en **vertsbasert** agent (leksjon 4, 5 og 8) kan du strømme containerlogger:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Dette fungerer ikke for ledetekstagenten i denne leksjonen. Flaggene ble kontrollert mot `azd ai agent monitor
--help` (azd agents 1.3.1) men kommandoen ble **ikke verifisert direkte**.

## 6. Varsler og instrumentbordet (hva nå)

Ikke verifisert direkte, bortsett fra at oppretting av Application Insights også oppretter en regel for *feilanomalier* .
Foundry-fanen **Bygg > Agenter > Overvåk** viser gjentakende evalueringer, planlagt red teaming (forhåndsversjon)
og evalueringsvarsler (forhåndsversjon). Azure Monitor-varslingsregler basert på dine egne KQL-spørringer, (for eksempel en feilrate over
en terskel,) er neste steg. Opprett dem ut fra spørringene i `kql_queries.py`.

## Dette er validert

Validert 10. desember 2026 med azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 og openai 3.63.0, mot et aktivt prosjekt:
oppretting av ressursene, prosjekttilkoblingen, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` og `errors` med det endelige filteret på `gen_ai.agent.version`, kontrollert
mot en rå opptelling av begge typer spenn; `trace`, `latency` og `tokens` i en tidligere kjøring),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) og opprydding.
Spørringen `errors` ga ingen rader fordi ingenting mislyktes, så feilbanen ble ikke utøvd direkte.
**Ikke verifisert direkte:** den planlagte regelen, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
spørringer etter feil i verktøykall, varslingsregler og portalvisningene. Frakoblede tester i
`tests/test_production_monitoring.py` krever ikke nettverk.

<a id="clean-up"></a>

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
| Spørringer gir ingen rader | Vent noen minutter etter kjøringen; kontroller tidsvinduet og `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Treg maskin; angi `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Evalueringskjøringer avsluttes som mislykket | Kall agenten gjennom prosjektets Responses-endepunkt med en `agent_reference`. |
| Tilgang til evalueringsregel avslås | Gi prosjektets administrerte identitet rollen **Foundry User** på Foundry-ressursen. |
| Spørring er forbudt | Legg til **Log Analytics Reader** (og Privileged Monitoring Data Reader for beskyttede tabeller). |
| HTTP 429 fra spørrings-API-et | Hjelpefunksjonen venter og prøver på nytt; reduser tidsvinduet. |
| Antallet ser dobbelt ut | Du teller både klient- og tjenestespenn; filtrer på `gen_ai.agent.version`. |

## Kilder

- [Konfigurer sporing for Foundry-agenter](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Sporing på klientsiden (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Kontinuerlig og planlagt evaluering (forhåndsversjon)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Instrumentbord for agentovervåking](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Neste steg

- Bruk disse signalene til å forbedre agenten i [Leksjon 9](../../../lesson-9-agent-optimizer).
- Sett evalueringer som krav for utgivelser, og distribuer trygt i [Leksjon 13](../../../lesson-13-agent-cicd).
- Planlegg gjentakende eller hendelsesstyrte kjøringer med [Leksjon 10: rutiner](../lesson-10-routines/README.md) (forhåndsversjon).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->