# Lektion 13: Udrul agenter med CI/CD

I lektion 4 og 5 udrullede du Developer Onboarding-agenten manuelt med `azd deploy`. Det fungerer til en første udgivelse. Det fungerer ikke til den tiende: Ingen husker, hvilken version der er live, ingen kører kontrollen igen, og en dårlig promptændring når ud til brugerne, før nogen har læst den.

I denne lektion sætter du en pipeline op omkring den samme agent. Hver pull request evalueres. Hver fletning bygges, testes, udrulles til staging, smoke-testes og promoveres kun til produktion, når en person har godkendt det. Du får to GitHub Actions-workflows, der er klar til at kopiere, en smoke-testfil, du kan afspille igen på din bærbare computer, en lille evaluering og en vejledning til tilbagerulning.

> **Status:** kontrolleret 10. december 2026. Udvidelsen `azd ai eval` kommando (udvidelsen `azure.ai.evaluations` 1.0.0-beta.2) og `microsoft/ai-agent-evals` GitHub Action er **beta**, og dele af Learn-vejledningen om CI/CD til hostede agenter er markeret som **(forhåndsvisning)**. Kommandoer og output kan ændre sig. Learn-siderne er angivet under [Kilder](#sources).

> **Hvad er valideret:** Offline-testene i `tests/test_agent_cicd.py` og `actionlint` kontrollerer begge workflow-skabeloner. Kommandoerne, som workflowsene kører, blev afprøvet manuelt mod et midlertidigt Microsoft Foundry-projekt med azd 1.40.2 og `azure.ai.agents` 1.3.1. **Der blev ikke kørt noget workflow på GitHub-hostede runners, og `azd pipeline config` blev ikke kørt.** Den fulde liste findes under [Hvad er valideret](#what-is-validated).

## Læringsmål

Efter denne lektion kan du:

- Forklare, hvordan levering af en agent adskiller sig fra levering af en almindelig app.
- Konfigurere adgangskodeløst login fra GitHub til Azure (OIDC), og vide præcis, hvad `azd pipeline config` opretter.
- Gøre pull requests afhængige af en beståelsesprocent for evalueringen med `azd ai eval`.
- Udrulle til staging, smoke-teste og promovere til produktion efter godkendelse uden at sende trafik til en ikke-testet version.
- Rulle tilbage ved at rette endpointet mod en version, der er kendt for at fungere.
- Holde pipelinen billig, sikker for pull requests fra forks og beskyttet mod angreb på forsyningskæden.

## Forudsætninger

| Du skal bruge | Hvorfor |
| --- | --- |
| Den hostede agent fra lektion 4, udrullet mindst én gang | Pipelinen udruller `lesson-4-agentdeployment/hosted-agent`. |
| [lektion 3](../lesson-3-agent-evals/README.md) (evalueringer) | Porten genbruger idéen med evaluatorer, der bedømmes af en dommer. |
| Et GitHub-repository, som du kan administrere, med environments | Environments indeholder godkendelser og variabler for hvert trin. Med GitHub Free-abonnementet er environments kun tilgængelige for offentlige repositories. |
| Azure Developer CLI (`azd`) 1.40.2 eller nyere | Skabelonerne fastlåser version 1.40.2. |
| Udvidelsen `azure.ai.agents` udvidelsen (1.3.1) | Installer den med `azd extension install azure.ai.agents --version 1.3.1`. |
| Udvidelsen `azure.ai.evaluations` udvidelsen (**beta**, 1.0.0-beta.2) | Installer den med `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Udvidelsespakken `microsoft.foundry` indeholder den ikke, så installér den særskilt. |
| Python 3.13 | Testene for agenten fra lektion 4 køres med 3.13 i CI. |
| GitHub CLI (`gh`) | Indstiller variabler og verificerer action-pins. |
| `jq` og `yq` (valgfrit) | Afspil workflow-trinnene igen på din maskine. Skabelonerne bruger de kopier, der allerede findes på GitHub-hostede runners. |
| Tilladelse til at oprette en Microsoft Entra-appregistrering og tildele roller på Foundry-projektet | OIDC kræver en identitet til pipelinen. Spørg en administrator, hvis du ikke kan oprette den. |

Skabelonerne læser navnet på modeludrulningen fra variablen `MODEL_DEPLOYMENT` , og kurset bruger `gpt-5.1` til chat og til evalueringsdommeren. Modeller udfases efter en offentliggjort tidsplan, så tjek [tidsplanen for udfasning af modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) før du vælger en udrulning til en pipeline, der skal køre i flere måneder.

## Hvordan levering af agenter adskiller sig fra levering af apps

En agentpipeline har de samme trin som alle andre: build, test, deploy, release. Det, der ændrer sig, er, hvad hvert trin kan garantere.

| Hensyn | Almindelig app-pipeline | Agentpipeline |
| --- | --- | --- |
| Hvad en bestået test betyder | Samme input, samme output. Du kontrollerer, at de er ens. | Den samme prompt får en anden formulering hver gang. **Smoke-testtilfælde** kontroller løse, versalfølsomme delstrenge for at vise, at agenten er aktiv og holder sig inden for sit område. En **evaluering** måler kvalitet: en dommermodel vurderer svar på et datasæt, og porten kræver en beståelsesprocent, ikke at "alt er grønt". |
| Hvad der ændrer sig uden en commit | Næsten intet: Afhængighederne er låst. | Modeludrulningernes (versioner udfases, kvoter ændres), værktøjsendpoints og indholdet af vector stores. Den samme commit kan opføre sig anderledes i næste uge, så kør også kontroller efter en tidsplan ([lektion 12](../lesson-12-production-monitoring/README.md)). |
| Deploy kontra release | Deploy er release. | `azd deploy` opretter en ny, uforanderlig agent **version**. Agentens endpoint betjener den nyeste version, medmindre du fastlåser en bestemt. Release er en ændring af routingen, så fastlås først produktion. |
| Tilbagerulning | Udrul den gamle build igen. | Ret endpointet mod en ældre version. Versioner bliver liggende, indtil du sletter dem, og versionsnumre genbruges aldrig. |
| Identiteter | Én udrulningsidentitet. | Pipelineidentiteten foretager udrulningen. Hver agents egen identitet kalder modeller og værktøjer under kørslen. Giv hver identitet kun de roller, den har brug for. |
| Environments | Ofte én app med flere slots. | Learn anbefaler ét Foundry-projekt pr. environment. |
| Omkostninger ved en testkørsel | CPU-minutter. | Også modeltokens. En evaluering med fem rækker brugte omkring 10.000 til 12.000 dommertokens og tog cirka et minut under afspilningen i denne lektion. |

## Indhold i denne lektion

| Forløb | Indhold |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push til `main`: build og test, udrul til staging, smoke-test, og promover derefter til produktion efter en godkendelse. |
| `workflows/evaluate-agent.yml` | Pull request-port: offlinekontroller for alle og en live-evaluering for pull requests fra samme repository. |
| `smoke-cases.json` | Fem smoke-testtilfælde, der kan afspilles igen, i samme format som kursets smoke-workflow bruger. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Evalueringsdefinitionen og dens datasæt med fem rækker. |
| `evals/evidence.jq` | Opretter evidensartefaktet ud fra en tilladelsesliste, så agentsvar aldrig forlader kørslen. |
| `rollback.md` | Vejledningen til tilbagerulning. |

Workflowsene ligger i denne mappe, ikke i `.github/workflows/`, så de kører aldrig i kursusrepositoryet. Kopiér dem til dit eget repository for at bruge dem ([trin 5](#step-5-copy-and-adapt-the-templates)).

## Pipelinen i korte træk

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Port | Hvor | Stopper pipelinen, når |
| --- | --- | --- |
| Enhedstests | `build-test`, `offline-checks` | En af agentens tests fejler, eller agenten ikke har nogen tests. |
| `azd ai agent doctor --local-only` | `build-test` | Projektdefinitionen eller pakkefilerne er ugyldige. Intet Azure-login. |
| Smoke-testtilfælde | `deploy-staging`, `promote-production` | En udrullet version svarer ikke eller bevæger sig uden for sit område. |
| Beståelsesprocent for evalueringen | `live-eval` | Færre end 80 procent af rækkerne består. |
| Godkendelse af environment | `evaluation`, `production` | En påkrævet kontrollant har ikke godkendt. |
| Kontrol af den betjente version | `promote-production` | Endpointet betjener ikke den version, du netop har promoveret. |

## Trin 1: Kør kontrollerne på din maskine

Kør det, som jobbet `build-test` kører, så en fejlet pipeline aldrig kommer som en overraskelse.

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

Kør derefter offlinekontrollen af projektet. Den kræver ikke login: Pladsholderværdier bruges i stedet for Foundry-projektet.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Kommandoen afsluttes med 0, når mindst én kontrol er bestået, og ingen fejlede, med 1, når en kontrol fejlede, og med 2, når alle kontroller blev sprunget over. `azd env new` gør det nye environment til standard, så når du er færdig, skal du slette mappen `.azure/offline` og køre `azd env select <your-environment>` for at vende tilbage til dit eget.

## Trin 2: Afspil smoke-testtilfældene igen

`smoke-cases.json` har samme format som filen, som kursets smoke-workflow bruger. Hvert tilfælde sender en prompt til agentens Responses-endpoint og kontrollerer svaret:

| Kontrol | Betydning |
| --- | --- |
| `status` | HTTP-statussen skal stemme overens. |
| `contains_any` | Mindst ét af ordene skal forekomme. |
| `contains_all` | Alle ordene skal forekomme. |
| `contains_none` | Ingen af ordene må forekomme. |

Sammenligningen skelner ikke mellem store og små bogstaver, så agenten må gerne formulere et svar anderledes. `save_response_id_as` og `use_previous_response_id` kæd to ture sammen, sådan som `threading-turn-2` kontrollerer, at agenten husker, hvad du sagde.

Hold smoke-testtilfældene få og billige. De viser, at agenten er aktiv og holder sig inden for sit område. Evalueringen bedømmer kvaliteten.

Pipelinen kører disse tilfælde med `JFolberth/ai-smoketest` handlingen. Du kan køre det samme runner-script, fastlåst til den samme commit, fra din bærbare computer. Udrul først agenten, og læs den version, den oprettede:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Outputtet fra `show` indeholder id'er, så læs kun de felter, du har brug for: `name`, `version` og `status`.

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

Erstat `--agent-version 1` med den rapporterede version `show` . Udelad flaget for at teste den version, endpointet betjener. Sæt `FOUNDRY_PROJECT_ENDPOINT` til `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Slet `smoke-tests.py` , når du er færdig. Det er en downloadet kopi, ikke en del af lektionen.

## Trin 3: Lad GitHub logge på Azure uden en hemmelighed

OpenID Connect (OIDC) lader et workflow udveksle et kortlivet GitHub-token med et Azure-token. Du gemmer ingen adgangskode. Azure har tillid til en **fødereret legitimationsoplysning** som angiver: Tokens fra dette repository med dette subject må fungere som denne app. Handlingen `azure/login` foretager udvekslingen. `azd config set auth.useAzCliAuth true` får derefter azd til at genbruge den Azure CLI-session.

Du kan oprette identiteten på to måder:

| | `azd pipeline config` | Manuelt (portal eller `az`) |
| --- | --- | --- |
| Indsats | Én interaktiv kommando. | Flere trin. |
| Roller | Tildeler som standard Contributor og User Access Administrator. `--principal-role` ændrer rollerne. | Du tildeler de roller, som Learn angiver: **Foundry User** og **Contributor** på Foundry-projektet. |
| Fødererede legitimationsoplysninger | Kun subjects for grene og pull requests. | Én for hvert subject, du bruger, herunder environments. |
| Variabler | Skriver repository-variabler. | Du skriver dem selv. |
| Velegnet til | Læring i et sandbox-abonnement. | Delte abonnementer og produktionsabonnementer. |

### Hvad `azd pipeline config` gør

`azd pipeline config` er interaktiv. Den kan ikke køres med `--no-prompt`, selv når azd selv aktiverer no-prompt-tilstand i CI. Da den ændrer din tenant, **kørte** denne lektion den ikke. Beskrivelsen nedenfor stammer fra kommandoens hjælp og kildekoden til azd 1.40.2.

```bash
azd pipeline config
```

Kommandoen:

1. Opretter eller genbruger (`--principal-id`, `--principal-name`)en Microsoft Entra-appregistrering og service principal.
2. Tildeler roller til den. Standardindstillingen er Contributor og User Access Administrator på dit abonnement, hvilket er langt mere, end en udrulningspipeline har brug for.
3. Tilføjer fødererede legitimationsoplysninger med udstederen `https://token.actions.githubusercontent.com` og målgruppen `api://AzureADTokenExchange`. Subjects er `repo:<owner>/<repo>:pull_request`, din aktuelle gren og `main`.
4. Angiver repository **variabler**, , ikke hemmeligheder: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` og `AZURE_CLIENT_ID`. Disse id'er er ikke legitimationsoplysninger. Hemmeligheder kommer kun fra `pipeline.secrets` i `azure.yaml`.
5. Tilføjer en startfil `.github/workflows/azure-dev.yml` , hvis dit repository ikke allerede har en. Den er ikke fastlåst og har en `id-token: write`på øverste niveau, så brug i stedet denne lektions skabeloner.

Det gør **ikke** opretter fødererede legitimationsoplysninger til GitHub-miljøer. Hvis du brugte en ældre azd, og dine Bicep- eller Terraform-parametre indeholder anførselstegn, omvendte skråstreger eller linjeskift, skal du køre den igen efter opgradering til azd 1.40.2, fordi denne udgivelse ændrede, hvordan disse værdier gemmes (se udgivelsesnoterne i [Kilder](#sources)).

Brug ikke `--auth-type client-credentials` til denne pipeline. Den opretter en langlivet hemmelighed, hvilket er præcis det, OIDC undgår.

### Tilføj legitimationsoplysningerne til miljøet

Et job, der angiver `environment:` får OIDC-subjektet `repo:<owner>/<repo>:environment:<name>`. Hvert af de tre miljøer i skabelonerne skal have sin egen fødererede legitimationsoplysning:

| Job | Miljø | Subjekt |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Gem dette som `credential-production.json`, og gentag derefter for de to andre med deres egne navne og subjekter. Dette trin blev ikke kørt i forbindelse med lektionen:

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

## Trin 4: Opret miljøerne og variablerne

Opret miljøerne under **Indstillinger** > **Miljøer**:

| Miljø | Bruges af | Beskyttelse |
| --- | --- | --- |
| `evaluation` | Pull requestens live-evaluering | Påkrævede godkendere. En pull request fra det samme lager kan redigere workflowfilen, så denne godkendelse er det, der forhindrer ikke-gennemgået kode i at få adgang til Azure. |
| `staging` | Udrul til staging | Udrulningsgrene: `main` kun. |
| `production` | Forfrem til produktion | Påkrævede godkendere (op til seks), **Forhindr selvgodkendelse**, Udrulningsgrene: `main` kun. |

Et jobs `environment:` bestemmer, hvilke miljøvariabler og hemmeligheder det læser, og miljøhemmeligheder bliver først tilgængelige for et job, når dets godkendelser er gennemført. Derfor læser skabelonerne Foundry-værdierne fra hvert miljø. Den ene undtagelse er `AGENT_EVAL_ENABLED`: `live-eval` jobbets `if:` evalueres, før miljøet er kendt, så denne indstilling skal være en **lager-** variabel.

Føj disse variabler til **hvert** miljø med dets egne værdier. Brug `gh variable set` eller indstillingssiden:

| Navn | Værdi |
| --- | --- |
| `AZURE_CLIENT_ID` | Programregistreringens program- (klient-) id. |
| `AZURE_TENANT_ID` | Dit Entra-lejer-id. |
| `AZURE_SUBSCRIPTION_ID` | Abonnementet, der indeholder Foundry-projektet. |
| `AZURE_LOCATION` | Projektets område, f.eks. `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Projektets Azure-ressource-id, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Modeludrulningens navn i projektet, f.eks. `gpt-5.1`. |
| `VECTOR_STORE_ID` | Vektorlageret, som agenten fra lektion 4 søger i. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Slå derefter live-evalueringen til. Den er slået fra, indtil du angiver denne lager-variabel:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Hemmeligheder eller variabler?

| Værdi | Gemmes som | Hvorfor |
| --- | --- | --- |
| Klient-, lejer- og abonnements-id'er | Variabel (eller en miljøhemmelighed, hvis din organisation foretrækker det) | De identificerer identiteten. De er ikke legitimationsoplysninger: Det er det fødererede legitimationsoplysnings subjekt, der afgør, hvem der kan logge på. Skabelonerne læser `secrets.X || vars.X`, så begge dele fungerer. |
| Foundry-slutpunkt, projekt-id, modelnavn | Variabel | Konfiguration. |
| Adgangskoder, nøgler, klienthemmeligheder | Ingen steder. | OIDC fjerner behovet for dem. Hvis du tilføjer en, skal du gemme den som en miljøhemmelighed og aldrig udskrive den. |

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

Foretag disse ændringer, før du pusher:

| Hvor | Hvad |
| --- | --- |
| `env:` øverst i hver fil | `AGENT_DIR`, `SERVICE` (tjenestenavnet i `azure.yaml`), `SMOKE_CASES`, og de fastlåste versioner. |
| `paths:` filtrerer | Filtre kan ikke læse `env`, så ret også de bogstavelige stier. |
| `PASS_RATE`, `MAX_ROWS` | Tærsklen for gaten og grænsen for datasættets størrelse i `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` og dit eget datasæt. |

Alle handlinger i skabelonerne er fastlåst til et fuldt commit-SHA med versionen i en efterfølgende kommentar. Kontrollér selv alle fastlåsninger. Kommandoen udskriver det commit, som tagget peger på:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

For `actions/checkout` ved `v7.0.1` udskriver den `3d3c42e5aac5ba805825da76410c181273ba90b1`, værdien i skabelonerne.

## Sådan fungerer udrulningsworkflowet

`deploy-hosted-agent.yml` kører ved et push til `main` som ændrer agenten, smoke-testene eller workflowet, samt efter behov. Workflowets overordnede `permissions` er tomme. Hvert job anmoder kun om det, det har brug for, og kun de to udrulningsjob får `id-token: write`.

### Byg og test

`build-test` har ikke adgang til Azure. Det installerer agentens afhængigheder, kører dens enhedstests (og fejler, hvis der ikke er nogen, fordi en pipeline uden tests ikke kontrollerer noget), validerer `smoke-cases.json` med `jq`, og kører derefter `azd ai agent doctor --local-only` med pladsholderværdier.

### Udrul til staging

`deploy-staging` kører i `staging` miljøet, én ad gangen (`cancel-in-progress: false`, så en nyere kørsel venter i stedet for at afbryde en udrulning midt i processen). Den logger på med OIDC og gør derefter følgende:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` kører på en ny runner, så workflowet angiver alle de værdier, agentens `azure.yaml` har brug for: lejeren, projektets slutpunkt og id, modeludrulningen og vektorbutikken. Workflowet skriver outputtet fra `show` til en fil under `$RUNNER_TEMP` og udskriver kun versionen og status. Status skal være `active`. Derefter køres smoke-testene mod netop denne version.

Før udrulningen sikrer workflowet sig, at `azure.yaml` er angivet i agentens `.agentignore`. azd pakker `azure.yaml` koden, medmindre du udelader den, og produktionsjobbet redigerer `azure.yaml` i runnerens arbejdsområde. Uden udeladelsen ville en ændring af routing ændre pakken og oprette en ny version.

### Forfrem til produktion

`promote-production` venter på en godkender. En godkender kan godkende flere timer efter et push, så jobbet starter med en kontrol: Hvis `main` har et nyere commit end det, denne kørsel byggede, stopper den. Godkend i stedet den nyere kørsel. Derefter:

1. **Find den version, som produktionen betjener nu.** En ny runner har ingen azd-tilstand for agenten, så jobbet spørger Foundry REST API, hvilken version slutpunktet betjener. En 404 betyder, at dette er den første udgivelse.
2. **Fastlås produktionen til den version.** Slutpunktet følger den nyeste version, medmindre en versionsvælger angiver andet, og `azd deploy` anvender vælgeren i `azure.yaml`. Derfor skriver jobbet en regel på 100 procent for den aktuelle version i `azure.yaml`, kører derefter `azd ai agent endpoint update "$SERVICE" --force --no-prompt` og kontrollerer resultatet med `azd ai agent endpoint show "$SERVICE" -o json`. Der oprettes ingen ny version.
3. **Udrul kandidaten.** `azd deploy --no-prompt` opretter den nye version. Produktionen betjener stadig den fastlåste version.
4. **Smoke-test kandidaten** via en session, der er fastlåst til en version. En fastlåst session forbliver på kandidaten, mens dens beregning kører. Efter timeout for inaktivitet (15 minutter som standard) genoptages den på slutpunktets version.
5. **Forfrem.** Skriv en regel på 100 procent for kandidaten, og kør `endpoint update` igen.
6. **Bekræft.** En ny anmodning uden en session skal komme fra den forfremmede version. Svaret rapporterer versionen i `agent_reference.version`.
7. **Kør smoke-testen igen, sådan som klienterne ser det**, uden en version.
8. **Fortryd ved fejl.** Hvis et trin efter forfremmelsen fejler, fastlåser jobbet den tidligere version igen. Kandidaten slettes aldrig. Se [rollback.md](rollback.md).

Tre detaljer er vigtige, og afspilningen til denne lektion bekræftede dem alle:

- Vælgeren er en bogstavelig værdi. azd udvider ikke `${VAR}` i `agentEndpoint`, så jobbet redigerer filen i runnerens arbejdsområde. Redigeringen bliver aldrig committet.
- Vælgeren accepterer én regel på 100 procent. En opdeling i to regler blev afvist med HTTP 400, så skabelonerne dirigerer al trafik til én version.
- Den første udgivelse kan ikke gates. Der er intet at fastlåse, og standardvælgeren betjener den nyeste version. Godkendelsen og smoke-testen i staging beskytter den stadig.

## Trin 6: Gate pull requests med en evaluering

`evaluate-agent.yml` har to jobs.

**`offline-checks`** kører for alle pull requests, også fra forks. Det kører agentens tests, validerer smoke-testene, kontrollerer, at evalueringsdefinitionen har ét agentmål og mindst én evaluator, og fejler, hvis datasættet er tomt, har en række uden en `query`, eller har mere end `MAX_ROWS` rækker. Det bruger ingen tokens.

**`live-eval`** kører kun, når alle disse betingelser er opfyldt: lager-variablen `AGENT_EVAL_ENABLED` er `true`, pull requesten kommer fra det samme lager, den er ikke et kladdeudkast, og forfatteren er ikke Dependabot. Pull requests fra forks og Dependabot får ingen hemmeligheder og intet OIDC-token, så de når aldrig frem til jobbet. Jobbet:

1. Udruller pull requestens kode som en **midlertidig agent** med navnet `<agent>-pr<number>-<run id>`, ved at give tjenesten et nyt navn i runnerens kopi af `azure.yaml`. Hver pull request tester sin egen kode og berører aldrig den rigtige agent.
2. Smoke-tester den midlertidige agent. Fem billige anmodninger beviser, at udrulningen fungerer, før evalueringen bruger dommertokens.
3. Registrerer evalueringen under et navn, der er unikt for kørslen, starter den og venter:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Bygger et **evidens-** artefakt med `evals/evidence.jq`, skriver en oversigtstabel til jobbet og fejler kontrollen, hvis gaten fejlede.
5. Sletter altid evalueringen og den midlertidige agent, også ved fejl eller annullering:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Sådan fungerer beståelsesprocenten

`--fail-on "pass-rate=0.8"` dividerer antallet af beståede rækker med det samlede antal rækker. Rækker med fejl, driftsfejl eller status som sprunget over tæller alle negativt, så én ødelagt række koster lige så meget som ét forkert svar.

Definitionen i `evals/azure.eval.yaml` bruger den indbyggede `builtin.relevance` evaluator, der giver hvert svar en score fra 1 til 5. En række består, når dens score når evaluatorens tærskel, som er 3, medmindre du angiver `initializationParameters.threshold`. Afspilningen bekræftede, at en tærskel pr. evaluator respekteres. Dommermodellen kommer fra `MODEL_DEPLOYMENT`, så kørslen kræver ingen anden udrulning.

To detaljer kostede tid under afspilningen:

- **Tilknyt svaret til `{{sample.output_text}}`.** Standardtilknytningen sender `sample.output_items`, hvilket giver fejl for rækker, hvor agenten kaldte det hostede MCP-værktøj. Rækker med fejl tæller negativt i beståelsesprocenten.
- **Brug evalueringsnavnet, ikke dets id, ved den første kørsel.** `azd ai eval run start` kræver `--eval <name>` og `--path`. En ny runners `create` opretter altid en ny evalueringsgruppe, og derfor får hver kørsel sit eget navn og sletter gruppen.

### Afslutningskoder

Learn siger, at kommandoen afsluttes med 1 ved både en kvalitetsoverskridelse og en driftsfejl. I afspilningen afsluttedes azd 1.40.2 med `azure.ai.evaluations` 1.0.0-beta.2 med afslutningskoden **2** ved en kvalitetsoverskridelse og **1** ved en driftsfejl. Workflowet behandler enhver afslutningskode, der ikke er nul, som en fejl, så det afhænger ikke af forskellen. Dine egne scripts bør gøre det samme.

### Hvad evidensen indeholder

Den rå eksport indeholder agentens fulde svar, et link til en rapport og et brugernavn, så workflowet uploader den aldrig. `evals/evidence.jq` kopierer kun en tilladelsesliste: gateindstillingerne, kørselsstatus og antal, tokenforbrug og for hver række forespørgslen, agentversionen, evaluatoren, scoren, tærsklen, etiketten og en begrundelse fra bedømmeren afkortet til 300 tegn. Begrundelsen kan citere nogle få ord fra svaret, så behandl artefaktet som følsomt. Det opbevares i 14 dage. De rå filer slettes i oprydningstrinnet.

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

Hent `<run-id>` fra `run start` outputtet. Send gatens afslutningskode videre til `--arg gate_exit`. `export.json` indeholder fulde svar og et link til en rapport, så den er git-ignoreret. Slet den, når du er færdig. I PowerShell skal du erstatte `"$FOUNDRY_PROJECT_ENDPOINT"` med `$env:FOUNDRY_PROJECT_ENDPOINT` og bruge `cd lesson-13-agent-cicd\evals`.

### Alternativer (Beta)

Learn beskriver også `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), som tager agent-id'er som `name:version`. Den er **Beta**, det er et tag, der kan ændres, og denne lektion kørte det ikke. Hvis du tager det i brug, skal du fastlåse det til en gennemgået commit ligesom alle andre actions her.

### Bemærkning om Evals API

OpenAI Python SDK viser en meddelelse om, at OpenAI-platformens Evals API er udfaset, med en nedlukningsdato den 30. november 2026. Evalueringskørslerne til denne lektion lykkedes stadig den 10. december 2026, og Learn-siderne for `azd ai eval` og GitHub Action, som blev kontrolleret samme dag, nævner ikke udfasningen. Denne lektion bruger `azd ai eval`, den sti, som Learn dokumenterer til pipelines. Læs Learn-siderne igen i [Kilder](#sources) før du bygger videre på det, og hold øje med ændringer.

## Beskyttelse af grene

Beskyt `main` under **Indstillinger** > **Grene** (eller et regelsæt):

- Kræv en pull request før fletning, og kræv godkendelse fra Code Owners. Tilføj en `CODEOWNERS` post for `.github/workflows/` så workflowændringer kræver en gennemgang fra dem, der ejer pipelinen.
- Kræv statuskontrollerne **Offlinekontroller** og **Evaluer pull requestens agent**.
- Kræv, at grene er opdaterede før fletning.
- Bloker force-push og sletninger.

Et påkrævet job, der er **sprunget over** rapporterer `Success` og blokerer ikke fletningen. Sådan slipper pull requests fra forks, kladde-pull requests og en ikke-indstillet `AGENT_EVAL_ENABLED` igennem live-gaten. Ved bidrag fra forks skal du gennemgå ændringen og derefter pushe grenen til dit repository, så pull requesten kommer fra det samme repository og kører gaten. Behandl en manglende `AGENT_EVAL_ENABLED` som en slået fra gate, ikke som en bestået gate.

## Omkostningsstyring

| Mekanisme | Sådan bruger skabelonerne den |
| --- | --- |
| Stifiltre | Begge workflows kører kun, når agenten, evalueringen, smoke-casene eller workflowfilen ændres. |
| Samtidighed | Evalueringen annullerer en ældre kørsel af den samme pull request. Udrulningsjobbene sættes i kø i stedet, så en udrulning aldrig afbrydes midtvejs. |
| Regler for udeladelse | Kladde-pull requests, pull requests fra forks og Dependabot-pull requests starter aldrig live-jobbet. |
| En kontakt | Live-jobbet forbliver slået fra, indtil `AGENT_EVAL_ENABLED` er `true`. |
| En rækkebegrænsning | `MAX_ROWS` (25) fejler offlinejobbet, før der bruges tokens. |
| Små datasæt | En evaluering med fem rækker brugte omkring 10.000 til 12.000 bedømmer-tokens og tog 50 til 75 sekunder. |

Kald til bedømmeren tæller med i udrulningens kvote for tokens pr. minut, så to pull requests, der evalueres samtidig, kan få HTTP 429 på en lille udrulning. Brug en separat udrulning til CI, hvis det sker. Hvis en runner dør, før oprydningstrinnet køres, bliver den midlertidige agent og evaluering liggende. Ryd rester op en gang imellem: agenter hedder `<agent>-pr<number>-<run id>`, evalueringer `pr<number>-<run id>-<attempt>`. Sletning af en evaluering sletter ikke det datasæt, den læste: efter at kommandoerne i denne lektion blev kørt igen, lå datasæt med navne `eval-data-<timestamp>` hvis rækker matchede `evals/dataset.jsonl` stadig i projektet, så ryd også dem op (se [Ryd op](#clean-up)). Kør ikke pull request-gates igen efter en tidsplan. Kontinuerlig evaluering af produktion er [Lektion 12](../lesson-12-production-monitoring/README.md).

## Tilbagerulning

`rollback.md` er kørselsvejledningen. Kort fortalt: en tilbagerulning er en ændring af routingen, ikke en ny udrulning. Fastlås endpointet til den seneste fungerende version med `azd ai agent endpoint update`, og kontrollér derefter, hvilken version der svarer. Slet ikke den dårlige version i hast. Learn gør det klart, at sletning ikke er en tilbagerulning.

## Gør pipelinen mere robust

| Praksis | Hvorfor |
| --- | --- |
| Fastlås hver action til en fuld commit-SHA med versionen i en afsluttende kommentar | Tags kan ændres. Et kompromitteret tag kører i din pipeline med dine tilladelser. |
| Lad Dependabot opdatere fastlåsningerne | Se kodestykket nedenfor. Det opdaterer SHA'en og kommentaren sammen. |
| Slå repositorypolitikken til, som kræver fuldlængde-commit-SHA'er for actions | Platformen afviser derefter en action, der ikke er fastlåst, i stedet for at være afhængig af gennemgang. |
| `permissions: {}` øverst og derefter pr. job | Et job får ikke noget, det ikke har bedt om. `id-token: write` vises kun på job, der logger på Azure. |
| `persist-credentials: false` ved checkout | Jobbets token efterlades ikke i det checkede repository. |
| Brug aldrig `pull_request_target` med kode fra pull requesten | Det kører med hemmeligheder. Disse skabeloner bruger `pull_request`. |
| Læg aldrig `${{ github.event.* }}` tekst i `run:` | Ikke-betroede titler og grennavne bliver til shell-kode. Send dem via `env:`. |
| Udskriv ikke `azd env get-values` eller rå `azd ai agent show` output | De indeholder id'er og endpoints. Udskriv de to felter, du har brug for. |
| Hold id'er ude af trinnets `env:` blokke, som du ikke kan skjule | GitHub udskriver et trins `env:` værdier øverst i loggen, så skabelonerne sender kørsels-id'er via filer i `$RUNNER_TEMP`. |
| Gennemgå ændringer af `.github/workflows/` via Code Owners | En pull request fra samme repository kan redigere workflowet, der får Azure-adgang. Godkendelsen af `evaluation` miljøet er den anden kontrol. |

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
| `azure/login` fejler med `AADSTS70021`, ingen matchende post for fødereret identitet | Jobbets OIDC-subject har ingen fødereret legitimationsoplysning. Job med `environment:` bruger et miljø-subject, og `azd pipeline config` opretter ikke sådanne. | Tilføj en legitimationsoplysning for `repo:<owner>/<repo>:environment:<name>` ([trin 3](#add-the-environment-credentials)). |
| `azure/login` kan ikke hente et ID-token | Jobbet mangler `id-token: write`. | Tilføj kun tilladelsen til det pågældende job. |
| `azd deploy` eller `azd ai agent delete` fejler med en autorisationsfejl (typisk HTTP 403) | Identiteten mangler Foundry User eller Contributor på projektet. | Tildel begge roller på projektniveau. |
| `azd ai agent show` fejler i et nyt azd-miljø | `show` læser værdier, som `azd deploy` skriver til azd-miljøet, og en ny runner har ingen endnu. | Kør `show` efter `azd deploy` i samme job. `azd ai agent endpoint show` fungerer i et nyt miljø. |
| `azd ai agent doctor` (uden `--local-only`) fejler på **Hostede agenter er aktive** | Agenten er endnu ikke blevet udrullet til det projekt. | Kør `azd deploy`. Pipelinen bruger kun `--local-only` før udrulning. |
| »Stop, hvis en nyere commit er landet« | Du godkendte eller kørte en ældre kørsel igen. | Godkend den nyeste kørsel. En tilbagerulning er en ny fastlåsning, ikke en genkørsel ([rollback.md](rollback.md)). |
| En smoke-case fejler på `contains_any` | Enten er der en reel regression, eller også er formuleringen ændret. | Læs svaret i jobloggen, kør den samme case fra din bærbare ([trin 2](#step-2-replay-the-smoke-cases)), og ret derefter instruktionerne eller udvid formuleringen. |
| Evalueringen har `errored` rækker | Standardtilknytningen af svar giver fejl for rækker med værktøjskald. | Tilknyt `response` til `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` fejler | Den første kørsel kræver evalueringsnavnet og `--path`. | Angiv navnet, som workflowet gør. |
| Gatetrinnet afsluttes med kode 2 | En kvalitetsoverskridelse (se [Afslutningskoder](#exit-codes)). | Læs joboversigtens tabel, og ret derefter agenten eller tærsklen. |
| `azd ai eval` advarer om, at udvidelsestilstanden ikke kunne læses | `delete` blev kørt uden for et azd-projekt. Advarslen er harmløs. | Ignorér den. Kontrollér, at evalueringen er væk. |
| Evalueringen rammer HTTP 429 | Bedømmerudrulningens kvote er opbrugt. | Vent, og kør igen, hæv kvoten, eller brug en separat udrulning til CI. |
| »Ingen tests/test_*.py«-fejl | Agenten har ingen enhedstests. | Tilføj tests. En pipeline uden tests kontrollerer ingenting. |
| Tiloversblevne agenter med navne `<agent>-pr<number>-<run id>` | Oprydningstrinnet blev ikke kørt. | Slet dem i Foundry-portalen. |

## Ryd op

Hvis du byggede en rigtig pipeline som øvelse, skal du fjerne det, du oprettede:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Den første kommando sletter agenten, som `dev-onboarding` tjenesten i `azure.yaml` beskriver, med alle dens versioner. Kør den i agentmappen: azd slår tjenestenavnet op i `azure.yaml`, så et agentnavn, der afviger fra tjenestenavnet, afvises. Tilføj `--version <number>` for at slette én version. `azd ai eval delete` fjerner evalueringen og dens kørsler, ikke det datasæt, den læste. Datasæt med navne `eval-data-<timestamp>` hvis rækker matcher din `evals/dataset.jsonl` bliver i projektet, så find og slet dem også. Datasætkommandoerne kommer fra den separate Beta `azure.ai.dataset` udvidelse, og [Lektion 9](../lesson-9-agent-optimizer/README.md#clean-up) viser, hvordan du installerer den, kommandoerne, og hvorfor du skal kontrollere et datasæts rækker, før du sletter ud fra dets præfiks. Slet derefter miljøerne under **Indstillinger** > **Miljøer** og `AGENT_EVAL_ENABLED` variablen, og fjern de kopierede workflows. Sletning af appregistreringen fjerner dens fødererede legitimationsoplysninger.

## Hvad der er valideret

Kontrolleret den 10. december 2026 med azd 1.40.2, `azure.ai.agents` 1.3.1 og `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Kør live** mod et midlertidigt Microsoft Foundry-projekt ved manuelt at køre kommandoerne fra workflows med en udvikleridentitet:

- At tage Lektion 4's `azure.yaml` i brug i en midlertidig mappe med `azd ai agent init --template`, og derefter `azd deploy --no-prompt`.
- De fem smoke-cases (5 af 5 bestået), både via runnerscriptet i [Trin 2](#step-2-replay-the-smoke-cases) og som den almindelige forespørgsel i [`rollback.md`](rollback.md), i bash og PowerShell.
- Fastlåsning af endpointet til en version, udrulning af en ny version, promovering af den, kontrol af den betjente version via `agent_reference.version`, tilbagerulning og `azd ai agent delete --version`.
- Den `.agentignore` ændring: Lektion 4's egen `.agentignore`, `azd package` placerer `azure.yaml` i kodepakken. Når `azure.yaml` var udelukket, oprettede ændring af versionsvælgeren og kørsel af `azd deploy --no-prompt` igen ingen ny version.
- Evalueringsgaten: `create`, `run start`, `run show --wait --fail-on`, `run output export`og `delete`, herunder evidensfilteret, en tærskel pr. evaluator og afslutningskoderne.
- Forløbet med en midlertidig agent pr. pull request og oprydning.
- `azd ai agent doctor --local-only` (7 bestået, 0 fejlet, 8 sprunget over).

**Kontrolleret offline:** `tests/test_agent_cicd.py` fortolker begge arbejdsgange og kontrollerer fastlåsningerne, tilladelserne, udløserne, smoke-testene, evalueringsfilerne, evidensfilteret samt kommandoerne og flagene i denne README. `actionlint` 1.7.12 med ShellCheck rapporterede ingen problemer for nogen af skabelonerne.

**Ikke kørt:**

- En workflowkørsel på GitHub-hostet infrastruktur, så miljøgodkendelser, OIDC-login fra en runner, samtidighedsadfærd, mens et job venter på godkendelse, og upload af artefakter er ikke testet.
- `azd pipeline config` og `az ad app federated-credential create`. Beskrivelserne stammer fra hjælpeteksten og azd-kildekoden.
- Den `microsoft/ai-agent-evals` Action.
- Det minimale sæt Azure-roller. Gennemgangen brugte en udvikleridentitet.
- Om sletning af en agent også fjerner dens Entra-agentidentitet.
- Separate staging- og produktionsprojekter. Gennemgangen brugte ét projekt til begge faser.

## Kilder

- [Konfigurer CI/CD for hostede agenter med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (forhåndsversion)
- [Konfigurer CI/CD for en hostet agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Sådan kører du en evaluering i en GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (forhåndsversion)
- [Kør agentevalueringer med azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (forhåndsversion)
- [Oversigt over Microsoft Foundry-evalueringsudvidelsen](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promovér hostede agenter til produktion med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Administrer hostede agenter](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Agentens udviklingslivscyklus i Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Hostede agenter i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Tidsplan for modeludfasning](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Godkend dig til Azure fra GitHub Actions med OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Udforsk Azure Developer CLI-understøttelse af CI/CD-pipelines](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Versionsnoter til azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Om sikkerhedshærdning med OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Administration af miljøer til udrulning](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Reference til sikker brug](https://docs.github.com/en/actions/reference/security/secure-use)
- [Hold dine actions opdaterede med Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Brug betingelser til at styre jobafviklingen](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) og [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Næste trin

- Overvåg agenten efter udgivelsen: [Lektion 12: produktionsovervågning](../lesson-12-production-monitoring/README.md).
- Forbedr agenten ud fra dens spor før næste udgivelse: [Lektion 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Kør planlagte opgaver med din agent: [Lektion 10: rutiner](../lesson-10-routines/README.md).
- Giv agenten hukommelse og færdigheder: [Lektion 14: hukommelse og færdigheder](../lesson-14-memory-and-skills/README.md).
- Gennemgå selve udrulningen: [Lektion 4](../lesson-4-agentdeployment/README.md) og [Lektion 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->