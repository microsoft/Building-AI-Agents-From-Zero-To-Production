# 6. lecke: Microsoft Toolbox — szabályozott eszközök ügynököknek

Az [5. leckére](../lesson-5-hosted-agents-production/README.md) a hosztolt ügynököd már
éles környezetben fut, a szervezeted számára szükséges tárolási és irányítási feltételekkel. De tekints vissza a
4. lecke ügynökére: minden eszköz **be volt drótozva** ebbe: `main.py` — a Microsoft Learn MCP URL-je, a
fájlkeresés vektortára és így tovább. Ez egy ügynöknél működik. De **nem** skálázható egy olyan
szervezetre, amelyben több tucat ügynök és csapat van.

Ez a lecke bemutatja a **Microsoft Toolboxot**: amellyel a Foundry lehetővé teszi, hogy egy gondosan összeállított
eszközkészletet **egyszer**, definiálj, **központilag**, kezelj, és bármely ügynök számára elérhetővé tegyél egy **egyetlen,
szabályozott végponton keresztül**. A [Toolbox szolgáltatás általánosan elérhető](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
az egyes eszközök és ügyfélintegrációk kiadási állapota eltérhet.

## Tanulási célok

A lecke végére képes leszel:

- Elmagyarázni az eszközök elszaporodásának problémáját, amelyet a Toolbox megold.
- Bemutatni a Toolbox-eszközök létrehozását, felfedezését, használatát és szabályozását.
- **Létrehozni** egy Toolbox-verziót a Foundry SDK-val.
- **Használni** egy Toolboxot helyi Microsoft Agent Framework-ügynökből, egyetlen MCP-végponton keresztül.
- Alkalmazni a **verziókezelést** az eszközök módosításainak kiadásához az ügynök kódjának módosítása vagy újratelepítése nélkül.
- Alkalmazni az **irányítási**: szabályzatokat: RBAC, hitelesítő adatok befecskendezése és védőkorlát (RAI) szabályzatok.

---

## Előfeltételek

1. Elvégezted a [4. leckét](../lesson-4-agentdeployment/README.md) és lehetőleg az
   [5. leckét](../lesson-5-hosted-agents-production/README.md).
2. Egy **Microsoft Foundry** projekt, amelyben jogosult vagy Toolbox-erőforrásokat létrehozni és kezelni.
3. **Azure CLI** hitelesítve: `az login`. A példa jogkivonatokat kér ehhez:
   `https://ai.azure.com/.default` a fejlesztői identitásoddal.
4. **Python 3.12+** a kurzus függőségeinek telepítésével (`python -m pip install -r requirements.txt`
   a tárház gyökeréből).
5. Egy modelltelepítés (például `gpt-5.1`). A gyökérkönyvtárban található `.env`fájlban állítsd be ezt: `FOUNDRY_PROJECT_ENDPOINT`
   a projekt végpontjára, ezt pedig: `FOUNDRY_MODEL` a **telepítés nevére**.

---

## 1. A probléma: az eszközök elszaporodása

Egyetlen ügynök is számos eszköztől függhet — REST API-któl, MCP-kiszolgálóktól, összekötőktől és folyamatoktól —, amelyek
mindegyikéhez saját hitelesítési modell és tulajdonos csapat tartozik. A szervezeti szintű skálázás során:

- A csapatok **ugyanazokat az eszközöket valósítják meg újra** egymástól függetlenül.
- **A hitelesítő adatok megkettőződnek** az ügynökök és a tárházak között.
- **Az irányítás következetlenné válik** — minden ügynök maga érvényesíti (vagy felejti el) a szabályzatokat.
- Alig van **rálátás** arra, milyen eszközök léteznek, és kik használják őket.

A fejlesztők elakadnak — nem azért, mert a modellek ne lennének elég alkalmasak, hanem mert **az eszközök integrációja
szűk keresztmetszetté válik**.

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

A vállalatok már rendelkeznek az infrastruktúrával: átjárókkal, hitelesítőadat-tárakkal, szabályzatokkal és megfigyelhetőségi eszközökkel.
Eddig egy olyan fejlesztői megoldás hiányzott, amely mindezt **újrafelhasználható,
felfedezhető és alapértelmezetten szabályozott formában csomagolja össze**. Ez a Toolbox.

---

## 2. Mi az a Toolbox?

A **Toolbox** egy **felügyelt Foundry-erőforrás**. Egy gondosan összeállított eszközkészletet egyszer definiálsz,
központilag kezeled a Foundryban, és elérhetővé teszed **egyetlen MCP-kompatibilis végponton** keresztül, amelyet bármely
ügynök használhat. Futásidőben a platform kezeli a **hitelesítő adatok befecskendezését, a jogkivonatok frissítését és
a vállalati szabályzatok érvényesítését**.

Mivel a Toolbox felügyelt erőforrás, eszközöket adhatsz hozzá, távolíthatsz el vagy konfigurálhatsz újra **anélkül, hogy
módosítanád az ügynök kódját** — az ügynök mindig ugyanahhoz a végponthoz csatlakozik.

A [Toolbox áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
az eszközökkel végzett munka négy módját ismerteti:

| Pillér | Amit lehetővé tesz |
|--------|-----------------|
| **Létrehozás** | Eszközök kiválasztása, kapcsolataik konfigurálása és egy verzió közzététele. |
| **Felfedezés** | Releváns eszközök keresése az eszközkeresővel, anélkül hogy minden modellkérésben fel kellene sorolni az összes definíciót. |
| **Használat** | Ügynök csatlakoztatása egy MCP-kompatibilis végponthoz az eszközök felfedezéséhez és meghívásához. |
| **Szabályozás** | Hozzáférés, szabályzatok és verziók előléptetésének központi kezelése. |

A használati felület **nyitott**: bármely MCP-kompatibilis futtatókörnyezet vagy kliens használhat Toolboxot —
a Microsoft Agent Framework, a LangGraph, a GitHub Copilot, a Claude Code, a Microsoft Copilot Studio vagy
egyéni kód.

A Toolboxok különböző ügynöktípusok között megoszthatók, nem kizárólag hosztolt ügynökök számára érhetők el.
A Microsoft Copilot harness használatával működő promptügynök **(előzetes verzió)** meghívhat egy Toolboxot, de a saját
példányidentitásának szüksége van a **Foundry User** szerepkörre a projekten, a te felhasználói szerepkörödtől függetlenül.
Ezt a szerepkört csak az ügynök létrehozása után rendeld hozzá; lásd a
[harness-identitás előfeltételeit](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### A Toolboxban elhelyezhető eszköztípusok

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill-hivatkozások (előzetes verzió), valamint egy
**védőkorlát (RAI) szabályzat** a Toolbox szintjén alkalmazva.

> **Tipp:** Használj eltérő neveket és egyértelmű leírásokat, hogy a modell meg tudja különböztetni a hasonló eszközöket.
> Az eszközök, régiók, modellek és kliensek támogatásáról lásd a [Toolbox útmutatóját](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> további részletekért.

---

## 3. Toolbox létrehozása

A kurzus `azure-ai-projects` csomagjával használd ezt: `project.toolboxes.create_version` és egy
Toolbox-specifikus eszközosztályt. A következő példa egy olyan verziót tesz közzé, amely tartalmazza a csak olvasható
Microsoft Learn dokumentációkeresőt. **A futtatás módosítja a Foundry-projektedet**. Ha már
van Toolboxod, hagyd ki ezt a lépést, és használd annak fogyasztói végpontját.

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

A nyilvános Learn MCP-kiszolgálóhoz nem szükséges a mögöttes szolgáltatáshoz tartozó hitelesítő adat. Védett kiszolgálóhoz
konfigurálj egy Foundry **kapcsolatot** és hivatkozz erre: `project_connection_id`; ne helyezz API-
kulcsot az ügynöködbe. A Toolboxokat a REST API-val, a `azd`használatával vagy a Foundry Toolkittel is kezelheted.

---

## 4. Toolbox használata az ügynöködből

A Toolbox egy **MCP-végpontot**. tesz elérhetővé. Kétféle használati mód van:

| Szerepkör | Végpont | Mikor használd |
|------|----------|-------------|
| **Toolbox-fogyasztó** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Ügynökök csatlakoztatására. Mindig az **alapértelmezett verziót szolgálja ki**. |
| **Toolbox-fejlesztő** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Egy adott verzió tesztelésére az előléptetése előtt. |

> **Az ügynököket a *fogyasztói* végponthoz csatlakoztasd.** Mivel ez mindig az alapértelmezett verziót szolgálja ki,
> az új verziókat előléptetheted **az ügynök kódjának módosítása vagy újratelepítése nélkül**.

### A helyi ügynök csatlakoztatása

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) ezt használja: `FoundryToolbox`, amelyet a
kiadás előtti `agent-framework-foundry-hosting` csomag biztosít. A modellszolgáltatás által meghívott hosztolt MCP-eszközzel ellentétben
ez az adapter az ügynök folyamatában fut. Hitelesíti **mind** az eszközök felfedezését, mind az eszközhívásokat
és a Toolbox eszközönkénti jóváhagyási beállításait Agent Framework-jóváhagyási kérelmekre képezi le.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Állítsd be ezeket a változókat a gyökérkönyvtárban található `.env`fájlban. A saját Toolboxod megbízható HTTPS-végpontját használd:
az adapter Foundry bearer jogkivonatot küld erre az URL-re.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Előbb ellenőrizd.** Használj hitelesített MCP-klienst a **verzióspecifikus** végponttal és ezzel:
> `tools/list` az eszköznevek megtekintéséhez. A listázás csak a felfedezést igazolja, a mögöttes hozzáférést nem: a verzió előléptetése előtt tesztelj egy
> csak olvasható eszközhívást.

### A használati példa futtatása

A tárház gyökeréből:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Nyisd meg a helyi DevUI kiírt URL-jét a **8096**. porton. Ha a rendszer kéri, használd a terminálban kiírt DevUI-jogkivonatot;
ez csak erre a helyi munkamenetre érvényes. A fenti példához kérdezd ezt: „Keresd meg a Microsoft
Learnben a Foundry Toolbox előfeltételeit.” Ellenőrizd az eszköz nevét és argumentumait, mielőtt
jóváhagyod a keresést. Ha a felfedezés vagy a hívás ezt adja vissza: `401` vagy ezt: `403`, ellenőrizd, melyik identitás
fér hozzá a Toolboxhoz, és külön azt is, melyik kapcsolat éri el annak mögöttes szolgáltatását.

A példa összekapcsolásának **Azure nélküli**, ellenőrzéséhez futtasd ezt: `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Ez egy loopback MCP-kiszolgálót és egy szintetikus jogkivonatot használ, nem Foundry-projektet.

---

## 5. Verziókezelés: eszközmódosítások biztonságos kiadása

A Toolbox verziókezelése pontos ellenőrzést ad a módosítások hatálybalépése felett:

1. **Hozz létre** egy új Toolbox-verziót a frissített eszközkészlettel.
2. **Teszteld** a verzióspecifikus (fejlesztői) végponton.
3. **Léptesd elő** erre: `default_version` amikor készen állsz.

A **fogyasztói** végpontra irányított összes ügynök automatikusan átveszi az előléptetett verziót — **nincs
kódmódosítás, nincs újratelepítés**. (Az elsőként létrehozott verzió automatikusan alapértelmezetté lép elő.)

Ez az eszközszabályozásban a blue/green telepítés megfelelője: a módosítást elszigetelten ellenőrzöd,
majd egyszerre átváltod az alapértelmezett verziót minden fogyasztó számára.

---

## 6. Irányítás: hogyan javítja a Toolbox a kontrollt

A Toolbox **alapértelmezetten szabályozott**. Az alábbi irányítási eszközöket érdemes ismerned:

- **RBAC.** Add meg a **Foundry User** szerepkört a Toolbox projektjén annak a **fejlesztőnek** aki
  a verziókat kezeli, valamint OAuth-folyamatok esetén minden **végfelhasználónak** akinek identitását a rendszer közvetíti.
  A promptügynököknek is szükségük van a hozzárendelésre a saját példányidentitásukon. Hosztolt ügynököknél
  ellenőrizd a hívó identitást és a kapcsolat hitelesítési követelményeit, ahelyett hogy feltételeznéd,
  hogy fejlesztői jogosultságaid a futtatókörnyezetre is érvényesek.
- **Központosított hitelesítő adatok.** Az eszközök hitelesítő adatai a Foundry **kapcsolataiban**, találhatók, nem az ügynök kódjában
  vagy a `.env` fájlokban. A platform futásidőben befecskendezi őket és frissíti a jogkivonatokat.
- **Védőkorlátok (RAI-szabályzat).** Rendelj egy elnevezett felelős MI-szabályzatot egy Toolbox-verzióhoz ezen keresztül:
  `policies.rai_config.rai_policy_name`. Ez a **Toolbox rétegében**, fut, minden
  modellszintű tartalomszűrőtől függetlenül, és ellenőrzi az eszközök bemeneteit és kimeneteit.
- **MCP-jóváhagyás.** `tools/list` jelzi az eszközönkénti szabályzatot. A Toolbox végpontja **nem**
  blokkolja ezt: `tools/call` ennél: `require_approval="always"`: az **ügynök futtatókörnyezetének** minden hívás előtt meg kell állnia, és várnia kell
  a felhasználó döntésére. Ne írd felül az adapter metaadat-szabályzatát egy általános
  „soha ne kérjen jóváhagyást” beállítással. Lásd: [Eszközjóváhagyás kikényszerítése](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Privát hálózat.** A Toolbox támogatja a virtuális hálózati konfigurációkat olyan vállalatok számára, amelyek
  a hálózatukon belül tartják a forgalmat.
- **Átláthatóság.** Mivel az eszközöket központilag katalogizálják, végre leltárt kapsz arról, hogy
  mi létezik, és ki használja.

---

## Gyakorlati feladatok

1. **A 4. lecke átalakítása.** A 4. lecke ügynöke beégetve tartalmazza a Microsoft Learn MCP-eszközt. Vázold fel, hogyan
   helyeznéd át ezt az eszközt egy `agent-tools` Toolboxba, és hogyan irányítanád át ezt: `main.py` a Toolbox fogyasztói
   végpontjára. Mi változik ebben: `main.py`? Mi nem szerepel többé benne?
2. **Verziófrissítés megtervezése.** Egy Web Search eszközt kell hozzáadnod egy éles Toolboxhoz, amelyet öt
   ügynök használ. Ismertesd a létrehozás → tesztelés → előléptetés folyamatot, és magyarázd el, miért nem
   kell az öt ügynök egyikét sem újratelepíteni.
3. **A hitelesítési identitások kiválasztása.** Egy olyan hosztolt ügynök esetén, amely OAuth-alapú MCP-eszközt hív meg egy
   Toolboxon keresztül, sorold fel, mely identitásoknak van szükségük a **Foundry User** szerepkörre és miért.
4. **Védőkorlát elhelyezése.** Magyarázd el a modellszintű tartalomszűrő és a
   Toolbox-védőkorlát közötti különbséget, és adj meg egy esetet, amikor kifejezetten a Toolbox védőkorlátjára van szükség.

---

## Kapcsolódó téma: skillek

A Toolbox **eszközöket** (az ügynök által meghívható dolgokat)oszt meg. Egy **skill** pedig **utasításokat** (az ügynök által követett tudás verziókezelt csomagját). [A 14. lecke](../lesson-14-memory-and-skills/README.md) (előzetes verzió) összehasonlítja a kettőt, és bemutatja, hogyan hozható létre és verziózható egy skill.

---

## Források

- [Toolbox létrehozása, tesztelése és telepítése a Foundryban](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Eszközkatalógus — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry-szolgáltató (eszközök)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [A védőkorlátok áttekintése](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Első lépések a Foundryval a VS Code-ban (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot harness használata promptügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot harness bejelentése és a hosztolt ügynökök ellenálló képessége](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot harness által működtetett ügynökök a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [A Microsoft 365 Copilot deklaratív és egyéni motorügynökeinek összehasonlítása](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrációja a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Előző:** [5. lecke — Éles üzemű hosztolt ügynökök](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Következő:** [7. lecke — Többügynökös és A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->