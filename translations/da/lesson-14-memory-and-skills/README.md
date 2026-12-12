# Lektion 14: Langtidshukommelse og genanvendelige færdigheder til Foundry-agenter (forhåndsvisning)

> **Status: forhåndsvisning. Learn kontrolleret 10. december 2026.** Hukommelseslagre, værktøjet til hukommelsessøgning, Foundry
> færdigheder og Microsoft Copilot-harnessen er alle funktioner i forhåndsvisning. Navne, grænser og regioner kan
> ændre sig. Se [Supplerende vilkår for brug af Microsoft Azure-forhåndsvisninger](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Det lærer du

- Hvordan et **hukommelseslager** gemmer oplysninger om en bruger på tværs af samtaler, og hvordan det adskiller sig fra
  samtalelagringen i [Lektion 5](../lesson-5-hosted-agents-production/README.md).
- Sådan afgrænser du hukommelsen pr. bruger, knytter den til en agent med værktøjet til hukommelsessøgning og sletter en
  brugers hukommelser.
- Sådan opretter du en **færdighed** (en versioneret `SKILL.md` pakke), udgiver version 2 og knytter en fastlåst
  version til en agent.
- Hvordan færdigheder adskiller sig fra de værktøjer og MCP-servere, du styrede i [Lektion 6](../lesson-6-toolbox/README.md).

## Forudsætninger

| Krav | Detaljer |
|------|--------|
| Foundry-projekt | Microsoft Foundry-projekt i en region, der understøtter hukommelse (og Copilot-harnessen til trinnet med tilknytning af færdigheden). Se Learn-siderne i [Kilder](#sources). |
| Rolle | Foundry User på projektet |
| Chatmodel | En `gpt-5.1` installation (`FOUNDRY_MODEL`) |
| Indlejringsmodel | En indlejringsinstallation i samme projekt (`MEMORY_EMBEDDING_MODEL`). Learn-eksemplet bruger `text-embedding-3-small`. Tjek modellens udfasningsplan, før du vælger. |
| Værktøjer | Python 3.12+, Azure CLI logget ind (`az login`), `azd` 1.40.2 eller nyere med udvidelsen `azure.ai.skills` 1.0.1 |
| Pakker | `pip install -r requirements.txt` (bruger `azure-ai-projects` 2.11.0) |
| Omkostninger | Indlejringsinstallationen, modelkald og hukommelsesudtræk faktureres. Hold kapaciteten lille, og ryd op til sidst. |

## 1. Begreber

### Hukommelse vs. samtalehistorik

| | Samtalelagring (Lektion 5) | Hukommelseslager (denne lektion, forhåndsvisning) | Historik, du selv gemmer |
|---|---|---|---|
| Indeholder | Hver tur i én samtale | Destillerede brugeroplysninger, resuméer og indlærte instruktioner | Det, du udformer |
| Levetid | Én samtale | På tværs af samtaler, knyttet til en `scope` | Indtil du sletter den |
| Udtræk | Ingen (afspilning) | Udføres automatisk af en chatmodel og indlejres derefter til søgning | Du skriver det |
| Kræver | Et samtale-id | Chatmodel, indlejringsmodel, et omfang pr. bruger | En database og hentningskode |
| Sletning | Slet samtalen | `delete_scope` for én bruger, eller slet lageret | Din kode |

Brug hukommelse til oplysninger, agenten *har lært* om en person. Brug Foundry IQ eller AI Search til kurateret
virksomhedsviden og filsøgning til brugerens egne dokumenter.

### Færdigheder vs. værktøjer vs. MCP

| | Værktøj eller MCP-server ([Lektion 6](../lesson-6-toolbox/README.md)) | Færdighed (denne lektion, forhåndsvisning) |
|---|---|---|
| Hvad det er | Et kaldsbart slutpunkt, der *udfører* noget | En mappe med en `SKILL.md` der fortæller modellen *hvordan* noget skal gøres |
| Versionering | Værktøjskasseversioner | Uforanderlige færdighedsversioner plus en flytbar standardversion |
| Kører kode | Ja, på serveren | Nej, det er instruktioner (plus eventuelle referencefiler) |

En færdighed kan fastlåses på en prompt-agent, der bruger Microsoft Copilot-harnessen (forhåndsvisning), knyttes til
en værktøjskasse eller downloades til et agentprojekt.

## 2. Hukommelse

### Opret indlejringsinstallationen

Et hukommelseslager kræver en indlejringsinstallation. Opret en på din Foundry-konto (installationer ligger på kontoen
ikke på abonnementet). Kapacitet 1 er tilstrækkelig til denne lektion. Hvis `Standard` ikke tilbydes
i din region, skal du bruge `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Angiv miljøet

Kopiér `.env.example`, udfyld det, og eksportér det. Eksempel til én session:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Opret lageret og agenten, og kør derefter demonstrationen

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` opretter hukommelseslageret (`MemoryStoreDefaultDefinition` med dine chat- og indlejringsmodeller,
med brugerprofil og chatsammenfatning aktiveret) og en prompt-agent med `MemorySearchPreviewTool`. Værktøjets
omfang er `{{$userId}}`, som Foundry udfylder ud fra den `x-memory-user-id` header, du sender ved hvert kald.

`demo` kører tre samtaler:

1. Alice siger, at hun er vegetar, kan lide mørkristet kaffe og arbejder i Python.
2. Scriptet venter **én gang** (70 sek. som standard) fordi udtræk er asynkront og debouncer med
   `update_delay`.
3. En helt ny samtale for Alice spørger, hvad hun skal bestille. Agenten husker hendes oplysninger.
4. En ny samtale for Bob stiller det samme spørgsmål. Agenten ved intet om ham.

Observeret output (forkortet):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Undersøg og slet en brugers hukommelser

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

De fem elementer omfattede profiloplysninger, et samtaleresumé og to *proceduremæssige* elementer (indlærte
instruktioner). Proceduremæssig hukommelse er som standard aktiveret, så forvent mere end de oplysninger, du indtastede.

### Privatliv og sikkerhed

- Hukommelseslagre indeholder personoplysninger. Fortæl brugerne, hvad der gemmes, og giv dem mulighed for at slette det
  (`delete_scope` pr. bruger; sletning af lageret kan ikke fortrydes).
- Brug `user_profile_details` til at udelukke følsomme data, og `default_ttl_seconds` (angivet ved oprettelse)
  til automatisk udløb.
- Hukommelsen kan forgiftes via promptinjektion. Brug Content Safety, og test med adversarielle input.
- Grænser: 100 omfang pr. lager og 10.000 hukommelser pr. omfang. Understøttes ikke med et VNet.

## 3. Færdigheder

De to færdighedsversioner i denne mappe er `skills/dev-onboarding/v1` og `v2`. Version 2 tilføjer et
obligatorisk trin for sikkerhedsoplæring. Hver mappe har en `SKILL.md` med `name` og `description` front
matter (begge uden anførselstegn; navnet består af små bogstaver, tal og bindestreger og må højst være 64 tegn).

### Med azd

Kommandogruppen står i `azd ai skill` (ental). Front matter-feltet `name` skal være lig med færdighedens navn,
så brug en kopi af mappen, hvis `name` passer til den færdighed, du opretter.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` ændrer aldrig en eksisterende version; den opretter den næste version. `--set-default-version` flytter
standardversionen til brug ved tilbagerulning.

### Med SDK'et

`manage_skill.py` bruger `project.beta.skills`. Den zip-komprimerer mappen (med `SKILL.md` ved arkivets
rod), kontrollerer navnet og overfører den.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

Overførsel af en version gjorde den også til standardversionen, så kør `default` når du vil rulle tilbage.

### Tilknyt til en agent, og spørg

Tilknytning kræver en region og et projekt, der understøtter Microsoft Copilot-harnessen (forhåndsvisning). Fastlås en
version, så agenten ikke skifter, når standardversionen gør det:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Svaret fulgte færdighedens tjekliste, herunder sikkerhedstrinnet i version 2. Harness-agenter er
kun tilgængelige via deres eget agent-slutpunkt og kræver en samtale ved hvert kald, hvilket
`ask` håndterer.

## 4. Ryd op

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Slet færdighedsagenten med agents-API'et (`force`), og slet derefter indlejringsinstallationen:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Fejlfinding

| Symptom | Løsning |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Brug `--sku-name GlobalStandard`. |
| Alice husker ikke noget fra sin anden session | Udtræk er asynkront. Vent længere end `MEMORY_UPDATE_DELAY`, eller øg `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` mislykkes med en godkendelsesfejl | azd har sin egen login-session: kør `azd auth login`. SDK-scriptet bruger `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Brug `get_openai_client(agent_name=...)` som `manage_skill.py ask` gør. |
| `conversation parameter is required` | Opret først en samtale, og angiv dens id. |
| Overførsel af færdighed afvist | Uden anførselstegn `name` og `description`, navnet svarer til færdighedens navn, højst 512 filer. |

## Hvad der er valideret

**Live (10. december 2026, midlertidigt projekt, North Central US):** oprettelse af indlejringsinstallationen,
hukommelseslager og agent; genkaldelse på tværs af samtaler for én bruger og isolation for en anden;
`search_memories`, `delete_scope`, sletning af lager og agent; oprettelse af færdighed med SDK, anden version, liste over
versioner, skift af standardversion, tilknytning til en Copilot-harness-agent, én `ask`, og sletning af indlejrings
installationen.

**Ikke verificeret live:** de `azd ai skill` kommandoer (azd-godkendelse mislykkedes i test
miljøet, så de er kun kontrolleret offline i forhold til CLI-hjælpen), `azd ai skill download`, og
tilknytning af en færdighed til en værktøjskasse.

**Offline:** `tests/test_memory_and_skills.py` kontrollerer færdighedens front matter og versioner, README
kommandoer og eksempelhjælperne uden netværk.

## Kilder

- [Hukommelse i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Opret og brug hukommelse](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Færdigheder](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Brug værktøjer og færdigheder med Copilot-harnessen](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Modellens udfasningsplan](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills-format](https://agentskills.io)

## Næste trin

Gå tilbage til [Lektion 5](../lesson-5-hosted-agents-production/README.md) for samtalelagring, eller
videre til [Lektion 6](../lesson-6-toolbox/README.md) for at styre værktøjer og knytte færdigheder til en værktøjskasse.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->