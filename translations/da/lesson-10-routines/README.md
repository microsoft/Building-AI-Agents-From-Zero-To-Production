# Lektion 10: Kør agenter efter en tidsplan eller ved en hændelse med rutiner (forhåndsvisning)

> **Forhåndsvisning.** Rutiner og `azd ai routine` udvidelsen er i forhåndsvisning og kan ændre sig. Denne lektion blev kontrolleret mod Microsoft Learn og den aktive tjeneste den 10. december 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Indtil nu har du selv startet hver agentkørsel. En **rutine** fortæller Microsoft Foundry, at tjenesten skal kalde en agent for dig, når en udløser aktiveres: på et bestemt tidspunkt, efter en cron-tidsplan eller når en hændelse indtræffer. I denne lektion bygger du en lille agent til et "standup-resumé", kører den med en engangsrutine og en cron-rutine, undersøger kørslerne og sletter det hele.

## Hvad der er valideret

| Del | Status |
|------|--------|
| Offline-tests (`tests/test_routines.py`): YAML-skema, minimumsinterval for cron, hjælpelogik, README-kommandoer, ingen identifikatorer | Bestået lokalt; CI kører dem ved hver pull request |
| Oprettelse af agenten og rutinerne med Python SDK'et; både en engangsrutine og en `*/5` cron-rutine blev aktiveret og afsluttet; `enable`, `disable`, `dispatch`, `list`, `delete` | Livekørsel den 10. december 2026 |
| `azd ai routine create --file`, `show`, `delete` | Livekørsel. `list` returnerede "No routines found", selvom der fandtes rutiner; brug SDK'et `list` (se [Fejlfinding](#troubleshooting)) |
| Læsning af agentens svar på en rutinekørsel | **Ikke verificeret.** Kørselsregistreringen giver et `response_id`, men hentning via Responses API returnerede 404 i vores test |
| Hændelsesudløsere (`github_issue`, Teams `custom`) | **Ikke kørt.** De kræver en GitHub- eller Teams-forbindelse; de er kun beskrevet ud fra Learn |
| `azd ai routine update`, og `create` med `--trigger/--at/--time-zone` flag | **Ikke liveafprøvet** |

## Læringsmål

- Forklar, hvad en rutine er, og hvad den ikke er.
- Vælg en udløser (engangs-, tilbagevendende eller hændelsesbaseret) og overhold dens begrænsninger.
- Skriv en rutine som en YAML-fil, eller opret den fra kommandolinjen eller med Python.
- Læs kørselsoversigten, sæt en rutine på pause, og **slet den** så den holder op med at bruge tokens.

## Forudsætninger

