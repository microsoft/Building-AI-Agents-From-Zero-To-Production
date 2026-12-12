# Lekce 6: Microsoft Toolbox — spravované nástroje pro agenty

Autor: [Lekce 5](../lesson-5-hosted-agents-production/README.md) váš hostovaný agent běží v
produkčním prostředí s úložištěm a nastavením správy, které vaše organizace potřebuje. Vraťme se ale k agentovi z
lekce 4: každý nástroj byl **natvrdo zakódován** do něj `main.py` — adresa URL Microsoft Learn MCP, vektorové úložiště pro vyhledávání souborů a podobně. Pro jednoho agenta to funguje. Pro
organizaci s desítkami agentů a týmů to ale **nelze** škálovat
bez problémů.

Tato lekce představuje **Microsoft Toolbox**: způsob, jak vám Foundry umožňuje definovat spravovanou sadu
nástrojů **jednou,**, spravovat je **centrálně**, a zpřístupnit je libovolnému agentovi prostřednictvím jediného **spravovaného
koncového bodu.**. Služba [Toolbox je obecně dostupná](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
jednotlivé nástroje a integrace klientů mohou mít odlišný stav vydání.

## Cíle výuky

Na konci této lekce budete umět:

- Vysvětlit problém nekontrolovaného nárůstu počtu nástrojů, který Toolbox řeší.
- Popsat, jak vytvářet, vyhledávat, používat a spravovat nástroje Toolbox.
- **Vytvořit** verzi nástroje Toolbox pomocí sady SDK Foundry.
- **Použít** nástroj Toolbox z místního agenta Microsoft Agent Framework prostřednictvím jediného koncového bodu MCP.
- Používat **spravování verzí** k nasazování změn nástrojů bez změn kódu agenta a jeho opětovného nasazení.
- Uplatňovat **správu**: RBAC, vkládání přihlašovacích údajů a zásady ochranných mechanismů (RAI) .

---

## Požadavky

1. Dokončená [lekce 4](../lesson-4-agentdeployment/README.md) a ideálně také
   [lekce 5](../lesson-5-hosted-agents-production/README.md).
2. Projekt **Microsoft Foundry** s oprávněním vytvářet a spravovat prostředky Toolbox.
3. **Azure CLI** s ověřeným přihlášením: `az login`. Ukázka vyžaduje tokeny pro
   `https://ai.azure.com/.default` pomocí vaší vývojářské identity.
4. **Python 3.12+** s nainstalovanými závislostmi kurzu (`python -m pip install -r requirements.txt`
   z kořenového adresáře úložiště).
5. Nasazení modelu (například `gpt-5.1`). V kořenovém adresáři nastavte `.env`na `FOUNDRY_PROJECT_ENDPOINT`
   koncový bod projektu a `FOUNDRY_MODEL` na **název nasazení**.

---

## 1. Problém: nekontrolovaný nárůst počtu nástrojů

Jeden agent může záviset na mnoha nástrojích — rozhraních REST API, serverech MCP, konektorech a tocích — z nichž každý má
vlastní model ověřování a vlastnící tým. Při rozšiřování napříč organizací:

- Týmy **znovu implementují stejné nástroje** nezávisle na sobě.
- **Přihlašovací údaje se duplikují** napříč agenty a úložišti kódu.
- **Správa je nekonzistentní** — každý agent si zásady vynucuje (nebo je zapomene) sám.
- Vývojáři se **zasekávají** — ne proto, že by modely nebyly schopné, ale protože se integrace nástrojů stává úzkým hrdlem

Vývojáři se **zasekávají
— ne proto, že by modely nebyly schopné, ale protože se integrace nástrojů stává úzkým hrdlem**.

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

Podniky už infrastrukturu mají — brány, trezory přihlašovacích údajů, zásady a pozorovatelnost.
Chybělo však vývojářské prostředí, které by to vše zabalilo do něčeho **znovupoužitelného,
vyhledatelného a spravovaného ve výchozím nastavení**. Tím je Toolbox.

---

## 2. Co je Toolbox

Služba **Toolbox** je **spravovaný prostředek Foundry.**. Jednou definujete spravovanou sadu nástrojů, spravujete je centrálně ve Foundry a zpřístupníte je prostřednictvím
jediného koncového bodu kompatibilního s MCP, **který může používat libovolný** agent. Za běhu platforma zajišťuje
vkládání přihlašovacích údajů, obnovování tokenů a **vynucování podnikových zásad
.**.

Protože je Toolbox spravovaný prostředek, můžete přidávat, odebírat nebo překonfigurovávat nástroje **bez
změny kódu agenta** — agent se vždy připojuje ke stejnému koncovému bodu.

Přehled služby [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
popisuje čtyři způsoby práce s nástroji:

| Oblast | Co umožňuje |
|--------|-----------------|
| **Vytváření** | Vybrat nástroje, nakonfigurovat jejich připojení a publikovat verzi. |
| **Vyhledávání** | Pomocí vyhledávání nástrojů najít relevantní nástroje, aniž by bylo nutné v každé žádosti modelu vypisovat všechny definice. |
| **Používání** | Připojit agenta k jedinému koncovému bodu kompatibilnímu s MCP a vyhledávat i volat nástroje. |
| **Správa** | Centrálně spravovat přístup, zásady a povyšování verzí. |

Rozhraní pro používání je **otevřené:**: nástroj Toolbox může používat jakékoli prostředí nebo klient kompatibilní s MCP —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio nebo
vlastní kód.

Nástroje Toolbox se sdílejí napříč typy agentů a nejsou vyhrazeny hostovaným agentům.
Agent s výzvou používající prostředí Microsoft Copilot harness **((preview))** může volat nástroj Toolbox, ale jeho vlastní
identita instance potřebuje v projektu roli **Foundry User** nezávisle na vaší uživatelské roli.
Tuto roli přiřaďte až po vytvoření agenta; viz
[požadavky na identitu prostředí harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Typy nástrojů, které může Toolbox obsahovat

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
((A2A))** · Fabric IQ · Tool Search · Work IQ · Browser Automation · odkazy na dovednosti ((preview)), a také
**zásada (zodpovědné AI) Guardrail** použitá na úrovni Toolbox.

> **Tip:** Používejte jedinečné názvy a jasné popisy, aby model dokázal rozlišit podobné nástroje.
> Informace o podpoře jednotlivých nástrojů, oblastí, modelů a klientů najdete v [průvodci Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> .

---

## 3. Vytvoření nástroje Toolbox

Pomocí balíčku `azure-ai-projects` z kurzu použijte `project.toolboxes.create_version` a třídu nástroje specifickou pro Toolbox. Následující příklad publikuje verzi obsahující vyhledávání dokumentace
Microsoft Learn pouze pro čtení.
Jeho spuštěním se zapíše do projektu Foundry. **Spuštěním se zapisuje do projektu Foundry.**. Pokud už
nástroj Toolbox máte, tento krok přeskočte a použijte jeho koncový bod pro klienty.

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

Veřejný server Learn MCP nevyžaduje přihlašovací údaje pro následnou službu. U chráněného serveru
nakonfigurujte připojení Foundry **connection** a odkazujte na jeho `project_connection_id`; nevkládejte klíč API do agenta. Nástroje Toolbox můžete spravovat také pomocí rozhraní REST API,
nebo sady nástrojů Foundry Toolkit. `azd`nebo sady nástrojů Foundry Toolkit.

---

## 4. Použití nástroje Toolbox z agenta

Nástroj Toolbox zpřístupňuje **koncový bod MCP.**. Existují dva způsoby:

| Role | Koncový bod | Kdy použít |
|------|----------|-------------|
| **Klient nástroje Toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Připojuje agenty. Vždy poskytuje **výchozí verzi**. |
| **Vývojář nástroje Toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Testovat konkrétní verzi před jejím povýšením. |

> **Připojujte agenty ke *klientskému* koncovému bodu.** Protože vždy poskytuje výchozí verzi, můžete
> povyšovat nové verze **bez změny kódu agenta a jeho opětovného nasazení**.

### Připojení místního agenta

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) používá `FoundryToolbox`, která je součástí
předběžné verze `agent-framework-foundry-hosting` balíčku. Na rozdíl od hostovaného nástroje MCP volaného službou modelu běží
tento adaptér v procesu agenta. Ověřuje **jak** vyhledávání nástrojů, tak jejich volání
a mapuje nastavení schvalování jednotlivých nástrojů Toolbox na žádosti o schválení v Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Tyto proměnné nastavte v kořenovém adresáři `.env`. Použijte důvěryhodný koncový bod HTTPS vlastního nástroje Toolbox:
adaptér na tuto adresu URL odesílá token nositele Foundry.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Nejprve ověřte.** Pomocí ověřeného klienta MCP s **koncovým bodem specifickým pro danou verzi** prohlédněte názvy nástrojů. Výpis potvrzuje jejich nalezení, nikoli přístup k následné službě:
> `tools/list` před povýšením verze otestujte volání nástroje určeného jen pro čtení.
> před povýšením verze otestujte volání nástroje určeného jen pro čtení.

### Spuštění ukázky použití

Z kořenového adresáře úložiště:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Otevřete místní adresu URL DevUI uvedenou pro port **8096**. Pokud se zobrazí výzva, použijte token DevUI vypsaný v
terminálu; platí pouze pro tuto místní relaci. V uvedeném příkladu zadejte „Vyhledej v Microsoft
Learn požadavky na nástroj Foundry Toolbox.“ Než vyhledávání schválíte, zkontrolujte název nástroje a argumenty. Pokud vyhledání nebo volání vrátí
nebo `401` , zkontrolujte, která identita přistupuje k nástroji Toolbox a zvlášť které připojení přistupuje k jeho následné službě. `403`přistupuje k nástroji Toolbox a zvlášť které připojení přistupuje k jeho následné službě.
přistupuje k nástroji Toolbox a zvlášť které připojení přistupuje k jeho následné službě.

Kontrola zapojení ukázky **bez Azure**, spusťte `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Používá server MCP se zpětnou smyčkou a syntetický token, nikoli projekt Foundry.

---

## 5. Spravování verzí: bezpečné nasazování změn nástrojů

Spravování verzí v Toolbox vám dává výslovnou kontrolu nad tím, kdy se změny projeví:

1. **Vytvořte** novou verzi nástroje Toolbox s aktualizovanou sadou nástrojů.
2. **Otestujte** ji pomocí koncového bodu specifického pro verzi určeného (vývojářům) .
3. **Povyšte** ji na `default_version` až budete připraveni.

Každý agent připojený ke **klientskému** koncovému bodu automaticky získá povýšenou verzi — **bez
změn kódu a opětovného nasazení**. (První vytvořená verze se automaticky povýší na výchozí.)

Jde o ekvivalent správy nástrojů k nasazení blue/green: změnu ověříte odděleně,
a poté najednou změníte výchozí verzi pro všechny klienty.

---

## 6. Správa: jak Toolbox zlepšuje kontrolu

Toolbox je **spravován ve výchozím nastavení.**. Přehled mechanismů správy, které byste měli znát:

- **RBAC.** Přiřaďte **roli Foundry User** v projektu nástroje Toolbox **vývojáři,** který
  spravuje verze, a při použití toků OAuth také každému **koncovému uživateli,** jehož identita je zprostředkována.
  Agenti s výzvou potřebují přiřazení také své vlastní identitě instance. U hostovaných agentů
  ověřte požadavky na ověřování identity volajícího a připojení, místo abyste předpokládali,
  že se oprávnění vývojáře přenášejí i do běhového prostředí.
- **Centralizované přihlašovací údaje.** Přihlašovací údaje nástrojů jsou uloženy v připojeních **Foundry,**, nikoli v kódu agenta
  ani v `.env` souborech. Platforma je za běhu vkládá a obnovuje tokeny.
- **Ochranné mechanismy (Zásada RAI).** Připojte pojmenovanou zásadu zodpovědné AI k verzi nástroje Toolbox prostřednictvím
  `policies.rai_config.rai_policy_name`. Spouští se na **úrovni nástroje Toolbox**, nezávisle na jakémkoli
  filtru obsahu na úrovni modelu a prověřuje vstupy i výstupy nástrojů.
- **Schvalování MCP.** `tools/list` poskytuje zásady jednotlivých nástrojů. Koncový bod Toolbox **ne**
  blokuje `tools/call` volání `require_approval="always"`: **běhové prostředí agenta** musí před každým voláním pozastavit běh a počkat
  na rozhodnutí uživatele. Nepřepisujte zásady metadat adaptéru plošným nastavením „nikdy nevyžadovat“. Viz
  Vynucení schvalování nástrojů [Vynucení schvalování nástrojů](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Soukromá síťová komunikace.** Toolbox podporuje konfigurace virtuální sítě pro podniky, které chtějí
  udržet provoz uvnitř své sítě.
- **Viditelnost.** Díky centrální katalogizaci nástrojů konečně získáte přehled o tom, co
  existuje a kdo to používá.

---

## Praktická cvičení

1. **Refaktorování lekce 4.** Agent z lekce 4 má nástroj Microsoft Learn MCP natvrdo zakódovaný. Načrtněte, jak byste
   tento nástroj přesunuli do `agent-tools` nástroje Toolbox a přesměrovali `main.py` na klientský
   koncový bod nástroje Toolbox. Co se změní v `main.py`? Co tam už nebude?
2. **Návrh zvýšení verze.** Potřebujete přidat nástroj Web Search do živého nástroje Toolbox, který používá pět
   agentů. Popište postup vytvoření → testování → povýšení a vysvětlete, proč žádný z pěti agentů
   nevyžaduje opětovné nasazení.
3. **Výběr identit pro ověřování.** U hostovaného agenta, který volá nástroj MCP založený na OAuth prostřednictvím
   nástroje Toolbox, uveďte, které identity potřebují roli **Foundry User** a proč.
4. **Umístění ochranných mechanismů.** Vysvětlete rozdíl mezi filtrem obsahu na úrovni modelu a
   ochranným mechanismem nástroje Toolbox a uveďte scénář, kdy potřebujete konkrétně ochranný mechanismus Toolbox.

---

## Související: dovednosti

Nástroj Toolbox sdílí **nástroje,** (tedy věci, které může agent volat). **Dovednost** sdílí **pokyny,** (tedy verzovaný balíček znalostí, jimiž se agent řídí). [Lekce 14](../lesson-14-memory-and-skills/README.md) ((preview)) porovnává obě možnosti a ukazuje, jak vytvořit dovednost a spravovat její verze.

---

## Zdroje

- [Vytváření, testování a nasazení nástroje Toolbox ve Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Katalog nástrojů — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — poskytovatel Microsoft Foundry (nástroje)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Přehled ochranných mechanismů](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Začínáme s Foundry ve VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Přehled Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s výzvou ve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Použití prostředí Microsoft Copilot harness s agenty s výzvou ((preview))](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámení prostředí Microsoft Copilot harness a odolnost hostovaných agentů](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívající prostředí Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnání deklarativních agentů a agentů s vlastním enginem pro Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrace Microsoft Agent Framework se službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Předchozí:** [Lekce 5 — produkční hostovaní agenti](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Další:** [Lekce 7 — víceagentové systémy a A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->