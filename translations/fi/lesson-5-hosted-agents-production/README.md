# Oppitunti 5: Tuotantokäyttöön tarkoitetut isännöidyt agentit — tallennus, muisti ja hallinta

Oppitunnilla [Oppitunnilla 4](../lesson-4-agentdeployment/README.md) otit käyttöön Developer Onboarding
-agentin **Microsoft Foundry -isännöitynä agenttina** ja rakensit sen eteen ChatKit-käyttöliittymän. Tällä
oppitunnilla vastattiin kysymykseen *"miten agentti julkaistaan?"*. Tällä oppitunnilla käsitellään seuraavaksi esiin tulevia kysymyksiä
yritysympäristössä: **Mihin agenttini tiedot tallennetaan? Kuka niitä hallitsee? Miten täytän vaatimukset, jotka koskevat vaatimustenmukaisuutta,
verkottumista ja hallintaa?**

Tämän oppitunnin tärkein asia on ero seuraavien välillä: **Hosted Agent** ja
**Capability Host** — nämä käsitteet on helppo sekoittaa keskenään, vaikka ne ratkaisevat täysin eri
ongelmia.

## Oppimistavoitteet

Oppitunnin jälkeen osaat:

- selittää, mitä **Hosted Agent** tarjoaa (Microsoftin hallinnoiman suoritusympäristön) ja mitä se **ei**.
- valita orkestroinnin omistajan: prompt-agentti, Microsoft Copilot -esikatselun **(esikatselu)** Foundryn
  käsittelykehys tai isännöidyn agentin koodi.
- selittää, mikä **Capability Host** on ja milloin sitä tarkalleen tarvitaan.
- valita vaihtoehdoista **agentin perustason määritys** (Microsoftin hallinnoima tallennus) ja **agentin vakiomääritys**
  (omat Azure-resurssit).
- ymmärtää, miten **keskusteluhistoria, tiedostojen lataukset ja vektorivarastot** tallennetaan ja miten ne
  ohjataan käyttämään omaa Azure Cosmos DB:tä, Azure Storagea ja Azure AI Searchia.
- ottaa käyttöön hallintakontrollit: tietojen sijainti, yksityinen verkottuminen ja **isännöityjen MCP-työkalujen hyväksyntä**.

---

## Edellytykset

1. Suoritettu [oppitunti 4](../lesson-4-agentdeployment/README.md) — isännöity agentti on otettu käyttöön.
2. Microsoft Foundry **-projekti** ja Azure-tili, jolla on oikeus luoda resursseja
   (Cosmos DB:hen, Storageen ja Azure AI Searchiin) sekä määrittää rooleja tilauksessa/ja resurssiryhmässä.
3. **Azure CLI** on todennettu: `az login` (ja `az account set --subscription <id>` jos sinulla on
   useampi kuin yksi tilaus).
4. Jos noudatat valinnaista resurssien valmistelutoimenpidettä, **Azure CLI ja Bicep** sekä valitun
   mallin, SKU:n ja alueen kiintiö. Tällä oppitunnilla ei tarvitse asentaa Python-paketteja.

> Tämä oppitunti käsittelee pääasiassa käsitteitä ja hallintatasoa. Voit lukea sen kokonaan läpi ilman, että
> valmistelet mitään resursseja, ja tehdä käytännön harjoitukset, kun olet valmis määrittämään
> vakiomäärityksen.

---

## 1. Isännöidyt agentit: mitä Foundry hallinnoi puolestasi

A **Hosted Agent** on agentti, jonka *suoritusympäristöä* Microsoft hallinnoi kokonaan
Foundry Agent Servicessä. Kun otat isännöidyn agentin käyttöön (kuten teit oppitunnilla 4), Foundry tarjoaa seuraavat:

- **Laskenta** — suoritusympäristö, jossa agentin koodi ja työkalut suoritetaan.
- **Laskentakapasiteetin mitoitus** — Foundry hallinnoi eristettyjen ympäristöjen varaamista; oppitunnin 4 `azure.yaml` pyynnöt
  määrittävät kunkin eristetyn ympäristön suorittimen ja muistin.
