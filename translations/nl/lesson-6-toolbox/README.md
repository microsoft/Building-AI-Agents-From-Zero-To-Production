# Les 6: Microsoft Toolbox — beheerde tools voor agents

Door [Les 5](../lesson-5-hosted-agents-production/README.md) draait je gehoste agent in
productie met de opslag- en governance-instellingen die je organisatie nodig heeft. Maar kijk eens terug naar de
agent uit les 4: elke tool was **hardcoded** in `main.py` — de Microsoft Learn MCP-URL, de
vectoropslag voor bestandzoeken, enzovoort. Dat werkt voor één agent. Het **schaalt** niet naar een
organisatie met tientallen agents en teams.

In deze les maak je kennis met **Microsoft Toolbox**: de manier waarop Foundry je laat een samengestelde set
tools **eenmalig**, beheren **op één centrale plek**, en beschikbaar stellen aan elke agent via één **en beheerd
eindpunt**. De [Toolbox-service is algemeen beschikbaar](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
afzonderlijke tools en clientintegraties kunnen een andere releasestatus hebben.

## Leerdoelen

Na afloop van deze les kun je:

- Uitleggen welk probleem van wildgroei aan tools Toolbox oplost.
- Beschrijven hoe je toolbox-tools bouwt, ontdekt, gebruikt en beheert.
- **Een** toolboxversie bouwen met de Foundry SDK.
- **Een** toolbox gebruiken vanuit een lokale Microsoft Agent Framework-agent via één MCP-eindpunt.
- Gebruikmaken van **versiebeheer** om toolwijzigingen uit te brengen zonder codewijzigingen aan agents of nieuwe implementaties.
- Governance **toepassen**: RBAC, referentiegegevensinjectie en guardrail- (RAI-) beleid.

---

## Vereisten

1. Voltooi [les 4](../lesson-4-agentdeployment/README.md) en bij voorkeur ook
   [les 5](../lesson-5-hosted-agents-production/README.md).
2. Een **Microsoft Foundry** project met toestemming om toolbox-resources te maken en te beheren.
3. **Azure CLI** aangemeld: `az login`. In het voorbeeld worden tokens aangevraagd met
   `https://ai.azure.com/.default` je ontwikkelaarsidentiteit.
4. **Python 3.12+** met de cursusafhankelijkheden geïnstalleerd (`python -m pip install -r requirements.txt`
   vanuit de hoofdmap van de repository).
5. Een modelimplementatie (bijvoorbeeld `gpt-5.1`). Stel in de hoofdmap `.env`in op `FOUNDRY_PROJECT_ENDPOINT`
   het eindpunt van je project en `FOUNDRY_MODEL` op de **naam van de implementatie**.

---

## 1. Het probleem: wildgroei aan tools

Eén agent kan afhankelijk zijn van veel tools — REST API's, MCP-servers, connectors en flows — elk
met een eigen verificatiemodel en verantwoordelijk team. Naarmate je organisatie groeit:

- Teams **bouwen dezelfde tools opnieuw** onafhankelijk van elkaar.
- **Referentiegegevens worden gedupliceerd** tussen agents en repositories.
- **Governance wordt inconsistent** — elke agent handhaaft het beleid zelf (of vergeet het) .
- Er is **weinig inzicht** in de beschikbare tools of wie ze gebruikt.

Ontwikkelaars lopen vast — niet omdat de modellen niet capabel zijn, maar omdat **integratie van tools
de bottleneck wordt**.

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

Ondernemingen beschikken al over de infrastructuur — gateways, kluizen voor referentiegegevens, beleid en waarneembaarheid.
Wat ontbrak, was een ontwikkelaarservaring die dit verpakt in iets **herbruikbaars,
vindbaars en standaard beheerd**. Dat is Toolbox.

---

## 2. Wat is een Toolbox?

Een **Toolbox** is een **beheerde Foundry-resource**. Je definieert een samengestelde set tools eenmalig, beheert
deze centraal in Foundry en stelt ze beschikbaar via **één MCP-compatibel eindpunt** dat elke
agent kan gebruiken. Tijdens runtime verzorgt het platform **referentiegegevensinjectie, tokenvernieuwing en
handhaving van ondernemingsbeleid**.

Omdat een toolbox een beheerde resource is, kun je tools toevoegen, verwijderen of opnieuw configureren **zonder
de code van je agent te wijzigen** — de agent maakt altijd verbinding met hetzelfde eindpunt.

Het [overzicht van Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
beschrijft vier manieren om met tools te werken:

| Pijler | Wat je ermee kunt |
|--------|-----------------|
| **Bouwen** | Tools selecteren, hun verbindingen configureren en een versie publiceren. |
| **Ontdekken** | Met zoeken naar tools relevante tools vinden zonder elke definitie in elk modelverzoek op te nemen. |
| **Gebruiken** | Een agent verbinden met één MCP-compatibel eindpunt om tools te ontdekken en aan te roepen. |
| **Beheren** | Toegang, beleid en versiepromotie centraal beheren. |

De gebruiksinterface is **open**: elke MCP-compatibele runtime of client kan een toolbox gebruiken —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio of
aangepaste code.

Toolboxes worden gedeeld tussen agenttypen en zijn niet alleen bestemd voor gehoste agents.
Een promptagent die de Microsoft Copilot-harness gebruikt **(preview)** kan een toolbox aanroepen, maar de eigen
identiteit van de instantie heeft de rol **Foundry User** nodig voor het project, los van je gebruikersrol.
Wijs die rol pas toe nadat de agent bestaat; zie de
[vereisten voor de harness-identiteit](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tooltypen die een toolbox kan bevatten

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-naar-agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill-verwijzingen (preview), plus een
**guardrail (RAI-) beleid** dat op de toolboxlaag wordt toegepast.

> **Tip:** Gebruik duidelijke, onderscheidende namen en beschrijvingen, zodat het model vergelijkbare tools van elkaar kan onderscheiden.
> Raadpleeg de [toolboxhandleiding](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> voor ondersteuning per tool, regio, model en client.

---

## 3. Een toolbox bouwen

Gebruik met het cursus- `azure-ai-projects` pakket `project.toolboxes.create_version` en een
toolklasse die specifiek is voor toolboxes. In het volgende voorbeeld wordt een versie gepubliceerd met de alleen-lezen zoekfunctie voor
Microsoft Learn-documentatie. **Als je dit uitvoert, wordt er naar je Foundry-project geschreven**. Als je al
een toolbox hebt, sla deze stap dan over en gebruik het gebruikerseindpunt ervan.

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

De openbare Learn MCP-server heeft geen downstream-referentiegegevens nodig. Configureer voor een beveiligde server een
Foundry- **verbinding** en verwijs ernaar met `project_connection_id`; plaats geen API-
sleutel in je agent. Je kunt toolboxes ook beheren met de REST API, `azd`of de Foundry Toolkit.

---

## 4. Een toolbox gebruiken vanuit je agent

Een toolbox stelt een **MCP-eindpunt**. beschikbaar. Er zijn twee patronen:

| Rol | Eindpunt | Wanneer gebruiken |
|------|----------|-------------|
| **Toolbox-gebruiker** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Agents verbinden. Levert altijd de **standaardversie**. |
| **Toolbox-ontwikkelaar** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Een specifieke versie testen voordat je deze promoveert. |

> **Verbind agents met het *gebruikers-* eindpunt.** Omdat dit altijd de standaardversie levert, kun je
> nieuwe versies promoveren **zonder agentcode te wijzigen of opnieuw te implementeren**.

### De lokale agent verbinden

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) gebruikt `FoundryToolbox`, geleverd door het
pre-release- `agent-framework-foundry-hosting` pakket. Anders dan een gehoste MCP-tool die door de modelservice wordt aangeroepen,
draait deze adapter in het proces van je agent. De adapter verifieert **zowel** het ontdekken van tools als het aanroepen ervan
en zet de goedkeuringsinstellingen per tool van de toolbox om in goedkeuringsverzoeken van Agent Framework.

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

> **Eerst verifiëren.** Gebruik een geverifieerde MCP-client met het **versiespecifieke** eindpunt en
> `tools/list` om de toolnamen te controleren. Een lijst toont aan dat tools ontdekt zijn, niet dat downstream-toegang werkt: test een
> alleen-lezen toolaanroep voordat je de versie promoveert.

### Het voorbeeld voor gebruik uitvoeren

Voer dit uit vanuit de hoofdmap van de repository:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Open de lokale DevUI-URL die voor poort **8096**. wordt weergegeven. Gebruik indien gevraagd het DevUI-token dat wordt weergegeven in
je terminal; het is alleen bestemd voor deze lokale sessie. Vraag voor het bovenstaande voorbeeld: “Zoek in Microsoft
Learn naar de vereisten voor een Foundry-toolbox.” Controleer de toolnaam en argumenten voordat je
de zoekopdracht goedkeurt. Als het ontdekken of aanroepen de fout `401` of `403`oplevert, controleer dan welke identiteit
toegang heeft tot de toolbox en, afzonderlijk, welke verbinding toegang heeft tot de downstream-service.

Controleren of de configuratie van het voorbeeld werkt **zonder Azure**, voer je uit `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Dit gebruikt een MCP-server op de lokale loopback en een synthetisch token, niet een Foundry-project.

---

## 5. Versiebeheer: toolwijzigingen veilig uitbrengen

Met versiebeheer voor Toolbox bepaal je expliciet wanneer wijzigingen van kracht worden:

1. **Maak** een nieuwe toolboxversie met de bijgewerkte toolset.
2. **Test** de versie via het versiespecifieke (ontwikkelaars-) eindpunt.
3. **Promoveer** de versie naar `default_version` wanneer je zover bent.

Elke agent die naar het **gebruikers-** eindpunt verwijst, neemt de gepromoveerde versie automatisch in gebruik — **zonder
codewijzigingen en zonder opnieuw te implementeren**. (De eerste versie die je maakt, wordt automatisch gepromoveerd tot de standaardversie.)

Dit is voor toolgovernance het equivalent van een blue-/green-implementatie: je valideert een wijziging afzonderlijk,
en stelt daarna in één keer de standaardversie in voor alle gebruikers.

---

## 6. Governance: hoe Toolbox de controle verbetert

Toolbox is **standaard beheerd**. De governance-instrumenten die je moet kennen:

- **RBAC.** Wijs de rol **Foundry User** op het project van de toolbox toe aan de **ontwikkelaar** die
  versies beheert en, voor OAuth-stromen, aan elke **eindgebruiker** wiens identiteit als proxy wordt gebruikt.
  Promptagents hebben de toewijzing ook nodig op hun eigen instantiële identiteit. Controleer voor gehoste agents
  de verificatievereisten van de aanroepende identiteit en verbinding; ga er niet van uit dat
  je ontwikkelaarsmachtigingen ook gelden tijdens runtime.
- **Gecentraliseerde referentiegegevens.** Referentiegegevens voor tools staan in Foundry- **verbindingen**, en niet in agentcode
  of `.env` bestanden. Het platform injecteert ze en vernieuwt tokens tijdens runtime.
- **Guardrails (RAI-beleid).** Koppel via
  `policies.rai_config.rai_policy_name`een benoemd beleid voor verantwoorde AI aan een toolboxversie. Dit beleid wordt uitgevoerd op de **toolboxlaag**, onafhankelijk van elk
  inhoudsfilter op modelniveau, en controleert de invoer en uitvoer van tools.
- **MCP-goedkeuring.** `tools/list` rapporteert het beleid per tool. Het toolbox-eindpunt **blokkeert**
  aanroepen `tools/call` niet `require_approval="always"`: de **agentruntime** moet pauzeren en wachten
  op de beslissing van de gebruiker voordat elke aanroep plaatsvindt. Overschrijf het metagegevensbeleid van de adapter niet met een
  algemene instelling als ‘nooit goedkeuring vereisen’. Zie [Goedkeuring van tools afdwingen](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Privénetwerken.** Toolbox ondersteunt configuraties voor virtuele netwerken voor ondernemingen die
  verkeer binnen hun netwerk willen houden.
- **Inzicht.** Omdat tools centraal worden gecatalogiseerd, krijg je eindelijk een inventaris van wat er
  beschikbaar is en wie het gebruikt.

---

## Praktische oefeningen

1. **Les 4 herstructureren.** De agent uit les 4 hardcodeert de Microsoft Learn MCP-tool. Schets hoe je die tool
   naar een `agent-tools` toolbox zou verplaatsen en `main.py` naar het gebruikerseindpunt van de toolbox zou laten verwijzen. Wat verandert er in
   ? Wat staat er daarna niet meer in? `main.py`?
2. **Een versie verhogen.** Je moet een Web Search-tool toevoegen aan een actieve toolbox die door vijf
   agents wordt gebruikt. Beschrijf de reeks maken → testen → promoveren en leg uit waarom geen van de vijf agents
   opnieuw hoeft te worden geïmplementeerd.
3. **Bepaal de verificatie-identiteiten.** Geef voor een gehoste agent die via een
   toolbox een op OAuth gebaseerde MCP-tool aanroept aan welke identiteiten de rol **Foundry User** nodig hebben en waarom.
4. **Plaatsing van guardrails.** Leg het verschil uit tussen een inhoudsfilter op modelniveau en een
   toolboxguardrail, en geef een voorbeeldsituatie waarin je specifiek de toolboxguardrail nodig hebt.

---

## Verwant onderwerp: skills

Een toolbox deelt **tools** (dingen die een agent kan aanroepen). Een **skill** deelt **instructies** (een versiebeheerd pakket met kennis dat een agent volgt). [Les 14](../lesson-14-memory-and-skills/README.md) (preview) vergelijkt de twee en laat zien hoe je een skill maakt en van versiebeheer voorziet.

---

## Bronnen

- [Een toolbox maken, testen en implementeren in Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Toolcatalogus — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry-provider (tools)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Overzicht van guardrails](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Aan de slag met Foundry in VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Overzicht van Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [De Microsoft Copilot-harness gebruiken met promptagents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Aankondiging van de Microsoft Copilot-harness en veerkracht van gehoste agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents op basis van de Microsoft Copilot-harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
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