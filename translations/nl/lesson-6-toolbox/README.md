# Les 6: Microsoft Toolbox — beheerde tools voor agents

Na [Les 5](../lesson-5-hosted-agents-production/README.md) draait je gehoste agent in
productie met de opslag- en governance-inrichting die je organisatie nodig heeft. Maar kijk terug naar de
Les 4-agent: elke tool was **hardcoded** in `main.py` — de Microsoft Learn MCP-URL, de
vector store voor bestanden zoeken, enzovoort. Dat werkt voor één agent. Het **schaalt** niet naar een
organisatie met tientallen agents en teams.

In deze les maak je kennis met **Microsoft Toolbox**: de manier waarop Foundry je een samengestelde set laat definiëren van
tools **eenmalig**, ze **centraal**, en ze beschikbaar stelt aan elke agent via één **enkel
beheerd eindpunt**. De [Toolbox-service is algemeen beschikbaar](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
afzonderlijke tools en clientintegraties kunnen een andere releasestatus hebben.

## Leerdoelen

Na afloop van deze les kun je:

- uitleggen welk probleem met wildgroei aan tools Toolbox oplost.
- beschrijven hoe je toolbox-tools bouwt, ontdekt, gebruikt en beheert.
- **Bouwen** een toolboxversie met de Foundry SDK.
- **Gebruiken** een toolbox vanuit een lokale Microsoft Agent Framework-agent via één MCP-eindpunt.
- Gebruik **versiebeheer** om wijzigingen in tools uit te brengen zonder wijzigingen in agentcode of nieuwe implementaties.
- Pas **governance**: RBAC, het injecteren van referenties en guardrail- (RAI-) beleid toe.

---

## Vereisten

1. Voltooid [Les 4](../lesson-4-agentdeployment/README.md) en bij voorkeur ook
   [Les 5](../lesson-5-hosted-agents-production/README.md).
2. Een **Microsoft Foundry** project waarvoor je toestemming hebt om toolbox-resources te maken en beheren.
3. **Azure CLI** geverifieerd: `az login`. Het voorbeeld vraagt tokens aan voor
   `https://ai.azure.com/.default` met je ontwikkelaarsidentiteit.
4. **Python 3.12+** waarop de cursusafhankelijkheden zijn geïnstalleerd (`python -m pip install -r requirements.txt`
   vanuit de hoofdmap van de repository).
5. Een modelimplementatie (bijvoorbeeld `gpt-5.1`). Stel in de hoofdmap `.env`in op `FOUNDRY_PROJECT_ENDPOINT`
   je projecteindpunt en `FOUNDRY_MODEL` op de **implementatienaam**.

---

## 1. Het probleem: wildgroei aan tools

Eén agent kan afhankelijk zijn van veel tools — REST API's, MCP-servers, connectors en flows — elk
met een eigen authenticatiemodel en beheerteam. Naarmate je opschaalt binnen een organisatie:

- Teams **bouwen dezelfde tools opnieuw** en onafhankelijk van elkaar.
- **Referenties worden gedupliceerd** tussen agents en repositories.
- **Governance wordt inconsistent** — elke agent handhaaft het beleid zelf (of vergeet het) .
- Er is **weinig inzicht** in welke tools er zijn of wie ze gebruikt.

Ontwikkelaars lopen vast — niet omdat de modellen niet capabel zijn, maar omdat **toolintegratie het
knelpunt wordt**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Ondernemingen beschikken al over de infrastructuur — gateways, referentiekluizen, beleidsregels en observability.
Wat ontbrak, was een ontwikkelaarservaring die dit bundelt in iets dat **herbruikbaar,
vindbaar en standaard beheerd is**. Dat is Toolbox.

---

## 2. Wat is een Toolbox?

Een **Toolbox** is een **beheerde Foundry-resource**. Je definieert een samengestelde set tools eenmalig, beheert
die centraal in Foundry en stelt ze beschikbaar via **één MCP-compatibel eindpunt** dat elke
agent kan gebruiken. Tijdens runtime verzorgt het platform **het injecteren van referenties, het vernieuwen van tokens en de
handhaving van bedrijfsbeleid**.

Omdat een toolbox een beheerde resource is, kun je tools toevoegen, verwijderen of opnieuw configureren **zonder
de code in je agent te wijzigen** — de agent maakt altijd verbinding met hetzelfde eindpunt.

Het [overzicht van Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
beschrijft vier manieren om met tools te werken:

| Pijler | Wat het mogelijk maakt |
|--------|-----------------|
| **Bouwen** | Selecteer tools, configureer hun verbindingen en publiceer een versie. |
| **Ontdekken** | Gebruik tool search om relevante tools te vinden zonder elke definitie in elk modelverzoek op te sommen. |
| **Gebruiken** | Verbind een agent met één MCP-compatibel eindpunt om tools te ontdekken en aan te roepen. |
| **Beheren** | Beheer toegang, beleidsregels en versiepromotie centraal. |

De gebruiksinterface is **open**: elke MCP-compatibele runtime of client kan een toolbox gebruiken —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio of
aangepaste code.

Toolboxes worden gedeeld tussen agenttypen en zijn niet alleen bedoeld voor gehoste agents.
Een prompt-agent die de Microsoft Copilot-harnas gebruikt **(preview)** kan een toolbox aanroepen, maar de eigen
instantie-identiteit heeft de rol **Foundry User** nodig voor het project, naast je gebruikersrol.
Wijs die rol pas toe nadat de agent bestaat; zie de
[vereisten voor de harnasidentiteit](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tooltypen die een toolbox kan bevatten

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-naar-agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill-referenties (preview), plus een
**Guardrail (RAI) -beleid** dat op de toolboxlaag wordt toegepast.

> **Tip:** Gebruik onderscheidende namen en duidelijke beschrijvingen, zodat het model vergelijkbare tools uit elkaar kan houden.
> Raadpleeg de [toolboxhandleiding](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> voor informatie over ondersteuning per tool, regio, model en client.

---

## 3. Een toolbox bouwen

Gebruik met het cursus- `azure-ai-projects` pakket `project.toolboxes.create_version` en een
toolspecifieke klasse voor toolboxes. In het volgende voorbeeld wordt een versie gepubliceerd met daarin de alleen-lezenzoekfunctie voor
Microsoft Learn-documentatie. **Als je dit uitvoert, worden gegevens naar je Foundry-project geschreven**. Als je al
een toolbox hebt, sla deze stap dan over en gebruik het eindpunt voor gebruikers.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

Voor de openbare Learn MCP-server is geen downstream-referentie nodig. Configureer voor een beveiligde server
een Foundry- **verbinding** en verwijs naar de `project_connection_id`; plaats geen API-
sleutel in je agent. Je kunt toolboxes ook beheren met de REST API, `azd`of de Foundry Toolkit.

---

## 4. Een toolbox vanuit je agent gebruiken

Een toolbox stelt een **MCP-eindpunt**. beschikbaar. Er zijn twee patronen:

| Rol | Eindpunt | Wanneer gebruiken |
|------|----------|-------------|
| **Toolbox-gebruiker** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Verbindt agents. Biedt altijd de **standaardversie**. |
| **Toolbox-ontwikkelaar** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Test een specifieke versie voordat je deze promoot. |

> **Verbind agents met het *gebruikers-* eindpunt.** Omdat dit altijd de standaardversie aanbiedt, kun je
> nieuwe versies promoten **zonder agentcode te wijzigen of opnieuw te implementeren**.

### Verbind de lokale agent

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) gebruikt `FoundryToolbox`, geleverd door het
pre-release `agent-framework-foundry-hosting` pakket. In tegenstelling tot een gehoste MCP-tool die door de modelservice wordt aangeroepen,
wordt deze adapter uitgevoerd in het proces van je agent. De adapter verifieert **zowel** het ontdekken van tools als het aanroepen ervan
en vertaalt de goedkeuringsinstellingen per tool van de toolbox naar goedkeuringsverzoeken van Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Stel deze variabelen in de hoofdmap van je `.env`in. Gebruik het vertrouwde HTTPS-eindpunt van je eigen toolbox:
de adapter stuurt een Foundry-bearertoken naar die URL.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Controleer eerst.** Gebruik een geverifieerde MCP-client met het **versiespecifieke** eindpunt en
> `tools/list` om de toolnamen te controleren. Een lijst weergeven bevestigt dat tools worden ontdekt, niet dat downstream-toegang werkt: test een
> alleen-lezenaanroep van een tool voordat je de versie promoot.

### Voer het voorbeeld voor gebruik uit

Voer dit uit vanuit de hoofdmap van de repository:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Open de lokale DevUI-URL die wordt weergegeven voor poort **8096**. Gebruik indien gevraagd het DevUI-token dat in
je terminal wordt weergegeven; dit token geldt alleen voor deze lokale sessie. Vraag voor het bovenstaande voorbeeld: “Zoek in Microsoft
Learn naar de vereisten voor een Foundry-toolbox.” Controleer de toolnaam en argumenten voordat
je de zoekopdracht goedkeurt. Als het ontdekken of aanroepen resulteert in `401` of `403`, controleer dan welke identiteit
toegang heeft tot de toolbox en, afzonderlijk, welke verbinding toegang heeft tot de downstream-service.

Controleer de configuratie van het voorbeeld **zonder Azure**, met `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Dit gebruikt een MCP-server op loopback en een synthetisch token, geen Foundry-project.

---

## 5. Versiebeheer: wijzigingen in tools veilig uitbrengen

Met versiebeheer van Toolbox bepaal je precies wanneer wijzigingen van kracht worden:

1. **Maak** een nieuwe toolboxversie met de bijgewerkte toolset.
2. **Test** deze met het versiespecifieke (ontwikkelaars-) eindpunt.
3. **Promoot** de versie naar `default_version` wanneer je er klaar voor bent.

Elke agent die is verbonden met het **gebruikers-** eindpunt krijgt automatisch de gepromote versie — **geen
codewijzigingen en geen nieuwe implementatie**. (De eerste versie die je maakt, wordt automatisch gepromoveerd tot de standaardversie.)

Dit is voor toolgovernance het equivalent van een blue/green-implementatie: je valideert een wijziging in isolatie,
en schakelt vervolgens in één keer voor alle gebruikers over op de nieuwe standaard.

---

## 6. Governance: hoe Toolbox de controle verbetert

Toolbox is **standaard beheerd**. De governance-instrumenten die je moet kennen:

- **RBAC.** Wijs de rol **Foundry User** toe op het project van de toolbox aan de **ontwikkelaar** die
  versies beheert en, voor OAuth-flows, aan elke **eindgebruiker** wiens identiteit wordt doorgegeven.
  Prompt-agents hebben deze rol ook nodig op hun eigen instantie-identiteit. Controleer voor gehoste agents
  de vereisten voor verificatie van de aanroepende identiteit en de authenticatie van de verbinding, in plaats van ervan uit te gaan dat
  je ontwikkelaarsmachtigingen ook gelden voor de runtime.
- **Gecentraliseerde referenties.** Toolreferenties worden opgeslagen in Foundry- **verbindingen**, en niet in agentcode
  of `.env` bestanden. Het platform injecteert ze en vernieuwt tokens tijdens runtime.
- **Guardrails (RAI-beleid).** Koppel via
  `policies.rai_config.rai_policy_name`een benoemd verantwoord-AI-beleid aan een toolboxversie. Dit beleid wordt uitgevoerd op de **toolboxlaag**, onafhankelijk van elk
  inhoudsfilter op modelniveau, en controleert toolinvoer en -uitvoer.
- **MCP-goedkeuring.** `tools/list` rapporteert het beleid per tool. Het toolbox-eindpunt **blokkeert**
  oproepen niet `tools/call` voor `require_approval="always"`: de **agentruntime** moet pauzeren en wachten
  op de beslissing van de gebruiker voordat een oproep wordt uitgevoerd. Overschrijf het metagegevensbeleid van de adapter niet met een
  algemene instelling als “nooit vereisen”. Zie [Goedkeuring van tools afdwingen](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Privénetwerken.** Toolbox ondersteunt configuraties voor virtuele netwerken voor ondernemingen die
  verkeer binnen hun netwerk willen houden.
- **Zichtbaarheid.** Omdat tools centraal worden gecatalogiseerd, krijg je eindelijk een inventaris van wat er
  bestaat en wie het gebruikt.

---

## Praktische oefeningen

1. **Herstructureer Les 4.** De agent uit Les 4 bevat de Microsoft Learn MCP-tool hardcoded. Schets hoe je
   die tool zou verplaatsen naar een `agent-tools` toolbox en `main.py` zou omleiden naar het gebruikers-
   eindpunt van de toolbox. Wat verandert er in `main.py`? Wat staat er niet langer in?
2. **Ontwerp een versie-upgrade.** Je moet een Web Search-tool toevoegen aan een actieve toolbox die door vijf
   agents wordt gebruikt. Beschrijf de reeks maken → testen → promoten en leg uit waarom geen van de vijf agents
   opnieuw hoeft te worden geïmplementeerd.
3. **Kies de authenticatie-identiteiten.** Geef voor een gehoste agent die via een
   toolbox een OAuth-gebaseerde MCP-tool aanroept, aan welke identiteiten de rol **Foundry User** nodig hebben en waarom.
4. **Plaatsing van guardrails.** Leg het verschil uit tussen een inhoudsfilter op modelniveau en een
   toolbox-guardrail, en geef een voorbeeld van een situatie waarin je specifiek de toolbox-guardrail nodig hebt.

---

## Gerelateerd: skills

Een toolbox deelt **tools** (dingen die een agent kan aanroepen). Een **skill** deelt **instructies** (een versiegebundeld pakket met kennis die een agent volgt). [Les 14](../lesson-14-memory-and-skills/README.md) (preview) vergelijkt de twee en laat zien hoe je een skill maakt en van versies voorziet.

---

## Bronnen

- [Een toolbox maken, testen en implementeren in Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Toolcatalogus — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry-provider (tools)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Overzicht van guardrails](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Aan de slag met Foundry in VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Overzicht van Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [De Microsoft Copilot-harnas gebruiken met prompt-agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Aankondiging van de Microsoft Copilot-harnas en veerkracht van gehoste agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents die gebruikmaken van de Microsoft Copilot-harnas in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Vergelijk declaratieve en aangepaste engine-agents voor Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integratie van Microsoft Agent Framework met Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Vorige:** [Les 5 — Gehoste agents voor productie](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Volgende:** [Les 7 — Multi-agent en A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->