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

1. **Soha ne commitolj titkokat.** Csak `*.env.example` fájlokat követünk nyomon; a valódi `.env` fájlokat
   a Git figyelmen kívül hagyja. Ne adj meg rögzített végpontokat, kulcsokat, tokeneket vagy kapcsolati karakterláncokat a mintákban vagy a dokumentációban.
2. **Ne módosítsd `translations/` vagy `translated_images/`.** Ezeket automatikusan egy
   fordítási GitHub Action állítja elő. Soha ne szerkeszd őket kézzel; a forrás módosításait csak a legfelső szintű lecke
   fájljaiban végezd el.
3. **Ne használj elavult modelleket.** Használd a(z) **`gpt-5.1`** csevegéses/értékeléshez és a(z) **`gpt-5-codex`** kódoláshoz.
   Semmiképp **ne** vezess be `gpt-4o`, `gpt-4.1`, vagy bármely már kivezetett modellt, és ne használd a *GitHub Models*
   (2026. július 30-án kivezetve) — minden modell a Microsoft Foundryn keresztül érhető el. A modelleket a
   [Learn által közzétett ütemterv szerint](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026. december 10-i állapot szerint, `gpt-5-codex` 2027. március 17-én vezetik ki, a `gpt-5.1` 2027. július 13-án. A heti
   `check_model_lifecycle.py` futtatás 180 nappal korábban figyelmeztet, és 60 nappal előtte hibával leáll. Ilyenkor telepítsd a
   helyettesítő modellt, módosítsd az alapértelmezéseket, `.env.example` a fájlokat, `azure.yaml` és a dokumentációt is, majd ismételd meg a
   leckék éles ellenőrzéseit az egyesítés előtt.
4. **Használd az SDK aktuális felületét.** A minták az Agent Framework komponenscsomagjait használják, amelyek a következőben vannak rögzítve: `requirements.txt`
   a(z) `FoundryChatClient` és a(z) **Responses API**. Ne vezesd vissza a korábbi
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mintákat.
5. **Használj naprakész terminológiát**: *Microsoft Foundry* (ne „Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *saját AKS-fürtön üzemeltetett ügynök (BYO AKS, előzetes verzió)*.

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

Használd a [a README-ben található érvényesítési parancsokat](./README.md#validate-the-samples).
Futtass minden Python-szerződéskészletet a saját `requirements.txt`.

- **Statikus ellenőrzés (a véglegesítés előtt sikeresnek kell lennie):** minden mintát bájtkódra fordít.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShellben:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-hivatkozások:** A CI a lychee segítségével ellenőrzi az összes forrás-Markdown-fájlt. A helyi horgonyokat offline ellenőrizd
  a nyilvános hivatkozásokat pedig a következővel: `.github/lychee.toml`.
- **Offline szerződéses tesztek:** `tests/test_repository_contracts.py` meghiúsítja a buildet, ha egy azd
  `azure.yaml` nem létező projektet, belépési pontot vagy Dockerfile-t jelöl meg, olyan változót olvas be, amelyet egyetlen README vagy
  `.env.example` sem dokumentál, illetve ha egy tesztcsomag hiányzik a CI-mátrixból. Emellett átvizsgálja a forrásokat az alábbiak után:
  elavult modellek, örökölt kliensek, GitHub Models-végpontok, valamint éles azonosítók vagy titkok. Az üzenetei
  megnevezik a fájlt és a szabályt, de a talált értéket soha.
- **azd-definíciók és dokumentált parancsok:** az `manifests` CI-feladat telepíti a felsorolt azd-bővítményeket
  a `.github/azd-extensions.txt`, lefuttatja `azd ai agent doctor --local-only` minden egyes `azure.yaml` általa
  megtalált elemet, és futtatja a(z) `python .github/scripts/check_azd_docs.py`parancsot, amely ellenőrzi a Markdown-példákat és a
  GitHub Actions `run:` blokkjait a(z) `azd` telepített CLI-ből hiányzó parancsokhoz, alparancsokhoz és kapcsolókhoz.
  A pull requestek a rögzített azd- és
  bővítményverziókat használják; a heti ütemezés a legújabb kiadást is futtatja (`azd ext install
  microsoft.foundry`), így egy upstream változás itt jelenik meg, mielőtt eljutna a tanulókhoz. Helyezd
  `docs-check: skip` a kódblokk elé, hogy kivételként kezeld egy elavult parancs szándékos példáját.
  Helyben telepítsd ugyanazokat a bővítményeket, majd futtasd a szkriptet a repository gyökeréből.
- **Modell-életciklus:** a heti ütemezésű és kézi futtatásokkor (nem pull requestek esetén, mert beolvassa a(z)
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` forrásokban használt összes modellnevet, és összeveti azokat a Learn kivezetési ütemtervével. A kivezetés előtt 180 nappal figyelmeztet, és meghiúsul
  60 nappal a kivezetés előtt, illetve ha egy modellt már kivezettek. A kurzus által tiltott modelleket figyelmen kívül hagyja.
  A kurzus által tiltott modelleket figyelmen kívül hagyja.
- **Füstteszt:** `.github/workflows/smoke-test-hosted-agent.yml` meghívhat egy meglévő, hosztolt,
  alapértelmezett promptot vagy felügyelt harness-telepítést (`workflow_dispatch` a(z) `main`OIDC-n keresztül,).
  A PR-ellenőrzésekhez nincs szükség Azure-hitelesítő adatokra vagy telepítésekre. Az AKS-tárhelyezési lecke
  (8. lecke) csak offline módon van lefedve: egységtesztekkel és `azd ai agent doctor --local-only`.

A CI automatikusan felderíti `.py` fájlokat és `azure.yaml` definíciókat, így az új minták is bekerülnek anélkül, hogy szerkeszteni kellene
a munkafolyamatot. Egy új tesztcsomagnak (egy `tests/` mappa egy `requirements.txt`) mellett egy bejegyzésre van szüksége a
`python-samples` mátrixban; a szerződéses teszt sikertelen marad, amíg hozzá nem adják. Ne véglegesíts olyan kódot, amely megbukik
`py_compile`.

## Commit szokások

- Írjon fókuszált commitokat világos, felszólító üzenettel.
- Tartalmazza a co-author záradékot az ügynök által segített commitokon:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Ne commitáljon generált cache-eket, virtuális környezeteket vagy `.env` fájlokat (mind git-figyeltlen).

## Hol végezzen konkrét változtatásokat

| Módosítás | Hely |
|--------|----------|
| A kurzus narratívája / a lecke szövege | `lesson-*/README.md` (csak a forrásban – soha `translations/`) |
| Futtatható kód | `lesson-*/**.py`, `setup_vector_store.py` |
| Függőségek | `requirements.txt` fájlok (rögzítsd a verziókat). A Dependabot összevont heti frissítéseket nyit; csak akkor vond össze őket, ha a kurzus ellenőrzési munkafolyamata sikeresen lefut |
| Környezeti változók dokumentációja | `.env.example`, lecke szintű `.env.example` |
| CI / statikus ellenőrzési kapu | `.github/workflows/` |
| Kurzushoz kapcsolódó készségek AI-asszisztensek számára | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->