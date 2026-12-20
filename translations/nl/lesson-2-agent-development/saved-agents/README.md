# Voer dezelfde onboardingtaak uit met twee Foundry-prompt-runtimes

Een [opgeslagen promptagent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) heeft een naam en een versie in je Foundry-project. Foundry voert de instructies uit. Dit verschilt van een DevUI-voorbeeld uit les 2, waarbij Python modelaanroepen orkestreert, en van [de gehoste agent uit les 4](../../lesson-4-agentdeployment/README.md), waarbij Foundry **jouw code**.

| Probeer dit | Waar je op moet letten |
| --- | --- |
| [Standaardprompt-runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Een agent met een versie beantwoordt een checklistvraag. Geen container, aangepaste orkestratie of harness-tools. |
| [Microsoft Copilot-harness (preview)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Nog steeds een promptagent. Deze kan de checklist naar de beheerde werkruimte schrijven en deze bij de volgende beurt lezen. Je hoeft geen Docker-image of lokale harness uit te voeren. |

## 1. Maak een standaardpromptagent

Installeer de [vereisten in de hoofdmap](../../../../requirements.txt), meld je aan met `az login`, en kopieer [`.env.example`](../../../../.env.example) naar `.env` in de hoofdmap van de repository. Stel `FOUNDRY_PROJECT_ENDPOINT` en `FOUNDRY_MODEL` in op je **project** eindpunt en **implementatienaam**. Je identiteit heeft **Foundry User** toegang tot dat project nodig.

Voer dit uit vanuit de hoofdmap van de repository:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Zoek naar `Created onboarding-…, version …` gevolgd door een niet-lege checklist. Het script maakt een agent met een unieke naam aan, start een gesprek, roept het Responses-eindpunt van de agent aan en verwijdert bij het afsluiten het gesprek en de voorbeeldagent. De `allow_preview=True` van de SDK **agentgebonden client**; schakelt de Copilot-harness niet in. Deze aanroep leidt tot modelgebruik. Als je het proces onderbreekt voordat het opruimen is voltooid, verwijder dan alleen de afgedrukte voorbeeldagent in Foundry.

## 2. Probeer de beheerde Copilot-harness (openbare preview)

Gebruik een **nieuwe agentnaam**: je kunt de harness tijdens deze preview niet toevoegen aan of verwijderen uit een bestaande agentversie. Controleer eerst de [ondersteunde regio's en modellen](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) eerst. De implementatie moet redeneren en toolaanroepen ondersteunen; implementaties met je eigen model worden niet ondersteund. Deze preview heeft geen productie-SLA.

Gebruik een **bestaand leerproject** en modelimplementatie. Installeer [azd en de Foundry-extensies](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), meld je aan met `azd auth login`, en open `managed-harness` in een terminal. Schakel de preview in voor die shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Gebruik in Bash `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Stel de azd-omgeving expliciet in: deze staat los van de Python-omgeving van de repository `.env`. Vervang de tijdelijke aanduidingen hieronder door je bestaande waarden. Als `onboarding-checklist` al in gebruik is, wijzig dan de `name` van de service `azure.yaml` in

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

in een nieuwe naam voordat je de implementatie uitvoert. `kind: prompt`, `harness.type: microsoft_copilot_preview`Controleer de gepubliceerde versie: de definitie moet bevatten/, met alleen lezen van bestanden

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ingeschakeld in de harness-toolset. Het voorbeeld heeft geen shell, webtoegang, subagents of toolverbinding nodig. `function_call` Zoek in de responstracering naar de bestandsbewerkingen, niet alleen naar de bewering dat er een bestand is geschreven. In SDK-uitvoer zijn dit `create` items zoals `view`en `function_call_output`, elk gevolgd door een **. De tweede beurt moet hetzelfde**. gesprek gebruiken. Een nieuw gesprek krijgt een aparte werkruimte en kan het bestand niet zien; dit is geen duurzame documentopslag. Gebruik in SDK-code het **Responses-eindpunt van de** agent en geef bij elke aanvraag expliciet een gesprek op. Het Responses-eindpunt op projectniveau is hiervoor niet uitwisselbaar.

De checklist als tekst teruglezen is iets anders dan een downloadbaar bestand retourneren. Om gegenereerde bestanden te retourneren of een Toolbox te gebruiken, heeft de **identiteit van de agent** ook Foundry User-rechten voor het project nodig; alleen de ontwikkelaar die rechten geven is niet voldoende. Voor dit lab zijn geen van die mogelijkheden nodig.

Voer wanneer je klaar bent `azd ai agent delete` uit in de map van dit voorbeeld. Controleer de doelnaam bij de bevestigingsprompt; verwijder **niet** het gedeelde project of de resourcegroep. In een script `--no-prompt` is ook `--force` vereist als expliciete toestemming. Zie [De Copilot-harness gebruiken](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) voor de actuele beperkingen voor tools, bestanden, identiteit en de preview.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->