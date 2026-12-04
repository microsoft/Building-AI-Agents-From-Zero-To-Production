# AGENTS.md

Navodila za AI kodirne agente (in človeške sodelavce), ki delajo v tem repozitoriju. Če ste
avtomatiziran agent, ki tukaj izvaja spremembe, najprej preberite to datoteko in sledite njenim navodilom.

## Kaj ta repozitorij predstavlja

**Gradnja AI agentov od začetka do produkcije** je tečaj učenja podjetja Microsoft. Uči razvijalce,
kako načrtovati, graditi, ocenjevati, uvajati in upravljati AI agente na **Microsoft Foundry** z uporabo
**Microsoft Agent Framework (MAF)**. Vsebina je organizirana kot niz lekcij, vsaka z
`README.md` in izvedljivimi primeri v Pythonu.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Glavni dokumenti: `README.md` (začni tukaj), `MIGRATION-GUIDE.md` (podrobnosti o migraciji SDK), `CHANGELOG.md`.

## Zlata pravila

1. **Nikoli ne komitiraj skrivnosti.** Samo datoteke `*.env.example` so sledene; prave datoteke `.env` so
   ignorirane z gitem. Ne trdo kodiraj končnih točk, ključev, žetonov ali nizov za povezavo v primerih ali dokumentaciji.
2. **Ne dotikaj se `translations/` ali `translated_images/`.** Te datoteke so samodejno generirane z GitHub akcijo za prevode.
   Nikoli jih ne urejaj ročno; spremembe naredi v izvorni lekciji na najvišji ravni.
   samo datoteke.
3. **Brez zastarelih modelov.** Uporabite **`gpt-5.1`** za klepet/ocenjevanje in **`gpt-5-codex`** za kodiranje.
   Ne uvajajte **ne** `gpt-4o`, `gpt-4.1` ali katerikoli upokojeni model in ne uporabljajte *GitHub modelov*
   (upokojitev 30. julija 2026) — vsi modeli so dostopni preko Microsoft Foundry.
4. **Uporabljajte trenutni SDK vmesnik.** Primeri ciljajo na `agent-framework` (priklenjen v `requirements.txt`)
   z `FoundryChatClient` in **Responses API**. Ne uvajajte znova starejših
   vzorcev `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient`.
5. **Ohranjajte terminologijo ažurno**: *Microsoft Foundry* (ne "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Namestitev

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Zahteve: **Python 3.12+**, **Azure CLI** in dostop do **Microsoft Foundry** projekta
z nameščenim GPT-5-serijskim modelom. Vsaka lekcija ima svoj README z zahtevanimi predpogoji in
potrebnimi okolijskimi spremenljivkami (glejte lekcijski `.env.example`, kjer je naveden).

## Zagon primerov

Večina primerov iz lekcije 2 zažene lokalni **DevUI** na namenskem portu (na primer 8090–8096); strežnik A2A
v lekciji 7 posluša na portu 9000. Preverite dokumentacijo oz. README posameznega primera za natančen ukaz
in port. Ker primeri kličejo aktivne Foundry končne točke, potrebujejo veljaven `.env` in `az login`.

## Preverjanje sprememb

Ni enotnega testnega paketa; preverjanje je statično + v živo:

- **Statični prehod (mora uspeti pred oddajo):** prevedi vsako vzorčno datoteko iz bajtne kode.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  V Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown povezave:** CI `static` opravilo zažene `markdown-link-check`
  (nastavitev: `.github/workflows/markdown-link-check-config.json`). Preveri, da se vse nove zunanje povezave
  uspešno razrešijo (HTTP 200).
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` zažene AI Smoke Test dejanje
  proti nameščenemu gostinskemu agentu (`workflow_dispatch`, OIDC). Zaživetje z agentom v živo zahteva dostop do Azure.

CI (`static` opravilo) samodejno najde `.py` datoteke, tako da so novi vzorci zajeti brez spreminjanja
poteka dela. Ne oddajaj kode, ki ne uspe `py_compile`.

## Konvencije oddaje

- Piši osredotočene oddaje s jasnimi, ukaznimi sporočili.
- Vključi sledilca soustvarjalca pri oddajah z agentovo pomočjo:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Ne komitirajte generiranih predpomnilnikov, virtualnih okolij ali `.env` datotek (vse so git-ignorarane).

## Kje narediti specifične spremembe

| Sprememba | Lokacija |
|--------|----------|
| Besedilo tečaja / lekcije | `lesson-*/README.md` (le vir — nikoli `translations/`) |
| Izvedljiva koda | `lesson-*/**.py`, `setup_vector_store.py` |
| Odvisnosti | `requirements.txt` (držite različice zaklenjene) |
| Dokumentacija okoljskih spremenljivk | `.env.example`, na ravni lekcije `.env.example` |
| CI / statična kontrola | `.github/workflows/` |
| Spretnosti tečaja za AI pomočnike | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->