# Lektion 2: Udvikling af agenter

I lektion 1 knyttede du onboarding-spørgsmål til værktøjer. Her konfigurerer du din første lokale agent, verificerer et svar i medarbejderregisteret og ser, hvordan en koordinator sender en forespørgsel videre til en specialist.

## Værktøjer og konfigurationsvejledning

### Microsoft Foundry

Eksemplerne køres i din Python-proces og bruger [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) til modelinferens og hostede værktøjer. Åbning af deres DevUI udruller ikke en agent. Afsendelse af meddelelser og lagring af filer kan medføre gebyrer.

### OpenAI-modeller

Agentkodeeksemplerne i dette kursus er konfigureret til at bruge OpenAI-modeller via [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Følg vejledningen [Konfigurer Microsoft Foundry-ressourcer](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) for at udrulle `gpt-5.1` til chat. Udrul også `gpt-5-codex` i det samme projekt til kodeforespørgsler. Notér **udrulningsnavnene**, som ikke behøver at være modelnavnene.

### Microsoft Agent Framework

Som nævnt tidligere bruger vi [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) til både at oprette og orkestrere vores AI-agenter.

Opret et virtuelt miljø fra rodmappen i repositoriet med **Python 3.12 eller nyere** og aktivér det. Installér derefter de fastlåste kurspakker:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Godkend med Azure

Agenterne godkender sig til Microsoft Foundry ved hjælp af dine Azure CLI-legitimationsoplysninger
(`AzureCliCredential`), så du skal logge ind, før du kører eksemplerne:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Sørg for, at din konto har rollen **Foundry User** i Foundry-projektet, så den kan oprette
og teste agenter. Denne rolle hed tidligere **Azure AI User**; dens rolle-id og grundlæggende
tilladelser er uændrede. Se [rollebaseret adgangskontrol i Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
hvis portalen stadig viser det gamle navn, mens omdøbningen rulles ud.

### Konfigurer .env-variabler

For at køre kodeeksemplerne i dette kursus skal du oprette en `.env` fil i rodmappen for dette projekt.

For at gøre det nemmere kan du kopiere den medfølgende `.env.example` fil:

```bash
cp .env.example .env
``` 

Udfyld disse indstillinger for udrulning:

| Variabel | Hvad den er | Hvor du finder den |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Dit Foundry- **projekt-** slutpunkt, der slutter på `/api/projects/<project>` | Foundry-portalen → dit projekt → **Oversigt** → *Slutpunkter* |
| `FOUNDRY_MODEL` | Navnet på den modeludrulning, dine agenter kører på (for eksempel `gpt-5.1`) | Foundry-portalen → **Modeller + slutpunkter** |
| `FOUNDRY_CODING_MODEL` | Udrulning, der bruges til kodning (standardindstillingen er `gpt-5-codex`) | Samme projekt → **Modeller + slutpunkter** |

### Opret medarbejdernes vektorbutik

Medarbejderagenten, overdragelsesworkflowet og lektion 3 søger i en medarbejdermappe, der ligger i en
Microsoft Foundry **vektorbutik**. Opret den én gang, og kopiér det id, den udskriver, til din `.env`
som `VECTOR_STORE_ID` (køres fra repositoriets rodmappe, så den finder din `.env`):

```bash
python setup_vector_store.py
```

Begge konfigurationsindgange uploader den samme [`data/employees.md`](../data/employees.md) til en ny butik; kør kun én af dem. Hvis du bruger din egen lagerkonto, skal du kontrollere [tilladelserne til filsøgning](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), herunder **Storage Blob Data Contributor** til uploads.

### Kør et eksempel

Hver agent kører sin egen lokale DevUI. For eksempel:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Åbn `http://localhost:8090`. Hvis DevUI beder om et bearer-token, skal du indsætte **det lokale DevUI-token** fra terminalen, ikke dine Azure- eller GitHub-legitimationsoplysninger. Prøv »Who manages the AI Engineering Team?« og kontrollér svaret i [`data/employees.md`](../data/employees.md). Stop serveren med Ctrl+C. Genbrug vektorbutikken til lektion 3; fjern den og den uploadede fil fra projektet, når du er færdig med kurset.

## Agenterne i denne lektion

Hvert eksempel er en selvstændig agent, der er bygget med Microsoft Agent Framework. Tilsammen
implementerer de scenarierne, du udformede i [lektion 1](../lesson-1-agent-design/README.md):

| Eksempel | Scenarie fra lektion 1 | Anvendt værktøj | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenarie 1 — Medarbejdersøgning | Hostet i Foundry **filsøgning** i en vektorbutik | 8090 |
| `task-recommendation-agent.py` | Scenarie 2 — Opgaveanbefaling | **GitHub MCP-** server (hostet MCP-værktøj) | 8095 |
| `azure-learning-agent.py` | Scenarie 3 — Kodeassistent (research) | **Microsoft Learn MCP-** server (hostet MCP-værktøj) | 8092 |
| `coding-agent.py` | Scenarie 3 — Kodeassistent (code) | Kodningsmodel direkte; intet Code Interpreter-værktøj | 8093 |
| `learning-recommendation-agent.py` | Understøttende agent | Learn MCP + ræsonnering | 8091 |
| `agent-orchestration.py` | Videresender spørgsmål om personer, læring og kodning (kalder ikke GitHub) | Multiagent- **overdragelses-** orkestrering | 8094 |

Hvis du vil prøve en overdragelse, skal du starte `python lesson-2-agent-development/agent-orchestration.py` og åbne port 8094. Spørg »Show me a Python example of an HTTP-triggered Azure Function.« Se efter, om triage sender forespørgslen videre til læringsagenten for dokumentation og derefter til kodeagenten for et kodestykke. Gennemgå den genererede kode, før du selv kører den.

> **Bemærkning om opgaveanbefalingsagenten.** `task-recommendation-agent.py` kræver en
> `GITHUB_PERSONAL_ACCESS_TOKEN` i din `.env` (opret en på
> <https://github.com/settings/personal-access-tokens/new>). Den læser en udviklers seneste
> GitHub-commits og åbne issues i det angivne repositorie. Brug et kortlivet
> token med skrivebeskyttet adgang til **Contents** og **Issues** og giv kun adgang til de ønskede repositorier.
> Agenten videresender tokenet gennem Foundry til GitHub. Indsæt det ikke i DevUI.

Hvis du vil sammenligne disse agenter, der kører i processen, med en versioneret ressource i Foundry, skal du fortsætte til eksemplerne på [gemte promptagenter og Microsoft Copilot-harness](./saved-agents/README.md). Se [lektion 11: stemmeagenter](../lesson-11-voice-agents/README.md).

## Ressourcer

- [Oversigt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Brug Microsoft Copilot-harness med promptagenter (forhåndsvisning)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelelse om Microsoft Copilot-harness og robusthed for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet af Microsoft Copilot-harness i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med brugerdefineret motor til Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration af Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollebaseret adgangskontrol i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->