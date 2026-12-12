# 6. lecke: Microsoft Toolbox — szabályozott eszközök ügynökök számára

Szerző: [5. lecke](../lesson-5-hosted-agents-production/README.md) a hosztolt ügynököd fut
éles környezetben, azzal a tárolási és szabályozási megközelítéssel, amelyre a szervezetednek szüksége van. De nézd meg újra a
4. lecke ügynökét: minden eszköz **beégetett** volt `main.py` — a Microsoft Learn MCP URL, a
fájlkeresési vektortár és így tovább. Ez egy ügynökhöz működik. De **nem** skálázható egy olyan
szervezetben, ahol több tucat ügynök és csapat dolgozik.

Ez a lecke bemutatja a **Microsoft Toolboxot**: amely a Foundry eszközeinek válogatott készletét teszi lehetővé
eszközökből **egyszeri**, központi **kezelésére**, és bármely ügynök számára történő elérhetővé tételére egy **egyetlen,
szabályozott végponton keresztül**. A [Toolbox szolgáltatás általánosan elérhető](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
az egyes eszközök és kliensintegrációk kiadási állapota ettől eltérhet.

## Tanulási célok

A lecke végére képes leszel:

- Elmagyarázni, milyen eszközburjánzási problémát old meg a Toolbox.
- Bemutatni, hogyan hozhatók létre, fedezhetők fel, használhatók és szabályozhatók a toolbox-eszközök.
- **Létrehozni** egy toolbox-verziót a Foundry SDK-val.
- **Használni** egy toolboxot helyi Microsoft Agent Framework-ügynökből egyetlen MCP-végponton keresztül.
- Alkalmazni **a verziókezelést** az eszközök módosításainak ügynökkód-módosítás vagy újratelepítés nélküli bevezetéséhez.
- Alkalmazni **a szabályozást**: RBAC, hitelesítő adatok befecskendezése és védelmi korlátok (RAI) szabályzatai.

---

## Előfeltételek

1. Elvégezte [a 4. leckét](../lesson-4-agentdeployment/README.md) és lehetőleg
   [az 5. leckét](../lesson-5-hosted-agents-production/README.md).
2. Egy **Microsoft Foundry** projekt, amelyben jogosultságod van toolbox-erőforrások létrehozására és kezelésére.
3. **Azure CLI** hitelesítve: `az login`. A példa jogkivonatokat kér a
   `https://ai.azure.com/.default` fejlesztői identitásoddal.
4. **Python 3.12+** a tananyag függőségeivel telepítve (`python -m pip install -r requirements.txt`
   a tároló gyökeréből).
5. Egy modelltelepítés (például `gpt-5.1`). A gyökérkönyvtárban `.env`állítsd be a `FOUNDRY_PROJECT_ENDPOINT`
   értékét a projekt végpontjára, a `FOUNDRY_MODEL` értékét pedig a **telepítés nevére**.

---

## 1. A probléma: az eszközök burjánzása

Egyetlen ügynök is számos eszköztől függhet — REST API-któl, MCP-kiszolgálóktól, összekötőktől és folyamatoktól —, amelyek mindegyike
saját hitelesítési modellel és felelős csapattal rendelkezik. Ahogy a szervezet egészére kiterjeszted a használatot:

- A csapatok **újra megvalósítják ugyanazokat az eszközöket** egymástól függetlenül.
- **A hitelesítő adatok megkettőződnek** az ügynökök és adattárak között.
- **A szabályozás következetlenné válik** — minden ügynök önállóan érvényesíti (vagy figyelmen kívül hagyja) a szabályzatot.
- Kevés **áttekintés van** arról, milyen eszközök léteznek, és ki használja őket.

A fejlesztők elakadnak — nem azért, mert a modellek nem eléggé képesek, hanem mert **az eszközintegráció válik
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

A vállalatok már rendelkeznek az infrastruktúrával — átjárókkal, hitelesítőadat-tárolókkal, szabályzatokkal és megfigyelhetőséggel.
Ami hiányzott, az egy olyan fejlesztői élmény, amely mindezt valami **újrafelhasználható,
felfedezhető és alapértelmezés szerint szabályozott megoldásba csomagolja**. Ez a Toolbox.

---

## 2. Mi az a Toolbox?

A **Toolbox** egy **felügyelt Foundry-erőforrás**. Egyszer meghatározod az eszközök válogatott készletét, majd
központilag kezeled őket a Foundryban, és egyetlen **MCP-kompatibilis végponton keresztül teszed elérhetővé** amelyet bármelyik
ügynök használhat. Futásidőben a platform kezeli **a hitelesítő adatok befecskendezését, a jogkivonatok frissítését és
a vállalati szabályzatok érvényesítését**.

Mivel a toolbox felügyelt erőforrás, hozzáadhatsz, eltávolíthatsz vagy újrakonfigurálhatsz eszközöket **anélkül, hogy
módosítanád az ügynök kódját** — az ügynök mindig ugyanahhoz a végponthoz csatlakozik.

A [Toolbox áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
az eszközökkel való munka négy módját ismerteti:

| Terület | Lehetővé tett művelet |
|--------|-----------------|
| **Létrehozás** | Eszközök kiválasztása, kapcsolataik konfigurálása és verzió közzététele. |
| **Felfedezés** | Eszközkeresés használata a releváns eszközök megtalálására anélkül, hogy minden modellkérésben fel kellene sorolni az összes definíciót. |
| **Használat** | Ügynök csatlakoztatása egyetlen MCP-kompatibilis végponthoz az eszközök felfedezéséhez és meghívásához. |
| **Szabályozás** | Hozzáférés, szabályzatok és verziók előléptetésének központi kezelése. |

A használati felület **nyitott**: bármely MCP-kompatibilis futtatókörnyezet vagy kliens használhat toolboxot — például a
Microsoft Agent Framework, a LangGraph, a GitHub Copilot, a Claude Code, a Microsoft Copilot Studio vagy
egyéni kód.

A toolboxok különböző típusú ügynökök között megoszthatók, nem kizárólag hosztolt ügynökök számára készülnek.
A Microsoft Copilot harnessét használó promptügynök **(előzetes verziójú)** toolboxot hívhat, de a saját
példányidentitásának rendelkeznie kell a projekt **Foundry User** szerepkörével, a felhasználói szerepkörödtől külön.
Ezt a szerepkört csak az ügynök létrehozása után rendeld hozzá; lásd a
[harness-azonosság előfeltételeit](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### A toolboxba felvehető eszköztípusok

Webes keresés · MCP · Azure AI Search · Code Interpreter · fájlkeresés · OpenAPI · **ügynökök közötti kommunikáció
(A2A)** · Fabric IQ · eszközkeresés · Work IQ · böngészőautomatizálás · készséghivatkozások (előzetes verzió), valamint egy
**védelmi korlát (RAI) szabályzat** a toolbox szintjén alkalmazva.

> **Tipp:** Használj egyedi neveket és egyértelmű leírásokat, hogy a modell meg tudja különböztetni a hasonló eszközöket.
> A támogatott eszközökről, régiókról, modellekről és kliensekről a [toolbox útmutatójában](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> tájékozódhatsz.

---

## 3. Toolbox létrehozása

A tananyag `azure-ai-projects` csomagjával használd a `project.toolboxes.create_version` modult és egy
toolbox-specifikus eszközosztályt. Az alábbi példa olyan verziót tesz közzé, amely tartalmazza a csak olvasásra használható
Microsoft Learn dokumentációkeresést. **A futtatás ír a Foundry-projektedbe**. Ha már
van toolboxod, hagyd ki ezt a lépést, és használd annak fogyasztói végpontját.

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

A nyilvános Learn MCP-kiszolgálóhoz nem kell további hitelesítő adat. Védett kiszolgáló esetén
konfigurálj egy Foundry- **kapcsolatot** és hivatkozz rá a `project_connection_id`; ne helyezz API-
kulcsot az ügynöködbe. A toolboxokat a REST API-val `azd`vagy a Foundry Toolkittel is kezelheted.

---

## 4. Toolbox használata az ügynöködből

A toolbox egy **MCP-végpontot**. tesz elérhetővé. Kétféle megközelítés van:

| Szerepkör | Végpont | Mikor használd |
|------|----------|-------------|
| **Toolbox-fogyasztó** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Ügynökök csatlakoztatása. Mindig az **alapértelmezett verziót**. |
| **Toolbox-fejlesztő** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Egy adott verzió tesztelése előléptetés előtt. |

> **Csatlakoztasd az ügynököket a *fogyasztói* végponthoz.** Mivel mindig az alapértelmezett verziót szolgálja ki,
> előléptetheted az új verziókat **az ügynökkód módosítása vagy újratelepítés nélkül**.

### A helyi ügynök csatlakoztatása

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) a `FoundryToolbox`használatával történik, amelyet az
előzetes kiadású `agent-framework-foundry-hosting` csomag biztosít. A modell szolgáltatása által meghívott hosztolt MCP-eszközzel ellentétben
ez az adapter az ügynök folyamatában fut. Hitelesíti **mind** az eszközök felfedezését, mind az eszközhívásokat,
és az eszközönkénti toolbox-jóváhagyási beállításokat Agent Framework-jóváhagyási kérésekre képezi le.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Állítsd be ezeket a változókat a gyökérkönyvtárban lévő `.env`fájlban. Használd a saját toolboxod megbízható HTTPS-végpontját:
az adapter Foundry bearer tokent küld erre az URL-re.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Először ellenőrizd.** Egy hitelesített MCP-klienssel használd a **verzióspecifikus** végpontot, és
> `tools/list` ellenőrizd az eszközneveket. A felsorolás a felderítést igazolja, nem a további hozzáférést: tesztelj egy
> csak olvasásra használható eszközhívást a verzió előléptetése előtt.

### A használati példa futtatása

A tároló gyökérkönyvtárából:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Nyisd meg a helyi DevUI URL-t, amely a **8096**. porthoz jelenik meg. Ha a rendszer kéri, használd a
terminálban kiírt DevUI-jogkivonatot; ez csak erre a helyi munkamenetre érvényes. A fenti példához kérdezd meg: „Keresse meg a Microsoft
Learn webhelyén a Foundry-toolbox előfeltételeit.” A keresés jóváhagyása előtt ellenőrizd az eszköz nevét és argumentumait. Ha a felfedezés vagy a hívás eredménye
vagy `401` hiba, ellenőrizd, melyik identitás `403`fér hozzá a toolboxhoz, és külön azt is, melyik kapcsolat fér hozzá a mögöttes szolgáltatáshoz.
A mintakód összekötésének ellenőrzése

Azure nélkül **Futtasd a**, parancsot `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Ez egy helyi MCP-kiszolgálót és egy szintetikus jogkivonatot használ, nem Foundry-projektet.

---

## 5. Verziókezelés: az eszközök módosításainak biztonságos bevezetése

A Toolbox verziókezelése lehetővé teszi, hogy pontosan szabályozd, mikor lépnek életbe a módosítások:

1. **Hozz létre** egy új toolbox-verziót a frissített eszközkészlettel.
2. **Teszteld** az adott verzióhoz tartozó (fejlesztői) végponton.
3. **Léptesd elő** a `default_version` verziót, amikor készen állsz.

Minden, a **fogyasztói** végpontra irányított ügynök automatikusan megkapja az előléptetett verziót — **nincs szükség
kódmódosításra vagy újratelepítésre**. (Az elsőként létrehozott verzió automatikusan az alapértelmezett verzióvá válik.)

Ez az eszközszabályozás megfelelője a kék-/zöld telepítésnek: elszigetelten ellenőrzöl egy módosítást,
majd egyszerre minden fogyasztónál átváltod az alapértelmezett verziót.

---

## 6. Szabályozás: hogyan javítja a Toolbox a felügyeletet

A Toolbox **alapértelmezés szerint szabályozott**. A fontosabb szabályozási lehetőségek:

- **RBAC.** Rendeld hozzá a **Foundry User** szerepkört a toolbox projektjében ahhoz a **fejlesztőhöz,** aki
  verziókat kezel, illetve OAuth-folyamatok esetén minden olyan **végfelhasználóhoz,** akinek az identitását közvetítik.
  A promptügynököknek ezt a szerepkört a saját példányidentitásukhoz is hozzá kell rendelni. Hosztolt ügynökök esetén
  ellenőrizd a hívó identitását és a kapcsolat hitelesítési követelményeit; ne feltételezd, hogy
  a fejlesztői jogosultságok a futtatókörnyezetre is érvényesek.
- **Központi hitelesítőadat-kezelés.** Az eszközök hitelesítő adatai a Foundry **kapcsolataiban**, vannak tárolva, nem az ügynök kódjában
  vagy `.env` fájljaiban. A platform futásidőben befecskendezi őket, és frissíti a jogkivonatokat.
- **Védelmi korlátok (RAI-szabályzat).** Rendelj egy névvel ellátott, felelős mesterségesintelligencia-használatra vonatkozó szabályzatot egy toolbox-verzióhoz a
  `policies.rai_config.rai_policy_name`segítségével. A szabályzat **a toolbox szintjén**, érvényes, függetlenül bármely
  modellszintű tartalomszűrőtől; az eszközök bemenetét és kimenetét is ellenőrzi.
- **Az MCP-jóváhagyás.** `tools/list` jelzi az eszközönkénti szabályzatot. A toolbox-végpont **nem**
  tiltja le `tools/call` az `require_approval="always"`esetében a hívást: a **ügynök futtatókörnyezetének** meg kell állnia, és meg kell várnia
  a felhasználó döntését minden hívás előtt. Ne írd felül az adapter metaadat-alapú szabályzatát egy általános „soha ne kérjen jóváhagyást” beállítással. Lásd:
  Az eszközjóváhagyás érvényesítése [További információ az eszközjóváhagyás érvényesítéséről](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Privát hálózatkezelés.** A Toolbox támogatja azokat a virtuális hálózati konfigurációkat, amelyek lehetővé teszik a vállalatoknak, hogy
  a hálózaton belül tartsák a forgalmat.
- **Átláthatóság.** Mivel az eszközök központi katalógusban szerepelnek, végre áttekintést kapsz arról, hogy mi
  létezik, és ki használja.

---

## Gyakorlati feladatok

1. **A 4. lecke átalakítása.** A 4. lecke ügynöke rögzítve tartalmazza a Microsoft Learn MCP-eszközt. Vázold fel, hogyan
   helyeznéd át ezt az eszközt egy `agent-tools` toolboxba, és irányítanád át `main.py` a
   toolbox fogyasztói végpontjára. Mi változik a `main.py`fájlban? Mi kerül ki onnan?
2. **Verziófrissítés megtervezése.** Egy éles toolboxhoz hozzá kell adnod egy webes keresőeszközt, amelyet öt
   ügynök használ. Írd le a létrehozás → tesztelés → előléptetés folyamatát, és magyarázd el, miért nem
   kell az öt ügynök egyikét sem újratelepíteni.
3. **A hitelesítési identitások kiválasztása.** Egy hosztolt ügynök OAuth-alapú MCP-eszközt hív meg egy
   toolboxon keresztül. Sorold fel, mely identitásoknak kell rendelkezniük a **Foundry User** szerepkörrel, és miért.
4. **A védelmi korlát elhelyezése.** Magyarázd el a modellszintű tartalomszűrő és a
   toolbox-védelmi korlát közötti különbséget, és mondj egy esetet, amikor kifejezetten a toolbox-védelmi korlátra van szükség.

---

## Kapcsolódó: készségek

A toolbox **eszközöket** (oszt meg — vagyis olyan dolgokat, amelyeket egy ügynök meghívhat). Egy **készség** ezzel szemben **utasításokat** (oszt meg: olyan verziózott tudáscsomagot, amelyet az ügynök követ). [A 14. lecke](../lesson-14-memory-and-skills/README.md) (előzetes verzióban) összehasonlítja a kettőt, és bemutatja egy készség létrehozását és verziókezelését.

---

## Források

- [Toolbox létrehozása, tesztelése és üzembe helyezése a Foundryban](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Eszközkatalógus — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry-szolgáltató (eszközök)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [A védelmi korlátok áttekintése](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Ismerkedés a Foundryval a VS Code-ban (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot harness használata promptügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot harness bejelentése és a hosztolt ügynökök rugalmassága](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot harness által működtetett ügynökök a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklaratív és egyéni motoros ügynökök összehasonlítása a Microsoft 365 Copilothoz](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrációja a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Előző:** [5. lecke — Éles környezetben üzemeltetett ügynökök](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Következő:** [7. lecke — Többügynökös és A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->