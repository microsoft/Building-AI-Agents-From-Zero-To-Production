# Oppitunti 13: Ota agentit käyttöön CI:n/CD:n avulla

Oppitunneilla 4 ja 5 otit Developer Onboarding -agentin käyttöön manuaalisesti komennolla `azd deploy`. Se toimii ensimmäisessä julkaisussa. Kymmenennellä kerralla se ei enää toimi: kukaan ei muista, mikä versio on käytössä, kukaan ei suorita tarkistuksia uudelleen, ja virheellinen kehote päätyy käyttäjille ennen kuin kukaan ehtii lukea sitä.

Tällä oppitunnilla rakennat saman agentin ympärille putken. Jokainen pull request arvioidaan. Jokainen yhdistäminen rakentaa, testaa ja ottaa agentin käyttöön staging-ympäristössä, suorittaa savutestin ja vie sen tuotantoon vasta, kun henkilö on hyväksynyt sen. Saat kaksi valmista GitHub Actions -työnkulkua, savutestitiedoston, jonka voit suorittaa uudelleen kannettavallasi, pienen arvioinnin ja palautusohjeet.

> **Tila:** tarkistettu 10. joulukuuta 2026. Laajennuksen `azd ai eval` komento (laajennus `azure.ai.evaluations` 1.0.0-beta.2) ja `microsoft/ai-agent-evals` GitHub Action ovat **betavaiheessa**, ja osa Learnin isännöityjen agenttien CI//CD-ohjeista on merkitty **(esiversioksi)**. Komennot ja tulosteet voivat muuttua. Learn-sivut on lueteltu kohdassa [Lähteet](#sources).

