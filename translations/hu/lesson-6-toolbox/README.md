# 6. lecke: Microsoft Toolbox — felügyelt eszközök ügynökök számára

Az [5. lecke](../lesson-5-hosted-agents-production/README.md) végére a hosztolt ügynököd
éles környezetben fut, a szervezeted számára szükséges tárolási és felügyeleti megoldásokkal. De tekints vissza a
4. lecke ügynökére: minden eszköz **közvetlenül be volt kódolva** ebbe: `main.py` — a Microsoft Learn MCP URL-je, a
fájlkeresés vektortára és így tovább. Ez egy ügynöknél működik, de **nem** skálázható egy olyan
szervezetre, ahol több tucat ügynök és csapat dolgozik.

Ez a lecke bemutatja a **Microsoft Toolboxot**: a Foundry ezzel teszi lehetővé egy gondosan összeállított
eszközkészlet **egyszeri**, definiálását, **központi**, kezelését és bármely ügynök számára való elérhetővé tételét egy **egyetlen,
felügyelt végponton keresztül**.

## Tanulási célok

A lecke végére képes leszel:

- Elmagyarázni az eszközök elszaporodásának problémáját, amelyet a Toolbox megold.
- Ismertetni a **Build** és a **Consume** pilléreket, valamint az eszköztárban szereplő eszköztípusokat.
- **Létrehozni** egy eszköztárverziót a Foundry SDK-val.
- **Használni** egy eszköztárat egy Microsoft Agent Framework által hosztolt ügynökből, egyetlen MCP-végponton keresztül.
- A **verziókezeléssel** élesíteni az eszközök módosításait az ügynök kódjának módosítása vagy újratelepítés nélkül.
- Alkalmazni a **felügyeleti**: szabályzatokat: RBAC, hitelesítő adatok beinjektálása és védőkorlátok (RAI) terén.

---

## Előfeltételek

1. A [4. lecke](../lesson-4-agentdeployment/README.md) és ideális esetben az
   [5. lecke elvégzése](../lesson-5-hosted-agents-production/README.md).
2. Egy **Microsoft Foundry** projekt, amelyben jogosultságod van eszköztár-erőforrások létrehozására és kezelésére.
3. **Azure CLI** hitelesítve: `az login`. A Foundry eszköztár API-ihoz a
   `https://ai.azure.com/.default` tokenhatókör szükséges (lásd az alábbi kódban).
4. **Python 3.12+** vagy újabb verzió a kurzus függőségeivel (`pip install -r ../requirements.txt`).
5. Egy aktuális, ki nem vezetett modelltelepítés (például `gpt-5.1`). Kerüld a kivezetett GPT-4o / GPT-4.1 modelleket.

---

## 1. A probléma: az eszközök elszaporodása

Egyetlen ügynök számos eszköztől függhet — REST API-któl, MCP-kiszolgálóktól, összekötőktől és folyamatoktól —, amelyek mindegyike
saját hitelesítési modellel és felelős csapattal rendelkezik. A szervezet méretének növekedésével:

- A csapatok **újra megvalósítják ugyanazokat az eszközöket** egymástól függetlenül.
- **A hitelesítő adatok duplikálódnak** az ügynökök és adattárak között.
- **A felügyelet következetlenné válik** — minden ügynök maga érvényesíti (vagy elfelejti) a szabályzatokat.
- Alig van **rálátás** arra, hogy milyen eszközök léteznek, és ki használja őket.

A fejlesztők elakadnak — nem azért, mert a modellek nem elég alkalmasak, hanem mert **az eszközök integrálása válik
szűk keresztmetszetté**.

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

A nagyvállalatok már rendelkeznek az infrastruktúrával: átjárókkal, hitelesítőadat-tárolókkal, szabályzatokkal és megfigyelhetőséggel.
Ami hiányzott, az egy olyan fejlesztői megoldás, amely mindezt **újrafelhasználható,
felfedezhető és alapértelmezetten felügyelt formába foglalja**. Ez a Toolbox.

---

## 2. Mi az a Toolbox?

A **Toolbox** egy **felügyelt Foundry-erőforrás**. Egyszer definiálsz egy gondosan összeállított eszközkészletet,
központilag kezeled a Foundryban, és elérhetővé teszed **egyetlen MCP-kompatibilis végponton keresztül** amelyet bármely
ügynök használhat. Futásidőben a platform kezeli **a hitelesítő adatok beinjektálását, a tokenek frissítését és
a vállalati szabályzatok érvényesítését**.

Mivel az eszköztár felügyelt erőforrás, hozzáadhatsz, eltávolíthatsz vagy újrakonfigurálhatsz eszközöket **anélkül,
hogy módosítanád az ügynök kódját** — az ügynök mindig ugyanahhoz a végponthoz csatlakozik.

