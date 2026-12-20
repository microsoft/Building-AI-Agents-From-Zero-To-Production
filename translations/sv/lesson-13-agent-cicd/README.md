# Lektion 13: Leverera agenter med CI/CD

I lektion 4 och 5 distribuerade du Developer Onboarding-agenten manuellt med `azd deploy`. Det fungerar för en första version. Det fungerar inte för den tionde: ingen minns vilken version som är aktiv, ingen kör kontrollerna igen och en dålig promptändring når användarna innan någon hinner läsa den.

I den här lektionen lägger du en pipeline runt samma agent. Varje pull-begäran utvärderas. Varje sammanfogning byggs, testas, distribueras till staging, röktestas och befordras till produktion först efter att en person har godkänt den. Du får två GitHub Actions-arbetsflöden som är klara att kopiera, en röktestfil som du kan köra om på din bärbara dator, en mindre utvärdering och en handbok för återställning.

> **Status:** kontrollerad 10 december 2026. Kommandot `azd ai eval` tillägg (version `azure.ai.evaluations` 1.0.0-beta.2) och `microsoft/ai-agent-evals` GitHub Action är **Beta**, och delar av vägledningen för Learn CI/CD för hanterade agenter är markerade som **(förhandsversion)**. Kommandon och utdata kan ändras. Learn-sidorna listas i [Källor](#sources).

> **Vad som har validerats:** offline-testerna i `tests/test_agent_cicd.py` och `actionlint` kontrollerar båda arbetsflödesmallarna. Kommandona som arbetsflödena kördes om manuellt mot ett tillfälligt Microsoft Foundry-projekt med azd 1.40.2 och `azure.ai.agents` 1.3.1. **Inget arbetsflöde kördes på GitHub-hostade körningar, och `azd pipeline config` kördes inte.** Den fullständiga listan finns i [Vad som har validerats](#what-is-validated).

## Lärandemål

Efter den här lektionen kan du:

- Förklara hur leverans av en agent skiljer sig från leverans av en vanlig app.
- Konfigurera lösenordsfri inloggning från GitHub till Azure (OIDC), och veta exakt vad `azd pipeline config` skapar.
- Stoppa pull-begäranden om utvärderingens godkända andel inte är tillräckligt hög med `azd ai eval`.
- Distribuera till staging, röktesta och befordra till produktion efter ett godkännande, utan att skicka trafik till en otestad version.
- Återställa genom att rikta slutpunkten mot en version som du vet fungerar.
- Hålla pipelinen billig, säker för pull-begäranden från förgreningar och skyddad mot attacker i leveranskedjan.

## Förkunskaper

| Du behöver | Varför |
| --- | --- |
| Den värdbaserade agenten från lektion 4, distribuerad minst en gång | Pipelinen distribuerar `lesson-4-agentdeployment/hosted-agent`. |
| [Lektion 3](../lesson-3-agent-evals/README.md) (utvärderingar) | Grinden återanvänder idén med utvärderare som poängsätts av en bedömare. |
| Ett GitHub-arkiv som du kan administrera, med miljöer | Miljöerna innehåller godkännanden och variabler per steg. Med GitHub Free är miljöer endast tillgängliga för offentliga arkiv. |
| Azure Developer CLI (`azd`) 1.40.2 eller senare | Mallar låser versionen till 1.40.2. |
| Tillägget `azure.ai.agents` tillägg (1.3.1) | Installera det med `azd extension install azure.ai.agents --version 1.3.1`. |
| Tillägget `azure.ai.evaluations` tillägg (**Beta**, 1.0.0-beta.2) | Installera det med `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Paketet för tillägget innehåller det inte, så installera det uttryckligen. `microsoft.foundry` Paketet för tillägget innehåller det inte, så installera det uttryckligen. |
| Python 3.13 | Tester för agenten från lektion 4 körs på 3.13 i CI. |
| GitHub CLI (`gh`) | Ställer in variabler och verifierar versionslåsningar för åtgärder. |
| `jq` och `yq` (valfritt) | Kör om arbetsflödesstegen på din dator. Mallarna använder kopiorna som redan finns på GitHub-hostade körningar. |
| Behörighet att skapa en Microsoft Entra-appregistrering och tilldela roller i Foundry-projektet | OIDC behöver en identitet för pipelinen. Be en administratör om hjälp om du inte kan göra det. |

Mallen läser modelldistributionens namn från variabeln `MODEL_DEPLOYMENT` och kursen använder `gpt-5.1` för chatt och för utvärderingsbedömaren. Modeller tas ur bruk enligt ett publicerat schema, så kontrollera [schemat för när modeller tas ur bruk](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) innan du väljer en distribution för en pipeline som ska köras i flera månader.

## Hur leverans av agenter skiljer sig från leverans av appar

En agentpipeline har samma steg som vilken annan pipeline som helst: bygg, testa, distribuera, släpp. Skillnaden är vad varje steg kan garantera.

| Fråga | Vanlig appipeline | Agentpipeline |
| --- | --- | --- |
| Vad ett godkänt test innebär | Samma indata, samma utdata. Du verifierar att de är identiska. | Samma prompt får olika formulering varje gång. **Röktestfall** använder ungefärliga, skiftlägesokänsliga delsträngar för att visa att agenten fungerar och håller sig inom sitt område. En **utvärdering** poängsätter kvalitet: en bedömningsmodell betygsätter svar på en datamängd, och grinden baseras på godkänd andel, inte på att "allt är grönt". |
| Vad som ändras utan en commit | Nästan ingenting: beroenden är låsta. | Modelldistributionens (versioner tas ur bruk, kvoter ändras), verktygsslutpunkter och innehållet i vektorlagret. Samma commit kan bete sig annorlunda nästa vecka, så kör även kontroller enligt ett schema ([Lektion 12](../lesson-12-production-monitoring/README.md)). |
| Distribution kontra release | Distributionen är releasen. | `azd deploy` skapar en ny, oföränderlig agent **version**. Agentens slutpunkt hanterar den senaste versionen om du inte låser den till en viss version. En release är en routningsändring, så lås produktionen först. |
| Återställning | Distribuera den gamla versionen igen. | Rikta slutpunkten mot en äldre version. Versioner finns kvar tills du tar bort dem, och versionsnummer återanvänds aldrig. |
| Identiteter | En distributionsidentitet. | Pipelineidentiteten distribuerar. Varje agents egen identitet anropar modeller och verktyg vid körning. Ge var och en endast de roller den behöver. |
| Miljöer | Ofta en app med flera platser. | Learn rekommenderar ett Foundry-projekt per miljö. |
| Kostnad för en testkörning | CPU-minuter. | Även modelltoken. En utvärdering med fem rader använde ungefär 10 000 till 12 000 bedömningstoken och tog omkring en minut när den kördes om i den här lektionen. |

## Vad den här lektionen innehåller

| Sökväg | Vad det är |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push till `main`: bygg och testa, distribuera till staging, röktesta och befordra sedan till produktion efter ett godkännande. |
| `workflows/evaluate-agent.yml` | Grind för pull-begäranden: offlinekontroller för alla och en liveutvärdering för pull-begäranden från samma arkiv. |
| `smoke-cases.json` | Fem röktestfall som kan köras om, i samma format som kursens röktestarbetsflöde använder. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Utvärderingsdefinitionen och dess datamängd med fem rader. |
| `evals/evidence.jq` | Skapar evidensartefakten från en tillåtelselista, så att agentsvar aldrig lämnar körningen. |
| `rollback.md` | Handboken för återställning. |

Arbetsflödena finns i den här mappen, inte i `.github/workflows/`, så de körs aldrig i kursarkivet. Kopiera dem till ditt eget arkiv för att använda dem ([steg 5](#step-5-copy-and-adapt-the-templates)).

## Pipelinen i korthet

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Grind | Var | Stoppar pipelinen när |
| --- | --- | --- |
| Enhetstester | `build-test`, `offline-checks` | Ett agenttest misslyckas eller agenten saknar tester. |
| `azd ai agent doctor --local-only` | `build-test` | Projektdefinitionen eller paketeringsfilerna är felaktiga. Ingen Azure-inloggning. |
| Röktestfall | `deploy-staging`, `promote-production` | En distribuerad version svarar inte eller lämnar sitt användningsområde. |
| Godkänd andel för utvärderingen | `live-eval` | Färre än 80 procent av raderna godkänns. |
| Miljögodkännande | `evaluation`, `production` | En obligatorisk granskare har inte godkänt. |
| Kontroll av versionen som hanteras | `promote-production` | Slutpunkten hanterar inte versionen som du just befordrade. |

## Steg 1: Kör kontrollerna på din dator

Kör det som jobbet `build-test` kör, så att en röd pipeline aldrig kommer som en överraskning.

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

Kör sedan den offlinebaserade projektkontrollen. Den kräver ingen inloggning: platshållarvärden används i stället för Foundry-projektet.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Kommandot avslutas med 0 om minst en kontroll godkändes och ingen misslyckades, 1 om någon kontroll misslyckades och 2 om alla kontroller hoppades över. `azd env new` gör den nya miljön till standardmiljö, så när du är klar tar du bort mappen `.azure/offline` och kör `azd env select <your-environment>` för att återgå till din egen.

## Steg 2: Kör om röktestfallen

`smoke-cases.json` har samma format som filen som kursens röktestarbetsflöde använder. Varje testfall skickar en prompt till agentens Responses-slutpunkt och kontrollerar svaret:

| Kontroll | Betydelse |
| --- | --- |
| `status` | HTTP-statusen måste stämma. |
| `contains_any` | Minst ett av orden måste förekomma. |
| `contains_all` | Alla ord måste förekomma. |
| `contains_none` | Inget av orden får förekomma. |

Jämförelsen tar inte hänsyn till skiftläge, så agenten kan formulera om ett svar. `save_response_id_as` och `use_previous_response_id` kedjar ihop två turer, vilket är så `threading-turn-2` kontrollerar att agenten kommer ihåg vad du sa.

Håll röktestfallen få och billiga. De visar att agenten fungerar och håller sig inom sitt område. Utvärderingen bedömer kvaliteten.

Pipelinen kör dessa testfall med `JFolberth/ai-smoketest` åtgärden. Du kan köra samma körarskript, låst till samma commit, från din bärbara dator. Distribuera först agenten och läs vilken version den skapade:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Utdata från `show` innehåller ID:n, så läs bara de fält du behöver: `name`, `version` och `status`.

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

Ersätt `--agent-version 1` med den rapporterade versionen `show` . Utelämna flaggan för att testa den version som slutpunkten hanterar. Ställ in `FOUNDRY_PROJECT_ENDPOINT` på `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Ta bort `smoke-tests.py` när du är klar. Det är en nedladdad kopia, inte en del av lektionen.

## Steg 3: Låt GitHub logga in på Azure utan en hemlighet

OpenID Connect (OIDC) låter ett arbetsflöde byta en kortlivad GitHub-token mot en Azure-token. Du lagrar inget lösenord. Azure litar på en **federerad autentiseringsuppgift** som anger att token från det här arkivet, med det här ämnet, får agera som den här appen. Åtgärden `azure/login` utför bytet. `azd config set auth.useAzCliAuth true` gör sedan så att azd återanvänder den Azure CLI-sessionen.

Du har två sätt att skapa identiteten:

| | `azd pipeline config` | Manuellt (portal eller `az`) |
| --- | --- | --- |
| Arbetsinsats | Ett interaktivt kommando. | Fler steg. |
| Roller | Tilldelar som standard rollerna Contributor och User Access Administrator. `--principal-role` ändrar rollerna. | Du tilldelar de roller som Learn anger: **Foundry User** och **Contributor** i Foundry-projektet. |
| Federerade autentiseringsuppgifter | Endast ämnen för grenar och pull-begäranden. | En för varje ämne du använder, inklusive miljöer. |
| Variabler | Skriver arkivvariabler. | Du skriver in dem. |
| Lämpligt för | Inlärning i en sandlådabonnemang. | Delade abonnemang och produktionsabonnemang. |

### Vad `azd pipeline config` gör

`azd pipeline config` är interaktivt. Det kan inte köras med `--no-prompt`, inte ens när azd aktiverar läget utan frågor automatiskt i CI. Eftersom det ändrar din klientorganisation kördes det **inte** i den här lektionen. Beskrivningen nedan kommer från kommandots hjälptext och källkoden för azd 1.40.2.

```bash
azd pipeline config
```

Kommandot:

1. Skapar eller återanvänder (`--principal-id`, `--principal-name`)en Microsoft Entra-appregistrering och ett tjänstehuvudnamn.
2. Tilldelar roller till den. Standardinställningen är Contributor och User Access Administrator i din prenumeration, vilket är mycket mer än vad en distributionspipeline behöver.
3. Lägger till federerade autentiseringsuppgifter med utfärdaren `https://token.actions.githubusercontent.com` och målgruppen `api://AzureADTokenExchange`. Ämnena är `repo:<owner>/<repo>:pull_request`, din aktuella gren och `main`.
4. Ställer in arkivets **variabler**, inte hemligheter: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` och `AZURE_CLIENT_ID`. Dessa ID:n är inte autentiseringsuppgifter. Hemligheter hämtas endast från `pipeline.secrets` i `azure.yaml`.
5. Lägger till en startfil `.github/workflows/azure-dev.yml` när ditt arkiv inte har någon. Den är inte versionslåst och har en `id-token: write`på toppnivå, så använd mallarna från den här lektionen i stället.

Det gör **inte** skapar federerade autentiseringsuppgifter för GitHub-miljöer. Om du använde en äldre version av azd och dina Bicep- eller Terraform-parametrar innehåller citattecken, omvända snedstreck eller radbrytningar, kör det igen efter att du har uppgraderat till azd 1.40.2, eftersom den versionen ändrade hur dessa värden lagras (se versionsinformationen i [Källor](#sources)).

Använd inte `--auth-type client-credentials` för den här pipelinen. Den skapar en långlivad hemlighet, vilket är precis det OIDC undviker.

### Lägg till miljöautentiseringsuppgifterna

Ett jobb som deklarerar `environment:` får OIDC-ämnet `repo:<owner>/<repo>:environment:<name>`. Var och en av de tre miljöerna i mallarna behöver en egen federerad autentiseringsuppgift:

| Jobb | Miljö | Ämne |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Spara detta som `credential-production.json`, upprepa sedan för de två andra med deras egna namn och ämnen. Det här steget kördes inte för lektionen:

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

Ge sedan identiteten de roller som Learn listar för koddistribution, **Foundry-användare** och **Deltagare**, i målprojektet i Foundry. Begränsa tilldelningen till projektet, inte prenumerationen. Containerdistributioner behöver extra Azure Container Registry-roller. Använd ett separat Foundry-projekt och helst en separat identitet för produktion.

## Steg 4: Skapa miljöerna och variablerna

Skapa miljöerna under **Inställningar** > **Miljöer**:

| Miljö | Används av | Skydd |
| --- | --- | --- |
| `evaluation` | Pull-begärans liveutvärdering | Obligatoriska granskare. En pull-begäran från samma lagringsplats kan redigera arbetsflödesfilen, så det här godkännandet hindrar ogranskad kod från att nå Azure. |
| `staging` | Distribuera till mellanlagring | Distributionsgrenar: `main` endast. |
| `production` | Befordra till produktion | Obligatoriska granskare (upp till sex), **Förhindra självgodkännande**, distributionsgrenar: `main` endast. |

Ett jobbs `environment:` avgör vilka variabler och hemligheter från miljön det läser, och miljöhemligheter blir tillgängliga för ett jobb först när godkännandena har passerats. Därför läser mallarna Foundry-värdena från varje miljö. Det enda undantaget är `AGENT_EVAL_ENABLED`: jobbets `live-eval` jobbets `if:` utvärderas innan miljön är känd, så den växeln måste vara en **lagringsplats** variabel.

Lägg till dessa variabler i **varje** miljö, med värden som är specifika för den miljön. Använd `gh variable set` eller inställningssidan:

| Namn | Värde |
| --- | --- |
| `AZURE_CLIENT_ID` | Appregistreringens program- (klient-) ID. |
| `AZURE_TENANT_ID` | Ditt Entra-klientorganisations-ID. |
| `AZURE_SUBSCRIPTION_ID` | Prenumerationen som innehåller Foundry-projektet. |
| `AZURE_LOCATION` | Projektets region, till exempel `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Projektets Azure-resurs-ID, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Modelldistributionens namn i projektet, till exempel `gpt-5.1`. |
| `VECTOR_STORE_ID` | Vektorlagret som Lesson 4-agenten söker i. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Aktivera sedan liveutvärderingen. Den är avstängd tills du anger den här lagringsplatsvariabeln:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Hemligheter eller variabler?

| Värde | Lagra det som | Varför |
| --- | --- | --- |
| Klient-, klientorganisations- och prenumerations-ID:n | Variabel (eller en miljöhemlighet om organisationen föredrar det) | De identifierar identiteten. De är inte autentiseringsuppgifter: ämnet för den federerade autentiseringsuppgiften avgör vem som kan logga in. Mallarna läser `secrets.X || vars.X`, så båda alternativen fungerar. |
| Foundry-slutpunkt, projekt-ID, modellnamn | Variabel | Konfiguration. |
| Lösenord, nycklar, klienthemligheter | Ingenstans. | OIDC gör dem överflödiga. Om du lägger till en sådan ska du lagra den som en miljöhemlighet och aldrig skriva ut den. |

## Steg 5: Kopiera och anpassa mallarna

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

Ändra detta innan du pushar:

| Plats | Vad |
| --- | --- |
| `env:` längst upp i varje fil | `AGENT_DIR`, `SERVICE` (tjänstens namn i `azure.yaml`), `SMOKE_CASES`, och de fastlåsta versionerna. |
| `paths:` filter | Filter kan inte läsa `env`, så ändra även de bokstavliga sökvägarna. |
| `PASS_RATE`, `MAX_ROWS` | gränsvärdet för grinden och gränsen för datamängdens storlek i `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` och din egen datamängd. |

Varje åtgärd i mallarna är fastlåst till en fullständig commit-SHA, med versionen i en avslutande kommentar. Kontrollera själv varje fastlåsning. Kommandot skriver ut den commit som taggen pekar på:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

För `actions/checkout` vid `v7.0.1` skriver det ut `3d3c42e5aac5ba805825da76410c181273ba90b1`, värdet i mallarna.

## Så fungerar distributionsarbetsflödet

`deploy-hosted-agent.yml` körs vid en push till `main` som ändrar agenten, röktestfallen eller arbetsflödet, samt vid behov. Arbetsflödets översta nivå `permissions` är tomma. Varje jobb begär bara det som det behöver, och endast de två distributionsjobben får `id-token: write`.

### Bygg och testa

`build-test` har ingen Azure-åtkomst. Det installerar agentens beroenden, kör dess enhetstester (och misslyckas om det inte finns några, eftersom en pipeline utan tester inte kontrollerar något), validerar `smoke-cases.json` med `jq`, och kör sedan `azd ai agent doctor --local-only` med platshållarvärden.

### Distribuera till mellanlagring

`deploy-staging` körs i `staging` miljön, en i taget (`cancel-in-progress: false`, så en nyare körning väntar i stället för att avbryta en distribution mitt i). Den loggar in med OIDC och gör sedan följande:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` körs på en ny runner, så arbetsflödet anger varje värde som agentens `azure.yaml` behöver: klientorganisationen, projektets slutpunkt och ID, modelldistributionen och vektorlagret. Arbetsflödet skriver `show` utdata till en fil under `$RUNNER_TEMP` och skriver endast ut versionen och statusen. Statusen måste vara `active`. Röktestfallen körs sedan mot exakt den versionen.

Innan distributionen ser arbetsflödet till att `azure.yaml` finns med i agentens `.agentignore`. azd paketerar `azure.yaml` koden om du inte exkluderar den, och produktionsjobbet redigerar `azure.yaml` i runnerns arbetsyta. Utan exkluderingen skulle en routningsändring ändra paketet och skapa en ny version.

### Befordra till produktion

`promote-production` väntar på en granskare. En granskare kan godkänna flera timmar efter pushen, så jobbet börjar med en kontroll: om `main` har en nyare commit än den som den här körningen byggde, avbryts jobbet. Godkänn i stället den nyare körningen. Sedan:

1. **Hitta versionen som produktionen betjänar nu.** En ny runner har inget azd-tillstånd för agenten, så jobbet frågar Foundry REST API vilken version slutpunkten betjänar. En 404 innebär att detta är den första versionen.
2. **Lås produktionen till den versionen.** Slutpunkten följer den senaste versionen om inte en versionsväljare anger något annat, och `azd deploy` tillämpar väljaren i `azure.yaml`. Därför skriver jobbet en regel på 100 procent för den aktuella versionen i `azure.yaml`, kör sedan `azd ai agent endpoint update "$SERVICE" --force --no-prompt` och kontrollerar resultatet med `azd ai agent endpoint show "$SERVICE" -o json`. Ingen ny version skapas.
3. **Distribuera kandidaten.** `azd deploy --no-prompt` skapar den nya versionen. Produktionen fortsätter att betjäna den låsta versionen.
4. **Röktesta kandidaten** med en session som är låst till en version. En låst session fortsätter använda kandidaten medan dess beräkning körs. Efter inaktivitetstimeouten (15 minuter som standard) återupptas den med slutpunktens version.
5. **Befordra.** Skriv en regel på 100 procent för kandidaten och kör `endpoint update` igen.
6. **Verifiera.** En ny begäran utan session måste besvaras av den befordrade versionen. Svaret anger versionen i `agent_reference.version`.
7. **Röktesta igen så som klienterna ser det**, utan en version.
8. **Återställ vid fel.** Om något steg efter befordringen misslyckas låser jobbet den föregående versionen igen. Det tar aldrig bort kandidaten. Se [rollback.md](rollback.md).

Tre detaljer är viktiga, och reprisen för den här lektionen visade dem alla:

- Väljaren är en bokstavlig sträng. azd expanderar inte `${VAR}` inuti `agentEndpoint`, så jobbet redigerar filen i runnerns arbetsyta. Ändringen checkas aldrig in.
- Väljaren godtar en regel på 100 procent. En uppdelning i två regler avvisades med HTTP 400, så mallarna dirigerar all trafik till en version.
- Den första versionen kan inte villkoras. Det finns inget att låsa till, och standardväljaren betjänar den senaste versionen. Godkännandet och röktestet i mellanlagringen skyddar den ändå.

## Steg 6: Villkora pull-begäranden med en utvärdering

`evaluate-agent.yml` har två jobb.

**`offline-checks`** körs för varje pull-begäran, även från forkar. Det kör agentens tester, validerar röktestfallen, kontrollerar att utvärderingsdefinitionen har ett agentmål och minst en utvärderare, och misslyckas om datamängden är tom, innehåller en rad utan `query`, eller har fler än `MAX_ROWS` rader. Det förbrukar inga token.

**`live-eval`** körs endast när alla följande villkor är uppfyllda: lagringsplatsvariabeln `AGENT_EVAL_ENABLED` är `true`, pull-begäran kommer från samma lagringsplats, den är inte ett utkast och författaren är inte Dependabot. Pull-begäranden från forkar och Dependabot får inga hemligheter och ingen OIDC-token, så de når aldrig det jobbet. Jobbet:

1. Distribuerar pull-begärans kod som en **tillfällig agent** med namnet `<agent>-pr<number>-<run id>`, genom att ge tjänsten ett nytt namn i runnerns kopia av `azure.yaml`. Varje pull-begäran testar sin egen kod och påverkar aldrig den riktiga agenten.
2. Röktestar den tillfälliga agenten. Fem billiga förfrågningar visar att distributionen fungerar innan utvärderingen förbrukar bedömningstoken.
3. Registrerar utvärderingen med ett namn som är unikt för körningen, startar den och väntar:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Skapar en **evidens-** artefakt med `evals/evidence.jq`, skriver en sammanfattningstabell till jobbet och misslyckas med kontrollen om grinden misslyckades.
5. Raderar alltid utvärderingen och den tillfälliga agenten, även vid fel eller avbruten körning:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Så fungerar godkännandegraden

`--fail-on "pass-rate=0.8"` dividerar antalet godkända rader med det totala antalet rader. Misslyckade, felaktiga och överhoppade rader räknas alla mot körningen, så en trasig rad kostar lika mycket som ett felaktigt svar.

Definitionen i `evals/azure.eval.yaml` använder den inbyggda `builtin.relevance` utvärderaren, som poängsätter varje svar från 1 till 5. En rad godkänns när poängen når utvärderarens tröskelvärde, som är 3 om du inte anger `initializationParameters.threshold`. Reprisen bekräftade att en tröskel per utvärderare respekteras. Bedömningsmodellen hämtas från `MODEL_DEPLOYMENT`, så körningen behöver ingen annan distribution.

Två detaljer tog tid under reprisen:

- **Mappa svaret till `{{sample.output_text}}`.** Standardmappningen skickar `sample.output_items`, vilket ger fel för rader där agenten anropade det värdbaserade MCP-verktyget. Felaktiga rader räknas mot godkännandegraden.
- **Använd utvärderingens namn, inte dess ID, för den första körningen.** `azd ai eval run start` behöver `--eval <name>` och `--path`. En ny runners `create` skapar alltid en ny utvärderingsgrupp, vilket är anledningen till att varje körning får ett eget namn och tar bort den.

### Avslutningskoder

Learn säger att kommandot avslutas med 1 vid ett kvalitetsbrott och vid ett driftsfel. Under reprisen avslutades azd 1.40.2 med `azure.ai.evaluations` 1.0.0-beta.2 med **2** vid ett kvalitetsbrott och **1** vid ett driftsfel. Arbetsflödet behandlar alla avslutningskoder som inte är noll som fel, så det är inte beroende av skillnaden. Dina egna skript bör göra detsamma.

### Vad evidensen innehåller

Den råa exporten innehåller agentens fullständiga svar, en rapportlänk och ett användarnamn, så arbetsflödet laddar aldrig upp den. `evals/evidence.jq` kopierar endast en tillåtelselista: grindinställningarna, körningsstatus och antal, tokenanvändning samt för varje rad frågan, agentversionen, utvärderaren, poängen, tröskelvärdet, etiketten och en domarmotivering som kortats till 300 tecken. Motiveringen kan citera några ord från svaret, så behandla artefakten som känslig. Den sparas i 14 dagar. De råa filerna tas bort i rensningssteget.

### Kör grinden själv

Innan du litar på CI bör du köra grinden mot din driftsatta agent. `evals/azure.eval.yaml` mål `dev-onboarding`.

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

Ta `<run-id>` från `run start` utdata. Skicka grindens slutkod till `--arg gate_exit`. `export.json` innehåller fullständiga svar och en rapportlänk, så den ignoreras av Git. Ta bort den när du är klar. I PowerShell ersätter du `"$FOUNDRY_PROJECT_ENDPOINT"` med `$env:FOUNDRY_PROJECT_ENDPOINT` och använder `cd lesson-13-agent-cicd\evals`.

### Alternativ (Beta)

Learn beskriver också `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)som tar agent-id:n som `name:version`. Den är **Beta**, det är en rörlig tagg och den här lektionen körde den inte. Om du använder den bör du låsa den till en granskad commit, precis som alla andra actions här.

### En kommentar om Evals API

OpenAI Python SDK skriver ut ett meddelande om att OpenAI-plattformens Evals API är föråldrat och kommer att stängas den 30 november 2026. Utvärderingskörningarna i den här lektionen lyckades ändå den 10 december 2026, och Learn-sidorna för `azd ai eval` och GitHub Action, som kontrollerades samma dag, nämner inte att API:t är föråldrat. Den här lektionen använder `azd ai eval`, den väg som Learn dokumenterar för pipelines. Läs om Learn-sidorna igen under [Källor](#sources) innan du bygger vidare på det, och håll utkik efter ändringar.

## Gren-skydd

Skydda `main` under **Inställningar** > **Branches** (eller en regeluppsättning):

- Kräv en pull-begäran före sammanslagning och kräva godkännande från Code Owners. Lägg till en `CODEOWNERS` post för `.github/workflows/` så att ändringar i arbetsflödet måste granskas av dem som ansvarar för pipelinen.
- Kräv statuskontrollerna **Offlinekontroller** och **Utvärdera pull-begärans agent**.
- Kräv att grenar är uppdaterade innan de slås samman.
- Blockera forcerade pushar och borttagningar.

Ett jobb som krävs men **hoppas över** rapporteras som `Success` och blockerar inte sammanslagningen. Därför tar pull-begäranden från forkar, utkast till pull-begäranden och en ej konfigurerad `AGENT_EVAL_ENABLED` sig igenom den aktiva grinden. För bidrag från forkar granskar du ändringen och skickar sedan grenen till ditt arkiv, så att pull-begäran kommer från samma arkiv och grinden körs. Behandla en saknad `AGENT_EVAL_ENABLED` som en avstängd grind, inte som en godkänd.

## Kostnadskontroll

| Åtgärd | Så använder mallarna den |
| --- | --- |
| Sökvägsfilter | Båda arbetsflödena körs bara när agenten, utvärderingen, röktesterna eller arbetsflödesfilen ändras. |
| Samtidighet | Utvärderingen avbryter en äldre körning för samma pull-begäran. Distributionsjobben köas i stället, så en distribution avbryts aldrig halvvägs. |
| Regler för att hoppa över | Utkast till pull-begäranden, pull-begäranden från forkar och pull-begäranden från Dependabot startar aldrig live-jobbet. |
| En omkopplare | Live-jobbet förblir avstängt tills `AGENT_EVAL_ENABLED` är `true`. |
| En radgräns | `MAX_ROWS` (25) gör att offlinejobbet misslyckas innan några token förbrukas. |
| Små datauppsättningar | En utvärdering med fem rader använde ungefär 10 000–12 000 domartoken och tog 50–75 sekunder. |

Domaranrop räknas mot distributionens token-per-minut-kvot, så två pull-begäranden som utvärderas samtidigt kan få HTTP 429 på en liten distribution. Använd en separat distribution för CI om det händer. Om en runner dör innan rensningssteget körs blir den tillfälliga agenten och utvärderingen kvar. Rensa bort kvarlämnade resurser då och då: agenter heter `<agent>-pr<number>-<run id>`, utvärderingar `pr<number>-<run id>-<attempt>`. Om du tar bort en utvärdering tas inte datauppsättningen som den läste bort: efter att kommandona i den här lektionen körts igen fanns datauppsättningar med namnen `eval-data-<timestamp>` som matchade `evals/dataset.jsonl` fortfarande kvar i projektet, så rensa bort dem också (se [Rensa](#clean-up)). Kör inte om pull-begärandenas grindar enligt ett schema. Kontinuerlig utvärdering av produktion är [Lektion 12](../lesson-12-production-monitoring/README.md).

## Återställning

`rollback.md` är körhandboken. Kort sagt: en återställning är en routningsändring, inte en ny distribution. Lås slutpunkten till den senast fungerande versionen med `azd ai agent endpoint update`, verifiera sedan vilken version som svarar. Ta inte bort den felaktiga versionen i all hast. Learn är tydlig med att borttagning inte är en återställning.

## Säkra pipelinen

| Metod | Varför |
| --- | --- |
| Lås varje action till en fullständig commit-SHA, med versionen i en avslutande kommentar | Taggar kan ändras. En komprometterad tagg körs i din pipeline med dina behörigheter. |
| Låt Dependabot uppdatera låsningarna | Se kodexemplet nedan. Det uppdaterar både SHA:n och kommentaren. |
| Aktivera arkivpolicyn som kräver fullständiga commit-SHA:er för actions | Då avvisar plattformen en action som inte är låst, i stället för att förlita sig på granskning. |
| `permissions: {}` högst upp och sedan per jobb | Ett jobb får inget som det inte har begärt. `id-token: write` förekommer bara i jobb som loggar in på Azure. |
| `persist-credentials: false` vid utcheckning | Jobbets token lämnas inte kvar i det utcheckade arkivet. |
| Använd aldrig `pull_request_target` med kod från pull-begäran | Den körs med hemligheter. Mallarna använder `pull_request`. |
| Lägg aldrig `${{ github.event.* }}` text i `run:` | Otillförlitliga titlar och grennamn blir shell-kod. Skicka dem via `env:`. |
| Skriv inte ut `azd env get-values` eller rå `azd ai agent show` utdata | De innehåller id:n och slutpunkter. Skriv ut de två fält du behöver. |
| Lägg inte id:n i `env:` block som du inte kan dölja | GitHub skriver ut en stegs `env:` värden högst upp i loggen, så mallarna skickar körnings-id:n via filer i `$RUNNER_TEMP`. |
| Granska ändringar i `.github/workflows/` via Code Owners | En pull-begäran från samma arkiv kan ändra arbetsflödet som får Azure-åtkomst. Godkännandet i `evaluation` miljön är den andra kontrollen. |

Dependabot läser bara arbetsflöden under `.github/workflows/`, så kopiera mallarna först. Spara detta som `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Felsökning

| Symptom | Orsak | Åtgärd |
| --- | --- | --- |
| `azure/login` misslyckas med `AADSTS70021`, ingen matchande post för federerad identitet | Jobbets OIDC-ämne saknar en federerad autentiseringsuppgift. Jobb med `environment:` använder ett miljöämne, och `azd pipeline config` skapar inte sådana. | Lägg till en autentiseringsuppgift för `repo:<owner>/<repo>:environment:<name>` ([steg 3](#add-the-environment-credentials)). |
| `azure/login` kan inte hämta en ID-token | Jobbet saknar `id-token: write`. | Lägg till behörigheten endast för det jobbet. |
| `azd deploy` eller `azd ai agent delete` misslyckas med ett auktoriseringsfel (vanligtvis HTTP 403) | Identiteten saknar Foundry User eller Contributor i projektet. | Tilldela båda rollerna på projektnivå. |
| `azd ai agent show` misslyckas i en ny azd-miljö | `show` läser värden som `azd deploy` skriver till azd-miljön, och en ny runner har inga värden ännu. | Kör `show` efter `azd deploy` i samma jobb. `azd ai agent endpoint show` fungerar i en ny miljö. |
| `azd ai agent doctor` (utan `--local-only`) misslyckas på **Värdbaserade agenter är aktiva** | Agenten har ännu inte distribuerats till projektet. | Kör `azd deploy`. Pipelinen använder bara `--local-only` innan distributionen. |
| ”Stoppa om en nyare commit har tillkommit” | Du godkände eller körde om en äldre körning. | Godkänn den senaste körningen. En återställning innebär att låsa om, inte att köra om ([rollback.md](rollback.md)). |
| Ett röktest misslyckas i `contains_any` | Antingen har en verklig regression inträffat eller så har formuleringen ändrats. | Läs svaret i jobbloggen, kör samma testfall från din dator ([steg 2](#step-2-replay-the-smoke-cases)), och ändra sedan instruktionerna eller bredda orden. |
| Utvärderingen har `errored` rader | Standardmappningen av svar hanterar inte rader med verktygsanrop. | Mappa `response` till `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` misslyckas | Den första körningen behöver utvärderingens namn och `--path`. | Ange namnet, som arbetsflödet gör. |
| Grindsteget avslutas med kod 2 | Ett kvalitetskrav har underskridits (se [Avslutningskoder](#exit-codes)). | Läs jobbsammanfattningens tabell och ändra sedan agenten eller tröskelvärdet. |
| `azd ai eval` varnar för att tilläggstillståndet inte kunde läsas | `delete` kördes utanför ett azd-projekt. Varningen är ofarlig. | Ignorera den. Kontrollera att utvärderingen har tagits bort. |
| Utvärderingen får HTTP 429 | Domardistributionens kvot är förbrukad. | Vänta och kör igen, höj kvoten eller använd en separat distribution för CI. |
| ”Inga tester/test_*.py”-fel | Agenten har inga enhetstester. | Lägg till tester. En pipeline utan tester granskar ingenting. |
| Kvarlämnade agenter med namnen `<agent>-pr<number>-<run id>` | Rensningssteget kördes inte. | Ta bort dem i Foundry-portalen. |

## Rensa

Om du byggde en riktig pipeline som övning tar du bort det du skapade:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Det första kommandot tar bort agenten som `dev-onboarding` tjänsten i `azure.yaml` beskriver, med alla dess versioner. Kör det i agentmappen: azd slår upp tjänstens namn i `azure.yaml`, så ett agentnamn som skiljer sig från tjänstens namn avvisas. Lägg till `--version <number>` för att ta bort en version. `azd ai eval delete` tar bort utvärderingen och dess körningar, inte datauppsättningen som den läste. Datauppsättningar med namnen `eval-data-<timestamp>` vars rader matchar din `evals/dataset.jsonl` blir kvar i projektet, så lista och ta bort dem också. Kommandona för datauppsättningar kommer från det separata Beta- `azure.ai.dataset` tillägget, och [Lektion 9](../lesson-9-agent-optimizer/README.md#clean-up) visar hur du installerar det, vilka kommandon som finns och varför du bör kontrollera raderna i en datauppsättning innan du tar bort den med ett prefix. Ta sedan bort miljöerna under **Inställningar** > **Miljöer** och variabeln `AGENT_EVAL_ENABLED` , och ta bort de kopierade arbetsflödena. Om du tar bort appregistreringen tas dess federerade autentiseringsuppgifter bort.

## Vad som har validerats

Kontrollerat den 10 december 2026 med azd 1.40.2, `azure.ai.agents` 1.3.1 och `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Kör live** mot ett tillfälligt Microsoft Foundry-projekt genom att manuellt köra kommandona som arbetsflödena kör, med en utvecklaridentitet:

- Hämta Lektion 4:s `azure.yaml` till en temporär mapp med `azd ai agent init --template`, och kör sedan `azd deploy --no-prompt`.
- De fem röktesterna (5 av 5 godkända), både via runnerskriptet i [Steg 2](#step-2-replay-the-smoke-cases) och som den vanliga begäran i [`rollback.md`](rollback.md), i bash och PowerShell.
- Låsa slutpunkten till en version, distribuera en ny version, befordra den, kontrollera den betjänade versionen via `agent_reference.version`, återställa och `azd ai agent delete --version`.
- Ändringen av `.agentignore` : med Lektion 4:s eget `.agentignore`, `azd package` placerar `azure.yaml` i kodpaketet. När `azure.yaml` uteslöts skapades ingen ny version när versionsväljaren ändrades och `azd deploy --no-prompt` kördes igen.
- Utvärderingsgrinden: `create`, `run start`, `run show --wait --fail-on`, `run output export`, och `delete`, inklusive evidensfiltret, en tröskel per utvärderare och avslutningskoderna.
- Flödet med en tillfällig agent per pull-begäran, inklusive rensning.
- `azd ai agent doctor --local-only` (7 godkända, 0 misslyckade, 8 hoppades över).

**Kontrollerat offline:** `tests/test_agent_cicd.py` tolkar båda arbetsflödena och kontrollerar fästpunkterna, behörigheterna, utlösarna, röktesterna, utvärderingsfilerna, evidensfiltret samt kommandona och flaggorna i den här README-filen. `actionlint` 1.7.12 och ShellCheck rapporterade inga problem för någon av mallarna.

**Kördes inte:**

- En körning av ett GitHub-värdbaserat arbetsflöde, så miljögodkännanden, OIDC-inloggning från en runner, samtidighetsbeteende medan ett jobb väntar på godkännande och uppladdning av artefakter har inte testats.
- `azd pipeline config` och `az ad app federated-credential create`. Beskrivningarna kommer från hjälptexten och källkoden för azd.
- Den `microsoft/ai-agent-evals` åtgärden.
- Den minsta uppsättningen Azure-roller. Återspelningen använde en utvecklaridentitet.
- Om borttagning av en agent också tar bort dess Entra-agentidentitet.
- Separata staging- och produktionsprojekt. Återspelningen använde ett och samma projekt för båda stegen.

## Källor

- [Konfigurera CI/och CD för värdbaserade agenter med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (förhandsversion)
- [Konfigurera CI/och CD för en värdbaserad agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Så kör du en utvärdering i GitHub Actions](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (förhandsversion)
- [Kör agentutvärderingar med azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (förhandsversion)
- [Översikt över Microsoft Foundry-utvärderingstillägget](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Befordra värdbaserade agenter till produktion med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Hantera värdbaserade agenter](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Agentens utvecklingslivscykel i Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Värdbaserade agenter i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Schema för modellpensionering](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autentisera till Azure från GitHub Actions med OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Utforska stöd för CI i Azure Developer CLI/CD-pipelines](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Versionsinformation för azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Om säkerhetshärdning med OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Hantera miljöer för distribution](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referens för säker användning](https://docs.github.com/en/actions/reference/security/secure-use)
- [Håll dina åtgärder uppdaterade med Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Använd villkor för att styra jobbkörning](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) och [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Nästa steg

- Övervaka agenten efter lanseringen: [Lektion 12: produktionsövervakning](../lesson-12-production-monitoring/README.md).
- Förbättra agenten med hjälp av dess spårningar inför nästa lansering: [Lektion 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Kör schemalagda jobb mot agenten: [Lektion 10: rutiner](../lesson-10-routines/README.md).
- Ge agenten minne och färdigheter: [Lektion 14: minne och färdigheter](../lesson-14-memory-and-skills/README.md).
- Gå igenom själva distributionen: [Lektion 4](../lesson-4-agentdeployment/README.md) och [Lektion 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->