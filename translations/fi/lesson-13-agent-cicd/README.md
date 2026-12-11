# Oppitunti 13: Agenttien toimitus CI/CD:n avulla/CD

Oppitunneilla 4 ja 5 otit Developer Onboarding -agentin käyttöön käsin komennolla `azd deploy`. Se toimii ensimmäisessä julkaisussa. Kymmenennellä kerralla se ei enää toimi: kukaan ei muista, mikä versio on käytössä, tarkistuksia ei ajeta uudelleen, ja huono kehotemuutos tavoittaa käyttäjät ennen kuin kukaan ehtii lukea sitä.

Tässä oppitunnissa rakennat saman agentin ympärille putken. Jokainen pull request arvioidaan. Jokainen yhdistäminen rakentaa, testaa ja ottaa käyttöön staging-ympäristöön, suorittaa savutestin ja siirtää tuotantoon vasta, kun joku on hyväksynyt sen. Saat käyttöösi kaksi suoraan kopioitavaa GitHub Actions -työnkulkua, savutestitiedoston, jonka voit toistaa kannettavallasi, pienen arvioinnin sekä palautusohjeen.

> **Tila:** tarkistettu 10. joulukuuta 2026. Komento `azd ai eval` komento (laajennus `azure.ai.evaluations` 1.0.0-beta.2) ja `microsoft/ai-agent-evals` GitHub Action ovat **betavaiheessa**, ja Learnin CI/CD-ohjeiden osat isännöidyille agenteille on merkitty **(esikatseluksi)**. Komennot ja tulosteet voivat muuttua. Learn-sivut on lueteltu kohdassa [Lähteet](#sources).

> **Mikä on validoitu:** kohdan `tests/test_agent_cicd.py` ja `actionlint` offline-testit tarkistavat molemmat työnkulkumallit. Työnkulkujen suorittamat komennot toistettiin käsin väliaikaisessa Microsoft Foundry -projektissa azd 1.40.2:lla ja `azure.ai.agents` 1.3.1. **GitHubissa isännöityä työnkulkua ei ajettu, eikä `azd pipeline config` ajettu.** Koko luettelo on kohdassa [Mikä on validoitu](#what-is-validated).

## Oppimistavoitteet

Tämän oppitunnin jälkeen osaat:

- Selittää, miten agentin toimitus eroaa tavallisen sovelluksen toimituksesta.
- Määrittää salasanattoman GitHubin ja Azuren välisen kirjautumisen (OIDC)ja tietää tarkalleen, mitä `azd pipeline config` luo.
- Estää pull requestin etenemisen, ellei arvioinnin läpäisyprosentti täyty, käyttämällä `azd ai eval`.
- Ottaa käyttöön staging-ympäristöön, suorittaa savutestit ja siirtää tuotantoon hyväksynnän jälkeen lähettämättä liikennettä testaamattomaan versioon.
- Palauttaa aiemman version osoittamalla päätepisteen tunnetusti toimivaan versioon.
- Pitää putken edullisena, turvallisena haarukoiden pull requesteille ja suojattuna toimitusketjuhyökkäyksiltä.

## Edellytykset

| Tarvitset | Miksi |
| --- | --- |
| Oppitunnin 4 isännöidyn agentin, joka on otettu käyttöön vähintään kerran | Putki ottaa käyttöön `lesson-4-agentdeployment/hosted-agent`. |
| [Oppitunnin 3](../lesson-3-agent-evals/README.md) (arvioinnit) | Portti hyödyntää arvioijien tuomaripisteytyksen ideaa. |
| GitHub-tietovaraston, jonka hallintaan sinulla on oikeudet, sekä ympäristöt | Ympäristöihin tallennetaan hyväksynnät ja vaihekohtaiset muuttujat. GitHubin Free-tilauksella ympäristöt ovat käytettävissä vain julkisissa tietovarastoissa. |
| Azure Developer CLI (`azd`) 1.40.2 tai uudempi | Malleissa käytetään kiinteästi versiota 1.40.2. |
| Laajennus `azure.ai.agents` laajennus (1.3.1) | Asenna se komennolla `azd extension install azure.ai.agents --version 1.3.1`. |
| Laajennus `azure.ai.evaluations` laajennus (**betaversio**, 1.0.0-beta.2) | Asenna se komennolla `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Laajennus `microsoft.foundry` paketti ei sisällä sitä, joten asenna se erikseen. |
| Python 3.13 | Oppitunnin 4 agentin testit ajetaan CI:ssä versiolla 3.13. |
| GitHub CLI (`gh`) | Asettaa muuttujat ja tarkistaa toimintojen versiolukitukset. |
| `jq` sekä `yq` (valinnainen) | Toista työnkulun vaiheet koneellasi. Malleissa käytetään GitHubin isännöimillä suorittimilla jo olevia kopioita. |
| Oikeus luoda Microsoft Entra -sovellusrekisteröinti ja määrittää rooleja Foundry-projektiin | OIDC tarvitsee putkea varten identiteetin. Pyydä apua järjestelmänvalvojalta, jos et pysty luomaan sitä. |

Mallit lukevat mallin käyttöönoton nimen muuttujasta `MODEL_DEPLOYMENT` ja kurssilla käytetään `gpt-5.1` keskusteluihin ja arvioinnin tuomarimallina. Mallit poistuvat käytöstä julkaistun aikataulun mukaisesti, joten tarkista [mallien käytöstäpoiston aikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) ennen kuin valitset käyttöönoton kuukausia käytössä olevaa putkea varten.

## Miten agentin toimitus eroaa sovelluksen toimituksesta

Agenttiputkessa on samat vaiheet kuin missä tahansa muussa: koonti, testaus, käyttöönotto ja julkaisu. Erona on se, mitä kukin vaihe voi luvata.

| Huomioitava asia | Tavallinen sovellusputki | Agenttiputki |
| --- | --- | --- |
| Mitä läpäisty testi tarkoittaa | Sama syöte, sama tuloste. Varmistat yhtäsuuruuden. | Sama kehote tuottaa joka kerta erilaisen sanamuodon. **Savutestitapaukset** käyttävät väljiä, kirjainkoosta riippumattomia osamerkkijonoja sen varmistamiseen, että agentti toimii ja pysyy tehtävässään. Arviointi **arviointi** mittaa laatua: tuomarimalli arvioi vastauksia aineistolla, ja portti perustuu läpäisyprosenttiin, ei siihen, että "kaikki on vihreänä". |
| Mikä muuttuu ilman koodin yhdistämistä | Tuskin mikään: riippuvuudet on lukittu. | Mallin käyttöönoton (versiot poistuvat käytöstä, kiintiöt muuttuvat), samoin työkalujen päätepisteet ja vektoritietovaraston sisältö. Sama koodin yhdistäminen voi toimia ensi viikolla eri tavalla, joten suorita tarkistuksia myös aikataulutetusti ([Oppitunti 12](../lesson-12-production-monitoring/README.md)). |
| Käyttöönotto ja julkaisu | Käyttöönotto on julkaisu. | `azd deploy` luo uuden muuttumattoman agentin **version**. Agentin päätepiste palvelee uusinta versiota, ellet kiinnitä sitä tiettyyn versioon. Julkaisu on reititysmuutos, joten kiinnitä ensin tuotantoversion reititys. |
| Palautus | Ota vanha koontiversio uudelleen käyttöön. | Osoita päätepiste vanhempaan versioon. Versiot säilyvät, kunnes poistat ne, eikä versionumeroita käytetä koskaan uudelleen. |
| Identiteetit | Yksi käyttöönottoidentiteetti. | Putken identiteetti tekee käyttöönoton. Kunkin agentin oma identiteetti kutsuu malleja ja työkaluja suorituksen aikana. Anna jokaiselle vain sen tarvitsemat roolit. |
| Ympäristöt | Usein yksi sovellus, jossa on useita paikkoja. | Learn suosittelee yhtä Foundry-projektia ympäristöä kohti. |
| Testiajon kustannus | Suorittimen minuutit. | Myös mallien tokenit. Tämän oppitunnin toistossa viisirivinen arviointi käytti noin 10 000–12 000 tuomaritokenia ja kesti noin minuutin. |

## Tämän oppitunnin sisältö

| Polku | Sisältö |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push kohteeseen `main`: koonti ja testaus, käyttöönotto staging-ympäristöön, savutesti ja sitten siirto tuotantoon hyväksynnän jälkeen. |
| `workflows/evaluate-agent.yml` | Pull request -portti: kaikille suoritettavat offline-tarkistukset ja saman tietovaraston pull requesteille suoritettava reaaliaikainen arviointi. |
| `smoke-cases.json` | Viisi toistettavaa savutestitapausta kurssin savutestityönkulun käyttämässä muodossa. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Arvioinnin määritelmä ja sen viisirivinen aineisto. |
| `evals/evidence.jq` | Rakentaa näyttöaineiston sallittujen tiedostojen luettelosta, joten agentin vastaukset eivät koskaan poistu ajosta. |
| `rollback.md` | Palautusohje. |

Työnkulut ovat tässä kansiossa, eivät kohteessa `.github/workflows/`, joten ne eivät koskaan käynnisty kurssin tietovarastossa. Kopioi ne omaan tietovarastoosi, jotta voit käyttää niitä ([vaiheessa 5](#step-5-copy-and-adapt-the-templates)).

## Putki yhdellä silmäyksellä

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
| Yksikkötestit | `build-test`, `offline-checks` | mikä tahansa agentin testi epäonnistuu tai agentilla ei ole testejä. |
| `azd ai agent doctor --local-only` | `build-test` | projektin määritys tai paketointitiedostot ovat virheellisiä. Azureen ei kirjauduta. |
| Savutestitapaukset | `deploy-staging`, `promote-production` | käyttöönotettu versio ei vastaa tai poikkeaa tehtävästään. |
| Arvioinnin läpäisyprosentti | `live-eval` | alle 80 prosenttia riveistä läpäisee. |
| Ympäristön hyväksyntä | `evaluation`, `production` | vaadittu tarkastaja ei ole hyväksynyt. |
| Palveltavan version tarkistus | `promote-production` | päätepiste ei palvele juuri siirtämääsi versiota. |

## Vaihe 1: Suorita tarkistukset omalla koneellasi

Suorita samat komennot kuin `build-test` työ, jotta punainen putki ei tule yllätyksenä.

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

Suorita sitten projektin offline-tarkistus. Se ei vaadi kirjautumista: Foundry-projektin tilalla käytetään paikkamerkkien arvoja.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Komento palauttaa arvon 0, kun vähintään yksi tarkistus läpäisi eikä yksikään epäonnistunut, arvon 1, jos jokin tarkistus epäonnistui, ja arvon 2, jos kaikki tarkistukset ohitettiin. `azd env new` asettaa uuden ympäristön oletukseksi, joten kun olet valmis, poista kansio `.azure/offline` ja suorita komento `azd env select <your-environment>` palataksesi omaan ympäristöösi.

## Vaihe 2: Toista savutestitapaukset

`smoke-cases.json` on rakenteeltaan samanlainen kuin kurssin savutestityönkulun käyttämä tiedosto. Jokainen tapaus lähettää kehotteen agentin Responses-päätepisteeseen ja tarkistaa vastauksen:

| Tarkistus | Merkitys |
| --- | --- |
| `status` | HTTP-tilan on vastattava odotettua. |
| `contains_any` | Vähintään yhden sanoista on esiinnyttävä. |
| `contains_all` | Jokaisen sanan on esiinnyttävä. |
| `contains_none` | Yksikään sanoista ei saa esiintyä. |

Vastaavuuden tarkistus ei huomioi kirjainkokoa, joten se sietää agentin erilaiset sanamuodot vastauksessa. `save_response_id_as` ja `use_previous_response_id` ketjuttavat kaksi vuoroa, kuten `threading-turn-2` tarkistaa, että agentti muistaa, mitä sanoit.

Pidä savutestitapaukset vähäisinä ja edullisina. Ne osoittavat, että agentti toimii ja pysyy tehtävässään. Arviointi mittaa laatua.

Putki suorittaa nämä tapaukset toiminnolla `JFolberth/ai-smoketest` . Voit suorittaa saman ajuriskriptin, joka on kiinnitetty samaan commit-versioon, myös kannettavallasi. Ota ensin agentti käyttöön ja lue sen luoman version tunniste:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Komennon `show` tulosteessa on tunnisteita, joten lue vain tarvitsemasi kentät: `name`, `version` ja `status`.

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

OpenID Connect (OIDC) antaa työnkulun vaihtaa lyhytikäisen GitHub-tunnuksen Azure-tunnukseen. Salasanaa ei tallenneta. Azure luottaa **federatiiviseen tunnistetietoon** joka määrittää, että tämän tietovaraston tämänaiheiset tunnukset voivat toimia tämän sovelluksen puolesta. Toiminto `azure/login` suorittaa vaihdon. `azd config set auth.useAzCliAuth true` saa sitten azd:n käyttämään samaa Azure CLI -istuntoa.

Voit luoda identiteetin kahdella tavalla:

| | `azd pipeline config` | Manuaalinen (portaali tai `az`) |
| --- | --- | --- |
| Työmäärä | Yksi vuorovaikutteinen komento. | Enemmän vaiheita. |
| Roolit | Määrittää oletuksena Contributor- ja User Access Administrator -roolit. `--principal-role` muuttaa rooleja. | Määrität Learnin luettelemat roolit: **Foundry User** ja **Contributor** Foundry-projektiin. |
| Federatiiviset tunnistetiedot | Vain haara- ja pull request -aiheet. | Yksi kutakin käyttämääsi aihetta kohti, myös ympäristöille. |
| Muuttujat | Kirjoittaa tietovaraston muuttujat. | Kirjoitat ne itse. |
| Soveltuu hyvin | hiekkalaatikkotilauksessa opetteluun. | Jaetuille ja tuotantotilauksille. |

### Komento `azd pipeline config` suorittaa

`azd pipeline config` vuorovaikutteisen toiminnon. Sitä ei voi suorittaa valitsimen `--no-prompt`kanssa, vaikka azd ottaisi CI:ssä itse käyttöön kehotteettoman tilan. Koska se muuttaa vuokraajaasi, tässä oppitunnissa sitä **ei** suoritettu. Alla oleva kuvaus perustuu komennon ohjeeseen ja azd 1.40.2:n lähdekoodiin.

```bash
azd pipeline config
```

Komento:

1. Luo tai käyttää uudelleen (`--principal-id`, `--principal-name`)Microsoft Entra -sovellusrekisteröinnin ja palvelun päänimen.
2. Määrittää sille roolit. Oletuksena se määrittää tilauksellesi Contributor- ja User Access Administrator -roolit, mikä on paljon enemmän kuin käyttöönoton putki tarvitsee.
3. Lisää federatiiviset tunnistetiedot, joiden myöntäjä on `https://token.actions.githubusercontent.com` ja kohdeyleisö `api://AzureADTokenExchange`. Aiheet ovat `repo:<owner>/<repo>:pull_request`, nykyinen haarasi ja `main`.
4. Asettaa tietovaraston **muuttujat**, eivätkä salaisuuksia: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` ja `AZURE_CLIENT_ID`. Nämä tunnisteet eivät ole tunnistetietoja. Salaisuudet tulevat vain kohteesta `pipeline.secrets` kohdassa `azure.yaml`.
5. Lisää aloitusmallin `.github/workflows/azure-dev.yml` jos tietovarastossasi ei ole sellaista. Mallia ei ole kiinnitetty versioon, ja siinä on ylimmän tason `id-token: write`, joten käytä sen sijaan tämän oppitunnin malleja.

Se ei **luo** GitHub-ympäristöille yhdistettyjä tunnistetietoja. Jos käytit vanhempaa azd-versiota ja Bicep- tai Terraform-parametrisi sisältävät lainausmerkkejä, kenoviivoja tai rivinvaihtoja, suorita komento uudelleen päivitettyäsi azd:n versioon 1.40.2, koska tässä julkaisussa muutettiin näiden arvojen tallennustapaa (katso julkaisutiedot kohdasta [Lähteet](#sources)).

Älä käytä `--auth-type client-credentials` tässä putkessa. Se luo pitkäikäisen salaisuuden, jota OIDC:n tarkoituksena on nimenomaan välttää.

### Lisää ympäristön tunnistetiedot

Työ, jossa määritetään `environment:` saa OIDC-subjektin `repo:<owner>/<repo>:environment:<name>`. Jokainen mallipohjien kolmesta ympäristöstä tarvitsee oman yhdistetyn tunnistetietonsa:

| Työ | Ympäristö | Subjekti |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Tallenna tämä nimellä `credential-production.json`, ja toista sitten kahdelle muulle niiden omilla nimillä ja subjekteilla. Tätä vaihetta ei suoritettu oppituntia varten:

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

Anna sitten tunnisteelle Learnin koodin käyttöönottoa varten listaamat roolit, **Foundry User** ja **Contributor**, kohde-Foundry-projektissa. Rajaa määritys projektiin, älä tilaukseen. Säilöön perustuvat käyttöönotot tarvitsevat Azure Container Registryssä lisärooleja. Käytä tuotantoon erillistä Foundry-projektia ja mielellään myös erillistä tunnistetta.

## Vaihe 4: Luo ympäristöt ja muuttujat

Luo ympäristöt kohdassa **Asetukset** > **Ympäristöt**:

| Ympäristö | Käytetään | Suojaus |
| --- | --- | --- |
| `evaluation` | Pull requestin live-arviointi | Pakolliset hyväksyjät. Saman repositorion pull requestissa voi muokata työnkulkutiedostoa, joten tämä hyväksyntä estää tarkistamattoman koodin pääsyn Azureen. |
| `staging` | Ota käyttöön staging-ympäristöön | Käyttöönottohaarat: `main` vain. |
| `production` | Ota käyttöön tuotantoon | Pakolliset hyväksyjät (enintään kuusi), **Estä omien muutosten hyväksyminen**, käyttöönottohaarat: `main` vain. |

Työn `environment:` määrittää, minkä ympäristön muuttujia ja salaisuuksia se lukee, ja ympäristön salaisuudet tulevat työn käyttöön vasta, kun sen hyväksynnät on saatu. Siksi mallipohjat lukevat Foundry-arvot kustakin ympäristöstä. Ainoa poikkeus on `AGENT_EVAL_ENABLED`: sen `live-eval` työn `if:` arvioidaan ennen kuin sen ympäristö tiedetään, joten kyseisen valinnan on oltava repositorion **muuttuja** .

Lisää nämä muuttujat **jokaiseen** ympäristöön ja käytä kunkin ympäristön omia arvoja. Käytä `gh variable set` tai asetussivua:

| Nimi | Arvo |
| --- | --- |
| `AZURE_CLIENT_ID` | Sovellusrekisteröinnin sovelluksen (asiakkaan) tunnus. |
| `AZURE_TENANT_ID` | Entra-vuokraajasi tunnus. |
| `AZURE_SUBSCRIPTION_ID` | Tilaus, jossa Foundry-projekti sijaitsee. |
| `AZURE_LOCATION` | Projektin alue, esimerkiksi `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Projektin Azure-resurssitunnus, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | projektin mallin käyttöönoton nimi, esimerkiksi `gpt-5.1`. |
| `VECTOR_STORE_ID` | vektorivarasto, josta Lesson 4 -agentti etsii. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Ota sitten live-arviointi käyttöön. Se on pois käytöstä, kunnes asetat tämän repositorion muuttujan:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Salaisuudet vai muuttujat?

| Arvo | Tallenna muodossa | Miksi |
| --- | --- | --- |
| Asiakas-, vuokraaja- ja tilaustunnukset | Muuttuja (tai ympäristön salaisuutena, jos organisaatiosi niin haluaa) | Ne yksilöivät tunnisteen. Ne eivät ole tunnistetietoja: yhdistetyn tunnistetiedon subjekti määrittää, kuka voi kirjautua sisään. Mallipohjat lukevat `secrets.X || vars.X`, joten kumpikin tapa käy. |
| Foundry-päätepiste, projektitunnus, mallin nimi | Muuttuja | Asetukset. |
| Salasanat, avaimet, asiakkaan salaisuudet | Ei mihinkään. | OIDC poistaa niiden tarpeen. Jos lisäät sellaisen, tallenna se ympäristön salaisuutena äläkä koskaan tulosta sitä. |

## Vaihe 5: Kopioi ja mukauta mallipohjat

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

Muuta nämä ennen kuin viet muutokset etärepositorioon:

| Kohta | Mitä |
| --- | --- |
| `env:` kunkin tiedoston alussa | `AGENT_DIR`, `SERVICE` (palvelun nimi tiedostossa `azure.yaml`), `SMOKE_CASES`, sekä lukitut versiot. |
| `paths:` suodattelee | Suodattimet eivät voi lukea `env`, joten muuta myös polut, jotka on kirjoitettu suoraan tiedostoihin. |
| `PASS_RATE`, `MAX_ROWS` | kynnyksen ja aineiston kokorajan tiedostossa `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` sekä oman aineistosi. |

Kaikki mallipohjien toiminnot on lukittu täydelliseen commit-SHA-tunnukseen, ja kommentissa on versionumero. Tarkista jokainen lukitus itse. Komento tulostaa commitin, johon tunniste osoittaa:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Komennolla `actions/checkout` versiossa `v7.0.1` tuloste on `3d3c42e5aac5ba805825da76410c181273ba90b1`, mallipohjissa käytetty arvo.

## Käyttöönottotyönkulun toiminta

`deploy-hosted-agent.yml` käynnistyy, kun tehdään push, joka muuttaa agenttia, savutestitapauksia tai työnkulkua, sekä pyynnöstä. Sen ylimmän tason `main` ovat tyhjiä. Kukin työ pyytää vain tarvitsemansa oikeudet, ja vain kaksi käyttöönottotyötä saa `permissions` . `id-token: write`.

### Koonti ja testaus

`build-test` ei pääse Azureen. Se asentaa agentin riippuvuudet ja suorittaa sen yksikkötestit (ja epäonnistuu, jos testejä ei ole, koska putki ilman testejä ei valvo mitään), tarkistaa `smoke-cases.json` komennolla `jq`, ja suorittaa sitten `azd ai agent doctor --local-only` paikkamerkkien arvoilla.

### Ota käyttöön staging-ympäristöön

`deploy-staging` suoritetaan `staging` ympäristössä, yksi kerrallaan (`cancel-in-progress: false`, joten uudempi suoritus odottaa sen sijaan, että keskeyttäisi käyttöönoton puolivälissä). Se kirjautuu sisään OIDC:llä ja tekee sitten seuraavaa:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` suoritetaan uudessa suoritusympäristössä, joten työnkulku asettaa kaikki agentin tarvitsemat arvot: `azure.yaml` tarvitsee: vuokraajan, projektin päätepisteen ja tunnuksen, mallin käyttöönoton sekä vektorivaraston. Työnkulku kirjoittaa `show` tulosteen tiedostoon hakemistossa `$RUNNER_TEMP` ja tulostaa vain version ja tilan. Tilan on oltava `active`. Sen jälkeen savutestitapaukset suoritetaan juuri kyseistä versiota vasten.

Ennen käyttöönottoa työnkulku varmistaa, että `azure.yaml` on lueteltu agentin `.agentignore`-tiedostossa. azd sisällyttää agentin koodin pakettiin, ellet sulje sitä pois, ja tuotantotyö muokkaa `azure.yaml` suoritusympäristön työtilassa. Ilman poissulkemista reititysmuutos muuttaisi pakettia ja loisi uuden version. `azure.yaml` .

### Ota käyttöön tuotantoon

`promote-production` odottaa hyväksyjää. Hyväksyjä voi hyväksyä muutoksen vasta tunteja pushin jälkeen, joten työ aloittaa tarkistuksella: jos `main` sisältää uudemman commitin kuin tämän suorituksen koontiin käytetty commit, työ pysähtyy. Hyväksy sen sijaan uudempi suoritus. Sen jälkeen:

1. **Selvitä, mitä versiota tuotanto käyttää nyt.** Uudessa suoritusympäristössä ei ole agentin azd-tilaa, joten työ kysyy Foundryn REST-rajapinnalta, mitä versiota päätepiste käyttää. 404 tarkoittaa, että kyseessä on ensimmäinen julkaisu.
2. **Lukitse tuotanto kyseiseen versioon.** Päätepiste käyttää uusinta versiota, ellei versionvalitsin määritä muuta, ja `azd deploy` asettaa valitsimen tiedostossa `azure.yaml`, joten työ kirjoittaa nykyiselle versiolle 100 prosentin säännön tiedostoon `azure.yaml`ja suorittaa sitten `azd ai agent endpoint update "$SERVICE" --force --no-prompt` sekä tarkistaa tuloksen komennolla `azd ai agent endpoint show "$SERVICE" -o json`. Uutta versiota ei luoda.
3. **Ota ehdokasversio käyttöön.** `azd deploy --no-prompt` luo uuden version. Tuotanto käyttää edelleen lukittua versiota.
4. **Testaa ehdokasversio savutesteillä** versiolukitussa istunnossa. Lukittu istunto käyttää ehdokasversiota laskennan aikana. Käyttämättömyysajan päätyttyä (oletusarvoisesti 15 minuutin kuluttua) se jatkaa päätepisteen versiolla.
5. **Ota käyttöön.** Kirjoita ehdokasversiolle 100 prosentin sääntö ja suorita `endpoint update` uudelleen.
6. **Varmista.** Uuden pyynnön ilman istuntoa on saatava vastaus käyttöön otetusta versiosta. Vastaus ilmoittaa sen kohdassa `agent_reference.version`.
7. **Testaa uudelleen niin kuin asiakkaat sen näkevät**, ilman versiota.
8. **Peruuta käyttöönotto virhetilanteessa.** Jos jokin vaihe käyttöönoton jälkeen epäonnistuu, työ lukitsee edellisen version uudelleen. Se ei koskaan poista ehdokasversiota. Katso [rollback.md](rollback.md).

Kolme yksityiskohtaa ovat tärkeitä, ja oppitunnin toistossa havaittiin ne kaikki:

- Valitsin on literaali. azd ei laajenna arvoa `${VAR}` tiedoston `agentEndpoint`, joten työ muokkaa tiedostoa suoritusympäristön työtilassa. Muutosta ei koskaan commitoida.
- Valitsin hyväksyy yhden säännön 100 prosentin osuudella. Kahden säännön jako hylättiin HTTP 400 -virheellä, joten mallipohjat ohjaavat kaiken liikenteen yhteen versioon.
- Ensimmäistä julkaisua ei voi rajata. Lukittavaa versiota ei ole, ja oletusvalitsin käyttää uusinta versiota. Hyväksyntä ja staging-ympäristön savutesti suojaavat sitä silti.

## Vaihe 6: Aseta pull requestien ehdoksi arviointi

`evaluate-agent.yml` sisältää kaksi työtä.

**`offline-checks`** suoritetaan jokaiselle pull requestille, myös forkista tuleville. Se suorittaa agentin testit, tarkistaa savutestitapaukset, varmistaa, että arvioinnin määrityksessä on yksi agenttikohde ja vähintään yksi arvioija, ja epäonnistuu, jos aineisto on tyhjä, sisältää rivin, jolta puuttuu `query`tai jossa on enemmän kuin `MAX_ROWS` riviä. Se ei käytä tokeneita.

**`live-eval`** suoritetaan vain, kun kaikki seuraavat ehdot täyttyvät: repositorion muuttuja `AGENT_EVAL_ENABLED` on `true`, pull request tulee samasta repositoriosta, se ei ole luonnos eikä tekijä ole Dependabot. Forkista tulevat ja Dependabotin pull requestit eivät saa salaisuuksia eivätkä OIDC-tunnusta, joten ne eivät koskaan pääse tähän työhön. Työ:

1. ottaa pull requestin koodin käyttöön **väliaikaisena agenttina** nimeltä `<agent>-pr<number>-<run id>`antamalla palvelulle uuden nimen suoritusympäristön kopiossa tiedostosta `azure.yaml`. Jokainen pull request testaa omaa koodiaan eikä koske koskaan varsinaiseen agenttiin.
2. Testaa väliaikaisen agentin savutesteillä. Viisi edullista pyyntöä varmistavat käyttöönoton toimivuuden ennen kuin arviointi kuluttaa arviointitokeneita.
3. Rekisteröi arvioinnin suoritukselle yksilöllisellä nimellä, käynnistää sen ja odottaa:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Luo **todisteaineisto** artefaktin komennolla `evals/evidence.jq`, kirjoittaa yhteenvetotaulukon työhön ja epäonnistuu, jos laadunvalvonta epäonnistui.
5. Poistaa aina, myös virheen tai peruutuksen jälkeen, arvioinnin ja väliaikaisen agentin:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Hyväksymisprosentin toiminta

`--fail-on "pass-rate=0.8"` jakaa hyväksyttyjen rivien määrän rivien kokonaismäärällä. Epäonnistuneet, virheelliset ja ohitetut rivit lasketaan kaikki suorituksen tappioksi, joten yksi rikkinäinen rivi laskee tulosta yhtä paljon kuin yksi väärä vastaus.

Tiedostossa `evals/azure.eval.yaml` käytetään sisäänrakennettua `builtin.relevance` arvioijaa, joka antaa kullekin vastaukselle arvosanan 1–5. Rivi hyväksytään, kun sen arvosana saavuttaa arvioijan kynnysarvon, joka on 3, ellet aseta arvoa `initializationParameters.threshold`. Toisto vahvisti, että arvioijakohtaista kynnysarvoa noudatetaan. Arviointimalli tulee kohteesta `MODEL_DEPLOYMENT`, joten suoritus ei tarvitse muuta käyttöönottoa.

Kaksi yksityiskohtaa veivät toistossa aikaa:

- **Yhdistä vastaus kohteeseen `{{sample.output_text}}`.** Oletusyhdistely lähettää arvon `sample.output_items`, mikä aiheuttaa virheen riveillä, joilla agentti kutsui isännöityä MCP-työkalua. Virheelliset rivit laskevat hyväksymisprosenttia.
- **Käytä ensimmäisellä suorituskerralla arvioinnin nimeä, älä sen tunnusta.** `azd ai eval run start` tarvitsee `--eval <name>` ja `--path`. Uuden suoritusympäristön `create` luo aina uuden arviointiryhmän, minkä vuoksi jokaisella suorituksella on oma nimensä ja se poistetaan suorituksen jälkeen.

### Poistumiskoodit

Learn kertoo, että komento päättyy koodiin 1 sekä laatuongelman että toimintahäiriön yhteydessä. Toistossa azd 1.40.2 yhdessä version `azure.ai.evaluations` 1.0.0-beta.2 kanssa päättyi koodiin **2** laatuongelman yhteydessä ja koodiin **1** toimintahäiriön yhteydessä. Työnkulku käsittelee kaikkia nollasta poikkeavia poistumiskoodeja virheinä, joten se ei ole riippuvainen näiden välisestä erosta. Omien skriptiesi kannattaa tehdä samoin.

### Mitä todisteaineisto sisältää

Raakavienti sisältää agentin täydelliset vastaukset, raporttilinkin ja käyttäjänimen, joten työnkulku ei koskaan lataa sitä. `evals/evidence.jq` kopioi vain sallittujen listalta asetukset, suorituksen tilan ja lukumäärät, tokenien käytön sekä kunkin rivin kyselyn, agenttiversion, arvioijan, pisteet, kynnysarvon, tunnisteen ja tuomarin perustelun, joka katkaistaan 300 merkkiin. Perustelussa voidaan lainata muutama sana vastauksesta, joten käsittele artefaktia arkaluonteisena. Se säilytetään 14 päivää. Raakatiedostot poistetaan siivousvaiheessa.

### Suorita porttitarkistus itse

Ennen kuin luotat CI:hin, suorita porttitarkistus käyttöön otettua agenttiasi vasten. `evals/azure.eval.yaml` kohteet `dev-onboarding`.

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

Poimi `<run-id>` tulosteesta. Välitä portin poistumiskoodi komennolle `run start` ; `--arg gate_exit`. `export.json` sisältää täydelliset vastaukset ja raporttilinkin, joten se ohitetaan Gitissä. Poista se, kun olet valmis. Korvaa PowerShellissä `"$FOUNDRY_PROJECT_ENDPOINT"` komennolla `$env:FOUNDRY_PROJECT_ENDPOINT` ja käytä komentoa `cd lesson-13-agent-cicd\evals`.

### Vaihtoehdot (Beta)

Learnissä kuvataan myös `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), joka ottaa agenttitunnukset `name:version`. Se on **Beta**, ja sen tunniste muuttuu; tätä oppituntia ei suoritettu sillä. Jos otat sen käyttöön, lukitse se tarkistettuun committiin kuten kaikki muutkin tässä käytetyt toiminnot.

### Huomautus Evals APIsta

OpenAI Python SDK ilmoittaa, että OpenAI-alustan Evals API on vanhentumassa ja suljetaan 30. marraskuuta 2026. Tämän oppitunnin arviointisuoritukset onnistuivat silti 10. joulukuuta 2026, eivätkä Learn-sivut, jotka käsittelevät aiheita `azd ai eval` ja GitHub Actionia, maininneet vanhentumisesta, kun ne tarkistettiin samana päivänä. Tässä oppitunnissa käytetään `azd ai eval`, jonka Learn dokumentoi putkia varten. Lue Learn-sivut uudelleen kohdassa [Lähteet](#sources) ennen kuin rakennat sen varaan, ja seuraa mahdollisia muutoksia.

## Haarojen suojaus

Suojaa `main` kohdassa **Asetukset** > **Haarat** (tai sääntöjoukolla):

- Vaadi pull request ennen yhdistämistä ja Code Owners -hyväksyntä. Lisää `CODEOWNERS` merkintä tiedostolle `.github/workflows/` , jotta putken omistajien on tarkistettava työnkulkuun tehdyt muutokset.
- Vaadi tilatarkistukset **Offline-tarkistukset** ja **Arvioi pull requestin agentti**.
- Vaadi, että haarat ovat ajan tasalla ennen yhdistämistä.
- Estä pakotetut päivitykset ja poistot.

Pakollinen työ, joka on **ohitettu** ilmoitetaan tilassa `Success` eikä se estä yhdistämistä. Näin haarautuneiden repositorioiden pull requestit, luonnosvaiheen pull requestit ja määrittämätön `AGENT_EVAL_ENABLED` pääsevät ohi käytössä olevasta porttitarkistuksesta. Haarautuneiden repositorioiden kontribuutioissa tarkista muutos ja vie sitten haara omaan repositorioosi, jotta pull request tulee samasta repositoriosta ja porttitarkistus suoritetaan. Käsittele puuttuvaa `AGENT_EVAL_ENABLED` merkkinä siitä, että portti on kytketty pois päältä, älä hyväksyttynä tarkistuksena.

## Kustannusten hallinta

| Keino | Miten mallit käyttävät sitä |
| --- | --- |
| Polkusuodattimet | Molemmat työnkulut suoritetaan vain, kun agentti, arviointi, savutestitapaukset tai työnkulkutiedosto muuttuu. |
| Samanaikaisuus | Arviointi peruuttaa saman pull requestin vanhemman suorituksen. Käyttöönoton työt sen sijaan jonottavat, joten käyttöönottoa ei koskaan katkaista kesken. |
| Ohitussäännöt | Luonnosvaiheen pull requestit, haarautuneiden repositorioiden pull requestit ja Dependabotin pull requestit eivät koskaan käynnistä käytössä olevaa työtä. |
| Kytkin | Käytössä oleva työ pysyy pois päältä, kunnes `AGENT_EVAL_ENABLED` on `true`. |
| Rivimäärän yläraja | `MAX_ROWS` (25) epäonnistuttaa offline-työn ennen tokenien kuluttamista. |
| Pienet tietojoukot | Viiden rivin arviointi käytti noin 10–12 tuhatta tuomarin tokenia ja kesti 50–75 sekuntia. |

Tuomarin kutsut kuluttavat käyttöönoton tokenien minuuttikohtaista kiintiötä, joten kaksi samanaikaisesti arvioitavaa pull requestia voi aiheuttaa HTTP 429 -virheen pienessä käyttöönotossa. Käytä CI:lle erillistä käyttöönottoa, jos näin käy. Jos suoritusympäristö kaatuu ennen siivousvaihetta, väliaikainen agentti ja arviointi jäävät jäljelle. Etsi ajoittain vanhat kohteet: agenttien nimet ovat `<agent>-pr<number>-<run id>`, arviointien nimet `pr<number>-<run id>-<attempt>`. Arvioinnin poistaminen ei poista sen lukemaa tietojoukkoa: tämän oppitunnin komentojen uudelleensuorituksen jälkeen tietojoukot, joiden nimet olivat `eval-data-<timestamp>` ja joiden rivit vastasivat `evals/dataset.jsonl` olivat edelleen projektissa, joten etsi ja poista myös ne (katso [Siivous](#clean-up)). Älä suorita pull requestien porttitarkistuksia uudelleen aikataulun mukaan. Tuotannon jatkuva arviointi on [Oppitunti 12](../lesson-12-production-monitoring/README.md).

## Palauta aiempi versio

`rollback.md` on toimintaohje. Lyhyesti: palautus on reititysmuutos, ei uusi käyttöönotto. Osoita päätepiste viimeiseen toimivaan versioon komennolla `azd ai agent endpoint update`, ja varmista sitten, mikä versio vastaa pyyntöihin. Älä poista viallista versiota kiireessä. Learn sanoo selvästi, ettei poistaminen ole palautus.

## Vahvista putken suojausta

| Käytäntö | Miksi |
| --- | --- |
| Lukitse jokainen toiminto täydelliseen commit-SHA-tunnisteeseen ja lisää versio loppuun kommenttina | Tunnisteet muuttuvat. Vaarantunut tunniste suoritetaan putkessasi käyttöoikeuksillasi. |
| Anna Dependabotin päivittää lukitukset | Katso alla oleva esimerkki. Se päivittää SHA-tunnisteen ja kommentin yhdessä. |
| Ota käyttöön repositorion käytäntö, joka vaatii toimintojen täydet commit-SHA-tunnisteet | Alusta hylkää silloin lukitsemattoman toiminnon sen sijaan, että luotettaisiin tarkistukseen. |
| `permissions: {}` työn alussa ja sitten jokaisessa työssä | Työ ei saa mitään, mitä se ei ole pyytänyt. `id-token: write` näkyy vain töissä, jotka kirjautuvat Azureen. |
| `persist-credentials: false` kassalle otettaessa | Työn tokenia ei jätetä kassalle otettuun repositorioon. |
| Älä koskaan käytä `pull_request_target` pull requestin koodin kanssa | Se suoritetaan salaisuuksien kanssa. Näissä malleissa käytetään `pull_request`. |
| Älä koskaan sijoita `${{ github.event.* }}` tekstiä kohteen sisään `run:` | Epäluotetuista otsikoista ja haarojen nimistä tulee shell-koodia. Välitä ne kohteen kautta `env:`. |
| Älä tulosta `azd env get-values` tai raakaa `azd ai agent show` tulostetta | Ne sisältävät tunnuksia ja päätepisteitä. Tulosta vain tarvitsemasi kaksi kenttää. |
| Pidä tunnukset poissa vaiheen `env:` lohkoista, joita et voi piilottaa | GitHub tulostaa vaiheen `env:` arvot lokin alkuun, joten malleissa suoritus­tunnukset välitetään tiedostoina hakemistossa `$RUNNER_TEMP`. |
| Tarkista kohteeseen tehdyt muutokset `.github/workflows/` Code Owners -käytännön kautta | Saman repositorion pull request voi muokata työnkulkua, joka saa Azure-käyttöoikeudet. Ympäristön `evaluation` hyväksyntä on toinen hallintakeino. |

Dependabot lukee vain työnkulut polusta `.github/workflows/`, joten kopioi mallit ensin. Tallenna tämä nimellä `.github/dependabot.yml`:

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
| `azure/login` epäonnistuu virheellä `AADSTS70021`, vastaavaa federoitua identiteettitietuetta ei löydy | Työn OIDC-aiheelle ei ole federoitua tunnistetietoa. Työt, joissa käytetään `environment:` käyttävät ympäristöaihetta, eikä `azd pipeline config` luo tällaisia tunnistetietoja. | Lisää tunnistetieto kohteelle `repo:<owner>/<repo>:environment:<name>` ([vaihe 3](#add-the-environment-credentials)). |
| `azure/login` ei voi hankkia ID-tokenia | Työltä puuttuu käyttöoikeus `id-token: write`. | Lisää käyttöoikeus vain kyseiseen työhön. |
| `azd deploy` tai `azd ai agent delete` epäonnistuu käyttöoikeusvirheellä (yleensä HTTP 403) | Identiteetiltä puuttuu Foundry User- tai Contributor-rooli projektissa. | Määritä molemmat roolit projektin laajuudessa. |
| `azd ai agent show` epäonnistuu uudessa azd-ympäristössä | `show` lukee arvoja, jotka `azd deploy` kirjoittaa azd-ympäristöön, eikä uudessa suoritusympäristössä ole niitä vielä. | Suorita `show` komennon jälkeen `azd deploy` samassa työssä. `azd ai agent endpoint show` toimii uudessa ympäristössä. |
| `azd ai agent doctor` (ilman `--local-only`) epäonnistuu kohteessa **Isännöidyt agentit ovat aktiivisia** | Agenttia ei ole vielä otettu käyttöön kyseisessä projektissa. | Suorita `azd deploy`. Putki käyttää vain `--local-only` ennen käyttöönottoa. |
| ”Pysähdy, jos uudempi commit on tullut saataville” | Hyväksyit tai suoritit uudelleen vanhemman suorituksen. | Hyväksy uusin suoritus. Palautus tarkoittaa tunnisteen vaihtamista, ei uudelleensuoritusta ([rollback.md](rollback.md)). |
| Savutestitapaus epäonnistuu kohteessa `contains_any` | Kyseessä on joko todellinen regressio tai sanamuoto on muuttunut. | Lue vastaus työn lokista, suorita sama tapaus kannettavaltasi ([vaiheessa 2](#step-2-replay-the-smoke-cases))ja korjaa sitten ohjeet tai laajenna hyväksyttäviä sanoja. |
| Arvioinnissa on `errored` riviä | Oletusarvoinen vastauskenttien määritys aiheuttaa virheitä työkalukutsuriveillä. | Määritä `response` arvoksi `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` epäonnistuu | Ensimmäinen suoritus tarvitsee arvioinnin nimen ja `--path`. | Välitä nimi, kuten työnkulussa tehdään. |
| Portin vaihe päättyy koodiin 2 | Laatuvaatimus ei täyty (katso [Poistumiskoodit](#exit-codes)). | Lue työn yhteenvetotaulukko ja korjaa sitten agentti tai kynnysarvo. |
| `azd ai eval` varoittaa, ettei laajennuksen tilaa voitu lukea | `delete` suoritettiin azd-projektin ulkopuolella. Varoitus ei ole haitallinen. | Ohita se. Tarkista, että arviointi on poistettu. |
| Arviointi saa HTTP 429 -virheen | Tuomarin käyttöönoton kiintiö on käytetty loppuun. | Odota ja suorita uudelleen, suurenna kiintiötä tai käytä CI:lle erillistä käyttöönottoa. |
| ”Ei testejä/test_*.py” -virhe | Agentilla ei ole yksikkötestejä. | Lisää testit. Testaamaton putki ei tarkista mitään. |
| Jäljelle jääneet agentit, joiden nimet ovat `<agent>-pr<number>-<run id>` | Siivousvaihetta ei suoritettu. | Poista ne Foundry-portaalissa. |

## Siivous

Jos rakensit harjoitukseksi oikean putken, poista luomasi resurssit:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Ensimmäinen komento poistaa agentin, jonka `dev-onboarding` palvelu kohteessa `azure.yaml` kuvaa, kaikkine versioineen. Suorita se agentin kansiossa: azd hakee palvelun nimen kohteesta `azure.yaml`, joten agentin nimeä, joka poikkeaa palvelun nimestä, ei hyväksytä. Lisää `--version <number>` poistaaksesi yhden version. `azd ai eval delete` poistaa arvioinnin ja sen suoritukset, ei sen lukemaa tietojoukkoa. Tietojoukot, joiden nimet ovat `eval-data-<timestamp>` ja joiden rivit vastaavat `evals/dataset.jsonl` jäävät projektiin, joten luettele ja poista myös ne. Tietojoukkokomennot ovat erillisessä Beta `azure.ai.dataset` laajennuksessa, ja [Oppitunti 9](../lesson-9-agent-optimizer/README.md#clean-up) näyttää sen asennuksen, komennot ja sen, miksi tietojoukon rivit kannattaa tarkistaa ennen sen poistamista etuliitteen perusteella. Poista sitten ympäristöt kohdasta **Asetukset** > **Ympäristöt** sekä `AGENT_EVAL_ENABLED` muuttuja ja poista kopioidut työnkulut. Sovellusrekisteröinnin poistaminen poistaa sen federoidut tunnistetiedot.

## Mitä on validoitu

Tarkistettu 10. joulukuuta 2026 versioilla azd 1.40.2, `azure.ai.agents` 1.3.1 ja `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Suorita käytössä** kertakäyttöistä Microsoft Foundry -projektia vasten suorittamalla työnkulkujen komennot käsin kehittäjän identiteetillä:

- Oppitunnin 4 käyttöönotto `azure.yaml` väliaikaiseen kansioon komennolla `azd ai agent init --template`, ja sitten `azd deploy --no-prompt`.
- Viisi savutestitapausta (5/5 läpäisi), sekä suoritusympäristön komentosarjalla kohteessa [Vaihe 2](#step-2-replay-the-smoke-cases) että tavallisena pyyntönä kohteessa [`rollback.md`](rollback.md), bashissa ja PowerShellissä.
- Päätepisteen lukitseminen versioon, uuden version käyttöönotto, sen ylentäminen, tarjotun version tarkistaminen kohteen kautta `agent_reference.version`, palauttaminen ja `azd ai agent delete --version`.
- Muutos `.agentignore` : Oppitunnin 4 oma `.agentignore`, `azd package` sijoittaa `azure.yaml` koodipakettiin. Kun `azure.yaml` oli jätetty pois, versionvalitsimen vaihtaminen ja komennon suorittaminen `azd deploy --no-prompt` uudelleen ei luonut uutta versiota.
- Arviointiportti: `create`, `run start`, `run show --wait --fail-on`, `run output export`, ja `delete`, mukaan lukien näyttösuodatin, arvioijakohtainen kynnysarvo ja poistumiskoodit.
- Väliaikaisen agentin luonti kullekin pull requestille sekä siivous.
- `azd ai agent doctor --local-only` (7 läpäisi, 0 epäonnistui, 8 ohitettiin).

**Tarkistettu offline-tilassa:** `tests/test_agent_cicd.py` jäsentää molemmat työnkulut ja tarkistaa kiinnitykset, käyttöoikeudet, käynnistimet, savutestitapaukset, arviointitiedostot, näyttösuodattimen sekä tämän README-tiedoston komennot ja liput. `actionlint` ShellCheck 1.7.12 ei ilmoittanut ongelmista kummassakaan mallissa.

**Ei suoritettu:**

- GitHubissa isännöity työnkulun suoritus, joten ympäristön hyväksynnät, OIDC-kirjautuminen suorittimelta, samanaikaisuuden toiminta työn odottaessa hyväksyntää ja artefaktien lataaminen jäivät testaamatta.
- `azd pipeline config` ja `az ad app federated-credential create`. Niiden kuvaukset perustuvat ohjetekstiin ja azd-lähdekoodiin.
- Toiminto `microsoft/ai-agent-evals` .
- Azure-roolien vähimmäisjoukko. Uudelleentoistossa käytettiin kehittäjän identiteettiä.
- Poistaako agentin poistaminen myös sen Entra-agentti-identiteetin.
- Erilliset staging- ja tuotantoprojektit. Uudelleentoistossa käytettiin molempiin vaiheisiin samaa projektia.

## Lähteet

- [CI:n määrittäminen/CI/CD isännöidyille agenteille Azure Developer CLI:llä](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (esiversio)
- [CI:n määrittäminen/CD isännöidylle agentille](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Arvioinnin suorittaminen GitHub Actionissa](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (esiversio)
- [Agenttien arviointien suorittaminen azd CLI:llä](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (esiversio)
- [Microsoft Foundry -arviointilaajennuksen yleiskatsaus](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Isännöityjen agenttien julkaiseminen tuotantoon Azure Developer CLI:llä](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Isännöityjen agenttien hallinta](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Agentin kehityksen elinkaari Microsoft Foundryssa](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Isännöidyt agentit Foundry Agent Servicessä](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Mallien käytöstäpoiston aikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Todentaminen Azureen GitHub Actionsista OpenID Connectin avulla](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Tutustu Azure Developer CLI:n CI-tukeen/CD-putket](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2:n julkaisutiedot](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Tietoja OpenID Connectin tietoturvan vahvistamisesta](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Käyttöympäristöjen hallinta käyttöönottoa varten](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Suojatun käytön viiteopas](https://docs.github.com/en/actions/reference/security/secure-use)
- [Toimintojen pitäminen ajan tasalla Dependabotilla](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Ehtojen käyttäminen työn suorituksen hallintaan](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) ja [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Seuraavat vaiheet

- Seuraa agenttia julkaisun jälkeen: [Oppitunti 12: tuotannon valvonta](../lesson-12-production-monitoring/README.md).
- Paranna agenttia sen jäljistä ennen seuraavaa julkaisua: [Oppitunti 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Suorita ajastettuja tehtäviä agentillasi: [Oppitunti 10: rutiinit](../lesson-10-routines/README.md).
- Anna agentille muisti ja taitoja: [Oppitunti 14: muisti ja taidot](../lesson-14-memory-and-skills/README.md).
- Palaa itse käyttöönottoon: [Oppitunti 4](../lesson-4-agentdeployment/README.md) ja [Oppitunti 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->