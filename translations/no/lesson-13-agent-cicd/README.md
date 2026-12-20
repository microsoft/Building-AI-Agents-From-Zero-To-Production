# Leksjon 13: Lever agenter med CI/CD

I leksjon 4 og 5 distribuerte du Developer Onboarding-agenten manuelt med `azd deploy`. Det fungerer for en første utgivelse. Det fungerer ikke for den tiende: Ingen husker hvilken versjon som er aktiv, ingen kjører kontrollene på nytt, og en dårlig promptendring når brukerne før noen rekker å lese den.

I denne leksjonen setter du opp en pipeline rundt den samme agenten. Hver pull-forespørsel evalueres. Hver sammenslåing bygges, testes, distribueres til staging, røyketestes og promoteres til produksjon først etter at en person har godkjent den. Du får to GitHub Actions-arbeidsflyter som er klare til å kopieres, en røyketestfil du kan kjøre på nytt på din egen bærbare datamaskin, en liten evaluering og en prosedyre for tilbakerulling.

> **Status:** kontrollert 10. desember 2026. Kommandoen `azd ai eval` kommandoen (utvidelsen `azure.ai.evaluations` 1.0.0-beta.2) og `microsoft/ai-agent-evals` GitHub-handlingen er **i betaversjon**, og deler av veiledningen for Learn CI/CD for vertsbaserte agenter er merket som **(forhåndsvisning)**. Kommandoer og utdata kan endres. Learn-sidene er oppført under [Kilder](#sources).

> **Hva som er validert:** de frakoblede testene i `tests/test_agent_cicd.py` og `actionlint` kontrollerer begge arbeidsflytmalene. Kommandoene som arbeidsflytene kjører, ble prøvd manuelt mot et midlertidig Microsoft Foundry-prosjekt med azd 1.40.2 og `azure.ai.agents` 1.3.1. **Ingen arbeidsflytkjøring på GitHub-hostede kjørere ble utført, og `azd pipeline config` ble ikke kjørt.** Hele listen står under [Hva som er validert](#what-is-validated).

## Læringsmål

Etter denne leksjonen kan du:

- Forklare hvordan levering av en agent skiller seg fra levering av en vanlig app.
- Konfigurere passordfri pålogging fra GitHub til Azure (OIDC), og vite nøyaktig hva `azd pipeline config` oppretter.
- Kreve at pull-forespørsler oppnår en beståttprosent for evalueringen med `azd ai eval`.
- Distribuere til staging, røyketeste og promotere til produksjon etter godkjenning, uten å sende trafikk til en uprøvd versjon.
- Rulle tilbake ved å peke endepunktet mot en versjon du vet fungerer.
- Holde pipelinen rimelig, trygg for pull-forespørsler fra forgreninger og sikret mot angrep på forsyningskjeden.

## Forutsetninger

| Du trenger | Hvorfor |
| --- | --- |
| Den vertsbaserte agenten fra leksjon 4, distribuert minst én gang | Pipelinen distribuerer `lesson-4-agentdeployment/hosted-agent`. |
| [Leksjon 3](../lesson-3-agent-evals/README.md) (evalueringer) | Porten gjenbruker ideen med evaluatorer som får poeng fra en dommer. |
| Et GitHub-repositorium du kan administrere, med miljøer | Miljøene inneholder godkjenningene og variablene for hvert trinn. Med GitHub Free-abonnementet er miljøer bare tilgjengelige for offentlige repositorier. |
| Azure Developer CLI (`azd`) 1.40.2 eller nyere | Malene låser versjonen til 1.40.2. |
| Utvidelsen `azure.ai.agents` utvidelsen (1.3.1) | Installer den med `azd extension install azure.ai.agents --version 1.3.1`. |
| Utvidelsen `azure.ai.evaluations` utvidelsen (**beta**, 1.0.0-beta.2) | Installer den med `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Utvidelsespakken inkluderer den ikke, så installer den eksplisitt. `microsoft.foundry` utvidelsespakken inkluderer den ikke, så installer den eksplisitt. |
| Python 3.13 | Testene for agenten fra leksjon 4 kjøres med 3.13 i CI. |
| GitHub CLI (`gh`) | Angir variabler og verifiserer festede versjoner av handlinger. |
| `jq` og `yq` (valgfritt) | Kjør trinnene i arbeidsflyten på nytt på maskinen din. Malene bruker kopiene som allerede finnes på GitHub-hostede kjørere. |
| Tillatelse til å opprette en Microsoft Entra-appregistrering og tilordne roller på Foundry-prosjektet | OIDC trenger en identitet for pipelinen. Spør en administrator hvis du ikke har dette. |

Malene leser modellens distribusjonsnavn fra `MODEL_DEPLOYMENT` variabelen, og kurset bruker `gpt-5.1` til chat og til evalueringsdommeren. Modeller fases ut etter en publisert tidsplan, så sjekk [tidsplanen for utfasing av modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) før du velger en distribusjon for en pipeline som skal kjøres i flere måneder.

## Slik skiller levering av agenter seg fra levering av apper

En agentpipeline har de samme trinnene som alle andre: bygg, test, distribuer, lanser. Det som endres, er hva hvert trinn kan garantere.

| Hensyn | Vanlig app-pipeline | Agentpipeline |
| --- | --- | --- |
| Hva en bestått test betyr | Samme inndata, samme utdata. Du kontrollerer at de er like. | Den samme prompten gir forskjellig ordlyd hver gang. **Røyketester** bruk løse, versjonsuavhengige delstrengskontroller for å bevise at agenten er aktiv og holder seg innenfor sitt bruksområde. En **evaluering** vurderer kvaliteten: En dommermodell gir svarene poeng basert på et datasett, og porten baseres på beståttprosent, ikke «alt grønt». |
| Hva som endres uten en commit | Nesten ingenting: Avhengighetene er låst. | Modellens distribusjons (versjoner fases ut, og kvoter endres), i tillegg til verktøyendepunkter og innhold i vektorlagre. Den samme commiten kan oppføre seg annerledes neste uke, så kjør også kontroller etter en tidsplan ([Leksjon 12](../lesson-12-production-monitoring/README.md)). |
| Distribusjon kontra lansering | Distribusjonen er lanseringen. | `azd deploy` oppretter en ny, uforanderlig agent **versjon**. Agentens endepunkt betjener den nyeste versjonen med mindre du låser den til en bestemt versjon. Lansering er en rutingendring, så lås produksjonsmiljøet først. |
| Tilbakerulling | Distribuer det gamle bygget på nytt. | Pek endepunktet mot en eldre versjon. Versjoner beholdes til du sletter dem, og versjonsnumre brukes aldri på nytt. |
| Identiteter | Én distribusjonsidentitet. | Pipelineidentiteten utfører distribusjonen. Hver agents egen identitet kaller modeller og verktøy under kjøring. Gi hver identitet bare rollene den trenger. |
| Miljøer | Ofte én app med flere spor. | Learn anbefaler ett Foundry-prosjekt per miljø. |
| Kostnad for en testkjøring | CPU-minutter. | Også modelltokener. En evaluering med fem rader brukte omtrent 10 000 til 12 000 dommertokener og tok omtrent ett minutt i gjenspillingen for denne leksjonen. |

## Dette inneholder leksjonen

| Fil | Innhold |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push til `main`: bygg og test, distribuer til staging, røyketest, og promoter deretter til produksjon etter godkjenning. |
| `workflows/evaluate-agent.yml` | Port for pull-forespørsler: frakoblede kontroller for alle, en live-evaluering for pull-forespørsler fra samme repositorium. |
| `smoke-cases.json` | Fem røyketester som kan kjøres på nytt, i samme format som røyketestarbeidsflyten i kurset bruker. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Evalueringsdefinisjonen og datasettet med fem rader. |
| `evals/evidence.jq` | Bygger evidensartefaktet fra en tillatelsesliste, slik at agentsvar aldri forlater kjøringen. |
| `rollback.md` | Prosedyren for tilbakerulling. |

Arbeidsflytene ligger i denne mappen, ikke i `.github/workflows/`, så de kjøres aldri i kursrepositoriet. Kopier dem til ditt eget repositorium for å bruke dem ([trinn 5](#step-5-copy-and-adapt-the-templates)).

## Kort oversikt over pipelinen

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Port | Hvor | Stopper pipelinen når |
| --- | --- | --- |
| Enhetstester | `build-test`, `offline-checks` | En agenttest feiler, eller agenten ikke har tester. |
| `azd ai agent doctor --local-only` | `build-test` | Prosjektdefinisjonen eller pakkefilene er ugyldige. Ingen Azure-pålogging. |
| Røyketester | `deploy-staging`, `promote-production` | En distribuert versjon svarer ikke eller går utenfor sitt bruksområde. |
| Beståttprosent for evalueringen | `live-eval` | Færre enn 80 prosent av radene består. |
| Miljøgodkjenning | `evaluation`, `production` | En påkrevd godkjenner har ikke godkjent. |
| Kontroll av betjent versjon | `promote-production` | Endepunktet betjener ikke versjonen du nettopp promoterte. |

## Trinn 1: Kjør kontrollene på maskinen din

Kjør det som `build-test` jobben kjører, slik at en rød pipeline aldri kommer som en overraskelse.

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

Kjør deretter den frakoblede prosjektkontrollen. Den krever ingen pålogging: plassholderverdier brukes i stedet for Foundry-prosjektet.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Kommandoen avsluttes med 0 når minst én kontroll bestod og ingen feilet, 1 hvis en kontroll feilet, og 2 hvis alle kontrollene ble hoppet over. `azd env new` gjør det nye miljøet til standardmiljøet, så slett `.azure/offline` mappen og kjør `azd env select <your-environment>` for å gå tilbake til ditt eget.

<a id="step-2-replay-the-smoke-cases"></a>

## Trinn 2: Kjør røyketestene på nytt

`smoke-cases.json` har samme format som filen som brukes i røyketestarbeidsflyten i kurset. Hver test sender en prompt til agentens Responses-endepunkt og kontrollerer svaret:

| Kontroll | Betydning |
| --- | --- |
| `status` | HTTP-statusen må samsvare. |
| `contains_any` | Minst ett av ordene må forekomme. |
| `contains_all` | Alle ordene må forekomme. |
| `contains_none` | Ingen av ordene må forekomme. |

Samsvaret kontrolleres uten hensyn til store og små bokstaver, slik at agenten kan formulere svaret på en annen måte. `save_response_id_as` og `use_previous_response_id` kjeder sammen to turer, slik `threading-turn-2` kontrollerer at agenten husker det du sa.

Hold røyketestene få og rimelige. De beviser at agenten er aktiv og holder seg innenfor sitt bruksområde. Evalueringen vurderer kvaliteten.

Pipelinen kjører disse testene med `JFolberth/ai-smoketest` handlingen. Du kan kjøre det samme kjøreprogramskriptet, låst til samme commit, fra den bærbare datamaskinen din. Distribuer først agenten, og les versjonen den opprettet:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Utdataene fra `show` inneholder ID-er, så les bare feltene du trenger: `name`, `version` og `status`.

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

Erstatt `--agent-version 1` med den rapporterte `show` versjonen. Utelat flagget for å teste versjonen endepunktet betjener. Sett `FOUNDRY_PROJECT_ENDPOINT` til `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Slett `smoke-tests.py` når du er ferdig. Dette er en nedlastet kopi, ikke en del av leksjonen.

## Trinn 3: La GitHub logge på Azure uten en hemmelighet

OpenID Connect (OIDC) lar en arbeidsflyt bytte et kortlivet GitHub-token mot et Azure-token. Du lagrer ikke noe passord. Azure stoler på en **føderert legitimasjon** som sier: Tokener fra dette repositoriet med dette emnet kan opptre som denne appen. `azure/login` handlingen utfører tokenbyttet. `azd config set auth.useAzCliAuth true` Deretter får den azd til å gjenbruke denne Azure CLI-økten.

Du kan opprette identiteten på to måter:

| | `azd pipeline config` | Manuelt (portal eller `az`) |
| --- | --- | --- |
| Arbeidsinnsats | Én interaktiv kommando. | Flere trinn. |
| Roller | Tilordner Contributor og User Access Administrator som standard. `--principal-role` endrer rollene. | Du tilordner rollene som Learn oppgir: **Foundry User** og **Contributor** på Foundry-prosjektet. |
| Fødererte legitimasjoner | Bare emner for grener og pull-forespørsler. | Én for hvert emne du bruker, også miljøer. |
| Variabler | Skriver repositorievariabler. | Du skriver dem inn. |
| Passer for | Læring i et sandkasseabonnement. | Delte abonnementer og produksjonsabonnementer. |

### Hva `azd pipeline config` gjør

`azd pipeline config` er interaktiv. Den kan ikke kjøres med `--no-prompt`, selv når azd aktiverer automatisk modus i CI. Siden den endrer leieren din, **kjørte** ikke denne leksjonen den. Beskrivelsen nedenfor er hentet fra kommandoens hjelpetekst og azd 1.40.2-kildekoden.

```bash
azd pipeline config
```

Kommandoen:

1. Oppretter eller gjenbruker (`--principal-id`, `--principal-name`), en Microsoft Entra-appregistrering og tjenestekontohaver.
2. Tilordner roller til den. Standardinnstillingen er Contributor og User Access Administrator på abonnementet ditt, som er langt mer enn en distribusjonspipeline trenger.
3. Legger til fødererte legitimasjoner med utstederen `https://token.actions.githubusercontent.com` og målgruppen `api://AzureADTokenExchange`. Emnene er `repo:<owner>/<repo>:pull_request`, den gjeldende grenen din og `main`.
4. Angir repositoriets **variabler**, , ikke hemmeligheter: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` og `AZURE_CLIENT_ID`. Disse ID-ene er ikke legitimasjon. Hemmeligheter hentes bare fra `pipeline.secrets` i `azure.yaml`.
5. Legger til en startarbeidsflyt `.github/workflows/azure-dev.yml` hvis repositoriet ikke har noen. Den er ikke versjonslåst og har en toppnivå `id-token: write`, så bruk malene i denne leksjonen i stedet.

Den gjør **ikke** oppretter federerte legitimasjoner for GitHub-miljøer. Hvis du brukte en eldre azd-versjon og Bicep- eller Terraform-parameterne dine inneholder anførselstegn, omvendte skråstreker eller linjeskift, kjør den på nytt etter oppgradering til azd 1.40.2, fordi denne versjonen endret hvordan disse verdiene lagres (se versjonsmerknadene i [Kilder](#sources)).

Ikke bruk `--auth-type client-credentials` for denne pipelinen. Den oppretter en langlivet hemmelighet, som er akkurat det OIDC unngår.

<a id="add-the-environment-credentials"></a>

### Legg til miljølegitimasjonene

En jobb som angir `environment:` får OIDC-emnet `repo:<owner>/<repo>:environment:<name>`. Hvert av de tre miljøene i malene trenger sin egen federerte legitimasjon:

| Jobb | Miljø | Emne |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Lagre dette som `credential-production.json`, og gjenta deretter for de to andre med deres egne navn og emner. Dette trinnet ble ikke kjørt for leksjonen:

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

Gi deretter identiteten rollene som Learn oppgir for kodeutrulling, **Foundry User** og **Contributor**, på målprosjektet i Foundry. Begrens rolletildelingen til prosjektet, ikke abonnementet. Containerutrullinger trenger flere roller for Azure Container Registry. Bruk et eget Foundry-prosjekt, og helst også en egen identitet, for produksjon.

## Trinn 4: Opprett miljøene og variablene

Opprett miljøene i **Innstillinger** > **Miljøer**:

| Miljø | Brukes av | Beskyttelse |
| --- | --- | --- |
| `evaluation` | Pull-forespørselens live-evaluering | Påkrevde godkjennere. En pull-forespørsel fra samme repositorium kan endre arbeidsflytfilen, så denne godkjenningen er kontrollen som hindrer at kode som ikke er gjennomgått, får tilgang til Azure. |
| `staging` | Utrulling til staging | Utrullingsgrener: `main` bare. |
| `production` | Fremme til produksjon | Påkrevde godkjennere (opptil seks), **Hindre egenvurdering**, utrullingsgrener: `main` bare. |

En jobbs `environment:` avgjør hvilke variabler og hemmeligheter fra miljøet den leser, og miljøhemmeligheter blir bare tilgjengelige for en jobb etter at godkjenningene er bestått. Derfor leser malene Foundry-verdiene fra hvert miljø. Det eneste unntaket er `AGENT_EVAL_ENABLED`: `live-eval` jobben `if:` evalueres før miljøet er kjent, så denne bryteren må være en **repositorium** variabel.

Legg til disse variablene i **hvert** miljø med miljøets egne verdier. Bruk `gh variable set` eller innstillingssiden:

| Navn | Verdi |
| --- | --- |
| `AZURE_CLIENT_ID` | Applikasjons-ID-en for app-registreringen (klient-) ID. |
| `AZURE_TENANT_ID` | Leier-ID-en for Entra. |
| `AZURE_SUBSCRIPTION_ID` | Abonnementet som inneholder Foundry-prosjektet. |
| `AZURE_LOCATION` | Prosjektets region, for eksempel `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Prosjektets Azure-ressurs-ID, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Modellutrullingens navn i prosjektet, for eksempel `gpt-5.1`. |
| `VECTOR_STORE_ID` | Vektorbutikken som agenten i leksjon 4 søker i. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Slå deretter på live-evalueringen. Den er av til du angir denne repositorievariabelen:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Hemmeligheter eller variabler?

| Verdi | Lagre som | Hvorfor |
| --- | --- | --- |
| Klient-, leier- og abonnements-ID-er | Variabel (eller en miljøhemmelighet hvis organisasjonen foretrekker det) | De identifiserer identiteten. De er ikke legitimasjon: Emnet til den federerte legitimasjonen avgjør hvem som kan logge på. Malene leser `secrets.X || vars.X`, så begge deler fungerer. |
| Foundry-endepunkt, prosjekt-ID, modellnavn | Variabel | Konfigurasjon. |
| Passord, nøkler, klienthemmeligheter | Ingen steder. | OIDC fjerner behovet for dem. Hvis du legger til en, lagre den som en miljøhemmelighet og skriv den aldri ut. |

<a id="step-5-copy-and-adapt-the-templates"></a>

## Trinn 5: Kopier og tilpass malene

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

Endre dette før du sender endringene:

| Plassering | Hva |
| --- | --- |
| `env:` øverst i hver fil | `AGENT_DIR`, `SERVICE` (tjenestenavnet i `azure.yaml`), `SMOKE_CASES`, og de fastlåste versjonene. |
| `paths:` filtre | Filtre kan ikke lese `env`, så endre også de bokstavelige banene. |
| `PASS_RATE`, `MAX_ROWS` | terskelverdien for sperren og grensen for datasettstørrelsen i `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` og ditt eget datasett. |

Hver handling i malene er fastlåst til en fullstendig commit-SHA, med versjonen i en avsluttende kommentar. Kontroller hver fastlåsing selv. Kommandoen skriver ut commiten som taggen peker på:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

For `actions/checkout` ved `v7.0.1` skriver den ut `3d3c42e5aac5ba805825da76410c181273ba90b1`, verdien i malene.

## Slik fungerer utrullingsarbeidsflyten

`deploy-hosted-agent.yml` kjøres ved en push til `main` som endrer agenten, røyketestene eller arbeidsflyten, og når den startes manuelt. Verdiene på toppnivå for `permissions` er tomme. Hver jobb ber bare om det den trenger, og bare de to utrullingsjobbene får `id-token: write`.

### Bygg og test

`build-test` har ikke tilgang til Azure. Den installerer agentens avhengigheter, kjører enhetstestene (og feiler hvis det ikke finnes noen, fordi en pipeline uten tester ikke sperrer noe), validerer `smoke-cases.json` med `jq`, og kjører deretter `azd ai agent doctor --local-only` med plassholderverdier.

### Utrulling til staging

`deploy-staging` kjøres i `staging` miljøet, én om gangen (`cancel-in-progress: false`, slik at en nyere kjøring venter i stedet for å avbryte en utrulling halvveis). Den logger på med OIDC og gjør deretter følgende:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` kjøres på en ny runner, så arbeidsflyten angir alle verdiene agentens `azure.yaml` trenger: leieren, prosjektets endepunkt og ID, modellutrullingen og vektorbutikken. Arbeidsflyten skriver `show` utdata til en fil under `$RUNNER_TEMP` og skriver bare ut versjonen og statusen. Statusen må være `active`. Deretter kjøres røyketestene mot akkurat denne versjonen.

Før utrullingen kontrollerer arbeidsflyten at `azure.yaml` er oppført i agentens `.agentignore`. azd pakker `azure.yaml` koden med mindre du utelater den, og produksjonsjobben redigerer `azure.yaml` i runnerens arbeidsområde. Uten utelatelsen ville en rutingsendring endret pakken og opprettet en ny versjon.

### Fremme til produksjon

`promote-production` venter på en godkjenner. En godkjenner kan godkjenne flere timer etter pushen, så jobben starter med en kontroll: Hvis `main` har en nyere commit enn den som ble bygget i denne kjøringen, stopper den. Godkjenn den nyere kjøringen i stedet. Deretter:

1. **Finn versjonen som produksjon betjener nå.** En ny runner har ingen azd-tilstand for agenten, så jobben spør Foundry REST API om hvilken versjon endepunktet betjener. En 404 betyr at dette er den første utgivelsen.
2. **Lås produksjon til den versjonen.** Endepunktet følger den nyeste versjonen med mindre en versjonsvelger sier noe annet, og `azd deploy` bruker velgeren i `azure.yaml`. Derfor skriver jobben en regel på 100 prosent for gjeldende versjon til `azure.yaml`, kjører deretter `azd ai agent endpoint update "$SERVICE" --force --no-prompt` og kontrollerer resultatet med `azd ai agent endpoint show "$SERVICE" -o json`. Ingen ny versjon opprettes.
3. **Rull ut kandidaten.** `azd deploy --no-prompt` oppretter den nye versjonen. Produksjon betjener fortsatt den fastlåste versjonen.
4. **Røyketest kandidaten** i en versjonsfastlåst økt. En fastlåst økt forblir på kandidaten mens beregningen kjører. Etter tidsavbruddet for inaktivitet (15 minutter som standard) fortsetter den på endepunktets versjon.
5. **Fremme.** Skriv en regel på 100 prosent for kandidaten og kjør `endpoint update` på nytt.
6. **Bekreft.** En ny forespørsel uten en økt må komme fra den fremmede versjonen. Svaret rapporterer den i `agent_reference.version`.
7. **Kjør røyketest på nytt slik klientene ser det**, uten en versjon.
8. **Rull tilbake ved feil.** Hvis et trinn etter fremmingen mislykkes, låser jobben den forrige versjonen på nytt. Den sletter aldri kandidaten. Se [rollback.md](rollback.md).

Tre detaljer er viktige, og avspillingen for denne leksjonen observerte dem alle:

- Velgeren er en bokstavelig verdi. azd utvider ikke `${VAR}` inne i `agentEndpoint`, så jobben redigerer filen i runnerens arbeidsområde. Endringen committes aldri.
- Velgeren godtar én regel på 100 prosent. En fordeling på to regler ble avvist med HTTP 400, så malene ruter all trafikk til én versjon.
- Den første utgivelsen kan ikke sperres. Det finnes ingen versjon å låse, og standardvelgeren betjener den nyeste versjonen. Godkjenningen og røyktesten i staging beskytter den likevel.

## Trinn 6: Sperr pull-forespørsler basert på en evaluering

`evaluate-agent.yml` har to jobber.

**`offline-checks`** kjøres for hver pull-forespørsel, også fra forgreninger. Den kjører agentens tester, validerer røyketesttilfellene, kontrollerer at evalueringsdefinisjonen har ett agentmål og minst én evaluator, og feiler hvis datasettet er tomt, har en rad uten `query`, eller har mer enn `MAX_ROWS` rader. Den bruker ingen tokens.

**`live-eval`** kjøres bare når alle disse vilkårene er oppfylt: Repositorievariabelen `AGENT_EVAL_ENABLED` er `true`, pull-forespørselen kommer fra samme repositorium, den er ikke et utkast, og forfatteren er ikke Dependabot. Pull-forespørsler fra forgreninger og Dependabot får ingen hemmeligheter eller OIDC-token, så de når aldri denne jobben. Jobben:

1. Ruller ut pull-forespørselens kode som en **midlertidig agent** med navnet `<agent>-pr<number>-<run id>`, ved å gi tjenesten et nytt navn i runnerens kopi av `azure.yaml`. Hver pull-forespørsel tester sin egen kode og berører aldri den faktiske agenten.
2. Røyktester den midlertidige agenten. Fem rimelige forespørsler bekrefter at utrullingen fungerer før evalueringen bruker dommertokens.
3. Registrerer evalueringen med et navn som er unikt for kjøringen, starter den og venter:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Bygger en **dokumentasjons-** artefakt med `evals/evidence.jq`, skriver en oppsummeringstabell til jobben og feiler kontrollen hvis sperren ikke bestås.
5. Sletter alltid evalueringen og den midlertidige agenten, også ved feil eller avbrytelse:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Slik fungerer beståttandelen

`--fail-on "pass-rate=0.8"` deler antallet rader som bestod, på det totale antallet rader. Mislykkede, feilende og overhoppede rader teller alle negativt for kjøringen, så én ødelagt rad koster like mye som ett feil svar.

Definisjonen i `evals/azure.eval.yaml` bruker den innebygde `builtin.relevance` evaluatoren, som gir hvert svar en poengsum fra 1 til 5. En rad består når poengsummen når evaluatorens terskel, som er 3 med mindre du angir `initializationParameters.threshold`. Avspillingen bekreftet at en terskel per evaluator blir fulgt. Dommermodellen kommer fra `MODEL_DEPLOYMENT`, så kjøringen trenger ingen annen utrulling.

To detaljer kostet tid i avspillingen:

- **Tilordne svaret til `{{sample.output_text}}`.** Standardtilordningen sender `sample.output_items`, noe som gir feil for rader der agenten kalte det vertsbaserte MCP-verktøyet. Rader med feil teller negativt for beståttandelen.
- **Bruk evalueringsnavnet, ikke ID-en, for den første kjøringen.** `azd ai eval run start` trenger `--eval <name>` og `--path`. En ny runners `create` oppretter alltid en ny evalueringsgruppe, og derfor får hver kjøring sitt eget navn og sletter gruppen.

<a id="exit-codes"></a>

### Avslutningskoder

Learn sier at kommandoen avsluttes med 1 ved både kvalitetsbrudd og driftsfeil. I avspillingen avsluttet azd 1.40.2 med `azure.ai.evaluations` 1.0.0-beta.2 med koden **2** ved kvalitetsbrudd og **1** ved driftsfeil. Arbeidsflyten behandler enhver avslutningskode som ikke er null som en feil, så den er ikke avhengig av forskjellen. Egne skript bør gjøre det samme.

### Hva dokumentasjonen inneholder

Råeksporten inneholder agentens fullstendige svar, en rapportkobling og et brukernavn, så arbeidsflyten laster den aldri opp. `evals/evidence.jq` kopierer bare en tillatelsesliste: portinnstillingene, kjørestatus og antall, tokenbruk og for hver rad spørringen, agentversjonen, evaluatoren, poengsummen, terskelen, etiketten og en begrunnelse fra en dommer som er kuttet ned til 300 tegn. Begrunnelsen kan sitere noen få ord fra svaret, så behandle artefakten som sensitiv. Den oppbevares i 14 dager. Råfilene slettes i oppryddingstrinnet.

### Kjør porten selv

Før du stoler på CI, kjør porten mot agenten du har distribuert. `evals/azure.eval.yaml` mål `dev-onboarding`.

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

Ta `<run-id>` fra `run start` utdata. Send portens avslutningskode videre til `--arg gate_exit`. `export.json` inneholder fullstendige svar og en rapportkobling, så den er utelatt fra Git. Slett den når du er ferdig. I PowerShell erstatter du `"$FOUNDRY_PROJECT_ENDPOINT"` med `$env:FOUNDRY_PROJECT_ENDPOINT` og bruker `cd lesson-13-agent-cicd\evals`.

### Alternativer (Beta)

Learn beskriver også `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), som tar agent-ID-er som `name:version`. Den er **Beta**, det er en tagg som kan endres, og denne leksjonen kjørte den ikke. Hvis du tar den i bruk, lås den til en gjennomgått commit, slik du gjør med alle andre actions her.

### Et merknad om Evals API

OpenAI Python SDK skriver ut et varsel om at Evals API på OpenAI-plattformen er foreldet, med en nedstengningsdato 30. november 2026. Evalueringskjøringene i denne leksjonen var likevel vellykkede 10. desember 2026, og Learn-sidene for `azd ai eval` og GitHub Action, kontrollert den dagen, nevner ikke at API-et er foreldet. Denne leksjonen bruker `azd ai eval`, banen Learn dokumenterer for pipelines. Les Learn-sidene på nytt i [Kilder](#sources) før du bygger videre på det, og følg med på endringer.

## Beskyttelse av grener

Beskytt `main` under **Settings** > **Branches** (eller et regelsett):

- Krev en pull request før sammenslåing, og krev godkjenning fra Code Owners. Legg til en `CODEOWNERS` oppføring for `.github/workflows/` slik at endringer i arbeidsflyten må gjennomgås av dem som eier pipelinen.
- Krev statuskontrollene **Frakoblede kontroller** og **Evaluer pull request-ens agent**.
- Krev at grener er oppdatert før sammenslåing.
- Blokker tvungen push og sletting.

En jobb som er obligatorisk, men **hoppet over** rapporterer `Success` og blokkerer ikke sammenslåingen. Slik slipper pull requests fra forgreninger, utkast til pull requests og en udefinert `AGENT_EVAL_ENABLED` gjennom den aktive porten. For bidrag fra forgreninger må du gjennomgå endringen og deretter pushe grenen til repositoriet ditt, slik at pull request-en kommer fra samme repository og kjører porten. Behandle en manglende `AGENT_EVAL_ENABLED` som en avslått port, ikke som en godkjent.

## Kostnadskontroll

| Tiltak | Slik bruker malene det |
| --- | --- |
| Banefiltre | Begge arbeidsflytene kjører bare når agenten, evalueringen, røyketestene eller arbeidsflytfilen endres. |
| Samtidighet | Evalueringen avbryter en eldre kjøring for samme pull request. Distribueringsjobbene settes i kø i stedet, slik at en distribusjon aldri avbrytes halvveis. |
| Regler for å hoppe over | Utkast til pull requests, pull requests fra forgreninger og Dependabot-pull requests starter aldri den aktive jobben. |
| En bryter | Den aktive jobben forblir av til `AGENT_EVAL_ENABLED` er `true`. |
| En radgrense | `MAX_ROWS` (25) får den frakoblede jobben til å mislykkes før noen tokens brukes. |
| Små datasett | En evaluering med fem rader brukte omtrent 10 til 12 tusen dommertokens og tok 50 til 75 sekunder. |

Dommervurderinger teller med i distribusjonens grense for tokens per minutt, så to pull requests som evalueres samtidig, kan få HTTP 429 på en liten distribusjon. Bruk en egen distribusjon for CI hvis det skjer. Hvis en runner dør før oppryddingstrinnet, blir den midlertidige agenten og evalueringen liggende igjen. Rydd opp i restene av og til: agenter heter `<agent>-pr<number>-<run id>`, evalueringer `pr<number>-<run id>-<attempt>`. Sletting av en evaluering sletter ikke datasettet den leste fra: etter at kommandoene i denne leksjonen ble kjørt på nytt, var datasett med navn `eval-data-<timestamp>` som samsvarte med `evals/dataset.jsonl` fortsatt i prosjektet, så rydd opp i dem også (se [Opprydding](#clean-up)). Ikke kjør porter for pull requests på nytt etter en tidsplan. Kontinuerlig evaluering av produksjon er [Leksjon 12](../lesson-12-production-monitoring/README.md).

## Tilbakerulling

`rollback.md` er driftsveiledningen. Kort fortalt er en tilbakerulling en rutingsendring, ikke en ny distribusjon. Pek endepunktet til den sist fungerende versjonen med `azd ai agent endpoint update`, og kontroller deretter hvilken versjon som svarer. Ikke slett den dårlige versjonen i hast. Learn sier uttrykkelig at sletting ikke er en tilbakerulling.

## Sikre pipelinen

| Praksis | Hvorfor |
| --- | --- |
| Lås hver action til en fullstendig commit-SHA, med versjonen i en avsluttende kommentar | Tagger kan endres. En kompromittert tagg kjører i pipelinen med tillatelsene dine. |
| La Dependabot oppdatere låsingene | Se kodeutdraget nedenfor. Det oppdaterer SHA-en og kommentaren samtidig. |
| Slå på repositoriets regel som krever fullstendige commit-SHA-er for actions | Plattformen avviser da en action som ikke er låst, i stedet for å stole på gjennomgangen. |
| `permissions: {}` øverst, og deretter per jobb | En jobb får ikke tilgang til noe den ikke har bedt om. `id-token: write` vises bare på jobber som logger på Azure. |
| `persist-credentials: false` ved utsjekking | Jobbens token blir ikke liggende i det utsjekkede repositoriet. |
| Bruk aldri `pull_request_target` med kode fra pull request-en | Den kjøres med hemmeligheter. Disse malene bruker `pull_request`. |
| Legg aldri `${{ github.event.* }}` tekst i `run:` | Ubetrodde titler og grennavn blir til shell-kode. Send dem gjennom `env:`. |
| Skriv aldri ut `azd env get-values` eller rå `azd ai agent show` utdata | De inneholder ID-er og endepunkter. Skriv ut de to feltene du trenger. |
| Hold ID-er utenfor trinnets `env:` blokker som du ikke kan skjule | GitHub skriver ut verdiene for et trinns `env:` øverst i loggen, så malene sender kjøre-ID-er gjennom filer i `$RUNNER_TEMP`. |
| Gjennomgå endringer i `.github/workflows/` via Code Owners | En pull request fra samme repository kan endre arbeidsflyten som får Azure-tilgang. Godkjenningen i `evaluation` miljøet er den andre kontrollen. |

Dependabot leser bare arbeidsflyter under `.github/workflows/`, så kopier malene først. Lagre dette som `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Feilsøking

| Symptom | Årsak | Løsning |
| --- | --- | --- |
| `azure/login` mislykkes med `AADSTS70021`, ingen samsvarende post for federert identitet | Jobbens OIDC-subjekt har ingen federert legitimasjon. Jobber med `environment:` bruker et miljøsubjekt, og `azd pipeline config` oppretter ikke slike. | Legg til en legitimasjon for `repo:<owner>/<repo>:environment:<name>` ([trinn 3](#add-the-environment-credentials)). |
| `azure/login` kan ikke hente et ID-token | Jobben mangler `id-token: write`. | Legg bare til tillatelsen for den aktuelle jobben. |
| `azd deploy` eller `azd ai agent delete` mislykkes med en autorisasjonsfeil (vanligvis HTTP 403) | Identiteten mangler Foundry User- eller Contributor-rollen for prosjektet. | Tildel begge rollene på prosjektnivå. |
| `azd ai agent show` mislykkes i et nytt azd-miljø | `show` leser verdier som `azd deploy` skriver til azd-miljøet, og en ny runner har ingen verdier ennå. | Kjør `show` etter `azd deploy` i samme jobb. `azd ai agent endpoint show` fungerer i et nytt miljø. |
| `azd ai agent doctor` (uten `--local-only`) mislykkes på **Vertsbaserte agenter er aktive** | Agenten er ennå ikke distribuert til dette prosjektet. | Kjør `azd deploy`. Pipelinen bruker bare `--local-only` før distribusjon. |
| «Stopp hvis en nyere commit er kommet inn» | Du godkjente eller kjørte en eldre kjøring på nytt. | Godkjenn den nyeste kjøringen. En tilbakerulling er en ny låsing, ikke en ny kjøring ([rollback.md](rollback.md)). |
| En røyketest mislykkes på `contains_any` | Enten er det en reell regresjon, eller så har formuleringen endret seg. | Les svaret i jobbens logg, kjør samme testtilfelle fra den bærbare datamaskinen din ([trinn 2](#step-2-replay-the-smoke-cases)), og rett deretter instruksjonene eller utvid ordlisten. |
| Evalueringen har `errored` rader | Standardtilordningen av svar gir feil for rader med verktøykall. | Tilordne `response` til `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` mislykkes | Den første kjøringen trenger evalueringsnavnet og `--path`. | Oppgi navnet, slik arbeidsflyten gjør. |
| Porttrinnet avsluttes med kode 2 | Et kvalitetsbrudd (se [Avslutningskoder](#exit-codes)). | Les sammendragstabellen for jobben, og rett deretter agenten eller terskelen. |
| `azd ai eval` advarer om at tilstandsdata for utvidelsen ikke kunne leses | `delete` ble kjørt utenfor et azd-prosjekt. Advarselen er ufarlig. | Ignorer den. Kontroller at evalueringen er slettet. |
| Evalueringen får HTTP 429 | Kvoten for dommerdistribusjonen er brukt opp. | Vent og kjør på nytt, øk kvoten eller bruk en egen distribusjon for CI. |
| «No tests/test_*.py»-feil | Agenten har ingen enhetstester. | Legg til tester. En pipeline uten tester kontrollerer ingenting. |
| Gjenværende agenter med navn `<agent>-pr<number>-<run id>` | Oppryddingstrinnet ble ikke kjørt. | Slett dem i Foundry-portalen. |

<a id="clean-up"></a>

## Opprydding

Hvis du bygde en faktisk pipeline for å øve, må du fjerne det du opprettet:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Den første kommandoen sletter agenten som `dev-onboarding` -tjenesten i `azure.yaml` beskriver, med alle versjonene. Kjør den i agentmappen: azd slår opp tjenestenavnet i `azure.yaml`, så avvises et agentnavn som er forskjellig fra tjenestenavnet. Legg til `--version <number>` for å slette én versjon. `azd ai eval delete` fjerner evalueringen og kjøringene dens, men ikke datasettet den leste fra. Datasett med navn `eval-data-<timestamp>` der radene samsvarer med `evals/dataset.jsonl` blir værende i prosjektet, så list dem opp og slett dem også. Datasettkommandoene kommer fra den separate Beta `azure.ai.dataset` utvidelsen, og [Leksjon 9](../lesson-9-agent-optimizer/README.md#clean-up) viser hvordan du installerer den, kommandoene og hvorfor du bør kontrollere radene i et datasett før du sletter etter prefikset. Slett deretter miljøene i **Settings** > **Environments** og `AGENT_EVAL_ENABLED` -variabelen, og fjern de kopierte arbeidsflytene. Hvis du sletter app-registreringen, fjernes de federerte legitimasjonene.

<a id="what-is-validated"></a>

## Hva som er validert

Kontrollert 10. desember 2026 med azd 1.40.2, `azure.ai.agents` 1.3.1 og `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Kjør aktivt** mot et midlertidig Microsoft Foundry-prosjekt, ved å kjøre kommandoene arbeidsflytene kjører, manuelt med en utvikleridentitet:

- Ta i bruk Leksjon 4s `azure.yaml` i en midlertidig mappe med `azd ai agent init --template`, og deretter `azd deploy --no-prompt`.
- De fem røyktestene (5 av 5 bestått), både gjennom runner-skriptet i [Trinn 2](#step-2-replay-the-smoke-cases) og som en vanlig forespørsel i [`rollback.md`](rollback.md), i bash og PowerShell.
- Låse endepunktet til en versjon, distribuere en ny versjon, fremme den, kontrollere den aktive versjonen via `agent_reference.version`, rulle tilbake og `azd ai agent delete --version`.
- Endringen `.agentignore` : med Leksjon 4s egen `.agentignore`, `azd package` plasserer `azure.yaml` i kodepakken. Når `azure.yaml` var utelatt, opprettet ikke det å endre versjonsvelgeren og kjøre `azd deploy --no-prompt` på nytt noen ny versjon.
- Evalueringsporten: `create`, `run start`, `run show --wait --fail-on`, `run output export`, og `delete`, inkludert evidensfilteret, en terskel per evaluator og avslutningskodene.
- Flyten med en midlertidig agent per pull request, med opprydding.
- `azd ai agent doctor --local-only` (7 bestått, 0 mislyktes, 8 hoppet over).

**Kontrollert uten nett:** `tests/test_agent_cicd.py` parser begge arbeidsflytene og kontrollerer pinnene, tillatelsene, utløserne, røyketestene, evalueringsfilene, evidensfilteret og kommandoene og flaggene i denne README-filen. `actionlint` 1.7.12 med ShellCheck rapporterte ingen problemer for noen av malene.

**Ikke kjørt:**

- En arbeidsflytkjøring på GitHub-hostede ressurser, så miljøgodkjenninger, OIDC-pålogging fra en runner, samtidighetsatferd mens en jobb venter på godkjenning, og opplasting av artefakter er ikke testet.
- `azd pipeline config` og `az ad app federated-credential create`. Beskrivelsene deres er hentet fra hjelpeteksten og azd-kildekoden.
- Den `microsoft/ai-agent-evals` handlingen.
- Det minste nødvendige settet med Azure-roller. Gjennomspillingen brukte en utvikleridentitet.
- Om sletting av en agent også fjerner agentidentiteten i Entra.
- Separate staging- og produksjonsprosjekter. Gjennomspillingen brukte ett prosjekt for begge stadiene.

<a id="sources"></a>

## Kilder

- [Konfigurer CI/CD for vertsbaserte agenter med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (forhåndsversjon)
- [Konfigurer CI/CD for en vertsbasert agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Slik kjører du en evaluering i GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (forhåndsversjon)
- [Kjør agentevalueringer med azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (forhåndsversjon)
- [Oversikt over evalueringstillegget for Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Overfør vertsbaserte agenter til produksjon med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Administrer vertsbaserte agenter](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Livssyklusen for agentutvikling i Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Vertsbaserte agenter i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Plan for utfasing av modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autentiser til Azure fra GitHub Actions med OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Utforsk støtten for CI i Azure Developer CLI/CD-pipelines](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Versjonsmerknader for azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Om sikkerhetsherding med OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Administrer miljøer for distribusjon](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referanse for sikker bruk](https://docs.github.com/en/actions/reference/security/secure-use)
- [Hold handlingene dine oppdatert med Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Bruk betingelser til å styre kjøring av jobber](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) og [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Neste trinn

- Følg med på agenten etter lansering: [Leksjon 12: produksjonsovervåking](../lesson-12-production-monitoring/README.md).
- Forbedre agenten basert på sporene før neste lansering: [Leksjon 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Kjør planlagt arbeid mot agenten: [Leksjon 10: rutiner](../lesson-10-routines/README.md).
- Gi agenten minne og ferdigheter: [Leksjon 14: minne og ferdigheter](../lesson-14-memory-and-skills/README.md).
- Gå gjennom selve distribusjonen på nytt: [Leksjon 4](../lesson-4-agentdeployment/README.md) og [Leksjon 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->