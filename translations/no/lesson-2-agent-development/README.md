# Leksjon 2: Utvikling av agenter

I leksjon 1 koblet du spørsmål om onboarding til verktøy. Her konfigurerer du din første lokale agent, verifiserer et svar mot medarbeiderkatalogen og ser hvordan en koordinator sender en forespørsel videre til en spesialist.

## Verktøy og oppsettsinstruksjoner

### Microsoft Foundry

Eksemplene kjøres i Python-prosessen din og bruker [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) til modellinferens og driftede verktøy. Det å åpne DevUI for dem distribuerer ikke en agent. Det kan medføre kostnader å sende meldinger og lagre filer.

### OpenAI-modeller

Kodeeksemplene for agentene i dette kurset er konfigurert til å bruke OpenAI-modeller via [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Følg [Konfigurer Microsoft Foundry-ressurser](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) for å distribuere `gpt-5.1` for chat. For kodeforespørsler må du også distribuere `gpt-5-codex` i samme prosjekt. Noter **distribusjonsnavnene**, som ikke nødvendigvis er modellnavnene.

### Microsoft Agent Framework

Som nevnt tidligere skal vi bruke [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) både til å opprette og til å orkestrere AI-agentene våre.

Opprett et virtuelt miljø fra rotkatalogen til repositoriet med **Python 3.12 eller nyere** og aktiver det. Installer deretter de fastlåste kurspakkene:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autentiser med Azure

Agentene autentiserer seg mot Microsoft Foundry ved hjelp av Azure CLI-legitimasjonen din
(`AzureCliCredential`), så du må logge på før du kjører et eksempel:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Kontroller at kontoen din har rollen **Foundry-bruker** for Foundry-prosjektet, slik at den kan bygge
og teste agenter. Denne rollen het tidligere **Azure AI-bruker**; Rolle-ID-en og kjernetillatelsene
er uendret. Se [rollebasert tilgangskontroll i Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
hvis portalen fortsatt viser det gamle navnet mens navneendringen rulles ut.

### Konfigurer .env-variabler

For å kjøre kodeeksemplene i dette kurset må du opprette en `.env` fil i rotkatalogen til dette prosjektet.

For å gjøre det enklere kan du kopiere den medfølgende `.env.example` filen:

```bash
cp .env.example .env
``` 

Fyll inn disse distribusjonsinnstillingene:

| Variabel | Hva den er | Hvor du finner den |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundry- **prosjektets** endepunkt, som slutter på `/api/projects/<project>` | Foundry-portalen → prosjektet ditt → **Oversikt** → *Endepunkter* |
| `FOUNDRY_MODEL` | Navnet på modelldistribusjonen agentene dine kjører på (for eksempel `gpt-5.1`) | Foundry-portalen → **Modeller + endepunkter** |
| `FOUNDRY_CODING_MODEL` | Distribusjon brukt til koding (standardverdien er `gpt-5-codex`) | Samme prosjekt → **Modeller + endepunkter** |

### Opprett medarbeiderens vektorlager

Medarbeideragenten, overleveringsarbeidsflyten og leksjon 3 søker i en medarbeiderkatalog som ligger i et
Microsoft Foundry- **vektorlager**. Opprett det én gang, og kopier ID-en det skriver ut, til `.env`
som `VECTOR_STORE_ID` (kjøres fra rotkatalogen til repositoriet, slik at den finner `.env`):

```bash
python setup_vector_store.py
```

Begge oppsettsalternativene laster opp det samme [`data/employees.md`](../data/employees.md) til et nytt lager; kjør bare ett av dem. Hvis du bruker din egen lagringskonto, må du kontrollere [tillatelsene for filsøk](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), inkludert **Storage Blob Data Contributor** for opplastinger.

### Kjør et eksempel

Hver agent kjører sin egen lokale DevUI. For eksempel:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Åpne `http://localhost:8090`. Hvis DevUI ber om et bearer-token, lim inn **det lokale DevUI-tokenet** fra terminalen, ikke Azure- eller GitHub-legitimasjonen din. Prøv «Hvem leder AI Engineering-teamet?» og kontroller svaret mot [`data/employees.md`](../data/employees.md). Stopp serveren med Ctrl+C. Bruk vektorlageret på nytt i leksjon 3; fjern det og den opplastede filen fra prosjektet når du er ferdig med kurset.

## Agentene i denne leksjonen

Hvert eksempel er en frittstående agent bygget med Microsoft Agent Framework. Sammen
implementerer de scenarioene du utformet i [leksjon 1](../lesson-1-agent-design/README.md):

| Eksempel | Scenario fra leksjon 1 | Verktøy som brukes | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenario 1 – Medarbeidersøk | driftet av Foundry **filsøk** over et vektorlager | 8090 |
| `task-recommendation-agent.py` | Scenario 2 – Oppgaveanbefaling | **GitHub MCP** server (driftet MCP-verktøy) | 8095 |
| `azure-learning-agent.py` | Scenario 3 – Kodeassistent (research) | **Microsoft Learn MCP** server (driftet MCP-verktøy) | 8092 |
| `coding-agent.py` | Scenario 3 – Kodeassistent (code) | Kodingsmodell direkte; ingen Code Interpreter-verktøy | 8093 |
| `learning-recommendation-agent.py` | Støtteagent | Learn MCP + resonnering | 8091 |
| `agent-orchestration.py` | Ruter spørsmål om mennesker, læring og koding (kaller ikke GitHub) | fleragents- **overleverings-** orkestrering | 8094 |

Hvis du vil prøve en overlevering, starter du `python lesson-2-agent-development/agent-orchestration.py` og åpner port 8094. Spør «Vis meg et Python-eksempel på en Azure-funksjon med HTTP-utløser». Se etter at triage sender forespørselen videre til læringsagenten for dokumentasjon og deretter til kodeagenten for et kodeeksempel. Gå gjennom den genererte koden før du kjører den selv.

> **Merknad om oppgaveanbefalingsagenten.** `task-recommendation-agent.py` trenger en
> `GITHUB_PERSONAL_ACCESS_TOKEN` i din `.env` (opprett en på
> <https://github.com/settings/personal-access-tokens/new>). Den leser en utviklers nylige
> GitHub-innsendinger og åpne saker i repositoriet du angir. Bruk et kortvarig, finkornet
> token med skrivebeskyttet tilgang til **Contents** og **Issues** bare for de ønskede repositoriene.
> Agenten videresender tokenet gjennom Foundry til GitHub. Ikke lim det inn i DevUI.

Hvis du vil sammenligne disse agentene som kjører i prosessen, med en versjonert ressurs i Foundry, kan du fortsette til eksemplene med [lagrede prompt-agenter og Microsoft Copilot-harness](./saved-agents/README.md). Hvis du vil la en bruker snakke med en agent i stedet for å skrive, kan du se [Leksjon 11: taleagenter](../lesson-11-voice-agents/README.md).

## Ressurser

- [Oversikt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Bruk Microsoft Copilot-harness med prompt-agenter (forhåndsversjon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Kunngjøring av Microsoft Copilot-harness og robusthet for driftede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet av Microsoft Copilot-harness i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med egendefinert motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrering av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollebasert tilgangskontroll i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->