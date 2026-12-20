# Les 5: Gehoste agents in productie — opslag, geheugen en governance

In [Les 4](../lesson-4-agentdeployment/README.md) hebt u de Developer Onboarding
Agent als een **Microsoft Foundry Hosted Agent** geïmplementeerd en er een ChatKit-frontend voor geplaatst. Die
les beantwoordde de vraag *"hoe zet ik een agent in productie?"*. Deze les beantwoordt de vragen die daarna aan bod komen
in een onderneming: **Waar worden de gegevens van mijn agent opgeslagen? Wie beheert ze? Hoe voldoe ik aan de vereisten voor compliance,
netwerken en governance?**

Het belangrijkste idee in deze les is het verschil tussen een **Hosted Agent** en een
**Capability Host** — twee concepten die gemakkelijk met elkaar te verwarren zijn, maar totaal verschillende
problemen oplossen.

## Leerdoelen

Na afloop van deze les kunt u:

- Uitleggen wat een **Hosted Agent** u biedt (door Microsoft beheerde uitvoering) en wat deze **niet**.
- Kiezen wie de orkestratie beheert: een promptagent, de Microsoft Copilot-harnas **(preview)** in
  Foundry, of uw code voor gehoste agents.
- Uitleggen wat een **Capability Host** is en precies aangeven wanneer u er een nodig hebt.
- Kiezen tussen **basisinstelling van een agent** (door Microsoft beheerde opslag) en **standaardinstelling van een agent**
  (uw eigen Azure-resources gebruiken).
- Begrijpen hoe **gespreksgeschiedenis, bestandsuploads en vectorstores** worden opgeslagen en hoe u ze kunt omleiden naar uw eigen Azure Cosmos DB, Azure Storage en Azure AI Search.
  omleiden naar uw eigen Azure Cosmos DB, Azure Storage en Azure AI Search.
- Governancecontroles toepassen: datasoevereiniteit, privénetwerken en **goedkeuring van Hosted MCP-tools**.

---

## Vereisten

1. Voltooi [Les 4](../lesson-4-agentdeployment/README.md) — u hebt een gehoste agent geïmplementeerd.
2. Een **Microsoft Foundry** project en een Azure-account met toestemming om resources te maken
   (Cosmos DB, Storage, Azure AI Search) en rollen toe te wijzen in het abonnements/resourcegroep.
3. **Azure CLI** geverifieerd: `az login` (en `az account set --subscription <id>` als u
   meer dan één abonnement).
4. Als u de optionele inrichtingsprocedure volgt, **Azure CLI met Bicep** en quota voor
   het gekozen model, de SKU en de regio. Voor deze les hoeft u geen Python-pakketten te installeren.

> Deze les is voornamelijk conceptueel en gericht op het besturingsvlak. U kunt de les helemaal doorlezen zonder
> iets in te richten en de praktische oefeningen uitvoeren wanneer u klaar bent om een
> standaardinstelling te configureren.

---

## 1. Gehoste agents: wat Foundry voor u beheert

Een **Hosted Agent** is een agent waarvan de *uitvoeringsomgeving* volledig door Microsoft wordt beheerd
Foundry Agent Service. Wanneer u een gehoste agent implementeert (zoals u in Les 4 hebt gedaan), biedt Foundry:

- **Rekenkracht** — de runtime die uw agentcode en tools uitvoert.
- **Grootte van de rekenomgeving** — Foundry beheert de toewijzing van sandboxen; de `azure.yaml` aanvragen
  van Les 4 geven de CPU en het geheugen per sandbox aan.
- **Identiteit** — een beheerde identiteit voor de agent, zodat deze zich zonder geheimen bij Azure kan verifiëren.
- **Observabiliteit** — tracering en telemetrie (zie de sectie over observabiliteit in Les 3).
- **Sessiebeheer** — het platform beheert gehoste sessies. Aanroepers moeten nog steeds
  het gesprek identificeren, reacties aan elkaar koppelen of de geschiedenis meesturen die nodig is voor de volgende beurt.

