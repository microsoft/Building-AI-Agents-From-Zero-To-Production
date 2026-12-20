# Les 2: agentontwikkeling

In les 1 heb je onboardingvragen gekoppeld aan tools. Hier configureer je je eerste lokale agent, controleer je een antwoord aan de hand van de werknemersdirectory en zie je hoe een coördinator een verzoek doorstuurt naar een specialist.

## Tools en installatie-instructies

### Microsoft Foundry

De voorbeelden worden uitgevoerd in je Python-proces en gebruiken [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) voor modelinferentie en gehoste tools. Als je hun DevUI opent, wordt er geen agent geïmplementeerd. Het versturen van berichten en opslaan van bestanden kan kosten met zich meebrengen.

### OpenAI-modellen

De voorbeeldcode voor agents in deze cursus is ingesteld om OpenAI-modellen te gebruiken via [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Volg [Microsoft Foundry-resources instellen](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) om te implementeren `gpt-5.1` voor chat. Implementeer voor codeerverzoeken ook `gpt-5-codex` in hetzelfde project. Noteer de **implementatienamen**, die niet dezelfde hoeven te zijn als de modelnamen.

### Microsoft Agent Framework

Zoals eerder vermeld, gebruiken we het [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) om onze AI-agents te maken en te orkestreren.

Maak vanuit de hoofdmap van de repository een virtuele omgeving met **Python 3.12 of hoger** en activeer deze. Installeer vervolgens de vastgezette cursuspackages:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Verificatie met Azure

De agents verifiëren zich bij Microsoft Foundry met je Azure CLI-referenties
(`AzureCliCredential`), dus je moet je aanmelden voordat je een voorbeeld uitvoert:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Zorg ervoor dat je account de rol **Foundry User** heeft voor het Foundry-project, zodat het agents kan bouwen
en testen. Deze rol heette eerder **Azure AI User**; de rol-ID en de belangrijkste
machtigingen zijn ongewijzigd. Zie [toegangsbeheer op basis van rollen in Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
als de portal tijdens de overgang naar de nieuwe naam nog de oude naam weergeeft.

### .env-variabelen instellen

Om de codevoorbeelden in deze cursus uit te voeren, moet je een `.env` bestand maken in de hoofdmap van dit project. 

Om het eenvoudiger te maken, kun je het meegeleverde `.env.example` bestand kopiëren:

```bash
cp .env.example .env
``` 

Vul deze implementatie-instellingen in:

| Variabele | Wat het is | Waar je het vindt |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Je Foundry- **project-** eindpunt, eindigend op `/api/projects/<project>` | Foundry-portal → je project → **Overzicht** → *Eindpunten* |
| `FOUNDRY_MODEL` | De modelimplementatienaam waarop je agents worden uitgevoerd (bijvoorbeeld `gpt-5.1`) | Foundry-portal → **Modellen + eindpunten** |
| `FOUNDRY_CODING_MODEL` | Implementatie voor code (standaard ingesteld op `gpt-5-codex`) | Hetzelfde project → **Modellen + eindpunten** |

### De werknemersvectoropslag maken

De werknemersagent, de overdrachtsworkflow en les 3 zoeken in een werknemersdirectory die is opgeslagen in een
Microsoft Foundry- **vectoropslag**. Maak deze één keer en kopieer de ID die wordt weergegeven naar je `.env`
als `VECTOR_STORE_ID` (uitgevoerd vanuit de hoofdmap van de repository, zodat deze je `.env`):

```bash
python setup_vector_store.py
```

Beide instelmethoden uploaden dezelfde [`data/employees.md`](../data/employees.md) naar een nieuwe opslag; voer er slechts één uit. Als je je eigen opslagaccount gebruikt, controleer dan de [machtigingen voor bestand zoeken](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), waaronder **Storage Blob Data Contributor** voor uploads.

### Een voorbeeld uitvoeren

Elke agent heeft een eigen lokale DevUI. Bijvoorbeeld:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Open `http://localhost:8090`. Als DevUI om een bearer-token vraagt, plak je de **lokale DevUI-token** uit de terminal, niet je Azure- of GitHub-referenties. Probeer ‘Wie is de manager van het AI Engineering Team?’ en controleer het antwoord aan de hand van [`data/employees.md`](../data/employees.md). Stop de server met Ctrl+C. Hergebruik de vectoropslag voor les 3; verwijder deze en het geüploade bestand uit het project wanneer je de cursus hebt afgerond.

## De agents in deze les

Elk voorbeeld is een zelfstandige agent die is gebouwd met Microsoft Agent Framework. Samen
implementeren ze de scenario's die je hebt ontworpen in [les 1](../lesson-1-agent-design/README.md):

| Voorbeeld | Scenario uit les 1 | Gebruikte tool | Poort |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenario 1 — Werknemers zoeken | Gehoste Foundry- **bestand zoeken** in een vectoropslag | 8090 |
| `task-recommendation-agent.py` | Scenario 2 — Taakaanbeveling | **GitHub MCP-** server (gehoste MCP-tool) | 8095 |
| `azure-learning-agent.py` | Scenario 3 — Codeassistent (onderzoek) | **Microsoft Learn MCP-** server (gehoste MCP-tool) | 8092 |
| `coding-agent.py` | Scenario 3 — Codeassistent (code) | Codeermodel rechtstreeks; geen Code Interpreter-tool | 8093 |
| `learning-recommendation-agent.py` | Ondersteunende agent | Learn MCP + redenering | 8091 |
| `agent-orchestration.py` | Stuurt vragen over mensen, leren en coderen door (roept GitHub niet aan) | overdracht tussen **agents** orkestratie | 8094 |

Om een overdracht uit te proberen, start je `python lesson-2-agent-development/agent-orchestration.py` en open je poort 8094. Vraag: ‘Laat me een Python-voorbeeld zien van een Azure Function met een HTTP-trigger.’ Controleer of de triage het verzoek eerst doorstuurt naar de leeragent voor documentatie en daarna naar de codeeragent voor een codefragment. Controleer de gegenereerde code voordat je deze zelf uitvoert.

> **Opmerking over de taakaanbevelingsagent.** `task-recommendation-agent.py` heeft een
> `GITHUB_PERSONAL_ACCESS_TOKEN` nodig in je `.env` (maak er een aan op
> <https://github.com/settings/personal-access-tokens/new>). De agent leest de recente
> GitHub-commits en openstaande issues in de repository die je opgeeft. Gebruik een fijnmazig token met een korte geldigheidsduur en alleen-lezen
> toegang tot **Contents** en **Issues** voor alleen de gewenste repositories.
> De agent stuurt het token via Foundry door naar GitHub. Plak het niet in DevUI.

Wil je deze agents die in het proces worden uitgevoerd vergelijken met een versiebeheerbare resource in Foundry, ga dan verder met de voorbeelden van [opgeslagen promptagents en de Microsoft Copilot-harnas](./saved-agents/README.md). Zie voor een manier waarop een gebruiker met een agent kan praten in plaats van te typen [les 11: spraakagents](../lesson-11-voice-agents/README.md).

## Resources

- [Overzicht van Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Het Microsoft Copilot-harnas gebruiken met promptagents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Aankondiging van het Microsoft Copilot-harnas en de veerkracht van gehoste agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents in Copilot Studio op basis van het Microsoft Copilot-harnas](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Declaratieve agents en agents met een aangepaste engine voor Microsoft 365 Copilot vergelijken](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integratie van Microsoft Agent Framework met Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Toegangsbeheer op basis van rollen in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->