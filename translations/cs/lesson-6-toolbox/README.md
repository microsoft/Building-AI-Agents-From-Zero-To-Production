# Lekce 6: Microsoft Toolbox — spravované nástroje pro agenty

Autor [Lekce 5](../lesson-5-hosted-agents-production/README.md) běží váš hostovaný agent
produkci s úložištěm a správou, které vaše organizace potřebuje. Vraťme se ale k agentovi z
lekce 4: každý nástroj byl **natvrdo zakódován** do `main.py` — URL MCP Microsoft Learn,
vektorového úložiště pro vyhledávání souborů a tak dále. To funguje pro jednoho agenta. Ale **ne** škáluje na
organizaci s desítkami agentů a týmů.

Tato lekce představuje **Microsoft Toolbox**: způsob, jakým vám Foundry umožňuje definovat pečlivě vybranou sadu
nástrojů **jednou**, spravovat je **centrálně**, a zpřístupnit je libovolnému agentovi prostřednictvím **jediného
spravovaného koncového bodu**.

## Cíle výuky

Na konci této lekce budete umět:

- Vysvětlit problém s nadměrným množstvím nástrojů, který Toolbox řeší.
- Popsat **vytvářet** a **používat** pilíře a typy nástrojů, které může toolbox obsahovat.
- **Vytvořit** verzi toolboxu pomocí Foundry SDK.
- **Použít** toolbox z hostovaného agenta Microsoft Agent Framework prostřednictvím jediného koncového bodu MCP.
- Používat **správu verzí** k nasazení změn nástrojů bez změn kódu agenta nebo jeho opětovného nasazení.
- Uplatňovat **správu**: RBAC, vkládání přihlašovacích údajů a zásady ochranných opatření (RAI) .

---

## Předpoklady

1. Dokončená [lekce 4](../lesson-4-agentdeployment/README.md) a ideálně také
   [lekce 5](../lesson-5-hosted-agents-production/README.md).
2. Projekt **Microsoft Foundry** s oprávněním vytvářet a spravovat prostředky toolboxu.
3. **Azure CLI** s ověřením: `az login`. Rozhraní API Foundry toolbox vyžadují obor tokenu
   `https://ai.azure.com/.default` obor tokenu (uvedený v následujícím kódu).
4. **Python 3.12+** s nainstalovanými závislostmi kurzu (`pip install -r ../requirements.txt`).
5. Aktuální nasazení modelu, které není vyřazeno (například `gpt-5.1`). Nepoužívejte vyřazený GPT-4o / GPT-4.1.

---

## 1. Problém: příliš mnoho nástrojů

Jeden agent může záviset na mnoha nástrojích — rozhraních REST API, serverech MCP, konektorech a tocích — a každý z nich
má vlastní model ověřování a odpovědný tým. Při škálování napříč organizací:

- Týmy **znovu implementují stejné nástroje** nezávisle na sobě.
- **Přihlašovací údaje se duplikují** napříč agenty a repozitáři.
- **Správa je nekonzistentní** — každý agent si zásady vynucuje (nebo na ně zapomíná) sám.
- Je **malý přehled** o tom, jaké nástroje existují a kdo je používá.

Vývoj se zadrhává — ne proto, že by modely nebyly schopné, ale protože **integrace nástrojů se stává
úzkým hrdlem**.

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

Podniky už mají potřebnou infrastrukturu — brány, trezory přihlašovacích údajů, zásady i sledovatelnost.
Chybělo vývojářské prostředí, které by ji zabalilo do něčeho **opětovně použitelného,
snadno vyhledatelného a standardně spravovaného**. Tím je Toolbox.

---

## 2. Co je Toolbox

Toolbox **Toolbox** je **spravovaný prostředek Foundry**. Jednou definujete pečlivě vybranou sadu nástrojů a spravujete je
centrálně ve Foundry a zpřístupňujete je prostřednictvím **jediného koncového bodu kompatibilního s MCP** který může používat libovolný
agent. Za běhu platforma zajišťuje **vkládání přihlašovacích údajů, obnovování tokenů a
vynucování podnikových zásad**.

Protože je toolbox spravovaný prostředek, můžete přidávat, odebírat nebo překonfigurovávat nástroje **aniž byste
měnili kód agenta** — agent se vždy připojuje ke stejnému koncovému bodu.

Toolbox pokrývá životní cyklus nástrojů prostřednictvím čtyř pilířů; **Vytváření** a **používání** jsou dostupné
již dnes:

