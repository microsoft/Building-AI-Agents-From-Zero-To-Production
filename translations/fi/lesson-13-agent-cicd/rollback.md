# Palauta isännöidyn agentin aiempi versio

Isännöidyn agentin versio on muuttumaton, eikä versionumeroita koskaan käytetä uudelleen. Palautus on siis **reititysmuutos**: agentin päätepiste ohjataan viimeiseen toimivaan versioon. Mitään ei rakenneta uudelleen eikä oteta uudelleen käyttöön, ja virheellinen versio jää saataville vianmääritystä varten.

> **Tila:** tarkistettu 10. joulukuuta 2026 versioilla azd 1.40.2 ja `azure.ai.agents` laajennuksen versiolla 1.3.1. Osa isännöityjen agenttien CI/CD:tä käsittelevistä Learn-ohjeista on merkitty **(esiversioksi)**, joten komennot ja tulosteet voivat muuttua. Tämä toimintaohje on osa oppituntia [13](README.md).

## Ennen aloittamista

Tarvitset kolme asiaa:

- Agentin **nimi** (palvelun `name` määrityksessä `azure.yaml`) ja **palvelun nimi** (avaimena kohdassa `services:`). Oppitunnissa ne ovat `dev-onboarding` molemmissa. Komennot `azd ai agent` käyttävät palvelun nimeä. azd pysähtyy virheilmoitukseen `no azure.ai.agent service named '<agent-name>' found in azure.yaml` jos annat agentin nimen, joka eroaa palvelun nimestä. Alla olevissa pyyntöjen URL-osoitteissa käytetään agentin nimeä.
- Viimeisen **toimivan version numero**. Epäonnistuneen ajon työn yhteenveto ilmoittaa sen muodossa `Previous version`. Voit myös tarkistaa sen Foundry-portaalista.
- azd-ympäristö sille vaiheelle, jonka korjaat, luotuna komennolla `azd env new` tai valittuna komennolla `azd env select <environment>`, sekä kirjautumistiedot projektiin.

## 1. Kiinnitä päätepiste toimivaan versioon

Päätepiste palvelee uusinta versiota, ellei versiovalitsin määritä muuta. Lisää valitsin palveluun tiedostossa `azure.yaml`. Käytä kiinteää versionumeroa, yhtä sääntöä ja 100 prosenttia liikenteestä. azd ei korvaa `${VAR}` viittauksia tämän lohkon sisällä.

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

Put the previous version back -vaihe **Palauta edellinen versio** tekee saman automaattisesti, jos jokin ylennyksen jälkeinen vaihe epäonnistuu, ja antaa varoituksen. Vaihe palauttaa vain edellisen version. Se ei koskaan poista ehdokasversiota.

## 2. Tarkista, mitä päätepiste palvelee

Tarkista valitsin. Tulosteessa tulee näkyä yksi sääntö, joka ohjaa liikenteen toimivaan versioon 100-prosenttisesti:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Vahvista sitten toiminta oikealla pyynnöllä. Lähetä pyyntö **ilman** istuntoa, sillä tiettyyn versioon kiinnitetty istunto pysyy kyseisessä versiossa sen laskentaympäristön ollessa käynnissä. Vastauksessa ilmoitetaan vastannut versio `agent_reference.version`:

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

Suorita lopuksi savutestit samalla tavalla kuin putki tekee ([oppitunnin vaiheessa 2](README.md#step-2-replay-the-smoke-cases)). Niissä ei määritetä versiota, joten ne testaavat reittiä, jota asiakkaasi käyttävät.

## 3. Selvitä, kuka käyttää yhä virheellistä versiota

- **Uudet pyynnöt** seuraavat päätepistettä, joten ne siirtyvät toimivaan versioon heti, kun päivitys onnistuu.
- **Versioon kiinnitetyt istunnot** jatkavat sen käyttöä. Joutoajan aikakatkaisun jälkeen (oletusarvoisesti 15 minuutin) kuluttua tällainen istunto jatkuu päätepisteen versiolla.

## 4. Korjaa ongelma pysyvästi

Uudelleenkiinnitys on vain väliaikainen ratkaisu. Kun tiedät syyn, toimita korjaus putken kautta:

1. Palauta muutos tai korjaa se haarassa `main`. Putki ottaa sen jälkeen käyttöön **uuden** version, kiinnittää tuotannon sillä hetkellä käytössä olevaan versioon, testaa ehdokasversion savutesteillä ja ylentää sen hyväksynnän jälkeen.
2. Älä suorita uudelleen vanhempaan commit-versioon liittyvää työnkulun ajoa. Sen ensimmäinen vaihe pysähtyy tarkoituksella, kun `main` käytössä on uudempi commit, joten vanhentunut ajo ei voi koskaan korvata uudempaa julkaisua.
3. Kirjaa versionumero ja syy julkaisumerkintään (pull requestiin tai tikettiin). Manuaalista uudelleenkiinnitystä ei tallenneta gitiin, koska putki muokkaa `azure.yaml` vain suorittajan kopiossa.

## Poista virheellinen versio vasta siivousvaiheessa

Version poistaminen ei ole palautus, sillä se ei muuta sitä, mitä päätepiste palvelee. Kun päätepiste on kiinnitetty turvallisesti eikä versiota enää tarvita, poista vain kyseinen versio:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Ilman `--version`, komento poistaa koko agentin ja sen kaikki versiot. `--force` päättää aktiiviset istunnot, ja sen käyttö on suostumuksen edellytys, kun suoritat komennon valitsimella `--no-prompt`.

## Kun reitti ei muutu

| Oire | Todennäköinen syy | Toimenpide |
| --- | --- | --- |
| `endpoint update` pyytää vahvistamaan muutoksen | azd pyytää suostumusta rikkovaan muutokseen. `--force` ohittaa vahvistuksen. | Lue viesti ja anna sitten valitsin `--force` jos muutos on haluamasi. |
| `endpoint show` näyttää yhä virheellisen version | Sääntöä ei tallennettu siihen `azure.yaml` jonka azd luki. | Varmista, että olet agentin kansiossa ja palvelun nimi täsmää, ja päivitä sitten uudelleen. |
| Pyynnöt tulevat yhä virheellisestä versiosta | Kutsuja käyttää kyseiseen versioon kiinnitettyä istuntoa. | Aloita uusi istunto tai odota joutoajan aikakatkaisua. |
| `azd ai agent show` epäonnistuu | Se lukee arvoja, jotka `azd deploy` kirjoittaa azd-ympäristöön, mutta tässä ympäristössä niitä ei vielä ole. | Käytä komentoa `azd ai agent endpoint show`. Se toimii uudessa ympäristössä. |
| Putki ei palauttanut versiota | Virhe tapahtui ennen ylennystä, joten tuotantoa ei koskaan siirretty. | Mitään ei tarvitse tehdä. Tarkista varmuuden vuoksi päätepiste. |

## Katso myös

- [Oppitunti 13: Ota agentit käyttöön CI/CD:n avulla](README.md)
- [Isännöityjen agenttien hallinta](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Isännöityjen agenttien ylentäminen tuotantoon Azure Developer CLI:n avulla](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->