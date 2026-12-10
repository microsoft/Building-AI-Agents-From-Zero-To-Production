# AGENTS.md

Vägledning för AI-kodningsagenter (och mänskliga bidragsgivare) som arbetar i detta repo. Om du är en
automatiserad agent som gör ändringar här, läs den här filen först och följ den.

## Vad detta repo är

**Building AI Agents from Zero to Production** är en utbildningskurs från Microsoft. Den lär utvecklare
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
```

Dokumentation i rotkatalogen: `README.md` (börja här), `MIGRATION-GUIDE.md` (information om SDK-migreringen), `CHANGELOG.md`.

## Grundregler

1. **Checka aldrig in hemligheter.** Endast `*.env.example` filer spåras; riktiga `.env` filer
   ignoreras av git. Hårdkoda inte slutpunkter, nycklar, token eller anslutningssträngar i exempel eller dokumentation.
2. **Rör inte `translations/` eller `translated_images/`.** Dessa genereras automatiskt av en
   GitHub Action för översättning. Redigera dem aldrig för hand; gör ändringar i källan enbart i lektionernas
   filer på toppnivå.
3. **Inga utfasade modeller.** Använd **`gpt-5.1`** för chatt/utvärdering och **`gpt-5-codex`** för kodning.
   Introducera **inte** modellerna `gpt-4o`, `gpt-4.1`eller någon annan avvecklad modell, och använd inte *GitHub Models*
   (avvecklas den 30 juli 2026) — alla modeller tillhandahålls via Microsoft Foundry.
4. **Använd det aktuella SDK-gränssnittet.** Exemplen är avsedda för `agent-framework` (versionslåst i `requirements.txt`)
   med `FoundryChatClient` och **Responses API**. Återinför inte de äldre
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mönstren.
5. **Använd aktuell terminologi**: *Microsoft Foundry* (inte "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Konfiguration

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Krav: **Python 3.12+**, verktyget **Azure CLI**, och åtkomst till ett **Microsoft Foundry** projekt
med en distribuerad modell i GPT-5-serien. Varje lektions README listar sina egna förutsättningar och de miljövariabler
som behövs (se lektionens `.env.example` om sådan finns).

## Köra exempel

De flesta exemplen i lektion 2 startar ett lokalt **DevUI** på en dedikerad port (till exempel 8090–8096); A2A
servern i lektion 7 lyssnar på port 9000. Se varje exempels docstring/README för exakt kommando
och port. Eftersom exemplen anropar aktiva Foundry-slutpunkter behöver de en giltig `.env` och `az login`.

## Validera ändringar

Det finns ingen enhetstestsvit; valideringen är statisk och sker mot aktiva tjänster:

- **Statisk kontroll (måste godkännas före incheckning):** bytekompilera varje exempel.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  I Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-länkar:** CI `static` jobbet kör `markdown-link-check`
  (konfiguration: `.github/workflows/markdown-link-check-config.json`). Kontrollera att alla nya externa länkar
  fungerar (HTTP 200).
- **Röktest:** `.github/workflows/smoke-test-hosted-agent.yml` kör åtgärden AI Smoke Test
  mot en distribuerad värdbaserad agent (`workflow_dispatch`, OIDC). Körningar mot aktiva agenter kräver åtkomst till Azure.

CI (`static` jobb) identifierar automatiskt `.py` filer, så nya exempel omfattas utan att man behöver redigera
arbetsflödet. Checka inte in kod som inte klarar `py_compile`.

## Incheckningskonventioner

- Gör avgränsade incheckningar med tydliga meddelanden i imperativ.
- Inkludera co-author-raden i incheckningar som gjorts med hjälp av en agent:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Checka inte in genererade cachar, virtuella miljöer eller `.env` filer (alla ignoreras av git).

## Var specifika ändringar ska göras

| Ändring | Plats |
|--------|----------|
| Kursinnehåll / lektionstext | `lesson-*/README.md` (endast källan — aldrig `translations/`) |
| Körbar kod | `lesson-*/**.py`, `setup_vector_store.py` |
| Beroenden | `requirements.txt` (håll versionerna låsta) |
| Dokumentation av miljövariabler | `.env.example`, på lektionsnivå `.env.example` |
| CI / statisk kontroll | `.github/workflows/` |
| Kursfärdigheter för AI-assistenter | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->