| Pilíř | Stav | Co umožňuje |
|--------|--------|-----------------|
| **Vytváření** | Dostupné již dnes | Výběr nástrojů, centrální konfigurace ověřování a publikování opakovaně použitelného toolboxu, který může používat kterýkoli tým. |
| **Používání** | Dostupné již dnes | Připojení libovolného agenta k jedinému koncovému bodu kompatibilnímu s MCP, kde může dynamicky vyhledávat a volat všechny nástroje v toolboxu. |

Rozhraní pro používání je **otevřené**: toolbox může používat jakékoli prostředí nebo klient kompatibilní s MCP —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio nebo
vlastní kód.

### Typy nástrojů, které může toolbox obsahovat

Webové vyhledávání · MCP · Azure AI Search · Interpret kódu · Vyhledávání souborů · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Vyhledávání nástrojů · Work IQ · Automatizace prohlížeče · Odkazy na dovednosti a také
**ochranná opatření (RAI) zásady** uplatněné na úrovni toolboxu.

> **Tip:** Přidejte `description` k **každému** nástroji popis, aby model mohl vybrat ten správný. Toolbox
> umožňuje nejvýše **jeden nepojmenovaný nástroj každého typu** — každou další instanci stejného typu proto opatřete
> jedinečným `name`, jinak dojde k `invalid_payload` chybě.

---

## 3. Vytvoření toolboxu

Toolboxy se spravují pomocí Foundry SDK (Pythonu/.NET/JavaScriptu), rozhraní REST API, `azd`a
**Microsoft Foundry Toolkit pro VS Code**. Zde je ukázka (`azure-ai-projects`) postupu v Pythonu:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

Všimněte si, co **neděláte** : do agenta nevkládáte žádná tajemství. Přihlašovací údaje jsou uloženy v
**připojení** (`project_connection_id`) Foundry a platforma je vloží při volání.

> **Poznámka k preview.** Správa **toolboxu** (vytváření/aktualizace verzí) je funkce ve verzi preview.
> Výše uvedené `project.toolboxes.*` operace jsou dostupné ve verzích SDK preview a prostřednictvím rozhraní REST API, `azd`,
> a také v **Foundry Toolkit pro VS Code** — nejsou **součástí** uzamčené verze `azure-ai-projects` používané
> jinde v tomto kurzu. Výše uvedenou ukázku berte jako podobu kroku Vytváření; pokud chcete postupovat klikáním, vytvořte toolbox na
> portálu **Foundry** nebo ve **Foundry Toolkit**. .
> **Krok** Používání

---

## 4. Použití toolboxu z agenta

Toolbox zpřístupňuje **koncový bod MCP**. Existují dva způsoby:

| Role | Koncový bod | Kdy použít |
|------|----------|-------------|
| **Uživatel toolboxu** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Připojení agentů. Vždy poskytuje **výchozí verzi**. |
| **Vývojář toolboxu** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Testování konkrétní verze před jejím povýšením. |

> **Připojte agenty ke *koncovému bodu pro uživatele* toolboxu.** Protože vždy poskytuje výchozí verzi,
> můžete povyšovat nové verze **bez změny kódu agenta nebo jeho opětovného nasazení**.

### Integrace s hostovaným agentem Microsoft Agent Framework

Vzpomeňte si, že agent z lekce 4 přidal jediný natvrdo zakódovaný nástroj MCP pomocí `client.get_mcp_tool(...)`. S
toolboxem místo toho nastavíte **jeden** `MCPStreamableHTTPTool` nástroj na koncový bod toolboxu — a agent
získá **každý** nástroj v toolboxu, který je spravován centrálně:

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

