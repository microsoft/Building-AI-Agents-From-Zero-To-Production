# 7. lecke: Többügynökös vezénylés és ügynökök közötti kommunikáció (A2A)

Készítette: [6. lecke](../lesson-6-toolbox/README.md) irányított eszközöket és üzemeltetett ügynököket építhetsz.
A valódi rendszerekben azonban ritkán dolgozik **egyetlen** ügynök. A rendszer bővítésekor **több** ügynököt kapcsolsz össze – egyesek a tieid, mások más csapatoké, megint mások pedig teljesen más szervezetekben futnak.
Ez a lecke arról szól,
hogyan működnek együtt az ügynökök **egymással**.

A többügynökös tervezés egyik formájával már találkoztál a
[2. lecke `agent-orchestration.py`](../lesson-2-agent-development/README.md)anyagában: az **átadási**
mintával, amelyben egy triázsügynök a megfelelő szakértőhöz irányít **egyetlen folyamaton belül**. Ez a lecke
egy szinttel feljebb lép: az **ügynökök közötti kommunikációhoz (A2A)**, nyílt protokolljához, amelyet egymástól függetlenül futó
**hálózati szolgáltatásokként** működő ügynökök használnak, és folyamatok, csapatok, illetve szervezetek határain át hívják egymást.

## Tanulási célok

A lecke végére képes leszel a következőkre:

- Elmagyarázni a különbséget a **folyamaton belüli vezénylés** (átadási/munkafolyamatai) és az
  **ügynökök közötti (A2A)** kommunikáció között, és kiválasztani a megfelelőt.
- Bemutatni az A2A építőelemeit: **ügynökkártya**, **képességek**, **feladatok**, és **felderítés**.
- **Közzétenni** egy Microsoft Agent Framework-ügynököt A2A-szolgáltatásként az alábbi használatával: `A2AExecutor`.
- **Használni** egy távoli ügynököt hálózati partnerként az alábbi használatával: `A2AAgent`.
- Alkalmazni az A2A-ra a vállalati szempontokat: **biztonság, identitás, irányítás, megfigyelhetőség és költség**.

---

## Előfeltételek

1. Elvégezted a [2. leckét](../lesson-2-agent-development/README.md) (az ügynökfejlesztésről és -vezénylésről).
2. A **kiszolgálóhoz**, szükséged van egy **Microsoft Foundry** projektre, amelyben van egy `gpt-5-codex` üzembe helyezés, valamint egy
   **Azure CLI** amelybe be vagy jelentkezve `az login`. A helyi kliensnek nincs szüksége Azure-hitelesítő adatokra.
3. **Python 3.12-re+** a kurzus függőségeivel telepítve (`python -m pip install -r requirements.txt`
   a tároló gyökérkönyvtárából). Az `agent-framework-a2a` **adapter** előzetes kiadású; a példa a
   1.x verziójú A2A Python SDK `http-server` extra csomagjával és az Uvicornnal szolgálja ki a HTTP-kéréseket.
4. Állítsd be a `FOUNDRY_PROJECT_ENDPOINT` gyökérkönyvtárban `.env`értékét. Ha a kódtelepítésed egyéni
   névvel rendelkezik, állítsd be a `FOUNDRY_CODING_MODEL` változót erre a névre; az alapértelmezett érték a `gpt-5-codex`.

---

## 1. Az ügynökök együttműködésének két módja

Nincs egyetlen „többügynökös” minta. Válaszd azt, amelyik megfelel a **határaidnak**:

| Minta | Hol futnak az ügynökök | Hogyan kapcsolódnak | Mikor használd |
|---------|------------------|------------------|----------|
| **Átadás / Munkafolyamat** (2. lecke) | Egy folyamat, egy kódbázis | Memóriabeli gráf (`HandoffBuilder`, `WorkflowBuilder`) | Minden ügynök a tiéd, és együtt helyezed üzembe őket. |
| **Ügynökök közötti kommunikáció (A2A)** (ez a lecke) | Külön szolgáltatások, külön életciklusok | Nyílt **A2A-protokoll** HTTP-n keresztül, az **ügynökkártyákon** | keresztül történő felderítéssel/Az ügynökök különböző csapatokhoz tartoznak vagy szervezetek közöttiek, önállóan skálázódnak, illetve különböző keretrendszerekben készültek. |

Az átadás az **alkalmazáson belüli útválasztásról**. szól, az A2A pedig az ügynökök **független szolgáltatásokként
történő összeállításáról** – az ügynökök esetében ez annak felel meg, amikor a függvényhívásokról mikroszolgáltatásokra térünk át.

