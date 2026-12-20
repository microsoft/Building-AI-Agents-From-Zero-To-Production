# 4. lecke: Ügynök telepítése Microsoft Foundry által hosztolt ügynökökkel és ChatKittel

Ez a lecke bemutatja, hogyan telepíthető egy eszközöket használó ügynök hosztolt ügynökként a Microsoft Foundryba, és hogyan hozható létre egy ChatKit-alapú frontend a használatához.

## Architektúra

A hosztolt ügynök egy **egyetlen `DevOnboardingAgent`** (futtatási környezet: `gpt-5.1`) amely a fejlesztők beilleszkedésével kapcsolatos kérdésekre válaszol két hosztolt eszköz segítségével: az alkalmazotti címtár vektortárán működő **File Search** eszközzel és a **Microsoft Learn MCP** eszközzel. Egy ChatKit React frontend egy FastAPI backenddel kommunikál, amely a Foundry felületén keresztül hívja meg az ügynököt: **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Előfeltételek

1. **Microsoft Foundry-projekt** olyan régióban, amely támogatja a hosztolt ügynököket és a használt eszközöket
   (A kurzus példája a North Central US régiót használja; ellenőrizze az [aktuális rendelkezésre állást](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** hitelesítve (`az login`)
3. **Azure Developer CLI** (`azd`) a Microsoft Foundry bővítménnyel az ajánlott telepítési módhoz
4. **Python 3.13** a hosztolt futtatókörnyezethez (A ChatKit a Python 3.12-t is támogatja), valamint **Node.js 22.12+** a Vite-hoz
5. Egy `gpt-5.1` telepítés és egy alkalmazotti címtárhoz tartozó vektortár **ugyanabban a projektben**. Szükség esetén használja a [kurzus vektortár-beállító szkriptjét](../../../setup_vector_store.py) .
6. A **Foundry Project Manager** szerepkör a telepítéshez, valamint megfelelő modell- és eszközhozzáférés az ügynök identitásának. Lásd: [hosztolt ügynökök jogosultságai](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Gyors útmutató

> **Miért hosztolt ügynököt használjunk?** A promptalapú ügynök esetén a Foundry egy modellből, utasításokból
> és támogatott eszközökből álló konfigurációt futtat; a hosztolt ügynök a saját kódját és keretrendszerét futtatja.
> Ebben a kurzusban a Microsoft Agent Framework-ös hangszerelés, a függőségek és a jövőbeli
> feladatátadások feletti felügyelet nálunk marad, míg a hosztolást a Foundry kezeli.
> Az alábbi telepítés egyetlen, eszközöket használó beilleszkedési ügynökkel indul, nem a 2–3. lecke teljes,
> több ügynökös munkafolyamatával.
> Tekintse át újra az [Ügynöktípus kiválasztása az 1. leckében](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> című részt, mielőtt futtatókörnyezetet választ a saját feladatához.

### 1. Környezeti változók beállítása

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. A hosztolt ügynök telepítése

**A lehetőség: A forrás telepítése ezzel: `azd` (ajánlott; nem szükséges Docker vagy regisztrációs adatbázis).** Innen induljon:
`lesson-4-agentdeployment`. A jegyzék a meglévő projektet és modellt használja; ne hozzon létre
új projektet csak a példa futtatásához. Az `azd` 1.40.2 és a `azure.ai.agents` 1.3.1
bővítmény használatakor a nem interaktívan létrehozott Python-projektváz alapértelmezés szerint kódtelepítést használ. Itt ezt már a sablon
kiválasztja: a `codeConfiguration` a Python 3.13-at adja meg, az `main.py`. `azd deploy` pedig feltölti
a forráskódot távoli buildhez; a szomszédos Dockerfile-t **nem** építi fel. A szolgáltatás
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) kizárja a feltöltésből a virtuális környezetet, a `.env` fájlokat és
az egyéb helyi melléktermékeket. A telepítés és a meghívások költségekkel járhatnak.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Használjon új célkönyvtárat ehhez: `init`; a későbbi `azd` parancsokat ebben az inicializált másolatban futtassa, és az ügynököt is
itt módosítsa. A projekt **erőforrás-azonosítóját** használja ehhez: `--project-id`, ne a HTTPS API-végpontját.
A telepítés a `azd` környezetét olvassa be, **nem** a lecke saját fájlját: `.env`. A Foundry injektálja ezt: `FOUNDRY_PROJECT_ENDPOINT`;
a jegyzék adja meg a modell és a vektortár értékeit. Várja meg, amíg a verzió állapota
**aktív**, lesz, majd állítsa be ezt: `HOSTED_AGENT_NAME` a lecke fájljában: `.env` erre: **a telepített ügynök neve**
innen: `show`. Ha valaki más ügynöknevét használja, annak az ügynöknek hoz létre új verziót.
A végpont, a munkamenetfájlok és a naplók vizsgálatához lásd: [Telepített hosztolt
ügynök üzemeltetése](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Lásd még: [hosztolás az Agent Framework segítségével](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**B lehetőség: Saját Linux-tároló regisztrálása.** Használjon meglévő regisztrációs adatbázist. Önnek feltöltési jogosultságra van szüksége,
a Foundry-projekt felügyelt identitásának pedig **AcrPull** (vagy **Container Registry Repository
Reader** szerepkörre egy ABAC-kompatibilis regisztrációs adatbázisban). Lásd: [tárolókövetelmények és jogosultságok](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Állítsa be ezt: `IMAGE_URI` a lecke fájljában: `.env` a regisztrációs adatbázis bejelentkezési kiszolgálójára, a tárolóra és egy egyedi címkére.
Innen: `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

A Foundry minden regisztrált verziót automatikusan üzembe helyez. Az opcionális [regisztrációs adatbázishoz tartozó Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
csak ACR-t és erőforráscsoportot hoz létre; nem konfigurálja a Foundryt, és nem rendel hozzá szerepköröket a regisztrációs adatbázishoz.

### 3. A ChatKit backend indítása

Egy **új terminálban a tár gyökérkönyvtárában**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

A kiszolgáló betölti ezt: `../.env`. Nyissa meg ezt: `http://127.0.0.1:8001/health` a helyi készenlét ellenőrzéséhez
a Foundry meghívása nélkül. Üzenet küldésekor a fejlesztői identitását és a megnevezett ügynök alapértelmezett kiadását
használja. A ChatKit saját helyi SQLite-átiratot tart fenn, és minden fordulóval elküldi
a legutóbbi üzeneteket.

### 4. A ChatKit frontend indítása

Egy másik **új terminálban a tár gyökérkönyvtárában**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Nyissa meg ezt: `http://localhost:3000`. A Vite proxyn keresztül továbbítja ezt: `/chatkit` ide: `127.0.0.1:8001`; ha módosítja a
backend portját, állítsa be ezt: `BACKEND_URL` a Vite indításakor. Mindkét kiszolgáló **egyetlen felhasználónak szánt helyi demó**.
A backend csak a pontosan megadott böngészőeredetről fogad `/chatkit` kéréseket:
`http://localhost:3000` a következő tartalomtípussal: `application/json` . A hiányzó,
`null`vagy eltérő Origin értékű kéréseket elutasítja, beleértve az eredet nélküli parancssori API-hívásokat is.
Ezek a böngészőkéréseken végzett ellenőrzések nem minősülnek hitelesítésnek.
Ne tegye elérhetővé a proxyt vagy a backendet más felhasználóknak. Éles környezetben hitelesítésre, felhasználóspecifikus
tárolási kontextusra, azonos eredetű `/chatkit` útvonalra és egy regisztrált nyilvános `VITE_CHATKIT_API_DOMAIN_KEY`
értékre van szükség a frontend buildelésekor. A böngészőnek az OpenAI ChatKit CDN-hez is hozzá kell férnie.

### 5. Az alkalmazás tesztelése

Nyissa meg ezt: `http://localhost:3000` a böngészőben, és próbálja ki ezeket a kérdéseket:

**Alkalmazottak keresése:**
- „Új vagyok itt! Dolgozott már valaki a Microsoftnál?”
- „Kinek van tapasztalata az Azure Functions használatában?”

**Tanulási források:**
- „Készíts tanulási útvonalat a Kuberneteshez”
- „Milyen tanúsítványokat érdemes megszereznem a felhőarchitektúra területén?”

**Segítség a kódoláshoz:**
- „Segíts Python-kódot írni a CosmosDB-hez való csatlakozáshoz”
- „Mutasd meg, hogyan hozhatok létre egy Azure Functiont”

**Két eszközt érintő kérdések:**
- „Most kezdek felhőmérnökként. Kikkel érdemes kapcsolatba lépnem, és mit érdemes megtanulnom?”

## A projekt felépítése

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## Az ügynök és eszközei

A hosztolt ügynök **egyetlen ügynök** (`DevOnboardingAgent`, definíciója itt található: `hosted-agent/main.py`) amely a beilleszkedés három területét kezeli. Ahelyett, hogy külön alügynököket hangszerelne, minden képességet eszközként tesz elérhetővé (vagy közvetlenül a modellre támaszkodik):

| Képesség | Kezelés módja | Eszköz |
|-----------|------------------|------|
| **Alkalmazottak keresése és kapcsolatépítés** | Foundry által hosztolt File Search az alkalmazotti címtár vektortárán | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Tanulás és képzés** | Microsoft Learn MCP-kiszolgáló (hosztolt MCP-eszköz) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Kódolási segítség** | Közvetlenül a `gpt-5.1` modell kezeli — nincs külső eszköz | — |

Az ügynök ezzel jön létre: `Agent(client=client, ...)` és a 8088-as porton működik ezzel:
`ResponsesHostServer(agent).run()`. A hosztadapter kezeli a Responses előzményeit; a belső modell
kliense nem tárol külön, ismétlődő átiratot.

> **Tervezési megjegyzés.** A lecke korábbi változatai `HandoffBuilder` több ügynökös munkafolyamatot használtak (besorolás → specialisták). A mellékelt ügynök egyetlen, eszközöket használó ügynök, amelyet egyszerűbb telepíteni és átlátni a beilleszkedési kérdések megválaszolásához. Több ügynök hangszerelésére és feladatátadására a 2. és 3. leckében talál példát.

## A hosztolt ügynök füsttesztje (CI-kapu)

Egy hosztolt ügynök „sikeres” telepítése csak azt bizonyítja, hogy a vezérlősík elfogadta
a definíciót — azt **nem** bizonyítja, hogy az ügynök valóban válaszol. Egy hiányzó függőség,
hibás modellirányítás vagy lejárt kapcsolat miatt az ügynök állapota sikeres lehet, miközben nem válaszol.

A leckéhez egy könnyű **füstteszt** tartozik, amely gyors és olcsó telepítés utáni
ellenőrzőkapuként szolgál. Az [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action segítségével POST-kérésekben promptokat küld az ügynök Foundry **Responses** végpontjára
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
és ellenőrzi a visszakapott szöveget. Másodpercek alatt kiszűri a hibás telepítéseket, a hitelesítési regressziókat,
a rendszerprompt nem kívánt változásait és a beszélgetésszálak hibáit.

> A füsttesztek **nem** helyettesítik a
> [3. lecke](../lesson-3-agent-evals/README.md) teljes körű kiértékeléseit, hanem kiegészítik azokat. A füsttesztek
> erre válaszolnak: *"elérhető-e az ügynök, válaszol-e, és követi-e a prompt alapvető elvárásait?"*;
> a kiértékelések pedig erre: *"mennyire jó a válasz?"*. Futtassa az olcsó ellenőrzést minden telepítéskor.

### Mit tesztelünk

A katalógus itt található: [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
és az ügynök három területét, valamint a prompt követését és a többfordulós beszélgetésszálakat vizsgálja:

| Teszt | Mit ellenőriz |
|------|------------------|
| `reachability` | Az ügynök nem üres, a témához kapcsolódó szöveggel válaszol |
| `employee-search` | A fájlkeresési terület megfelelő eredményt ad vissza: `200` (a válasz az adatoktól függ) |
| `learning-path` | A tanulási terület megismétli a témát, és tanulási útvonal jellegű választ ad |
| `coding-assistance` | A kódolási terület Python-kód formájú választ ad |
| `prompt-adherence-offtopic` | A válasz kerüli a meghatározott süteményrecept-kifejezéseket; ez helyettesítő ellenőrzés, nem minőségi kiértékelés |
| `threading-turn-1/2` | A beszélgetés állapota megmarad a fordulók között ennek segítségével: `previous_response_id` |

### Futtatás CI-ben

A [Foundry-kurzus ellenőrzési munkafolyamata](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure-fiók nélkül ellenőrzi a Python működését, a frontend buildjeit, a telepítési csomagolást és a
dokumentációt. A helyi parancsokat lásd: [A példák ellenőrzése](../README.md#validate-the-samples) .
Az Azure-hoz kapcsolódó füstteszt különálló: az Actions felületen válassza ezt: **Foundry course validation → Run
workflow** ezen: `main`, válassza ezt: `hosted` és irányítsa egy meglévő ügynökre. Számlázható promptokat küld;
erőforrásokat nem telepít.

Állítsa be a tár alábbi **változóit** és **titkos értékeit** a füsttesztfeladathoz:

| Típus | Név | Érték |
|------|------|-------|
| Változó | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Változó | `HOSTED_AGENT_NAME` | A telepített ügynök neve (pl. `dev-onboarding` — meg kell egyeznie a telepítéssel) |
| Titkos érték | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC összevont identitás ehhez: `azure/login` |

A futtató identitásának szüksége van a **Foundry User** szerepkörre **Foundry-projekt hatókörében** a példa
Responses- és beszélgetési műveleteihez. E szerepkör korábbi neve **Azure AI User**;
volt; szerepkör-azonosítója változatlan. Az átnevezés bevezetése alatt használja a szerepkör-azonosítót:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Helyi futtatás

Ugyanezt a katalógust feltöltés előtt is futtathatja. Szerezzen be egy adatsíkhoz tartozó tokent a következő hatókörrel:
`https://ai.azure.com/` és irányítsa a futtatót a telepítésére:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Kilépési kódok: `0` minden teszt sikeres, `1` egy ellenőrzés sikertelen, `2` futtatási hiba (hibás katalógus / token).

## Mi lett ellenőrizve

Ellenőrizve 2026. december 10-én egy ideiglenes Microsoft Foundry-projektben, amelyben volt egy `gpt-5.1` telepítés.

| Lépés | Eredmény |
|------|--------|
| `setup_vector_store.py` megvárja az indexelést, majd az ügynök válaszol az alkalmazotti címtárral kapcsolatos kérdésekre | Éles környezetben lefuttatva |
| Hosztolt ügynök helyi futtatása: címtáradatokon alapuló válasz és kódolási válasz | Éles környezetben lefuttatva |
| Az A lehetőség szerinti forrástelepítés, `show`, `doctor`, két meghívás egy munkamenetben, amelyek felidézik az első fordulót | Éles környezetben lefuttatva a `azure.ai.agents` bővítmény egy korábbi buildjével (beta.22) majd újra ezzel: `azd` 1.40.2 és `azure.ai.agents` 1.3.1 |
| Füsttesztesetek itt: `hosted-agent/tests/smoke-tests.json` a telepített ügynökkel szemben | Az első futtatás 7 tesztből 6-on ment át, mert az ügynök válaszolt egy témán kívüli kérésre. A hatókörre vonatkozó utasításokat itt: `main.py` szigorítottuk, majd az ismételt futtatás mindkét eszközlánccal mind a 7 teszten átment |
| A ChatKit háttérrendszer tesztelése az üzembe helyezett ügynökkel: adatfolyamban érkező válasz, beszélgetés visszajátszása újraindítás után | Csak a korábbi bővítményverzióval futtattuk élesben. A frontend elkészült, de böngészőben nem teszteltük |
| `azd ai agent delete --force` | Éles futtatás; az ügynököt és annak verzióit eltávolítottuk |
| Offline tesztek (`hosted-agent` 2, `chatkit-server` 4), konténer-összeállítás és `/readiness` ellenőrzés | A tesztek és a konténer-összeállítás helyben sikeres; `/readiness` HTTP 200-as választ ad, és a Docker állapotellenőrzése is sikeres. Ezek be vannak állítva pull requestekhez tartozó CI-ellenőrzésként; az átírt munkafolyamat még nem futott le a GitHubon |

**Nem futtattuk:** B lehetőség (`deploy.py` saját regisztrációs adatbázisba történő feltöltés és a kép regisztrálása), a
kézi GitHub Actions füstteszt-feladat és a GitHub által üzemeltetett CI-konténer-összeállítás.

## Hibaelhárítás

### Az ügynök nem válaszol
- Ellenőrizze, hogy az üzemeltetett ügynök üzembe van-e helyezve, és fut-e a Microsoft Foundryban
- Ellenőrizze, hogy a `HOSTED_AGENT_NAME` megfelel-e az üzembe helyezésnek, és hogy egy kiadási verzió **aktív-e**

### Vektortárral kapcsolatos hibák
- Győződjön meg arról, hogy a `VECTOR_STORE_ID` megfelelően van beállítva
- Ellenőrizze, hogy a vektortár tartalmazza-e az alkalmazottak adatait

### Hitelesítési hibák
- Futtassa a `az login` hitelesítő adatok frissítéséhez
- Győződjön meg róla, hogy hozzáfér a Microsoft Foundry-projekthez

## Források

- [A Microsoft Foundry üzemeltetett ügynökei](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit saját üzemeltetésű példák](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub-művelet](https://github.com/marketplace/actions/ai-smoke-test)
- [Microsoft Foundry-ügynökök füsttesztelése GitHub Actions használatával (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-ügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot harness használata prompt-ügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot harness bemutatása és az üzemeltetett ügynökök rugalmassága](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot harness által működtetett ügynökök a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [A deklaratív és az egyéni motorral működő ügynökök összehasonlítása a Microsoft 365 Copilotban](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrációja a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Szerepköralapú hozzáférés-vezérlés a Microsoft Foundryban](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Következő lépések

Egy **dedikált tesztügynök**, esetében futtassa `azd ai agent show --output json` az inicializált másolatban
és futtatás előtt erősítse meg a nevét `azd ai agent delete --force`. Ezzel törli **az összes verziót**
és megszünteti az ügynök munkameneteit. Távolítsa el a tesztbeszélgetéseket, az alkalmazotti címtár
vektártárát **és a külön feltöltött forrásfájlját** csak akkor, ha ezeket ehhez a gyakorlathoz hozta létre.
Távolítsa el az Ön által létrehozott képeket. Egy dedikált laboratóriumi
erőforráscsoportot csak akkor töröljön, ha meggyőződött róla, hogy nem tartalmaz megosztott projekteket, modelleket vagy adatokat. Állítsa le a
helyi kiszolgálókat, és törölje `chatkit-server/chatkit_onboarding.db` ha már nincs szüksége az átiratára.

Az ügynök a Microsoft által felügyelt infrastruktúrán fut. Ha vállalati éles környezetben szeretné használni —
az adatok helyének szabályozása (adatszuverenitás, privát hálózatkezelés, saját Azure-
Cosmos DB / Storage / AI Search) és az eszközeinek szabályozása — folytassa ezzel:
**[5. lecke: Éles környezetben üzemeltetett ügynökök](../lesson-5-hosted-agents-production/README.md)**, amely
elmagyarázza a lényeges különbséget a következők között: **üzemeltetett ügynökök** és **képességgazdák**.

Az ügynök üzembe helyezése után azt is [ütemezetten futtathatja rutinokkal](../lesson-10-routines/README.md)
(előzetes verzióban) és [éles környezetben is felügyelheti](../lesson-12-production-monitoring/README.md).
Ha a módosításokat füsttesztekkel és kiértékelésekkel szeretné ellenőrizni, majd egy tesztelt verziót előléptetni, lásd:
[13. lecke: CI/CD ügynökökhöz](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->