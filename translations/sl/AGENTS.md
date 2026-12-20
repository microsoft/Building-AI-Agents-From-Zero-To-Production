# AGENTS.md

Navodila za agente za kodiranje z umetno inteligenco (in človeške sodelavce) ki delajo v tem repozitoriju. Če ste
avtomatizirani agent, ki tukaj izvaja spremembe, najprej preberite to datoteko in upoštevajte navodila.

## Kaj je ta repozitorij

**Gradnja agentov UI od začetka do produkcije** je Microsoftov učni tečaj. Razvijalce uči
načrtovati, graditi, vrednotiti, uvajati in upravljati agente UI v okolju **Microsoft Foundry** z uporabo
**Microsoft Agent Framework (MAF)**. Vsebina je organizirana kot zaporedje lekcij, vsaka pa vključuje
`README.md` in izvajalne vzorce Python.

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

Dokumentacija v korenu: `README.md` (začnite tukaj), `MIGRATION-GUIDE.md` (podrobnosti o selitvi SDK-ja), `CHANGELOG.md`.

## Zlata pravila

1. **Nikoli ne objavljajte skrivnosti.** Sledijo se samo `*.env.example` datotekam; prave `.env` datoteke so
   izključene iz sledenja z git. V vzorcih ali dokumentaciji ne vnašajte neposredno končnih točk, ključev, žetonov ali povezovalnih nizov.
2. **Ne spreminjajte `translations/` ali `translated_images/`.** Te datoteke se samodejno ustvarijo z
   dejanje GitHub za prevajanje. Nikoli jih ne urejajte ročno; spremembe izvajajte samo v izvornih datotekah lekcij v vrhnji mapi
   .
