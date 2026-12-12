# Lektion 2 Agentudvikling

I lektion 1 knyttede du onboarding-spørgsmål til værktøjer. Her konfigurerer du din første lokale agent, verificerer et svar i medarbejderregistret og ser, hvordan en koordinator overdrager en forespørgsel til en specialist.

## Værktøjer og opsætningsinstruktioner

### Microsoft Foundry

Eksemplerne kører i din Python-proces og bruger [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) til modelinferens og hostede værktøjer. Hvis du åbner deres DevUI, bliver der ikke udrullet en agent. Afsendelse af meddelelser og lagring af filer kan medføre omkostninger.

### OpenAI-modeller

Agentkodeeksemplerne i dette kursus er konfigureret til at bruge OpenAI-modeller via [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Følg [Konfigurer Microsoft Foundry-ressourcer](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) for at udrulle `gpt-5.1` til chat. Ved kodeforespørgsler skal du også udrulle `gpt-5-codex` i det samme projekt. Notér **udrulningsnavnene**, som ikke behøver at være modelnavnene.

### Microsoft Agent Framework

Som nævnt tidligere vil vi bruge [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) til både at skabe og orkestrere vores AI-agenter.

Opret et virtuelt miljø fra repositoryets rod med **Python 3.12 eller nyere** og aktivér det. Installer derefter de versionslåste kurspakker:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autentificer med Azure

Agenterne autentificerer til Microsoft Foundry ved hjælp af dine Azure CLI-legitimationsoplysninger
(`AzureCliCredential`), så du skal logge ind, inden du kører nogen prøvekode:

```bash
az login
# Hvis du har mere end ét abonnement, skal du vælge det med dit Foundry-projekt:
az account set --subscription "<your-subscription-id>"
```

Sørg for, at din konto har rollen **Foundry User** på Foundry-projektet, så den kan bygge
og teste agenter. Denne rolle hed tidligere **Azure AI User**; dens rolle-id og kernetilladelser
er uændrede. Se [rollebaseret adgangskontrol i Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
hvis portalen stadig viser det gamle navn under omdøbningen.

### Opsætning af .env-variabler

For at køre kodeeksemplerne i dette kursus, skal du oprette en `.env`-fil i projektets rodmappe.

For at gøre det nemmere kan du kopiere den medfølgende `.env.example`-fil:

```bash
cp .env.example .env
``` 

Udfyld disse implementeringsindstillinger:

| Variabel | Hvad det er | Hvor du finder det |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Din Foundry **projekt** endpoint, der slutter med `/api/projects/<project>` | Foundry-portalen → dit projekt → **Oversigt** → *Endpoints* |
| `FOUNDRY_MODEL` | Navnet på modelimplementeringen, dine agenter kører på (for eksempel `gpt-5.1`) | Foundry-portalen → **Modeller + endpoints** |
| `FOUNDRY_CODING_MODEL` | Implementering, der bruges til kodning (standardindstillingen er `gpt-5-codex`) | Samme projekt → **Modeller + endpoints** |

### Opret employee vector store

Medarbejderagenten, overdragelsesarbejdsgangen og lektion 3 søger i en medarbejdermappe, der er opbevaret i et
Microsoft Foundry **vektorlager**. Opret det én gang, og kopiér det ID, det udskriver, ind i din `.env`
som `VECTOR_STORE_ID` (kør fra roden af repository'et, så den finder dine `.env`):

```bash
python setup_vector_store.py
```

Begge opsætningsmetoder uploader det samme [`data/employees.md`](../data/employees.md) til et nyt lager; kør kun én. Hvis du bruger din egen lagerkonto, skal du kontrollere [tilladelserne til filsøgning](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), herunder **Storage Blob Data Contributor** til upload.

### Kør et eksempel

Hver agent kører sin egen lokale DevUI. For eksempel:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Åbn `http://localhost:8090`. Hvis DevUI beder om et bearer-token, skal du indsætte **det lokale DevUI-token** fra terminalen, ikke dine Azure- eller GitHub-legitimationsoplysninger. Prøv »Hvem leder AI Engineering Team?« og sammenlign svaret med [`data/employees.md`](../data/employees.md). Stop serveren med Ctrl+C. Genbrug vektorlageret til lektion 3; fjern det og den uploadede fil fra projektet, når du er færdig med kurset.

## Agenterne i denne lektion

Hvert eksempel er en selvstændig agent bygget med Microsoft Agent Framework. Sammen
implementerer de de scenarier, du designede i [Lektion 1](../lesson-1-agent-design/README.md):

| Eksempel | Scenarie for lektion 1 | Anvendt værktøj | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenarie 1 — medarbejdersøgning | hostet på Foundry **filsøgning** via et vektorlager | 8090 |
| `task-recommendation-agent.py` | Scenarie 2 — opgaveanbefaling | **GitHub MCP** server (hostet MCP-værktøj) | 8095 |
| `azure-learning-agent.py` | Scenarie 3 — kodeassistent (research) | **Microsoft Learn MCP** server (hostet MCP-værktøj) | 8092 |
| `coding-agent.py` | Scenarie 3 — kodeassistent (kode) | Kodningsmodel direkte; intet Code Interpreter-værktøj | 8093 |
| `learning-recommendation-agent.py` | Understøttende agent | Learn MCP + ræsonnering | 8091 |
| `agent-orchestration.py` | Ruter spørgsmål om personer, læring og kodning (kalder ikke GitHub) | Multiagent **overdragelse** orkestrering | 8094 |

Hvis du vil afprøve en overdragelse, skal du starte `python lesson-2-agent-development/agent-orchestration.py` og åbne port 8094. Bed om »Vis mig et Python-eksempel på en Azure Function, der udløses af HTTP.« Se efter, at triage overdrager opgaven til læringsagenten for dokumentation og derefter til kodningsagenten for et kodestykke. Gennemgå den genererede kode, før du selv kører den.

> **Bemærkning om Task Recommendation Agent.** `task-recommendation-agent.py` har brug for en
> `GITHUB_PERSONAL_ACCESS_TOKEN` i dit `.env` (opret en på
> <https://github.com/settings/personal-access-tokens/new>). Den læser en udviklers seneste
> GitHub-commits og åbne issues i det repository, du angiver. Brug en finkornet, kortvarig
> token med skrivebeskyttet **Contents** og **Issues** adgang til kun de ønskede repositories.
> Agenten videresender tokenet via Foundry til GitHub. Indsæt det ikke i DevUI.

For at sammenligne disse in-process-agenter med en versioneret ressource i Foundry skal du gå videre til [eksemplerne med gemte promptagenter og Microsoft Copilot-harnesses](./saved-agents/README.md). Hvis du vil lade en bruger tale med en agent i stedet for at skrive, kan du se [Lektion 11: stemmeagenter](../lesson-11-voice-agents/README.md).

## Ressourcer

- [Oversigt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Brug Microsoft Copilot-harnessen med promptagenter (forhåndsvisning)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annoncering af Microsoft Copilot-harnessen og robusthed for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter, der drives af Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med brugerdefineret motor til Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration af Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollebaseret adgangskontrol i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->