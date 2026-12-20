# Een gehoste agent terugzetten

Een gehoste-agentversie is onveranderlijk en versienummers worden nooit hergebruikt. Terugzetten is daarom een **routeringswijziging**: waarbij het endpoint van de agent naar de laatst bekende goede versie wordt omgezet. Er wordt niets opnieuw gebouwd of geïmplementeerd en de slechte versie blijft beschikbaar voor diagnose.

> **Status:** gecontroleerd op 10 december 2026 met azd 1.40.2 en de `azure.ai.agents` extensie 1.3.1. Delen van de Learn-richtlijnen voor CI/CD voor gehoste agents zijn gemarkeerd als **(preview)**, dus opdrachten en uitvoer kunnen veranderen. Dit draaiboek hoort bij [Les 13](README.md).

## Voordat je begint

Je hebt drie dingen nodig:

- De **agentnaam** (de `name` van de service in `azure.yaml`) en de **servicenaam** (de sleutel onder `services:`). In de les zijn dit `dev-onboarding` voor beide. De `azd ai agent` opdrachten gebruiken de servicenaam. azd stopt met `no azure.ai.agent service named '<agent-name>' found in azure.yaml` als je een agentnaam opgeeft die afwijkt van de servicenaam. De aanvraag-URL's hieronder gebruiken de agentnaam.
- De **versie van de laatst bekende goede versie**. De taaksamenvatting van de mislukte uitvoering vermeldt deze als `Previous version`. Je kunt deze ook bekijken in de Foundry-portal.
- De azd-omgeving voor de fase die je herstelt, gemaakt met `azd env new` of geselecteerd met `azd env select <environment>`, en aangemelde referenties voor het project.

## 1. Zet het endpoint vast op de goede versie

Het endpoint serveert de nieuwste versie, tenzij een versieselector anders aangeeft. Voeg een selector toe aan de service in `azure.yaml`. Gebruik een letterlijk versienummer, één regel en 100 procent van het verkeer. azd breidt `${VAR}` verwijzingen binnen dit blok niet uit.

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

De **Vorige versie terugzetten** stap van de pipeline doet dit automatisch als een stap na de promotie mislukt, en geeft een waarschuwing. Deze stap herstelt alleen de vorige versie. De kandidaatversie wordt nooit verwijderd.

## 2. Controleer welke versie het endpoint serveert

Lees de selector uit. De uitvoer moet één regel tonen, voor de goede versie, met 100 procent:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Bevestig dit vervolgens met een echte aanvraag. Verstuur één **zonder** sessie, want een sessie die aan een versie is gekoppeld, blijft die versie gebruiken zolang de bijbehorende compute actief is. Het antwoord vermeldt in `agent_reference.version`:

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

Voer tot slot de rooktests opnieuw uit, op dezelfde manier als de pipeline ([Stap 2 van de les](README.md#step-2-replay-the-smoke-cases)). Ze sturen geen versie mee en testen dus de route die je clients gebruiken.

## 3. Begrijp wie nog de slechte versie gebruikt

- **Nieuwe aanvragen** volgen het endpoint en bereiken dus de goede versie zodra de update is geslaagd.
- **Sessies die aan een versie zijn gekoppeld** blijven deze gebruiken. Na de time-out voor inactiviteit (standaard 15 minuten) hervat zo'n sessie de versie van het endpoint.

## 4. Los het probleem definitief op

Een versie opnieuw vastzetten is een tijdelijke oplossing. Zodra je de oorzaak kent, lever je de oplossing via de pipeline:

1. Draai de wijziging terug of herstel deze op `main`. De pipeline implementeert vervolgens een **nieuwe** versie, zet productie vast op de versie die op dat moment live is, voert rooktests uit op de kandidaatversie en promoveert deze na goedkeuring.
2. Voer de workflowuitvoering van een oudere commit niet opnieuw uit. De eerste stap stopt bewust wanneer `main` een nieuwere commit heeft, zodat een verouderde uitvoering nooit een nieuwere release kan overschrijven.
3. Noteer het versienummer en de reden in het releaserecord (de pullaanvraag of een issue). Een handmatige wijziging om een versie opnieuw vast te zetten wordt niet in git opgeslagen, omdat de pipeline `azure.yaml` alleen de kopie in de runner wijzigt.

## Verwijder een slechte versie alleen als opruimactie

Een versie verwijderen is geen terugzetactie, want hierdoor verandert niet welke versie het endpoint serveert. Zodra het endpoint veilig is vastgezet en de versie niet meer nodig is, verwijder je alleen die versie:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Zonder `--version`verwijdert de opdracht de hele agent en al diens versies. `--force` beëindigt actieve sessies en is vereist als toestemming wanneer je de opdracht uitvoert met `--no-prompt`.

## Als de route niet verandert

| Symptoom | Waarschijnlijke oorzaak | Wat je kunt doen |
| --- | --- | --- |
| `endpoint update` vraagt je een wijziging te bevestigen | azd vraagt toestemming voor een ingrijpende wijziging. `--force` slaat de bevestiging over. | Lees het bericht en geef daarna `--force` mee als dit de wijziging is die je wilt doorvoeren. |
| `endpoint show` toont nog steeds de slechte versie | De regel is niet opgeslagen in de `azure.yaml` die azd heeft gelezen. | Controleer of je in de agentmap staat en of de servicenaam overeenkomt, en werk de configuratie daarna opnieuw bij. |
| Aanvragen komen nog steeds van de slechte versie | De aanroeper gebruikt een sessie die aan die versie is gekoppeld. | Start een nieuwe sessie of wacht tot de time-out voor inactiviteit is verstreken. |
| `azd ai agent show` mislukt | Het leest waarden die `azd deploy` naar de azd-omgeving schrijft, en deze omgeving bevat er nog geen. | Gebruik `azd ai agent endpoint show`. Dit werkt in een nieuwe omgeving. |
| De pipeline heeft de versie niet hersteld | De fout trad op vóór de promotie, dus productie is nooit verplaatst. | Je hoeft niets te doen. Controleer voor de zekerheid het endpoint. |

## Zie ook

- [Les 13: Agents leveren met CI/CD](README.md)
- [Gehoste agents beheren](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Gehoste agents naar productie promoveren met de Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->