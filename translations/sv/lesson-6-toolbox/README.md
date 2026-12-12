# Lektion 6: Microsoft Toolbox — styrda verktyg för agenter

Av [Lektion 5](../lesson-5-hosted-agents-production/README.md) kör din värdbaserade agent i
produktion med den lagrings- och styrningsnivå som din organisation behöver. Men se tillbaka på
agenten från lektion 4: varje verktyg var **hårdkodat** i `main.py` – Microsoft Learn MCP-URL:en,
vektordatabasen för filsökning och så vidare. Det fungerar för en agent. Men det **går inte** att skala upp till en
organisation med dussintals agenter och team.

I den här lektionen introduceras **Microsoft Toolbox**: sättet som Foundry låter dig definiera en utvald uppsättning
verktyg **en gång**, hantera dem **centralt**, och göra dem tillgängliga för alla agenter via en **enda
styrd slutpunkt**. Tjänsten [Toolbox är allmänt tillgänglig](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
enskilda verktyg och klientintegreringar kan ha en annan versionsstatus.

## Lärandemål

I slutet av lektionen kommer du att kunna:

- Förklara problemet med verktygsspridning som Toolbox löser.
- Beskriva hur man skapar, identifierar, använder och styr Toolbox-verktyg.
- **Skapa** en Toolbox-version med Foundry SDK.
- **Använda** en Toolbox från en lokal Microsoft Agent Framework-agent via en enda MCP-slutpunkt.
- Använda **versionshantering** för att leverera verktygsändringar utan kodändringar eller omdistribution av agenten.
- Tillämpa **styrning**: RBAC, injicering av autentiseringsuppgifter och skyddsrälsar (RAI) principer.

---

## Förkunskaper

1. Ha slutfört [lektion 4](../lesson-4-agentdeployment/README.md) och helst även
   [lektion 5](../lesson-5-hosted-agents-production/README.md).
2. Ett **Microsoft Foundry** -projekt med behörighet att skapa och hantera Toolbox-resurser.
3. **Azure CLI** autentiserat: `az login`. Exemplet begär token för
   `https://ai.azure.com/.default` med din utvecklaridentitet.
4. **Python 3.12+** med kursens beroenden installerade (`python -m pip install -r requirements.txt`
   från lagringsplatsens rotkatalog).
5. En modelldistribution (till exempel `gpt-5.1`). I rotkatalogen `.env`, ange `FOUNDRY_PROJECT_ENDPOINT`
   till projektets slutpunkt och `FOUNDRY_MODEL` till **distributionsnamnet**.

---

## 1. Problemet: verktygsspridning

En enskild agent kan vara beroende av många verktyg – REST API:er, MCP-servrar, anslutningsprogram och flöden – alla
med egna autentiseringsmodeller och ansvariga team. När du skalar upp inom en organisation:

- implementerar team **samma verktyg på nytt** oberoende av varandra.
- **Autentiseringsuppgifter dupliceras** mellan agenter och kodarkiv.
- **Styrningen blir inkonsekvent** – varje agent tillämpar (eller glömmer) principer på egen hand.
- Det finns **liten insyn** i vilka verktyg som finns eller vem som använder dem.

Utvecklare kör fast – inte för att modellerna saknar kapacitet, utan för att **verktygsintegreringen blir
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

Företag har redan infrastrukturen – gateways, valv för autentiseringsuppgifter, principer och observerbarhet.
Det som saknades var en utvecklarupplevelse som paketerar allt detta till något **återanvändbart,
identifierbart och styrt som standard**. Det är Toolbox.

---

## 2. Vad är en Toolbox?

En **Toolbox** är en **hanterad Foundry-resurs**. Du definierar en utvald uppsättning verktyg en gång, hanterar
dem centralt i Foundry och gör dem tillgängliga via **en enda MCP-kompatibel slutpunkt** som alla
agenter kan använda. Vid körning hanterar plattformen **injicering av autentiseringsuppgifter, förnyelse av token och
tillämpning av företagets principer**.

Eftersom en Toolbox är en hanterad resurs kan du lägga till, ta bort eller konfigurera om verktyg **utan att
ändra kod i agenten** – agenten ansluter alltid till samma slutpunkt.

Översikten över [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
beskriver fyra sätt att arbeta med verktyg:

| Pelare | Vad den möjliggör |
|--------|-----------------|
| **Skapa** | Välja verktyg, konfigurera deras anslutningar och publicera en version. |
| **Identifiera** | Använda verktygssökning för att hitta relevanta verktyg utan att lista alla definitioner i varje modellbegäran. |
| **Använda** | Ansluta en agent till en enda MCP-kompatibel slutpunkt för att identifiera och anropa verktyg. |
| **Styra** | Hantera åtkomst, principer och versionsbefordran centralt. |

Användningsgränssnittet är **öppet**: alla MCP-kompatibla körningsmiljöer eller klienter kan använda en Toolbox –
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio eller
anpassad kod.

Toolbox-resurser delas mellan olika agenttyper och är inte reserverade för värdbaserade agenter.
En promptagent som använder Microsoft Copilot-harnessen **(förhandsversion)** kan anropa en Toolbox, men dess egen
instansidentitet behöver rollen **Foundry User** i projektet, separat från din användarroll.
Tilldela rollen först när agenten finns; se
[förutsättningarna för harness-identitet](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Verktygstyper som kan ingå i en Toolbox

Webbsökning · MCP · Azure AI Search · Code Interpreter · Filsökning · OpenAPI · **agent-till-agent
(A2A)** · Fabric IQ · Verktygssökning · Work IQ · Webbläsarautomatisering · Skill-referenser (förhandsversion), samt en
**skyddsräls (RAI) -princip** som tillämpas på Toolbox-nivån.

> **Tips:** Använd tydliga, särskiljande namn och beskrivningar så att modellen kan skilja liknande verktyg åt.
> Läs [Toolbox-guiden](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> för information om stöd för verktyg, regioner, modeller och klienter.

---

## 3. Skapa en Toolbox

Använd kursens `azure-ai-projects` paket, `project.toolboxes.create_version` och en
verktygsklass särskilt för Toolbox. Följande exempel publicerar en version med den skrivskyddade
Microsoft Learn-dokumentationssökningen. **När du kör den skrivs data till ditt Foundry-projekt**. Om du redan
har en Toolbox kan du hoppa över det här steget och använda dess konsumentslutpunkt.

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

Den offentliga Learn MCP-servern behöver inga autentiseringsuppgifter till en bakomliggande tjänst. För en skyddad server
konfigurerar du en Foundry- **anslutning** och refererar till dess `project_connection_id`; lägg inte en API-
nyckel i agenten. Du kan också hantera Toolbox-resurser med REST API:et, `azd`eller Foundry Toolkit.

---

## 4. Använda en Toolbox från agenten

En Toolbox tillhandahåller en **MCP-slutpunkt**. Det finns två mönster:

| Roll | Slutpunkt | När den används |
|------|----------|-------------|
| **Toolbox-konsument** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Anslut agenter. Tillhandahåller alltid **standardversionen**. |
| **Toolbox-utvecklare** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Testa en specifik version innan den befordras. |

> **Anslut agenter till *konsumentens* slutpunkt.** Eftersom den alltid tillhandahåller standardversionen kan du
> befordra nya versioner **utan att ändra agentkoden eller distribuera om**.

### Anslut den lokala agenten

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) använder `FoundryToolbox`, som tillhandahålls av det
förhandsversionerade `agent-framework-foundry-hosting` paketet. Till skillnad från ett värdbaserat MCP-verktyg som anropas av modelltjänsten körs
den här adaptern i agentprocessen. Den autentiserar både **både** verktygsidentifiering och verktygsanrop
och mappar Toolboxens godkännandeinställningar per verktyg till godkännandebegäranden i Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Ange dessa variabler i rotkatalogen `.env`. Använd den betrodda HTTPS-slutpunkten för din egen Toolbox:
adaptern skickar en Foundry-bärartoken till den URL:en.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Verifiera först.** Använd en autentiserad MCP-klient med den **versionsspecifika** slutpunkten och
> `tools/list` för att granska verktygsnamnen. En lista bekräftar identifiering, inte åtkomst till bakomliggande tjänster: testa ett
> skrivskyddat verktygsanrop innan du befordrar versionen.

### Kör användningsexemplet

Från lagringsplatsens rotkatalog:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Öppna den lokala DevUI-URL:en som visas för port **8096**. Använd DevUI-token som visas i
terminalen om du uppmanas till det; den gäller endast för den här lokala sessionen. För exemplet ovan kan du fråga: ”Sök i Microsoft
Learn efter förkunskaperna för en Foundry Toolbox.” Granska verktygsnamnet och argumenten innan
du godkänner sökningen. Om identifieringen eller anropet returnerar `401` eller `403`, kontrollera vilken identitet som
får åtkomst till Toolbox-resursen och, separat, vilken anslutning som får åtkomst till dess bakomliggande tjänst.

Så här kontrollerar du exempelkonfigurationen **utan Azure**, kör du `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Den använder en MCP-server via loopback och en syntetisk token, inte ett Foundry-projekt.

---

## 5. Versionshantering: leverera verktygsändringar på ett säkert sätt

Versionshantering i Toolbox ger dig uttrycklig kontroll över när ändringar börjar gälla:

1. **Skapa** en ny Toolbox-version med den uppdaterade verktygsuppsättningen.
2. **Testa** den mot den versionsspecifika (utvecklar-) slutpunkten.
3. **Befordra** den till `default_version` när du är redo.

Alla agenter som använder **konsumentens** slutpunkt får automatiskt den befordrade versionen – **inga
kodändringar och ingen omdistribution**. (Den första versionen du skapar befordras automatiskt till standardversionen.)

Detta motsvarar en blågrön/distribution för verktygsstyrning: du validerar en ändring isolerat,
och växlar sedan standardversionen för alla konsumenter samtidigt.

---

## 6. Styrning: hur Toolbox förbättrar kontrollen

Toolbox är **styrt som standard**. Styrningsmekanismer du bör känna till:

- **RBAC.** Tilldela rollen **Foundry User** i Toolbox-projektet till den **utvecklare** som
  hanterar versioner och, för OAuth-flöden, till varje **slutanvändare** vars identitet proxas.
  Promptagenter behöver också tilldelningen på sin egen instansidentitet. För värdbaserade agenter
  ska du verifiera den anropande identiteten och anslutningens autentiseringskrav i stället för att anta
  att dina utvecklarbehörigheter gäller även vid körning.
- **Centraliserade autentiseringsuppgifter.** Autentiseringsuppgifter för verktyg lagras i Foundry- **anslutningar**, inte i agentkod
  eller `.env` filer. Plattformen injicerar dem och förnyar token vid körning.
- **Skyddsrälsar (RAI-princip).** Koppla en namngiven ansvarsfull AI-princip till en Toolbox-version via
  `policies.rai_config.rai_policy_name`. Den körs på **Toolbox-nivån**, oberoende av alla
  innehållsfilter på modellnivå och granskar verktygsindata och -utdata.
- **MCP-godkännande.** `tools/list` rapporterar principen per verktyg. Toolbox-slutpunkten **blockerar inte**
  anrop `tools/call` för `require_approval="always"`: **agentens körningsmiljö** måste pausa och invänta
  användarens beslut före varje anrop. Åsidosätt inte adapterns metadataprincip med ett generellt ”kräv aldrig”. Se
  Tillämpa verktygsgodkännande [för information om verktygsgodkännande](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Privat nätverk.** Toolbox stöder konfigurationer för virtuella nätverk för företag som vill
  hålla trafiken inom sitt nätverk.
- **Insyn.** Eftersom verktyg katalogiseras centralt får du äntligen en förteckning över vad som
  finns och vem som använder det.

---

## Praktiska övningar

1. **Refaktorera lektion 4.** Agenten från lektion 4 hårdkodar Microsoft Learn MCP-verktyget. Skissa på hur du
   skulle flytta verktyget till en `agent-tools` Toolbox och låta `main.py` ansluta till Toolboxens konsument-
   slutpunkt. Vad ändras i `main.py`? Vad lagras inte längre där?
2. **Planera en versionsuppdatering.** Du behöver lägga till ett webbsökningsverktyg i en aktiv Toolbox som används av fem
   agenter. Beskriv sekvensen skapa → testa → befordra och förklara varför ingen av de fem agenterna
   behöver distribueras om.
3. **Välj autentiseringsidentiteter.** Lista för en värdbaserad agent som anropar ett OAuth-baserat MCP-verktyg via en
   Toolbox vilka identiteter som behöver rollen **Foundry User** och varför.
4. **Placering av skyddsräls.** Förklara skillnaden mellan ett innehållsfilter på modellnivå och en
   skyddsräls i Toolbox, och ge ett scenario där du specifikt behöver skyddsrälsen i Toolbox.

---

## Relaterat: skills

En Toolbox delar **verktyg** (saker som en agent kan anropa). En **skill** delar **instruktioner** (ett versionshanterat paket med kunskap som agenten följer). [Lektion 14](../lesson-14-memory-and-skills/README.md) (förhandsversion) jämför de två och visar hur man skapar och versionshanterar en skill.

---

## Resurser

- [Skapa, testa och distribuera en Toolbox i Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Verktygskatalog – Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework – Microsoft Foundry-provider (verktyg)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Översikt över skyddsrälsar](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Kom igång med Foundry i VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Översikt över Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Använd Microsoft Copilot-harnessen med promptagenter (förhandsversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelande om Microsoft Copilot-harnessen och motståndskraft hos värdbaserade agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter som drivs av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Jämför deklarativa agenter och agenter med anpassad motor för Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrering av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Föregående:** [Lektion 5 — Driftsatta agenter i produktion](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Nästa:** [Lektion 7 — Flera agenter och A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->