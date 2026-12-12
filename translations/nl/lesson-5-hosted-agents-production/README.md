# Les 5: Gehoste agents in productie — opslag, geheugen en governance

In [Les 4](../lesson-4-agentdeployment/README.md) hebt u de Developer Onboarding
Agent geïmplementeerd als een **Microsoft Foundry Hosted Agent** en er een ChatKit-frontend voor geplaatst. Die
les beantwoordde de vraag *"hoe zet ik een agent in productie?"*. Deze les beantwoordt de vragen die daarna komen
in een onderneming: **Waar worden de gegevens van mijn agent opgeslagen? Wie beheert ze? Hoe voldoe ik aan compliance-,
netwerk- en governancevereisten?**

Het belangrijkste idee in deze les is het verschil tussen een **Hosted Agent** en een
**Capability Host** — twee concepten die gemakkelijk met elkaar worden verward, maar heel verschillende
problemen oplossen.

## Leerdoelen

Na afloop van deze les kunt u:

- Uitleggen wat een **Hosted Agent** u biedt (door Microsoft beheerde uitvoering) en wat deze **niet**.
- Bepalen wie de orkestratie beheert: een promptagent, de Microsoft Copilot-harnas **(preview)** in
  Foundry, of uw gehoste-agentcode.
- Uitleggen wat een **Capability Host** is en precies wanneer u er een nodig hebt.
- Kiezen tussen **een basisconfiguratie voor agents** (door Microsoft beheerde opslag) en **een standaardconfiguratie voor agents**
  (uw eigen Azure-resources meebrengen).
- Begrijpen hoe **gespreksgeschiedenis, bestandsuploads en vectorstores** worden bewaard en hoe u deze kunt
  omleiden naar uw eigen Azure Cosmos DB, Azure Storage en Azure AI Search.
- Governancecontroles toepassen: datasoevereiniteit, privénetwerken en **goedkeuring van Hosted MCP-tools**.

---

## Vereisten

1. Voltooid [Les 4](../lesson-4-agentdeployment/README.md) — u hebt een gehoste agent geïmplementeerd.
2. Een **Microsoft Foundry** project en een Azure-account met machtigingen om resources te maken
   (Cosmos DB, Storage, Azure AI Search) en rollen toe te wijzen in het abonnement/en de resourcegroep.
3. **Azure CLI** geverifieerd: `az login` (en `az account set --subscription <id>` als u
   meer dan één abonnement hebt).
4. Als u de optionele inrichtingsprocedure volgt, **Azure CLI met Bicep** en quota voor
   het gekozen model, de SKU en de regio. Voor deze les hoeft u geen Python-pakketten te installeren.

> Deze les is voornamelijk conceptueel en gericht op het besturingsvlak. U kunt deze helemaal doorlezen zonder
> iets in te richten en vervolgens de praktische oefeningen doen wanneer u klaar bent om een
> standaardconfiguratie in te stellen.

---

## 1. Gehoste agents: wat Foundry voor u beheert

Een **Hosted Agent** is een agent waarvan de *uitvoeringsomgeving* volledig door Microsoft wordt beheerd
via Foundry Agent Service. Wanneer u een gehoste agent implementeert (zoals u deed in Les 4), biedt Foundry:

- **Rekenkracht** — de runtime die uw agentcode en tools uitvoert.
- **Rekenkrachttoewijzing** — Foundry beheert de toewijzing van sandboxen; de `azure.yaml` aanvragen
  van Les 4 bepalen de CPU en het geheugen voor elke sandbox.
- **Identiteit** — een beheerde identiteit voor de agent, zodat deze zich zonder geheimen kan aanmelden bij Azure.
- **Waarneembaarheid** — tracering en telemetrie (zie de sectie over waarneembaarheid in Les 3).
- **Sessiebeheer** — het platform beheert gehoste sessies. Aanroepers moeten nog steeds
  het gesprek identificeren, reacties aan elkaar koppelen of de geschiedenis meesturen die nodig is voor de volgende beurt.

