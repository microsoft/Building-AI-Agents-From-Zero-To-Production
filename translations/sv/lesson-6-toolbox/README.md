# Lektion 6: Microsoft Toolbox — styrda verktyg för agenter

Efter [Lektion 5](../lesson-5-hosted-agents-production/README.md) körs din hostade agent i
produktion med den lagrings- och styrningsmodell som din organisation behöver. Men tänk tillbaka på
agenten från Lektion 4: varje verktyg var **hårdkodat** i `main.py` — Microsoft Learn MCP-URL:en,
vektordatabasen för filsökning och så vidare. Det fungerar för en agent. Det **går inte** att skala till en
organisation med dussintals agenter och team.

I den här lektionen introduceras **Microsoft Toolbox**: sättet som Foundry låter dig definiera en utvald uppsättning
verktyg **en gång,**, hantera dem **centralt**, och göra dem tillgängliga för alla agenter via en **enda,
styrd slutpunkt**. Tjänsten [Toolbox är allmänt tillgänglig](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
enskilda verktyg och klientintegreringar kan ha en annan versionsstatus.

## Lärandemål

Efter lektionen kommer du att kunna:

- Förklara problemet med verktygsspretning som Toolbox löser.
- Beskriva hur du skapar, upptäcker, använder och styr toolbox-verktyg.
- **Skapa** en toolbox-version med Foundry SDK.
- **Använda** en toolbox från en lokal Microsoft Agent Framework-agent via en MCP-slutpunkt.
- Använda **versionshantering** för att leverera verktygsändringar utan kodändringar eller omdistribution av agenten.
- Tillämpa **styrning**: RBAC, autentiseringsuppgifter och skyddsräcken (RAI) policyer.

---

## Förkunskaper

1. Ha slutfört [Lektion 4](../lesson-4-agentdeployment/README.md) och helst även
   [Lektion 5](../lesson-5-hosted-agents-production/README.md).
2. Ett **Microsoft Foundry** projekt med behörighet att skapa och hantera toolbox-resurser.
3. **Azure CLI** autentiserat: `az login`. Exemplet begär token för
   `https://ai.azure.com/.default` med din utvecklaridentitet.
4. **Python 3.12+** med kursens beroenden installerade (`python -m pip install -r requirements.txt`
   från lagringsplatsens rot).
5. En modelldistribution (till exempel `gpt-5.1`). I roten `.env`, ange `FOUNDRY_PROJECT_ENDPOINT`
   som projektets slutpunkt och `FOUNDRY_MODEL` som **distributionsnamnet**.

---

## 1. Problemet: verktygsspretning

En enskild agent kan vara beroende av många verktyg — REST-API:er, MCP-servrar, anslutningar och flöden — vart och ett
med sin egen autentiseringsmodell och sitt eget ansvariga team. När användningen skalas upp inom en organisation:

- Team **implementerar samma verktyg på nytt** oberoende av varandra.
- **Autentiseringsuppgifter dupliceras** mellan agenter och kodarkiv.
- **Styrningen blir inkonsekvent** — varje agent tillämpar (eller glömmer) policyn på egen hand.
- Det finns **liten insyn** i vilka verktyg som finns eller vem som använder dem.

Utvecklare kör fast — inte för att modellerna saknar förmåga, utan för att **verktygsintegrering blir
flaskhalsen**.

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

Företag har redan infrastrukturen — gateways, autentiseringsvalv, policyer och observerbarhet.
Det som saknades var en utvecklarupplevelse som paketerar den till något **återanvändbart,
upptäckbart och styrt som standard**. Det är Toolbox.

---

## 2. Vad är en Toolbox?

En **Toolbox** är en **hanterad Foundry-resurs**. Du definierar en utvald uppsättning verktyg en gång och hanterar
dem centralt i Foundry, och gör dem tillgängliga via **en enda MCP-kompatibel slutpunkt** som alla
agenter kan använda. Vid körning hanterar plattformen **infogning av autentiseringsuppgifter, förnyelse av token och
tillämpning av företagspolicyer**.

Eftersom en toolbox är en hanterad resurs kan du lägga till, ta bort eller konfigurera om verktyg **utan att
ändra kod i agenten** — agenten ansluter alltid till samma slutpunkt.

Översikten över [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
beskriver fyra sätt att arbeta med verktyg:

| Pelare | Vad den möjliggör |
|--------|-----------------|
| **Skapa** | Välj verktyg, konfigurera anslutningarna och publicera en version. |
| **Upptäcka** | Använd verktygssökning för att hitta relevanta verktyg utan att lista varje definition i varje modellbegäran. |
| **Använda** | Anslut en agent till en enda MCP-kompatibel slutpunkt för att upptäcka och anropa verktyg. |
| **Styra** | Hantera åtkomst, policyer och versionsbefordran centralt. |

Användningsgränssnittet är **öppet:**: alla MCP-kompatibla körmiljöer eller klienter kan använda en toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio eller
anpassad kod.

Toolboxar delas mellan olika agenttyper och är inte reserverade för hostade agenter.
En promptagent som använder Microsoft Copilot-harnessen **(förhandsversion)** kan anropa en toolbox, men dess egen
instansidentitet behöver rollen **Foundry User** i projektet, separat från din användarroll.
Tilldela rollen först när agenten finns. Se
[förutsättningarna för harness-identiteten](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Verktygstyper som en toolbox kan innehålla

Webbsökning · MCP · Azure AI Search · Code Interpreter · filsökning · OpenAPI · **agent-till-agent
(A2A)** · Fabric IQ · verktygssökning · Work IQ · webbläsarautomatisering · skill-referenser (förhandsversion), samt en
**skyddsräckes- (RAI) policy** som tillämpas på toolbox-lagret.

> **Tips:** Använd särskiljande namn och tydliga beskrivningar så att modellen kan skilja liknande verktyg åt.
> Läs [toolbox-guiden](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> om stöd för verktyg, regioner, modeller och klienter.

---

## 3. Skapa en toolbox

Använd kursens `azure-ai-projects` paket och `project.toolboxes.create_version` en verktygsklass särskilt för toolboxar. Följande exempel publicerar en version som innehåller den skrivskyddade
sökningen i Microsoft Learn-dokumentationen.
När den körs skriver den till ditt Foundry-projekt. **Om du redan**. har en toolbox kan du hoppa över det här steget och använda dess konsumentslutpunkt.
Den offentliga Learn MCP-servern behöver inga autentiseringsuppgifter för en bakomliggande tjänst. För en skyddad server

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

konfigurerar du en Foundry-
anslutning **och hänvisar till den med** . Lägg inte en API- `project_connection_id`nyckel i agenten. Du kan också hantera toolboxar med REST API:et,
, eller Foundry Toolkit. `azd`4. Använd en toolbox från agenten

---

## En toolbox exponerar en

MCP-slutpunkt **Det finns två mönster:**. Roll

| Slutpunkt | När den används | Toolbox-konsument |
|------|----------|-------------|
| **Anslut agenter. Tillhandahåller alltid** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | standardversionen **Toolbox-utvecklare**. |
| **Testa en specifik version innan den befordras.** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Anslut agenter till |

> **konsument- *slutpunkten* Eftersom den alltid tillhandahåller standardversionen kan du.** befordra nya versioner
> utan att ändra agentkoden eller distribuera om **Anslut den lokala agenten**.

### använder

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) , som tillhandahålls av det `FoundryToolbox`förhandsversions-
paketet. Till skillnad från ett hostat MCP-verktyg som anropas av modelltjänsten körs den här adaptern i agentprocessen. Den autentiserar `agent-framework-foundry-hosting` både
verktygsidentifiering och verktygsanrop **och mappar toolboxens inställningar för godkännande per verktyg till begäranden om godkännande i Agent Framework.** Ange dessa variabler i roten
. Använd den betrodda HTTPS-slutpunkten för din egen toolbox:

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

adaptern skickar en Foundry-bärartoken till den URL:en. `.env`Verifiera först
Använd en autentiserad MCP-klient med den

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **versionsspecifika.** slutpunkten och **för att granska verktygsnamnen. En lista visar att identifieringen fungerar, inte att åtkomsten till den bakomliggande tjänsten fungerar: testa ett** skrivskyddat verktygsanrop innan du befordrar versionen.
> `tools/list` Kör användningsexemplet
> Från lagringsplatsens rot:

### Öppna den lokala DevUI-URL:en som visas för port

Använd DevUI-token som visas i

```bash
python lesson-6-toolbox/toolbox_agent.py
```

terminalen om du uppmanas till det; den gäller endast för den här lokala sessionen. Be exemplet att ”Söka i Microsoft **8096**. Learn efter förkunskapskraven för en Foundry-toolbox”. Granska verktygsnamnet och argumenten innan du
godkänner sökningen. Om identifieringen eller anropet returnerar
eller
, kontrollera vilken identitet som `401` har åtkomst till toolboxen och separat vilken anslutning som har åtkomst till dess bakomliggande tjänst. `403`Kontrollera exempelkonfigurationen
utan Azure

genom att köra **Den använder en MCP-loopback-server och en syntetisk token, inte ett Foundry-projekt.**, 5. Versionshantering: leverera verktygsändringar säkert `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Versionshantering i Toolbox ger dig uttrycklig kontroll över när ändringar börjar gälla:

---

## Skapa

en ny toolbox-version med den uppdaterade verktygsuppsättningen.

1. **Testa** den mot den versionsspecifika
2. **utvecklar-** slutpunkten. (Befordra) den till
3. **när du är redo.** Varje agent som pekar på `default_version` konsument-

slutpunkten hämtar automatiskt den befordrade versionen — **inga** kodändringar, ingen omdistribution **Den första versionen du skapar befordras automatiskt till standardversionen.
Det här motsvarar blå**. (grön-distribution för verktygsstyrning: du validerar en ändring isolerat)

och växlar sedan standardversionen för alla konsumenter på en gång./6. Styrning: hur Toolbox förbättrar kontrollen
Toolbox är

---

## styrt som standard

Styrningsmekanismerna du bör känna till: **RBAC**. Tilldela rollen

- **Foundry User.** i toolboxens projekt till den **utvecklare** som **hanterar versioner och, för OAuth-flöden, till varje** slutanvändare
  vars identitet proxas. **Promptagenter behöver också tilldelningen för sin egen instansidentitet. För hostade agenter** ska du verifiera anropsidentiteten och anslutningens autentiseringskrav i stället för att anta
  att dina utvecklarbehörigheter gäller även vid körning.
  Centrala autentiseringsuppgifter
  Autentiseringsuppgifter för verktyg finns i Foundry-
- **anslutningar.** inte i agentkoden **eller**, filer. Plattformen infogar dem och förnyar token vid körning.
  Skyddsräcken `.env` RAI-policy
- **Koppla en namngiven ansvarsfull AI-policy till en toolbox-version via (. Den körs på).** toolbox-lagret
  `policies.rai_config.rai_policy_name`oberoende av alla **innehållsfilter på modellnivå, och granskar verktygsindata och -utdata.**, MCP-godkännande
  rapporterar policyn per verktyg. Toolbox-slutpunkten
- **blockerar inte.** `tools/list` anrop **för**
  : agentens `tools/call` körmiljö `require_approval="always"`måste pausa och invänta **användarens beslut före varje anrop. Åsidosätt inte adapterns metadatapolicy med en** generell inställning om att ”aldrig kräva godkännande”. Se
  Tillämpa verktygsgodkännande
  Privat nätverk [Toolbox stöder konfigurationer för virtuella nätverk för företag som](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **vill hålla trafiken inom sitt nätverk..** Insyn
  Eftersom verktyg katalogiseras centralt får du äntligen en inventering över vad som
- **finns och vem som använder det..** Praktiska övningar
  Refaktorera Lektion 4

---

## Agenten från Lektion 4 hårdkodar Microsoft Learn MCP-verktyget. Skissa på hur du

1. **skulle flytta verktyget till en.** toolbox och ändra pekaren i
   till toolboxens konsument- `agent-tools` slutpunkt. Vad ändras i `main.py` ? Vad finns inte längre där?
   Planera en versionsuppdatering `main.py`Du behöver lägga till ett webbsökningsverktyg i en aktiv toolbox som används av fem
2. **agenter. Beskriv sekvensen skapa → testa → befordra och förklara varför ingen av de fem agenterna.** behöver distribueras om.
   Välj autentiseringsidentiteter
   För en hostad agent som anropar ett OAuth-baserat MCP-verktyg via en
3. **toolbox ska du ange vilka identiteter som behöver rollen.** Foundry User
   och varför. **Placering av skyddsräcke** Förklara skillnaden mellan ett innehållsfilter på modellnivå och ett
4. **skyddsräcke i toolboxen, och ge ett exempel på när du specifikt behöver skyddsräcket i toolboxen..** Relaterat: skills
   En toolbox delar

---

## verktyg

sådant en agent kan anropa **. En** (skill)delar **instruktioner** ett versionshanterat paket med kunskap som agenten följer **Lektion 14** (förhandsversion). [jämför de två och visar hur du skapar och versionshanterar en skill.](../lesson-14-memory-and-skills/README.md) (Resurser) Skapa, testa och distribuera en toolbox i Foundry

---

## Verktygskatalog — Foundry Agent Service

- [Microsoft Agent Framework — Microsoft Foundry-provider](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [verktyg](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Översikt över skyddsräcken (Kom igång med Foundry i VS Code)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Foundry Toolkit](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Model Context Protocol (Översikt över Foundry Agent Service)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Promptagenter i Foundry Agent Service](https://modelcontextprotocol.io/)
- [Använd Microsoft Copilot-harnessen med promptagenter](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [förhandsversion](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Meddelande om Microsoft Copilot-harnessen och motståndskraft för hostade agenter (Agenter som drivs av Microsoft Copilot-harnessen i Copilot Studio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Foundry Agent Service — översikt](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter som drivs av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Jämför deklarativa agenter och agenter med anpassad motor för Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Föregående:** [Lektion 5 — Värdbaserade produktionsagenter](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Nästa:** [Lektion 7 — Flera agenter och A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->