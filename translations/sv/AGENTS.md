# AGENTS.md

Vägledning för AI&#45;kodningsagenter (och mänskliga bidragsgivare) som arbetar i det här kodarkivet&#46; Om du är en
automatiserad agent som gör ändringar här ska du läsa den här filen först och följa den&#46;

## Vad det här kodarkivet innehåller

**Building AI Agents from Zero to Production** är en Microsoft&#45;utbildningskurs&#46; Den lär utvecklare
att utforma, bygga, utvärdera, distribuera och driva AI&#45;agenter på **Microsoft Foundry** med
**Microsoft Agent Framework (MAF)**. Innehållet är organiserat som en serie lektioner, var och en med en
`README.md` och körbara Python&#45;exempel&#46;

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

Dokumentation i roten&#58; `README.md` (börja här), `MIGRATION-GUIDE.md` (detaljer om SDK&#45;migreringen), `CHANGELOG.md`.

## Grundregler

1. **Checka aldrig in hemligheter.** Endast `*.env.example` filer spåras; riktiga `.env` filer är
   undantagna från Git&#46; Hårdkoda inte slutpunkter, nycklar, token eller anslutningssträngar i exempel eller dokumentation&#46;
2. **Ändra inte `translations/` eller `translated_images/`.** De här genereras automatiskt av en
   GitHub&#45;åtgärd för översättning&#46; Redigera dem aldrig manuellt; gör endast källändringar i lektionernas filer på toppnivå&#46;
   filer endast&#46;
