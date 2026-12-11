# AGENTS.md

Vägledning för AI-kodningsagenter (och mänskliga bidragsgivare) som arbetar i det här kodarkivet. Om du är en
automatiserad agent som gör ändringar här ska du läsa den här filen först och följa den.

## Vad det här kodarkivet innehåller

**Building AI Agents from Zero to Production** är en Microsoft-utbildningskurs. Den lär utvecklare
att utforma, bygga, utvärdera, distribuera och driva AI-agenter på **Microsoft Foundry** med hjälp av
**Microsoft Agent Framework (MAF)**. Innehållet är organiserat som en serie lektioner, var och en med en
`README.md` och körbara Python-exempel.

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

Rotdokumentation: `README.md` (börja här), `MIGRATION-GUIDE.md` (information om SDK-migrering), `CHANGELOG.md`.

## Grundregler

1. **Checka aldrig in hemligheter.** Endast `*.env.example` filer spåras; riktiga `.env` filer är
   ignorerade av git. Hårdkoda inte slutpunkter, nycklar, token eller anslutningssträngar i exempel eller dokumentation.
2. **Rör inte `translations/` eller `translated_images/`.** De här filerna genereras automatiskt av en
   GitHub-åtgärd för översättning. Redigera dem aldrig manuellt; gör bara källändringar i lektionsfilerna på toppnivå
   .
3. **Inga utfasade modeller.** Använd **`gpt-5.1`** för chatt/för utvärdering och **`gpt-5-codex`** för kodning.
   Åter **inte** introducera `gpt-4o`, `gpt-4.1`, eller någon annan pensionerad modell, och använd inte *GitHub Models*
   (pensionerades den 30 juli 2026) — alla modeller tillhandahålls via Microsoft Foundry. Modeller pensioneras enligt
   [Learn:s publicerade schema](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   den 10 december 2026 pensioneras `gpt-5-codex` den 17 mars 2027 och `gpt-5.1` den 13 juli 2027. Den veckovisa
   `check_model_lifecycle.py` körningen varnar 180 dagar i förväg och misslyckas 60 dagar i förväg. När detta inträffar distribuerar du
   ersättningen, ändrar standardvärdena, `.env.example` filerna, `azure.yaml` och dokumentationen tillsammans och upprepar
   lektionernas kontroller i den aktiva miljön före sammanslagning.
4. **Använd det aktuella SDK-gränssnittet.** Exemplen riktar in sig på Agent Framework-komponentpaketen som versionslåsts i `requirements.txt`
   med `FoundryChatClient` och **Responses API**. Återinför inte de äldre
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mönstren.
5. **Håll terminologin aktuell**: *Microsoft Foundry* (inte ”Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hostad agent i ditt eget AKS-kluster (BYO AKS, förhandsversion)*.

## Konfiguration

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Krav: **Python 3.12+**, samt **Azure CLI**, och åtkomst till ett **Microsoft Foundry** projekt
med en distribuerad modell i GPT-5-serien. README-filen för varje lektion anger sina egna förutsättningar och de miljövariabler
som den behöver (se lektionens `.env.example` där sådana finns).

## Köra exempel

De flesta exempel från lektion 2 startar en lokal **DevUI** på en dedikerad port (till exempel 8090–8096); A2A
servern i lektion 7 lyssnar på port 9000. Kontrollera exempelns docstring/README-filen för exakt kommando
och port. Eftersom exemplen anropar aktiva Foundry-slutpunkter behöver de en giltig `.env` och `az login`.

## Validera ändringar

Använd [valideringskommandona i README-filen](./README.md#validate-the-samples).
Kör varje Python-kontraktstestsvit i dess egen miljö `requirements.txt`.

- **Statisk kontroll (måste godkännas före incheckning):** bytekompilera varje exempel.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  I Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-länkar:** CI kontrollerar alla källfiler i Markdown med lychee. Kontrollera lokala ankare offline
  och offentliga länkar med `.github/lychee.toml`.
- **Offline-kontraktstester:** `tests/test_repository_contracts.py` gör att bygget misslyckas när en azd
  `azure.yaml` pekar på ett projekt, en startpunkt eller en Dockerfile som saknas, läser en variabel som ingen README eller
  `.env.example` dokumenterar, eller när en testsvit saknas i CI-matrisen. Det genomsöker också källorna efter
  pensionerade modeller, äldre klienter, GitHub Models-slutpunkter och aktiva identifierare eller hemligheter. Dess
  meddelanden anger filen och regeln, aldrig det matchade värdet.
- **azd-definitioner och dokumenterade kommandon:** CI-jobbet för `manifests` installerar azd-tilläggen som anges
  i `.github/azd-extensions.txt`, kör `azd ai agent doctor --local-only` på varje `azure.yaml` den
  hittar och kör `python .github/scripts/check_azd_docs.py`, som kontrollerar Markdown-exempel och
  GitHub Actions `run:` stoppar bygget vid `azd` kommandon, underkommandon och flaggor som saknas i den installerade
  CLI:n. Pull requests använder de fastlåsta azd- och
  tilläggsversionerna; veckoschemat kör också den senaste versionen (`azd ext install
  microsoft.foundry`), så en uppströmsändring upptäcks där innan den når deltagarna. Placera
  `docs-check: skip` på raden före ett kodblock för att undanta ett avsiktligt exempel på ett pensionerat kommando.
  Installera lokalt samma tillägg och kör sedan skriptet från kodarkivets rot.
- **Modellernas livscykel:** enligt veckoschemat och vid manuella körningar (inte vid pull requests, eftersom det läser
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` hittar varje modellnamn som används i
  källorna och jämför det med Learn:s pensionsschema. Det varnar 180 dagar före pensionering och misslyckas
  60 dagar innan, eller när en modell har pensionerats. Modeller som kursen förbjuder ignoreras.
- **Rökprov:** `.github/workflows/smoke-test-hosted-agent.yml` kan anropa en befintlig hostad,
  standardprompt eller hanterad harness-distribution (`workflow_dispatch` på `main`, OIDC).
  Azure-autentiseringsuppgifter eller distributioner krävs inte för PR-kontrollerna. Lektionen om AKS-värdskap
  (Lektion 8) täcks endast offline: enhetstester och `azd ai agent doctor --local-only`.

CI identifierar automatiskt `.py` filer och `azure.yaml` definitioner, så nya exempel täcks utan att redigera
arbetsflödet. En ny testsvit (en `tests/` mapp bredvid en `requirements.txt`) behöver en post i
`python-samples` matrisen; kontraktstestet misslyckas tills den lagts till. Checka inte in kod som inte klarar
`py_compile`.

## Konventioner för incheckningar

- Skriv fokuserade incheckningar med tydliga, imperativa meddelanden.
- Inkludera co-author-trailern i agentassisterade incheckningar:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Checka inte in genererade cachemappar, virtuella miljöer eller `.env` filer (som alla ignoreras av git).

## Var specifika ändringar ska göras

| Ändring | Plats |
|--------|----------|
| Kursens berättande innehåll / lektionstext | `lesson-*/README.md` (endast källan — aldrig `translations/`) |
| Körbar kod | `lesson-*/**.py`, `setup_vector_store.py` |
| Beroenden | `requirements.txt` filer (håll versionerna låsta). Dependabot öppnar grupperade uppdateringar varje vecka; slå bara samman dem när kursens valideringsarbetsflöde godkänns |
| Dokumentation av miljövariabler | `.env.example`, lektionsnivåns `.env.example` |
| CI / statisk kontroll | `.github/workflows/` |
| Kursfärdigheter för AI-assistenter | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->