> **Belangrijk punt:** U hoeft **geen** Capability Host te configureren alleen om een *Hosted* Agent uit te
> voeren. Een gehoste agent werkt direct op door Microsoft beheerde infrastructuur.

> **Hostingoptie (preview).** Standaard beheert Foundry ook de rekenkracht. Als uw
> organisatie agentworkloads binnen de grenzen van een eigen Kubernetes-cluster moet uitvoeren, kan Foundry
> dezelfde containeragent hosten op een **AKS-cluster dat u zelf beheert**. Daarmee komen de clusteractiviteiten bij u te liggen
> en zijn er verschillen in functionaliteit. Zie [Les 8](../lesson-8-hosted-agents-on-aks/README.md).

### Een geïmplementeerde gehoste agent beheren

Bekijk vanuit de **geïnitialiseerde implementatiemap** uit Les 4 de versie en het aanroepbare
eindpunt. `show` geeft aan of de versie actief is; `endpoint show` geeft aan hoe clients deze kunnen
bereiken. Geen van beide opdrachten verstuurt een modelaanvraag.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Gebruik de `agent_session_id` die wordt geretourneerd door `create` voor `SESSION_ID` hieronder (Bash). Deze sessie is een
sandbox geïsoleerd in een VM, **geen** transcript. Normaal maakt de eerste aanroep er een voor u;
maak er zelf een aan wanneer u vóór de eerste aanvraag een bestand moet klaarzetten.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` geeft rekenkracht vrij en behoudt de bestanden van een gewone sessie; `delete` verwijdert
de sessie en de bestanden permanent. Geen van beide is een vervanging voor het verwijderen van een Responses-gesprek.
Foundry schaalt **per sessie**, en niet per replica: de CPU- en RAM-toewijzing uit Les 4 wordt gefactureerd
voor elke actieve sandbox, inclusief inactieve tijd totdat deze wordt opgeschort. Controleer de [regionale beschikbaarheid en prijzen van gehoste agents
voordat u een implementatieregio kiest. Voor deze oefening zijn geen previewschakelaars nodig.](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
Om de agent automatisch op een timer of gebeurtenis aan te roepen, zie
Les 10: routines [preview](../lesson-10-routines/README.md) (Zie voor evaluatiepoorten voor pull-aanvragen, rooktests, gefaseerde implementatie en promotie).
Les 13: CI
[CD voor Agents/2. Gehoste agent, promptagent of Copilot-harnas?](../lesson-13-agent-cicd/README.md).

---

## In

Les 1 [, koos u een agenttype](../lesson-1-agent-design/README.md#choosing-an-agent-type)voordat u de implementatiedetails koos. Een
Hosted Agent **gaat over** waar uw agent wordt uitgevoerd *maar*, de keuze van type en runtime bepaalt ook
wie de orkestratie beheert **Foundry-hosting**. uw code betekent niet dat Foundry de besturingsstroom bepaalt.
Keuze in Foundry

| Wie beheert de orkestratie? | Wat u onderhoudt | Kies dit wanneer | Promptagent |
|---|---|---|---|
| **Foundry coördineert het geconfigureerde model en de ondersteunde tools** | Een versiebeheerdefinitie: model, instructies en tools | De configuratie volstaat voor de taak | Promptagent met Microsoft Copilot-harnas |
| **preview (Microsoft beheert de lus, tools, vaardigheden, sandboxwerkruimte en ingebouwde delegatie aan subagents)** | De promptagentdefinitie en beoordeelde tools en vaardigheden | U hebt werk met meerdere stappen, tools, vaardigheden, bestanden of opdrachten nodig zonder de runtime te beheren | Gehoste agent |
| **U beheert de frameworks- en toepassingsbesturingsstroom; Foundry beheert de hosting** | Code, container, afhankelijkheden, middleware en herstelgedrag | U hebt aangepaste status, vertakkingen, menselijke goedkeuringen, overdrachten of orkestratie van meerdere agents nodig | Het harnas is een |

runtimekeuze voor een promptagent **en geen ander agenttype. Promptagents**, met of zonder harnas worden aangeroepen via de Responses API. Kies een gehoste agent als
u het framework, de afhankelijkheden of het procesmodel moet wijzigen in plaats van de
beheerde lus te configureren. Langdurige veerkracht voor gehoste agents werd algemeen beschikbaar op
28 oktober 2026
**uw toepassing heeft nog steeds controlepunten en bescherming tegen dubbele acties nodig.**; Dit wordt niet ingeschakeld door alleen een gesprek te bewaren.
Belangrijk punt

> **Het Microsoft Copilot-harnas in Foundry is:** preview **(Selecteer dit alleen bij)**. het maken van een agent; een bestaande agent omzetten wordt niet ondersteund. Uw eigen model meenemen wordt niet
> ondersteund en Microsoft raadt deze preview-runtime niet aan voor productieworkloads.
> Houd de gegevenskeuze gescheiden.

Capability Hosts **bepalen nog steeds waar ondersteunde Agent Service-gegevens** worden opgeslagen, ongeacht het gekozen agenttype; ze kiezen niet de orkestratie-engine.
De gesprekswerkruimte van het harnas vervangt geen duurzame uitvoeropslag, en een
Capability Host is geen schakelaar om de gegevens van elk sandboxbestand of elke externe tool om te leiden.
Controleer de opslag- en goedkeuringsgrenzen van elke verbonden service.
Copilot Studio biedt naast het standaardharnas ook het Microsoft Copilot-harnas.

De authoring in natuurlijke taal
preview **(vaardigheden, hooks, native Code Interpreter en geheugen)**, preview
**(hebben hun eigen ondersteunings- en gebruiksafhankelijke facturering in Copilot Credits.)** De upgradepreview van Studio
preview **(maakt een nieuwe harnasagent op basis van een standaardagent in plaats van)** de bestaande agent ter plekke om te zetten.
Pas de previewbeperkingen of factureringsaannames van Foundry niet toe op een ander platform.
3. Hosted Agents versus Capability Hosts

---

## Hosted Agents en Capability Hosts lossen verschillende problemen op

**Hosted Agents.**

**bieden de door Microsoft beheerde uitvoeringsomgeving, inclusief rekenkracht, schaling,** identiteit, waarneembaarheid en sessiebeheer. U hebt
geen **Capability Hosts nodig om gewoon** een Hosted Agent uit te voeren.
Capability Hosts

**zijn alleen nodig wanneer u wilt dat Agent Service gebruikmaakt van** door de klant beheerde **resources
in plaats van door Microsoft beheerde opslag. Als u tevreden bent met de standaard** door Microsoft beheerde opslag, vectorzoekfunctie en gespreksopslag,
is er geen **configuratie van een Capability Host
nodig.**

Als uw organisatie **datasoevereiniteit, compliancecontroles of opslag in eigen
Azure Cosmos DB-, Azure Storage Account- en Azure AI Search-resources**, vereist,
configureert u Capability Hosts om Agent Service met die resources te verbinden.
Kies netwerken afzonderlijk: privénetwerken worden ondersteund met zowel de basis- als standaardconfiguratie,
afhankelijk van de [netwerkvereisten](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

In één zin:

> Een **Hosted Agent** gaat over *waar uw agent wordt uitgevoerd*. Een **Capability Host** gaat over *waar de gegevens van uw
> agent worden opgeslagen*.

| Aandachtspunt | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Rekenkracht / schaling / identiteit | ✅ Geboden | — |
| Waarneembaarheid / tracering | ✅ Geboden | — |
| Gespreks- en thread-sessiebeheer | ✅ Geboden | Omleiding *van de opslaglocatie* |
| Waar de gespreksgeschiedenis wordt opgeslagen | Standaard beheerd door Microsoft | Uw Azure Cosmos DB |
| Waar geüploade bestanden worden opgeslagen | Standaard beheerd door Microsoft | Uw Azure Storage Account |
| Waar vectorembeddings worden opgeslagen | Standaard beheerd door Microsoft | Uw Azure AI Search |
| Vereist om een agent uit te voeren? | Alleen als u het agenttype Hosted Agent kiest | ❌ Nee — optioneel |
| Vereist voor datasoevereiniteit / Eigen opslag gebruiken? | ❌ Op zichzelf niet voldoende | ✅ Ja |

---

## 4. Basis- versus standaardconfiguratie voor agents

Foundry beschrijft de twee gegevensconfiguraties als **basis** en **standaard** configuratie voor agents.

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

### Wanneer u de basisconfiguratie kunt blijven gebruiken (geen Capability Host)

- Ontwikkeling, prototyping en testen.
- Interne hulpprogramma's waarbij door Microsoft beheerde opslag voldoet aan uw beleid voor gegevensverwerking.
- U wilt zo snel mogelijk een werkende agent met zo weinig mogelijk infrastructuur.

### Wanneer u de standaardconfiguratie nodig hebt (Capability Hosts)

- **Datasoevereiniteit** — ondersteunde Agent Service-gegevens moeten in uw Azure-abonnement/en regio blijven.
- **Beveiligingscontrole** — u moet uw eigen opslagaccounts, databases en zoekservices gebruiken.
- **Compliance** — u hebt wettelijke of organisatorische vereisten voor de opslaglocatie van gegevens.

Alleen privénetwerken vereisen geen standaardconfiguratie. Zowel de basis- als de standaardconfiguratie ondersteunt
eigen virtuele netwerken; de standaardconfiguratie plaatst ondersteunde agentgegevens bovendien in uw resources.

> **Aanbeveling van Microsoft:** gebruik *afzonderlijke* Foundry-accounts/en projecten voor de standaard- en
> basisconfiguratie. Bestaande agentdefinities, bestanden, gesprekken en vectorstores **worden niet
> gemigreerd** wanneer u de opslag wijzigt. Experimenteer niet met uw werkende project uit Les 4.

---

## 5. Hoe Capability Hosts werken

Een **Capability Host** is een subresource die u configureert op **twee niveaus:**: het Foundry- **account**
en het Foundry- **project**. Hiermee geeft u Agent Service aan waar agentgegevens moeten worden opgeslagen en verwerkt:
gespreksgeschiedenis, bestandsuploads en vectorstores.

Twee regels zijn het belangrijkst:

1. **Eerst account, dan project.** U kunt geen capability host voor een project maken tenzij er al een
   capability host op accountniveau bestaat.
2. **Configuratie wordt niet overgenomen.** De capability host van het **project** is wat Agent Service
   daadwerkelijk raadpleegt om te bepalen welke opslag-/en gespreks-/vectorresources moeten worden gebruikt. Verbindingen op accountniveau
   worden *niet* automatisch door een project gebruikt — de capability host van het project moet er
   expliciet naar verwijzen.

### Verbindingen die een standaardconfiguratie nodig heeft

Capability hosts verwijzen naar **verbindingen** (die zijn gemaakt in uw Foundry-account/en -project) en die verwijzen naar
uw Azure-resources:

| Eigenschap van capability host | Slaat op | Uw Azure-resource |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agentdefinities en gespreksgeschiedenis | Azure Cosmos DB |
| `storageConnections` | Bestandsuploads / blobopslag | Azure Storage Account |
| `vectorStoreConnections` | Vectorembeddings voor ophalen/zoeken | Azure AI Search |
| `aiServicesConnections` *(optioneel)* | Uw eigen modelimplementaties | Azure OpenAI |

Elke verbinding moet bevatten `authType`, `category`, `target` (de **eindpunt-URL van de service**, en niet de
resource-ID), en moet `metadata.ResourceId` (de volledige Azure-resource-ID) ingevuld hebben, anders kan Agent Service
de resource tijdens runtime niet vinden.

### De capability hosts configureren (besturingsvlak)

Gebruik voor een nieuwe testomgeving de Bicep-sjabloon van Microsoft voor de [standaardconfiguratie](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Deze richt opslagservices in of verbindt ze, configureert de verbindingen en roltoewijzingen,
en maakt de capability hosts in de vereiste volgorde. Lees de parameters van de sjabloon **voordat u**
de implementatie uitvoert: selecteer de ondersteunde `gpt-5.1` modelversie en capaciteit voor uw regio in plaats van
een standaardmodel te accepteren, en controleer de optionele telemetrieresources. Dit kan kosten met zich meebrengen
zelfs als niemand de agent aanroept. Gebruik de [configuratie voor privénetwerken](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
in plaats van de sjabloon voor openbare netwerken wanneer dat nodig is.

De volgende **Azure Resource Manager** aanvragen illustreren slechts de twee capability-host
resources; ze **niet** de onderliggende services, machtigingen of verbindingen aanmaken. Maak eerst
de **account** capability host en wacht tot de inrichting is geslaagd:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Maak vervolgens de **project** capability host die naar je verbindingen verwijst:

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

> **Onthoud deze beperkingen:**
> - **Eén capability host per bereik.** Een tweede op hetzelfde bereik geeft `409 Conflict`.
> - **Geen updates.** Als je de configuratie wilt wijzigen, moet je de **verwijderen en opnieuw aanmaken** van de capability host.
> - **Verwijderen is destructief.** Als je een capability host verwijdert, verliezen agents de toegang tot de bestanden,
>   gesprekken en vectorstores waarnaar deze verwees.

### Controleer of het werkt

Voer na de configuratie een testgesprek uit en controleer of:

- Gesprekken verschijnen in **je Azure Cosmos DB**.
- Geüploade bestanden verschijnen in **je Azure Storage-account**.
- Vect gegevens verschijnen in **je Azure AI Search-index**.

---

## 6. Geheugen en contextbeheer

‘Sessiebeheer’ (een functie van Hosted Agent) en ‘waar threads worden opgeslagen’ (een
vormen samen) je agent **geheugen**:

- Een Foundry **gesprek** bevat geordende chatitems. Je kunt ook met de Responses API
  aanroepen aan elkaar koppelen via `previous_response_id`, zoals in de rooktests van les 4. Dit is niet hetzelfde als
  willekeurige processtatus opslaan of alle eerdere chats onthouden.
- Bij **de basisconfiguratie**, bevindt de thread/gespreksstatus zich in door Microsoft beheerde opslag.
- Bij **de standaardconfiguratie**, wordt diezelfde status opgeslagen in **je Azure Cosmos DB** via
  `threadStorageConnections` — voor een duurzame, doorzoekbare en soevereine gespreksgeschiedenis.

De **ChatKit-thread** van les 4 is een afzonderlijke registratie in de SQLite-database van de backend. De
recente items worden bij het volgende verzoek opnieuw afgespeeld. Een Capability Host **verplaatst** die
database, traces, MCP-verkeer of gegevens van externe hulpprogramma's niet naar Cosmos DB. Houd rekening met die kopieën
bij het ontwerpen van bewaartermijnen, toegangs- en verwijderingsbeleid.

**Langetermijngeheugen (preview).** Een gesprek onthoudt één chat. Als je feiten over een gebruiker
in afzonderlijke gesprekken wilt onthouden, gebruik je een Foundry-geheugenopslag, behandeld in
[les 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Checklist voor governance en beveiliging

Gebruik deze checklist wanneer je een gehoste agent van prototype naar productie brengt:

- [ ] **Leg het agenttype en de runtimekeuze vast;** zet runtimes in preview, zoals de
      Microsoft Copilot-harnas **(preview)** in Foundry, niet in productie in.
- [ ] **Kies tussen de basis- en standaardconfiguratie** aan de hand van de vragen in §4 en leg de beslissing vast.
- [ ] **Gegevenssoevereiniteit:** configureer indien vereist Capability Hosts zodat de gespreksgeschiedenis
      (Cosmos DB), bestanden (Storage)en vectoren (AI Search) binnen je abonnement/en regio blijven.
- [ ] **Privénetwerken:** kies een ondersteunde BYO-configuratie voor een virtueel netwerk voor de basis- of
      standaardconfiguratie en controleer uitgaande afhankelijkheden in plaats van aan te nemen dat al het verkeer van hulpprogramma's
      binnen je netwerk blijft.
- [ ] **RBAC:** ken de minimaal benodigde machtigingen toe. Voor het aanmaken van capability hosts is **Contributor** nodig voor het
      Foundry-account; voor het toewijzen van toegang tot je Azure-resources is **User Access Administrator**
      of **Owner**.
- [ ] **Governance voor Hosted MCP-hulpprogramma's:** controleer elke MCP-server die je agent kan aanroepen en stel een
      **goedkeuringsmodus** (zie §8)in. Stel een niet-gecontroleerd extern hulpprogramma nooit beschikbaar aan een productieagent.
- [ ] **Observeerbaarheid:** controleer of tracing/telemetrie is ingeschakeld (les 3) zodat je aanroepen van hulpprogramma's kunt controleren.
- [ ] **Kosten:** BYO-resources (Cosmos DB, AI Search, Storage) worden in rekening gebracht bij *je* abonnement —
      bepaal de capaciteit en houd ze in de gaten. Bij de basisconfiguratie is opslag onderdeel van de beheerde service.

---

## 8. Hosted MCP-hulpprogramma's en goedkeuringsworkflows

De Developer Onboarding Agent in les 4 gebruikt al een **Hosted MCP-hulpprogramma** — de
[Microsoft Learn MCP-server](https://learn.microsoft.com/en-us/training/support/mcp) — toegevoegd met:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Het **Model Context Protocol (MCP)** is een open standaard waarmee een agent
externe hulpprogramma's via een uniforme interface kan ontdekken en aanroepen. **Hosted MCP-hulpprogramma's** laten Foundry een MCP-server aanroepen namens de
agent. In productie zijn twee governance-instellingen van belang:

- **`approval_mode`** — bepaalt of een menselijke/aanroeper elke aanroep van een hulpprogramma moet goedkeuren.
  - `never_require` is handig voor een vertrouwde, alleen-lezen server zoals Microsoft Learn.
  - Voor servers die **gegevens kunnen schrijven** of toegang hebben tot gevoelige systemen, is goedkeuring vereist zodat een aanroep
    wordt gecontroleerd voordat deze wordt uitgevoerd. Dit is je **goedkeuringsworkflow**.
- **Servertoelatingslijst** — maak alleen verbinding met MCP-servers die je hebt gecontroleerd en vertrouwt. Behandel een MCP
  URL net als elke andere productieafhankelijkheid.

> **Ontwerpoefening:** wijzig het beleid op papier in `always_require`. Waar zou je
> de naam en argumenten van het hulpprogramma weergeven, de beoordelaar verifiëren en diens goedkeuring of afwijzing
> terugsturen naar de agent? De tekstgebaseerde ChatKit-adapter van les 4 **implementeert** die heen-en-terugcommunicatie niet;
> alleen de vlag wijzigen maakt geen bevestigingsinterface.

---

## Wat is gevalideerd

Gecontroleerd op 10 december 2026 met `azd` 1.40.2 en `azure.ai.agents` 1.3.1 in een tijdelijk
Microsoft Foundry-project, met de agent uit les 4.

- **Live uitgevoerd:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` en `delete --force`.
- **Voer live uit via de SDK, niet via de CLI:** voor het aanmaken, weergeven en tonen van een sessie. De aanmeldingslatentie op de
  testcomputer zorgde ervoor dat de overeenkomstige `azd ai agent sessions create`, `list` en `show` aanroepen met tussenpozen mislukten. Daarom zijn
  de exacte opdrachten in [Een geïmplementeerde gehoste agent beheren](#operate-a-deployed-hosted-agent) niet
  live geverifieerd voor die drie subopdrachten (ze staan wel in de CLI-help).
- **Niet uitgevoerd:** een standaardconfiguratie met Capability Hosts (de paragrafen 3 tot en met 5), je eigen opslag en de
  governancechecklist. Beschouw die paragrafen als ontwerprichtlijnen en controleer elke opdracht op de gekoppelde
  Learn-pagina voordat je deze in je omgeving uitvoert.

---

## Praktische oefeningen

1. **Classificeer een scenario.** Bepaal voor elk van de volgende scenario's of je de *basis-* of *standaard-* configuratie kiest en onderbouw je keuze:
   (a) een hackathondemo, (b) een introductieassistent voor de gezondheidszorg die persoonsgegevens verwerkt, (c) een interne
   FAQ-bot, (d) een bankagent die alle gegevens binnen de regio moet houden.
2. **Breng de opslag in kaart.** Geef voor de agent uit les 4 aan welke eigenschap van de capability host wordt gebruikt voor de opslag van
   diens (a) chatgeschiedenis, (b) geüploade personeelsbestanden, (c) vectorinsluitingen.
3. **Ontwerp een goedkeuringsworkflow.** Voeg hypothetisch een MCP-hulpprogramma ‘Jira-ticket maken’ toe aan de agent.
   Wat `approval_mode` zou je gebruiken en waarom?
4. **Kostenafweging.** Schrijf twee of drie zinnen over de kostenimplicaties van de overgang van de basis-
   naar de standaardconfiguratie voor een agent met veel verkeer.
5. **Classificeer een scenario: promptagent, promptagent + Copilot-harnas of gehoste agent.**
   Kies voor (a) een FAQ met ondersteunde zoekhulpprogramma's, (b) een experiment dat uitsluitend in preview beschikbaar is en waarin
   bestanden worden onderzocht met vaardigheden en shellopdrachten, en (c) een productie-workflow voor onboarding met aangepaste
   middleware, goedkeuringen en overdrachten aan specialisten. Leg uit wie de orkestratie beheert en waarom het
   Microsoft Copilot-harnas **(preview)** in Foundry geen productieoptie is.

---

## Resources

- [Bicep-sjabloon voor de standaardconfiguratie en vereisten](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standaardconfiguratie voor agents (ingebouwde gereedheid voor ondernemingen)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Je eigen resources gebruiken](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Je agentomgeving instellen (basis versus standaard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Privénetwerken instellen voor Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Een verbinding aan je project toevoegen](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP-server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Overzicht van Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Het Microsoft Copilot-harnas gebruiken met promptagents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Aankondiging van het Microsoft Copilot-harnas en veerkracht van gehoste agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents die worden aangedreven door het Microsoft Copilot-harnas in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Declaratieve agents en agents met een aangepaste engine vergelijken voor Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integratie van Microsoft Agent Framework met Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Veerkracht voor langdurig actieve gehoste agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Netwerkopties voor Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Gehoste agent op je eigen AKS-cluster (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — zie [les 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnassen in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Upgraden naar het Microsoft Copilot-harnas in Copilot Studio (preview)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Opschonen:** Als je een speciaal lab hebt ingericht, controleer dan de resources en verwijder de resourcegroep van het lab
wanneer je klaar bent. Alleen de agent verwijderen stopt de facturering voor de eigen
zoek-, database-, opslag- of bewakingsresources niet. Verwijder geen gedeelde resources.

**Vorige:** [Les 4 — Agentimplementatie](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Volgende:** [Les 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->