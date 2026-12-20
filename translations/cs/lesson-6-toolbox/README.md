# Lekce 6: Microsoft Toolbox — spravované nástroje pro agenty

Autor [Lekce 5](../lesson-5-hosted-agents-production/README.md) váš hostovaný agent běží v
produkčním prostředí s úložištěm a způsobem správy, které vaše organizace potřebuje. Vraťme se ale k
agentovi z lekce 4: každý nástroj byl **pevně zakódován** do něj `main.py` — adresa URL Microsoft Learn MCP, vektorové úložiště pro vyhledávání souborů a podobně. To funguje pro jednoho agenta. Ale
ne **škáluje** na
organizaci s desítkami agentů a týmů.

V této lekci představíme **Microsoft Toolbox**: způsob, jakým vám Foundry umožňuje definovat vybranou sadu
nástrojů **jednou**, spravovat je **centrálně**, a zpřístupnit je libovolnému agentovi prostřednictvím **jednoho
spravovaného koncového bodu**. Služba [Toolbox je obecně dostupná](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
jednotlivé nástroje a integrace klientů mohou mít odlišný stav vydání.

## Cíle učení

Na konci této lekce budete umět:

- Vysvětlit problém přebujelého množství nástrojů, který Toolbox řeší.
- Popsat, jak vytvářet, vyhledávat, používat a spravovat nástroje toolboxu.
- **Vytvořit** verzi toolboxu pomocí Foundry SDK.
- **Používat** toolbox z lokálního agenta Microsoft Agent Framework prostřednictvím jediného koncového bodu MCP.
- Využít **správy verzí** k nasazování změn nástrojů bez úprav kódu agenta a jeho opětovného nasazení.
- Uplatňovat **správu**: RBAC, vkládání přihlašovacích údajů a zásady ochranných mechanismů (RAI) .

---

## Požadavky

1. Absolvovali jste [lekci 4](../lesson-4-agentdeployment/README.md) a nejlépe také
   [lekci 5](../lesson-5-hosted-agents-production/README.md).
2. Projekt **Microsoft Foundry** s oprávněním vytvářet a spravovat prostředky toolboxu.
3. **Azure CLI** s ověřeným přihlášením: `az login`. Ukázka požaduje tokeny pro
   `https://ai.azure.com/.default` pomocí vaší vývojářské identity.
4. **Python 3.12+** s nainstalovanými závislostmi kurzu (`python -m pip install -r requirements.txt`
   z kořenového adresáře úložiště).
5. Nasazení modelu (například `gpt-5.1`). V kořenovém adresáři `.env`nastavte `FOUNDRY_PROJECT_ENDPOINT`
   na koncový bod projektu a `FOUNDRY_MODEL` na **název nasazení**.

---

## 1. Problém: přebujelé množství nástrojů

Jeden agent může záviset na mnoha nástrojích — REST API, serverech MCP, konektorech a postupech — z nichž každý
má vlastní způsob ověřování a tým, který za něj odpovídá. Při rozšiřování napříč organizací:

- Týmy **znovu nezávisle implementují tytéž nástroje** .
- **Přihlašovací údaje se duplikují** napříč agenty a repozitáři.
- **Správa je nejednotná** — každý agent zásady (vynucuje, nebo na ně) zapomíná.
- Vývojářům **chybí přehled** o existujících nástrojích a o tom, kdo je používá.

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

Podniky už infrastrukturu mají — brány, trezory přihlašovacích údajů, zásady i observabilitu.
Chybělo vývojářské prostředí, které by to vše zabalilo do něčeho **opětovně použitelného,
vyhledatelného a ve výchozím nastavení spravovaného**. Tím je Toolbox.

---

## 2. Co je Toolbox

Služba **Toolbox** je **spravovaný prostředek Foundry**. . Jednou definujete vybranou sadu nástrojů a spravujete
je centrálně ve Foundry a zpřístupníte je prostřednictvím **jediného koncového bodu kompatibilního s MCP** , který může používat libovolný
agent. Platforma za běhu zajišťuje **vkládání přihlašovacích údajů, obnovování tokenů a
vynucování podnikových zásad**.

Protože je toolbox spravovaný prostředek, můžete přidávat, odebírat nebo měnit konfiguraci nástrojů **bez
změn kódu agenta** — agent se vždy připojuje ke stejnému koncovému bodu.

Přehled [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
popisuje čtyři způsoby práce s nástroji:

| Oblast | Co umožňuje |
|--------|-----------------|
| **Vytváření** | Vybrat nástroje, nakonfigurovat jejich připojení a publikovat verzi. |
| **Vyhledávání** | Pomocí vyhledávání nástrojů najít ty relevantní, aniž by bylo nutné uvádět všechny definice v každém požadavku modelu. |
| **Používání** | Připojit agenta k jedinému koncovému bodu kompatibilnímu s MCP a vyhledávat a volat nástroje. |
| **Správa** | Centrálně spravovat přístup, zásady a povyšování verzí. |

Rozhraní pro používání je **otevřené**: toolbox může používat libovolný běhový modul nebo klient kompatibilní s MCP —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio nebo
vlastní kód.

Toolboxy lze sdílet mezi různými typy agentů; nejsou vyhrazené hostovaným agentům.
Promptový agent využívající prostředí Microsoft Copilot **(verze Preview)** může volat toolbox, ale jeho vlastní
identita instance potřebuje roli **Foundry User** v projektu, nezávisle na roli vašeho uživatele.
Tuto roli přiřaďte až po vytvoření agenta; viz
[požadavky na identitu prostředí harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Typy nástrojů, které může toolbox obsahovat

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · odkazy na dovednosti (verze Preview), a také
**ochranná (zásada) RAI** uplatněná na úrovni toolboxu.

> **Tip:** Používejte jedinečné názvy a jasné popisy, aby model dokázal rozlišit podobné nástroje.
> Informace o podpoře jednotlivých nástrojů, oblastí, modelů a klientů najdete v [průvodci toolboxem](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> .

---

## 3. Vytvoření toolboxu

S balíčkem z kurzu `azure-ai-projects` použijte `project.toolboxes.create_version` a třídu nástroje určenou pro toolbox. Následující příklad publikuje verzi obsahující vyhledávání dokumentace
Microsoft Learn pouze pro čtení.
Spuštěním se zapíše do vašeho projektu Foundry **.**. Pokud už
toolbox máte, tento krok přeskočte a použijte jeho koncový bod pro klienty.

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

Veřejný server Learn MCP nepotřebuje přihlašovací údaje pro navazující službu. U chráněného serveru
nakonfigurujte připojení Foundry **connection** a odkazujte na něj pomocí `project_connection_id`; nevkládejte do agenta klíč rozhraní API. Toolboxy můžete spravovat také pomocí REST API,
nebo Foundry Toolkit. `azd`a Foundry Toolkit.

---

## 4. Použití toolboxu z agenta

Toolbox zpřístupňuje **koncový bod MCP**. . Existují dva způsoby:

| Role | Koncový bod | Kdy použít |
|------|----------|-------------|
| **Uživatel toolboxu** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Připojuje agenty. Vždy poskytuje **výchozí verzi**. |
| **Vývojář toolboxu** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Testovat konkrétní verzi před jejím povýšením. |

> **Agenty připojujte ke *koncovému bodu* pro uživatele.** . Protože vždy poskytuje výchozí verzi, můžete
> povyšovat nové verze **bez změn kódu agenta nebo jeho opětovného nasazení**.

### Připojte místního agenta; používá

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) který poskytuje `FoundryToolbox`, předběžná verze balíčku
předběžné verze `agent-framework-foundry-hosting` . Na rozdíl od hostovaného nástroje MCP, který volá služba modelu,
tento adaptér běží v procesu vašeho agenta. Ověřuje **jak** vyhledávání nástrojů, tak jejich volání
a mapuje nastavení schvalování jednotlivých nástrojů toolboxu na žádosti o schválení v Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Nastavte tyto proměnné v kořenovém adresáři `.env`. Použijte důvěryhodný koncový bod HTTPS vlastního toolboxu:
adaptér na tuto adresu URL odesílá nosný token Foundry.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Nejprve ověřte.** Pomocí ověřeného klienta MCP použijte **koncový bod konkrétní** verze a
> `tools/list` zkontrolujte názvy nástrojů. Výpis potvrzuje jejich vyhledání, nikoli přístup k navazující službě: před povýšením verze vyzkoušejte
> volání nástroje pouze pro čtení.

### Spuštění ukázky použití

Z kořenového adresáře úložiště:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Otevřete místní adresu URL DevUI vypsanou pro port **8096**. Pokud se zobrazí výzva, použijte token DevUI vypsaný v
terminálu; platí pouze pro tuto místní relaci. Ve výše uvedeném příkladu požádejte: „Vyhledej v Microsoft
Learn předpoklady pro toolbox Foundry.“ Před
schválením vyhledávání zkontrolujte název nástroje a argumenty. Pokud vyhledání nebo volání vrátí `401` nebo `403`, zkontrolujte, která identita
přistupuje k toolboxu a zvlášť která identita a připojení přistupují k navazující službě.

Chcete-li ověřit zapojení ukázky **bez Azure,**, spusťte `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
. Používá lokální server MCP a syntetický token, nikoli projekt Foundry.

---

## 5. Správa verzí: bezpečné nasazování změn nástrojů

Správa verzí toolboxu umožňuje výslovně řídit, kdy se změny projeví:

1. **Vytvořte** novou verzi toolboxu s aktualizovanou sadou nástrojů.
2. **Otestujte** ji na koncovém bodu konkrétní (vývojářské) verze.
3. **Povyšte** ji na `default_version` až budete připraveni.

Každý agent připojený ke **koncovému bodu** pro uživatele automaticky získá povýšenou verzi — **bez
změn kódu a opětovného nasazení**. (První vytvořená verze se automaticky povýší na výchozí.)

Jde o obdobu nasazení blue/green pro správu nástrojů: změnu ověříte odděleně
a pak najednou přepnete výchozí verzi pro všechny uživatele.

---

## 6. Správa: jak Toolbox zlepšuje kontrolu

Toolbox je **ve výchozím nastavení spravovaný**. . Měli byste znát tyto mechanismy správy:

- **RBAC.** Přiřaďte roli **Foundry User** v projektu toolboxu **vývojáři** který
  spravuje verze, a v případě toků OAuth také každému **koncovému uživateli** , jehož identita je zprostředkována.
  Promptoví agenti potřebují přiřadit tuto roli také své vlastní identitě instance. U hostovaných agentů
  ověřte požadavky na ověřování volající identity a připojení; nepředpokládejte, že se oprávnění
  vývojáře automaticky přenášejí do běhového prostředí.
- **Centralizované přihlašovací údaje.** Přihlašovací údaje nástrojů jsou uloženy v **připojeních Foundry**, , nikoli v kódu agenta
  ani v `.env` souborech. Platforma je vkládá a za běhu obnovuje tokeny.
- **Ochranné mechanismy (Zásada RAI).** Připojte pojmenovanou zásadu odpovědné AI k verzi toolboxu prostřednictvím
  `policies.rai_config.rai_policy_name`. Běží na **úrovni toolboxu**, nezávisle na jakémkoli
  filtru obsahu na úrovni modelu a prověřuje vstupy i výstupy nástrojů.
- **Schvalování MCP.** `tools/list` zobrazuje zásady pro jednotlivé nástroje. Koncový bod toolboxu **ne**
  blokuje `tools/call` volání `require_approval="always"`: **běhové prostředí agenta** se musí pozastavit a počkat
  na rozhodnutí uživatele před každým voláním. Nepřepisujte zásady metadat adaptéru nastavením „nikdy nevyžadovat“. Viz
  téma [Vynucení schvalování nástrojů](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Soukromé síťové připojení.** Toolbox podporuje konfigurace virtuálních sítí pro podniky, které
  chtějí udržet provoz ve své síti.
- **Přehled.** Díky centrální katalogizaci nástrojů konečně získáte přehled o tom, co
  existuje a kdo to používá.

---

## Praktická cvičení

1. **Refaktorujte lekci 4.** Agent z lekce 4 má nástroj Microsoft Learn MCP pevně zakódovaný. Načrtněte, jak byste
   přesunuli tento nástroj do `agent-tools` toolboxu a přesměrovali `main.py` na koncový bod toolboxu pro uživatele. Co se změní v
   ? Co už v něm nebude? `main.py`?
2. **Navrhněte aktualizaci verze.** Potřebujete přidat nástroj Web Search do aktivního toolboxu, který používá pět
   agentů. Popište postup vytvoření → testování → povýšení a vysvětlete, proč žádného z pěti agentů
   není nutné znovu nasazovat.
3. **Vyberte identity pro ověřování.** U hostovaného agenta, který volá nástroj MCP založený na OAuth prostřednictvím
   toolboxu, uveďte, které identity potřebují roli **Foundry User** a proč.
4. **Umístění ochranných mechanismů.** Vysvětlete rozdíl mezi filtrem obsahu na úrovni modelu a
   ochranným mechanismem toolboxu a uveďte situaci, kdy potřebujete právě ochranný mechanismus toolboxu.

---

## Související téma: dovednosti

Toolbox sdílí **nástroje** (— věci, které agent může volat). **Dovednost** sdílí **pokyny** (— verzovaný balíček znalostí, podle kterého se agent řídí). [Lekce 14](../lesson-14-memory-and-skills/README.md) (verze Preview) porovnává oba přístupy a ukazuje, jak dovednost vytvořit a verzovat.

---

## Zdroje

- [Vytváření, testování a nasazení toolboxu ve Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Katalog nástrojů — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — poskytovatel Microsoft Foundry (nástroje)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Přehled ochranných mechanismů](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Začínáme s Foundry ve VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Přehled Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptoví agenti ve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Používání prostředí Microsoft Copilot s promptovými agenty (verze Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámení o prostředí Microsoft Copilot a odolnosti hostovaných agentů](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívající prostředí Microsoft Copilot v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnejte deklarativní agenty a agenty s vlastním enginem pro Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrace Microsoft Agent Framework se službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Předchozí:** [Lekce 5 — hostovaní agenti pro produkční prostředí](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Další:** [Lekce 7 — více agentů a A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->