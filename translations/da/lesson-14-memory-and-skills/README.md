# Lektion 14: Langtidshukommelse og genbrugelige færdigheder til Foundry-agenter (forhåndsvisning)

> **Status: forhåndsvisning. Learn kontrolleret 10. december 2026.** Hukommelseslagre, hukommelsessøgeværktøjet, Foundry
> færdigheder og Microsoft Copilot-harness er alle funktioner i forhåndsvisning. Navne, grænser og områder kan
> ændres. Se [Supplerende vilkår for brug af Microsoft Azure-forhåndsvisninger](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Det lærer du

- Hvordan et **hukommelseslager** gemmer fakta om en bruger på tværs af samtaler, og hvordan det adskiller sig fra
  samtalelagringen i [Lektion 5](../lesson-5-hosted-agents-production/README.md).
- Hvordan du afgrænser hukommelse pr. bruger, knytter den til en agent med hukommelsessøgeværktøjet og sletter en
  brugers hukommelser.
- Hvordan du opretter en **færdighed** (en versioneret `SKILL.md` pakke), publicerer version 2 og knytter en fastlåst
  version til en agent.
- Hvordan færdigheder adskiller sig fra de værktøjer og MCP-servere, du styrede i [Lektion 6](../lesson-6-toolbox/README.md).

## Forudsætninger

| Krav | Detalje |
|------|--------|
| Foundry-projekt | Microsoft Foundry-projekt i et område, der understøtter hukommelse (og Copilot-harness til trinnet, hvor færdigheden knyttes til). Se Learn-siderne i [Kilder](#sources). |
| Rolle | Foundry User på projektet |
| Chatmodel | En `gpt-5.1` installation (`FOUNDRY_MODEL`) |
| Indlejringsmodel | En indlejringsinstallation i det samme projekt (`MEMORY_EMBEDDING_MODEL`). Learn-eksemplet bruger `text-embedding-3-small`. Tjek modellens udfasningsplan, før du vælger. |
| Værktøjer | Python 3.12+, Azure CLI logget ind (`az login`), `azd` 1.40.2 eller nyere med udvidelsen `azure.ai.skills` 1.0.1 |
| Pakker | `pip install -r requirements.txt` (bruger `azure-ai-projects` 2.11.0) |
| Omkostninger | Indlejringsinstallationen, modelkald og udtrækning af hukommelse faktureres. Hold kapaciteten lav, og ryd op til sidst. |

## 1. Begreber

### Hukommelse kontra samtalehistorik

| | Samtalelagring (Lektion 5) | Hukommelseslager (denne lektion, forhåndsvisning) | Historik, du selv gemmer |
|---|---|---|---|
| Indeholder | Hver tur i én samtale | Destillerede brugerfakta, opsummeringer og indlærte instruktioner | Hvad end du designer |
| Levetid | Én samtale | På tværs af samtaler, knyttet til en `scope` | Indtil du sletter den |
| Udtrækning | Ingen (gentagelse) | Udføres automatisk af en chatmodel og indlejres derefter til søgning | Du skriver det |
| Kræver | Et samtale-id | Chatmodel, indlejringsmodel, et omfang pr. bruger | En database og hentningskode |
| Sletning | Slet samtalen | `delete_scope` for én bruger, eller slet lageret | Din kode |

Brug hukommelse til fakta, som agenten *har lært* om en person. Brug Foundry IQ eller AI Search til kurateret
virksomhedsviden og filsøgning til brugerens egne dokumenter.

### Færdigheder kontra værktøjer kontra MCP

| | Værktøj eller MCP-server ([Lektion 6](../lesson-6-toolbox/README.md)) | Færdighed (denne lektion, forhåndsvisning) |
|---|---|---|
| Hvad det er | Et kaldeligt slutpunkt, der *gør* noget | En mappe med en `SKILL.md` der fortæller modellen *hvordan* den skal gøre noget |
| Versionering | Værktøjskasseversioner | Uforanderlige færdighedsversioner plus en flytbar standardversion |
| Kører kode | Ja, på serveren | Nej, det er instruktioner (plus valgfrie referencefiler) |

En færdighed kan fastlåses på en promptagent, der bruger Microsoft Copilot-harness (forhåndsvisning), knyttes til
en værktøjskasse eller downloades til et agentprojekt.

## 2. Hukommelse

### Opret indlejringsinstallationen

Et hukommelseslager kræver en indlejringsinstallation. Opret en på din Foundry-konto (installationer findes på
kontoen, ikke abonnementet). Kapacitet 1 er nok til denne lektion. Hvis `Standard` ikke tilbydes
i dit område, skal du bruge `GlobalStandard`.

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

Kopiér `.env.example`, udfyld den, og eksportér den. Eksempel for én session:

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

### Opret lageret og agenten, og kør derefter demoen

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` opretter hukommelseslageret (`MemoryStoreDefaultDefinition` med dine chat- og indlejringsmodeller,
brugerprofil og chatsammendrag aktiveret) samt en promptagent med `MemorySearchPreviewTool`. Værktøjets
omfang er `{{$userId}}`, som Foundry udfylder ud fra `x-memory-user-id` headeren, du sender ved hvert kald.

`demo` kører tre samtaler:

1. Alice siger, at hun er vegetar, kan lide mørkristet kaffe og arbejder med Python.
2. Scriptet venter **én gang** (standard 70 s) fordi udtrækningen er asynkron og forsinkes af
   `update_delay`.
3. En helt ny samtale for Alice spørger, hvad hun skal bestille. Agenten husker hendes fakta.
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

De fem elementer omfattede profilfakta, et chatsammendrag og to *proceduremæssige* elementer (indlærte
instruktioner). Proceduremæssig hukommelse er aktiveret som standard, så forvent mere end de fakta, du indtastede.

### Privatliv og sikkerhed

- Hukommelseslagre indeholder personoplysninger. Fortæl brugerne, hvad der gemmes, og giv dem mulighed for at slette det
  (`delete_scope` pr. bruger; sletning af lageret kan ikke fortrydes).
- Brug `user_profile_details` til at udelukke følsomme data, og `default_ttl_seconds` (angivet ved oprettelse)
  til automatisk udløb.
- Hukommelse kan forgiftes gennem promptinjektion. Brug Content Safety, og test med adversarielle input.
- Grænser: 100 omfang pr. lager og 10.000 hukommelser pr. omfang. Understøttes ikke med et VNet.

## 3. Færdigheder

De to færdighedsversioner i denne mappe er `skills/dev-onboarding/v1` og `v2`. Version 2 tilføjer et
obligatorisk trin for sikkerhedsoplæring. Hver mappe har en `SKILL.md` med `name` og `description` front
matter (begge uden anførselstegn; navnet består af små bogstaver, cifre og bindestreger og må højst være 64 tegn).

### Med azd

Kommandogruppen står i `azd ai skill` (ental). Front matter `name` skal være lig med færdighedens navn,
så brug en kopi af mappen, hvis `name` matcher den færdighed, du opretter.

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

`update` ændrer aldrig en eksisterende version; den opretter den næste. `--set-default-version` flytter
standarden ved tilbagerulning.

### Med SDK'et

`manage_skill.py` bruger `project.beta.skills`. Den zippes mappen (med `SKILL.md` ved arkivets
rod), kontrollerer navnet og uploader den.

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

Upload af en version gjorde den også til standard, så kør `default` når du vil rulle tilbage.

### Knyt til en agent, og stil et spørgsmål

Tilknytning kræver et område og et projekt, der understøtter Microsoft Copilot-harness (forhåndsvisning). Fastlås en
version, så agenten ikke ændres, når standardversionen ændres:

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
| Alices anden session husker ikke | Udtrækningen er asynkron. Vent længere end `MEMORY_UPDATE_DELAY`, eller forøg `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` mislykkes med en godkendelsesfejl | azd har sin egen login-session: kør `azd auth login`. SDK-scriptet bruger `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Brug `get_openai_client(agent_name=...)` som `manage_skill.py ask` gør. |
| `conversation parameter is required` | Opret først en samtale, og videregiv dens id. |
| Upload af færdighed afvist | Uden anførselstegn `name` og `description`, navnet er lig med færdighedens navn, højst 512 filer. |

## Hvad der er valideret

**Live (10. december 2026, midlertidigt projekt, North Central US):** oprettelse af indlejringsinstallationen,
hukommelseslageret og agenten; genkaldelse på tværs af samtaler for én bruger og isolation for en anden;
`search_memories`, `delete_scope`, sletning af lager og agent; oprettelse af færdighed med SDK, anden version, liste over
versioner, skift af standardversion, tilknytning til en Copilot-harness-agent, én `ask`, og sletning af indlejrings-
installationen.

**Ikke verificeret live:** de `azd ai skill` kommandoer (azd-godkendelse mislykkedes i test
miljøet, så de er kun kontrolleret offline mod CLI-hjælpen), `azd ai skill download`, samt
tilknytning af en færdighed til en værktøjskasse.

**Offline:** `tests/test_memory_and_skills.py` kontrollerer færdighedens front matter og versioner, README
kommandoerne og hjælpefunktionerne i eksemplet uden netværk.

<a id="sources"></a>

## Kilder

- [Hukommelse i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Opret og brug hukommelse](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Færdigheder](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Brug værktøjer og færdigheder med Copilot-harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Modellens udfasningsplan](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Formatet Agent Skills](https://agentskills.io)

## Næste trin

Gå tilbage til [Lektion 5](../lesson-5-hosted-agents-production/README.md) for samtalelagring, eller
videre til [Lektion 6](../lesson-6-toolbox/README.md) for at styre værktøjer og knytte færdigheder til en værktøjskasse.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->