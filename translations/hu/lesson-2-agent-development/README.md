# 2. lecke: Ügynökfejlesztés

Az 1. leckében az előkészítési kérdéseket eszközökhöz rendelted. Most beállítod az első helyi ügynöködet, ellenőrzöl egy választ az alkalmazotti címtár alapján, és megnézed, hogyan ad át egy koordinátor egy kérést egy specialistának.

## Eszközök és beállítási útmutató

### Microsoft Foundry

A minták a Python-folyamatodban futnak, és a következőt használják: [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) modellkövetkeztetéshez és üzemeltetett eszközökhöz. A DevUI megnyitása nem telepít ügynököt. Az üzenetküldés és a fájlok tárolása költségekkel járhat.

### OpenAI-modellek

A kurzus ügynökkód-mintái úgy vannak beállítva, hogy OpenAI-modelleket használjanak a következőn keresztül: [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Kövesd a következő útmutatót: [Microsoft Foundry-erőforrások beállítása](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) a következő telepítéséhez: `gpt-5.1` csevegéshez. Kódolási kérésekhez telepítsd a következőt is: `gpt-5-codex` ugyanabban a projektben. Jegyezd fel a **telepítési neveket**, amelyeknek nem kell megegyezniük a modellnevekkel.

### Microsoft Agent Framework

Ahogy korábban említettük, a következőt fogjuk használni: [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) AI-ügynökeink létrehozásához és összehangolásához egyaránt.

A tároló gyökérkönyvtárában hozz létre egy virtuális környezetet a következővel: **Python 3.12 vagy újabb** verzió, majd aktiváld. Ezután telepítsd a kurzus rögzített csomagverzióit:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Hitelesítés az Azure-ban

Az ügynökök az Azure CLI hitelesítő adataiddal hitelesítik magukat a Microsoft Foundryban,
(`AzureCliCredential`)ezért minden minta futtatása előtt be kell jelentkezned:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Győződj meg arról, hogy a fiókod rendelkezik a **Foundry User** szerepkörrel a Foundry-projektben, hogy ügynököket tudjon létrehozni
és tesztelni. Ennek a szerepkörnek korábban ez volt a neve: **Azure AI User**; a szerepkör-azonosítója és alapvető
engedélyei változatlanok. Lásd: [Foundry szerepköralapú hozzáférés-vezérlése](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ha az átnevezés bevezetése során a portál még a régi nevet jeleníti meg.

### .env-változók beállítása

A kurzus kódmintáinak futtatásához létre kell hoznod egy `.env` fájlt a projekt gyökérkönyvtárában. 

Ennek megkönnyítésére másold le a mellékelt `.env.example` fájlt:

```bash
cp .env.example .env
``` 

Töltsd ki ezeket a telepítési beállításokat:

| Változó | Leírás | Hol találod |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | A Foundry **projekted** végpontja, amelynek a végződése `/api/projects/<project>` | Foundry-portál → a projekted → **Áttekintés** → *Végpontok* |
| `FOUNDRY_MODEL` | Az ügynökök által használt modelltelepítés neve (például `gpt-5.1`) | Foundry-portál → **Modellek és végpontok** |
| `FOUNDRY_CODING_MODEL` | Kódoláshoz használt telepítés (alapértelmezés szerint `gpt-5-codex`) | Ugyanaz a projekt → **Modellek és végpontok** |

### Az alkalmazotti vektortár létrehozása

Az alkalmazotti ügynök, az átadási munkafolyamat és a 3. lecke egy olyan alkalmazotti címtárban keres, amely egy
Microsoft Foundry **vektortárban található.**. Hozd létre egyszer, majd másold be a kiírt azonosítót a következőbe: `.env`
értékként `VECTOR_STORE_ID` (a tároló gyökérkönyvtárából futtasd, hogy megtalálja a `.env`):

```bash
python setup_vector_store.py
```

Mindkét beállítási lehetőség ugyanazt a [`data/employees.md`](../data/employees.md) fájlt tölti fel egy új tárba; csak az egyiket futtasd. Ha saját tárfiókot használsz, ellenőrizd a [fájlkeresési engedélyeket](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)beleértve a következőt: **Storage Blob Data Contributor** a feltöltésekhez.

### Minta futtatása

Minden ügynök saját helyi DevUI-t futtat. Például:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Nyisd meg a következőt: `http://localhost:8090`. Ha a DevUI bearer tokent kér, illeszd be a terminálból a **helyi DevUI-tokent** ne az Azure- vagy GitHub-hitelesítő adataidat. Próbáld meg ezt: „Ki az AI Engineering Team vezetője?”, és ellenőrizd a választ a következő alapján: [`data/employees.md`](../data/employees.md). Állítsd le a kiszolgálót a Ctrl+C billentyűkombinációval. Használd újra a vektortárat a 3. leckéhez; a kurzus befejezésekor távolítsd el a projektből a tárat és a feltöltött fájlt.

## A lecke ügynökei

Minden minta önálló, a Microsoft Agent Frameworkkel létrehozott ügynök. Együtt
valósítják meg az általad megtervezett forgatókönyveket a [1. leckében](../lesson-1-agent-design/README.md):

| Minta | 1. lecke forgatókönyve | Használt eszköz | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 1. forgatókönyv — Alkalmazottak keresése | Foundry által üzemeltetett **fájlkeresés** vektortárban | 8090 |
| `task-recommendation-agent.py` | 2. forgatókönyv — Feladatjavaslat | **GitHub MCP** kiszolgáló (üzemeltetett MCP-eszköz) | 8095 |
| `azure-learning-agent.py` | 3. forgatókönyv — Kódolási asszisztens (kutatás) | **Microsoft Learn MCP** kiszolgáló (üzemeltetett MCP-eszköz) | 8092 |
| `coding-agent.py` | 3. forgatókönyv — Kódolási asszisztens (kódolás) | Közvetlenül a kódolási modell; nincs Code Interpreter-eszköz | 8093 |
| `learning-recommendation-agent.py` | Támogató ügynök | Learn MCP + következtetés | 8091 |
| `agent-orchestration.py` | Emberekkel, tanulással és kódolással kapcsolatos kérdéseket irányít (nem hívja meg a GitHubot) | Többügynökös **átadás** összehangolás | 8094 |

Az átadás kipróbálásához indítsd el a következőt: `python lesson-2-agent-development/agent-orchestration.py` és nyisd meg a 8094-es portot. Kérd ezt: „Mutass egy Python-példát HTTP-triggerelt Azure-függvényre.” Figyeld meg, ahogy a triázs a dokumentációért átadja a kérést a tanulási ügynöknek, majd a kódrészletért a kódolási ügynöknek. A generált kódot futtatás előtt ellenőrizd.

> **Megjegyzés a Feladatjavaslat ügynökről.** `task-recommendation-agent.py` szüksége van egy
> `GITHUB_PERSONAL_ACCESS_TOKEN` a következőben: `.env` (hozz létre egyet itt:
> <https://github.com/settings/personal-access-tokens/new>). Beolvassa egy fejlesztő legutóbbi
> GitHub-commitjait és a megadott tároló nyitott hibajegyeit. Használj korlátozott jogosultságú, rövid élettartamú
> csak olvasási jogosultságú tokent, amelynek **Contents** és **Issues** hozzáférése csak a kívánt tárolókra terjed ki.
> Az ügynök a Foundryn keresztül továbbítja a tokent a GitHubnak. Ne illeszd be a DevUI-ba.

Ha össze szeretnéd hasonlítani ezeket a folyamaton belüli ügynököket a Foundryban verziózott erőforrással, folytasd itt: [mentett promptügynök és Microsoft Copilot harness-példák](./saved-agents/README.md). Ha azt szeretnéd, hogy a felhasználó gépelés helyett beszéljen az ügynökhöz, lásd: [11. lecke: hangalapú ügynökök](../lesson-11-voice-agents/README.md).

## Források

- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot harness használata promptügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot harness bemutatása és az üzemeltetett ügynökök rugalmassága](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot harness által működtetett ügynökök a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklaratív és egyéni motorú ügynökök összehasonlítása a Microsoft 365 Copilothoz](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrációja a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Szerepköralapú hozzáférés-vezérlés a Microsoft Foundryban](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->