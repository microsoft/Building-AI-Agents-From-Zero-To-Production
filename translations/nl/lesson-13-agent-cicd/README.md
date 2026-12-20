# Les 13: Agents leveren met CI/CD

In lessen 4 en 5 hebt u de Developer Onboarding-agent handmatig geïmplementeerd met `azd deploy`. Dat werkt voor een eerste release. Voor de tiende werkt het niet: niemand weet meer welke versie live staat, niemand voert de controles opnieuw uit en een slechte promptwijziging bereikt gebruikers voordat iemand die heeft gelezen.

In deze les bouwt u een pipeline rond dezelfde agent. Elke pull request wordt geëvalueerd. Elke merge wordt gebouwd, getest en geïmplementeerd in staging, ondergaat een rooktest en wordt pas naar productie gepromoveerd nadat iemand daarvoor toestemming heeft gegeven. U krijgt twee kant-en-klare GitHub Actions-workflows, een rooktestbestand dat u op uw laptop opnieuw kunt uitvoeren, een kleine evaluatie en een draaiboek voor terugdraaien.

> **Status:** gecontroleerd op 10 december 2026. De `azd ai eval` opdracht (extensie `azure.ai.evaluations` 1.0.0-beta.2) en de `microsoft/ai-agent-evals` GitHub Action zijn **bèta**, en delen van de Learn-richtlijnen voor CI/CD voor gehoste agents zijn gemarkeerd als **(preview)**. Opdrachten en uitvoer kunnen veranderen. De Learn-pagina's staan vermeld onder [Bronnen](#sources).

