# Oppitunti 5: Tuotantokäyttöön tarkoitetut isännöidyt agentit — tallennus, muisti ja hallinta

Oppitunnilla [Oppitunnilla 4](../lesson-4-agentdeployment/README.md) otit käyttöön Developer Onboarding
-agentin **Microsoft Foundry -isännöitynä agenttina** ja rakensit sen eteen ChatKit-käyttöliittymän. Tuolla
oppitunnilla vastattiin kysymykseen *"miten agentti otetaan käyttöön?"*. Tällä oppitunnilla vastataan seuraaviin kysymyksiin
yrityskäytössä: **Missä agenttini tiedot tallennetaan? Kuka hallitsee niitä? Miten täytän vaatimukset, jotka koskevat
verkotusta ja hallintaa??**

Tämän oppitunnin tärkein yksittäinen asia on ero seuraavien välillä: **Isännöity agentti** ja
**Capability Host** — kaksi helposti sekoitettavaa käsitettä, jotka ratkaisevat täysin erilaisia
ongelmia.

## Oppimistavoitteet

Oppitunnin lopussa osaat:

- Selittää, mitä **isännöity agentti** tarjoaa (Microsoftin hallinnoiman suoritusympäristön) ja mitä se **ei**.
- Valita, kuka hallitsee orkestrointia: kehoteagentti, Microsoft Copilot -hallintakerros **(esiversio)** Foundryssa vai isännöidyn agentin koodi.
  Foundryssa vai isännöidyn agentin koodi.
- Selittää, mikä **Capability Host** on ja milloin sitä todella tarvitaan.
- Valita **perusagenttiasetusten** (Microsoftin hallinnoiman tallennustilan) ja **vakioagenttiasetusten**
  (omien Azure-resurssien käyttämisen).
- Ymmärtää, miten **keskusteluhistoria, tiedostojen lataukset ja vektorivarastot** tallennetaan ja miten
  ne ohjataan omiin Azure Cosmos DB-, Azure Storage- ja Azure AI Search -resursseihin.
- Soveltaa hallintakeinoja: tietojen suvereniteetti, yksityinen verkkoyhteys ja **isännöityjen MCP-työkalujen hyväksyntä**.

---

## Edellytykset

1. Suoritettu [Oppitunti 4](../lesson-4-agentdeployment/README.md) — olet ottanut isännöidyn agentin käyttöön.
2. Microsoft Foundry - **projekti** ja Azure-tili, jolla on oikeus luoda resursseja
   (Cosmos DB, Storage ja Azure AI Search) sekä määrittää rooleja tilauksessa/ja resurssiryhmässä.
3. **Azure CLI** todennettu: `az login` (ja `az account set --subscription <id>` jos sinulla on
   useampi kuin yksi tilaus).
4. Jos noudatat valinnaista resurssien käyttöönotto-ohjetta, tarvitset **Azure CLI:n ja Bicepin** sekä kiintiön
   valitsemallesi mallille, SKU:lle ja alueelle. Tällä oppitunnilla ei tarvitse asentaa Python-paketteja.

> Tämä oppitunti käsittelee pääasiassa käsitteitä ja hallintatasoa. Voit lukea sen alusta loppuun ilman, että
> otat mitään käyttöön, ja tehdä käytännön harjoitukset sitten, kun olet valmis määrittämään
> vakioasetukset.

---

## 1. Isännöidyt agentit: mitä Foundry hallinnoi puolestasi

An **isännöity agentti** on agentti, jonka *suoritusympäristöä* Microsoft hallinnoi kokonaan
Foundry Agent Servicessä. Kun otat isännöidyn agentin käyttöön (kuten teit oppitunnilla 4), Foundry tarjoaa:

- **Laskenta** — suoritusympäristön, jossa agenttisi koodi ja työkalut suoritetaan.
- **Laskennan mitoitus** — Foundry hallinnoi hiekkalaatikoiden varaamista; oppitunnin 4 `azure.yaml` pyynnöissä
  määritetään kunkin hiekkalaatikon suoritin ja muisti.
