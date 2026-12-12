# Een gehoste agent terugzetten

Een gehoste agentversie is onveranderlijk en versienummers worden nooit hergebruikt. Terugdraaien is daarom een **routeringswijziging**: wijs het endpoint van de agent naar de laatst werkende versie. Er wordt niets opnieuw gebouwd of geïmplementeerd en de slechte versie blijft beschikbaar voor diagnose.

> **Status:** gecontroleerd op 10 december 2026 met azd 1.40.2 en de `azure.ai.agents` extensie 1.3.1. Delen van de Learn-richtlijnen voor CI/CD zijn gemarkeerd als **(preview)**, dus opdrachten en uitvoer kunnen veranderen. Dit draaiboek hoort bij [Les 13](README.md).

## Voordat u begint

U hebt drie dingen nodig:

- De **agentnaam** (de `name` naam van de service in `azure.yaml`) en de **servicenaam** (de sleutel onder `services:`). In de les zijn ze `dev-onboarding` voor beide. De `azd ai agent` opdrachten gebruiken de servicenaam. azd stopt met `no azure.ai.agent service named '<agent-name>' found in azure.yaml` wanneer u een agentnaam opgeeft die afwijkt van de servicenaam. De aanvraag-URL's hieronder gebruiken de agentnaam.
- Het **nummer van de laatst werkende versie**. In het taaksamenvattingsscherm van de mislukte uitvoering staat dit als `Previous version`. U kunt het ook bekijken in de Foundry-portal.
- De azd-omgeving voor de fase die u herstelt, gemaakt met `azd env new` of geselecteerd met `azd env select <environment>`, en aangemelde referenties voor het project.

## 1. Stel het endpoint in op de goede versie

Het endpoint biedt de nieuwste versie aan, tenzij een versie-selector iets anders aangeeft. Voeg een selector toe aan de service in `azure.yaml`. Gebruik een letterlijk versienummer, één regel en 100 procent van het verkeer. azd breidt `${VAR}` verwijzingen binnen dit blok niet uit.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Pas dit toe. Hiermee wordt geen nieuwe versie gemaakt:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

De stap **De vorige versie terugzetten** van de pijplijn doet automatisch hetzelfde wanneer een stap na de promotie mislukt, en geeft een waarschuwing. Die stap zet alleen de vorige versie terug. De kandidaat wordt nooit verwijderd.

## 2. Controleer welke versie het endpoint aanbiedt

Lees de selector terug. De uitvoer moet één regel tonen, voor de goede versie, met 100 procent:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Bevestig dit vervolgens met een echte aanvraag. Verstuur één **zonder** sessie, want een sessie die aan een versie is gekoppeld, blijft die versie gebruiken zolang de bijbehorende rekenkracht actief is. In het antwoord staat in `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Speel ten slotte de rooktests op dezelfde manier opnieuw af als de pijplijn ([stap 2 van de les](README.md#step-2-replay-the-smoke-cases)). Ze geven geen versie mee, dus testen ze de route die uw clients gebruiken.

## 3. Begrijp wie nog de slechte versie gebruikt

- **Nieuwe aanvragen** volgen het endpoint en bereiken dus de goede versie zodra de update is geslaagd.
- **Sessies die aan een versie zijn gekoppeld** blijven die versie gebruiken. Na de time-out bij inactiviteit (standaard 15 minuten) wordt zo'n sessie hervat op de versie van het endpoint.

## 4. Los het definitief op

Een versie opnieuw vastzetten is een tijdelijke oplossing. Zodra u de oorzaak kent, levert u de oplossing via de pijplijn:

1. Draai de wijziging terug of herstel deze op `main`. De pijplijn implementeert vervolgens een **nieuwe** versie, zet productie vast op de versie die op dat moment actief is, voert rooktests uit op de kandidaat en promoveert deze na goedkeuring.
2. Voer de workflowuitvoering van een oudere commit niet opnieuw uit. De eerste stap stopt bewust wanneer `main` een nieuwere commit heeft, zodat een verouderde uitvoering nooit een nieuwere release kan overschrijven.
3. Noteer het versienummer en de reden in het releaserecord (de pull request of een issue). Een handmatige wijziging om een versie opnieuw vast te zetten wordt niet opgeslagen in git, omdat de pijplijn `azure.yaml` alleen in de kopie van de runner wijzigingen aanbrengt.

## Verwijder een slechte versie alleen als opruimactie

Een versie verwijderen is geen rollback, want hierdoor verandert niet welke versie het endpoint aanbiedt. Zodra het endpoint veilig is vastgezet en de versie niet meer nodig is, verwijdert u alleen die versie:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Zonder `--version`verwijdert de opdracht de hele agent en al diens versies. `--force` beëindigt actieve sessies en is vereist als toestemming wanneer u de opdracht uitvoert met `--no-prompt`.

## Wanneer de route niet verandert

| Symptoom | Waarschijnlijke oorzaak | Wat u kunt doen |
| --- | --- | --- |
| `endpoint update` vraagt u om een wijziging te bevestigen | azd vraagt toestemming voor een wijziging die niet compatibel is met eerdere versies. `--force` slaat de bevestiging over. | Lees het bericht en geef vervolgens `--force` mee als dit de wijziging is die u wilt. |
| `endpoint show` wordt de slechte versie nog steeds vermeld | De regel is niet opgeslagen in de `azure.yaml` die azd heeft gelezen. | Controleer of u zich in de agentmap bevindt en of de servicenaam overeenkomt, en voer de update vervolgens opnieuw uit. |
| Aanvragen komen nog steeds van de slechte versie | De aanroeper gebruikt een sessie die aan die versie is gekoppeld. | Start een nieuwe sessie of wacht tot de time-out bij inactiviteit is verstreken. |
| `azd ai agent show` mislukt | Het leest waarden die `azd deploy` naar de azd-omgeving schrijft, en deze omgeving bevat er nog geen. | Gebruik `azd ai agent endpoint show`. Dit werkt in een nieuwe omgeving. |
| De pijplijn heeft de versie niet teruggezet | De fout is opgetreden vóór de promotie, dus productie is nooit gewijzigd. | U hoeft niets te doen. Controleer voor de zekerheid het endpoint. |

## Zie ook

- [Les 13: Agents leveren met CI/CD](README.md)
- [Gehoste agents beheren](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Gehoste agents promoveren naar productie met de Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->