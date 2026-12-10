# 2. lecke: Ügynökfejlesztés

Üdvözlünk a „MI-ügynök építése az alapoktól az éles üzemig” kurzus második leckéjében!

Ebben a leckében a következőkről lesz szó:

- MI-ügynökeink létrehozásához használt eszközök
  
- Fejlesztői erőforrásaink beállítási útmutatója

- Az MI-ügynökök fejlesztésének bevált gyakorlatai
  
- Az MI-ügynökeink létrehozásához szükséges kód áttekintése
  
Kezdjük azoknak az eszközöknek az áttekintésével, amelyekkel létrehozzuk MI-ügynökeinket.

## Eszközök és beállítási útmutató

### Microsoft Foundry

A nagy nyelvi modellekhez (LLM-ek) való hozzáféréshez a következőt fogjuk használni: [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry). A Foundry használata költségekkel jár, ezért ha még nincs hozzáférésed, mindenképpen kövesd a fiók beállítására vonatkozó útmutatást.

### OpenAI-modellek

A kurzusban található ügynökkód-példák OpenAI-modellek használatára vannak beállítva a következőn keresztül: [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

Ebből az útmutatóból megtudhatod, hogyan helyezhetsz üzembe modellt a Foundry használatával: [Microsoft Foundry-modellek üzembe helyezése a Foundry portálon](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

Válassz egy GPT-5 sorozatú modellt (például `gpt-5.1`) a kurzushoz. Kerüld az olyan kivezetett modelleket, mint a GPT-4o és a GPT-4.1, amelyek életciklusa 2026-ban ér véget.

### Microsoft Agent Framework

Ahogy korábban említettük, a [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) keretrendszert fogjuk használni MI-ügynökeink létrehozására és összehangolására is.

Szükséged lesz a **Python 3.12-es vagy újabb verziójára**. A Microsoft Agent Framework és a többi szükséges csomag telepítéséhez futtasd a következő parancsot a projekt gyökérkönyvtárában:

```bash
pip install -r requirements.txt
```

### Hitelesítés az Azure-ban

Az ügynökök az Azure CLI hitelesítő adataid használatával hitelesítik magukat a Microsoft Foundryban
(`AzureCliCredential`), ezért bármelyik példa futtatása előtt be kell jelentkezned:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Győződj meg arról, hogy a fiókod rendelkezik a következő szerepkörrel: **Azure AI User** szerepkörrel (vagy azzal egyenértékű szerepkörrel) a Foundry
projektben, hogy meghívhassa a modell- és ügynök-API-kat.

### .env-változók beállítása

A kurzusban található kódpéldák futtatásához létre kell hoznod egy `.env` fájlt a projekt gyökérkönyvtárában. 

A folyamat megkönnyítéséhez másold le a mellékelt `.env.example` fájlt:

```bash
cp .env.example .env
``` 

Ezután töltsd ki azt a két változót, amelyet az ügynökök beolvasnak (az `FoundryChatClient` fájlt az ügynökök beolvassák
automatikusan):

| Változó | Mi ez? | Hol található? |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | A Foundry- **projekted** végpontja, amelynek végződése `/api/projects/<project>` | Foundry-portál → a projekted → **Áttekintés** → *Végpontok* |
| `FOUNDRY_MODEL` | Annak a modelltelepítésnek a neve, amelyen az ügynökeid futnak (például `gpt-5.1`) | Foundry-portál → **Modellek és végpontok** |

### Alkalmazotti vektortár létrehozása

Az egyik példa — az **alkalmazottkereső ügynök** — egy olyan alkalmazotti címtárban keres, amely egy
Microsoft Foundry **vektortárban**. Hozd létre egyszer, és másold a kiírt azonosítót a `.env`
fájlba a következő paranccsal: `VECTOR_STORE_ID` (a kódtár gyökérkönyvtárából futtasd, hogy megtalálja a `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### Példa futtatása

Mindegyik ügynök a saját helyi DevUI-felületét indítja el. Például:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Ezután nyisd meg a kiírt `http://localhost:<port>` URL-t a böngésződben, hogy cseveghess az ügynökkel.

## A lecke ügynökei

Mindegyik példa a Microsoft Agent Frameworkkel készült, önálló ügynök. Együtt
valósítják meg az általad megtervezett forgatókönyveket az [1. leckében](../lesson-1-agent-design/README.md):

| Példa | Az 1. lecke forgatókönyve | Használt eszköz | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 1. forgatókönyv — Alkalmazottkeresés | A Foundry üzemelteti **fájlkeresés** egy vektortáron keresztül | 8090 |
| `task-recommendation-agent.py` | 2. forgatókönyv — Feladatjavaslat | **GitHub MCP** kiszolgáló (üzemeltetett MCP-eszköz) | 8095 |
| `azure-learning-agent.py` | 3. forgatókönyv — Kódasszisztens (kutatás) | **Microsoft Learn MCP** kiszolgáló (üzemeltetett MCP-eszköz) | 8092 |
| `coding-agent.py` | 3. forgatókönyv — Kódasszisztens (kód) | **Kódértelmező** | 8093 |
| `learning-recommendation-agent.py` | Támogató ügynök | Learn MCP + következtetés | 8091 |
| `agent-orchestration.py` | Összekapcsolja a forgatókönyveket | Többügynökös **átadás** összehangolás | 8094 |

> **Megjegyzés a Feladatjavasló ügynökről.** `task-recommendation-agent.py` szüksége van egy
> `GITHUB_PERSONAL_ACCESS_TOKEN` a `.env` (itt hozhatsz létre egyet:
> <https://github.com/settings/personal-access-tokens/new>). Beolvassa egy fejlesztő legutóbbi
> GitHub-tevékenységét, és 1–3 hozzá illő nyitott problémát javasol — pontosan az 2. forgatókönyvben megtervezett módon.
> Ez az egyetlen példa, amely meghívja a GitHubot; a többihez csak a Foundry-projektedre van szükség.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->