Odpovídající `.env` (poznámka: použijte **aktuální** model, například `gpt-5.1`, **nikoli** vyřazený
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **Nejprve ověřte funkčnost.** Než zapojíte celého agenta, připojte sadu SDK klienta MCP (`pip install mcp`) ke
> koncovému bodu pro konkrétní **verzi** a vypište nástroje, abyste ověřili, že se načetly podle očekávání.

### Spuštění ukázky použití

Tato lekce obsahuje spustitelnou ukázku na straně používání, [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). Používá
stejný `FoundryChatClient.get_mcp_tool(...)` postup, který jste poznali v lekci 2, ale jediný nástroj
MCP směřuje na váš koncový bod **toolboxu** — agent tak získá všechny nástroje v toolboxu spravované podle zásad:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

Otevřete vypsanou `http://localhost:8096` adresu URL a položte otázku, která využívá některý z nástrojů vašeho
toolboxu. Přidejte nebo aktualizujte nástroj v toolboxu a položte otázku znovu — **aniž byste změnili tento
kód** — a sledujte centrální správu a správu verzí v praxi.

---

## 5. Správa verzí: bezpečné nasazování změn nástrojů

Správa verzí toolboxu vám dává výslovnou kontrolu nad tím, kdy se změny projeví:

1. **Vytvořte** novou verzi toolboxu s aktualizovanou sadou nástrojů.
2. **Otestujte** ji prostřednictvím koncového bodu pro konkrétní verzi určeného (vývojářům) .
3. **Povyšte** ji na `default_version` až budete připraveni.

Každý agent připojený ke **koncovému bodu pro uživatele** automaticky převezme povýšenou verzi — **bez
změn kódu a opětovného nasazení**. (První vytvořená verze se automaticky povýší na výchozí.)

Jde o obdobu nasazení nástrojů se strategií blue/green: změnu ověříte odděleně,
a pak najednou přepnete výchozí verzi pro všechny uživatele.

---

## 6. Správa: jak Toolbox zlepšuje řízení

Toolbox je **standardně spravovaný**. . Zde jsou nástroje pro správu, které byste měli znát:

- **RBAC.** Přidělte roli **Foundry User** v projektu každé identitě: **vývojáři** kteří
  spravují verze toolboxu, spravované identitě **agenta** (hostovaného agenta volajícího nástroje
  za běhu)a v případě toků OAuth také **koncovému uživateli** jehož identita je zastupována.
- **Centrální správa přihlašovacích údajů.** Přihlašovací údaje nástrojů jsou uloženy v **připojeních**, Foundry, nikoli v kódu agenta
  ani v `.env` souborech. Platforma je vkládá a obnovuje tokeny za běhu.
- **Ochranná opatření (Zásady RAI).** Přiřaďte pojmenované zásady odpovědné AI k verzi toolboxu prostřednictvím
  `policies.rai_config.rai_policy_name`. Spouštějí se na **úrovni toolboxu**, nezávisle na jakémkoli
  filtru obsahu na úrovni modelu a prověřují vstupy i výstupy nástrojů.
- **Schvalování MCP.** Nastavení pro každý nástroj `require_approval` určuje, zda volání nástroje MCP vyžaduje schválení —
  stejný koncept pracovního postupu schvalování, který jste viděli v [lekci 5, oddílu 7](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **Soukromé síťování.** Toolbox podporuje konfigurace virtuální sítě pro podniky, které chtějí
  zachovat provoz uvnitř své sítě.
- **Přehled o využití.** Díky centrálnímu katalogu nástrojů konečně získáte přehled o tom, co
  existuje a kdo to používá.

---

## Praktická cvičení

1. **Přepracování agenta z lekce 4.** Agent z lekce 4 má nástroj MCP Microsoft Learn zakódovaný natvrdo. Navrhněte, jak byste
   tento nástroj přesunuli do `agent-tools` toolboxu a přesměrovali `main.py` na koncový bod pro uživatele toolboxu
   . Co by se změnilo v `main.py`? Co by se tam už nenacházelo?
2. **Návrh zvýšení verze.** Potřebujete přidat nástroj Web Search do aktivního toolboxu, který používá pět
   agentů. Popište postup vytvoření → testování → povýšení a vysvětlete, proč žádného z těchto pěti agentů
   není nutné znovu nasazovat.
3. **Určení identit pro ověřování.** U hostovaného agenta, který volá nástroj MCP založený na OAuth prostřednictvím
   toolboxu, uveďte, které identity potřebují roli **Foundry User** a proč.
4. **Umístění ochranných opatření.** Vysvětlete rozdíl mezi filtrem obsahu na úrovni modelu a
   ochranným opatřením toolboxu a uveďte jeden scénář, ve kterém potřebujete konkrétně ochranné opatření toolboxu.

---

## Zdroje

- [Vytvoření, testování a nasazení toolboxu ve Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Katalog nástrojů — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — poskytovatel Microsoft Foundry (nástroje)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Přehled ochranných opatření](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Začínáme s Foundry ve VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**Předchozí:** [Lekce 5 — Hostovaní agenti v produkci](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Další:** [Lekce 7 — Více agentů a A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->