# Oppitunti 1: Tekoälyagentin suunnittelu

Tällä oppitunnilla suunnittelet avustajan kehittäjän ensimmäiselle työviikolle. Valitset agenttityypin, päätät, kuka vastaa asiantuntijoiden välisestä reitityksestä, ja yhdistät perehdytystehtävät niiden tarvitsemiin työkaluihin ja tietoihin.

> **Ennen kurssin aloittamista.** Tämä ensimmäinen oppitunti on käsitteellinen – siinä ei suoriteta koodia.
> Oppitunnista [Oppitunti 2](../lesson-2-agent-development/README.md) alkaen tarvitset: **Azure
> tilaus** ja pääsyn palveluun **Microsoft Foundry**, käyttöönotetun **`gpt-5.1` mallin**
> (`gpt-5-codex` koodaustehtäviä varten), **Python 3.12+**, sekä **Azure CLI**
> (`az login`). Katso [Tarvittavat asiat](../README.md#what-you-need) kurssin README-tiedostosta, josta löydät täydellisen
> luettelon ja linkit.

## Mitä tekoälyagentit ovat?

![Mitä tekoälyagentit ovat?](../../../translated_images/fi/what-are-ai-agents.47a544a1d03481ab.webp)

Agentti käyttää mallia ja ohjeita päättääkseen, miten tehtävä suoritetaan. Esimerkiksi kun uusi työntekijä kysyy ”Kuka johtaa tiimiäni?”, työntekijäagentin pitäisi etsiä vastaus eikä arvata.

- **Malli ja ohjeet:** Malli tulkitsee pyynnön; ohjeissa kerrotaan sen tehtävä ja milloin sen tulee tarkistaa hakemisto.
- **Työkalut:** Työkalun avulla agentti voi tehdä mallin ulkopuolisia asioita, kuten etsiä tiedostosta tai pyytää API:lta avoimet tehtävät.
- **Keskustelun tila:** Tila säilyttää kontekstin vuorojen välillä. Tietojen muistaminen erillisten keskustelujen välillä vaatii nimenomaisen tallennus- ja hakuratkaisun; se ei tapahdu automaattisesti.

## Agenttityypin valitseminen

Ennen työkalujen valitsemista päätä, kuinka suuren osan agentista haluat omistaa itse. Microsoft kuvaa agenttien
tyyppejä kullakin alustalla, joten Foundry-kehoteagentti ja Microsoft 365:n deklaratiivinen agentti
eivät ole keskenään vaihdettavia nimityksiä. Aloita tästä tuotantoon liittyvästä kysymyksestä: **kuka omistaa orkestroinnin
ja suoritusympäristön – Microsoft vai sinä?** Orkestrointi on logiikkaa, joka valitsee seuraavan mallikutsun,
työkalun, asiantuntijan tai hyväksyntävaiheen. Hallittu isännöinti ei välttämättä tarkoita, että Microsoft omistaa tämän
logiikan: isännöity agentti suorittaa koodisi Foundryn hallinnoimassa infrastruktuurissa.

### Aloita alustasta ja omistusrajasta

Käytä tätä yleiskatsausta hallinnan tason sovittamiseen perehdytysskenaarioosi sen sijaan, että
valitsisit oletusarvoisesti joustavimman vaihtoehdon.

| Alusta ja vaihtoehto | Mitä sinä tarjoat | Kuka omistaa orkestroinnin ja suorituksen? | Valitse, kun |
|---|---|---|---|
| **Foundry Agent Service: kehoteagentti** | Malli, ohjeet ja tuetut työkalut tallennettuina versioituun määritykseen | Foundry suorittaa agentin ja koordinoi sen mallia ja työkaluja; sinä kutsut sitä Responses API:n kautta | Ohjeet ja tuetut työkalut riittävät tehtävään, eikä mukautettua suoritusympäristön koodia tarvita |
| **Foundry Agent Service: äänipohjainen kehoteagentti** | Ääniagentin määritys | Foundry hallitsee orkestroinnin; asiakkaat muodostavat yhteyden Voice Liven kautta | Tarvitset reaaliaikaista puhevuorovaikutusta isännöimättä ääniorkestrointia |
| **Foundry Agent Service: isännöity agentti** | Koodisi ja kehys paketoituna säilöksi | Omistat sovelluslogiikan; Foundry tarjoaa päätepisteen, identiteetin, skaalauksen, istunnot ja havaittavuuden | Tarvitset mukautettua orkestrointia, väliohjelmistoa, tilanhallintaa, haarautumista, ihmisten hyväksyntöjä tai moniagenttisia työnkulkuja |
| **Microsoft 365 Copilot: deklaratiivinen agentti** | Ohjeet, tietämys ja toiminnot | Copilot tarjoaa orkestroijansa ja mallinsa ilman erillisen moottorin isännöintiä | Haluat laajentaa Copilotia sen nykyisen orkestroinnin ja Microsoft 365:n hallintatoimintojen puitteissa |
| **Microsoft 365 Copilot: mukautettu moottoriagentti** | Omat mallisi ja orkestrointisi | Omistat moottorin ja järjestät isännöinnin Microsoft 365:n ulkopuolella | Tarvitset monimutkaisia tai itsenäisiä työnkulkuja tai agenttien välistä yhteistyötä |

Tämä kurssi käyttää **Microsoft Foundrya**. Isännöity agentti voi käyttää Microsoft Agent Frameworkia,
LangGraphia, OpenAI Agents SDK:ta tai muuta kehystä; säilö on käyttöönoton raja,
ei vaatimus käyttää jotakin tiettyä orkestrointikirjastoa. Isännöityjen agenttien pitkäkestoisen toiminnan häiriönsieto tuli yleisesti saataville
päivänä **28. lokakuuta 2026**. Tämä saatavuus ei tee jokaisesta
sovelluksesta automaattisesti häiriönsietokykyistä: suunnittele palautuminen ja päällekkäisten toimintojen käsittely.

Responses API:n suora **kutsuminen** on toinen vaihtoehto, kun sovelluksesi omistaa agentin
määrittelyn eikä tarvitse tallennettua agenttiresurssia. Älä sekoita tätä mallia versioidun
kehoteagentin tai isännöidyn sovelluksen käyttöönottoon. Foundryn deklaratiivisten työnkulkujen (esikatselu) poistui käytöstä
alkaen **1. joulukuuta 2026**; uusien mukautettujen työnkulkujen osalta; käytä koodipohjaista orkestrointia ja Microsoft
Agent Frameworkia isännöidyssä agentissa.

### Käsittele Microsoft Copilot -harnessia suoritusympäristön valintana

Microsoftin hallinnoima **Microsoft Copilot -harness** tarjoaa agenttisilmukan. Se valitsee vaiheet työn edetessä,
kutsuu työkaluja, käyttää uudelleenkäytettäviä taitoja, käsittelee tiedostoja hiekkalaatikossa ja
delegoi rajattuja tehtäviä sisäänrakennetuille aliagenteille. Se ei ole Foundryn neljäs agenttityyppi.

Foundryssa harness siirtyi **julkiseen esikatseluun 28. lokakuuta 2026**. Valitse se
**kehoteagentille** joka tarvitsee monivaiheista työkalu-, taito-, tiedosto- tai komentotyöskentelyä ilman, että tiimisi
joutuu ylläpitämään silmukkaa. Resurssi pysyy kehoteagenttina, jota kutsutaan sen agenttikohtaisen
Responses API -päätepisteen kautta. Sen ominaisuuksiin kuuluvat tiedostojärjestelmä-, komentotulkki-, verkkohaku- ja aliagenttityökalut,
kansioihin pakatut taidot `SKILL.md` sekä yhteensopivat MCP-työkalut. Jokaisella keskustelulla on oma
erillinen hiekkalaatikkotyötila.

> **Tärkeä huomio:** Valitse Foundryssa Microsoft Copilot -harness **(esikatselu)** vain
> agenttia luotaessa; olemassa olevan agentin vaihtaminen ei ole tuettua. Oman mallin tuominen ei ole
> tuettua tässä suoritusympäristössä. Microsoft ei suosittele esikatselua tuotantokuormille.

Vertaa kahta suoritusympäristöä [tallennetun agentin laboratoriossa](../lesson-2-agent-development/saved-agents/README.md):
pyydä ensin oletusarvoiselta kehoteagentilta tarkistuslista, pyydä sitten harnessia tallentamaan sellainen ja lukemaan se seuraavalla vuorolla.

Copilot Studio tarjoaa myös Microsoft Copilot -harnessin vakiomallisen harnessin rinnalla.
Luonnollisen kielen avulla luominen **(esikatselu)** korvaa aiheiden eksplisiittisen luomisen; taidot korvaavat
kehote-työkalut, ja hookit korvaavat aiheet elinkaaren toiminnallisuudessa. Mukana ovat natiivi Code
Interpreter ja muisti **(esikatselu)**, käytön mukaan laskutettavalla hinnoittelulla **Copilot Creditsissä**.
Studion päivitys **(esikatselu)** voi luoda uuden harness-agentin vakiomuotoisesta agentista; älä
oleta, että Foundryn valintarajoitukset pätevät samalla tavalla kaikilla alustoilla.

### Pidä tuotantopäätökset erillään

Valitse Microsoftin hallinnoima silmukka, kun tuettu toiminta riittää. Valitse isännöity agentti,
kun sinun on omistettava kehys, orkestrointi, väliohjelmisto, riippuvuudet tai prosessimalli.
Kummassakin tapauksessa tarkista identiteetit, työkalujen käyttöoikeudet, hyväksyntärajat, jäljitys ja kustannukset ennen
käyttöönottoa. Hallittu suoritusympäristö ei poista vastuutasi työkalujesi toiminnasta.

Microsoft 365 -käyttäjille deklaratiiviset agentit perivät Microsoft 365:n tietoturva-, vaatimustenmukaisuus- ja
vastuullisen tekoälyn hallintatoiminnot. Mukautetut moottoriagentit antavat sinulle hallinnan, mutta moottorisi tietoturvaan
ja vaatimustenmukaisuuteen liittyvät vastuut jäävät sinulle. Foundry-agentit voidaan myös julkaista
Teamsiin ja Microsoft 365 Copilotiin: se, missä käyttäjät kohtaavat agentin, ei määritä, kuka omistaa sen moottorin.

> **Tärkeä huomio:** Haluatko Microsoftin suorittavan päätössilmukan? Valitse deklaratiivinen agentti tai Foundryn
> kehoteagentti; harkitse Copilot-harnessin **(esikatselua)** Foundryssa vasta, kun hyväksyt sen
> esikatseluehdot. Haluatko omistaa tämän silmukan? Valitse mukautettu moottoriagentti tai Foundryn isännöity agentti.

### Miksi tällä kurssilla käytetään isännöityä agenttia

Kehittäjien perehdytysagenttisi kattaa **työntekijöiden haun,**, **tehtäväsuositukset** ja
**koodiavustajan** vastuut. Microsoft Agent Frameworkin avulla voit omistaa niiden reitityksen,
siirrot ja moniagenttisen orkestroinnin sen sijaan, että olisit riippuvainen kiinteästä hallitusta silmukasta. **Siksi
Oppitunnissa 4 otetaan käyttöön isännöity agentti.** Käyttöönotto alkaa tarkoituksella yhdestä työkaluja käyttävästä
agentista, joka kattaa työntekijöiden haun, oppimisen ja koodauksen, ei koko asiantuntijatyönkulkua; oppitunneilla 2–3
opetetaan siirtoja ja oppitunnilla 7 lisätään verkotetut vertaisagentit. Isännöity agentti säilyttää tämän mukautettuun
orkestrointiin johtavan polun ilman, että sinun tarvitsee itse hallita isännöinnin infrastruktuuria.

## Tekoälyagenttimme käyttötapaus

![Mitä rakennamme?](../../../translated_images/fi/what-are-we-building.1ff3b9a752eb8570.webp)

Tällä kurssilla rakennamme tekoälyagenttisovelluksen, joka auttaa uusia kehittäjiä perehtymään tekoälyagenttien kehitystiimiimme!

Ennen kehitystyön aloittamista ensimmäinen askel onnistuneen tekoälyagenttisovelluksen luomisessa on määritellä selkeät skenaariot sille, miten odotamme käyttäjien työskentelevän tekoälyagenttiemme kanssa.

Tässä sovelluksessa käsittelemme seuraavia skenaarioita:

**Skenaario 1**:  Uusi työntekijä liittyy organisaatioomme ja haluaa tietää lisää tiimistä, johon hän liittyi, sekä siitä, miten tiimiin saa yhteyden.

**Skenaario 2:** Uusi työntekijä haluaa tietää, mikä olisi paras ensimmäinen tehtävä, jonka parissa hän voisi aloittaa työskentelyn.

**Skenaario 3:** Uusi työntekijä haluaa kerätä oppimateriaaleja ja koodiesimerkkejä, jotka auttavat häntä pääsemään alkuun tämän tehtävän suorittamisessa.

## Työkalujen ja palveluiden tunnistaminen

Nyt kun olemme luoneet nämä skenaariot, seuraavaksi yhdistämme ne työkaluihin ja palveluihin, joita tekoälyagenttimme tarvitsevat tehtävien suorittamiseen.

Tämä kuuluu kontekstin suunnitteluun, sillä keskitymme varmistamaan, että tekoälyagenteillamme on oikea konteksti oikeaan aikaan tehtävien suorittamiseksi.

Käydään skenaariot läpi yksi kerrallaan ja tehdään hyvää agenttisuunnittelua luettelemalla kunkin agentin tehtävä, työkalut ja halutut tulokset.

![Agenttien suunnittelu](../../../translated_images/fi/agent-design.07edb7ae37f47803.webp)

### Skenaario 1 – työntekijöiden hakuagentti

**Tehtävä** - Vastaa organisaation työntekijöitä koskeviin kysymyksiin, kuten aloituspäivä, nykyinen tiimi, sijainti ja viimeisin tehtävänimike.

**Työkalut** - Nykyisten työntekijöiden luettelo ja organisaatiokaavio tietovarastossa

**Tulokset** - Pystyy hakemaan tietoja tietovarastosta vastatakseen yleisiin organisaatiota koskeviin kysymyksiin ja työntekijöitä koskeviin erityiskysymyksiin.

### Skenaario 2 – tehtäväsuositusagentti

**Tehtävä** - Uuden työntekijän kehittäjäkokemuksen perusteella ehdota 1–3 tehtävää, joiden parissa uusi työntekijä voi työskennellä.

**Työkalut** - GitHub MCP Server avointen tehtävien hakemiseen ja kehittäjäprofiilin muodostamiseen

**Tulokset** - Yhdistää kehittäjän viimeaikaiset näkyvät commitit avoimiin tehtäviin hänen määrittämässään repositoriossa. Jos käytettävissä oleva historia on liian lyhyt suosituksen tekemiseen, selittää, mitä puuttuu.

### Skenaario 3 – koodiavustaja-agentti

**Tehtävä** - Tutkii tehtäväsuositusagentin suosittelemia avoimia tehtäviä, tarjoaa resursseja ja luo koodinpätkiä työntekijän avuksi.

**Työkalut** - Microsoft Learn MCP resurssien löytämiseen; koodausmalli mukautettujen koodinpätkien luomiseen.

**Tulokset** - Jos pyydät lisää koodausapua, työnkulku käyttää Microsoft Learn MCP:tä
resurssien etsimiseen ja siirtää sitten tehtävän koodausagentille, joka luo koodinpätkiä selityksineen.
Toimitukseen sisältyvä koodausesimerkki luo koodia mallin avulla; se ei suorita kyseistä koodia Code
Interpreterissä.

## Agenttisovelluksemme arkkitehtuurin suunnittelu

Nyt kun olemme määritelleet kunkin agentin, luodaan arkkitehtuurikaavio, joka auttaa ymmärtämään, miten agentit toimivat yhdessä ja erikseen tehtävän mukaan:

![Agenttiarkkitehtuuri](../../../translated_images/fi/agent-architecture.4fd5efa371e77a3c.webp)

Oppitunnilla 2 GitHub-tehtäväsuositin toimii erillään. Kopioi suositeltu tehtävä perehdytysprosessiin, jos haluat apua sen tutkimiseen tai koodaamiseen. Työnkulku itse reitittää työntekijä-, oppimis- ja koodausasiantuntijoiden välillä.

## Seuraavat vaiheet

Nyt kun olemme suunnitelleet kunkin agentin ja agenttijärjestelmämme, siirrytään seuraavaan oppituntiin kehittämään näitä agentteja!

## Resurssit

- [Foundry Agent Servicen yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Kehoteagentit Foundry Agent Servicessä](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot -harnessin käyttö kehoteagenttien kanssa (esikatselu)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot -harnessin esittely ja isännöityjen agenttien häiriönsietokyky](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot -harnessin käyttämät agentit Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklaratiivisten ja mukautettujen moottoriagenttien vertailu Microsoft 365 Copilotissa](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworkin integrointi Foundry Agent Serviceen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundryn deklaratiivisten työnkulkujen käytöstä poisto ja siirto](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Pitkäkestoisten isännöityjen agenttien häiriönsietokyky](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Seuraava:** [Oppitunti 2 — Agenttien kehittäminen](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->