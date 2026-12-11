# 3. lecke: Ügynökök értékelése a Microsoft Foundryban

Üdvözlünk a(z) **"AI-ügynökök építése az alapoktól az éles üzemig"** tanfolyam harmadik leckéjében!

A(z) [2. leckében](../lesson-2-agent-development/README.md) ügynököket építettél. Ebben a leckében
megtanulod, hogyan válaszolj egy sokkal nehezebb kérdésre: **egyáltalán jók-e?** Egy működő ügynök éles üzembe állítása
egyszerű; annak megállapítása, hogy megfelelően irányítja-e a kéréseket, az adataidra támaszkodik-e, és jól használja-e az
eszközeit, az különbözteti meg a bemutatót az éles rendszertől.

Ebben a leckében a következőket tekintjük át:

- Miért fontos az ügynökök értékelése, és miben különbözik a hagyományos teszteléstől
- A különbség a következők között: **megfigyelhetőség**, **alapvető működési tesztek**, és **értékelések**
- A mérni kívánt többügynökös munkafolyamat
- A beépített **Microsoft Foundry-értékelők** (relevancia, megalapozottság, eszközhívások pontossága, az eszközök kimenetének felhasználása)
- Az értékelési folyamat részletes, lépésről lépésre történő bemutatása itt: [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- A futtatás és az eredmények értelmezése

---

## Miért értékeljük az ügynököket?

Egy hagyományos egységteszt azt ellenőrzi, hogy `add(2, 2) == 4`. Az ügynökök nem így működnek – ugyanaz a
utasítás minden futtatáskor más megfogalmazású választ eredményezhet, az eszközök eltérő sorrendben hívhatók meg, és
a „helyesség” gyakran fokozatok kérdése, nem pedig igaz vagy hamis. Nem ellenőrizhetsz pontos karakterláncokat.

Ehelyett az ügynököket különböző **minőségi dimenziók** mentén értékeled, modellalapú *értékelőkkel* (– amelyeket más néven
„LLM mint bíró” megközelítésnek is hívnak –) valamint az eszközhasználat determinisztikus ellenőrzéseivel. Így olyan kérdésekre kaphatsz választ, mint például:

- Valóban megválaszolta a válasz a kérdést? (**relevancia**)
- Alátámasztják a választ a lekért adatok, vagy hallucinált az ügynök? (**megalapozottság**)
- A megfelelő eszközt hívta meg az ügynök a megfelelő argumentumokkal? (**az eszközhívás pontossága**)
- Valóban felhasználta az ügynök az eszköz által visszaadott adatokat? (**az eszköz kimenetének felhasználása**)

### A minőség három, egymást kiegészítő rétege

Ezek nem egymással versengő módszerek – egy éles ügynök mindhármat használja:

| Réteg | Milyen kérdésre ad választ | Költség | Mikor fut | Hol szerepel a tananyagban |
|-------|--------------------|------|--------------|------------|
| **Megfigyelhetőség / nyomkövetés** | *Mit csinált az ügynök lépésről lépésre??* | A telemetria betöltése és megőrzése költségekkel járhat | Folyamatosan éles környezetben, konfigurálás után | Ez a lecke |
| **Alapvető működési tesztek** | *Elérhető az ügynök, és követi az alapvető utasításokat??* | Egy vagy több éles modellhívás | A tanfolyamban manuálisan, üzembe helyezés után | [4. lecke](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Értékelések** | *Mennyire **jók** a válaszok??* | Lassabb, modellhasználat alapján számlázott | Igény szerint / éjszakánként / kiadás előtt | Ez a lecke |

Az alapvető működési tesztek arra adnak választ, hogy „elromlott-e”; az értékelések arra, hogy „jó-e”. Mindkettőre szükség van.

---

## Előfeltételek

1. Elvégezted a(z) [2. leckét](../lesson-2-agent-development/README.md) (ügynökök + vektortár).
2. Egy **Microsoft Foundry** projekt a(z) **Foundry User** szerepkörrel és egy csevegési üzembe helyezéssel a bíró számára. Tekintsd át a következőket: [a felhőalapú értékelés előfeltételei](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** hitelesítve: `az login`.
4. **Python 3.12+** és a 2. lecke virtuális környezete aktiválva. A tárház gyökérkönyvtárából:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Használd újra a tárház gyökérkönyvtárában lévő `.env`:

   | Változó | Cél |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | A Foundry-projekt végpontja (`https://<account>.services.ai.azure.com/api/projects/<project>`). Az ügynökök `FoundryChatClient` **és** az értékelési segédfüggvény olvassa be. |
   | `FOUNDRY_MODEL` | A modell üzembe helyezése, amelyen az **ügynökök** futnak (például `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | A kódolási kérésekhez használt üzembe helyezés (alapértelmezett értéke `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | A 2. leckében létrehozott, alkalmazotti címtárat tartalmazó vektortár |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Az értékelők által használt modell **üzembe helyezése** (alapértelmezett értéke `FOUNDRY_MODEL`, majd `gpt-5.1`) |

> Maguk az értékelők is egy modellel működnek, ezért a `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> határozza meg, hogy melyik üzembe helyezés végezze az értékelést – nem kell ugyanannak lennie, mint amit az
> ügynökeid használnak.

---

## Az értékelendő munkafolyamat

Mielőtt értékelhetnél valamit, előbb futtatnod kell. Ez a lecke újra felhasználja a(z) **Fejlesztői betanítás**
többügynökös munkafolyamatot: egy **triázs** koordinátor három specialista között osztja szét a feladatokat.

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

A munkafolyamat a Microsoft Agent Framework **átadási** vezénylésével készült. Az értékelés szempontjából a legfontosabb
tudnivaló, hogy **minden ügynökforduló kiszolgálóoldalon kerül mentésre,** és egy
`response_id`azonosítja. Ezeket az azonosítókat adjuk át az értékelési szolgáltatásnak.

---

## Az értékelési folyamat lépésről lépésre

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) egy hatlépéses folyamatot valósít meg. Az alábbiakban bemutatjuk, mit végez az egyes lépések során,
és miért.

### 1. lépés – A munkafolyamat futtatása és a válaszazonosítók nyomon követése

A minta átadja a(z) `store=True` beállítást az egyes ügynökök alapértelmezett beállításainak, majd lefuttatja a munkafolyamatot `workflow.run(query, stream=True)`. Minden ügynöknél rögzíti az egyes különálló `AgentResponseUpdate.response_id`értékeket. A válaszazonosító egyetlen tárolt modellválaszt jelöl, nem egy teljes beszélgetést. A mentett válaszok adják az értékelés
alapanyagát – valódi, *éles* üzemi jellegű válaszokat értékelsz, nem újragenerált
válaszokat.

### 2. lépés – A rögzített adatok összesítése

Egy rövid összesítő megjeleníti, hogy az egyes ügynökök hány választ adtak, így ellenőrizheted, hogy a munkafolyamat
valóban végigvitte-e az értékelni kívánt ügynököket.

### 3. lépés – A végső válaszok lekérése

Minden ügynök esetében lekéri az utolsó `response_id` választ a projekt OpenAI-kompatibilis
ügyfelén keresztül, (`project_client.get_openai_client().responses.retrieve(...)`) így előzetesen megtekintheted az
értékelendő szöveget.

### 4. lépés – Az értékelés létrehozása

Az értékelés négy beépített Foundry- **értékelővel**:

| Értékelő | `evaluator_name` | Mit mér |
|-----------|------------------|------------------|
| Relevancia | `builtin.relevance` | Választ ad a válasz a felhasználó kérésére? |
| Megalapozottság | `builtin.groundedness` | Alátámasztják a választ a lekért/eszközadatok, (vagy hallucinációról van szó?)? |
| Az eszközhívás pontossága | `builtin.tool_call_accuracy` | A megfelelő eszközöket hívták meg a megfelelő argumentumokkal? |
| Az eszköz kimenetének felhasználása | `builtin.tool_output_utilization` | Valóban felhasználta az ügynök a válaszában az eszköz eredményeit? |

Minden értékelő a(z) által megadott üzembe helyezéssel inicializálódik `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Miért éppen ez a négy??** A relevancia és a megalapozottság a *válasz minőségét*; a két eszközhasználati
> értékelő pedig az *ügynöki viselkedést* méri – ez az a terület, amelyet a hagyományos NLP-metrikák egyáltalán nem fednek le. Egy
> eszközöket használó, többügynökös rendszerben gyakran az eszközmetrikák mutatják meg a valódi regressziókat.

### 5. lépés – Az értékelés futtatása

A rögzített válasz `response_id`értékeit a(z) `evals.runs.create(...)` adatforrásként adja át. A
szolgáltatás minden tárolt választ újra lefuttat minden értékelőn.

### 6. lépés – Az eredmények nyomon követése és értelmezése

A folyamat befejezése után a minta kiírja az eredmények számát, valamint egy
**`report_url`** hivatkozást – amely közvetlenül a Foundry portálra visz, ahol megtekintheted az egyes metrikák pontszámait,
sikeres/és sikertelen futásainak számát, valamint az egyenként értékelt válaszokat. Sikertelen vagy megszakított futás esetén hiba keletkezik. A minta 15 perc után leállítja a lekérdezést; ez **nem** állítja le a felhőbeli futást. A portálon a kiírt azonosítóval keresheted meg.

---

## Futtatás

```bash
python lesson-3-agent-evals/agent-evals.py
```

Alapértelmezés szerint az első példakérdést értékeli ki
(`"I'm new here! Has anyone worked at Microsoft here?"`). A tanuláshoz és kódoláshoz további két példakérdés
is szerepel a(z) `run_evaluation_workflow()` fájlban – cseréld le a(z) `query` változót, ha olyan útválasztási helyzeteket szeretnél kipróbálni,
amelyek egy futtatáson belül több ügynököt is működésbe hoznak.

A várt konzolkimenet menete:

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

Az értékelések megmutatják, *mennyire jók* voltak a válaszok; a **megfigyelhetőség** pedig azt, *mi történt*
a létrehozásuk során. Az értékelési szkript tárolt válaszazonosítókat használ, és nem engedélyezi a nyomkövetést, illetve nem igényel Application Insights-erőforrást. Ha szeretnéd bekapcsolni, csatlakoztasd az Application Insightst a projekthez, telepítsd az opcionális exportálót a virtuális környezetedbe, majd egyszer engedélyezd itt: `create_agents`, közvetlenül a(z) létrehozása után: `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

A nyomkövetéssel kivizsgálhatod a rossz pontszámokat. Például: meghívta egyáltalán az alkalmazotti ügynök a fájlkeresést? Valós alkalmazotti adatok esetén hagyd kikapcsolva az érzékeny tartalmak rögzítését. A telemetria betöltése és megőrzése költségekkel járhat.

---

## A „fut” állapottól a „jó” minőségig: hogyan használd a gyakorlatban

- **Kiadás előtti ellenőrzési kapu.** Futtass értékeléseket reprezentatív lekérdezések rögzített készletén, mielőtt
  bevezetnél egy új utasítást vagy modellt. Hasonlítsd össze az eredményeket az előző verzióéval – a csökkenést tekintsd
  regressziónak.
- **Éjszakai minőségi jelzés.** Ütemezd az értékelést, hogy észrevedd az adatokból vagy függőségekből eredő
  változásokat.
- **Kombináld alapvető működési tesztekkel.** Futtasd le a(z) [4. lecke alapvető működési tesztjét](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  egy üzembe helyezett végponton. A mélyebb minőségellenőrzéshez használd az értékeléseket ütemezetten vagy kiadás előtt; ebben a tanfolyamban egyik éles ellenőrzés sem fut automatikusan minden egyes összevonáskor.

---

## Megjegyzés az SDK-kompatibilitásról

A minta a projekt hatókörére korlátozott OpenAI-ügyfelet és a(z) [tárolt válaszok értékelési szerződését](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)használja. A bemutató követésekor tartsd meg a tanfolyam rögzített függőségeit. Ha egy eszközspecifikus metrikának nincs pontszáma, ellenőrizd, hogy a válasz valóban tartalmazott-e eszközhívást vagy annak kimenetét; egy kizárólag átadást tartalmazó válasz nem teljes válasz.

Az OpenAI-ügyfélkönyvtár elavulásra figyelmeztető üzenetet jeleníthet meg az OpenAI Evals API-val kapcsolatban. Ez a minta a(z) **Foundry-projekted végpontját**, használja, `api.openai.com`nem azt; az Azure szolgáltatási szerződésével kapcsolatban olvasd el a fenti Microsoft Foundry-útmutatót.

---

## Merre tovább?

Az értékelés az üzembe helyezéssel nem ér véget. [A 12. lecke](../lesson-12-production-monitoring/README.md) folyamatos értékeléssel pontozza az éles forgalmat, a(z) [9. lecke](../lesson-9-agent-optimizer/README.md) értékelési adatkészlettel automatikusan fejleszt egy ügynököt (előzetes verzióban), a(z) [13. lecke](../lesson-13-agent-cicd/README.md) pedig az értékeléseket és az alapvető működési teszteket lekéréses kérelmekhez kapcsolódó ellenőrzési kapukká alakítja.

---

## Források

- [Generatív AI-modellek és -alkalmazások értékelése (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Beépített értékelők generatív AI-hoz](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Megfigyelhetőség a Microsoft Foundryban](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Ügynökátadási vezénylés](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Utasításalapú ügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot harness használata utasításalapú ügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot harness bemutatása és a hosztolt ügynökök ellenálló képessége](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot harness által működtetett ügynökök a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklaratív és egyéni motorú ügynökök összehasonlítása a Microsoft 365 Copilotban](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrációja a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Az ügynökök nyomkövetésének áttekintése és költségvonzatai](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->