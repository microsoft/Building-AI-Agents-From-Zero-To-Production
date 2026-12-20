# 7. lecke: Többügynökös vezénylés és ügynökök közötti (A2A)

Szerző: [6. lecke](../lesson-6-toolbox/README.md) segítségével szabályozott eszközöket és hosztolt ügynököket építhetsz.
A valódi rendszerekben azonban ritkán használnak **egyetlen** ügynököt. A rendszer növekedésével **több** ügynököt kapcsolsz össze — amelyek közül néhány a
tiéd, néhány más csapatoké, néhány pedig teljesen más szervezetekben fut. Ez a lecke arról szól,
hogyan működnek együtt az ügynökök **együtt**.

A többügynökös tervezés egyik formáját már megismerted a
[2. lecke `agent-orchestration.py`](../lesson-2-agent-development/README.md): az **átadási**
mintát, amelyben egy triázsügynök szakértőkhöz irányítja a kéréseket **egyetlen folyamaton belül**. Ez a lecke
egy szinttel feljebb lép — az **ügynökök közötti (A2A)**, protokollhoz, amely a függetlenül futó
**hálózati szolgáltatások** formájában működő ügynökök nyílt protokollja, és folyamat-, csapat- és szervezeti határokon át teszi lehetővé az egymás közötti hívásokat.

## Tanulási célok

A lecke végére képes leszel:

- Elmagyarázni a különbséget a **folyamaton belüli vezénylés,** (átadási/munkafolyamatok) és az
  **ügynökök közötti (A2A)** kommunikáció között, és kiválasztani a megfelelőt.
- Ismertetni az A2A építőelemeit: **Agent Card**, **készségek**, **feladatok**, és a **felderítés**.
- **Elérhetővé** tenni egy Microsoft Agent Framework-ügynököt A2A-szolgáltatásként a `A2AExecutor`.
- **Felhasználni** egy távoli ügynököt hálózati partnerként a `A2AAgent`.
- Alkalmazni az A2A-ra a vállalati szempontokat: **biztonság, identitás, szabályozás, megfigyelhetőség és költség**.

---

## Előfeltételek

1. Elvégezte a [2. leckét](../lesson-2-agent-development/README.md) (ügynökfejlesztés és vezénylés).
2. A **kiszolgálóhoz**, egy **Microsoft Foundry** projekt, amely rendelkezik egy `gpt-5-codex` üzembe helyezéssel, valamint
   **Azure CLI** segítségével hitelesítve `az login`. A helyi kliensnek nincs szüksége Azure-hitelesítő adatokra.
3. **Python 3.12+** a kurzus függőségeivel telepítve (`python -m pip install -r requirements.txt`
   a repository gyökeréből). Az `agent-framework-a2a` **adapter** előzetes kiadású; a minta az
   1.x A2A Python SDK-t használja a hozzá tartozó `http-server` bővítménnyel és az Uvicornnal a HTTP-kiszolgáláshoz.
4. Állítsd be a `FOUNDRY_PROJECT_ENDPOINT` értéket a gyökérben `.env`. Ha a kódoló üzembe helyezésének egyéni
   neve van, állítsd be a `FOUNDRY_CODING_MODEL` értékét erre a névre; az alapértelmezett `gpt-5-codex`.

---

## 1. Az ügynökök együttműködésének két módja

Nincs egyetlen „többügynökös” minta. Válaszd azt, amely megfelel a **határnak**:

| Minta | Hol futnak az ügynökök | Hogyan kapcsolódnak össze | Mikor használd |
|---------|------------------|------------------|----------|
| **Átadás / Munkafolyamat** (2. lecke) | Egy folyamat, egy kódbázis | Memóriabeli gráf (`HandoffBuilder`, `WorkflowBuilder`) | Minden ügynök a tiéd, és együtt telepíted őket. |
| **Ügynökök közötti (A2A)** (ez a lecke) | Különálló szolgáltatások, külön életciklusok | Nyílt **A2A-protokoll** HTTP-n keresztül, az **Agent Cardok** | Az ügynökök különböző csapatokhoz tartoznak/vagy szervezetekhez, egymástól függetlenül skálázódnak, vagy különböző keretrendszerekben készültek. |

Az átadás a **alkalmazáson belüli útválasztásról**. Az A2A arról szól, hogy **az ügynököket
független szolgáltatásként** kapcsoljuk össze — az ügynökök esetében ez annak felel meg, mint amikor a függvényhívásokról mikroszolgáltatásokra váltunk.

