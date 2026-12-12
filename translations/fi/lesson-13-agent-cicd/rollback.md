# Palauta isännöidyn agentin aiempi versio

Isännöidyn agentin versio on muuttumaton, eikä versionumeroita käytetä koskaan uudelleen. Siksi palautus on **reititysmuutos**: jossa agentin päätepiste osoitetaan viimeiseen toimivaan versioon. Mitään ei käännetä uudelleen eikä oteta uudelleen käyttöön, ja virheellinen versio säilyy diagnosointia varten.

> **Tila:** tarkistettu 10. joulukuuta 2026 azd-versiolla 1.40.2 ja `azure.ai.agents` laajennusversiolla 1.3.1. Osa Learnin isännöityjen agenttien CI-/CD-ohjeista on merkitty **(esiversioksi)**, joten komennot ja tulosteet voivat muuttua. Tämä toimintakäsikirja on osa [Oppituntia 13](README.md).

## Ennen aloittamista

Tarvitset kolme asiaa:

- Agentin **nimi** (palvelun `name` tiedostossa `azure.yaml`) ja **palvelun nimi** (avain kohdassa `services:`). Oppitunnissa ne ovat `dev-onboarding` molemmille. Komennot käyttävät palvelun nimeä. azd pysähtyy virheeseen `azd ai agent` kun annat sille agentin nimen, joka eroaa palvelun nimestä. Alla olevissa pyyntö-URL-osoitteissa käytetään `no azure.ai.agent service named '<agent-name>' found in azure.yaml` agentin nimenä.
- Viimeisen **toimivan version numero**. Epäonnistuneen ajon työn yhteenveto ilmoittaa sen muodossa `Previous version`. Voit lukea sen myös Foundry-portaalista.
- azd-ympäristö sitä vaihetta varten, jota korjaat; se on luotu komennolla `azd env new` tai valittu komennolla `azd env select <environment>`, sekä sisäänkirjautuneet projektin tunnistetiedot.

## 1. Kiinnitä päätepiste toimivaan versioon

Päätepiste palvelee uusinta versiota, ellei versiovalitsin määrää muuta. Lisää palveluun valitsin tiedostossa `azure.yaml`. Käytä versionumeroa sellaisenaan, yhtä sääntöä ja 100 prosentin liikenneosuutta. azd ei laajenna `${VAR}` viittauksia tämän lohkon sisällä.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Ota muutos käyttöön. Tämä ei luo uutta versiota:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Putken **Palauta edellinen versio** -vaihe tekee saman automaattisesti, jos jokin ylennyksen jälkeinen vaihe epäonnistuu, ja antaa varoituksen. Vaihe palauttaa vain edellisen version. Se ei koskaan poista ehdokasversiota.

## 2. Tarkista, mitä päätepiste palvelee

Lue valitsin takaisin. Tulosteessa pitää näkyä yksi sääntö, joka koskee toimivaa versiota ja jonka liikenneosuus on 100 prosenttia:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Vahvista sitten tulos oikealla pyynnöllä. Lähetä pyyntö **ilman** istuntoa, sillä tiettyyn versioon kiinnitetty istunto pysyy kyseisessä versiossa niin kauan kuin sen laskenta on käynnissä. Vastauksessa näkyy vastanneen version numero kohdassa `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Lopuksi toista savutestitapaukset samalla tavalla kuin putki tekee ([Oppitunnin vaiheessa 2](README.md#step-2-replay-the-smoke-cases)). Niissä ei määritetä versiota, joten ne testaavat reittiä, jota asiakkaasi käyttävät.

## 3. Selvitä, kuka käyttää edelleen virheellistä versiota

- **Uudet pyynnöt** seuraavat päätepistettä, joten ne ohjautuvat toimivaan versioon heti, kun päivitys onnistuu.
- **Tiettyyn versioon kiinnitetyt istunnot** jatkavat sen käyttöä. Kun joutoaikakatkaisu on kulunut (oletusarvoisesti 15 minuuttia) istunto jatkuu päätepisteen versiolla.

## 4. Korjaa ongelma pysyvästi

Uudelleenkiinnitys on väliaikainen ratkaisu. Kun tiedät ongelman syyn, vie korjaus käyttöön putken kautta:

1. Palauta muutos tai korjaa se `main`. Putki ottaa sitten käyttöön **uuden** version, kiinnittää tuotannon sillä hetkellä käytössä olevaan versioon, suorittaa ehdokasversion savutestit ja ottaa sen käyttöön hyväksynnän jälkeen.
2. Älä suorita uudelleen vanhempaan commit-versioon liittyvää työnkulun ajoa. Sen ensimmäinen vaihe pysähtyy tarkoituksella, kun `main` käytössä on uudempi commit, joten vanhentunut ajo ei voi koskaan korvata uudempaa julkaisua.
3. Kirjaa versionumero ja syy julkaisutietueeseen (pull-pyyntöön tai tehtävään). Manuaalista uudelleenkiinnitystä ei tallenneta gitiin, koska putki muokkaa `azure.yaml` vain suorittajan omaa kopiota.

## Poista virheellinen versio vain siivouksen yhteydessä

Version poistaminen ei ole palautus, koska se ei muuta päätepisteen palvelemaa versiota. Kun päätepiste on turvallisesti kiinnitetty eikä versiota enää tarvita, poista vain kyseinen versio:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Ilman `--version`komento poistaa koko agentin ja kaikki sen versiot. `--force` päättää aktiiviset istunnot, ja se on annettava suostumuksena, kun suoritat komennon valitsimella `--no-prompt`.

## Kun reitti ei muutu

| Oire | Todennäköinen syy | Toimenpide |
| --- | --- | --- |
| `endpoint update` pyytää vahvistamaan muutoksen | azd pyytää suostumusta rikkovaan muutokseen. `--force` ohittaa vahvistuksen. | Lue viesti ja anna sitten `--force` jos muutos on tarkoituksesi mukainen. |
| `endpoint show` näyttää edelleen virheellisen version | Sääntöä ei tallennettu siihen `azure.yaml` jota azd luki. | Tarkista, että olet agentin kansiossa ja palvelun nimi täsmää, ja päivitä sitten uudelleen. |
| Pyynnöt tulevat edelleen virheellisestä versiosta | Kutsuja käyttää istuntoa, joka on kiinnitetty kyseiseen versioon. | Aloita uusi istunto tai odota joutoaikakatkaisua. |
| `azd ai agent show` epäonnistuu | Se lukee arvoja, jotka `azd deploy` kirjoittaa azd-ympäristöön, mutta tässä ympäristössä niitä ei vielä ole. | Käytä komentoa `azd ai agent endpoint show`. Se toimii uudessa ympäristössä. |
| Putki ei palauttanut versiota | Virhe tapahtui ennen ylennystä, joten tuotantoa ei koskaan siirretty. | Ei tarvitse tehdä mitään. Tarkista varmuuden vuoksi päätepiste. |

## Katso myös

- [Oppitunti 13: Ota agentit käyttöön CI/CD:n avulla/CD](README.md)
- [Isännöityjen agenttien hallinta](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Isännöityjen agenttien ylentäminen tuotantoon Azure Developer CLI:n avulla](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->