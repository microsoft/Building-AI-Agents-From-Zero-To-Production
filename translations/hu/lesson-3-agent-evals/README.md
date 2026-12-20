# 3. lecke: Ügynökök értékelése a Microsoft Foundry használatával

Üdvözlünk a **"MI-ügynökök építése az alapoktól az éles üzemig"** kurzus harmadik leckéjén!

A [2. leckében](../lesson-2-agent-development/README.md) ügynököket építettél. Ebben a leckében
megtanulod megválaszolni a sokkal nehezebb kérdést: **vajon elég jók??** Egy működőképes ügynök éles üzembe állítása
könnyű; annak megállapítása viszont, hogy helyesen irányítja-e a kéréseket, megalapozott válaszokat ad-e az adataid alapján, és megfelelően használja-e az
eszközeit, választja el a bemutatót az éles rendszertől.

Ebben a leckében a következőket vesszük át:

- Miért fontos az ügynökök értékelése, és miben különbözik a hagyományos teszteléstől
- A különbség a **megfigyelhetőség,**, **a füsttesztek**, és az **értékelések**
- között, valamint az általunk mérni kívánt többügynökös munkafolyamat
- A beépített **Microsoft Foundry-értékelők** (relevancia, megalapozottság, eszközhívás pontossága, eszközkimenet felhasználása)
- Az értékelési folyamat lépésről lépésre történő bemutatása a [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Így futtasd, és így értelmezd az eredményeket

---

## Miért értékeljük az ügynököket?

Egy hagyományos egységteszt azt ellenőrzi, hogy `add(2, 2) == 4`. Az ügynökök nem így működnek – ugyanaz a
utasítás minden futtatáskor más megfogalmazású választ eredményezhet, az eszközök eltérő sorrendben hívhatók meg, és a
„helyes” gyakran fokozati kérdés, nem pedig igen vagy nem. Nem ellenőrizhetsz pontos karakterláncokat.

Ehelyett az ügynököket különböző **minőségi szempontok** mentén értékeled, modellalapú *értékelők* (segítségével (ezeket
„LLM mint bíró” módszernek) is nevezik), valamint az eszközhasználat determinisztikus ellenőrzésével. Így például a következőkről tudhatsz meg többet:

- Valóban megválaszolta a válasz a kérdést? (**relevancia**)
- A válasz alátámasztható a visszakeresett adatokkal, vagy az ügynök hallucinált? (**megalapozottság**)
- A megfelelő eszközt hívta meg az ügynök a megfelelő argumentumokkal? (**eszközhívás pontossága**)
- Valóban felhasználta az ügynök az eszköztől kapott eredményt? (**eszközkimenet felhasználása**)

### A minőség három, egymást kiegészítő rétege

Ezek nem egymással versengő módszerek – egy éles rendszerben működő ügynök mindhármat használja:

| Réteg | Milyen kérdésre ad választ? | Költség | Mikor fut? | Hol szerepel? |
|-------|--------------------|------|--------------|------------|
| **Megfigyelhetőség / nyomkövetés** | *Mit csinált az ügynök lépésről lépésre??* | A telemetria betöltése és megőrzése költségekkel járhat | Folyamatosan, éles környezetben, a konfigurálás után | Ez a lecke |
| **Füsttesztek** | *Elérhető az ügynök, és követi az alapvető utasításait??* | Egy vagy több éles modellhívás | A tanfolyamon a telepítés után manuálisan | [4. lecke](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Értékelések** | *Mennyire **jók** a válaszok??* | Lassabb, a modellhasználat alapján számlázott | Igény szerint / éjszakánként / kiadás előtt | Ez a lecke |

A füstteszt arra ad választ, hogy „elromlott-e?”, az értékelés pedig arra, hogy „elég jó-e?”. Mindkettőre szükséged van.

---

## Előfeltételek

1. Elvégezte a [2. leckét](../lesson-2-agent-development/README.md) ((ügynökök + vektortár)).
2. Egy **Microsoft Foundry-** projekt a **Foundry User** szerepkörrel és egy csevegési telepítéssel a bíró számára. Ellenőrizd a [felhőalapú értékelés előfeltételeit](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Az Azure CLI** hitelesítve van: `az login`.
4. **Python 3.12+** és a 2. leckéhez létrehozott virtuális környezet aktiválva. A tároló gyökeréből:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Használd újra a tároló gyökerében lévő `.env`:

   | Változó | Cél |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | A Foundry-projekt végpontja (`https://<account>.services.ai.azure.com/api/projects/<project>`). Az ügynökök `FoundryChatClient` **és az értékelési segéd** olvassák be. |
   | `FOUNDRY_MODEL` | Az ügynökök által használt **modellek** telepítése (például `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | A kódolási kérésekhez használt telepítés (alapértelmezett értéke `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | A 2. leckében létrehozott alkalmazotti címtárat tartalmazó vektortár |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Az értékelők által használt **modell** (alapértelmezett értéke `FOUNDRY_MODEL`, majd `gpt-5.1`) |

> Maguk az értékelők is egy modellen alapulnak, ezért a `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> határozza meg, melyik telepítés végzi az értékelést – nem kell ugyanannak lennie, mint amit az
> ügynökeid használnak.

---

## Az általunk értékelt munkafolyamat

Valaminek az értékeléséhez először futtatnod kell. Ez a lecke ismét a **Fejlesztői bevezetés**
többügynökös munkafolyamatát használja: egy **osztályozó** koordinátor három specialista között osztja szét a feladatokat.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

A munkafolyamat a Microsoft Agent Framework **átadási** vezénylésével készült. Az értékelés szempontjából a lényeg az,
hogy **minden ügynökforduló a kiszolgálóoldalon kerül tárolásra,** és egy
`response_id`azonosítóval van ellátva. Ezeket az azonosítókat adjuk át az értékelési szolgáltatásnak.

---

## Az értékelési folyamat lépésről lépésre

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) egy hatlépéses folyamatot valósít meg. Íme, mit végeznek az egyes lépések,
és miért.

### 1. lépés – A munkafolyamat futtatása és a válaszazonosítók követése

A példa átadja az `store=True` egyes ügynökök alapértelmezett beállításainak `workflow.run(query, stream=True)`értékét, majd futtatja a munkafolyamatot. Minden ügynöknél rögzíti az összes különálló `AgentResponseUpdate.response_id`értékét. A válaszazonosító egyetlen tárolt modellválaszt azonosít, nem pedig egy teljes beszélgetést. A tárolt válaszok az értékelés nyers
alapanyagát jelentik – így *valódi,* az éles működéshez hasonló válaszokat értékelsz, nem újragenerált
válaszokat.

### 2. lépés – A rögzített adatok összegzése

Egy gyors összegzés megjeleníti, hogy az egyes ügynökök hány választ adtak, így ellenőrizheted, hogy a munkafolyamat
valóban azokat az ügynököket használta-e, amelyeket értékelni szeretnél.

### 3. lépés – A végső válaszok lekérése

Minden ügynöknél lekérjük az utolsó `response_id` értéket a projekt OpenAI-kompatibilis
kliensén (`project_client.get_openai_client().responses.retrieve(...)`) keresztül,
így előnézetben megtekintheted az értékelendő szöveget.

### 4. lépés – Az értékelés létrehozása

Az értékelés négy **beépített Foundry-értékelővel**:

| készül. | `evaluator_name` | Mit mér? |
|-----------|------------------|------------------|
| Relevancia | `builtin.relevance` | A válasz a felhasználó kérésére felel? |
| Megalapozottság | `builtin.groundedness` | A válasz alátámasztható a visszakeresett/eszközadatokkal, (nem pedig hallucináció eredménye?)? |
| Eszközhívás pontossága | `builtin.tool_call_accuracy` | A megfelelő eszközöket hívták meg a megfelelő argumentumokkal? |
| Eszközkimenet felhasználása | `builtin.tool_output_utilization` | Valóban felhasználta az ügynök a válaszában az eszközök eredményeit? |

Minden értékelő inicializálása a megadott telepítéssel történik: `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Miért éppen ez a négy??** A relevancia és a megalapozottság a válasz *minőségét*; méri; a két eszközhasználati
> értékelő az ügynök *viselkedését* vizsgálja – ezt a hagyományos NLP-mérőszámok egyáltalán nem fedik le. Egy
> eszközöket használó, többügynökös rendszerben gyakran az eszközhasználati mérőszámok mutatják meg a rejtett visszaeséseket.

### 5. lépés – Az értékelés futtatása

A rögzített válasz `response_id`azonosítóit adjuk át az `evals.runs.create(...)` adatforrásként. A
szolgáltatás minden tárolt választ újrajátszik az összes értékelővel.

### 6. lépés – Az eredmények figyelése és értelmezése

A folyamat befejezésekor a példa kiírja az eredmények számát és egy
**`report_url`** hivatkozást – ez közvetlenül a Foundry-portálra visz, ahol megvizsgálhatod az egyes mérőszámok pontszámait,
a sikeres/és sikertelen futások számát, valamint az egyes bírált válaszokat. A sikertelen vagy megszakított futás hibát jelez. A példa 15 perc után abbahagyja az eredmények lekérdezését, de ez **nem** szakítja meg a felhőben futó értékelést. A portálon a kiírt azonosítóval keresheted meg.

---

## Futtatás

```bash
python lesson-3-agent-evals/agent-evals.py
```

Alapértelmezés szerint az első példalekérdezést értékeli ki
(`"I'm new here! Has anyone worked at Microsoft here?"`). További két példalekérdezés is szerepel tanulási és kódolási célra
a `run_evaluation_workflow()` fájlban – cseréld le a `query` változót, ha több ügynököt egyetlen futtatásban megmozgató útválasztási forgatókönyveket szeretnél kipróbálni.
amelyek egyetlen futtatásban több ügynököt is igénybe vesznek.

Várható konzolkimenet:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Megfigyelhetőség és nyomkövetés

Az értékelésekből megtudhatod, *mennyire jók* voltak a válaszok; a **megfigyelhetőség** pedig azt mutatja meg, *mi történt*
a létrehozásuk során. Az értékelési parancsfájl tárolt válaszazonosítókat használ, és nem engedélyezi a nyomkövetést, illetve nem igényel Application Insights-erőforrást. Ha szeretnéd használni, csatlakoztasd az Application Insightst a projekthez, telepítsd a választható exportálót a virtuális környezetedbe, majd engedélyezd egyszer a `create_agents`fájlban, közvetlenül az `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

létrehozása után. A nyomkövetéssel kivizsgálhatod a gyenge pontszámok okát: például hogy az alkalmazotti ügynök egyáltalán meghívta-e a fájlkeresést. Valódi alkalmazotti adatoknál hagyd kikapcsolva az érzékeny tartalmak rögzítését. A telemetria betöltése és megőrzése költségekkel járhat.

---

## A „fut” állapottól a „jó” minőségig: gyakorlati útmutató

- **Kiadás előtti ellenőrzési kapu.** Futtass értékeléseket egy rögzített, reprezentatív lekérdezésekből álló készleten, mielőtt
  élesítenél egy új utasítást vagy modellt. Hasonlítsd össze az előző verzió pontszámaival – a romlást
  visszaesésként kezeld.
- **Éjszakai minőségi jelzés.** Ütemezd az értékelést, hogy észlelhesd az adatok vagy függőségek változásából eredő
  eltéréseket.
- **Kombináld füsttesztekkel.** Futtasd a [4. lecke füsttesztjét](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  egy telepített végponton. Az alaposabb minőségellenőrzéshez ütemezetten vagy kiadás előtt használj értékeléseket; ebben a tanfolyamban egyik éles ellenőrzés sem fut le automatikusan minden egyes összeolvasztáskor.

---

## Megjegyzés az SDK-kompatibilitásról

A példa a projekthez tartozó OpenAI-klienst és a [tárolt válaszok értékelési szerződését](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)használja. A bemutató követésekor tartsd meg a tanfolyam rögzített függőségeit. Ha valamelyik eszközspecifikus mérőszámhoz nem tartozik pontszám, ellenőrizd, hogy az adott válasz valóban tartalmazott-e eszközhívást vagy annak eredményét; egy kizárólag átadást tartalmazó válasz nem teljes értékű válasz.

Az OpenAI-klienskönyvtár elavulásra figyelmeztető üzenetet jeleníthet meg az OpenAI Evals API-val kapcsolatban. Ez a példa **a saját Foundry-projekted végpontját**, használja, `api.openai.com`nem az OpenAI Evals API-t; az Azure-szolgáltatás szerződésével kapcsolatban lásd a fenti Microsoft Foundry-útmutatót.

---

## Merre tovább?

Az értékelés nem ér véget az éles üzembe állítással. [A 12. lecke](../lesson-12-production-monitoring/README.md) folyamatos értékeléssel pontozza az éles forgalmat, a [9. lecke](../lesson-9-agent-optimizer/README.md) pedig értékelési adatkészlettel automatikusan fejleszt egy ügynököt (előzetes verzióban,)a [13. lecke](../lesson-13-agent-cicd/README.md) pedig az értékeléseket és a füstteszteket lekéréses kérelmekhez tartozó ellenőrzési kapukká alakítja.

---

## Források

- [Generatív MI-modellek és -alkalmazások értékelése (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Beépített értékelők generatív MI-hez](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Megfigyelhetőség a Microsoft Foundryban](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Ügynökök átadáson alapuló vezénylése](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Utasításalapú ügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot harness használata utasításalapú ügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot harness bejelentése és a hosztolt ügynökök ellenálló képessége](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot harness által működtetett ügynökök a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [A deklaratív és az egyéni motorral működő ügynökök összehasonlítása a Microsoft 365 Copilotban](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrációja a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Az ügynökök nyomkövetésének áttekintése és költségvonzatai](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->