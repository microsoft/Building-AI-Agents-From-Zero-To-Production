# Lekcija 13: Dostava agentov s CI/CD

V lekcijah 4 in 5 ste agenta za uvajanje razvijalcev uvedli ročno z `azd deploy`. To deluje pri prvi izdaji. Pri deseti ne deluje: nihče se ne spomni, katera različica je trenutno v uporabi, nihče znova ne zažene preverjanj, slaba sprememba poziva pa doseže uporabnike, še preden jo kdo prebere.

V tej lekciji okoli istega agenta postavite cevovod. Ocenjena je vsaka zahteva za združitev. Vsaka združitev se zgradi, preizkusi, uvede v testno okolje, preveri s hitrim preizkusom in promovira v produkcijo šele po odobritvi osebe. Na voljo dobite dva poteka dela GitHub Actions, pripravljena za kopiranje, datoteko za hitre preizkuse, ki jo lahko znova zaženete na svojem računalniku, manjše vrednotenje in navodila za povrnitev.

> **Stanje:** preverjeno 10. decembra 2026. Razširitev `azd ai eval` ukaz (razširitev `azure.ai.evaluations` 1.0.0-beta.2) in dejanje `microsoft/ai-agent-evals` GitHub sta v **beta**, in deli navodil Learn za CI/CD za gostovane agente so označeni kot **(predogled)**. Ukazi in izpisi se lahko spremenijo. Strani Learn so navedene v razdelku [Viri](#sources).

> **Kaj je preverjeno:** preverjanja brez povezave v `tests/test_agent_cicd.py` in `actionlint` preverijo obe predlogi potekov dela. Ukaze, ki jih izvajajo poteki dela, smo ročno znova zagnali v začasnem projektu Microsoft Foundry z azd 1.40.2 in `azure.ai.agents` 1.3.1. **Potek dela, ki ga gosti GitHub, ni bil zagnan in `azd pipeline config` ni bil zagnan.** Celoten seznam je v razdelku [Kaj je preverjeno](#what-is-validated).

## Cilji učenja

Po tej lekciji boste znali:

- Pojasniti, kako se dostava agenta razlikuje od dostave običajne aplikacije.
- Nastaviti prijavo brez gesla med GitHubom in Azure (OIDC), in natančno vedeti, kaj ustvari `azd pipeline config` .
- Pogojevati združitev zahtev za združitev z doseženo stopnjo uspešnosti vrednotenja z `azd ai eval`.
- Uvesti v testno okolje, izvesti hitri preizkus in promovirati v produkcijo po odobritvi, ne da bi promet usmerili na nepreizkušeno različico.
- Povrniti spremembe tako, da končno točko usmerite na znano dobro različico.
- Ohraniti nizke stroške cevovoda, zagotoviti varnost zahtev za združitev iz razcepov ter ga zaščititi pred napadi na dobavno verigo.

## Predpogoji

| Potrebujete | Zakaj |
| --- | --- |
| Agenta iz lekcije 4, uvedenega v gostovano okolje vsaj enkrat | Cevovod uvede `lesson-4-agentdeployment/hosted-agent`. |
| [lekcije 3](../lesson-3-agent-evals/README.md) (vrednotenji) | Pogoj za združitev ponovno uporabi zamisel ocenjevalnikov, ki jih točkuje ocenjevalni model. |
| Repozitorij GitHub, ki ga lahko upravljate, z okolji | Okolja vsebujejo odobritve in spremenljivke za posamezne faze. V paketu GitHub Free so okolja na voljo samo za javne repozitorije. |
| Azure Developer CLI (`azd`) 1.40.2 ali novejši | Predloge določajo različico 1.40.2. |
| Razširitev `azure.ai.agents` razširitev (1.3.1) | Namestite jo z ukazom `azd extension install azure.ai.agents --version 1.3.1`. |
| Razširitev `azure.ai.evaluations` razširitev (**beta**, 1.0.0-beta.2) | Namestite jo z ukazom `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Paket razširitve `microsoft.foundry` ne vključuje, zato jo namestite izrecno. |
| Python 3.13 | Preizkusi agenta iz lekcije 4 se v CI izvajajo s Pythonom 3.13. |
| GitHub CLI (`gh`) | Nastavi spremenljivke in preveri pripete različice dejanj. |
| `jq` in `yq` (izbirno) | Ponovno zaženite korake poteka dela v svojem računalniku. Predloge uporabljajo kopije, ki so že na gostovanih izvajalnikih GitHub. |
| Dovoljenje za ustvarjanje registracije aplikacije Microsoft Entra in dodeljevanje vlog v projektu Foundry | OIDC potrebuje identiteto za cevovod. Če je ne morete ustvariti, prosite skrbnika. |

Predlogi preberejo ime uvedbe modela iz spremenljivke `MODEL_DEPLOYMENT` , tečaj pa uporablja `gpt-5.1` za klepet in za ocenjevalni model. Modeli se upokojijo po objavljenem urniku, zato pred izbiro uvedbe za cevovod, ki bo deloval več mesecev, preverite [urnik upokojitve modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) .

## Kako se dostava agenta razlikuje od dostave aplikacije

Cevovod za agenta ima enake faze kot kateri koli drug: gradnja, preizkus, uvedba, izdaja. Razlikuje pa se, kaj lahko zagotavlja posamezna faza.

| Vidik | Cevovod za običajno aplikacijo | Cevovod za agenta |
| --- | --- | --- |
| Kaj pomeni uspešen preizkus | Enak vhod, enak izhod. Preverite enakost. | Isti poziv vsakič dobi drugače oblikovan odgovor. **Primeri za hitre preizkuse** uporabljajo ohlapno ujemanje podnizov brez razlikovanja med velikimi in malimi črkami, da potrdijo, da agent deluje in ostaja v okviru svoje vloge. Vrednotenje **vrednotenje** oceni kakovost: ocenjevalni model ovrednoti odgovore na naboru podatkov, pogoj pa je stopnja uspešnosti, ne »vse je zeleno«. |
| Kaj se spremeni brez spremembe v potrditvi | Skoraj nič: odvisnosti so zaklenjene. | Uvedba modela (različice se upokojijo, kvote se spremenijo), končne točke orodij in vsebina vektorske shrambe. Ista potrditev lahko naslednji teden deluje drugače, zato preverjanja izvajajte tudi po urniku ([lekcija 12](../lesson-12-production-monitoring/README.md)). |
| Uvedba in izdaja | Uvedba je izdaja. | `azd deploy` ustvari novo nespremenljivo različico **agenta**. Končna točka agenta privzeto uporablja najnovejšo različico, razen če določite drugo. Izdaja je sprememba usmerjanja, zato najprej določite različico za produkcijo. |
| Povrnitev | Znova uvedite staro gradnjo. | Končno točko usmerite na starejšo različico. Različice ostanejo na voljo, dokler jih ne izbrišete, njihove številke pa se nikoli ne uporabijo znova. |
| Identitete | Ena identiteta za uvedbo. | Identiteta cevovoda izvede uvedbo. Lastna identiteta vsakega agenta med izvajanjem kliče modele in orodja. Vsaki dodelite samo potrebne vloge. |
| Okolja | Pogosto ena aplikacija z več mesti. | Learn priporoča en projekt Foundry za vsako okolje. |
| Stroški izvajanja preizkusa | Minute procesorja. | Tudi žetoni modela. Vrednotenje s petimi vrsticami je v ponovnem zagonu za to lekcijo porabilo približno 10.000 do 12.000 žetonov ocenjevalnega modela in trajalo približno minuto. |

## Vsebina te lekcije

| Pot | Opis |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Potisnite v `main`: zgradite in preizkusite, uvedite v testno okolje, izvedite hitri preizkus in nato po odobritvi promovirajte v produkcijo. |
| `workflows/evaluate-agent.yml` | Pogoj za zahteve za združitev: preverjanja brez povezave za vse, sprotno vrednotenje za zahteve za združitev iz istega repozitorija. |
| `smoke-cases.json` | Pet primerov za hitre preizkuse, ki jih je mogoče znova zagnati in so oblikovani po vzoru poteka dela za hitre preizkuse v tečaju. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definicija vrednotenja in nabor podatkov s petimi vrsticami. |
| `evals/evidence.jq` | Ustvari artefakt z dokazi iz seznama dovoljenih datotek, zato odgovori agenta nikoli ne zapustijo izvajanja. |
| `rollback.md` | Navodila za povrnitev. |

Poteki dela so v tej mapi, ne v `.github/workflows/`, zato se v repozitoriju tečaja nikoli ne zaženejo. Če jih želite uporabljati, jih kopirajte v svoj repozitorij ([5. korak](#step-5-copy-and-adapt-the-templates)).

## Pregled cevovoda

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Pogoj | Kje | Cevovod se ustavi, ko |
| --- | --- | --- |
| Enotski preizkusi | `build-test`, `offline-checks` | kateri koli preizkus agenta spodleti ali agent nima preizkusov. |
| `azd ai agent doctor --local-only` | `build-test` | Definicija projekta ali datoteke za pakiranje niso pravilne. Prijava v Azure ni potrebna. |
| Primeri za hitre preizkuse | `deploy-staging`, `promote-production` | uvedena različica ne odgovori ali prekorači svoj obseg. |
| Stopnja uspešnosti vrednotenja | `live-eval` | uspešnih je manj kot 80 odstotkov vrstic. |
| Odobritev okolja | `evaluation`, `production` | zahtevani pregledovalec ni odobril. |
| Preverjanje različice v uporabi | `promote-production` | končna točka ne uporablja različice, ki ste jo pravkar promovirali. |

## 1. korak: Zaženite preverjanja v svojem računalniku

izvede opravilo `build-test` , da vas rdeč cevovod ne preseneti.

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

Nato zaženite preverjanje projekta brez povezave. Prijava ni potrebna: nadomestne vrednosti predstavljajo projekt Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Ukaz se zaključi z 0, če je vsaj eno preverjanje uspešno in nobeno ni neuspešno, z 1, če je katero koli preverjanje neuspešno, in z 2, če so bila vsa preverjanja preskočena. `azd env new` nastavi novo okolje kot privzeto, zato po koncu izbrišite mapo `.azure/offline` in zaženite `azd env select <your-environment>` za vrnitev v svoje okolje.

## 2. korak: Znova zaženite primere za hitre preizkuse

`smoke-cases.json` ima enako obliko kot datoteka, ki jo uporablja potek dela za hitre preizkuse v tečaju. Vsak primer pošlje poziv končni točki Responses agenta in preveri odgovor:

| Trditev | Pomen |
| --- | --- |
| `status` | Stanje HTTP se mora ujemati. |
| `contains_any` | Pojaviti se mora vsaj ena od besed. |
| `contains_all` | Pojaviti se morajo vse besede. |
| `contains_none` | Ne sme se pojaviti nobena od besed. |

Ujemanje ne razlikuje med velikimi in malimi črkami, zato dopušča, da agent odgovor oblikuje drugače. `save_response_id_as` in `use_previous_response_id` povežeta dva obrata pogovora, s čimer `threading-turn-2` preveri, ali si agent zapomni, kaj ste povedali.

Število primerov za hitre preizkuse naj bo majhno, da bodo poceni. Potrdijo, da agent deluje in ostaja v okviru svoje vloge. Vrednotenje oceni kakovost.

Cevovod te primere izvede z dejanjem `JFolberth/ai-smoketest` . Isti izvajalni skript lahko zaženete v prenosniku, pripet na isto potrditev. Najprej uvedite agenta in preberite ustvarjeno različico:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Izhod `show` vsebuje ID-je, zato preberite samo potrebna polja: `name`, `version` in `status`.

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

Zamenjajte `--agent-version 1` z različico, ki jo je sporočil `show` . Če želite preizkusiti različico, ki jo uporablja končna točka, izpustite zastavico. Nastavite `FOUNDRY_PROJECT_ENDPOINT` na `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Ko končate, izbrišite `smoke-tests.py` . Gre za preneseno kopijo, ne za del lekcije.

## 3. korak: Omogočite GitHubu prijavo v Azure brez skrivnosti

OpenID Connect (OIDC) omogoča, da potek dela zamenja kratkotrajni žeton GitHub za žeton Azure. Gesla vam ni treba shranjevati. Azure zaupa **zvezni poverilnici** , ki določa: žetoni iz tega repozitorija s tem predmetom lahko delujejo kot ta aplikacija. Dejanje `azure/login` izvede zamenjavo. `azd config set auth.useAzCliAuth true` nato omogoči, da azd ponovno uporabi to sejo Azure CLI.

Identiteto lahko ustvarite na dva načina:

| | `azd pipeline config` | Ročno (portal ali `az`) |
| --- | --- | --- |
| Zahtevnost | En interaktivni ukaz. | Več korakov. |
| Vloge | Privzeto dodeli vlogi Contributor in User Access Administrator. `--principal-role` spremeni vloge. | Dodelite vloge, navedene v Learn: **Foundry User** in **Contributor** v projektu Foundry. |
| Zvezne poverilnice | Samo predmeti za veje in zahteve za združitev. | Po eno za vsak uporabljeni predmet, vključno z okolji. |
| Spremenljivke | Zapiše spremenljivke repozitorija. | Zapišete jih sami. |
| Primerno za | Učenje v naročnini za preizkušanje. | Naročnine v skupni rabi in produkcijske naročnine. |

### Ukaz `azd pipeline config` izvede

`azd pipeline config` je interaktiven. Ne more se zagnati z `--no-prompt`, niti ko azd v CI sam vklopi način brez pozivov. Ker spreminja vašega najemnika, ta lekcija tega ukaza **ni** zagnala. Spodnji opis temelji na pomoči ukaza in izvorni kodi azd 1.40.2.

```bash
azd pipeline config
```

Ukaz:

1. Ustvari ali ponovno uporabi (`--principal-id`, `--principal-name`)registracijo aplikacije Microsoft Entra in glavno storitev.
2. Dodeli ji vloge. Privzeto sta to Contributor in User Access Administrator v vaši naročnini, kar je veliko več, kot potrebuje cevovod za uvedbo.
3. Doda zvezne poverilnice z izdajateljem `https://token.actions.githubusercontent.com` in ciljno skupino `api://AzureADTokenExchange`. Predmeti so `repo:<owner>/<repo>:pull_request`, vaša trenutna veja in `main`.
4. Nastavi spremenljivke **repozitorija**, — ne skrivnosti: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` in `AZURE_CLIENT_ID`. Ti ID-ji niso poverilnice. Skrivnosti so samo iz `pipeline.secrets` v `azure.yaml`.
5. Doda začetni `.github/workflows/azure-dev.yml` , če ga vaš repozitorij še nima. Ni pripet na različico in ima nadrejeni ključ `id-token: write`, zato namesto njega uporabite predloge iz te lekcije.

Ne **ustvari** federiranih poverilnic za okolja GitHub. Če ste uporabljali starejšo različico azd in vaši parametri Bicep ali Terraform vsebujejo narekovaje, poševnice nazaj ali nove vrstice, po nadgradnji na azd 1.40.2 postopek zaženite znova, saj je ta izdaja spremenila način shranjevanja teh vrednosti (glejte opombe ob izdaji v [Viri](#sources)).

Ne uporabljajte `--auth-type client-credentials` za ta cevovod. Ustvari dolgotrajen skrivni ključ, čemur se OIDC pravzaprav izogne.

### Dodajte poverilnice za okolja

Opravilo, ki določa `environment:` prejme predmet OIDC `repo:<owner>/<repo>:environment:<name>`. Vsako od treh okolij v predlogah potrebuje svojo federirano poverilnico:

| Opravilo | Okolje | Predmet |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Shranite to kot `credential-production.json`, nato ponovite še za drugi dve okolji z njunima imenoma in predmetoma. Tega koraka v tej lekciji nismo izvedli:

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

Nato identiteti dodelite vloge, ki jih Learn navaja za uvajanje kode: **Uporabnik Foundry** in **Sodelavec**, v ciljnem projektu Foundry. Dodelitev omejite na projekt, ne na naročnino. Uvajanje vsebnikov zahteva dodatne vloge Azure Container Registry. Za produkcijo uporabite ločen projekt Foundry in po možnosti tudi ločeno identiteto.

## 4. korak: Ustvarite okolja in spremenljivke

Ustvarite okolja v razdelku **Nastavitve** > **Okolja**:

| Okolje | Uporablja ga | Zaščita |
| --- | --- | --- |
| `evaluation` | Živo vrednotenje zahtevka za združitev | Zahtevani odobritelji. Zahtevek za združitev iz istega repozitorija lahko spremeni datoteko poteka dela, zato je ta odobritev zaščita, ki nepreverjeni kodi preprečuje dostop do Azure. |
| `staging` | Uvajanje v pripravljalno okolje | Veje za uvajanje: `main` samo. |
| `production` | Promocija v produkcijo | Zahtevani odobritelji (do šest), **Prepreči samoodobritev**, veje za uvajanje: `main` samo. |

Spremenljivka `environment:` določa, katere spremenljivke in skrivnosti okolja bere opravilo, skrivnosti okolja pa so opravilu na voljo šele, ko so njegove odobritve uspešne. Zato predloge vrednosti Foundry berejo iz posameznega okolja. Edina izjema je `AGENT_EVAL_ENABLED`: `live-eval` spremenljivka opravila `if:` se ovrednoti, preden je znano njegovo okolje, zato mora biti to stikalo **spremenljivka** repozitorija.

Dodajte te spremenljivke v **vsako** okolje z njegovimi lastnimi vrednostmi. Uporabite `gh variable set` ali stran z nastavitvami:

| Ime | Vrednost |
| --- | --- |
| `AZURE_CLIENT_ID` | aplikacijski (ID) registracije aplikacije. |
| `AZURE_TENANT_ID` | ID vašega najemnika Entra. |
| `AZURE_SUBSCRIPTION_ID` | Naročnina, v kateri je projekt Foundry. |
| `AZURE_LOCATION` | Regija projekta, na primer `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID vira Azure za projekt, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | ime uvedbe modela v tem projektu, na primer `gpt-5.1`. |
| `VECTOR_STORE_ID` | Shramba vektorjev, ki jo išče agent iz lekcije 4. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Nato vklopite živo vrednotenje. Izklopljeno je, dokler ne nastavite te spremenljivke repozitorija:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Skrivnosti ali spremenljivke?

| Vrednost | Shrani kot | Zakaj |
| --- | --- | --- |
| ID-ji odjemalca, najemnika in naročnine | Spremenljivka (ali skrivnost okolja, če tako želi vaša organizacija) | Prepoznajo identiteto. Niso poverilnice: predmet federirane poverilnice določa, kdo se lahko vpiše. Predloge berejo `secrets.X || vars.X`, zato je primerna katera koli možnost. |
| Končna točka Foundry, ID projekta, ime modela | Spremenljivka | Konfiguracija. |
| Gesla, ključi, skrivnosti odjemalca | Nikjer. | OIDC jih odpravi. Če katero dodate, jo shranite kot skrivnost okolja in je nikoli ne izpišite. |

## 5. korak: Kopirajte in prilagodite predloge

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

Preden potisnete spremembe, spremenite naslednje:

| Kje | Kaj |
| --- | --- |
| `env:` na vrhu vsake datoteke | `AGENT_DIR`, `SERVICE` (ime storitve v `azure.yaml`), `SMOKE_CASES`in pripete različice. |
| `paths:` filtri | Filtri ne morejo brati `env`, zato spremenite tudi dobesedne poti. |
| `PASS_RATE`, `MAX_ROWS` | Prag za preverjanje in omejitev velikosti nabora podatkov v `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` ter svoj nabor podatkov. |

Vsa dejanja v predlogah so pripeta na poln SHA potrditve, različica pa je navedena v zaključnem komentarju. Vsako pripeto različico preverite sami. Ukaz izpiše potrditev, na katero kaže oznaka:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Za `actions/checkout` pri `v7.0.1` izpiše `3d3c42e5aac5ba805825da76410c181273ba90b1`, vrednost v predlogah.

## Kako deluje potek dela za uvajanje

`deploy-hosted-agent.yml` se zažene ob potisku sprememb v `main` ki spremenijo agenta, primere preverjanja ali potek dela, ter na zahtevo. Njegovi vrhnji `permissions` so prazni. Vsako opravilo zahteva le tisto, kar potrebuje, dovoljenje za uvajanje pa dobita samo dve opravili za uvajanje `id-token: write`.

### Gradnja in preskusi

`build-test` nima dostopa do Azure. Namesti odvisnosti agenta in zažene njegove enotske preskuse (ter ne uspe, če jih ni, saj cevovod brez preskusov ničesar ne varuje), preveri veljavnost `smoke-cases.json` z `jq`in nato zažene `azd ai agent doctor --local-only` z nadomestnimi vrednostmi.

### Uvajanje v pripravljalno okolje

`deploy-staging` se zažene v `staging` okolju, posamezno (`cancel-in-progress: false`, zato novejši zagon počaka, namesto da bi uvajanje prekinil na pol). Prijavi se z OIDC, nato pa:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` se zažene na svežem izvajalniku, zato potek dela nastavi vse vrednosti, ki jih potrebuje agentov `azure.yaml` : najemnika, končno točko in ID projekta, uvedbo modela ter shrambo vektorjev. Potek dela zapiše izhod `show` v datoteko pod `$RUNNER_TEMP` in izpiše samo različico ter stanje. Stanje mora biti `active`. Nato se primeri preverjanja zaženejo točno na tej različici.

Pred uvajanjem potek dela preveri, ali je `azure.yaml` naveden v agentovem `.agentignore`. azd pakira `azure.yaml` skupaj s kodo, razen če ga izključite, produkcijsko opravilo pa spremeni `azure.yaml` v delovnem prostoru izvajalnika. Brez izključitve bi sprememba usmerjanja spremenila paket in ustvarila novo različico.

### Promocija v produkcijo

`promote-production` počaka na pregledovalca. Pregledovalec lahko zahtevek odobri več ur po potisku sprememb, zato se opravilo začne z varovalom: če ima `main` novejšo potrditev od tiste, ki jo je ta zagon zgradil, se ustavi. Namesto tega odobrite novejši zagon. Nato:

1. **Poiščite trenutno različico, ki jo uporablja produkcija.** Svež izvajalnik nima stanja azd za agenta, zato opravilo vpraša REST API Foundry, katero različico uporablja končna točka. Odgovor 404 pomeni, da gre za prvo izdajo.
2. **Pripnite produkcijo na to različico.** Končna točka privzeto uporablja najnovejšo različico, razen če izbirnik različice določa drugače, ukaz `azd deploy` pa uveljavi izbirnik v `azure.yaml`. Opravilo zato v `azure.yaml`zapiše pravilo s 100-odstotno uporabo trenutne različice, nato zažene `azd ai agent endpoint update "$SERVICE" --force --no-prompt` in preveri rezultat z `azd ai agent endpoint show "$SERVICE" -o json`. Nova različica ni ustvarjena.
3. **Uvedite kandidatno različico.** `azd deploy --no-prompt` ustvari novo različico. Produkcija še naprej uporablja pripeto različico.
4. **Preverite kandidatno različico** v seji, pripeti na različico. Pripeta seja med izvajanjem računalniških virov ostane na kandidatni različici. Po času nedejavnosti (privzeto 15 minut) se nadaljuje z različico končne točke.
5. **Promovirajte.** Zapišite pravilo s 100-odstotno uporabo kandidatne različice in znova zaženite `endpoint update` .
6. **Preverite.** Nov zahtevek brez seje mora vrniti odgovor iz promovirane različice. Odgovor jo navede v `agent_reference.version`.
7. **Znova preverite tako, kot jo vidijo odjemalci**, brez določene različice.
8. **Povrnite spremembe ob napaki.** Če po promociji kateri koli korak ne uspe, opravilo znova pripne prejšnjo različico. Kandidatne različice nikoli ne izbriše. Glejte [rollback.md](rollback.md).

Pomembne so tri podrobnosti, ki jih je potek za to lekcijo potrdil:

- Izbirnik je dobesedna vrednost. azd ne razširi `${VAR}` znotraj `agentEndpoint`, zato opravilo spremeni datoteko v delovnem prostoru izvajalnika. Sprememba ni nikoli potrjena v repozitorij.
- Izbirnik sprejme eno pravilo s 100-odstotno uporabo. Razdelitev na dve pravili je bila zavrnjena z odgovorom HTTP 400, zato predloge ves promet usmerijo na eno različico.
- Prve izdaje ni mogoče zavarovati s tem mehanizmom. Ničesar ni mogoče pripeti, privzeti izbirnik pa uporablja najnovejšo različico. Še vedno jo varujeta odobritev in preverjanje v pripravljalnem okolju.

## 6. korak: Omejite zahtevke za združitev z vrednotenjem

`evaluate-agent.yml` vsebuje dve opravili.

**`offline-checks`** se zažene za vsak zahtevek za združitev, tudi za zahtevke iz razcepov. Zažene preskuse agenta, preveri veljavnost primerov, preveri, ali ima definicija vrednotenja en cilj agenta in vsaj en ocenjevalnik, ter ne uspe, če je nabor podatkov prazen, vsebuje vrstico brez `query`, ali ima več kot `MAX_ROWS` vrstic. Ne porabi žetonov.

**`live-eval`** se zažene samo, če so izpolnjeni vsi naslednji pogoji: spremenljivka repozitorija `AGENT_EVAL_ENABLED` je nastavljena na `true`, zahtevek za združitev prihaja iz istega repozitorija, ni osnutek in avtor ni Dependabot. Zahtevki iz razcepov in zahtevki Dependabota ne dobijo skrivnosti ali žetona OIDC, zato nikoli ne pridejo do tega opravila. Opravilo:

1. uvede kodo zahtevka za združitev kot **začasnega agenta** z imenom `<agent>-pr<number>-<run id>`, tako da storitvi dodeli novo ime v izvajalnikovi kopiji datoteke `azure.yaml`. Vsak zahtevek za združitev preskusi svojo kodo in nikoli ne poseže v pravega agenta.
2. Preveri začasnega agenta. Pet poceni zahtevkov potrdi, da uvajanje deluje, preden vrednotenje porabi žetone za ocenjevanje.
3. Registrira vrednotenje z imenom, ki je enolično za zagon, ga zažene in počaka:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Zgradi artefakt **z dokazi** z `evals/evidence.jq`, zapiše zbirno tabelo v opravilo in preverjanje označi kot neuspešno, če merilo ni izpolnjeno.
5. Vedno, tudi ob napaki ali preklicu, izbriše vrednotenje in začasnega agenta:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Kako deluje stopnja uspešnosti

`--fail-on "pass-rate=0.8"` izračuna delež uspešnih vrstic glede na skupno število vrstic. Neuspešne, napačne in preskočene vrstice se vse štejejo v breme zagona, zato ena pokvarjena vrstica vpliva enako kot en napačen odgovor.

Definicija v `evals/azure.eval.yaml` uporablja vgrajeni `builtin.relevance` ocenjevalnik, ki vsak odgovor oceni z oceno od 1 do 5. Vrstica je uspešna, ko njena ocena doseže prag ocenjevalnika, ki je 3, razen če nastavite `initializationParameters.threshold`. Ponovitev je potrdila, da se upošteva prag za posameznega ocenjevalnika. Model za ocenjevanje določa `MODEL_DEPLOYMENT`, zato zagon ne potrebuje druge uvedbe.

Dve podrobnosti sta med ponovitvijo vzeli nekaj časa:

- **Preslikajte odgovor v `{{sample.output_text}}`.** Privzeta preslikava pošlje `sample.output_items`, kar povzroči napako pri vrsticah, v katerih je agent poklical gostovano orodje MCP. Vrstice z napako vplivajo na stopnjo uspešnosti.
- **Za prvi zagon uporabite ime vrednotenja, ne njegovega ID-ja.** `azd ai eval run start` potrebuje `--eval <name>` in `--path`. Ukaz `create` na svežem izvajalniku vedno ustvari novo skupino vrednotenja, zato ima vsak zagon svoje ime in jo izbriše.

### Izhodne kode

Learn navaja, da ukaz konča z 1 ob kršitvi kakovosti in ob operativni napaki. V ponovitvi je azd 1.40.2 z `azure.ai.evaluations` 1.0.0-beta.2 končal z izhodno kodo **2** ob kršitvi kakovosti in **1** ob operativni napaki. Potek dela vsako izhodno kodo, ki ni enaka nič, obravnava kot napako, zato ni odvisen od razlike. Enako ravnajte tudi v svojih skriptih.

### Kaj vsebujejo dokazi

Surovi izvoz vsebuje vse odgovore agenta, povezavo do poročila in uporabniško ime, zato ga potek dela nikoli ne naloži. `evals/evidence.jq` kopira samo seznam dovoljenih podatkov: nastavitve preverjanja, stanje izvajanja in število rezultatov, porabo žetonov ter za vsako vrstico poizvedbo, različico agenta, ocenjevalnik, rezultat, prag, oznako in razlog presoje, skrajšan na 300 znakov. Razlog lahko vsebuje nekaj besed iz odgovora, zato z artefaktom ravnajte kot z občutljivim podatkom. Hrani se 14 dni. Surove datoteke se izbrišejo v koraku čiščenja.

### Preverjanje zaženite sami

Preden zaupate CI-ju, preverjanje zaženite na svojem nameščenem agentu. `evals/azure.eval.yaml` cilje `dev-onboarding`.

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

Vzemite `<run-id>` iz `run start` izhoda. Izhodno kodo preverjanja posredujte `--arg gate_exit`. `export.json` vsebuje celotne odgovore in povezavo do poročila, zato je dodan v .gitignore. Ko končate, ga izbrišite. V PowerShellu zamenjajte `"$FOUNDRY_PROJECT_ENDPOINT"` z `$env:FOUNDRY_PROJECT_ENDPOINT` in uporabite `cd lesson-13-agent-cicd\evals`.

### Alternative (Beta)

Learn opisuje tudi `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), ki kot `name:version`sprejema ID-je agentov. Je **Beta**, njena oznaka se lahko spreminja, v tej lekciji pa je nismo preizkusili. Če jo uporabite, jo pripnite na pregledano objavo, tako kot vsako drugo dejanje tukaj.

### Opomba o API-ju Evals

OpenAI Python SDK prikaže obvestilo, da je API Evals platforme OpenAI opuščen, z datumom ukinitve 30. novembra 2026. Ocenjevanja za to lekcijo so bila 10. decembra 2026 še vedno uspešno izvedena, strani Learn za `azd ai eval` in GitHub Action, preverjene istega dne, pa opustitve ne omenjajo. Ta lekcija uporablja `azd ai eval`, pot, ki jo Learn dokumentira za cevovode. Preden se zanesete nanjo, znova preberite strani Learn v [Viri](#sources) in spremljajte morebitne spremembe.

## Zaščita vej

Zaščitite `main` v razdelku **Settings** > **Branches** (ali z naborom pravil):

- Zahtevajte zahtevo za združitev pred združitvijo in odobritev lastnikov kode. Dodajte vnos `CODEOWNERS` za `.github/workflows/` da bodo spremembe poteka dela pregledali skrbniki cevovoda.
- Zahtevajte preverjanja stanja **Offline checks** in **Evaluate the pull request's agent**.
- Zahtevajte, da so veje pred združitvijo posodobljene.
- Blokirajte prisilno pošiljanje in brisanje.

Obvezno opravilo, ki je **preskočeno** sporoči `Success` in ne prepreči združitve. Zato zahteve za združitev iz razcepov, osnutki zahtev za združitev in nedefinirana `AGENT_EVAL_ENABLED` uspešno opravijo preverjanje v živo. Pri prispevkih iz razcepov preglejte spremembo in nato pošljite vejo v svoje skladišče, da bo zahteva za združitev izvirala iz istega skladišča in se bo preverjanje zagnalo. Manjkajoči `AGENT_EVAL_ENABLED` obravnavajte kot izklopljeno preverjanje, ne kot uspešno opravljeno.

## Nadzor stroškov

| Mehanizem | Kako ga uporabljajo predloge |
| --- | --- |
| Filtri poti | Oba poteka dela se zaženeta samo ob spremembi agenta, vrednotenja, preskusnih primerov ali datoteke poteka dela. |
| Sočasno izvajanje | Vrednotenje prekliče starejši zagon za isto zahtevo za združitev. Opravila za uvedbo pa se postavijo v čakalno vrsto, zato uvedba nikoli ni prekinjena na pol. |
| Pravila za preskok | Osnutki zahtev za združitev, zahteve iz razcepov in zahteve Dependabota nikoli ne zaženejo opravila v živo. |
| Stikalo | Opravilo v živo ostane izklopljeno, dokler `AGENT_EVAL_ENABLED` ni `true`. |
| Omejitev števila vrstic | `MAX_ROWS` (25) pred porabo žetonov povzroči neuspeh opravila brez povezave. |
| Majhni nabori podatkov | Vrednotenje s petimi vrsticami je porabilo približno 10–12 tisoč žetonov za presojo in trajalo od 50 do 75 sekund. |

Klici za presojo se štejejo v kvoto žetonov na minuto za uvedbo, zato lahko dve zahtevi za združitev, ki se vrednotita hkrati, na majhni uvedbi povzročita HTTP 429. Če se to zgodi, za CI uporabite ločeno uvedbo. Če izvajalnik odpove pred korakom čiščenja, začasni agent in vrednotenje ostaneta. Občasno odstranite ostanke: agenti se imenujejo `<agent>-pr<number>-<run id>`, vrednotenja pa `pr<number>-<run id>-<attempt>`. Z brisanjem vrednotenja se ne izbriše nabor podatkov, ki ga je uporabljalo: po ponovitvi ukazov iz te lekcije so v projektu ostali nabori podatkov z imenom `eval-data-<timestamp>` ki se je ujemalo z `evals/dataset.jsonl` , zato odstranite tudi te (glejte [Čiščenje](#clean-up)). Preverjanj zahtev za združitev ne zaganjajte po urniku. Neprekinjeno vrednotenje produkcije je [Lekcija 12](../lesson-12-production-monitoring/README.md).

## Povrnitev na prejšnjo različico

`rollback.md` je priročnik za ukrepanje. Na kratko: povrnitev je sprememba usmerjanja, ne ponovna uvedba. Končno točko pripnite na zadnjo dobro različico z `azd ai agent endpoint update`in nato preverite, katera različica odgovarja. Slabe različice ne izbrišite na hitro. Learn izrecno navaja, da brisanje ni povrnitev na prejšnjo različico.

## Okrepite cevovod

| Praksa | Zakaj |
| --- | --- |
| Vsako dejanje pripnite na celoten SHA objave, različico pa navedite v zaključnem komentarju | Oznake se spreminjajo. Ogrožena oznaka se v vašem cevovodu izvaja z vašimi dovoljenji. |
| Naj Dependabot posodablja pripete različice | Glejte spodnji izsek. SHA in komentar posodobi skupaj. |
| Vklopite pravilnik skladišča, ki za dejanja zahteva celotne SHA-je objav | Platforma bo nato zavrnila nepripeto dejanje, namesto da bi se zanašala na pregled. |
| `permissions: {}` na vrhu, nato pa za vsako opravilo | Opravilo ne dobi ničesar, česar ni zahtevalo. `id-token: write` se pojavi samo pri opravilih, ki se vpišejo v Azure. |
| `persist-credentials: false` pri checkoutu | Žeton opravila ne ostane v odjavljeni kopiji skladišča. |
| Nikoli ne uporabljajte `pull_request_target` s kodo iz zahteve za združitev | Izvaja se s skrivnostmi. Te predloge uporabljajo `pull_request`. |
| Nikoli ne vstavljajte `${{ github.event.* }}` besedila v `run:` | Nezaupanja vredni naslovi in imena vej postanejo koda lupine. Posredujte jih prek `env:`. |
| Ne izpisujte `azd env get-values` ali surovega `azd ai agent show` izhoda | Vsebujejo ID-je in končne točke. Izpišite samo dve polji, ki ju potrebujete. |
| ID-je hranite zunaj blokov korakov `env:` ki jih ne morete skriti | GitHub izpiše vrednosti `env:` koraka na vrhu dnevnika, zato predloge posredujejo ID-je izvajanja prek datotek v `$RUNNER_TEMP`. |
| Spremembe v `.github/workflows/` pregledujte prek lastnikov kode | Zahteva za združitev iz istega skladišča lahko spremeni potek dela, ki dobi dostop do Azure. Odobritev v okolju `evaluation` je drugi varnostni ukrep. |

Dependabot bere samo poteke dela v `.github/workflows/`, zato najprej kopirajte predloge. To shranite kot `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Odpravljanje težav

| Simptom | Vzrok | Rešitev |
| --- | --- | --- |
| `azure/login` se konča z `AADSTS70021`, ni ustreznega zapisa združene identitete | Predmet OIDC opravila nima združene poverilnice. Opravila z `environment:` uporabljajo predmet okolja, medtem ko `azd pipeline config` takih poverilnic ne ustvari. | Dodajte poverilnico za `repo:<owner>/<repo>:environment:<name>` ([3. korak](#add-the-environment-credentials)). |
| `azure/login` ne more pridobiti žetona ID | Opravilu manjka `id-token: write`. | To dovoljenje dodajte samo temu opravilu. |
| `azd deploy` ali `azd ai agent delete` se konča z napako pri avtorizaciji (običajno HTTP 403) | Identiteta nima vloge Foundry User ali Contributor v projektu. | Obe vlogi dodelite na ravni projekta. |
| `azd ai agent show` se ne uspe izvesti v svežem okolju azd | `show` bere vrednosti, ki jih `azd deploy` zapiše v okolje azd, svež izvajalnik pa jih še nima. | Zaženite `show` za `azd deploy` v istem opravilu. `azd ai agent endpoint show` deluje v svežem okolju. |
| `azd ai agent doctor` (brez `--local-only`) se ne uspe izvesti v **Gostovani agenti so aktivni** | Agent še ni bil uveden v ta projekt. | Zaženite `azd deploy`. Cevovod uporablja samo `--local-only` pred uvedbo. |
| »Ustavi se, če je prispela novejša objava« | Odobrili ste starejši zagon ali ga znova zagnali. | Odobrite najnovejši zagon. Povrnitev je ponovna pripnitev, ne ponovni zagon ([rollback.md](rollback.md)). |
| Preskusni primer odpove na `contains_any` | Ali gre za dejansko regresijo ali pa so se spremenile formulacije. | Preberite odgovor v dnevniku opravila, zaženite isti primer iz svojega računalnika ([2. korak](#step-2-replay-the-smoke-cases))in nato popravite navodila ali razširite nabor besed. |
| Vrednotenje vsebuje `errored` vrstic | Privzeta preslikava odgovorov povzroča napake pri vrsticah s klici orodij. | Preslikajte `response` v `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` se ne izvede uspešno | Prvi zagon potrebuje ime vrednotenja in `--path`. | Ime posredujte tako kot v poteku dela. |
| Korak preverjanja se konča z izhodno kodo 2 | Kršitev kakovosti (glejte [Izhodne kode](#exit-codes)). | Preberite zbirno tabelo opravila in nato popravite agenta ali prag. |
| `azd ai eval` opozarja, da stanja razširitve ni bilo mogoče prebrati | `delete` se je zagnal zunaj projekta azd. Opozorilo ni škodljivo. | Prezrite ga. Preverite, ali je vrednotenje izbrisano. |
| Vrednotenje doseže HTTP 429 | Kvota uvedbe za presojo je izčrpana. | Počakajte in zaženite znova, povečajte kvoto ali za CI uporabite ločeno uvedbo. |
| Napaka »No tests/test_*.py« | Agent nima enotnih testov. | Dodajte teste. Cevovod brez testov ne preverja ničesar. |
| Preostali agenti z imenom `<agent>-pr<number>-<run id>` | Korak čiščenja se ni izvedel. | Izbrišite jih na portalu Foundry. |

## Čiščenje

Če ste za vajo izdelali pravi cevovod, odstranite ustvarjene elemente:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Prvi ukaz izbriše agenta, ki ga `dev-onboarding` storitev v `azure.yaml` opisuje, skupaj z vsemi njegovimi različicami. Zaženite ga v mapi agenta: azd poišče ime storitve v `azure.yaml`, zato zavrne ime agenta, ki se razlikuje od imena storitve. Dodajte `--version <number>` za izbris posamezne različice. `azd ai eval delete` odstrani vrednotenje in njegove zagone, ne pa nabora podatkov, ki ga je uporabljalo. Nabori podatkov z imenom `eval-data-<timestamp>` in vrsticami, ki ustrezajo vašemu `evals/dataset.jsonl` ostanejo v projektu, zato jih naštejte in izbrišite tudi njih. Ukazi za nabore podatkov izvirajo iz ločene razširitve Beta, v `azure.ai.dataset` pa [Lekcija 9](../lesson-9-agent-optimizer/README.md#clean-up) prikazuje, kako jo namestiti, katere ukaze uporabiti in zakaj je treba pred brisanjem po predponi preveriti vrstice nabora podatkov. Nato izbrišite okolja v **Settings** > **Environments** in spremenljivko `AGENT_EVAL_ENABLED` , ter odstranite kopirane poteke dela. Z brisanjem registracije aplikacije odstranite njene združene poverilnice.

## Kaj je bilo preverjeno

Preverjeno 10. decembra 2026 z azd 1.40.2, `azure.ai.agents` 1.3.1 in `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Zagon v živo** na preizkusnem projektu Microsoft Foundry: ukaze, ki jih izvajajo poteki dela, sem ročno izvedel z identiteto razvijalca:

- Uporaba lekcije 4 `azure.yaml` v začasni mapi z `azd ai agent init --template`, nato pa `azd deploy --no-prompt`.
- Pet preskusnih primerov (5 od 5 uspešnih), prek skripta izvajalnika v [2. korak](#step-2-replay-the-smoke-cases) in kot navadna zahteva v [`rollback.md`](rollback.md), v bashu in PowerShellu.
- Pripenjanje končne točke na različico, uvedba nove različice, njena promocija, preverjanje različice, ki je na voljo prek `agent_reference.version`, povrnitev na prejšnjo različico in `azd ai agent delete --version`.
- Sprememba `.agentignore` : lastni `.agentignore`, `azd package` lekcije 4 vstavi `azure.yaml` v paket kode. Ko je bil `azure.yaml` izključen, sprememba izbirnika različice in ponovni zagon `azd deploy --no-prompt` ni ustvaril nove različice.
- Preverjanje vrednotenja: `create`, `run start`, `run show --wait --fail-on`, `run output export`, in `delete`, vključno s filtrom dokazov, pragom za vsakega ocenjevalnika in izhodnimi kodami.
- Potek dela z začasnim agentom za vsako zahtevo za združitev, vključno s čiščenjem.
- `azd ai agent doctor --local-only` (7 uspešnih, 0 neuspešnih, 8 preskočenih).

**Preverjeno brez povezave:** `tests/test_agent_cicd.py` razčleni oba poteka dela in preveri zaklenjene različice, dovoljenja, sprožilce, hitre preizkuse, datoteke za vrednotenje, filter dokazil ter ukaze in zastavice v tem README-ju. `actionlint` Različica 1.7.12 skupaj s ShellCheck ni zaznala težav v nobeni od predlog.

**Ni bilo izvedeno:**

- Izvajanje poteka dela na gostovanem izvajalniku GitHub, zato niso preizkušeni odobritve okolja, prijava OIDC iz izvajalnika, sočasno izvajanje med čakanjem opravila na odobritev in nalaganje artefaktov.
- `azd pipeline config` in `az ad app federated-credential create`. Njihovi opisi izhajajo iz besedila pomoči in izvorne kode azd.
- Ta `microsoft/ai-agent-evals` akcija.
- Najmanjši nabor vlog Azure. Pri ponovnem predvajanju je bila uporabljena identiteta razvijalca.
- Ali se ob izbrisu agenta izbriše tudi njegova identiteta agenta v Entra.
- Ločena projekta za pripravo in produkcijo. Pri ponovnem predvajanju je bil za obe fazi uporabljen en projekt.

## Viri

- [Nastavitev CI/CD za gostovane agente z Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (predogled)
- [Nastavitev CI/CD za gostovanega agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Kako zagnati vrednotenje v GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (predogled)
- [Zagon vrednotenj agentov z azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (predogled)
- [Pregled razširitve Microsoft Foundry za vrednotenja](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promocija gostovanih agentov v produkcijo z Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Upravljanje gostovanih agentov](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Življenjski cikel razvoja agenta v Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Gostovani agenti v storitvi Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Časovnica upokojitve modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Preverjanje pristnosti v Azure iz GitHub Actions z OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Raziščite podporo Azure Developer CLI za CI/CD-cevovode](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Opombe ob izdaji azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [O utrjevanju varnosti z OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Upravljanje okolij za uvajanje](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referenca za varno uporabo](https://docs.github.com/en/actions/reference/security/secure-use)
- [Posodabljanje dejanj z Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Uporaba pogojev za nadzor izvajanja opravil](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) in [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Naslednji koraki

- Spremljajte agenta po izdaji: [Lekcija 12: spremljanje produkcije](../lesson-12-production-monitoring/README.md).
- Pred naslednjo izdajo izboljšajte agenta na podlagi njegovih sledi: [Lekcija 9: optimizator agenta](../lesson-9-agent-optimizer/README.md).
- Zaženite načrtovana opravila za agenta: [Lekcija 10: rutine](../lesson-10-routines/README.md).
- Agentu dodajte pomnilnik in spretnosti: [Lekcija 14: pomnilnik in spretnosti](../lesson-14-memory-and-skills/README.md).
- Ponovno preglejte samo uvajanje: [Lekcija 4](../lesson-4-agentdeployment/README.md) in [lekcija 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->