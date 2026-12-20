# Lektion 10: Kör agenter enligt schema eller vid en händelse med rutiner (förhandsversion)

> **Förhandsversion.** Rutiner och tillägget `azd ai routine` är i förhandsversion och kan ändras. Den här lektionen kontrollerades mot Microsoft Learn och den aktiva tjänsten den 10 december 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Hittills har du själv startat varje agentkörning. En **rutin** instruerar Microsoft Foundry att anropa en agent åt dig när en utlösare aktiveras: vid en viss tidpunkt, enligt ett cron-schema eller när en händelse inträffar. I den här lektionen skapar du en liten agent för en sammanfattning av dagliga avstämningar, kör den med en engångsrutin och en cron-rutin, granskar körningarna och tar bort allt.

## Vad som har verifierats

| Del | Status |
|------|--------|
| Offline-tester (`tests/test_routines.py`): YAML-schema, minsta cron-intervall, hjälplogik, README-kommandon, inga identifierare | Godkända lokalt; CI kör dem vid varje pull-begäran |
| Skapande av agenten och rutinerna med Python SDK; en engångsrutin och en `*/5` cron-rutin aktiverades och slutfördes; `enable`, `disable`, `dispatch`, `list`, `delete` | Livekörning den 10 december 2026 |
| `azd ai routine create --file`, `show`, `delete` | Livekörning. `list` returnerade ”Inga rutiner hittades” trots att rutiner fanns; använd SDK:t `list` (se [Felsökning](#troubleshooting)) |
| Läsa agentens svar för en rutinkörning | **Inte verifierat.** Körningsposten innehåller en `response_id`, men när vi försökte hämta den från Responses API fick vi 404 |
| Händelseutlösare (`github_issue`Teams `custom`) | **Inte körd.** De kräver en GitHub- eller Teams-anslutning; de beskrivs endast utifrån Learn |
| `azd ai routine update`, och `create` med `--trigger/--at/--time-zone` flaggor | **Inte livekörd** |

## Lärandemål

- Förklara vad en rutin är och vad den inte är.
- Välja en utlösare (engångs-, återkommande eller händelsebaserad) och följa dess begränsningar.
- Skriva en rutin som en YAML-fil eller skapa den från kommandoraden eller med Python.
- Läsa körningshistoriken, pausa en rutin och **ta bort den** så att den slutar förbruka token.

## Förkunskaper

- Lektionerna 1–2 (en promptagent) och, för det värdbaserade scenariot, [Lektion 4](../lesson-4-agentdeployment/README.md) och [Lektion 5](../lesson-5-hosted-agents-production/README.md).
- Ett Microsoft Foundry-projekt med en `gpt-5.1` distribution i en [region som stöds](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (inte UK West, Switzerland West, Japan West, UAE North eller Norway East).
- Rollen **Foundry User** eller högre (på) projektet.
- Python 3.12+, Azure CLI (`az login`) och Azure Developer CLI (`azd`) med tillägget routines: `azd ext install azure.ai.routines`.

> **Kostnad.** En rutin fortsätter att aktiveras, och varje aktivering kör modellen, tills du tar bort rutinen. Ta bort alla rutiner som du skapar. Avsnittet [Rensa upp](#clean-up) ska finnas i åtanke från början, inte i slutet.

## 1. Vad en rutin är

En rutin är en sparad regel: **en utlösare** plus **en åtgärd**. När utlösaren aktiveras anropar Foundry agenten med indata som du har sparat. En rutin är inte:

| Det är inte | Varför |
|-----------|-----|
| Ett [A2A](../lesson-7-multi-agent-a2a/README.md) anrop | A2A är när en agent anropar en annan medan du väntar. En rutin har ingen anropare: plattformen anropar senare. |
| Ett CI-jobb eller cron på din dator | Den körs i Foundry med agentens identitet, även när din bärbara dator är avstängd. |
| Den värdbaserade agentens egen loop | En värdbaserad agent kör din kod när den anropas. En rutin bestämmer *när* den ska anropas. Påminnelseverktyget, som bara finns för värdbaserade agenter, låter en agent schemalägga sig själv i stället. |

### Utlösare

| Utlösare `type` | Aktiveras | Begränsningar |
|----------------|-------|--------|
| `schedule` | Med ett cron-uttryck med fem fält | Minst 5 minuter mellan körningarna (tjänsten avvisar `*/2 * * * *`); `time_zone` obligatoriskt (IANA- eller Windows-namn) |
| `timer` | En gång, vid en ISO 8601-tid med UTC-offset | Körs en gång och upprepas inte |
| `github_issue` | När ett ärende öppnas eller stängs | Kräver en GitHub-anslutning, ägare, lagringsplats och `issue_event` |
| `custom` (Teams) | Vid ett nytt kanalmeddelande | Kräver en Teams-anslutning och kanaldetaljer |

### Åtgärd, indata och identitet

- Åtgärden är `invoke_agent_responses_api` (Responses-protokollet) eller `invoke_agent_invocations_api`. Ange målet med exakt ett av `agent_name` eller `agent_endpoint_id`. Prompt- och värdbaserade agenter fungerar; arbetsflödesagenter gör det inte.
- `input` är det som agenten får. För händelseutlösare ersätts detta av händelsens nyttolast.
- Som standard körs rutinen med **agentens identitet**. `authorization.identity: creator` körs den som du, men du kan bara ange detta när du skapar rutinen.
- Misslyckade anrop görs om (upp till 5 gånger). En körning markeras som slutförd när agentens slutpunkt accepterar anropet med status 2xx, inte när agenten har slutfört sitt arbete.

### YAML-fil eller kommandorad?

| Använd | När |
|-----|------|
| En YAML-fil (`--file`, eller `manage_routines.py create FILE`) | Enkel att granska och upprepa, kan läggas i källkodskontroll |
| Flaggor (`azd ai routine create --trigger ...`) | Ett snabbt experiment |

**Fältnamn skiljer sig mellan verktygen.** Filerna i [`routines/`](../../../lesson-10-routines/routines) använder camelCase-namnen `azd` förväntar sig (`cronExpression`, `timeZone`, `agentName`). `azd` avvisades snake_case i `--file` i vårt test. REST API och Python SDK använder snake_case (`cron_expression`), så `manage_routines.py` konverterar åt dig.

## 2. Skapa målagenten

Exempelagenten består endast av instruktioner: den omvandlar några anteckningar till en sammanfattning av dagliga avstämningar i tre punkter. Ange slutpunkten och skapa sedan agenten.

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

## 3. Förhandsgranska en rutin utan att skicka den

`--dry-run` validerar filen (minsta cron-intervall, tidszon, en utlösare, ett agentfält) och skriver ut SDK-innehållet. Inget skapas.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Kör en gång, fem minuter från nu

`--run-in-minutes` ersätter filens platshållardatum med ”nu plus N minuter” i UTC.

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

Direkt efter skapandet `runs` visar redan en körning `Running` i fasen `queued`. Kör den igen när tiden har passerat: då blir den `Finished` / `completed`, med `attempt_source` `timer_delivery`, en `response_id` och ett `task_id`. I vårt test avslutades körningen ungefär en sekund efter utlösningstiden.

Aktivera en rutin på begäran med `dispatch`; indata gäller endast för den här körningen:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Kör enligt schema och pausa sedan

Skapa rutinen för vardagar, lista den och inaktivera och återaktivera den sedan. En inaktiverad rutin aktiveras aldrig.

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

De två `*.disabled.yaml` filerna visar rutiner som skapats med `enabled: false`: en fredagsuppsummering och en som använder `authorization.identity: creator`. Skapa dem inaktiverade, läs dem med `show`, och aktivera dem bara när du verkligen vill det.

## 6. Samma sak med `azd`

`azd` läser samma filer. Kommandona behöver en projekt-slutpunkt (`-p`, eller `azd ai project set`) och en inloggad `az` session. På en långsam dator kan det första anropet misslyckas med ett inloggningsfel tills Azure CLI-tokenen har cachelagrats; kör `az account get-access-token` en gång och försök igen.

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

Flaggor är till för snabba experiment, till exempel `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Utlösartyp, åtgärdstyp och anropsidentitet kan bara anges vid skapandet; `update` ändrar resten. Kör `azd ai routine create --help` för att se hela listan.

## Rensa upp

Ta bort **rutinerna först och sedan agenten**. En rutin som lämnas kvar fortsätter att anropa en agent som inte längre finns, eller fortsätter att förbruka token om den finns. Namn som aldrig skapades ger bara meddelandet ”hittades inte”.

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

`list` bör inte visa något av ditt innan du tar bort agenten.

## Testa delarna offline

Från lagringsplatsens rot: `python -m unittest discover -v -s tests -p test_routines.py`. Azure-åtkomst behövs inte.

## Felsökning

| Symptom | Orsak och lösning |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron-intervall under 5 minuter. Använd `*/5` eller längre. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Du angav `azd` kommandot create en snake_case fil. Använd camelCase eller skapa den med `manage_routines.py`. |
| `azd` misslyckas med `AzureDeveloperCLICredential: exit status 1` | Långsam `az` hämtning av token. Kör `az account get-access-token` en gång och försök sedan igen. |
| `azd ai routine list` visar ”Inga rutiner hittades” | Sågs i 1.0.0 när tjänsten hade rutiner. Använd `python manage_routines.py list`. |
| En engångsrutin aktiveras aldrig | `at` ligger i det förflutna, saknar UTC-offset eller så är rutinen inaktiverad. |
| 404 när en körnings `response_id` | Sågs i vårt test; läs körningsposten från `runs` i stället. |
| Behörighetsfel | Du behöver rollen Foundry User eller högre i projektet. |

## Nästa steg

- Övervaka rutinkörningar, kostnader och fel i [Lektion 12: produktionsövervakning](../lesson-12-production-monitoring/README.md).
- Jämför med anrop mellan agenter i [Lektion 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Källor

- [Kör agenter med rutiner (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Påminnelseverktyg för värdbaserade agenter (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->