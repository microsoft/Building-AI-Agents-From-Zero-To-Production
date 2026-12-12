# Leksjon 10: Kjør agenter etter en tidsplan eller ved en hendelse med rutiner (forhåndsversjon)

> **Forhåndsversjon.** Rutiner og `azd ai routine` utvidelsen er i forhåndsversjon og kan endres. Denne leksjonen ble kontrollert mot Microsoft Learn og den aktive tjenesten 10. desember 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Til nå har du startet hver agentkjøring selv. En **rutine** forteller Microsoft Foundry at en agent skal kalles for deg når en utløser aktiveres: på et bestemt tidspunkt, etter en cron-tidsplan eller når en hendelse inntreffer. I denne leksjonen bygger du en liten «standup-oppsummeringsagent», kjører den fra en engangsrutine og en cron-rutine, undersøker kjøringene og sletter alt.

## Hva som er validert

| Del | Status |
|------|--------|
| Offline-tester (`tests/test_routines.py`): YAML-skjema, minste cron-intervall, hjelpefunksjoner, README-kommandoer, ingen identifikatorer | Bestått lokalt; CI kjører testene ved hver pull-forespørsel |
| Oppretting av agenten og rutinene med Python SDK; en engangsrutine og en `*/5` cron-rutine ble begge utløst og fullført; `enable`, `disable`, `dispatch`, `list`, `delete` | Livekjøring 10. desember 2026 |
| `azd ai routine create --file`, `show`, `delete` | Livekjøring. `list` returnerte «Ingen rutiner funnet» selv om det fantes rutiner; bruk SDK-en `list` (se [Feilsøking](#troubleshooting)) |
| Lese agentens svar for en rutinekjøring | **Ikke verifisert.** Kjøringsposten gir en `response_id`, men henting fra Responses API returnerte 404 i testen vår |
| Hendelsesutløsere (`github_issue`Teams `custom`) | **Ikke kjørt.** De krever en GitHub- eller Teams-tilkobling; de er bare omtalt ut fra Learn |
| `azd ai routine update`, og `create` med `--trigger/--at/--time-zone` flagg | **Ikke kjørt live** |

## Læringsmål

- Forklare hva en rutine er, og hva den ikke er.
- Velge en utløser (engang, gjentakende, hendelse) og respektere begrensningene.
- Skrive en rutine som en YAML-fil eller opprette den fra kommandolinjen eller med Python.
- Lese kjøringshistorikken, sette en rutine på pause og **slette den** slik at den slutter å bruke tokens.

## Forutsetninger

- Leksjon 1–2 (en prompt-agent) og, for det vertsbaserte tilfellet, [Leksjon 4](../lesson-4-agentdeployment/README.md) og [Leksjon 5](../lesson-5-hosted-agents-production/README.md).
- Et Microsoft Foundry-prosjekt med en `gpt-5.1` distribusjon i en [støttet region](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (ikke UK West, Switzerland West, Japan West, UAE North eller Norway East).
- Rollen **Foundry User** rolle (eller høyere) på prosjektet.
- Python 3.12+, Azure CLI (`az login`) og Azure Developer CLI (`azd`) med routines-utvidelsen: `azd ext install azure.ai.routines`.

> **Kostnad.** En rutine fortsetter å utløses, og hver utløsing kjører modellen, helt til du sletter den. Slett alle rutinene du oppretter. Tenk på [Opprydding](#clean-up) først, ikke sist.

## 1. Hva en rutine er

En rutine er en lagret regel: **én utløser** pluss **én handling**. Når utløseren aktiveres, kaller Foundry agenten din med inndataene du har lagret. En rutine er ikke:

| Det er ikke | Hvorfor |
|-----------|-----|
| Et [A2A](../lesson-7-multi-agent-a2a/README.md) kall | A2A er én agent som kaller en annen mens du venter. En rutine har ingen anroper: plattformen er anroperen, senere. |
| En CI-jobb eller cron-jobb på maskinen din | Den kjører i Foundry med agentens identitet, selv når den bærbare datamaskinen din er slått av. |
| Den vertsbaserte agentens egen løkke | En vertsbasert agent kjører koden din når den blir kalt. En rutine bestemmer *når* den skal kalles. Påminnelsesverktøyet som bare finnes for vertsbaserte agenter, lar en agent planlegge noe selv. |

### Utløsere

| Utløser `type` | Aktiveres | Begrensninger |
|----------------|-------|--------|
| `schedule` | Med et cron-uttrykk med 5 felt | Minst 5 minutter mellom kjøringene (avviser tjenesten `*/2 * * * *`); `time_zone` obligatorisk (IANA- eller Windows-navn) |
| `timer` | Én gang, på et ISO 8601-tidspunkt med UTC-forskyvning | Engangshendelse; gjentas ikke |
| `github_issue` | Når en sak åpnes eller lukkes | Krever en GitHub-tilkobling, eier, et repository og `issue_event` |
| `custom` (Teams) | Ved en ny kanalmelding | Krever en Teams-tilkobling og kanaldetaljer |

### Handling, inndata og identitet

- Handlingen er `invoke_agent_responses_api` (Responses-protokollen) eller `invoke_agent_invocations_api`. Angi målet med nøyaktig én av `agent_name` eller `agent_endpoint_id`Prompt-agenter og vertsbaserte agenter fungerer; arbeidsflytagenter gjør det ikke.
- `input` er det agenten mottar. For hendelsesutløsere erstattes det av hendelsesnyttelasten.
- Som standard kjøres rutinen som **agentens identitet**. `authorization.identity: creator` kjører den som deg, men dette kan bare angis når du oppretter rutinen.
- Mislykkede utsendelser prøves på nytt (opptil 5 forsøk). En kjøring merkes som fullført når agentendepunktet godtar kallet med en 2xx-status, ikke når agenten er ferdig med arbeidet sitt.

### YAML-fil eller kommandolinje?

| Bruk | Når |
|-----|------|
| En YAML-fil (`--file`, eller `manage_routines.py create FILE`) | Kan gjennomgås, gjentas og legges i kildekontroll |
| Flagg (`azd ai routine create --trigger ...`) | Et raskt eksperiment |

**Feltnavn varierer mellom verktøy.** Filene i [`routines/`](../../../lesson-10-routines/routines) bruker camelCase-navnene `azd` forventer (`cronExpression`, `timeZone`, `agentName`). `azd` avvist snake_case i `--file` i testen vår. REST API og Python SDK bruker snake_case (`cron_expression`), så `manage_routines.py` konverterer for deg.

## 2. Opprett mål-agenten

Eksempelagenten består bare av instruksjoner: Den gjør noen notater om til en standup-oppsummering med tre punktlister. Angi endepunktet, og opprett deretter agenten.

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

## 3. Forhåndsvis en rutine uten å sende den

`--dry-run` validerer filen (minste cron-intervall, tidssone, én utløser, ett agentfelt) og skriver ut SDK-innholdet. Ingenting opprettes.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Kjør én gang, fem minutter fra nå

`--run-in-minutes` erstatter plassholderdatoen i filen med «nå pluss N minutter» i UTC.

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

Rett etter opprettelsen `runs` viser allerede én kjøring, `Running` i fasen `queued`. Kjør den igjen etter at tidspunktet har passert: Den blir `Finished` / `completed`, med `attempt_source` `timer_delivery`, en `response_id` og en `task_id`. I testen vår ble kjøringen avsluttet omtrent ett sekund etter utløsertidspunktet.

Utløs en rutine ved behov med `dispatch`; inndataene gjelder bare for denne kjøringen:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Kjør etter en tidsplan, og sett den deretter på pause

Opprett ukedagsrutinen, list den opp, og deaktiver den og aktiver den igjen. En deaktivert rutine utløses aldri.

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

De to `*.disabled.yaml` filene viser rutiner opprettet med `enabled: false`: en fredagsoppsummering, og en som bruker `authorization.identity: creator`. Opprett dem deaktivert, les dem med `show`, og aktiver dem bare når du mener det.

## 6. Det samme med `azd`

`azd` leser de samme filene. Kommandoene trenger et prosjekts endepunkt (`-p`, eller `azd ai project set`) og en innlogget `az` økt. På en treg maskin kan det første kallet mislykkes med en påloggingsfeil til Azure CLI-tokenet er bufret. Kjør `az account get-access-token` én gang og prøv på nytt.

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

Flagg er for raske eksperimenter, for eksempel `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Utløsertype, handlingstype og utsendingsidentitet kan bare angis ved opprettelsen; `update` endrer resten. Kjør `azd ai routine create --help` for hele listen.

## Opprydding

Slett **rutinene først, deretter agenten**. En rutine som blir liggende igjen, fortsetter å utløses mot en agent som ikke lenger finnes, eller fortsetter å bruke tokens hvis agenten fortsatt finnes. Navn som aldri ble opprettet, rapporterer ganske enkelt «ikke funnet».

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

`list` skal ikke vise noe du eier før du sletter agenten.

## Test offline-delene

Fra rotmappen til repositoriet: `python -m unittest discover -v -s tests -p test_routines.py`. Den trenger ikke tilgang til Azure.

## Feilsøking

| Symptom | Årsak og løsning |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron-intervall under 5 minutter. Bruk `*/5` eller et lengre intervall. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Du ga `azd` create-kommandoen en snake_case fil. Bruk camelCase, eller opprett den med `manage_routines.py`. |
| `azd` mislykkes med `AzureDeveloperCLICredential: exit status 1` | Langsom `az` henting av token. Kjør `az account get-access-token` én gang, og prøv deretter på nytt. |
| `azd ai routine list` viser «Ingen rutiner funnet» | Observert i 1.0.0 mens tjenesten hadde rutiner. Bruk `python manage_routines.py list`. |
| En engangsrutine utløses aldri | `at` ligger i fortiden, mangler UTC-forskyvning, eller rutinen er deaktivert. |
| 404 ved henting av en kjørings `response_id` | Observert i testen vår; les kjøringsposten fra `runs` i stedet. |
| Tillatelsesfeil | Du trenger Foundry User eller høyere tilgang på prosjektet. |

## Neste trinn

- Følg med på rutinekjøringer, kostnader og feil i [Leksjon 12: produksjonsovervåking](../lesson-12-production-monitoring/README.md).
- Sammenlign med agent-til-agent-kall i [Leksjon 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Kilder

- [Kjør agenter med rutiner (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Påminnelsesverktøy for vertsbaserte agenter (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->