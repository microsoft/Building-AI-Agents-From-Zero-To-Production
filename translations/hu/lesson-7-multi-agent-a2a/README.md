# 7. lecke: Többügynökös összehangolás és Agent-to-Agent (A2A)

A [6. leckére](../lesson-6-toolbox/README.md) eljutva már tudsz szabályozott eszközöket és hosztolt ügynököket készíteni.
A valódi rendszerek azonban ritkán használnak **egyetlen** ügynököt. A rendszer bővülésével **sok** ügynököt kapcsolsz össze: egyesek
a tieid, mások más csapatokhoz tartoznak, megint mások teljesen más szervezetekben futnak. Ez a lecke arról szól,
hogyan működnek **együtt**.

A többügynökös tervezés egyik formájával már találkoztál a
[2. lecke `agent-orchestration.py`](../lesson-2-agent-development/README.md)részében: ez a **handoff**
minta, amelyben egy osztályozó ügynök specialistákhoz irányítja a kéréseket **egyetlen folyamaton belül**. Ez a lecke
egy szinttel feljebb lép: bemutatja az **Agent-to-Agent (A2A)**, nyílt protokollt, amelyet önálló
**hálózati szolgáltatásként** futó ügynökök használnak, amikor folyamatok, csapatok és szervezetek határait átlépve hívják egymást.

## Tanulási célok

A lecke végére képes leszel:

- Elmagyarázni a különbséget a **folyamaton belüli összehangolás** (handoff/munkafolyamatok) és az
  **Agent-to-Agent (A2A)** kommunikáció között, és kiválasztani a megfelelőt.
- Ismertetni az A2A építőelemeit: **Agent Card**, **képességek**, **feladatok**, és **felderítés**.
- **Közzétenni** egy Microsoft Agent Framework-ügynököt A2A-szolgáltatásként a következővel: `A2AExecutor`.
- **Használni** egy távoli ügynököt hálózati partnerként a következővel: `A2AAgent`.
- Alkalmazni az A2A-ra vonatkozó vállalati szempontokat: **biztonság, identitás, szabályozás, megfigyelhetőség és költség**.

---

## Előfeltételek

1. A [2. lecke](../lesson-2-agent-development/README.md) (ügynökfejlesztés és összehangolás).
2. Egy **Microsoft Foundry** projekt aktuálisan üzembe helyezett modellel (például `gpt-5.1`, valamint
   `gpt-5-codex` a kódpéldához). Kerüld a kivezetett GPT-4o / GPT-4.1 modelleket.
3. **Azure CLI** hitelesítve: `az login`.
4. **Python 3.12+** a kurzus függőségeinek telepítésével (`pip install -r ../requirements.txt`).
   A 7. lecke a következő előzetes verziójú csomagokat is hozzáadja: `agent-framework-a2a`, `a2a-sdk`, valamint `uvicorn` .
5. `FOUNDRY_PROJECT_ENDPOINT` és `FOUNDRY_MODEL` beállítva a következőben: `.env` (lásd a kurzus README fájlját).

---

## 1. Az ügynökök együttműködésének két módja

Nem létezik egyetlen általános „többügynökös” minta. A választás alapja a megfelelő **határ**:

| Minta | Hol futnak az ügynökök | Hogyan kapcsolódnak | Mikor használd |
|---------|------------------|------------------|----------|
| **Handoff / Munkafolyamat** (2. lecke) | Egy folyamat, egy kódbázis | Memóriabeli gráf (`HandoffBuilder`, `WorkflowBuilder`) | Ha minden ügynök a te kezelésedben van, és együtt helyezed őket üzembe. |
| **Agent-to-Agent (A2A)** (ez a lecke) | Külön szolgáltatások, külön életciklusok | Nyílt **A2A-protokoll** HTTP-n keresztül, felderítés **Agent Cardokkal** | Az ügynökök különböző csapatokhoz/szervezetekhez tartoznak, egymástól függetlenül skálázódnak, vagy különböző keretrendszerekben készültek. |