- **Tunnistetiedot** — agentin hallittu identiteetti, jonka avulla se todentaa itsensä Azureen ilman salaisuuksia.
- **Havainnoitavuus** — jäljitys ja telemetria (katso oppitunnin 3 havainnoitavuutta käsittelevä osio).
- **Istunnonhallinta** — alusta hallinnoi isännöityjä istuntoja. Kutsujien on silti yksilöitävä
  keskustelu, ketjutettava vastaukset tai lähetettävä seuraavalla vuorolla tarvittava historia.

> **Keskeinen huomio:** Sinun **ei** tarvitse määrittää Capability Hostia vain voidaksesi *suorittaa* isännitetyn
> agentin. Isännöity agentti toimii heti Microsoftin hallinnoimassa infrastruktuurissa.

> **Isännöintivaihtoehto (esiversio).** Oletusarvoisesti Foundry hallinnoi myös laskentaa. Jos organisaatiosi
> on suoritettava agenttikuormia omassa Kubernetes-ympäristössään, Foundry voi isännöidä
> samaa säilöagenttia omassa **AKS-klusterissasi**. Tällöin klusterin operointi siirtyy sinulle,
> ja ominaisuuksissa on eroja. Katso [Oppitunti 8](../lesson-8-hosted-agents-on-aks/README.md).

### Käyttöönotetun isännöidyn agentin käyttäminen