A Toolbox négy pilléren keresztül fedi le az eszközök életciklusát; a **Build** és a **Consume** már most
elérhető:

| Pillér | Állapot | Mire ad lehetőséget |
|--------|--------|-----------------|
| **Build** | Már elérhető | Eszközök kiválasztása, a hitelesítés központi konfigurálása, valamint bármely csapat által használható, újrafelhasználható eszköztár közzététele. |
| **Consume** | Már elérhető | Bármely ügynök csatlakoztatása egyetlen MCP-kompatibilis végponthoz az eszköztár összes eszközének dinamikus felfedezéséhez és meghívásához. |

A használati felület **nyitott**: bármely MCP-kompatibilis futtatókörnyezet vagy kliens használhat eszköztárat —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio vagy
egyéni kód.

### Az eszköztárban szereplő eszköztípusok

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill hivatkozások, valamint egy
**védőkorlát- (RAI) szabályzat** az eszköztár rétegében alkalmazva.

> **Tipp:** Adj meg egy `description` értéket **minden** eszközhöz, hogy a modell kiválaszthassa a megfelelőt. Egy eszköztár
> legfeljebb **egy név nélküli eszközt engedélyez típusonként** — az azonos típus minden további példányának adj
> egyedi `name`értéket, különben `invalid_payload` hibát kapsz.

---

## 3. Eszköztár létrehozása

Az eszköztárak a Foundry SDK-kkal (Python/.NET/JavaScript), a REST API-val, a `azd`eszközzel és a
**Microsoft Foundry Toolkit for VS Code segítségével kezelhetők**. Íme a Python (`azure-ai-projects`) használatának mintája:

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

Figyeld meg, mit **nem** teszel: nem helyezel titkos adatokat az ügynökbe. A hitelesítő adatokat egy Foundry
**kapcsolat** (`project_connection_id`) tárolja, és a platform a híváskor injektálja őket.

> **Megjegyzés az előzetes verzióhoz.** A Toolbox **kezelése** (verziók létrehozása/frissítése) előzetes verziójú funkció.
> A fent bemutatott `project.toolboxes.*` műveletek az SDK előzetes buildjeiben, a REST API-ban `azd`,
> és a **Foundry Toolkit for VS Code eszközben** érhetők el — **nem** részei a kurzus más részein használt, rögzített verziójú `azure-ai-projects` csomagnak.
> A fenti kódrészletet tekintsd a Build lépés mintájának; ha kattintással szeretnéd végrehajtani, hozd létre az eszköztárat a
> Foundry portálon **vagy a** segítségével: **Foundry Toolkit**. Az alábbi
> **Consume** lépés már most működik a kurzus rögzített verziójú SDK-jával.

---

## 4. Eszköztár használata az ügynökből

Az eszköztár egy **MCP-végpontot tesz elérhetővé**. Kétféle minta létezik:

| Szerepkör | Végpont | Mikor használd |
|------|----------|-------------|
| **Eszköztár-felhasználó** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Ügynökök csatlakoztatására. Mindig az **alapértelmezett verziót szolgálja ki**. |
| **Eszköztár-fejlesztő** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Egy adott verzió tesztelésére annak élesítése előtt. |

> **Az ügynököket a *felhasználói* végponthoz csatlakoztasd.** Mivel ez mindig az alapértelmezett verziót szolgálja ki,
> új verziókat élesíthetsz **az ügynök kódjának módosítása vagy újratelepítés nélkül**.

### Integráció Microsoft Agent Framework által hosztolt ügynökkel

Emlékezz: a 4. lecke ügynöke egyetlen, közvetlenül bekódolt MCP-eszközt adott hozzá ezzel: `client.get_mcp_tool(...)`. A
Toolbox esetén ehelyett **egyetlen** `MCPStreamableHTTPTool` eszközt irányítasz az eszköztár végpontjára — és az ügynök
megkapja az **összes** eszközt az eszköztárból, központi felügyelettel:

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

