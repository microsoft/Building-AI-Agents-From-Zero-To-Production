# Les 13: Agents leveren met CI/CD

In lessen 4 en 5 heb je de Developer Onboarding-agent handmatig geïmplementeerd met `azd deploy`. Dat werkt voor een eerste release. Voor de tiende werkt het niet: niemand weet meer welke versie live staat, niemand voert de controles opnieuw uit en een slechte promptwijziging bereikt gebruikers voordat iemand die leest.

In deze les zet je een pipeline rond dezelfde agent. Elke pull request wordt geëvalueerd. Elke merge wordt gebouwd, getest, geïmplementeerd in staging, onderworpen aan een rooktest en pas naar productie gepromoveerd nadat iemand daarvoor goedkeuring heeft gegeven. Je krijgt twee direct te kopiëren GitHub Actions-workflows, een rooktestbestand dat je op je laptop opnieuw kunt uitvoeren, een kleine evaluatie en een rollback-draaiboek.

> **Status:** gecontroleerd op 10 december 2026. De `azd ai eval` opdracht (extensie `azure.ai.evaluations` 1.0.0-beta.2) en de `microsoft/ai-agent-evals` GitHub Action zijn **bèta**, en onderdelen van de Learn-richtlijnen voor CI/CD voor gehoste agents zijn gemarkeerd als **(preview)**. Opdrachten en uitvoer kunnen veranderen. De Learn-pagina's staan vermeld onder [Bronnen](#sources).

