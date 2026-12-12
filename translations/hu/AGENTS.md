# AGENTS.md

Útmutató AI kódoló ügynököknek (és emberi közreműködőknek), akik ebben a tárházban dolgoznak. Ha Ön egy
automatizált ügynök, amely itt módosításokat végez, először olvassa el ezt a fájlt, és kövesse az útmutatót.

## Mi ez a tárház

**AI ügynökök felépítése nulláról a gyártásig** egy Microsoft tanfolyam. Megtanítja a fejlesztőknek,
hogyan tervezzék meg, építsék, értékeljék, telepítsék és üzemeltessék az AI ügynököket a **Microsoft Foundry** platformon a
**Microsoft Agent Framework (MAF)** használatával. A tartalom leckék sorozataként van rendszerezve, mindegyikhez tartozik egy
`README.md` és futtatható Python példák.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Fő dokumentumok: `README.md` (innen kezdje), `MIGRATION-GUIDE.md` (SDK migrációs részletek), `CHANGELOG.md`.

## Aranyszabályok

1. **Soha ne véglegesíts titkokat.** Csak `*.env.example` fájlok követhetők nyomon; a valódi `.env` fájlok
   figyelmen kívül maradnak a Gitben. Ne rögzíts végpontokat, kulcsokat, tokeneket vagy kapcsolati karakterláncokat a mintákban vagy a dokumentációban.
2. **Ne módosítsd `translations/` vagy `translated_images/`.** Ezeket automatikusan állítja elő egy
   fordítási GitHub Action. Soha ne szerkeszd őket kézzel; a forrás módosításait kizárólag a lecke legfelső szintű
   fájljaiban végezd el.