- Lektion 1-2 (en prompt-agent) og, for den hostede løsning, [Lektion 4](../lesson-4-agentdeployment/README.md) og [Lektion 5](../lesson-5-hosted-agents-production/README.md).
- Et Microsoft Foundry-projekt med en `gpt-5.1` deployment i en [understøttet region](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (ikke UK West, Switzerland West, Japan West, UAE North eller Norway East).
- Rollen **Foundry User** eller højere (eller højere) på projektet.
- Python 3.12+, Azure CLI (`az login`) og Azure Developer CLI (`azd`) med routines-udvidelsen: `azd ext install azure.ai.routines`.

> **Omkostninger.** En rutine bliver ved med at blive aktiveret, og hver aktivering kører modellen, indtil du sletter rutinen. Slet alle rutiner, du opretter. Afsnittet [Ryd op](#clean-up) skal stå først i dine tanker, ikke til sidst.

## 1. Hvad en rutine er

En rutine er en gemt regel: **én udløser** plus **én handling**. Når udløseren aktiveres, kalder Foundry din agent med det input, du har gemt. En rutine er ikke:

| Det er ikke | Hvorfor |
|-----------|-----|
| Et [A2A](../lesson-7-multi-agent-a2a/README.md) kald | A2A er én agent, der kalder en anden, mens du venter. En rutine har ingen kalder: platformen er kalderen, senere. |
| Et CI-job eller cron på din maskine | Den kører i Foundry med agentens identitet, også når din bærbare computer er slukket. |
| Den hostede agents egen løkke | En hostet agent kører din kode, når den bliver kaldt. En rutine bestemmer *hvornår* den skal kaldes. Påmindelsesværktøjet, der kun findes til hostede agenter, lader i stedet en agent planlægge sig selv. |

### Udløsere

| Udløser `type` | Aktiveres | Begrænsninger |
|----------------|-------|--------|
| `schedule` | Ved et cron-udtryk med 5 felter | Mindst 5 minutter mellem kørsler (afviser tjenesten `*/2 * * * *`); `time_zone` påkrævet (IANA- eller Windows-navn) |
| `timer` | Én gang på et ISO 8601-tidspunkt med en UTC-forskydning | Engangsforekomst; gentages ikke |
| `github_issue` | Når en issue åbnes eller lukkes | Kræver en GitHub-forbindelse, ejer, et repository og `issue_event` |
| `custom` (Teams) | Ved en ny kanalmeddelelse | Kræver en Teams-forbindelse og kanaloplysninger |

### Handling, input og identitet

- Handlingen er `invoke_agent_responses_api` (Responses-protokollen) eller `invoke_agent_invocations_api`. Angiv målet med præcis én af `agent_name` eller `agent_endpoint_id`. Prompt- og hostede agenter fungerer; workflow-agenter gør ikke.
- `input` er det, agenten modtager. Ved hændelsesudløsere erstattes det af hændelsens payload.
- Som standard kører rutinen som **agentens identitet**. `authorization.identity: creator` kører den som dig, men du kan kun angive dette, når du opretter rutinen.
- Mislykkede afsendelser forsøges igen (op til 5 forsøg). En kørsel markeres som fuldført, når agentens endpoint accepterer kaldet med en 2xx-status, ikke når agenten er færdig med sit arbejde.

### YAML-fil eller kommandolinje?

| Brug | Når |
|-----|------|
| En YAML-fil (`--file`, eller `manage_routines.py create FILE`) | Kan gennemgås, kan gentages og kan gemmes i kildekontrol |
| Flag (`azd ai routine create --trigger ...`) | Et hurtigt eksperiment |

**Feltnavne varierer efter værktøj.** Filerne i [`routines/`](../../../lesson-10-routines/routines) bruger camelCase-navnene `azd` forventer (`cronExpression`, `timeZone`, `agentName`). `azd` afvist snake_case i `--file` i vores test. REST API'et og Python SDK'et bruger snake_case (`cron_expression`), så `manage_routines.py` konverterer det for dig.

## 2. Opret målagenten

Eksempelagenten indeholder kun instruktioner: Den omdanner nogle få noter til et standup-resumé med tre punkter. Angiv endpointet, og opret derefter agenten.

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

## 3. Forhåndsvis en rutine uden at sende den

`--dry-run` validerer filen (minimumsinterval for cron, tidszone, én udløser, ét agentfelt) og udskriver SDK-anmodningens indhold. Intet oprettes.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Kør én gang om fem minutter

`--run-in-minutes` erstatter filens pladsholderdato med "nu plus N minutter" i UTC.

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

Lige efter oprettelsen `runs` viser allerede én kørsel, `Running` i fasen `queued`. Kør den igen, når tidspunktet er passeret: den bliver `Finished` / `completed`, med `attempt_source` `timer_delivery`, et `response_id` og et `task_id`. I vores test sluttede kørslen cirka ét sekund efter udløsertidspunktet.

Aktivér en rutine efter behov med `dispatch`; inputtet gælder kun for denne kørsel:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Kør efter en tidsplan, og sæt den derefter på pause

Opret hverdagsrutinen, vis den på listen, og deaktivér og genaktivér den derefter. En deaktiveret rutine aktiveres aldrig.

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

De to `*.disabled.yaml` filer viser rutiner, der er oprettet med `enabled: false`: en fredagsopsummering og en, der bruger `authorization.identity: creator`. Opret dem deaktiveret, læs dem med `show`, og aktivér kun, når det er hensigten.

## 6. Det samme med `azd`

`azd` læser de samme filer. Kommandoerne kræver et projekt-endpoint (`-p`, eller `azd ai project set`) og en indlogget `az` session. På en langsom maskine kan det første kald mislykkes med en loginfejl, indtil Azure CLI-tokenet er cachelagret; kør `az account get-access-token` én gang, og prøv igen.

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

Flag er til hurtige eksperimenter, for eksempel `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Udløsertype, handlingstype og afsendelsesidentitet kan kun angives ved oprettelsen; `update` ændrer resten. Kør `azd ai routine create --help` for at få den fulde liste.

## Ryd op

Slet **rutinerne først og derefter agenten**. En efterladt rutine bliver ved med at kalde en agent, der ikke længere findes, eller bliver ved med at bruge tokens, hvis agenten stadig findes. Navne, der aldrig blev oprettet, giver blot beskeden "not found".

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

`list` bør ikke vise noget af dit, før du sletter agenten.

## Test offline-delene

Fra repository-roden: `python -m unittest discover -v -s tests -p test_routines.py`. Det kræver ikke Azure-adgang.

## Fejlfinding

| Symptom | Årsag og løsning |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron-interval under 5 minutter. Brug `*/5` eller længere. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Du gav kommandoen `azd` create en snake_case fil. Brug camelCase, eller opret den med `manage_routines.py`. |
| `azd` mislykkes med `AzureDeveloperCLICredential: exit status 1` | Langsom `az` hentning af token. Kør `az account get-access-token` én gang, og prøv derefter igen. |
| `azd ai routine list` viser "No routines found" | Set i 1.0.0, selvom tjenesten havde rutiner. Brug `python manage_routines.py list`. |
| En engangsrutine aktiveres aldrig | `at` ligger i fortiden, mangler en UTC-forskydning, eller rutinen er deaktiveret. |
| 404 ved hentning af en kørsels `response_id` | Set i vores test; læs i stedet kørselsregistreringen fra `runs` . |
| Tilladelsesfejl | Du skal have rollen Foundry User eller højere på projektet. |

## Næste trin

- Overvåg rutinekørsler, omkostninger og fejl i [Lektion 12: Overvågning i produktion](../lesson-12-production-monitoring/README.md).
- Sammenlign med agent-til-agent-kald i [Lektion 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Kilder

- [Kør agenter med rutiner (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Påmindelsesværktøj til hostede agenter (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->