- **Tunnistetiedot** — agentille annetaan hallittu identiteetti, jonka avulla se todentaa Azureen ilman salaisuuksia.
- **Havainnoitavuus** — jäljitys ja telemetria (katso oppitunnin 3 havainnoitavuusosio).
- **Istunnonhallinta** — alusta hallinnoi isännöityjä istuntoja. Kutsujien on silti yksilöitävä
  keskustelu, ketjutettava vastaukset tai lähetettävä seuraavalla vuorolla tarvittava historia.

> **Tärkeä huomio:** Sinun **ei** tarvitse määrittää Capability Hostia vain siksi, että haluat *suorittaa* Hosted
> Agentin. Isännöity agentti toimii heti Microsoftin hallinnoimassa infrastruktuurissa.

> **Isännöintivaihtoehto (esikatselu).** Oletusarvoisesti Foundry hallinnoi myös laskentaa. Jos
> organisaatiosi on suoritettava agenttityökuormia omassa Kubernetes-ympäristössään, Foundry voi isännöidä
> samaa säilöagenttia omassa **AKS-klusterissasi**. Tällöin klusterin ylläpito siirtyy sinulle
> ja ominaisuuksissa on eroja. Katso [oppitunti 8](../lesson-8-hosted-agents-on-aks/README.md).

<a id="operate-a-deployed-hosted-agent"></a>

### Käyttöönotetun isännöidyn agentin käyttäminen

