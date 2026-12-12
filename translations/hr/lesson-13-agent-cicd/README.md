# Lekcija 13: Isporuka agenata uz CI/CD

U lekcijama 4 i 5 ručno ste implementirali agenta za uvođenje razvojnih inženjera pomoću `azd deploy`. To funkcionira za prvo izdanje. Ne funkcionira za deseto: nitko se ne sjeća koja je verzija aktivna, nitko ponovno ne pokreće provjere, a loša promjena upita dolazi do korisnika prije nego što je itko pročita.

U ovoj lekciji postavit ćete pipeline oko istog agenta. Svaki zahtjev za povlačenje prolazi provjeru. Svako spajanje izrađuje se, testira, implementira u pripremno okruženje, provjerava smoke testom i pušta u produkciju tek nakon što ga osoba odobri. Dobit ćete dva GitHub Actions tijeka rada spremna za kopiranje, datoteku smoke testova koju možete ponovno pokrenuti na svom računalu, malu evaluaciju i priručnik za povratak na prethodnu verziju.

> **Status:** provjereno 10. prosinca 2026. Naredba `azd ai eval` naredba (proširenje `azure.ai.evaluations` 1.0.0-beta.2) a `microsoft/ai-agent-evals` GitHub Action je **beta**, a dijelovi smjernica Learn za CI/CD-a za hostane agente označeni su kao **(pretpregled)**. Naredbe i izlaz mogu se promijeniti. Stranice Learn navedene su u [Izvori](#sources).

> **Što je provjereno:** izvanmrežni testovi u `tests/test_agent_cicd.py` i `actionlint` provjeravaju oba predloška tijeka rada. Naredbe koje tijekovi rada izvršavaju ručno su ponovno pokrenute u privremenom projektu Microsoft Foundry uz azd 1.40.2 i `azure.ai.agents` 1.3.1. **Nije pokrenut nijedan tijek rada na GitHubu, a `azd pipeline config` nije pokrenuta.** Cijeli popis nalazi se u odjeljku [Što je provjereno](#what-is-validated).

## Ciljevi učenja

Nakon ove lekcije moći ćete:

- Objasniti po čemu se isporuka agenta razlikuje od isporuke obične aplikacije.
- Postaviti prijavu bez lozinke s GitHuba u Azure (OIDC), i točno znati što `azd pipeline config` stvara.
- Uvjetovati spajanje zahtjeva za povlačenje prolaznom stopom evaluacije pomoću `azd ai eval`.
- Implementirati u pripremno okruženje, provesti smoke test i pustiti u produkciju nakon odobrenja, a da se promet ne šalje na neprovjerenu verziju.
- Vratiti se na prethodnu verziju tako da krajnju točku usmjerite na poznatu dobru verziju.
- Održavati pipeline jeftinim, sigurnim za zahtjeve za povlačenje iz račvanja i zaštićenim od napada na lanac opskrbe.

## Preduvjeti

| Potrebno vam je | Zašto |
| --- | --- |
| Hostani agent iz Lekcije 4, implementiran barem jednom | Pipeline implementira `lesson-4-agentdeployment/hosted-agent`. |
| [Lekcija 3](../lesson-3-agent-evals/README.md) (evaluacije) | Kontrola ponovno koristi ideju evaluatora s ocjenama suca. |
| GitHubovo spremište kojim možete upravljati, s okruženjima | Okruženja sadrže odobrenja i varijable za svaku fazu. U sklopu GitHub Free plana okruženja su dostupna samo za javna spremišta. |
| Azure Developer CLI (`azd`) 1.40.2 ili noviji | Predlošci su fiksirani na verziju 1.40.2. |
| Proširenje `azure.ai.agents` proširenje (1.3.1) | Instalirajte ga pomoću `azd extension install azure.ai.agents --version 1.3.1`. |
| Proširenje `azure.ai.evaluations` proširenje (**beta**, 1.0.0-beta.2) | Instalirajte ga pomoću `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Paket proširenja `microsoft.foundry` ne uključuje ga, pa ga instalirajte zasebno. |
| Python 3.13 | Testovi agenta iz Lekcije 4 u CI-ju se izvode na verziji 3.13. |
| GitHub CLI (`gh`) | Postavlja varijable i provjerava fiksirane verzije akcija. |
| `jq` i `yq` (neobavezno) | Ponovno pokrenite korake tijeka rada na svom računalu. Predlošci koriste kopije koje su već dostupne na hostanim izvođačima GitHuba. |
| Dozvola za stvaranje registracije aplikacije Microsoft Entra i dodjelu uloga u projektu Foundry | Za OIDC je potreban identitet za pipeline. Obratite se administratoru ako ga ne možete stvoriti. |

Predlošci čitaju naziv implementacije modela iz varijable `MODEL_DEPLOYMENT` , a tečaj koristi `gpt-5.1` za razgovor i kao suca evaluacije. Modeli se povlače prema objavljenom rasporedu, stoga provjerite [raspored povlačenja modela](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) prije nego što odaberete implementaciju za pipeline koji će se izvršavati mjesecima.

## Po čemu se isporuka agenta razlikuje od isporuke aplikacije

Pipeline agenta ima iste faze kao i svaki drugi: izrada, testiranje, implementacija, izdanje. Razlikuje se ono što svaka faza može jamčiti.

| Razmatrani aspekt | Uobičajeni pipeline aplikacije | Pipeline agenta |
| --- | --- | --- |
| Što znači prolazak testa | Isti ulaz, isti izlaz. Provjeravate jednakost. | Isti upit svaki put dobiva drukčije formuliran odgovor. **Slučajevi smoke testova** provjeravaju labavim podudaranjem podnizova, neosjetljivim na velika i mala slova, kako bi potvrdili da je agent aktivan i da se drži svoje uloge. Evaluacija **evaluacija** ocjenjuje kvalitetu: model sudac ocjenjuje odgovore na skupu podataka, a kriterij prolaska je stopa prolaznosti, a ne „sve zeleno”. |
| Što se mijenja bez commita | Gotovo ništa: ovisnosti su zaključane. | Implementacija modela (verzije se povlače, kvote se mijenjaju), mijenjaju se krajnje točke alata i sadržaj vektorskog spremišta. Isti se commit može ponašati drukčije sljedeći tjedan, stoga provjere pokrećite i prema rasporedu ([Lekcija 12](../lesson-12-production-monitoring/README.md)). |
| Implementacija nasuprot izdanju | Implementacija je izdanje. | `azd deploy` stvara novu nepromjenjivu verziju agenta **verziju**. Krajnja točka agenta poslužuje najnoviju verziju, osim ako ne odredite neku drugu. Izdanje je promjena usmjeravanja, stoga najprije odredite verziju za produkciju. |
| Povratak na prethodnu verziju | Ponovno implementirajte staru izgradnju. | Usmjerite krajnju točku na stariju verziju. Verzije ostaju dostupne dok ih ne izbrišete, a brojevi verzija nikad se ne koriste ponovno. |
| Identiteti | Jedan identitet za implementaciju. | Identitet pipelinea provodi implementaciju. Vlastiti identitet svakog agenta poziva modele i alate tijekom izvođenja. Dodijelite svakom samo uloge koje su mu potrebne. |
| Okruženja | Često jedna aplikacija s nekoliko utora. | Learn preporučuje jedan projekt Foundry po okruženju. |
| Trošak izvođenja testa | Minute procesorskog vremena. | I tokeni modela. Evaluacija s pet redaka potrošila je oko 10 do 12 tisuća tokena suca, a ponovno pokretanje u ovoj lekciji trajalo je otprilike minutu. |

## Što se nalazi u ovoj lekciji

| Putanja | Što je to |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push to `main`: izgradnja i testiranje, implementacija u pripremno okruženje, smoke test, a zatim puštanje u produkciju nakon odobrenja. |
| `workflows/evaluate-agent.yml` | Kontrola zahtjeva za povlačenje: izvanmrežne provjere za sve, evaluacija uživo za zahtjeve za povlačenje iz istog spremišta. |
| `smoke-cases.json` | Pet smoke testova koje je moguće ponovno pokrenuti, u obliku koji koristi smoke tijek rada tečaja. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definicija evaluacije i njezin skup podataka s pet redaka. |
| `evals/evidence.jq` | Izrađuje artefakt s dokazima na temelju popisa dopuštenih datoteka, tako da odgovori agenta nikad ne napuste izvođenje. |
| `rollback.md` | Priručnik za povratak na prethodnu verziju. |

Tijekovi rada nalaze se u ovoj mapi, a ne u `.github/workflows/`, pa se nikad ne pokreću u spremištu tečaja. Kopirajte ih u vlastito spremište da biste ih koristili ([5. korak](#step-5-copy-and-adapt-the-templates)).

## Pregled pipelinea

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Provjera | Gdje | Zaustavlja pipeline kada |
| --- | --- | --- |
| Jedinični testovi | `build-test`, `offline-checks` | Bilo koji test agenta ne prođe ili agent nema testove. |
| `azd ai agent doctor --local-only` | `build-test` | Definicija projekta ili datoteke za pakiranje nisu ispravne. Nije potrebna prijava u Azure. |
| Smoke testovi | `deploy-staging`, `promote-production` | Implementirana verzija ne odgovara ili izlazi iz okvira svoje uloge. |
| Stopa prolaznosti evaluacije | `live-eval` | Prođe manje od 80 posto redaka. |
| Odobrenje okruženja | `evaluation`, `production` | Obvezni recenzent nije dao odobrenje. |
| Provjera poslužene verzije | `promote-production` | Krajnja točka ne poslužuje verziju koju ste upravo pustili. |

## Korak 1: Pokrenite provjere na svom računalu

Pokrenite ono što izvršava posao `build-test` , kako vas crveni pipeline ne bi iznenadio.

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

Zatim pokrenite izvanmrežnu provjeru projekta. Prijava nije potrebna: vrijednosti rezerviranih mjesta zamjenjuju projekt Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Naredba završava s 0 ako je barem jedna provjera prošla, a nijedna nije pala; s 1 ako je ijedna provjera pala; a s 2 ako su sve provjere preskočene. `azd env new` postavlja novo okruženje kao zadano, pa nakon što završite izbrišite mapu `.azure/offline` i pokrenite `azd env select <your-environment>` da biste se vratili na vlastito.

## Korak 2: Ponovno pokrenite smoke testove

`smoke-cases.json` ima isti oblik kao datoteka koju koristi smoke tijek rada tečaja. Svaki slučaj šalje upit agentovoj krajnjoj točki Responses i provjerava odgovor:

| Tvrdnja | Značenje |
| --- | --- |
| `status` | HTTP status mora se podudarati. |
| `contains_any` | Mora se pojaviti barem jedna od riječi. |
| `contains_all` | Moraju se pojaviti sve riječi. |
| `contains_none` | Ne smije se pojaviti nijedna od riječi. |

Pri podudaranju se zanemaruje razlika između velikih i malih slova, pa se tolerira drukčija formulacija odgovora agenta. `save_response_id_as` i `use_previous_response_id` povezuju dva poteza, čime se `threading-turn-2` provjerava pamti li agent što ste rekli.

Neka smoke testova bude malo i jeftino. Oni potvrđuju da je agent aktivan i da se drži svoje uloge. Evaluacija procjenjuje kvalitetu.

Pipeline pokreće te slučajeve pomoću `JFolberth/ai-smoketest` akcije. Istu skriptu za pokretanje možete pokrenuti na svom prijenosnom računalu, uz fiksiranje na isti commit. Najprije implementirajte agenta i očitajte verziju koju je izradio:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Izlaz `show` sadrži ID-jeve, stoga očitajte samo polja koja su vam potrebna: `name`, `version` i `status`.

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

Zamijenite `--agent-version 1` verzijom koju je prijavio `show` . Izostavite zastavicu da biste testirali verziju koju krajnja točka poslužuje. Postavite `FOUNDRY_PROJECT_ENDPOINT` na `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Izbrišite `smoke-tests.py` kad završite. To je preuzeta kopija, a ne dio lekcije.

## Korak 3: Neka se GitHub prijavi u Azure bez tajne

OpenID Connect (OIDC) omogućuje tijeku rada da zamijeni kratkotrajni GitHubov token za Azureov token. Ne pohranjujete lozinku. Azure vjeruje **federiranoj vjerodajnici** koja kaže da tokeni iz ovog spremišta, s ovim subjectom, mogu djelovati kao ova aplikacija. Akcija `azure/login` provodi tu zamjenu. `azd config set auth.useAzCliAuth true` zatim navodi azd da ponovno koristi tu sesiju Azure CLI-ja.

Identitet možete stvoriti na dva načina:

| | `azd pipeline config` | Ručno (portal ili `az`) |
| --- | --- | --- |
| Napor | Jedna interaktivna naredba. | Više koraka. |
| Uloge | Prema zadanim postavkama dodjeljuje uloge Contributor i User Access Administrator. `--principal-role` mijenja uloge. | Dodjeljujete ono što Learn navodi: **Foundry User** i **Contributor** u projektu Foundry. |
| Federirane vjerodajnice | Samo subjecti grane i zahtjeva za povlačenje. | Jedna za svaki subject koji koristite, uključujući okruženja. |
| Varijable | Zapisuje varijable spremišta. | Vi ih zapisujete. |
| Prikladno za | Učenje u pretplatničkom okruženju s izoliranim resursima. | Dijeljene i produkcijske pretplate. |

### Ono što `azd pipeline config` radi

`azd pipeline config` interaktivno je. Ne može se pokrenuti s `--no-prompt`nije **pokrenula** . Opis u nastavku temelji se na pomoći naredbe i izvornom kodu azd 1.40.2.

```bash
azd pipeline config
```

Naredba:

1. Stvara ili ponovno koristi (`--principal-id`, `--principal-name`)registraciju aplikacije Microsoft Entra i glavni servis.
2. Dodjeljuje joj uloge. Prema zadanim postavkama to su Contributor i User Access Administrator na vašoj pretplati, što je mnogo više nego što je potrebno pipelineu za implementaciju.
3. Dodaje federirane vjerodajnice s izdavateljem `https://token.actions.githubusercontent.com` i publikom `api://AzureADTokenExchange`. Subjecti su `repo:<owner>/<repo>:pull_request`, vaša trenutačna grana i `main`.
4. Postavlja varijable **spremišta**, , a ne tajne: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` i `AZURE_CLIENT_ID`. Ti ID-jevi nisu vjerodajnice. Tajne dolaze samo iz `pipeline.secrets` u `azure.yaml`.
5. Dodaje početni `.github/workflows/azure-dev.yml` ako vaše spremište nema nijedan. Nije fiksiran na određenu verziju i ima na najvišoj razini `id-token: write`, stoga umjesto njega koristite predloške iz ove lekcije.

To **ne** stvara federirane vjerodajnice za GitHubova okruženja. Ako ste upotrebljavali stariju verziju azd-a, a vaši parametri za Bicep ili Terraform sadrže navodnike, obrnute kose crte ili nove retke, pokrenite ga ponovno nakon nadogradnje na azd 1.40.2 jer je u tom izdanju promijenjen način pohrane tih vrijednosti (pogledajte napomene o izdanju u [Izvori](#sources)).

Nemojte upotrebljavati `--auth-type client-credentials` za ovaj cjevovod. Stvara dugotrajnu tajnu, upravo ono čemu OIDC služi da bi se izbjeglo.

### Dodajte vjerodajnice okruženja

Posao koji deklarira `environment:` dobiva OIDC subject `repo:<owner>/<repo>:environment:<name>`. Svako od triju okruženja u predlošcima treba vlastitu federiranu vjerodajnicu:

| Posao | Okruženje | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Spremite ovo kao `credential-production.json`, a zatim ponovite postupak za druga dva, uz njihov vlastiti naziv i subject. Ovaj korak nije izveden za lekciju:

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

Zatim dodijelite identitetu uloge koje Learn navodi za implementaciju koda, **Korisnik Foundryja** i **Suradnik**, u ciljnom projektu Foundry. Dodijelite ulogu na razini projekta, a ne pretplate. Za implementacije spremnika potrebne su dodatne uloge Azure Container Registryja. Za produkciju upotrijebite zaseban projekt Foundry i, po mogućnosti, zaseban identitet.

## Korak 4: Stvorite okruženja i varijable

Stvorite okruženja u odjeljku **Postavke** > **Okruženja**:

| Okruženje | Upotrebljava | Zaštita |
| --- | --- | --- |
| `evaluation` | Procjena uživo za zahtjev za povlačenje | Obavezni pregledavatelji. Zahtjev za povlačenje iz istog repozitorija može urediti datoteku tijeka rada, pa je ovo odobrenje zaštita koja sprječava pristup Azureu kodu koji nije pregledan. |
| `staging` | Implementacija u pripremno okruženje | Grane implementacije: `main` samo. |
| `production` | Promocija u produkciju | Obavezni pregledavatelji (do šest), **Spriječi samopregled**, grane implementacije: `main` samo. |

Vrijednost `environment:` posla određuje varijable i tajne iz kojeg okruženja čita, a tajne okruženja postaju dostupne poslu tek nakon uspješnog odobrenja. Zato predlošci čitaju vrijednosti Foundryja iz svakog okruženja. Jedina je iznimka `AGENT_EVAL_ENABLED`: `live-eval` vrijednost `if:` posla procjenjuje se prije nego što se odredi njegovo okruženje, pa ta postavka mora biti **varijabla** repozitorija.

Dodajte ove varijable u **svako** okruženje, s njegovim vlastitim vrijednostima. Upotrijebite `gh variable set` ili stranicu postavki:

| Naziv | Vrijednost |
| --- | --- |
| `AZURE_CLIENT_ID` | ID aplikacije (klijenta) registracije aplikacije. |
| `AZURE_TENANT_ID` | ID vašeg klijenta Entra. |
| `AZURE_SUBSCRIPTION_ID` | Pretplata koja sadrži projekt Foundry. |
| `AZURE_LOCATION` | Regija projekta, na primjer `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID resursa Azurea za projekt, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Naziv implementacije modela u tom projektu, na primjer `gpt-5.1`. |
| `VECTOR_STORE_ID` | Trgovina vektora koju pretražuje agent iz Lekcije 4. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Zatim uključite procjenu uživo. Isključena je dok ne postavite ovu varijablu repozitorija:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Tajne ili varijable?

| Vrijednost | Pohranite kao | Zašto |
| --- | --- | --- |
| ID-ovi klijenta, tenanta i pretplate | Varijabla (ili tajna okruženja ako vaša organizacija to preferira) | Oni identificiraju identitet. Nisu vjerodajnice: subject federirane vjerodajnice određuje tko se može prijaviti. Predlošci čitaju `secrets.X || vars.X`, pa su obje mogućnosti valjane. |
| Krajnja točka Foundryja, ID projekta, naziv modela | Varijabla | Konfiguracija. |
| Lozinke, ključevi, tajne klijenta | Nigdje. | OIDC ih uklanja. Ako dodate neku od njih, pohranite je kao tajnu okruženja i nikad je nemojte ispisivati. |

## Korak 5: Kopirajte i prilagodite predloške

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

Promijenite ovo prije slanja promjena:

| Gdje | Što |
| --- | --- |
| `env:` na vrhu svake datoteke | `AGENT_DIR`, `SERVICE` (naziv usluge u `azure.yaml`), `SMOKE_CASES`, kao i fiksne verzije. |
| `paths:` filtre | Filtri ne mogu čitati `env`, pa promijenite i doslovne putanje. |
| `PASS_RATE`, `MAX_ROWS` | Prag prolaza i ograničenje veličine skupa podataka u `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` i vlastiti skup podataka. |

Svaka je akcija u predlošcima fiksirana na puni SHA predaje, uz verziju u završnom komentaru. Sami provjerite svaku fiksnu verziju. Naredba ispisuje predaju na koju pokazuje oznaka:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Za `actions/checkout` na `v7.0.1` ispisuje se `3d3c42e5aac5ba805825da76410c181273ba90b1`, vrijednost u predlošcima.

## Kako funkcionira tijek rada za implementaciju

`deploy-hosted-agent.yml` pokreće se pri slanju promjena u `main` koje mijenjaju agenta, testne slučajeve ili tijek rada, kao i na zahtjev. Prazna su `permissions` na najvišoj razini. Svaki posao traži samo ono što mu je potrebno, a samo dva posla za implementaciju dobivaju `id-token: write`.

### Sastavljanje i testiranje

`build-test` nema pristup Azureu. Instalira ovisnosti agenta i pokreće njegove jedinične testove (te ne uspijeva ako testova nema, jer cjevovod bez testova ne provjerava ništa), provjerava valjanost `smoke-cases.json` pomoću `jq`, a zatim pokreće `azd ai agent doctor --local-only` s vrijednostima rezerviranog mjesta.

### Implementacija u pripremno okruženje

`deploy-staging` pokreće se u okruženju `staging` , jedan po jedan (`cancel-in-progress: false`, pa novije pokretanje čeka umjesto da prekine implementaciju usred postupka). Prijavljuje se pomoću OIDC-a, a zatim:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` pokreće se na novom izvršitelju, pa tijek rada postavlja svaku vrijednost koju treba agentov `azure.yaml` : tenant, krajnju točku i ID projekta, implementaciju modela te trgovinu vektora. Tijek rada zapisuje izlaz `show` u datoteku unutar `$RUNNER_TEMP` i ispisuje samo verziju i status. Status mora biti `active`. Zatim se testni slučajevi pokreću upravo na toj verziji.

Prije implementacije tijek rada provjerava je li `azure.yaml` naveden u agentovu `.agentignore`. azd pakira `azure.yaml` zajedno s kodom ako ga ne izuzmete, a posao za produkciju uređuje `azure.yaml` u radnom prostoru izvršitelja. Bez izuzeća promjena usmjeravanja promijenila bi paket i stvorila novu verziju.

### Promocija u produkciju

`promote-production` čeka pregledavatelja. Pregledavatelj može odobriti promjene satima nakon slanja, pa posao započinje provjerom: ako `main` ima noviju predaju od one koju je ovo pokretanje sastavilo, posao se zaustavlja. Umjesto toga odobrite novije pokretanje. Zatim:

1. **Pronađite verziju koju produkcija trenutačno poslužuje.** Novi izvršitelj nema stanje agenta u azd-u, pa posao pita REST API servisa Foundry koju verziju poslužuje krajnja točka. Odgovor 404 znači da je riječ o prvom izdanju.
2. **Fiksirajte produkciju na tu verziju.** Krajnja točka prati najnoviju verziju, osim ako selektor verzije ne kaže drukčije, a `azd deploy` primjenjuje selektor u `azure.yaml`. Zato posao zapisuje pravilo od 100 % za trenutačnu verziju u `azure.yaml`, a zatim pokreće `azd ai agent endpoint update "$SERVICE" --force --no-prompt` i provjerava rezultat pomoću `azd ai agent endpoint show "$SERVICE" -o json`. Ne stvara se nova verzija.
3. **Implementirajte kandidata.** `azd deploy --no-prompt` stvara novu verziju. Produkcija i dalje poslužuje fiksiranu verziju.
4. **Testirajte kandidata** putem sesije fiksirane na određenu verziju. Takva sesija ostaje na kandidatu dok se njegovi resursi za računanje izvršavaju. Nakon isteka vremena neaktivnosti (zadano 15 minuta) nastavlja se na verziji krajnje točke.
5. **Promovirajte.** Zapišite pravilo od 100 % za kandidata i ponovno pokrenite `endpoint update` .
6. **Provjerite.** Novi zahtjev bez sesije mora se obraditi na promoviranoj verziji. Odgovor prikazuje njezinu verziju u `agent_reference.version`.
7. **Ponovno testirajte onako kako to vide klijenti**, bez određene verzije.
8. **Vratite promjene u slučaju neuspjeha.** Ako nakon promocije bilo koji korak ne uspije, posao ponovno fiksira prethodnu verziju. Kandidat se nikad ne briše. Pogledajte [rollback.md](rollback.md).

Važne su tri pojedinosti, a ponovljeno izvođenje za ovu lekciju potvrdilo ih je sve:

- Selektor je doslovan. azd ne proširuje `${VAR}` unutar `agentEndpoint`, pa posao uređuje datoteku u radnom prostoru izvršitelja. Uređena datoteka nikad se ne predaje.
- Selektor prihvaća jedno pravilo na 100 %. Podjela na dva pravila odbijena je uz HTTP 400, pa predlošci sav promet usmjeravaju na jednu verziju.
- Prvo izdanje ne može biti zaštićeno ovim prolazom. Nema verzije koju bi se moglo fiksirati, a zadani selektor poslužuje najnoviju verziju. Odobrenje i testiranje u pripremnom okruženju ipak pružaju zaštitu.

## Korak 6: Uvedite provjeru evaluacijom za zahtjeve za povlačenje

`evaluate-agent.yml` ima dva posla.

**`offline-checks`** pokreće se za svaki zahtjev za povlačenje, uključujući i one iz račvanja. Pokreće testove agenta, provjerava valjanost testnih slučajeva, provjerava da definicija evaluacije ima jedan cilj agenta i barem jedan evaluator te ne uspijeva ako je skup podataka prazan, sadrži redak bez `query`, ili ima više od `MAX_ROWS` redaka. Ne troši tokene.

**`live-eval`** pokreće se samo ako su ispunjeni svi sljedeći uvjeti: varijabla repozitorija `AGENT_EVAL_ENABLED` ima vrijednost `true`, zahtjev za povlačenje potječe iz istog repozitorija, nije skica, a autor nije Dependabot. Zahtjevi za povlačenje iz račvanja i oni koje je izradio Dependabot ne dobivaju tajne ni OIDC token, pa nikad ne dosegnu ovaj posao. Posao:

1. Implementira kod zahtjeva za povlačenje kao **privremenog agenta** nazvanog `<agent>-pr<number>-<run id>`, tako što usluzi dodjeljuje novi naziv u izvršiteljevu primjerku datoteke `azure.yaml`. Svaki zahtjev za povlačenje testira vlastiti kod i nikad ne dotiče stvarnog agenta.
2. Testira privremenog agenta. Pet jeftinih zahtjeva potvrđuje da implementacija funkcionira prije nego što evaluacija potroši tokene suca.
3. Registrira evaluaciju pod nazivom jedinstvenim za pokretanje, pokreće je i čeka:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Sastavlja artefakt **dokaza** pomoću `evals/evidence.jq`, zapisuje tablicu sa sažetkom u posao i ne prolazi provjeru ako evaluacija nije prošla.
5. Uvijek, čak i u slučaju neuspjeha ili otkazivanja, briše evaluaciju i privremenog agenta:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Kako funkcionira stopa prolaznosti

`--fail-on "pass-rate=0.8"` dijeli broj redaka koji su prošli s ukupnim brojem redaka. Neuspješni, pogrešni i preskočeni retci računaju se kao neuspjeh, pa jedan neispravan redak utječe jednako kao i jedan pogrešan odgovor.

Definicija u `evals/azure.eval.yaml` upotrebljava ugrađeni evaluator `builtin.relevance` , koji svaki odgovor ocjenjuje od 1 do 5. Redak prolazi kada njegova ocjena dosegne prag evaluatora, koji iznosi 3 ako ne postavite `initializationParameters.threshold`. Ponovljeno izvođenje potvrdilo je da se poštuje prag za pojedinačnog evaluatora. Model suca dolazi iz `MODEL_DEPLOYMENT`, pa pokretanje ne zahtijeva drugu implementaciju.

Dvije su pojedinosti tijekom ponovljenog izvođenja oduzele vrijeme:

- **Mapirajte odgovor na `{{sample.output_text}}`.** Zadano mapiranje šalje `sample.output_items`, što uzrokuje pogrešku u recima u kojima je agent pozvao hostani MCP alat. Pogrešni retci smanjuju stopu prolaznosti.
- **Za prvo pokretanje upotrijebite naziv evaluacije, a ne njezin ID.** `azd ai eval run start` zahtijeva `--eval <name>` i `--path`. Svaki put kada se pokrene na novom izvršitelju `create` stvara novu grupu evaluacija, zbog čega svako pokretanje dobiva vlastiti naziv i briše je.

### Izlazni kodovi

Learn navodi da naredba vraća 1 i za neispunjenu kvalitetu i za operativni neuspjeh. Tijekom ponovljenog izvođenja, azd 1.40.2 s `azure.ai.evaluations` 1.0.0-beta.2 vratio je **2** za neispunjenu kvalitetu i **1** za operativnu pogrešku. Tijek rada svaki izlazni kod različit od nule smatra neuspjehom, pa ne ovisi o toj razlici. I vaše bi skripte trebale postupati jednako.

### Što dokazi sadržavaju

Sirovi izvoz sadrži potpune odgovore agenta, poveznicu na izvješće i korisničko ime, pa ga tijek rada nikad ne prenosi. `evals/evidence.jq` kopira samo popis dopuštenih podataka: postavke provjere, status i brojčane vrijednosti izvođenja, potrošnju tokena te za svaki redak upit, verziju agenta, evaluator, rezultat, prag, oznaku i razlog procjenitelja skraćen na 300 znakova. Razlog može sadržavati nekoliko citiranih riječi iz odgovora, pa se prema artefaktu odnosite kao prema osjetljivom podatku. Čuva se 14 dana. Sirove datoteke brišu se u koraku čišćenja.

### Pokrenite provjeru sami

Prije nego što povjerujete CI-ju, pokrenite provjeru nad svojim implementiranim agentom. `evals/azure.eval.yaml` ciljeve `dev-onboarding`.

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

Uzmite `<run-id>` iz izlaza `run start` Proslijedite izlazni kod provjere u `--arg gate_exit`. `export.json` sadrži potpune odgovore i poveznicu na izvješće, pa je dodan u .gitignore. Izbrišite ga kad završite. U PowerShellu zamijenite `"$FOUNDRY_PROJECT_ENDPOINT"` s `$env:FOUNDRY_PROJECT_ENDPOINT` i upotrijebite `cd lesson-13-agent-cicd\evals`.

### Alternative (Beta)

Learn također opisuje `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), koji uzima ID-jeve agenata kao `name:version`. To je **Beta**, radi se o pomičnoj oznaci, a ova lekcija ga nije pokrenula. Ako ga usvojite, fiksirajte ga na pregledani commit kao i svaku drugu akciju ovdje.

### Napomena o Evals API-ju

OpenAI Python SDK prikazuje obavijest da je Evals API platforme OpenAI zastario, uz datum gašenja 30. studenoga 2026. Pokretanja evaluacije za ovu lekciju i dalje su uspjela 10. prosinca 2026., a stranice Learn za `azd ai eval` i GitHub Action, provjerene tog dana, ne spominju zastarjelost. Ova lekcija upotrebljava `azd ai eval`, putanju koju Learn dokumentira za cjevovode. Ponovno pročitajte stranice Learn u odjeljku [Izvori](#sources) prije nego što se oslonite na to, i pratite moguće promjene.

## Zaštita grane

Zaštitite `main` u odjeljku **Postavke** > **Grane** (ili skupu pravila):

- Zahtijevajte zahtjev za povlačenje prije spajanja i odobrenje vlasnika koda. Dodajte unos `CODEOWNERS` za `.github/workflows/` kako bi promjene tijeka rada pregledali ljudi odgovorni za cjevovod.
- Zahtijevajte provjere statusa **Izvanmrežne provjere** i **Evaluacija agenta zahtjeva za povlačenje**.
- Zahtijevajte da grane budu ažurne prije spajanja.
- Blokirajte prisilno slanje i brisanje.

Obavezni posao koji je **preskočen** prikazuje `Success` i ne blokira spajanje. Tako zahtjevi za povlačenje iz račvanja, skice zahtjeva za povlačenje i nepostavljena `AGENT_EVAL_ENABLED` prolaze kroz aktivnu provjeru. Za doprinose iz račvanja pregledajte promjenu, a zatim pošaljite granu u svoje spremište kako bi zahtjev za povlačenje potekao iz istog spremišta i pokrenuo provjeru. Tretirajte izostanak `AGENT_EVAL_ENABLED` kao isključenu provjeru, a ne kao uspješnu.

## Kontrola troškova

| Mjera | Kako je predlošci primjenjuju |
| --- | --- |
| Filtri putanje | Oba tijeka rada pokreću se samo kad se promijeni agent, evaluacija, slučajevi testiranja osnovne funkcionalnosti ili datoteka tijeka rada. |
| Istodobnost | Evaluacija otkazuje starije izvođenje istog zahtjeva za povlačenje. Poslovi implementacije umjesto toga čekaju u redu kako se implementacija nikad ne bi prekinula usred postupka. |
| Pravila preskakanja | Skice zahtjeva za povlačenje, zahtjevi za povlačenje iz račvanja i zahtjevi za povlačenje od Dependabota nikad ne pokreću aktivni posao. |
| Prekidač | Aktivni posao ostaje isključen dok `AGENT_EVAL_ENABLED` ne bude `true`. |
| Ograničenje broja redaka | `MAX_ROWS` (25) ne uspijeva u izvanmrežnom poslu prije potrošnje tokena. |
| Mali skupovi podataka | Evaluacija s pet redaka potrošila je oko 10 do 12 tisuća tokena procjenitelja i trajala 50 do 75 sekundi. |

Pozivi procjenitelja uračunavaju se u kvotu tokena u minuti implementacije, pa dva zahtjeva za povlačenje koja se istodobno evaluiraju mogu na maloj implementaciji dobiti HTTP 429. Ako se to dogodi, upotrijebite zasebnu implementaciju za CI. Ako se izvršitelj zaustavi prije koraka čišćenja, privremeni agent i evaluacija ostaju. Povremeno uklonite zaostale resurse: agenti se nazivaju `<agent>-pr<number>-<run id>`, a evaluacije `pr<number>-<run id>-<attempt>`. Brisanjem evaluacije ne briše se skup podataka koji je pročitala: nakon ponovnog izvođenja naredbi iz ove lekcije u projektu su ostali skupovi podataka nazvani `eval-data-<timestamp>` koji su odgovarali `evals/dataset.jsonl` , pa uklonite i njih (pogledajte [Čišćenje](#clean-up)). Nemojte prema rasporedu ponovno pokretati provjere zahtjeva za povlačenje. Kontinuirana evaluacija produkcije obrađena je u [Lekciji 12](../lesson-12-production-monitoring/README.md).

## Vraćanje na prethodnu verziju

`rollback.md` predstavlja priručnik za postupanje. Ukratko: vraćanje na prethodnu verziju promjena je usmjeravanja, a ne ponovna implementacija. Usmjerite krajnju točku na posljednju ispravnu verziju pomoću `azd ai agent endpoint update`, a zatim provjerite koja verzija odgovara. Nemojte na brzinu izbrisati neispravnu verziju. Learn izričito navodi da brisanje nije vraćanje na prethodnu verziju.

## Ojačajte cjevovod

| Praksa | Zašto |
| --- | --- |
| Fiksirajte svaku akciju na puni SHA commita, uz verziju u završnom komentaru | Oznake se mijenjaju. Ugrožena oznaka pokreće se u vašem cjevovodu s vašim dopuštenjima. |
| Dopustite Dependabotu da ažurira fiksirane verzije | Pogledajte isječak u nastavku. Istodobno ažurira SHA i komentar. |
| Uključite pravilo spremišta koje zahtijeva pune SHA-ove commita za akcije | Platforma će tada odbiti akciju koja nije fiksirana, umjesto da se oslanja na pregled. |
| `permissions: {}` na vrhu, a zatim za svaki posao | Posao ne dobiva ništa što nije zatražio. `id-token: write` pojavljuje se samo u poslovima koji se prijavljuju u Azure. |
| `persist-credentials: false` pri preuzimanju spremišta | Token posla ne ostaje u preuzetom spremištu. |
| Nikad nemojte upotrebljavati `pull_request_target` s kodom iz zahtjeva za povlačenje | Pokreće se s tajnama. Ovi predlošci upotrebljavaju `pull_request`. |
| Nikad ne stavljajte `${{ github.event.* }}` tekst unutar `run:` | Naslovi koji nisu pouzdani i nazivi grana postaju kod ljuske. Proslijedite ih putem `env:`. |
| Nemojte ispisivati `azd env get-values` ni sirovi `azd ai agent show` izlaz | Sadrže ID-jeve i krajnje točke. Ispišite dva polja koja su vam potrebna. |
| Držite ID-jeve izvan koraka `env:` blokove koje ne možete sakriti | GitHub ispisuje vrijednosti `env:` koraka na vrhu zapisnika, pa predlošci prosljeđuju ID-jeve izvođenja putem datoteka u `$RUNNER_TEMP`. |
| Pregledajte promjene u `.github/workflows/` putem vlasnika koda | Zahtjev za povlačenje iz istog spremišta može izmijeniti tijek rada koji dobiva pristup Azureu. Odobrenje `evaluation` okruženja druga je mjera kontrole. |

Dependabot čita samo tijekove rada unutar `.github/workflows/`, pa najprije kopirajte predloške. Spremite ovo kao `.github/dependabot.yml`:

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
| `azure/login` ne uspijeva uz `AADSTS70021`, nema odgovarajućeg zapisa federiranog identiteta | Predmet OIDC-a posla nema federiranu vjerodajnicu. Poslovi koji upotrebljavaju `environment:` koriste predmet okruženja, a `azd pipeline config` ih ne stvara. | Dodajte vjerodajnicu za `repo:<owner>/<repo>:environment:<name>` ([3. korak](#add-the-environment-credentials)). |
| `azure/login` ne može dobiti ID token | Poslu nedostaje `id-token: write`. | Dodajte dopuštenje samo tom poslu. |
| `azd deploy` ili `azd ai agent delete` ne uspijeva s pogreškom autorizacije (obično HTTP 403) | Identitet nema ulogu Foundry User ili Contributor u projektu. | Dodijelite obje uloge na razini projekta. |
| `azd ai agent show` ne uspijeva u novom okruženju azd | `show` čita vrijednosti koje `azd deploy` zapisuje u okruženje azd, a novi izvršitelj još ih nema. | Pokrenite `show` nakon `azd deploy` u istom poslu. `azd ai agent endpoint show` radi u novom okruženju. |
| `azd ai agent doctor` (bez `--local-only`) ne uspijeva u **Ugošćeni agenti su aktivni** | Agent još nije implementiran u tom projektu. | Pokrenite `azd deploy`. Cjevovod upotrebljava samo `--local-only` prije implementacije. |
| „Zaustavi ako je stigao noviji commit” | Odobrili ste ili ponovno pokrenuli starije izvođenje. | Odobrite najnovije izvođenje. Vraćanje na prethodnu verziju znači ponovno fiksiranje, a ne ponovno pokretanje ([rollback.md](rollback.md)). |
| Testni slučaj ne uspijeva na `contains_any` | Ili se doista pojavila regresija ili se formulacija promijenila. | Pročitajte odgovor u zapisniku posla, pokrenite isti slučaj na svom računalu ([2. korak](#step-2-replay-the-smoke-cases)), a zatim ispravite upute ili proširite skup riječi. |
| Evaluacija ima `errored` redaka | Zadano mapiranje odgovora javlja pogrešku za retke s pozivima alata. | Mapirajte `response` u `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` ne uspijeva | Prvom izvođenju potreban je naziv evaluacije i `--path`. | Proslijedite naziv, kao što to čini tijek rada. |
| Korak provjere završava s izlaznim kodom 2 | Došlo je do narušavanja kvalitete (pogledajte [Izlazni kodovi](#exit-codes)). | Pročitajte sažetnu tablicu posla, a zatim ispravite agenta ili prag. |
| `azd ai eval` upozorava da nije moguće pročitati stanje proširenja | `delete` pokrenuto izvan projekta azd. Upozorenje je bezopasno. | Zanemarite ga. Provjerite je li evaluacija izbrisana. |
| Evaluacija nailazi na HTTP 429 | Kvota implementacije procjenitelja je iscrpljena. | Pričekajte i ponovno pokrenite, povećajte kvotu ili upotrijebite zasebnu implementaciju za CI. |
| „Nema testova/test_*.py” pogreška | Agent nema jedinične testove. | Dodajte testove. Cjevovod bez testova ne provjerava ništa. |
| Zaostali agenti naziva `<agent>-pr<number>-<run id>` | Korak čišćenja nije se pokrenuo. | Izbrišite ih na portalu Foundry. |

## Čišćenje

Ako ste za vježbu izradili pravi cjevovod, uklonite ono što ste stvorili:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Prva naredba briše agenta kojeg `dev-onboarding` servis u `azure.yaml` opisuje, zajedno sa svim njegovim verzijama. Pokrenite je u mapi agenta: azd traži naziv servisa u `azure.yaml`, pa će odbiti naziv agenta koji se razlikuje od naziva servisa. Dodajte `--version <number>` da biste izbrisali jednu verziju. `azd ai eval delete` uklanja evaluaciju i njezina izvođenja, ali ne i skup podataka koji je pročitala. Skupovi podataka naziva `eval-data-<timestamp>` čiji se retci podudaraju s vašim `evals/dataset.jsonl` ostaju u projektu, pa ih također izlistajte i izbrišite. Naredbe za skupove podataka dolaze iz zasebnog proširenja Beta, a `azure.ai.dataset` proširenje, a [Lekcija 9](../lesson-9-agent-optimizer/README.md#clean-up) pokazuje kako ga instalirati, koje su naredbe i zašto prije brisanja prema prefiksu treba provjeriti retke skupa podataka. Zatim izbrišite okruženja u odjeljku **Postavke** > **Okruženja** i varijablu `AGENT_EVAL_ENABLED` , a zatim uklonite kopirane tijekove rada. Brisanjem registracije aplikacije uklanjaju se njezine federirane vjerodajnice.

## Što je provjereno

Provjereno 10. prosinca 2026. uz azd 1.40.2, `azure.ai.agents` 1.3.1 i `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Pokrenite aktivno** u probnom projektu Microsoft Foundry, tako da ste ručno pokrenuli naredbe koje pokreću tijekovi rada, koristeći identitet razvojnog inženjera:

- Usvajanje značajke iz Lekcije 4 `azure.yaml` u privremenu mapu pomoću `azd ai agent init --template`, a zatim `azd deploy --no-prompt`.
- Pet testnih slučajeva (5 od 5 uspješno), i putem skripte pokretača u [2. korak](#step-2-replay-the-smoke-cases) i kao običan zahtjev u [`rollback.md`](rollback.md), u bashu i PowerShellu.
- Fiksiranje krajnje točke na verziju, implementacija nove verzije, njezino promicanje, provjera poslužene verzije putem `agent_reference.version`, vraćanje na prethodnu verziju i `azd ai agent delete --version`.
- Promjena `.agentignore` : vlastiti `.agentignore`, `azd package` iz Lekcije 4 stavlja `azure.yaml` u paket koda. Kad je `azure.yaml` izuzeto, promjena birača verzije i ponovno pokretanje `azd deploy --no-prompt` nije stvorilo novu verziju.
- Provjera evaluacije: `create`, `run start`, `run show --wait --fail-on`, `run output export`, i `delete`, uključujući filtar dokaza, prag za svaki evaluator i izlazne kodove.
- Tijek rada s privremenim agentom po zahtjevu za povlačenje, uz čišćenje.
- `azd ai agent doctor --local-only` (7 uspješnih, 0 neuspješnih, 8 preskočenih).

**Provjereno izvan mreže:** `tests/test_agent_cicd.py` raščlanjuje oba tijeka rada i provjerava fiksne verzije, dozvole, okidače, probne slučajeve, datoteke za evaluaciju, filtar dokaza te naredbe i zastavice u ovoj datoteci README. `actionlint` 1.7.12; ShellCheck nije prijavio ništa ni za jedan predložak.

**Nije pokrenuto:**

- Pokretanje tijeka rada na GitHubovoj infrastrukturi nije testirano, pa nisu provjereni odobrenja okruženja, prijava putem OIDC-a s pokretača, ponašanje istodobnosti dok posao čeka odobrenje ni prijenos artefakata.
- `azd pipeline config` i `az ad app federated-credential create`. Njihovi opisi preuzeti su iz teksta pomoći i izvornog koda alata azd.
- Akcija `microsoft/ai-agent-evals` .
- Minimalni skup uloga u Azureu. Ponovno izvođenje koristilo je identitet razvojnog inženjera.
- Uklanja li se brisanjem agenta i njegov identitet agenta u Entri.
- Zasebni projekti za pripremno i produkcijsko okruženje. Ponovno izvođenje koristilo je jedan projekt za obje faze.

## Izvori

- [Postavljanje CI-ja/i CD-a za agente u oblaku pomoću Azure Developer CLI-ja](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (pretpregled)
- [Postavljanje CI-ja/i CD-a za agenta u oblaku](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Kako pokrenuti evaluaciju u GitHub Actionu](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (pretpregled)
- [Pokretanje evaluacija agenata pomoću CLI-ja azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (pretpregled)
- [Pregled proširenja za evaluacije u Microsoft Foundryju](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promicanje agenata u oblaku u produkciju pomoću Azure Developer CLI-ja](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Upravljanje agentima u oblaku](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Životni ciklus razvoja agenta u Microsoft Foundryju](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agenti u oblaku u usluzi Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Raspored povlačenja modela iz upotrebe](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autentifikacija u Azure iz GitHub Actionsa putem protokola OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Istraživanje podrške za CI u Azure Developer CLI-ju/i CD-u](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Napomene o izdanju azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [O sigurnosnom ojačavanju uz OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Upravljanje okruženjima za implementaciju](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referenca za sigurnu upotrebu](https://docs.github.com/en/actions/reference/security/secure-use)
- [Održavanje akcija ažurnima uz Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Upotreba uvjeta za upravljanje izvršavanjem poslova](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) i [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Sljedeći koraci

- Pratite agenta nakon izdanja: [Lekcija 12: praćenje produkcije](../lesson-12-production-monitoring/README.md).
- Poboljšajte agenta na temelju njegovih tragova prije sljedećeg izdanja: [Lekcija 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Pokrenite zakazani rad za svog agenta: [Lekcija 10: rutine](../lesson-10-routines/README.md).
- Dodajte agentu memoriju i vještine: [Lekcija 14: memorija i vještine](../lesson-14-memory-and-skills/README.md).
- Ponovno pregledajte samu implementaciju: [Lekcija 4](../lesson-4-agentdeployment/README.md) i [Lekcija 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->