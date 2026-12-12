# AGENTS.md

Navodila za agente za kodiranje z umetno inteligenco (in človeške sodelavce) ki delujejo v tem repozitoriju. Če ste
avtomatizirani agent, ki tukaj izvaja spremembe, najprej preberite to datoteko in upoštevajte njena navodila.

## Kaj je ta repozitorij

**Building AI Agents from Zero to Production** je Microsoftov izobraževalni tečaj. Razvijalce uči
načrtovati, graditi, vrednotiti, uvajati in upravljati agente umetne inteligence v okolju **Microsoft Foundry** z uporabo
**Microsoft Agent Framework (MAF)**. Vsebina je organizirana v zaporedje lekcij, vsaka pa vsebuje
`README.md` in izvedljive vzorce Python.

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

Dokumentacija v korenu: `README.md` (začnite tukaj), `MIGRATION-GUIDE.md` (podrobnosti o selitvi SDK), `CHANGELOG.md`.

## Zlata pravila

1. **Nikoli ne objavljajte skrivnosti.** Spremljajo se samo datoteke `*.env.example` ; dejanske datoteke `.env` so prezrte v
   git. V vzorcih ali dokumentaciji ne vnašajte neposredno končnih točk, ključev, žetonov ali povezovalnih nizov.
2. **Ne spreminjajte datotek `translations/` ali `translated_images/`.** Te datoteke samodejno ustvari
   prevajalsko dejanje GitHub Actions. Nikoli jih ne urejajte ročno; spremembe vira izvajajte samo v datotekah lekcij na najvišji ravni.
   datotekah.
