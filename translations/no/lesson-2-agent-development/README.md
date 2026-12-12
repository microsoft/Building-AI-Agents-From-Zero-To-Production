# Leksjon 2 Agentutvikling

I leksjon 1 koblet du onboarding-spørsmål til verktøy. Her konfigurerer du din første lokale agent, verifiserer et svar mot medarbeiderkatalogen og ser hvordan en koordinator overleverer en forespørsel til en spesialist.

## Verktøy og oppsettsinstruksjoner

### Microsoft Foundry

Eksemplene kjøres i Python-prosessen din og bruker [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) til modellinferens og vertsbaserte verktøy. Å åpne DevUI-en distribuerer ikke en agent. Sending av meldinger og lagring av filer kan medføre kostnader.

### OpenAI-modeller

Kodeeksemplene for agenter i dette kurset er konfigurert til å bruke OpenAI-modeller via [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Følg [Konfigurer Microsoft Foundry-ressurser](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) for å distribuere `gpt-5.1` for chat. For kodeforespørsler distribuerer du også `gpt-5-codex` i samme prosjekt. Noter **distribusjonsnavnene**, , som ikke trenger å være modellnavnene.

### Microsoft Agent Framework

Som nevnt tidligere, vil vi bruke [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) både for å lage og orkestrere våre AI-agenter.

Fra roten av repositoriet oppretter du et virtuelt miljø med **Python 3.12 eller nyere** og aktiverer det. Installer deretter de versjonslåste kurspakkene:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autentiser med Azure

Agentene autentiserer til Microsoft Foundry ved å bruke dine Azure CLI-legitimasjoner
(`AzureCliCredential`), så du må logge inn før du kjører noen eksempler:

```bash
az login
# Hvis du har mer enn ett abonnement, velg det med Foundry-prosjektet ditt:
az account set --subscription "<your-subscription-id>"
```

Kontroller at kontoen din har rollen **Foundry User** på Foundry-prosjektet, slik at den kan bygge
og teste agenter. Denne rollen het tidligere **Azure AI User**; rolle-ID og grunnleggende
tillatelser er uendret. Se [rollebasert tilgangskontroll i Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
hvis portalen fortsatt viser det gamle navnet mens utrullingen av navneendringen pågår.

### Sett opp .env-variabler

For å kjøre kodesamples i dette kurset, må du lage en `.env`-fil i rotmappen av dette prosjektet.

For å gjøre det enklere kan du kopiere den medfølgende `.env.example`-filen:

```bash
cp .env.example .env
``` 

Fyll ut disse distribusjonsinnstillingene:

| Variabel | Hva det er | Hvor du finner det |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Ditt Foundry **prosjekt** endepunkt, som slutter på `/api/projects/<project>` | Foundry-portalen → prosjektet ditt → **Oversikt** → *Endepunkter* |
| `FOUNDRY_MODEL` | Modellens distribusjonsnavn som agentene dine kjører på (for eksempel `gpt-5.1`) | Foundry-portalen → **Modeller + endepunkter** |
| `FOUNDRY_CODING_MODEL` | Distribusjon som brukes til koding (standardverdien er `gpt-5-codex`) | Samme prosjekt → **Modeller + endepunkter** |

### Lag vektorbutikken for ansatte

Medarbeideragenten, overleveringsarbeidsflyten og søket i leksjon 3 søker i en medarbeiderkatalog som ligger i en
Microsoft Foundry **vektorbutikk**. Opprett den én gang og kopier ID-en den skriver ut, inn i din `.env`
som `VECTOR_STORE_ID` (kjør fra repositoriets rotkatalog, slik at den finner din `.env`):

```bash
python setup_vector_store.py
```

Begge oppsettsinngangene laster opp det samme [`data/employees.md`](../data/employees.md) til et nytt lager; kjør bare én. Hvis du bruker din egen lagringskonto, kontroller [tillatelsene for filsøk](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), inkludert **Storage Blob Data Contributor** for opplastinger.

### Kjør et eksempel

Hver agent kjører sitt eget lokale DevUI. For eksempel:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Åpne `http://localhost:8090`. Hvis DevUI ber om et bearer-token, lim inn **det lokale DevUI-tokenet** fra terminalen, ikke Azure- eller GitHub-legitimasjonen din. Prøv «Hvem leder AI Engineering Team?» og kontroller svaret opp mot [`data/employees.md`](../data/employees.md). Stopp serveren med Ctrl+C. Bruk vektorlageret på nytt for leksjon 3; fjern det og den opplastede filen fra prosjektet når du er ferdig med kurset.

## Agentene i denne leksjonen

Hvert eksempel er en frittstående agent bygget med Microsoft Agent Framework. Sammen
implementerer de scenariene du designet i [Leksjon 1](../lesson-1-agent-design/README.md):

| Eksempel | Scenario for leksjon 1 | Verktøy brukt | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenario 1 – Ansattesøk | Foundry-hostet **filsøk** over et vektorlager | 8090 |
| `task-recommendation-agent.py` | Scenario 2 – Oppgaveanbefaling | **GitHub MCP** server ((hostet MCP-verktøy)) | 8095 |
| `azure-learning-agent.py` | Scenario 3 – Kodeassistent (forskning) | **Microsoft Learn MCP** server ((hostet MCP-verktøy)) | 8092 |
| `coding-agent.py` | Scenario 3 – Kodeassistent (koding) | Kodingsmodell direkte; ingen Code Interpreter-verktøy | 8093 |
| `learning-recommendation-agent.py` | Støtteagent | Learn MCP + resonnering | 8091 |
| `agent-orchestration.py` | Ruter spørsmål om personer, læring og koding (kaller ikke GitHub) | Multiagent- **overleverings-** orkestrering | 8094 |

For å prøve en overlevering, start `python lesson-2-agent-development/agent-orchestration.py` og åpne port 8094. Be om «Vis meg et Python-eksempel på en Azure Function utløst av HTTP.» Se etter at triageringen overleverer til læringsagenten for dokumentasjon, og deretter til kodeagenten for et kodeutdrag. Gå gjennom den genererte koden før du kjører den selv.

> **Merknad om oppgaveanbefalingsagenten.** `task-recommendation-agent.py` trenger en
> `GITHUB_PERSONAL_ACCESS_TOKEN` i din `.env` (opprett en på
> <https://github.com/settings/personal-access-tokens/new>). Den leser en utviklers nylige
> GitHub-commits og åpne issues i repositoriet du angir. Bruk et finkornet, kortvarig
> token med skrivebeskyttet **Contents** og **Issues** tilgang, begrenset til bare de ønskede repositoriene.
> Agenten videresender tokenet via Foundry til GitHub. Ikke lim det inn i DevUI.

Hvis du vil sammenligne disse agentene som kjører i prosessen med en versjonert ressurs i Foundry, kan du gå videre til [eksemplene på agent med lagret prompt og Microsoft Copilot-harness](./saved-agents/README.md). Hvis du vil la en bruker snakke med en agent i stedet for å skrive, kan du se [Leksjon 11: taleagenter](../lesson-11-voice-agents/README.md).

## Ressurser

- [Oversikt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Bruk Microsoft Copilot-harnessen med prompt-agenter (forhåndsversjon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Kunngjøring av Microsoft Copilot-harnessen og robusthet for vertsbaserte agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med tilpasset motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrering av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollebasert tilgangskontroll i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->