# Les 2 Agentontwikkeling

In les 1 heb je onboardingvragen aan tools gekoppeld. Hier configureer je je eerste lokale agent, verifieer je een antwoord aan de hand van de personeelslijst en zie je hoe een coördinator een verzoek overdraagt aan een specialist.

## Tools en installatie-instructies

### Microsoft Foundry

De voorbeelden worden uitgevoerd in je Python-proces en gebruiken [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) voor modelinferentie en gehoste tools. Het openen van hun DevUI implementeert geen agent. Voor het verzenden van berichten en het opslaan van bestanden kunnen kosten in rekening worden gebracht.

### OpenAI-modellen

De codevoorbeelden voor agents in deze cursus zijn geconfigureerd om OpenAI-modellen te gebruiken via [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Volg [Microsoft Foundry-resources instellen](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) om `gpt-5.1` voor chat te implementeren. Voor codeerverzoeken implementeert u ook `gpt-5-codex` in hetzelfde project. Noteer de **implementatienamen**, die niet per se gelijk hoeven te zijn aan de modelnamen.

### Microsoft Agent Framework

Zoals eerder genoemd, gebruiken we het [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) voor zowel het creëren als het orkestreren van onze AI-agenten.

Maak vanuit de hoofdmap van de repository een virtuele omgeving met **Python 3.12 of hoger** en activeer deze. Installeer vervolgens de vastgezette cursuspackages:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Authenticeren met Azure

De agenten authenticeren bij Microsoft Foundry met je Azure CLI-inloggegevens
(`AzureCliCredential`), dus je moet aanmelden voordat je een voorbeeld uitvoert:

```bash
az login
# Als u meer dan één abonnement hebt, selecteer dan degene met uw Foundry-project:
az account set --subscription "<your-subscription-id>"
```

Zorg ervoor dat uw account de **Foundry User** -rol heeft op het Foundry-project, zodat het agents kan bouwen
en testen. Deze rol heette eerder **Azure AI User**; ; de rol-ID en de belangrijkste
machtigingen zijn ongewijzigd. Zie [op rollen gebaseerde toegangscontrole voor Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
als de portal tijdens de uitrol van de naamswijziging nog de oude naam weergeeft.

### Setup .env-variabelen

Om de codevoorbeelden in deze cursus uit te voeren, moet je een `.env`-bestand maken in de rootdirectory van dit project.

Om het makkelijker te maken, kun je het meegeleverde `.env.example`-bestand kopiëren:

```bash
cp .env.example .env
``` 

Vul deze implementatie-instellingen in:

| Variabele | Wat het is | Waar u dit kunt vinden |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Uw Foundry **project** endpoint, eindigend op `/api/projects/<project>` | Foundry-portal → uw project → **Overzicht** → *Endpoints* |
| `FOUNDRY_MODEL` | De naam van de modelimplementatie waarop uw agents draaien (bijvoorbeeld `gpt-5.1`) | Foundry-portal → **Modellen + endpoints** |
| `FOUNDRY_CODING_MODEL` | Implementatie die wordt gebruikt voor coderen (standaard ingesteld op `gpt-5-codex`) | Hetzelfde project → **Modellen + endpoints** |

### Maak de vector store van werknemers aan

De werknemersagent, de overdrachtsworkflow en les 3 doorzoeken een werknemersdirectory die is opgeslagen in een
Microsoft Foundry **vectorstore**. Maak deze eenmalig aan en kopieer de ID die wordt weergegeven naar je `.env`
als `VECTOR_STORE_ID` (uitvoeren vanuit de hoofdmap van de repository, zodat deze je `.env`):

```bash
python setup_vector_store.py
```

Beide instappunten voor de installatie uploaden hetzelfde [`data/employees.md`](../data/employees.md) naar een nieuwe opslag; voer er slechts één uit. Als u uw eigen opslagaccount gebruikt, controleer dan de [machtigingen voor het zoeken naar bestanden](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), waaronder **Storage Blob Data Contributor** voor uploads.

### Een voorbeeld uitvoeren

Elke agent draait een eigen lokale DevUI. Bijvoorbeeld:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Open `http://localhost:8090`. Als DevUI om een bearer-token vraagt, plak dan de **lokale DevUI-token** uit de terminal, niet je Azure- of GitHub-inloggegevens. Probeer “Wie beheert het AI Engineering Team?” en controleer het antwoord aan de hand van [`data/employees.md`](../data/employees.md). Stop de server met Ctrl+C. Gebruik de vector store opnieuw voor les 3; verwijder deze en het geüploade bestand uit het project wanneer je de cursus hebt afgerond.

## De agenten in deze les

Elk voorbeeld is een zelfstandige agent opgebouwd met het Microsoft Agent Framework. Samen
implementeren ze de scenario's die je hebt ontworpen in [Les 1](../lesson-1-agent-design/README.md):

| Voorbeeld | Scenario van les 1 | Gebruikte tool | Poort |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenario 1 — Werknemer zoeken | door Foundry gehoste **bestandszoekfunctie** via een vector store | 8090 |
| `task-recommendation-agent.py` | Scenario 2 — Taakaanbeveling | **GitHub MCP** server (gehoste MCP-tool) | 8095 |
| `azure-learning-agent.py` | Scenario 3 — Codeassistent (onderzoek) | **Microsoft Learn MCP** server (gehoste MCP-tool) | 8092 |
| `coding-agent.py` | Scenario 3 — Codeassistent (code) | Codeermodel rechtstreeks; geen Code Interpreter-tool | 8093 |
| `learning-recommendation-agent.py` | Ondersteunende agent | Learn MCP + redeneren | 8091 |
| `agent-orchestration.py` | Stuurt vragen over mensen, leren en programmeren door (roept GitHub niet aan) | multi-agent **overdracht** orkestratie | 8094 |

Om een overdracht uit te proberen, start `python lesson-2-agent-development/agent-orchestration.py` en open poort 8094. Vraag: “Laat me een Python-voorbeeld zien van een door HTTP geactiveerde Azure-functie.” Kijk of triage de taak overdraagt aan de leeragent voor documentatie en vervolgens aan de codeeragent voor een codefragment. Controleer de gegenereerde code voordat je die zelf uitvoert.

> **Opmerking over de Task Recommendation Agent.** `task-recommendation-agent.py` heeft een
> `GITHUB_PERSONAL_ACCESS_TOKEN` in uw `.env` (maak er een aan op
> <https://github.com/settings/personal-access-tokens/new>). Deze leest de recente
> GitHub-commits en openstaande issues in de repository die u opgeeft. Gebruik een fijnmazig, kortdurend
> token met alleen-lezen toegang tot **Contents** en **Issues** , uitsluitend voor de gewenste repositories.
> De agent stuurt het token via Foundry door naar GitHub. Plak het niet in DevUI.

Als u deze agents die in hetzelfde proces draaien wilt vergelijken met een resource met versiebeheer in Foundry, ga dan verder naar de [voorbeelden van een opgeslagen promptagent en een Microsoft Copilot-harnas](./saved-agents/README.md). Zie [Les 11: spraakagents](../lesson-11-voice-agents/README.md).

## Hulpbronnen

- [Overzicht van Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [De Microsoft Copilot-harnas gebruiken met promptagents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Aankondiging van de Microsoft Copilot-harnas en veerkracht van gehoste agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents aangestuurd door de Microsoft Copilot-harnas in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Declaratieve agents en agents met een aangepaste engine voor Microsoft 365 Copilot vergelijken](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integratie van Microsoft Agent Framework met Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Op rollen gebaseerd toegangsbeheer in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->