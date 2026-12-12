# 4. lecke: Ügynök üzembe helyezése Microsoft Foundry hosted agents és ChatKit segítségével

Ez a lecke bemutatja, hogyan helyezhetünk üzembe egy eszközöket használó ügynököt a Microsoft Foundryban hosztolt ügynökként, és hogyan hozhatunk létre ChatKit-alapú felhasználói felületet a használatához.

## Architektúra

A hosztolt ügynök egy **egyetlen `DevOnboardingAgent`** (futtatási környezet: `gpt-5.1`) amely a fejlesztők beléptetésével kapcsolatos kérdésekre válaszol két hosztolt eszköz segítségével: az egyik a **File Search** eszköz, amely az alkalmazotti címtár vektortárában keres, a másik pedig a **Microsoft Learn MCP** eszköz. A ChatKit React felhasználói felület egy FastAPI háttérrendszerrel kommunikál, amely a Foundry **Responses API**.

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

1. **Microsoft Foundry-projekt** egy olyan régióban, amely támogatja a hosztolt ügynököket és a használt eszközöket
   (A kurzus példája a North Central US régiót használja; ellenőrizze az [aktuális rendelkezésre állást](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** hitelesítve (`az login`)
3. **Azure Developer CLI** (`azd`) a Microsoft Foundry bővítménnyel az ajánlott üzembe helyezéshez
4. **Python 3.13** a hosztolt futtatókörnyezethez (A ChatKit a Python 3.12-t is támogatja), valamint **Node.js 22.12+** a Vite-hoz
5. Egy `gpt-5.1` telepítés és egy alkalmazotti címtárat tartalmazó vektortár **ugyanabban a projektben**. Szükség esetén használja a [kurzus vektortár-beállító szkriptjét](../../../setup_vector_store.py) a beállításhoz.
6. A **Foundry Project Manager** szerepkör az üzembe helyezéshez, valamint megfelelő modell- és eszközhozzáférés az ügynök identitása számára. Lásd: [hosztolt ügynökök jogosultságai](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Gyors kezdés

> **Miért hosztolt ügynök?** A promptügynök lehetővé teszi, hogy a Foundry egy modellből, utasításokból
> és támogatott eszközökből álló konfigurációt futtasson; a hosztolt ügynök a saját kódját és keretrendszerét futtatja.
> Ebben a kurzusban a Microsoft Agent Framework vezérlése, a függőségek és a későbbi
> feladatátadások a saját kezelésünkben maradnak, míg a hosztolást a Foundry kezeli.
> Az alábbi üzembe helyezés egyetlen, eszközöket használó beléptetési ügynökkel indul, nem a 2–3. lecke teljes,
> több ügynökös munkafolyamatával.
> Tekintse át újra az [Ügynöktípus kiválasztása az 1. leckében](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> című részt, mielőtt futtatókörnyezetet választ a saját feladatához.

### 1. Környezeti változók beállítása

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. A hosztolt ügynök üzembe helyezése

**A lehetőség: A forrás üzembe helyezése ezzel: `azd` (ajánlott; nem szükséges Docker vagy rendszerleíró adatbázis).** Kezdje itt:
`lesson-4-agentdeployment`. A jegyzék a meglévő projektet és modellt használja; ne hozzon létre
új projektet kizárólag a példa futtatásához. Az `azd` 1.40.2 verziójával és a `azure.ai.agents` 1.3.1
bővítménnyel egy nem interaktív Python-projektváz alapértelmezés szerint kódalapú üzembe helyezést használ. Itt a sablon
már ezt választja: a `codeConfiguration` a Python 3.13-at adja meg, az `main.py`. `azd deploy` pedig feltölti
a forrást távoli buildeléshez; **nem** buildeli a mellette lévő Dockerfile-t. A szolgáltatás
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) kizárja a feltöltésből a virtuális környezetet, a `.env` fájlokat és
egyéb helyi elemeket. Az üzembe helyezés és a meghívások költségekkel járhatnak.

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

Használjon új célkönyvtárat ehhez: `init`; a későbbi `azd` parancsokat ebben az inicializált másolatban futtassa, és az ügynököt is itt
módosítsa. A projekt **erőforrás-azonosítóját** használja ehhez: `--project-id`, ne a HTTPS API-végpontját.
Az üzembe helyezés a `azd` környezetet olvassa be, **nem** a lecke `.env`fájlját. A Foundry biztosítja a `FOUNDRY_PROJECT_ENDPOINT`;
értékét, a jegyzék pedig a modell és a vektortár értékeit. Várja meg, amíg a verzió állapota
**active**, lesz, majd állítsa be a `HOSTED_AGENT_NAME` értékét a lecke `.env` fájljában az **üzembe helyezett ügynök nevére**
innen: `show`. Ha valaki más ügynöknevét használja, annak az ügynöknek egy új verzióját hozza létre.
A végpont, a munkamenetfájlok és a naplók vizsgálatáról lásd: [Üzembe helyezett hosztolt
ügynök működtetése](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Lásd még: [hosztolás az Agent Frameworkkel](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**B lehetőség: Saját Linux-konténer regisztrálása.** Használjon meglévő rendszerleíró adatbázist. Feltöltési jogosultságra van szüksége,
a Foundry-projekt felügyelt identitásának pedig **AcrPull** (vagy **Container Registry Repository
Reader** szerepkörre egy ABAC-kompatibilis rendszerleíró adatbázisban). Lásd: [konténerkövetelmények és jogosultságok](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Állítsa be a `IMAGE_URI` értékét a lecke `.env` fájljában a rendszerleíró adatbázis bejelentkezési kiszolgálójára, az adattárra és egy egyedi címkére.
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

A Foundry minden regisztrált verziót automatikusan kiépít. Az opcionális [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
csak egy ACR-t és egy erőforráscsoportot hoz létre; nem konfigurálja a Foundryt, és nem rendel hozzá rendszerleíróadatbázis-szerepköröket.

### 3. A ChatKit háttérrendszer indítása

Egy **új terminálban az adattár gyökérkönyvtárában**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

A kiszolgáló betölti a `../.env`fájlt. Keresse fel a `http://127.0.0.1:8001/health` címet a helyi készenléti állapot ellenőrzéséhez
a Foundry meghívása nélkül. Üzenet küldésekor a rendszer az Ön fejlesztői identitását és a megnevezett ügynök alapértelmezett kiadását
használja. A ChatKit saját helyi SQLite-átiratot tart fenn, és minden fordulóban elküldi
a legutóbbi üzeneteket.

### 4. A ChatKit felhasználói felület indítása

Egy másik **új terminálban az adattár gyökérkönyvtárában**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Nyissa meg: `http://localhost:3000`. A Vite a `/chatkit` kéréseit ide továbbítja: `127.0.0.1:8001`; ha módosítja a
háttérrendszer portját, állítsa be ezt: `BACKEND_URL` a Vite indításakor. Mindkét kiszolgáló **egyetlen felhasználóra tervezett helyi bemutató**.
Ne tegye elérhetővé a proxyt vagy a háttérrendszert más felhasználók számára. Éles környezetben hitelesítésre, felhasználóspecifikus
tárolókörnyezetre, azonos eredetű `/chatkit` útvonalra és a felhasználói felület buildelésekor regisztrált nyilvános `VITE_CHATKIT_API_DOMAIN_KEY`
azonosítóra van szükség. A böngészőnek az OpenAI ChatKit CDN-hez is hozzá kell férnie.

### 5. Az alkalmazás tesztelése

Nyissa meg ezt: `http://localhost:3000` a böngészőben, és próbálja ki ezeket a kérdéseket:

**Alkalmazottak keresése:**
- „Új vagyok itt!! Dolgozott már valaki a Microsoftnál?”
- „Kinek van tapasztalata az Azure Functions használatában?”

**Tanulási erőforrások:**
- „Készíts tanulási tervet a Kuberneteshez”
- „Milyen tanúsítványokat érdemes megszereznem a felhőarchitektúrához?”

**Segítség a programozáshoz:**
- „Segíts Python-kódot írni a CosmosDB-hez való csatlakozáshoz”
- „Mutasd meg, hogyan hozhatok létre Azure Functiont”

**Két eszközt érintő kérdések:**
- „Felhőmérnökként kezdek dolgozni. Kikkel érdemes kapcsolatba lépnem, és mit tanuljak?”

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

A hosztolt ügynök **egyetlen ügynök** (`DevOnboardingAgent`, amelynek definíciója itt található: `hosted-agent/main.py`) és amely a beléptetés három területét kezeli. Külön alügynökök vezérlése helyett az egyes képességeket eszközként teszi elérhetővé (vagy közvetlenül a modellre támaszkodik):

| Képesség | Kezelés módja | Eszköz |
|-----------|------------------|------|
| **Alkalmazottak keresése és kapcsolatfelvétel** | Foundry által hosztolt File Search az alkalmazotti címtár vektortárában | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Tanulás és képzés** | Microsoft Learn MCP-kiszolgáló (hosztolt MCP-eszköz) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Programozási segítség** | Közvetlenül a `gpt-5.1` modell kezeli, külső eszköz nélkül | — |

Az ügynök ezzel jön létre: `Agent(client=client, ...)` és a 8088-as porton érhető el ezzel:
`ResponsesHostServer(agent).run()`. A gazdaadapter kezeli a Responses-előzményeket; a belső modell
kliense nem tárol külön, duplikált átiratot.

> **Tervezési megjegyzés.** A lecke korábbi változatai `HandoffBuilder` több ügynökös munkafolyamatot használtak (Triage → specialisták). A mellékelt ügynök egyetlen, eszközöket használó ügynök, amelyet egyszerűbb üzembe helyezni és átlátni a beléptetési kérdések és válaszok esetén. A több ügynök vezérlésére és a feladatátadásokra a 2. és a 3. leckében talál példát.

## A hosztolt ügynök füsttesztelése (CI-kapu)

A hosztolt ügynök „sikeres” üzembe helyezése csak azt bizonyítja, hogy a vezérlősík elfogadta a
definíciót; azt **nem** bizonyítja, hogy az ügynök ténylegesen válaszol. Egy hiányzó függőség,
hibás modellirányítás vagy lejárt kapcsolat miatt az ügynök állapota megfelelő lehet, miközben nem válaszol.

A leckéhez tartozik egy egyszerű **füstteszt** amely gyors és olcsó, üzembe helyezés utáni
ellenőrzési kapuként szolgál. Az [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action használatával POST-kérésekben promptokat küld az ügynök Foundry **Responses** végpontjára,
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
és ellenőrzi a visszakapott szöveget. Másodpercek alatt észleli a hibás üzembe helyezéseket, a hitelesítési regressziókat,
a rendszerprompt elcsúszását és a beszélgetési szálak hibáit.

> A füsttesztek **nem** helyettesítik a teljes körű kiértékeléseket a
> [3. leckében](../lesson-3-agent-evals/README.md) — hanem kiegészítik azokat. A füsttesztek
> erre válaszolnak: *"elérhető-e az ügynök, válaszol-e, és követi-e az alapvető promptelvárásokat?"*;
> a kiértékelések pedig erre: *"mennyire jó a válasz?"*. Futtassa az olcsó ellenőrzést minden üzembe helyezéskor.

### Mit tesztelünk

A katalógus itt található: [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
és az ügynök három területét, valamint a promptkövetést és a többfordulós beszélgetéskezelést teszteli:

| Teszt | Mit ellenőriz |
|------|------------------|
| `reachability` | Az ügynök nem üres, a témához kapcsolódó szöveggel válaszol |
| `employee-search` | A fájlkeresési terület megfelelő `200` (a válasz az adatoktól függ) |
| `learning-path` | A tanulási terület megismétli a témát, és tanulási útvonal jellegű választ ad |
| `coding-assistance` | A programozási terület kód jellegű Python-választ ad |
| `prompt-adherence-offtopic` | A válasz elkerüli a konkrét süteményrecept-kifejezéseket; ez közvetett ellenőrzés, nem minőségértékelés |
| `threading-turn-1/2` | A beszélgetés állapota megmarad a fordulók között ennek segítségével: `previous_response_id` |

### Futtatás CI-ben

A [Foundry kurzus validálási munkafolyamata](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure-fiók nélkül ellenőrzi a Python működését, a felhasználói felület buildelését, az üzembe helyezési csomagolást és a dokumentációt.
A helyi parancsokhoz lásd: [A példák validálása](../README.md#validate-the-samples) című részt.
Az Azure-hoz kapcsolódó füstteszt külön fut: az Actions felületén válassza a **Foundry course validation → Run
workflow** lehetőséget ezen: `main`, válassza ki ezt: `hosted` és adjon meg egy meglévő ügynököt. A teszt díjköteles promptokat küld;
erőforrásokat nem helyez üzembe.

Állítsa be az alábbi adattárbeli **változókat** és **titkos kulcsokat** a füsttesztfeladathoz:

| Típus | Név | Érték |
|------|------|-------|
| Változó | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Változó | `HOSTED_AGENT_NAME` | Az üzembe helyezett ügynök neve (például `dev-onboarding` — egyeznie kell az üzembe helyezett ügynök nevével) |
| Titkos kulcs | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC összevont identitás ehhez: `azure/login` |

A futtató identitásának szüksége van a **Foundry User** szerepkörre **Foundry-projekt hatókörében** a példa
Responses- és beszélgetési műveleteihez. Ezt a szerepkört korábban **Azure AI User**;
néven hívták; szerepkör-azonosítója nem változott. Az átnevezés bevezetése során használja a szerepkör-azonosítót:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Futtatás helyben

Ugyanezt a katalógust feltöltés előtt is futtathatja. Szerezzen be egy adatsíkhoz tartozó, erre a hatókörre érvényes tokent:
`https://ai.azure.com/` és irányítsa a futtatót az üzembe helyezett ügynökre:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Kilépési kódok: `0` minden teszt sikeres, `1` egy ellenőrzés sikertelen, `2` futtatási hiba (hibás katalógus / token).

## Mit validáltunk

Ellenőrizve 2026. december 10-én egy ideiglenes Microsoft Foundry-projekttel és egy `gpt-5.1` telepítéssel.

| Lépés | Eredmény |
|------|--------|
| `setup_vector_store.py` megvárja az indexelést, majd az ügynök válaszol az alkalmazotti címtárral kapcsolatos kérdésekre | Élesben futtatva |
| Hosztolt ügynök helyi futtatása: címtáradatokon alapuló válasz és programozási válasz | Élesben futtatva |
| Az A lehetőség szerinti forrásalapú üzembe helyezés, `show`, `doctor`, két meghívás egy munkamenetben, amelyek felidézik az első fordulót | Élesben futtatva a `azure.ai.agents` bővítmény egy korábbi buildjével (beta.22) majd újra a `azd` 1.40.2 verziójával és ezzel: `azure.ai.agents` 1.3.1 |
| Füsttesztek itt: `hosted-agent/tests/smoke-tests.json` az üzembe helyezett ügynökön | Az első futtatás 7-ből 6 teszten ment át, mert az ügynök válaszolt egy témán kívüli kérésre. A hatókörre vonatkozó utasításokat itt: `main.py` szigorítottuk, majd az újrafuttatás mindkét eszközkészlettel 7-ből 7 teszten átment |
| ChatKit háttérrendszer az üzembe helyezett ügynökkel: streamelt válasz, beszélgetés visszajátszása újraindítás után | Élesben futtatva csak a bővítmény korábbi buildjével. A felhasználói felületet lebuildeltük, de böngészőben nem próbáltuk ki |
| `azd ai agent delete --force` | Élesben futtatva; az ügynököt és verzióit eltávolítottuk |
| Offline tesztek (`hosted-agent` 2, `chatkit-server` 4), konténerbuild és `/readiness` próba | A tesztek és a konténerbuild helyben sikeresen lefut; `/readiness` HTTP 200-at ad vissza, és a Docker állapot-ellenőrzése is sikeres. Ezek pull requestekhez beállított CI-ellenőrzések; az átírt munkafolyamat még nem futott le a GitHubon |

**Nem futott:** B lehetőség (`deploy.py` saját regisztrációs adatbázisba való feltöltés és a rendszerkép regisztrálása), a
kézi GitHub Actions smoke tesztfeladat és a GitHub által üzemeltetett CI-konténerbuild.

## Hibaelhárítás

### Az ügynök nem válaszol
- Ellenőrizze, hogy az üzemeltetett ügynök telepítve van-e és fut-e a Microsoft Foundryban
- Ellenőrizze, hogy a `HOSTED_AGENT_NAME` megfelel-e a telepítésének, és hogy egy kiadási verzió **aktív-e**

### Vektortároló-hibák
- Győződjön meg arról, hogy a `VECTOR_STORE_ID` megfelelően van beállítva
- Ellenőrizze, hogy a vektortároló tartalmazza-e az alkalmazotti adatokat

### Hitelesítési hibák
- Futtassa a `az login` hitelesítő adatok frissítéséhez
- Győződjön meg arról, hogy hozzáfér a Microsoft Foundry-projekthez

## Források

- [A Microsoft Foundry által üzemeltetett ügynökök](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit saját üzemeltetésű példák](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Microsoft Foundry-ügynökök smoke tesztelése GitHub Actions használatával (blogbejegyzés)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot harness használata promptügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot harness bejelentése és az üzemeltetett ügynökök ellenálló képessége](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot harness által működtetett ügynökök a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [A Microsoft 365 Copilot deklaratív és egyéni motorú ügynökeinek összehasonlítása](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrációja a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Szerepköralapú hozzáférés-vezérlés a Microsoft Foundryban](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Következő lépések

Egy **dedikált tesztügynök**, futtatásához `azd ai agent show --output json` az inicializált másolatban
futtatás előtt erősítse meg a nevét `azd ai agent delete --force`. Ez törli **az összes verziót**
és megszünteti az ügynök munkameneteit. Távolítsa el a tesztbeszélgetéseket, az alkalmazotti címtár
vektortárolóját **és a külön feltöltött forrásfájlját** csak akkor, ha ehhez a gyakorlathoz hozta létre őket.
Távolítsa el az Ön által létrehozott képeket. Dedikált labor
erőforráscsoportot csak akkor töröljön, ha meggyőződött arról, hogy az nem tartalmaz megosztott projekteket, modelleket vagy adatokat. Állítsa le a
helyi kiszolgálókat, és törölje `chatkit-server/chatkit_onboarding.db` ha már nincs szüksége az átiratára.

Az ügynöke a Microsoft által felügyelt infrastruktúrán fut. Ha vállalati éles környezetben szeretné használni —
az adatok tárolási helyének szabályozásával (az adatszuverenitás, a privát hálózatkezelés és a saját Azure
Cosmos DB / Storage / AI Search) használatával, valamint az eszközeinek szabályozásával — folytassa itt:
**[5. lecke: Éles környezetben futó üzemeltetett ügynökök](../lesson-5-hosted-agents-production/README.md)**, amely
elmagyarázza a lényeges különbséget a **Hosted Agents** és a **Capability Hosts**.

Az ügynök üzembe helyezése után azt is [ütemezetten, rutinokkal futtathatja](../lesson-10-routines/README.md)
(előzetes verzió) és [éles környezetben felügyelheti](../lesson-12-production-monitoring/README.md).
Ha smoke tesztekkel és kiértékelésekkel szeretné ellenőrizni a módosításokat, majd előléptetni egy tesztelt verziót, tekintse meg ezt:
[13. lecke: CI/CD ügynökökhöz](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->