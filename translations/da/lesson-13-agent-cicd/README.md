# Lektion 13: Udrul agenter med CI/CD/CD

I lektion 4 og 5 udrullede du Developer Onboarding-agenten manuelt med `azd deploy`. Det fungerer til en første udgivelse. Det fungerer ikke til den tiende: Ingen kan huske, hvilken version der er aktiv, ingen kører kontrollerne igen, og en dårlig promptændring når ud til brugerne, før nogen når at læse den.

I denne lektion sætter du en pipeline op omkring den samme agent. Hver pull request evalueres. Hver merge bygges, testes, udrulles til staging, smoke-testes og promoveres til produktion, men først efter godkendelse fra en person. Du får to GitHub Actions-workflows, der er klar til at blive kopieret, en smoke-testfil, som du kan afspille på din bærbare computer, en lille evaluering og en vejledning til tilbagerulning.

> **Status:** kontrolleret 10. december 2026. Kommandoen `azd ai eval` kommando (udvidelsen `azure.ai.evaluations` 1.0.0-beta.2) og GitHub-handlingen er `microsoft/ai-agent-evals` GitHub-handlingen er **Beta**, og dele af Learn-vejledningen om CI/CD-vejledningen til hostede agenter er markeret som **(forhåndsvisning)**. Kommandoer og output kan ændre sig. Learn-siderne er angivet under [Kilder](#sources).

> **Hvad der er valideret:** offline-testene i `tests/test_agent_cicd.py` og `actionlint` kontrollerer begge workflow-skabeloner. Kommandoerne, som workflows udfører, blev afprøvet manuelt mod et midlertidigt Microsoft Foundry-projekt med azd 1.40.2 og `azure.ai.agents` 1.3.1. **Der blev ikke kørt noget workflow på GitHub-hostede runners, og `azd pipeline config` blev ikke kørt.** Den fulde liste findes under [Hvad der er valideret](#what-is-validated).

## Læringsmål

Efter denne lektion kan du:

- Forklare, hvordan levering af en agent adskiller sig fra levering af en almindelig app.
- Konfigurere adgangskodefri logon fra GitHub til Azure (OIDC), og vide præcis, hvad `azd pipeline config` opretter.
- Sætte pull requests bag en gate, der kræver en bestemt beståelsesprocent for evalueringen med `azd ai eval`.
- Udrulle til staging, smoke-teste og promovere til produktion efter godkendelse uden at sende trafik til en utestet version.
- Rulle tilbage ved at pege endpointet på en version, der er kendt for at fungere.
- Holde pipelinen billig, sikker for pull requests fra forks og beskyttet mod angreb på forsyningskæden.

## Forudsætninger

| Du skal bruge | Hvorfor |
| --- | --- |
| Den hostede agent fra lektion 4, udrullet mindst én gang | Pipelinen udruller `lesson-4-agentdeployment/hosted-agent`. |
| [lektion 3](../lesson-3-agent-evals/README.md) (evalueringer) | Gaten genbruger idéen med evalueringer, der bedømmes af en dommer. |
| Et GitHub-repository, som du kan administrere, med environments | Environments indeholder godkendelserne og variablerne for hvert trin. På GitHub Free-planen er environments kun tilgængelige for offentlige repositories. |
| Azure Developer CLI (`azd`) 1.40.2 eller nyere | Skabelonerne fastlåser version 1.40.2. |
| Udvidelsen `azure.ai.agents` udvidelsen (1.3.1) | Installér den med `azd extension install azure.ai.agents --version 1.3.1`. |
| Udvidelsen `azure.ai.evaluations` udvidelsen (**Beta**, 1.0.0-beta.2) | Installér den med `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Udvidelsespakken indeholder den ikke, så installér den eksplicit. `microsoft.foundry` Udvidelsespakken indeholder den ikke, så installér den eksplicit. |
| Python 3.13 | Agentens tests fra lektion 4 køres med 3.13 i CI. |
| GitHub CLI (`gh`) | Angiver variabler og bekræfter actionens fastlåste versioner. |
| `jq` og `yq` (valgfri) | Afspil workflow-trinnene på din maskine. Skabelonerne bruger de kopier, der allerede findes på GitHub-hostede runners. |
| Tilladelse til at oprette en Microsoft Entra-appregistrering og tildele roller i Foundry-projektet | OIDC kræver en identitet til pipelinen. Spørg en administrator, hvis du ikke kan oprette den. |

Skabelonerne læser navnet på modelinstallation fra `MODEL_DEPLOYMENT` variablen, og kurset bruger `gpt-5.1` til chat og som dommer i evalueringen. Modeller udfases efter en offentliggjort tidsplan, så tjek [tidsplanen for udfasning af modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) før du vælger en installation til en pipeline, der skal køre i flere måneder.

## Hvordan levering af agenter adskiller sig fra levering af apps

En agentpipeline har de samme trin som enhver anden pipeline: build, test, deploy, release. Det, der ændrer sig, er, hvad hvert trin kan garantere.

| Område | Almindelig app-pipeline | Agentpipeline |
| --- | --- | --- |
| Hvad en bestået test betyder | Samme input, samme output. Du kontrollerer lighed. | Den samme prompt giver en forskellig formulering hver gang. **Smoke-tests** bruger løse, ikke-versalfølsomme delstrengskontroller for at vise, at agenten er aktiv og holder sig inden for sit område. En **evaluering** bedømmer kvaliteten: en dommermodel vurderer svarene på et datasæt, og gaten kræver en beståelsesprocent, ikke at "alt er grønt". |
| Hvad der ændrer sig uden en commit | Næsten intet: Afhængighederne er låst. | Modelinstallationens (versioner udfases, kvoter flyttes), værktøjsslutpunkter og indholdet af vektorlageret. Den samme commit kan opføre sig anderledes i næste uge, så kør også kontroller efter en tidsplan ([lektion 12](../lesson-12-production-monitoring/README.md)). |
| Udrulning kontra udgivelse | Udrulningen er udgivelsen. | `azd deploy` opretter en ny, uforanderlig agent **version**. Agentens endpoint betjener den nyeste version, medmindre du fastlåser en bestemt version. Udgivelse er en ændring af routingen, så fastlås produktionsversionen først. |
| Tilbagerulning | Udrul det gamle build igen. | Peg endpointet på en ældre version. Versioner bevares, indtil du sletter dem, og versionsnumre genbruges aldrig. |
| Identiteter | Én udrulningsidentitet. | Pipelineidentiteten står for udrulningen. Hver agents egen identitet kalder modeller og værktøjer under kørsel. Giv hver identitet kun de roller, den har brug for. |
| Environments | Ofte én app med flere slots. | Learn anbefaler ét Foundry-projekt pr. environment. |
| Omkostning ved en testkørsel | CPU-minutter. | Også modeltokens. En evaluering med fem rækker brugte omkring 10.000 til 12.000 dommertokens og tog cirka et minut i afprøvningen til denne lektion. |

## Dette indeholder lektionen

| Sti | Indhold |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push til `main`: build og test, udrul til staging, smoke-test, og promover derefter til produktion efter godkendelse. |
| `workflows/evaluate-agent.yml` | Pull request-gate: offline-kontroller for alle og en live-evaluering for pull requests fra samme repository. |
| `smoke-cases.json` | Fem smoke-tests, der kan afspilles igen, i det format, som kursets smoke-workflow bruger. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Evalueringsdefinitionen og datasættet med fem rækker. |
| `evals/evidence.jq` | Bygger evidensartefaktet ud fra en tilladelsesliste, så agentens svar aldrig forlader kørslen. |
| `rollback.md` | Vejledningen til tilbagerulning. |

Workflows ligger i denne mappe, ikke i `.github/workflows/`, så de kører aldrig i kursusrepositoryet. Kopiér dem til dit eget repository for at bruge dem ([trin 5](#step-5-copy-and-adapt-the-templates)).

## Pipelinen på et øjeblik

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Gate | Hvor | Stopper pipelinen, når |
| --- | --- | --- |
| Enhedstests | `build-test`, `offline-checks` | En agenttest fejler, eller agenten ikke har nogen tests. |
| `azd ai agent doctor --local-only` | `build-test` | Projektdefinitionen eller pakkefilerne er ugyldige. Ingen Azure-logon. |
| Smoke-tests | `deploy-staging`, `promote-production` | En udrullet version svarer ikke eller overskrider sit ansvarsområde. |
| Beståelsesprocent for evaluering | `live-eval` | Under 80 procent af rækkerne består. |
| Godkendelse af environment | `evaluation`, `production` | En påkrævet kontrollant har ikke godkendt. |
| Kontrol af betjent version | `promote-production` | Endpointet betjener ikke den version, du lige har promoveret. |

## Trin 1: Kør kontrollerne på din maskine

Kør det, som `build-test` jobbet kører, så en rød pipeline aldrig kommer som en overraskelse.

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

Kør derefter den offline-projektkontrol. Den kræver ikke logon: pladsholderværdier bruges i stedet for Foundry-projektet.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Kommandoen afsluttes med 0, hvis mindst én kontrol bestod, og ingen fejlede, med 1, hvis en kontrol fejlede, og med 2, hvis alle kontroller blev sprunget over. `azd env new` gør det nye environment til standard, så slet `.azure/offline` mappen, når du er færdig, og kør `azd env select <your-environment>` for at vende tilbage til dit eget.

<a id="step-2-replay-the-smoke-cases"></a>

## Trin 2: Afspil smoke-testene igen

`smoke-cases.json` har samme format som filen, kursets smoke-workflow bruger. Hver test sender en prompt til agentens Responses-endpoint og kontrollerer svaret:

| Kontrol | Betydning |
| --- | --- |
| `status` | HTTP-statuskoden skal stemme overens. |
| `contains_any` | Mindst ét af ordene skal forekomme. |
| `contains_all` | Alle ordene skal forekomme. |
| `contains_none` | Ingen af ordene må forekomme. |

Sammenligningen skelner ikke mellem store og små bogstaver, så agenten kan formulere et svar anderledes. `save_response_id_as` og `use_previous_response_id` kæd to ture sammen, sådan som `threading-turn-2` kontrollerer, at agenten husker, hvad du sagde.

Hold antallet af smoke-tests lavt, og gør dem billige. De viser, at agenten er aktiv og holder sig inden for sit område. Evalueringen bedømmer kvaliteten.

Pipelinen kører disse tests med `JFolberth/ai-smoketest` handlingen. Du kan køre det samme runnerscript, fastlåst til samme commit, fra din bærbare computer. Udrul først agenten, og aflæs den version, den oprettede:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Outputtet `show` indeholder id'er, så aflæs kun de felter, du har brug for: `name`, `version` og `status`.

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

Erstat `--agent-version 1` med den rapporterede version `show` . Udelad flaget for at teste den version, endpointet betjener. Angiv `FOUNDRY_PROJECT_ENDPOINT` til `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Slet `smoke-tests.py` når du er færdig. Det er en downloadet kopi, ikke en del af lektionen.

## Trin 3: Lad GitHub logge på Azure uden en hemmelighed

OpenID Connect (OIDC) lader et workflow bytte et kortlivet GitHub-token til et Azure-token. Du gemmer ingen adgangskode. Azure har tillid til en **fødereret legitimationsoplysning** med angivelse af, at tokens fra dette repository med dette subject må fungere som denne app. Handlingen `azure/login` udfører udvekslingen. `azd config set auth.useAzCliAuth true` får derefter azd til at genbruge denne Azure CLI-session.

Du kan oprette identiteten på to måder:

| | `azd pipeline config` | Manuelt (portal eller `az`) |
| --- | --- | --- |
| Arbejde | Én interaktiv kommando. | Flere trin. |
| Roller | Tildeler som standard Contributor og User Access Administrator. `--principal-role` ændrer rollerne. | Du tildeler de roller, Learn angiver: **Foundry User** og **Contributor** på Foundry-projektet. |
| Fødererede legitimationsoplysninger | Kun branch- og pull request-subjects. | Én for hvert subject, du bruger, herunder environments. |
| Variabler | Skriver repositoryvariabler. | Du skriver dem. |
| Velegnet til | Læring i et sandbox-abonnement. | Delte abonnementer og produktionsabonnementer. |

### Hvad `azd pipeline config` gør

`azd pipeline config` er interaktiv. Den kan ikke køres med `--no-prompt`, heller ikke når azd selv slår no-prompt-tilstand til i CI. Da kommandoen ændrer din tenant, **kørte** denne lektion den ikke. Beskrivelsen nedenfor stammer fra kommandoens hjælp og azd 1.40.2-kildekoden.

```bash
azd pipeline config
```

Kommandoen:

1. Opretter eller genbruger (`--principal-id`, `--principal-name`)en Microsoft Entra-appregistrering og service principal.
2. Tildeler den roller. Standardindstillingen er Contributor og User Access Administrator på dit abonnement, hvilket er langt mere, end en udrulningspipeline har brug for.
3. Tilføjer fødererede legitimationsoplysninger med udstederen `https://token.actions.githubusercontent.com` og målgruppen `api://AzureADTokenExchange`. Subject-værdierne er `repo:<owner>/<repo>:pull_request`, din aktuelle branch og `main`.
4. Angiver repository **variabler**, , ikke hemmeligheder: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` og `AZURE_CLIENT_ID`. Disse id'er er ikke legitimationsoplysninger. Hemmeligheder kommer kun fra `pipeline.secrets` i `azure.yaml`.
5. Tilføjer en start `.github/workflows/azure-dev.yml` når dit repository ikke har nogen. Den er ikke fastlåst og har en `id-token: write`på øverste niveau, så brug i stedet skabelonerne fra denne lektion.

Det gør **ikke** opretter federerede legitimationsoplysninger til GitHub-miljøer. Hvis du brugte en ældre version af azd, og dine Bicep- eller Terraform-parametre indeholder anførselstegn, omvendte skråstreger eller linjeskift, skal du køre det igen efter opgradering til azd 1.40.2, fordi udgivelsen ændrede, hvordan disse værdier gemmes (se udgivelsesnoterne i [Kilder](#sources)).

Brug ikke `--auth-type client-credentials` til denne pipeline. Den opretter en langlivet hemmelighed, hvilket er præcis det, OIDC undgår.

<a id="add-the-environment-credentials"></a>

### Tilføj miljøets legitimationsoplysninger

Et job, der angiver `environment:` får OIDC-subjektet `repo:<owner>/<repo>:environment:<name>`. Hvert af de tre miljøer i skabelonerne skal have sin egen federerede legitimationsoplysning:

| Job | Miljø | Subjekt |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Gem dette som `credential-production.json`, og gentag derefter for de to andre med deres eget navn og subjekt. Dette trin blev ikke kørt i forbindelse med lektionen:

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

Giv derefter identiteten de roller, Learn angiver til kodeudrulning, **Foundry-bruger** og **Bidragyder**, på det målrettede Foundry-projekt. Begræns tildelingen til projektet, ikke abonnementet. Containerudrulninger kræver ekstra Azure Container Registry-roller. Brug et separat Foundry-projekt og helst også en separat identitet til produktion.

## Trin 4: Opret miljøer og variabler

Opret miljøerne under **Indstillinger** > **Miljøer**:

| Miljø | Bruges af | Beskyttelse |
| --- | --- | --- |
| `evaluation` | Pull requestens liveevaluering | Påkrævede godkendere. En pull request fra samme lager kan redigere workflowfilen, så denne godkendelse er kontrollen, der forhindrer kode, som ikke er gennemgået, i at få adgang til Azure. |
| `staging` | Udrul til staging | Udrulningsgrene: `main` kun. |
| `production` | Promovér til produktion | Påkrævede godkendere (op til seks), **Forhindr selvgodkendelse**, udrulningsgrene: `main` kun. |

Et jobs `environment:` afgør, hvilke variabler og hemmeligheder fra miljøet det læser, og miljøhemmeligheder bliver først tilgængelige for et job, når dets godkendelser er bestået. Derfor læser skabelonerne Foundry-værdierne fra hvert miljø. Den eneste undtagelse er `AGENT_EVAL_ENABLED`: `live-eval` jobbets `if:` evalueres, før dets miljø er kendt, så denne omskifter skal være en **lager** variabel.

Tilføj disse variabler til **hvert** miljø med det pågældende miljøs egne værdier. Brug `gh variable set` eller indstillingssiden:

| Navn | Værdi |
| --- | --- |
| `AZURE_CLIENT_ID` | Appregistreringens program- (klient-) id. |
| `AZURE_TENANT_ID` | Dit Entra-lejer-id. |
| `AZURE_SUBSCRIPTION_ID` | Abonnementet, der indeholder Foundry-projektet. |
| `AZURE_LOCATION` | Projektets region, f.eks. `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Projektets Azure-ressource-id, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Modeludrulningens navn i projektet, f.eks. `gpt-5.1`. |
| `VECTOR_STORE_ID` | Det vektorregister, som Lesson 4-agenten søger i. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Slå derefter liveevalueringen til. Den er slået fra, indtil du angiver denne lager-variabel:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Hemmeligheder eller variabler?

| Værdi | Gem som | Hvorfor |
| --- | --- | --- |
| Klient-, lejer- og abonnements-id'er | Variabel (eller en miljøhemmelighed, hvis din organisation foretrækker det) | De identificerer identiteten. De er ikke legitimationsoplysninger: Det er det federerede legitimationsoplysnings subjekt, der afgør, hvem der kan logge ind. Skabelonerne læser `secrets.X || vars.X`, så begge dele fungerer. |
| Foundry-slutpunkt, projekt-id, modelnavn | Variabel | Konfiguration. |
| Adgangskoder, nøgler, klienthemmeligheder | Ingen steder. | OIDC fjerner behovet for dem. Hvis du tilføjer en, skal du gemme den som en miljøhemmelighed og aldrig udskrive den. |

<a id="step-5-copy-and-adapt-the-templates"></a>

## Trin 5: Kopiér og tilpas skabelonerne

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

Foretag disse ændringer, før du sender ændringerne:

| Hvor | Hvad |
| --- | --- |
| `env:` øverst i hver fil | `AGENT_DIR`, `SERVICE` (tjenestenavnet i `azure.yaml`), `SMOKE_CASES`og de fastlåste versioner. |
| `paths:` filtre | Filtre kan ikke læse `env`, så ret også de bogstavelige stier. |
| `PASS_RATE`, `MAX_ROWS` | tærskelværdien for kontrollen og datamængdens størrelsesgrænse i `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` og dit eget datasæt. |

Alle handlinger i skabelonerne er fastlåst til en fuld commit-SHA med versionen i en afsluttende kommentar. Kontrollér selv hver fastlåsning. Kommandoen udskriver den commit, som tagget peger på:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

For `actions/checkout` ved `v7.0.1` udskriver den `3d3c42e5aac5ba805825da76410c181273ba90b1`, værdien i skabelonerne.

## Sådan fungerer udrulningsworkflowet

`deploy-hosted-agent.yml` kører ved en push til `main` som ændrer agenten, smoke-testene eller workflowet, samt efter anmodning. Workflowets overordnede `permissions` er tomme. Hvert job anmoder kun om det, det har brug for, og kun de to udrulningsjob får `id-token: write`.

### Byg og test

`build-test` har ikke adgang til Azure. Det installerer agentens afhængigheder, kører dens enhedstests (og fejler, hvis der ikke er nogen, fordi en pipeline uden test ikke kontrollerer noget), validerer `smoke-cases.json` med `jq`og kører derefter `azd ai agent doctor --local-only` med pladsholderværdier.

### Udrul til staging

`deploy-staging` kører i `staging` miljøet, ét ad gangen (`cancel-in-progress: false`, så en nyere kørsel venter i stedet for at afbryde en udrulning midt i forløbet). Den logger ind med OIDC og gør derefter følgende:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` kører på en ny runner, så workflowet angiver alle de værdier, som agentens `azure.yaml` har brug for: lejeren, projektets slutpunkt og id, modeludrulningen og vektorregistret. Workflowet skriver `show` outputtet til en fil under `$RUNNER_TEMP` og udskriver kun versionen og statussen. Statussen skal være `active`. Derefter køres smoke-testene mod netop den version.

Før udrulningen sikrer workflowet sig, at `azure.yaml` er angivet i agentens `.agentignore`. azd pakker `azure.yaml` koden sammen, medmindre du udelader den, og produktionsjobbet redigerer `azure.yaml` i runnerens arbejdsmappe. Uden udeladelsen ville en ændring af routing ændre pakken og oprette en ny version.

### Promovér til produktion

`promote-production` venter på en godkender. En godkender kan godkende flere timer efter pushen, så jobbet starter med en kontrol: Hvis `main` har en nyere commit end den, denne kørsel byggede, stopper den. Godkend i stedet den nyere kørsel. Derefter:

1. **Find den version, som produktionen betjener nu.** En ny runner har ingen azd-tilstand for agenten, så jobbet spørger Foundry REST API om, hvilken version slutpunktet betjener. En 404 betyder, at dette er den første udgivelse.
2. **Fastlås produktionen til den version.** Slutpunktet følger den nyeste version, medmindre en versionsvælger angiver noget andet, og `azd deploy` anvender vælgeren i `azure.yaml`. Derfor skriver jobbet en regel på 100 procent for den aktuelle version i `azure.yaml`, kører derefter `azd ai agent endpoint update "$SERVICE" --force --no-prompt` og kontrollerer resultatet med `azd ai agent endpoint show "$SERVICE" -o json`. Der oprettes ingen ny version.
3. **Udrul kandidaten.** `azd deploy --no-prompt` opretter den nye version. Produktionen betjener stadig den fastlåste version.
4. **Smoke-test kandidaten** via en session, der er fastlåst til en version. En fastlåst session bliver på kandidaten, mens dens beregning kører. Efter inaktivitetstidsgrænsen (15 minutter som standard) genoptages den på slutpunktets version.
5. **Promovér.** Skriv en regel på 100 procent for kandidaten, og kør `endpoint update` igen.
6. **Bekræft.** En ny anmodning uden en session skal returneres fra den promoverede version. Svaret angiver den i `agent_reference.version`.
7. **Kør smoke-testen igen, som klienterne ser den**, uden en version.
8. **Rul tilbage ved fejl.** Hvis et trin efter promoveringen fejler, fastlåser jobbet den tidligere version igen. Det sletter aldrig kandidaten. Se [rollback.md](rollback.md).

Tre detaljer er vigtige, og replayen til denne lektion bekræftede dem alle:

- Vælgeren er en bogstavelig værdi. azd udvider ikke `${VAR}` inde i `agentEndpoint`, så jobbet redigerer filen i runnerens arbejdsmappe. Ændringen bliver aldrig committet.
- Vælgeren accepterer én regel på 100 procent. En fordeling på to regler blev afvist med HTTP 400, så skabelonerne dirigerer al trafik til én version.
- Den første udgivelse kan ikke være underlagt en kontrol. Der er ikke noget at fastlåse, og standardvælgeren betjener den nyeste version. Godkendelsen og smoke-testen i staging beskytter den stadig.

## Trin 6: Sæt pull requests under en evaluering

`evaluate-agent.yml` har to job.

**`offline-checks`** kører for hver pull request, også fra forks. Det kører agentens test, validerer smoke-testene, kontrollerer, at evalueringens definition har ét agentmål og mindst én evaluator, og fejler, hvis datasættet er tomt, har en række uden en `query`, eller har mere end `MAX_ROWS` rækker. Det bruger ingen tokens.

**`live-eval`** kører kun, når alle følgende betingelser er opfyldt: Lager-variablen `AGENT_EVAL_ENABLED` er `true`, pull requesten kommer fra det samme lager, den er ikke en kladde, og forfatteren er ikke Dependabot. Pull requests fra forks og Dependabot får ingen hemmeligheder og intet OIDC-token, så de når aldrig frem til jobbet. Jobbet:

1. Udruller pull requestens kode som en **midlertidig agent** med navnet `<agent>-pr<number>-<run id>`, ved at give tjenesten et nyt navn i runnerens kopi af `azure.yaml`. Hver pull request tester sin egen kode og berører aldrig den rigtige agent.
2. Smoke-tester den midlertidige agent. Fem billige anmodninger bekræfter, at udrulningen virker, før evalueringen bruger dommertokens.
3. Registrerer evalueringen under et navn, der er unikt for kørslen, starter den og venter:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Bygger en **dokumentations-** artefakt med `evals/evidence.jq`, skriver en oversigtstabel til jobbet og fejler kontrollen, hvis evalueringen ikke bestod.
5. Sletter altid, også ved fejl eller annullering, evalueringen og den midlertidige agent:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Sådan fungerer beståelsesprocenten

`--fail-on "pass-rate=0.8"` dividerer antallet af beståede rækker med det samlede antal rækker. Fejlede, fejlramte og oversprungne rækker tæller alle negativt, så én ødelagt række koster lige så meget som ét forkert svar.

Definitionen i `evals/azure.eval.yaml` bruger den indbyggede `builtin.relevance` evaluator, som bedømmer hvert svar fra 1 til 5. En række består, når dens score når evaluatorens tærskel, som er 3, medmindre du angiver `initializationParameters.threshold`. Replayen bekræftede, at en tærskel pr. evaluator respekteres. Dømmemodellen kommer fra `MODEL_DEPLOYMENT`, så kørslen kræver ingen anden udrulning.

To detaljer kostede tid under replayen:

- **Tilknyt svaret til `{{sample.output_text}}`.** Standardtilknytningen sender `sample.output_items`, hvilket giver fejl på rækker, hvor agenten kaldte det hostede MCP-værktøj. Rækker med fejl tæller negativt i beståelsesprocenten.
- **Brug evalueringsnavnet, ikke dets id, til den første kørsel.** `azd ai eval run start` kræver `--eval <name>` og `--path`. En ny runners `create` opretter altid en ny evalueringsgruppe, hvilket er grunden til, at hver kørsel får sit eget navn og sletter gruppen.

<a id="exit-codes"></a>

### Afslutningskoder

Learn oplyser, at kommandoen afsluttes med 1 ved både et kvalitetsbrud og en driftsfejl. Under replayen afsluttedes azd 1.40.2 med `azure.ai.evaluations` 1.0.0-beta.2 med **2** ved et kvalitetsbrud og **1** ved en driftsfejl. Workflowet behandler enhver afslutningskode, der ikke er nul, som en fejl, så det er ikke afhængigt af forskellen. Dine egne scripts bør gøre det samme.

### Hvad dokumentationen indeholder

Den rå eksport indeholder agentens fulde svar, et rapportlink og et brugernavn, så workflowet uploader den aldrig. `evals/evidence.jq` kopierer kun en tilladelsesliste: gateindstillingerne, kørselsstatus og antal, tokenforbrug samt for hver række forespørgslen, agentversionen, evaluatoren, scoren, tærsklen, etiketten og en dommerbegrundelse afkortet til 300 tegn. Begrundelsen kan citere et par ord fra svaret, så behandl artefaktet som følsomt. Det opbevares i 14 dage. De rå filer slettes i oprydningstrinnet.

### Kør gaten selv

Før du stoler på CI, skal du køre gaten mod din udrullede agent. `evals/azure.eval.yaml` mål `dev-onboarding`.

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

Tag `<run-id>` fra `run start` outputtet. Giv gatens afslutningskode videre til `--arg gate_exit`. `export.json` indeholder fulde svar og et rapportlink, så den er git-ignoreret. Slet den, når du er færdig. I PowerShell skal du erstatte `"$FOUNDRY_PROJECT_ENDPOINT"` med `$env:FOUNDRY_PROJECT_ENDPOINT` og bruge `cd lesson-13-agent-cicd\evals`.

### Alternativer (Beta)

Learn beskriver også `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), som tager agent-id'er som `name:version`. Den er **Beta**, det er et tag, der kan ændre sig, og denne lektion har ikke kørt det. Hvis du tager det i brug, skal du fastlåse det til en gennemgået commit ligesom alle andre actions her.

### Bemærkning om Evals API

OpenAI Python SDK viser en meddelelse om, at OpenAI-platformens Evals API er udfaset, med en nedlukningsdato den 30. november 2026. Evalueringskørslerne i denne lektion lykkedes stadig den 10. december 2026, og Learn-siderne for `azd ai eval` og GitHub Action, som blev kontrolleret den dag, nævner ikke udfasningen. Denne lektion bruger `azd ai eval`, den fremgangsmåde, som Learn dokumenterer til pipelines. Læs Learn-siderne igen i [Kilder](#sources) før du bygger videre på den, og hold øje med ændringer.

## Beskyttelse af grene

Beskyt `main` under **Indstillinger** > **Grene** (eller et regelsæt):

- Kræv en pull request før sammenfletning, og kræv godkendelse fra Code Owners. Tilføj en `CODEOWNERS` post for `.github/workflows/` så ændringer af workflows skal gennemgås af dem, der ejer pipelinen.
- Kræv statuskontrollerne **Offlinekontroller** og **Evaluer pull requestens agent**.
- Kræv, at grene er opdaterede, før de sammenflettes.
- Bloker force-push og sletninger.

Et påkrævet job, der er **sprunget over** rapporterer `Success` og blokerer ikke sammenfletningen. Derfor slipper pull requests fra forks, kladder til pull requests og en ikke-indstillet `AGENT_EVAL_ENABLED` gennem live-gaten. Ved bidrag fra forks skal ændringen gennemgås, og derefter skal grenen pushes til dit repository, så pull requesten kommer fra det samme repository og kører gaten. Behandl en manglende `AGENT_EVAL_ENABLED` som en deaktiveret gate, ikke som en bestået gate.

## Omkostningsstyring

| Grebet | Sådan bruger skabelonerne det |
| --- | --- |
| Stifiltre | Begge workflows kører kun, når agenten, evalueringen, smoke-testene eller workflow-filen ændres. |
| Samtidighed | Evalueringen annullerer en ældre kørsel af samme pull request. Udrulningsjobbene sættes i kø i stedet, så en udrulning aldrig afbrydes midtvejs. |
| Springeregler | Kladder til pull requests, pull requests fra forks og Dependabot-pull requests starter aldrig live-jobbet. |
| En kontakt | Live-jobbet forbliver slået fra, indtil `AGENT_EVAL_ENABLED` er `true`. |
| En rækkebegrænsning | `MAX_ROWS` (25) fejler offlinejobbet, før der bruges tokens. |
| Små datasæt | En evaluering med fem rækker brugte cirka 10.000 til 12.000 dommertokens og tog 50 til 75 sekunder. |

Dommerkald tæller med i implementeringens kvote for tokens pr. minut, så to pull requests, der evaluerer samtidig, kan få HTTP 429 på en lille implementering. Brug en separat implementering til CI, hvis det sker. Hvis en runner dør før oprydningstrinnet, bliver den midlertidige agent og evaluering stående. Gennemgå efterladenskaber nu og da: agenter navngives `<agent>-pr<number>-<run id>`, evalueringer `pr<number>-<run id>-<attempt>`. Sletning af en evaluering sletter ikke det datasæt, den læste: efter at kommandoerne i denne lektion blev kørt igen, var datasæt med navne `eval-data-<timestamp>` der matchede `evals/dataset.jsonl` stadig i projektet, så gennemgå også dem (se [Ryd op](#clean-up)). Kør ikke gates for pull requests efter en tidsplan. Kontinuerlig evaluering af produktion er [Lektion 12](../lesson-12-production-monitoring/README.md).

## Rul tilbage

`rollback.md` er driftsvejledningen. Kort fortalt: en tilbagerulning er en routingændring, ikke en ny udrulning. Fastlås endpointet til den senest fungerende version med `azd ai agent endpoint update`, og kontrollér derefter, hvilken version der svarer. Slet ikke den dårlige version i hast. Learn gør det klart, at sletning ikke er en tilbagerulning.

## Gør pipelinen mere sikker

| Praksis | Hvorfor |
| --- | --- |
| Fastlås hver action til en fuld commit-SHA med versionen i en afsluttende kommentar | Tags kan ændres. Et kompromitteret tag kører i din pipeline med dine tilladelser. |
| Lad Dependabot opdatere fastlåsningerne | Se kodestykket nedenfor. Det opdaterer både SHA'en og kommentaren. |
| Slå repository-politikken til, der kræver fuldlængde-commit-SHA'er for actions | Platformen afviser derefter en action, der ikke er fastlåst, i stedet for at stole på gennemgangen. |
| `permissions: {}` øverst og derefter for hvert job | Et job får ikke adgang til noget, det ikke har bedt om. `id-token: write` vises kun for job, der logger ind på Azure. |
| `persist-credentials: false` ved checkout | Jobbets token efterlades ikke i det repository, der er checket ud. |
| Brug aldrig `pull_request_target` med kode fra pull requesten | Det kører med secrets. Disse skabeloner bruger `pull_request`. |
| Indsæt aldrig `${{ github.event.* }}` tekst i `run:` | Utroværdige titler og grennavne bliver til shell-kode. Videregiv dem via `env:`. |
| Udskriv ikke `azd env get-values` eller råt `azd ai agent show` output | De indeholder id'er og endpoints. Udskriv de to felter, du har brug for. |
| Hold id'er ude af trinnets `env:` blokke, som du ikke kan skjule | GitHub udskriver et trins `env:` værdier øverst i dets log, så skabelonerne videregiver kørsels-id'er gennem filer i `$RUNNER_TEMP`. |
| Gennemgå ændringer af `.github/workflows/` via Code Owners | En pull request fra samme repository kan ændre det workflow, der får Azure-adgang. Godkendelsen af `evaluation` miljøet er den anden kontrol. |

Dependabot læser kun workflows under `.github/workflows/`, så kopiér først skabelonerne. Gem dette som `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Fejlfinding

| Symptom | Årsag | Løsning |
| --- | --- | --- |
| `azure/login` fejler med `AADSTS70021`, ingen matchende post for fødereret identitet | Jobbets OIDC-subjekt har ingen fødereret legitimationsoplysning. Job med `environment:` bruger et miljøsubjekt, og `azd pipeline config` opretter ikke sådanne. | Tilføj en legitimationsoplysning for `repo:<owner>/<repo>:environment:<name>` ([trin 3](#add-the-environment-credentials)). |
| `azure/login` kan ikke hente et ID-token | Jobbet mangler `id-token: write`. | Tilføj kun tilladelsen til det pågældende job. |
| `azd deploy` eller `azd ai agent delete` fejler med en autorisationsfejl (typisk HTTP 403) | Identiteten mangler Foundry User eller Contributor på projektet. | Tildel begge roller på projektniveau. |
| `azd ai agent show` fejler i et nyt azd-miljø | `show` læser værdier, som `azd deploy` skriver til azd-miljøet, og en ny runner har dem endnu ikke. | Kør `show` efter `azd deploy` i samme job. `azd ai agent endpoint show` fungerer i et nyt miljø. |
| `azd ai agent doctor` (uden `--local-only`) fejler på **Hostede agenter er aktive** | Agenten er endnu ikke blevet udrullet til det projekt. | Kør `azd deploy`. Pipelinen bruger kun `--local-only` før udrulning. |
| »Stop, hvis en nyere commit er landet« | Du godkendte eller kørte en ældre kørsel igen. | Godkend den nyeste kørsel. En tilbagerulning er en ny fastlåsning, ikke en genkørsel ([rollback.md](rollback.md)). |
| En smoke-test fejler på `contains_any` | Enten er der en reel regression, eller også har formuleringen ændret sig. | Læs svaret i jobloggen, kør den samme test fra din bærbare ([trin 2](#step-2-replay-the-smoke-cases)), og ret derefter instruktionerne eller udvid formuleringerne. |
| Evalueringen har `errored` rækker | Standardtilknytningen af svar håndterer fejl på rækker med værktøjskald. | Tilknyt `response` til `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` fejler | Den første kørsel kræver evalueringsnavnet og `--path`. | Videregiv navnet, som workflowet gør. |
| Gate-trinnet afsluttes med kode 2 | En kvalitetsoverskridelse (se [Afslutningskoder](#exit-codes)). | Læs joboversigtens tabel, og ret derefter agenten eller tærsklen. |
| `azd ai eval` advarer om, at udvidelsestilstanden ikke kunne læses | `delete` blev kørt uden for et azd-projekt. Advarslen er harmløs. | Ignorér den. Kontrollér, at evalueringen er væk. |
| Evalueringen rammer HTTP 429 | Dommerimplementeringens kvote er opbrugt. | Vent, og kør igen, forhøj kvoten, eller brug en separat implementering til CI. |
| "No tests/test_*.py"-fejl | Agenten har ingen enhedstests. | Tilføj tests. En pipeline uden tests kontrollerer ingenting. |
| Efterladte agenter med navnet `<agent>-pr<number>-<run id>` | Oprydningstrinnet blev ikke kørt. | Slet dem i Foundry-portalen. |

<a id="clean-up"></a>

## Ryd op

Hvis du byggede en rigtig pipeline som øvelse, skal du fjerne det, du oprettede:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Den første kommando sletter agenten, som `dev-onboarding` tjenesten i `azure.yaml` beskriver, inklusive alle dens versioner. Kør den i agentmappen: azd slår tjenestenavnet op i `azure.yaml`, så et agentnavn, der afviger fra tjenestenavnet, afvises. Tilføj `--version <number>` for at slette én version. `azd ai eval delete` fjerner evalueringen og dens kørsler, ikke det datasæt, den læste. Datasæt med navne `eval-data-<timestamp>` hvis rækker matcher din `evals/dataset.jsonl` bliver i projektet, så find og slet dem også. Datasætkommandoerne kommer fra den separate Beta- `azure.ai.dataset` udvidelse, og [Lektion 9](../lesson-9-agent-optimizer/README.md#clean-up) viser, hvordan du installerer den, bruger kommandoerne og kontrollerer et datasæts rækker, før du sletter efter dets præfiks. Slet derefter miljøerne under **Indstillinger** > **Miljøer** og `AGENT_EVAL_ENABLED` variablen, og fjern de kopierede workflows. Hvis du sletter appregistreringen, fjernes dens fødererede legitimationsoplysninger.

<a id="what-is-validated"></a>

## Hvad der er valideret

Kontrolleret den 10. december 2026 med azd 1.40.2, `azure.ai.agents` 1.3.1 og `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Kør live** mod et midlertidigt Microsoft Foundry-projekt ved manuelt at køre de kommandoer, som workflowsene kører, med en udvikleridentitet:

- At tage Lektion 4's `azure.yaml` i brug i en midlertidig mappe med `azd ai agent init --template`, og derefter `azd deploy --no-prompt`.
- De fem smoke-tests (5 af 5 bestået), både via runnerscriptet i [Trin 2](#step-2-replay-the-smoke-cases) og som en almindelig forespørgsel i [`rollback.md`](rollback.md), i bash og PowerShell.
- At fastlåse endpointet til en version, udrulle en ny version, promovere den, kontrollere den leverede version via `agent_reference.version`, rulle tilbage og `azd ai agent delete --version`.
- Den `.agentignore` ændring: Lektion 4's egen `.agentignore`, `azd package` placerer `azure.yaml` i kodepakken. Når `azure.yaml` var udelukket, oprettede det ingen ny version at ændre versionsvælgeren og køre `azd deploy --no-prompt` igen.
- Evalueringsgaten: `create`, `run start`, `run show --wait --fail-on`, `run output export`, og `delete`, inklusive evidensfilteret, en tærskel pr. evaluator og afslutningskoderne.
- Flowet med en midlertidig agent pr. pull request, inklusive oprydning.
- `azd ai agent doctor --local-only` (7 bestået, 0 fejlet, 8 sprunget over).

**Kontrolleret offline:** `tests/test_agent_cicd.py` parser begge workflows og kontrollerer fastlåsningerne, tilladelserne, udløserne, smoke-testene, evalueringsfilerne, evidensfilteret samt kommandoerne og flagene i denne README. `actionlint` 1.7.12 med ShellCheck rapporterede ingen problemer for nogen af skabelonerne.

**Ikke kørt:**

- En workflowkørsel, der hostes af GitHub, så miljøgodkendelser, OIDC-login fra en runner, samtidighedsadfærd, mens et job venter på godkendelse, og upload af artefakter er ikke testet.
- `azd pipeline config` og `az ad app federated-credential create`. Beskrivelserne stammer fra hjælpeteksten og azd-kildekoden.
- Den `microsoft/ai-agent-evals` handling.
- Det minimale sæt Azure-roller. Gennemspilningen brugte en udvikleridentitet.
- Om sletning af en agent også fjerner dens Entra-agentidentitet.
- Separate staging- og produktionsprojekter. Gennemspilningen brugte ét projekt til begge faser.

<a id="sources"></a>

## Kilder

- [Konfigurer CI//CD for hostede agenter med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (forhåndsvisning)
- [Konfigurer CI//CD for en hostet agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Sådan kører du en evaluering i GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (forhåndsvisning)
- [Kør agentevalueringer med azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (forhåndsvisning)
- [Oversigt over Microsoft Foundry-evalueringsudvidelsen](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promovér hostede agenter til produktion med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Administrer hostede agenter](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Agentudviklingens livscyklus i Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Hostede agenter i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Tidsplan for udfasning af modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Godkendelse til Azure fra GitHub Actions med OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Se nærmere på Azure Developer CLI-understøttelse af CI/CD-pipelines](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Udgivelsesnoter til azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Om sikkerhedshærdning med OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Administration af miljøer til udrulning](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Reference til sikker brug](https://docs.github.com/en/actions/reference/security/secure-use)
- [Hold dine actions opdaterede med Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Brug betingelser til at styre jobafviklingen](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) og [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Næste trin

- Overvåg agenten efter udgivelsen: [Lektion 12: produktionsovervågning](../lesson-12-production-monitoring/README.md).
- Forbedr agenten ud fra dens spor før næste udgivelse: [Lektion 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Kør planlagt arbejde mod din agent: [Lektion 10: rutiner](../lesson-10-routines/README.md).
- Giv agenten hukommelse og færdigheder: [Lektion 14: hukommelse og færdigheder](../lesson-14-memory-and-skills/README.md).
- Gennemgå selve udrulningen igen: [Lektion 4](../lesson-4-agentdeployment/README.md) og [Lektion 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->