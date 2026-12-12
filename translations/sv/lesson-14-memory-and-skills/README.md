# Lektion 14: Långtidsminne och återanvändbara färdigheter för Foundry-agenter (förhandsversion)

> **Status: förhandsversion. Learn kontrollerades 10 december 2026.** Minneslager, minnessökverktyget, Foundry
> färdigheter och Microsoft Copilot-harnessen är alla förhandsversionsfunktioner. Namn, gränser och regioner kan
> ändras. Se [tilläggsvillkoren för användning av Microsoft Azure-förhandsversioner](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Det här får du lära dig

- Hur ett **minneslager** bevarar fakta om en användare mellan konversationer, och hur det skiljer sig från
  konversationslagringen i [lektion 5](../lesson-5-hosted-agents-production/README.md).
- Hur du avgränsar minne per användare, kopplar det till en agent med minnessökverktyget och tar bort en
  användares minnen.
- Hur du skapar en **färdighet** (ett versionshanterat `SKILL.md` paket), publicerar version 2 och kopplar en låst
  version till en agent.
- Hur färdigheter skiljer sig från verktygen och MCP-servrarna som du styrde i [lektion 6](../lesson-6-toolbox/README.md).

## Förutsättningar

| Krav | Information |
|------|--------|
| Foundry-projekt | Microsoft Foundry-projekt i en region som stöder minne (och Copilot-harnessen för steget där färdigheten kopplas till). Se Learn-sidorna i [Källor](#sources). |
| Roll | Foundry User i projektet |
| Chattmodell | En `gpt-5.1` distribution (`FOUNDRY_MODEL`) |
| Inbäddningsmodell | En inbäddningsdistribution i samma projekt (`MEMORY_EMBEDDING_MODEL`). I Learn-exemplet används `text-embedding-3-small`. Kontrollera modellernas avvecklingsschema innan du väljer. |
| Verktyg | Python 3.12+, inloggad Azure CLI (`az login`), `azd` 1.40.2 eller senare med tillägget `azure.ai.skills` 1.0.1 |
| Paket | `pip install -r requirements.txt` (använder `azure-ai-projects` 2.11.0) |
| Kostnad | Inbäddningsdistributionen, modell anrop och minnesextraktion debiteras. Håll kapaciteten liten och rensa upp i slutet. |

## 1. Begrepp

### Minne jämfört med konversationshistorik

| | Konversationslagring (lektion 5) | Minneslager (den här lektionen, förhandsversion) | Historik som du lagrar själv |
|---|---|---|---|
| Innehåller | Varje tur i en konversation | Sammanfattade användarfakta, sammanfattningar och inlärda instruktioner | Vad du än utformar |
| Livslängd | En konversation | Mellan konversationer, med nyckel baserad på en `scope` | Tills du tar bort den |
| Extrahering | Ingen (återuppspelning) | Görs åt dig av en chattmodell och bäddas sedan in för sökning | Du skriver den |
| Kräver | Ett konversations-ID | Chattmodell, inbäddningsmodell, ett omfång per användare | En databas och hämtningskod |
| Ta bort | Ta bort konversationen | `delete_scope` för en användare, eller ta bort lagret | Din kod |

Använd minne för fakta som agenten *har lärt sig* om en person. Använd Foundry IQ eller AI Search för utvalt
företagsinnehåll och filsökning för användarens egna dokument.

### Färdigheter jämfört med verktyg och MCP

| | Verktyg eller MCP-server ([lektion 6](../lesson-6-toolbox/README.md)) | Färdighet (den här lektionen, förhandsversion) |
|---|---|---|
| Vad det är | En anropsbar slutpunkt som *gör* något | En mapp med en `SKILL.md` som talar om för modellen *hur* något ska göras |
| Versionshantering | Verktygslådans versioner | Oföränderliga färdighetsversioner plus ett flyttbart standardval |
| Kör kod | Ja, på servern | Nej, det är instruktioner (plus valfria referensfiler) |

En färdighet kan låsas i en promptagent som använder Microsoft Copilot-harnessen (förhandsversion), kopplas till
en verktygslåda eller hämtas ned till ett agentprojekt.

## 2. Minne

### Skapa inbäddningsdistributionen

Ett minneslager behöver en inbäddningsdistribution. Skapa en i ditt Foundry-konto (distributioner finns i
kontot, inte prenumerationen). Kapacitet 1 räcker för den här lektionen. Om `Standard` inte erbjuds
i din region använder du `GlobalStandard`.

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

### Skapa lagret och agenten och kör sedan demon

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` skapar minneslagret (`MemoryStoreDefaultDefinition` med dina chatt- och inbäddningsmodeller,
med användarprofil och chattsammanfattning aktiverade) och en promptagent med `MemorySearchPreviewTool`. Verktygets
omfång är `{{$userId}}`, vilket Foundry fyller i från `x-memory-user-id` huvudet som du skickar med varje anrop.

`demo` kör tre konversationer:

1. Alice säger att hon är vegetarian, gillar mörkrostat kaffe och arbetar i Python.
2. Skriptet väntar **en gång** (standardvärde 70 s) eftersom extraheringen är asynkron och begränsas av
   `update_delay`.
3. I en helt ny konversation frågar Alice vad hon ska beställa. Agenten kommer ihåg fakta om henne.
4. I en ny konversation ställs samma fråga av Bob. Agenten vet ingenting om honom.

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

De fem objekten innehöll profilfakta, en chattsammanfattning och två *procedur-* objekt (inlärda
instruktioner). Procedurminne är aktiverat som standard, så räkna med fler objekt än de fakta du skrev in.

### Sekretess och säkerhet

- Minneslager innehåller personuppgifter. Berätta för användarna vad som sparas och ge dem möjlighet att ta bort det
  (`delete_scope` per användare; det går inte att ångra om lagret tas bort).
- Använd `user_profile_details` för att utesluta känsliga data och `default_ttl_seconds` (anges när lagret skapas)
  för automatisk förfallotid.
- Minne kan förgiftas genom promptinjektion. Använd Content Safety och testa med antagonistiska indata.
- Gränser: 100 omfång per lager och 10 000 minnen per omfång. Stöds inte med ett VNet.

## 3. Färdigheter

De två färdighetsversionerna i den här mappen är `skills/dev-onboarding/v1` och `v2`. Version 2 lägger till ett
obligatoriskt steg för säkerhetsutbildning. Varje mapp har en `SKILL.md` med `name` och `description` front
matter (båda utan citationstecken; namnet består av gemena bokstäver, siffror och bindestreck och får innehålla högst 64 tecken).

### Med azd

Kommandogruppen står i `azd ai skill` (singular). Front matter-fältet `name` måste vara samma som färdighetsnamnet,
så använd en kopia av mappen vars `name` stämmer med färdigheten du skapar.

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

### Med SDK:t

`manage_skill.py` använder `project.beta.skills`. Det paketerar mappen som en zip-fil (med `SKILL.md` i arkivets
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

Uppladdning av en version gjorde den också till standardversion, så kör `default` när du vill återställa en tidigare version.

### Koppla till en agent och ställ en fråga

För att koppla krävs en region och ett projekt som stöder Microsoft Copilot-harnessen (förhandsversion). Lås en
version så att agenten inte ändras när standardversionen ändras:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Svaret följde färdighetens checklista, inklusive säkerhetssteget i version 2. Harness-agenter är
bara åtkomliga via sin egen agent-slutpunkt och behöver en konversation vid varje anrop, vilket
`ask` hanterar.

## 4. Rensa upp

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Ta bort färdighetsagenten med agents-API:t (`force`), och ta sedan bort inbäddningsdistributionen:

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
| Alices andra session minns inte | Extraheringen är asynkron. Vänta längre än `MEMORY_UPDATE_DELAY`eller öka `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` misslyckas med ett autentiseringsfel | azd har en egen inloggning: kör `azd auth login`. SDK-skriptet använder `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Använd `get_openai_client(agent_name=...)` som `manage_skill.py ask` också gör. |
| `conversation parameter is required` | Skapa en konversation först och skicka dess ID. |
| Uppladdning av färdighet avvisades | Utan citationstecken `name` och `description`, namnet är samma som färdighetsnamnet, högst 512 filer. |

## Vad som har verifierats

**Liveverifierat (10 december 2026, tillfälligt projekt, North Central US):** skapande av inbäddningsdistribution,
minneslager och agent; återkallning mellan konversationer för en användare och isolering för en annan;
`search_memories`, `delete_scope`, borttagning av lager och agent; skapande av SDK-färdighet, andra versionen, listning av
versioner, byte av standardversion, koppling till en Copilot-harness-agent, en `ask`, och borttagning av inbäddnings-
distribution.

**Inte liveverifierat:** de `azd ai skill` kommandon (azd-autentiseringen misslyckades i test
miljön, så de kontrollerades offline endast mot CLI-hjälpen), `azd ai skill download`, samt
att koppla en färdighet till en verktygslåda.

**Offlinekontroller:** `tests/test_memory_and_skills.py` kontrollerar färdighetens front matter och versioner, README-
kommandona och exempelhjälparna, utan nätverk.

## Källor

- [Minne i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Skapa och använda minne](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Färdigheter](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Använd verktyg och färdigheter med Copilot-harnessen](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Modellernas avvecklingsschema](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Formatet Agent Skills](https://agentskills.io)

## Nästa steg

Gå tillbaka till [lektion 5](../lesson-5-hosted-agents-production/README.md) för konversationslagring, eller
gå vidare till [lektion 6](../lesson-6-toolbox/README.md) för att styra verktyg och koppla färdigheter till en verktygslåda.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->