> **Wat is gevalideerd:** de offline tests in `tests/test_agent_cicd.py` en `actionlint` controleren beide workflowsjablonen. De opdrachten die de workflows uitvoeren, zijn handmatig opnieuw afgespeeld tegen een tijdelijk Microsoft Foundry-project met azd 1.40.2 en `azure.ai.agents` 1.3.1. **Er is geen GitHub-gehoste workflow uitgevoerd en `azd pipeline config` is niet uitgevoerd.** De volledige lijst staat onder [Wat is gevalideerd](#what-is-validated).

## Leerdoelen

Na deze les kunt u:

- Uitleggen hoe het leveren van een agent verschilt van het leveren van een gewone app.
- Wachtwoordloze aanmelding van GitHub bij Azure instellen met (OIDC)en precies weten wat `azd pipeline config` aanmaakt.
- Pull requests blokkeren als het slagingspercentage van de evaluatie niet wordt gehaald met `azd ai eval`.
- Implementeren naar staging, een rooktest uitvoeren en na goedkeuring promoveren naar productie, zonder verkeer naar een niet-geteste versie te sturen.
- Terugdraaien door het eindpunt naar een versie te laten verwijzen waarvan bekend is dat die goed werkt.
- De pipeline goedkoop houden, veilig maken voor pull requests vanuit forks en beschermen tegen aanvallen op de toeleveringsketen.

## Vereisten

| U hebt nodig | Waarom |
| --- | --- |
| De gehoste agent uit les 4, minstens één keer geïmplementeerd | De pipeline implementeert `lesson-4-agentdeployment/hosted-agent`. |
| [Les 3](../lesson-3-agent-evals/README.md) (evaluaties) | De controle hergebruikt het idee van evaluators die door een beoordelaar worden gescoord. |
| Een GitHub-opslagplaats die u kunt beheren, met omgevingen | In omgevingen staan de goedkeuringen en variabelen per fase. Met het GitHub Free-abonnement zijn omgevingen alleen beschikbaar voor openbare opslagplaatsen. |
| Azure Developer CLI (`azd`) 1.40.2 of hoger | De sjablonen pinnen versie 1.40.2 vast. |
| De `azure.ai.agents` extensie (1.3.1) | Installeer deze met `azd extension install azure.ai.agents --version 1.3.1`. |
| De `azure.ai.evaluations` extensie (**bèta**, 1.0.0-beta.2) | Installeer deze met `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. De `microsoft.foundry` extensie bevat dit pakket niet, dus installeer het expliciet. |
| Python 3.13 | De tests van de agent uit les 4 draaien in CI op versie 3.13. |
| GitHub CLI (`gh`) | Stelt variabelen in en controleert de vastgepinde actieversies. |
| `jq` en `yq` (optioneel) | Speel de workflowstappen opnieuw af op uw computer. De sjablonen gebruiken de exemplaren die al op GitHub-gehoste runners staan. |
| Toestemming om een Microsoft Entra-appregistratie aan te maken en rollen toe te wijzen aan het Foundry-project | OIDC heeft een identiteit voor de pipeline nodig. Vraag een beheerder om hulp als u die niet kunt aanmaken. |

De sjablonen lezen de naam van de modelimplementatie uit de `MODEL_DEPLOYMENT` variabele en de cursus gebruikt `gpt-5.1` voor chat en voor de evaluatiebeoordelaar. Modellen worden volgens een gepubliceerd schema uitgefaseerd, dus controleer het [uitfaseringsschema voor modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) voordat u een implementatie kiest voor een pipeline die maandenlang zal draaien.

## Hoe het leveren van een agent verschilt van het leveren van een app

Een agentpipeline heeft dezelfde fasen als elke andere pipeline: bouwen, testen, implementeren en releasen. Het verschil zit in wat elke fase kan garanderen.

| Aspect | Gewone app-pipeline | Agentpipeline |
| --- | --- | --- |
| Wat een geslaagde test betekent | Dezelfde invoer, dezelfde uitvoer. U controleert op gelijkheid. | Dezelfde prompt levert elke keer andere bewoordingen op. **Rooktestgevallen** controleren op losse, hoofdletterongevoelige deelreeksen om aan te tonen dat de agent actief is en binnen zijn rol blijft. Een **evaluatie** beoordeelt de kwaliteit: een beoordelaarsmodel scoort antwoorden op een dataset en de controle kijkt naar het slagingspercentage, niet naar 'alles groen'. |
| Wat verandert zonder een commit | Vrijwel niets: afhankelijkheden zijn vastgezet. | De modelimplementatie (versies worden uitgefaseerd, quota veranderen), tool-eindpunten en de inhoud van de vectordatabase. Dezelfde commit kan zich volgende week anders gedragen, dus voer ook volgens een schema controles uit ([Les 12](../lesson-12-production-monitoring/README.md)). |
| Implementeren versus releasen | De implementatie is de release. | `azd deploy` maakt een nieuwe, onveranderlijke agent **versie**. Het eindpunt van de agent levert de nieuwste versie, tenzij u er een vastzet. Releasen is een wijziging van de routering, dus zet eerst de productieversie vast. |
| Terugdraaien | De oude build opnieuw implementeren. | Laat het eindpunt naar een oudere versie verwijzen. Versies blijven bestaan totdat u ze verwijdert en versienummers worden nooit opnieuw gebruikt. |
| Identiteiten | Eén implementatie-identiteit. | De pipeline-identiteit voert de implementatie uit. De eigen identiteit van elke agent roept modellen en tools aan tijdens de uitvoering. Geef elke identiteit alleen de rollen die nodig zijn. |
| Omgevingen | Vaak één app met meerdere slots. | Learn raadt één Foundry-project per omgeving aan. |
| Kosten van een testrun | CPU-minuten. | Ook modeltokens. Een evaluatie met vijf rijen gebruikte ongeveer 10.000 tot 12.000 beoordelingstokens en duurde ongeveer een minuut toen deze voor deze les opnieuw werd afgespeeld. |

## Wat staat er in deze les

| Pad | Inhoud |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push naar `main`: bouwen en testen, implementeren naar staging, een rooktest uitvoeren en daarna na goedkeuring promoveren naar productie. |
| `workflows/evaluate-agent.yml` | Pull-requestcontrole: offline controles voor iedereen, een live evaluatie voor pull requests vanuit dezelfde opslagplaats. |
| `smoke-cases.json` | Vijf opnieuw uitvoerbare rooktestgevallen in hetzelfde formaat als de rooktestworkflow van de cursus. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | De evaluatiedefinitie en de dataset met vijf rijen. |
| `evals/evidence.jq` | Bouwt het bewijsartefact op basis van een toegestane lijst, zodat antwoorden van de agent de run nooit verlaten. |
| `rollback.md` | Het draaiboek voor terugdraaien. |

De workflows staan in deze map, niet in `.github/workflows/`, zodat ze nooit in de opslagplaats van de cursus worden uitgevoerd. Kopieer ze naar uw eigen opslagplaats om ze te gebruiken ([stap 5](#step-5-copy-and-adapt-the-templates)).

## De pipeline in één oogopslag

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Controle | Waar | De pipeline wordt gestopt wanneer |
| --- | --- | --- |
| Unittests | `build-test`, `offline-checks` | Een agenttest mislukt of de agent geen tests heeft. |
| `azd ai agent doctor --local-only` | `build-test` | De projectdefinitie of pakketbestanden zijn defect. Er is geen aanmelding bij Azure. |
| Rooktestgevallen | `deploy-staging`, `promote-production` | Een geïmplementeerde versie antwoordt niet of wijkt af van zijn rol. |
| Slagingspercentage van evaluatie | `live-eval` | Minder dan 80 procent van de rijen slaagt. |
| Omgevingsgoedkeuring | `evaluation`, `production` | Een verplichte beoordelaar heeft geen goedkeuring gegeven. |
| Controle van geleverde versie | `promote-production` | Het eindpunt levert niet de versie die u zojuist hebt gepromoveerd. |

## Stap 1: Voer de controles uit op uw computer

Voer uit wat de `build-test` taak uitvoert, zodat een rode pipeline u nooit verrast.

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

Voer daarna de offline projectcontrole uit. Hiervoor hoeft u zich niet aan te melden: tijdelijke waarden staan op de plaats van het Foundry-project.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

De opdracht eindigt met 0 als minstens één controle is geslaagd en geen enkele is mislukt, met 1 als een controle is mislukt en met 2 als alle controles zijn overgeslagen. `azd env new` maakt de nieuwe omgeving de standaardomgeving. Verwijder daarom na afloop de map `.azure/offline` en voer `azd env select <your-environment>` uit om terug te gaan naar uw eigen omgeving.

## Stap 2: Speel de rooktestgevallen opnieuw af

`smoke-cases.json` heeft hetzelfde formaat als het bestand dat de rooktestworkflow van de cursus gebruikt. Elk geval stuurt een prompt naar het Responses-eindpunt van de agent en controleert het antwoord:

| Controle | Betekenis |
| --- | --- |
| `status` | De HTTP-status moet overeenkomen. |
| `contains_any` | Minstens één van de woorden moet voorkomen. |
| `contains_all` | Alle woorden moeten voorkomen. |
| `contains_none` | Geen van de woorden mag voorkomen. |

Bij het vergelijken wordt geen onderscheid gemaakt tussen hoofdletters en kleine letters, zodat andere bewoordingen van de agent zijn toegestaan. `save_response_id_as` en `use_previous_response_id` koppelen twee beurten aan elkaar, zoals `threading-turn-2` controleert of de agent onthoudt wat u hebt gezegd.

Houd rooktestgevallen beperkt en goedkoop. Ze bewijzen dat de agent actief is en binnen zijn rol blijft. De evaluatie beoordeelt de kwaliteit.

De pipeline voert deze gevallen uit met de `JFolberth/ai-smoketest` actie. U kunt hetzelfde runnerscript, vastgezet op dezelfde commit, uitvoeren vanaf uw laptop. Implementeer eerst de agent en lees de versie die is aangemaakt:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

De `show` uitvoer bevat id's, dus lees alleen de velden die u nodig hebt: `name`, `version` en `status`.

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

Vervang `--agent-version 1` door de versie `show` die is gerapporteerd. Laat de vlag weg om de versie te testen die het eindpunt levert. Stel `FOUNDRY_PROJECT_ENDPOINT` in op `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Verwijder `smoke-tests.py` wanneer u klaar bent. Het is een gedownloade kopie en maakt geen deel uit van de les.

## Stap 3: Laat GitHub zich zonder geheim aanmelden bij Azure

OpenID Connect (OIDC) laat een workflow een kortlevend GitHub-token omwisselen voor een Azure-token. U slaat geen wachtwoord op. Azure vertrouwt een **gefedereerde referentie** die bepaalt dat tokens uit deze opslagplaats, met dit onderwerp, zich mogen voordoen als deze app. De `azure/login` actie voert de uitwisseling uit. `azd config set auth.useAzCliAuth true` laat azd vervolgens dezelfde Azure CLI-sessie opnieuw gebruiken.

U kunt de identiteit op twee manieren aanmaken:

| | `azd pipeline config` | Handmatig (portal of `az`) |
| --- | --- | --- |
| Inspanning | Eén interactieve opdracht. | Meer stappen. |
| Rollen | Wijst standaard Contributor en User Access Administrator toe. `--principal-role` wijzigt de rollen. | U wijst de rollen toe die Learn vermeldt: **Foundry User** en **Contributor** op het Foundry-project. |
| Gefedereerde referenties | Alleen onderwerpen voor branches en pull requests. | Eén voor elk onderwerp dat u gebruikt, inclusief omgevingen. |
| Variabelen | Schrijft opslagplaatsvariabelen weg. | U schrijft ze zelf weg. |
| Geschikt voor | Leren in een sandboxabonnement. | Gedeelde en productieabonnementen. |

### Wat `azd pipeline config` doet

`azd pipeline config` is interactief. Het kan niet met `--no-prompt`, zelfs niet wanneer azd in CI zelf de modus zonder prompts inschakelt. Omdat de opdracht uw tenant wijzigt, heeft deze les **de opdracht niet** uitgevoerd. De onderstaande beschrijving is gebaseerd op de opdrachthelp en de broncode van azd 1.40.2.

```bash
azd pipeline config
```

De opdracht:

1. Maakt een Microsoft Entra-appregistratie en service-principal aan, of hergebruikt deze (`--principal-id`, `--principal-name`).
2. Wijst er rollen aan toe. Standaard zijn dat Contributor en User Access Administrator voor uw abonnement, veel meer dan een implementatiepipeline nodig heeft.
3. Voegt gefedereerde referenties toe met de uitgever `https://token.actions.githubusercontent.com` en de doelgroep `api://AzureADTokenExchange`. De onderwerpen zijn `repo:<owner>/<repo>:pull_request`, uw huidige branch en `main`.
4. Stelt opslagplaats **variabelen in**, , geen geheimen: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` en `AZURE_CLIENT_ID`. Deze id's zijn geen referenties. Geheimen komen uitsluitend uit `pipeline.secrets` in `azure.yaml`.
5. Voegt een standaard `.github/workflows/azure-dev.yml` toe als uw opslagplaats er nog geen heeft. Deze is niet vastgezet en heeft een eigenschap op het hoogste niveau `id-token: write`, dus gebruik in plaats daarvan de sjablonen uit deze les.

Het creëert **geen** federated credentials voor GitHub-omgevingen. Als je een oudere azd hebt gebruikt en je Bicep- of Terraform-parameters aanhalingstekens, backslashes of regeleinden bevatten, voer dit dan opnieuw uit nadat je hebt bijgewerkt naar azd 1.40.2, omdat die release heeft gewijzigd hoe die waarden worden opgeslagen (zie de releaseopmerkingen in [Bronnen](#sources)).

Gebruik `--auth-type client-credentials` niet voor deze pipeline. Deze maakt een langlevend geheim aan, precies wat OIDC voorkomt.

### Voeg de omgevingsreferenties toe

Een job die `environment:` krijgt het OIDC-onderwerp `repo:<owner>/<repo>:environment:<name>`. Elk van de drie omgevingen in de templates heeft een eigen federated credential nodig:

| Job | Omgeving | Onderwerp |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Sla dit op als `credential-production.json`, en herhaal dit vervolgens voor de andere twee met hun eigen naam en onderwerp. Deze stap is niet uitgevoerd voor de les:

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

Wijs de identiteit vervolgens de rollen toe die Learn vermeldt voor code-implementatie, **Foundry User** en **Contributor**, voor het doelproject in Foundry. Beperk de toewijzing tot het project, niet het abonnement. Voor containerimplementaties zijn extra Azure Container Registry-rollen nodig. Gebruik voor productie een apart Foundry-project en bij voorkeur ook een aparte identiteit.

## Stap 4: Maak de omgevingen en variabelen aan

Maak de omgevingen aan in **Instellingen** > **Omgevingen**:

| Omgeving | Gebruikt door | Beveiliging |
| --- | --- | --- |
| `evaluation` | De live evaluatie van de pull request | Vereiste reviewers. Een pull request uit dezelfde repository kan het workflowbestand wijzigen, dus deze goedkeuring voorkomt dat niet-beoordeelde code toegang krijgt tot Azure. |
| `staging` | Implementeren naar staging | Implementatiebranches: `main` alleen. |
| `production` | Promoveren naar productie | Vereiste reviewers (maximaal zes), **Zelfbeoordeling voorkomen**, implementatiebranches: `main` alleen. |

De `environment:` van een job bepaalt van welke omgeving de variabelen en geheimen worden gelezen, en omgevingsgeheimen zijn pas beschikbaar voor een job nadat de goedkeuringen zijn verleend. Daarom lezen de templates de Foundry-waarden uit elke omgeving. De enige uitzondering is `AGENT_EVAL_ENABLED`: de `live-eval` van de job `if:` wordt geëvalueerd voordat de omgeving bekend is, dus die schakelaar moet een **repository-** variabele zijn.

Voeg deze variabelen toe aan **elke** omgeving, met de eigen waarden voor die omgeving. Gebruik `gh variable set` of de instellingenpagina:

| Naam | Waarde |
| --- | --- |
| `AZURE_CLIENT_ID` | De toepassings- (client-) id van de app-registratie. |
| `AZURE_TENANT_ID` | De id van je Entra-tenant. |
| `AZURE_SUBSCRIPTION_ID` | Het abonnement waarin het Foundry-project staat. |
| `AZURE_LOCATION` | De regio van het project, bijvoorbeeld `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | De Azure-resource-id van het project, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | De naam van de modelimplementatie in dat project, bijvoorbeeld `gpt-5.1`. |
| `VECTOR_STORE_ID` | De vector store waarin de agent van les 4 zoekt. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Schakel vervolgens de live evaluatie in. Deze staat uit totdat je deze repositoryvariabele instelt:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Geheimen of variabelen?

| Waarde | Opslaan als | Waarom |
| --- | --- | --- |
| Client-, tenant- en abonnements-id's | Variabele (of een omgevingsgeheim als je organisatie daar de voorkeur aan geeft) | Ze identificeren de identiteit. Het zijn geen referenties: het onderwerp van de federated credential bepaalt wie zich kan aanmelden. De templates lezen `secrets.X || vars.X`, dus beide opties werken. |
| Foundry-eindpunt, project-id, modelnaam | Variabele | Configuratie. |
| Wachtwoorden, sleutels, clientgeheimen | Nergens. | OIDC maakt ze overbodig. Als je er een toevoegt, sla die dan op als omgevingsgeheim en druk deze nooit af. |

## Stap 5: Kopieer de templates en pas ze aan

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

Wijzig deze waarden voordat je pusht:

| Waar | Wat |
| --- | --- |
| `env:` bovenaan elk bestand | `AGENT_DIR`, `SERVICE` (de servicenaam in `azure.yaml`), `SMOKE_CASES`, en de vastgezette versies. |
| `paths:` filters | Filters kunnen `env`niet lezen, dus wijzig ook de letterlijke paden. |
| `PASS_RATE`, `MAX_ROWS` | De drempelwaarde van de gate en de limiet voor de datasetgrootte in `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` en je eigen dataset. |

Elke actie in de templates is vastgezet op een volledige commit-SHA, met de versie in een afsluitende opmerking. Controleer elke vastgezette versie zelf. De opdracht toont de commit waarnaar de tag verwijst:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Voor `actions/checkout` bij `v7.0.1` toont dit `3d3c42e5aac5ba805825da76410c181273ba90b1`, de waarde in de templates.

## Hoe de implementatieworkflow werkt

`deploy-hosted-agent.yml` wordt uitgevoerd bij een push naar `main` die de agent, de smoke-tests of de workflow wijzigt, en op verzoek. De top-level `permissions` zijn leeg. Elke job vraagt alleen om wat die nodig heeft, en alleen de twee implementatiejobs krijgen `id-token: write`.

### Bouwen en testen

`build-test` heeft geen toegang tot Azure. Deze installeert de afhankelijkheden van de agent, voert de unittests uit (en mislukt als er geen tests zijn, omdat een pipeline zonder tests niets controleert), valideert `smoke-cases.json` met `jq`, en voert vervolgens `azd ai agent doctor --local-only` uit met tijdelijke waarden.

### Implementeren naar staging

`deploy-staging` wordt uitgevoerd in de `staging` omgeving, één tegelijk (`cancel-in-progress: false`, zodat een nieuwere uitvoering wacht in plaats van een implementatie halverwege af te breken). De job meldt zich aan met OIDC en voert vervolgens het volgende uit:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` wordt uitgevoerd op een nieuwe runner, dus de workflow stelt elke waarde in die de `azure.yaml` van de agent nodig heeft: de tenant, het projecteindpunt en de project-id, de modelimplementatie en de vector store. De workflow schrijft de uitvoer van `show` naar een bestand onder `$RUNNER_TEMP` en drukt alleen de versie en status af. De status moet `active`zijn. Vervolgens worden de smoke-tests uitgevoerd tegen precies die versie.

Voordat de workflow implementeert, controleert deze of `azure.yaml` vermeld staat in de `.agentignore`van de agent. azd verpakt `azure.yaml` samen met de code, tenzij je deze uitsluit, en de productiejob wijzigt `azure.yaml` in de werkruimte van de runner. Zonder deze uitsluiting zou een wijziging in de routering het pakket wijzigen en een nieuwe versie aanmaken.

### Promoveren naar productie

`promote-production` wacht op een reviewer. Een reviewer kan pas uren na de push goedkeuren, dus begint de job met een controle: als `main` een nieuwere commit heeft dan de commit die deze uitvoering heeft gebouwd, stopt de job. Keur in plaats daarvan de nieuwere uitvoering goed. Vervolgens:

1. **Zoek de versie die momenteel in productie wordt aangeboden.** Een nieuwe runner heeft geen azd-status voor de agent, dus vraagt de job aan de Foundry REST API welke versie het eindpunt aanbiedt. Een 404 betekent dat dit de eerste release is.
2. **Zet productie vast op die versie.** Het eindpunt volgt de nieuwste versie, tenzij een versie-selector iets anders aangeeft, en `azd deploy` past de selector toe in `azure.yaml`. Daarom schrijft de job een regel van 100 procent voor de huidige versie naar `azure.yaml`, voert vervolgens `azd ai agent endpoint update "$SERVICE" --force --no-prompt` uit en controleert het resultaat met `azd ai agent endpoint show "$SERVICE" -o json`. Er wordt geen nieuwe versie aangemaakt.
3. **Implementeer de kandidaatversie.** `azd deploy --no-prompt` maakt de nieuwe versie aan. Productie blijft de vastgezette versie aanbieden.
4. **Voer een smoke-test uit op de kandidaatversie** via een sessie die aan een versie is vastgemaakt. Een vastgemaakte sessie blijft bij de kandidaatversie terwijl de berekening ervan wordt uitgevoerd. Na de time-out voor inactiviteit (standaard 15 minuten) wordt de sessie hervat op de versie van het eindpunt.
5. **Promoveer.** Schrijf een regel van 100 procent voor de kandidaatversie en voer `endpoint update` opnieuw uit.
6. **Controleer.** Een nieuw verzoek zonder sessie moet afkomstig zijn van de gepromoveerde versie. Het antwoord vermeldt de versie in `agent_reference.version`.
7. **Voer opnieuw een smoke-test uit zoals clients die ervaren**, zonder een versie op te geven.
8. **Terugdraaien bij fouten.** Als een stap na de promotie mislukt, zet de job de vorige versie opnieuw vast. De kandidaatversie wordt nooit verwijderd. Zie [rollback.md](rollback.md).

Drie details zijn van belang, en tijdens de replay voor deze les zijn ze alle drie waargenomen:

- De selector is letterlijk. azd breidt `${VAR}` niet uit binnen `agentEndpoint`, dus wijzigt de job het bestand in de werkruimte van de runner. De wijziging wordt nooit vastgelegd.
- De selector accepteert één regel met 100 procent. Een splitsing in twee regels werd afgewezen met HTTP 400, dus sturen de templates al het verkeer naar één versie.
- De eerste release kan niet worden afgeschermd. Er is niets om vast te zetten en de standaardselector biedt de nieuwste versie aan. De goedkeuring en de smoke-test in staging bieden nog steeds bescherming.

## Stap 6: Stel pull requests afhankelijk van een evaluatie

`evaluate-agent.yml` heeft twee jobs.

**`offline-checks`** wordt uitgevoerd voor elke pull request, ook die uit forks. De job voert de tests van de agent uit, valideert de smoke-tests, controleert of de evaluatiedefinitie één agentdoel en minstens één evaluator bevat, en mislukt als de dataset leeg is, een rij geen `query`bevat of meer dan `MAX_ROWS` rijen heeft. Er worden geen tokens verbruikt.

**`live-eval`** wordt alleen uitgevoerd als aan al deze voorwaarden is voldaan: de repositoryvariabele `AGENT_EVAL_ENABLED` is `true`, de pull request komt uit dezelfde repository, is geen concept en de auteur is niet Dependabot. Pull requests uit forks en van Dependabot krijgen geen geheimen en geen OIDC-token, dus bereiken deze job nooit. De job:

1. Implementeert de code van de pull request als een **tijdelijke agent** met de naam `<agent>-pr<number>-<run id>`, door de service een nieuwe naam te geven in de kopie van `azure.yaml`op de runner. Elke pull request test zijn eigen code en raakt nooit de echte agent.
2. Voert smoke-tests uit op de tijdelijke agent. Vijf goedkope verzoeken bewijzen dat de implementatie werkt voordat de evaluatie tokens voor beoordelaars verbruikt.
3. Registreert de evaluatie onder een naam die uniek is voor de uitvoering, start deze en wacht:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Bouwt een **bewijs-** artefact met `evals/evidence.jq`, schrijft een overzichtstabel naar de job en laat de controle mislukken als de gate is mislukt.
5. Verwijdert altijd, zelfs bij een fout of annulering, de evaluatie en de tijdelijke agent:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Hoe het slagingspercentage werkt

`--fail-on "pass-rate=0.8"` deelt het aantal geslaagde rijen door het totale aantal rijen. Mislukte, foutgelopen en overgeslagen rijen tellen allemaal mee tegen de uitvoering, dus één kapotte rij telt even zwaar als één fout antwoord.

De definitie in `evals/azure.eval.yaml` gebruikt de ingebouwde `builtin.relevance` evaluator, die elk antwoord een score van 1 tot 5 geeft. Een rij slaagt als de score de drempelwaarde van de evaluator haalt; die is 3, tenzij je `initializationParameters.threshold`instelt. De replay bevestigde dat een drempelwaarde per evaluator wordt toegepast. Het beoordelaarsmodel komt uit `MODEL_DEPLOYMENT`, dus voor de uitvoering is geen andere implementatie nodig.

Twee details kostten tijdens de replay tijd:

- **Koppel het antwoord aan `{{sample.output_text}}`.** De standaardtoewijzing stuurt `sample.output_items`, wat fouten oplevert bij rijen waarin de agent de gehoste MCP-tool heeft aangeroepen. Foutgelopen rijen tellen mee tegen het slagingspercentage.
- **Gebruik voor de eerste uitvoering de evaluatienaam, niet de id.** `azd ai eval run start` heeft `--eval <name>` en `--path`. De `create` van een nieuwe runner maakt altijd een nieuwe evaluatiegroep aan. Daarom krijgt elke uitvoering een eigen naam en wordt de groep verwijderd.

### Exitcodes

Learn zegt dat de opdracht 1 retourneert bij een kwaliteitsprobleem en bij een operationele fout. Tijdens de replay retourneerde azd 1.40.2 met `azure.ai.evaluations` 1.0.0-beta.2 **2** bij een kwaliteitsprobleem en **1** bij een operationele fout. De workflow behandelt elke niet-nul-exitcode als een fout, dus is niet afhankelijk van het verschil. Je eigen scripts zouden hetzelfde moeten doen.

### Wat het bewijs bevat

De ruwe export bevat de volledige antwoorden van de agent, een link naar een rapport en een gebruikersnaam, dus de workflow uploadt deze nooit. `evals/evidence.jq` kopieert alleen een toegestane lijst: de gate-instellingen, de uitvoeringsstatus en aantallen, het tokengebruik en, voor elke rij, de query, agentversie, evaluator, score, drempelwaarde, label en een reden van de beoordelaar die is afgekapt op 300 tekens. De reden kan enkele woorden uit het antwoord citeren, dus behandel het artefact als gevoelig. Het wordt 14 dagen bewaard. De ruwe bestanden worden verwijderd tijdens de opruimstap.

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

Neem `<run-id>` uit de `run start` uitvoer. Geef de afsluitcode van de gate door aan `--arg gate_exit`. `export.json` bevat volledige antwoorden en een link naar een rapport, dus wordt genegeerd door Git. Verwijder het wanneer je klaar bent. Vervang in PowerShell `"$FOUNDRY_PROJECT_ENDPOINT"` door `$env:FOUNDRY_PROJECT_ENDPOINT` en gebruik `cd lesson-13-agent-cicd\evals`.

### Alternatieven (Beta)

Learn beschrijft ook de `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), die agent-ID's als `name:version`neemt. Deze is **Beta**, het is een veranderlijke tag en deze les heeft de action niet uitgevoerd. Als je deze gebruikt, pin hem dan op een gecontroleerde commit, net als elke andere action hier.

