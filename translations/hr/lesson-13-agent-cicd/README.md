# Lekcija 13: Isporuka agenata uz CI/CD

pomoću `azd deploy`. To funkcionira za prvo izdanje. Ne funkcionira za deseto: nitko se ne sjeća koja je verzija aktivna, nitko ponovno ne pokreće provjere, a loša promjena upita stiže do korisnika prije nego što je itko pročita.

U ovoj lekciji oko istog agenta postavljate cjevovod. Procjenjuje se svaki zahtjev za spajanje. Svako spajanje se izgrađuje, testira, implementira u pripremno okruženje, provjerava brzim testovima i promovira u produkciju tek nakon što ga osoba odobri. Dobivate dva GitHub Actions tijeka rada spremna za kopiranje, datoteku za brzi test koju možete ponovno pokrenuti na prijenosnom računalu, malu evaluaciju i priručnik za vraćanje na prethodnu verziju.

> **Status:** provjereno 10. prosinca 2026. Proširenje `azd ai eval` naredba (verzije `azure.ai.evaluations` 1.0.0-beta.2) i GitHub `microsoft/ai-agent-evals` Action su **beta**, a dijelovi smjernica Learn za CI/CD za hostirane agente označeni su kao **(pretpregled)**. Naredbe i izlaz mogu se promijeniti. Stranice Learn navedene su u odjeljku [Izvori](#sources).

> **Što je provjereno:** izvanmrežni testovi u `tests/test_agent_cicd.py` i `actionlint` provjeravaju oba predloška tijeka rada. Naredbe koje tijekovi rada izvode ručno su ponovno pokrenute u privremenom projektu Microsoft Foundry s azd 1.40.2 i `azure.ai.agents` 1.3.1. **Nije pokrenut nijedan tijek rada na GitHubu, a `azd pipeline config` nije pokrenuto.** Cijeli popis nalazi se u odjeljku [Što je provjereno](#what-is-validated).

## Ciljevi učenja

Nakon ove lekcije moći ćete:

- Objasniti po čemu se isporuka agenta razlikuje od isporuke obične aplikacije.
- Postaviti prijavu bez lozinke s GitHuba na Azure (OIDC), i točno znati što `azd pipeline config` izrađuje.
- Uvjetovati zahtjeve za spajanje prolaznom stopom evaluacije pomoću `azd ai eval`.
- Implementirati u pripremno okruženje, provesti brzi test i promovirati u produkciju uz odobrenje, bez usmjeravanja prometa na netestiranu verziju.
- Vratiti se na prethodnu verziju usmjeravanjem krajnje točke na poznatu ispravnu verziju.
- Održati cjevovod jeftinim, sigurnim za zahtjeve za spajanje iz forka i zaštićenim od napada na lanac opskrbe.

## Preduvjeti

| Potrebno vam je | Zašto |
| --- | --- |
| Hostirani agent iz Lekcije 4, implementiran barem jednom | Cjevovod implementira `lesson-4-agentdeployment/hosted-agent`. |
| [Lekcije 3](../lesson-3-agent-evals/README.md) (evaluacija) | Uvjet ponovno koristi ideju evaluatora koji boduju sudac-modeli. |
| GitHubovo spremište kojim možete upravljati, s okruženjima | Okruženja sadrže odobrenja i varijable za svaku fazu. U okviru GitHub Free okruženja su dostupna samo za javna spremišta. |
| Azure Developer CLI (`azd`) 1.40.2 ili noviji | Predlošci fiksiraju verziju 1.40.2. |
| Proširenje `azure.ai.agents` proširenje (1.3.1) | Instalirajte ga pomoću `azd extension install azure.ai.agents --version 1.3.1`. |
| Proširenje `azure.ai.evaluations` proširenje (**beta**, 1.0.0-beta.2) | Instalirajte ga pomoću `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Paket proširenja ga ne uključuje, pa ga instalirajte izričito. `microsoft.foundry` Paket proširenja ga ne uključuje, pa ga instalirajte izričito. |
| Python 3.13 | Testovi agenta iz Lekcije 4 u CI-ju se izvode na verziji 3.13. |
| GitHub CLI (`gh`) | Postavlja varijable i provjerava fiksne verzije akcija. |
| `jq` i `yq` (neobavezno) | Ponovno pokrenite korake tijeka rada na svom računalu. Predlošci upotrebljavaju kopije koje su već dostupne na hostiranim izvođačima GitHuba. |
| Dozvola za stvaranje registracije aplikacije Microsoft Entra i dodjelu uloga u projektu Foundry | OIDC-u je potreban identitet za cjevovod. Obratite se administratoru ako ga ne možete stvoriti. |

Predlošci čitaju naziv implementacije modela iz `MODEL_DEPLOYMENT` varijable, a tečaj upotrebljava `gpt-5.1` za razgovor i kao suca evaluacije. Modeli se povlače prema objavljenom rasporedu, stoga provjerite raspored povlačenja modela [raspored povlačenja modela](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) prije nego što odaberete implementaciju za cjevovod koji će se izvoditi mjesecima.

## Po čemu se isporuka agenta razlikuje od isporuke aplikacije

Cjevovod za agenta ima iste faze kao i svaki drugi: izgradnja, testiranje, implementacija, izdanje. Razlika je u tome što svaka faza može jamčiti.

| Pitanje | Cjevovod za običnu aplikaciju | Cjevovod za agenta |
| --- | --- | --- |
| Što znači da je test prošao | Isti ulaz, isti izlaz. Provjeravate jednakost. | Isti upit svaki put daje drukčiju formulaciju. **Slučajevi brzog testa** provjeravaju labave podnizove bez obzira na velika i mala slova kako bi dokazali da je agent aktivan i da se drži svojeg područja. Jedna **evaluacija** ocjenjuje kvalitetu: model sudac ocjenjuje odgovore na skupu podataka, a uvjet je prolazna stopa, a ne „sve zeleno”. |
| Što se mijenja bez predaje izmjene | Gotovo ništa: ovisnosti su zaključane. | Verzije implementacije modela (zastarijevaju, kvote se mijenjaju), kao i krajnje točke alata i sadržaj vektorske baze. Ista predaja izmjene može se sljedećeg tjedna ponašati drukčije, stoga provjere pokrećite i prema rasporedu ([Lekcija 12](../lesson-12-production-monitoring/README.md)). |
| Implementacija i izdanje | Implementacija je izdanje. | `azd deploy` stvara novu, nepromjenjivu verziju agenta **verziju**. Krajnja točka agenta poslužuje najnoviju verziju, osim ako odredite jednu konkretnu. Izdanje je promjena usmjeravanja, stoga najprije fiksirajte verziju za produkciju. |
| Vraćanje na prethodnu verziju | Ponovno implementirajte staru izgradnju. | Usmjerite krajnju točku na stariju verziju. Verzije ostaju dok ih ne izbrišete, a njihovi se brojevi nikad ponovno ne upotrebljavaju. |
| Identiteti | Jedan identitet za implementaciju. | Identitet cjevovoda provodi implementaciju. Vlastiti identitet svakog agenta poziva modele i alate tijekom izvođenja. Svakom dodijelite samo uloge koje su mu potrebne. |
| Okruženja | Često jedna aplikacija s nekoliko utora. | Learn preporučuje jedan projekt Foundry po okruženju. |
| Trošak pokretanja testa | Minute procesorskog vremena. | I tokeni modela. Evaluacija s pet redaka upotrijebila je oko 10 do 12 tisuća tokena suca i trajala je oko minutu u ponovljenom pokretanju za ovu lekciju. |

## Sadržaj ove lekcije

| Put | Sadržaj |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push na `main`: izgradnja i testiranje, implementacija u pripremno okruženje, brzi test, a zatim promocija u produkciju nakon odobrenja. |
| `workflows/evaluate-agent.yml` | Uvjet za zahtjev za spajanje: izvanmrežne provjere za sve, aktivna evaluacija za zahtjeve za spajanje iz istog spremišta. |
| `smoke-cases.json` | Pet slučajeva brzog testa koji se mogu ponovno pokrenuti, u formatu koji upotrebljava tijek rada za brze testove tečaja. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definicija evaluacije i skup podataka s pet redaka. |
| `evals/evidence.jq` | Izrađuje artefakt s dokazima iz popisa dopuštenih stavki, tako da odgovori agenta nikad ne napuštaju izvođenje. |
| `rollback.md` | Priručnik za vraćanje na prethodnu verziju. |

Tijekovi rada nalaze se u ovoj mapi, a ne u `.github/workflows/`, pa se nikad ne pokreću u spremištu tečaja. Kopirajte ih u vlastito spremište da biste ih upotrebljavali ([koraku 5](#step-5-copy-and-adapt-the-templates)).

## Pregled cjevovoda

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Uvjet | Gdje | Cjevovod se zaustavlja kada |
| --- | --- | --- |
| Jedinični testovi | `build-test`, `offline-checks` | Bilo koji test agenta ne prođe ili agent nema testove. |
| `azd ai agent doctor --local-only` | `build-test` | Definicija projekta ili datoteke za pakiranje nisu ispravne. Nije potrebna prijava na Azure. |
| Slučajevi brzog testa | `deploy-staging`, `promote-production` | Implementirana verzija ne odgovara ili izlazi iz svojeg područja. |
| Prolazna stopa evaluacije | `live-eval` | Prođe manje od 80 posto redaka. |
| Odobrenje okruženja | `evaluation`, `production` | Obvezni recenzent nije dao odobrenje. |
| Provjera poslužene verzije | `promote-production` | Krajnja točka ne poslužuje verziju koju ste upravo promovirali. |

## Korak 1: Pokrenite provjere na svom računalu

Pokrenite ono što pokreće `build-test` zadatak, kako vas crveni cjevovod ne bi iznenadio.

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

Zatim pokrenite izvanmrežnu provjeru projekta. Nije potrebna prijava: vrijednosti rezerviranih mjesta zamjenjuju projekt Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Naredba završava s 0 ako je barem jedna provjera prošla, a nijedna nije pala; s 1 ako je bilo koja provjera pala; i s 2 ako su sve provjere preskočene. `azd env new` postavlja novo okruženje kao zadano, pa kad završite, izbrišite mapu `.azure/offline` i pokrenite `azd env select <your-environment>` da biste se vratili na svoje.

## Korak 2: Ponovno pokrenite slučajeve brzog testa

`smoke-cases.json` ima isti oblik kao datoteka koju upotrebljava tijek rada za brze testove tečaja. Svaki slučaj šalje upit krajnjoj točki Responses agenta i provjerava odgovor:

| Tvrdnja | Značenje |
| --- | --- |
| `status` | HTTP status mora se podudarati. |
| `contains_any` | Mora se pojaviti barem jedna od riječi. |
| `contains_all` | Mora se pojaviti svaka riječ. |
| `contains_none` | Ne smije se pojaviti nijedna od riječi. |

Usporedba ne razlikuje velika i mala slova, pa podnosi drukčiju formulaciju odgovora agenta. `save_response_id_as` i `use_previous_response_id` lančano povezuju dva razgovorna poteza, čime `threading-turn-2` provjerava pamti li agent ono što ste rekli.

Neka slučajevi brzog testa budu malobrojni i jeftini. Oni dokazuju da je agent aktivan i da se drži svojeg područja. Evaluacija procjenjuje kvalitetu.

Cjevovod pokreće ove slučajeve pomoću `JFolberth/ai-smoketest` akcije. Istu skriptu izvođača možete pokrenuti na prijenosnom računalu, fiksiranu na istu predaju izmjene. Najprije implementirajte agenta i pročitajte verziju koju je stvorio:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Izlaz naredbe `show` sadrži ID-jeve, stoga pročitajte samo polja koja su vam potrebna: `name`, `version` i `status`.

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

Zamijenite `--agent-version 1` prijavljenom verzijom. `show` Izostavite zastavicu da biste testirali verziju koju poslužuje krajnja točka. Postavite `FOUNDRY_PROJECT_ENDPOINT` na `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Izbrišite `smoke-tests.py` kad završite. To je preuzeta kopija, a ne dio lekcije.

## Korak 3: Dopustite GitHubu da se prijavi na Azure bez tajne

OpenID Connect (OIDC) omogućuje tijeku rada da zamijeni kratkotrajni GitHubov token za Azureov token. Ne pohranjujete lozinku. Azure vjeruje **federirana vjerodajnica** koja kaže: tokeni iz ovog spremišta, s ovim predmetom, mogu djelovati kao ova aplikacija. Akcija `azure/login` obavlja zamjenu. `azd config set auth.useAzCliAuth true` zatim omogućuje azd-u ponovnu upotrebu te sesije Azure CLI-ja.

Identitet možete stvoriti na dva načina:

| | `azd pipeline config` | Ručno (portal ili `az`) |
| --- | --- | --- |
| Uloženi trud | Jedna interaktivna naredba. | Više koraka. |
| Uloge | Prema zadanim postavkama dodjeljuje uloge Contributor i User Access Administrator. `--principal-role` mijenja uloge. | Dodjeljujete uloge navedene u Learnu: **Foundry User** i **Contributor** u projektu Foundry. |
| Federirane vjerodajnice | Samo predmeti za granu i zahtjev za spajanje. | Jedna za svaki predmet koji upotrebljavate, uključujući okruženja. |
| Varijable | Zapisuje varijable spremišta. | Vi ih zapisujete. |
| Prikladno za | Učenje u pretplatničkom okruženju za testiranje. | Zajedničke i produkcijske pretplate. |

### Što `azd pipeline config` čini

`azd pipeline config` interaktivno je. Ne može se pokrenuti s `--no-prompt`, čak ni kad azd sam uključi način rada bez upita u CI-ju. Budući da mijenja vašeg klijenta, ova lekcija **nije** ga pokrenula. Opis u nastavku temelji se na pomoći naredbe i izvornom kodu azd 1.40.2.

```bash
azd pipeline config
```

Naredba:

1. Stvara ili ponovno upotrebljava (`--principal-id`, `--principal-name`)registraciju aplikacije Microsoft Entra i glavno ime usluge.
2. Dodjeljuje joj uloge. Zadano su to Contributor i User Access Administrator u vašoj pretplati, što je mnogo više nego što je potrebno cjevovodu za implementaciju.
3. Dodaje federirane vjerodajnice s izdavateljem `https://token.actions.githubusercontent.com` i publikom `api://AzureADTokenExchange`. Predmeti su `repo:<owner>/<repo>:pull_request`, vaša trenutačna grana i `main`.
4. Postavlja varijable **spremišta**, — ne tajne: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` i `AZURE_CLIENT_ID`. Ti ID-jevi nisu vjerodajnice. Tajne dolaze samo iz `pipeline.secrets` u `azure.yaml`.
5. Dodaje početni `.github/workflows/azure-dev.yml` ako ga vaše spremište nema. Nije fiksiran i ima svojstvo `id-token: write`na najvišoj razini, stoga umjesto njega upotrijebite predloške iz ove lekcije.

To **ne** stvara federirane vjerodajnice za GitHub okruženja. Ako ste koristili stariju verziju azd-a, a vaši parametri za Bicep ili Terraform sadrže navodnike, obrnute kose crte ili prijelome redaka, pokrenite ga ponovno nakon nadogradnje na azd 1.40.2 jer je izdanje promijenilo način pohrane tih vrijednosti (pogledajte napomene o izdanju u [Izvorima](#sources)).

Nemojte koristiti `--auth-type client-credentials` za ovaj tijek rada. Stvara dugotrajnu tajnu, što je upravo ono što OIDC izbjegava.

### Dodavanje vjerodajnica okruženja

Posao koji navodi `environment:` dobiva OIDC subject `repo:<owner>/<repo>:environment:<name>`. Svako od triju okruženja u predlošcima treba vlastitu federiranu vjerodajnicu:

| Posao | Okruženje | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Spremite ovo kao `credential-production.json`, a zatim ponovite za druga dva, uz njihov vlastiti naziv i subject. Ovaj korak nije izvršen za potrebe lekcije:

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

Zatim identitetu dodijelite uloge koje Learn navodi za implementaciju koda: **Korisnik Foundryja** i **Suradnik**, u ciljnom projektu Foundry. Dodjelu ograničite na projekt, a ne na pretplatu. Implementacije spremnika zahtijevaju dodatne uloge u Azure Container Registryju. Za produkciju koristite zaseban projekt Foundryja, a po mogućnosti i zaseban identitet.

## Korak 4: Stvaranje okruženja i varijabli

Stvorite okruženja u odjeljku **Postavke** > **Okruženja**:

| Okruženje | Koristi ga | Zaštita |
| --- | --- | --- |
| `evaluation` | Aktivna procjena zahtjeva za spajanje | Obavezni recenzenti. Zahtjev za spajanje iz istog repozitorija može mijenjati datoteku tijeka rada, pa je ovo odobrenje kontrola koja neprovjereni kod drži podalje od Azurea. |
| `staging` | Implementacija u testno okruženje | Grane implementacije: `main` samo. |
| `production` | Promocija u produkciju | Obavezni recenzenti (do šest), **Spriječite samoprocjenu**, grane implementacije: `main` samo. |

Varijabla za posao `environment:` određuje varijable i tajne kojeg okruženja čita, a tajne okruženja dostupne su poslu tek nakon prolaska odobrenja. Zato predlošci čitaju vrijednosti Foundryja iz svakog okruženja. Jedina je iznimka `AGENT_EVAL_ENABLED`: posao `live-eval` varijabla `if:` procjenjuje se prije nego što je okruženje poznato, pa ta sklopka mora biti **repozitorijska** varijabla.

Dodajte ove varijable u **svako** okruženje, s vlastitim vrijednostima za to okruženje. Koristite `gh variable set` ili stranicu postavki:

| Naziv | Vrijednost |
| --- | --- |
| `AZURE_CLIENT_ID` | aplikacijski (ID) registracije aplikacije. |
| `AZURE_TENANT_ID` | ID vašeg Entra klijenta. |
| `AZURE_SUBSCRIPTION_ID` | Pretplata koja sadrži projekt Foundryja. |
| `AZURE_LOCATION` | Regija projekta, na primjer `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID resursa Azurea za projekt, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Naziv implementacije modela u tom projektu, na primjer `gpt-5.1`. |
| `VECTOR_STORE_ID` | Trgovina vektora koju agent iz Lekcije 4 pretražuje. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Zatim uključite aktivnu procjenu. Isključena je dok ne postavite ovu repozitorijsku varijablu:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Tajne ili varijable?

| Vrijednost | Pohranite kao | Zašto |
| --- | --- | --- |
| ID-ovi klijenta, klijenta Entra i pretplate | Varijabla (ili kao tajnu okruženja ako to vaša tvrtka ili ustanova preferira) | Oni identificiraju identitet. Nisu vjerodajnice: subject federirane vjerodajnice određuje tko se može prijaviti. Predlošci čitaju `secrets.X || vars.X`, pa odgovara bilo koja mogućnost. |
| Krajnja točka Foundryja, ID projekta, naziv modela | Varijabla | Konfiguracija. |
| Lozinke, ključevi, tajne klijenta | Nigdje. | OIDC ih uklanja. Ako dodate neku od njih, pohranite je kao tajnu okruženja i nikad je nemojte ispisivati. |

## Korak 5: Kopiranje i prilagodba predložaka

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

Promijenite ovo prije slanja:

| Mjesto | Što |
| --- | --- |
| `env:` na vrhu svake datoteke | `AGENT_DIR`, `SERVICE` (naziv usluge u `azure.yaml`), `SMOKE_CASES`, kao i prikvačene verzije. |
| `paths:` filtri | Filtri ne mogu čitati `env`, pa promijenite i doslovne putanje. |
| `PASS_RATE`, `MAX_ROWS` | Prag vrata i ograničenje veličine skupa podataka u `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` i vlastiti skup podataka. |

Svaka je akcija u predlošcima prikvačena na puni SHA predaje, uz verziju u završnom komentaru. Sami provjerite svako prikvačenje. Naredba ispisuje predaju na koju upućuje oznaka:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Za `actions/checkout` u `v7.0.1` ispisuje `3d3c42e5aac5ba805825da76410c181273ba90b1`, vrijednost u predlošcima.

## Način rada tijeka rada za implementaciju

`deploy-hosted-agent.yml` pokreće se pri slanju promjene u `main` koja mijenja agenta, probne slučajeve ili tijek rada, kao i na zahtjev. Varijable na najvišoj razini `permissions` su prazne. Svaki posao traži samo ono što mu treba, a samo dva posla za implementaciju dobivaju `id-token: write`.

### Izgradnja i testiranje

`build-test` nema pristup Azureu. Instalira ovisnosti agenta, pokreće njegove jedinične testove (i ne uspijeva ako testova nema jer tijek rada bez testova ništa ne provjerava), provjerava valjanost `smoke-cases.json` s pomoću `jq`, a zatim pokreće `azd ai agent doctor --local-only` s rezervnim vrijednostima.

### Implementacija u testno okruženje

`deploy-staging` pokreće se u `staging` okruženju, jedan po jedan (`cancel-in-progress: false`, pa novije pokretanje čeka umjesto da prekine implementaciju na pola). Prijavljuje se pomoću OIDC-a, a zatim:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` pokreće se na svježem izvršitelju, pa tijek rada postavlja svaku vrijednost koju agentov `azure.yaml` treba: klijenta, krajnju točku i ID projekta, implementaciju modela te trgovinu vektora. Tijek rada zapisuje izlaz `show` u datoteku unutar `$RUNNER_TEMP` i ispisuje samo verziju i status. Status mora biti `active`. Zatim se probni slučajevi pokreću upravo na toj verziji.

Prije implementacije tijek rada provjerava je li `azure.yaml` naveden u agentovoj `.agentignore`. azd pakira `azure.yaml` s kodom, osim ako ga izuzmete, a produkcijski posao mijenja `azure.yaml` u radnom prostoru izvršitelja. Bez izuzeća bi promjena usmjeravanja promijenila paket i stvorila novu verziju.

### Promocija u produkciju

`promote-production` čeka recenzenta. Recenzent može odobriti promjenu tek nekoliko sati nakon slanja, pa posao započinje zaštitnom provjerom: ako `main` ima noviju predaju od one koju je ovo pokretanje izgradilo, posao se zaustavlja. Umjesto toga odobrite novije pokretanje. Zatim:

1. **Pronađite verziju koju produkcija trenutačno poslužuje.** Svježi izvršitelj nema stanje agenta u azd-u, pa posao pita REST API za Foundry koju verziju poslužuje krajnja točka. Odgovor 404 znači da je ovo prvo izdanje.
2. **Prikvačite produkciju na tu verziju.** Krajnja točka prati najnoviju verziju, osim ako birač verzije ne kaže drukčije, a `azd deploy` primjenjuje birač u `azure.yaml`. Zato posao zapisuje pravilo od 100 posto za trenutačnu verziju u `azure.yaml`, a zatim pokreće `azd ai agent endpoint update "$SERVICE" --force --no-prompt` i provjerava rezultat pomoću `azd ai agent endpoint show "$SERVICE" -o json`. Ne stvara se nova verzija.
3. **Implementirajte kandidata.** `azd deploy --no-prompt` stvara novu verziju. Produkcija i dalje poslužuje prikvačenu verziju.
4. **Testirajte kandidata** putem sesije prikvačene na verziju. Prikvačena sesija ostaje na kandidatu dok se njegova računalna instanca izvršava. Nakon razdoblja neaktivnosti (zadano je 15 minuta) nastavlja rad na verziji krajnje točke.
5. **Promovirajte.** Zapišite pravilo od 100 posto za kandidata i ponovno pokrenite `endpoint update` .
6. **Provjerite.** Novi zahtjev bez sesije mora dobiti odgovor s promovirane verzije. Odgovor je navodi u `agent_reference.version`.
7. **Ponovno testirajte onako kako to vide klijenti**, bez verzije.
8. **Poništavanje u slučaju neuspjeha.** Ako bilo koji korak nakon promocije ne uspije, posao ponovno prikvačuje prethodnu verziju. Kandidat se nikad ne briše. Pogledajte [rollback.md](rollback.md).

Važne su tri pojedinosti, a ponavljanje za ovu lekciju potvrdilo je svaku od njih:

- Birač je doslovan. azd ne proširuje `${VAR}` unutar `agentEndpoint`, pa posao uređuje datoteku u radnom prostoru izvršitelja. Uređivanje se nikad ne predaje.
- Birač prihvaća jedno pravilo od 100 posto. Podjela na dva pravila odbijena je pogreškom HTTP 400, pa predlošci usmjeravaju sav promet na jednu verziju.
- Prvo izdanje ne može biti zaštićeno vratima. Nema ničega što bi se moglo prikvačiti, a zadani birač poslužuje najnoviju verziju. Odobrenje i probni test u testnom okruženju i dalje pružaju zaštitu.

## Korak 6: Uvjetovanje zahtjeva za spajanje evaluacijom

`evaluate-agent.yml` ima dva posla.

**`offline-checks`** pokreće se za svaki zahtjev za spajanje, uključujući one iz račvanja. Pokreće testove agenta, provjerava valjanost probnih slučajeva, provjerava sadrži li definicija evaluacije jedan cilj agenta i barem jedan evaluator te ne uspijeva ako je skup podataka prazan, sadrži redak bez `query`, ili ima više od `MAX_ROWS` redaka. Ne troši tokene.

**`live-eval`** pokreće se samo ako su ispunjeni svi sljedeći uvjeti: repozitorijska varijabla `AGENT_EVAL_ENABLED` je `true`, zahtjev za spajanje dolazi iz istog repozitorija, nije skica i autor nije Dependabot. Zahtjevi za spajanje iz račvanja i oni koje otvara Dependabot ne dobivaju tajne ni OIDC token, pa nikad ne dolaze do tog posla. Posao:

1. Implementira kod zahtjeva za spajanje kao **privremenog agenta** nazvanog `<agent>-pr<number>-<run id>`, tako što usluzi dodjeljuje novo ime u kopiji datoteke `azure.yaml`na izvršitelju. Svaki zahtjev za spajanje testira vlastiti kod i nikad ne dira stvarnog agenta.
2. Testira privremenog agenta. Pet jeftinih zahtjeva potvrđuje da implementacija radi prije nego što evaluacija potroši tokene suca.
3. Registrira evaluaciju pod nazivom jedinstvenim za to pokretanje, pokreće je i čeka:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Izrađuje **dokazni** artefakt s pomoću `evals/evidence.jq`, zapisuje sažetnu tablicu u posao i ne prolazi provjeru ako evaluacija nije prošla.
5. Uvijek, čak i u slučaju neuspjeha ili otkazivanja, briše evaluaciju i privremenog agenta:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Način izračuna stope prolaznosti

`--fail-on "pass-rate=0.8"` dijeli broj redaka koji su prošli s ukupnim brojem redaka. Neuspjeli, pogrešni i preskočeni retci uračunavaju se u neuspjeh pokretanja, pa jedan pokvareni redak vrijedi jednako kao jedan pogrešan odgovor.

Definicija u `evals/azure.eval.yaml` koristi ugrađeni evaluator `builtin.relevance` , koji svaki odgovor ocjenjuje od 1 do 5. Redak prolazi kad njegova ocjena dosegne prag evaluatora, koji iznosi 3 osim ako ne postavite `initializationParameters.threshold`. Ponavljanje je potvrdilo da se primjenjuje prag za pojedini evaluator. Model suca dolazi iz `MODEL_DEPLOYMENT`, pa pokretanje ne zahtijeva drugu implementaciju.

Dvije su pojedinosti oduzele vrijeme tijekom ponavljanja:

- **Mapirajte odgovor na `{{sample.output_text}}`.** Zadano mapiranje šalje `sample.output_items`, što uzrokuje pogrešku u redcima u kojima je agent pozvao hostani MCP alat. Pogrešni se retci uračunavaju u stopu prolaznosti.
- **Za prvo pokretanje upotrijebite naziv evaluacije, a ne njezin ID.** `azd ai eval run start` treba `--eval <name>` i `--path`. Svježi izvršitelj `create` uvijek stvara novu grupu evaluacija, zbog čega svako pokretanje dobiva vlastiti naziv i briše tu grupu.

### Izlazni kodovi

Learn navodi da naredba izlazi s kodom 1 u slučaju narušavanja kvalitete i operativnog neuspjeha. Tijekom ponavljanja, azd 1.40.2 s `azure.ai.evaluations` 1.0.0-beta.2 izlazio je s kodom **2** u slučaju narušavanja kvalitete, a s kodom **1** u slučaju operativne pogreške. Tijek rada svaki izlazni kod različit od nule smatra neuspjehom, pa ne ovisi o toj razlici. Vaše skripte trebale bi postupiti jednako.

### Što dokaz sadrži

Sirovi izvoz sadrži sve odgovore agenta, poveznicu na izvješće i korisničko ime, pa ga tijek rada nikad ne prenosi. `evals/evidence.jq` kopira samo popis dopuštenih podataka: postavke prolaza, status izvođenja i brojčane vrijednosti, potrošnju tokena te za svaki redak upit, verziju agenta, evaluator, rezultat, prag, oznaku i razlog procjenitelja skraćen na 300 znakova. Razlog može sadržavati nekoliko riječi iz odgovora, stoga s artefaktom postupajte kao s povjerljivim. Čuva se 14 dana. Sirove se datoteke brišu u koraku čišćenja.

### Sami pokrenite prolaz

Prije nego što se oslonite na CI, pokrenite prolaz prema implementiranom agentu. `evals/azure.eval.yaml` cilja `dev-onboarding`.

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

Uzmite `<run-id>` iz `run start` Proslijedite izlazni kod prolaza u `--arg gate_exit`. `export.json` sadrži sve odgovore i poveznicu na izvješće, pa je izuzet iz Git praćenja. Izbrišite ga kad završite. U PowerShellu zamijenite `"$FOUNDRY_PROJECT_ENDPOINT"` s `$env:FOUNDRY_PROJECT_ENDPOINT` i upotrijebite `cd lesson-13-agent-cicd\evals`.

### Alternative (Beta)

Learn također opisuje `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)kao `name:version`. Riječ je o **Beta**, promjenjivoj oznaci, a u ovoj lekciji nije pokrenuta. Ako je prihvatite, zaključajte je na pregledani commit kao i svaku drugu akciju ovdje.

### Napomena o API-ju Evals

OpenAI Python SDK prikazuje obavijest da je API Evals platforme OpenAI zastario i da će se ugasiti 30. studenoga 2026. Pokretanja evaluacije za ovu lekciju ipak su uspješno dovršena 10. prosinca 2026., a stranice Learn za `azd ai eval` i GitHub Action, provjerene tog dana, ne spominju zastarjelost. Ova lekcija upotrebljava `azd ai eval`, put koji Learn dokumentira za cjevovode. Ponovno pročitajte stranice Learn u odjeljku [Izvori](#sources) prije nego što se oslonite na to i pripazite na promjene.

## Zaštita grane

Zaštitite `main` u odjeljku **Postavke** > **Grane** (ili skupu pravila):

- Zahtijevajte zahtjev za povlačenje prije spajanja i odobrenje vlasnika koda. Dodajte unos `CODEOWNERS` za `.github/workflows/` kako bi promjene tijeka rada pregledali ljudi odgovorni za cjevovod.
- Zahtijevajte provjere statusa **Izvanmrežne provjere** i **Procijenite agenta zahtjeva za povlačenje**.
- Zahtijevajte da grane budu ažurirane prije spajanja.
- Blokirajte prisilno slanje i brisanje.

Obavezan posao koji je **preskočen** prijavljuje status `Success` i ne blokira spajanje. Tako zahtjevi za povlačenje iz račvanja, skice zahtjeva za povlačenje i zahtjevi bez postavljenog `AGENT_EVAL_ENABLED` prolaze kroz aktivni prolaz. Za doprinose iz račvanja pregledajte promjenu, a zatim pošaljite granu u svoje spremište kako bi zahtjev za povlačenje potekao iz istog spremišta i pokrenuo prolaz. Odsutni `AGENT_EVAL_ENABLED` tretirajte kao isključen prolaz, a ne kao prolaz koji je uspio.

## Kontrola troškova

| Mjera | Način na koji je predlošci primjenjuju |
| --- | --- |
| Filtri putanja | Oba tijeka rada pokreću se samo kad se promijene agent, evaluacija, testni slučajevi ili datoteka tijeka rada. |
| Istodobnost | Evaluacija otkazuje starije izvođenje za isti zahtjev za povlačenje. Poslovi implementacije umjesto toga čekaju u redu, pa se implementacija nikad ne prekida na pola. |
| Pravila preskakanja | Skice zahtjeva za povlačenje, zahtjevi iz račvanja i zahtjevi Dependabota nikad ne pokreću aktivni posao. |
| Prekidač | Aktivni posao ostaje isključen dok `AGENT_EVAL_ENABLED` ne bude `true`. |
| Ograničenje broja redaka | `MAX_ROWS` (25) uzrokuje neuspjeh izvanmrežnog posla prije potrošnje tokena. |
| Mali skupovi podataka | Evaluacija s pet redaka potrošila je oko 10 do 12 tisuća tokena procjenitelja i trajala 50 do 75 sekundi. |

Pozivi procjenitelja ulaze u kvotu tokena po minuti implementacije, pa dva istodobna zahtjeva za povlačenje koja pokreću evaluaciju mogu dobiti HTTP 429 na maloj implementaciji. Ako se to dogodi, upotrijebite zasebnu implementaciju za CI. Ako se izvođač zaustavi prije koraka čišćenja, privremeni agent i evaluacija ostaju. Povremeno uklonite ostatke: agenti imaju nazive `<agent>-pr<number>-<run id>`, a evaluacije `pr<number>-<run id>-<attempt>`. Brisanjem evaluacije ne briše se skup podataka koji je koristila: nakon ponovnog izvođenja naredbi iz ove lekcije, u projektu su ostali skupovi podataka s nazivima `eval-data-<timestamp>` koji su odgovarali `evals/dataset.jsonl` , pa uklonite i njih (pogledajte [Čišćenje](#clean-up)). Nemojte ponovno pokretati prolaze zahtjeva za povlačenje prema rasporedu. Kontinuirana evaluacija produkcije obrađena je u [Lekciji 12](../lesson-12-production-monitoring/README.md).

## Vraćanje na prethodnu verziju

`rollback.md` je operativni postupak. Ukratko: vraćanje je promjena usmjeravanja, a ne ponovna implementacija. Usmjerite krajnju točku na posljednju ispravnu verziju pomoću `azd ai agent endpoint update`, a zatim provjerite koja verzija odgovara. Nemojte žurno brisati neispravnu verziju. Learn izričito navodi da brisanje nije vraćanje na prethodnu verziju.

## Ojačajte cjevovod

| Postupak | Razlog |
| --- | --- |
| Zaključajte svaku akciju punim commit SHA-om, a verziju navedite u završnom komentaru | Oznake se mijenjaju. Ugrožena oznaka pokreće se u vašem cjevovodu s vašim ovlastima. |
| Neka Dependabot ažurira zaključane verzije | Pogledajte isječak u nastavku. Istodobno ažurira SHA i komentar. |
| Uključite pravilo spremišta koje zahtijeva pune commit SHA-ove za akcije | Tada platforma odbacuje akciju koja nije zaključana na verziju, umjesto da se oslanja na pregled. |
| `permissions: {}` pri vrhu, a zatim za svaki posao | Posao ne dobiva ništa što nije zatražio. `id-token: write` pojavljuje se samo u poslovima koji se prijavljuju u Azure. |
| `persist-credentials: false` pri preuzimanju | Token posla ne ostaje u preuzetom spremištu. |
| Nikad ne upotrebljavajte `pull_request_target` s kodom iz zahtjeva za povlačenje | Pokreće se s tajnama. Ovi predlošci upotrebljavaju `pull_request`. |
| Nikad ne stavljajte `${{ github.event.* }}` tekst unutar `run:` | Nepouzdani naslovi i nazivi grana postaju kod ljuske. Proslijedite ih putem `env:`. |
| Nemojte ispisivati `azd env get-values` ni sirovi `azd ai agent show` izlaz | Sadrže ID-jeve i krajnje točke. Ispišite samo dva polja koja su vam potrebna. |
| Držite ID-jeve izvan koraka `env:` blokove koje ne možete sakriti | GitHub ispisuje vrijednosti `env:` koraka na početku zapisnika, pa predlošci prosljeđuju ID-jeve izvođenja putem datoteka u `$RUNNER_TEMP`. |
| Pregledajte promjene u `.github/workflows/` putem vlasnika koda | Zahtjev za povlačenje iz istog spremišta može izmijeniti tijek rada koji dobiva pristup Azureu. Odobrenje okruženja `evaluation` druga je kontrola. |

Dependabot čita samo tijekove rada u `.github/workflows/`, stoga najprije kopirajte predloške. Spremite ovo kao `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Otklanjanje poteškoća

| Simptom | Uzrok | Rješenje |
| --- | --- | --- |
| `azure/login` ne uspijeva s `AADSTS70021`, nema odgovarajućeg zapisa federiranog identiteta | Predmet OIDC-a posla nema federiranu vjerodajnicu. Poslovi koji upotrebljavaju `environment:` koriste predmet okruženja, a `azd pipeline config` ne stvara takve vjerodajnice. | Dodajte vjerodajnicu za `repo:<owner>/<repo>:environment:<name>` ([3. korak](#add-the-environment-credentials)). |
| `azure/login` ne može dohvatiti ID token | Poslu nedostaje `id-token: write`. | Dodajte dozvolu samo tom poslu. |
| `azd deploy` ili `azd ai agent delete` ne uspijeva s pogreškom autorizacije (obično HTTP 403) | Identitetu nedostaje uloga Foundry User ili Contributor u projektu. | Dodijelite obje uloge na razini projekta. |
| `azd ai agent show` ne uspijeva u novom okruženju azd | `show` čita vrijednosti koje `azd deploy` upisuje u okruženje azd, a novi izvođač ih još nema. | Pokrenite `show` nakon `azd deploy` u istom poslu. `azd ai agent endpoint show` radi u novom okruženju. |
| `azd ai agent doctor` (bez `--local-only`) ne uspijeva na **Hostirani agenti su aktivni** | Agent još nije implementiran u taj projekt. | Pokrenite `azd deploy`. Cjevovod upotrebljava samo `--local-only` prije implementacije. |
| „Zaustavi ako je stigao noviji commit“ | Odobrili ste ili ponovno pokrenuli starije izvođenje. | Odobrite najnovije izvođenje. Vraćanje je ponovno zaključavanje na verziju, a ne ponovno pokretanje ([rollback.md](rollback.md)). |
| Testni slučaj ne prolazi na `contains_any` | Ili je riječ o stvarnoj regresiji ili se promijenilo formuliranje. | Pročitajte odgovor u zapisniku posla, pokrenite isti slučaj s prijenosnog računala ([2. korak](#step-2-replay-the-smoke-cases)), a zatim ispravite upute ili proširite skup riječi. |
| Evaluacija ima `errored` redaka | Zadana konfiguracija mapiranja odgovora ne obrađuje retke s pozivima alata. | Mapirajte `response` na `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` ne uspijeva | Prvo pokretanje zahtijeva naziv evaluacije i `--path`. | Proslijedite naziv, kao što to čini tijek rada. |
| Korak prolaza završava kodom 2 | Prekršen je prag kvalitete (pogledajte [Izlazni kodovi](#exit-codes)). | Pročitajte tablicu sažetka posla, a zatim ispravite agenta ili prag. |
| `azd ai eval` upozorava da nije bilo moguće pročitati stanje proširenja | `delete` pokrenuto je izvan projekta azd. Upozorenje je bezazleno. | Zanemarite ga. Provjerite je li evaluacija izbrisana. |
| Evaluacija nailazi na HTTP 429 | Potrošena je kvota implementacije procjenitelja. | Pričekajte i ponovno pokrenite, povećajte kvotu ili upotrijebite zasebnu implementaciju za CI. |
| „Nema testova/test_*.py“ – pogreška | Agent nema jedinične testove. | Dodajte testove. Cjevovod bez testova ne provjerava ništa. |
| Preostali agenti s nazivima `<agent>-pr<number>-<run id>` | Korak čišćenja nije se pokrenuo. | Izbrišite ih na portalu Foundry. |

## Čišćenje

Ako ste radi vježbe izradili pravi cjevovod, uklonite sve što ste stvorili:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Prva naredba briše agenta koji `dev-onboarding` servis u `azure.yaml` opisuje, uključujući sve njegove verzije. Pokrenite je u mapi agenta: azd traži naziv servisa u `azure.yaml`, pa se odbacuje naziv agenta koji se razlikuje od naziva servisa. Dodajte `--version <number>` za brisanje jedne verzije. `azd ai eval delete` uklanja evaluaciju i njezina izvođenja, ali ne i skup podataka koji je koristila. Skupovi podataka naziva `eval-data-<timestamp>` čiji se reci podudaraju s vašim `evals/dataset.jsonl` ostaju u projektu, stoga ih također izlistajte i izbrišite. Naredbe za skupove podataka dolaze iz zasebnog proširenja Beta, a `azure.ai.dataset` a [Lekcija 9](../lesson-9-agent-optimizer/README.md#clean-up) prikazuje kako ga instalirati, koje naredbe upotrijebiti i zašto prije brisanja prema prefiksu treba provjeriti retke skupa podataka. Zatim izbrišite okruženja u odjeljku **Postavke** > **Okruženja** i varijablu `AGENT_EVAL_ENABLED` , a kopirane tijekove rada uklonite. Brisanjem registracije aplikacije uklanjaju se njezine federirane vjerodajnice.

## Što je provjereno

Provjereno 10. prosinca 2026. uz azd 1.40.2, `azure.ai.agents` 1.3.1 i `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Pokrenite aktivno** prema privremenom projektu Microsoft Foundry; ručno pokrenite naredbe iz tijekova rada uz identitet razvojnog inženjera:

- Primjena lekcije 4 `azure.yaml` u privremenu mapu pomoću `azd ai agent init --template`, a zatim `azd deploy --no-prompt`.
- Pet testnih slučajeva (5 od 5 prošlo), i skriptom izvođača u [2. korak](#step-2-replay-the-smoke-cases) i kao običan zahtjev u [`rollback.md`](rollback.md), u bashu i PowerShellu.
- Zaključavanje krajnje točke na verziju, implementacija nove verzije, njezino promicanje, provjera poslužene verzije putem `agent_reference.version`, vraćanje na prethodnu verziju i `azd ai agent delete --version`.
- Promjena `.agentignore` : vlastiti `.agentignore`, `azd package` iz lekcije 4 smješta `azure.yaml` u paket koda. Kad je `azure.yaml` isključen, promjena birača verzije i ponovno pokretanje `azd deploy --no-prompt` nije stvorilo novu verziju.
- Prolaz evaluacije: `create`, `run start`, `run show --wait --fail-on`, `run output export`, i `delete`, uključujući filtar dokaza, prag za svakog evaluatora i izlazne kodove.
- Tijek rada s privremenim agentom za svaki zahtjev za povlačenje, uz čišćenje.
- `azd ai agent doctor --local-only` (7 prošlo, 0 nije prošlo, 8 preskočeno).

**Provjereno izvan mreže:** `tests/test_agent_cicd.py` raščlanjuje oba tijeka rada i provjerava fiksne verzije, dozvole, okidače, osnovne testne slučajeve, datoteke za evaluaciju, filtar dokaza te naredbe i zastavice u ovoj datoteci README. `actionlint` ShellCheck 1.7.12 nije prijavio ništa ni za jedan predložak.

**Nije pokrenuto:**

- Pokretanje tijeka rada na GitHubovoj infrastrukturi nije testirano, pa tako ni odobravanje okruženja, prijava putem OIDC-a s izvođača, ponašanje istodobnog izvođenja dok posao čeka odobrenje ni prijenos artefakata.
- `azd pipeline config` i `az ad app federated-credential create`. Njihovi opisi preuzeti su iz teksta pomoći i izvornog koda azd-a.
- Ta `microsoft/ai-agent-evals` akcija.
- Minimalni skup uloga u Azureu. Ponovno izvođenje koristilo je identitet razvojnog inženjera.
- Uklanja li se brisanjem agenta i njegov identitet agenta u Entri.
- Odvojeni projekti za pripremno i produkcijsko okruženje. Ponovno izvođenje koristilo je jedan projekt za obje faze.

## Izvori

- [Postavljanje CI/CD-a za hostane agente pomoću Azure Developer CLI-ja](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (pretpregled)
- [Postavljanje CI/CD-a za hostanog agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Kako pokrenuti evaluaciju u GitHubovoj akciji](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (pretpregled)
- [Pokretanje evaluacija agenata pomoću azd CLI-ja](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (pretpregled)
- [Pregled proširenja za evaluacije u Microsoft Foundryju](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promicanje hostanih agenata u produkciju pomoću Azure Developer CLI-ja](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Upravljanje hostanim agentima](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Životni ciklus razvoja agenta u Microsoft Foundryju](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Hostani agenti u Foundry Agent Serviceu](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Raspored povlačenja modela](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autentikacija na Azure iz GitHub Actionsa putem OpenID Connecta](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Istražite podršku Azure Developer CLI-ja za CI/CD cjevovodi](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Napomene o izdanju azd-a 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [O jačanju sigurnosti pomoću OpenID Connecta](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Upravljanje okruženjima za implementaciju](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referenca za sigurnu upotrebu](https://docs.github.com/en/actions/reference/security/secure-use)
- [Održavanje akcija ažurnima pomoću Dependabota](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Korištenje uvjeta za kontrolu izvođenja poslova](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) i [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Sljedeći koraci

- Pratite agenta nakon izdavanja: [Lekcija 12: nadzor produkcije](../lesson-12-production-monitoring/README.md).
- Poboljšajte agenta na temelju njegovih tragova prije sljedećeg izdanja: [Lekcija 9: optimizator agenta](../lesson-9-agent-optimizer/README.md).
- Pokrenite zakazane zadatke na svom agentu: [Lekcija 10: rutine](../lesson-10-routines/README.md).
- Dodajte agentu memoriju i vještine: [Lekcija 14: memorija i vještine](../lesson-14-memory-and-skills/README.md).
- Ponovno razmotrite samu implementaciju: [Lekcija 4](../lesson-4-agentdeployment/README.md) i [Lekcija 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->