# 3. lecke: Ügynökök kiértékelése a Microsoft Foundry segítségével

Üdvözöljük az **"AI-ügynökök építése az alapoktól az éles üzemig"** tanfolyam harmadik leckéjében!

A [2. leckében](../lesson-2-agent-development/README.md) ügynököket épített. Ebben a leckében
egy sokkal nehezebb kérdésre tanul meg választ adni: **valóban jók-e?** Egy működő ügynök
üzembe helyezése egyszerű; a demót az éles rendszertől az különbözteti meg, hogy tudjuk-e, helyesen irányítja-e a kéréseket, az adatokra támaszkodik-e, és
megfelelően használja-e az eszközeit.

Ebben a leckében a következőkről lesz szó:

- Miért fontos az ügynökök kiértékelése, és miben különbözik a hagyományos teszteléstől
- A következő fogalmak közötti különbség: **megfigyelhetőség**, **füsttesztek**, és **kiértékelések**
- A mérni kívánt többügynökös munkafolyamat
- A beépített **Microsoft Foundry-kiértékelők** (relevancia, megalapozottság, eszközhívások pontossága, eszközkimenetek hasznosítása)
- A kiértékelési folyamat részletes bemutatása ebben: [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- A futtatás módja és az eredmények értelmezése

---

## Miért értékeljük ki az ügynököket?

Egy hagyományos egységteszt egy állítást ellenőriz: `add(2, 2) == 4`. Az ügynökök nem így működnek: ugyanaz
a prompt minden futtatáskor más megfogalmazást eredményezhet, az eszközök hívási sorrendje változhat, és
a „helyesség” gyakran fokozat kérdése, nem pedig logikai érték. Pontos karakterláncokra nem lehet ellenőrzést alapozni.

Ehelyett az ügynököket **minőségi szempontok** szerint, modellalapú *kiértékelőkkel* (más néven
„LLM mint bíró” módszerrel) és az eszközhasználatra vonatkozó determinisztikus ellenőrzésekkel értékeljük. Így például megtudhatjuk:

- Valóban megválaszolta-e a válasz a kérdést? (**relevancia**)
- A visszakeresett adatok alátámasztják-e a választ, vagy az ügynök hallucinált? (**megalapozottság**)
- A megfelelő eszközt hívta-e meg az ügynök a megfelelő argumentumokkal? (**eszközhívások pontossága**)
- Valóban felhasználta-e az ügynök az eszköz által visszaadott eredményt? (**eszközkimenetek hasznosítása**)

### A minőség három egymást kiegészítő rétege

Ezek nem egymással versengő technikák: egy éles üzemben működő ügynök mindhármat használja:

| Réteg | Megválaszolt kérdés | Költség | Futtatás ideje | Tárgyalás helye |
|-------|--------------------|------|--------------|------------|
| **Megfigyelhetőség / nyomkövetés** | *Mit tett az ügynök lépésről lépésre?* | Ingyenes (mindig aktív) | Folyamatosan, éles üzemben | Ez a lecke |
| **Füsttesztek** | *Elérhető-e az ügynök, és követi-e az alapvető promptját?* | Olcsó, másodpercek | Minden üzembe helyezéskor | [4. lecke](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Kiértékelések** | *Mennyire **jók** a válaszok?* | Lassabb, a modellhasználat alapján számlázott | Igény szerint / éjszakánként / kiadás előtt | Ez a lecke |

A füsttesztek arra válaszolnak, hogy „elromlott-e”; a kiértékelések pedig arra, hogy „jó-e”. Mindkettőre szükség van.

---

## Előfeltételek

1. Elvégzett [2. lecke](../lesson-2-agent-development/README.md) (ügynökök és vektortár).
2. Egy **Microsoft Foundry** projekt.
3. **Azure CLI** hitelesítve: `az login`.
4. **Python 3.12+** és a tanfolyam függőségei telepítve:

   ```bash
   pip install -r ../requirements.txt
   ```

5. Környezeti változók (hozzon létre egy `.env` fájlt ebben a mappában, vagy exportálja a változókat):

   | Változó | Cél |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | A Foundry-projekt végpontja (`https://<account>.services.ai.azure.com/api/projects/<project>`). Ezt az ügynökök `FoundryChatClient` **és** a kiértékelési segéd olvassa be. |
   | `FOUNDRY_MODEL` | Az a modelltelepítés, amelyen az **ügynökök** futnak (például `gpt-5.1`). |
   | `VECTOR_STORE_ID` | A 2. leckében létrehozott alkalmazotti címtár vektortára |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Az a modelltelepítés, amelyet **a kiértékelők használnak** (alapértelmezés szerint `FOUNDRY_MODEL`, majd `gpt-5.1`) |

> Az ügynökök ezt használják: `FoundryChatClient`, amely a konfigurációt az `FOUNDRY_`előtaggal rendelkező
> változókból olvassa be (`FOUNDRY_PROJECT_ENDPOINT`, `FOUNDRY_MODEL`). A felhőalapú kiértékelési segéd
> a következő SDK-t használja: `azure-ai-projects` és erre tér vissza: `FOUNDRY_PROJECT_ENDPOINT` ha a
> `AZURE_AI_PROJECT_ENDPOINT` nincs beállítva — így a két `FOUNDRY_` változó elegendő
> a teljes lecke futtatásához.
>
> Maguk a kiértékelők is modellt használnak, így ez a változó: `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> szabályozza, melyik telepítés végzi a bírálatot — ennek nem kell ugyanannak a modellnek lennie, amelyet az
> ügynökök használnak.

---

## A kiértékelt munkafolyamat

A kiértékeléshez először futtatni kell a rendszert. Ez a lecke újra felhasználja a **Developer Onboarding**
többügynökös munkafolyamatot: egy **triage** koordinátor három specialistának adja át a feladatokat.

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

A munkafolyamat a Microsoft Agent Framework **handoff** orchesztrációjával készült. A kiértékelés
szempontjából a legfontosabb, hogy **az ügynökök minden válaszköre tartósan tárolódik a kiszolgálóoldalon** és azonosítója:
`response_id`. Ezeket az azonosítókat adjuk át a kiértékelési szolgáltatásnak.

---

## A kiértékelési folyamat lépésről lépésre

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) egy hatlépéses folyamatot valósít meg. Nézzük meg, mit tesznek az egyes lépések,
és miért.

### 1. lépés — A munkafolyamat futtatása és a válaszazonosítók követése

A munkafolyamat ezzel fut: `run_stream(...)`, és a beérkező események alapján a kód rögzíti a következőket:
`response_id` és `conversation_id` minden ügynök esetében. A tárolt válaszok a kiértékelés
nyersanyagát adják — itt *valós* éles működést tükröző válaszokat osztályozunk, nem újragenerált
válaszokat.

### 2. lépés — A rögzített adatok összegzése

Egy rövid összegzés kiírja, hány választ adott az egyes ügynökök mindegyike, így ellenőrizheti, hogy a munkafolyamat
valóban igénybe vette-e a kiértékelni kívánt ügynököket.

### 3. lépés — Az utolsó válaszok lekérése

Minden ügynök esetében az utolsó `response_id` lekérése a projekt OpenAI-kompatibilis
kliensén keresztül történik (`project_client.get_openai_client().responses.retrieve(...)`) így megtekintheti a
kiértékelendő szöveget.

### 4. lépés — A kiértékelés létrehozása

A kiértékelés négy **beépített Foundry-kiértékelővel**:

| Kiértékelő | `evaluator_name` | Mit mér |
|-----------|------------------|------------------|
| Relevancia | `builtin.relevance` | A válasz foglalkozik-e a felhasználó kérésével? |
| Megalapozottság | `builtin.groundedness` | Alátámasztják-e a választ a visszakeresett/eszközadatok (nem hallucinált-e)? |
| Eszközhívások pontossága | `builtin.tool_call_accuracy` | A megfelelő eszközöket hívták-e meg a megfelelő argumentumokkal? |
| Eszközkimenetek hasznosítása | `builtin.tool_output_utilization` | Valóban felhasználta-e az ügynök az eszközök eredményeit a válaszában? |

Minden kiértékelő az itt megnevezett telepítéssel inicializálódik: `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Miért ez a négy?** A relevancia és a megalapozottság a *válasz minőségét méri*; a két eszközhasználati
> kiértékelő pedig az *ügynöki viselkedést* — azt a részt, amelyet a hagyományos NLP-metrikák teljesen figyelmen kívül hagynak. Egy
> eszközöket használó, többügynökös rendszerben gyakran az eszközhasználati metrikákban rejtőznek a valódi regressziók.

### 5. lépés — A kiértékelés futtatása

A rögzített `response_id`azonosítókat a rendszer átadja a következőnek: `evals.runs.create(...)` adatforrásként. A
szolgáltatás minden tárolt választ minden kiértékelővel kiértékel.

### 6. lépés — A futtatás figyelése és az eredmények megtekintése

A kód addig kérdezi le a futtatás állapotát, amíg az `completed` vagy `failed`nem lesz, majd kiírja az eredmények darabszámát és egy
**`report_url`** — közvetlen hivatkozást a Foundry portálra, ahol megtekintheti a metrikánkénti pontszámokat,
a megfelelt/nem megfelelt darabszámokat és az egyes kiértékelt válaszokat.

---

## Futtatás

```bash
cd lesson-3-agent-evals
python agent-evals.py
```

Alapértelmezés szerint az első példalekérdezést értékeli ki
(`"I'm new here! Has anyone worked at Microsoft here?"`). További két, több szándékot tartalmazó példalekérdezés
található itt: `run_evaluation_workflow()` — módosítsa a `query` változót, hogy kipróbáljon olyan útválasztási forgatókönyveket,
amelyek egyetlen futtatásban több ügynököt vesznek igénybe.

A konzolon várható folyamat:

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

A kiértékelések megmutatják, *mennyire jók* voltak a válaszok; a **megfigyelhetőség** pedig azt, *mi történt*
az előállításuk során — minden ügynökök közötti átadást, eszközhívást, tokenszámot és késleltetést. A Microsoft Foundryban
az ügynökfuttatások OpenTelemetry-nyomokat bocsátanak ki, amelyeket a portálon tekinthet meg, az Agent Framework pedig
az Azure Monitorba / az Application Insightsba egyetlen hívással exportálhatja őket:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient()
client.configure_azure_monitor()   # export traces + metrics to Application Insights
```

A nyomkövetéssel **feltárhatja** egy rossz kiértékelési pontszám okát: ha csökken a megalapozottság, a nyomkövetés megmutatja,
hogy a fájlkereső eszköz nem adott-e vissza semmit, vagy olyan adatokat adott vissza, amelyeket az ügynök figyelmen kívül hagyott (pontosan ezt
pontozza az eszközkimenetek hasznosításának kiértékelője).

---

## A „működik” állapottól a „jó” állapotig: gyakorlati alkalmazás

- **Kiadás előtti ellenőrzési kapu.** Futtassa a kiértékeléseket reprezentatív lekérdezések rögzített készletén, mielőtt
  új promptot vagy modellt vezet be. Hasonlítsa össze a pontszámokat az előző verzióéival — a csökkenést tekintse
  regressziónak.
- **Éjszakai minőségjelzés.** Ütemezze a kiértékelést, hogy észlelje az adatok vagy függőségek változásaiból eredő
  eltolódást.
- **Kombinálás füsttesztekkel.** A [4. lecke füsttesztje](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  a gyors, minden üzembe helyezéskor futó ellenőrzési kapu; a kiértékelések lassabb, alaposabb minőségi kaput jelentenek. Az olcsó
  tesztet minden összevonáskor, a költségeset pedig ütemezetten vagy kiadás előtt futtassa.

---

## Modernizációs megjegyzés

Ez a minta a Microsoft Agent Framework Foundry jelenlegi API-felületére való átállás alatt áll
(`agent_framework.foundry`). Ha frissíti a kódot, tekintse meg a tároló gyökerében található
[`MIGRATION-GUIDE.md`](../MIGRATION-GUIDE.md) fájlt az importok és kliensek ellenőrzött régi/új
megfeleltetéseiért (például `AzureAIClient` -> `FoundryChatClient`, valamint a hosztolt eszközök létrehozásához a következővel:
`client.get_file_search_tool(...)` / `client.get_mcp_tool(...)`). A kiértékelési fogalmakat és a
fenti hatlépéses folyamatot ez az átállás nem érinti.

---

## Források

- [Generatív AI-modellek és alkalmazások kiértékelése (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Beépített kiértékelők generatív AI-hoz](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Megfigyelhetőség a Microsoft Foundryban](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Ügynökök közötti átadás orchesztrációja](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->