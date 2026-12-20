# Les 14: Langetermijngeheugen en herbruikbare vaardigheden voor Foundry-agents (preview)

> **Status: preview. Geleerd op 10 december 2026.** Geheugenopslag, de zoekfunctie voor geheugen, Foundry
> vaardigheden en het Microsoft Copilot-harnas zijn allemaal previewfuncties. Namen, limieten en regio's kunnen
> veranderen. Zie de [Aanvullende gebruiksvoorwaarden voor Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Wat je leert

- Hoe een **geheugenopslag** feiten over een gebruiker bewaart tussen gesprekken, en hoe dat verschilt van de
  gespreksopslag in [Les 5](../lesson-5-hosted-agents-production/README.md).
- Hoe je geheugen per gebruiker afbakent, aan een agent koppelt met de zoekfunctie voor geheugen en de
  herinneringen van een gebruiker verwijdert.
- Hoe je een **vaardigheid** (een versiebeheerbaar `SKILL.md` pakket)maakt, versie 2 publiceert en een vastgezette
  versie aan een agent koppelt.
- Hoe vaardigheden verschillen van de tools en MCP-servers die je hebt beheerd in [Les 6](../lesson-6-toolbox/README.md).

## Vereisten

| Benodigdheid | Details |
|------|--------|
| Foundry-project | Microsoft Foundry-project in een regio die geheugen ondersteunt (en het Copilot-harnas voor de stap waarin je de vaardigheid koppelt). Bekijk de Learn-pagina's in [Bronnen](#sources). |
| Rol | Foundry User op het project |
| Chatmodel | Een `gpt-5.1` implementatie (`FOUNDRY_MODEL`) |
| Inbeddingsmodel | Een embedding-implementatie in hetzelfde project (`MEMORY_EMBEDDING_MODEL`). Het voorbeeld van Learn gebruikt `text-embedding-3-small`. Controleer het modeluitfaseringsschema voordat je een keuze maakt. |
| Tools | Python 3.12+, aangemeld bij Azure CLI (`az login`), `azd` 1.40.2 of hoger met de `azure.ai.skills` 1.0.1-extensie |
| Pakketten | `pip install -r requirements.txt` (gebruikt `azure-ai-projects` 2.11.0) |
| Kosten | Voor de embedding-implementatie, modelaanroepen en geheugeneextractie worden kosten in rekening gebracht. Houd de capaciteit klein en ruim alles aan het einde op. |

## 1. Concepten

### Geheugen versus gespreksgeschiedenis

| | Gespreksopslag (Les 5) | Geheugenopslag (deze les, preview) | Geschiedenis die je zelf opslaat |
|---|---|---|---|
| Bevat | Elke beurt van één gesprek | Samengevatte gebruikersfeiten, samenvattingen en aangeleerde instructies | Wat je ook ontwerpt |
| Levensduur | Eén gesprek | Tussen gesprekken, gekoppeld aan een `scope` | Totdat je het verwijdert |
| Extractie | Geen (opnieuw afspelen) | Automatisch uitgevoerd door een chatmodel en daarna ingesloten om te doorzoeken | Je schrijft het |
| Vereist | Een gespreks-ID | Chatmodel, embedding-model en een scope per gebruiker | Een database en ophaalcode |
| Verwijderen | Het gesprek verwijderen | `delete_scope` voor één gebruiker, of de opslag verwijderen | Je code |

Gebruik geheugen voor feiten die de agent *heeft geleerd* over een persoon. Gebruik Foundry IQ of AI Search voor samengestelde
bedrijfskennis en bestandzoeken voor de eigen documenten van de gebruiker.

### Vaardigheden versus tools versus MCP

| | Tool of MCP-server ([Les 6](../lesson-6-toolbox/README.md)) | Vaardigheid (deze les, preview) |
|---|---|---|
| Wat het is | Een aanroepbaar eindpunt dat *iets* doet | Een map met een `SKILL.md` die het model vertelt *hoe* iets gedaan moet worden |
| Versiebeheer | Toolboxversies | Onveranderlijke vaardigheidsversies plus een verplaatsbare standaardversie |
| Voert code uit | Ja, op de server | Nee, het bestaat uit instructies (plus optionele referentiebestanden) |

Een vaardigheid kan worden vastgezet op een promptagent die het Microsoft Copilot-harnas gebruikt (preview), gekoppeld aan
een toolbox of gedownload naar een agentproject.

## 2. Geheugen

### De embedding-implementatie maken

Een geheugenopslag heeft een embedding-implementatie nodig. Maak er een in je Foundry-account (implementaties bevinden zich in het
account, niet in het abonnement). Capaciteit 1 is voldoende voor deze les. Als `Standard` niet wordt aangeboden
in je regio, gebruik dan `GlobalStandard`.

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

### De omgeving instellen

Kopieer `.env.example`, vul het in en exporteer het. Voorbeeld voor één sessie:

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

### De opslag en agent maken en vervolgens de demo uitvoeren

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` maakt de geheugenopslag (`MemoryStoreDefaultDefinition` met je chat- en embeddingmodellen,
waarbij gebruikersprofiel en chatsamenvatting zijn ingeschakeld) en een promptagent met `MemorySearchPreviewTool`. De scope van de tool
is `{{$userId}}`, die Foundry invult met de `x-memory-user-id` header die je bij elke aanroep meestuurt.

`demo` voert drie gesprekken uit:

1. Alice zegt dat ze vegetariër is, van donker gebrande koffie houdt en in Python werkt.
2. Het script wacht **één keer** (standaard 70 s) omdat extractie asynchroon is en door
   `update_delay`.
3. Een gloednieuw gesprek voor Alice vraagt wat ze moet bestellen. De agent herinnert zich haar feiten.
4. Een nieuw gesprek voor Bob stelt dezelfde vraag. De agent weet niets over hem.

Waargenomen uitvoer (ingekort):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### De herinneringen van een gebruiker bekijken en verwijderen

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

De vijf items bevatten profielgegevens, een samenvatting van een gesprek en twee *procedurele* items (aangeleerde
instructies). Procedureel geheugen is standaard ingeschakeld, dus verwacht meer dan alleen de feiten die je hebt ingevoerd.

### Privacy en veiligheid

- In geheugenopslag wordt persoonlijke informatie bewaard. Vertel gebruikers wat er wordt opgeslagen en geef hun een manier om dit te verwijderen
  (`delete_scope` per gebruiker; het verwijderen van de opslag kan niet ongedaan worden gemaakt).
- Gebruik `user_profile_details` om gevoelige gegevens uit te sluiten, en `default_ttl_seconds` (ingesteld bij het maken)
  voor automatische vervaldatum.
- Geheugen kan worden vergiftigd door promptinjectie. Gebruik Content Safety en test met tegenstrijdige invoer.
- Limieten: 100 scopes per opslag en 10.000 herinneringen per scope. Niet ondersteund met een VNet.

## 3. Vaardigheden

De twee vaardigheidsversies in deze map zijn `skills/dev-onboarding/v1` en `v2`. Versie 2 voegt een
verplichte stap voor beveiligingstraining toe. Elke map heeft frontmatter `SKILL.md` met `name` en `description` voor
matter (beide zonder aanhalingstekens; de naam bestaat uit kleine letters, cijfers en koppeltekens en is maximaal 64 tekens lang).

### Met azd

De opdrachtgroep is `azd ai skill` (enkelvoud). De frontmatter `name` moet overeenkomen met de naam van de vaardigheid,
gebruik dus een kopie van de map waarvan de `name` overeenkomt met de vaardigheid die je maakt.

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

`update` wijzigt nooit een bestaande versie; deze maakt de volgende versie. `--set-default-version` verplaatst de
standaardversie voor terugdraaien.

### Met de SDK

`manage_skill.py` gebruikt `project.beta.skills`. De map wordt ingepakt (met `SKILL.md` in de hoofdmap van het archief
root), waarna de naam wordt gecontroleerd en de map wordt geüpload.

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

Het uploaden van een versie maakte die ook tot standaardversie, dus voer `default` uit wanneer je wilt terugdraaien.

### Koppelen aan een agent en een vraag stellen

Voor koppeling is een regio en project nodig die het Microsoft Copilot-harnas ondersteunen (preview). Zet een
versie vast, zodat de agent niet verandert wanneer de standaardversie verandert:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Het antwoord volgde de checklist van de vaardigheid, inclusief de beveiligingsstap van versie 2. Harness-agents zijn
alleen bereikbaar via hun eigen agent-eindpunt en hebben bij elke aanroep een gesprek nodig; dit wordt afgehandeld door
`ask` .

## 4. Opruimen

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Verwijder de vaardigheidsagent met de agents-API (`force`), en verwijder daarna de embedding-implementatie:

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

## Problemen oplossen

| Symptoom | Oplossing |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Gebruik `--sku-name GlobalStandard`. |
| De tweede sessie van Alice herinnert zich niets | Extractie is asynchroon. Wacht langer dan `MEMORY_UPDATE_DELAY`, of verhoog `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` mislukt met een verificatiefout | azd gebruikt een eigen aanmelding: voer `azd auth login`uit. Het SDK-script gebruikt `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Gebruik `get_openai_client(agent_name=...)` als `manage_skill.py ask` dat ook doet. |
| `conversation parameter is required` | Maak eerst een gesprek en geef de ID ervan door. |
| Upload van vaardigheid geweigerd | Zonder aanhalingstekens `name` en `description`, naam is gelijk aan de vaardigheidsnaam, maximaal 512 bestanden. |

## Wat is geverifieerd

**Live (10 december 2026, tijdelijk project, North Central US):** het maken van de embedding-implementatie,
geheugenopslag en agent; herinnering aan eerdere gesprekken voor één gebruiker en isolatie voor een andere;
`search_memories`, `delete_scope`, verwijdering van opslag en agent; maken van een SDK-vaardigheid, tweede versie, lijst met
versies, omschakelen van standaardversie, koppelen aan een Copilot-harnasagent, één `ask`, en verwijderen van de embedding-
implementatie.

**Niet live geverifieerd:** de `azd ai skill` opdrachten (azd-verificatie is mislukt in de test
omgeving, dus ze zijn alleen offline gecontroleerd aan de hand van de CLI-help), `azd ai skill download`, en
het koppelen van een vaardigheid aan een toolbox.

**Offline:** `tests/test_memory_and_skills.py` controleert de frontmatter en versies van de vaardigheid, de README-
opdrachten en de voorbeeldhelpers, zonder netwerk.

## Bronnen

- [Geheugen in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Geheugen maken en gebruiken](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Vaardigheden](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Tools en vaardigheden gebruiken met het Copilot-harnas](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Modeluitfaseringsschema](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Indeling van Agent Skills](https://agentskills.io)

## Volgende stappen

Ga terug naar [Les 5](../lesson-5-hosted-agents-production/README.md) voor gespreksopslag, of
ga naar [Les 6](../lesson-6-toolbox/README.md) om tools te beheren en vaardigheden aan een toolbox te koppelen.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->