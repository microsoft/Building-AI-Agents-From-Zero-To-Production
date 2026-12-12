# Voer dezelfde onboardingtaak uit met twee Foundry-prompt-runtimes

Een [opgeslagen promptagent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) heeft een naam en versie in je Foundry-project. Foundry voert de instructies uit. Dit verschilt van een DevUI-voorbeeld uit les 2, waarin Python de modelaanroepen orkestreert, en van [de gehoste agent uit les 4](../../lesson-4-agentdeployment/README.md), waarbij Foundry **jouw code**.

| Probeer dit | Waar je op moet letten |
| --- | --- |
| [Standaard-prompt-runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Een agent met versie beantwoordt een checklistvraag. Geen container, aangepaste orkestratie of harness-tools. |
| [Microsoft Copilot-harness (preview)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Nog steeds een promptagent. Deze kan de checklist naar de beheerde werkruimte schrijven en deze bij de volgende beurt lezen. Je hoeft geen Docker-image of lokale harness uit te voeren. |

## 1. Maak een standaard-promptagent aan

Installeer de [vereisten in de hoofdmap](../../../../requirements.txt), meld je aan met `az login`, en kopieer [`.env.example`](../../../../.env.example) naar `.env` in de hoofdmap van de repository. Stel `FOUNDRY_PROJECT_ENDPOINT` en `FOUNDRY_MODEL` in op je **project** eindpunt en **deploymentnaam**. Je identiteit heeft **Foundry User** toegang tot dat project nodig.

Voer dit uit vanuit de hoofdmap van de repository:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Let op `Created onboarding-…, version …` gevolgd door een niet-lege checklist. Het script maakt een agent met een unieke naam, start een conversatie, roept het Responses-eindpunt van de agent aan en verwijdert bij het afsluiten de conversatie en de voorbeeldagent. De `allow_preview=True` maakt de **client met agentscope**; aan; hiermee wordt de Copilot-harness niet ingeschakeld. Deze aanroep brengt modelgebruikskosten met zich mee. Als je het proces onderbreekt voordat de opschoning is voltooid, verwijder dan alleen de afgedrukte voorbeeldagent in Foundry.

## 2. Probeer de beheerde Copilot-harness (openbare preview)

Gebruik een **nieuwe agentnaam**: tijdens deze preview kun je de harness niet toevoegen of verwijderen door een bestaande agentversie te wijzigen. Controleer eerst de [ondersteunde regio's en modellen](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) eerst. De implementatie moet redeneren en het aanroepen van tools ondersteunen; implementaties met je eigen model worden niet ondersteund. Deze preview heeft geen productie-SLA.

Gebruik een **bestaand leerproject** en modelimplementatie. Installeer [azd en de Foundry-extensies](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), meld je aan met `azd auth login`, en open `managed-harness` in een terminal. Schakel de preview in voor die shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Gebruik in Bash `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Stel de azd-omgeving expliciet in: deze staat los van de Python `.env`. Vervang de tijdelijke aanduidingen hieronder door je bestaande waarden. Als `onboarding-checklist` al in gebruik is, wijzig dan de `name` van de service in `azure.yaml` naar een nieuwe naam vóór de implementatie.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Controleer de gepubliceerde versie: de definitie moet `kind: prompt`, `harness.type: microsoft_copilot_preview`bevatten, met alleen lezen van bestanden en/schrijven ingeschakeld in de harness-toolset. Het voorbeeld heeft geen shell, webtoegang, subagents of toolverbinding nodig.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Let op de bestandsbewerkingen in de responstrace, niet alleen op een bewering dat er een bestand is geschreven. In SDK-uitvoer zijn dit `function_call` items zoals `create` en `view`, elk gevolgd door een `function_call_output`. De tweede beurt moet dezelfde **conversatie**. gebruiken. Een nieuwe conversatie krijgt een aparte werkruimte en kan het bestand niet zien; dit is geen duurzame documentopslag. Gebruik in SDK-code het **eindpunt van de agent voor** Responses en een expliciete conversatie bij elk verzoek. Het Responses-eindpunt op projectniveau is hier niet uitwisselbaar.

De checklist als tekst teruglezen is iets anders dan een downloadbaar bestand retourneren. Om gegenereerde bestanden te retourneren of een Toolbox te gebruiken, heeft de **identiteit van de agent** ook Foundry User-rechten op het project nodig; alleen de ontwikkelaar die rechten geven is niet voldoende. Voor dit lab zijn deze mogelijkheden niet nodig.

Voer als je klaar bent `azd ai agent delete` uit in de map van dit voorbeeld. Controleer de doelnaam bij de bevestigingsprompt; **verwijder** niet het gedeelde project of de resourcegroep. In een script heeft `--no-prompt` ook `--force` nodig als expliciete toestemming. Zie [De Copilot-harness gebruiken](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) voor de actuele beperkingen voor tools, bestanden, identiteit en preview.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->