# Lektion 6: Microsoft Toolbox — styrede værktøjer til agenter

Af [Lektion 5](../lesson-5-hosted-agents-production/README.md) kører din hostede agent i
produktion med den lagrings- og styringsmodel, din organisation har brug for. Men se tilbage på
agenten fra lektion 4: hvert værktøj var **hardkodet** i `main.py` — Microsoft Learn MCP-URL'en, vektorlageret til filsøgning osv. Det fungerer for én agent. Det
skalerer **ikke** til en
organisation med snesevis af agenter og teams.

Denne lektion introducerer **Microsoft Toolbox**: den måde, Foundry lader dig definere et kurateret sæt
værktøjer **én gang**, administrere dem **centralt**, og eksponere dem for enhver agent via ét **enkelt,
styret slutpunkt**. Tjenesten [Toolbox er generelt tilgængelig](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
individuelle værktøjer og klientintegrationer kan have en anden udgivelsesstatus.

## Læringsmål

Ved afslutningen af denne lektion vil du kunne:

- Forklare problemet med værktøjsspredning, som Toolbox løser.
- Beskrive, hvordan man bygger, finder, bruger og styrer Toolbox-værktøjer.
- **Bygge** en Toolbox-version med Foundry SDK'et.
- **Bruge** en Toolbox fra en lokal Microsoft Agent Framework-agent via ét MCP-slutpunkt.
- Bruge **versionering** til at udgive ændringer af værktøjer uden ændringer i agentkoden eller genudrulninger.
- Anvende **styring**: RBAC, legitimationsoplysninger og guardrail- (RAI-) politikker.

---

## Forudsætninger

1. Have gennemført [lektion 4](../lesson-4-agentdeployment/README.md) og helst
   [lektion 5](../lesson-5-hosted-agents-production/README.md).
2. Et **Microsoft Foundry** -projekt med tilladelse til at oprette og administrere Toolbox-ressourcer.
3. **Azure CLI** godkendt: `az login`. Eksemplet anmoder om tokens til
   `https://ai.azure.com/.default` med din udvikleridentitet.
4. **Python 3.12+** med kursets afhængigheder installeret (`python -m pip install -r requirements.txt`
   fra roden af lageret).
5. En modeludrulning (for eksempel `gpt-5.1`). I roden `.env`, angiv `FOUNDRY_PROJECT_ENDPOINT`
   til dit projekts slutpunkt og `FOUNDRY_MODEL` til **udrulningsnavnet**.

---

## 1. Problemet: værktøjsspredning

En enkelt agent kan afhænge af mange værktøjer — REST API'er, MCP-servere, forbindelser og flows — hver
med sin egen godkendelsesmodel og sit eget ansvarlige team. Når en organisation skalerer:

- Teams **genimplementerer de samme værktøjer** uafhængigt af hinanden.
- **Legitimationsoplysninger duplikeres** på tværs af agenter og repositorier.
- **Styringen bliver inkonsekvent** — hver agent håndhæver (eller glemmer) politikken på egen hånd.
- Der er **ringe overblik** over, hvilke værktøjer der findes, eller hvem der bruger dem.

Udviklere går i stå — ikke fordi modellerne ikke er dygtige nok, men fordi **værktøjsintegration bliver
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

Virksomheder har allerede infrastrukturen — gateways, legitimationsoplysningshvælvinger, politikker og observerbarhed.
Det, der manglede, var en udvikleroplevelse, som pakker det ind i noget **genanvendeligt,
opdageligt og styret som standard**. Det er Toolbox.

---

## 2. Hvad er en Toolbox?

En **Toolbox** er en **administreret Foundry-ressource**. Du definerer et kurateret sæt værktøjer én gang, administrerer
dem centralt i Foundry og eksponerer dem via **ét enkelt MCP-kompatibelt slutpunkt** som enhver
agent kan bruge. Ved kørsel håndterer platformen **indsættelse af legitimationsoplysninger, tokenfornyelse og
håndhævelse af virksomhedspolitikker**.

Da en Toolbox er en administreret ressource, kan du tilføje, fjerne eller omkonfigurere værktøjer **uden at
ændre kode i din agent** — agenten opretter altid forbindelse til det samme slutpunkt.

Oversigten over [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
beskriver fire måder at arbejde med værktøjer på:

| Søjle | Hvad det muliggør |
|--------|-----------------|
| **Byg** | Vælg værktøjer, konfigurer deres forbindelser, og udgiv en version. |
| **Find** | Brug værktøjssøgning til at finde relevante værktøjer uden at opliste hver enkelt definition i hver modelanmodning. |
| **Brug** | Opret forbindelse mellem en agent og ét MCP-kompatibelt slutpunkt for at finde og kalde værktøjer. |
| **Styr** | Administrer adgang, politikker og versionsfremrykning centralt. |

Forbrugsfladen er **åben**: enhver MCP-kompatibel kørselsplatform eller klient kan bruge en Toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio eller
tilpasset kode.

Toolbox'er deles på tværs af agenttyper og er ikke forbeholdt hostede agenter.
En promptagent, der bruger Microsoft Copilot-harness **(forhåndsvisning)** kan kalde en Toolbox, men dens egen
instansidentitet skal have rollen **Foundry User** på projektet, adskilt fra din brugerrolle.
Tildel kun denne rolle, når agenten findes; se
[forudsætningerne for harness-identitet](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Værktøjstyper, en Toolbox kan indeholde

Websøgning · MCP · Azure AI Search · Code Interpreter · filsøgning · OpenAPI · **Agent-til-agent
(A2A)** · Fabric IQ · værktøjssøgning · Work IQ · browserautomatisering · færdighedsreferencer (forhåndsvisning), samt en
**Guardrail (RAI) -politik** anvendt på Toolbox-laget.

> **Tip:** Brug særskilte navne og tydelige beskrivelser, så modellen kan skelne mellem lignende værktøjer.
> Se [vejledningen til Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> for oplysninger om understøttelse efter værktøj, område, model og klient.

---

## 3. Byg en Toolbox

Brug kursets `azure-ai-projects` pakke, `project.toolboxes.create_version` og en
værktøjsklasse, der er specifik for Toolbox. Følgende eksempel udgiver en version, der indeholder den skrivebeskyttede
Microsoft Learn-dokumentationssøgning. **Når den køres, skriver den til dit Foundry-projekt**. Hvis du allerede
har en Toolbox, skal du springe dette trin over og bruge dens forbrugerslutpunkt.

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
konfigurere en Foundry- **forbindelse** og henvise til dens `project_connection_id`; læg ikke en API-
nøgle i din agent. Du kan også administrere Toolbox'er med REST API'en, `azd`, eller Foundry Toolkit.

---

## 4. Brug en Toolbox fra din agent

En Toolbox eksponerer et **MCP-slutpunkt**. Der er to mønstre:

| Rolle | Slutpunkt | Hvornår det skal bruges |
|------|----------|-------------|
| **Toolbox-forbruger** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Opret forbindelse til agenter. Betjener altid **standardversionen**. |
| **Toolbox-udvikler** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Test en bestemt version, før den fremrykkes. |

> **Opret forbindelse mellem agenter og *forbruger-* slutpunktet.** Da det altid betjener standardversionen, kan du
> fremrykke nye versioner **uden at ændre agentkode eller genudrulle**.

### Forbind den lokale agent

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) bruger `FoundryToolbox`, leveret af
forhåndsudgivelses- `agent-framework-foundry-hosting` pakken. I modsætning til et hostet MCP-værktøj, der kaldes af modeltjenesten,
kører denne adapter i din agentproces. Den godkender **både** værktøjsregistrering og værktøjskald
og omsætter Toolbox' godkendelsesindstillinger for hvert værktøj til godkendelsesanmodninger i Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Angiv disse variabler i din rod- `.env`. Brug det betroede HTTPS-slutpunkt for din egen Toolbox:
adapteren sender et Foundry-bearertoken til den URL.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Kontrollér først.** Brug en godkendt MCP-klient med det **versionsspecifikke** slutpunkt, og
> `tools/list` for at inspicere værktøjsnavnene. En liste beviser, at værktøjer kan findes, ikke at downstream-adgang fungerer: test et
> skrivebeskyttet værktøjskald, før versionen fremrykkes.

### Kør forbrugereksemplet

Fra lagerets rod:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Åbn den lokale DevUI-URL, der vises for port **8096**. Hvis du bliver bedt om det, skal du bruge DevUI-tokenet, der vises i
din terminal; det gælder kun for denne lokale session. I eksemplet ovenfor kan du bede den om at “søge i Microsoft
Learn efter forudsætningerne for en Foundry Toolbox”. Gennemgå værktøjsnavnet og argumenterne, før
du godkender søgningen. Hvis registreringen eller kaldet returnerer `401` eller `403`, skal du kontrollere, hvilken identitet der
har adgang til Toolbox'en, og separat hvilken forbindelse der har adgang til dens downstream-tjeneste.

Hvis du vil kontrollere eksemplets konfiguration **uden Azure**, skal du køre `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Det bruger en MCP-server på loopback og et syntetisk token, ikke et Foundry-projekt.

---

## 5. Versionering: udgiv værktøjsændringer sikkert

Toolbox-versionering giver dig eksplicit kontrol over, hvornår ændringer træder i kraft:

1. **Opret** en ny Toolbox-version med det opdaterede værktøjssæt.
2. **Test** den med det versionsspecifikke (udvikler-) slutpunkt.
3. **Fremryk** den til `default_version` når du er klar.

Alle agenter, der peger på **forbruger-** slutpunktet, får automatisk den fremrykkede version — **ingen
kodeændringer og ingen genudrulning**. (Den første version, du opretter, fremrykkes automatisk til standardversionen.)

Dette er værktøjsstyringens svar på en blue/green-udrulning: Du validerer en ændring isoleret
og skifter derefter standardversionen for alle forbrugere på én gang.

---

## 6. Styring: sådan forbedrer Toolbox kontrollen

Toolbox er **styret som standard**. De styringsgreb, du bør kende:

- **RBAC.** Tildel rollen **Foundry User** på Toolbox-projektet til den **udvikler,** der
  administrerer versioner, og i OAuth-flows hver **slutbruger,** hvis identitet videresendes.
  Promptagenter skal også have tildelingen på deres egen instansidentitet. For hostede agenter skal du
  bekræfte den kaldende identitet og forbindelsens godkendelseskrav i stedet for at antage,
  at dine udviklertilladelser gælder under kørslen.
- **Centraliserede legitimationsoplysninger.** Værktøjers legitimationsoplysninger findes i Foundry- **forbindelser**, og ikke i agentkode
  eller `.env` filer. Platformen indsætter dem og fornyer tokens under kørsel.
- **Guardrails (RAI-politik).** Tilknyt en navngiven ansvarlig AI-politik til en Toolbox-version via
  `policies.rai_config.rai_policy_name`. Den kører på **Toolbox-laget**, uafhængigt af ethvert
  indholdsfilter på modelniveau og screener værktøjers input og output.
- **MCP-godkendelse.** `tools/list` rapporterer politikken for hvert værktøj. Toolbox-slutpunktet **blokerer**
  ikke `tools/call` for `require_approval="always"`: **agentens kørselsmiljø** skal sætte på pause og afvente
  brugerens beslutning før hvert kald. Tilsidesæt ikke adapterens metadatapolitik med en
  generel indstilling om “kræv aldrig”. Se [Håndhæv værktøjsgodkendelse](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Privat netværk.** Toolbox understøtter konfigurationer af virtuelle netværk til virksomheder, der vil
  holde trafikken inden for deres netværk.
- **Synlighed.** Da værktøjer katalogiseres centralt, får du endelig en oversigt over, hvad der
  findes, og hvem der bruger det.

---

## Praktiske øvelser

1. **Omstrukturér lektion 4.** Agenten fra lektion 4 hardkoder Microsoft Learn MCP-værktøjet. Skitsér, hvordan du
   ville flytte værktøjet til en `agent-tools` Toolbox og ændre `main.py` til Toolbox-forbrugerens
   slutpunkt. Hvad ændres i `main.py`? Hvad ligger ikke længere dér?
2. **Planlæg et versionsløft.** Du skal føje et websøgningsværktøj til en aktiv Toolbox, der bruges af fem
   agenter. Beskriv forløbet opret → test → fremryk, og forklar, hvorfor ingen af de fem agenter
   skal genudrulles.
3. **Vælg godkendelsesidentiteter.** For en hostet agent, der kalder et OAuth-baseret MCP-værktøj gennem en
   Toolbox, skal du angive, hvilke identiteter der skal have rollen **Foundry User** og hvorfor.
4. **Placering af guardrails.** Forklar forskellen mellem et indholdsfilter på modelniveau og en
   Toolbox-guardrail, og giv et eksempel på et scenarie, hvor du specifikt har brug for Toolbox-guardrailen.

---

## Relateret: færdigheder

En Toolbox deler **værktøjer** (ting, en agent kan kalde). En **færdighed** deler **instruktioner** (en versioneret pakke med viden, som en agent følger). [Lektion 14](../lesson-14-memory-and-skills/README.md) (forhåndsvisning) sammenligner de to og viser, hvordan man opretter og versionerer en færdighed.

---

## Ressourcer

- [Opret, test og udrul en Toolbox i Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Værktøjskatalog — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry-udbyder (værktøjer)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Oversigt over guardrails](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Kom godt i gang med Foundry i VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Oversigt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Brug Microsoft Copilot-harness med promptagenter (forhåndsvisning)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelelse om Microsoft Copilot-harness og robusthed for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter, der drives af Microsoft Copilot-harness i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med brugerdefineret motor til Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration af Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Forrige:** [Lektion 5 — Produktionshostede agenter](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Næste:** [Lektion 7 — Multiagent og A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->