> **Belangrijk punt:** U hoeft **niet** een Capability Host te configureren alleen om een *Hosted Agent* uit te voeren. Een
> gehoste agent werkt direct op door Microsoft beheerde infrastructuur.

> **Hostingoptie (preview).** Standaard beheert Foundry ook de rekenomgeving. Als uw
> organisatie agentworkloads binnen de grenzen van haar eigen Kubernetes-omgeving moet uitvoeren, kan Foundry
> dezelfde containeragent hosten op een **AKS-cluster dat u beheert**. Daarmee komt het clusterbeheer bij u te liggen
> en zijn er verschillen in functionaliteit. Zie [Les 8](../lesson-8-hosted-agents-on-aks/README.md).

### Een geïmplementeerde gehoste agent beheren

Open vanuit de **geïnitialiseerde implementatiemap** uit Les 4 de versie en het aanroepbare
eindpunt. `show` geeft aan of de versie actief is; `endpoint show` geeft aan hoe clients deze kunnen
bereiken. Geen van beide opdrachten verstuurt een modelaanvraag.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Gebruik de `agent_session_id` die wordt geretourneerd door `create` voor `SESSION_ID` hieronder (Bash). Deze sessie is een
VM-geïsoleerde sandbox, **geen** transcript. Normaal wordt er bij de eerste aanroep een aangemaakt;
maak er expliciet een aan als u vóór de eerste aanvraag een bestand wilt klaarzetten.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` geeft de actieve rekenomgeving vrij en behoudt de bestanden van een gewone sessie; `delete` permanent
verwijdert de sessie en de bestanden ervan. Geen van beide is een vervanging voor het verwijderen van een Responses-gesprek.
Foundry schaalt **per sessie**, en niet per replica: de CPU- en RAM-toewijzing uit Les 4 wordt in rekening gebracht
voor elke actieve sandbox, inclusief inactieve tijd tot de onderbreking. Controleer de [regionale beschikbaarheid van gehoste agents
en de prijzen](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
voordat u een implementatieregio kiest. Voor deze oefening zijn geen preview-schakelaars nodig.
Zie [Les 10: routines](../lesson-10-routines/README.md) (preview).
voor het automatisch aanroepen van de agent op basis van een timer of gebeurtenis. Zie voor evaluatiepoorten voor pull-aanvragen, rooktests en gefaseerde implementatie en promotie
[Les 13: CI/CD voor Agents](../lesson-13-agent-cicd/README.md).

---

## 2. Gehoste agent, promptagent of Copilot-harnas?

In [Les 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)koos u een agenttype
voordat u implementatiedetails koos. Een **Hosted Agent** gaat over *waar uw agent wordt uitgevoerd*, maar
de keuze van het type en de runtime bepaalt ook **wie de orkestratie beheert**. Foundry-hosting
uw code betekent niet dat Foundry de besturingsstroom bepaalt.

| Keuze in Foundry | Wie beheert de orkestratie? | Wat u onderhoudt | Kies dit wanneer |
|---|---|---|---|
| **Promptagent** | Foundry coördineert het geconfigureerde model en de ondersteunde tools | Een versiebeheerdefinitie: model, instructies en tools | De configuratie volstaat voor de taak |
| **Promptagent met Microsoft Copilot-harnas (preview)** | Microsoft beheert de lus, tools, vaardigheden, sandboxwerkruimte en ingebouwde delegatie aan subagents | De promptagentdefinitie en de beoordeelde tools en vaardigheden | U hebt werk met meerdere stappen en tools, vaardigheden, bestanden of opdrachten nodig, zonder de runtime te beheren |
| **Gehoste agent** | U beheert het framework en de besturingsstroom van de toepassing; Foundry beheert de hosting | Code, container, afhankelijkheden, middleware en herstelgedrag | U hebt aangepaste status, vertakkingen, menselijke goedkeuringen, overdrachten of orkestratie van meerdere agents nodig |

Het harnas is een **runtimekeuze voor een promptagent**, en geen ander agenttype. Promptagents
worden met of zonder harnas aangeroepen via de Responses API. Kies een gehoste agent als
u het framework, de afhankelijkheden of het procesmodel wilt aanpassen in plaats van de
beheerde lus te configureren. Veerkracht bij langdurige uitvoering voor gehoste agents is op
**28 oktober 2026**; algemeen beschikbaar geworden; uw toepassing heeft nog steeds controlepunten en bescherming tegen dubbele acties nodig.
Deze functie wordt niet ingeschakeld door alleen een gesprek te behouden.

> **Belangrijk punt:** Het Microsoft Copilot-harnas in Foundry is een **(preview)**. Selecteer het alleen bij het
> maken van een agent; een bestaande agent overschakelen wordt niet ondersteund. Uw eigen model gebruiken wordt niet
> ondersteund en Microsoft raadt deze preview-runtime niet aan voor productieworkloads.

Houd de keuze voor gegevensopslag gescheiden. **Capability Hosts** bepalen nog steeds waar de gegevens van Agent Service worden opgeslagen
ongeacht het gekozen agenttype; ze bepalen niet welke orkestratie-engine wordt gebruikt.
De gesprekswerkruimte van het harnas vervangt geen duurzame uitvoeropslag, en een
Capability Host is geen schakelaar om de gegevens van elk sandboxbestand of elke externe tool om te leiden.
Controleer de opslag- en goedkeuringsgrenzen van elke verbonden service.

Copilot Studio biedt het Microsoft Copilot-harnas ook naast het standaardharnas.
De natuurlijke-taalauteurservaring **(preview)**, vaardigheden, hooks, systeemeigen Code Interpreter en geheugen
**(preview)** hebben eigen ondersteuningsvoorwaarden en gebruiksafhankelijke facturering via Copilot Credits.
De upgradefunctie van Studio **(preview)** maakt van een standaardagent een nieuwe harnasagent in plaats van
de bestaande agent ter plekke om te schakelen.
Pas de previewbeperkingen of factureringsaannames van Foundry niet toe op een ander platform.

---

## 3. Gehoste agents versus Capability Hosts

**Gehoste agents en Capability Hosts lossen verschillende problemen op.**

**Gehoste agents** bieden de door Microsoft beheerde uitvoeringsomgeving, inclusief rekenkracht, schaling,
identiteit, observabiliteit en sessiebeheer. U hebt **geen** Capability Hosts nodig om alleen een
Hosted Agent uit te voeren.

**Capability Hosts** zijn alleen nodig als u wilt dat Agent Service gebruikmaakt van **door de klant beheerde
resources** in plaats van door Microsoft beheerde opslag. Als de standaardinstellingen voor
door Microsoft beheerde opslag, vectorzoekopdrachten en gespreksopslag volstaan, is **geen configuratie van een Capability Host
nodig.**

Als uw organisatie **datasoevereiniteit, nalevingsmaatregelen of opslag in uw eigen
Azure Cosmos DB-, Azure Storage Account- en Azure AI Search-resources**, vereist,
configureert u Capability Hosts om Agent Service met die resources te verbinden.
Kies de netwerkinstellingen afzonderlijk: privénetwerken worden ondersteund met basis- of standaardinstellingen,
onder voorbehoud van de [netwerkvereisten](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Kort gezegd:

> Een **Hosted Agent** gaat over *waar uw agent wordt uitgevoerd*. Een **Capability Host** gaat over *waar de gegevens van uw
> agent worden opgeslagen*.

| Onderwerp | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Rekenkracht / schaling / identiteit | ✅ Inbegrepen | — |
| Observabiliteit / tracering | ✅ Inbegrepen | — |
| Gespreks- en thread-sessiebeheer | ✅ Inbegrepen | Omleiding *van de opslaglocatie* |
| Waar de gespreksgeschiedenis wordt opgeslagen | Standaard beheerd door Microsoft | Uw Azure Cosmos DB |
| Waar geüploade bestanden worden opgeslagen | Standaard beheerd door Microsoft | Uw Azure Storage Account |
| Waar vectorinsluitingen worden opgeslagen | Standaard beheerd door Microsoft | Uw Azure AI Search |
| Vereist om een agent uit te voeren? | Alleen als u voor het type gehoste agent kiest | ❌ Nee — optioneel |
| Vereist voor datasoevereiniteit / Uw eigen opslag gebruiken? | ❌ Op zichzelf niet voldoende | ✅ Ja |

---

## 4. Basis- versus standaardinstelling van een agent

Foundry beschrijft de twee gegevensconfiguraties als **basis** en **standaard** instelling van een agent.

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Wanneer u de basisinstelling kunt blijven gebruiken (geen Capability Host)

- Ontwikkeling, prototyping en testen.
- Interne tools waarvoor door Microsoft beheerde opslag voldoet aan uw beleid voor gegevensverwerking.
- U wilt zo snel mogelijk een werkende agent met zo weinig mogelijk infrastructuur.

### Wanneer u de standaardinstelling nodig hebt (Capability Hosts)

- **Datasoevereiniteit** — ondersteunde gegevens van Agent Service moeten in uw Azure-abonnement/en regio blijven.
- **Beveiligingsbeheer** — u moet uw eigen opslagaccounts, databases en zoekservices gebruiken.
- **Compliance** — u hebt wettelijke of organisatorische vereisten voor de opslaglocatie van gegevens.

Alleen privénetwerken vereisen geen standaardinstelling. Zowel de basis- als standaardinstelling ondersteunen
uw eigen virtuele netwerken; bij de standaardinstelling worden ondersteunde agentgegevens bovendien in uw resources opgeslagen.

> **Aanbeveling van Microsoft:** gebruik *afzonderlijke* Foundry-accounts en/projecten voor standaard- en
> basisinstellingen. Bestaande agentdefinities, bestanden, gesprekken en vectorstores **worden niet
> gemigreerd** wanneer u van opslag wisselt. Experimenteer niet met uw werkende project uit Les 4.

---

## 5. Hoe Capability Hosts werken

Een **Capability Host** is een subresource die u configureert op **twee niveaus:**: het Foundry- **account**
en het Foundry- **project**. De Capability Host vertelt Agent Service waar agentgegevens moeten worden opgeslagen en verwerkt:
gespreksgeschiedenis, bestandsuploads en vectorstores.

Twee regels zijn bijzonder belangrijk:

1. **Account vóór project.** U kunt geen Capability Host op projectniveau maken tenzij er al een
   Capability Host op accountniveau bestaat.
2. **Configuratie wordt niet overgenomen.** De **project** Capability Host is wat Agent Service
   daadwerkelijk raadpleegt om te bepalen welke opslag-,/gespreks- en/vectorresources moeten worden gebruikt. Verbindingen op accountniveau
   worden *niet* automatisch door een project gebruikt — de Capability Host van het project moet er
   expliciet naar verwijzen.

### Verbindingen die nodig zijn voor de standaardinstelling

Capability Hosts verwijzen naar **verbindingen** (die in uw Foundry-account of/project) zijn gemaakt en naar
uw Azure-resources verwijzen:

| Eigenschap van de Capability Host | Slaat op | Uw Azure-resource |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agentdefinities en gespreksgeschiedenis | Azure Cosmos DB |
| `storageConnections` | Bestandsuploads / blobopslag | Azure Storage Account |
| `vectorStoreConnections` | Vectorinsluitingen voor ophalen/zoekopdrachten | Azure AI Search |
| `aiServicesConnections` *(optioneel)* | Uw eigen modelimplementaties | Azure OpenAI |

Elke verbinding moet het `authType`, `category`, `target` (service **eindpunt-URL**, en niet de
resource-id)en `metadata.ResourceId` (de volledige Azure-resource-id) ingevuld hebben, anders kan Agent Service
de resource tijdens runtime niet vinden.

### De Capability Hosts configureren (besturingsvlak)

Gebruik voor een nieuwe testomgeving de Bicep-sjabloon van Microsoft voor de [standaardinstelling](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Deze richt de opslagservices in of maakt er verbinding mee, configureert de verbindingen en roltoewijzingen
en maakt de Capability Hosts in de vereiste volgorde. Lees de parameters van de sjabloon **voordat u**
de sjabloon implementeert: selecteer de ondersteunde `gpt-5.1` modelversie en capaciteit voor uw regio in plaats van
een standaardmodel te accepteren, en controleer de optionele telemetrieresources. Hieraan kunnen kosten verbonden zijn
ook als niemand de agent aanroept. Gebruik de [instelling voor privénetwerken](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
in plaats van de sjabloon voor openbare netwerken wanneer dat nodig is.

De volgende **Azure Resource Manager** aanvragen illustreren alleen de twee capability-host
resources; ze **geen** maken de achterliggende services, machtigingen of verbindingen aan. Maak eerst
de **account-** capability host en wacht tot deze succesvol is ingericht:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Maak vervolgens de **project-** capability host die naar je verbindingen verwijst:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Beperkingen om rekening mee te houden:**
> - **Eén capability host per bereik.** Een tweede op hetzelfde bereik retourneert `409 Conflict`.
> - **Geen updates.** Als je de configuratie wilt wijzigen, moet je **de capability host verwijderen en opnieuw maken** .
> - **Verwijderen is onomkeerbaar.** Als je een capability host verwijdert, verliezen agents de toegang tot de bestanden,
>   gesprekken en vector stores waarnaar deze verwees.

### Controleer of het werkt

Voer na de configuratie een testgesprek uit en controleer of:

- Gesprekken verschijnen in **je Azure Cosmos DB**.
- Geüploade bestanden verschijnen in **je Azure Storage-account**.
- Vectorgegevens verschijnen in **je Azure AI Search-index**.

---

## 6. Geheugen- en contextbeheer

‘Sessiebeheer’ (een functie van Hosted Agent) en ‘waar threads worden opgeslagen’ (een Capability Host
betreffen) zorgen samen voor het **geheugen**:

- Een **Foundry-gesprek** bevat geordende chatitems. Je kunt ook met de Responses API
  aanroepen aan elkaar koppelen via `previous_response_id`, zoals in de rooktests van les 4. Dit is niet
  hetzelfde als het opslaan van willekeurige processtatus of het onthouden van alle eerdere chats.
- Bij de **basisconfiguratie**, blijft de thread- en/gespreksstatus opgeslagen in door Microsoft beheerde opslag.
- Bij de **standaardconfiguratie**, wordt diezelfde status opgeslagen in **je Azure Cosmos DB** via
  `threadStorageConnections` — zodat je beschikt over een duurzame, doorzoekbare gespreksgeschiedenis onder jouw beheer.

De **ChatKit-thread** van les 4 is een afzonderlijke registratie in de SQLite-database van de backend. De
recente items worden bij het volgende verzoek opnieuw afgespeeld. Een Capability Host **verplaatst** die
database, traces, MCP-verkeer of gegevens van externe tools niet naar Cosmos DB. Houd bij het ontwerpen van bewaartermijnen, toegangs- en verwijderingsbeleid
afzonderlijk rekening met die kopieën.

**Langetermijngeheugen (preview).** Een gesprek onthoudt één chat. Als je feiten over een gebruiker
uit verschillende gesprekken wilt onthouden, gebruik je een Foundry-geheugenopslag, die wordt behandeld in
[les 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Checklist voor governance en beveiliging

Gebruik deze checklist wanneer je een gehoste agent van prototype naar productie brengt:

- [ ] **Leg het type agent en de keuze voor de runtime vast;** zet preview-runtimes zoals de
      Microsoft Copilot-harnas **(previewversie)** in Foundry niet in productie in.
- [ ] **Kies tussen de basis- en standaardconfiguratie** aan de hand van de vragen in §4 en leg de keuze vast.
- [ ] **Gegevenssoevereiniteit:** configureer indien nodig Capability Hosts zodat de gespreksgeschiedenis
      (Cosmos DB)en bestanden (Storage)en vectoren (AI Search) binnen je abonnement/en regio blijven.
- [ ] **Privénetwerken:** kies een ondersteunde BYO-configuratie voor een virtueel netwerk voor de basis- of
      standaardconfiguratie en controleer uitgaande afhankelijkheden in plaats van aan te nemen dat al het toolverkeer
      binnen je netwerk blijft.
- [ ] **RBAC:** ken alleen de minimaal benodigde machtigingen toe. Voor het maken van capability hosts is **Contributor** vereist voor het
      Foundry-account; voor het toewijzen van toegang tot je Azure-resources is **User Access Administrator**
      of **Owner**.
- [ ] **Governance van Hosted MCP-tools:** controleer elke MCP-server die je agent kan aanroepen en stel een
      **goedkeuringsmodus** ((zie §8))in. Stel nooit een niet-gecontroleerde externe tool beschikbaar aan een productieagent.
- [ ] **Waarneembaarheid:** controleer of tracing/en telemetrie zijn ingeschakeld ((les 3)) zodat je toolaanroepen kunt controleren.
- [ ] **Kosten:** BYO-resources ((Cosmos DB, AI Search, Storage)) worden gefactureerd aan *je* abonnement —
      bepaal de capaciteit en houd ze in de gaten. Bij de basisconfiguratie is opslag inbegrepen in de beheerde service.

---

## 8. Gehoste MCP-tools en goedkeuringsworkflows

De Developer Onboarding Agent uit les 4 gebruikt al een **gehoste MCP-tool** — de
[Microsoft Learn MCP-server](https://learn.microsoft.com/en-us/training/support/mcp) — toegevoegd met:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Het **Model Context Protocol ((MCP))** is een open standaard waarmee een agent via een uniforme interface externe tools kan vinden en aanroepen.
Met **gehoste MCP-tools** kan Foundry namens de
agent een MCP-server aanroepen. In productie zijn twee governance-instrumenten van belang:

- **`approval_mode`** — bepaalt of een menselijke/aanroeper elke toolaanroep moet goedkeuren.
  - `never_require` is handig voor een vertrouwde, alleen-lezen server zoals Microsoft Learn.
  - Voor servers die gegevens kunnen **schrijven** of toegang hebben tot gevoelige systemen, is goedkeuring vereist zodat een aanroep
    wordt gecontroleerd voordat deze wordt uitgevoerd. Dit is je **goedkeuringsworkflow**.
- **Servertoelatingslijst** — maak alleen verbinding met MCP-servers die je hebt gecontroleerd en vertrouwt. Behandel een MCP-
  URL zoals elke andere productieafhankelijkheid.

> **Ontwerpoefening:** wijzig het beleid op papier naar `always_require`. Waar zou je
> de toolnaam en argumenten weergeven, de beoordelaar laten verifiëren en diens goedkeuring of afwijzing
> terugsturen naar de agent? De tekstgebaseerde ChatKit-adapter van les 4 **implementeert** die heen-en-terugcommunicatie niet;
> alleen de vlag wijzigen maakt geen bevestigingsinterface.

---

## Wat is gevalideerd

Gecontroleerd op 10 december 2026 met `azd` 1.40.2 en `azure.ai.agents` 1.3.1 op basis van een tijdelijk
Microsoft Foundry-project, met de agent uit les 4.

- **Live uitgevoerd:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` en `delete --force`.
- **Live uitgevoerd via de SDK, niet via de CLI:** voor het maken, weergeven en tonen van een sessie. De aanmeldingsvertraging op de
  testcomputer zorgde ervoor dat de overeenkomstige `azd ai agent sessions create`, `list` en `show` aanroepen af en toe mislukten; daarom zijn
  de exacte opdrachten in [Een geïmplementeerde gehoste agent beheren](#operate-a-deployed-hosted-agent) niet
  live geverifieerd voor die drie subopdrachten (ze bestaan wel in de CLI-help).
- **Niet uitgevoerd:** een standaardconfiguratie met Capability Hosts ((secties 3 tot en met 5)), eigen opslag en de
  governancechecklist. Beschouw die secties als ontwerprichtlijnen en controleer elke opdracht op de gekoppelde
  Learn-pagina voordat je deze in je omgeving uitvoert.

---

## Praktische oefeningen

1. **Classificeer een scenario.** Bepaal voor elk van de volgende scenario's of het om een *basis-* of *standaard-* configuratie gaat en onderbouw je keuze:
   (a) een hackathondemo, (b) een onboardingassistent voor de gezondheidszorg die persoonsgegevens verwerkt, (c) een interne
   FAQ-bot, (d) een bankagent die alle gegevens in de regio moet houden.
2. **Breng de opslag in kaart.** Geef voor de agent uit les 4 aan welke eigenschap van de capability host het volgende opslaat:
   de (a) chatgeschiedenis, (b) geüploade personeelsbestanden, (c) vectorinsluitingen.
3. **Ontwerp een goedkeuringsworkflow.** Voeg een hypothetische MCP-tool ‘Jira-ticket maken’ toe aan de agent.
   Wat `approval_mode` zou je gebruiken en waarom?
4. **Kostenafweging.** Schrijf twee of drie zinnen over de kostenimplicaties van de overstap van de basis-
   naar de standaardconfiguratie voor een agent met veel verkeer.
5. **Classificeer een scenario: promptagent, promptagent + Copilot-harnas of gehoste agent.**
   Kies voor (a) een FAQ met ondersteunde zoektools, (b) een experiment dat alleen in preview beschikbaar is en waarin
   bestanden worden onderzocht met skills en shellopdrachten, en (c) een productie-onboardingworkflow met aangepaste
   middleware, goedkeuringen en specialistische overdrachten. Leg uit wie de orkestratie beheert en waarom het
   Microsoft Copilot-harnas **(preview)** in Foundry geen productieoptie is.

---

## Bronnen

- [Bicep-sjabloon voor de standaardconfiguratie en vereisten](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standaardconfiguratie van agents (ingebouwde gereedheid voor ondernemingen)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Je eigen resources gebruiken](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Je agentomgeving instellen (basis- versus standaardconfiguratie)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Privénetwerken instellen voor Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Een verbinding toevoegen aan je project](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP-server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Overzicht van Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Het Microsoft Copilot-harnas gebruiken met promptagents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Aankondiging van Microsoft Copilot-harnas en veerkracht van gehoste agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents op basis van het Microsoft Copilot-harnas in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Declaratieve agents en agents met een aangepaste engine voor Microsoft 365 Copilot vergelijken](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework-integratie met Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Veerkracht voor langlopende gehoste agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Netwerkopties voor Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Gehoste agent op je eigen AKS-cluster (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — zie [les 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnassen in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Upgraden naar het Microsoft Copilot-harnas in Copilot Studio (preview)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Opschonen:** Als je een speciaal lab hebt ingericht, controleer dan de resources en verwijder de resourcegroep van het lab
wanneer je klaar bent. Alleen de agent verwijderen stopt de facturering van de eigen
zoek-, database-, opslag- of bewakingsresources niet. Verwijder geen gedeelde resources.

**Vorige:** [Les 4 — Agentimplementatie](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Volgende:** [Les 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->