### Een opmerking over de Evals API

De OpenAI Python SDK geeft een melding dat de Evals API van het OpenAI-platform is afgeschaft, met 30 november 2026 als datum waarop deze wordt uitgeschakeld. De evaluatieruns voor deze les zijn op 10 december 2026 nog steeds geslaagd, en de Learn-pagina's voor `azd ai eval` en de GitHub Action vermelden de afschaffing niet, toen ze die dag werden gecontroleerd. Deze les gebruikt `azd ai eval`, het pad dat Learn documenteert voor pipelines. Lees de Learn-pagina's opnieuw in [Bronnen](#sources) voordat je hierop voortbouwt, en let op wijzigingen.

## Branchbeveiliging

Beveilig `main` in **Instellingen** > **Branches** (of een regelschema):

- Vereis een pull request voordat er wordt samengevoegd, en vereis goedkeuring van Code Owners. Voeg een `CODEOWNERS` vermelding toe voor `.github/workflows/` zodat wijzigingen in workflows moeten worden beoordeeld door de mensen die eigenaar zijn van de pipeline.
- Vereis de statuschecks **Offlinecontroles** en **Evalueer de agent van het pull request**.
- Vereis dat branches up-to-date zijn voordat ze worden samengevoegd.
- Blokkeer geforceerd pushen en verwijderen.

Een verplichte taak die is **overgeslagen** wordt gemeld als `Success` en blokkeert het samenvoegen niet. Zo komen pull requests vanuit forks, pull requests in concept en een niet-ingestelde `AGENT_EVAL_ENABLED` door de live gate. Beoordeel bij bijdragen vanuit forks de wijziging en push daarna de branch naar je repository, zodat het pull request uit dezelfde repository komt en de gate wordt uitgevoerd. Behandel een ontbrekende `AGENT_EVAL_ENABLED` als een uitgeschakelde gate, niet als een geslaagde gate.

## Kostenbeheersing

| Maatregel | Hoe de sjablonen deze toepassen |
| --- | --- |
| Padfilters | Beide workflows worden alleen uitgevoerd wanneer de agent, de evaluatie, de rooktests of het workflowbestand wijzigt. |
| Gelijktijdigheid | De evaluatie annuleert een oudere run van hetzelfde pull request. De deploy-taken worden daarentegen in de wachtrij geplaatst, zodat een implementatie nooit halverwege wordt afgebroken. |
| Regels voor overslaan | Pull requests in concept, pull requests vanuit forks en pull requests van Dependabot starten de live-taak nooit. |
| Een schakelaar | De live-taak blijft uitgeschakeld totdat `AGENT_EVAL_ENABLED` is `true`. |
| Een rijlimiet | `MAX_ROWS` (25) laat de offline-taak mislukken voordat er tokens worden verbruikt. |
| Kleine datasets | Een evaluatie van vijf rijen verbruikte ongeveer 10 tot 12 duizend beoordelingstokens en duurde 50 tot 75 seconden. |

Beoordelaarsaanroepen tellen mee voor het tokens-per-minuutquotum van de implementatie, dus twee pull requests die tegelijkertijd worden geëvalueerd, kunnen op een kleine implementatie een HTTP 429-fout opleveren. Gebruik in dat geval een aparte implementatie voor CI. Als een runner uitvalt voordat de opruimstap wordt uitgevoerd, blijven de tijdelijke agent en evaluatie achter. Ruim achtergebleven items af en toe op: agents heten `<agent>-pr<number>-<run id>`, evaluaties `pr<number>-<run id>-<attempt>`. Als je een evaluatie verwijdert, wordt de dataset die deze heeft gelezen niet verwijderd: nadat de opdrachten van deze les opnieuw waren uitgevoerd, stonden datasets met de naam `eval-data-<timestamp>` die overeenkwamen met `evals/dataset.jsonl` nog steeds in het project, dus ruim die ook op (zie [Opruimen](#clean-up)). Voer gates voor pull requests niet opnieuw volgens een schema uit. Doorlopende evaluatie van productie is [Les 12](../lesson-12-production-monitoring/README.md).

## Terugdraaien

`rollback.md` is het draaiboek. De korte versie: terugdraaien is een wijziging in de routering, geen nieuwe implementatie. Pin het endpoint met `azd ai agent endpoint update`op de laatst bekende goede versie en controleer daarna welke versie antwoord geeft. Verwijder de slechte versie niet overhaast. Learn maakt duidelijk dat verwijderen geen rollback is.

## Versterk de pipeline

| Praktijk | Waarom |
| --- | --- |
| Pin elke action op een volledige commit-SHA, met de versie in een afsluitende opmerking | Tags veranderen. Een gecompromitteerde tag wordt met jouw machtigingen in je pipeline uitgevoerd. |
| Laat Dependabot de pins bijwerken | Zie het onderstaande fragment. Het werkt zowel de SHA als de opmerking bij. |
| Schakel het repositorybeleid in dat volledige commit-SHA's voor actions vereist | Het platform weigert dan een niet-gepinde action in plaats van op beoordeling te vertrouwen. |
| `permissions: {}` bovenaan, en vervolgens per taak | Een taak krijgt niets waar niet om is gevraagd. `id-token: write` verschijnt alleen bij taken die zich aanmelden bij Azure. |
| `persist-credentials: false` bij het uitchecken | Het token van de taak blijft niet achter in de uitgecheckte repository. |
| Gebruik nooit `pull_request_target` met code uit het pull request | Deze wordt uitgevoerd met geheimen. Deze sjablonen gebruiken `pull_request`. |
| Zet nooit `${{ github.event.* }}` tekst in `run:` | Niet-vertrouwde titels en branchnamen worden shellcode. Geef ze door via `env:`. |
| Druk niet af `azd env get-values` of ruwe `azd ai agent show` uitvoer | Deze bevatten ID's en endpoints. Druk alleen de twee velden af die je nodig hebt. |
| Houd ID's uit stapsgewijze `env:` blokken die je niet kunt verbergen | GitHub drukt de waarden van een stap af `env:` bovenaan het logboek, dus geven de sjablonen uitvoerings-ID's door via bestanden in `$RUNNER_TEMP`. |
| Beoordeel wijzigingen aan `.github/workflows/` via Code Owners | Een pull request uit dezelfde repository kan de workflow wijzigen die toegang tot Azure krijgt. De goedkeuring van de `evaluation` omgeving is de tweede beveiligingsmaatregel. |

Dependabot leest alleen workflows in `.github/workflows/`, dus kopieer eerst de sjablonen. Sla dit op als `.github/dependabot.yml`:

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
| `azure/login` mislukt met `AADSTS70021`, geen overeenkomende record voor federatieve identiteit | Het OIDC-onderwerp van de taak heeft geen federatieve referentie. Taken met `environment:` gebruiken een omgevingsonderwerp, en `azd pipeline config` maakt die niet aan. | Voeg een referentie toe voor `repo:<owner>/<repo>:environment:<name>` ([stap 3](#add-the-environment-credentials)). |
| `azure/login` kan geen ID-token ophalen | De taak mist `id-token: write`. | Voeg de machtiging alleen aan die taak toe. |
| `azd deploy` of `azd ai agent delete` mislukt met een autorisatiefout (meestal HTTP 403) | De identiteit heeft geen Foundry User- of Contributor-rol voor het project. | Wijs beide rollen toe op projectniveau. |
| `azd ai agent show` mislukt in een nieuwe azd-omgeving | `show` leest waarden die `azd deploy` naar de azd-omgeving schrijft, en een nieuwe runner heeft die nog niet. | Voer `show` uit na `azd deploy` in dezelfde taak. `azd ai agent endpoint show` werkt in een nieuwe omgeving. |
| `azd ai agent doctor` (zonder `--local-only`) mislukt op **Gehoste agents zijn actief** | De agent is nog niet geïmplementeerd in dat project. | Voer `azd deploy`uit. De pipeline gebruikt alleen `--local-only` voordat deze wordt geïmplementeerd. |
| "Stop als er een nieuwere commit is binnengekomen" | Je hebt een oudere run goedgekeurd of opnieuw uitgevoerd. | Keur de nieuwste run goed. Terugdraaien betekent opnieuw pinnen, niet opnieuw uitvoeren ([rollback.md](rollback.md)). |
| Een rooktest mislukt bij `contains_any` | Ofwel is er sprake van een echte regressie, ofwel is de formulering veranderd. | Lees het antwoord in het taaklogboek, voer dezelfde test uit vanaf je laptop ([stap 2](#step-2-replay-the-smoke-cases)), en pas daarna de instructies aan of verruim de gebruikte woorden. |
| De evaluatie bevat `errored` rijen | De standaardtoewijzing van antwoorden geeft fouten bij rijen met toolaanroepen. | Wijs `response` toe aan `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` mislukt | Bij de eerste run zijn de evaluatienaam en `--path`. | Geef de naam door, zoals de workflow doet. |
| De gate-stap eindigt met code 2 | Een kwaliteitsprobleem (zie [Afsluitcodes](#exit-codes)). | Lees de overzichtstabel van de taak en herstel daarna de agent of de drempelwaarde. |
| `azd ai eval` waarschuwt dat de extensiestatus niet kon worden gelezen | `delete` werd uitgevoerd buiten een azd-project. De waarschuwing is onschadelijk. | Negeer dit. Controleer of de evaluatie is verwijderd. |
| De evaluatie krijgt een HTTP 429-fout | Het quotum van de beoordelingsimplementatie is opgebruikt. | Wacht en voer opnieuw uit, verhoog het quotum of gebruik een aparte implementatie voor CI. |
| "Geen tests/test_*.py"-fout | De agent heeft geen unittests. | Voeg tests toe. Een pipeline zonder tests controleert niets. |
| Achtergebleven agents met de naam `<agent>-pr<number>-<run id>` | De opruimstap is niet uitgevoerd. | Verwijder ze in de Foundry-portal. |

## Opruimen

Als je voor de oefening een echte pipeline hebt gebouwd, verwijder dan wat je hebt aangemaakt:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Met de eerste opdracht verwijder je de agent die de `dev-onboarding` service in `azure.yaml` beschrijft, inclusief alle versies. Voer de opdracht uit in de agentmap: azd zoekt de servicenaam op in `azure.yaml`, dus een agentnaam die afwijkt van de servicenaam wordt geweigerd. Voeg `--version <number>` toe om één versie te verwijderen. `azd ai eval delete` verwijdert de evaluatie en de bijbehorende runs, maar niet de dataset die deze heeft gelezen. Datasets met de naam `eval-data-<timestamp>` waarvan de rijen overeenkomen met je `evals/dataset.jsonl` blijven in het project staan, dus vermeld ze en verwijder ze ook. De datasetopdrachten komen uit de afzonderlijke Beta `azure.ai.dataset` extensie, en [Les 9](../lesson-9-agent-optimizer/README.md#clean-up) laat zien hoe je deze installeert, welke opdrachten je gebruikt en waarom je de rijen van een dataset moet controleren voordat je deze op basis van het voorvoegsel verwijdert. Verwijder vervolgens de omgevingen in **Instellingen** > **Omgevingen** en de `AGENT_EVAL_ENABLED` variabele, en verwijder de gekopieerde workflows. Als je de app-registratie verwijdert, worden de federatieve referenties ook verwijderd.

## Wat is gevalideerd

Gecontroleerd op 10 december 2026 met azd 1.40.2, `azure.ai.agents` 1.3.1 en `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Live uitvoeren** op een tijdelijk Microsoft Foundry-project, door de opdrachten uit de workflows handmatig uit te voeren met een ontwikkelaarsidentiteit:

- De Lesson 4 `azure.yaml` overnemen naar een tijdelijke map met `azd ai agent init --template`, en vervolgens `azd deploy --no-prompt`.
- De vijf rooktests (5 van de 5 geslaagd), zowel via het runnerscript in [Stap 2](#step-2-replay-the-smoke-cases) als via het gewone verzoek in [`rollback.md`](rollback.md), in bash en PowerShell.
- Het endpoint vastzetten op een versie, een nieuwe versie implementeren, deze promoveren, de aangeboden versie controleren via `agent_reference.version`, terugdraaien en `azd ai agent delete --version`.
- De `.agentignore` wijziging: met de eigen `.agentignore`, `azd package` van Lesson 4 plaatst `azure.yaml` in het codepakket. Wanneer `azure.yaml` was uitgesloten, leverde het wijzigen van de versie-selector en het opnieuw uitvoeren van `azd deploy --no-prompt` geen nieuwe versie op.
- De evaluatiegate: `create`, `run start`, `run show --wait --fail-on`, `run output export`, en `delete`, inclusief het bewijsfilter, een drempelwaarde per evaluator en de afsluitcodes.
- De stroom waarbij per pull request een tijdelijke agent wordt aangemaakt en opgeruimd.
- `azd ai agent doctor --local-only` (7 geslaagd, 0 mislukt, 8 overgeslagen).

**Offline gecontroleerd:** `tests/test_agent_cicd.py` parseert beide workflows en controleert de vastgezette versies, machtigingen, triggers, de rooktests, de evaluatiebestanden, het bewijsfilter en de opdrachten en vlaggen in deze README. `actionlint` 1.7.12 rapporteerde met ShellCheck geen problemen voor een van beide sjablonen.

**Niet uitgevoerd:**

- Een workflowrun die door GitHub wordt gehost, dus omgevingsgoedkeuringen, OIDC-aanmelding vanuit een runner, gelijktijdigheid terwijl een taak op goedkeuring wacht en het uploaden van artefacten zijn niet getest.
- `azd pipeline config` en `az ad app federated-credential create`. De beschrijvingen zijn afkomstig uit de helptekst en de broncode van azd.
- De `microsoft/ai-agent-evals` actie.
- De minimale set Azure-rollen. Bij de replay is een ontwikkelaarsidentiteit gebruikt.
- Of het verwijderen van een agent ook de Entra-agentidentiteit verwijdert.
- Afzonderlijke staging- en productieprojecten. Bij de replay is één project voor beide fasen gebruikt.

## Bronnen

- [CI/CD instellen voor gehoste agents met de Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (preview)
- [CI/CD instellen voor een gehoste agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Een evaluatie uitvoeren in GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (preview)
- [Agentevaluaties uitvoeren met de azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (preview)
- [Overzicht van de Microsoft Foundry-evaluatie-extensie](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Gehoste agents naar productie promoveren met de Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gehoste agents beheren](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Levenscyclus van agentontwikkeling in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Gehoste agents in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Schema voor modeluitfasering](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Verifiëren bij Azure vanuit GitHub Actions met OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Ontdek de ondersteuning van Azure Developer CLI voor CI/CD-pijplijnen](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Releaseopmerkingen voor azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Over beveiligingsversterking met OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Omgevingen voor implementatie beheren](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Naslaginformatie over veilig gebruik](https://docs.github.com/en/actions/reference/security/secure-use)
- [Je acties up-to-date houden met Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Voorwaarden gebruiken om de uitvoering van taken te beheren](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) en [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Volgende stappen

- Houd de agent na de release in de gaten: [Les 12: productiemonitoring](../lesson-12-production-monitoring/README.md).
- Verbeter de agent op basis van de traces vóór de volgende release: [Les 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Voer geplande taken uit met je agent: [Les 10: routines](../lesson-10-routines/README.md).
- Geef de agent geheugen en vaardigheden: [Les 14: geheugen en vaardigheden](../lesson-14-memory-and-skills/README.md).
- Bekijk de implementatie zelf opnieuw: [Les 4](../lesson-4-agentdeployment/README.md) en [Les 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->