Oppitunnilla 4 käytetystä **alustetusta käyttöönottohakemistosta** voit tarkastella versiota ja sen kutsuttavaa
päätepistettä. `show` kertoo, onko versio aktiivinen; `endpoint show` kertoo, miten asiakkaat voivat
käyttää sitä. Kumpikaan komento ei lähetä mallipyyntöä.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Käytä komennon `agent_session_id` palauttamaa tunnistetta `create` alla olevan `SESSION_ID` komennon (Bash)kanssa. Tämä istunto on
virtuaalikone-eristetty hiekkalaatikko, **ei** litteraatio. Tavallisesti ensimmäinen kutsu luo istunnon puolestasi;
luo istunto nimenomaisesti, kun sinun on siirrettävä sinne tiedosto ennen ensimmäistä pyyntöä.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` vapauttaa käytössä olevan laskentakapasiteetin ja säilyttää tavallisen istunnon tiedostot; `delete` poistaa istunnon
pysyvästi tiedostoineen. Kumpikaan ei korvaa Responses-keskustelun poistamista.
Foundry skaalautuu **istuntoa kohden,**, ei replikaa kohden: oppitunnilla 4 määritetystä suoritin- ja RAM-kapasiteetista veloitetaan
jokaisen aktiivisen hiekkalaatikon osalta, myös joutoajalta keskeytykseen saakka. Tarkista [isännöityjen agenttien alueellinen
saatavuus ja hinnoittelu](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
ennen käyttöönottalueen valitsemista. Tätä harjoitusta varten ei tarvita esiversion valitsimia.
Jos haluat kutsua agentin automaattisesti ajastimella tai tapahtumalla, katso [Oppitunti 10: rutiinit](../lesson-10-routines/README.md) (esiversio).
Jos haluat käyttää pull-pyyntöjen arviointiportteja, savutestejä, vaiheistettua käyttöönottoa ja ylennystä, katso
[Oppitunti 13: agenttien/CI/CD](../lesson-13-agent-cicd/README.md).

---

## 2. Isännöity agentti, kehoteagentti vai Copilot-hallintakerros?

Oppitunnilla [1](../lesson-1-agent-design/README.md#choosing-an-agent-type)valitsit agenttityypin
ennen käyttöönoton yksityiskohtien valitsemista. Isännöity **agentti** määrittää *missä agenttisi suoritetaan,*, mutta
tyypin ja suoritusympäristön valinta määrittävät myös, **kuka hallitsee orkestrointia**. Foundry-isännöinti
ei tarkoita, että Foundry määrittäisi koodisi ohjausvirran.

| Valinta Foundryssa | Kuka hallitsee orkestrointia? | Mitä ylläpidät | Valitse, kun |
|---|---|---|---|
| **Kehoteagentti** | Foundry koordinoi määritettyä mallia ja tuettuja työkaluja | Versioitu määritys: malli, ohjeet ja työkalut | Määritys kattaa tehtävän |
| **Kehoteagentti Microsoft Copilot -hallintakerroksella (esiversio)** | Microsoft käyttää hallittua suoritusketjua, työkaluja, taitoja, hiekkalaatikkotyötilaa ja sisäänrakennettua aliagenttien delegointia | Kehoteagentin määritys sekä tarkistetut työkalut ja taidot | Tarvitset monivaiheista työskentelyä työkaluilla, taidoilla, tiedostoilla tai komennoilla suoritusympäristöä ylläpitämättä |
| **Isännöity agentti** | Sinä hallitset viitekehyksen ja sovelluksen ohjausvirtaa; Foundry hallinnoi isännöintiä | Koodi, säilö, riippuvuudet, väliohjelmistot ja palautumiskäyttäytyminen | Tarvitset mukautettua tilaa, haarautumista, ihmisen hyväksyntää, siirtoja tai usean agentin orkestrointia |

Hallintakerros on **kehoteagentin suoritusympäristön valinta,**, ei toinen agenttityyppi. Kehoteagentteja
kutsutaan hallintakerroksen kanssa tai ilman sitä Responses API:n kautta. Valitse isännöity agentti, jos
sinun on muutettava viitekehystä, riippuvuuksia tai prosessimallia sen sijaan, että määrittäisit
hallittua suoritusketjua. Isännöityjen agenttien pitkään jatkuvan suorituksen häiriönsieto tuli yleisesti saataville
**28. lokakuuta 2026**; sovelluksesi tarvitsee silti tarkistuspisteitä ja suojauksen päällekkäisiltä toimilta.
Ominaisuus ei ole käytössä vain sillä perusteella, että keskustelu säilytetään.

> **Keskeinen huomio:** Microsoft Copilot -hallintakerros Foundryssa on **(esiversio)**. Valitse se vain
> agenttia luotaessa; olemassa olevan agentin vaihtaminen ei ole tuettua. Oman mallin tuominen ei ole
> tuettua, eikä Microsoft suosittele tätä esiversion suoritusympäristöä tuotantokuormille.

Pidä datapäätös erillään. **Capability Hostit** määrittävät edelleen, missä Agent Servicen tukemat
tiedot sijaitsevat, valitsemastasi agenttityypistä riippumatta; ne eivät valitse orkestrointimoottoria.
Hallintakerroksen keskustelutyötila ei korvaa pysyvää tulostallennusta, eikä
Capability Host ole valitsin, jolla ohjataan kaikkien hiekkalaatikkotiedostojen tai ulkoisten työkalujen tietoja.
Tarkista kunkin yhdistetyn palvelun tallennus- ja hyväksyntärajat.

Copilot Studio tarjoaa myös Microsoft Copilot -hallintakerroksen vakiomuotoisen hallintakerroksensa rinnalla.
Sen luonnollisen kielen työkalut **(esiversio)**, taidot, koukut, natiivi Code Interpreter ja muisti
**(esiversio)** noudattavat omia tuki- ja käyttöperusteisia Copilot Credits -laskutuskäytäntöjään.
Studion päivitystoiminto **(esiversio)** luo vakiomuotoisesta agentista uuden hallintakerrojan sisältävän agentin sen sijaan, että
vaihtaisi olemassa olevan agentin paikan päällä.
Älä siirrä Foundryn esiversion rajoituksia tai laskutusoletuksia toiselle alustalle.

---

## 3. Isännöidyt agentit ja Capability Hostit

**Isännöidyt agentit ja Capability Hostit ratkaisevat eri ongelmia.**

**Isännöidyt agentit** tarjoavat Microsoftin hallinnoiman suoritusympäristön, johon kuuluvat laskenta, skaalaus,
identiteetti, havainnoitavuus ja istunnonhallinta. Et **tarvitse** Capability Hosteja vain voidaksesi suorittaa
isännitetyn agentin.

**Capability Hostit** ovat tarpeen vain, jos haluat Agent Servicen käyttävän **asiakkaan omia
resursseja** Microsoftin hallinnoiman tallennustilan sijaan. Jos olet tyytyväinen oletusarvoiseen
Microsoftin hallinnoimaan tallennustilaan, vektorihakuun ja keskustelujen pysyvään tallennukseen, **Capability Hostin
määritystä ei tarvita.**

Jos organisaatiosi edellyttää **tietojen suvereniteettia, vaatimustenmukaisuuden hallintaa tai tallennusta omiin
Azure Cosmos DB-, Azure Storage Account- ja Azure AI Search -resursseihin,**, sinun
on määritettävä Capability Hostit yhdistämään Agent Service näihin resursseihin.
Valitse verkkoratkaisu erikseen: yksityistä verkkoyhteyttä tuetaan perus- ja vakioasetuksissa,
soveltuvien [verkotusvaatimusten mukaisesti](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Yhdellä virkkeellä:

> Isännöity **agentti** määrittää *missä agenttisi suoritetaan.*. Capability **Host** määrittää *missä agenttisi
> tiedot sijaitsevat.*.

| Huolenaihe | Isännöity agentti | Capability Host |
|---------|--------------|-----------------|
| Laskenta / skaalaus / identiteetti | ✅ Sisältyy | — |
| Havainnoitavuus / jäljitys | ✅ Sisältyy | — |
| Keskustelujen ja säikeiden istuntojen hallinta | ✅ Sisältyy | Ohjaa uudelleen *tallennuspaikan* |
| Keskusteluhistorian tallennuspaikka | Oletusarvoisesti Microsoftin hallinnoima | Oma Azure Cosmos DB |
| Ladattujen tiedostojen tallennuspaikka | Oletusarvoisesti Microsoftin hallinnoima | Oma Azure Storage Account |
| Vektoriupotusten tallennuspaikka | Oletusarvoisesti Microsoftin hallinnoima | Oma Azure AI Search |
| Tarvitaanko agentin suorittamiseen? | Vain, jos valitset isännöidyn agentin tyypin | ❌ Ei — valinnainen |
| Tarvitaanko tietojen suvereniteettia varten? / Oma tallennustila? | ❌ Ei yksinään riittävä | ✅ Kyllä |

---

## 4. Perus- ja vakioagenttiasetukset

Foundry kutsuu näitä kahta datamääritystä **perus-** ja **vakio** agenttiasetuksiksi.

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Milloin perusasetukset riittävät (ei Capability Hostia)

- Kehitys, prototypointi ja testaus.
- Sisäiset työkalut, joissa Microsoftin hallinnoima tallennustila täyttää tietojenkäsittelykäytäntösi vaatimukset.
- Haluat saada toimivan agentin käyttöön mahdollisimman nopeasti ja vähäisellä infrastruktuurilla.

### Milloin tarvitset vakioasetukset (Capability Hostit)

- **Tietojen suvereniteetti** — Agent Servicen tuettujen tietojen on pysyttävä Azure-tilauksessasi ja/alueellasi.
- **Tietoturvan hallinta** — sinun on käytettävä omia tallennustilejä, tietokantoja ja hakupalveluja.
- **Vaatimustenmukaisuus** — sääntelyyn tai organisaatioon liittyvät vaatimukset määrittävät, missä tiedot sijaitsevat.

Yksityinen verkkoyhteys ei yksinään edellytä vakioasetuksia. Sekä perus- että vakioasetukset tukevat
omien virtuaaliverkkojen käyttöä; vakioasetukset sijoittavat lisäksi agentin tuetut tiedot omiin resursseihisi.

> **Microsoftin suositus:** käytä *erillisiä* Foundry-tilejä ja/projekteja vakio- ja perusasetuksille. Olemassa olevia agenttimäärityksiä, tiedostoja, keskusteluja ja vektorivarastoja
> ei **siirretä
> tallennustilaa vaihdettaessa.** Älä kokeile toimivassa oppitunnin 4 projektissasi.

---

## 5. Capability Hostien toiminta

A **Capability Host** on aliresurssi, jonka määrität **kahdessa laajuudessa:**: Foundry- **tilillä**
ja Foundry- **projektissa.**. Se kertoo Agent Servicelle, missä agentin tiedot tallennetaan ja käsitellään:
keskusteluhistoria, tiedostojen lataukset ja vektorivarastot.

Kaksi sääntöä ovat tärkeimmät:

1. **Tili ennen projektia.** Et voi luoda projektitason Capability Hostia, ellei
   tilitason Capability Hostia ole jo olemassa.
2. **Määritykset eivät periydy.** Agent Servicen lukema **projektin** Capability Host määrää, mitä tallennus- ja
   keskustelu- sekä/vektoriresursseja käytetään. Tilitason/yhteyksiä
   ei *käytetä automaattisesti projektissa — projektin Capability Hostin on* viitattava niihin nimenomaisesti.
   Vakioasetusten tarvitsemat yhteydet

### Capability Hostit viittaavat

yhteyksiin, jotka on luotu Foundry-tililläsi tai **projektissasi** (ja jotka osoittavat/Azure-resursseihisi:) Azure-resursseihisi:
Azure-resursseihisi:

| Capability Hostin ominaisuus | Tallennettava tieto | Azure-resurssisi |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agenttimääritykset ja keskusteluhistoria | Azure Cosmos DB |
| `storageConnections` | Tiedostojen lataukset / Blob-tallennus | Azure Storage Account |
| `vectorStoreConnections` | Noudon vektoriupotukset/haku | Azure AI Search |
| `aiServicesConnections` *(valinnainen)* | Omat mallikäyttöönotot | Azure OpenAI |

Jokaisessa yhteydessä on oltava `authType`, `category`, `target` (palvelun **päätepisteen URL-osoite,**, ei
resurssitunnus,)ja `metadata.ResourceId` (koko Azure-resurssitunnus) määritettynä, tai Agent Service
ei pysty löytämään resurssia suorituksen aikana.

### Capability Hostien määrittäminen (hallintatasossa)

Käytä uutta testiympäristöä varten Microsoftin [vakioasetusten Bicep-mallia](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Se ottaa tallennuspalvelut käyttöön tai yhdistää niihin, määrittää yhteydet ja roolimääritykset
ja luo Capability Hostit vaaditussa järjestyksessä. Lue mallin parametrit **ennen**
käyttöönottoa: valitse alueellesi tuettu `gpt-5.1` malliversio ja kapasiteetti oletusmallin hyväksymisen sijaan,
ja tarkista valinnaiset telemetriaresurssit. Niistä voi aiheutua maksuja
vaikka kukaan ei kutsuisi agenttia. Käytä tarvittaessa [yksityisen verkon asetuksia](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
julkisen verkon mallin sijaan.

Seuraavat **Azure Resource Manager** pyynnöt havainnollistavat vain kahta capability host -resurssia
resurssit; ne eivät **luo** taustapalveluita, käyttöoikeuksia tai yhteyksiä. Luo ensin
luo **account** capability host ja odota, että käyttöönotto onnistuu:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Luo sitten **project** capability host, joka viittaa yhteyksiisi:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Muista nämä rajoitukset:**
> - **Yksi capability host laajuutta kohden.** Toinen samassa laajuudessa palauttaa virheen `409 Conflict`.
> - **Ei päivityksiä.** Kokoonpanon muuttamiseksi sinun on **poistettava ja luotava uudelleen** capability host.
> - **Poistaminen on peruuttamatonta.** Capability hostin poistaminen poistaa agenteilta pääsyn tiedostoihin,
>   keskusteluihin ja vektorivarastoihin, joihin se viittasi.

### Varmista toimivuus

Suorita määrityksen jälkeen testikeskustelu ja varmista, että:

- Keskustelut näkyvät palvelussa **Azure Cosmos DB**.
- Ladatut tiedostot näkyvät palvelussa **Azure Storage -tilissäsi**.
- Vektoridata näkyy palvelussa **Azure AI Search -indeksissäsi**.

---

## 6. Muistin ja kontekstin hallinta

”Istunnonhallinta” (Hosted Agent -ominaisuus) ja ”missä ketjut tallennetaan” (Capability Host
koskevat asiat) yhdessä tarjoavat agentillesi **muistin**:

- Foundry **keskustelu** sisältää järjestetyt keskustelukohteet. Vaihtoehtoisesti Responses API voi
  ketjuttaa kutsuja käyttämällä `previous_response_id`, kuten oppitunnin 4 savutesteissä. Tämä ei ole
  sama asia kuin mielivaltaisen prosessitilan tallentaminen tai kaikkien aiempien keskustelujen muistaminen.
- Perusmäärityksessä **perusmääritys**, ketjun/keskustelutila tallennetaan Microsoftin hallinnoimaan tallennustilaan.
- Vakioasetuksissa **vakioasetukset**, sama tila tallennetaan pysyvästi palveluun **Azure Cosmos DB -tietokantaasi** palvelun kautta
  `threadStorageConnections` — näin saat pysyvän, kyseltävän ja omassa hallinnassasi olevan keskusteluhistorian.

Oppitunnin 4 **ChatKit-ketju** on erillinen tietue taustajärjestelmän SQLite-tietokannassa. Sen
viimeisimmät kohteet toistetaan seuraavassa pyynnössä. Capability Host ei **siirrä** tietokantaa, jäljitystietoja, MCP-liikennettä tai ulkoisten työkalujen tietoja Cosmos DB:hen. Ota nämä kopiot
huomioon erikseen säilytys-, käyttöoikeus- ja poistokäytäntöjä suunnitellessasi.
Suunnittele ne erikseen säilytys-, käyttöoikeus- ja poistokäytäntöjä varten.

**Pitkäaikaismuisti (esiversio).** Keskustelu muistaa yhden keskustelun. Jos haluat muistaa käyttäjän tietoja
eri keskustelujen välillä, käytä Foundry-muistivarastoa, jota käsitellään oppitunnilla
[14](../lesson-14-memory-and-skills/README.md).

---

## 7. Hallinnan ja tietoturvan tarkistuslista

Käytä tätä tarkistuslistaa, kun siirrät isännöidyn agentin prototyypistä tuotantoon:

- [ ] **Dokumentoi agentin tyyppi ja ajonaikaisen ympäristön valinta;** älä ota tuotannossa käyttöön esiversion ajonaikaisia ympäristöjä, kuten
      Microsoft Copilot -kehystä **(Foundryn esiversiossa)** Foundryssa.
- [ ] **Valitse perus- tai vakioasetukset** käyttämällä kohdan §4 kysymyksiä ja dokumentoi päätös.
- [ ] **Tietosuvereniteetti:** määritä tarvittaessa Capability Hosts siten, että keskusteluhistoria
      (Cosmos DB)tiedostot (Storage)ja vektorit (AI Search) pysyvät tilauksessasi/alueella.
- [ ] **Yksityinen verkkoyhteys:** valitse tuettu oman virtuaaliverkon määritys perus- tai
      vakioasetuksille ja tarkista lähtevät riippuvuudet sen sijaan, että olettaisit kaiken työkaluliikenteen pysyvän
      verkkosi sisällä.
- [ ] **RBAC:** myönnä vähimmät tarvittavat käyttöoikeudet. Capability hostien luominen edellyttää **Contributor-roolia** Foundry-tilillä; Azure-resurssien käyttöoikeuksien määrittäminen edellyttää
      Foundry-tilillä; Azure-resurssien käyttöoikeuksien määrittäminen edellyttää **User Access Administrator -roolia**
      tai **Owner-roolia**.
- [ ] **Isännöityjen MCP-työkalujen hallinta:** tarkista kaikki MCP-palvelimet, joita agenttisi voi kutsua, ja määritä
      **hyväksyntätila** (katso §8). Älä koskaan anna tuotantoagentille pääsyä tarkistamattomaan ulkoiseen työkaluun.
- [ ] **Havainnoitavuus:** varmista, että jäljitys/telemetria on käytössä (oppitunnilla 3) jotta voit auditoida työkalukutsut.
- [ ] **Kustannukset:** Omat resurssit (Cosmos DB, AI Search ja Storage) laskutetaan *tilauksestasi* —
      määritä niiden koko ja valvo niitä. Perusasetuksissa tallennustila sisältyy hallinnoituun palveluun.

---

## 8. Isännöidyt MCP-työkalut ja hyväksyntätyönkulut

Oppitunnin 4 Developer Onboarding Agent käyttää jo **isännöityä MCP-työkalua** —
[Microsoft Learn MCP -palvelinta](https://learn.microsoft.com/en-us/training/support/mcp) — joka lisättiin näin:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **Model Context Protocol (MCP)** on avoin standardi, jonka avulla agentti voi löytää ja kutsua
ulkoisia työkaluja yhdenmukaisen käyttöliittymän kautta. **Isännöityjen MCP-työkalujen** avulla Foundry voi kutsua MCP-palvelinta
agentin puolesta. Tuotannossa merkityksellisiä hallintakeinoja on kaksi:

- **`approval_mode`** — määrittää, onko ihmiskäyttäjän/hyväksyttävä jokainen työkalun kutsu.
  - `never_require` sopii luotetulle, vain luku -oikeuksilla toimivalle palvelimelle, kuten Microsoft Learnille.
  - Palvelimille, jotka voivat **kirjoittaa** tai käyttää arkaluonteisia järjestelmiä, vaadi hyväksyntä, jotta kutsu
    tarkistetaan ennen sen suorittamista. Tämä on **hyväksyntätyönkulkusi**.
- **Palvelinten sallittujen luettelo** — yhdistä vain tarkistamiisi ja luotettaviin MCP-palvelimiin. Käsittele MCP-
  URL-osoitetta kuten mitä tahansa muutakin tuotannon riippuvuutta.

> **Suunnitteluharjoitus:** muuta käytäntöä paperilla muotoon `always_require`. Missä näyttäisit
> työkalun nimen ja argumentit, tunnistaisit hyväksyjän ja välittäisit hänen hyväksyntänsä tai hylkäyksensä
> takaisin agentille? Oppitunnin 4 tekstipohjainen ChatKit-sovitin ei **toteuta** tätä edestakaista kulkua;
> pelkkä asetuksen muuttaminen ei luo vahvistuskäyttöliittymää.

---

## Mitä on validoitu

Tarkistettu 10. joulukuuta 2026 käyttäen versioita `azd` 1.40.2 ja `azure.ai.agents` 1.3.1 kertakäyttöisessä
Microsoft Foundry -projektissa oppitunnin 4 agentilla.

- **Suoritettu käytännössä:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` ja `delete --force`.
- **Suoritettu käytännössä SDK:n kautta, ei CLI:llä:** luomalla, luettelemalla ja näyttämällä istunnon. Testikoneen sisäänkirjautumisen viive sai vastaavat
  komennot `azd ai agent sessions create`, `list` ja `show` epäonnistumaan ajoittain, joten
  tarkkoja komentoja kohdassa [Ota käyttöön isännöity agentti](#operate-a-deployed-hosted-agent) ei
  ole varmennettu käytännössä näiden kolmen alikomennon osalta (ne ovat kuitenkin CLI-ohjeessa).
- **Ei suoritettu:** vakioasetuksia Capability Hostien kanssa (kohdissa 3–5), omia tallennusresursseja ja
  hallinnan tarkistuslistaa. Käsittele näitä osioita suunnitteluohjeina ja tarkista jokainen komento linkitetystä
  Learn-sivusta ennen sen suorittamista omassa ympäristössäsi.

---

## Käytännön harjoitukset

1. **Luokittele tilanne.** Päätä kunkin seuraavan tilanteen kohdalla, onko kyseessä *perus-* vai *vakio-* asetus, ja perustele valintasi:
   (a) hackathon-esittely, (b) terveydenhuollon perehdytysavustaja, joka käsittelee henkilötietoja, (c) sisäinen
   UKK-botti, (d) pankin agentti, jonka on säilytettävä kaikki tiedot alueen sisällä.
2. **Kartoita tallennus.** Luettele oppitunnin 4 agentin kohdalla, mikä capability host -ominaisuus tallentaisi
   sen (a) keskusteluhistorian, (b) ladatut työntekijätiedostot, (c) vektoriupotukset.
3. **Suunnittele hyväksyntätyönkulku.** Lisää agentille hypoteettinen ”luo Jira-tukipyyntö” -MCP-työkalu.
   Mitä `approval_mode` käyttäisit ja miksi?
4. **Kustannusten välinen kompromissi.** Kirjoita kaksi tai kolme virkettä kustannusvaikutuksista, joita perusasetuksista siirtyminen
   vakioasetuksiin aiheuttaa paljon liikennettä käsittelevälle agentille.
5. **Luokittele tilanne: kehoteagentti, kehoteagentti ja Copilot-kehys vai isännöity agentti.**
   Valitse sopiva vaihtoehto seuraaviin tilanteisiin: (a) UKK, jossa käytetään tuettuja hakutyökaluja, (b) vain esiversiona oleva kokeilu, joka tutkii
   tiedostoja taitojen ja komentotulkin komentojen avulla, sekä (c) tuotantokäyttöön tarkoitettu perehdytysprosessi, jossa on mukautettu
   väliohjelmisto, hyväksynnät ja asiantuntijoille siirrot. Selitä, kuka vastaa orkestroinnista ja miksi
   Microsoft Copilot -kehys **(Foundryn esiversiossa)** ei sovellu tuotantokäyttöön.

---

## Resurssit

- [Vakioasetusten Bicep-malli ja edellytykset](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Agentin vakioasetukset (sisäänrakennettu valmius yrityskäyttöön)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Käytä omia resurssejasi](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Määritä agenttiympäristösi (perus- ja vakioasetukset)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Määritä Foundry Agent Servicen yksityinen verkkoyhteys](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Lisää yhteys projektiisi](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP -palvelin](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Servicen yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Kehoteagentit Foundry Agent Servicessä](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Käytä Microsoft Copilot -kehystä kehoteagenttien kanssa (esiversio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot -kehyksen julkistus ja isännöityjen agenttien vikasietoisuus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot -kehyksen pohjalta toimivat agentit Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Vertaile Microsoft 365 Copilotin deklaratiivisia ja mukautetun moottorin agentteja](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworkin integrointi Foundry Agent Serviceen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pitkäkestoisten isännöityjen agenttien vikasietoisuus](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Servicen verkkovaihtoehdot](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Isännöity agentti omassa AKS-klusterissasi (esiversio)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — katso [oppitunti 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Kehykset Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Päivitä Microsoft Copilot -kehykseen Copilot Studiossa (esiversio)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Siivous:** Jos otit käyttöön erillisen laboratorioympäristön, tarkista sen resurssit ja poista laboratorion
resurssiryhmä, kun olet valmis. Pelkän agentin poistaminen ei lopeta sen omien
haku-, tietokanta-, tallennus- tai valvontaresurssien laskutusta. Älä poista jaettuja resursseja.

**Edellinen:** [Oppitunti 4 — Agentin käyttöönotto](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Seuraava:** [Oppitunti 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->