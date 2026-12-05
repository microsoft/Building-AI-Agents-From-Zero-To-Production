# AGENTS.md

Veiledning for AI-koding agenter (og menneskelige bidragsytere) som jobber i dette depotet. Hvis du er en
automatisert agent som gjør endringer her, les denne filen først og følg den.

## Hva dette depotet er

**Bygge AI-agenter fra null til produksjon** er et Microsoft læringskurs. Det lærer utviklere
å designe, bygge, evaluere, distribuere og drifte AI-agenter på **Microsoft Foundry** ved bruk av
**Microsoft Agent Framework (MAF)**. Innholdet er organisert som en sekvens av leksjoner, hver med en
`README.md` og kjørbare Python-eksempler.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Rotdokumenter: `README.md` (start her), `MIGRATION-GUIDE.md` (SDK migrasjonsdetalj), `CHANGELOG.md`.

## Gylne regler

1. **Aldri sjekk inn hemmeligheter.** Bare `*.env.example` filer spores; ekte `.env` filer er
   ignorert av git. Ikke hardkod endepunkter, nøkler, tokens eller tilkoblingsstrenger i eksempler eller dokumentasjon.
2. **Ikke rør `translations/` eller `translated_images/`.** Disse genereres automatisk av en
   oversettelse GitHub Action. Aldri rediger dem manuelt; gjør kildeendringer i topplags leksjonen
   bare filer.
3. **Ingen utdaterte modeller.** Bruk **`gpt-5.1`** for chat/evaluering og **`gpt-5-codex`** for koding.
   Ikke **innfør** `gpt-4o`, `gpt-4.1`, eller noen pensjonerte modeller, og ikke bruk *GitHub Models*
   (utfases 30. juli 2026) — alle modeller leveres gjennom Microsoft Foundry.
4. **Bruk dagens SDK-overflate.** Eksemplene retter seg mot `agent-framework` (festet i `requirements.txt`)
   med `FoundryChatClient` og **Responses API**. Ikke gjeninnfør de eldre
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mønstrene.
5. **Hold terminologien oppdatert**: *Microsoft Foundry* (ikke "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Oppsett

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Krav: **Python 3.12+**, **Azure CLI**, og tilgang til et **Microsoft Foundry**-prosjekt
med en distribuert GPT-5-serie modell. Hver leksjons README lister sine egne forutsetninger og miljøvariablene
den trenger (se leksjonsnivå `.env.example` hvor dette finnes).

## Kjøre eksempler

De fleste leksjon 2-eksemplene starter en lokal **DevUI** på en dedikert port (for eksempel 8090–8096); A2A
serveren i leksjon 7 lytter på port 9000. Sjekk hver eksempels docstring/README for nøyaktig kommando
og port. Fordi eksemplene kaller live Foundry endepunkter, trenger de en gyldig `.env` og `az login`.

## Validere endringer

Det finnes ingen enhetstestpakke; validering er statisk + live:

- **Statisk port (må passere før commit):** byte-kompiler alle eksempler.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  På Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-lenker:** CI `static` jobben kjører `markdown-link-check`
  (konfigurasjon: `.github/workflows/markdown-link-check-config.json`). Verifiser at eventuelle nye eksterne lenker
  løses (HTTP 200).
- **Røyktest:** `.github/workflows/smoke-test-hosted-agent.yml` kjører AI Smoke Test-handlingen
  mot en distribuert hosted agent (`workflow_dispatch`, OIDC). Kjører live agent krever Azure-tilgang.

CI (`static` job) oppdager automatisk `.py` filer, slik at nye eksempler dekkes uten å redigere
workflowen. Ikke legg inn kode som feiler `py_compile`.

## Commit-konvensjoner

- Skriv fokuserte commits med klare, imperativmeldinger.
- Inkluder medforfattertrailer på agentassisterte commits:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Ikke legg inn genererte cacher, virtuelle miljøer, eller `.env` filer (alle er git-ignorerte).

## Hvor gjøre spesifikke endringer

| Endring | Lokasjon |
|--------|----------|
| Kursfortelling / leksjonstekst | `lesson-*/README.md` (kun kilde — aldri `translations/`) |
| Kjørbar kode | `lesson-*/**.py`, `setup_vector_store.py` |
| Avhengigheter | `requirements.txt` (hold versjoner festet) |
| Miljøvariabel dokumentasjon | `.env.example`, leksjonsnivå `.env.example` |
| CI / statisk port | `.github/workflows/` |
| Kursferdigheter for AI-assistenter | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->