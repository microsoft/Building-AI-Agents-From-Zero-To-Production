# Lekce 13: Nasazení agentů pomocí CI/CD/CD

V lekcích 4 a 5 jste agenta Developer Onboarding nasadili ručně pomocí `azd deploy`. To funguje pro první vydání. Pro desáté už ne: nikdo si nepamatuje, která verze je právě nasazená, nikdo znovu nespouští kontroly a změna promptu s chybou se dostane k uživatelům dřív, než si jí někdo všimne.

V této lekci kolem stejného agenta vytvoříte pipeline. Vyhodnotí se každý požadavek na sloučení. Každé sloučení se sestaví, otestuje, nasadí do přípravného prostředí, ověří smoke testem a do produkce se nasadí až po schválení člověkem. Získáte dva připravené pracovní postupy GitHub Actions, soubor smoke testů, které můžete spustit znovu na svém notebooku, menší vyhodnocení a pokyny pro návrat k předchozí verzi.

> **Stav:** ověřeno 10. prosince 2026. Rozšíření `azd ai eval` příkazu (rozšíření `azure.ai.evaluations` 1.0.0-beta.2) a akce GitHub `microsoft/ai-agent-evals` jsou ve verzi **Beta**, a části pokynů Learn pro CI/CD u hostovaných agentů jsou označené jako **(preview)**. Příkazy a výstupy se mohou změnit. Stránky Learn jsou uvedeny v části [Zdroje](#sources).

> **Co bylo ověřeno:** offline testy v `tests/test_agent_cicd.py` a `actionlint` kontrolují obě šablony pracovních postupů. Příkazy, které pracovní postupy spouštějí, byly ručně znovu provedeny v dočasném projektu Microsoft Foundry s azd 1.40.2 a `azure.ai.agents` 1.3.1. **Nebyl spuštěn žádný pracovní postup hostovaný na GitHubu a `azd pipeline config` nebyl spuštěn.** Úplný seznam najdete v části [Co bylo ověřeno](#what-is-validated).

## Cíle výuky

Po absolvování této lekce dokážete:

- Vysvětlit, jak se doručování agenta liší od doručování běžné aplikace.
- Nastavit bezheslové přihlašování z GitHubu do Azure (OIDC), a přesně vědět, co `azd pipeline config` vytvoří.
- Podmínit sloučení požadavků na změnu úspěšnou mírou průchodu vyhodnocením pomocí `azd ai eval`.
- Nasadit do přípravného prostředí, provést smoke test a po schválení nasadit do produkce, aniž by se provoz směroval na neotestovanou verzi.
- Vrátit se zpět nasměrováním koncového bodu na známou funkční verzi.
- Udržovat nízké náklady pipeline, zajistit její bezpečnost pro požadavky na změnu z forku a posílit ochranu před útoky na dodavatelský řetězec.

## Předpoklady

| Potřebujete | Proč |
| --- | --- |
| Hostovaného agenta z lekce 4, alespoň jednou nasazeného | Pipeline nasazuje `lesson-4-agentdeployment/hosted-agent`. |
| [Lekce 3](../lesson-3-agent-evals/README.md) (vyhodnocení) | Brána znovu využívá princip evaluátorů hodnocených posuzovacím modelem. |
| Repozitář GitHubu, který můžete spravovat, s prostředími | Prostředí obsahují schválení a proměnné pro jednotlivé fáze. V rámci tarifu GitHub Free jsou prostředí dostupná pouze pro veřejné repozitáře. |
| Azure Developer CLI (`azd`) verzi 1.40.2 nebo novější | Šablony jsou připnuté na verzi 1.40.2. |
| rozšíření `azure.ai.agents` rozšíření (1.3.1) | Nainstalujte ho pomocí `azd extension install azure.ai.agents --version 1.3.1`. |
| rozšíření `azure.ai.evaluations` rozšíření (**Beta**, 1.0.0-beta.2) | Nainstalujte ho pomocí `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Balíček rozšíření ho neobsahuje, takže ho nainstalujte výslovně. `microsoft.foundry` Balíček rozšíření ho neobsahuje, takže ho nainstalujte výslovně. |
| Python 3.13 | Testy agenta z lekce 4 se v CI spouštějí v Pythonu 3.13. |
| GitHub CLI (`gh`) | Nastavuje proměnné a ověřuje připnutí akcí. |
| `jq` a `yq` (volitelné) | Zopakujte kroky pracovního postupu na svém počítači. Šablony využívají kopie, které jsou už k dispozici na hostovaných běhových prostředích GitHubu. |
| Oprávnění k vytvoření registrace aplikace Microsoft Entra a přiřazení rolí v projektu Foundry | OIDC potřebuje pro pipeline identitu. Pokud ji nemůžete vytvořit, požádejte správce. |

Šablony načítají název nasazení modelu z proměnné `MODEL_DEPLOYMENT` a kurz používá `gpt-5.1` pro chat a pro posuzovací model vyhodnocení. Modely se vyřazují podle zveřejněného plánu, proto si před výběrem nasazení pro pipeline, která poběží celé měsíce, ověřte [plán vyřazování modelů](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) .

## Jak se doručování agenta liší od doručování aplikace

Pipeline agenta má stejné fáze jako každá jiná: sestavení, testování, nasazení a vydání. Mění se to, co lze od jednotlivých fází očekávat.

| Oblast | Pipeline běžné aplikace | Pipeline agenta |
| --- | --- | --- |
| Co znamená úspěšný test | Stejný vstup, stejný výstup. Ověřujete shodu. | Stejný prompt pokaždé vytvoří jiné znění. **Případy smoke testů** ověřují volné podřetězce bez rozlišení velikosti písmen, aby prokázaly, že agent funguje a drží se své role. Vyhodnocení **vyhodnocení** měří kvalitu: posuzovací model hodnotí odpovědi na datové sadě a bránou je míra úspěšnosti, nikoli „všechno zelené“. |
| Co se mění bez potvrzení změny | Téměř nic: závislosti jsou uzamčené. | Nasazení modelu (končí platnost, mění se kvóta), koncové body nástrojů a obsah vektorového úložiště. Stejné potvrzení změny se příští týden může chovat jinak, proto kontroly spouštějte také podle plánu ([Lekce 12](../lesson-12-production-monitoring/README.md)). |
| Nasazení a vydání | Nasazení je zároveň vydáním. | `azd deploy` vytvoří novou neměnnou verzi agenta **verzi**. Koncový bod agenta obsluhuje nejnovější verzi, pokud ji nepřipnete. Vydání je tedy změnou směrování, proto nejprve připněte produkční verzi. |
| Návrat k předchozí verzi | Znovu nasadit staré sestavení. | Nasměrovat koncový bod na starší verzi. Verze zůstávají, dokud je nesmažete, a čísla verzí se nikdy znovu nepoužijí. |
| Identity | Jedna identita nasazení. | Identita pipeline nasazuje. Vlastní identita každého agenta volá modely a nástroje za běhu. Každé identitě přidělte jen potřebné role. |
| Prostředí | Často jedna aplikace s několika sloty. | Learn doporučuje jeden projekt Foundry pro každé prostředí. |
| Náklady na spuštění testů | Minuty procesoru. | Také tokeny modelu. Pět řádků vyhodnocení spotřebovalo přibližně 10 až 12 tisíc tokenů posuzovacího modelu a při opakovaném spuštění pro tuto lekci trvalo asi minutu. |

## Co tato lekce obsahuje

| Cesta | Co to je |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push do `main`: sestavení a testování, nasazení do přípravného prostředí, smoke test a poté nasazení do produkce po schválení. |
| `workflows/evaluate-agent.yml` | Brána pro požadavky na změnu: offline kontroly pro všechny, živé vyhodnocení u požadavků na změnu z téhož repozitáře. |
| `smoke-cases.json` | Pět opakovatelných smoke testů ve formátu, který používá smoke workflow kurzu. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definice vyhodnocení a její datová sada o pěti řádcích. |
| `evals/evidence.jq` | Sestaví artefakt s důkazy z povoleného seznamu, takže odpovědi agenta nikdy neopustí běh. |
| `rollback.md` | Pokyny pro návrat k předchozí verzi. |

Pracovní postupy jsou v této složce, nikoli v `.github/workflows/`, takže se v repozitáři kurzu nikdy nespustí. Chcete-li je použít, zkopírujte je do vlastního repozitáře ([krok 5](#step-5-copy-and-adapt-the-templates)).

## Přehled pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Brána | Kde | Pipeline se zastaví, když |
| --- | --- | --- |
| Jednotkové testy | `build-test`, `offline-checks` | Selže některý test agenta nebo agent nemá žádné testy. |
| `azd ai agent doctor --local-only` | `build-test` | Definice projektu nebo soubory balíčku jsou poškozené. Není potřeba přihlášení k Azure. |
| Případy smoke testů | `deploy-staging`, `promote-production` | Nasazená verze neodpovídá nebo překračuje svou roli. |
| Míra úspěšnosti vyhodnocení | `live-eval` | Uspěje méně než 80 procent řádků. |
| Schválení prostředí | `evaluation`, `production` | Požadovaný kontrolor neschválil změnu. |
| Kontrola obsluhované verze | `promote-production` | Koncový bod neobsluhuje právě nasazenou verzi. |

## Krok 1: Spusťte kontroly na svém počítači

Spusťte to, co spouští úloha `build-test` , abyste se nenechali červenou pipeline zaskočit.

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

Potom spusťte offline kontrolu projektu. Není potřeba se přihlašovat: zástupné hodnoty zastupují projekt Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Příkaz skončí s kódem 0, pokud alespoň jedna kontrola prošla a žádná neselhala, s kódem 1, pokud některá kontrola selhala, a s kódem 2, pokud byly přeskočeny všechny kontroly. `azd env new` nastaví nové prostředí jako výchozí, takže po dokončení smažte složku `.azure/offline` a spusťte `azd env select <your-environment>` , abyste se vrátili do vlastního prostředí.

## Krok 2: Zopakujte případy smoke testů

`smoke-cases.json` má stejný formát jako soubor používaný smoke workflow kurzu. Každý případ odešle prompt do koncového bodu Responses agenta a zkontroluje odpověď:

| Ověření | Význam |
| --- | --- |
| `status` | Stavový kód HTTP se musí shodovat. |
| `contains_any` | Musí se objevit alespoň jedno ze slov. |
| `contains_all` | Musí se objevit všechna slova. |
| `contains_none` | Nesmí se objevit žádné z uvedených slov. |

Při porovnávání se nerozlišují malá a velká písmena, takže změna formulace odpovědi agenta nevadí. `save_response_id_as` a `use_previous_response_id` propojí dva tahy, čímž `threading-turn-2` ověřuje, že si agent pamatuje, co jste řekli.

Smoke testů používejte jen pár a udržujte je levné. Prokazují, že agent funguje a drží se své role. Kvalitu posuzuje vyhodnocení.

Pipeline tyto případy spouští pomocí akce `JFolberth/ai-smoketest` . Stejný spouštěcí skript můžete spustit i na svém notebooku, připnutý ke stejnému potvrzení změny. Nejprve agenta nasaďte a zjistěte vytvořenou verzi:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Výstup `show` obsahuje ID, proto načtěte jen pole, která potřebujete: `name`, `version` a `status`.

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

Nahraďte `--agent-version 1` nahlášenou verzí `show` . Pokud chcete otestovat verzi obsluhovanou koncovým bodem, příznak vynechte. Nastavte `FOUNDRY_PROJECT_ENDPOINT` na `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Až skončíte, smažte `smoke-tests.py` . Jde o staženou kopii, nikoli součást lekce.

## Krok 3: Umožněte GitHubu přihlášení k Azure bez tajného klíče

OpenID Connect (OIDC) umožňuje pracovnímu postupu vyměnit krátkodobý token GitHubu za token Azure. Nemusíte ukládat žádné heslo. Azure důvěřuje **federovaným přihlašovacím údajům** , které určují, že tokeny z tohoto repozitáře s tímto subjektem mohou jednat jako tato aplikace. Akce `azure/login` provede výměnu. `azd config set auth.useAzCliAuth true` pak zajistí, aby azd znovu použilo tuto relaci Azure CLI.

Identitu můžete vytvořit dvěma způsoby:

| | `azd pipeline config` | Ruční (portál nebo `az`) |
| --- | --- | --- |
| Náročnost | Jeden interaktivní příkaz. | Více kroků. |
| Role | Ve výchozím nastavení přiřadí role Contributor a User Access Administrator. `--principal-role` mění role. | Přidělíte role uvedené v Learn: **Foundry User** a **Contributor** v projektu Foundry. |
| Federované přihlašovací údaje | Pouze subjekty pro větve a požadavky na změnu. | Jeden pro každý používaný subjekt, včetně prostředí. |
| Proměnné | Zapíše proměnné repozitáře. | Zapíšete je sami. |
| Vhodné pro | Učení v sandboxovém předplatném. | Sdílená a produkční předplatná. |

### Co `azd pipeline config` dělá

`azd pipeline config` je interaktivní. Nelze ho spustit s `--no-prompt`, ani když azd v CI samo zapne režim bez výzev. Protože mění tenanta, tato lekce **ne** ho spustila. Níže uvedený popis vychází z nápovědy příkazu a zdrojového kódu azd 1.40.2.

```bash
azd pipeline config
```

Příkaz:

1. Vytvoří nebo znovu použije (`--principal-id`, `--principal-name`)registraci aplikace Microsoft Entra a instanční objekt.
2. Přiřadí mu role. Ve výchozím nastavení jde o role Contributor a User Access Administrator v rámci vašeho předplatného, což je mnohem víc, než nasazovací pipeline potřebuje.
3. Přidá federované přihlašovací údaje s vystavitelem `https://token.actions.githubusercontent.com` a cílovou skupinou `api://AzureADTokenExchange`. Subjekty jsou `repo:<owner>/<repo>:pull_request`, vaše aktuální větev a `main`.
4. Nastaví proměnné **repozitáře**, , nikoli tajné klíče: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` a `AZURE_CLIENT_ID`. Tato ID nejsou přihlašovací údaje. Tajné klíče pocházejí pouze z `pipeline.secrets` v `azure.yaml`.
5. Přidá výchozí `.github/workflows/azure-dev.yml` , pokud ho repozitář ještě nemá. Není připnutý a obsahuje kořenovou položku `id-token: write`, proto místo něj použijte šablony z této lekce.

Vůbec **nevytváří** federované přihlašovací údaje pro prostředí GitHubu. Pokud jste použili starší verzi azd a vaše parametry Bicep nebo Terraform obsahují uvozovky, zpětná lomítka nebo nové řádky, spusťte příkaz znovu po aktualizaci na azd 1.40.2, protože tato verze změnila způsob ukládání těchto hodnot (viz poznámky k vydání v [Zdroje](#sources)).

Nepoužívejte `--auth-type client-credentials` pro tento kanál. Vytváří dlouhodobě platné tajemství, kterému se OIDC právě vyhýbá.

### Přidejte přihlašovací údaje prostředí

Úloha, která deklaruje `environment:` získá předmět OIDC `repo:<owner>/<repo>:environment:<name>`. Každé ze tří prostředí v šablonách potřebuje vlastní federované přihlašovací údaje:

| Úloha | Prostředí | Předmět |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Uložte to jako `credential-production.json`, potom zopakujte postup pro zbývající dvě prostředí s jejich vlastními názvy a předměty. Tento krok nebyl pro lekci spuštěn:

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

Potom identitě udělte role, které Learn uvádí pro nasazení kódu, **Foundry User** a **Contributor**, v cílovém projektu Foundry. Přiřazení omezte na projekt, ne na předplatné. Nasazení kontejnerů vyžadují další role Azure Container Registry. Pro produkci použijte samostatný projekt Foundry a ideálně i samostatnou identitu.

## Krok 4: Vytvoření prostředí a proměnných

Vytvořte prostředí v části **Nastavení** > **Prostředí**:

| Prostředí | Používá je | Ochrana |
| --- | --- | --- |
| `evaluation` | Živé vyhodnocení žádosti o začlenění | Požadovaní schvalovatelé. Žádost o začlenění ze stejného úložiště může upravit soubor workflow, takže toto schválení brání tomu, aby se k Azure dostal nezkontrolovaný kód. |
| `staging` | Nasazení do přípravného prostředí | Větve pro nasazení: `main` pouze. |
| `production` | Povýšení do produkce | Požadovaní schvalovatelé (až šest), **Zabránit vlastnímu schválení**, větve pro nasazení: `main` pouze. |

Hodnota `environment:` úlohy určuje, které proměnné a tajné údaje prostředí načítá. Tajné údaje prostředí se úloze zpřístupní až po schválení. Proto šablony načítají hodnoty Foundry z jednotlivých prostředí. Jedinou výjimkou je `AGENT_EVAL_ENABLED`: hodnota `live-eval` úlohy `if:` se vyhodnocuje dříve, než je známo její prostředí, takže tento přepínač musí být **proměnnou** úložiště.

Přidejte tyto proměnné do **každého** prostředí a použijte pro ně vlastní hodnoty daného prostředí. Použijte `gh variable set` nebo stránku nastavení:

| Název | Hodnota |
| --- | --- |
| `AZURE_CLIENT_ID` | aplikace (klientské) ID. |
| `AZURE_TENANT_ID` | ID vašeho tenanta Entra. |
| `AZURE_SUBSCRIPTION_ID` | Předplatné, ve kterém se nachází projekt Foundry. |
| `AZURE_LOCATION` | Oblast projektu, například `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID prostředku Azure projektu, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | název nasazení modelu v projektu, například `gpt-5.1`. |
| `VECTOR_STORE_ID` | Vektorové úložiště, ve kterém agent z lekce 4 vyhledává. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Potom zapněte živé vyhodnocení. Zůstává vypnuté, dokud nenastavíte tuto proměnnou úložiště:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Tajné údaje, nebo proměnné?

| Hodnota | Uložit jako | Proč |
| --- | --- | --- |
| ID klienta, tenanta a předplatného | Proměnná (nebo tajný údaj prostředí, pokud to vaše organizace upřednostňuje) | Identifikují identitu. Nejsou to přihlašovací údaje: o tom, kdo se může přihlásit, rozhoduje předmět federovaných přihlašovacích údajů. Šablony načítají `secrets.X || vars.X`, takže jsou vhodné obě možnosti. |
| Koncový bod Foundry, ID projektu, název modelu | Proměnná | Konfigurace. |
| Hesla, klíče, tajné údaje klienta | Nikde. | OIDC je odstraňuje. Pokud nějaký přidáte, uložte ho jako tajný údaj prostředí a nikdy ho nevypisujte. |

## Krok 5: Zkopírování a úprava šablon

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

Před odesláním změn upravte tyto položky:

| Kde | Co |
| --- | --- |
| `env:` na začátku každého souboru | `AGENT_DIR`, `SERVICE` (název služby v `azure.yaml`), `SMOKE_CASES`a připnuté verze. |
| `paths:` filtry | Filtry nemohou číst `env`, proto změňte i doslovně uvedené cesty. |
| `PASS_RATE`, `MAX_ROWS` | Prahovou hodnotu brány a limit velikosti datové sady v `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` a vlastní datovou sadu. |

Každá akce v šablonách je připnutá na úplný commit SHA a její verze je uvedena v závěrečném komentáři. Každé připnutí si ověřte sami. Příkaz vypíše commit, na který ukazuje značka:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Pro `actions/checkout` na `v7.0.1` vypíše `3d3c42e5aac5ba805825da76410c181273ba90b1`, což je hodnota v šablonách.

## Jak funguje workflow nasazení

`deploy-hosted-agent.yml` se spouští při odeslání změn, které upravují agenta, testovací případy nebo workflow, a také na vyžádání. Jeho proměnné nejvyšší úrovně `main` jsou prázdné. Každá úloha požaduje pouze to, co potřebuje, a pouze dvě úlohy nasazení získají `permissions` přístup. `id-token: write`.

### Sestavení a testování

`build-test` nemá přístup k Azure. Nainstaluje závislosti agenta, spustí jeho jednotkové testy (a skončí chybou, pokud žádné testy nejsou, protože kanál bez testů nic nekontroluje), ověří `smoke-cases.json` pomocí `jq`a potom spustí `azd ai agent doctor --local-only` s náhradními hodnotami.

### Nasazení do přípravného prostředí

`deploy-staging` se spouští v prostředí `staging` postupně, vždy jen jedno (`cancel-in-progress: false`, takže novější běh počká a nepřeruší nasazení uprostřed). Přihlásí se pomocí OIDC a potom:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` běží na novém runneru, takže workflow nastaví všechny hodnoty, které agent `azure.yaml` potřebuje: tenanta, koncový bod a ID projektu, nasazení modelu a vektorové úložiště. Workflow zapíše výstup `show` do souboru v `$RUNNER_TEMP` a vypíše pouze verzi a stav. Stav musí být `active`. Potom se testovací případy spustí přesně proti této verzi.

Než začne nasazovat, workflow ověří, že `azure.yaml` je uvedeno v `.agentignore`agenta. azd balí `azure.yaml` společně s kódem, pokud ho nevyloučíte, a produkční úloha upraví `azure.yaml` v pracovním prostoru runneru. Bez tohoto vyloučení by změna směrování změnila balíček a vytvořila novou verzi.

### Povýšení do produkce

`promote-production` čeká na schvalovatele. Schvalovatel může žádost schválit až několik hodin po odeslání změn, proto úloha začíná kontrolou: pokud `main` obsahuje novější commit než ten, ze kterého byl sestaven tento běh, úloha se zastaví. Schvalte místo něj novější běh. Potom:

1. **Zjistěte aktuální verzi obsluhovanou produkcí.** Nový runner nemá pro agenta žádný stav azd, takže se úloha prostřednictvím rozhraní REST API Foundry zeptá, kterou verzi obsluhuje koncový bod. Odpověď 404 znamená, že jde o první vydání.
2. **Připněte produkci k této verzi.** Koncový bod používá nejnovější verzi, pokud volič neurčuje jinou, a `azd deploy` použije volič v `azure.yaml`. Úloha tedy zapíše do `azure.yaml`pravidlo, které směruje 100 % provozu na aktuální verzi, potom spustí `azd ai agent endpoint update "$SERVICE" --force --no-prompt` a ověří výsledek pomocí `azd ai agent endpoint show "$SERVICE" -o json`. Nová verze se nevytvoří.
3. **Nasaďte kandidáta.** `azd deploy --no-prompt` vytvoří novou verzi. Produkce stále obsluhuje připnutou verzi.
4. **Otestujte kandidáta** v relaci připnuté ke konkrétní verzi. Připnutá relace zůstane u kandidáta, dokud běží jeho výpočet. Po uplynutí doby nečinnosti (ve výchozím nastavení 15 minut) pokračuje relace s verzí koncového bodu.
5. **Povyšte.** Zapište pravidlo, které směruje 100 % provozu na kandidáta, a znovu spusťte `endpoint update` .
6. **Ověřte.** Nový požadavek bez relace musí být obsloužen povýšenou verzí. Odpověď uvádí její verzi v `agent_reference.version`.
7. **Znovu proveďte testovací volání tak, jak je vidí klienti**, bez určení verze.
8. **Vraťte změnu při selhání.** Pokud některý krok po povýšení selže, úloha znovu připne předchozí verzi. Kandidáta nikdy neodstraní. Viz [rollback.md](rollback.md).

Důležité jsou tři podrobnosti a při opakování této lekce se potvrdily všechny:

- Volič je doslovný řetězec. azd nerozbalí `${VAR}` uvnitř `agentEndpoint`, takže úloha upraví soubor v pracovním prostoru runneru. Tato úprava se nikdy neuloží do commitu.
- Volič přijímá jedno pravidlo se 100% podílem. Rozdělení mezi dvě pravidla bylo odmítnuto s kódem HTTP 400, proto šablony směrují veškerý provoz na jednu verzi.
- První vydání nelze řídit bránou. Není k dispozici žádná verze, kterou by šlo připnout, a výchozí volič obsluhuje nejnovější verzi. Stále ho chrání schválení a testovací volání v přípravném prostředí.

## Krok 6: Podmiňte žádosti o začlenění vyhodnocením

`evaluate-agent.yml` má dvě úlohy.

**`offline-checks`** se spouští pro každou žádost o začlenění, včetně žádostí z forku. Spustí testy agenta, ověří testovací případy, zkontroluje, zda definice vyhodnocení obsahuje jeden cíl agenta a alespoň jeden evaluátor, a skončí chybou, pokud je datová sada prázdná, obsahuje řádek bez `query`nebo má více než `MAX_ROWS` řádků. Nespotřebovává žádné tokeny.

**`live-eval`** se spustí pouze tehdy, když platí všechny následující podmínky: proměnná úložiště `AGENT_EVAL_ENABLED` je nastavena na `true`, žádost o začlenění pochází ze stejného úložiště, nejde o koncept a jejím autorem není Dependabot. Žádosti o začlenění z forku a od Dependabotu nedostanou žádné tajné údaje ani token OIDC, takže se k této úloze nikdy nedostanou. Úloha:

1. Nasadí kód z žádosti o začlenění jako **dočasného agenta** s názvem `<agent>-pr<number>-<run id>`, když ve vlastní kopii souboru `azure.yaml`runneru nastaví nový název služby. Každá žádost o začlenění testuje vlastní kód a nikdy se nedotkne skutečného agenta.
2. Provede testovací volání dočasného agenta. Pět nenáročných požadavků ověří, že nasazení funguje, než vyhodnocení začne spotřebovávat tokeny hodnotitele.
3. Zaregistruje vyhodnocení pod názvem jedinečným pro daný běh, spustí ho a počká:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Vytvoří artefakt **s důkazy** pomocí `evals/evidence.jq`, zapíše do úlohy souhrnnou tabulku a pokud kontrola neprojde, označí kontrolu jako neúspěšnou.
5. Vždy, i při selhání nebo zrušení, odstraní vyhodnocení a dočasného agenta:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Jak funguje míra úspěšnosti

`--fail-on "pass-rate=0.8"` vydělí počet úspěšných řádků celkovým počtem řádků. Neúspěšné, chybové i přeskočené řádky se započítají proti běhu, takže jeden nefunkční řádek má stejný dopad jako jedna nesprávná odpověď.

Definice v `evals/azure.eval.yaml` používá vestavěný evaluátor `builtin.relevance` , který hodnotí každou odpověď na stupnici od 1 do 5. Řádek projde, pokud jeho skóre dosáhne prahové hodnoty evaluátoru, která je 3, pokud nenastavíte `initializationParameters.threshold`. Opakované spuštění potvrdilo, že se uplatní prahová hodnota pro konkrétní evaluátor. Model hodnotitele pochází z `MODEL_DEPLOYMENT`, takže běh nepotřebuje žádné další nasazení.

Dvě podrobnosti při opakovaném spuštění zdržely práci:

- **Namapujte odpověď na `{{sample.output_text}}`.** Výchozí mapování odesílá `sample.output_items`, což vede k chybě u řádků, v nichž agent zavolal hostovaný nástroj MCP. Chybové řádky se započítávají proti míře úspěšnosti.
- **Při prvním spuštění použijte název vyhodnocení, nikoli jeho ID.** `azd ai eval run start` vyžaduje `--eval <name>` a `--path`. Nový runner vždy `create` vytvoří novou skupinu vyhodnocení, proto má každý běh vlastní název a skupinu odstraní.

### Návratové kódy

Learn uvádí, že příkaz končí kódem 1 při nesplnění požadavků na kvalitu i při provozní chybě. Při opakovaném spuštění azd 1.40.2 s `azure.ai.evaluations` 1.0.0-beta.2 skončilo kódem **2** při nesplnění požadavků na kvalitu a kódem **1** při provozní chybě. Workflow považuje za selhání každý nenulový návratový kód, takže na tomto rozdílu nezávisí. Totéž by měly dělat i vaše vlastní skripty.

### Co obsahují důkazy

Surový export obsahuje úplné odpovědi agenta, odkaz na report a uživatelské jméno, takže ho workflow nikdy nenahrává. `evals/evidence.jq` kopíruje pouze seznam povolených údajů: nastavení brány, stav a počty běhu, využití tokenů a u každého řádku dotaz, verzi agenta, evaluátor, skóre, prahovou hodnotu, štítek a důvod hodnotitele zkrácený na 300 znaků. Důvod může citovat několik slov z odpovědi, proto s artefaktem zacházejte jako s citlivým. Uchovává se 14 dní. Surové soubory se mažou v kroku čištění.

### Spusťte bránu sami

Než začnete CI důvěřovat, spusťte bránu nad nasazeným agentem. `evals/azure.eval.yaml` cíle `dev-onboarding`.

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

Vezměte `<run-id>` z výstupu `run start` a předejte návratový kód brány do `--arg gate_exit`. `export.json` obsahuje úplné odpovědi a odkaz na report, proto je ignorován systémem git. Až skončíte, smažte ho. V PowerShellu nahraďte `"$FOUNDRY_PROJECT_ENDPOINT"` za `$env:FOUNDRY_PROJECT_ENDPOINT` a použijte `cd lesson-13-agent-cicd\evals`.

### Alternativy (Beta)

Learn také popisuje `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), která přijímá ID agentů jako `name:version`. Je ve **verzi Beta**, jde o proměnlivý tag a tato lekce ji nespustila. Pokud se ji rozhodnete použít, připněte ji ke zkontrolovanému commitu stejně jako všechny ostatní akce zde.

### Poznámka k rozhraní Evals API

OpenAI Python SDK zobrazuje upozornění, že rozhraní Evals API platformy OpenAI je zastaralé a bude vypnuto 30. listopadu 2026. Vyhodnocení pro tuto lekci přesto 10. prosince 2026 proběhla úspěšně a stránky Learn pro `azd ai eval` a GitHub Action v ten den o zastarání nic neuváděly. Tato lekce používá `azd ai eval`, cestu, kterou Learn dokumentuje pro pipeline. Než na ní začnete stavět, znovu si přečtěte stránky Learn v části [Zdroje](#sources) a sledujte případné změny.

## Ochrana větví

Chraňte `main` v části **Nastavení** > **Větve** (nebo pomocí sady pravidel):

- Vyžadujte před sloučením žádost o začlenění a schválení od vlastníků kódu. Přidejte záznam `CODEOWNERS` pro `.github/workflows/` , aby změny workflow museli zkontrolovat lidé, kteří za pipeline odpovídají.
- Vyžadujte kontroly stavu **Offline kontroly** a **Vyhodnotit agenta žádosti o začlenění**.
- Před sloučením vyžadujte aktuální větve.
- Blokujte vynucené odesílání a mazání.

Povinná úloha, která je **přeskočena** hlásí stav `Success` a sloučení neblokuje. Tak se kontrolou aktivní brány dostanou žádosti o začlenění z forku, koncepty žádostí o začlenění a případy, kdy není nastaveno `AGENT_EVAL_ENABLED` U příspěvků z forku změnu zkontrolujte a potom odešlete větev do svého úložiště, aby žádost o začlenění pocházela ze stejného úložiště a spustila bránu. Chybějící `AGENT_EVAL_ENABLED` považujte za vypnutou bránu, nikoli za úspěšnou.

## Řízení nákladů

| Opatření | Jak ho šablony používají |
| --- | --- |
| Filtry cest | Obě workflow se spouštějí pouze při změně agenta, vyhodnocení, testovacích případů nebo souboru workflow. |
| Souběh | Vyhodnocení zruší starší běh stejné žádosti o začlenění. Úlohy nasazení se místo toho zařadí do fronty, takže nasazení nebude nikdy přerušeno uprostřed. |
| Pravidla pro přeskočení | Koncepty žádostí o začlenění, žádosti o začlenění z forku a žádosti o začlenění od Dependabotu nikdy nespouštějí aktivní úlohu. |
| Přepínač | Aktivní úloha zůstává vypnutá, dokud není `AGENT_EVAL_ENABLED` nastaveno `true`. |
| Limit počtu řádků | `MAX_ROWS` (25) selže v offline úloze ještě před utracením jakýchkoli tokenů. |
| Malé datové sady | Vyhodnocení s pěti řádky spotřebovalo přibližně 10 až 12 tisíc tokenů hodnotitele a trvalo 50 až 75 sekund. |

Volání hodnotitele se započítávají do kvóty tokenů za minutu nasazení, takže dvě současně vyhodnocované žádosti o začlenění mohou u malého nasazení způsobit chybu HTTP 429. Pokud k tomu dojde, použijte pro CI samostatné nasazení. Pokud runner skončí před krokem čištění, dočasný agent a vyhodnocení zůstanou zachovány. Čas od času odstraňte zbytky: agenti se pojmenovávají `<agent>-pr<number>-<run id>`, vyhodnocení `pr<number>-<run id>-<attempt>`. Smazáním vyhodnocení se nesmaže datová sada, kterou četlo: po opětovném spuštění příkazů z této lekce zůstaly v projektu datové sady pojmenované `eval-data-<timestamp>` odpovídající `evals/dataset.jsonl` zachovávaly, proto odstraňte i tyto (viz [Vyčištění](#clean-up)). Brány žádostí o začlenění nespouštějte opakovaně podle plánu. Průběžné vyhodnocování produkce je [Lekce 12](../lesson-12-production-monitoring/README.md).

## Vrácení změny

`rollback.md` je provozní postup. Stručně: vrácení změny znamená změnu směrování, nikoli opětovné nasazení. Připněte koncový bod k poslední dobré verzi pomocí `azd ai agent endpoint update`a potom ověřte, která verze odpovídá. Špatnou verzi ve spěchu nemažte. Learn výslovně uvádí, že smazání není vrácení změny.

## Zabezpečení pipeline

| Postup | Proč |
| --- | --- |
| Připněte každou akci k úplnému hashi commitu a verzi uveďte v závěrečném komentáři | Tagy se mění. Napadený tag se ve vaší pipeline spustí s vašimi oprávněními. |
| Nechte Dependabot aktualizovat připnutí | Viz úryvek níže. Aktualizuje hash SHA i komentář zároveň. |
| Zapněte zásadu úložiště, která pro akce vyžaduje úplné hashe commitů | Platforma pak odmítne nepřipnutou akci, místo aby se spoléhala na kontrolu. |
| `permissions: {}` nahoře a potom u každé úlohy | Úloha nedostane nic, o co sama nepožádala. `id-token: write` se objeví pouze u úloh, které se přihlašují k Azure. |
| `persist-credentials: false` při checkoutu | Token úlohy nezůstane v naklonovaném úložišti. |
| Nikdy nepoužívejte `pull_request_target` s kódem z žádosti o začlenění | Spustí se s tajnými údaji. Tyto šablony používají `pull_request`. |
| Nikdy nevkládejte `${{ github.event.* }}` text do `run:` | Nedůvěryhodné názvy a názvy větví se mohou stát kódem shellu. Předávejte je přes `env:`. |
| Nevypisujte `azd env get-values` ani nezpracovaný `azd ai agent show` výstup | Obsahují ID a koncové body. Vypište pouze dvě potřebná pole. |
| Nenechávejte ID v blocích kroků `env:` které nelze skrýt | GitHub vypisuje hodnoty `env:` kroku na začátku jeho protokolu, proto šablony předávají ID běhů prostřednictvím souborů v `$RUNNER_TEMP`. |
| Změny v `.github/workflows/` kontrolujte prostřednictvím vlastníků kódu | Žádost o začlenění ze stejného úložiště může upravit workflow, které získává přístup k Azure. Schválení v prostředí je druhou kontrolou. `evaluation` prostředí je druhou kontrolou. |

Dependabot čte workflow pouze v adresáři `.github/workflows/`, proto nejprve zkopírujte šablony. Uložte to jako `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Řešení potíží

| Příznak | Příčina | Oprava |
| --- | --- | --- |
| `azure/login` selže s chybou `AADSTS70021`, nebyl nalezen odpovídající záznam federované identity | Předmět OIDC úlohy nemá federované přihlašovací údaje. Úlohy s `environment:` používají předmět prostředí a `azd pipeline config` je nevytváří. | Přidejte přihlašovací údaje pro `repo:<owner>/<repo>:environment:<name>` ([krok 3](#add-the-environment-credentials)). |
| `azure/login` nemůže získat token ID | Úloze chybí `id-token: write`. | Přidejte oprávnění pouze této úloze. |
| `azd deploy` nebo `azd ai agent delete` selže s chybou autorizace (obvykle HTTP 403) | Identita nemá v projektu roli Foundry User ani Contributor. | Přiřaďte obě role na úrovni projektu. |
| `azd ai agent show` selže v novém prostředí azd | `show` čte hodnoty, které `azd deploy` zapisuje do prostředí azd, a v novém runneru zatím žádné nejsou. | Spusťte `show` po `azd deploy` ve stejné úloze. `azd ai agent endpoint show` funguje v novém prostředí. |
| `azd ai agent doctor` (bez `--local-only`) selže na **Hosted agents jsou aktivní** | Agent ještě nebyl v tomto projektu nasazen. | Spusťte `azd deploy`. Pipeline používá pouze `--local-only` před nasazením. |
| „Zastavit, pokud dorazil novější commit“ | Schválili jste starší běh nebo jste ho spustili znovu. | Schvalte nejnovější běh. Vrácení změny znamená opětovné připnutí, nikoli opětovné spuštění ([rollback.md](rollback.md)). |
| Testovací případ selže v `contains_any` | Buď jde o skutečný regresní problém, nebo se změnilo znění odpovědi. | Přečtěte si odpověď v protokolu úlohy, spusťte stejný případ na svém počítači ([krok 2](#step-2-replay-the-smoke-cases)), potom opravte instrukce nebo rozšiřte hledaná slova. |
| Vyhodnocení má `errored` řádků | Výchozí mapování odpovědí způsobuje chyby u řádků s voláním nástrojů. | Namapujte `response` na `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` selže | První běh potřebuje název vyhodnocení a `--path`. | Předejte název jako ve workflow. |
| Krok brány skončí s kódem 2 | Porušení kvality (viz [Návratové kódy](#exit-codes)). | Přečtěte si souhrnnou tabulku úlohy a potom opravte agenta nebo prahovou hodnotu. |
| `azd ai eval` varuje, že nelze přečíst stav rozšíření | `delete` bylo spuštěno mimo projekt azd. Upozornění je neškodné. | Ignorujte ho. Ověřte, že vyhodnocení bylo odstraněno. |
| Vyhodnocení narazí na chybu HTTP 429 | Kvóta nasazení hodnotitele je vyčerpaná. | Počkejte a spusťte ho znovu, zvyšte kvótu nebo použijte pro CI samostatné nasazení. |
| Chyba „No tests/test_*.py“ | Agent nemá žádné jednotkové testy. | Přidejte testy. Pipeline bez testů nic nehlídá. |
| Zbylí agenti pojmenovaní `<agent>-pr<number>-<run id>` | Krok čištění se nespustil. | Smažte je na portálu Foundry. |

## Vyčištění

Pokud jste si při procvičování vytvořili skutečnou pipeline, odstraňte vytvořené prostředky:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

První příkaz smaže agenta, kterého služba `dev-onboarding` v `azure.yaml` popisuje, včetně všech jeho verzí. Spusťte ho ve složce agenta: azd vyhledá název služby v `azure.yaml`, takže název agenta, který se liší od názvu služby, bude odmítnut. Přidejte `--version <number>` pro smazání jedné verze. `azd ai eval delete` odstraní vyhodnocení a jeho běhy, nikoli datovou sadu, kterou četlo. Datové sady pojmenované `eval-data-<timestamp>` jejichž řádky odpovídají vašemu `evals/dataset.jsonl` zůstávají v projektu, proto je také vypište a smažte. Příkazy pro datové sady pocházejí ze samostatného rozšíření Beta a `azure.ai.dataset` a [Lekce 9](../lesson-9-agent-optimizer/README.md#clean-up) ukazuje, jak ho nainstalovat, jaké příkazy použít a proč před mazáním podle předpony zkontrolovat řádky datové sady. Pak odstraňte prostředí v části **Nastavení** > **Prostředí** a proměnnou `AGENT_EVAL_ENABLED` a odstraňte zkopírovaná workflow. Smazáním registrace aplikace se odstraní její federované přihlašovací údaje.

## Co bylo ověřeno

Ověřeno 10. prosince 2026 pomocí azd 1.40.2, `azure.ai.agents` 1.3.1 a `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Spusťte živé testy** proti dočasnému projektu Microsoft Foundry ručním spuštěním příkazů, které používají workflow, s identitou vývojáře:

- Převzetí `azure.yaml` z Lekce 4 do dočasné složky pomocí `azd ai agent init --template`a potom `azd deploy --no-prompt`.
- Pět testovacích případů (5 z 5 prošlo), jednak skriptem runneru v [Kroku 2](#step-2-replay-the-smoke-cases) a také jako prostý požadavek v [`rollback.md`](rollback.md), v bash i PowerShellu.
- Připnutí koncového bodu k verzi, nasazení nové verze, její povýšení, ověření obsluhované verze přes `agent_reference.version`, vrácení změny a `azd ai agent delete --version`.
- Změna `.agentignore` : vlastní `.agentignore`, `azd package` z Lekce 4 vkládá `azure.yaml` do balíčku kódu. Po vyloučení `azure.yaml` vytvořilo změněné nastavení výběru verze a opětovné spuštění `azd deploy --no-prompt` žádnou novou verzi.
- Brána vyhodnocení: `create`, `run start`, `run show --wait --fail-on`, `run output export`, a `delete`, včetně filtru důkazů, prahové hodnoty pro jednotlivé evaluátory a návratových kódů.
- Postup, kdy se pro každou žádost o začlenění vytvoří dočasný agent a po dokončení se uklidí.
- `azd ai agent doctor --local-only` (7 prošlo, 0 selhalo, 8 přeskočeno).

**Ověřeno offline:** `tests/test_agent_cicd.py` parsuje oba workflowy a kontroluje připnutí verzí, oprávnění, spouštěče, testovací případy, soubory pro vyhodnocení, filtr důkazů i příkazy a příznaky v tomto souboru README. `actionlint` verze 1.7.12 nehlásila v žádné ze šablon žádné problémy při kontrole pomocí ShellCheck.

**Nebylo spuštěno:**

- Spuštění workflow na GitHubu, takže nejsou otestována schválení prostředí, přihlášení pomocí OIDC z runneru, chování souběžných úloh při čekání na schválení ani nahrávání artefaktů.
- `azd pipeline config` a `az ad app federated-credential create`. Jejich popisy vycházejí z textu nápovědy a zdrojového kódu azd.
- Tato `microsoft/ai-agent-evals` akce.
- Minimální sada rolí Azure. Při opakovaném přehrání byla použita identita vývojáře.
- Zda odstraněním agenta dojde také k odstranění jeho identity agenta v Entra.
- Samostatné projekty pro přípravu a produkci. Při opakovaném přehrání byl pro obě fáze použit jeden projekt.

## Zdroje

- [Nastavení CI/CD pro hostované agenty pomocí Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (verze Preview)
- [Nastavení CI/CD pro hostovaného agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Jak spustit vyhodnocení v GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (verze Preview)
- [Spouštění vyhodnocení agentů pomocí CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (verze Preview)
- [Přehled rozšíření Microsoft Foundry evaluations](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Povýšení hostovaných agentů do produkce pomocí Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Správa hostovaných agentů](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Životní cyklus vývoje agenta v Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Hostovaní agenti ve službě Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Harmonogram ukončování podpory modelů](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Ověřování v Azure z GitHub Actions pomocí OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Prozkoumejte podporu Azure Developer CLI pro CI/a CD pipeline](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Poznámky k vydání azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Informace o zabezpečení pomocí OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Správa prostředí pro nasazení](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referenční příručka k zabezpečenému používání](https://docs.github.com/en/actions/reference/security/secure-use)
- [Udržování akcí v aktuálním stavu pomocí Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Řízení spouštění úloh pomocí podmínek](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) a [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Další kroky

- Po vydání sledujte agenta: [Lekce 12: monitorování v produkci](../lesson-12-production-monitoring/README.md).
- Před dalším vydáním vylepšete agenta na základě jeho tras: [Lekce 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Spouštějte naplánované úlohy pro svého agenta: [Lekce 10: rutiny](../lesson-10-routines/README.md).
- Dodejte agentovi paměť a dovednosti: [Lekce 14: paměť a dovednosti](../lesson-14-memory-and-skills/README.md).
- Vraťte se k samotnému nasazení: [Lekce 4](../lesson-4-agentdeployment/README.md) a [Lekce 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->