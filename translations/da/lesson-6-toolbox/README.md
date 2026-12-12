# Lektion 6: Microsoft Toolbox — styrede værktøjer til agenter

Af [Lektion 5](../lesson-5-hosted-agents-production/README.md) kører din hostede agent i
produktion med den lager- og styringsmæssige opsætning, din organisation har brug for. Men se tilbage på
Lektion 4-agenten: hvert værktøj var **hardcodet** i `main.py` — Microsoft Learn MCP-URL'en, vektorlageret til filsøgning osv. Det fungerer for én agent. Det
skalerer **ikke** til en
organisation med dusinvis af agenter og teams.

Denne lektion introducerer **Microsoft Toolbox**: den måde, Foundry lader dig definere et kurateret sæt af
værktøjer **én gang**, administrere dem **centralt**, og gøre dem tilgængelige for enhver agent via ét **enkelt,
styret slutpunkt**. Tjenesten [Toolbox er generelt tilgængelig](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
enkelte værktøjer og klientintegrationer kan have en anden udgivelsesstatus.

## Læringsmål

Når du er færdig med denne lektion, kan du:

- Forklare problemet med værktøjsspredning, som Toolbox løser.
- Beskrive, hvordan man opretter, finder, bruger og styrer toolbox-værktøjer.
- **Oprette** en toolbox-version med Foundry SDK.
- **Bruge** en toolbox fra en lokal Microsoft Agent Framework-agent via ét MCP-slutpunkt.
- Bruge **versionsstyring** til at udgive ændringer af værktøjer uden ændringer i agentkoden eller genudrulninger.
- Anvende **styring**: RBAC, indsættelse af legitimationsoplysninger og sikkerhedsforanstaltninger (RAI) politikker.

---

## Forudsætninger

1. Gennemført [Lektion 4](../lesson-4-agentdeployment/README.md) og helst også
   [Lektion 5](../lesson-5-hosted-agents-production/README.md).
2. Et **Microsoft Foundry** projekt med tilladelse til at oprette og administrere toolbox-ressourcer.
3. **Azure CLI** godkendt: `az login`. Eksemplet anmoder om tokens til
   `https://ai.azure.com/.default` med din udvikleridentitet.
4. **Python 3.12+** med kursets afhængigheder installeret (`python -m pip install -r requirements.txt`
   fra rodmappen i repositoriet).
5. En modeludrulning (for eksempel `gpt-5.1`). I roden `.env`, angiv `FOUNDRY_PROJECT_ENDPOINT`
   til dit projekts slutpunkt og `FOUNDRY_MODEL` til **udrulningsnavnet**.

---

## 1. Problemet: værktøjsspredning

En enkelt agent kan være afhængig af mange værktøjer — REST API'er, MCP-servere, connectors og flows — alle
med deres egen godkendelsesmodel og deres eget ansvarlige team. Når du skalerer på tværs af en organisation:

- Teams **genimplementerer de samme værktøjer** uafhængigt af hinanden.
- **Legitimationsoplysninger duplikeres** på tværs af agenter og repositorier.
- **Styringen bliver inkonsekvent** — hver agent håndhæver (eller glemmer) politikken på egen hånd.
- Der er **begrænset overblik** over, hvilke værktøjer der findes, og hvem der bruger dem.

Udviklere går i stå — ikke fordi modellerne mangler kapacitet, men fordi **værktøjsintegration bliver
flaskehalsen**.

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

Virksomheder har allerede infrastrukturen — gateways, bokse til legitimationsoplysninger, politikker og observerbarhed.
Det, der manglede, var en udvikleroplevelse, der samler det i noget **genanvendeligt,
søgbart og som styres som standard**. Det er Toolbox.

---

## 2. Hvad er en Toolbox?

En **Toolbox** er en **administreret Foundry-ressource**. Du definerer et kurateret sæt værktøjer én gang og administrerer
dem centralt i Foundry, så de er tilgængelige via **ét MCP-kompatibelt slutpunkt** som enhver
agent kan bruge. Ved kørsel håndterer platformen **indsættelse af legitimationsoplysninger, fornyelse af tokens og
håndhævelse af virksomhedspolitikker**.

Da en toolbox er en administreret ressource, kan du tilføje, fjerne eller omkonfigurere værktøjer **uden at
ændre kode i din agent** — agenten opretter altid forbindelse til det samme slutpunkt.

Oversigten over [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
beskriver fire måder at arbejde med værktøjer på:

| Søjle | Hvad den muliggør |
|--------|-----------------|
| **Opret** | Vælg værktøjer, konfigurer deres forbindelser, og udgiv en version. |
| **Find** | Brug værktøjssøgning til at finde relevante værktøjer uden at angive alle definitioner i hver modelanmodning. |
| **Brug** | Opret forbindelse mellem en agent og ét MCP-kompatibelt slutpunkt for at finde og kalde værktøjer. |
| **Styr** | Administrer adgang, politikker og promovering af versioner centralt. |

Brugerfladen til forbrug er **åben**: enhver MCP-kompatibel kørselstid eller klient kan bruge en toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio eller
tilpasset kode.

Toolboxes deles på tværs af agenttyper og er ikke forbeholdt hostede agenter.
En prompt-agent, der bruger Microsoft Copilot-harness **(forhåndsversion)** kan kalde en toolbox, men dens egen
instansidentitet skal have rollen **Foundry User** på projektet, uafhængigt af din brugerrolle.
Tildel kun den rolle, når agenten findes; se
[forudsætningerne for harness-identitet](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Værktøjstyper, en toolbox kan indeholde

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-til-agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · færdighedsreferencer (forhåndsversion), samt en
**sikkerhedsforanstaltning (RAI) politik** anvendt på toolbox-laget.

> **Tip:** Brug særskilte navne og tydelige beskrivelser, så modellen kan skelne mellem lignende værktøjer.
> Se [toolbox-vejledningen](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> for oplysninger om understøttelse efter værktøj, område, model og klient.

---

## 3. Opret en toolbox

Brug kursets `azure-ai-projects` pakke `project.toolboxes.create_version` og en
værktøjsklasse, der er specifik for toolbox. Følgende eksempel udgiver en version med den skrivebeskyttede
Microsoft Learn-dokumentationssøgning. **Når du kører den, skrives der til dit Foundry-projekt**. Hvis du allerede
har en toolbox, kan du springe dette trin over og bruge dens forbrugerslutpunkt.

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

Den offentlige Learn MCP-server kræver ikke legitimationsoplysninger til en downstream-tjeneste. For en beskyttet server skal du
konfigurere en Foundry **forbindelse** og referere til dens `project_connection_id`; anbring ikke en API
nøgle i din agent. Du kan også administrere toolboxes med REST API'en, `azd`eller Foundry Toolkit.

---

## 4. Brug en toolbox fra din agent

En toolbox stiller et **MCP-slutpunkt**. til rådighed. Der er to mønstre:

| Rolle | Slutpunkt | Hvornår det bruges |
|------|----------|-------------|
| **Toolbox-forbruger** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Opret forbindelse til agenter. Leverer altid **standardversionen**. |
| **Toolbox-udvikler** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Test en bestemt version, før du promoverer den. |

> **Opret forbindelse mellem agenter og *forbruger-* slutpunktet.** Da det altid leverer standardversionen, kan du
> promovere nye versioner **uden at ændre agentkoden eller genudrulle**.

### Opret forbindelse til den lokale agent

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) bruger `FoundryToolbox`, som leveres af
forhåndsudgivelses- `agent-framework-foundry-hosting` pakken. I modsætning til et hostet MCP-værktøj, der kaldes af modeltjenesten,
kører denne adapter i din agentproces. Den godkender **både** værktøjsregistrering og værktøjskald
og knytter toolboxens godkendelsesindstillinger for hvert værktøj til godkendelsesanmodninger i Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Angiv disse variabler i din rodmappe `.env`. Brug det betroede HTTPS-slutpunkt for din egen toolbox:
adapteren sender et Foundry-bærertoken til den URL.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Bekræft først.** Brug en godkendt MCP-klient med det **versionsspecifikke** slutpunkt og
> `tools/list` for at inspicere værktøjsnavnene. En liste beviser, at registreringen virker, men ikke downstream-adgang: test et
> skrivebeskyttet værktøjskald, før du promoverer versionen.

### Kør forbrugseksemplet

Fra repositoriets rodmappe:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Åbn den lokale DevUI-URL, der vises for port **8096**. Hvis du bliver bedt om det, skal du bruge DevUI-tokenet, der vises i
din terminal; det gælder kun for denne lokale session. I eksemplet ovenfor kan du spørge: »Søg i Microsoft
Learn efter forudsætningerne for en Foundry-toolbox.« Gennemse værktøjets navn og argumenter, før du
godkender søgningen. Hvis registreringen eller kaldet returnerer `401` eller `403`, skal du kontrollere, hvilken identitet
der får adgang til toolboxen, og separat hvilken forbindelse der får adgang til dens downstream-tjeneste.

Hvis du vil kontrollere eksempelopsætningen **uden Azure**, skal du køre `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Den bruger en MCP-server med loopback og et syntetisk token, ikke et Foundry-projekt.

---

## 5. Versionsstyring: udgiv ændringer af værktøjer sikkert

Versionsstyring i Toolbox giver dig eksplicit kontrol over, hvornår ændringer træder i kraft:

1. **Opret** en ny toolbox-version med det opdaterede værktøjssæt.
2. **Test** den mod det versionsspecifikke (udvikler-) slutpunkt.
3. **Promovér** den til `default_version` når du er klar.

Alle agenter, der er rettet mod **forbruger-** slutpunktet, får automatisk den promoverede version — **uden
kodeændringer og uden genudrulning**. (Den første version, du opretter, promoveres automatisk til standardversionen.)

Dette er værktøjsstyringens pendant til en blue/green-udrulning: Du validerer en ændring isoleret,
og skifter derefter standardversionen for alle forbrugere på én gang.

---

## 6. Styring: sådan forbedrer Toolbox kontrollen

Toolbox er **styret som standard**. De styringsgreb, du bør kende:

- **RBAC.** Tildel rollen **Foundry User** på toolboxens projekt til den **udvikler,** der
  administrerer versioner, og ved OAuth-flow hver **slutbruger,** hvis identitet videresendes.
  Prompt-agenter skal også have tildelingen på deres egen instansidentitet. For hostede agenter skal du
  kontrollere den kaldende identitet og forbindelsens godkendelseskrav i stedet for at antage,
  at dine udviklertilladelser også gælder ved kørsel.
- **Centraliserede legitimationsoplysninger.** Værktøjernes legitimationsoplysninger ligger i Foundry **forbindelser,**, ikke i agentkode
  eller `.env` filer. Platformen indsætter dem og fornyer tokens ved kørsel.
- **Sikkerhedsforanstaltninger (RAI-politik).** Tilknyt en navngiven ansvarlig AI-politik til en toolbox-version via
  `policies.rai_config.rai_policy_name`. Den kører på **toolbox-laget**, uafhængigt af ethvert
  indholdsfilter på modelniveau og screener værktøjsinput og -output.
- **MCP-godkendelse.** `tools/list` rapporterer politikken for hvert værktøj. Toolbox-slutpunktet **blokerer**
  ikke `tools/call` for `require_approval="always"`: **agentens kørselstid** skal sætte på pause og vente
  på brugerens beslutning før hvert kald. Tilsidesæt ikke adapterens metadatapolitik med en
  generel indstilling om »kræv aldrig«. Se [Håndhæv værktøjsgodkendelse](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Privat netværk.** Toolbox understøtter konfigurationer af virtuelle netværk for virksomheder, der
  vil holde trafikken inden for deres netværk.
- **Overblik.** Da værktøjer katalogiseres centralt, får du endelig en oversigt over, hvad der
  findes, og hvem der bruger det.

---

## Praktiske øvelser

1. **Omstrukturér Lektion 4.** Agenten i Lektion 4 hardcoder Microsoft Learn MCP-værktøjet. Skitser, hvordan du
   ville flytte værktøjet til en `agent-tools` toolbox og ændre adressen på `main.py` til toolboxens forbruger-
   slutpunkt. Hvad ændres i `main.py`? Hvad findes ikke længere dér?
2. **Planlæg en versionsopdatering.** Du skal tilføje et Web Search-værktøj til en aktiv toolbox, som bruges af fem
   agenter. Beskriv sekvensen opret → test → promovér, og forklar, hvorfor ingen af de fem agenter
   behøver at blive genudrullet.
3. **Vælg godkendelsesidentiteter.** Angiv, hvilke identiteter der skal have rollen
   Foundry User **for en hostet agent, der kalder et OAuth-baseret MCP-værktøj gennem en** toolbox, og forklar hvorfor.
4. **Placering af sikkerhedsforanstaltninger.** Forklar forskellen mellem et indholdsfilter på modelniveau og en
   sikkerhedsforanstaltning i toolbox, og giv et eksempel på et scenarie, hvor du specifikt har brug for sikkerhedsforanstaltningen i toolboxen.

---

## Relateret: færdigheder

En toolbox deler **værktøjer** (ting, en agent kan kalde). En **færdighed** deler **instruktioner** (en versionsstyret pakke med viden, som en agent følger). [Lektion 14](../lesson-14-memory-and-skills/README.md) (forhåndsversion) sammenligner de to og viser, hvordan man opretter og versionsstyrer en færdighed.

---

## Ressourcer

- [Opret, test og udrul en toolbox i Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Værktøjskatalog — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry-provider (værktøjer)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Oversigt over sikkerhedsforanstaltninger](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Kom godt i gang med Foundry i VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Oversigt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Brug Microsoft Copilot-harness med prompt-agenter (forhåndsversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelelse om Microsoft Copilot-harness og robusthed for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet af Microsoft Copilot-harness i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative og brugerdefinerede engine-agenter til Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration af Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Forrige:** [Lektion 5 — Produktionshostede agenter](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Næste:** [Lektion 7 — Multi-agent og A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->