3. **Inga utfasade modeller.** Använd **`gpt-5.1`** för chatt/utvärdering och **`gpt-5-codex`** för kodning&#46;
   Introducera **inte** någon `gpt-4o`, `gpt-4.1`, eller någon annan utfasad modell, och använd inte *GitHub Models*
   (utfasades den 30 juli 2026) — alla modeller tillhandahålls via Microsoft Foundry&#46; Modeller fasas ut enligt
   [Learn&#58;s publicerade schema](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   per den 10 december 2026 `gpt-5-codex` fasas ut den 17 mars 2027 och `gpt-5.1` den 13 juli 2027&#46; Den veckovisa
   `check_model_lifecycle.py` körningen varnar 180 dagar i förväg och misslyckas 60 dagar i förväg&#46; När det händer distribuerar du
   ersättningen, ändrar standardvärdena, `.env.example` filerna `azure.yaml` och dokumentationen tillsammans, och upprepar
   lektionernas livekontroller innan du sammanfogar ändringarna&#46;
4. **Använd det aktuella SDK&#45;gränssnittet.** Exemplen är avsedda för Agent Framework&#45;komponentpaketen som är låsta i `requirements.txt`
   med `FoundryChatClient` och **Responses API**. Återinför inte de äldre
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mönstren&#46;
5. **Håll terminologin aktuell**: *Microsoft Foundry* (inte ”Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hostad agent i ditt eget AKS&#45;kluster (ta med egen AKS, förhandsversion)*.

## Konfiguration

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Krav&#58; **Python 3.12+**, Azure CLI **Azure CLI**, och åtkomst till ett **Microsoft Foundry** projekt
med en distribuerad modell i GPT&#45;5&#45;serien&#46; README&#45;filen för varje lektion anger dess egna förutsättningar och de miljövariabler
som den behöver (se lektionens `.env.example` där sådana finns).

## Köra exempel

De flesta exempel i lektion 2 startar en lokal **DevUI** på en särskild port (till exempel 8090–8096); A2A
servern i lektion 7 lyssnar på port 9000&#46; Kontrollera varje exempels docstring/README&#45;fil för exakt kommando
och port&#46; Eftersom exemplen anropar aktiva Foundry&#45;slutpunkter behöver de en giltig `.env` och `az login`.

## Validera ändringar

Använd [valideringskommandona i README&#45;filen](./README.md#validate-the-samples).
Kör varje Python&#45;kontraktstestsvit i dess egen miljö `requirements.txt`.

- **Statisk kontroll (måste godkännas innan incheckning):** bytekompilera varje exempel&#46;
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  I Windows PowerShell&#58;
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown&#45;länkar:** CI kontrollerar all käll&#45;Markdown med lychee&#46; Kontrollera lokala ankare offline
  och offentliga länkar med `.github/lychee.toml`.
- **Offline&#45;kontraktstester:** `tests/test_repository_contracts.py` får bygget att misslyckas när en azd
  `azure.yaml` pekar på ett projekt, en startpunkt eller en Dockerfile som saknas, läser en variabel som inte dokumenteras i någon README eller
  `.env.example` beskriver, eller när en testsvit saknas i CI&#45;matrisen&#46; Den söker också igenom källorna efter
  utfasade modeller, äldre klienter, GitHub Models&#45;slutpunkter samt aktiva identifierare eller hemligheter&#46; Meddelandena
  anger filen och regeln, aldrig det matchade värdet&#46;
- **azd&#45;definitioner och dokumenterade kommandon:** installerar `manifests` CI&#45;jobbet installerar azd&#45;tilläggen som anges
  i `.github/azd-extensions.txt`kör `azd ai agent doctor --local-only` för varje `azure.yaml` som
  och kör `python .github/scripts/check_azd_docs.py`, som kontrollerar Markdown&#45;exempel och
  GitHub Actions `run:` block för `azd` kommandon, underkommandon och flaggor som saknas i den installerade CLI&#58;n&#46; Pull&#45;förfrågningar använder de låsta azd&#45; och
  versionerna av tilläggen; det veckovisa schemat kör även den senaste utgåvan
  så en ändring uppströms visas där innan den når kursdeltagarna&#46; Lägg (`azd ext install
  microsoft.foundry`)på raden före ett kodblock för att undanta ett avsiktligt exempel på ett utfasat kommando&#46;
  `docs-check: skip` Lokalt installerar du samma tillägg och kör sedan skriptet från kodarkivets rot&#46;
  Livscykel för modeller
- **på det veckovisa schemat och vid manuella körningar:** inte vid pull&#45;förfrågningar, eftersom den läser (Microsoft Learn
  hittar alla modellnamn som används i), `python .github/scripts/check_model_lifecycle.py` källorna och jämför dem med Learn&#58;s utfasningsschema&#46; Den varnar 180 dagar före utfasning och misslyckas
  60 dagar i förväg eller när en modell har fasats ut&#46; Modeller som kursen förbjuder ignoreras&#46;
  Röktest
- **kan anropa en befintlig hostad:** `.github/workflows/smoke-test-hosted-agent.yml` standardprompt eller hanterad harness&#45;distribution
  på (`workflow_dispatch` , OIDC `main`Inga Azure&#45;autentiseringsuppgifter eller distributioner krävs för PR&#45;kontrollerna&#46; Lektionen om AKS&#45;värdtjänster).
  Lektion 8
  (täcks endast offline&#58; enhetstester och) CI identifierar automatiskt `azd ai agent doctor --local-only`.

filer och `.py` definitioner, så nya exempel täcks utan att `azure.yaml` arbetsflödet behöver redigeras&#46; En ny testsvit
en (mapp bredvid en `tests/` behöver en post i `requirements.txt`) matrisen; kontraktstestet misslyckas tills den läggs till&#46; Checka inte in kod som misslyckas med
`python-samples` Konventioner för incheckningar
`py_compile`.

## Skriv fokuserade incheckningar med tydliga, imperativa meddelanden&#46;

- Lägg till medförfattarraden vid agentassisterade incheckningar&#58;
- &#45; Checka inte in genererade cacheminnen, virtuella miljöer eller
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
filer `.env` som alla är undantagna från Git&#46; (Var specifika ändringar ska göras).

## Ändring

| Plats | Kursens berättelse |
|--------|----------|
| lektionstext / endast källan — aldrig | `lesson-*/README.md` (Körbar kod `translations/`) |
| Beroenden | `lesson-*/**.py`, `setup_vector_store.py` |
| filer | `requirements.txt` håll versionerna låsta (&#46; Dependabot öppnar grupperade veckovisa uppdateringar; sammanfoga dem endast när kursens valideringsarbetsflöde godkänns)Dokumentation av miljövariabler |
| , på lektionsnivå | `.env.example`CI `.env.example` |
| statisk kontroll / Kursfärdigheter för AI&#45;assistenter | `.github/workflows/` |
| Kursfärdigheter för AI&#45;assistenter | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->