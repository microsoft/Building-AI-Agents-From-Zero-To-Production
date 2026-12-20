# 2. lecke: Ügynökfejlesztés

Az 1. leckében az előkészítő kérdéseket eszközökhöz rendelte. Ebben a leckében beállítja az első helyi ügynökét, ellenőriz egy választ az alkalmazotti címtár alapján, és megnézi, hogyan ad át egy koordinátor egy kérést egy specialista ügynöknek.

## Eszközök és beállítási útmutató

### Microsoft Foundry

A minták a Python-folyamatban futnak, és a [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) szolgáltatást használják a modellkövetkeztetéshez és az üzemeltetett eszközökhöz. A DevUI megnyitása nem helyez üzembe ügynököt. Az üzenetek küldése és a fájlok tárolása költségekkel járhat.

### OpenAI-modellek

A tanfolyam ügynökkódmintái úgy vannak beállítva, hogy OpenAI-modelleket használjanak a következőn keresztül: [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Kövesse a [A Microsoft Foundry-erőforrások beállítása](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) üzembe helyezéséhez `gpt-5.1` csevegéshez. Kódolási kérésekhez ugyanabban a projektben helyezze üzembe a következőt is: `gpt-5-codex` Jegyezze fel a **üzembehelyezési neveket**, amelyeknek nem kell megegyezniük a modellnevekkel.

### Microsoft Agent Framework

Ahogy korábban említettük, a [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) keretrendszert fogjuk használni az AI-ügynökeink létrehozására és vezénylésére is.

A tároló gyökérkönyvtárából hozzon létre egy virtuális környezetet a következővel: **Python 3.12 vagy újabb** verzióval, majd aktiválja. Ezután telepítse a tanfolyam rögzített csomagverzióit:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Hitelesítés az Azure-ban

Az ügynökök az Azure CLI hitelesítő adataival hitelesítik magukat a Microsoft Foundryban
(`AzureCliCredential`), ezért minden minta futtatása előtt be kell jelentkeznie:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Győződjön meg arról, hogy fiókja rendelkezik a **Foundry User** szerepkörrel a Foundry-projektben, hogy ügynököket hozhasson létre
és tesztelhessen. Ezt a szerepkört korábban így hívták: **Azure AI User**; a szerepkör-azonosítója és alapvető
engedélyei nem változtak. Lásd a [Foundry szerepköralapú hozzáférés-vezérlését](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ha az átnevezés bevezetése során a portál még a régi nevet jeleníti meg.

### A .env változóinak beállítása

A tanfolyam kódmintáinak futtatásához létre kell hoznia egy `.env` fájlt a projekt gyökérkönyvtárában. 

Ennek megkönnyítéséhez másolja be a mellékelt `.env.example` fájlt:

```bash
cp .env.example .env
``` 

Töltse ki ezeket az üzembehelyezési beállításokat:

| Változó | Mi ez? | Hol található? |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | A Foundry **projekt** végpontja, amelynek végződése `/api/projects/<project>` | Foundry-portál → a projektje → **Áttekintés** → *Végpontok* |
| `FOUNDRY_MODEL` | Az ügynökök által használt modell üzembehelyezési neve (például `gpt-5.1`) | Foundry-portál → **Modellek és végpontok** |
| `FOUNDRY_CODING_MODEL` | A kódoláshoz használt üzembe helyezés (alapértelmezés szerint `gpt-5-codex`) | Ugyanaz a projekt → **Modellek és végpontok** |

### Alkalmazotti vektortár létrehozása

Az alkalmazotti ügynök, az átadási munkafolyamat és a 3. lecke egy olyan alkalmazotti címtárban keres, amely a következőben található:
Microsoft Foundry **vektortár**. Hozza létre egyszer, majd másolja be a megjelenített azonosítót a `.env`
fájlba `VECTOR_STORE_ID` (a tároló gyökérkönyvtárából futtassa, hogy megtalálja a `.env`):

```bash
python setup_vector_store.py
```

Mindkét beállítási belépési pont ugyanazt tölti fel: [`data/employees.md`](../data/employees.md) egy új tárba; csak az egyiket futtassa. Ha saját tárfiókot használ, ellenőrizze a [fájlkeresési engedélyeket](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), többek között a **Storage Blob Data Contributor** szerepkört is a feltöltéshez.

### Minta futtatása

Minden ügynök a saját helyi DevUI-példányát futtatja. Például:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Nyissa meg a következőt: `http://localhost:8090`. Ha a DevUI bearer tokent kér, illessze be a **helyi DevUI-tokent** a terminálból, ne az Azure- vagy GitHub-hitelesítő adatait. Próbálja meg ezt: „Ki az AI Engineering Team vezetője?”, majd ellenőrizze a választ a következő alapján: [`data/employees.md`](../data/employees.md). Állítsa le a kiszolgálót a Ctrl+C billentyűkombinációval. Használja újra a vektortárat a 3. leckéhez; a tanfolyam befejezése után távolítsa el a projektből a tárat és a feltöltött fájlt.

## A lecke ügynökei

Minden minta önálló ügynök, amely a Microsoft Agent Frameworkkel készült. Együtt
valósítják meg az itt megtervezett forgatókönyveket: [1. lecke](../lesson-1-agent-design/README.md):

| Minta | Az 1. lecke forgatókönyve | Használt eszköz | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 1. forgatókönyv — Alkalmazottak keresése | A Foundry által üzemeltetett **fájlkeresés** vektortárban | 8090 |
| `task-recommendation-agent.py` | 2. forgatókönyv — Feladatjavaslat | **GitHub MCP** kiszolgáló (üzemeltetett MCP-eszköz) | 8095 |
| `azure-learning-agent.py` | 3. forgatókönyv — Kódolási asszisztens (kutatás) | **Microsoft Learn MCP** kiszolgáló (üzemeltetett MCP-eszköz) | 8092 |
| `coding-agent.py` | 3. forgatókönyv — Kódolási asszisztens (kód) | Közvetlenül a kódolási modellt használja; nincs Code Interpreter-eszköz | 8093 |
| `learning-recommendation-agent.py` | Támogató ügynök | Learn MCP + következtetés | 8091 |
| `agent-orchestration.py` | Az emberekkel, tanulással és kódolással kapcsolatos kérdéseket irányítja (nem hívja meg a GitHubot) | Többügynökös **átadás** vezénylés | 8094 |

Az átadás kipróbálásához indítsa el a következőt: `python lesson-2-agent-development/agent-orchestration.py` és nyissa meg a 8094-es portot. Kérje ezt: „Mutass egy Python-példát HTTP-triggerű Azure-függvényre.” Figyelje meg, ahogy a triázs átadja a kérést a tanulási ügynöknek dokumentációért, majd a kódoló ügynöknek egy kódrészletért. A létrehozott kódot futtatás előtt ellenőrizze.

> **Megjegyzés a Feladatjavasló ügynökről.** `task-recommendation-agent.py` szüksége van egy
> `GITHUB_PERSONAL_ACCESS_TOKEN` a következőben: `.env` (hozzon létre egyet itt:
> <https://github.com/settings/personal-access-tokens/new>). A megadott tárolóban egy fejlesztő legutóbbi
> GitHub-commitesét és nyitott issue-it olvassa be. Használjon rövid élettartamú, részletes jogosultságú
> csak olvasási jogú tokent, amelynek **Contents** és **Issues** hozzáférése csak a kívánt tárolókra terjed ki.
> Az ügynök a Foundryn keresztül továbbítja a tokent a GitHubnak. Ne illessze be a DevUI-ba.

Ha össze szeretné hasonlítani ezeket a folyamaton belüli ügynököket a Foundryban verziózott erőforrásokkal, folytassa a következőkkel: [mentett promptügynök- és Microsoft Copilot-harness-példák](./saved-agents/README.md). Ha azt szeretné, hogy a felhasználó gépelés helyett beszéljen az ügynökkel, tekintse meg ezt: [11. lecke: hangalapú ügynökök](../lesson-11-voice-agents/README.md).

## Források

- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot-harness használata promptügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot-harness bejelentése és az üzemeltetett ügynökök rugalmassága](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot-harness által működtetett ügynökök a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklaratív és egyéni motorú ügynökök összehasonlítása a Microsoft 365 Copilothoz](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrációja a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Szerepköralapú hozzáférés-vezérlés a Microsoft Foundryban](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->