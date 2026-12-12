# Lekcia 13: Nasadzovanie agentov pomocou CI/CD

V lekciách 4 a 5 ste agenta Developer Onboarding nasadili ručne pomocou `azd deploy`. Pri prvom vydaní to funguje. Pri desiatom už nie: nikto si nepamätá, ktorá verzia je nasadená, nikto znova nespúšťa kontroly a chybná zmena výzvy sa dostane k používateľom skôr, než si ju niekto prečíta.

V tejto lekcii okolo toho istého agenta vytvoríte pipeline. Vyhodnotí sa každá požiadavka na zlúčenie. Každé zlúčenie sa zostaví, otestuje, nasadí do prípravného prostredia, otestuje dymovým testom a do produkcie sa nasadí až po schválení človekom. Získate dva pracovné postupy GitHub Actions pripravené na skopírovanie, súbor dymových testov, ktoré môžete spustiť na svojom notebooku, jednoduché vyhodnotenie a postup na vrátenie zmien.

> **Stav:** overené 10. decembra 2026. Rozšírenie `azd ai eval` príkazu (rozšírenia `azure.ai.evaluations` 1.0.0-beta.2) a akcia `microsoft/ai-agent-evals` GitHub Action sú **v beta verzii**, a časti pokynov Learn pre CI/CD pre hostované agentov sú označené ako **(preview)**. Príkazy a výstupy sa môžu zmeniť. Stránky Learn sú uvedené v časti [Zdroje](#sources).

> **Čo je overené:** offline testy v `tests/test_agent_cicd.py` a `actionlint` kontrolujú obe šablóny pracovných postupov. Príkazy spúšťané pracovnými postupmi boli ručne opätovne spustené v dočasnom projekte Microsoft Foundry s azd 1.40.2 a `azure.ai.agents` 1.3.1. **Nebolo spustené žiadne pracovné postupy na GitHub-hosted runneri a `azd pipeline config` nebolo spustené.** Úplný zoznam nájdete v časti [Čo je overené](#what-is-validated).

## Ciele vzdelávania

Po absolvovaní tejto lekcie budete vedieť:

- Vysvetliť, v čom sa doručovanie agenta líši od doručovania bežnej aplikácie.
- Nastaviť prihlasovanie GitHubu do Azure bez hesla (OIDC)a presne vedieť, čo vytvorí `azd pipeline config` .
- Podmieňovať zlúčenie požiadaviek úspešnou mierou vyhodnotenia pomocou `azd ai eval`.
- Nasadiť do prípravného prostredia, spustiť dymové testy a po schválení nasadiť do produkcie bez smerovania prevádzky na neotestovanú verziu.
- Vrátiť zmeny nasmerovaním koncového bodu na známu funkčnú verziu.
- Udržať pipeline lacnú, bezpečnú pre požiadavky na zlúčenie z forkov a odolnú voči útokom na dodávateľský reťazec.

## Predpoklady

| Potrebujete | Prečo |
| --- | --- |
| Hostovaného agenta z lekcie 4, nasadeného aspoň raz | Pipeline nasadzuje `lesson-4-agentdeployment/hosted-agent`. |
| [lekcie 3](../lesson-3-agent-evals/README.md) (vyhodnotenia) | Brána opätovne využíva princíp hodnotení skórovaných posudzovateľom. |
| Repozitár GitHubu, ktorý môžete spravovať, s prostrediami | Prostredia obsahujú schválenia a premenné pre jednotlivé fázy. V rámci plánu GitHub Free sú prostredia dostupné iba pre verejné repozitáre. |
| Azure Developer CLI (`azd`) 1.40.2 alebo novšia | Šablóny pripínajú verziu 1.40.2. |
| Rozšírenie `azure.ai.agents` rozšírenia (1.3.1) | Nainštalujte ho pomocou `azd extension install azure.ai.agents --version 1.3.1`. |
| Rozšírenie `azure.ai.evaluations` rozšírenia (**beta verzia**, 1.0.0-beta.2) | Nainštalujte ho pomocou `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Balík rozšírenia ho neobsahuje, preto ho nainštalujte samostatne. `microsoft.foundry` Balík rozšírenia ho neobsahuje, preto ho nainštalujte samostatne. |
| Python 3.13 | Testy agenta z lekcie 4 sa v CI spúšťajú v Pythone 3.13. |
| GitHub CLI (`gh`) | Nastavuje premenné a overuje pripnuté verzie akcií. |
| `jq` a `yq` (voliteľné) | Opätovne spustite kroky pracovného postupu na svojom počítači. Šablóny používajú kópie, ktoré už sú na GitHub-hosted runneroch. |
| Oprávnenie vytvoriť registráciu aplikácie Microsoft Entra a priradiť roly v projekte Foundry | OIDC potrebuje identitu pre pipeline. Ak nemôžete, požiadajte správcu. |

Šablóny načítavajú názov nasadenia modelu z premennej `MODEL_DEPLOYMENT` a kurz používa `gpt-5.1` pre chat a na posudzovanie vyhodnotenia. Modely sa vyraďujú podľa zverejneného harmonogramu, preto si pozrite [harmonogram vyraďovania modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) skôr, než vyberiete nasadenie pre pipeline, ktorá bude bežať celé mesiace.

## Ako sa doručovanie agenta líši od doručovania aplikácie

Pipeline agenta má rovnaké fázy ako každá iná: zostavenie, testovanie, nasadenie, vydanie. Mení sa to, čo môže každá fáza zaručiť.

| Oblasť | Pipeline bežnej aplikácie | Pipeline agenta |
| --- | --- | --- |
| Čo znamená úspešný test | Rovnaký vstup, rovnaký výstup. Overujete zhodu. | Rovnaká výzva zakaždým vytvorí inak formulovanú odpoveď. **Dymové prípady** používajú voľné porovnávanie podreťazcov bez rozlišovania veľkosti písmen, aby dokázali, že agent funguje a zostáva v rámci svojej roly. Hodnotenie **vyhodnotenie** hodnotí kvalitu: model posudzovateľa ohodnotí odpovede v súbore údajov a brána kontroluje mieru úspešnosti, nie to, či je „všetko zelené“. |
| Čo sa zmení bez commitu | Takmer nič: závislosti sú uzamknuté. | Nasadenie modelu (verzie sa vyraďujú, mení sa kvóta), koncové body nástrojov a obsah vektorového úložiska. Rovnaký commit sa môže budúci týždeň správať inak, preto spúšťajte kontroly aj podľa harmonogramu ([lekcia 12](../lesson-12-production-monitoring/README.md)). |
| Nasadenie verzus vydanie | Nasadenie je vydaním. | `azd deploy` vytvorí novú, nemennú verziu agenta **verziu**. Koncový bod agenta obsluhuje najnovšiu verziu, pokiaľ nepripnete konkrétnu. Vydanie je zmena smerovania, preto najprv pripnite produkčnú verziu. |
| Vrátenie zmien | Znova nasadiť starú zostavu. | Nasmerovať koncový bod na staršiu verziu. Verzie zostávajú zachované, kým ich neodstránite, a čísla verzií sa nikdy nepoužívajú znova. |
| Identity | Jedna identita nasadenia. | Identita pipeline nasadzuje. Vlastná identita každého agenta volá modely a nástroje počas behu. Každému prideľte iba potrebné roly. |
| Prostredia | Často jedna aplikácia s viacerými slotmi. | Learn odporúča jeden projekt Foundry pre každé prostredie. |
| Cena testovacieho spustenia | Minúty procesora. | Aj tokeny modelu. Vyhodnotenie s piatimi riadkami použilo približne 10 až 12 tisíc tokenov posudzovateľa a pri opätovnom spustení pre túto lekciu trvalo asi minútu. |

## Čo obsahuje táto lekcia

| Cesta | Čo to je |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push do `main`: zostavenie a testovanie, nasadenie do prípravného prostredia, dymové testy a potom nasadenie do produkcie po schválení. |
| `workflows/evaluate-agent.yml` | Brána požiadaviek na zlúčenie: offline kontroly pre všetkých, živé vyhodnotenie pre požiadavky na zlúčenie z toho istého repozitára. |
| `smoke-cases.json` | Päť dymových prípadov, ktoré možno opätovne spustiť a ktoré zodpovedajú formátu používanému dymovým pracovným postupom kurzu. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definícia vyhodnotenia a jeho päťriadkový súbor údajov. |
| `evals/evidence.jq` | Vytvorí artefakt s dôkazmi z povoleného zoznamu, takže odpovede agenta nikdy neopustia dané spustenie. |
| `rollback.md` | Postup na vrátenie zmien. |

Pracovné postupy sa nachádzajú v tomto priečinku, nie v `.github/workflows/`, takže sa nikdy nespúšťajú v repozitári kurzu. Ak ich chcete používať, skopírujte ich do vlastného repozitára ([krok 5](#step-5-copy-and-adapt-the-templates)).

## Pipeline v skratke

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Brána | Kde | Zastaví pipeline, keď |
| --- | --- | --- |
| Jednotkové testy | `build-test`, `offline-checks` | Zlyhá ktorýkoľvek test agenta alebo agent nemá žiadne testy. |
| `azd ai agent doctor --local-only` | `build-test` | Definícia projektu alebo súbory na zabalenie sú poškodené. Bez prihlásenia do Azure. |
| Dymové prípady | `deploy-staging`, `promote-production` | Nasadená verzia neodpovedá alebo prekračuje rámec svojej roly. |
| Miera úspešnosti vyhodnotenia | `live-eval` | Prejde menej než 80 percent riadkov. |
| Schválenie prostredia | `evaluation`, `production` | Požadovaný kontrolór neschválil nasadenie. |
| Kontrola obsluhovanej verzie | `promote-production` | Koncový bod neobsluhuje verziu, ktorú ste práve nasadili. |

## Krok 1: Spustite kontroly na svojom počítači

Spustite to, čo spúšťa úloha `build-test` , aby vás neúspešná pipeline neprekvapila.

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

Potom spustite offline kontrolu projektu. Nevyžaduje prihlásenie: namiesto projektu Foundry sa použijú zástupné hodnoty.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Príkaz skončí s kódom 0, ak aspoň jedna kontrola prešla a žiadna nezlyhala, s kódom 1, ak zlyhala ktorákoľvek kontrola, a s kódom 2, ak sa preskočili všetky kontroly. `azd env new` nastaví nové prostredie ako predvolené, takže po dokončení odstráňte priečinok `.azure/offline` a spustite `azd env select <your-environment>` aby ste sa vrátili k svojmu.

## Krok 2: Opätovne spustite dymové prípady

`smoke-cases.json` má rovnaký formát ako súbor používaný dymovým pracovným postupom kurzu. Každý prípad odošle výzvu na koncový bod Responses agenta a skontroluje odpoveď:

| Kontrola | Význam |
| --- | --- |
| `status` | Stav HTTP sa musí zhodovať. |
| `contains_any` | Musí sa objaviť aspoň jedno zo slov. |
| `contains_all` | Musia sa objaviť všetky slová. |
| `contains_none` | Nesmie sa objaviť žiadne zo slov. |

Pri porovnávaní sa ignoruje veľkosť písmen, takže agent môže odpoveď formulovať inak. `save_response_id_as` a `use_previous_response_id` spoja dva ťahy konverzácie, čím `threading-turn-2` overí, či si agent pamätá, čo ste povedali.

Dymových prípadov používajte málo a udržte ich lacné. Dokazujú, že agent funguje a zostáva v rámci svojej roly. Kvalitu hodnotí vyhodnotenie.

Pipeline spúšťa tieto prípady pomocou akcie `JFolberth/ai-smoketest` . Rovnaký spúšťací skript, pripnutý na rovnaký commit, môžete spustiť aj na svojom notebooku. Najprv nasaďte agenta a zistite verziu, ktorú vytvoril:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Výstup `show` obsahuje identifikátory, preto načítajte iba potrebné polia: `name`, `version` a `status`.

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

Nahraďte `--agent-version 1` nahlásenou verziou `show` . Ak chcete otestovať verziu obsluhovanú koncovým bodom, príznak vynechajte. Nastavte `FOUNDRY_PROJECT_ENDPOINT` na `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Po dokončení odstráňte `smoke-tests.py` . Ide o stiahnutú kópiu, nie o súčasť lekcie.

## Krok 3: Umožnite GitHubu prihlásiť sa do Azure bez tajného kľúča

OpenID Connect (OIDC) umožňuje pracovného postupu vymeniť krátkodobý token GitHubu za token Azure. Heslo nikam neukladáte. Azure dôveruje **združeným povereniam** ktoré určujú, že tokeny z tohto repozitára s týmto subjektom môžu vystupovať ako táto aplikácia. Akcia `azure/login` vykoná výmenu. `azd config set auth.useAzCliAuth true` potom nastaví azd tak, aby znova použil túto reláciu Azure CLI.

Identitu môžete vytvoriť dvoma spôsobmi:

| | `azd pipeline config` | Manuálne (portál alebo `az`) |
| --- | --- | --- |
| Náročnosť | Jeden interaktívny príkaz. | Viac krokov. |
| Roly | Predvolene udeľuje roly Contributor a User Access Administrator. `--principal-role` mení roly. | Udelíte roly uvedené v Learn: **Foundry User** a **Contributor** v projekte Foundry. |
| Združené poverenia | Iba subjekty vetiev a požiadaviek na zlúčenie. | Jedno pre každý použitý subjekt vrátane prostredí. |
| Premenné | Zapisuje premenné repozitára. | Zapisujete ich vy. |
| Vhodné na | Učenie v testovacom predplatnom. | Zdieľané a produkčné predplatné. |

### Čo `azd pipeline config` robí

`azd pipeline config` je interaktívne. Nemožno ho spustiť s `--no-prompt`, a to ani vtedy, keď azd v CI samo zapne režim bez výziev. Keďže mení vášho tenanta, táto lekcia ho **nespustila** . Nasledujúci opis vychádza z pomocníka príkazu a zdrojového kódu azd 1.40.2.

```bash
azd pipeline config
```

Príkaz:

1. vytvorí alebo opätovne použije (`--principal-id`, `--principal-name`)registráciu aplikácie a objekt service principal v Microsoft Entra.
2. Priradí jej roly. Predvolene ide o roly Contributor a User Access Administrator v rámci vášho predplatného, čo je oveľa viac, než potrebuje nasadzovacia pipeline.
3. Pridá združené poverenia s vydavateľom `https://token.actions.githubusercontent.com` a publikom `api://AzureADTokenExchange`. Subjektmi sú `repo:<owner>/<repo>:pull_request`, vaša aktuálna vetva a `main`.
4. Nastaví premenné **repozitára**, , nie tajné kľúče: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` a `AZURE_CLIENT_ID`. Tieto identifikátory nie sú povereniami. Tajné kľúče pochádzajú iba z `pipeline.secrets` v `azure.yaml`.
5. Pridá úvodný súbor `.github/workflows/azure-dev.yml` ak váš repozitár žiadny nemá. Nie je pripnutý na konkrétnu verziu a má vlastnosť najvyššej úrovne `id-token: write`, preto namiesto neho použite šablóny z tejto lekcie.

Nevytvára **žiadne** federované poverenia pre prostredia GitHubu. Ak ste používali staršiu verziu azd a vaše parametre Bicep alebo Terraform obsahujú úvodzovky, spätné lomky alebo nové riadky, po aktualizácii na azd 1.40.2 to spustite znova, pretože toto vydanie zmenilo spôsob ukladania týchto hodnôt (pozrite si poznámky k vydaniu v [Zdroje](#sources)).

Nepoužívajte `--auth-type client-credentials` pre túto pipeline. Vytvorí dlhodobo platné tajomstvo, čomu sa OIDC práve vyhýba.

### Pridanie poverení prostredia

Úloha, ktorá deklaruje `environment:` získa predmet OIDC `repo:<owner>/<repo>:environment:<name>`. Každé z troch prostredí v šablónach potrebuje vlastné federované poverenie:

| Úloha | Prostredie | Predmet |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Uložte to ako `credential-production.json`, potom to zopakujte pre zvyšné dve s ich vlastným názvom a predmetom. Tento krok sa v rámci lekcie nespustil:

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

Potom identite udeľte roly, ktoré Learn uvádza na nasadenie kódu, **Používateľ Foundry** a **Prispievateľ**, v cieľovom projekte Foundry. Priradenie obmedzte na projekt, nie na predplatné. Nasadenia kontajnerov potrebujú ďalšie roly Azure Container Registry. Na produkciu použite samostatný projekt Foundry a ideálne aj samostatnú identitu.

## Krok 4: Vytvorenie prostredí a premenných

Vytvorte prostredia v časti **Nastavenia** > **Prostredia**:

| Prostredie | Používa sa v | Ochrana |
| --- | --- | --- |
| `evaluation` | Živé vyhodnotenie žiadosti o zlúčenie | Povinní kontrolujúci. Žiadosť o zlúčenie z toho istého úložiska môže upraviť súbor pracovného postupu, preto toto schválenie bráni tomu, aby sa neskontrolovaný kód dostal do Azure. |
| `staging` | Nasadenie do prípravného prostredia | Vetvy nasadenia: `main` iba. |
| `production` | Nasadenie do produkcie | Povinní kontrolujúci (najviac šesť), **Zabrániť vlastnej kontrole**, vetvy nasadenia: `main` iba. |

Hodnota `environment:` úlohy určuje, ktoré premenné a tajomstvá prostredia číta, a tajomstvá prostredia sú úlohe dostupné až po úspešnom schválení. Preto šablóny čítajú hodnoty Foundry z každého prostredia. Jedinou výnimkou je `AGENT_EVAL_ENABLED`: `live-eval` úlohy `if:` sa vyhodnotí ešte pred určením jej prostredia, takže tento prepínač musí byť **úložiska** premennou.

Pridajte tieto premenné do **každého** prostredia s vlastnými hodnotami pre dané prostredie. Použite `gh variable set` alebo stránku nastavení:

| Názov | Hodnota |
| --- | --- |
| `AZURE_CLIENT_ID` | aplikačné (klientské) ID. |
| `AZURE_TENANT_ID` | ID vášho nájomníka Entra. |
| `AZURE_SUBSCRIPTION_ID` | Predplatné, v ktorom sa nachádza projekt Foundry. |
| `AZURE_LOCATION` | Oblasť projektu, napríklad `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID prostriedku Azure daného projektu, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | názov nasadenia modelu v danom projekte, napríklad `gpt-5.1`. |
| `VECTOR_STORE_ID` | Vektorové úložisko, v ktorom agent z lekcie 4 vyhľadáva. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Potom zapnite živé vyhodnocovanie. Je vypnuté, kým nenastavíte túto premennú úložiska:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Tajomstvá alebo premenné?

| Hodnota | Uložiť ako | Dôvod |
| --- | --- | --- |
| ID klienta, nájomníka a predplatného | Premenná (alebo tajomstvo prostredia, ak to vaša organizácia uprednostňuje) | Identifikujú identitu. Nie sú to poverenia: o tom, kto sa môže prihlásiť, rozhoduje predmet federovaného poverenia. Šablóny čítajú `secrets.X || vars.X`, takže sú vhodné obe možnosti. |
| Koncový bod Foundry, ID projektu, názov modelu | Premenná | Konfigurácia. |
| Heslá, kľúče, tajomstvá klienta | Nikde. | OIDC ich odstraňuje. Ak nejaké pridáte, uložte ich ako tajomstvo prostredia a nikdy ich nevypisujte. |

## Krok 5: Skopírovanie a úprava šablón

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

Pred odoslaním zmeňte tieto hodnoty:

| Kde | Čo |
| --- | --- |
| `env:` na začiatku každého súboru | `AGENT_DIR`, `SERVICE` (názov služby v `azure.yaml`), `SMOKE_CASES`a pripnuté verzie. |
| `paths:` filtruje | Filtre nedokážu čítať `env`, preto zmeňte aj doslovné cesty. |
| `PASS_RATE`, `MAX_ROWS` | Prah brány a limit veľkosti množiny údajov v `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` a vlastná množina údajov. |

Každá akcia v šablónach je pripnutá ku kompletnému SHA potvrdenia, pričom verzia je uvedená v záverečnom komentári. Každé pripnutie si overte. Príkaz vypíše potvrdenie, na ktoré ukazuje značka:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Pre `actions/checkout` na adrese `v7.0.1` vypíše `3d3c42e5aac5ba805825da76410c181273ba90b1`, teda hodnotu v šablónach.

## Ako funguje pracovný postup nasadenia

`deploy-hosted-agent.yml` sa spustí pri odoslaní zmien do `main` ktoré menia agenta, testovacie prípady alebo pracovný postup, ako aj na požiadanie. Premenné najvyššej úrovne `permissions` sú prázdne. Každá úloha žiada len o to, čo potrebuje, a iba dve úlohy nasadenia získajú `id-token: write`.

### Zostavenie a testovanie

`build-test` nemá prístup k Azure. Nainštaluje závislosti agenta, spustí jeho jednotkové testy (a zlyhá, ak testy chýbajú, pretože pipeline bez testov nič nekontroluje), overí platnosť `smoke-cases.json` pomocou `jq`, potom spustí `azd ai agent doctor --local-only` s náhradnými hodnotami.

### Nasadenie do prípravného prostredia

`deploy-staging` sa spúšťa v `staging` prostredí, vždy po jednej úlohe (`cancel-in-progress: false`, takže novšie spustenie počká namiesto prerušenia nasadenia uprostred). Prihlási sa pomocou OIDC a potom:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` sa spúšťa v novom prostredí, preto pracovný postup nastaví všetky hodnoty, ktoré agent `azure.yaml` potrebuje: nájomníka, koncový bod a ID projektu, nasadenie modelu a vektorové úložisko. Pracovný postup zapíše výstup `show` do súboru v rámci `$RUNNER_TEMP` a vypíše iba verziu a stav. Stav musí byť `active`. Testovacie prípady sa potom spustia presne na tejto verzii.

Pred nasadením pracovný postup skontroluje, či je `azure.yaml` uvedený v `.agentignore`agenta. azd zabalí `azure.yaml` spolu s kódom, ak ho nevylúčite, a produkčná úloha upraví `azure.yaml` v pracovnom priestore spúšťacieho prostredia. Bez vylúčenia by zmena smerovania zmenila balík a vytvorila novú verziu.

### Nasadenie do produkcie

`promote-production` čaká na kontrolujúceho. Kontrolujúci môže schváliť nasadenie až niekoľko hodín po odoslaní zmien, preto sa úloha začína poistkou: ak `main` obsahuje novší commit než ten, ktorý zostavil tento beh, zastaví sa. Namiesto toho schváľte novší beh. Potom:

1. **Zistí aktuálne obsluhovanú produkčnú verziu.** Nové spúšťacie prostredie nemá stav azd pre agenta, preto sa úloha opýta rozhrania REST API Foundry, ktorú verziu obsluhuje koncový bod. Kód 404 znamená, že ide o prvé vydanie.
2. **Pripne produkciu k tejto verzii.** Koncový bod používa najnovšiu verziu, pokiaľ výber verzie neurčuje inak, a `azd deploy` použije výber v `azure.yaml`. Úloha preto zapíše do `azure.yaml`pravidlo so 100 % prevádzky pre aktuálnu verziu, potom spustí `azd ai agent endpoint update "$SERVICE" --force --no-prompt` a overí výsledok pomocou `azd ai agent endpoint show "$SERVICE" -o json`. Nevytvorí sa žiadna nová verzia.
3. **Nasadí kandidáta.** `azd deploy --no-prompt` vytvorí novú verziu. Produkcia naďalej obsluhuje pripnutú verziu.
4. **Otestuje kandidáta** v relácii pripnutej ku konkrétnej verzii. Pripnutá relácia zostáva pri kandidátovi, kým beží jeho výpočtová kapacita. Po uplynutí časového limitu nečinnosti (predvolene 15 minút) sa vráti k verzii koncového bodu.
5. **Povýši.** Zapíše pravidlo so 100 % prevádzky pre kandidáta a znova spustí `endpoint update` .
6. **Overí.** Nová požiadavka bez relácie musí byť obslúžená povýšenou verziou. Odpoveď uvádza jej verziu v `agent_reference.version`.
7. **Znova otestuje spôsob, akým ju vidia klienti**, bez zadania verzie.
8. **Vráti zmenu pri zlyhaní.** Ak ktorýkoľvek krok po povýšení zlyhá, úloha znova pripne predchádzajúcu verziu. Kandidáta nikdy neodstráni. Pozrite si [rollback.md](rollback.md).

Dôležité sú tri podrobnosti, ktoré sa všetky prejavili aj pri prehratí tejto lekcie:

- Výber je doslovný. azd nerozbalí `${VAR}` vo vnútri `agentEndpoint`, takže úloha upraví súbor v pracovnom priestore spúšťacieho prostredia. Táto úprava sa nikdy neodošle do úložiska.
- Výber prijíma jedno pravidlo so 100 % prevádzkou. Dvojpravidlové rozdelenie bolo odmietnuté s HTTP 400, preto šablóny smerujú všetku prevádzku na jednu verziu.
- Prvé vydanie nemožno chrániť bránou. Nie je čo pripnúť a predvolený výber obsluhuje najnovšiu verziu. Schválenie a testovanie v prípravnom prostredí ho stále chránia.

## Krok 6: Kontrola žiadostí o zlúčenie pomocou vyhodnotenia

`evaluate-agent.yml` má dve úlohy.

**`offline-checks`** sa spúšťa pri každej žiadosti o zlúčenie vrátane tých z forkov. Spustí testy agenta, overí platnosť testovacích prípadov, skontroluje, či definícia vyhodnotenia obsahuje jeden cieľového agenta a aspoň jedného hodnotiteľa, a zlyhá, ak je množina údajov prázdna, obsahuje riadok bez `query`alebo má viac než `MAX_ROWS` riadkov. Nespotrebúva žiadne tokeny.

**`live-eval`** sa spustí, iba ak platia všetky tieto podmienky: premenná úložiska `AGENT_EVAL_ENABLED` je nastavená na `true`, žiadosť o zlúčenie pochádza z toho istého úložiska, nejde o koncept a autorom nie je Dependabot. Žiadosti o zlúčenie z forkov a od Dependabota nedostávajú žiadne tajomstvá ani token OIDC, takže sa k tejto úlohe nikdy nedostanú. Úloha:

1. Nasadí kód žiadosti o zlúčenie ako **dočasného agenta** s názvom `<agent>-pr<number>-<run id>`tak, že službe pridelí nový názov v kópii súboru `azure.yaml`v spúšťacom prostredí. Každá žiadosť o zlúčenie otestuje vlastný kód a nikdy nezasiahne skutočného agenta.
2. Otestuje dočasného agenta. Päť nenákladných požiadaviek preukáže, že nasadenie funguje, skôr než vyhodnotenie spotrebuje tokeny hodnotiteľa.
3. Zaregistruje vyhodnotenie pod názvom jedinečným pre daný beh, spustí ho a počká:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Vytvorí **dôkazový** artefakt pomocou `evals/evidence.jq`, zapíše súhrnnú tabuľku do úlohy a zlyhá, ak kontrola neprešla.
5. Vždy, aj pri zlyhaní alebo zrušení, odstráni vyhodnotenie a dočasného agenta:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Ako funguje miera úspešnosti

`--fail-on "pass-rate=0.8"` vydelí počet úspešných riadkov celkovým počtom riadkov. Neúspešné, chybové aj preskočené riadky sa započítavajú proti výsledku, takže jeden chybný riadok zaváži rovnako ako jedna nesprávna odpoveď.

Definícia v `evals/azure.eval.yaml` používa vstavaný `builtin.relevance` hodnotiteľ, ktorý každú odpoveď ohodnotí od 1 do 5. Riadok je úspešný, keď jeho skóre dosiahne prah hodnotiteľa, ktorý je 3, ak nenastavíte `initializationParameters.threshold`. Prehratie potvrdilo, že prah pre jednotlivého hodnotiteľa sa uplatňuje. Model hodnotiteľa sa určuje z `MODEL_DEPLOYMENT`, takže beh nepotrebuje žiadne ďalšie nasadenie.

Pri prehratí zdržali dve podrobnosti:

- **Namapujte odpoveď na `{{sample.output_text}}`.** Predvolené mapovanie posiela `sample.output_items`, čo spôsobuje chyby v riadkoch, v ktorých agent zavolal hostovaný nástroj MCP. Chybové riadky znižujú mieru úspešnosti.
- **Pri prvom behu použite názov vyhodnotenia, nie jeho ID.** `azd ai eval run start` potrebuje `--eval <name>` a `--path`. Príkaz `create` vždy vytvorí novú skupinu vyhodnotení, preto má každý beh vlastný názov a svoju skupinu odstráni.

### Návratové kódy

Learn uvádza, že príkaz skončí s kódom 1 pri prekročení hranice kvality aj pri prevádzkovej chybe. Pri prehratí azd 1.40.2 s `azure.ai.evaluations` 1.0.0-beta.2 skončil s kódom **2** pri prekročení hranice kvality a s kódom **1** pri prevádzkovej chybe. Pracovný postup považuje každý nenulový návratový kód za zlyhanie, takže nezávisí od tohto rozdielu. Rovnako by sa mali správať aj vaše skripty.

### Čo obsahujú dôkazy

Surový export obsahuje úplné odpovede agenta, odkaz na report a meno používateľa, takže ho workflow nikdy nenahráva. `evals/evidence.jq` kopíruje iba povolený zoznam: nastavenia brány, stav a počty behov, využitie tokenov a pri každom riadku dotaz, verziu agenta, hodnotiteľa, skóre, prah, štítok a dôvod posudzovateľa skrátený na 300 znakov. Dôvod môže citovať niekoľko slov z odpovede, preto považujte artefakt za citlivý. Uchováva sa 14 dní. Surové súbory sa odstránia v kroku čistenia.

### Spustite bránu sami

Skôr než začnete dôverovať CI, spustite bránu voči nasadenému agentovi. `evals/azure.eval.yaml` cieľov `dev-onboarding`.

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

Prevezmite `<run-id>` z výstupu. Kód ukončenia brány odovzdajte `run start` . `--arg gate_exit`. `export.json` obsahuje úplné odpovede a odkaz na report, preto je v súbore .gitignore. Po dokončení ho odstráňte. V PowerShelli nahraďte `"$FOUNDRY_PROJECT_ENDPOINT"` za `$env:FOUNDRY_PROJECT_ENDPOINT` a použite `cd lesson-13-agent-cicd\evals`.

### Alternatívy (Beta)

Learn opisuje aj `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), ktorá prijíma ID agentov ako `name:version`. Je **Beta**, pohyblivý tag a táto lekcia ju nespustila. Ak ju prijmete, pripnite ju na skontrolovaný commit, ako každú inú akciu v tomto návode.

### Poznámka k rozhraniu Evals API

OpenAI Python SDK zobrazuje upozornenie, že rozhranie Evals API platformy OpenAI je zastarané a bude vypnuté 30. novembra 2026. Vyhodnotenia v tejto lekcii sa napriek tomu 10. decembra 2026 úspešne dokončili a stránky Learn pre `azd ai eval` a GitHub Action, skontrolované v ten deň, zastaranie nespomínajú. Táto lekcia používa `azd ai eval`, cestu, ktorú Learn dokumentuje pre pipeline. Predtým, než na nej začnete stavať, znova si prečítajte stránky Learn v časti [Zdroje](#sources) a sledujte prípadné zmeny.

## Ochrana vetiev

Chráňte `main` v časti **Nastavenia** > **Vetvy** (alebo v súbore pravidiel):

- Vyžadujte pull request pred zlúčením a schválenie od vlastníkov kódu. Pridajte záznam `CODEOWNERS` pre `.github/workflows/` aby zmeny workflowu museli skontrolovať ľudia, ktorí zodpovedajú za pipeline.
- Vyžadujte kontroly stavu **Offline kontroly** a **Vyhodnoťte agenta v pull requeste**.
- Vyžadujte, aby boli vetvy pred zlúčením aktuálne.
- Blokujte vynútené pushnutia a odstraňovanie.

Povinná úloha, ktorá je **preskočená** sa hlási ako `Success` a neblokuje zlúčenie. Takto prejdú živou bránou pull requesty z forkov, koncepty pull requestov a prípady, keď nie je nastavené `AGENT_EVAL_ENABLED` sa obíde živá brána. Pri príspevkoch z forkov skontrolujte zmenu a potom odošlite vetvu do svojho úložiska, aby pull request pochádzal z toho istého úložiska a spustil bránu. Chýbajúce `AGENT_EVAL_ENABLED` považujte za vypnutú bránu, nie za úspešnú.

## Riadenie nákladov

| Opatrenie | Ako ho používajú šablóny |
| --- | --- |
| Filtre ciest | Oba workflowy sa spustia iba vtedy, keď sa zmení agent, vyhodnotenie, testovacie prípady alebo súbor workflowu. |
| Súbežnosť | Vyhodnotenie zruší starší beh toho istého pull requestu. Úlohy nasadenia sa namiesto toho zaradia do frontu, takže nasadenie sa nikdy nepreruší uprostred. |
| Pravidlá na preskočenie | Koncepty pull requestov, pull requesty z forkov a pull requesty od Dependabota nikdy nespustia živú úlohu. |
| Prepínač | Živá úloha zostane vypnutá, kým `AGENT_EVAL_ENABLED` nie je `true`. |
| Limit počtu riadkov | `MAX_ROWS` (25) zlyhá offline úloha ešte pred použitím akýchkoľvek tokenov. |
| Malé množiny údajov | Vyhodnotenie s piatimi riadkami použilo približne 10 až 12 tisíc tokenov posudzovateľa a trvalo 50 až 75 sekúnd. |

Volania posudzovateľa sa započítavajú do kvóty tokenov za minútu nasadenia, takže pri súbežnom vyhodnocovaní dvoch pull requestov môže malé nasadenie vrátiť HTTP 429. Ak sa to stane, použite pre CI samostatné nasadenie. Ak runner skončí ešte pred krokom čistenia, dočasný agent a vyhodnotenie zostanú. Z času na čas odstráňte zvyšky: agenti majú názvy `<agent>-pr<number>-<run id>`a vyhodnotenia `pr<number>-<run id>-<attempt>`. Odstránením vyhodnotenia sa neodstráni množina údajov, z ktorej čítalo: po opätovnom spustení príkazov z tejto lekcie zostali v projekte množiny údajov s názvami `eval-data-<timestamp>` ktorých sa zhodovali s `evals/dataset.jsonl` , preto odstráňte aj tie (pozrite si [Čistenie](#clean-up)). Nespúšťajte brány pull requestov podľa plánu. Priebežné vyhodnocovanie produkcie je [Lekcia 12](../lesson-12-production-monitoring/README.md).

## Vrátenie zmien

`rollback.md` je príručka postupu. Stručne: vrátenie zmien je zmena smerovania, nie opätovné nasadenie. Pripnite koncový bod na poslednú funkčnú verziu pomocou `azd ai agent endpoint update`, potom overte, ktorá verzia odpovedá. Zlú verziu neodstraňujte unáhlene. Learn výslovne uvádza, že odstránenie nie je vrátenie zmien.

## Zabezpečenie pipeline

| Postup | Prečo |
| --- | --- |
| Pripnite každú akciu na úplné SHA commitu a verziu uveďte v záverečnom komentári | Tagy sa menia. Kompromitovaný tag sa vo vašej pipeline spustí s vašimi oprávneniami. |
| Nechajte Dependabot aktualizovať pripnuté verzie | Pozrite si úryvok nižšie. Aktualizuje SHA aj komentár súčasne. |
| Zapnite politiku úložiska, ktorá pre akcie vyžaduje úplné SHA commitov | Platforma potom odmietne nepripnutú akciu namiesto toho, aby sa spoliehala na kontrolu. |
| `permissions: {}` na začiatku a potom pre každú úlohu | Úloha nedostane nič, o čo nepožiadala. `id-token: write` sa objavuje iba v úlohách, ktoré sa prihlasujú do Azure. |
| `persist-credentials: false` pri checkout-e | Token úlohy nezostane v prevzatom úložisku. |
| Nikdy nepoužívajte `pull_request_target` s kódom z pull requestu | Spúšťa sa s tajnými údajmi. Tieto šablóny používajú `pull_request`. |
| Nikdy nevkladajte text `${{ github.event.* }}` do `run:` | Nedôveryhodné názvy a názvy vetiev sa môžu stať kódom shellu. Odovzdávajte ich cez `env:`. |
| Nevypisujte `azd env get-values` ani nespracovaný `azd ai agent show` výstup | Obsahujú ID a koncové body. Vypíšte iba dve potrebné polia. |
| ID uchovávajte mimo blokov `env:` krokov, ktoré nemôžete skryť | GitHub vypisuje hodnoty `env:` kroku na začiatku jeho denníka, preto šablóny odovzdávajú ID behov prostredníctvom súborov v `$RUNNER_TEMP`. |
| Zmeny v `.github/workflows/` kontrolujte prostredníctvom vlastníkov kódu | Pull request z toho istého úložiska môže upraviť workflow, ktorý získava prístup do Azure. Prostredie `evaluation` jeho schválenie je druhou kontrolou. |

Dependabot číta workflowy iba v `.github/workflows/`, preto najprv skopírujte šablóny. Uložte to ako `.github/dependabot.yml`:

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
| `azure/login` zlyhá s chybou `AADSTS70021`, neexistuje zodpovedajúci záznam federovanej identity | Predmet OIDC úlohy nemá federované poverenie. Úlohy, ktoré používajú `environment:` používajú predmet prostredia a `azd pipeline config` takéto poverenia nevytvára. | Pridajte poverenie pre `repo:<owner>/<repo>:environment:<name>` ([krok 3](#add-the-environment-credentials)). |
| `azure/login` nedokáže získať token ID | Úlohe chýba `id-token: write`. | Pridajte toto oprávnenie iba danej úlohe. |
| `azd deploy` alebo `azd ai agent delete` zlyhá s chybou autorizácie (zvyčajne HTTP 403) | Identita nemá v projekte rolu Foundry User ani Contributor. | Priraďte obe roly na úrovni projektu. |
| `azd ai agent show` zlyhá v čerstvom prostredí azd | `show` číta hodnoty, ktoré `azd deploy` zapisuje do prostredia azd, a v čerstvom runneri zatiaľ žiadne nie sú. | Spustite `show` po `azd deploy` v tej istej úlohe. `azd ai agent endpoint show` funguje v čerstvom prostredí. |
| `azd ai agent doctor` (bez `--local-only`) zlyhá pri **Hostované agenty sú aktívne** | Agent ešte nebol nasadený do daného projektu. | Spustite `azd deploy`. Pipeline používa iba `--local-only` pred nasadením. |
| „Zastaviť, ak pristál novší commit“ | Schválili ste alebo znova spustili starší beh. | Schváľte najnovší beh. Vrátenie zmien znamená opätovné pripnutie verzie, nie opätovné spustenie ([rollback.md](rollback.md)). |
| Testovací prípad zlyhá na `contains_any` | Buď ide o skutočný regresný problém, alebo sa zmenilo znenie. | Prečítajte si odpoveď v denníku úlohy a spustite rovnaký prípad z počítača ([krok 2](#step-2-replay-the-smoke-cases)), potom opravte pokyny alebo rozšírte zoznam slov. |
| Vyhodnotenie má `errored` riadkov | Predvolené mapovanie odpovedí spôsobuje chyby pri riadkoch s volaniami nástrojov. | Mapujte `response` na `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` zlyhá | Prvé spustenie vyžaduje názov vyhodnotenia a `--path`. | Odovzdajte názov, ako to robí workflow. |
| Krok brány skončí s kódom 2 | Došlo k prekročeniu kvalitatívneho limitu (pozrite si [Kódy ukončenia](#exit-codes)). | Prečítajte si súhrnnú tabuľku úlohy a potom opravte agenta alebo prah. |
| `azd ai eval` upozorňuje, že stav rozšírenia sa nepodarilo načítať | `delete` sa spustilo mimo projektu azd. Upozornenie nie je závažné. | Ignorujte ho. Overte, či bolo vyhodnotenie odstránené. |
| Vyhodnotenie narazí na HTTP 429 | Kvóta nasadenia posudzovateľa je vyčerpaná. | Počkajte a spustite znova, zvýšte kvótu alebo použite pre CI samostatné nasadenie. |
| Chyba „No tests/test_*.py“ | Agent nemá jednotkové testy. | Pridajte testy. Pipeline bez testov nič nekontroluje. |
| Zvyšné agenty s názvami `<agent>-pr<number>-<run id>` | Krok čistenia sa nespustil. | Odstráňte ich na portáli Foundry. |

## Čistenie

Ak ste si na precvičenie vytvorili skutočnú pipeline, odstráňte vytvorené položky:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Prvý príkaz odstráni agenta, ktorého `dev-onboarding` služba v `azure.yaml` opisuje, vrátane všetkých jeho verzií. Spustite ho v priečinku agenta: azd vyhľadá názov služby v `azure.yaml`, takže názov agenta odlišný od názvu služby bude odmietnutý. Pridajte `--version <number>` na odstránenie jednej verzie. `azd ai eval delete` odstráni vyhodnotenie a jeho behy, nie množinu údajov, z ktorej čítalo. Množiny údajov s názvami `eval-data-<timestamp>` ktorých riadky zodpovedajú vášmu `evals/dataset.jsonl` zostanú v projekte, preto ich tiež vypíšte a odstráňte. Príkazy pre množiny údajov pochádzajú zo samostatného rozšírenia Beta a `azure.ai.dataset` rozšírenie [Lekcia 9](../lesson-9-agent-optimizer/README.md#clean-up) ukazuje, ako ho nainštalovať, uvádza príkazy a vysvetľuje, prečo pred odstránením podľa predpony treba skontrolovať riadky množiny údajov. Potom odstráňte prostredia v **Nastavenia** > **Prostredia** a `AGENT_EVAL_ENABLED` premennú a odstráňte skopírované workflowy. Odstránením registrácie aplikácie sa odstránia jej federované poverenia.

## Čo bolo overené

Overené 10. decembra 2026 s azd 1.40.2, `azure.ai.agents` 1.3.1 a `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Spustite naživo** voči jednorazovému projektu Microsoft Foundry: ručne spustite príkazy používané workflowmi s identitou vývojára:

- Prevzatie lekcie 4 `azure.yaml` do dočasného priečinka pomocou `azd ai agent init --template`, potom `azd deploy --no-prompt`.
- Päť testovacích prípadov (5 z 5 prešlo), cez skript runnera v [Krok 2](#step-2-replay-the-smoke-cases) aj ako bežná požiadavka v [`rollback.md`](rollback.md), v bashe aj v PowerShelli.
- Pripnutie koncového bodu na verziu, nasadenie novej verzie, jej povýšenie, kontrola obsluhovanej verzie cez `agent_reference.version`, vrátenie zmien a `azd ai agent delete --version`.
- Zmena `.agentignore` : vlastný `.agentignore`, `azd package` príkaz lekcie 4 umiestni `azure.yaml` do balíka kódu. Po vylúčení `azure.yaml` zmena selektora verzie a opätovné spustenie `azd deploy --no-prompt` nevytvorili novú verziu.
- Brána vyhodnotenia: `create`, `run start`, `run show --wait --fail-on`, `run output export`, a `delete`, vrátane filtra dôkazov, prahu pre každého hodnotiteľa a kódov ukončenia.
- Postup, pri ktorom sa pre každý pull request vytvorí dočasný agent a následne sa odstráni.
- `azd ai agent doctor --local-only` (7 úspešných, 0 neúspešných, 8 preskočených).

**Overené offline:** `tests/test_agent_cicd.py` analyzuje oba pracovné postupy a kontroluje pripnuté verzie, povolenia, spúšťače, dymové testy, súbory na vyhodnotenie, filter dôkazov a príkazy a príznaky v tomto súbore README. `actionlint` ShellCheck vo verzii 1.7.12 nehlásil pri žiadnej zo šablón nič.

**Nespustené:**

- Spustenie pracovného postupu hostovaného na GitHube, takže schvaľovanie prostredia, prihlasovanie cez OIDC z bežiaceho nástroja, správanie pri súbežnom vykonávaní počas čakania úlohy na schválenie a nahrávanie artefaktov neboli otestované.
- `azd pipeline config` a `az ad app federated-credential create`. Ich opisy vychádzajú z textu pomocníka a zdrojového kódu azd.
- Táto `microsoft/ai-agent-evals` akcia.
- Minimálna množina rolí Azure. Pri opakovanom spustení sa použila identita vývojára.
- Či sa odstránením agenta odstráni aj jeho identita agenta v Entra.
- Samostatné projekty na prípravu a produkciu. Pri opakovanom spustení sa pre obe fázy použil jeden projekt.

## Zdroje

- [Nastavenie CI/CD pre hostovaných agentov pomocou Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (ukážka)
- [Nastavenie CI/CD pre hostovaného agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Ako spustiť vyhodnotenie v GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (ukážka)
- [Spúšťanie vyhodnotení agentov pomocou CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (ukážka)
- [Prehľad rozšírenia Microsoft Foundry evaluations](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Nasadenie hostovaných agentov do produkcie pomocou Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Správa hostovaných agentov](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Životný cyklus vývoja agenta v Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Hostovaní agenti v Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Plán ukončenia podpory modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autentifikácia v Azure z GitHub Actions pomocou OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Preskúmajte podporu Azure Developer CLI pre CI/CD kanály](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Poznámky k vydaniu azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Informácie o posilnení zabezpečenia pomocou OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Správa prostredí na nasadenie](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referencia k bezpečnému používaniu](https://docs.github.com/en/actions/reference/security/secure-use)
- [Udržiavanie akcií v aktuálnom stave pomocou Dependabotu](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Používanie podmienok na riadenie vykonávania úloh](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) a [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Ďalšie kroky

- Po vydaní monitorujte agenta: [Lekcia 12: monitorovanie produkcie](../lesson-12-production-monitoring/README.md).
- Pred ďalším vydaním vylepšite agenta na základe jeho trás: [Lekcia 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Spúšťajte plánované úlohy pre svojho agenta: [Lekcia 10: rutiny](../lesson-10-routines/README.md).
- Pridajte agentovi pamäť a zručnosti: [Lekcia 14: pamäť a zručnosti](../lesson-14-memory-and-skills/README.md).
- Znovu si prejdite samotné nasadenie: [Lekcia 4](../lesson-4-agentdeployment/README.md) a [Lekcia 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->