A handoff lényege a **kérések alkalmazáson belüli irányítása**. Az A2A lényege az **ügynökök összekapcsolása
független szolgáltatásokként** – az ügynököknél ez felel meg a függvényhívásokról mikroszolgáltatásokra váltásnak.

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

> **Együtt is használhatók.** A következővel készített összehangoló `HandoffBuilder` résztvevői között **távoli A2A-ügynökök**
> is lehetnek: a folyamaton belüli irányítás olyan szolgáltatásokhoz vezet, amelyek bárhol futhatnak.

---

## 2. Az A2A építőelemei

Az A2A **nyílt protokoll** (nem Microsoft-specifikus), ezért egy A2A-ügynököt a Microsoft
Agent Framework, a LangGraph, egyedi kód vagy más vállalat technológiai rendszere is használhat. Négy fontos fogalom van:

- **Agent Card** – egy kis JSON-dokumentum, amelyet itt tesznek közzé:
  `/.well-known/agent-card.json`, és amely ismerteti az ügynök **nevét, leírását, URL-címét, verzióját,
  készségeit és képességeit**. Az ügyfél így **deríti fel** , mire képes egy távoli ügynök.
- **Készségek** – az ügynök által elvégezhetőként deklarált feladatok (`id`, `name`, `description`, `tags`,
  `examples`). Az ügyfelek (és a modellek) ezek alapján döntik el, hogy meghívják-e.
- **Feladatok** – egy A2A-ügynök meghívása egy **feladat** saját életciklussal (beküldve → folyamatban →
  befejezve/sikertelen). A kiszolgáló egy **feladattárban**; követi a feladatokat; a frissítések streamelése is támogatott.
- **Felderítés** – a csak egy URL-címet ismerő ügyfél lekéri az Agent Cardot, és ebből megtudja, hogyan hívhatja meg az ügynököt.

---

## 3. Ügynök közzététele A2A-szolgáltatásként – `a2a_server.py`

A **létrehozási/kiszolgálási** oldal bármely Microsoft Agent Framework-ügynököt becsomagol a következővel: `A2AExecutor` , majd csatlakoztatja
egy A2A HTTP-alkalmazáshoz. Lásd: [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py). A legfontosabb összekapcsolás:

```python
from agent_framework.a2a import A2AExecutor
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

agent = client.as_agent(name="coding-assistant", instructions="...")

agent_card = AgentCard(
    name="Coding Assistant",
    description="Generates runnable code samples...",
    url="http://localhost:9000/",
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text"],
    default_output_modes=["text"],
    skills=[AgentSkill(id="generate-code", name="Generate code",
                       description="Write a runnable code snippet.", tags=["code"])],
)

request_handler = DefaultRequestHandler(
    agent_executor=A2AExecutor(agent),
    task_store=InMemoryTaskStore(),
)
app = A2AStarletteApplication(agent_card=agent_card, http_handler=request_handler).build()
# served with uvicorn on port 9000
```

Figyeld meg, hogy az ügynök kódja **változatlan** — `A2AExecutor` a meglévő ügynöködet illeszti a protokollhoz.
Az Agent Card teszi **felderíthetővé** az ügynököt bármely A2A-ügyfél számára.

---

## 4. Távoli ügynök használata – `a2a_client.py`

