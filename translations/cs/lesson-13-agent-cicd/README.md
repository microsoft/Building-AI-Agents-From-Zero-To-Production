# Lekce 13: Nasazování agentů pomocí CI/CD/CD

V lekcích 4 a 5 jste agenta Developer Onboarding nasadili ručně pomocí `azd deploy`. To stačí pro první vydání. Při desátém už to nefunguje: nikdo si nepamatuje, která verze běží, nikdo znovu nespustí kontroly a změna promptu, která něco pokazí, se dostane k uživatelům dřív, než si jí někdo všimne.

V této lekci stejnému agentovi nastavíte pipeline. Vyhodnotí se každý pull request. Každé sloučení se sestaví, otestuje, nasadí do přípravného prostředí, podrobí smoke testům a do produkce se nasadí až po schválení člověkem. Získáte dva připravené pracovní postupy GitHub Actions, soubor smoke testů, které můžete znovu spustit na svém notebooku, malé vyhodnocení a postup pro vrácení změn.

> **Stav:** ověřeno 10. prosince 2026. Rozšíření `azd ai eval` příkazového řádku (rozšíření `azure.ai.evaluations` 1.0.0-beta.2) a akce GitHub jsou `microsoft/ai-agent-evals` beta **Beta**, a části pokynů Learn pro CI/CD pro hostované agenty jsou označeny jako **(preview)**. Příkazy a výstupy se mohou změnit. Stránky Learn jsou uvedeny v části [Zdroje](#sources).

> **Co bylo ověřeno:** offline testy v `tests/test_agent_cicd.py` a `actionlint` ověřují obě šablony pracovních postupů. Příkazy, které pracovní postupy spouštějí, byly ručně znovu spuštěny v dočasném projektu Microsoft Foundry s azd 1.40.2 a `azure.ai.agents` 1.3.1. **Neběžel žádný pracovní postup hostovaný na GitHubu a příkaz `azd pipeline config` nebyl spuštěn.** Úplný seznam najdete v části [Co bylo ověřeno](#what-is-validated).

## Cíle výuky

Po absolvování této lekce budete umět:

- Vysvětlit, jak se doručování agenta liší od doručování běžné aplikace.
- Nastavit přihlašování z GitHubu do Azure bez hesla (OIDC), a přesně vědět, co `azd pipeline config` vytvoří.
- Podmínit úspěšným průchodem vyhodnocení slučování pull requestů pomocí `azd ai eval`.
- Nasadit do přípravného prostředí, spustit smoke testy a po schválení nasadit do produkce, aniž by se provoz přesměroval na neotestovanou verzi.
- Vrátit změny přesměrováním koncového bodu na známou funkční verzi.
- Udržet pipeline levnou, bezpečnou pro pull requesty z forknutých repozitářů a odolnou vůči útokům na dodavatelský řetězec.

## Předpoklady

| Budete potřebovat | Proč |
| --- | --- |
| Hostovaného agenta z lekce 4, alespoň jednou nasazeného | Pipeline nasazuje `lesson-4-agentdeployment/hosted-agent`. |
| [lekce 3](../lesson-3-agent-evals/README.md) (vyhodnocení) | Podmínka opětovně využívá myšlenku evaluátorů hodnocených posuzovacím modelem. |
| Repozitář GitHub, ke kterému máte administrátorský přístup, a prostředí | Prostředí obsahují schvalování a proměnné pro jednotlivé fáze. V rámci tarifu GitHub Free jsou prostředí dostupná pouze pro veřejné repozitáře. |
| Azure Developer CLI (`azd`) 1.40.2 nebo novější | Šablony jsou připnuté na verzi 1.40.2. |
| Rozšíření `azure.ai.agents` rozšíření (1.3.1) | Nainstalujte ho pomocí `azd extension install azure.ai.agents --version 1.3.1`. |
| Rozšíření `azure.ai.evaluations` rozšíření (**Beta**, 1.0.0-beta.2) | Nainstalujte ho pomocí `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Rozšíření `microsoft.foundry` balíček toto rozšíření neobsahuje, proto ho nainstalujte samostatně. |
| Python 3.13 | Testy agenta z lekce 4 se v CI spouštějí v Pythonu 3.13. |
| GitHub CLI (`gh`) | Nastavuje proměnné a ověřuje připnutí akcí. |
| `jq` a `yq` (volitelné) | Znovu spusťte kroky pracovního postupu na svém počítači. Šablony používají kopie, které už jsou na hostovaných spouštěčích GitHubu. |
| Oprávnění vytvořit registraci aplikace Microsoft Entra a přiřadit role v projektu Foundry | OIDC potřebuje pro pipeline identitu. Pokud ji nemůžete vytvořit, požádejte správce. |

Šablony čtou název nasazení modelu z proměnné `MODEL_DEPLOYMENT` a kurz používá `gpt-5.1` pro chat a pro posuzovací model vyhodnocení. Modely se vyřazují podle zveřejněného plánu, proto si před výběrem nasazení pro pipeline, která poběží několik měsíců, ověřte [plán vyřazení modelů](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) .

## Jak se doručování agenta liší od doručování aplikace

Pipeline agenta má stejné fáze jako kterákoli jiná: sestavení, testování, nasazení a vydání. Mění se to, co lze v jednotlivých fázích zaručit.

| Oblast | Pipeline běžné aplikace | Pipeline agenta |
| --- | --- | --- |
| Co znamená úspěšný test | Stejný vstup, stejný výstup. Ověříte jejich shodu. | Stejný prompt pokaždé vytvoří jiné znění. **Smoke testy** ověřují volné podřetězce bez ohledu na velikost písmen, aby potvrdily, že agent funguje a drží se své role. Vyhodnocení **vyhodnocení** měří kvalitu: posuzovací model hodnotí odpovědi na datové sadě a podmínkou je míra úspěšnosti, nikoli „všechno zelené“. |
| Co se mění bez commitu | Téměř nic: závislosti jsou uzamčené. | Nasazení modelu (se vyřazují, kvóty se mění), stejně jako koncové body nástrojů a obsah vektorových úložišť. Stejný commit se může příští týden chovat jinak, proto kontroly spouštějte také podle plánu ([Lekce 12](../lesson-12-production-monitoring/README.md)). |
| Nasazení versus vydání | Nasazení je zároveň vydáním. | `azd deploy` vytvoří novou neměnnou verzi agenta **verzi**. Koncový bod agenta obsluhuje nejnovější verzi, pokud některou nepřipnete. Vydání je změna směrování, proto nejprve připněte produkční verzi. |
| Vrácení změn | Znovu nasaďte staré sestavení. | Nasměrujte koncový bod na starší verzi. Verze zůstávají zachované, dokud je nesmažete, a jejich čísla se nikdy znovu nepoužijí. |
| Identity | Jedna identita pro nasazení. | Identita pipeline provádí nasazení. Vlastní identita každého agenta volá za běhu modely a nástroje. Každému přidělte jen potřebné role. |
| Prostředí | Často jedna aplikace s několika sloty. | Learn doporučuje jeden projekt Foundry pro každé prostředí. |
| Náklady na testovací běh | Minuty procesoru. | Také tokeny modelu. Vyhodnocení s pěti řádky spotřebovalo přibližně 10 až 12 tisíc tokenů posuzovacího modelu a při opakovaném spuštění pro tuto lekci trvalo asi minutu. |

## Co tato lekce obsahuje

| Cesta | Obsah |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push do `main`: sestavení a testování, nasazení do přípravného prostředí, smoke testy a poté nasazení do produkce po schválení. |
| `workflows/evaluate-agent.yml` | Kontrola pull requestů: offline kontroly pro všechny a živé vyhodnocení pro pull requesty ze stejného repozitáře. |
| `smoke-cases.json` | Pět opakovatelných smoke testů ve formátu používaném smoke workflow kurzu. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definice vyhodnocení a datová sada o pěti řádcích. |
| `evals/evidence.jq` | Vytvoří artefakt s důkazy z povoleného seznamu, takže odpovědi agenta nikdy neopustí běh. |
| `rollback.md` | Postup pro vrácení změn. |

Pracovní postupy jsou v této složce, ne v `.github/workflows/`, takže se v repozitáři kurzu nikdy nespustí. Zkopírujte je do vlastního repozitáře, abyste je mohli použít ([krok 5](#step-5-copy-and-adapt-the-templates)).

## Přehled pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Kontrola | Kde | Pipeline se zastaví, když |
| --- | --- | --- |
| Jednotkové testy | `build-test`, `offline-checks` | Selže jakýkoli test agenta nebo agent nemá žádné testy. |
| `azd ai agent doctor --local-only` | `build-test` | Definice projektu nebo soubory pro vytváření balíčku jsou neplatné. Není potřeba se přihlašovat do Azure. |
| Smoke testy | `deploy-staging`, `promote-production` | Nasazená verze neodpovídá nebo se odchýlí od své role. |
| Míra úspěšnosti vyhodnocení | `live-eval` | Úspěšných je méně než 80 procent řádků. |
| Schválení prostředí | `evaluation`, `production` | Požadovaný schvalovatel dosud žádost neschválil. |
| Ověření obsluhované verze | `promote-production` | Koncový bod neobsluhuje právě nasazenou verzi. |

## Krok 1: Spusťte kontroly na svém počítači

Spusťte to, co spouští úloha `build-test` , aby vás neúspěšná pipeline nikdy nepřekvapila.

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

Poté spusťte offline kontrolu projektu. Není potřeba se přihlašovat: zástupné hodnoty zastupují projekt Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Příkaz skončí s kódem 0, pokud alespoň jedna kontrola prošla a žádná neselhala, s kódem 1, pokud selhala kterákoli kontrola, a s kódem 2, pokud byly všechny kontroly přeskočeny. `azd env new` nastaví nové prostředí jako výchozí, takže po dokončení smažte složku `.azure/offline` a spusťte `azd env select <your-environment>` , abyste se vrátili ke svému vlastnímu prostředí.

## Krok 2: Znovu spusťte smoke testy

`smoke-cases.json` má stejný formát jako soubor používaný smoke workflow kurzu. Každý test odešle prompt na koncový bod Responses agenta a zkontroluje odpověď:

| Ověření | Význam |
| --- | --- |
| `status` | Stavový kód HTTP se musí shodovat. |
| `contains_any` | Musí se objevit alespoň jedno z uvedených slov. |
| `contains_all` | Musí se objevit každé z uvedených slov. |
| `contains_none` | Nesmí se objevit žádné z uvedených slov. |

Při porovnávání se nerozlišují malá a velká písmena, takže změny formulace odpovědi agenta nevadí. `save_response_id_as` a `use_previous_response_id` řetězí dvě repliky, čímž se ověřuje, že si agent pamatuje, co jste řekli. `threading-turn-2` kontroluje, zda si agent pamatuje, co jste řekli.

Smoke testů udržujte jen několik a dbejte na jejich nízké náklady. Ověřují, že agent funguje a drží se své role. Kvalitu posuzuje vyhodnocení.

Pipeline tyto testy spouští pomocí akce `JFolberth/ai-smoketest` . Stejný spouštěcí skript, připnutý ke stejnému commitu, můžete spustit i na svém notebooku. Nejprve agenta nasaďte a zjistěte, jakou verzi vytvořil:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Výstup `show` obsahuje ID, proto čtěte jen pole, která potřebujete: `name`, `version` a `status`.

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

Nahraďte `--agent-version 1` nahlášenou verzí `show` . Pokud příznak vynecháte, otestuje se verze obsluhovaná koncovým bodem. Nastavte `FOUNDRY_PROJECT_ENDPOINT` na hodnotu `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Po dokončení smažte `smoke-tests.py` . Jde o staženou kopii, která není součástí lekce.

## Krok 3: Nechte GitHub přihlásit se do Azure bez tajného klíče

OpenID Connect (OIDC) umožňuje pracovnímu postupu vyměnit krátkodobý token GitHubu za token Azure. Heslo nikam neukládáte. Azure důvěřuje **federovanému pověření** , které stanoví: tokeny z tohoto repozitáře s tímto předmětem mohou jednat jako tato aplikace. Akce `azure/login` provádí výměnu tokenů. `azd config set auth.useAzCliAuth true` Pak zajistí, aby azd znovu použilo tuto relaci Azure CLI.

Identitu můžete vytvořit dvěma způsoby:

| | `azd pipeline config` | Ruční (portál nebo `az`) |
| --- | --- | --- |
| Náročnost | Jeden interaktivní příkaz. | Více kroků. |
| Role | Ve výchozím nastavení přiřadí role Přispěvatel a Správce přístupu uživatelů. `--principal-role` mění role. | Přiřadíte role doporučené službou Learn: **Uživatel Foundry** a **Přispěvatel** v projektu Foundry. |
| Federovaná pověření | Pouze předměty pro větve a pull requesty. | Jedno pro každý používaný předmět, včetně prostředí. |
| Proměnné | Zapíše proměnné repozitáře. | Zapíšete je sami. |
| Vhodné pro | Výuku v sandboxovém předplatném. | Sdílená a produkční předplatná. |

### Příkaz `azd pipeline config` spouští

`azd pipeline config` interaktivně. Nelze ho spustit s přepínačem `--no-prompt`, ani když azd v CI samo zapne režim bez výzev. Protože mění vašeho tenanta, tato lekce jej **nespustila** . Následující popis vychází z nápovědy příkazu a zdrojového kódu azd 1.40.2.

```bash
azd pipeline config
```

Příkaz:

1. vytvoří nebo znovu použije (`--principal-id`, `--principal-name`), registraci aplikace Microsoft Entra a instanční objekt.
2. Přiřadí mu role. Ve výchozím nastavení jde o role Přispěvatel a Správce přístupu uživatelů pro vaše předplatné, což je mnohem víc, než nasazovací pipeline potřebuje.
3. Přidá federovaná pověření s vystavitelem `https://token.actions.githubusercontent.com` a cílovou skupinou `api://AzureADTokenExchange`. Předměty jsou `repo:<owner>/<repo>:pull_request`, vaše aktuální větev a `main`.
4. Nastaví proměnné **repozitáře**, , nikoli tajné klíče: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` a `AZURE_CLIENT_ID`. Tato ID nejsou přihlašovací údaje. Tajné klíče se získávají pouze z `pipeline.secrets` v `azure.yaml`.
5. Přidá základní soubor `.github/workflows/azure-dev.yml` , pokud ve vašem repozitáři žádný není. Není připnutý a má klíč nejvyšší úrovně `id-token: write`, proto místo něj použijte šablony z této lekce.

Opravdu **nevytváří** federované přihlašovací údaje pro prostředí GitHubu. Pokud jste použili starší verzi azd a vaše parametry Bicep nebo Terraformu obsahují uvozovky, zpětná lomítka nebo nové řádky, po upgradu na azd 1.40.2 příkaz spusťte znovu, protože tato verze změnila způsob ukládání těchto hodnot (viz poznámky k vydání v [Sources](#sources)).

Nepoužívejte `--auth-type client-credentials` pro tento kanál. Vytváří dlouhodobé tajemství, čemuž se OIDC právě snaží zabránit.

### Přidejte přihlašovací údaje prostředí

Úloha, která deklaruje `environment:` získá předmět OIDC `repo:<owner>/<repo>:environment:<name>`. Každé ze tří prostředí v šablonách potřebuje vlastní federované přihlašovací údaje:

| Úloha | Prostředí | Předmět |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Uložte to jako `credential-production.json`a pak tento postup zopakujte pro zbývající dvě prostředí s jejich vlastními názvy a předměty. Tento krok se v rámci lekce neprováděl:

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

Pak identitě udělte role, které Learn uvádí pro nasazení kódu: **Foundry User** a **Contributor**, v cílovém projektu Foundry. Přiřazení omezte na projekt, nikoli na předplatné. Nasazení kontejnerů vyžadují další role Azure Container Registry. Pro produkci použijte samostatný projekt Foundry a ideálně i samostatnou identitu.

## Krok 4: Vytvořte prostředí a proměnné

Vytvořte prostředí v části **Nastavení** > **Prostředí**:

| Prostředí | Používá se pro | Ochrana |
| --- | --- | --- |
| `evaluation` | Živé vyhodnocení žádosti o změnu | Požadovaní kontroloři. Žádost o změnu ve stejném úložišti může upravit soubor workflow, takže toto schválení brání tomu, aby se nerevidovaný kód dostal do Azure. |
| `staging` | Nasazení do přípravného prostředí | Větve nasazení: `main` pouze. |
| `production` | Povýšení do produkce | Požadovaní kontroloři (až šest), **Zabránit vlastní kontrole**, Větve nasazení: `main` pouze. |

Proměnná `environment:` úlohy určuje, které proměnné a tajné údaje prostředí načte; tajné údaje prostředí se úloze zpřístupní až po úspěšném schválení. Proto šablony načítají hodnoty Foundry z každého prostředí. Jedinou výjimkou je `AGENT_EVAL_ENABLED`: `live-eval` proměnná `if:` úlohy se vyhodnocuje dříve, než je známo její prostředí, takže tento přepínač musí být **úložiště** proměnnou.

Přidejte tyto proměnné do **každého** prostředí a zadejte pro něj vlastní hodnoty. Použijte `gh variable set` nebo stránku nastavení:

| Název | Hodnota |
| --- | --- |
| `AZURE_CLIENT_ID` | ID aplikace registrace aplikace (klienta) . |
| `AZURE_TENANT_ID` | ID vašeho tenanta Entra. |
| `AZURE_SUBSCRIPTION_ID` | Předplatné, ve kterém se nachází projekt Foundry. |
| `AZURE_LOCATION` | Oblast projektu, například `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID prostředku Azure projektu, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Název nasazení modelu v tomto projektu, například `gpt-5.1`. |
| `VECTOR_STORE_ID` | Vektorové úložiště, ve kterém agent Lekce 4 vyhledává. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Pak zapněte živé vyhodnocování. Zůstane vypnuté, dokud nenastavíte tuto proměnnou úložiště:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Tajné údaje, nebo proměnné?

| Hodnota | Uložit jako | Proč |
| --- | --- | --- |
| ID klienta, tenanta a předplatného | Proměnná (nebo tajný údaj prostředí, pokud to vaše organizace upřednostňuje) | Identifikují identitu. Nejde o přihlašovací údaje: o tom, kdo se může přihlásit, rozhoduje předmět federovaných přihlašovacích údajů. Šablony načítají `secrets.X || vars.X`, takže funguje obojí. |
| Koncový bod Foundry, ID projektu, název modelu | Proměnná | Konfigurace. |
| Hesla, klíče, tajné údaje klienta | Nikde. | OIDC je odstraňuje. Pokud nějaký přidáte, uložte jej jako tajný údaj prostředí a nikdy jej nevypisujte. |

## Krok 5: Zkopírujte a upravte šablony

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

Před odesláním změn upravte následující položky:

| Kde | Co |
| --- | --- |
| `env:` v horní části každého souboru | `AGENT_DIR`, `SERVICE` (název služby v `azure.yaml`), `SMOKE_CASES`a připnuté verze. |
| `paths:` filtry | Filtry neumějí číst `env`, proto upravte také doslovné cesty. |
| `PASS_RATE`, `MAX_ROWS` | Prahovou hodnotu brány a limit velikosti datové sady v `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` a vlastní datovou sadu. |

Každá akce v šablonách je připnutá ke kompletnímu commitu SHA, za verzí je uveden komentář. Každé připnutí si ověřte sami. Příkaz vypíše commit, na který ukazuje značka:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Pro `actions/checkout` na `v7.0.1` vypíše `3d3c42e5aac5ba805825da76410c181273ba90b1`, tedy hodnotu použitou v šablonách.

## Jak funguje workflow nasazení

`deploy-hosted-agent.yml` se spouští při odeslání změn, které upravují agenta, testovací případy nebo workflow, a také na vyžádání. Jeho proměnné nejvyšší úrovně `main` jsou prázdné. Každá úloha požaduje jen to, co potřebuje, a pouze dvě úlohy nasazení získají `permissions` Sestavení a testování `id-token: write`.

### nemá přístup k Azure. Nainstaluje závislosti agenta, spustí jeho jednotkové testy

`build-test` a selže, pokud žádné nejsou, protože pipeline bez testů nic nebrání (, ověří)pomocí `smoke-cases.json` , a pak spustí `jq`s zástupnými hodnotami. `azd ai agent doctor --local-only` Nasazení do přípravného prostředí

### běží v

`deploy-staging` prostředí, postupně po jedné úloze `staging` , takže novější spuštění počká, místo aby přerušilo nasazení v polovině (`cancel-in-progress: false`. Přihlásí se pomocí OIDC a pak:)běží na novém runneru, takže workflow nastaví všechny hodnoty, které agentovo

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` potřebuje: tenanta, koncový bod a ID projektu, nasazení modelu a vektorové úložiště. Workflow zapíše výstup `azure.yaml` do souboru v `show` a vypíše pouze verzi a stav. Stav musí být `$RUNNER_TEMP` . Testovací případy se pak spustí právě proti této verzi. `active`Před nasazením workflow ověří, že

je uveden v `azure.yaml` agenta. azd zabalí `.agentignore`spolu s kódem, pokud jej nevyloučíte, a produkční úloha upraví `azure.yaml` v pracovním prostoru runneru. Bez vyloučení by změna směrování změnila balíček a vytvořila novou verzi. `azure.yaml` Povýšení do produkce

### počká na kontrolora. Kontrolor může schválit změnu až několik hodin po jejím odeslání, takže úloha začíná kontrolou: pokud

`promote-production` má novější commit než ten, ze kterého toto spuštění sestavilo kód, zastaví se. Místo toho schvalte novější spuštění. Pak: `main` Zjistěte, jakou verzi právě obsluhuje produkce

1. **Nový runner nemá pro agenta žádný stav azd, takže se úloha dotáže rozhraní Foundry REST API, kterou verzi obsluhuje koncový bod. Odpověď 404 znamená, že jde o první vydání..** Připněte produkci k této verzi
2. **Koncový bod používá nejnovější verzi, pokud není určena volba verze, a.** použije volbu v `azd deploy` . Úloha proto zapíše do `azure.yaml`pravidlo se 100% provozem pro aktuální verzi a poté spustí `azure.yaml`a ověří výsledek pomocí `azd ai agent endpoint update "$SERVICE" --force --no-prompt` . Nevytvoří se žádná nová verze. `azd ai agent endpoint show "$SERVICE" -o json`Nasaďte kandidátní verzi
3. **vytvoří novou verzi. Produkce stále obsluhuje připnutou verzi..** `azd deploy --no-prompt` Otestujte kandidátní verzi
4. **prostřednictvím relace připnuté ke konkrétní verzi. Připnutá relace zůstane u kandidáta, dokud běží jeho výpočet. Po vypršení časového limitu nečinnosti** ve výchozím nastavení 15 minut (se obnoví na verzi koncového bodu.) Povýšit
5. **Zapište pravidlo se 100% provozem pro kandidáta a znovu spusťte.** . `endpoint update` Ověřte
6. **Nový požadavek bez relace se musí vrátit z povýšené verze. Odpověď ji uvádí v.** Znovu otestujte tak, jak ji vidí klienti `agent_reference.version`.
7. **bez určení verze.**, V případě selhání vraťte změnu
8. **Pokud po povýšení selže kterýkoli krok, úloha znovu připne předchozí verzi. Kandidáta nikdy neodstraní. Viz.** rollback.md [Důležité jsou tři podrobnosti a přehrání této lekce potvrdilo každou z nich:](rollback.md).

Volba je doslovná. azd nerozšiřuje

- uvnitř `${VAR}` , takže úloha upraví soubor v pracovním prostoru runneru. Tato úprava se nikdy necommitne. `agentEndpoint`Volba přijímá jedno pravidlo se 100% provozem. Rozdělení mezi dvě pravidla bylo odmítnuto s chybou HTTP 400, proto šablony směrují veškerý provoz na jedinou verzi.
- První vydání nelze omezit bránou. Není co připnout a výchozí volba obsluhuje nejnovější verzi. Schválení a test přípravného prostředí ji přesto chrání.
- Krok 6: Podmiňte žádosti o změnu vyhodnocením

## obsahuje dvě úlohy.

`evaluate-agent.yml` se spouští pro každou žádost o změnu, včetně těch z forku. Spouští testy agenta, ověřuje testovací případy, kontroluje, zda definice vyhodnocení obsahuje jeden cíl agenta a alespoň jednoho vyhodnocovatele, a selže, pokud je datová sada prázdná, obsahuje řádek bez

**`offline-checks`** , nebo má více než `query`řádků. Nespotřebuje žádné tokeny. `MAX_ROWS` se spustí pouze tehdy, jsou-li splněny všechny tyto podmínky: proměnná úložiště

**`live-eval`** je nastavena na `AGENT_EVAL_ENABLED` , žádost o změnu pochází ze stejného úložiště, nejde o koncept a jejím autorem není Dependabot. Žádosti o změnu z forku a od Dependabota nedostávají žádné tajné údaje ani token OIDC, takže se k této úloze nikdy nedostanou. Úloha: `true`Nasadí kód žádosti o změnu jako

1. dočasného agenta **s názvem** tím, že službě přiřadí nový název v kopii souboru `<agent>-pr<number>-<run id>`na runneru. Každá žádost o změnu otestuje vlastní kód a nikdy nezasáhne skutečného agenta. `azure.yaml`Otestuje dočasného agenta. Pět nenákladných požadavků ověří, že nasazení funguje, než vyhodnocení spotřebuje tokeny hodnotitele.
2. Zaregistruje vyhodnocení pod názvem jedinečným pro toto spuštění, spustí je a počká:
3. Vytvoří artefakt

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. s důkazy **pomocí** , zapíše do úlohy souhrnnou tabulku a kontrola selže, pokud vyhodnocení neprojde. `evals/evidence.jq`Vždy, i při selhání nebo zrušení, odstraní vyhodnocení a dočasného agenta:
5. Jak funguje míra úspěšnosti

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### vydělí počet úspěšných řádků celkovým počtem řádků. Neúspěšné, chybové i přeskočené řádky se započítávají proti výsledku, takže jeden chybný řádek sníží skóre stejně jako jedna nesprávná odpověď.

`--fail-on "pass-rate=0.8"` Definice v

používá integrovaný `evals/azure.eval.yaml` vyhodnocovatel, který hodnotí každou odpověď na stupnici od 1 do 5. Řádek projde, pokud jeho skóre dosáhne prahové hodnoty vyhodnocovatele, která je 3, pokud nenastavíte `builtin.relevance` . Přehrání potvrdilo, že se uplatní prahová hodnota pro konkrétního vyhodnocovatele. Model hodnotitele pochází z `initializationParameters.threshold`, takže spuštění nepotřebuje žádné další nasazení. `MODEL_DEPLOYMENT`Při přehrání zabraly čas dvě věci:

Namapujte odpověď na

- **Výchozí mapování odesílá `{{sample.output_text}}`.** , což způsobí chybu u řádků, ve kterých agent zavolal hostovaný nástroj MCP. Chybové řádky se započítávají proti míře úspěšnosti. `sample.output_items`Pro první spuštění použijte název vyhodnocení, nikoli jeho ID
- **vyžaduje.** `azd ai eval run start` a `--eval <name>` . Příkaz `--path`na novém runneru vždy vytvoří novou skupinu vyhodnocení, proto má každé spuštění vlastní název a skupinu odstraní. `create` Kódy ukončení

### Learn uvádí, že příkaz skončí kódem 1 při porušení požadavků na kvalitu i při provozním selhání. Při přehrání azd 1.40.2 s

1.0.0-beta.2 skončilo kódem `azure.ai.evaluations` při porušení požadavků na kvalitu a kódem **2** při provozním selhání. Workflow považuje jakýkoli nenulový kód ukončení za selhání, takže na tomto rozdílu nezávisí. Vaše vlastní skripty by měly postupovat stejně. **1** Co obsahují důkazy

### Co obsahují důkazy

Surový export obsahuje úplné odpovědi agenta, odkaz na report a uživatelské jméno, takže ho workflow nikdy nenahrává. `evals/evidence.jq` kopíruje pouze seznam povolených údajů: nastavení gate, stav běhu a počty, využití tokenů a u každého řádku dotaz, verzi agenta, evaluátor, skóre, práh, štítek a důvod posouzení zkrácený na 300 znaků. Důvod může citovat několik slov z odpovědi, proto s artefaktem zacházejte jako s citlivým. Uchovává se 14 dní. Surové soubory se odstraní v kroku čištění.

### Spusťte gate sami

Než začnete důvěřovat CI, spusťte gate vůči nasazenému agentovi. `evals/azure.eval.yaml` cíle `dev-onboarding`.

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

Vezměte `<run-id>` z `run start` výstupu. Předejte ukončovací kód gate do `--arg gate_exit`. `export.json` obsahuje úplné odpovědi a odkaz na report, proto je ignorován Gitem. Až skončíte, smažte ho. V PowerShellu nahraďte `"$FOUNDRY_PROJECT_ENDPOINT"` za `$env:FOUNDRY_PROJECT_ENDPOINT` a použijte `cd lesson-13-agent-cicd\evals`.

### Alternativy (Beta)

Learn také popisuje `microsoft/ai-agent-evals` akci GitHub (`v3-beta`), která jako `name:version`přebírá ID agentů. Je ve verzi **Beta**, jde o pohyblivý tag a tato lekce ji nevyzkoušela. Pokud ji přijmete, připněte ji ke kontrolovanému commitu, stejně jako každou jinou akci zde.

### Poznámka k API Evals

OpenAI Python SDK zobrazuje upozornění, že API Evals platformy OpenAI je zastaralé a bude vypnuto 30. listopadu 2026. Vyhodnocení v této lekci přesto 10. prosince 2026 proběhla úspěšně a stránky Learn pro `azd ai eval` a akci GitHub, které jsme v daný den zkontrolovali, zastarání nezmiňují. Tato lekce používá `azd ai eval`, cestu, kterou Learn dokumentuje pro pipeline. Než na tom postavíte vlastní řešení, znovu si projděte stránky Learn v části [Zdroje](#sources) a sledujte případné změny.

## Ochrana větví

Chraňte `main` v části **Nastavení** > **Větve** (nebo pomocí sady pravidel):

- Vyžadujte před sloučením žádost o začlenění a schválení od vlastníků kódu. Přidejte záznam `CODEOWNERS` pro `.github/workflows/` aby změny workflow museli schválit lidé, kteří za pipeline odpovídají.
- Vyžadujte kontroly stavu **Kontroly offline** a **Vyhodnotit agenta v žádosti o začlenění**.
- Před sloučením vyžadujte aktuální větve.
- Blokujte vynucené odesílání a mazání.

Povinná úloha, která je **přeskočena** hlásí stav `Success` a neblokuje sloučení. Takto projdou živou kontrolou žádosti o začlenění z forků, koncepty žádostí o začlenění i případy, kdy není nastaveno `AGENT_EVAL_ENABLED` U příspěvků z forku změnu zkontrolujte a potom odešlete větev do svého úložiště, aby žádost o začlenění pocházela ze stejného úložiště a spustila gate. Chybějící `AGENT_EVAL_ENABLED` považujte za vypnutou gate, nikoli za úspěšnou.

## Řízení nákladů

| Opatření | Použití v šablonách |
| --- | --- |
| Filtry cest | Obě workflow se spouštějí pouze při změně agenta, vyhodnocení, testovacích případů nebo souboru workflow. |
| Souběh | Vyhodnocení zruší starší běh téže žádosti o začlenění. Úlohy nasazení se místo toho řadí do fronty, takže se nasazení nikdy nepřeruší uprostřed. |
| Pravidla pro přeskočení | Koncepty žádostí o začlenění, žádosti o začlenění z forků a žádosti o začlenění od Dependabotu nikdy nespouštějí živou úlohu. |
| Přepínač | Živá úloha zůstane vypnutá, dokud `AGENT_EVAL_ENABLED` není `true`. |
| Limit počtu řádků | `MAX_ROWS` (25) selže offline úloha ještě před spotřebováním jakýchkoli tokenů. |
| Malé datové sady | Vyhodnocení s pěti řádky spotřebovalo přibližně 10 až 12 tisíc tokenů posuzovatele a trvalo 50 až 75 sekund. |

Volání posuzovatele se započítávají do kvóty tokenů za minutu nasazení, takže dvě současně vyhodnocované žádosti o začlenění mohou u malého nasazení dostat HTTP 429. Pokud k tomu dojde, použijte pro CI samostatné nasazení. Pokud runner zemře před krokem čištění, dočasný agent a vyhodnocení zůstanou. Občas odstraňte zbytky: agenti mají název `<agent>-pr<number>-<run id>`a vyhodnocení `pr<number>-<run id>-<attempt>`. Smazáním vyhodnocení se nesmaže datová sada, kterou četlo: po opětovném spuštění příkazů z této lekce zůstaly v projektu datové sady pojmenované `eval-data-<timestamp>` které odpovídaly `evals/dataset.jsonl` také je tedy odstraňte (viz [Vyčištění](#clean-up)). Nespouštějte gate žádosti o začlenění podle plánu. Průběžné vyhodnocování produkce je [Lekce 12](../lesson-12-production-monitoring/README.md).

## Vrácení změny

`rollback.md` je provozní postup. Stručně: vrácení změny znamená změnu směrování, nikoli nové nasazení. Připněte endpoint k poslední dobré verzi pomocí `azd ai agent endpoint update`a pak ověřte, která verze odpovídá. Špatnou verzi nespěchejte mazat. Learn výslovně uvádí, že smazání není vrácení změny.

## Zabezpečení pipeline

| Doporučení | Proč |
| --- | --- |
| Připněte každou akci k úplnému hashi commitu a verzi uveďte v koncovém komentáři | Tagy se mění. Kompromitovaný tag se spustí ve vaší pipeline s vašimi oprávněními. |
| Nechte Dependabot aktualizovat připnutí | Viz níže uvedený úryvek. Aktualizuje hash SHA i komentář současně. |
| Zapněte zásadu úložiště, která pro akce vyžaduje úplné hashe commitů | Platforma pak odmítne nepřipnutou akci, místo aby se spoléhala na kontrolu. |
| `permissions: {}` na začátku, pak pro každou úlohu | Úloha nedostane nic, o co sama nepožádala. `id-token: write` se objeví pouze u úloh, které se přihlašují do Azure. |
| `persist-credentials: false` při checkoutu | Token úlohy nezůstane v naklonovaném úložišti. |
| Nikdy nepoužívejte `pull_request_target` s kódem z žádosti o začlenění | Spouští se s tajnými údaji. Tyto šablony používají `pull_request`. |
| Nikdy nevkládejte `${{ github.event.* }}` text do `run:` | Nedůvěryhodné názvy a názvy větví se mohou stát kódem shellu. Předejte je prostřednictvím `env:`. |
| Nevypisujte `azd env get-values` ani nezpracovaný výstup `azd ai agent show` výstup | Obsahují ID a endpointy. Vypište jen dvě potřebná pole. |
| ID uchovávejte mimo kroky `env:` které nelze skrýt | GitHub vypisuje hodnoty `env:` úlohy na začátku jejího logu, proto šablony předávají ID běhu prostřednictvím souborů v `$RUNNER_TEMP`. |
| Změny v `.github/workflows/` kontrolujte prostřednictvím vlastníků kódu | Žádost o začlenění ze stejného úložiště může upravit workflow, které získává přístup do Azure. Schválení v prostředí je druhým ochranným opatřením. `evaluation` je druhou kontrolou. |

Dependabot čte pouze workflow umístěná v `.github/workflows/`, proto nejprve zkopírujte šablony. Uložte to jako `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Řešení potíží

| Příznak | Příčina | Řešení |
| --- | --- | --- |
| `azure/login` selže s chybou `AADSTS70021`, žádný odpovídající záznam federované identity | Předmět OIDC úlohy nemá federované přihlašovací údaje. Úlohy s `environment:` používají předmět prostředí a `azd pipeline config` je nevytváří. | Přidejte přihlašovací údaje pro `repo:<owner>/<repo>:environment:<name>` ([krok 3](#add-the-environment-credentials)). |
| `azure/login` nemůže získat token ID | Úloze chybí oprávnění `id-token: write`. | Přidejte oprávnění pouze k této úloze. |
| `azd deploy` nebo `azd ai agent delete` selže s chybou autorizace (obvykle HTTP 403) | Identita nemá v projektu roli Foundry User ani Contributor. | Přiřaďte obě role na úrovni projektu. |
| `azd ai agent show` selže v novém prostředí azd | `show` načítá hodnoty, které `azd deploy` zapisuje do prostředí azd, a nové runner prostředí zatím žádné nemá. | Spusťte `show` po `azd deploy` ve stejné úloze. `azd ai agent endpoint show` funguje v novém prostředí. |
| `azd ai agent doctor` (bez `--local-only`) selže na **Hostované agenty jsou aktivní** | Agent ještě nebyl nasazen do daného projektu. | Spusťte `azd deploy`. Pipeline používá pouze `--local-only` před nasazením. |
| „Zastavte, pokud dorazil novější commit“ | Schválili jste nebo znovu spustili starší běh. | Schvalte nejnovější běh. Vrácení změny znamená opětovné připnutí, nikoli opětovné spuštění ([rollback.md](rollback.md)). |
| Testovací případ selže v `contains_any` | Buď jde o skutečnou regresi, nebo se změnilo znění. | Přečtěte si odpověď v protokolu úlohy a spusťte stejný případ z notebooku ([krok 2](#step-2-replay-the-smoke-cases)), pak upravte pokyny nebo rozšiřte sadu slov. |
| Vyhodnocení obsahuje `errored` řádků | Výchozí mapování odpovědí nezpracovává řádky volání nástrojů správně. | Namapujte `response` na `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` selže | První spuštění vyžaduje název vyhodnocení a `--path`. | Předejte název, jak to dělá workflow. |
| Krok gate skončí s kódem 2 | Došlo k překročení kvalitativního limitu (viz [Ukončovací kódy](#exit-codes)). | Přečtěte si souhrnnou tabulku úlohy a pak opravte agenta nebo práh. |
| `azd ai eval` varuje, že se nepodařilo přečíst stav rozšíření | `delete` byl spuštěn mimo projekt azd. Upozornění je neškodné. | Ignorujte ho. Ověřte, že vyhodnocení bylo odstraněno. |
| Vyhodnocení narazí na HTTP 429 | Kvóta nasazení posuzovatele je vyčerpána. | Počkejte a spusťte znovu, zvyšte kvótu nebo použijte pro CI samostatné nasazení. |
| „Žádné testy/test_*.chyba py“ | Agent nemá žádné jednotkové testy. | Přidejte testy. Pipeline bez testů nic nehlídá. |
| Zbylí agenti pojmenovaní `<agent>-pr<number>-<run id>` | Krok čištění se nespustil. | Smažte je na portálu Foundry. |

## Vyčištění

Pokud jste si v rámci cvičení vytvořili skutečnou pipeline, odstraňte vytvořené prostředky:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

První příkaz odstraní agenta, kterého `dev-onboarding` služba v `azure.yaml` popisuje, včetně všech jeho verzí. Spusťte ho ve složce agenta: azd vyhledá název služby v `azure.yaml`, takže odmítne název agenta, který se liší od názvu služby. Přidejte `--version <number>` pro odstranění jedné verze. `azd ai eval delete` odstraní vyhodnocení i jeho běhy, nikoli datovou sadu, kterou četlo. Datové sady pojmenované `eval-data-<timestamp>` jejichž řádky odpovídají vašemu `evals/dataset.jsonl` zůstanou v projektu, proto je také vypište a odstraňte. Příkazy pro datové sady pocházejí ze samostatného rozšíření Beta a `azure.ai.dataset` a [Lekce 9](../lesson-9-agent-optimizer/README.md#clean-up) ukazuje, jak ho nainstalovat, jaké jsou příkazy a proč před odstraněním podle předpony zkontrolovat řádky datové sady. Pak odstraňte prostředí v části **Nastavení** > **Prostředí** a proměnnou `AGENT_EVAL_ENABLED` a odeberte zkopírovaná workflow. Odstraněním registrace aplikace se odstraní její federované přihlašovací údaje.

## Co bylo ověřeno

Ověřeno 10. prosince 2026 pomocí azd 1.40.2, `azure.ai.agents` 1.3.1 a `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Spuštění živého ověření** vůči zkušebnímu projektu Microsoft Foundry: příkazy používané workflow byly spuštěny ručně pod identitou vývojáře:

- Převzetí lekce 4 `azure.yaml` do dočasné složky pomocí `azd ai agent init --template`, potom `azd deploy --no-prompt`.
- Pět testovacích případů (5 z 5 prošlo), jednak prostřednictvím skriptu runneru v [kroku 2](#step-2-replay-the-smoke-cases) a také jako běžný požadavek v [`rollback.md`](rollback.md), v bash i v PowerShellu.
- Připnutí endpointu k verzi, nasazení nové verze, její povýšení, kontrola obsluhované verze prostřednictvím `agent_reference.version`, vrácení změny a `azd ai agent delete --version`.
- Změna `.agentignore` : vlastní `.agentignore`, `azd package` lekce 4 umístí `azure.yaml` do balíčku kódu. Po vyloučení `azure.yaml` změna selektoru verze a opětovné spuštění `azd deploy --no-prompt` nevytvořily žádnou novou verzi.
- Brána vyhodnocení: `create`, `run start`, `run show --wait --fail-on`, `run output export`a `delete`, včetně filtru důkazů, prahu pro jednotlivé evaluátory a ukončovacích kódů.
- Průběh s dočasným agentem pro každou žádost o začlenění a jeho vyčištěním.
- `azd ai agent doctor --local-only` (7 prošlo, 0 selhalo, 8 přeskočeno).

**Ověřeno offline:** `tests/test_agent_cicd.py` analyzuje oba workflow soubory a kontroluje připnuté verze, oprávnění, spouštěče, testovací případy, soubory pro vyhodnocení, filtr důkazů a příkazy i příznaky v tomto souboru README. `actionlint` ShellCheck verze 1.7.12 nehlásil problémy u žádné z šablon.

**Nespouštěno:**

- Spuštění workflow hostovaného službou GitHub, takže nebylo otestováno schvalování prostředí, přihlášení přes OIDC z runneru, chování souběžných úloh při čekání na schválení ani nahrávání artefaktů.
- `azd pipeline config` a `az ad app federated-credential create`. Jejich popisy vycházejí z textu nápovědy a zdrojového kódu azd.
- Použití `microsoft/ai-agent-evals` akce.
- Minimální sada rolí Azure. Při opakovaném spuštění byla použita identita vývojáře.
- Zda odstraněním agenta dojde také k odstranění jeho identity agenta v Entra.
- Samostatné projekty pro staging a produkci. Při opakovaném spuštění byl pro obě fáze použit jeden projekt.

## Zdroje

- [Nastavení CI/CD pro hostované agenty pomocí Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (náhled)
- [Nastavení CI/CD pro hostovaného agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Jak spustit vyhodnocení v GitHub Actions](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (náhled)
- [Spouštění vyhodnocení agentů pomocí CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (náhled)
- [Přehled rozšíření Microsoft Foundry evaluations](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Přesunutí hostovaných agentů do produkce pomocí Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Správa hostovaných agentů](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Životní cyklus vývoje agentů v Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Hostovaní agenti ve službě Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Harmonogram ukončení podpory modelů](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Ověření v Azure z GitHub Actions pomocí OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Prozkoumání podpory CI v Azure Developer CLI/Pipelines CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Poznámky k vydání azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Informace o posílení zabezpečení pomocí OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Správa prostředí pro nasazení](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referenční příručka pro bezpečné použití](https://docs.github.com/en/actions/reference/security/secure-use)
- [Udržování akcí v aktuální verzi pomocí Dependabotu](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Řízení provádění úloh pomocí podmínek](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) a [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Další kroky

- Po vydání sledujte agenta: [Lekce 12: monitorování v produkci](../lesson-12-production-monitoring/README.md).
- Před dalším vydáním vylepšete agenta na základě jeho tras: [Lekce 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Spouštějte pro agenta plánované úlohy: [Lekce 10: rutiny](../lesson-10-routines/README.md).
- Dejte agentovi paměť a dovednosti: [Lekce 14: paměť a dovednosti](../lesson-14-memory-and-skills/README.md).
- Vraťte se k samotnému nasazení: [Lekce 4](../lesson-4-agentdeployment/README.md) a [Lekce 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->