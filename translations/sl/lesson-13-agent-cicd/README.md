# Lekcija 13: Dostavite agente s CI/CD

V 4. in 5. lekciji ste agenta Developer Onboarding uvedli ročno z `azd deploy`. To deluje pri prvi izdaji. Pri deseti pa ne: nihče se ne spomni, katera različica je v uporabi, nihče znova ne izvede preverjanj, sprememba poziva z napako pa doseže uporabnike, še preden jo kdo prebere.

V tej lekciji boste za istega agenta vzpostavili cevovod. Ocenjen bo vsak zahtevek za prenos sprememb. Vsaka združitev bo zgrajena, preizkušena, uvedena v pripravljalno okolje, preverjena s hitrimi testi in prenesena v produkcijo šele po odobritvi osebe. Na voljo boste imeli dva pripravljena poteka dela za GitHub Actions, datoteko za hitre teste, ki jo lahko zaženete tudi na prenosniku, manjše vrednotenje in navodila za povrnitev različice.

> **Stanje:** preverjeno 10. decembra 2026. Ukaz `azd ai eval` ukaz (razširitve `azure.ai.evaluations` 1.0.0-beta.2) in `microsoft/ai-agent-evals` dejanje GitHub sta **beta**, in deli navodil Learn za CI/CD za gostovane agente so označeni kot **(predogled)**. Ukazi in izhod se lahko spremenijo. Strani Learn so navedene v razdelku [Viri](#sources).

> **Kaj je preverjeno:** preizkusi brez povezave v `tests/test_agent_cicd.py` in `actionlint` preverjajo obe predlogi potekov dela. Ukaze, ki jih izvajajo poteki dela, smo ročno znova zagnali v začasnem projektu Microsoft Foundry z azd 1.40.2 in `azure.ai.agents` 1.3.1. **Noben potek dela, gostovan v GitHubu, ni bil zagnan, prav tako ni bil zagnan `azd pipeline config` ni bil zagnan.** Celoten seznam je v razdelku [Kaj je preverjeno](#what-is-validated).

## Cilji učenja

Po tej lekciji boste znali:

- Razložiti, kako se dostava agenta razlikuje od dostave običajne aplikacije.
- Nastaviti prijavo brez gesla med GitHubom in Azure (OIDC), in natančno vedeti, kaj `azd pipeline config` ustvari.
- Pogojevati združitev zahtevkov za prenos sprememb z doseženim pragom uspešnosti vrednotenja z `azd ai eval`.
- Uvesti v pripravljalno okolje, izvesti hitre teste in prenesti v produkcijo po odobritvi, ne da bi promet preusmerili na nepreizkušeno različico.
- Povrniti prejšnje stanje tako, da končno točko usmerite na znano dobro različico.
- Ohraniti nizke stroške cevovoda, zagotoviti varnost zahtevkov za prenos sprememb iz razcepov in zaščito pred napadi na dobavno verigo.

## Predpogoji

| Potrebujete | Zakaj |
| --- | --- |
| Agenta iz 4. lekcije, gostovanega v oblaku in vsaj enkrat uvedenega | Cevovod uvede `lesson-4-agentdeployment/hosted-agent`. |
| [3. lekcije](../lesson-3-agent-evals/README.md) (vrednotenja) | Vrata ponovno uporabijo zamisel vrednotenj z ocenami razsodnika. |
| Repozitorij GitHub, ki ga lahko upravljate, z okolji | V okoljih so shranjene odobritve in spremenljivke za posamezne stopnje. V brezplačnem paketu GitHub so okolja na voljo samo za javne repozitorije. |
| Azure Developer CLI (`azd`) 1.40.2 ali novejši | Predloge določajo različico 1.40.2. |
| Razširitev `azure.ai.agents` razširitve (1.3.1) | Namestite jo z ukazom `azd extension install azure.ai.agents --version 1.3.1`. |
| Razširitev `azure.ai.evaluations` razširitve (**beta**, 1.0.0-beta.2) | Namestite jo z ukazom `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Razširitveni `microsoft.foundry` paket je ne vključuje, zato jo namestite posebej. |
| Python 3.13 | Preizkusi agenta iz 4. lekcije v CI se izvajajo v različici 3.13. |
| GitHub CLI (`gh`) | Nastavi spremenljivke in preveri pripete različice dejanj. |
| `jq` in `yq` (izbirno) | Ponovite korake poteka dela v svojem računalniku. Predloge uporabljajo kopije, ki so že na voljo v gostovanih izvajalnikih GitHub. |
| Dovoljenje za ustvarjanje registracije aplikacije Microsoft Entra in dodeljevanje vlog v projektu Foundry | OIDC potrebuje identiteto za cevovod. Če je ne morete ustvariti, prosite skrbnika. |

Predlogi berejo ime uvedbe modela iz spremenljivke `MODEL_DEPLOYMENT` in uporabljajo `gpt-5.1` za klepet in za razsodnika vrednotenja. Modeli se umikajo po objavljenem urniku, zato preverite [urnik umika modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) preden izberete uvedbo za cevovod, ki bo deloval več mesecev.

## Kako se dostava agenta razlikuje od dostave aplikacije

Cevovod za agenta ima enake stopnje kot kateri koli drug: gradnja, preizkus, uvedba, izdaja. Spremeni se to, kaj lahko zagotavlja posamezna stopnja.

| Vidik | Cevovod za običajno aplikacijo | Cevovod za agenta |
| --- | --- | --- |
| Kaj pomeni uspešen preizkus | Enak vhod, enak izhod. Preverite enakost. | Isti poziv vsakič dobi drugače ubeseden odgovor. **Primeri hitrih testov** uporabljajo nenatančne podnize, ki ne razlikujejo med velikimi in malimi črkami, da potrdijo, da je agent aktiven in ostaja v okviru svoje vloge. Vrednotenje **vrednotenje** oceni kakovost: model razsodnik ocenjuje odgovore na naboru podatkov, vrata pa temeljijo na deležu uspešnih primerov, ne na tem, da je »vse zeleno«. |
| Kaj se spremeni brez potrditve sprememb | Skoraj nič: odvisnosti so zaklenjene. | Različice uvedbe modela (se umikajo, kvote se spreminjajo), prav tako se spreminjajo končne točke orodij in vsebina vektorskih shramb. Ista potrditev sprememb se lahko naslednji teden obnaša drugače, zato preverjanja izvajajte tudi po urniku ([12. lekcija](../lesson-12-production-monitoring/README.md)). |
| Uvedba v primerjavi z izdajo | Uvedba je hkrati izdaja. | `azd deploy` ustvari novo, nespremenljivo različico agenta **različico**. Končna točka agenta privzeto uporablja najnovejšo različico, razen če določite drugo. Izdaja je torej sprememba usmerjanja, zato najprej določite različico za produkcijo. |
| Povrnitev prejšnjega stanja | Znova uvedite staro gradnjo. | Končno točko usmerite na starejšo različico. Različice ostanejo, dokler jih ne izbrišete, njihove številke pa se nikoli ne uporabijo znova. |
| Identitete | Ena identiteta za uvedbo. | Identiteta cevovoda izvaja uvedbo. Lastna identiteta vsakega agenta kliče modele in orodja med izvajanjem. Vsakemu dodelite samo potrebne vloge. |
| Okolja | Pogosto ena aplikacija z več mesti. | Learn priporoča po en projekt Foundry za vsako okolje. |
| Stroški izvajanja preizkusa | Minute procesorskega časa. | Tudi žetoni modela. Vrednotenje s petimi vrsticami je uporabilo približno 10.000 do 12.000 žetonov razsodnika, ponovni zagon za to lekcijo pa je trajal približno minuto. |

## Vsebina te lekcije

| Pot | Opis |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Potisnite spremembe v `main`: gradnja in preizkus, uvedba v pripravljalno okolje, hitri testi in nato prenos v produkcijo po odobritvi. |
| `workflows/evaluate-agent.yml` | Vrata za zahtevke za prenos sprememb: preverjanja brez povezave za vse, vrednotenje v živo za zahtevke iz istega repozitorija. |
| `smoke-cases.json` | Pet ponovljivih primerov hitrih testov v obliki, ki jo uporablja potek dela za hitre teste v tečaju. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definicija vrednotenja in nabor podatkov s petimi vrsticami. |
| `evals/evidence.jq` | Iz seznama dovoljenih datotek izdela dokazni artefakt, zato odgovori agenta nikoli ne zapustijo izvajanja. |
| `rollback.md` | Navodila za povrnitev prejšnjega stanja. |

Poteki dela so v tej mapi, ne v `.github/workflows/`, zato se v repozitoriju tečaja nikoli ne zaženejo. Če jih želite uporabiti, jih kopirajte v svoj repozitorij ([5. korak](#step-5-copy-and-adapt-the-templates)).

## Pregled cevovoda

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Vrata | Kje | Cevovod se ustavi, kadar |
| --- | --- | --- |
| Enotski preizkusi | `build-test`, `offline-checks` | Kateri koli preizkus agenta ne uspe ali agent nima preizkusov. |
| `azd ai agent doctor --local-only` | `build-test` | Definicija projekta ali datoteke paketa so napačne. Prijava v Azure ni potrebna. |
| Primeri hitrih testov | `deploy-staging`, `promote-production` | Uvedena različica ne odgovori ali odstopi od svoje vloge. |
| Delež uspešnih primerov vrednotenja | `live-eval` | Uspešnih je manj kot 80 odstotkov vrstic. |
| Odobritev okolja | `evaluation`, `production` | Zahtevani pregledovalec ni odobril spremembe. |
| Preverjanje uporabljene različice | `promote-production` | Končna točka ne uporablja različice, ki ste jo pravkar prenesli v produkcijo. |

## 1. korak: Zaženite preverjanja v svojem računalniku

Zaženite, kar izvaja opravilo `build-test` , da vas rdeč cevovod nikoli ne preseneti.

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

Ukaz se konča z 0, če je bilo uspešno vsaj eno preverjanje in nobeno ni spodletelo, z 1, če katero koli preverjanje ni uspelo, in z 2, če so bila preskočena vsa preverjanja. `azd env new` nastavi novo okolje kot privzeto, zato po koncu izbrišite mapo `.azure/offline` in zaženite `azd env select <your-environment>` za vrnitev v svoje okolje.

## 2. korak: Ponovite primere hitrih testov

`smoke-cases.json` ima enako obliko kot datoteka, ki jo uporablja potek dela za hitre teste v tečaju. Vsak primer pošlje poziv agentovi končni točki Responses in preveri odgovor:

| Trditev | Pomen |
| --- | --- |
| `status` | Koda stanja HTTP se mora ujemati. |
| `contains_any` | Pojaviti se mora vsaj ena od besed. |
| `contains_all` | Pojaviti se morajo vse besede. |
| `contains_none` | Ne sme se pojaviti nobena od besed. |

Pri ujemanju se ne razlikuje med velikimi in malimi črkami, zato lahko agent odgovor ubesedi drugače. `save_response_id_as` in `use_previous_response_id` poveže dva zaporedna pogovorna koraka, s čimer `threading-turn-2` preveri, ali si agent zapomni, kaj ste povedali.

Primerov hitrih testov naj bo malo in naj bodo poceni. Potrdijo, da je agent aktiven in ostaja v okviru svoje vloge. Kakovost ocenjuje vrednotenje.

Cevovod te primere zažene z dejanjem `JFolberth/ai-smoketest` . Isti zagonski skript lahko v prenosniku zaženete z isto pripeto potrditvijo sprememb. Najprej uvedite agenta in preberite različico, ki jo je ustvaril:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Izhod `show` vključuje ID-je, zato preberite samo polja, ki jih potrebujete: `name`, `version` in `status`.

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

Zamenjajte `--agent-version 1` z različico, o kateri poroča `show` . Če želite preizkusiti različico, ki jo uporablja končna točka, izpustite zastavico. Nastavite `FOUNDRY_PROJECT_ENDPOINT` na `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Ko končate, izbrišite `smoke-tests.py` . To je prenesena kopija, ne del lekcije.

## 3. korak: Omogočite GitHubu prijavo v Azure brez skrivnosti

OpenID Connect (OIDC) omogoča poteku dela, da kratkotrajni žeton GitHub zamenja za žeton Azure. Gesla vam ni treba shraniti. Azure zaupa **združeni poverilnici** , ki določa, da lahko žetoni iz tega repozitorija s tem subjektom delujejo kot ta aplikacija. Dejanje `azure/login` izvede zamenjavo. `azd config set auth.useAzCliAuth true` Nato poskrbi, da azd ponovno uporabi to sejo Azure CLI.

Identiteto lahko ustvarite na dva načina:

| | `azd pipeline config` | Ročno (portal ali `az`) |
| --- | --- | --- |
| Potrebni trud | En interaktivni ukaz. | Več korakov. |
| Vloge | Privzeto dodeli vloge Contributor in User Access Administrator. `--principal-role` spremeni vloge. | Dodelite vloge, ki jih navaja Learn: **Foundry User** in **Contributor** v projektu Foundry. |
| Združene poverilnice | Samo za veje in zahtevke za prenos sprememb. | Po ena za vsak uporabljeni subjekt, vključno z okolji. |
| Spremenljivke | Zapiše spremenljivke repozitorija. | Zapišete jih sami. |
| Primerno za | učenje v naročnini peskovnika. | Naročnine v skupni rabi in produkcijske naročnine. |

### Kaj `azd pipeline config` počnete

`azd pipeline config` je interaktivno. Ne more se zagnati z možnostjo `--no-prompt`, tudi če azd v CI samodejno vklopi način brez pozivov. Ker spremeni vaš najemnik, ta lekcija tega **ni** zagnala. Spodnji opis temelji na pomoči ukaza in izvorni kodi azd 1.40.2.

```bash
azd pipeline config
```

Ukaz:

1. ustvari ali ponovno uporabi (`--principal-id`, `--principal-name`)registracijo aplikacije Microsoft Entra in storitveno glavno ime.
2. Dodeli ji vloge. Privzeto sta to Contributor in User Access Administrator za vašo naročnino, kar je veliko več, kot potrebuje cevovod za uvedbo.
3. Doda združene poverilnice z izdajateljem `https://token.actions.githubusercontent.com` in občinstvom `api://AzureADTokenExchange`. Subjekti so `repo:<owner>/<repo>:pull_request`, vaša trenutna veja in `main`.
4. Nastavi spremenljivke **repozitorija**, , ne skrivnosti: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` in `AZURE_CLIENT_ID`. Ti ID-ji niso poverilnice. Skrivnosti so samo iz `pipeline.secrets` v `azure.yaml`.
5. Doda začetno predlogo `.github/workflows/azure-dev.yml` , če je v vašem repozitoriju še ni. Predloga nima pripete različice in ima vrhnji ključ `id-token: write`, zato raje uporabite predloge iz te lekcije.

Ne **ustvarja** zveznih poverilnic za okolja GitHub. Če ste uporabljali starejšo različico azd in vaši parametri Bicep ali Terraform vsebujejo narekovaje, poševnice nazaj ali nove vrstice, po nadgradnji na azd 1.40.2 ukaz zaženite znova, ker je ta izdaja spremenila način shranjevanja teh vrednosti (glejte opombe ob izdaji v [Viri](#sources)).

Ne uporabljajte `--auth-type client-credentials` za ta cevovod. Ustvari dolgotrajen skrivni ključ, čemur se OIDC pravzaprav izogne.

### Dodajte poverilnice okolij

Opravilo, ki deklarira `environment:` prejme zadevo OIDC `repo:<owner>/<repo>:environment:<name>`. Vsako od treh okolij v predlogah potrebuje svojo zvezno poverilnico:

| Opravilo | Okolje | Zadeva |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Shranite to kot `credential-production.json`, nato ponovite za drugi dve z njunima imenoma in zadevama. Ta korak v okviru lekcije ni bil izveden:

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

Nato identiteti dodelite vloge, ki jih Learn navaja za uvajanje kode: **Uporabnik Foundry** in **Sodelavec**, v ciljnem projektu Foundry. Dodelitev omejite na projekt, ne na naročnino. Uvajanje vsebnikov zahteva dodatne vloge Azure Container Registry. Za produkcijo uporabite ločen projekt Foundry in, v idealnem primeru, ločeno identiteto.

## 4. korak: Ustvarite okolja in spremenljivke

Ustvarite okolja v razdelku **Nastavitve** > **Okolja**:

| Okolje | Uporablja | Zaščita |
| --- | --- | --- |
| `evaluation` | Živo vrednotenje zahteve za združitev | Obvezni pregledovalci. Zahteva za združitev iz istega skladišča lahko spremeni datoteko poteka dela, zato je ta odobritev varovalka, ki prepreči dostop nepreverjene kode do Azure. |
| `staging` | Uvajanje v pripravljalno okolje | Veje za uvajanje: `main` samo. |
| `production` | Promocija v produkcijo | Obvezni pregledovalci (do šest), **Prepreči samopregled**, veje za uvajanje: `main` samo. |

Vrednost `environment:` opravila določa, katere spremenljivke in skrivnosti okolja bere; skrivnosti okolja pa so opravilu na voljo šele, ko so odobritve uspešno opravljene. Zato predloge berejo vrednosti Foundry iz posameznega okolja. Edina izjema je `AGENT_EVAL_ENABLED`: `live-eval` opravila `if:` se ovrednoti, preden je znano njegovo okolje, zato mora biti to stikalo **skladišča** spremenljivka.

Te spremenljivke dodajte v **vsako** okolje z lastnimi vrednostmi za to okolje. Uporabite `gh variable set` ali stran z nastavitvami:

| Ime | Vrednost |
| --- | --- |
| `AZURE_CLIENT_ID` | aplikacije registracije aplikacije (odjemalski) ID. |
| `AZURE_TENANT_ID` | ID vašega najemnika Entra. |
| `AZURE_SUBSCRIPTION_ID` | Naročnina, v kateri je projekt Foundry. |
| `AZURE_LOCATION` | Regija projekta, na primer `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID vira Azure za projekt, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Ime uvedbe modela v tem projektu, na primer `gpt-5.1`. |
| `VECTOR_STORE_ID` | Shramba vektorjev, po kateri išče agent iz lekcije 4. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Nato vklopite živo vrednotenje. Privzeto je izklopljeno, dokler ne nastavite te spremenljivke skladišča:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Skrivnosti ali spremenljivke?

| Vrednost | Shrani kot | Zakaj |
| --- | --- | --- |
| ID-ji odjemalca, najemnika in naročnine | Spremenljivka (ali skrivnost okolja, če to vaša organizacija raje uporablja) | Identificirajo identiteto. Niso poverilnice: o tem, kdo se lahko prijavi, odloča zadeva zvezne poverilnice. Predloge berejo `secrets.X || vars.X`, zato je ustrezna katera koli možnost. |
| Končna točka Foundry, ID projekta, ime modela | Spremenljivka | Konfiguracija. |
| Gesla, ključi, skrivnosti odjemalca | Nikamor. | OIDC jih odpravi. Če katero dodate, jo shranite kot skrivnost okolja in je nikoli ne izpišite. |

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

Pred pošiljanjem naredite te spremembe:

| Kje | Kaj |
| --- | --- |
| `env:` na vrhu vsake datoteke | `AGENT_DIR`, `SERVICE` (ime storitve v `azure.yaml`), `SMOKE_CASES`, in pripete različice. |
| `paths:` filtri | Filtri ne morejo brati `env`, zato spremenite tudi dobesedne poti. |
| `PASS_RATE`, `MAX_ROWS` | Prag vrat in omejitev velikosti nabora podatkov v `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` ter svoj nabor podatkov. |

Vsako dejanje v predlogah je pripeto na celoten SHA objave, različica pa je navedena v zaključnem komentarju. Vsako pripeto različico preverite sami. Ukaz izpiše objavo, na katero kaže oznaka:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Za `actions/checkout` pri `v7.0.1` izpiše `3d3c42e5aac5ba805825da76410c181273ba90b1`, vrednost v predlogah.

## Kako deluje potek dela za uvajanje

`deploy-hosted-agent.yml` se zažene ob potisku sprememb v `main` ki spreminjajo agenta, primere za preizkus delovanja ali potek dela, ter na zahtevo. Vrednosti na najvišji ravni `permissions` so prazne. Vsako opravilo zahteva samo tisto, kar potrebuje, pravice `id-token: write`.

### Gradnja in preizkus

`build-test` nima dostopa do Azure. Namesti odvisnosti agenta, izvede njegove enotske preizkuse (in ne uspe, če jih ni, saj cevovod brez preizkusov ne preverja ničesar), preveri veljavnost `smoke-cases.json` z `jq`, nato pa izvede `azd ai agent doctor --local-only` z nadomestnimi vrednostmi.

### Uvajanje v pripravljalno okolje

`deploy-staging` se izvaja v okolju `staging` , vsakič po eno (`cancel-in-progress: false`, zato novejši zagon počaka, namesto da bi prekinil uvajanje na pol). Prijavi se z OIDC, nato pa:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` se izvaja na svežem izvajalniku, zato potek dela nastavi vsako vrednost, ki jo potrebuje agentov `azure.yaml` : najemnika, končno točko in ID projekta, uvedbo modela ter shrambo vektorjev. Potek dela zapiše izhod `show` v datoteko pod `$RUNNER_TEMP` ter izpiše samo različico in stanje. Stanje mora biti `active`. Nato se primeri za preizkus delovanja izvedejo prav na tej različici.

Pred uvajanjem potek dela poskrbi, da je `azure.yaml` naveden v agentovem `.agentignore`. azd zapakira `azure.yaml` skupaj s kodo, razen če to izključite, produkcijsko opravilo pa ureja `azure.yaml` v delovnem prostoru izvajalnika. Brez izključitve bi sprememba usmerjanja spremenila paket in ustvarila novo različico.

### Promocija v produkcijo

`promote-production` počaka na pregledovalca. Pregledovalec lahko odobri spremembo več ur po potisku, zato se opravilo začne z varovalko: če ima `main` novejšo objavo od tiste, ki jo je ta zagon zgradil, se ustavi. Namesto tega odobrite novejši zagon. Nato:

1. **Poiščite različico, ki jo trenutno uporablja produkcija.** Svež izvajalnik nima stanja azd za agenta, zato opravilo poizve pri API-ju REST Foundry, katero različico uporablja končna točka. Odgovor 404 pomeni, da gre za prvo izdajo.
2. **Pripnite produkcijo na to različico.** Končna točka privzeto uporablja najnovejšo različico, razen če izbirnik različice določa drugače, in `azd deploy` uporabi izbirnik v `azure.yaml`. Zato opravilo zapiše pravilo s 100-odstotnim deležem za trenutno različico v `azure.yaml`, nato zažene `azd ai agent endpoint update "$SERVICE" --force --no-prompt` in preveri rezultat z `azd ai agent endpoint show "$SERVICE" -o json`. Nova različica ni ustvarjena.
3. **Uvedite kandidata.** `azd deploy --no-prompt` ustvari novo različico. Produkcija še naprej uporablja pripeto različico.
4. **Preizkusite kandidata** prek seje, pripete na različico. Pripeta seja med izvajanjem računanja ostane pri kandidatu. Po časovni omejitvi nedejavnosti (privzeto 15 minut) se nadaljuje z različico končne točke.
5. **Promovirajte.** Zapišite pravilo s 100-odstotnim deležem za kandidata in znova zaženite `endpoint update` .
6. **Preverite.** Nova zahteva brez seje se mora odzvati iz promovirane različice. Odziv jo navede v `agent_reference.version`.
7. **Ponovno izvedite preizkus delovanja, kot ga vidijo odjemalci**, brez različice.
8. **Razveljavite ob napaki.** Če kateri koli korak po promociji ne uspe, opravilo znova pripne prejšnjo različico. Kandidata nikoli ne izbriše. Glejte [rollback.md](rollback.md).

Pomembne so tri podrobnosti, ki jih je ponovitev za to lekcijo potrdila:

- Izbirnik je dobesedna vrednost. azd ne razširi `${VAR}` znotraj `agentEndpoint`, zato opravilo uredi datoteko v delovnem prostoru izvajalnika. Sprememba ni nikoli potrjena v skladišče.
- Izbirnik sprejme eno pravilo s 100-odstotnim deležem. Delitev na dve pravili je bila zavrnjena z odgovorom HTTP 400, zato predloge ves promet usmerijo na eno različico.
- Prve izdaje ni mogoče varovati z vrati. Ničesar ni mogoče pripeti, privzeti izbirnik pa uporablja najnovejšo različico. Kljub temu jo varujeta odobritev in preizkus delovanja v pripravljalnem okolju.

## 6. korak: Zahteve za združitev omejite z vrednotenjem

`evaluate-agent.yml` ima dve opravili.

**`offline-checks`** se izvaja za vsako zahtevo za združitev, tudi za tiste iz razcepljenih skladišč. Izvede preizkuse agenta, preveri primere za preizkus delovanja, preveri, ali definicija vrednotenja vsebuje en cilj agenta in vsaj en ocenjevalnik, ter ne uspe, če je nabor podatkov prazen, vsebuje vrstico brez `query`ali več kot `MAX_ROWS` vrstic. Ne porablja žetonov.

**`live-eval`** se izvaja samo, kadar so izpolnjeni vsi naslednji pogoji: spremenljivka skladišča `AGENT_EVAL_ENABLED` je `true`, zahteva za združitev prihaja iz istega skladišča, ni osnutek in njen avtor ni Dependabot. Zahteve za združitev iz razcepljenih skladišč in zahteve Dependabota ne dobijo skrivnosti ali žetona OIDC, zato ne dosežejo tega opravila. Opravilo:

1. uvede kodo zahteve za združitev kot **začasnega agenta** z imenom `<agent>-pr<number>-<run id>`, tako da storitvi dodeli novo ime v kopiji datoteke `azure.yaml`na izvajalniku. Vsaka zahteva za združitev preizkusi svojo kodo in se nikoli ne dotakne pravega agenta.
2. Izvede preizkuse delovanja začasnega agenta. Pet poceni zahtev potrdi, da uvajanje deluje, preden vrednotenje porabi žetone za ocenjevanje.
3. Registrira vrednotenje z imenom, ki je edinstveno za ta zagon, ga zažene in počaka:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Zgradi artefakt **dokazil** z `evals/evidence.jq`, opravilu doda zbirno tabelo in preverjanje označi kot neuspešno, če vrata niso prestana.
5. Vedno, tudi ob napaki ali preklicu, izbriše vrednotenje in začasnega agenta:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Kako deluje stopnja uspešnosti

`--fail-on "pass-rate=0.8"` deli število uspešnih vrstic s skupnim številom vrstic. Neuspešne, napačne in preskočene vrstice se vse štejejo v breme zagona, zato ena pokvarjena vrstica vpliva enako kot en napačen odgovor.

Definicija v `evals/azure.eval.yaml` uporablja vgrajeni `builtin.relevance` ocenjevalnik, ki vsak odgovor oceni z oceno od 1 do 5. Vrstica je uspešna, ko njena ocena doseže prag ocenjevalnika, ki je 3, razen če nastavite `initializationParameters.threshold`. Ponovitev je potrdila, da se prag za posamezni ocenjevalnik upošteva. Model za ocenjevanje določa `MODEL_DEPLOYMENT`, zato zagon ne potrebuje nobene druge uvedbe.

Pri ponovitvi sta dve podrobnosti vzeli čas:

- **Preslikajte odgovor v `{{sample.output_text}}`.** Privzeta preslikava pošlje `sample.output_items`, kar povzroči napako pri vrsticah, kjer je agent poklical gostovano orodje MCP. Napačne vrstice se štejejo v breme stopnje uspešnosti.
- **Za prvi zagon uporabite ime vrednotenja, ne njegovega ID-ja.** `azd ai eval run start` potrebuje `--eval <name>` in `--path`. Svež izvajalnik z `create` vedno ustvari novo skupino vrednotenj, zato ima vsak zagon svoje ime in jo izbriše.

### Izhodne kode

Learn navaja, da ukaz vrne 1 ob kršitvi kakovosti in ob operativni napaki. V ponovitvi je azd 1.40.2 z različico `azure.ai.evaluations` 1.0.0-beta.2 vrnil **2** ob kršitvi kakovosti in **1** ob operativni napaki. Potek dela vsako neničelno izhodno kodo obravnava kot napako, zato ni odvisen od razlike. Enako naj ravnajo tudi vaši skripti.

### Kaj vsebujejo dokazila

Neobdelani izvoz vsebuje vse odgovore agenta, povezavo do poročila in uporabniško ime, zato ga potek dela nikoli ne naloži. `evals/evidence.jq` kopira samo seznam dovoljenih elementov: nastavitve vrat, stanje in število zagonov, porabo žetonov ter za vsako vrstico poizvedbo, različico agenta, ocenjevalnik, rezultat, prag, oznako in razlog presoje, omejen na 300 znakov. V razlogu je lahko citiranih nekaj besed iz odgovora, zato artefakt obravnavajte kot občutljiv. Hrani se 14 dni. Neobdelane datoteke se izbrišejo v koraku čiščenja.

### Sami zaženite preverjanje

Preden zaupate CI-ju, zaženite preverjanje za nameščenega agenta. `evals/azure.eval.yaml` cilje `dev-onboarding`.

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

Vzemite `<run-id>` iz izhoda. Izhodno kodo preverjanja posredujte v `run start` vsebuje celotne odgovore in povezavo do poročila, zato je izključen iz Gita. Ko končate, ga izbrišite. V PowerShellu zamenjajte `--arg gate_exit`. `export.json` z `"$FOUNDRY_PROJECT_ENDPOINT"` in uporabite `$env:FOUNDRY_PROJECT_ENDPOINT` Alternativne možnosti `cd lesson-13-agent-cicd\evals`.

### Beta (Learn opisuje tudi)

GitHub Action `microsoft/ai-agent-evals` , ki sprejme ID-je agentov kot (`v3-beta`). Je v različici `name:version`Beta **, uporablja pa spremenljivo oznako, poleg tega ga ta lekcija ni zagnala. Če ga boste uporabili, ga pripnite na pregledano objavo, tako kot vsako drugo akcijo v tem priročniku.**, Opomba o API-ju Evals

### SDK OpenAI za Python izpiše obvestilo, da je API Evals na platformi OpenAI zastarel in da bo 30. novembra 2026 ukinjen. Ocenjevalni zagoni za to lekcijo so bili 10. decembra 2026 še vedno uspešni, strani Learn za

in GitHub Action pa na ta dan niso omenjale zastarelosti. Ta lekcija uporablja `azd ai eval` , pot, ki jo Learn dokumentira za cevovode. Preden jo uporabite, znova preberite strani Learn v razdelku `azd ai eval`Viri [in bodite pozorni na spremembe.](#sources) Zaščita vej

## Zaščitite

v razdelku `main` Nastavitve **Veje** > **ali v naboru pravil** (Zahtevajte zahtevo za združitev pred združitvijo ter odobritev lastnikov kode. Dodajte vnos):

- za `CODEOWNERS` , da bodo spremembe poteka dela zahtevale pregled odgovornih za cevovod. `.github/workflows/` Zahtevajte preverjanja stanja
- Preverjanja brez povezave **in** Ocenite agenta zahteve za združitev **Pred združitvijo zahtevajte posodobitev vej.**.
- Blokirajte prisilne potiske in brisanje.
- Zahtevano opravilo, ki je

preskočeno **, poroča o** in ne blokira združitve. Tako se zahteve za združitev iz razcepov, osnutki zahtev za združitev in neustavljena nastavitev `Success` prebijejo mimo preverjanja v živo. Pri prispevkih iz razcepov preglejte spremembo, nato pa vejo potisnite v svoje skladišče, da bo zahteva za združitev prišla iz istega skladišča in se bo preverjanje zagnalo. Manjkajočo nastavitev `AGENT_EVAL_ENABLED` obravnavajte kot izklopljeno preverjanje, ne kot uspešno. `AGENT_EVAL_ENABLED` Nadzor stroškov

## Ukrep

| Kako ga uporabljajo predloge | Filtri poti |
| --- | --- |
| Oba poteka dela se zaženeta samo, ko se spremenijo agent, ocenjevanje, preizkusi delovanja ali datoteka poteka dela. | Sočasnost |
| Ocenjevanje prekliče starejši zagon iste zahteve za združitev. Opravila za uvajanje se namesto tega postavijo v čakalno vrsto, da uvajanje ni nikoli prekinjeno na polovici. | Pravila za preskakovanje |
| Osnutki zahtev za združitev, zahteve za združitev iz razcepov in zahteve Dependabota nikoli ne zaženejo opravila v živo. | Stikalo |
| Opravilo v živo ostane izklopljeno, dokler | ni `AGENT_EVAL_ENABLED` Omejitev števila vrstic `true`. |
| prepreči opravilo brez povezave, še preden se porabijo žetoni. | `MAX_ROWS` (25) Majhni nabori podatkov |
| Ocenjevanje s petimi vrsticami je porabilo približno 10.000 do 12.000 žetonov za presojo in trajalo 50 do 75 sekund. | Klici za presojo se štejejo v omejitev števila žetonov na minuto za uvajanje, zato lahko dve hkratni zahtevi za združitev pri ocenjevanju na majhnem uvajanju prejmeta HTTP 429. Če se to zgodi, za CI uporabite ločeno uvajanje. Če se izvajalnik ustavi pred korakom čiščenja, začasni agent in ocenjevanje ostaneta. Občasno poiščite preostale elemente: agenti se imenujejo |

, ocenjevanja pa `<agent>-pr<number>-<run id>`. Brisanje ocenjevanja ne izbriše nabora podatkov, ki ga je uporabilo: po ponovnem zagonu ukazov iz te lekcije so v projektu še vedno ostali nabori podatkov z imeni `pr<number>-<run id>-<attempt>`, ki so se ujemala z `eval-data-<timestamp>` zato izbrišite tudi te `evals/dataset.jsonl` glejte (Čiščenje [. Preverjanj zahtev za združitev ne zaženite znova po urniku. Neprekinjeno ocenjevanje produkcije je opisano v](#clean-up))Lekciji 12 [Povrnitev](../lesson-12-production-monitoring/README.md).

## je priročnik za postopke. Na kratko: povrnitev je sprememba usmerjanja, ne ponovno uvajanje. Končno točko pripnite na zadnjo dobro različico z uporabo

`rollback.md` in nato preverite, katera različica odgovarja. Slabe različice ne izbrišite prenagljeno. Learn izrecno navaja, da brisanje ni povrnitev. `azd ai agent endpoint update`Okrepitev cevovoda

## Praksa

| Zakaj | Vsako akcijo pripnite na celoten SHA objave, različico pa navedite v zaključnem komentarju |
| --- | --- |
| Oznake se spreminjajo. Kompromitirana oznaka se zažene v vašem cevovodu z vašimi dovoljenji. | Naj Dependabot posodablja pripete različice |
| Glejte spodnji izsek. SHA in komentar posodobi skupaj. | Vklopite pravilnik skladišča, ki za akcije zahteva celotne SHA-je objav |
| Platforma nato zavrne nepripeto akcijo, namesto da bi se zanašala na pregled. | na vrhu, nato pa za vsako opravilo |
| `permissions: {}` Opravilo ne dobi ničesar, česar ni zahtevalo. | se prikaže samo pri opravilih, ki se vpišejo v Azure. `id-token: write` pri prevzemu kode |
| `persist-credentials: false` Žeton opravila ne ostane v prevzetem skladišču. | Nikoli ne uporabljajte |
| s kodo iz zahteve za združitev `pull_request_target` Zažene se s skrivnostmi. Te predloge uporabljajo | Nikoli ne vstavljajte `pull_request`. |
| besedila v `${{ github.event.* }}` Nezaupanja vredni naslovi in imena vej postanejo koda lupine. Posredujte jih prek `run:` | Ne izpisujte `env:`. |
| ali neobdelanega `azd env get-values` izhoda `azd ai agent show` Vsebujejo ID-je in končne točke. Izpišite samo dve polji, ki ju potrebujete. | ID-je hranite zunaj blokov korakov |
| ki jih ne morete skriti `env:` GitHub na vrhu dnevnika izpiše vrednosti koraka, zato predloge ID-je zagonov posredujejo prek datotek v | Preglejte spremembe v `env:` prek Code Owners `$RUNNER_TEMP`. |
| Zahteva za združitev iz istega skladišča lahko spremeni potek dela, ki dobi dostop do Azure. Odobritev okolja je drugi varnostni ukrep. `.github/workflows/` Dependabot bere samo poteke dela v | zato najprej kopirajte predloge. To shranite kot `evaluation` Odpravljanje težav |

Simptom `.github/workflows/`Vzrok `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Rešitev

| se konča z | , ni ujemajočega se zapisa združene identitete | Predmet OIDC opravila nima združenih poverilnic. Opravila z |
| --- | --- | --- |
| `azure/login` uporabljajo predmet okolja, `AADSTS70021`pa jih ne ustvari. | Dodajte poverilnico za `environment:` korak 3 `azd pipeline config` ne more pridobiti žetona ID | Opravilu manjka `repo:<owner>/<repo>:environment:<name>` ([Dodajte dovoljenje samo temu opravilu.](#add-the-environment-credentials)). |
| `azure/login` ali | se konča z napako pri avtorizaciji `id-token: write`. | običajno HTTP 403 |
| `azd deploy` Identiteta nima vloge Foundry User ali Contributor v projektu. `azd ai agent delete` Dodelite obe vlogi na ravni projekta. (se ne izvede v svežem okolju azd) | prebere vrednosti, ki jih | zapiše v okolje azd, svež izvajalnik pa jih še nima. |
| `azd ai agent show` Zaženite | `show` za `azd deploy` v istem opravilu. | deluje v svežem okolju. `show` brez `azd deploy` se ne izvede na `azd ai agent endpoint show` Gostovani agenti so aktivni |
| `azd ai agent doctor` (Agent še ni bil uveden v ta projekt. `--local-only`) Zaženite **. Cevovod uporablja samo** | pred uvajanjem. | »Ustavi se, če je prispela novejša objava« `azd deploy`Odobrili ali znova zagnali ste starejši zagon. `--local-only` Odobrite najnovejši zagon. Povrnitev pomeni ponovno pripenjanje, ne ponovnega zagona. |
| rollback.md | Preizkus delovanja se ne izvede na | Ali gre za resnično regresijo ali pa se je spremenilo besedilo. ([Preberite odgovor v dnevniku opravila, zaženite isti primer iz svojega računalnika](rollback.md)). |
| 2. korak `contains_any` | in nato popravite navodila ali razširite nabor besed. | Ocenjevanje ima ([vrstic](#step-2-replay-the-smoke-cases))Privzeta preslikava odgovorov povzroča napake pri vrsticah s klici orodij. |
| Preslikajte `errored` v | se ne izvede | Pri prvem zagonu sta potrebna ime ocenjevanja in `response` Posredujte ime, kot to stori potek dela. `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` Korak preverjanja se konča s kodo 2 | Kršena je bila kakovostna zahteva `--path`. | glejte |
| Izhodne kode | Preberite tabelo s povzetkom opravila in nato popravite agenta ali prag. (opozori, da stanja razširitve ni bilo mogoče prebrati [zagnan zunaj projekta azd. Opozorilo ni škodljivo.](#exit-codes)). | Prezrite ga. Preverite, ali je ocenjevanje izbrisano. |
| `azd ai eval` Ocenjevanje doseže HTTP 429 | `delete` Kvote za uvajanje presoje so izčrpane. | Počakajte in zaženite znova, povečajte kvoto ali za CI uporabite ločeno uvajanje. |
| Napaka »Ni testov | test | py« |
| Agent nima enotnih testov./Dodajte teste. Cevovod brez testov ne preverja ničesar._*.Preostali agenti z imenom | Korak čiščenja se ni izvedel. | Izbrišite jih na portalu Foundry. |
| Čiščenje `<agent>-pr<number>-<run id>` | Če ste za vajo ustvarili pravi cevovod, odstranite ustvarjene elemente: | Prvi ukaz izbriše agenta, ki ga storitev |

## v

opisuje, skupaj z vsemi njegovimi različicami. Zaženite ga v mapi agenta: azd poišče ime storitve v

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

, zato zavrne ime agenta, ki se razlikuje od imena storitve. Dodajte `dev-onboarding` za izbris ene različice. `azure.yaml` odstrani ocenjevanje in njegove zagone, ne pa nabora podatkov, ki ga je uporabilo. Nabori podatkov z imeni `azure.yaml`in vrsticami, ki se ujemajo z vašim `--version <number>` ostanejo v projektu, zato jih tudi poiščite in izbrišite. Ukazi za nabore podatkov prihajajo iz ločene razširitve Beta, `azd ai eval delete` Lekcija 9 `eval-data-<timestamp>` pa prikazuje, kako jo namestiti, katere ukaze uporabiti in zakaj je treba pred brisanjem po predponi preveriti vrstice nabora podatkov. Nato izbrišite okolja v razdelku `evals/dataset.jsonl` Nastavitve `azure.ai.dataset` Okolja [in spremenljivko](../lesson-9-agent-optimizer/README.md#clean-up) ter odstranite kopirane poteke dela. Z brisanjem registracije aplikacije odstranite tudi njene združene poverilnice. **Kaj je bilo preverjeno** > **Preverjeno 10. decembra 2026 z azd 1.40.2,** 1.3.1 in `AGENT_EVAL_ENABLED` 1.0.0-beta.2

## Beta

Zagon v živo `azure.ai.agents` v poskusnem projektu Microsoft Foundry, tako da so bili ukazi iz potekov dela ročno zagnani z identiteto razvijalca: `azure.ai.evaluations` Uporaba pristopa iz Lekcije 4 (**v začasni mapi z**).

**, nato** Pet preizkusnih primerov delovanja

- 5 od 5 uspešnih `azure.yaml` , tako prek skripta izvajalnika v `azd ai agent init --template`2. korak `azd deploy --no-prompt`.
- kot tudi kot navadna zahteva v (, v bashu in PowerShellu.)Pripenjanje končne točke na različico, uvajanje nove različice, njena promocija, preverjanje različice, ki je v uporabi, prek [, povrnitev in](#step-2-replay-the-smoke-cases) Sprememba [`rollback.md`](rollback.md): lastni
- Lekcije 4 `agent_reference.version`doda `azd ai agent delete --version`.
- v paket kode. Ko je bil `.agentignore` izključen, sprememba izbirnika različice in ponovni zagon `.agentignore`, `azd package` nista ustvarila nove različice. `azure.yaml` Preverjanje ocenjevanja: `azure.yaml` in `azd deploy --no-prompt` , vključno s filtrom dokazov, pragom za posameznega ocenjevalnika in izhodnimi kodami.
- Potek, ki za vsako zahtevo za združitev ustvari začasnega agenta in ga nato počisti. `create`, `run start`, `run show --wait --fail-on`, `run output export`7 uspešnih, 0 neuspešnih, 8 preskočenih. `delete`7 uspešnih, 0 neuspešnih, 8 preskočenih
- 7 uspešnih, 0 neuspešnih, 8 preskočenih
- `azd ai agent doctor --local-only` (7 uspešnih, 0 neuspešnih, 8 preskočenih).

**Preverjeno brez povezave:** `tests/test_agent_cicd.py` razčleni oba poteka dela ter preveri pripenjanja različic, dovoljenja, sprožilce, preizkuse osnovnega delovanja, datoteke za vrednotenje, filter dokazov ter ukaze in zastavice v tej datoteki README. `actionlint` ShellCheck različice 1.7.12 ni podal nobenih opozoril za nobeno od predlog.

**Ni izvedeno:**

- Izvedba poteka dela v gostovanem okolju GitHub, zato odobritve okolja, prijava z OIDC iz izvajalnika, sočasno izvajanje med čakanjem opravila na odobritev in nalaganje artefaktov niso preizkušeni.
- `azd pipeline config` in `az ad app federated-credential create`. Njihovi opisi so povzeti iz besedila pomoči in izvorne kode azd.
- Dejanje `microsoft/ai-agent-evals` GitHub.
- Najmanjši nabor vlog Azure. Pri ponovitvi je bila uporabljena identiteta razvijalca.
- Ali se ob izbrisu agenta izbriše tudi njegova identiteta agenta v Entra.
- Ločena pripravljalna in produkcijska projekta. Pri ponovitvi je bil za obe stopnji uporabljen en projekt.

## Viri

- [Nastavitev CI//CD za gostovane agente z vmesnikom Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (predogledna različica)
- [Nastavitev CI//CD za gostovanega agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Kako izvesti vrednotenje v dejanju GitHub](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (predogledna različica)
- [Izvajanje vrednotenj agentov z vmesnikom azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (predogledna različica)
- [Pregled razširitve za vrednotenja Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promocija gostovanih agentov v produkcijo z vmesnikom Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Upravljanje gostovanih agentov](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Življenjski cikel razvoja agenta v Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Gostovani agenti v storitvi Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Urnik umika modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Preverjanje pristnosti v Azure iz dejanj GitHub z uporabo OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Raziščite podporo vmesnika Azure Developer CLI za/cevovode CI/CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Opombe ob izdaji azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [O varnostni utrditvi z OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Upravljanje okolij za uvajanje](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referenca za varno uporabo](https://docs.github.com/en/actions/reference/security/secure-use)
- [Posodabljanje dejanj z Dependabotom](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Uporaba pogojev za nadzor izvajanja opravil](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) in [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Naslednji koraki

- Po izdaji spremljajte agenta: [Lekcija 12: spremljanje produkcije](../lesson-12-production-monitoring/README.md).
- Pred naslednjo izdajo izboljšajte agenta na podlagi njegovih sledi: [Lekcija 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Izvajajte načrtovana opravila za svojega agenta: [Lekcija 10: rutine](../lesson-10-routines/README.md).
- Agenta opremite s pomnilnikom in veščinami: [Lekcija 14: pomnilnik in veščine](../lesson-14-memory-and-skills/README.md).
- Ponovno preglejte samo uvajanje: [Lekcija 4](../lesson-4-agentdeployment/README.md) in [lekcija 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->