3. **Nincsenek elavult modellek.** Használd a **`gpt-5.1`** csevegési/kiértékeléshez, a **`gpt-5-codex`** kódoláshoz.
   Ne **vezess** be `gpt-4o`, `gpt-4.1`, és egyetlen kivezetett modellt se használj; ne használd a *GitHub Models szolgáltatást*
   (2026. július 30-án kivezették) — minden modellt a Microsoft Foundry szolgál ki. A modelleket a
   [Learn által közzétett ütemezés szerint vezetik ki](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026. december 10-i állapot szerint, `gpt-5-codex` 2027. március 17-én vezetik ki, a `gpt-5.1` pedig 2027. július 13-án. A heti
   `check_model_lifecycle.py` futtatás 180 nappal korábban figyelmeztet, és 60 nappal korábban hibával leáll. Ilyenkor telepítsd a
   helyettesítő modellt, módosítsd az alapértelmezéseket, `.env.example` fájlokat `azure.yaml` és a dokumentációt együtt, majd az egyesítés előtt ismételd meg a leckék élő ellenőrzéseit.
   a leckék élő ellenőrzéseit az egyesítés előtt.
4. **Használd az aktuális SDK-felületet.** A minták az Agent Framework komponenscsomagjait használják, amelyek verziója a `requirements.txt`
   a `FoundryChatClient` és a **Responses API-t**. Ne vezesd vissza a régebbi
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mintákat.
5. **Használj naprakész terminológiát**: *Microsoft Foundry* (ne „Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosztolt ügynökök*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosztolt MCP*, *A2A*,
   *saját AKS-fürtödön futó hosztolt ügynök (BYO AKS, előzetes verzió)*.

## Beállítás

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # a példák hitelesítése a fejlesztői azonosítójával
cp .env.example .env         # majd töltse ki a Foundry projekt végpontját + modellt
```

Követelmények: **Python 3.12+**, az **Azure CLI**, és hozzáférés egy **Microsoft Foundry** projekthez
ahol telepítve van egy GPT-5-sorozatú modell. Minden lecke README fájlja felsorolja a saját előfeltételeit és az
igényelt környezeti változókat (lásd a lecke szintű `.env.example` fájlokat, ahol vannak).

## Példák futtatása

A legtöbb lecke-2 példány helyi **DevUI**-t indít dedikált porton (például 8090–8096); a lecke 7 A2A
szervere a 9000-es porton hallgat. Ellenőrizze az adott példa docstringjét/README-jét a pontos parancsért
és portért. Mivel a példák élő Foundry végpontokat hívnak, szükségük van érvényes `.env` fájlra és `az login`-ra.

## Változtatások ellenőrzése

Használd a [README-ben található validációs parancsokat](./README.md#validate-the-samples).
Futtass minden Python-szerződésteszt-csomagot a hozzá tartozó környezetben `requirements.txt`.

- **Statikus ellenőrzés (a commit előtt sikeresen le kell futnia):** minden mintát bájtkódra fordít.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShellben:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-hivatkozások:** A CI a lychee használatával ellenőrzi az összes forrás-Markdown-fájlt. Ellenőrizd offline a helyi horgonyokat
  és a nyilvános hivatkozásokat a `.github/lychee.toml`.
- **Offline szerződéses tesztek:** `tests/test_repository_contracts.py` sikertelenné teszik a buildet, ha egy azd
  `azure.yaml` hiányzó projektre, belépési pontra vagy Dockerfile-ra mutat, illetve olyan változót olvas be, amelyet egyetlen README sem
  `.env.example` dokumentál, vagy ha egy tesztcsomag hiányzik a CI-mátrixból. A forrásokban ezenkívül megkeresi a
  kivezetett modelleket, örökölt klienseket, GitHub Models-végpontokat, valamint élő azonosítókat vagy titkokat. Az üzenetei
  megnevezik a fájlt és a szabályt, de soha nem a talált értéket.
- **azd-definíciók és dokumentált parancsok:** a `manifests` CI-feladat telepíti az azd-bővítményeket, amelyek szerepelnek
  a `.github/azd-extensions.txt`, és futtatja `azd ai agent doctor --local-only` minden olyan `azure.yaml` amelyet
  megtalál, majd futtatja a `python .github/scripts/check_azd_docs.py`, amely ellenőrzi a Markdown-példákat és
  a GitHub Actions `run:` blokkokban `azd` azokat a parancsokat, alparancsokat és kapcsolókat, amelyek hiányoznak a telepített
  CLI-t. A pull requestek a rögzített azd- és
  bővítményverziókat használják; a heti ütemezés a legújabb kiadást is futtatja (`azd ext install
  microsoft.foundry`), így egy upstream változás még azelőtt megjelenik ott, hogy eljutna a tanulókhoz. Helyezd
  `docs-check: skip` a kódrészlet előtti sorba, hogy felmentést adj egy kivezetett parancs szándékos példájára.
  Helyben telepítsd ugyanazokat a bővítményeket, majd futtasd a szkriptet a repository gyökérkönyvtárából.
- **Modell-életciklus:** a heti ütemezés szerint és manuális futtatásokkor (nem pull requesteknél, mert beolvassa a
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` megkeresi az összes modellnevet, amelyet a
  források használnak, és összeveti a Learn kivezetési ütemtervével. 180 nappal a kivezetés előtt figyelmeztet, és hibát jelez
  60 nappal előtte, illetve amint egy modellt kivezetnek. A kurzus által tiltott modelleket figyelmen kívül hagyja.
- **Füstteszt:** `.github/workflows/smoke-test-hosted-agent.yml` meghívhat egy meglévő, hosztolt,
  alapértelmezett promptot vagy felügyelt harness-telepítést (`workflow_dispatch` a `main`, OIDC).
  A PR-ellenőrzésekhez nincs szükség Azure-hitelesítő adatokra vagy telepítésekre. Az AKS-üzemeltetési lecke
  ((8. lecke)) csak offline van lefedve: egységtesztekkel és `azd ai agent doctor --local-only`.

A CI automatikusan felderíti `.py` fájlokat és `azure.yaml` definíciókat, így az új minták lefedettek lesznek anélkül, hogy módosítanánk
a munkafolyamatot. Egy új tesztcsomag (egy `tests/` mappa, amely egy `requirements.txt`) egy bejegyzést igényel a
`python-samples` mátrixba; a szerződéses teszt meghiúsul, amíg hozzá nem adják. Ne véglegesíts olyan kódot, amely hibát okoz
`py_compile`.

## Commit szokások

- Írjon fókuszált commitokat világos, felszólító üzenettel.
- Tartalmazza a co-author záradékot az ügynök által segített commitokon:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Ne commitáljon generált cache-eket, virtuális környezeteket vagy `.env` fájlokat (mind git-figyeltlen).

## Hol végezzen konkrét változtatásokat

| Változás | Hely |
|--------|----------|
| A kurzus narratívája / leckeszöveg | `lesson-*/README.md` (csak forrásként — soha `translations/`) |
| Futtatható kód | `lesson-*/**.py`, `setup_vector_store.py` |
| Függőségek | `requirements.txt` fájlok (a verziókat rögzítve kell tartani). A Dependabot hetente csoportosított frissítéseket nyit meg; csak akkor vond össze őket, ha a kurzus ellenőrzési munkafolyamata sikeresen lefut |
| Környezeti változók dokumentációja | `.env.example`, leckeszintű `.env.example` |
| CI / statikus ellenőrzési kapu | `.github/workflows/` |
| Kurzusokhoz tartozó készségek AI-asszisztensek számára | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->