Tarkista oppitunnilla 4 **alustetusta käyttöönottohakemistosta** versio ja sen kutsuttava
päätepiste. `show` ilmoittaa, onko versio aktiivinen; `endpoint show` ilmoittaa, miten asiakkaat voivat
ottaa siihen yhteyden. Kumpikaan komento ei lähetä mallipyyntöä.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Käytä alla `agent_session_id` palautettua arvoa komennossa `create` seuraavassa `SESSION_ID` esimerkissä (Bash). Tämä istunto on
virtuaalikoneesta eristetty hiekkalaatikko, **ei** litteraatio. Tavallisesti ensimmäinen kutsu luo sellaisen automaattisesti;
luo istunto erikseen, kun haluat valmistella tiedoston ennen ensimmäistä pyyntöä.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` vapauttaa käytössä olevan laskentakapasiteetin ja säilyttää tavallisen istunnon tiedostot; `delete` poistaa
istunnon ja sen tiedostot pysyvästi. Kumpikaan ei korvaa Responses-keskustelun poistamista.
Foundry skaalautuu **istuntoa kohden,**, ei replikaa kohden: oppitunnin 4 suoritin- ja RAM-varauksesta laskutetaan
jokaisesta aktiivisesta eristetystä ympäristöstä, myös sen joutoajalta keskeytykseen asti. Tarkista [isännöityjen agenttien alueellinen
saatavuus ja hinnoittelu](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
ennen käyttöönottopaikan valitsemista. Tätä harjoitusta varten ei tarvitse ottaa käyttöön esikatseluasetuksia.
Jos haluat kutsua agentin automaattisesti ajastimen tai tapahtuman perusteella, katso [oppitunti 10: rutiinit](../lesson-10-routines/README.md) (esikatselu).
Jos haluat arvioida pull-pyyntöjä, suorittaa savutestejä sekä vaiheistaa käyttöönoton ja ylentää sen, katso
[oppitunti 13: CI/ja agenttien CD](../lesson-13-agent-cicd/README.md).

---

<a id="2-hosted-agent-prompt-agent-or-copilot-harness"></a>

## 2. Isännöity agentti, prompt-agentti vai Copilot-käsittelykehys?

Oppitunnilla [1](../lesson-1-agent-design/README.md#choosing-an-agent-type)valitsit agenttityypin
ennen käyttöönoton yksityiskohtien valitsemista. Käsite **Hosted Agent** liittyy siihen, *missä agentti suoritetaan,*, mutta
tyyppi- ja suoritusympäristövalinta määrittävät myös, **kuka omistaa orkestroinnin**. Foundryn isännöinti
ei tarkoita, että Foundry määrittelisi koodisi ohjausvirran.

| Valinta Foundryssa | Kuka omistaa orkestroinnin? | Mitä ylläpidät | Valitse tämä, kun |
|---|---|---|---|
| **Prompt-agentti** | Foundry koordinoi määritettyä mallia ja tuettuja työkaluja | Versioitu määritelmä: malli, ohjeet ja työkalut | Määritys kattaa tehtävän |
| **Prompt-agentti ja Microsoft Copilot -käsittelykehys (esikatselu)** | Microsoft käyttää hallinnoitua silmukkaa, työkaluja, taitoja, hiekkalaatikkotyötilaa ja sisäistä aliagenttien delegointia | Prompt-agentin määritelmä sekä tarkistetut työkalut ja taidot | Tarvitset monivaiheista työkalujen, taitojen, tiedostojen tai komentojen käyttöä ilman suoritusympäristön ylläpitoa |
| **Hosted Agent** | Omistat kehystyksen ja sovelluksen ohjausvirran; Foundry hallinnoi isännöintiä | Koodi, säilö, riippuvuudet, väliohjelmistot ja palautumiskäyttäytyminen | Tarvitset mukautettua tilaa, haarautumista, ihmisen hyväksyntöjä, siirtoja tai usean agentin orkestrointia |

Käsittelykehys on **prompt-agentin suoritusympäristövalinta,**, ei uusi agenttityyppi. Prompt-agentteja
käsittelykehyksen kanssa tai ilman sitä kutsutaan Responses API:n kautta. Valitse isännöity agentti, jos
sinun on muutettava kehystä, riippuvuuksia tai prosessimallia sen sijaan, että määrittäisit
hallinnoidun silmukan. Isännöityjen agenttien pitkäkestoinen häiriönsietokyky tuli yleisesti saataville
**28. lokakuuta 2026**; Sovelluksesi tarvitsee silti tarkistuspisteitä ja suojauksen toimintojen kaksoissuorituksia vastaan.
Ominaisuus ei tule käyttöön pelkästään keskustelun säilyttämisellä.

> **Tärkeä huomio:** Foundryn Microsoft Copilot -käsittelykehys on **(esikatselussa)**. Valitse se vain
> agenttia luotaessa; olemassa olevan agentin vaihtaminen ei ole tuettua. Oman mallin käyttö ei ole
> tuettua, eikä Microsoft suosittele tämän esikatselusuoritusympäristön käyttöä tuotantotyökuormissa.

Pidä datapäätös erillään. **Capability Hostit** määrittävät edelleen, mihin tuetut Agent Service -palvelun
tiedot tallennetaan valitsemastasi agenttityypistä riippumatta; ne eivät valitse orkestrointimoottoria.
Käsittelykehyksen keskustelutyötila ei korvaa pysyvää tulostallennusta, eikä
Capability Host ole kytkin, jolla kaikkien hiekkalaatikon tiedostojen tai ulkoisten työkalujen tiedot ohjataan muualle.
Tarkista kunkin yhdistetyn palvelun tallennus- ja hyväksyntärajat.

Copilot Studio tarjoaa Microsoft Copilot -käsittelykehyksen vakiokäsittelykehyksensä rinnalla.
Sen luonnollisen kielen avulla tehtävä määritys **(esikatselussa)**, sekä taidot, koukut, sisäinen Code Interpreter ja muisti
**(esikatselussa)** noudattavat omia tukiehtojaan ja niistä laskutetaan käytön mukaan Copilot Credits -yksiköissä.
Studion päivitysesikatselu **(esikatselussa)** luo vakiomuotoisesta agentista uuden käsittelykehystä käyttävän agentin sen sijaan, että
vaihtaisi olemassa olevan agentin käsittelykehystä paikallaan.
Älä siirrä Foundryn esikatselurajoituksia tai laskutusoletuksia toiselle alustalle.

---

## 3. Isännöidyt agentit ja Capability Hostit

**Isännöidyt agentit ja Capability Hostit ratkaisevat eri ongelmia.**

**Isännöidyt agentit** tarjoavat Microsoftin hallinnoiman suoritusympäristön, johon kuuluvat laskenta, skaalautuminen,
identiteetti, havainnoitavuus ja istunnonhallinta. Et **tarvitse** Capability Hostia pelkästään
Hosted Agentin suorittamiseen.

**Capability Hostit** tarvitaan vain, kun haluat Agent Servicen käyttävän **asiakkaan omistamia
resursseja** Microsoftin hallinnoiman tallennuksen sijaan. Jos olet tyytyväinen oletusarvoiseen
Microsoftin hallinnoimaan tallennukseen, vektorihakuun ja keskustelujen pysyvään tallennukseen, **Capability Hostin
määritystä ei tarvita.**

Jos organisaatiosi edellyttää **tietojen sijaintia, vaatimustenmukaisuuden hallintaa tai tallennusta omiin
Azure Cosmos DB-, Azure Storage Account- ja Azure AI Search -resursseihisi,**, sinun on
määritettävä Capability Hostit yhdistämään Agent Service näihin resursseihin.
Valitse verkottuminen erikseen: yksityinen verkottuminen on tuettu perustason ja vakiomäärityksessä,
verkottumisvaatimusten [mukaisesti](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Yhdellä lauseella:

> Hosted Agent **tarkoittaa** sitä, *missä agentti suoritetaan.*. Capability Host **tarkoittaa** sitä, *mihin
> agentin tiedot tallennetaan.*.

| Huolenaihe | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Laskenta / skaalautuminen / identiteetti | ✅ Sisältyy | — |
| Havainnoitavuus / jäljitys | ✅ Sisältyy | — |
| Keskustelujen ja säikeiden istunnonhallinta | ✅ Sisältyy | Tallennuspaikan *uudelleenohjaus* |
| Keskusteluhistorian tallennuspaikka | Oletusarvoisesti Microsoftin hallinnoima | Oma Azure Cosmos DB |
| Ladattujen tiedostojen tallennuspaikka | Oletusarvoisesti Microsoftin hallinnoima | Oma Azure Storage Account |
| Vektoriupotusten tallennuspaikka | Oletusarvoisesti Microsoftin hallinnoima | Oma Azure AI Search |
| Tarvitaanko agentin suorittamiseen? | Vain, jos valitset isännöidyn agentin tyypin | ❌ Ei — valinnainen |
| Tarvitaanko tietojen sijainnin hallintaan? / Oma tallennus? | ❌ Ei yksinään riittävä | ✅ Kyllä |

---

## 4. Agentin perustason ja vakiomääritys

Foundry kutsuu näitä kahta tietomääritystä **perustason** ja **vakiomuotoiseksi** agentin määritykseksi.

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

### Milloin kannattaa pysyä perustason määrityksessä (ei Capability Hostia)

- Kehitys, prototypointi ja testaus.
- Sisäiset työkalut, joissa Microsoftin hallinnoima tallennus täyttää tietojenkäsittelykäytäntösi vaatimukset.
- Haluat saada toimivan agentin käyttöön mahdollisimman nopeasti ja vähäisellä infrastruktuurilla.

### Milloin tarvitset vakiomäärityksen (Capability Hostit)

- **Tietojen sijainnin hallinta** — tuettujen Agent Service -palvelun tietojen on pysyttävä Azure-tilauksesi/alueella.
- **Tietoturvan hallinta** — sinun on käytettävä omia tallennustilejä, tietokantoja ja hakupalveluja.
- **Vaatimustenmukaisuus** — tietojen sijainnille on viranomaismääräyksiin tai organisaation vaatimuksiin liittyviä ehtoja.

Pelkkä yksityinen verkottuminen ei edellytä vakiomääritystä. Sekä perustason että vakiomääritys tukevat
omien virtuaaliverkkojen käyttöä; vakiomäärityksessä tuetut agenttitiedot tallennetaan lisäksi omiin resursseihisi.

> **Microsoftin suositus:** käytä *erillisiä* Foundry-tilejä ja/projekteja vakiomääritykselle ja
> perustason määritykselle. Olemassa olevia agenttimäärityksiä, tiedostoja, keskusteluja ja vektorivarastoja **ei
> siirretä** tallennustapaa vaihdettaessa. Älä kokeile tätä toimivassa oppitunnin 4 projektissasi.

---

## 5. Capability Hostien toiminta

Capability Host **on aliresurssi, jonka määrität kahdessa** laajuudessa: **Foundry-**: tilillä **ja Foundry-**
projektissa. **Se kertoo Agent Servicelle, mihin agenttitiedot tallennetaan ja missä niitä käsitellään:**. keskusteluhistoria, tiedostojen lataukset ja vektorivarastot.
Kaksi sääntöä on erityisen tärkeitä:

Tilitaso ennen projektitasoa

1. **Et voi luoda projektitason Capability Hostia, ellei.** tilitasolla
   ole jo Capability Hostia.
2. **Määrityksiä ei peritä.** Projektitason **Capability Host** on se, jota Agent Service
   todellisuudessa lukee määrittääkseen, mitä tallennus-,/keskustelu- ja/vektoriresursseja käytetään. Tilitason
   yhteyksiä *ei* käytetä projektissa automaattisesti — projektitason Capability Hostin on
   viitattava niihin nimenomaisesti.

### Vakiomäärityksessä tarvittavat yhteydet

Capability Hostit viittaavat **Foundry-tilillä ja -** (projektissa luotuihin/yhteyksiin,) jotka osoittavat
Azure-resursseihisi:

| Capability Hostin ominaisuus | Tallennettava | Azure-resurssisi |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agenttimääritykset ja keskusteluhistoria | Azure Cosmos DB |
| `storageConnections` | Tiedostojen lataukset / blob-tallennus | Azure Storage Account |
| `vectorStoreConnections` | Haun vektoriupotukset/haku | Azure AI Search |
| `aiServicesConnections` *(valinnainen)* | Omat mallin käyttöönotot | Azure OpenAI |

Jokaisessa yhteydessä on oltava palvelun `authType`, `category`, `target` (päätepisteen **URL-osoite,**, ei
resurssitunnus,)ja `metadata.ResourceId` (Azure-resurssin täydellinen tunnus) määritettynä, tai Agent Service
ei pysty ratkaisemaan resurssia suorituksen aikana.

### Capability Hostien määrittäminen (hallintatasossa)

Käytä uutta testiympäristöä varten Microsoftin [vakiomäärityksen Bicep-mallia](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Se valmistelee tallennuspalvelut tai muodostaa niihin yhteydet, määrittää yhteydet ja roolimäärittelyt
sekä luo Capability Hostit vaaditussa järjestyksessä. Tarkista mallin parametrit **ennen**
käyttöönottoa: valitse alueellasi tuettu `gpt-5.1` malliversio ja kapasiteetti sen sijaan, että hyväksyisit oletusmallin, ja tarkista valinnaiset telemetriaresurssit. Näistä voi aiheutua kuluja
vaikka kukaan ei kutsuisi agenttia. Käytä
yksityisen verkon määritystä [julkisen verkon mallin](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
sijaan, kun sitä edellytetään.

Seuraavat **Azure Resource Manager** pyynnöt havainnollistavat vain kahta capability host -resurssia
resurssit; ne eivät **luo** taustapalveluja, käyttöoikeuksia tai yhteyksiä. Luo ensin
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

> **Muistettavat rajoitukset:**
> - **Yksi capability host laajuutta kohti.** Toinen samalla laajuudella palauttaa virheen `409 Conflict`.
> - **Ei päivityksiä.** Määrityksen muuttaminen edellyttää, että **poistat ja luot uudelleen** capability hostin.
> - **Poistaminen on tuhoisaa.** Capability hostin poistaminen poistaa agenteilta pääsyn tiedostoihin,
>   keskusteluihin ja vektoritietovarastoihin, joihin se osoitti.

### Varmista toimivuus

Kun määritys on valmis, käy testikeskustelu ja varmista, että:

- Keskustelut näkyvät **Azure Cosmos DB:ssäsi**.
- Ladatut tiedostot näkyvät **Azure Storage -tililläsi**.
- Vektoritiedot näkyvät **Azure AI Search -indeksissäsi**.

---

## 6. Muistin ja kontekstin hallinta

Istunnonhallinta (on Hosted Agent -ominaisuus) ja missä keskusteluketjut tallennetaan (on Capability Hostin
tehtävä) yhdistyvät ja tarjoavat agentillesi **muistin**:

- Foundry- **keskustelu** sisältää järjestetyt keskustelukohteet. Vaihtoehtoisesti Responses API voi
  ketjuttaa kutsuja käyttämällä `previous_response_id`, kuten oppitunnin 4 savutesteissä. Tämä ei ole
  sama asia kuin mielivaltaisen prosessitilan tallentaminen tai kaikkien aiempien keskustelujen muistaminen.
- Perus- **määrityksessä**, keskusteluketjun/keskustelutila sijaitsee Microsoftin hallinnoimassa tallennustilassa.
- Standardi- **määrityksessä**, sama tila tallennetaan pysyvästi **Azure Cosmos DB:hen** käyttäen
  `threadStorageConnections` — jolloin saat pysyvän, kyseltävän ja suvereenin keskusteluhistorian.

Oppitunnin 4 **ChatKit-keskusteluketju** on erillinen tietue taustajärjestelmän SQLite-tietokannassa. Sen
viimeisimmät kohteet toistetaan seuraavassa pyynnössä. Capability Host ei **siirrä** tietokantaa, jäljitystietoja, MCP-liikennettä tai ulkoisten työkalujen tietoja Cosmos DB:hen. Ota nämä kopiot
erikseen huomioon säilytys-, käyttöoikeus- ja poistokäytäntöjä suunnitellessasi.
Pitkäaikainen muisti

**esikatselu (Keskustelu muistaa yhden keskustelun. Jos haluat muistaa käyttäjän tietoja).** eri keskustelujen välillä, käytä Foundry-muistivarastoa, jota käsitellään oppitunnilla
14
[Oppitunti 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Hallinnon ja tietoturvan tarkistuslista

Käytä tätä tarkistuslistaa, kun viet isännöidyn agentin prototyypistä tuotantoon:

- [ ] **Dokumentoi agentin tyyppi ja suoritusympäristön valinta;** älä ota Foundryssa tuotantokäyttöön esikatseluvaiheen suoritusympäristöjä, kuten
      Microsoft Copilot -kehikkoa **(esikatselu)** -versiota.
- [ ] **Valitse perus- tai standardimääritys** käyttämällä kohdan §4 kysymyksiä ja dokumentoi päätös.
- [ ] **Tietojen suvereniteetti:** jos sitä vaaditaan, määritä Capability Hosts -isännät niin, että keskusteluhistoria
      (Cosmos DB)tiedostot (Storage)ja vektorit (AI Search) pysyvät tilauksesi/alueella.
- [ ] **Yksityinen verkotus:** valitse tuettu BYO-virtuaaliverkkomääritys perus- tai
      standardimääritykselle ja tarkista ulospäin suuntautuvat riippuvuudet sen sijaan, että olettaisit kaiken työkaluliikenteen pysyvän
      verkkosi sisällä.
- [ ] **RBAC:** myönnä vähimmät tarvittavat käyttöoikeudet. Capability Hostien luomiseen tarvitaan **Contributor** Foundry-tilillä; Azure-resurssien käyttöoikeuksien määrittämiseen tarvitaan
      User Access Administrator **tai**
      Owner **-rooli**.
- [ ] **Isännöityjen MCP-työkalujen hallinta:** tarkista jokainen MCP-palvelin, jota agenttisi voi kutsua, ja määritä sille
      **hyväksyntätila** (katso kohta §8). Älä koskaan anna tuotantoagentin käyttöön tarkistamatonta ulkoista työkalua.
- [ ] **Havainnoitavuus:** varmista, että jäljitys/ja telemetria ovat käytössä (oppitunti 3) jotta voit tarkastaa työkalukutsut.
- [ ] **Kustannukset:** Omat resurssit (Cosmos DB, AI Search ja Storage) laskutetaan *tilauksestasi* —
      mitoita ja valvo niitä. Perusmäärityksessä tallennus sisältyy hallinnoituun palveluun.

---

## 8. Isännöidyt MCP-työkalut ja hyväksyntätyönkulut

Oppitunnin 4 kehittäjien perehdytysagentti käyttää jo **isännöityä MCP-työkalua** —
[Microsoft Learn MCP -palvelinta](https://learn.microsoft.com/en-us/training/support/mcp) — joka lisättiin komennolla:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol eli **Model Context Protocol (MCP)** on avoin standardi, jonka avulla agentti voi löytää ja kutsua
ulkoisia työkaluja yhdenmukaisen rajapinnan kautta. **Isännöidyt MCP-työkalut** antavat Foundryn kutsua MCP-palvelinta
agentin puolesta. Tuotantokäytössä kaksi hallintakeinoa ovat tärkeitä:

- **`approval_mode`** — määrittää, onko ihmiskäyttäjän/hyväksyttävä jokainen työkalukutsu.
  - `never_require` on kätevä luotetulle, vain luku -käyttöön tarkoitetulle palvelimelle, kuten Microsoft Learnille.
  - Jos palvelimet voivat **kirjoittaa tietoja** tai käyttää arkaluonteisia järjestelmiä, vaadi hyväksyntä, jotta kutsu
    tarkistetaan ennen sen suorittamista. Tämä on **hyväksyntätyönkulkusi**.
- **Palvelinten sallittujen luettelo** — yhdistä vain tarkistamiisi ja luottamiisi MCP-palvelimiin. Käsittele MCP
  URL-osoitetta kuten mitä tahansa muuta tuotantoriippuvuutta.

> **Suunnittelutehtävä:** muuta käytäntö paperilla muotoon `always_require`. Missä näyttäisit
> työkalun nimen ja argumentit, tunnistaisit hyväksyjän ja välittäisit hänen hyväksyntänsä tai hylkäyksensä
> takaisin agentille? Oppitunnin 4 pelkkään tekstiin perustuva ChatKit-sovitin ei **toteuta** tätä edestakaista viestintää;
> pelkkä lipun vaihtaminen ei luo vahvistuskäyttöliittymää.

---

## Vahvistettu

Tarkistettu 10. joulukuuta 2026 käyttäen versiota `azd` 1.40.2 ja versiota `azure.ai.agents` 1.3.1 tilapäistä
Microsoft Foundry -projektia ja oppitunnin 4 agenttia vasten.

- **Suoritettu käytännössä:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` ja `delete --force`.
- **Suoritettu käytännössä SDK:n kautta, ei CLI:llä:** istunnon luonti, luetteloiminen ja näyttäminen. Testikoneen kirjautumisviiveet saivat vastaavat
  komennot `azd ai agent sessions create`, `list` ja `show` epäonnistumaan ajoittain, joten
  kohdassa [Käyttöönotetun isännöidyn agentin operointi](#operate-a-deployed-hosted-agent) ei ole
  näiden kolmen alikomennon osalta testattu käytännössä (vaikka ne löytyvät CLI-ohjeesta).
- **Ei suoritettu:** standardimääritystä Capability Hostien kanssa (kohdissa 3–5), omia tallennusresursseja eikä
  hallinnan tarkistuslistaa. Käsittele näitä osioita suunnitteluohjeina ja tarkista jokainen komento linkitetystä
  Learn-sivusta ennen sen suorittamista omassa ympäristössäsi.

---

## Käytännön harjoitukset

1. **Luokittele tilanne.** Päätä kunkin seuraavan tilanteen kohdalla, onko kyseessä *perus-* vai *standardimääritys* ja perustele päätöksesi:
   (a) hackathon-esittely, (b) terveydenhuollon perehdytysavustaja, joka käsittelee henkilötietoja, (c) sisäinen
   UKK-botti, (d) pankin agentti, jonka kaikkien tietojen on pysyttävä alueella.
2. **Kartoita tallennus.** Luettele oppitunnin 4 agentin kohdalla, mikä capability host -ominaisuus tallentaisi
   sen (a) keskusteluhistorian, (b) ladatut työntekijätiedostot, (c) vektoriupotukset.
3. **Suunnittele hyväksyntätyönkulku.** Lisää agenttiin hypoteettinen Jira-lipun luontiin tarkoitettu MCP-työkalu.
   Mitä `approval_mode` käyttäisit ja miksi?
4. **Kustannusten ja hyötyjen välinen kompromissi.** Kirjoita kaksi tai kolme virkettä siitä, miten kustannukset muuttuvat, kun siirrytään perusmäärityksestä
   standardimääritykseen paljon liikennettä käsittelevän agentin kohdalla.
5. **Luokittele tilanne: kehoteagentti, kehoteagentti + Copilot-kehikko vai isännöity agentti.**
   Valitse sopiva vaihtoehto tilanteeseen (a) UKK, jossa käytetään tuettuja hakutyökaluja, (b) vain esikatselussa toimiva kokeilu, joka tutkii
   tiedostoja taitojen ja komentotulkin komentojen avulla, ja (c) tuotantokäyttöön tarkoitettu perehdytyksen työnkulku, jossa on mukautettu
   väliohjelmisto, hyväksynnät ja asiantuntijoille siirrot. Selitä, kuka vastaa orkestroinnista ja miksi
   Microsoft Copilot -kehikon **(esikatseluversio)** Foundryssa ei sovellu tuotantokäyttöön.

---

## Resurssit

- [Standardimäärityksen Bicep-malli ja edellytykset](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hostit — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Agentin standardimääritys (sisäänrakennettu valmius yrityskäyttöön)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Käytä omia resurssejasi](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Agenttiympäristön määrittäminen (perus- vai standardimääritys)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Yksityisen verkon määrittäminen Foundry Agent Servicelle](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Yhteyden lisääminen projektiin](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP -palvelin](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Servicen yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Kehoteagentit Foundry Agent Servicessä](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot -kehikon käyttäminen kehoteagenttien kanssa (esikatselu)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot -kehikkoa ja isännöityjen agenttien vikasietoisuutta koskeva ilmoitus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot -kehikon avulla toimivat agentit Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilotin deklaratiivisten ja mukautetun moottorin agenttien vertailu](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworkin integrointi Foundry Agent Serviceen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pitkäkestoisten isännöityjen agenttien vikasietoisuus](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Servicen verkkovaihtoehdot](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Isännöity agentti omassa AKS-klusterissasi (esikatselu)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — katso [Oppitunti 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studion kehikot](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Päivittäminen Microsoft Copilot -kehikkoon Copilot Studiossa (esikatselu)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Siivous:** Jos otit käyttöön erillisen harjoitusympäristön, tarkista sen resurssit ja poista harjoitusympäristön
resurssiryhmä, kun olet valmis. Pelkän agentin poistaminen ei lopeta sen omien
haku-, tietokanta-, tallennus- tai valvontaresurssien laskutusta. Älä poista jaettuja resursseja.

**Edellinen:** [Oppitunti 4 — Agentin käyttöönotto](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Seuraava:** [Oppitunti 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->