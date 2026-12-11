# Lektion 13: Leverera agenter med CI/CD

I lektion 4 och 5 distribuerade du Developer Onboarding-agenten manuellt med `azd deploy`. Det fungerar för en första version. Det fungerar inte för den tionde: ingen minns vilken version som är aktiv, ingen kör kontrollerna igen och en dålig ändring av prompten når användarna innan någon hinner läsa den.

I den här lektionen sätter du upp en pipeline runt samma agent. Varje pull-begäran utvärderas. Varje sammanfogning byggs, testas, distribueras till staging, röktestas och befordras till produktion först efter att en person har godkänt den. Du får två GitHub Actions-arbetsflöden som är klara att kopiera, en röktestfil som du kan köra om på din bärbara dator, en liten utvärdering och en återställningshandbok.

> **Status:** kontrollerad 10 december 2026. Kommandot `azd ai eval` kommandot (tillägget `azure.ai.evaluations` 1.0.0-beta.2) och `microsoft/ai-agent-evals` GitHub Action är **beta**, och delar av Learn-vägledningen för CI/CD för driftade agenter är markerade som **(förhandsversion)**. Kommandon och utdata kan ändras. Learn-sidorna finns under [Källor](#sources).

> **Vad som har validerats:** de offline-tester som finns i `tests/test_agent_cicd.py` och `actionlint` kontrollerar båda arbetsflödesmallarna. Kommandona som arbetsflödena körde testades manuellt mot ett tillfälligt Microsoft Foundry-projekt med azd 1.40.2 och `azure.ai.agents` 1.3.1. **Inget arbetsflöde kördes på GitHub-hostade körningar, och `azd pipeline config` kördes inte.** Den fullständiga listan finns i [Vad som har validerats](#what-is-validated).

## Lärandemål

Efter den här lektionen kan du:

- Förklara hur leverans av en agent skiljer sig från leverans av en vanlig app.
- Konfigurera lösenordsfri inloggning från GitHub till Azure (OIDC), och veta exakt vad `azd pipeline config` skapar.
- Kräva att pull-begäranden klarar en utvärdering med `azd ai eval`.
- Distribuera till staging, röktesta och befordra till produktion efter ett godkännande, utan att skicka trafik till en otestad version.
- Återställa genom att rikta slutpunkten mot en version som är känd för att fungera.
- Hålla pipelinen billig, säker för pull-begäranden från forkar och skyddad mot attacker i leveranskedjan.

## Förkunskaper

| Du behöver | Varför |
| --- | --- |
| Lektion 4:s driftade agent, distribuerad minst en gång | Pipelinen distribuerar `lesson-4-agentdeployment/hosted-agent`. |
| [Lektion 3](../lesson-3-agent-evals/README.md) (utvärderingar) | Grinden återanvänder idén med utvärderare som poängsätts av en domare. |
| Ett GitHub-databibliotek som du kan administrera, med miljöer | Miljöer innehåller godkännanden och variabler för varje steg. Med GitHub Free är miljöer endast tillgängliga för offentliga databibliotek. |
| Azure Developer CLI (`azd`) 1.40.2 eller senare | Mallsamlingen låser versionen till 1.40.2. |
| Tillägget `azure.ai.agents` tillägget (1.3.1) | Installera det med `azd extension install azure.ai.agents --version 1.3.1`. |
| Tillägget `azure.ai.evaluations` tillägget (**beta**, 1.0.0-beta.2) | Installera det med `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Paketet för tillägget innehåller det inte, så installera det uttryckligen. `microsoft.foundry` Paketet för tillägget innehåller det inte, så installera det uttryckligen. |
| Python 3.13 | Lektion 4-agentens tester körs med 3.13 i CI. |
| GitHub CLI (`gh`) | Anger variabler och verifierar versionslåsning av Actions. |
| `jq` och `yq` (valfritt) | Kör arbetsflödesstegen igen på din dator. Mallarna använder de kopior som redan finns på GitHub-hostade körningar. |
| Behörighet att skapa en Microsoft Entra-appregistrering och tilldela roller i Foundry-projektet | OIDC behöver en identitet för pipelinen. Fråga en administratör om du inte kan skapa en. |

Mallarna läser modellens distributionsnamn från variabeln `MODEL_DEPLOYMENT` och kursen använder `gpt-5.1` för chatt och för utvärderingsdomaren. Modeller tas ur bruk enligt ett publicerat schema, så kontrollera [schemat för när modeller tas ur bruk](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) innan du väljer en distribution för en pipeline som ska köras i flera månader.

## Hur agentleverans skiljer sig från app-leverans

En agentpipeline har samma steg som alla andra: bygg, testa, distribuera, släpp. Skillnaden ligger i vad varje steg kan garantera.

| Aspekt | Vanlig app-pipeline | Agentpipeline |
| --- | --- | --- |
| Vad ett godkänt test innebär | Samma indata, samma utdata. Du kontrollerar att de är identiska. | Samma prompt ger olika formuleringar varje gång. **Röktester** kontrollerar lösa, skiftlägesokänsliga delsträngar för att visa att agenten är aktiv och håller sig inom sitt område. En **utvärdering** poängsätter kvaliteten: en domarmodell bedömer svar på en datamängd och grinden baseras på godkännandegrad, inte på att ”allt är grönt”. |
| Vad som ändras utan en incheckning | Nästan ingenting: beroenden är låsta. | Modellens distributionsversioner (tas ur bruk, kvoter ändras), liksom verktygsslutpunkter och innehåll i vektorlagret. Samma incheckning kan bete sig annorlunda nästa vecka, så kör också kontroller enligt ett schema ([Lektion 12](../lesson-12-production-monitoring/README.md)). |
| Distribution kontra lansering | Distributionen är lanseringen. | `azd deploy` skapar en ny, oföränderlig agent **version**. Agentens slutpunkt hanterar den nyaste versionen om du inte låser den till en viss version. En lansering är en routningsändring, så lås produktion först. |
| Återställning | Distribuera den gamla versionen igen. | Rikta slutpunkten mot en äldre version. Versioner finns kvar tills du tar bort dem, och versionsnummer återanvänds aldrig. |
| Identiteter | En distributionsidentitet. | Pipelineidentiteten distribuerar. Varje agents egen identitet anropar modeller och verktyg vid körning. Ge varje identitet endast de roller den behöver. |
| Miljöer | Ofta en app med flera platser. | Learn rekommenderar ett Foundry-projekt per miljö. |
| Kostnad för en testkörning | CPU-minuter. | Även modelltoken. En utvärdering med fem rader använde omkring 10 000 till 12 000 domartoken och tog ungefär en minut när den kördes om för den här lektionen. |

## Vad den här lektionen innehåller

| Sökväg | Innehåll |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push till `main`: bygg och testa, distribuera till staging, röktesta och befordra sedan till produktion efter ett godkännande. |
| `workflows/evaluate-agent.yml` | Grind för pull-begäran: offlinekontroller för alla, en live-utvärdering för pull-begäranden från samma databibliotek. |
| `smoke-cases.json` | Fem röktester som kan köras om, i samma format som kursens röktestarbetsflöde använder. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Utvärderingsdefinitionen och dess datamängd med fem rader. |
| `evals/evidence.jq` | Skapar evidensartefakten från en tillåtelselista, så att agentens svar aldrig lämnar körningen. |
| `rollback.md` | Återställningshandboken. |

Arbetsflödena finns i den här mappen, inte i `.github/workflows/`, så de körs aldrig i kursens databibliotek. Kopiera dem till ditt eget databibliotek för att använda dem ([steg 5](#step-5-copy-and-adapt-the-templates)).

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
| Röktester | `deploy-staging`, `promote-production` | En distribuerad version inte svarar eller lämnar sitt ansvarsområde. |
| Godkännandegrad för utvärdering | `live-eval` | Färre än 80 procent av raderna godkänns. |
| Miljögodkännande | `evaluation`, `production` | En obligatorisk granskare inte har godkänt. |
| Kontroll av serverad version | `promote-production` | Slutpunkten inte hanterar den version som du just befordrade. |

## Steg 1: Kör kontrollerna på din dator

Kör samma sak som `build-test` jobbet kör, så att en röd pipeline aldrig överraskar dig.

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

Kör sedan den offlinekontroll som granskar projektet. Den kräver ingen inloggning: platshållarvärden används i stället för Foundry-projektet.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Kommandot avslutas med 0 om minst en kontroll klarades och ingen misslyckades, med 1 om någon kontroll misslyckades och med 2 om alla kontroller hoppades över. `azd env new` gör den nya miljön till standardmiljö, så när du är klar tar du bort mappen `.azure/offline` och kör `azd env select <your-environment>` för att återgå till din egen.

## Steg 2: Kör om röktesterna

`smoke-cases.json` har samma format som filen som kursens röktestarbetsflöde använder. Varje testfall skickar en prompt till agentens Responses-slutpunkt och kontrollerar svaret:

| Kontroll | Betydelse |
| --- | --- |
| `status` | HTTP-statusen måste stämma. |
| `contains_any` | Minst ett av orden måste förekomma. |
| `contains_all` | Alla orden måste förekomma. |
| `contains_none` | Inget av orden får förekomma. |

Matchningen ignorerar skiftläget, så den tål att agenten formulerar om ett svar. `save_response_id_as` och `use_previous_response_id` kedja ihop två turer, vilket är så `threading-turn-2` kontrollerar att agenten minns vad du sa.

Håll röktesterna få och billiga. De visar att agenten är aktiv och håller sig inom sitt område. Utvärderingen bedömer kvaliteten.

Pipelinen kör dessa testfall med `JFolberth/ai-smoketest` åtgärden. Du kan köra samma körarskript, låst till samma incheckning, från din bärbara dator. Distribuera först agenten och läs vilken version den skapade:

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

Ersätt `--agent-version 1` med den rapporterade versionen `show` som rapporterades. Utelämna flaggan för att testa den version som slutpunkten hanterar. Ange `FOUNDRY_PROJECT_ENDPOINT` till `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Ta bort `smoke-tests.py` när du är klar. Det är en nedladdad kopia, inte en del av lektionen.

## Steg 3: Låt GitHub logga in på Azure utan en hemlighet

OpenID Connect (OIDC) låter ett arbetsflöde byta en kortlivad GitHub-token mot en Azure-token. Du lagrar inget lösenord. Azure litar på en **federerad autentiseringsuppgift** som anger: token från det här databiblioteket med det här subjektet får agera som den här appen. `azure/login` åtgärden utför utbytet. `azd config set auth.useAzCliAuth true` gör sedan så att azd återanvänder den Azure CLI-sessionen.

Du kan skapa identiteten på två sätt:

| | `azd pipeline config` | Manuellt (portal eller `az`) |
| --- | --- | --- |
| Arbetsinsats | Ett interaktivt kommando. | Fler steg. |
| Roller | Tilldelar som standard rollerna Contributor och User Access Administrator. `--principal-role` ändrar rollerna. | Du tilldelar det som Learn anger: **Foundry User** och **Contributor** i Foundry-projektet. |
| Federerade autentiseringsuppgifter | Endast ämnen för grenar och pull-begäranden. | En för varje ämne du använder, inklusive miljöer. |
| Variabler | Skriver till databibliotekets variabler. | Du skriver in dem. |
| Passar för | Inlärning i en sandlåneprenumeration. | Delade prenumerationer och produktionsprenumerationer. |

### Vad `azd pipeline config` gör

`azd pipeline config` är interaktivt. Det kan inte köras med `--no-prompt`, inte ens när azd själv aktiverar läget utan prompt i CI. Eftersom det ändrar din klientorganisation körde lektionen **inte** det. Beskrivningen nedan kommer från kommandots hjälpinformation och azd 1.40.2-källkoden.

```bash
azd pipeline config
```

Kommandot:

1. Skapar eller återanvänder (`--principal-id`, `--principal-name`), en Microsoft Entra-appregistrering och tjänstehuvudnamn.
2. Tilldelar roller till den. Standardinställningen är Contributor och User Access Administrator för din prenumeration, vilket är mycket mer än vad en distributionspipeline behöver.
3. Lägger till federerade autentiseringsuppgifter med utfärdaren `https://token.actions.githubusercontent.com` och målgruppen `api://AzureADTokenExchange`. Ämnena är `repo:<owner>/<repo>:pull_request`, din aktuella gren och `main`.
4. Anger databibliotekets **variabler**, , inte hemligheter: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` och `AZURE_CLIENT_ID`. Dessa ID:n är inte autentiseringsuppgifter. Hemligheter hämtas endast från `pipeline.secrets` i `azure.yaml`.
5. Lägger till en startfil för `.github/workflows/azure-dev.yml` om databiblioteket inte redan har någon. Den är inte versionslåst och har en överordnad `id-token: write`, så använd mallarna i den här lektionen i stället.

Det **inte** skapar federerade autentiseringsuppgifter för GitHub-miljöer. Om du använde en äldre version av azd och dina Bicep- eller Terraform-parametrar innehåller citattecken, omvända snedstreck eller radbrytningar, kör igen efter att du har uppgraderat till azd 1.40.2, eftersom den versionen ändrade hur dessa värden lagras (se versionsinformationen i [Källor](#sources)).

Använd inte `--auth-type client-credentials` för den här pipelinen. Den skapar en långlivad hemlighet, vilket är precis vad OIDC undviker.

### Lägg till miljöautentiseringsuppgifterna

Ett jobb som anger `environment:` får OIDC-subjektet `repo:<owner>/<repo>:environment:<name>`. Var och en av de tre miljöerna i mallarna behöver en egen federerad autentiseringsuppgift:

| Jobb | Miljö | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Spara detta som `credential-production.json`, upprepa sedan för de två andra med deras egna namn och subject-värden. Det här steget kördes inte för lektionen:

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

Ge sedan identiteten de roller som Learn anger för koddistribution, **Foundry User** och **Contributor**, för Foundry-målprojektet. Begränsa tilldelningen till projektet, inte prenumerationen. Containerdistributioner behöver ytterligare Azure Container Registry-roller. Använd ett separat Foundry-projekt och helst även en separat identitet för produktion.

## Steg 4: Skapa miljöerna och variablerna

Skapa miljöerna under **Inställningar** > **Miljöer**:

| Miljö | Används av | Skydd |
| --- | --- | --- |
| `evaluation` | Pull-begärans utvärdering i realtid | Obligatoriska granskare. En pull-begäran från samma databas kan ändra arbetsflödesfilen, så det här godkännandet hindrar ogranskad kod från att nå Azure. |
| `staging` | Distribuera till staging | Distributionsgrenar: `main` endast. |
| `production` | Befordra till produktion | Obligatoriska granskare (upp till sex), **Förhindra självgodkännande**, distributionsgrenar: `main` endast. |

Ett jobbs `environment:` avgör vilka variabler och hemligheter från miljön det läser, och miljöhemligheter blir tillgängliga för ett jobb först när godkännandena har gått igenom. Därför läser mallarna Foundry-värdena från varje miljö. Det enda undantaget är `AGENT_EVAL_ENABLED`: en `live-eval` jobbs `if:` utvärderas **databas** variabel.

Lägg till dessa variabler i **varje** miljö, med den miljöns egna värden. Använd `gh variable set` eller inställningssidan:

| Namn | Värde |
| --- | --- |
| `AZURE_CLIENT_ID` | programregistreringens (klient-) id. |
| `AZURE_TENANT_ID` | Ditt Entra-klientorganisations-id. |
| `AZURE_SUBSCRIPTION_ID` | Prenumerationen som innehåller Foundry-projektet. |
| `AZURE_LOCATION` | Projektets region, till exempel `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Projektets Azure-resurs-id, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Modellens distributionsnamn i projektet, till exempel `gpt-5.1`. |
| `VECTOR_STORE_ID` | Vektorlager som Lesson 4-agenten söker i. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Aktivera sedan utvärderingen i realtid. Den är avstängd tills du anger den här databasvariabeln:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Hemligheter eller variabler?

| Värde | Lagra som | Varför |
| --- | --- | --- |
| Klient-, klientorganisations- och prenumerations-id:n | Variabel (eller en miljöhemlighet om organisationen föredrar det) | De identifierar identiteten. De är inte autentiseringsuppgifter: den federerade autentiseringsuppgiftens subject avgör vem som kan logga in. Mallarna läser `secrets.X || vars.X`, så båda alternativen fungerar. |
| Foundry-slutpunkt, projekt-id, modellnamn | Variabel | Konfiguration. |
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

| Var | Vad |
| --- | --- |
| `env:` högst upp i varje fil | `AGENT_DIR`, `SERVICE` (tjänstens namn i `azure.yaml`), `SMOKE_CASES`och de låsta versionerna. |
| `paths:` filter | Filter kan inte läsa `env`, så ändra även de bokstavliga sökvägarna. |
| `PASS_RATE`, `MAX_ROWS` | tröskelvärdet för grinden och datamängdens storleksgräns i `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` och din egen datamängd. |

Varje åtgärd i mallarna är låst till en fullständig commit-SHA, med versionen i en avslutande kommentar. Kontrollera själv varje låsning. Kommandot skriver ut den commit som taggen pekar på:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

För `actions/checkout` vid `v7.0.1` skriver det ut `3d3c42e5aac5ba805825da76410c181273ba90b1`, värdet i mallarna.

## Så fungerar distributionsarbetsflödet

`deploy-hosted-agent.yml` körs vid en push till `main` som ändrar agenten, röktestfallen eller arbetsflödet, samt vid manuell start. Dess överordnade `permissions` är tomma. Varje jobb begär bara de behörigheter det behöver, och endast de två distributionsjobben får `id-token: write`.

### Bygg och testa

`build-test` har ingen åtkomst till Azure. Det installerar agentens beroenden och kör dess enhetstester (och misslyckas om det inte finns några, eftersom en pipeline utan tester inte fungerar som grind), validerar `smoke-cases.json` med `jq`och kör sedan `azd ai agent doctor --local-only` med platshållarvärden.

### Distribuera till staging

`deploy-staging` körs i `staging` miljön, ett i taget (`cancel-in-progress: false`, så en nyare körning väntar i stället för att avbryta en distribution halvvägs). Den loggar in med OIDC och gör sedan följande:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` körs på en ny runner, så arbetsflödet anger alla värden som agentens `azure.yaml` behöver: klientorganisationen, projektets slutpunkt och id, modelldistributionen och vektorlagret. Arbetsflödet skriver `show` utdata till en fil under `$RUNNER_TEMP` och skriver endast ut versionen och statusen. Statusen måste vara `active`. Därefter körs röktestfallen mot just den versionen.

Innan distributionen kontrollerar arbetsflödet att `azure.yaml` finns med i agentens `.agentignore`. azd paketerar `azure.yaml` tillsammans med koden om du inte exkluderar det, och produktionsjobbet redigerar `azure.yaml` i runnerns arbetskatalog. Utan exkluderingen skulle en routningsändring ändra paketet och skapa en ny version.

### Befordra till produktion

`promote-production` väntar på en granskare. En granskare kan godkänna flera timmar efter pushen, så jobbet börjar med en kontroll: om `main` har en nyare commit än den som byggdes i den här körningen avbryts den. Godkänn den nyare körningen i stället. Därefter:

1. **Ta reda på vilken version produktionen hanterar nu.** En ny runner har inget azd-tillstånd för agenten, så jobbet frågar Foundry REST API vilken version slutpunkten hanterar. Ett 404-fel betyder att detta är den första versionen.
2. **Lås produktionen till den versionen.** Slutpunkten följer den senaste versionen om inte en versionsväljare anger något annat, och `azd deploy` tillämpar väljaren i `azure.yaml`. Därför skriver jobbet en regel med 100 procents trafik för den aktuella versionen i `azure.yaml`, kör sedan `azd ai agent endpoint update "$SERVICE" --force --no-prompt` och kontrollerar resultatet med `azd ai agent endpoint show "$SERVICE" -o json`. Ingen ny version skapas.
3. **Distribuera kandidaten.** `azd deploy --no-prompt` skapar den nya versionen. Produktionen hanterar fortfarande den låsta versionen.
4. **Röktesta kandidaten** med en session som är låst till en version. En låst session stannar på kandidaten medan dess beräkning körs. Efter inaktivitetstidsgränsen (15 minuter som standard) återupptas den med slutpunktens version.
5. **Befordra.** Skriv en regel med 100 procents trafik för kandidaten och kör `endpoint update` igen.
6. **Verifiera.** En ny förfrågan utan session måste besvaras av den befordrade versionen. Svaret anger versionen i `agent_reference.version`.
7. **Kör röktestet igen så som klienterna ser det**, utan en version.
8. **Återställ vid fel.** Om något steg efter befordringen misslyckas låser jobbet åter till den tidigare versionen. Kandidaten raderas aldrig. Se [rollback.md](rollback.md).

Tre detaljer är viktiga, och repriskörningen för den här lektionen visade dem alla:

- Väljaren är en bokstavlig sträng. azd expanderar inte `${VAR}` inuti `agentEndpoint`, så jobbet redigerar filen i runnerns arbetskatalog. Ändringen checkas aldrig in.
- Väljaren godtar en regel med 100 procents trafik. En uppdelning i två regler avvisades med HTTP 400, så mallarna dirigerar all trafik till en enda version.
- Den första versionen kan inte omfattas av grinden. Det finns inget att låsa till, och standardväljaren hanterar den senaste versionen. Godkännandet och röktestet i staging skyddar den ändå.

## Steg 6: Lägg till en grind för pull-begäranden baserad på en utvärdering

`evaluate-agent.yml` har två jobb.

**`offline-checks`** körs för varje pull-begäran, även från forkar. Det kör agentens tester, validerar röktestfallen, kontrollerar att utvärderingsdefinitionen har ett agentmål och minst en utvärderare, och misslyckas om datamängden är tom, har en rad utan `query`eller innehåller fler än `MAX_ROWS` rader. Det förbrukar inga token.

**`live-eval`** körs endast när alla följande villkor är uppfyllda: databasvariabeln `AGENT_EVAL_ENABLED` är `true`, pull-begäran kommer från samma databas, den är inte ett utkast och författaren är inte Dependabot. Pull-begäranden från forkar och Dependabot får inga hemligheter och ingen OIDC-token, så de når aldrig jobbet. Jobbet:

1. Distribuerar pull-begärans kod som en **tillfällig agent** med namnet `<agent>-pr<number>-<run id>`, genom att ge tjänsten ett nytt namn i runnerns kopia av `azure.yaml`. Varje pull-begäran testar sin egen kod och rör aldrig den riktiga agenten.
2. Röktestar den tillfälliga agenten. Fem billiga förfrågningar bekräftar att distributionen fungerar innan utvärderingen förbrukar domartoken.
3. Registrerar utvärderingen med ett namn som är unikt för körningen, startar den och väntar:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Skapar en **evidens-** artefakt med `evals/evidence.jq`, skriver en sammanfattningstabell till jobbet och underkänner kontrollen om grinden misslyckades.
5. Raderar alltid, även vid fel eller avbruten körning, utvärderingen och den tillfälliga agenten:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Så fungerar godkännandegraden

`--fail-on "pass-rate=0.8"` dividerar antalet godkända rader med det totala antalet rader. Misslyckade, felaktiga och överhoppade rader räknas alla mot körningen, så en trasig rad kostar lika mycket som ett felaktigt svar.

Definitionen i `evals/azure.eval.yaml` använder den inbyggda `builtin.relevance` utvärderaren, som poängsätter varje svar från 1 till 5. En rad godkänns när poängen når utvärderarens tröskelvärde, som är 3 om du inte anger `initializationParameters.threshold`. Repriskörningen bekräftade att ett tröskelvärde per utvärderare respekteras. Domarmodellen hämtas från `MODEL_DEPLOYMENT`, så körningen behöver ingen annan distribution.

Två detaljer tog tid i repriskörningen:

- **Mappa svaret till `{{sample.output_text}}`.** Standardmappningen skickar `sample.output_items`, vilket ger fel på rader där agenten anropade det värdbaserade MCP-verktyget. Felaktiga rader räknas mot godkännandegraden.
- **Använd utvärderingens namn, inte dess id, vid den första körningen.** `azd ai eval run start` behöver `--eval <name>` och `--path`. En ny runners `create` skapar alltid en ny utvärderingsgrupp, vilket är anledningen till att varje körning får ett eget namn och raderar gruppen.

### Avslutningskoder

Learn säger att kommandot avslutas med 1 vid både kvalitetsbrist och driftsfel. I repriskörningen avslutades azd 1.40.2 med `azure.ai.evaluations` 1.0.0-beta.2 med **2** vid kvalitetsbrist och **1** vid ett driftsfel. Arbetsflödet behandlar alla avslutningskoder som inte är noll som fel, så det är inte beroende av skillnaden. Dina egna skript bör göra likadant.

### Vad evidensen innehåller

Råexporten innehåller agentens fullständiga svar, en rapportlänk och ett användarnamn, så arbetsflödet laddar aldrig upp den. `evals/evidence.jq` kopierar endast en tillåtelselista: grindinställningarna, körstatus och antal, tokenanvändning samt för varje rad frågan, agentversionen, utvärderaren, poängen, tröskelvärdet, etiketten och en bedömarorsak som kapas till 300 tecken. Orsaken kan citera några ord ur svaret, så behandla artefakten som känslig. Den sparas i 14 dagar. Råfilerna tas bort i rensningssteget.

### Kör grinden själv

Innan du litar på CI kör du grinden mot din driftsatta agent. `evals/azure.eval.yaml` mål `dev-onboarding`.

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

Ta `<run-id>` från utdata för `run start` agenten. Skicka grindens slutkod till `--arg gate_exit`. `export.json` innehåller fullständiga svar och en rapportlänk, så den ignoreras av Git. Ta bort den när du är klar. I PowerShell ersätter du `"$FOUNDRY_PROJECT_ENDPOINT"` med `$env:FOUNDRY_PROJECT_ENDPOINT` och använder `cd lesson-13-agent-cicd\evals`.

### Alternativ (Beta)

Learn beskriver också `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), som tar agent-ID:n som `name:version`. Den är **Beta**, en rörlig tagg, och den här lektionen körde den inte. Om du använder den fäster du den vid en granskad incheckning, precis som alla andra åtgärder här.

### En anmärkning om Evals API

OpenAI Python SDK visar ett meddelande om att OpenAI-plattformens Evals API är föråldrat och stängs ned den 30 november 2026. Utvärderingskörningarna för den här lektionen lyckades ändå den 10 december 2026, och Learn-sidorna för `azd ai eval` och GitHub Action, som kontrollerades den dagen, nämner inte att API:et är föråldrat. Den här lektionen använder `azd ai eval`, den metod som Learn dokumenterar för pipelines. Läs om Learn-sidorna igen under [Källor](#sources) innan du bygger vidare på det, och håll utkik efter ändringar.

## Grenbeskydd

Skydda `main` under **Inställningar** > **Branches** (eller en regeluppsättning):

- Kräv en pull-begäran före sammanslagning och kräva godkännande från Code Owners. Lägg till en `CODEOWNERS` post för `.github/workflows/` så att ändringar i arbetsflödet måste granskas av dem som ansvarar för pipelinen.
- Kräv statuskontrollerna **Offlinekontroller** och **Utvärdera pull-begärans agent**.
- Kräv att grenar är uppdaterade innan de slås samman.
- Blockera tvångspushningar och borttagningar.

Ett obligatoriskt jobb som **hoppas över** rapporteras som `Success` och blockerar inte sammanslagningen. Därför kommer pull-begäranden från förgreningar, utkast till pull-begäranden och ett ej inställt `AGENT_EVAL_ENABLED` igenom den aktiva grinden. För bidrag från förgreningar granskar du ändringen och pushar sedan grenen till ditt arkiv så att pull-begäran kommer från samma arkiv och grinden körs. Behandla ett saknat `AGENT_EVAL_ENABLED` som en avstängd grind, inte som en godkänd.

## Kostnadskontroll

| Åtgärd | Så används den i mallarna |
| --- | --- |
| Sökvägsfilter | Båda arbetsflödena körs endast när agenten, utvärderingen, röktesterna eller arbetsflödesfilen ändras. |
| Samtidighet | Utvärderingen avbryter en äldre körning för samma pull-begäran. Distributionsjobben köas i stället, så en distribution avbryts aldrig halvvägs. |
| Regler för att hoppa över | Utkast till pull-begäranden, pull-begäranden från förgreningar och pull-begäranden från Dependabot startar aldrig det aktiva jobbet. |
| En omkopplare | Det aktiva jobbet är avstängt tills `AGENT_EVAL_ENABLED` är `true`. |
| En radgräns | `MAX_ROWS` (25) misslyckas med offlinejobbet innan några token förbrukas. |
| Små datamängder | En utvärdering med fem rader använde cirka 10 till 12 tusen bedömartoken och tog 50 till 75 sekunder. |

Bedömaranrop räknas mot distributionens token per minut-kvot, så två pull-begäranden som utvärderas samtidigt kan få HTTP 429 på en liten distribution. Använd en separat distribution för CI om det händer. Om en körmiljö avslutas innan rensningssteget blir den tillfälliga agenten och utvärderingen kvar. Rensa bort rester då och då: agenterna heter `<agent>-pr<number>-<run id>`, utvärderingarna `pr<number>-<run id>-<attempt>`. Om du tar bort en utvärdering tas inte datamängden som den läste bort: när kommandona i den här lektionen kördes igen fanns datamängder med namnen `eval-data-<timestamp>` vars rader matchade `evals/dataset.jsonl` fortfarande kvar i projektet, så rensa bort dem också (se [Rensa](#clean-up)). Kör inte om grindar för pull-begäranden enligt ett schema. Kontinuerlig utvärdering av produktion är [Lektion 12](../lesson-12-production-monitoring/README.md).

## Återställ

`rollback.md` är körhandboken. Kort sagt: en återställning är en routningsändring, inte en ny distribution. Peka slutpunkten mot den senast fungerande versionen med `azd ai agent endpoint update`och verifiera sedan vilken version som svarar. Ta inte bort den felaktiga versionen förhastat. Learn är tydliga med att borttagning inte är en återställning.

## Gör pipelinen säkrare

| Metod | Varför |
| --- | --- |
| Fäst varje åtgärd vid ett fullständigt inchecknings-SHA, med versionen i en avslutande kommentar | Taggar ändras. En komprometterad tagg körs i din pipeline med dina behörigheter. |
| Låt Dependabot uppdatera fästningarna | Se kodsnutten nedan. Den uppdaterar både SHA-värdet och kommentaren. |
| Aktivera arkivpolicyn som kräver inchecknings-SHA-värden med full längd för åtgärder | Plattformen avvisar då åtgärder som inte är fästa, i stället för att förlita sig på granskning. |
| `permissions: {}` högst upp och sedan per jobb | Ett jobb får inget som det inte har begärt. `id-token: write` förekommer endast i jobb som loggar in på Azure. |
| `persist-credentials: false` vid utcheckning | Jobbets token lämnas inte kvar i det utcheckade arkivet. |
| Använd aldrig `pull_request_target` med kod från pull-begäran | Den körs med hemligheter. De här mallarna använder `pull_request`. |
| Placera aldrig `${{ github.event.* }}` text i `run:` | Obetrodda titlar och grennamn blir skalkod. Skicka dem genom `env:`. |
| Skriv inte ut `azd env get-values` eller rå `azd ai agent show` utdata | De innehåller ID:n och slutpunkter. Skriv endast ut de två fält du behöver. |
| Förvara inte ID:n i stegets `env:` block som du inte kan dölja | GitHub skriver ut stegets `env:` värden högst upp i loggen, så mallarna skickar körnings-ID:n via filer i `$RUNNER_TEMP`. |
| Granska ändringar i `.github/workflows/` via Code Owners | En pull-begäran från samma arkiv kan ändra arbetsflödet som får Azure-åtkomst. Godkännandet i `evaluation` miljön är den andra kontrollen. |

Dependabot läser endast arbetsflöden under `.github/workflows/`, så kopiera mallarna först. Spara detta som `.github/dependabot.yml`:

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
| `azure/login` kan inte hämta en ID-token | Jobbet saknar `id-token: write`. | Lägg endast till behörigheten för det jobbet. |
| `azd deploy` eller `azd ai agent delete` misslyckas med ett auktoriseringsfel (vanligtvis HTTP 403) | Identiteten saknar Foundry User eller Contributor i projektet. | Tilldela båda rollerna på projektnivå. |
| `azd ai agent show` misslyckas i en ny azd-miljö | `show` läser värden som `azd deploy` skriver till azd-miljön, och en ny körmiljö har ännu inga värden. | Kör `show` efter `azd deploy` i samma jobb. `azd ai agent endpoint show` fungerar i en ny miljö. |
| `azd ai agent doctor` (utan `--local-only`) misslyckas på **Driftsatta agenter är aktiva** | Agenten har ännu inte distribuerats till det projektet. | Kör `azd deploy`. Pipelinen använder endast `--local-only` före distributionen. |
| ”Avbryt om en nyare incheckning har landat” | Du godkände eller körde om en äldre körning. | Godkänn den senaste körningen. En återställning är en ny fästning, inte en omkörning ([rollback.md](rollback.md)). |
| Ett röktest misslyckas i `contains_any` | Antingen finns det en verklig regression eller så har formuleringen ändrats. | Läs svaret i jobbloggen och kör samma testfall från din dator ([steg 2](#step-2-replay-the-smoke-cases)), åtgärda sedan instruktionerna eller utöka de godkända orden. |
| Utvärderingen har `errored` rader | Standardmappningen av svar ger fel för rader med verktygsanrop. | Mappa `response` till `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` misslyckas | Den första körningen behöver utvärderingens namn och `--path`. | Skicka namnet, precis som arbetsflödet gör. |
| Grindsteget avslutas med 2 | En kvalitetsöverträdelse (se [Slutkoder](#exit-codes)). | Läs jobbsammanfattningens tabell och åtgärda sedan agenten eller tröskelvärdet. |
| `azd ai eval` varnar om att tilläggstillståndet inte kunde läsas | `delete` kördes utanför ett azd-projekt. Varningen är ofarlig. | Ignorera den. Kontrollera att utvärderingen har tagits bort. |
| Utvärderingen får HTTP 429 | Bedömarens distributionskvot är förbrukad. | Vänta och kör igen, höj kvoten eller använd en separat distribution för CI. |
| ”Inga tester/test_*.py”-fel | Agenten har inga enhetstester. | Lägg till tester. En pipeline utan tester kontrollerar ingenting. |
| Kvarlämnade agenter med namnet `<agent>-pr<number>-<run id>` | Rensningssteget kördes inte. | Ta bort dem i Foundry-portalen. |

## Rensa

Om du byggde en riktig pipeline för övning tar du bort det du skapade:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Det första kommandot tar bort agenten som `dev-onboarding` tjänsten i `azure.yaml` beskriver, med alla dess versioner. Kör det i agentmappen: azd slår upp tjänstens namn i `azure.yaml`, så avvisas ett agentnamn som skiljer sig från tjänstens namn. Lägg till `--version <number>` för att ta bort en version. `azd ai eval delete` tar bort utvärderingen och dess körningar, inte datamängden som den läste. Datamängder med namnen `eval-data-<timestamp>` vars rader matchar din `evals/dataset.jsonl` blir kvar i projektet, så lista och ta bort dem också. Kommandona för datamängder kommer från det separata Beta `azure.ai.dataset` tillägget, och [Lektion 9](../lesson-9-agent-optimizer/README.md#clean-up) visar hur du installerar det, vilka kommandon som finns och varför du bör kontrollera datamängdens rader innan du tar bort den med ett prefix. Ta sedan bort miljöerna under **Inställningar** > **Miljöer** och `AGENT_EVAL_ENABLED` variabeln och ta bort de kopierade arbetsflödena. Om du tar bort appregistreringen tas dess federerade autentiseringsuppgifter bort.

## Vad som har validerats

Kontrollerat den 10 december 2026 med azd 1.40.2, `azure.ai.agents` 1.3.1 och `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Kör live** mot ett tillfälligt Microsoft Foundry-projekt genom att manuellt köra kommandona från arbetsflödena med en utvecklaridentitet:

- Användning av Lektion 4:s `azure.yaml` i en tillfällig mapp med `azd ai agent init --template`, sedan `azd deploy --no-prompt`.
- De fem röktesterna (5 av 5 godkända), både via körarskriptet i [Steg 2](#step-2-replay-the-smoke-cases) och som den vanliga begäran i [`rollback.md`](rollback.md), i bash och PowerShell.
- Fästa slutpunkten vid en version, distribuera en ny version, befordra den, kontrollera vilken version som används via `agent_reference.version`, återställa och `azd ai agent delete --version`.
- Ändringen av `.agentignore` : Lektion 4:s egen `.agentignore`, `azd package` placerar `azure.yaml` i kodpaketet. När `azure.yaml` uteslöts skapades ingen ny version när versionsväljaren ändrades och `azd deploy --no-prompt` kördes igen.
- Utvärderingsgrinden: `create`, `run start`, `run show --wait --fail-on`, `run output export`, och `delete`, inklusive evidensfiltret, ett tröskelvärde per utvärderare och slutkoderna.
- Flödet med en tillfällig agent per pull-begäran, inklusive rensning.
- `azd ai agent doctor --local-only` (7 godkända, 0 misslyckade, 8 överhoppade).

**Kontrollerat offline:** `tests/test_agent_cicd.py` parsar båda arbetsflödena och kontrollerar fästena, behörigheterna, utlösarna, röktesterna, utvärderingsfilerna, evidensfiltret samt kommandona och flaggorna i den här README-filen. `actionlint` 1.7.12 rapporterade inga problem med någon av mallarna i ShellCheck.

**Kördes inte:**

- En arbetsflödeskörning på GitHub-hostade runners, så miljögodkännanden, OIDC-inloggning från en runner, samtidighetsbeteende medan ett jobb väntar på godkännande och uppladdning av artefakter har inte testats.
- `azd pipeline config` och `az ad app federated-credential create`. Beskrivningarna hämtas från hjälptexten och azd-källkoden.
- Den `microsoft/ai-agent-evals` åtgärden.
- Den minsta uppsättningen Azure-roller. Repriseringen använde en utvecklaridentitet.
- Om borttagning av en agent även tar bort dess Entra-agentidentitet.
- Separata staging- och produktionsprojekt. Repriseringen använde ett projekt för båda stegen.

## Källor

- [Konfigurera CI/CD för värdbaserade agenter med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (förhandsversion)
- [Konfigurera CI/CD för en värdbaserad agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Så här kör du en utvärdering i GitHub Actions](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (förhandsversion)
- [Kör agentutvärderingar med azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (förhandsversion)
- [Översikt över Microsoft Foundry-utvärderingstillägget](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Befordra värdbaserade agenter till produktion med Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Hantera värdbaserade agenter](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Agenternas utvecklingslivscykel i Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Värdbaserade agenter i Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Schema för modellpensionering](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autentisera till Azure från GitHub Actions med OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Utforska Azure Developer CLI-stöd för CI/CD-pipelines](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Versionsinformation för azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Om säkerhetshärdning med OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Hantera miljöer för distribution](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referens för säker användning](https://docs.github.com/en/actions/reference/security/secure-use)
- [Håll dina åtgärder uppdaterade med Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Använda villkor för att styra jobbkörning](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) och [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Nästa steg

- Övervaka agenten efter lanseringen: [Lektion 12: produktionsövervakning](../lesson-12-production-monitoring/README.md).
- Förbättra agenten utifrån dess spårningar inför nästa lansering: [Lektion 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Kör schemalagda uppgifter mot agenten: [Lektion 10: rutiner](../lesson-10-routines/README.md).
- Ge agenten minne och färdigheter: [Lektion 14: minne och färdigheter](../lesson-14-memory-and-skills/README.md).
- Gå igenom själva distributionen igen: [Lektion 4](../lesson-4-agentdeployment/README.md) och [Lektion 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->