A megfelelő `.env` (megjegyzés: használj **aktuális** modellt, például `gpt-5.1`, **ne** a kivezetett modellt:
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **Először ellenőrizd.** A teljes ügynök bekötése előtt csatlakoztass egy MCP kliens-SDK-t (`pip install mcp`) a
> következő **verzióspecifikus** végponthoz, és listázd az eszközöket, hogy megbizonyosodj a megfelelő betöltésükről.

### A használati példa futtatása

A lecke tartalmaz egy futtatható használati példát: [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). Ez
ugyanazt a `FoundryChatClient.get_mcp_tool(...)` mintát használja, amelyet a 2. leckében tanultál, de az egyetlen
MCP-eszközt az **eszköztárad** végpontjára irányítja — így az ügynök megkapja az eszköztár összes felügyelt eszközét:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

Nyisd meg a kiírt `http://localhost:8096` URL-t, és tegyél fel egy kérdést, amely használja az
eszköztárad egyik eszközét. Adj hozzá vagy frissíts egy eszközt az eszköztárban, majd kérdezz újra — **ennek a kódnak a
módosítása nélkül** —, hogy lásd a központi felügyeletet és a verziókezelést működés közben.

---

## 5. Verziókezelés: az eszközmódosítások biztonságos élesítése

Az eszköztár verziókezelése pontosan szabályozhatóvá teszi, hogy mikor lépjenek életbe a módosítások:

1. **Hozz létre** egy új eszköztárverziót a frissített eszközkészlettel.
2. **Teszteld** a verzióspecifikus (fejlesztői) végponton.
3. **Élesítsd** erre: `default_version` amikor készen állsz.

A **felhasználói** végpontra mutató minden ügynök automatikusan átveszi az élesített verziót — **nincs
kódmódosítás, nincs újratelepítés**. (Az elsőként létrehozott verzió automatikusan alapértelmezetté válik.)

Ez az eszközfelügyeletben a blue/green telepítés megfelelője: a módosítást elkülönítve ellenőrzöd,
majd minden felhasználó számára egyszerre váltod át az alapértelmezett verziót.

---

## 6. Felügyelet: hogyan javítja a Toolbox a kontrollt?

A Toolbox **alapértelmezetten felügyelt**. Az alábbi felügyeleti lehetőségeket érdemes ismerned:

- **RBAC.** Add meg a **Foundry User** szerepkört a projekten minden érintett identitásnak: a **fejlesztőnek** aki
  az eszköztárverziókat kezeli, az **ügynök felügyelt identitásának** (a futásidőben eszközöket hívó hosztolt ügynökök
  esetén), valamint OAuth-folyamatoknál a **végfelhasználónak** akinek identitását a rendszer közvetíti.
- **Központosított hitelesítő adatok.** Az eszközök hitelesítő adatai Foundry **kapcsolatokban**, vannak, nem az ügynök kódjában
  vagy `.env` fájlokban. A platform futásidőben injektálja őket és frissíti a tokeneket.
- **Védőkorlátok (RAI-szabályzat).** Csatolj egy elnevezett, felelős MI-re vonatkozó szabályzatot az eszköztárverzióhoz ezzel:
  `policies.rai_config.rai_policy_name`. Ez az **eszköztár rétegében**, fut, minden
  modellszintű tartalomszűrőtől függetlenül, és ellenőrzi az eszközök bemeneteit és kimeneteit.
- **MCP-jóváhagyás.** Az eszközönkénti `require_approval` szabályozza, hogy egy MCP-eszközhíváshoz szükséges-e jóváhagyás —
  ugyanaz a jóváhagyási munkafolyamat, amelyet itt láttál: [5. lecke, 7. szakasz](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **Privát hálózatkezelés.** A Toolbox támogatja a virtuális hálózati konfigurációkat azon vállalatok számára, amelyek
  a forgalmat a saját hálózatukon belül tartják.
- **Átláthatóság.** Mivel az eszközöket központilag katalogizálják, végre nyilvántartást kapsz arról, hogy mi
  létezik, és ki használja.

---

## Gyakorlati feladatok

1. **A 4. lecke átalakítása.** A 4. lecke ügynöke közvetlenül bekódolja a Microsoft Learn MCP-eszközt. Vázold fel, hogyan
   helyeznéd át ezt az eszközt egy `agent-tools` eszköztárba, és hogyan irányítanád át a `main.py` hivatkozást az eszköztár felhasználói
   végpontjára. Mi változik ebben: `main.py`? Mi nem szerepelne többé benne?
2. **Verziófrissítés megtervezése.** Egy Web Search eszközt kell hozzáadnod egy öt
   ügynök által használt éles eszköztárhoz. Írd le a létrehozás → tesztelés → élesítés lépéseit, és magyarázd el, miért nem kell
   az öt ügynök egyikét sem újratelepíteni.
3. **A hitelesítési identitások kiválasztása.** Egy olyan hosztolt ügynök esetén, amely eszköztáron keresztül hív meg egy
   OAuth-alapú MCP-eszközt, sorold fel, mely identitásoknak van szükségük a **Foundry User** szerepkörre, és miért.
4. **A védőkorlát elhelyezése.** Magyarázd el a modellszintű tartalomszűrő és az
   eszköztár védőkorlátja közötti különbséget, és adj meg egy helyzetet, amelyben kifejezetten az eszköztár védőkorlátjára van szükség.

---

## Források

- [Eszköztár létrehozása, tesztelése és telepítése a Foundryban](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Eszközkatalógus — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry szolgáltató (eszközök)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [A védőkorlátok áttekintése](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Első lépések a Foundryval a VS Code-ban (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**Előző:** [5. lecke — Éles környezetben hosztolt ügynökök](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Következő:** [7. lecke — Többügynökös rendszerek és A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->