> **Mitä on validoitu:** kohdassa `tests/test_agent_cicd.py` ja `actionlint` tarkistetaan molemmat työnkulkumallit. Työnkulkujen suorittamat komennot testattiin manuaalisesti tilapäisessä Microsoft Foundry -projektissa azd-versiolla 1.40.2 ja `azure.ai.agents` 1.3.1. **GitHubin isännöimää työnkulun suoritusta ei tehty, eikä `azd pipeline config` suoritettu.** Koko luettelo on kohdassa [Mitä on validoitu](#what-is-validated).

## Oppimistavoitteet

Tämän oppitunnin jälkeen osaat:

- Selittää, miten agentin toimittaminen eroaa tavallisen sovelluksen toimittamisesta.
- Määrittää salasanattoman GitHub–Azure-kirjautumisen (OIDC), ja tiedät tarkalleen, mitä `azd pipeline config` luo.
- Estää pull requestin etenemisen, jos arvioinnin läpäisyprosentti ei täyty, käyttämällä toimintoa `azd ai eval`.
- Ottaa agentin käyttöön staging-ympäristössä, suorittaa savutestin ja viedä sen hyväksynnän jälkeen tuotantoon ohjaamatta liikennettä testaamattomaan versioon.
- Palauttaa aiemman version ohjaamalla päätepisteen tunnetusti toimivaan versioon.
- Pitää putken edullisena ja turvallisena fork-pull requesteille sekä suojata sitä toimitusketjuhyökkäyksiltä.

## Edellytykset

| Tarvitset | Miksi |
| --- | --- |
| Oppitunnin 4 isännöidyn agentin, joka on otettu käyttöön vähintään kerran | Putki ottaa käyttöön `lesson-4-agentdeployment/hosted-agent`. |
| [Oppitunti 3](../lesson-3-agent-evals/README.md) (arvioinnit) | Portti hyödyntää tuomarin pisteyttämiä arvioijia. |
| GitHub-repositorion, jota voit hallinnoida, sekä ympäristöt | Ympäristöissä määritetään hyväksynnät ja vaihekohtaiset muuttujat. GitHub Free -tilauksessa ympäristöt ovat käytettävissä vain julkisissa repositorioissa. |
| Azure Developer CLI (`azd`) 1.40.2 tai uudempi | Malleissa käytetään kiinnitettyä versiota 1.40.2. |
| Laajennuksen `azure.ai.agents` laajennus (1.3.1) | Asenna se komennolla `azd extension install azure.ai.agents --version 1.3.1`. |
| Laajennuksen `azure.ai.evaluations` laajennus (**beta**, 1.0.0-beta.2) | Asenna se komennolla `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Laajennus `microsoft.foundry` paketti ei sisällä sitä, joten asenna se erikseen. |
| Python 3.13 | Oppitunnin 4 agentin testit suoritetaan CI:ssä versiolla 3.13. |
| GitHub CLI (`gh`) | Määrittää muuttujat ja tarkistaa toimintojen kiinnitetyt versiot. |
| `jq` sekä `yq` (valinnainen) | Suorita työnkulun vaiheet uudelleen omalla koneellasi. Malleissa käytetään kopioita, jotka ovat jo GitHubin isännöimissä suorittimissa. |
| Oikeus luoda Microsoft Entra -sovellusrekisteröinti ja määrittää rooleja Foundry-projektille | OIDC tarvitsee putkea varten identiteetin. Pyydä järjestelmänvalvojaa auttamaan, jos et pysty luomaan sitä. |

Mallit lukevat mallin käyttöönoton nimen muuttujasta `MODEL_DEPLOYMENT` , ja kurssilla käytetään `gpt-5.1` keskusteluun ja arvioinnin tuomarina. Mallit poistuvat käytöstä julkaistun aikataulun mukaisesti, joten tarkista [mallien käytöstäpoistoaikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) ennen kuin valitset käyttöönotettavan mallin kuukausia käynnissä olevaa putkea varten.

## Miten agentin toimittaminen eroaa sovelluksen toimittamisesta

Agenttiputkessa on samat vaiheet kuin muissakin: koonti, testaus, käyttöönotto ja julkaisu. Erona on se, mitä kukin vaihe voi taata.

| Huomio | Tavallinen sovellusputki | Agenttiputki |
| --- | --- | --- |
| Mitä testin läpäisy tarkoittaa | Sama syöte, sama tuloste. Vahvistat niiden yhtäsuuruuden. | Sama kehote saa joka kerta erimuotoisen vastauksen. **Savutestitapaukset** tarkistavat väljästi, kirjainkoosta riippumatta, että vastaus sisältää tiettyjä merkkijonoja. Näin varmistetaan, että agentti toimii ja pysyy aihepiirissään. Laadun **arviointi** pisteyttää: tuomarimalli arvioi vastaukset aineiston perusteella, ja portti perustuu läpäisyprosenttiin, ei siihen, että "kaikki on vihreänä". |
| Mikä muuttuu ilman koodimuutosta | Tuskin mikään: riippuvuudet on lukittu. | Mallin käyttöönoton (versiot poistuvat käytöstä ja kiintiöt muuttuvat), samoin työkalujen päätepisteet ja vektorivaraston sisältö. Sama yhdistetty koodi voi toimia ensi viikolla eri tavalla, joten suorita tarkistuksia myös aikataulun mukaan ([Oppitunti 12](../lesson-12-production-monitoring/README.md)). |
| Käyttöönotto ja julkaisu | Käyttöönotto on julkaisu. | `azd deploy` luo uuden, muuttumattoman agentin **version**. Agentin päätepiste palvelee uusinta versiota, ellet kiinnitä sitä tiettyyn versioon. Julkaisu on reititysmuutos, joten kiinnitä tuotantoversio ensin. |
| Palautus | Ota vanha koonti uudelleen käyttöön. | Ohjaa päätepiste vanhempaan versioon. Versiot säilyvät, kunnes poistat ne, eikä versionumeroita koskaan käytetä uudelleen. |
| Identiteetit | Yksi käyttöönottoidentiteetti. | Putken identiteetti ottaa agentin käyttöön. Kunkin agentin oma identiteetti kutsuu malleja ja työkaluja suorituksen aikana. Anna kullekin vain sen tarvitsemat roolit. |
| Ympäristöt | Usein yksi sovellus, jossa on useita paikkoja. | Learn suosittelee erillistä Foundry-projektia kullekin ympäristölle. |
| Testisuorituksen kustannus | Suorittimen minuutit. | Myös mallien tokenit. Tämän oppitunnin uudelleentoistossa viisirivinen arviointi kulutti noin 10 000–12 000 tuomaritokenia ja kesti noin minuutin. |

## Tämän oppitunnin sisältö

| Polku | Sisältö |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push kohteeseen `main`: koonti ja testaus, käyttöönotto staging-ympäristössä, savutesti ja lopuksi tuotantoon vienti hyväksynnän jälkeen. |
| `workflows/evaluate-agent.yml` | Pull request -portti: offline-tarkistukset kaikille ja reaaliaikainen arviointi saman repositorion pull requesteille. |
| `smoke-cases.json` | Viisi uudelleen suoritettavaa savutestitapausta kurssin savutestityönkulun käyttämässä muodossa. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Arvioinnin määrittely ja sen viisirivinen aineisto. |
| `evals/evidence.jq` | Kokoaa todisteaineiston sallittujen tiedostojen luettelon perusteella, joten agentin vastaukset eivät poistu suorituksesta. |
| `rollback.md` | Palautusohjeet. |

Työnkulut sijaitsevat tässä kansiossa, eivät `.github/workflows/`-repositoriossa, joten ne eivät koskaan käynnisty kurssirepositoriossa. Ota ne käyttöön kopioimalla ne omaan repositorioosi ([vaihe 5](#step-5-copy-and-adapt-the-templates)).

## Putki yleiskuvassa

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Portti | Sijainti | Putki pysähtyy, kun |
| --- | --- | --- |
| Yksikkötestit | `build-test`, `offline-checks` | Mikä tahansa agenttitesti epäonnistuu tai agentilla ei ole testejä. |
| `azd ai agent doctor --local-only` | `build-test` | Projektin määritys tai paketointitiedostot ovat virheellisiä. Azureen ei kirjauduta. |
| Savutestitapaukset | `deploy-staging`, `promote-production` | Käyttöönotettu versio ei vastaa tai poikkeaa roolistaan. |
| Arvioinnin läpäisyprosentti | `live-eval` | Alle 80 prosenttia riveistä läpäisee arvioinnin. |
| Ympäristön hyväksyntä | `evaluation`, `production` | Vaadittu tarkastaja ei ole hyväksynyt käyttöönottoa. |
| Palvellun version tarkistus | `promote-production` | Päätepiste ei palvele juuri käyttöönottamaasi versiota. |

## Vaihe 1: Suorita tarkistukset omalla koneellasi

Suorita samat komennot kuin `build-test` työssä suoritetaan, jotta punainen putki ei tule yllätyksenä.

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

Suorita sen jälkeen projektin offline-tarkistus. Se ei vaadi kirjautumista: Foundry-projektin paikkamerkkinä käytetään esimerkkitietoja.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Komento palauttaa arvon 0, kun vähintään yksi tarkistus läpäistiin eikä yksikään epäonnistunut, arvon 1, jos jokin tarkistus epäonnistui, ja arvon 2, jos kaikki tarkistukset ohitettiin. `azd env new` asettaa uuden ympäristön oletusympäristöksi, joten poista lopuksi `.azure/offline` kansio ja suorita `azd env select <your-environment>` palataksesi omaan ympäristöösi.

<a id="step-2-replay-the-smoke-cases"></a>

## Vaihe 2: Suorita savutestitapaukset uudelleen

`smoke-cases.json` on rakenteeltaan samanlainen kuin kurssin savutestityönkulun käyttämä tiedosto. Jokainen tapaus lähettää kehotteen agentin Responses-päätepisteeseen ja tarkistaa vastauksen:

| Vahvistus | Merkitys |
| --- | --- |
| `status` | HTTP-tilakoodin on täsmättävä. |
| `contains_any` | Vähintään yhden sanoista on esiinnyttävä. |
| `contains_all` | Kaikkien sanojen on esiinnyttävä. |
| `contains_none` | Yhtäkään sanoista ei saa esiintyä. |

Täsmäytyksessä ei huomioida kirjainkokoa, joten se sietää agentin vastausten uudelleenmuotoilua. `save_response_id_as` ja `use_previous_response_id` ketjuttavat kaksi vuoroa; näin `threading-turn-2` tarkistaa, muistaako agentti, mitä sanoit.

Pidä savutestitapaukset vähälukuisina ja edullisina. Ne varmistavat, että agentti toimii ja pysyy aihepiirissään. Arviointi mittaa laatua.

Putki suorittaa nämä tapaukset toiminnolla `JFolberth/ai-smoketest` . Voit suorittaa saman ajuriskriptin kannettavallasi samassa kiinnitetyssä versiossa. Ota ensin agentti käyttöön ja lue sen luoma versio:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Komennon `show` tuloste sisältää tunnisteita, joten lue vain tarvitsemasi kentät: `name`, `version` ja `status`.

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

Korvaa `--agent-version 1` ilmoitetulla versiolla `show` . Jätä valitsin pois, jos haluat testata päätepisteen palvelemaa versiota. Aseta `FOUNDRY_PROJECT_ENDPOINT` arvoksi `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Poista `smoke-tests.py` kun olet valmis. Se on ladattu kopio, ei osa oppituntia.

## Vaihe 3: Anna GitHubin kirjautua Azureen ilman salaisuutta

OpenID Connect (OIDC) antaa työnkulun vaihtaa lyhytikäisen GitHub-tunnisteen Azure-tunnisteeksi. Salasanaa ei tallenneta. Azure luottaa **federatiiviseen tunnistetietoon** , joka määrittää, että tämän repositorion tämän aiheen mukaiset tunnisteet voivat toimia tämän sovelluksen nimissä. Toiminto `azure/login` suorittaa tunnisteiden vaihdon. `azd config set auth.useAzCliAuth true` saa sen jälkeen azd:n käyttämään samaa Azure CLI -istuntoa.

Identiteetin luomiseen on kaksi tapaa:

| | `azd pipeline config` | Manuaalinen (portaali tai `az`) |
| --- | --- | --- |
| Työmäärä | Yksi vuorovaikutteinen komento. | Enemmän vaiheita. |
| Roolit | Myöntää oletusarvoisesti Contributor- ja User Access Administrator -roolit. `--principal-role` muuttaa rooleja. | Myönnät Learnin luettelemat roolit: **Foundry User** ja **Contributor** Foundry-projektille. |
| Federatiiviset tunnistetiedot | Vain haarojen ja pull requestien aiheet. | Yksi kullekin käyttämällesi aiheelle, myös ympäristöille. |
| Muuttujat | Kirjoittaa repositorion muuttujat. | Kirjoitat ne itse. |
| Soveltuu | oppimiseen hiekkalaatikkotilauksessa. | Jaettuihin ja tuotantotilauksiin. |

### Mitä `azd pipeline config` tekee

`azd pipeline config` on vuorovaikutteinen. Sitä ei voi suorittaa valitsimella `--no-prompt`, vaikka azd ottaisi CI:ssä itse käyttöön kehotteettoman tilan. Koska komento muuttaa vuokraajaasi, tämä oppitunti ei **suorittanut** sitä. Alla oleva kuvaus perustuu komennon ohjeeseen ja azd-version 1.40.2 lähdekoodiin.

```bash
azd pipeline config
```

Komento:

1. Luo tai käyttää uudelleen (`--principal-id`, `--principal-name`)Microsoft Entra -sovellusrekisteröinnin ja palvelun päänimen.
2. Määrittää sille roolit. Oletuksena se määrittää tilaukselle Contributor- ja User Access Administrator -roolit, mikä on paljon enemmän kuin käyttöönoton putki tarvitsee.
3. Lisää federatiiviset tunnistetiedot myöntäjän kanssa `https://token.actions.githubusercontent.com` ja yleisön `api://AzureADTokenExchange`. Aiheina ovat `repo:<owner>/<repo>:pull_request`, nykyinen haarasi ja `main`.
4. Asettaa repositorion **muuttujat**, , ei salaisuuksia: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` ja `AZURE_CLIENT_ID`. Nämä tunnisteet eivät ole kirjautumistietoja. Salaisuudet tulevat vain kohteesta `pipeline.secrets` osoitteessa `azure.yaml`.
5. Lisää aloitusvaiheen `.github/workflows/azure-dev.yml` -tiedoston, jos repositoriossa ei ole sellaista. Tiedoston toimintoversiota ei ole kiinnitetty, ja siinä on ylätason `id-token: write`, joten käytä sen sijaan tämän oppitunnin malleja.

Se **ei** luo GitHub-ympäristöille yhdistettyjä tunnistetietoja. Jos käytit vanhempaa azd-versiota ja Bicep- tai Terraform-parametrisi sisältävät lainausmerkkejä, kenoviivoja tai rivinvaihtoja, suorita komento uudelleen päivitettyäsi azd:n versioon 1.40.2, sillä julkaisussa muutettiin näiden arvojen tallennustapaa (katso julkaisun huomautukset kohdasta [Lähteet](#sources)).

Älä käytä `--auth-type client-credentials` tässä putkessa. Se luo pitkäikäisen salaisuuden, jota OIDC:n avulla juuri vältetään.

<a id="add-the-environment-credentials"></a>

### Lisää ympäristötunnistetiedot

Työ, joka määrittää `environment:` saa OIDC-aiheen `repo:<owner>/<repo>:environment:<name>`. Mallien kolmesta ympäristöstä kukin tarvitsee oman yhdistetyn tunnistetietonsa:

| Työ | Ympäristö | Aihe |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Tallenna tämä nimellä `credential-production.json`, ja toista sitten sama kahdelle muulle käyttäen niiden omia nimiä ja aiheita. Tätä vaihetta ei suoritettu oppituntia varten:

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

Anna sitten tunnisteelle Learnin koodin käyttöönottoa varten luettelemat roolit, **Foundry-käyttäjä** ja **Osallistuja**, kohde-Foundry-projektissa. Rajaa määritys projektiin, älä tilaukseen. Säilön käyttöönotto edellyttää Azure Container Registrylle lisärooleja. Käytä tuotannossa erillistä Foundry-projektia ja mieluiten myös erillistä tunnistetta.

## Vaihe 4: Luo ympäristöt ja muuttujat

Luo ympäristöt kohdassa **Asetukset** > **Ympäristöt**:

| Ympäristö | Käytössä | Suojaus |
| --- | --- | --- |
| `evaluation` | Vetopyynnön reaaliaikainen arviointi | Vaaditut hyväksyjät. Saman tietovaraston vetopyyntö voi muokata työnkulkutiedostoa, joten tämä hyväksyntä estää tarkistamattoman koodin pääsyn Azureen. |
| `staging` | Ota käyttöön staging-ympäristöön | Käyttöönottohaarat: `main` vain. |
| `production` | Siirrä tuotantoon | Vaaditut hyväksyjät (enintään kuusi), **Estä itsensä hyväksyminen**, käyttöönottohaarat: `main` vain. |

Työn `environment:` määrittää, minkä ympäristön muuttujia ja salaisuuksia se lukee, ja ympäristön salaisuudet tulevat työn käyttöön vasta hyväksyntöjen jälkeen. Siksi mallit lukevat Foundry-arvot kustakin ympäristöstä. Ainoa poikkeus on `AGENT_EVAL_ENABLED`: `live-eval` työn `if:` arvioidaan ennen kuin sen ympäristö on tiedossa, joten tämän valitsimen on oltava **tietovaraston** muuttuja.

Lisää nämä muuttujat kuhunkin **ympäristöön** käyttäen kyseisen ympäristön omia arvoja. Käytä komentoa `gh variable set` tai asetussivua:

| Nimi | Arvo |
| --- | --- |
| `AZURE_CLIENT_ID` | Sovellusrekisteröinnin sovelluksen (asiakas-) tunnus. |
| `AZURE_TENANT_ID` | Entra-vuokraajan tunnus. |
| `AZURE_SUBSCRIPTION_ID` | Tilaus, jossa Foundry-projekti sijaitsee. |
| `AZURE_LOCATION` | Projektin alue, esimerkiksi `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Projektin Azure-resurssitunnus, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Projektin mallin käyttöönoton nimi, esimerkiksi `gpt-5.1`. |
| `VECTOR_STORE_ID` | Vektorisäilö, jota Lesson 4 -agentti hakee. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Ota sitten reaaliaikainen arviointi käyttöön. Se ei ole käytössä, ennen kuin asetat tämän tietovaraston muuttujan:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Salaisuudet vai muuttujat?

| Arvo | Tallenna muodossa | Syy |
| --- | --- | --- |
| Asiakas-, vuokraaja- ja tilaustunnukset | Muuttuja (tai ympäristön salaisuutena, jos organisaatiosi niin haluaa) | Ne yksilöivät tunnisteen. Ne eivät ole tunnistetietoja: yhdistetyn tunnistetiedon aihe määrittää, kuka voi kirjautua sisään. Mallit lukevat `secrets.X || vars.X`, joten kumpikin käy. |
| Foundry-päätepiste, projektitunnus, mallin nimi | Muuttuja | Määritystiedot. |
| Salasanat, avaimet, asiakassalaisuudet | Ei mihinkään. | OIDC poistaa niiden tarpeen. Jos lisäät sellaisen, tallenna se ympäristön salaisuutena äläkä koskaan tulosta sitä. |

<a id="step-5-copy-and-adapt-the-templates"></a>

## Vaihe 5: Kopioi ja mukauta mallit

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

Muuta nämä ennen työntämistä:

| Sijainti | Mitä |
| --- | --- |
| `env:` kunkin tiedoston alussa | `AGENT_DIR`, `SERVICE` (palvelun nimi kohdassa `azure.yaml`), `SMOKE_CASES`ja kiinnitetyt versiot. |
| `paths:` suodattimet | Suodattimet eivät voi lukea `env`, joten muuta myös kirjaimelliset polut. |
| `PASS_RATE`, `MAX_ROWS` | Portin kynnysarvo ja tietojoukon kokoraja kohdassa `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` sekä oma tietojoukkosi. |

Jokainen mallien toiminto on kiinnitetty täydelliseen commit-SHA-arvoon, ja perässä on versio kommentissa. Tarkista jokainen kiinnitys itse. Komento tulostaa commit-arvon, johon tunniste osoittaa:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Kohdassa `actions/checkout` osoitteessa `v7.0.1` se tulostaa `3d3c42e5aac5ba805825da76410c181273ba90b1`, mallien arvon.

## Käyttöönottotyönkulun toiminta

`deploy-hosted-agent.yml` suoritetaan, kun agenttia, savutestitapauksia tai työnkulkua muuttava päivitys lähetetään `main` tai käynnistetään pyynnöstä. Ylätason `permissions` ovat tyhjiä. Kukin työ pyytää vain tarvitsemansa käyttöoikeudet, ja vain kaksi käyttöönottotyötä saa `id-token: write`.

### Koosta ja testaa

`build-test` ei pääse Azureen. Se asentaa agentin riippuvuudet, suorittaa sen yksikkötestit (ja epäonnistuu, jos testejä ei ole, sillä putki ilman testejä ei valvo mitään), validoi `smoke-cases.json` komennolla `jq`ja suorittaa sitten `azd ai agent doctor --local-only` paikkamerkkien arvoilla.

### Ota käyttöön staging-ympäristöön

`deploy-staging` suoritetaan `staging` ympäristössä, yksi kerrallaan (`cancel-in-progress: false`, joten uudempi suoritus odottaa eikä keskeytä käyttöönottoa puolivälissä). Se kirjautuu sisään OIDC:llä ja tekee sitten seuraavaa:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` suoritetaan uudessa suoritusympäristössä, joten työnkulku määrittää kaikki arvot, joita agentin `azure.yaml` tarvitsee: vuokraajan, projektin päätepisteen ja tunnuksen, mallin käyttöönoton sekä vektorisäilön. Työnkulku kirjoittaa `show` tulosteen tiedostoon kohdassa `$RUNNER_TEMP` ja tulostaa vain version ja tilan. Tilan on oltava `active`. Sen jälkeen savutestitapaukset suoritetaan juuri tätä versiota vasten.

Ennen käyttöönottoa työnkulku varmistaa, että `azure.yaml` on lueteltu agentin `.agentignore`-määrityksessä. azd paketoi `azure.yaml` koodin mukaan, ellet sulje sitä pois, ja tuotantotyö muokkaa tiedostoa `azure.yaml` suoritusympäristön työtilassa. Ilman poissulkemista reititysmuutos muuttaisi pakettia ja loisi uuden version.

### Siirrä tuotantoon

`promote-production` odottaa hyväksyjää. Hyväksyjä voi hyväksyä muutoksen tunteja päivityksen jälkeen, joten työ aloittaa tarkistuksella: jos `main` on uudempi commit kuin tässä suorituksessa koostettu commit, työ pysähtyy. Hyväksy sen sijaan uudempi suoritus. Sen jälkeen:

1. **Selvitä, mitä versiota tuotanto palvelee nyt.** Uudessa suoritusympäristössä agentilla ei ole azd-tilaa, joten työ kysyy Foundry REST -rajapinnasta, mitä versiota päätepiste palvelee. 404 tarkoittaa, että kyseessä on ensimmäinen julkaisu.
2. **Kiinnitä tuotanto tähän versioon.** Päätepiste seuraa uusinta versiota, ellei version valitsin muuta tätä, ja `azd deploy` käyttää valitsinta tiedostossa `azure.yaml`. Siksi työ kirjoittaa nykyiselle versiolle 100 prosentin säännön tiedostoon `azure.yaml`, suorittaa sitten komennon `azd ai agent endpoint update "$SERVICE" --force --no-prompt` ja tarkistaa tuloksen komennolla `azd ai agent endpoint show "$SERVICE" -o json`. Uutta versiota ei luoda.
3. **Ota ehdokas käyttöön.** `azd deploy --no-prompt` luo uuden version. Tuotanto palvelee edelleen kiinnitettyä versiota.
4. **Testaa ehdokas savutestillä** versioon kiinnitetyssä istunnossa. Kiinnitetty istunto pysyy ehdokkaassa laskennan aikana. Joutilaisuusajan aikakatkaisun jälkeen (oletusarvoisesti 15 minuuttia) se jatkaa päätepisteen versiolla.
5. **Siirrä tuotantoon.** Kirjoita ehdokkaalle 100 prosentin sääntö ja suorita komento `endpoint update` uudelleen.
6. **Varmista.** Uuden pyynnön ilman istuntoa on tultava käyttöön otetusta versiosta. Vastaus ilmoittaa version kentässä `agent_reference.version`.
7. **Testaa uudelleen samalla tavalla kuin asiakkaat näkevät sen**, ilman versiota.
8. **Palauta virhetilanteessa.** Jos jokin käyttöönottovaihe epäonnistuu siirron jälkeen, työ kiinnittää aiemman version uudelleen. Se ei koskaan poista ehdokasta. Katso [rollback.md](rollback.md).

Kolme yksityiskohtaa ovat tärkeitä, ja tämän oppitunnin toisto vahvisti ne kaikki:

- Valitsin on kirjaimellinen. azd ei laajenna arvoa `${VAR}` tiedoston `agentEndpoint`sisällä, joten työ muokkaa tiedostoa suoritusympäristön työtilassa. Muutosta ei koskaan commitoida.
- Valitsin hyväksyy yhden säännön 100 prosentin osuudella. Kahden säännön jako hylättiin HTTP 400 -virheellä, joten mallit ohjaavat kaiken liikenteen yhteen versioon.
- Ensimmäistä julkaisua ei voi asettaa portin taakse. Kiinnitettävää ei ole, ja oletusvalitsin palvelee uusinta versiota. Hyväksyntä ja staging-ympäristön savutesti suojaavat sitä silti.

## Vaihe 6: Aseta arviointi vetopyyntyjen portiksi

`evaluate-agent.yml` sisältää kaksi työtä.

**`offline-checks`** suoritetaan jokaiselle vetopyynnölle, myös haarukoista tuleville. Se suorittaa agentin testit, validoi savutestitapaukset, tarkistaa, että arviointimäärityksessä on yksi agenttikohde ja vähintään yksi arvioija, ja epäonnistuu, jos tietojoukko on tyhjä, sisältää rivin ilman kenttää `query`tai sisältää enemmän kuin `MAX_ROWS` riviä. Se ei kuluta tokeneita.

**`live-eval`** suoritetaan vain, kun kaikki seuraavat ehdot täyttyvät: tietovaraston muuttuja `AGENT_EVAL_ENABLED` on `true`, vetopyyntö tulee samasta tietovarastosta, se ei ole luonnos eikä tekijä ole Dependabot. Haarukoiden ja Dependabotin vetopyynnöt eivät saa salaisuuksia eivätkä OIDC-tunnusta, joten ne eivät koskaan pääse tähän työhön. Työ:

1. Ottaa vetopyynnön koodin käyttöön **väliaikaisena agenttina** nimeltä `<agent>-pr<number>-<run id>`, antamalla palvelulle uuden nimen suoritusympäristön kopiossa tiedostosta `azure.yaml`. Kukin vetopyyntö testaa omaa koodiaan eikä koskaan koske varsinaiseen agenttiin.
2. Suorittaa väliaikaisen agentin savutestit. Viisi edullista pyyntöä varmistaa käyttöönoton toimivuuden ennen kuin arviointi kuluttaa arvioijan tokeneita.
3. Rekisteröi arvioinnin suorituskohtaisella yksilöllisellä nimellä, käynnistää sen ja odottaa:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Luo **todisteaineisto-** artefaktin komennolla `evals/evidence.jq`, kirjoittaa yhteenvedon työn tulosteisiin ja epäonnistuu tarkistuksessa, jos portti epäonnistui.
5. Poistaa arvioinnin ja väliaikaisen agentin aina, myös epäonnistumisen tai peruutuksen yhteydessä:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Hyväksymisprosentin toiminta

`--fail-on "pass-rate=0.8"` jakaa hyväksyttyjen rivien määrän kaikkien rivien määrällä. Epäonnistuneet, virheelliset ja ohitetut rivit lasketaan kaikki suorituksen tappioksi, joten yksi rikkinäinen rivi vaikuttaa yhtä paljon kuin yksi väärä vastaus.

Tiedostossa `evals/azure.eval.yaml` käytetään sisäänrakennettua `builtin.relevance` arvioijaa, joka pisteyttää jokaisen vastauksen asteikolla 1–5. Rivi hyväksytään, kun sen pistemäärä saavuttaa arvioijan kynnysarvon, joka on 3, ellet aseta arvoa `initializationParameters.threshold`. Toisto vahvisti, että arvioijakohtaista kynnysarvoa noudatetaan. Arviointimalli tulee kohteesta `MODEL_DEPLOYMENT`, joten ajo ei tarvitse muuta käyttöönottoa.

Toistossa kaksi yksityiskohtaa veivät aikaa:

- **Yhdistä vastaus kenttään `{{sample.output_text}}`.** Oletusmääritys lähettää arvon `sample.output_items`, mikä aiheuttaa virheen riveillä, joilla agentti kutsui isännöityä MCP-työkalua. Virheelliset rivit lasketaan hyväksymisprosenttia vastaan.
- **Käytä ensimmäisellä ajokerralla arvioinnin nimeä, älä sen tunnusta.** `azd ai eval run start` vaatii kentän `--eval <name>` ja `--path`. Uuden suoritusympäristön `create` luo aina uuden arviointiryhmän, minkä vuoksi jokainen suoritus saa oman nimensä ja poistaa ryhmän.

<a id="exit-codes"></a>

### Palautuskoodit

Learnin mukaan komento palauttaa arvon 1 sekä laatupoikkeamasta että toiminnallisesta virheestä. Toistossa azd 1.40.2 yhdessä version `azure.ai.evaluations` 1.0.0-beta.2 kanssa palautti arvon **2** laatupoikkeamasta ja arvon **1** toiminnallisesta virheestä. Työnkulku käsittelee minkä tahansa nollasta poikkeavan palautuskoodin virheenä, joten se ei ole riippuvainen erosta. Tee samoin omissa skripteissäsi.

### Mitä todisteaineisto sisältää

Raakavienti sisältää agentin täydelliset vastaukset, raporttilinkin ja käyttäjänimen, joten työnkulku ei koskaan lataa sitä palvelimeen. `evals/evidence.jq` kopioi vain sallitut tiedot: portin asetukset, ajon tilan ja määrät, tunnusten käytön sekä kunkin rivin kyselyn, agentin version, arvioijan, pisteet, kynnysarvon, luokituksen ja tuomarin perustelun, joka on katkaistu 300 merkkiin. Perustelu voi lainata muutaman sanan vastauksesta, joten käsittele artefaktia arkaluonteisena. Sitä säilytetään 14 päivää. Raakatiedostot poistetaan puhdistusvaiheessa.

### Suorita portti itse

Ennen kuin luotat CI:hin, suorita portti käyttöön otettua agenttiasi vasten. `evals/azure.eval.yaml` kohteita `dev-onboarding`.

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

Ota `<run-id>` komennon `run start` tulosteesta. Välitä portin poistumiskoodi komennolle `--arg gate_exit`. `export.json` sisältää täydelliset vastaukset ja raporttilinkin, joten se ohitetaan gitissä. Poista se, kun olet valmis. Korvaa PowerShellissä `"$FOUNDRY_PROJECT_ENDPOINT"` arvolla `$env:FOUNDRY_PROJECT_ENDPOINT` ja käytä komentoa `cd lesson-13-agent-cicd\evals`.

### Vaihtoehdot (Beta)

Learn kuvaa myös `microsoft/ai-agent-evals` GitHub Actionin (`v3-beta`), joka ottaa agenttitunnukset `name:version`. Se on **Beta**, se on muuttuva tunniste, eikä tässä oppitunnissa suoritettu sitä. Jos otat sen käyttöön, kiinnitä se tarkistettuun commitiin kuten kaikki muutkin tässä käytetyt toiminnot.

### Huomautus Evals API:sta

OpenAI Python SDK tulostaa ilmoituksen, jonka mukaan OpenAI-alustan Evals API on vanhentunut ja suljetaan 30. marraskuuta 2026. Tämän oppitunnin arviointiajot onnistuivat silti 10. joulukuuta 2026, eivätkä tuolloin tarkistetut Learn-sivut `azd ai eval` ja GitHub Actionista mainitse vanhentumisesta. Tässä oppitunnissa käytetään `azd ai eval`, jota Learn dokumentoi putkia varten. Lue Learn-sivut uudelleen kohdassa [Lähteet](#sources) ennen kuin rakennat sen varaan, ja seuraa mahdollisia muutoksia.

## Haarojen suojaus

Suojaa `main` kohdassa **Asetukset** > **Haarat** (tai sääntöjoukolla):

- Edellytä yhdistämistä edeltävää pull requestia ja Code Owners -hyväksyntää. Lisää `CODEOWNERS` merkintä kohteelle `.github/workflows/` jotta työnkulun muutokset edellyttävät putkesta vastaavien henkilöiden tarkistusta.
- Edellytä tilatarkistuksia **Offline-tarkistukset** ja **Pull requestin agentin arviointi**.
- Edellytä, että haarat ovat ajan tasalla ennen yhdistämistä.
- Estä pakotetut pushit ja poistot.

Pakollinen työ, joka on **ohitettu** ilmoittaa tilaksi `Success` eikä estä yhdistämistä. Näin haarautuneiden repositorioiden pull requestit, luonnos-pull requestit ja määrittämätön `AGENT_EVAL_ENABLED` pääsevät elävän portin läpi. Haarautuneiden repositorioiden muutosten kohdalla tarkista muutos ja siirrä haara sitten omaan repositorioosi, jotta pull request tulee samasta repositoriosta ja portti suoritetaan. Käsittele puuttuvaa `AGENT_EVAL_ENABLED` pois käytöstä olevana porttina, älä läpäistynä.

## Kustannusten hallinta

| Keino | Miten malleissa käytetään |
| --- | --- |
| Polkusuodattimet | Molemmat työnkulut suoritetaan vain, kun agentti, arviointi, savutestitapaukset tai työnkulkutiedosto muuttuvat. |
| Samanaikaisuus | Arviointi peruuttaa saman pull requestin vanhemman ajon. Käyttöönottotyöt sen sijaan jonottavat, joten käyttöönottoa ei koskaan katkaista kesken. |
| Ohitussäännöt | Luonnos-pull requestit, haarautuneiden repositorioiden pull requestit ja Dependabot-pull requestit eivät koskaan käynnistä elävää työtä. |
| Kytkin | Elävä työ pysyy pois käytöstä, kunnes `AGENT_EVAL_ENABLED` on `true`. |
| Rivikatto | `MAX_ROWS` (25) epäonnistuttaa offline-työn ennen tunnusten kulumista. |
| Pienet tietojoukot | Viiden rivin arviointi käytti noin 10–12 tuhatta tuomaritunnusta ja kesti 50–75 sekuntia. |

Tuomarikutsut kuluttavat käyttöönoton minuutissa sallittujen tunnusten kiintiötä, joten kaksi samanaikaisesti arvioitavaa pull requestia voi saada pienessä käyttöönotossa HTTP 429 -virheen. Käytä siinä tapauksessa CI:lle erillistä käyttöönottoa. Jos suoritusympäristö kaatuu ennen puhdistusvaihetta, väliaikainen agentti ja arviointi jäävät jäljelle. Siivoa silloin tällöin jäänteet: agenttien nimet ovat `<agent>-pr<number>-<run id>`, arviointien nimet `pr<number>-<run id>-<attempt>`. Arvioinnin poistaminen ei poista sen lukemaa tietojoukkoa: tämän oppitunnin komentojen suorittamisen jälkeen tietojoukot, joiden nimet olivat `eval-data-<timestamp>` ja joiden rivit täsmäsivät `evals/dataset.jsonl` jäivät projektiin, joten siivoa myös ne (katso [Siivous](#clean-up)). Älä suorita pull request -portteja uudelleen aikataulun mukaan. Tuotannon jatkuva arviointi on [Oppitunti 12](../lesson-12-production-monitoring/README.md).

## Palautus

`rollback.md` on toimintaohje. Lyhyesti: palautus on reititysmuutos, ei uusi käyttöönotto. Kiinnitä päätepiste viimeiseen toimivaan versioon komennolla `azd ai agent endpoint update`ja varmista sitten, mikä versio vastaa pyyntöihin. Älä kiirehdi poistamaan viallista versiota. Learn painottaa selvästi, ettei poistaminen ole palautus.

## Vahvista putken suojausta

| Käytäntö | Miksi |
| --- | --- |
| Kiinnitä jokainen toiminto täyteen commit-SHA-tunnukseen ja lisää versio perässä olevaan kommenttiin | Tunnisteet muuttuvat. Vaarantunut tunniste suoritetaan putkessasi käyttöoikeuksillasi. |
| Anna Dependabotin päivittää kiinnitykset | Katso alla oleva katkelma. Se päivittää SHA-tunnuksen ja kommentin yhdessä. |
| Ota käyttöön repositorion käytäntö, joka edellyttää toimintojen täyspitkiä commit-SHA-tunnuksia | Alusta hylkää tällöin kiinnittämättömän toiminnon sen sijaan, että se luottaisi tarkistukseen. |
| `permissions: {}` ylätasolla ja sitten työkohtaisesti | Työ ei saa mitään, mitä se ei pyydä. `id-token: write` näkyy vain töissä, jotka kirjautuvat Azureen. |
| `persist-credentials: false` uloskuittauksessa | Työn tunnusta ei jätetä uloskuittaukseen repositorioon. |
| Älä koskaan käytä `pull_request_target` pull requestin koodin kanssa | Se suoritetaan salaisuuksien käyttöoikeuksilla. Näissä malleissa käytetään `pull_request`. |
| Älä koskaan sijoita `${{ github.event.* }}` tekstiä kohteeseen `run:` | Epäluotettavista otsikoista ja haarojen nimistä voi tulla komentotulkin koodia. Välitä ne komennon kautta `env:`. |
| Älä tulosta `azd env get-values` tai raakaa `azd ai agent show` tulostetta | Ne sisältävät tunnuksia ja päätepisteitä. Tulosta vain tarvitsemasi kaksi kenttää. |
| Pidä tunnukset poissa vaiheiden `env:` lohkoista, joita et voi piilottaa | GitHub tulostaa vaiheen `env:` arvot lokin alkuun, joten malleissa ajotunnukset välitetään tiedostoina sijainnissa `$RUNNER_TEMP`. |
| Tarkista kohteen `.github/workflows/` muutokset Code Owners -omistajien kautta | Saman repositorion pull request voi muokata työnkulkua, joka saa Azure-käyttöoikeudet. Ympäristön `evaluation` hyväksyntä on toinen hallintakeino. |

Dependabot lukee vain työnkulkuja polun `.github/workflows/`alta, joten kopioi mallit ensin. Tallenna tämä tiedostoon `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Vianmääritys

| Oire | Syy | Korjaus |
| --- | --- | --- |
| `azure/login` epäonnistuu virheellä `AADSTS70021`, vastaavaa federatiivisen identiteetin tietuetta ei ole | Työn OIDC-aiheelle ei ole federatiivista tunnistetietoa. Työt, joissa käytetään `environment:` käyttävät ympäristöaihetta, eikä `azd pipeline config` luo niitä. | Lisää tunnistetieto kohteelle `repo:<owner>/<repo>:environment:<name>` ([vaihe 3](#add-the-environment-credentials)). |
| `azure/login` ei saa ID-tunnusta | Työltä puuttuu `id-token: write`. | Lisää käyttöoikeus vain kyseiseen työhön. |
| `azd deploy` tai `azd ai agent delete` epäonnistuu valtuutusvirheellä (yleensä HTTP 403) | Identiteetiltä puuttuu Foundry User- tai Contributor-rooli projektissa. | Määritä molemmat roolit projektin laajuudessa. |
| `azd ai agent show` epäonnistuu uudessa azd-ympäristössä | `show` lukee arvoja, jotka `azd deploy` kirjoittaa azd-ympäristöön, eikä uudessa suoritusympäristössä ole niitä vielä. | Suorita `show` komennon jälkeen `azd deploy` samassa työssä. `azd ai agent endpoint show` toimii uudessa ympäristössä. |
| `azd ai agent doctor` (ilman `--local-only`) epäonnistuu kohteessa **Palvelimella isännöidyt agentit ovat aktiivisia** | Agenttia ei ole vielä otettu käyttöön kyseisessä projektissa. | Suorita `azd deploy`. Putki käyttää vain `--local-only` ennen käyttöönottoa. |
| ”Pysäytä, jos uudempi commit on tullut” | Hyväksyit vanhemman ajon tai suoritit sen uudelleen. | Hyväksy uusin ajo. Palautus tehdään kiinnittämällä versio uudelleen, ei suorittamalla ajoa uudelleen ([rollback.md](rollback.md)). |
| Savutestitapaus epäonnistuu kohdassa `contains_any` | Kyseessä on joko todellinen regressio tai sanamuotojen muuttuminen. | Lue vastaus työn lokista, suorita sama tapaus kannettavallasi ([vaiheessa 2](#step-2-replay-the-smoke-cases))ja tavallisena pyyntönä, ja korjaa sitten ohjeita tai laajenna hyväksyttäviä sanoja. |
| Arvioinnissa on `errored` riviä | Oletusarvoinen vastauskenttien määritys aiheuttaa virheitä työkalukutsuriveillä. | Määritä kenttä `response` kenttään `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` epäonnistuu | Ensimmäisellä suorituskerralla tarvitaan arvioinnin nimi ja `--path`. | Välitä nimi työnkulun tapaan. |
| Porttivaihe päättyy koodiin 2 | Laatuvaatimus ei täyty (katso [Poistumiskoodit](#exit-codes)). | Lue työn yhteenvetotaulukko ja korjaa sitten agentti tai kynnysarvo. |
| `azd ai eval` varoittaa, ettei laajennuksen tilaa voitu lukea | `delete` suoritettiin azd-projektin ulkopuolella. Varoitus ei ole haitallinen. | Ohita se. Varmista, että arviointi on poistettu. |
| Arviointi saa HTTP 429 -virheen | Tuomarin käyttöönoton kiintiö on käytetty loppuun. | Odota ja suorita uudelleen, nosta kiintiötä tai käytä CI:lle erillistä käyttöönottoa. |
| ”Testejä ei/test_*.py”-virhe | Agentilla ei ole yksikkötestejä. | Lisää testejä. Testitön putki ei valvo mitään. |
| Jäljelle jääneiden agenttien nimet alkavat `<agent>-pr<number>-<run id>` | Puhdistusvaihetta ei suoritettu. | Poista ne Foundry-portaalissa. |

<a id="clean-up"></a>

## Siivous

Jos rakensit harjoitusta varten oikean putken, poista luomasi resurssit:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Ensimmäinen komento poistaa agentin, jonka `dev-onboarding` palvelu kohteessa `azure.yaml` kuvaa versioineen. Suorita se agentin kansiossa: azd etsii palvelun nimen kohteesta `azure.yaml`, joten agentin nimi, joka eroaa palvelun nimestä, hylätään. Lisää `--version <number>` yhden version poistamiseksi. `azd ai eval delete` poistaa arvioinnin ja sen ajot, mutta ei sen lukemaa tietojoukkoa. Tietojoukot, joiden nimet ovat `eval-data-<timestamp>` ja joiden rivit vastaavat sinun `evals/dataset.jsonl` jäävät projektiin, joten luettele ja poista myös ne. Tietojoukkokomennot tulevat erillisestä Beta- `azure.ai.dataset` laajennuksesta, ja [Oppitunti 9](../lesson-9-agent-optimizer/README.md#clean-up) kertoo, miten se asennetaan, mitä komentoja käytetään ja miksi tietojoukon rivit kannattaa tarkistaa ennen sen poistamista etuliitteen perusteella. Poista sitten ympäristöt kohdasta **Asetukset** > **Ympäristöt** ja `AGENT_EVAL_ENABLED` muuttuja sekä poista kopioidut työnkulut. Sovellusrekisteröinnin poistaminen poistaa sen federatiiviset tunnistetiedot.

<a id="what-is-validated"></a>

## Vahvistetut asiat

Tarkistettu 10. joulukuuta 2026 versioilla azd 1.40.2, `azure.ai.agents` 1.3.1 ja `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Suorita käytännössä** käyttämällä väliaikaista Microsoft Foundry -projektia ja suorittamalla työnkulkujen komennot käsin kehittäjän tunnuksella:

- Oppitunnin 4 `azure.yaml` käyttöönotto väliaikaiseen kansioon komennolla `azd ai agent init --template`ja sitten `azd deploy --no-prompt`.
- Viisi savutestitapausta (5/5 läpäisi), sekä suorituskomentosarjalla polussa [Vaihe 2](#step-2-replay-the-smoke-cases) että tavallisena pyyntönä polussa [`rollback.md`](rollback.md), bashissa ja PowerShellissä.
- Päätepisteen kiinnittäminen versioon, uuden version käyttöönotto, sen ylentäminen, palvellun version tarkistaminen komennolla `agent_reference.version`, palauttaminen ja `azd ai agent delete --version`.
- Muutos `.agentignore` : Oppitunnin 4 omassa `.agentignore`, `azd package` lisää `azure.yaml` koodipakettiin. Kun `azure.yaml` oli poissuljettu, versionvalitsimen muuttaminen ja komennon suorittaminen `azd deploy --no-prompt` uudelleen ei luonut uutta versiota.
- Arviointiportti: `create`, `run start`, `run show --wait --fail-on`, `run output export`ja `delete`, mukaan lukien näyttösuodatin, arvioijakohtainen kynnysarvo ja poistumiskoodit.
- Pull request -kohtainen väliaikaisen agentin työnkulku puhdistuksineen.
- `azd ai agent doctor --local-only` (7 läpäisi, 0 epäonnistui, 8 ohitettiin).

**Tarkistettu offline-tilassa:** `tests/test_agent_cicd.py` jäsentää molemmat työnkulut ja tarkistaa kiinnitykset, käyttöoikeudet, käynnistimet, savutestit, arviointitiedostot, todisteiden suodattimen sekä tämän README-tiedoston komennot ja liput. `actionlint` ShellCheck 1.7.12 ei ilmoittanut ongelmista kummankaan mallin kohdalla.

**Ei suoritettu:**

- GitHubin isännöimässä työnkulun suorituksessa, joten ympäristön hyväksyntöjä, OIDC-kirjautumista suorittajalta, samanaikaisuuden toimintaa työn odottaessa hyväksyntää eikä artefaktien latausta ole testattu.
- `azd pipeline config` ja `az ad app federated-credential create`. Niiden kuvaukset ovat peräisin ohjetekstistä ja azd-lähdekoodista.
- Se `microsoft/ai-agent-evals` toiminto.
- Azure-roolien vähimmäisjoukko. Toistossa käytettiin kehittäjän identiteettiä.
- Poistaako agentin poistaminen myös sen Entra-agentti-identiteetin.
- Erilliset staging- ja tuotantoprojektit. Toistossa käytettiin yhtä projektia molemmille vaiheille.

<a id="sources"></a>

## Lähteet

- [CI:n määrittäminen/CD:n määrittäminen isännöidyille agenteille Azure Developer CLI:n avulla](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (esiversio)
- [CI:n määrittäminen/CD:n määrittäminen isännöidylle agentille](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Arvioinnin suorittaminen GitHub Actionissa](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (esiversio)
- [Agenttien arviointien suorittaminen azd CLI:llä](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (esiversio)
- [Microsoft Foundryn arviointilaajennuksen yleiskatsaus](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Isännöityjen agenttien julkaiseminen tuotantoon Azure Developer CLI:n avulla](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Isännöityjen agenttien hallinta](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Agentin kehityksen elinkaari Microsoft Foundryssa](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Isännöidyt agentit Foundry Agent Servicessä](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Mallien käytöstäpoiston aikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Azureen todentautuminen GitHub Actionsista OpenID Connectin avulla](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Tutustu Azure Developer CLI:n CI-tukeen/CD-putket](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2:n julkaisutiedot](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Tietoja OpenID Connectin tietoturvan vahvistamisesta](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Käyttöönottoympäristöjen hallinta](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Suojatun käytön viiteopas](https://docs.github.com/en/actions/reference/security/secure-use)
- [Toimintojen pitäminen ajan tasalla Dependabotin avulla](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Ehtojen käyttäminen töiden suorituksen hallintaan](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) ja [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Seuraavat vaiheet

- Seuraa agenttia julkaisun jälkeen: [Oppitunti 12: tuotannon valvonta](../lesson-12-production-monitoring/README.md).
- Paranna agenttia sen jäljistä ennen seuraavaa julkaisua: [Oppitunti 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Suorita agentille ajastettuja tehtäviä: [Oppitunti 10: rutiinit](../lesson-10-routines/README.md).
- Anna agentille muisti ja taidot: [Oppitunti 14: muisti ja taidot](../lesson-14-memory-and-skills/README.md).
- Tutustu uudelleen itse käyttöönottoon: [Oppitunti 4](../lesson-4-agentdeployment/README.md) ja [Oppitunti 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->