Az itt létrehozott egyéni többügynökös vezénylés és hálózati A2A-partnerek illeszkednek a
**hosztolt ügynök** Foundry-beli útvonalához; a Microsoft 365 Copilot **egyéni motorú ügynökei** szintén támogatják az
ügynökök közötti forgatókönyveket.
A Microsoft Copilot harness **(előzetes verziója)** a Foundryban beépített alügynököknek delegálhat, de
ez nem ugyanazt a határt jelenti, mint a függetlenül üzembe helyezett, hálózati A2A-partnerek.
A Foundry [felügyelt A2A-eszköze](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
külön módot kínál távoli ügynökök **hívására** : `a2a` az 1.0 protokollhoz általánosan elérhető;
`a2a_preview` a 0.3 protokollhoz továbbra is előzetes verzió. Itt te futtatod a **kiszolgálót és a klienst**;
a mintában egyiket sem helyezzük üzembe.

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

> **Összekapcsolás.** Az általad létrehozott vezénylő, amely a `HandoffBuilder` segítségével készül, **távoli A2A-ügynököket**
> is résztvevőként kezelhet — a folyamaton belüli útválasztás olyan szolgáltatásokhoz, amelyek bárhol futhatnak.

---

## 2. Az A2A építőelemei

Az A2A **nyílt protokoll,** (nem Microsoft-specifikus), ezért egy A2A-ügynököt felhasználhat a Microsoft
Agent Framework, a LangGraph, egyéni kód vagy egy másik vállalat technológiai készlete. Négy fogalom fontos:

- **Agent Card** — egy kis JSON-dokumentum, amelyet itt tesznek közzé:
  `/.well-known/agent-card.json`, és amely ismerteti az ügynök **nevét, leírását, URL-címét, verzióját,
  készségeit és képességeit**. Ezzel **deríti fel a kliens,** mire képes egy távoli ügynök.
- **Készségek** — az ügynök által elvégezhető feladatok deklarált listája (`id`, `name`, `description`, `tags`,
  `examples`). A kliensek (és a modellek) ezek alapján döntik el, hogy meghívják-e az ügynököt.
- **Feladatok** — a szolgáltatás közvetlenül is visszaadhat egy üzenetet, vagy nyomon követheti a kérést mint **feladatot** (beküldve →
  folyamatban → befejezve/sikertelen). Ez a kiszolgáló memóriában követi nyomon a feladatokat, és közzéteszi az ügynök
  adatfolyamban érkező szövegét **artefaktumként**: — ez az a kimenet, amelyet a kliens a befejezett feladatból olvas ki.
- **Felderítés** — ha a kliens csak egy URL-címet kap, lekéri az Agent Cardot, és megtudja, hogyan hívhatja meg az ügynököt.

---

## 3. Ügynök elérhetővé tétele A2A-szolgáltatásként — `a2a_server.py`

A **Build/serve** oldal a kódolási asszisztenst csomagolja be a `A2AExecutor`segítségével. A
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` két dolgot végez. Először az Agent Cardja
deklarálja `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: a kliens
megtudja, hová küldje az üzenetet, és hogyan kódolja azt. Másodszor a kiszolgáló két útvonalat tesz elérhetővé:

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

Figyeld meg, hogy az ügynökkód **változatlan** — `A2AExecutor` a meglévő ügynöködet illeszti a protokollhoz.
A minta `FoundryTextExecutor` megőriz egy részletet a Responses adatfolyamából: a végső
szöveges pillanatkép **felváltja** az adatfolyamban érkező részleteket, ahelyett, hogy másodszor is hozzáfűzné a választ.
Az Agent Card teszi az ügynököt **felderíthetővé** bármely A2A-kliens számára.

---

## 4. Távoli ügynök használata — `a2a_client.py`

A **Consume** oldal URL-címen keresztül csatlakozik egy távoli ügynökhöz **az Agent Card lekérése után pedig meghívja,**, pontosan úgy, mint egy helyi ügynököt. Lásd:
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

a megbízható kiszolgáló alap-URL-címe szerepel. Ha csak a `url` értéket adod át `url` a `A2AAgent` függvénynek, akkor egy minimális kártyát hozna létre, nem pedig lekérné a
közzétett Agent Cardot.

Ez az A2A lényege: a hívó oldaláról nézve a távoli ügynök úgy viselkedik, mint bármely más
`agent_framework` ügynök, ezért beillesztheted egy munkafolyamatba, vagy átadhatod neki a feladatot — annak ellenére, hogy
másik folyamatban, másik gépen fut, és másik csapat tulajdona.

### Futtatás elejétől a végéig

Futtasd ezeket a parancsokat a **repository gyökeréből**, a kurzus környezetét használva mindkét terminálban.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Látni fogod, ahogy a kódolási asszisztens válasza az A2A-protokollon keresztül érkezik. Nyisd meg a
`http://localhost:9000/.well-known/agent-card.json` böngészőben a közzétett Agent Card megtekintéséhez.
Ha a 9000-es port foglalt, módosítsd mindkét `A2A_PORT` és `A2A_SERVER_URL` értékét a `.env`fájlban. A `A2A_HOST`
értéket tartsd loopbacken: a bemutatóban **nincs hitelesítés**. A kiszolgálót a Ctrl+C billentyűkombinációval állítsd le.

**Azure nélkül:** futtasd a `python -m unittest discover -s tests -p test_toolbox_a2a.py`parancsot. Az A2A
teszt elérhető loopback porton indít kiszolgálót, felderíti az Agent Cardot, és valódi
JSON-RPC-kérést küld a `A2AAgent`protokollon keresztül. Egy determinisztikus ügynök csak a modellalapú ügynököt helyettesíti.

---

## 5. Vállalati szempontok

Az ügynökök hálózati szolgáltatássá alakítása ugyanazokat a szempontokat veti fel, mint bármely elosztott rendszer —
és néhány MI-specifikus kérdést is:

- **Identitás és hitelesítés.** Az Agent Card `security_schemes` és `security_requirements`
  **mezői leírják,**, de nem kényszerítik ki a hitelesítést. Éles környezetbe helyezés előtt érvényesíts hitelesítést, és
  engedélyezd minden hívónak a feladat- és környezetazonosítók használatát. A kliensek hitelesítő adatokat csatolhatnak egy
  `auth_interceptor`segítségével; hálózati partnerekhez használj HTTPS-t és megbízható ügynök-URL-eket.
- **Szabályozás.** Kombináld az A2A-t a [6. lecke Toolboxával](../lesson-6-toolbox/README.md): egy távoli
  ügynök közzétehető **A2A-eszközként** egy szabályozott eszköztárban, így az RBAC, a hitelesítő adatok befecskendezése
  és a védelmi szabályzatok központilag érvényesülnek.
- **Megfigyelhetőség.** A kérés most folyamatok közötti határokat lép át, ezért add tovább a nyomkövetési adatokat a híváson keresztül.
  Engedélyezd a [Foundry megfigyelhetőségét és / OpenTelemetryt](../lesson-3-agent-evals/README.md) a **mind** a
  vezénylőn, mind az egyes távoli ügynökökön, hogy egyetlen végpontok közötti nyomkövetést kapj.
- **Verziókezelés.** Az Agent Card rendelkezik egy `version`értékkel. Kezeld API-ként: a bővítő módosítások biztonságosak;
  egy készség szerződésének megtörése új verziót és átállási időszakot igényel a felhasználók számára.
- **Megbízhatóság.** A távoli ügynökök egymástól függetlenül hibásodnak meg. Állíts be időkorlátokat (`A2AAgent(timeout=...)`) és
  kezeld a részleges hibákat. `InMemoryTaskStore` újraindításkor elveszíti a feladatokat; az éles replikáknak
  megosztott, tartós tárolóra van szükségük tulajdonjog-ellenőrzésekkel.
- **Költség.** Egy távoli ügynök nulla, egy vagy több modellhívást is végezhet. A szétosztás megsokszorozhatja a tokenek
  költségét; inkább irányíts egy **megfelelő** ügynökhöz, mintsem soknak sugározd szét.

Ha olyan ügynökre van szükséged, amely azonnali partnerhívás helyett később, ütemezés vagy esemény hatására fusson, lásd:
[10. lecke: rutinok](../lesson-10-routines/README.md) (előzetes verzió).

---

## Gyakorlati feladatok

1. **Második szolgáltatás hozzáadása.** Másold át a `a2a_server.py` fájlt az **employee-search** ügynök közzétételéhez a 9001-es porton,
   saját Agent Carddal és készségekkel. Futtasd mindkettőt, és hívd meg mindkettőt egy kliensből.
2. **Távoli partnerek vezénylése.** Készíts egy egyszerű `HandoffBuilder` (vagy egyszerű útválasztót,) amelynek résztvevői
   két `A2AAgent`s példányt tartalmaznak, amelyek a két szolgáltatásodra mutatnak. Irányíts egy lekérdezést a megfelelőhöz.
3. **Biztosítás.** Adj egy `auth_interceptor` elemet a klienshez, és követelj bearer tokent a kiszolgálón.
   Mi történik, ha hiányzik a token? Hol tárolnád a tokent éles környezetben?
4. **Átadás vagy A2A.** Írj két rövid bekezdést: mikor tartanád meg a 2. lecke folyamaton belüli
   átadását, és mikor indokolt az A2A többletbonyolultsága? Adj mindkettőre konkrét példát.

---

## Források

- [A2A-ügynökök saját üzemeltetése — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Munkafolyamat-képességek és többügynökös vezénylés — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A-protokoll specifikációja](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Csatlakozás A2A-végponthoz a Foundry Agent Service-ből](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-ügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot harness használata prompt-ügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot harness bejelentése és a hosztolt ügynökök ellenálló képessége](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot harness által működtetett ügynökök a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [A deklaratív és az egyéni motorú ügynökök összehasonlítása a Microsoft 365 Copilothoz](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrációja a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Csatlakozás távoli A2A-ügynökökhöz a Microsoft Agent Framework segítségével](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Előző:** [6. lecke — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->