> **Wat is gevalideerd:** de offline tests in `tests/test_agent_cicd.py` en `actionlint` controleren beide workflowtemplates. De opdrachten die de workflows uitvoeren, zijn handmatig opnieuw afgespeeld tegen een tijdelijk Microsoft Foundry-project met azd 1.40.2 en `azure.ai.agents` 1.3.1. **Er is geen door GitHub gehoste workflowrun uitgevoerd en `azd pipeline config` is niet uitgevoerd.** De volledige lijst staat in [Wat is gevalideerd](#what-is-validated).

## Leerdoelen

Na deze les kun je:

- Uitleggen hoe het leveren van een agent verschilt van het leveren van een gewone app.
- Een wachtwoordloze aanmelding van GitHub bij Azure instellen (OIDC), en precies weten wat `azd pipeline config` aanmaakt.
- Pull requests blokkeren als het slagingspercentage van de evaluatie te laag is met `azd ai eval`.
- Implementeren in staging, een rooktest uitvoeren en na goedkeuring naar productie promoveren, zonder verkeer naar een niet-geteste versie te sturen.
- Teruggaan door het endpoint naar een versie te laten verwijzen waarvan bekend is dat die goed werkt.
- De pipeline goedkoop houden, veilig maken voor pull requests vanuit forks en beschermen tegen aanvallen op de toeleveringsketen.

## Vereisten

| Je hebt nodig | Waarom |
| --- | --- |
| De gehoste agent uit les 4, minstens één keer geïmplementeerd | De pipeline implementeert `lesson-4-agentdeployment/hosted-agent`. |
| [Les 3](../lesson-3-agent-evals/README.md) (evaluaties) | De controle hergebruikt het idee van evaluatoren die door een beoordelaar worden gescoord. |
| Een GitHub-repository die je kunt beheren, met omgevingen | Omgevingen bevatten de goedkeuringen en variabelen per fase. Met het GitHub Free-abonnement zijn omgevingen alleen beschikbaar voor openbare repositories. |
| Azure Developer CLI (`azd`) 1.40.2 of hoger | De templates pinnen versie 1.40.2 vast. |
| De `azure.ai.agents` extensie (1.3.1) | Installeer deze met `azd extension install azure.ai.agents --version 1.3.1`. |
| De `azure.ai.evaluations` extensie (**bèta**, 1.0.0-beta.2) | Installeer deze met `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. De `microsoft.foundry` extensie bevat het pakket niet, dus installeer het expliciet. |
| Python 3.13 | De tests van de agent uit les 4 worden in CI uitgevoerd met versie 3.13. |
| GitHub CLI (`gh`) | Stelt variabelen in en controleert de vastgezette actiepinnen. |
| `jq` en `yq` (optioneel) | Voer de workflowstappen opnieuw uit op je computer. De templates gebruiken de kopieën die al op de door GitHub gehoste runners staan. |
| Toestemming om een Microsoft Entra-appregistratie aan te maken en rollen toe te wijzen aan het Foundry-project | OIDC heeft een identiteit voor de pipeline nodig. Vraag een beheerder om hulp als dat niet lukt. |

De templates lezen de naam van de modelimplementatie uit de `MODEL_DEPLOYMENT` variabele, en de cursus gebruikt `gpt-5.1` voor chat en voor de evaluatiebeoordelaar. Modellen worden volgens een gepubliceerd schema uitgefaseerd, dus controleer het [uitfaseringsschema van modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) voordat je een implementatie kiest voor een pipeline die maandenlang wordt uitgevoerd.

## Hoe het leveren van een agent verschilt van het leveren van een app

Een agentpipeline heeft dezelfde fasen als elke andere pipeline: bouwen, testen, implementeren en uitbrengen. Het verschil zit in wat elke fase kan garanderen.

| Aandachtspunt | Gewone app-pipeline | Agentpipeline |
| --- | --- | --- |
| Wat een geslaagde test betekent | Dezelfde invoer, dezelfde uitvoer. Je controleert op gelijkheid. | Dezelfde prompt levert telkens andere bewoordingen op. **Rooktestgevallen** controleren op losse, hoofdletterongevoelige deelreeksen om aan te tonen dat de agent werkt en binnen zijn domein blijft. Een **evaluatie** beoordeelt de kwaliteit: een beoordelaarsmodel scoort antwoorden op een dataset en de controle kijkt naar het slagingspercentage, niet naar "alles groen". |
| Wat er verandert zonder een commit | Bijna niets: afhankelijkheden zijn vastgezet. | De modelimplementatie (versies worden uitgefaseerd, quota's veranderen), tool-eindpunten en vectorstore-inhoud veranderen. Dezelfde commit kan zich volgende week anders gedragen, dus voer ook periodiek controles uit ([Les 12](../lesson-12-production-monitoring/README.md)). |
| Implementeren versus uitbrengen | De implementatie is de release. | `azd deploy` maakt een nieuwe, onveranderlijke agent **versie**. Het endpoint van de agent biedt de nieuwste versie aan, tenzij je een versie vastzet. Uitbrengen is een wijziging in de routering, dus zet eerst de productieversie vast. |
| Rollback | Implementeer de oude build opnieuw. | Laat het endpoint naar een oudere versie verwijzen. Versies blijven bestaan totdat je ze verwijdert en versienummers worden nooit opnieuw gebruikt. |
| Identiteiten | Eén implementatie-identiteit. | De pipeline-identiteit voert de implementatie uit. De eigen identiteit van elke agent roept tijdens uitvoering modellen en hulpprogramma's aan. Geef elke identiteit alleen de rollen die nodig zijn. |
| Omgevingen | Vaak één app met meerdere slots. | Learn raadt één Foundry-project per omgeving aan. |
| Kosten van een testrun | CPU-minuten. | Ook modeltokens. Een evaluatie met vijf rijen gebruikte ongeveer 10.000 tot 12.000 beoordelingstokens en duurde bij het opnieuw afspelen voor deze les ongeveer een minuut. |

## Wat zit er in deze les

| Pad | Wat het is |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push naar `main`: bouwen en testen, implementeren in staging, een rooktest uitvoeren en na goedkeuring naar productie promoveren. |
| `workflows/evaluate-agent.yml` | Pull-requestcontrole: offline controles voor iedereen, een live evaluatie voor pull requests uit dezelfde repository. |
| `smoke-cases.json` | Vijf opnieuw af te spelen rooktestgevallen in dezelfde opmaak als de rooktestworkflow van de cursus. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | De evaluatiedefinitie en de dataset met vijf rijen. |
| `evals/evidence.jq` | Bouwt het bewijsartefact op basis van een allowlist, zodat antwoorden van de agent de run nooit verlaten. |
| `rollback.md` | Het rollback-draaiboek. |

De workflows staan in deze map, niet in `.github/workflows/`, zodat ze nooit in de cursusrepository worden uitgevoerd. Kopieer ze naar je eigen repository om ze te gebruiken ([stap 5](#step-5-copy-and-adapt-the-templates)).

## De pipeline in één oogopslag

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Controle | Waar | De pipeline stopt wanneer |
| --- | --- | --- |
| Unittests | `build-test`, `offline-checks` | Een test van de agent mislukt of de agent geen tests heeft. |
| `azd ai agent doctor --local-only` | `build-test` | De projectdefinitie of pakketbestanden zijn defect. Aanmelden bij Azure is niet nodig. |
| Rooktestgevallen | `deploy-staging`, `promote-production` | Een geïmplementeerde versie niet antwoordt of buiten zijn rol treedt. |
| Slagingspercentage van de evaluatie | `live-eval` | Minder dan 80 procent van de rijen slaagt. |
| Omgevingsgoedkeuring | `evaluation`, `production` | Een vereiste beoordelaar geen goedkeuring heeft gegeven. |
| Controle van de aangeboden versie | `promote-production` | Het endpoint niet de versie aanbiedt die je zojuist hebt gepromoveerd. |

## Stap 1: Voer de controles uit op je computer

Voer uit wat de `build-test` taak uitvoert, zodat een rode pipeline je niet verrast.

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

Voer daarna de offline projectcontrole uit. Aanmelden is niet nodig: tijdelijke waarden vervangen het Foundry-project.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

De opdracht eindigt met 0 als minstens één controle is geslaagd en geen enkele is mislukt, met 1 als een controle is mislukt en met 2 als alle controles zijn overgeslagen. `azd env new` maakt de nieuwe omgeving de standaardomgeving. Verwijder dus, wanneer je klaar bent, de `.azure/offline` map en voer `azd env select <your-environment>` uit om terug te gaan naar je eigen omgeving.

## Stap 2: Speel de rooktestgevallen opnieuw af

`smoke-cases.json` heeft dezelfde opmaak als het bestand dat de rooktestworkflow van de cursus gebruikt. Elk geval stuurt een prompt naar het Responses-endpoint van de agent en controleert het antwoord:

| Bewering | Betekenis |
| --- | --- |
| `status` | De HTTP-status moet overeenkomen. |
| `contains_any` | Minstens één van de woorden moet voorkomen. |
| `contains_all` | Alle woorden moeten voorkomen. |
| `contains_none` | Geen van de woorden mag voorkomen. |

Bij het vergelijken wordt hoofdlettergebruik genegeerd, zodat andere bewoordingen van de agent geen probleem zijn. `save_response_id_as` en `use_previous_response_id` koppelen twee beurten aan elkaar. Zo `threading-turn-2` controleert of de agent onthoudt wat je hebt gezegd.

Houd het aantal rooktestgevallen klein om kosten te besparen. Ze tonen aan dat de agent werkt en binnen zijn domein blijft. De evaluatie beoordeelt de kwaliteit.

De pipeline voert deze gevallen uit met de `JFolberth/ai-smoketest` actie. Je kunt hetzelfde runnerscript, vastgezet op dezelfde commit, op je laptop uitvoeren. Implementeer eerst de agent en lees de versie uit die is aangemaakt:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

De `show` uitvoer bevat id's, dus lees alleen de velden die je nodig hebt: `name`, `version` en `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

Vervang `--agent-version 1` door de gerapporteerde versie `show` . Laat de vlag weg om de versie te testen die het endpoint aanbiedt. Stel `FOUNDRY_PROJECT_ENDPOINT` in op `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Verwijder `smoke-tests.py` wanneer je klaar bent. Het is een gedownloade kopie en maakt geen deel uit van de les.

## Stap 3: Laat GitHub zich zonder geheim aanmelden bij Azure

OpenID Connect (OIDC) laat een workflow een kortlevend GitHub-token inwisselen voor een Azure-token. Je slaat geen wachtwoord op. Azure vertrouwt een **gefedereerde referentie** die aangeeft: tokens uit deze repository met dit onderwerp mogen als deze app optreden. De `azure/login` actie voert de uitwisseling uit. `azd config set auth.useAzCliAuth true` laat azd vervolgens dezelfde Azure CLI-sessie opnieuw gebruiken.

Je kunt de identiteit op twee manieren aanmaken:

| | `azd pipeline config` | Handmatig (portal of `az`) |
| --- | --- | --- |
| Inspanning | Eén interactieve opdracht. | Meer stappen. |
| Rollen | Wijst standaard Contributor en User Access Administrator toe. `--principal-role` wijzigt de rollen. | Je wijst de rollen toe die Learn vermeldt: **Foundry User** en **Contributor** voor het Foundry-project. |
| Gefedereerde referenties | Alleen onderwerpen voor branches en pull requests. | Eén voor elk onderwerp dat je gebruikt, inclusief omgevingen. |
| Variabelen | Schrijft repositoryvariabelen weg. | Je schrijft ze zelf weg. |
| Geschikt voor | Leren in een sandboxabonnement. | Gedeelde en productieabonnementen. |

### Wat `azd pipeline config` doet

`azd pipeline config` is interactief. Het kan niet met `--no-prompt`, ook niet als azd in CI zelf de modus zonder prompts inschakelt. Omdat de opdracht je tenant wijzigt, heeft deze les **niet** uitgevoerd. De onderstaande beschrijving is afkomstig uit de helptekst van de opdracht en de azd 1.40.2-broncode.

```bash
azd pipeline config
```

De opdracht:

1. Maakt een Microsoft Entra-appregistratie en serviceprincipal aan of hergebruikt deze (`--principal-id`, `--principal-name`).
2. Wijst er rollen aan toe. Standaard zijn dat Contributor en User Access Administrator voor je abonnement, veel meer dan een implementatiepipeline nodig heeft.
3. Voegt gefedereerde referenties toe met de issuer `https://token.actions.githubusercontent.com` en de doelgroep `api://AzureADTokenExchange`. De onderwerpen zijn `repo:<owner>/<repo>:pull_request`, je huidige branch en `main`.
4. Stelt repository **variabelen**, in, geen geheimen: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` en `AZURE_CLIENT_ID`. Deze id's zijn geen referenties. Geheimen komen alleen uit `pipeline.secrets` in `azure.yaml`.
5. Voegt een standaard- `.github/workflows/azure-dev.yml` toe als je repository er nog geen heeft. Deze is niet vastgezet en heeft een top-level `id-token: write`, dus gebruik in plaats daarvan de templates uit deze les.

Het maakt **geen** federated credentials voor GitHub-omgevingen aan. Als je een oudere azd hebt gebruikt en je Bicep- of Terraform-parameters aanhalingstekens, backslashes of regeleinden bevatten, voer dit dan opnieuw uit nadat je hebt bijgewerkt naar azd 1.40.2, omdat deze release heeft gewijzigd hoe die waarden worden opgeslagen (zie de releaseopmerkingen in [Bronnen](#sources)).

Gebruik niet `--auth-type client-credentials` voor deze pipeline. Dit maakt een langlevend geheim aan, precies wat OIDC voorkomt.

### De omgevingsreferenties toevoegen

Een job die `environment:` krijgt het OIDC-subject `repo:<owner>/<repo>:environment:<name>`. Elk van de drie omgevingen in de sjablonen heeft een eigen federated credential nodig:

| Job | Omgeving | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Sla dit op als `credential-production.json`, en herhaal dit vervolgens voor de andere twee met hun eigen naam en subject. Deze stap is niet uitgevoerd voor de les:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

Geef de identiteit vervolgens de rollen die Learn vermeldt voor codedistributie, **Foundry User** en **Contributor**, voor het beoogde Foundry-project. Beperk de toewijzing tot het project, niet het abonnement. Voor containerdistributies zijn extra Azure Container Registry-rollen nodig. Gebruik een afzonderlijk Foundry-project en idealiter een afzonderlijke identiteit voor productie.

## Stap 4: Maak de omgevingen en variabelen aan

Maak de omgevingen aan in **Instellingen** > **Omgevingen**:

| Omgeving | Gebruikt door | Beveiliging |
| --- | --- | --- |
| `evaluation` | De live evaluatie van de pull-aanvraag | Vereiste beoordelaars. Een pull-aanvraag uit dezelfde repository kan het workflowbestand aanpassen, dus deze goedkeuring voorkomt dat niet-beoordeelde code toegang krijgt tot Azure. |
| `staging` | Naar staging distribueren | Distributietakken: `main` uitsluitend. |
| `production` | Naar productie promoveren | Vereiste beoordelaars (maximaal zes), **Zelfbeoordeling voorkomen**, distributietakken: `main` uitsluitend. |

De `environment:` van een job bepaalt welke omgevingsvariabelen en geheimen deze leest. Omgevingsgeheimen zijn pas beschikbaar voor een job nadat de goedkeuringen zijn verleend. Daarom lezen de sjablonen de Foundry-waarden uit elke omgeving. De enige uitzondering is `AGENT_EVAL_ENABLED`: de `live-eval` van de job `if:` wordt geëvalueerd voordat de omgeving bekend is, dus die schakelaar moet een **repository-** variabele zijn.

Voeg deze variabelen toe aan **elke** omgeving, met de eigen waarden van die omgeving. Gebruik `gh variable set` of de instellingenpagina:

| Naam | Waarde |
| --- | --- |
| `AZURE_CLIENT_ID` | De toepassings- (client-) id van de app-registratie. |
| `AZURE_TENANT_ID` | Je Entra-tenant-id. |
| `AZURE_SUBSCRIPTION_ID` | Het abonnement met het Foundry-project. |
| `AZURE_LOCATION` | De regio van het project, bijvoorbeeld `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | De Azure-resource-id van het project, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | De naam van de modelimplementatie in dat project, bijvoorbeeld `gpt-5.1`. |
| `VECTOR_STORE_ID` | De vector store waarin de agent van les 4 zoekt. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Schakel vervolgens de live evaluatie in. Deze staat uit totdat je de volgende repositoryvariabele instelt:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Geheimen of variabelen?

| Waarde | Opslaan als | Waarom |
| --- | --- | --- |
| Client-, tenant- en abonnements-id's | Variabele (of een omgevingsgeheim als je organisatie dat liever heeft) | Ze identificeren de identiteit. Het zijn geen referenties: het subject van de federated credential bepaalt wie zich kan aanmelden. De sjablonen lezen `secrets.X || vars.X`, dus beide opties werken. |
| Foundry-eindpunt, project-id, modelnaam | Variabele | Configuratie. |
| Wachtwoorden, sleutels, clientgeheimen | Nergens. | OIDC maakt ze overbodig. Als je er toch een toevoegt, sla deze dan op als omgevingsgeheim en druk deze nooit af. |

## Stap 5: Kopieer de sjablonen en pas ze aan

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

Wijzig dit voordat je pusht:

| Waar | Wat |
| --- | --- |
| `env:` bovenaan elk bestand | `AGENT_DIR`, `SERVICE` (de servicenaam in `azure.yaml`), `SMOKE_CASES`, en de vastgezette versies. |
| `paths:` filters | Filters kunnen `env`niet lezen, dus wijzig ook de letterlijke paden. |
| `PASS_RATE`, `MAX_ROWS` | De drempelwaarde van de gate en de limiet voor de datasetgrootte in `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` en je eigen dataset. |

Elke actie in de sjablonen is vastgezet op een volledige commit-SHA, met de versie in een afsluitende opmerking. Controleer elke vastgezette versie zelf. Met deze opdracht wordt de commit weergegeven waarnaar de tag verwijst:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Voor `actions/checkout` op `v7.0.1` wordt `3d3c42e5aac5ba805825da76410c181273ba90b1`weergegeven, de waarde in de sjablonen.

## Hoe de distributieworkflow werkt

`deploy-hosted-agent.yml` wordt uitgevoerd bij een push naar `main` waarbij de agent, de rooktestgevallen of de workflow zijn gewijzigd, en op aanvraag. De topniveaus `permissions` zijn leeg. Elke job vraagt alleen de machtigingen die nodig zijn, en alleen de twee distributiejobs krijgen `id-token: write`.

### Bouwen en testen

`build-test` heeft geen toegang tot Azure. De job installeert de afhankelijkheden van de agent, voert de unittests uit (en mislukt als er geen tests zijn, omdat een pipeline zonder tests niets afschermt), valideert `smoke-cases.json` met `jq`, en voert vervolgens `azd ai agent doctor --local-only` uit met tijdelijke waarden.

### Naar staging distribueren

`deploy-staging` wordt uitgevoerd in de `staging` omgeving, één tegelijk (`cancel-in-progress: false`, zodat een nieuwere uitvoering wacht in plaats van een distributie halverwege te onderbreken). De job meldt zich aan met OIDC en voert vervolgens het volgende uit:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` wordt uitgevoerd op een nieuwe runner, dus stelt de workflow alle waarden in die de `azure.yaml` nodig heeft: de tenant, het projecteindpunt en de project-id, de modelimplementatie en de vector store. De workflow schrijft de uitvoer van `show` naar een bestand onder `$RUNNER_TEMP` en drukt alleen de versie en status af. De status moet `active`zijn. Vervolgens worden de rooktestgevallen uitgevoerd voor precies die versie.

Voordat de workflow distribueert, controleert deze of `azure.yaml` vermeld staat in de `.agentignore`van de agent. azd verpakt `azure.yaml` de code mee, tenzij je dit uitsluit, en de productiejob past `azure.yaml` aan in de werkruimte van de runner. Zonder deze uitsluiting zou een wijziging in de routering het pakket veranderen en een nieuwe versie aanmaken.

### Naar productie promoveren

`promote-production` wacht op een beoordelaar. Een beoordelaar kan uren na de push goedkeuren, dus begint de job met een controle: als `main` een nieuwere commit bevat dan de commit die deze uitvoering heeft gebouwd, stopt de job. Keur in plaats daarvan de nieuwere uitvoering goed. Daarna:

1. **Zoek de versie die momenteel in productie wordt aangeboden.** Een nieuwe runner heeft geen azd-status voor de agent, dus vraagt de job de Foundry REST API welke versie het eindpunt aanbiedt. Een 404 betekent dat dit de eerste release is.
2. **Zet productie vast op die versie.** Het eindpunt volgt de nieuwste versie, tenzij een versieselector anders aangeeft, en `azd deploy` past de selector toe in `azure.yaml`. Daarom schrijft de job een regel van 100 procent voor de huidige versie naar `azure.yaml`, voert vervolgens `azd ai agent endpoint update "$SERVICE" --force --no-prompt` uit en controleert het resultaat met `azd ai agent endpoint show "$SERVICE" -o json`. Er wordt geen nieuwe versie aangemaakt.
3. **Distribueer de kandidaatversie.** `azd deploy --no-prompt` maakt de nieuwe versie aan. Productie blijft de vastgezette versie aanbieden.
4. **Voer een rooktest uit op de kandidaatversie** via een sessie die aan een versie is vastgezet. Een vastgezette sessie blijft bij de kandidaatversie terwijl de compute ervan wordt uitgevoerd. Na de time-out voor inactiviteit (standaard 15 minuten) wordt de sessie hervat op de versie van het eindpunt.
5. **Promoveren.** Schrijf een regel van 100 procent voor de kandidaatversie en voer `endpoint update` opnieuw uit.
6. **Verifiëren.** Een nieuw verzoek zonder sessie moet afkomstig zijn van de gepromoveerde versie. Het antwoord vermeldt de versie in `agent_reference.version`.
7. **Voer opnieuw een rooktest uit, zoals clients die zien**, zonder een versie.
8. **Terugdraaien bij fouten.** Als een stap na de promotie mislukt, zet de job de vorige versie opnieuw vast. De kandidaatversie wordt nooit verwijderd. Zie [rollback.md](rollback.md).

Drie details zijn belangrijk en werden allemaal waargenomen tijdens de herhaling voor deze les:

- De selector is een letterlijke waarde. azd breidt `${VAR}` binnen `agentEndpoint`niet uit, dus past de job het bestand aan in de werkruimte van de runner. De wijziging wordt nooit vastgelegd.
- De selector accepteert één regel op 100 procent. Een verdeling over twee regels werd afgewezen met HTTP 400, dus leiden de sjablonen al het verkeer naar één versie.
- De eerste release kan niet worden afgeschermd. Er is niets om vast te zetten en de standaardselector biedt de nieuwste versie aan. De goedkeuring en de rooktest in staging beschermen deze release nog steeds.

## Stap 6: Stel een evaluatie in als voorwaarde voor pull-aanvragen

`evaluate-agent.yml` heeft twee jobs.

**`offline-checks`** wordt uitgevoerd voor elke pull-aanvraag, ook die van forks. De job voert de tests van de agent uit, valideert de rooktestgevallen, controleert of de evaluatiedefinitie één agentdoel en ten minste één evaluator heeft, en mislukt als de dataset leeg is, een rij zonder `query`heeft, of meer dan `MAX_ROWS` rijen bevat. Er worden geen tokens verbruikt.

**`live-eval`** wordt alleen uitgevoerd als aan al deze voorwaarden is voldaan: de repositoryvariabele `AGENT_EVAL_ENABLED` is `true`, de pull-aanvraag komt uit dezelfde repository, is geen conceptversie en de auteur is niet Dependabot. Pull-aanvragen van forks en Dependabot krijgen geen geheimen en geen OIDC-token, dus komen ze nooit bij deze job terecht. De job:

1. Distribueert de code van de pull-aanvraag als een **tijdelijke agent** met de naam `<agent>-pr<number>-<run id>`, door de service een nieuwe naam te geven in de kopie van `azure.yaml`in de werkruimte van de runner. Elke pull-aanvraag test zijn eigen code en raakt de echte agent nooit aan.
2. Voert rooktests uit op de tijdelijke agent. Vijf goedkope verzoeken bewijzen dat de distributie werkt voordat de evaluatie tokens voor de beoordelaar verbruikt.
3. Registreert de evaluatie onder een naam die uniek is voor de uitvoering, start deze en wacht:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Bouwt een **bewijs-** artefact met `evals/evidence.jq`, schrijft een samenvattingstabel naar de job en laat de controle mislukken als de gate faalt.
5. Verwijdert altijd, ook bij een fout of annulering, de evaluatie en de tijdelijke agent:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Hoe het slaagpercentage werkt

`--fail-on "pass-rate=0.8"` deelt het aantal geslaagde rijen door het totale aantal rijen. Mislukte, foutgelopen en overgeslagen rijen tellen allemaal mee tegen de uitvoering, dus één defecte rij kost evenveel als één fout antwoord.

De definitie in `evals/azure.eval.yaml` gebruikt de ingebouwde `builtin.relevance` evaluator, die elk antwoord een score van 1 tot 5 geeft. Een rij slaagt wanneer de score de drempelwaarde van de evaluator haalt. Die is 3, tenzij je `initializationParameters.threshold`instelt. De herhaling bevestigde dat een drempelwaarde per evaluator wordt toegepast. Het beoordelingsmodel komt uit `MODEL_DEPLOYMENT`, dus voor de uitvoering is geen andere implementatie nodig.

Twee details kostten tijd tijdens de herhaling:

- **Koppel het antwoord aan `{{sample.output_text}}`.** De standaardtoewijzing stuurt `sample.output_items`door, wat fouten oplevert voor rijen waarin de agent de gehoste MCP-tool heeft aangeroepen. Rijen met fouten tellen mee tegen het slaagpercentage.
- **Gebruik voor de eerste uitvoering de evaluatienaam, niet de id.** `azd ai eval run start` heeft `--eval <name>` en `--path`. De `create` van een nieuwe runner maakt altijd een nieuwe evaluatiegroep aan. Daarom krijgt elke uitvoering een eigen naam en wordt de groep verwijderd.

### Exitcodes

Volgens Learn wordt de opdracht afgesloten met code 1 bij een kwaliteitsprobleem en bij een operationele fout. Tijdens de herhaling sloot azd 1.40.2 met `azure.ai.evaluations` 1.0.0-beta.2 af met **2** bij een kwaliteitsprobleem en **1** bij een operationele fout. De workflow beschouwt elke niet-nul-exitcode als een fout, dus is deze niet afhankelijk van het verschil. Je eigen scripts moeten hetzelfde doen.

### Wat het bewijs bevat

De ruwe export bevat de volledige antwoorden van de agent, een rapportlink en een gebruikersnaam, dus de workflow uploadt deze nooit. `evals/evidence.jq` kopieert uitsluitend een toelatingslijst: de gate-instellingen, de uitvoeringsstatus en aantallen, het tokenverbruik en voor elke rij de query, agentversie, evaluator, score, drempelwaarde, label en een beoordelingsreden van maximaal 300 tekens. De reden kan enkele woorden uit het antwoord citeren, dus behandel het artefact als gevoelig. Het wordt 14 dagen bewaard. De ruwe bestanden worden verwijderd tijdens de opschoonstap.

### Voer de gate zelf uit

Voordat je CI vertrouwt, voer je de gate uit op je geïmplementeerde agent. `evals/azure.eval.yaml` doelen `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

Neem `<run-id>` uit de `run start` uitvoer. Geef de afsluitcode van de gate door aan `--arg gate_exit`. `export.json` bevat volledige antwoorden en een rapportlink, dus wordt door git genegeerd. Verwijder het als je klaar bent. Vervang in PowerShell `"$FOUNDRY_PROJECT_ENDPOINT"` door `$env:FOUNDRY_PROJECT_ENDPOINT` en gebruik `cd lesson-13-agent-cicd\evals`.

### Alternatieven (Beta)

Learn beschrijft ook de `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), die agent-ID's accepteert als `name:version`. Deze is **Beta**, het is een veranderlijke tag en deze les heeft hem niet uitgevoerd. Als je deze gebruikt, pin hem dan op een beoordeelde commit, net als elke andere action hier.

### Een opmerking over de Evals API

De OpenAI Python-SDK geeft een melding dat de Evals API van het OpenAI-platform is verouderd, met een sluitingsdatum van 30 november 2026. De evaluaties voor deze les slaagden op 10 december 2026 nog steeds, en de Learn-pagina's voor `azd ai eval` en de GitHub Action, die die dag zijn gecontroleerd, vermelden de veroudering niet. Deze les gebruikt `azd ai eval`, het pad dat Learn documenteert voor pipelines. Controleer de Learn-pagina's opnieuw in [Bronnen](#sources) voordat je erop voortbouwt, en let op wijzigingen.

## Branchbeveiliging

Beveilig `main` in **Instellingen** > **Branches** (of een regelset):

- Vereis een pull request voordat er wordt samengevoegd, en vereis goedkeuring door Code Owners. Voeg een `CODEOWNERS` vermelding toe voor `.github/workflows/` zodat wijzigingen aan workflows moeten worden beoordeeld door de mensen die eigenaar zijn van de pipeline.
- Vereis de statuscontroles **Offlinecontroles** en **Evalueer de agent van het pull request**.
- Vereis dat branches up-to-date zijn voordat ze worden samengevoegd.
- Blokkeer force pushes en verwijderingen.

Een verplichte job die is **overgeslagen** wordt gerapporteerd als `Success` en blokkeert het samenvoegen niet. Zo komen pull requests vanuit forks, concept-pull requests en een niet-ingestelde `AGENT_EVAL_ENABLED` door de live gate. Beoordeel bij bijdragen vanuit forks de wijziging en push de branch vervolgens naar je repository, zodat het pull request uit dezelfde repository komt en de gate wordt uitgevoerd. Behandel een ontbrekende `AGENT_EVAL_ENABLED` als een uitgeschakelde gate, niet als een geslaagde gate.

## Kostenbeheersing

| Maatregel | Hoe de sjablonen deze toepassen |
| --- | --- |
| Padfilters | Beide workflows worden alleen uitgevoerd wanneer de agent, de evaluatie, de rooktests of het workflowbestand veranderen. |
| Gelijktijdigheid | De evaluatie annuleert een oudere uitvoering van hetzelfde pull request. De deploy-jobs worden daarentegen in de wachtrij gezet, zodat een implementatie nooit halverwege wordt afgebroken. |
| Regels voor overslaan | Concept-pull requests, pull requests vanuit forks en Dependabot-pull requests starten de live-job nooit. |
| Een schakelaar | De live-job blijft uitgeschakeld totdat `AGENT_EVAL_ENABLED` is `true`. |
| Een rijlimiet | `MAX_ROWS` (25) laat de offline-job mislukken voordat er tokens worden verbruikt. |
| Kleine datasets | Een evaluatie van vijf rijen gebruikte ongeveer 10 tot 12 duizend beoordelaarstokens en duurde 50 tot 75 seconden. |

Beoordelaarsaanroepen tellen mee voor het quotum van tokens per minuut van de implementatie, dus twee pull requests die tegelijk evalueren, kunnen bij een kleine implementatie HTTP 429-fouten krijgen. Gebruik dan een aparte implementatie voor CI. Als een runner uitvalt voordat de opschoonstap wordt uitgevoerd, blijven de tijdelijke agent en evaluatie achter. Ruim achtergebleven items zo nu en dan op: agents heten `<agent>-pr<number>-<run id>`, evaluaties heten `pr<number>-<run id>-<attempt>`. Een evaluatie verwijderen verwijdert niet de dataset die deze heeft gelezen: nadat de opdrachten uit deze les opnieuw waren uitgevoerd, stonden datasets met de naam `eval-data-<timestamp>` die overeenkwamen met `evals/dataset.jsonl` nog steeds in het project, dus ruim die ook op (zie [Opschonen](#clean-up)). Voer gates voor pull requests niet opnieuw uit volgens een schema. Doorlopende evaluatie van productie is [Les 12](../lesson-12-production-monitoring/README.md).

## Terugdraaien

`rollback.md` is het draaiboek. De korte versie: terugdraaien is een routeringswijziging, geen nieuwe implementatie. Pin het eindpunt met `azd ai agent endpoint update`op de laatst goede versie en controleer vervolgens welke versie antwoord geeft. Verwijder de slechte versie niet overhaast. Learn benadrukt expliciet dat verwijderen geen terugdraaiing is.

## Versterk de pipeline

| Oefening | Waarom |
| --- | --- |
| Pin elke action op een volledige commit-SHA, met de versie in een afsluitende opmerking | Tags veranderen. Een gecompromitteerde tag wordt met jouw machtigingen in je pipeline uitgevoerd. |
| Laat Dependabot de pins bijwerken | Zie het onderstaande fragment. Het werkt de SHA en de opmerking samen bij. |
| Schakel het repositorybeleid in dat volledige commit-SHA's voor actions vereist | Het platform weigert dan een niet-gepinde action, in plaats van op beoordeling te vertrouwen. |
| `permissions: {}` bovenaan en vervolgens per job | Een job krijgt niets waar die niet om heeft gevraagd. `id-token: write` verschijnt alleen bij jobs die zich aanmelden bij Azure. |
| `persist-credentials: false` bij checkout | Het token van de job blijft niet achter in de uitgecheckte repository. |
| Gebruik nooit `pull_request_target` met code uit het pull request | Deze wordt uitgevoerd met geheimen. Deze sjablonen gebruiken `pull_request`. |
| Zet nooit `${{ github.event.* }}` tekst in `run:` | Niet-vertrouwde titels en branchnamen worden shellcode. Geef ze door via `env:`. |
| Print niet `azd env get-values` of ruwe `azd ai agent show` uitvoer | Deze bevatten ID's en eindpunten. Print de twee velden die je nodig hebt. |
| Houd ID's uit step `env:` blokken die je niet kunt verbergen | GitHub toont de `env:` waarden van een stap bovenaan het logboek, dus geven de sjablonen uitvoerings-ID's door via bestanden in `$RUNNER_TEMP`. |
| Beoordeel wijzigingen aan `.github/workflows/` via Code Owners | Een pull request uit dezelfde repository kan de workflow aanpassen die toegang tot Azure krijgt. De goedkeuring van de `evaluation` omgeving is de tweede controle. |

Dependabot leest alleen workflows onder `.github/workflows/`, dus kopieer eerst de sjablonen. Sla dit op als `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Probleemoplossing

| Symptoom | Oorzaak | Oplossing |
| --- | --- | --- |
| `azure/login` mislukt met `AADSTS70021`, geen overeenkomend federatief identiteitsrecord | Het OIDC-onderwerp van de job heeft geen federatieve referentie. Jobs met `environment:` gebruiken een omgevingsonderwerp, en `azd pipeline config` maakt die niet aan. | Voeg een referentie toe voor `repo:<owner>/<repo>:environment:<name>` ([stap 3](#add-the-environment-credentials)). |
| `azure/login` kan geen ID-token ophalen | De job mist `id-token: write`. | Voeg de machtiging alleen aan die job toe. |
| `azd deploy` of `azd ai agent delete` mislukt met een autorisatiefout (meestal HTTP 403) | De identiteit heeft geen rol Foundry User of Contributor voor het project. | Wijs beide rollen toe op projectniveau. |
| `azd ai agent show` mislukt in een nieuwe azd-omgeving | `show` leest waarden die `azd deploy` naar de azd-omgeving schrijft, en een nieuwe runner heeft die nog niet. | Voer `show` uit na `azd deploy` in dezelfde job. `azd ai agent endpoint show` werkt in een nieuwe omgeving. |
| `azd ai agent doctor` (zonder `--local-only`) mislukt op **Hosted agents zijn actief** | De agent is nog niet geïmplementeerd in dat project. | Voer `azd deploy`uit. De pipeline gebruikt alleen `--local-only` voordat deze wordt geïmplementeerd. |
| "Stop als er een nieuwere commit is binnengekomen" | Je hebt een oudere uitvoering goedgekeurd of opnieuw uitgevoerd. | Keur de nieuwste uitvoering goed. Terugdraaien betekent opnieuw pinnen, niet opnieuw uitvoeren ([rollback.md](rollback.md)). |
| Een rooktest mislukt op `contains_any` | Er is een echte regressie opgetreden of de bewoording is veranderd. | Lees het antwoord in het joblogboek en voer dezelfde test uit vanaf je laptop ([stap 2](#step-2-replay-the-smoke-cases))en voer deze vervolgens uit als gewone aanvraag in |
| , en pas daarna de instructies aan of maak de toegestane formuleringen ruimer. `errored` rijen | De standaardtoewijzing van antwoorden veroorzaakt fouten bij rijen met toolaanroepen. | Koppel `response` aan `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` mislukt | De eerste uitvoering heeft de evaluatienaam en `--path`. | nodig. Geef de naam door, zoals de workflow doet. |
| De gate-stap eindigt met code 2 | Een kwaliteitsprobleem (zie [Afsluitcodes](#exit-codes)). | Lees de samenvattingstabel van de job en pas vervolgens de agent of de drempelwaarde aan. |
| `azd ai eval` waarschuwt dat de extensiestatus niet kon worden gelezen | `delete` werd buiten een azd-project uitgevoerd. De waarschuwing is onschadelijk. | Negeer dit. Controleer of de evaluatie is verwijderd. |
| De evaluatie krijgt een HTTP 429-fout | Het quotum van de beoordelaarsimplementatie is opgebruikt. | Wacht en voer opnieuw uit, verhoog het quotum of gebruik een aparte implementatie voor CI. |
| "Geen tests/test_*.py"-fout | De agent heeft geen unittests. | Voeg tests toe. Een pipeline zonder tests controleert niets. |
| Achtergebleven agents met de naam `<agent>-pr<number>-<run id>` | De opschoonstap is niet uitgevoerd. | Verwijder ze in de Foundry-portal. |

## Opschonen

Als je voor de oefening een echte pipeline hebt gebouwd, verwijder dan wat je hebt aangemaakt:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

De eerste opdracht verwijdert de agent die de `dev-onboarding` service in `azure.yaml` beschrijft, met al zijn versies. Voer deze uit in de agentmap: azd zoekt de servicenaam op in `azure.yaml`, dus een agentnaam die afwijkt van de servicenaam wordt geweigerd. Voeg `--version <number>` toe om één versie te verwijderen. `azd ai eval delete` verwijdert de evaluatie en de bijbehorende uitvoeringen, niet de dataset die deze heeft gelezen. Datasets met de naam `eval-data-<timestamp>` waarvan de rijen overeenkomen met je `evals/dataset.jsonl` blijven in het project staan, dus geef ze weer en verwijder ze ook. De datasetopdrachten komen uit de afzonderlijke Beta `azure.ai.dataset` extensie, en [Les 9](../lesson-9-agent-optimizer/README.md#clean-up) laat zien hoe je deze installeert, welke opdrachten je gebruikt en waarom je de rijen van een dataset moet controleren voordat je die op basis van een voorvoegsel verwijdert. Verwijder vervolgens de omgevingen in **Instellingen** > **Omgevingen** en de variabele `AGENT_EVAL_ENABLED` , en verwijder de gekopieerde workflows. Als je de app-registratie verwijdert, worden ook de federatieve referenties verwijderd.

## Wat is gevalideerd

Gecontroleerd op 10 december 2026 met azd 1.40.2, `azure.ai.agents` 1.3.1 en `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Live uitvoeren** tegen een tijdelijk Microsoft Foundry-project, door de opdrachten uit de workflows handmatig uit te voeren met een ontwikkelaarsidentiteit:

- De Lesson 4 `azure.yaml` overnemen in een tijdelijke map met `azd ai agent init --template`, en vervolgens `azd deploy --no-prompt`.
- De vijf rooktests (5 van de 5 geslaagd), zowel via het runnerscript in [Stap 2](#step-2-replay-the-smoke-cases) als via het gewone verzoek in [`rollback.md`](rollback.md), in bash en PowerShell.
- Het eindpunt op een versie pinnen, een nieuwe versie implementeren, deze promoten, de aangeboden versie controleren via `agent_reference.version`, terugdraaien en `azd ai agent delete --version`.
- De `.agentignore` wijziging: de eigen `.agentignore`, `azd package` van Lesson 4 plaatst `azure.yaml` in het codepakket. Met `azure.yaml` uitgesloten leverde het wijzigen van de versiekeuze en opnieuw uitvoeren van `azd deploy --no-prompt` geen nieuwe versie op.
- De evaluatiegate: `create`, `run start`, `run show --wait --fail-on`, `run output export`, en `delete`, inclusief het filter voor bewijsmateriaal, een drempelwaarde per evaluator en de afsluitcodes.
- De stroom waarbij voor elk pull request een tijdelijke agent wordt aangemaakt en opgeruimd.
- `azd ai agent doctor --local-only` (7 geslaagd, 0 mislukt, 8 overgeslagen).

**Offline gecontroleerd:** `tests/test_agent_cicd.py` parseert beide workflows en controleert de vastgezette versies, machtigingen, triggers, de smoke-tests, de evaluatiebestanden, het filter voor bewijsmateriaal en de opdrachten en vlaggen in deze README. `actionlint` 1.7.12 meldde met ShellCheck geen problemen voor een van beide sjablonen.

**Niet uitgevoerd:**

- Een workflowrun die op GitHub wordt gehost, dus goedkeuringen voor omgevingen, OIDC-aanmelding vanuit een runner, gelijktijdigheid terwijl een taak op goedkeuring wacht en het uploaden van artefacten zijn niet getest.
- `azd pipeline config` en `az ad app federated-credential create`. Hun beschrijvingen zijn afkomstig uit de helptekst en de broncode van azd.
- De `microsoft/ai-agent-evals` actie.
- De minimale set Azure-rollen. De replay gebruikte een ontwikkelaarsidentiteit.
- Of het verwijderen van een agent ook de Entra-agentidentiteit verwijdert.
- Afzonderlijke staging- en productieprojecten. De replay gebruikte één project voor beide fasen.

## Bronnen

- [CI instellen/CD voor gehoste agents met de Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (preview)
- [CI instellen/CD voor een gehoste agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Een evaluatie uitvoeren in een GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (preview)
- [Agentevaluaties uitvoeren met de azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (preview)
- [Overzicht van de Microsoft Foundry-evaluatie-extensie](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Gehoste agents promoveren naar productie met de Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gehoste agents beheren](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Levenscyclus van agentontwikkeling in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Gehoste agents in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Schema voor modeluitfasering](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Verifiëren bij Azure vanuit GitHub Actions met OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Ondersteuning voor CI verkennen in de Azure Developer CLI/CD-pipelines](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Releaseopmerkingen voor azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Over beveiligingsversterking met OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Omgevingen voor implementatie beheren](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referentie voor veilig gebruik](https://docs.github.com/en/actions/reference/security/secure-use)
- [Je acties up-to-date houden met Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Voorwaarden gebruiken om de uitvoering van taken te beheren](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) en [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Volgende stappen

- Houd de agent na de release in de gaten: [Les 12: productie bewaken](../lesson-12-production-monitoring/README.md).
- Verbeter de agent op basis van de traces voordat je de volgende release doet: [Les 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Voer geplande taken uit met je agent: [Les 10: routines](../lesson-10-routines/README.md).
- Geef de agent geheugen en vaardigheden: [Les 14: geheugen en vaardigheden](../lesson-14-memory-and-skills/README.md).
- Bekijk de implementatie zelf opnieuw: [Les 4](../lesson-4-agentdeployment/README.md) en [Les 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->