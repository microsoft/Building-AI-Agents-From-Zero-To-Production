# Leksjon 14: Langtidsminne og gjenbrukbare ferdigheter for Foundry-agenter (forhåndsversjon)

> **Status: forhåndsversjon. Learn sist kontrollert 10. desember 2026.** Minnelagre, minnesøkeverktøyet, Foundry
> ferdigheter og Microsoft Copilot-harnessen er alle forhåndsversjonsfunksjoner. Navn, grenser og regioner kan
> endres. Se [Tilleggsvilkår for bruk av Microsoft Azure-forhåndsversjoner](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Dette skal du lære

- Hvordan et **minnelager** bevarer fakta om en bruker på tvers av samtaler, og hvordan dette skiller seg fra
  samtalelagringen i [leksjon 5](../lesson-5-hosted-agents-production/README.md).
- Hvordan avgrense minne per bruker, knytte det til en agent med minnesøkeverktøyet og slette en
  brukers minner.
- Hvordan opprette en **ferdighet** (en versjonert `SKILL.md` pakke), publisere versjon 2 og knytte en fastlåst
  versjon til en agent.
- Hvordan ferdigheter skiller seg fra verktøyene og MCP-serverne du styrte i [leksjon 6](../lesson-6-toolbox/README.md).

## Forutsetninger

| Krav | Detaljer |
|------|--------|
| Foundry-prosjekt | Microsoft Foundry-prosjekt i en region som støtter minne (og Copilot-harnessen for trinnet der ferdigheten knyttes til). Sjekk Learn-sidene under [Kilder](#sources). |
| Rolle | Foundry User på prosjektet |
| Chatmodell | En `gpt-5.1` distribusjon (`FOUNDRY_MODEL`) |
| Innebyggingsmodell | En innebyggingsdistribusjon i samme prosjekt (`MEMORY_EMBEDDING_MODEL`). Learn-eksemplet bruker `text-embedding-3-small`. Sjekk modellens pensjoneringsplan før du velger. |
| Verktøy | Python 3.12+, Azure CLI innlogget (`az login`), `azd` 1.40.2 eller nyere med utvidelsen `azure.ai.skills` 1.0.1 |
| Pakker | `pip install -r requirements.txt` (bruker `azure-ai-projects` 2.11.0) |
| Kostnader | Innebyggingsdistribusjonen, modellkall og minneuttrekk faktureres. Hold kapasiteten liten, og rydd opp til slutt. |

## 1. Begreper

### Minne kontra samtalehistorikk

| | Samtalelagring (leksjon 5) | Minnelager (denne leksjonen, forhåndsversjon) | Historikk du lagrer selv |
|---|---|---|---|
| Inneholder | Hver tur i én samtale | Utledede brukerfakta, sammendrag og innlærte instruksjoner | Det du selv utformer |
| Levetid | Én samtale | På tvers av samtaler, identifisert med en `scope` | Til du sletter det |
| Uttrekk | Ingen (avspilling) | Utføres automatisk av en chatmodell, og bygges deretter inn for søk | Du skriver det |
| Krever | En samtale-ID | Chatmodell, innebyggingsmodell og et omfang per bruker | En database og hentekode |
| Sletting | Slett samtalen | `delete_scope` for én bruker, eller slett lageret | Koden din |

Bruk minne til fakta agenten *har lært* om en person. Bruk Foundry IQ eller AI Search for kuratert
bedriftskunnskap og filsøk for brukerens egne dokumenter.

### Ferdigheter kontra verktøy kontra MCP

| | Verktøy eller MCP-server ([leksjon 6](../lesson-6-toolbox/README.md)) | Ferdighet (denne leksjonen, forhåndsversjon) |
|---|---|---|
| Hva det er | Et kallbart endepunkt som *utfører* noe | En mappe med en `SKILL.md` som forteller modellen *hvordan* den skal utføre noe |
| Versjonering | Verktøykasseversjoner | Uforanderlige ferdighetsversjoner pluss en flyttbar standardversjon |
| Kjører kode | Ja, på serveren | Nei, det er instruksjoner (pluss valgfrie referansefiler) |

En ferdighet kan festes til en prompagent som bruker Microsoft Copilot-harnessen (forhåndsversjon), knyttes til
en verktøykasse eller lastes ned til et agentprosjekt.

## 2. Minne

### Opprett innebyggingsdistribusjonen

Et minnelager trenger en innebyggingsdistribusjon. Opprett en i Foundry-kontoen din (distribusjoner finnes på
kontoen, ikke abonnementet). Kapasitet 1 er nok for denne leksjonen. Hvis `Standard` ikke tilbys
i regionen din, bruk `GlobalStandard`.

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

### Angi miljøet

Kopier `.env.example`, fyll det ut og eksporter det. Eksempel for én økt:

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

### Opprett lageret og agenten, og kjør deretter demonstrasjonen

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` oppretter minnelageret (`MemoryStoreDefaultDefinition` med chat- og innebyggingsmodellene dine,
med brukerprofil og chatsammendrag aktivert) og en prompagent med `MemorySearchPreviewTool`. Verktøyets
omfang er `{{$userId}}`, som Foundry fyller ut fra `x-memory-user-id` -headeren du sender med hvert kall.

`demo` kjører tre samtaler:

1. Alice sier at hun er vegetarianer, liker mørkbrent kaffe og jobber med Python.
2. Skriptet venter **én gang** (70 sekunder som standard) fordi uttrekket er asynkront og forsinkes ved hjelp av
   `update_delay`.
3. En helt ny samtale for Alice spør hva hun bør bestille. Agenten husker faktaene hennes.
4. En ny samtale for Bob stiller det samme spørsmålet. Agenten vet ingenting om ham.

Observerte resultater (forkortet):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Undersøk og slett en brukers minner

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

De fem elementene inkluderte profilfakta, et chatsammendrag og to *prosedyrerelaterte* elementer (innlærte
instruksjoner). Prosedyreminne er aktivert som standard, så forvent mer enn faktaene du skrev inn.

### Personvern og sikkerhet

- Minnelagre inneholder personopplysninger. Fortell brukerne hva som lagres, og gi dem en måte å slette det på
  (`delete_scope` per bruker; sletting av lageret kan ikke angres).
- Bruk `user_profile_details` for å utelate sensitive data, og `default_ttl_seconds` (angis ved opprettelse)
  for automatisk utløp.
- Minne kan forgiftes gjennom prompt-injeksjon. Bruk Content Safety, og test med motstridende inndata.
- Grenser: 100 omfang per lager og 10 000 minner per omfang. Støttes ikke med et VNet.

## 3. Ferdigheter

De to ferdighetsversjonene i denne mappen er `skills/dev-onboarding/v1` og `v2`. Versjon 2 legger til et
obligatorisk trinn for sikkerhetsopplæring. Hver mappe har en `SKILL.md` med `name` og `description` front
matter (begge uten anførselstegn; navnet består av små bokstaver, sifre og bindestreker og kan ha maksimalt 64 tegn).

### Med azd

Kommando-gruppen er `azd ai skill` (entall). Front matter-feltet `name` må være likt ferdighetsnavnet,
så bruk en kopi av mappen der `name` samsvarer med ferdigheten du oppretter.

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

`update` endrer aldri en eksisterende versjon; den oppretter den neste versjonen. `--set-default-version` flytter
standardversjonen for tilbakerulling.

### Med SDK

`manage_skill.py` bruker `project.beta.skills`. Den zippes mappen (med `SKILL.md` ved arkivets
rot), kontrollerer navnet og laster den opp.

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

Opplasting av en versjon gjorde den også til standardversjonen, så kjør `default` når du vil rulle tilbake.

### Knytt til en agent og still et spørsmål

Tilknytning krever en region og et prosjekt som støtter Microsoft Copilot-harnessen (forhåndsversjon). Fest en
versjon slik at agenten ikke endres når standardversjonen gjør det:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Svaret fulgte sjekklisten i ferdigheten, inkludert sikkerhetstrinnet i versjon 2. Harness-agenter er
bare tilgjengelige via sitt eget agentendepunkt og trenger en samtale ved hvert kall, noe som
`ask` håndterer.

## 4. Rydd opp

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Slett ferdighetsagenten med agents-API-et (`force`), og slett deretter innebyggingsdistribusjonen:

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

## Feilsøking

| Symptom | Løsning |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Bruk `--sku-name GlobalStandard`. |
| Alice husker ikke i den andre økten | Uttrekk skjer asynkront. Vent lenger enn `MEMORY_UPDATE_DELAY`, eller øk `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` mislykkes med en autentiseringsfeil | azd har egen innlogging: kjør `azd auth login`. SDK-skriptet bruker `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Bruk `get_openai_client(agent_name=...)` som `manage_skill.py ask` gjør. |
| `conversation parameter is required` | Opprett en samtale først, og send ID-en for den. |
| Opplasting av ferdigheten avvist | Uten anførselstegn `name` og `description`, navnet samsvarer med ferdighetsnavnet, maksimalt 512 filer. |

## Hva som er verifisert

**Direkte (10. desember 2026, midlertidig prosjekt, North Central US):** oppretting av innebyggingsdistribusjon,
minnelager og agent; gjenkalling på tvers av samtaler for én bruker og isolering for en annen;
`search_memories`, `delete_scope`, sletting av lager og agent; oppretting av SDK-ferdighet, versjon nummer to, liste over
versjoner, bytte av standardversjon, tilknytning til en Copilot-harness-agent, én `ask`og sletting; sletting av innebyggings
distribusjon.

**Ikke verifisert direkte:** kommandoene `azd ai skill` kommandoene (azd-autentisering mislyktes i test
miljøet, så de er bare kontrollert offline mot CLI-hjelpen), `azd ai skill download`, og
tilknytning av en ferdighet til en verktøykasse.

**Offline:** `tests/test_memory_and_skills.py` kontrollerer ferdighetens front matter og versjoner, README
-kommandoene og eksempelhjelperne, uten nettverk.

<a id="sources"></a>

## Kilder

- [Minne i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Opprett og bruk minne](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Ferdigheter](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Bruk verktøy og ferdigheter med Copilot-harnessen](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Modellens pensjoneringsplan](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills-format](https://agentskills.io)

## Neste trinn

Gå tilbake til [leksjon 5](../lesson-5-hosted-agents-production/README.md) for samtalelagring, eller
gå videre til [leksjon 6](../lesson-6-toolbox/README.md) for å styre verktøy og knytte ferdigheter til en verktøykasse.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->