3. **Brez zastarelih modelov.** Uporabljajte **`gpt-5.1`** za klepet/vrednotenje in **`gpt-5-codex`** za kodiranje.
   Ne **uvajajte** uporabljati `gpt-4o`, `gpt-4.1`, nobenega upokojenega modela in ne uporabljajte *GitHub Models*
   (upokojen 30. julija 2026) — vsi modeli so na voljo prek Microsoft Foundry. Modeli se upokojujejo po
   [objavljenem urniku Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   na dan 10. decembra 2026, `gpt-5-codex` se upokoji 17. marca 2027, `gpt-5.1` pa 13. julija 2027. Tedenski
   `check_model_lifecycle.py` zagon opozori 180 dni vnaprej in se konča z napako 60 dni vnaprej. Ko se to zgodi, uvedite
   nadomestni model, spremenite privzete vrednosti, `.env.example` datoteke `azure.yaml` in dokumentacijo hkrati ter pred združitvijo znova opravite
   preverjanja delovanja lekcij v živo.
4. **Uporabljajte aktualni vmesnik SDK-ja.** Vzorci uporabljajo pakete komponent Agent Framework, zaklenjene v `requirements.txt`
   z `FoundryChatClient` in **API-jem Responses**. Ne uvajajte znova starejših
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` vzorcev.
5. **Uporabljajte aktualno terminologijo**: *Microsoft Foundry* (ne »Azure AI Foundry«), *Microsoft Agent
   Framework*, *Gostovani agenti*, *Gostitelji zmogljivosti*, *Microsoft Toolbox*, *MCP / Gostovani MCP*, *A2A*,
   *gostovani agent v lastnem gruči AKS (lastni AKS, predogled)*.

## Nastavitev

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Zahteve: **Python 3.12+**, vmesnik **Azure CLI**, in dostop do **projekta Microsoft Foundry** projekta
z uvedenim modelom iz družine GPT-5. V datoteki README posamezne lekcije so navedeni njeni predpogoji in okoljske spremenljivke,
ki jih potrebuje (glejte na ravni lekcije `.env.example` če je na voljo).

## Zagon vzorcev

Večina vzorcev v lekciji 2 zažene lokalni **DevUI** na namenski vratih (na primer 8090–8096); strežnik A2A
v lekciji 7 posluša na vratih 9000. V docstringu posameznega vzorca preverite/datoteko README za natančen ukaz
in vrata. Ker vzorci kličejo končne točke Foundry v živo, potrebujejo veljaven `.env` in `az login`.

## Preverjanje sprememb

Uporabite [ukaze za preverjanje v datoteki README](./README.md#validate-the-samples).
Vsak pogodbeni testni paket Python zaženite v lastnem okolju `requirements.txt`.

- **Statična vrata (morajo uspeti pred objavo sprememb):** prevedite bajtno kodo vsakega vzorca.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  V okolju Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Povezave Markdown:** CI z orodjem lychee preverja vso izvorno dokumentacijo Markdown. Lokalne sidrne povezave preverite brez povezave
  javne povezave pa z `.github/lychee.toml`.
- **Pogodbeni testi brez povezave:** `tests/test_repository_contracts.py` zgradi neuspešno, če se v azd
  `azure.yaml` sklicuje na neobstoječ projekt, vstopno točko ali datoteko Dockerfile, bere spremenljivko, ki ni dokumentirana v nobeni datoteki README ali
  `.env.example` ali če testni paket manjka v matriki CI. Poleg tega pregleduje izvorne datoteke za
  upokojene modele, stare odjemalce, končne točke GitHub Models ter identifikatorje v živo ali skrivnosti. Njegova
  sporočila navedejo datoteko in pravilo, nikoli pa ujemajoče se vrednosti.
- **Definicije azd in dokumentirani ukazi:** Opravilo `manifests` CI namesti razširitve azd, navedene
  v `.github/azd-extensions.txt`, zažene `azd ai agent doctor --local-only` za vsak `azure.yaml` najdeni primerek
  ter zažene `python .github/scripts/check_azd_docs.py`, ki preverja primere Markdown in
  bloke GitHub Actions `run:` za `azd` ukaze, podukaze in zastavice, ki manjkajo v nameščenem
  CLI. Zahteve za združitev uporabljajo zaklenjeni različici azd in
  razširitev; tedenski razpored zažene tudi najnovejšo izdajo (`azd ext install
  microsoft.foundry`), tako da se sprememba v nadrejenem projektu pokaže tam, še preden doseže udeležence tečaja. Vrstico pred blokom kode začnite z
  `docs-check: skip` da izvzamete nameren primer zastarelega ukaza.
  Lokalno namestite iste razširitve in nato zaženite skript iz korenske mape repozitorija.
- **Življenjski cikel modelov:** po tedenskem razporedu in pri ročnih zagonih (ne pri zahtevah za združitev, ker bere
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` poišče vsa imena modelov, uporabljena v izvornih
  datotekah, in jih primerja z urnikom upokojitev v Learn. Opozori 180 dni pred upokojitvijo in se konča z napako
  60 dni prej oziroma ko je model upokojen. Modeli, ki jih tečaj prepoveduje, so izpuščeni.
- **Preizkus delovanja:** `.github/workflows/smoke-test-hosted-agent.yml` lahko prikliče obstoječo gostovano uvedbo z
  privzetim pozivom ali upravljanim testnim ogrodjem (`workflow_dispatch` v `main`, OIDC).
  Za preverjanja zahtev za združitev niso potrebne poverilnice Azure ali uvedbe. Lekcija o gostovanju v AKS
  (Lekcija 8) je pokrita samo brez povezave: z enotnimi testi in `azd ai agent doctor --local-only`.

CI samodejno odkrije datoteke `.py` in definicije `azure.yaml` zato so zajeti tudi novi vzorci, ne da bi bilo treba urejati
potek dela. Nov testni paket (v `tests/` mapi ob `requirements.txt`) potrebuje en vnos v
`python-samples` matriki; pogodbeni test ne bo uspel, dokler ga ne dodate. Ne objavljajte kode, ki ne prestane
`py_compile`.

## Pravila objavljanja sprememb

- Pišite majhne, osredotočene spremembe z jasnimi, velelnimi sporočili.
- Spremembam, pri katerih je pomagal agent, dodajte oznako soavtorja:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Ne objavljajte ustvarjenih predpomnilnikov, navideznih okolij ali `.env` datotek (vse je izključeno iz sledenja z git).

## Kam umestiti posamezne spremembe

| Sprememba | Lokacija |
|--------|----------|
| Vsebina tečaja / besedilo lekcij | `lesson-*/README.md` (samo izvorno – nikoli `translations/`) |
| Izvajalna koda | `lesson-*/**.py`, `setup_vector_store.py` |
| Odvisnosti | `requirements.txt` datoteke (različice naj ostanejo zaklenjene). Dependabot vsak teden odpre združene predloge posodobitev; združite jih samo, če potek preverjanja tečaja uspe |
| Dokumentacija okoljskih spremenljivk | `.env.example`, na ravni lekcije `.env.example` |
| CI / statična vrata | `.github/workflows/` |
| Veščine tečaja za pomočnike UI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->