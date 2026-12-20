# Lektion 14: Långtidsminne och återanvändbara färdigheter för Foundry-agenter (förhandsversion)

> **Status: förhandsversion. Learn kontrollerades 10 december 2026.** Minnesarkiv, minnessökverktyget, Foundry
> färdigheter och Microsoft Copilot-harnessen är alla förhandsversionsfunktioner. Namn, gränser och regioner kan
> ändras. Se [Kompletterande användningsvillkor för Microsoft Azure-förhandsversioner](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Det här får du lära dig

- Hur ett **minnesarkiv** bevarar fakta om en användare mellan konversationer, och hur det skiljer sig från
  konversationslagringen i [Lektion 5](../lesson-5-hosted-agents-production/README.md).
- Hur du avgränsar minne per användare, kopplar det till en agent med minnessökverktyget och tar bort en
  användares minnen.
- Hur du skapar en **färdighet** (ett versionshanterat `SKILL.md` paket), publicerar version 2 och kopplar en låst
  version till en agent.
- Hur färdigheter skiljer sig från verktygen och MCP-servrarna som du styrde i [Lektion 6](../lesson-6-toolbox/README.md).

## Förutsättningar

| Krav | Detaljer |
|------|--------|
| Foundry-projekt | Microsoft Foundry-projekt i en region som stöder minne (och Copilot-harnessen för steget där färdigheten kopplas till). Kontrollera Learn-sidorna under [Källor](#sources). |
| Roll | Foundry User i projektet |
| Chattmodell | En `gpt-5.1` distribution (`FOUNDRY_MODEL`) |
| Inbäddningsmodell | En inbäddningsdistribution i samma projekt (`MEMORY_EMBEDDING_MODEL`). Exemplet i Learn använder `text-embedding-3-small`. Kontrollera modellernas utfasningsschema innan du väljer. |
| Verktyg | Python 3.12+, inloggad i Azure CLI (`az login`), `azd` 1.40.2 eller senare med tillägget `azure.ai.skills` 1.0.1 |
| Paket | `pip install -r requirements.txt` (använder `azure-ai-projects` 2.11.0) |
| Kostnad | Inbäddningsdistributionen, modellanropen och minnesextraktionen debiteras. Håll kapaciteten liten och rensa upp när du är klar. |

## 1. Begrepp

### Minne kontra konversationshistorik

| | Konversationslagring (Lektion 5) | Minnesarkiv (den här lektionen, förhandsversion) | Historik som du lagrar själv |
|---|---|---|---|
| Innehåller | Varje tur i en konversation | Sammanfattade användarfakta, sammanfattningar och inlärda instruktioner | Det du själv utformar |
| Livslängd | En konversation | Mellan konversationer, med nyckel per `scope` | Tills du tar bort det |
| Extraktion | Ingen (uppspelning) | Görs automatiskt av en chattmodell och bäddas sedan in för sökning | Du skriver den |
| Behöver | Ett konversations-ID | Chattmodell, inbäddningsmodell och ett omfång per användare | En databas och hämtningskod |
| Ta bort | Ta bort konversationen | `delete_scope` för en användare, eller ta bort arkivet | Din kod |

Använd minne för fakta som agenten *har lärt sig* om en person. Använd Foundry IQ eller AI Search för kuraterad
företagskunskap och filsökning för användarens egna dokument.

### Färdigheter kontra verktyg kontra MCP

| | Verktyg eller MCP-server ([Lektion 6](../lesson-6-toolbox/README.md)) | Färdighet (den här lektionen, förhandsversion) |
|---|---|---|
| Vad det är | En anropsbar slutpunkt som *gör* något | En mapp med en `SKILL.md` som talar om för modellen *hur* den ska göra något |
| Versionshantering | Verktygslådeversioner | Oföränderliga färdighetsversioner och ett flyttbart standardval |
| Kör kod | Ja, på servern | Nej, det är instruktioner (plus eventuella referensfiler) |

En färdighet kan låsas till en promptagent som använder Microsoft Copilot-harnessen (förhandsversion), kopplas till
en verktygslåda eller laddas ned till ett agentprojekt.

## 2. Minne

### Skapa inbäddningsdistributionen

Ett minnesarkiv behöver en inbäddningsdistribution. Skapa en i ditt Foundry-konto (distributionerna finns på
kontot, inte prenumerationen). Kapacitet 1 räcker för den här lektionen. Om `Standard` inte erbjuds
i din region kan du använda `GlobalStandard`.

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

### Ange miljövariablerna

Kopiera `.env.example`, fyll i uppgifterna och exportera dem. Exempel för en session:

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

### Skapa arkivet och agenten och kör sedan demon

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` skapar minnesarkivet (`MemoryStoreDefaultDefinition` med dina chatt- och inbäddningsmodeller,
med användarprofil och chattsammanfattning aktiverade) och en promptagent med `MemorySearchPreviewTool`. Verktygets
omfång är `{{$userId}}`, som Foundry fyller i från `x-memory-user-id` huvudet som du skickar med varje anrop.

`demo` kör tre konversationer:

1. Alice säger att hon är vegetarian, gillar mörkrostat kaffe och arbetar med Python.
2. Skriptet väntar **en gång** (standardvärde 70 s) eftersom extraktionen är asynkron och fördröjs genom debounce med
   `update_delay`.
3. En helt ny konversation för Alice frågar vad hon ska beställa. Agenten kommer ihåg fakta om henne.
4. En ny konversation för Bob ställer samma fråga. Agenten vet ingenting om honom.

Observerat resultat (förkortat):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Granska och ta bort en användares minnen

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

De fem posterna omfattade profilfakta, en chattsammanfattning och två *procedurmässiga* poster (inlärda
instruktioner). Procedurminne är aktiverat som standard, så räkna med fler poster än de fakta du skrev in.

### Sekretess och säkerhet

- Minnesarkiv lagrar personuppgifter. Berätta för användarna vad som sparas och ge dem möjlighet att ta bort det
  (`delete_scope` per användare; det går inte att ångra när arkivet har tagits bort).
- Använd `user_profile_details` för att exkludera känsliga data och `default_ttl_seconds` (som anges vid skapandet)
  för automatisk förfallotid.
- Minne kan förgiftas genom promptinjektion. Använd Content Safety och testa med adversariella indata.
- Gränser: 100 omfång per arkiv och 10 000 minnen per omfång. Stöds inte med ett virtuellt nätverk (VNet).

## 3. Färdigheter

De två färdighetsversionerna i den här mappen är `skills/dev-onboarding/v1` och `v2`. Version 2 lägger till ett
obligatoriskt steg för säkerhetsutbildning. Varje mapp har en `SKILL.md` med `name` och `description` front
matter (båda utan citationstecken; namnet består av gemena bokstäver, siffror och bindestreck och får vara högst 64 tecken).

### Med azd

Kommandogruppen står i `azd ai skill` (singular). Front matter-fältet `name` måste vara samma som färdighetsnamnet,
så använd en kopia av mappen vars `name` matchar färdigheten du skapar.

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

`update` ändrar aldrig en befintlig version; det skapar nästa version. `--set-default-version` flyttar
standardversionen för återställning.

### Med SDK

`manage_skill.py` använder `project.beta.skills`. Den zippas mappen (med `SKILL.md` i arkivets
rot), kontrollerar namnet och laddar upp den.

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

En uppladdad version blev också standardversionen, så kör `default` när du vill återställa.

### Koppla till en agent och ställ en fråga

För att koppla krävs en region och ett projekt som stöder Microsoft Copilot-harnessen (förhandsversion). Lås en
version så att agenten inte ändras när standardversionen ändras:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Svaret följde färdighetens checklista, inklusive säkerhetssteget i version 2. Harness-agenter går
bara att nå via sin egen agent-slutpunkt och behöver en konversation vid varje anrop, vilket
`ask` hanterar.

## 4. Rensa upp

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Ta bort färdighetsagenten med agents-API:et (`force`), och ta sedan bort inbäddningsdistributionen:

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

## Felsökning

| Symptom | Åtgärd |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Använd `--sku-name GlobalStandard`. |
| Den andra sessionen för Alice minns inte | Extraktionen är asynkron. Vänta längre än `MEMORY_UPDATE_DELAY`, eller öka `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` misslyckas med ett autentiseringsfel | azd hanterar sin egen inloggning: kör `azd auth login`. SDK-skriptet använder `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Använd `get_openai_client(agent_name=...)` som `manage_skill.py ask` gör. |
| `conversation parameter is required` | Skapa först en konversation och skicka med dess ID. |
| Uppladdning av färdighet avvisades | Utan citationstecken `name` och `description`, namnet är samma som färdighetsnamnet och högst 512 filer. |

## Vad som har verifierats

**Live (10 december 2026, tillfälligt projekt, North Central US):** skapande av inbäddningsdistributionen,
minnesarkiv och agent; återkallning mellan konversationer för en användare och isolering för en annan;
`search_memories`, `delete_scope`, borttagning av arkiv och agent; skapande av SDK-färdighet, en andra version, listning av
versioner, byte av standardversion, koppling till en Copilot-harness-agent, en `ask`och borttagning; borttagning av inbäddnings
distribution.

**Inte verifierat live:** de `azd ai skill` kommandona (azd-autentisering misslyckades i test
miljön, så de har endast kontrollerats offline mot CLI-hjälpen), `azd ai skill download`, och
koppling av en färdighet till en verktygslåda.

**Offline:** `tests/test_memory_and_skills.py` kontrollerar färdighetens front matter och versioner, README-
kommandona och hjälpfunktionerna i exemplet, utan nätverksåtkomst.

## Källor

- [Minne i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Skapa och använda minne](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Färdigheter](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Använd verktyg och färdigheter med Copilot-harnessen](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Modellernas utfasningsschema](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Formatet Agent Skills](https://agentskills.io)

## Nästa steg

Gå tillbaka till [Lektion 5](../lesson-5-hosted-agents-production/README.md) om konversationslagring, eller
vidare till [Lektion 6](../lesson-6-toolbox/README.md) om styrning av verktyg och koppling av färdigheter till en verktygslåda.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->