A **használói** oldal egy távoli ügynökhöz csatlakozik **URL-cím alapján**, , lekéri az Agent Cardját, és meghívja
pontosan úgy, mint egy helyi ügynököt. Lásd: [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

Az A2A lényege éppen ez: a hívó oldaláról egy távoli ügynök ugyanúgy viselkedik, mint bármely más
`agent_framework` ügynök, így beillesztheted egy munkafolyamatba vagy átadhatod neki a feladatot, még ha
másik folyamatban, másik gépen is fut, és egy másik csapat kezeli.

### Futtatás az elejétől a végéig

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

Látni fogod, ahogy a kódolási asszisztens válasza az A2A-protokollon keresztül megérkezik. Nyisd meg a
`http://localhost:9000/.well-known/agent-card.json` címet egy böngészőben a közzétett Agent Card megtekintéséhez.

---

## 5. Vállalati szempontok

Az ügynökök hálózati szolgáltatássá alakítása ugyanazokat a kérdéseket veti fel, mint bármely elosztott rendszer,
néhány MI-specifikus szemponttal kiegészülve:

- **Identitás és hitelesítés.** Soha ne tegyél közzé A2A-ügynököt hitelesítés nélkül. Az Agent Card tartalmazza a következőt:
  `security` / `security_schemes`, és a `A2AAgent` elfogad egy `auth_interceptor` paramétert, így a hívók csatolhatnak
  hitelesítő adatokat (OAuth bearer tokeneket, API-kulcsokat). Használj Entra ID-t / felügyelt identitásokat az éles környezetbeli
  szolgáltatások közötti hitelesítéshez; helyezd a szolgáltatást egy átjáró mögé.
- **Szabályozás.** Kombináld az A2A-t a [6. lecke Toolboxával](../lesson-6-toolbox/README.md): egy távoli
  ügynök közzétehető **A2A-eszközként** egy szabályozott eszköztáron belül, így az RBAC, a hitelesítő adatok behelyettesítése
  és a védőkorlát-szabályzatok központilag érvényesülnek.
- **Megfigyelhetőség.** A kérés most folyamatok határait lépi át, ezért vidd tovább a nyomkövetést a híváson keresztül.
  Engedélyezd a [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) használatát **mind** az
  összehangolón, mind az egyes távoli ügynökökön, hogy egyetlen teljes nyomvonalat kapj.
- **Verziókezelés.** Az Agent Card tartalmaz egy `version`mezőt. Kezeld úgy, mint egy API-t: a bővítő változtatások biztonságosak;
  egy készség szerződésének megtörése új verziót és átállási időszakot igényel a felhasználóknak.
- **Megbízhatóság.** A távoli ügynökök egymástól függetlenül hibásodhatnak meg. Állíts be időkorlátokat (`A2AAgent(timeout=...)`), kezeld a
  részleges hibákat, és ne engedd, hogy egyetlen lassú partner blokkolja a teljes összehangolást.
- **Költség.** Minden távoli ügynökhívás külön modellhívás. A párhuzamos szétosztás megsokszorozza a tokenköltséget:
  tervezz vele, és a sok ügynöknek való szétküldés helyett inkább **egyetlen** legjobb ügynökhöz irányíts.

---

## Gyakorlati feladatok

1. **Adj hozzá egy második szolgáltatást.** Másold le a `a2a_server.py` fájlt, hogy az **employee-search** ügynököt a
   9001-es porton, saját Agent Carddal és készségekkel tedd elérhetővé. Futtasd mindkettőt, és egy ügyféllel hívd meg őket.
2. **Hangolj össze távoli partnereket.** Készíts egy kis `HandoffBuilder` (vagy egyszerű útválasztót) , amelynek résztvevői
   között két `A2AAgent`is van, amelyek a két szolgáltatásodra mutatnak. Irányíts egy lekérdezést a megfelelőhöz.
3. **Tedd biztonságossá.** Adj egy `auth_interceptor` elemet az ügyfélhez, és követelj meg bearer tokent a kiszolgálón.
   Mi romlik el, ha hiányzik a token? Hol tárolnád a tokent éles környezetben?
4. **Handoff vagy A2A.** Írj két rövid bekezdést: mikor tartanád meg a 2. lecke folyamaton belüli
   handoff megoldását, és mikor indokolt az A2A többletösszetettsége? Mindkettőre adj konkrét példát.

---

## Források

- [Agent-to-Agent (A2A) – Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [Többügynökös összehangolás – Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [Az A2A-protokoll specifikációja](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service – többügynökös minták](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**Előző:** [6. lecke – Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->