Az itt felépített egyéni többügynökös vezénylés és hálózati A2A-partnerek illeszkednek a Foundry
**üzemeltetett ügynök** útvonalához; a Microsoft 365 Copilot **egyéni motorral rendelkező ügynökei** szintén támogatják az
ügynökök közötti forgatókönyveket.
A Microsoft Copilot-környezet **(előzetes verziója)** a Foundryban beépített alügynökökre bízhat feladatokat, de
ez nem ugyanaz a határ, mint az önállóan üzembe helyezett, hálózati A2A-partnereké.
A Foundry [felügyelt A2A-eszköze](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
külön lehetőséget biztosít távoli ügynökök **hívására** : `a2a` az 1.0 protokollhoz általánosan elérhető; a
`a2a_preview` 0.3 protokollhoz előzetes verzióban érhető el. Ebben a példában te futtatod a **kiszolgálót és a klienst**;
egyiket sem helyezi üzembe a példa.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Összekapcsolódnak.** Az általad épített, `HandoffBuilder` használó vezénylőben **távoli A2A-ügynökök**
> is részt vehetnek: a folyamaton belüli útválasztás olyan szolgáltatásokhoz vezet, amelyek bárhol futhatnak.

---

## 2. Az A2A építőelemei

Az A2A **nyílt protokoll** (nem Microsoft-specifikus), ezért egy A2A-ügynököt a Microsoft
Agent Framework, a LangGraph, egyéni kód vagy egy másik vállalat technológiai környezete is használhat. Négy fogalom fontos:

- **Ügynökkártya** – egy kis JSON-dokumentum, amelyet a rendszer a következő címen tesz közzé:
  `/.well-known/agent-card.json`, és amely ismerteti az ügynök **nevét, leírását, URL-jét, verzióját,
  képességeit és funkcióit**. A kliens így **deríti fel,** hogy mire képes egy távoli ügynök.
- **Képességek** – az ügynök által elvégezhető feladatok deklarált listája (`id`, `name`, `description`, `tags`,
  `examples`). Az ügyfelek (és a modellek) ezek alapján döntik el, hogy meghívják-e az ügynököt.
- **Feladatok** – a szolgáltatás közvetlenül is visszaadhat egy üzenetet, vagy nyomon követhet egy kérést **feladatként** (elküldve →
  folyamatban → befejezve/sikertelen). Ez a kiszolgáló memóriában követi nyomon a feladatokat, és közzéteszi az ügynök
  folyamatosan érkező szövegét **artefaktumként**: , amelyet a kliens a befejezett feladatból olvas ki.
- **Felderítés** – ha a kliens csak egy URL-t kap, lekéri az ügynökkártyát, és megtudja, hogyan hívhatja meg az ügynököt.

---

## 3. Ügynök közzététele A2A-szolgáltatásként – `a2a_server.py`

A **létrehozási/és kiszolgálási** oldal a kódolási asszisztenst az alábbiakkal burkolja be: `A2AExecutor`. A
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` két dolgot végez. Először az ügynökkártyája
deklarálja `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`a képességeket: így a kliens
megtudja, hová küldjön üzenetet, és hogyan kódolja azt. Másodszor a kiszolgáló két útvonalat csatol:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Figyeld meg, hogy az ügynök kódja **változatlan** — `A2AExecutor` a meglévő ügynöködet a protokollhoz igazítja.
A példában szereplő `FoundryTextExecutor` megőriz egy részletet a Responses streamből: a végső
szöveges pillanatkép **felváltja** a folyamatosan érkező részleteket, így a válasz nem kerül hozzá még egyszer.
Az ügynökkártya teszi lehetővé, hogy az ügynök **felderíthető** legyen bármely A2A-kliens számára.

---

## 4. Távoli ügynök használata – `a2a_client.py`

A **használati** oldal URL alapján kapcsolódik egy távoli ügynökhöz, **az URL**, lekéri az ügynökkártyáját, majd ugyanúgy hívja meg, mint egy helyi ügynököt. Lásd:
Itt [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

található `url` a megbízható kiszolgáló alap-URL-je. Ha csak a `url` értéket adod át a `A2AAgent` rendszer egy minimális kártyát hozna létre
a közzétett kártya lekérése helyett.

Ez az A2A lényege: a hívó oldaláról nézve egy távoli ügynök ugyanúgy viselkedik, mint bármely másik
`agent_framework` ügynök, így beillesztheted egy munkafolyamatba, vagy átadhatod neki a feladatot – annak ellenére, hogy
másik folyamatban, másik gépen fut, és egy másik csapat tulajdonában van.

### Futtatás elejétől a végéig

Futtasd ezeket a parancsokat a **tároló gyökérkönyvtárából,**, mindkét terminálban a kurzus környezetét használva.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

A kódolási asszisztens válasza az A2A-protokollon keresztül érkezik majd. Nyisd meg a
`http://localhost:9000/.well-known/agent-card.json` címet egy böngészőben a közzétett ügynökkártya megtekintéséhez.
Ha a 9000-es port foglalt, módosítsd a `A2A_PORT` és a `A2A_SERVER_URL` értékét itt: `.env`. A `A2A_HOST`
címet tartsd loopbacken: a bemutató **nem használ hitelesítést**. . Állítsd le a kiszolgálót a Ctrl+C billentyűkombinációval.

**Azure nélkül:** futtasd a `python -m unittest discover -s tests -p test_toolbox_a2a.py`parancsot. Az A2A
teszt elindít egy kiszolgálót egy szabad loopback porton, felderíti az ügynökkártyát, és valódi
JSON-RPC-kérést küld a következőn keresztül: `A2AAgent`. A modellalapú ügynök helyett egy determinisztikus ügynök szerepel.

---

## 5. Vállalati szempontok

Az ügynökök hálózati szolgáltatásokká alakítása ugyanazokat a szempontokat veti fel, mint bármely elosztott rendszer –
néhány mesterségesintelligencia-specifikus kiegészítéssel:

- **Identitás és hitelesítés.** Az ügynökkártya `security_schemes` és `security_requirements`
  **mezői leírják,**, de nem kényszerítik ki a hitelesítést. Üzembe helyezés előtt kényszerítsd ki a hitelesítést, és
  engedélyezd minden hívó feladat- és kontextusazonosítóit. Az ügyfelek hitelesítő adatokat csatolhatnak egy
  `auth_interceptor`segítségével; hálózati partnerek esetén HTTPS-t és megbízható ügynök-URL-eket használj.
- **Irányítás.** Kombináld az A2A-t a [6. lecke Toolboxával](../lesson-6-toolbox/README.md): egy távoli
  ügynök közzétehető **A2A-eszközként** egy irányított eszköztárban, így az RBAC, a hitelesítő adatok injektálása,
  és a védelmi szabályzatok központilag alkalmazhatók.
- **Megfigyelhetőség.** A kérés immár folyamatok közötti határokon halad át, ezért továbbítsd a nyomkövetési adatokat a hívás során.
  Engedélyezd a [Foundry megfigyelhetőséget / és az OpenTelemetryt](../lesson-3-agent-evals/README.md) a **vezénylőn** és minden egyes távoli ügynökön
  , hogy egyetlen, elejétől végéig tartó nyomkövetést kapj.
- **Verziókezelés.** Az ügynökkártyának van egy `version`mezője. Kezeld API-ként: a bővítő módosítások biztonságosak;
  egy képesség szerződésének megtörése viszont új verziót és átállási időszakot igényel a felhasználók számára.
- **Megbízhatóság.** A távoli ügynökök egymástól függetlenül hibásodnak meg. Állíts be időkorlátokat, (`A2AAgent(timeout=...)`) és
  kezeld a részleges hibákat. `InMemoryTaskStore` újraindításkor elveszíti a feladatokat; az éles replikáknak
  közös, tartós tárolóra van szükségük tulajdonosi ellenőrzésekkel.
- **Költség.** Egy távoli ügynök nulla, egy vagy több modellhívást is kezdeményezhet. A szétosztás megsokszorozhatja a tokenek
  költségét; inkább irányítsd a kérést egy **megfelelő** ügynökhöz, ne küldd szét soknak.

Ha egy ügynöknek azonnali partnerhívás helyett később, ütemezés vagy esemény alapján kell futnia, lásd a
[10. lecke: rutinok](../lesson-10-routines/README.md) (előzetes verzióját).

---

## Gyakorlati feladatok

1. **Adj hozzá egy második szolgáltatást.** Másold le a `a2a_server.py` fájlt, hogy közzétehesd az **employee-search** ügynököt a
   9001-es porton, saját ügynökkártyával és képességekkel. Futtasd mindkét szolgáltatást, és írj klienst, amely mindkettőt meghívja.
2. **Távoli partnerek vezénylése.** Készíts egy kis `HandoffBuilder` (vagy egyszerű útválasztót,) amelynek résztvevői
   közé tartozik két `A2AAgent`példány is, amelyek a két szolgáltatásodra mutatnak. Irányíts egy lekérdezést a megfelelő ügynökhöz.
3. **Biztosítsd.** Adj hozzá egy `auth_interceptor` elemet a klienshez, és követelj meg bearer tokent a kiszolgálón.
   Mi romlik el, ha hiányzik a token? Hol tárolnád a tokent éles környezetben?
4. **Átadás vagy A2A.** Írj két rövid bekezdést arról, hogy mikor használnád továbbra is a 2. lecke folyamaton belüli
   átadását, és mikor indokolt az A2A többletbonyolultsága. Mindkettőre adj konkrét példát.

---

## Források

- [Saját üzemeltetésű A2A-ügynökök – Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Munkafolyamat-képességek és többügynökös vezénylés – Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A-protokoll specifikációja](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Kapcsolódás Foundry Agent Service-beli A2A-végponthoz](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot-környezet használata promptügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot-környezet bejelentése és az üzemeltetett ügynökök rugalmassága](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot-környezettel működő ügynökök a Copilot Studio-ban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [A Microsoft 365 Copilot deklaratív és egyéni motorral rendelkező ügynökeinek összehasonlítása](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrációja a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kapcsolódás távoli A2A-ügynökökhöz a Microsoft Agent Frameworkkel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Előző:** [6. lecke – Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->