# Lekcia 13: Nasadzovanie agentov pomocou CI/CD

V lekciách 4 a 5 ste agenta Developer Onboarding nasadili ručne pomocou `azd deploy`. Pri prvom vydaní to funguje. Pri desiatom už nie: nikto si nepamätá, ktorá verzia je aktívna, nikto znova nespúšťa kontroly a zmena promptu s chybou sa dostane k používateľom skôr, než si ju niekto prečíta.

V tejto lekcii vytvoríte pre toho istého agenta pipeline. Vyhodnotí sa každá požiadavka na zlúčenie. Každé zlúčenie sa zostaví, otestuje, nasadí do prípravného prostredia, podrobí testu smoke a do produkcie sa presunie až po schválení človekom. Získate dva pripravené pracovné postupy GitHub Actions, súbor na test smoke, ktorý môžete znova spustiť na svojom notebooku, malé vyhodnotenie a postup na návrat k predchádzajúcej verzii.

> **Stav:** overené 10. decembra 2026. Rozšírenie `azd ai eval` príkazového riadka (rozšírenie `azure.ai.evaluations` 1.0.0-beta.2) a `microsoft/ai-agent-evals` akcia GitHubu sú **beta**, a časti pokynov Learn pre CI/CD pre hostované agenty sú označené ako **(verejná ukážka)**. Príkazy a výstup sa môžu zmeniť. Stránky Learn sú uvedené v časti [Zdroje](#sources).

> **Čo bolo overené:** offline testy v `tests/test_agent_cicd.py` a `actionlint` kontrolujú obe šablóny pracovných postupov. Príkazy, ktoré pracovné postupy spúšťajú, boli ručne znova vykonané v dočasnom projekte Microsoft Foundry pomocou azd 1.40.2 a `azure.ai.agents` 1.3.1. **Nebolo spustené žiadne pracovné postupy na GitHub-hosted runneri a `azd pipeline config` sa nespustilo.** Úplný zoznam nájdete v časti [Čo bolo overené](#what-is-validated).

## Ciele vzdelávania

Po tejto lekcii dokážete:

- Vysvetliť, ako sa doručovanie agenta líši od doručovania bežnej aplikácie.
- Nastaviť prihlasovanie bez hesla z GitHubu do Azure (OIDC)a presne vedieť, čo `azd pipeline config` vytvára.
- Podmieňovať zlúčenie požiadaviek na zlúčenie úspešným vyhodnotením pomocou `azd ai eval`.
- Nasadiť do prípravného prostredia, otestovať pomocou smoke testu a po schválení nasadiť do produkcie bez smerovania prevádzky na neotestovanú verziu.
- Vrátiť sa späť nasmerovaním koncového bodu na známu funkčnú verziu.
- Udržať pipeline lacnú, bezpečnú pre požiadavky na zlúčenie z forkov a zabezpečenú proti útokom na dodávateľský reťazec.

## Predpoklady

| Potrebujete | Prečo |
| --- | --- |
| Agenta Lesson 4 hostovaného v cloude, aspoň raz nasadeného | Pipeline nasadzuje `lesson-4-agentdeployment/hosted-agent`. |
| [Lesson 3](../lesson-3-agent-evals/README.md) (vyhodnotenia) | Brána znovu využíva myšlienku hodnotení skórovaných posudzovacím modelom. |
| Úložisko GitHubu, ktoré môžete spravovať, s prostrediami | Prostredia obsahujú schválenia a premenné pre jednotlivé fázy. V rámci plánu GitHub Free sú prostredia dostupné iba pre verejné úložiská. |
| Azure Developer CLI (`azd`) 1.40.2 alebo novší | Šablóny pripínajú verziu 1.40.2. |
| Rozšírenie `azure.ai.agents` rozšírenie (1.3.1) | Nainštalujte ho pomocou `azd extension install azure.ai.agents --version 1.3.1`. |
| Rozšírenie `azure.ai.evaluations` rozšírenie (**beta**, 1.0.0-beta.2) | Nainštalujte ho pomocou `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Balík rozšírenia `microsoft.foundry` ho neobsahuje, preto ho nainštalujte samostatne. |
| Python 3.13 | Testy agenta Lesson 4 sa v CI spúšťajú v Pythone 3.13. |
| GitHub CLI (`gh`) | Nastavuje premenné a overuje pripnuté verzie akcií. |
| `jq` a `yq` (voliteľné) | Znova spustite kroky pracovného postupu na svojom počítači. Šablóny používajú kópie, ktoré sú už na GitHub-hosted runneroch. |
| Povolenie vytvárať registráciu aplikácie Microsoft Entra a priraďovať roly v projekte Foundry | OIDC potrebuje identitu pre pipeline. Ak ju nemôžete vytvoriť, požiadajte správcu. |

Šablóny čítajú názov nasadenia modelu z premennej `MODEL_DEPLOYMENT` a kurz používa `gpt-5.1` pre chat a pre posudzovací model vyhodnotenia. Modely sa vyraďujú podľa zverejneného plánu, preto si pred výberom nasadenia pre pipeline, ktorá bude bežať niekoľko mesiacov, pozrite [plán vyraďovania modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) .

## Ako sa doručovanie agenta líši od doručovania aplikácie

Pipeline agenta má rovnaké fázy ako každá iná: zostavenie, testovanie, nasadenie, vydanie. Mení sa to, čo môže každá fáza zaručiť.

| Oblasť | Pipeline bežnej aplikácie | Pipeline agenta |
| --- | --- | --- |
| Čo znamená úspešný test | Rovnaký vstup, rovnaký výstup. Overujete zhodu. | Rovnaký prompt zakaždým dostane inú formuláciu. **Prípady smoke testov** používajú voľné porovnávanie podreťazcov bez rozlišovania veľkosti písmen, aby sa potvrdilo, že agent funguje a drží sa svojej oblasti. Vyhodnotenie **vyhodnotenie** hodnotí kvalitu: posudzovací model ohodnotí odpovede na súbore údajov a brána vyžaduje určitú mieru úspešnosti, nie „všetko zelené“. |
| Čo sa mení bez zmeny v commite | Takmer nič: závislosti sú uzamknuté. | Nasadenie modelu (verzie sa vyraďujú, kvóty sa menia), koncové body nástrojov a obsah vektorového úložiska. Rovnaký commit sa môže budúci týždeň správať inak, preto spúšťajte kontroly aj podľa plánu ([Lesson 12](../lesson-12-production-monitoring/README.md)). |
| Nasadenie verzus vydanie | Nasadenie je vydaním. | `azd deploy` vytvorí novú, nemennú verziu agenta **verzia**. Koncový bod agenta obsluhuje najnovšiu verziu, pokiaľ neurčíte konkrétnu. Vydanie je zmena smerovania, preto najprv pripnite produkčnú verziu. |
| Návrat k predchádzajúcej verzii | Znova nasaďte starú zostavu. | Nasmerujte koncový bod na staršiu verziu. Verzie zostanú zachované, kým ich neodstránite, a čísla verzií sa nikdy nepoužívajú znova. |
| Identity | Jedna identita nasadenia. | Identita pipeline nasadzuje. Vlastná identita každého agenta volá modely a nástroje za behu. Každému prideľte iba potrebné roly. |
| Prostredia | Často jedna aplikácia s viacerými slotmi. | Learn odporúča jeden projekt Foundry pre každé prostredie. |
| Cena testovacieho behu | Minúty CPU. | Aj tokeny modelu. Vyhodnotenie s piatimi riadkami spotrebovalo približne 10 až 12 tisíc tokenov posudzovacieho modelu a opakované spustenie v tejto lekcii trvalo asi minútu. |

## Čo obsahuje táto lekcia

| Cesta | Obsah |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push do `main`: zostavenie a testovanie, nasadenie do prípravného prostredia, smoke test a potom nasadenie do produkcie po schválení. |
| `workflows/evaluate-agent.yml` | Brána požiadaviek na zlúčenie: offline kontroly pre každého, živé vyhodnotenie pre požiadavky na zlúčenie z toho istého úložiska. |
| `smoke-cases.json` | Päť prípadov smoke testov, ktoré možno znova spustiť a ktoré zodpovedajú formátu použitému v pracovnom postupe kurzu pre smoke testy. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definícia vyhodnotenia a jeho päťriadkový súbor údajov. |
| `evals/evidence.jq` | Vytvára artefakt s dôkazmi zo zoznamu povolených súborov, takže odpovede agenta neopustia toto spustenie. |
| `rollback.md` | Postup na návrat k predchádzajúcej verzii. |

Pracovné postupy sa nachádzajú v tomto priečinku, nie v `.github/workflows/`, takže sa v úložisku kurzu nikdy nespustia. Ak ich chcete použiť, skopírujte ich do vlastného úložiska ([krok 5](#step-5-copy-and-adapt-the-templates)).

## Prehľad pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Brána | Kde | Pipeline sa zastaví, keď |
| --- | --- | --- |
| Jednotkové testy | `build-test`, `offline-checks` | Zlyhá ktorýkoľvek test agenta alebo agent nemá žiadne testy. |
| `azd ai agent doctor --local-only` | `build-test` | Definícia projektu alebo súbory na zabalenie sú chybné. Prihlásenie do Azure nie je potrebné. |
| Prípady smoke testov | `deploy-staging`, `promote-production` | Nasadená verzia neodpovedá alebo prekročí svoju oblasť pôsobnosti. |
| Miera úspešnosti vyhodnotenia | `live-eval` | Úspešnosť je nižšia než 80 percent riadkov. |
| Schválenie prostredia | `evaluation`, `production` | Požadovaný kontrolór neschválil zmenu. |
| Kontrola obsluhovanej verzie | `promote-production` | Koncový bod neobsluhuje verziu, ktorú ste práve nasadili. |

## Krok 1: Spustenie kontrol na vlastnom počítači

Spustite to, čo spúšťa úloha `build-test` , aby vás červený výsledok pipeline nikdy neprekvapil.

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

Potom spustite offline kontrolu projektu. Nevyžaduje prihlásenie: zástupné hodnoty zastupujú projekt Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Príkaz skončí s kódom 0, ak prešla aspoň jedna kontrola a žiadna nezlyhala, s kódom 1, ak zlyhala ktorákoľvek kontrola, a s kódom 2, ak boli preskočené všetky kontroly. `azd env new` nastaví nové prostredie ako predvolené, takže po dokončení odstráňte priečinok `.azure/offline` a spustite `azd env select <your-environment>` , aby ste sa vrátili k svojmu prostrediu.

## Krok 2: Opätovné spustenie prípadov smoke testov

`smoke-cases.json` má rovnaký formát ako súbor používaný v pracovnom postupe kurzu pre smoke testy. Každý prípad odošle prompt do koncového bodu Responses agenta a skontroluje odpoveď:

| Kontrola | Význam |
| --- | --- |
| `status` | Stavový kód HTTP sa musí zhodovať. |
| `contains_any` | Musí sa vyskytovať aspoň jedno zo slov. |
| `contains_all` | Musia sa vyskytovať všetky slová. |
| `contains_none` | Nesmie sa vyskytovať žiadne zo slov. |

Pri porovnávaní sa nerozlišuje veľkosť písmen, takže agent môže odpoveď formulovať inak. `save_response_id_as` a `use_previous_response_id` prepájať dve kolá, čím `threading-turn-2` kontroluje, či si agent pamätá, čo ste povedali.

Prípady smoke testov udržujte krátke a lacné. Dokazujú, že agent funguje a drží sa svojej oblasti pôsobnosti. Kvalitu posudzujú vyhodnotenia.

Pipeline spúšťa tieto prípady pomocou akcie `JFolberth/ai-smoketest` . Rovnaký spúšťací skript môžete na svojom notebooku spustiť s pripnutím na ten istý commit. Najprv nasaďte agenta a zistite verziu, ktorú vytvoril:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Výstup `show` obsahuje identifikátory, preto čítajte iba polia, ktoré potrebujete: `name`, `version` a `status`.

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

Nahraďte `--agent-version 1` verziou `show` uvedenou vo výstupe. Ak chcete otestovať verziu, ktorú obsluhuje koncový bod, príznak vynechajte. Nastavte `FOUNDRY_PROJECT_ENDPOINT` na `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Po dokončení odstráňte `smoke-tests.py` . Ide o stiahnutú kópiu, nie o súčasť lekcie.

## Krok 3: Prihlásenie GitHubu do Azure bez tajného kľúča

OpenID Connect (OIDC) umožňuje pracovnému postupu vymeniť krátkodobý token GitHubu za token Azure. Heslo nikde neukladáte. Azure dôveruje **združeným povereniam** ktoré určujú, že tokeny z tohto úložiska s týmto subjektom môžu konať ako táto aplikácia. Akcia `azure/login` vykoná výmenu. `azd config set auth.useAzCliAuth true` potom nastaví azd tak, aby opätovne použil túto reláciu Azure CLI.

Identitu môžete vytvoriť dvoma spôsobmi:

| | `azd pipeline config` | Ručne (na portáli alebo `az`) |
| --- | --- | --- |
| Náročnosť | Jeden interaktívny príkaz. | Viac krokov. |
| Roly | Predvolene prideľuje roly Contributor a User Access Administrator. `--principal-role` mení roly. | Pridelíte roly uvedené v Learn: **Foundry User** a **Contributor** v projekte Foundry. |
| Združené poverenia | Iba subjekty pre vetvu a požiadavku na zlúčenie. | Jedno pre každý používaný subjekt vrátane prostredí. |
| Premenné | Zapisuje premenné úložiska. | Zapíšete ich vy. |
| Vhodné na | učenie v predplatnom sandboxu. | zdieľané a produkčné predplatné. |

### Čo `azd pipeline config` robí

`azd pipeline config` je interaktívne. Nemožno ho spustiť s `--no-prompt`, ani keď azd v CI samo zapne režim bez výziev. Keďže mení vášho tenanta, táto lekcia ho **nespustila** . Nasledujúci opis vychádza z pomocníka príkazu a zdrojového kódu azd 1.40.2.

```bash
azd pipeline config
```

Príkaz:

1. vytvorí alebo opätovne použije (`--principal-id`, `--principal-name`)registráciu aplikácie Microsoft Entra a hlavný názov služby.
2. Priradí jej roly. Predvolene ide o Contributor a User Access Administrator v rámci vášho predplatného, čo je oveľa viac, než nasadzovacia pipeline potrebuje.
3. Pridá združené poverenia s vydavateľom `https://token.actions.githubusercontent.com` a publikom `api://AzureADTokenExchange`. Subjektmi sú `repo:<owner>/<repo>:pull_request`, vaša aktuálna vetva a `main`.
4. Nastaví premenné úložiska **premenné**, , nie tajomstvá: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` a `AZURE_CLIENT_ID`. Tieto identifikátory nie sú povereniami. Tajomstvá pochádzajú iba z `pipeline.secrets` v `azure.yaml`.
5. Pridá úvodný pracovný postup `.github/workflows/azure-dev.yml` ak vaše úložisko zatiaľ žiadny nemá. Nie je pripnutý a má na najvyššej úrovni `id-token: write`, preto namiesto neho použite šablóny z tejto lekcie.

Nevytvára **sa** federované poverenia pre prostredia GitHub. Ak ste používali staršiu verziu azd a vaše parametre Bicep alebo Terraform obsahujú úvodzovky, spätné lomky alebo nové riadky, po aktualizácii na azd 1.40.2 ho spustite znova, pretože toto vydanie zmenilo spôsob ukladania týchto hodnôt (pozrite si poznámky k vydaniu v [Zdroje](#sources)).

Nepoužívajte `--auth-type client-credentials` pre túto pipeline. Vytvára dlhodobo platný tajný kľúč, presne tomu sa OIDC vyhýba.

### Pridanie poverení prostredia

Úloha, ktorá deklaruje `environment:` získa predmet OIDC `repo:<owner>/<repo>:environment:<name>`. Každé z troch prostredí v šablónach potrebuje vlastné federované poverenie:

| Úloha | Prostredie | Predmet |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Uložte to ako `credential-production.json`, potom zopakujte postup pre ďalšie dve prostredia s ich vlastným názvom a predmetom. Tento krok sa v rámci lekcie nevykonal:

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

Potom priraďte identite roly, ktoré Learn uvádza pre nasadenie kódu: **Foundry User** a **Contributor**, v cieľovom projekte Foundry. Priraďte rolu na úrovni projektu, nie predplatného. Nasadenia kontajnerov vyžadujú ďalšie roly Azure Container Registry. Pre produkciu použite samostatný projekt Foundry a ideálne aj samostatnú identitu.

## Krok 4: Vytvorenie prostredí a premenných

Vytvorte prostredia v časti **Nastavenia** > **Prostredia**:

| Prostredie | Používa sa v | Ochrana |
| --- | --- | --- |
| `evaluation` | Živé vyhodnotenie žiadosti o zlúčenie | Požadovaní kontrolujúci. Žiadosť o zlúčenie z toho istého úložiska môže upraviť súbor workflow, takže toto schválenie bráni tomu, aby sa neskontrolovaný kód dostal do Azure. |
| `staging` | Nasadenie do prípravného prostredia | Vetvy nasadenia: `main` iba. |
| `production` | Povýšenie do produkcie | Požadovaní kontrolujúci (najviac šesť), **Zabrániť vlastnému schváleniu**, vetvy nasadenia: `main` iba. |

Úloha `environment:` určuje, premenné a tajomstvá ktorého prostredia bude čítať, a tajomstvá prostredia sa úlohe sprístupnia až po úspešnom schválení. Preto šablóny čítajú hodnoty Foundry z každého prostredia. Jedinou výnimkou je `AGENT_EVAL_ENABLED`: `live-eval` úlohy `if:` sa vyhodnocuje ešte pred určením jej prostredia, takže tento prepínač musí byť **premenná úložiska** .

Pridajte tieto premenné do **každého** prostredia, pričom použite hodnoty určené pre dané prostredie. Použite `gh variable set` alebo stránku nastavení:

| Názov | Hodnota |
| --- | --- |
| `AZURE_CLIENT_ID` | ID aplikácie (klienta) registrácie aplikácie. |
| `AZURE_TENANT_ID` | ID vášho nájomníka Entra. |
| `AZURE_SUBSCRIPTION_ID` | Predplatné, v ktorom sa nachádza projekt Foundry. |
| `AZURE_LOCATION` | Oblasť projektu, napríklad `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID prostriedku Azure projektu, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | názov nasadeného modelu v tomto projekte, napríklad `gpt-5.1`. |
| `VECTOR_STORE_ID` | Vektorové úložisko, v ktorom agent z lekcie 4 vyhľadáva. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Potom zapnite živé vyhodnotenie. Zostane vypnuté, kým nenastavíte túto premennú úložiska:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Tajomstvá alebo premenné?

| Hodnota | Uložiť ako | Prečo |
| --- | --- | --- |
| ID klienta, nájomníka a predplatného | Premenná (alebo tajomstvo prostredia, ak to vaša organizácia uprednostňuje) | Identifikujú identitu. Nie sú to poverenia: o tom, kto sa môže prihlásiť, rozhoduje predmet federovaného poverenia. Šablóny čítajú `secrets.X || vars.X`, takže sú vhodné obe možnosti. |
| Koncový bod Foundry, ID projektu, názov modelu | Premenná | Konfigurácia. |
| Heslá, kľúče, tajomstvá klienta | Nikde. | OIDC ich odstraňuje. Ak nejaké pridáte, uložte ho ako tajomstvo prostredia a nikdy ho nevypisujte. |

## Krok 5: Kopírovanie a prispôsobenie šablón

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

Pred odoslaním zmien upravte tieto položky:

| Kde | Čo |
| --- | --- |
| `env:` na začiatku každého súboru | `AGENT_DIR`, `SERVICE` (názov služby v `azure.yaml`), `SMOKE_CASES`a pripnuté verzie. |
| `paths:` filtre | Filtre nedokážu čítať `env`, preto zmeňte aj doslovné cesty. |
| `PASS_RATE`, `MAX_ROWS` | Prah brány a limit veľkosti množiny údajov v `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` a vlastnú množinu údajov. |

Každá akcia v šablónach je pripnutá na úplný identifikátor SHA potvrdenia, pričom verzia je uvedená v koncovom komentári. Každé pripnutie si overte sami. Príkaz vypíše potvrdenie, na ktoré ukazuje značka:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Pre `actions/checkout` na `v7.0.1` vypíše `3d3c42e5aac5ba805825da76410c181273ba90b1`, hodnotu použitú v šablónach.

## Ako funguje workflow nasadenia

`deploy-hosted-agent.yml` sa spúšťa pri odoslaní zmien do `main` , ktoré menia agenta, testovacie prípady alebo workflow, a tiež na požiadanie. Premenné na najvyššej úrovni `permissions` sú prázdne. Každá úloha si vyžiada len to, čo potrebuje, a prístup k `id-token: write`.

### Zostavenie a testovanie

`build-test` nemá prístup k Azure. Nainštaluje závislosti agenta, spustí jeho jednotkové testy (a zlyhá, ak žiadne testy neexistujú, pretože pipeline bez testov nič nekontroluje), overí `smoke-cases.json` pomocou `jq`a potom spustí `azd ai agent doctor --local-only` s náhradnými hodnotami.

### Nasadenie do prípravného prostredia

`deploy-staging` sa spúšťa v prostredí `staging` , vždy len jedna úloha naraz (`cancel-in-progress: false`, takže novšie spustenie počká a nepreruší nasadenie uprostred). Prihlási sa pomocou OIDC a potom:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` sa spúšťa na novom runneri, takže workflow nastaví všetky hodnoty, ktoré agent potrebuje: `azure.yaml` potrebuje: nájomníka, koncový bod a ID projektu, nasadený model a vektorové úložisko. Workflow zapíše výstup `show` do súboru v adresári `$RUNNER_TEMP` a vypíše iba verziu a stav. Stav musí byť `active`. Testovacie prípady sa potom spustia presne oproti tejto verzii.

Pred nasadením workflow overí, že `azure.yaml` je uvedený v `.agentignore`agenta. azd zabalí `azure.yaml` spolu s kódom, ak ho nevylúčite, a produkčná úloha upraví `azure.yaml` v pracovnom priestore runnera. Bez vylúčenia by zmena smerovania upravila balík a vytvorila novú verziu.

### Povýšenie do produkcie

`promote-production` čaká na kontrolujúcu osobu. Kontrolujúca osoba môže schváliť zmenu až niekoľko hodín po jej odoslaní, preto sa úloha spustí s kontrolou: ak `main` má novšie potvrdenie než to, ktoré toto spustenie zostavilo, úloha sa zastaví. Namiesto toho schváľte novšie spustenie. Potom:

1. **Zistiť, ktorú verziu práve poskytuje produkcia.** Nový runner nemá pre agenta žiadny stav azd, preto sa úloha opýta rozhrania Foundry REST API, ktorú verziu poskytuje koncový bod. Odpoveď 404 znamená, že ide o prvé vydanie.
2. **Pripnúť produkciu k tejto verzii.** Koncový bod sleduje najnovšiu verziu, pokiaľ selektor neurčuje inú verziu, a `azd deploy` použije selektor v `azure.yaml`. Úloha preto zapíše pravidlo so 100-percentným podielom pre aktuálnu verziu do `azure.yaml`, potom spustí `azd ai agent endpoint update "$SERVICE" --force --no-prompt` a skontroluje výsledok pomocou `azd ai agent endpoint show "$SERVICE" -o json`. Nevytvorí sa žiadna nová verzia.
3. **Nasadiť kandidáta.** `azd deploy --no-prompt` vytvorí novú verziu. Produkcia naďalej poskytuje pripnutú verziu.
4. **Otestovať kandidáta** v relácii pripnutej ku konkrétnej verzii. Pripnutá relácia zostane pri kandidátovi, kým beží jeho výpočtová kapacita. Po uplynutí časového limitu nečinnosti (predvolene 15 minút) sa obnoví na verzii koncového bodu.
5. **Povýšiť.** Zapísať pravidlo so 100-percentným podielom pre kandidáta a znova spustiť `endpoint update` .
6. **Overiť.** Nová požiadavka bez relácie musí byť obslúžená povýšenou verziou. Odpoveď ju uvádza v `agent_reference.version`.
7. **Znova otestovať tak, ako ju vidia klienti**, bez verzie.
8. **Vrátiť zmenu pri zlyhaní.** Ak po povýšení zlyhá ktorýkoľvek krok, úloha znova pripne predchádzajúcu verziu. Kandidáta nikdy neodstráni. Pozrite si [rollback.md](rollback.md).

Dôležité sú tri podrobnosti a opakovanie tejto lekcie potvrdilo každú z nich:

- Selektor je doslovný. azd nerozbalí `${VAR}` vnútri `agentEndpoint`, takže úloha upraví súbor v pracovnom priestore runnera. Táto úprava sa nikdy neuloží do potvrdenia.
- Selektor prijíma jedno pravidlo so 100-percentným podielom. Rozdelenie medzi dve pravidlá bolo odmietnuté s HTTP 400, preto šablóny smerujú všetku prevádzku na jednu verziu.
- Prvé vydanie nemožno podmieniť bránou. Nie je čo pripnúť a predvolený selektor poskytuje najnovšiu verziu. Schválenie a test v prípravnom prostredí ju stále chránia.

## Krok 6: Podmienenie žiadostí o zlúčenie vyhodnotením

`evaluate-agent.yml` má dve úlohy.

**`offline-checks`** sa spúšťa pri každej žiadosti o zlúčenie vrátane žiadostí z forkov. Spustí testy agenta, overí testovacie prípady, skontroluje, či definícia vyhodnotenia obsahuje jeden cieľ agenta a aspoň jeden evaluátor, a zlyhá, ak je množina údajov prázdna, obsahuje riadok bez `query`alebo viac než `MAX_ROWS` riadkov. Nespotrebúva žiadne tokeny.

**`live-eval`** sa spúšťa, iba ak sú splnené všetky tieto podmienky: premenná úložiska `AGENT_EVAL_ENABLED` je `true`, žiadosť o zlúčenie pochádza z toho istého úložiska, nie je konceptuálna a jej autorom nie je Dependabot. Žiadosti o zlúčenie z forkov a od Dependabota nedostávajú žiadne tajomstvá ani token OIDC, takže sa k tejto úlohe nikdy nedostanú. Úloha:

1. Nasadí kód žiadosti o zlúčenie ako **dočasného agenta** s názvom `<agent>-pr<number>-<run id>`, pričom službe priradí nový názov v kópii súboru `azure.yaml`na runneri. Každá žiadosť o zlúčenie testuje svoj vlastný kód a nikdy sa nedotkne skutočného agenta.
2. Otestuje dočasného agenta. Päť nenákladných požiadaviek overí, či nasadenie funguje, ešte predtým, než vyhodnotenie spotrebuje tokeny hodnotiteľa.
3. Zaregistruje vyhodnotenie pod názvom jedinečným pre dané spustenie, spustí ho a počká:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Vytvorí artefakt **s dôkazmi** pomocou `evals/evidence.jq`, zapíše súhrnnú tabuľku do úlohy a pri zlyhaní brány označí kontrolu za neúspešnú.
5. Vždy, aj pri zlyhaní alebo zrušení, odstráni vyhodnotenie a dočasného agenta:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Ako funguje miera úspešnosti

`--fail-on "pass-rate=0.8"` vydelí počet úspešných riadkov celkovým počtom riadkov. Neúspešné, chybové aj preskočené riadky sa započítavajú proti výsledku, takže jeden nefunkčný riadok zaváži rovnako ako jedna nesprávna odpoveď.

Definícia v `evals/azure.eval.yaml` používa vstavaný evaluátor `builtin.relevance` , ktorý hodnotí každú odpoveď na škále od 1 do 5. Riadok je úspešný, keď jeho skóre dosiahne prah evaluátora, ktorý je 3, pokiaľ nenastavíte `initializationParameters.threshold`. Opakovanie potvrdilo, že prah nastavený pre konkrétny evaluátor sa rešpektuje. Model hodnotiteľa pochádza z `MODEL_DEPLOYMENT`, takže spustenie nepotrebuje žiadne ďalšie nasadenie.

Pri opakovaní zabrali čas dve podrobnosti:

- **Namapovať odpoveď na `{{sample.output_text}}`.** Predvolené mapovanie odosiela `sample.output_items`, čo spôsobuje chybu v riadkoch, v ktorých agent zavolal hosťovaný nástroj MCP. Chybové riadky sa započítavajú proti miere úspešnosti.
- **Pri prvom spustení použiť názov vyhodnotenia, nie jeho ID.** `azd ai eval run start` vyžaduje `--eval <name>` a `--path`. Príkaz `create` na novom runneri vždy vytvorí novú skupinu vyhodnotení, preto má každé spustenie vlastný názov a skupinu odstráni.

### Návratové kódy

Learn uvádza, že príkaz skončí s kódom 1 pri nedostatočnej kvalite aj pri prevádzkovej chybe. Pri opakovaní s azd 1.40.2 a `azure.ai.evaluations` 1.0.0-beta.2 skončil s kódom **2** pri nedostatočnej kvalite a **1** pri prevádzkovej chybe. Workflow považuje každý nenulový návratový kód za zlyhanie, takže nezávisí od rozdielu medzi nimi. Vaše vlastné skripty by mali postupovať rovnako.

### Čo obsahuje dôkaz

Surový export obsahuje úplné odpovede agenta, odkaz na report a používateľské meno, preto ho pracovný postup nikdy nenahráva. `evals/evidence.jq` kopíruje iba zoznam povolených údajov: nastavenia brány, stav a počty behov, využitie tokenov a pri každom riadku dopyt, verziu agenta, evaluátora, skóre, prahovú hodnotu, označenie a dôvod posudzovateľa skrátený na 300 znakov. Dôvod môže citovať niekoľko slov z odpovede, preto s týmto artefaktom zaobchádzajte ako s citlivým údajom. Uchováva sa 14 dní. Surové súbory sa odstránia v kroku čistenia.

### Spustite bránu sami

Predtým, než začnete dôverovať CI, spustite bránu nad nasadeným agentom. `evals/azure.eval.yaml` cieľové umiestnenia `dev-onboarding`.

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

Prevezmite `<run-id>` z výstupu `run start` Kódu ukončenia brány odovzdajte `--arg gate_exit`. `export.json` obsahuje úplné odpovede a odkaz na report, preto je vylúčený zo sledovania Gitom. Po dokončení ho odstráňte. V prostredí PowerShell nahraďte `"$FOUNDRY_PROJECT_ENDPOINT"` za `$env:FOUNDRY_PROJECT_ENDPOINT` a použite `cd lesson-13-agent-cicd\evals`.

### Alternatívy (Beta)

Learn opisuje aj `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), ktoré prijíma ID agentov ako `name:version`. Je v stave **Beta**, ide o pohyblivú značku a táto lekcia ju nespustila. Ak ju použijete, pripnite ju ku kontrolovanému commitu, rovnako ako každú inú akciu v tomto dokumente.

### Poznámka k rozhraniu Evals API

OpenAI Python SDK zobrazuje upozornenie, že rozhranie Evals API platformy OpenAI je zastarané a bude vypnuté 30. novembra 2026. Evaluácie v tejto lekcii sa napriek tomu úspešne spustili 10. decembra 2026 a stránky Learn pre `azd ai eval` a GitHub Action, skontrolované v ten deň, zastaranie nespomínajú. Táto lekcia používa `azd ai eval`, postup, ktorý Learn dokumentuje pre kanály. Predtým, než na ňom začnete stavať, znovu si prečítajte stránky Learn v časti [Zdroje](#sources) a sledujte prípadné zmeny.

## Ochrana vetiev

Chráňte `main` v časti **Nastavenia** > **Vetvy** (alebo v pravidlách):

- Vyžadujte pred zlúčením pull request a schválenie od vlastníkov kódu. Pridajte záznam `CODEOWNERS` pre `.github/workflows/` aby zmeny pracovného postupu museli skontrolovať ľudia zodpovední za kanál.
- Vyžadujte kontroly stavu **Offline kontroly** a **Vyhodnotenie agenta pull requestu**.
- Pred zlúčením vyžadujte aktuálnosť vetiev.
- Blokujte nútené odosielanie zmien aj odstraňovanie vetiev.

Povinná úloha, ktorá je **preskočená** hlási stav `Success` a neblokuje zlúčenie. Takto prejdú bránou aktívneho prostredia pull requesty z forkov, koncepty pull requestov a prípady, keď nie je nastavená hodnota `AGENT_EVAL_ENABLED` Pri príspevkoch z forkov skontrolujte zmenu a potom odošlite vetvu do svojho repozitára, aby pull request pochádzal z toho istého repozitára a spustil bránu. Chýbajúce `AGENT_EVAL_ENABLED` považujte za vypnutú bránu, nie za úspešnú kontrolu.

## Riadenie nákladov

| Opatrenie | Ako ho používajú šablóny |
| --- | --- |
| Filtre ciest | Oba pracovné postupy sa spustia iba pri zmene agenta, evaluácie, testovacích prípadov alebo súboru pracovného postupu. |
| Súbežnosť | Evaluácia zruší starší beh toho istého pull requestu. Úlohy nasadenia sa namiesto toho zaradia do frontu, takže nasadenie sa nikdy nepreruší uprostred. |
| Pravidlá preskakovania | Koncepty pull requestov, pull requesty z forkov ani pull requesty od Dependabotu nikdy nespustia úlohu v aktívnom prostredí. |
| Prepínač | Úloha v aktívnom prostredí zostáva vypnutá, kým `AGENT_EVAL_ENABLED` nemá hodnotu `true`. |
| Limit počtu riadkov | `MAX_ROWS` (25) zlyhá offline úloha ešte pred spotrebovaním akýchkoľvek tokenov. |
| Malé množiny údajov | Evaluácia s piatimi riadkami spotrebovala približne 10 až 12 tisíc tokenov posudzovateľa a trvala 50 až 75 sekúnd. |

Volania posudzovateľa sa započítavajú do limitu tokenov za minútu nasadenia, takže dva pull requesty vyhodnocované súčasne môžu na malom nasadení dostať HTTP 429. Ak sa to stane, použite pre CI samostatné nasadenie. Ak runner zlyhá pred krokom čistenia, dočasný agent a evaluácia zostanú. Z času na čas odstráňte zvyšky: agenti majú názvy `<agent>-pr<number>-<run id>`, evaluácie `pr<number>-<run id>-<attempt>`. Odstránením evaluácie sa neodstráni množina údajov, ktorú čítala: po opätovnom spustení príkazov z tejto lekcie zostali v projekte množiny údajov s názvami `eval-data-<timestamp>` zodpovedajúcimi `evals/dataset.jsonl` , preto odstráňte aj tie (pozri [Vyčistenie](#clean-up)). Nespúšťajte brány pull requestov podľa plánu. Priebežné vyhodnocovanie produkčného prostredia je [Lekcia 12](../lesson-12-production-monitoring/README.md).

## Vrátenie zmien

`rollback.md` je prevádzkový postup. Stručne: návrat k predchádzajúcej verzii je zmena smerovania, nie opätovné nasadenie. Pripnite koncový bod k poslednej funkčnej verzii pomocou `azd ai agent endpoint update`a potom overte, ktorá verzia odpovedá. Neodstraňujte chybnú verziu v zhone. Learn výslovne uvádza, že odstránenie nie je návratom k predchádzajúcej verzii.

## Zabezpečte kanál

| Postup | Dôvod |
| --- | --- |
| Pripnite každú akciu k úplnému SHA commitu a zaň pridajte komentár s verziou | Značky sa menia. Ak je značka napadnutá, spustí sa vo vašom kanáli s vašimi oprávneniami. |
| Povoľte Dependabotu aktualizovať pripnuté verzie | Pozrite si úryvok nižšie. Aktualizuje SHA aj komentár súčasne. |
| Zapnite pravidlo repozitára, ktoré pre akcie vyžaduje úplné SHA commitov | Platforma potom odmietne nepripnutú akciu namiesto toho, aby sa spoliehala na kontrolu. |
| `permissions: {}` na začiatok a potom pre každú úlohu | Úloha nedostane nič, o čo nepožiadala. `id-token: write` sa zobrazí iba v úlohách, ktoré sa prihlasujú do Azure. |
| `persist-credentials: false` pri checkout | Token úlohy nezostáva v repozitári, do ktorého sa vykonal checkout. |
| Nikdy nepoužívajte `pull_request_target` s kódom z pull requestu | Spúšťa sa s tajnými údajmi. Tieto šablóny používajú `pull_request`. |
| Nikdy nevkladajte `${{ github.event.* }}` text do `run:` | Nedôveryhodné názvy a názvy vetiev sa môžu stať kódom shellu. Odovzdávajte ich cez `env:`. |
| Nevypisujte `azd env get-values` ani nespracovaný výstup `azd ai agent show` výstup | Obsahujú ID a koncové body. Vypíšte iba dve potrebné polia. |
| Nedávajte ID do blokov krokov `env:` ktoré nedokážete skryť | GitHub vypíše hodnoty `env:` kroku na začiatku jeho denníka, preto šablóny odovzdávajú ID behov prostredníctvom súborov v `$RUNNER_TEMP`. |
| Zmeny v `.github/workflows/` kontrolujte prostredníctvom vlastníkov kódu | Pull request z toho istého repozitára môže upraviť pracovný postup, ktorý získa prístup do Azure. Schválenie v prostredí `evaluation` je druhým kontrolným opatrením. |

Dependabot číta pracovné postupy iba z `.github/workflows/`, preto najprv skopírujte šablóny. Uložte ich ako `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Riešenie problémov

| Príznak | Príčina | Riešenie |
| --- | --- | --- |
| `azure/login` zlyhá s chybou `AADSTS70021`, nenašiel sa zodpovedajúci záznam federovanej identity | Predmet OIDC úlohy nemá federované poverenie. Úlohy s `environment:` používajú predmet prostredia a `azd pipeline config` ich nevytvára. | Pridajte poverenie pre `repo:<owner>/<repo>:environment:<name>` ([krok 3](#add-the-environment-credentials)). |
| `azure/login` nedokáže získať token ID | Úlohe chýba oprávnenie `id-token: write`. | Pridajte toto oprávnenie iba danej úlohe. |
| `azd deploy` alebo `azd ai agent delete` zlyhá s chybou autorizácie (zvyčajne HTTP 403) | Identita nemá rolu Foundry User ani Contributor v projekte. | Priraďte obe roly na úrovni projektu. |
| `azd ai agent show` zlyhá v novom prostredí azd | `show` číta hodnoty, ktoré `azd deploy` zapisuje do prostredia azd, a v novom runneri zatiaľ žiadne nie sú. | Spustite `show` po `azd deploy` v tej istej úlohe. `azd ai agent endpoint show` funguje v novom prostredí. |
| `azd ai agent doctor` (bez `--local-only`) zlyhá pri **Hosťovaní agenti sú aktívni** | Agent ešte nebol nasadený do daného projektu. | Spustite `azd deploy`. Kanál používa iba `--local-only` pred nasadením. |
| „Zastaviť, ak dorazil novší commit“ | Schválili ste alebo znova spustili starší beh. | Schváľte najnovší beh. Návrat k predchádzajúcej verzii znamená opätovné pripnutie, nie opätovné spustenie ([rollback.md](rollback.md)). |
| Testovací prípad zlyhá pri `contains_any` | Ide buď o skutočnú regresiu, alebo sa zmenilo znenie. | Prečítajte si odpoveď v denníku úlohy a spustite rovnaký prípad z notebooku ([krok 2](#step-2-replay-the-smoke-cases)), potom opravte pokyny alebo rozšírte zoznam slov. |
| Evaluácia má `errored` riadkov | Predvolené mapovanie odpovedí nezvláda riadky s volaniami nástrojov. | Mapujte `response` na `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` zlyhá | Prvé spustenie vyžaduje názov evaluácie a `--path`. | Odovzdajte názov, ako to robí pracovný postup. |
| Krok brány skončí s kódom 2 | Porušenie kvality (pozri [Kódy ukončenia](#exit-codes)). | Prečítajte si tabuľku v súhrne úlohy a potom opravte agenta alebo prahovú hodnotu. |
| `azd ai eval` upozorňuje, že sa nepodarilo načítať stav rozšírenia | `delete` sa spustilo mimo projektu azd. Upozornenie je neškodné. | Ignorujte ho. Skontrolujte, či bola evaluácia odstránená. |
| Evaluácia narazí na HTTP 429 | Kvóta nasadenia posudzovateľa je vyčerpaná. | Počkajte a spustite znova, zvýšte kvótu alebo použite samostatné nasadenie pre CI. |
| „Žiadne testy/test_*.chyba py“ | Agent nemá jednotkové testy. | Pridajte testy. Kanál bez testov nič nekontroluje. |
| Zvyšní agenti s názvami `<agent>-pr<number>-<run id>` | Krok čistenia sa nespustil. | Odstráňte ich na portáli Foundry. |

## Vyčistenie

Ak ste si na precvičenie vytvorili skutočný kanál, odstráňte vytvorené prostriedky:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Prvý príkaz odstráni agenta, ktorého `dev-onboarding` služba v `azure.yaml` opisuje, vrátane všetkých jeho verzií. Spustite ho v priečinku agenta: azd vyhľadá názov služby v `azure.yaml`, takže ak sa názov agenta líši od názvu služby, príkaz ho odmietne. Pridajte `--version <number>` na odstránenie jednej verzie. `azd ai eval delete` odstráni evaluáciu a jej behy, nie množinu údajov, ktorú čítala. Množiny údajov s názvami `eval-data-<timestamp>` a riadkami zodpovedajúcimi vášmu `evals/dataset.jsonl` zostávajú v projekte, preto ich tiež vypíšte a odstráňte. Príkazy pre množiny údajov pochádzajú zo samostatného rozšírenia Beta a `azure.ai.dataset` lekcia [9](../lesson-9-agent-optimizer/README.md#clean-up) ukazuje, ako ho nainštalovať, aké príkazy použiť a prečo pred odstránením podľa predpony skontrolovať riadky množiny údajov. Potom odstráňte prostredia v časti **Nastavenia** > **Prostredia** a premennú `AGENT_EVAL_ENABLED` a odstráňte skopírované pracovné postupy. Odstránením registrácie aplikácie sa odstránia jej federované poverenia.

## Čo bolo overené

Overené 10. decembra 2026 s azd 1.40.2, `azure.ai.agents` 1.3.1 a `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Spustenie v aktívnom prostredí** v skúšobnom projekte Microsoft Foundry: príkazy pracovných postupov sa spustili manuálne s identitou vývojára:

- Prevzatie lekcie 4 `azure.yaml` do dočasného priečinka pomocou `azd ai agent init --template`, potom `azd deploy --no-prompt`.
- Päť testovacích prípadov (5 z 5 úspešných), prostredníctvom skriptu runnera v [Kroku 2](#step-2-replay-the-smoke-cases) aj ako obyčajná požiadavka v [`rollback.md`](rollback.md), v bash aj PowerShell.
- Pripnutie koncového bodu k verzii, nasadenie novej verzie, jej povýšenie, kontrola obsluhovanej verzie cez `agent_reference.version`, návrat k predchádzajúcej verzii a `azd ai agent delete --version`.
- Zmena `.agentignore` : vlastný `.agentignore`, `azd package` z lekcie 4 umiestňuje `azure.yaml` do balíka kódu. Po vylúčení `azure.yaml` sa zmenou výberu verzie a opätovným spustením `azd deploy --no-prompt` nevytvorila žiadna nová verzia.
- Brána evaluácie: `create`, `run start`, `run show --wait --fail-on`, `run output export`a `delete`, vrátane filtra dôkazov, prahovej hodnoty pre jednotlivých evaluátorov a kódov ukončenia.
- Postup vytvárania dočasného agenta pre každý pull request vrátane čistenia.
- `azd ai agent doctor --local-only` (7 úspešných, 0 neúspešných, 8 preskočených).

**Overené offline:** `tests/test_agent_cicd.py` analyzuje oba pracovné postupy a kontroluje pripnuté verzie, povolenia, spúšťače, dymové testy, súbory vyhodnotenia, filter dôkazov a príkazy a príznaky v tomto súbore README. `actionlint` Verzia 1.7.12 so ShellCheckom nehlásila pri žiadnej zo šablón žiadne problémy.

**Nespustené:**

- Spustenie pracovného postupu na infraštruktúre GitHubu, takže neboli otestované schvaľovania prostredia, prihlasovanie cez OIDC z bežiaceho nástroja, správanie súbežných úloh počas čakania na schválenie ani nahrávanie artefaktov.
- `azd pipeline config` a `az ad app federated-credential create`. Ich popisy vychádzajú z textu pomocníka a zdrojového kódu azd.
- Táto `microsoft/ai-agent-evals` akcia.
- Minimálna množina rolí Azure. Pri opakovanom spustení sa použila identita vývojára.
- Či sa odstránením agenta odstráni aj jeho identita agenta v Entra.
- Samostatné prípravné a produkčné projekty. Pri opakovanom spustení sa pre obe fázy použil jeden projekt.

## Zdroje

- [Nastavenie CI/CD pre hostované agenty pomocou Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (ukážka)
- [Nastavenie CI/CD pre hostovaného agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Ako spustiť vyhodnotenie v GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (ukážka)
- [Spúšťanie vyhodnotení agentov pomocou CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (ukážka)
- [Prehľad rozšírenia Microsoft Foundry evaluations](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Presun hostovaných agentov do produkcie pomocou Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Správa hostovaných agentov](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Životný cyklus vývoja agenta v Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Hostované agenty v Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Plán ukončovania podpory modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Overovanie v Azure z GitHub Actions pomocou OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Preskúmajte podporu CI/CD v Azure Developer CLI/potrubí](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Poznámky k vydaniu azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Informácie o posilnení zabezpečenia pomocou OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Správa prostredí na nasadenie](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referenčná príručka k zabezpečenému používaniu](https://docs.github.com/en/actions/reference/security/secure-use)
- [Udržiavanie akcií v aktuálnom stave pomocou Dependabotu](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Používanie podmienok na riadenie spúšťania úloh](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) a [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Ďalšie kroky

- Po vydaní sledujte agenta: [Lekcia 12: monitorovanie produkcie](../lesson-12-production-monitoring/README.md).
- Pred ďalším vydaním vylepšite agenta na základe jeho sledovaní: [Lekcia 9: Optimalizátor agenta](../lesson-9-agent-optimizer/README.md).
- Spúšťajte naplánované úlohy pre svojho agenta: [Lekcia 10: rutiny](../lesson-10-routines/README.md).
- Pridajte agentovi pamäť a zručnosti: [Lekcia 14: pamäť a zručnosti](../lesson-14-memory-and-skills/README.md).
- Vráťte sa k samotnému nasadeniu: [Lekcia 4](../lesson-4-agentdeployment/README.md) a [Lekcia 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->