3. **Brez zastarelih modelov.** Uporabljajte **`gpt-5.1`** za klepet/vrednotenje in **`gpt-5-codex`** za kodiranje.
   Ne **uvajajte** modela `gpt-4o`, `gpt-4.1`, pa tudi nobenega drugega umaknjenega modela, in ne uporabljajte *GitHub Models*
   (umik 30. julija 2026) — vse modele ponuja Microsoft Foundry. Modeli se umikajo po
   [objavljenem časovnem razporedu Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   ; na dan 10. decembra 2026 se `gpt-5-codex` umakne 17. marca 2027, `gpt-5.1` pa 13. julija 2027. Tedenski
   `check_model_lifecycle.py` zagon izda opozorilo 180 dni vnaprej in ne uspe 60 dni vnaprej. Ko se to zgodi, uvedite
   nadomestni model, spremenite privzete nastavitve, `.env.example` datoteke `azure.yaml` in dokumentacijo hkrati ter pred združitvijo ponovite
   preverjanja lekcij v živo.
4. **Uporabljajte aktualni vmesnik SDK.** Vzorci uporabljajo pakete komponent Agent Framework, katerih različice so zaklenjene v `requirements.txt`
   z `FoundryChatClient` in **Responses API**. Ne uvajajte znova starejših
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` vzorcev.
5. **Uporabljajte aktualno terminologijo**: *Microsoft Foundry* (ne »Azure AI Foundry«), *Microsoft Agent
   Framework*, *gostovani agenti*, *gostitelji zmogljivosti*, *Microsoft Toolbox*, *MCP / gostovani MCP*, *A2A*,
   *gostovani agent v lastni gruči AKS (BYO AKS, predogled)*.

## Nastavitev

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Zahteve: **Python 3.12+**, orodje **Azure CLI**, ter dostop do projekta **Microsoft Foundry** projekt
z uvedenim modelom iz družine GPT-5. V datoteki README vsake lekcije so navedeni njeni predpogoji in spremenljivke okolja
ki jih potrebuje (glejte navodila na ravni lekcije `.env.example` kjer so na voljo).

## Zagon vzorcev

Večina vzorcev iz lekcije 2 zažene lokalni **DevUI** na namenskih vratih (na primer 8090–8096); strežnik A2A
v lekciji 7 posluša na vratih 9000. V docstringu vsakega vzorca preverite/datoteko README za natančen ukaz
in vrata. Ker vzorci kličejo aktivne končne točke Foundry, potrebujejo veljaven `.env` in `az login`.

## Preverjanje sprememb

Uporabite [ukaze za preverjanje v datoteki README.](./README.md#validate-the-samples).
Vsak pogodbeni preizkus Python zaženite v okolju, ki je namenjeno prav njemu `requirements.txt`.

- **Statična preverjanja (morajo uspeti pred objavo):** prevedite bajtno kodo za vsak vzorec.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  V lupini Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Povezave Markdown:** CI z orodjem lychee preveri vse izvorne datoteke Markdown. Lokalne sidrne povezave preverite brez povezave
  javne povezave pa z orodjem `.github/lychee.toml`.
- **Pogodbeni preizkusi brez povezave:** `tests/test_repository_contracts.py` preprečijo uspešno gradnjo, če azd
  `azure.yaml` kaže na neobstoječ projekt, vstopno točko ali datoteko Dockerfile, bere spremenljivko, ki je ne dokumentira nobena datoteka README ali
  `.env.example` ali če v matriki CI manjka zbirka preizkusov. Pregledajo tudi izvorne datoteke in iščejo
  umaknjene modele, stare odjemalce, končne točke GitHub Models ter aktivne identifikatorje ali skrivnosti. Njihova
  sporočila navajajo datoteko in pravilo, nikoli pa ujemajoče se vrednosti.
- **Definicije azd in dokumentirani ukazi:** Opravilo `manifests` CI namesti razširitve azd, navedene
  v `.github/azd-extensions.txt`, in zažene `azd ai agent doctor --local-only` za vsak `azure.yaml` zaznan
  ter zažene `python .github/scripts/check_azd_docs.py`, ki preveri primere Markdown in
  GitHub Actions `run:` bloke za `azd` ukaze, podukaze in zastavice, ki jih nameščeni
  CLI ne podpira. Zahteve za združitev uporabljajo zaklenjene različice azd in
  razširitev; tedensko načrtovano izvajanje uporablja tudi najnovejšo izdajo (`azd ext install
  microsoft.foundry`), zato se sprememba v nadrejenem projektu pokaže tukaj, še preden doseže udeležence tečaja. Pred blokom kode dodajte
  `docs-check: skip` v vrstico pred njim, če želite izvzeti nameren primer umaknjenega ukaza.
  Lokalno namestite enake razširitve in nato zaženite skript iz korena repozitorija.
- **Življenjski cikel modelov:** pri tedensko načrtovanem izvajanju in ročnih zagonih (ne pa pri zahtevah za združitev, ker bere
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` poišče vsa imena modelov, uporabljena v izvornih
  datotekah, in jih primerja z razporedom umikov v Learn. Opozori 180 dni pred umikom in ne uspe
  60 dni pred umikom ali ko je model že umaknjen. Modeli, ki jih tečaj prepoveduje, so prezrti.
- **Preizkus delovanja:** `.github/workflows/smoke-test-hosted-agent.yml` lahko prikliče obstoječo gostovano uvedbo,
  privzeti poziv ali upravljano uvedbo preizkusnega okolja (`workflow_dispatch` v `main`, OIDC).
  Za preverjanja zahtev za združitev niso potrebne poverilnice Azure ali uvedbe. Lekcija o gostovanju v AKS
  (Lekcija 8) je preverjena samo brez povezave: z enotskimi preizkusi in `azd ai agent doctor --local-only`.

CI samodejno odkrije `.py` datoteke in `azure.yaml` definicije, zato so zajeti tudi novi vzorci, ne da bi bilo treba urejati
potek dela. Nova zbirka preizkusov (v `tests/` mapi poleg datoteke `requirements.txt`) potrebuje en vnos v
`python-samples` matriki; pogodbeni preizkus ne uspe, dokler ga ne dodate. Ne objavljajte kode, ki ne prestane
`py_compile`.

## Pravila za objave

- Ustvarjajte osredotočene objave z jasnimi ukaznimi sporočili.
- Objavam, pri katerih je pomagal agent, dodajte zaključni zapis soavtorja:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Ne objavljajte ustvarjenih predpomnilnikov, navideznih okolij ali datotek `.env` datotek (ki jih Git v celoti prezre).

## Kam umestiti posamezne spremembe

| Sprememba | Mesto |
|--------|----------|
| Zgodba tečaja / besedilo lekcije | `lesson-*/README.md` (samo v izvornih datotekah — nikoli `translations/`) |
| Izvedljiva koda | `lesson-*/**.py`, `setup_vector_store.py` |
| Odvisnosti | `requirements.txt` datoteke (ohranite zaklenjene različice). Dependabot tedensko odpira združene posodobitve; združite jih samo, če potek dela za preverjanje tečaja uspe |
| Dokumentacija spremenljivk okolja | `.env.example`, na ravni lekcije `.env.example` |
| CI / statična preverjanja | `.github/workflows/` |
| Znanja tečaja za pomočnike umetne inteligence | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->