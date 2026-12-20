# Oppitunti 1: Tekoälyagentin suunnittelu

Tällä oppitunnilla suunnittelet avustajan kehittäjän ensimmäiselle työviikolle. Valitset agenttityypin, päätät, kuka vastaa tehtävien ohjaamisesta asiantuntijoiden välillä, ja määrität kullekin perehdytystehtävälle tarvittavat työkalut ja tiedot.

> **Ennen kurssin aloittamista.** Tämä ensimmäinen oppitunti käsittelee periaatteita, eikä sillä ajeta koodia.
> Tarvitset [oppitunnista 2](../lesson-2-agent-development/README.md) lähtien seuraavat: **Azure
> tilaus** jolla on käyttöoikeus palveluun **Microsoft Foundry**, käyttöön otettu **`gpt-5.1` malli**
> (`gpt-5-codex` koodaustehtäviä varten), **Python 3.12+**, sekä **Azure CLI**
> (`az login`). Katso [Mitä tarvitset](../README.md#what-you-need) kurssin README-tiedostosta, josta löydät täydellisen
> luettelon ja linkit.

## Mitä tekoälyagentit ovat?

![Mitä tekoälyagentit ovat?](../../../translated_images/fi/what-are-ai-agents.47a544a1d03481ab.webp)

Agentti käyttää mallia ja ohjeita päättääkseen, miten tehtävä suoritetaan. Kun uusi työntekijä esimerkiksi kysyy ”Kuka johtaa tiimiäni?”, työntekijäagentin tulee etsiä vastaus eikä arvata.

- **Malli ja ohjeet:** Malli tulkitsee pyynnön; sen ohjeissa kerrotaan, mikä sen tehtävä on ja milloin sen tulee käyttää hakemistoa.
- **Työkalut:** Työkalun avulla agentti voi tehdä mallin ulkopuolisia toimia, kuten hakea tietoa tiedostosta tai pyytää ohjelmointirajapinnalta avoimia tehtäviä.
- **Keskustelun tila:** Tila välittää kontekstia keskusteluvuorojen välillä. Tiedon muistaminen erillisten keskustelujen välillä edellyttää tallennuksen ja haun erillistä suunnittelua; se ei tapahdu automaattisesti.

<a id="choosing-an-agent-type"></a>

## Agenttityypin valitseminen

Ennen työkalujen valitsemista päätä, kuinka suuresta osasta agenttia haluat itse vastata. Microsoft kuvaa agenttien
tyypit kunkin alustan yhteydessä, joten Foundryn kehoteagentti ja Microsoft 365:n deklaratiivinen agentti
eivät ole samaa tarkoittavia nimityksiä. Aloita tästä tuotantoa koskevasta kysymyksestä: **kuka vastaa orkestroinnista
ja suoritusympäristöstä – Microsoft vai sinä?** Orkestrointi on logiikkaa, joka valitsee seuraavan mallikutsun,
työkalun, asiantuntijan tai hyväksyntävaiheen. Hallittu isännöinti ei välttämättä tarkoita, että Microsoft vastaa tästä
logiikasta: isännöity agentti suorittaa koodiasi Foundryn hallitsemassa infrastruktuurissa.

### Aloita alustasta ja vastuunjaosta

Tämän yleiskatsauksen avulla voit sovittaa hallinnan määrän perehdytysskenaarioosi sen sijaan, että
valitsisit oletusarvoisesti joustavimman vaihtoehdon.

| Alusta ja vaihtoehto | Mitä toimitat | Kuka vastaa orkestroinnista ja suorituksesta? | Valitse tämä, kun |
|---|---|---|---|
| **Foundry Agent Service: kehoteagentti** | Malli, ohjeet ja tuetut työkalut versionoituna määrityksenä | Foundry suorittaa agentin ja koordinoi sen mallia ja työkaluja; kutsut sitä Responses API -rajapinnan kautta | Ohjeet ja tuetut työkalut riittävät tehtävään ilman mukautettua suoritusympäristön koodia |
| **Foundry Agent Service: puhepohjainen kehoteagentti** | Puheagentin määritykset | Foundry hallitsee orkestrointia; asiakkaat muodostavat yhteyden Voice Liven kautta | Tarvitset reaaliaikaista puhevuorovaikutusta ilman puheen orkestroinnin omaa isännöintiä |
| **Foundry Agent Service: isännöity agentti** | Oma koodisi ja sovelluskehyksesi konttiin pakattuna | Vastaat sovelluslogiikasta; Foundry tarjoaa päätepisteen, identiteetin, skaalauksen, istunnot ja havainnoitavuuden | Tarvitset mukautettua orkestrointia, väliohjelmistoja, tilanhallintaa, haarautumista, ihmisen hyväksyntöjä tai usean agentin työnkulkuja |
| **Microsoft 365 Copilot: deklaratiivinen agentti** | Ohjeet, tietosisällöt ja toiminnot | Copilot tarjoaa orkestrointikomponentin ja mallit ilman erillistä moottorin isännöintiä | Haluat laajentaa Copilotia sen nykyisen orkestroinnin ja Microsoft 365:n hallintatoimintojen puitteissa |
| **Microsoft 365 Copilot: mukautetun moottorin agentti** | Omat mallisi ja orkestrointisi | Vastaat moottorista ja järjestät isännöinnin Microsoft 365:n ulkopuolella | Tarvitset monimutkaisia tai itsenäisiä työnkulkuja tai agenttien välistä yhteistyötä |

Tällä kurssilla käytetään palvelua **Microsoft Foundry**. Isännöity agentti voi käyttää esimerkiksi Microsoft Agent Frameworkia,
LangGraphia tai OpenAI Agents SDK:ta; kontti määrittää käyttöönoton rajan
eikä edellytä tietyn orkestrointikirjaston käyttöä. Isännöityjen
agenttien pitkäkestoisen toiminnan palautumiskyky tuli yleisesti saataville **28. lokakuuta 2026**. Tämä ei kuitenkaan tee jokaisesta
sovelluksesta automaattisesti vikasietoista: huomioi palautuminen ja päällekkäisten toimintojen käsittely suunnittelussa.

Myös **Responses API -rajapinnan suora kutsuminen** on vaihtoehto, kun sovelluksesi vastaa
määrittelystä eikä tarvitse tallennettua agenttiresurssia. Älä sekoita tätä toimintamallia
versionoidun kehoteagentin tai isännöidyn sovelluksen käyttöönottoon. Foundryn deklaratiiviset työnkulut (esikatselu) poistuivat käytöstä
päivänä **1. joulukuuta 2026**; käytä uusissa mukautetuissa työnkuluissa koodipohjaista orkestrointia Microsoft
Agent Frameworkin avulla isännöidyssä agentissa.

### Käsittele Microsoft Copilot harnessia suoritusympäristön valintana

Microsoftin hallitseman agenttisilmukan tarjoaa **Microsoft Copilot harness** . Se valitsee vaiheita
työn edetessä, kutsuu työkaluja, soveltaa uudelleenkäytettäviä taitoja, käsittelee tiedostoja hiekkalaatikossa ja
delegoi rajattuja tehtäviä sisäänrakennetuille aliagenteille. Se ei ole neljäs Foundry-agenttityyppi.

Foundryssa harness tuli **julkiseen esikatseluun 28. lokakuuta 2026**. Valitse se
**kehoteagentille** joka tarvitsee monivaiheista työskentelyä työkalujen, taitojen, tiedostojen tai komentojen parissa ilman, että
tiimisi ylläpitää silmukkaa. Resurssi pysyy kehoteagenttina, jota kutsutaan sen agenttikohtaisen
Responses API -päätepisteen kautta. Sen ominaisuuksiin kuuluvat tiedostojärjestelmä-, komentotulkki-, verkkohaku- ja aliagentti-
työkalut, kansioihin nimeltä `SKILL.md` paketoidut taidot sekä yhteensopivat MCP-työkalut. Jokaisella keskustelulla on
erillinen hiekkalaatikkoon rajattu työtila.

> **Keskeinen huomio:** Valitse Foundryssa Microsoft Copilot harness **(esikatselu)** vain
> agenttia luodessasi; olemassa olevan agentin vaihtamista ei tueta. Oman mallin tuomista ei
> tueta tässä suoritusympäristössä. Microsoft ei suosittele esikatseluversiota tuotantokäyttöön.

Vertaa kahta suoritusympäristöä [tallennetun agentin harjoituksessa](../lesson-2-agent-development/saved-agents/README.md):
pyydä ensin oletuskehoteagentilta tarkistuslista ja pyydä sitten harnessia tallentamaan lista ja lukemaan se seuraavalla vuorolla.

Copilot Studio tarjoaa myös Microsoft Copilot harnessin tavallisen harnessinsa rinnalla.
Luonnollisen kielen avulla luominen **(esikatselu)** korvaa aiheiden erillisen määrittelyn; taidot korvaavat
kehotetyökalut ja koukut korvaavat aiheet elinkaaren aikaisen toiminnan määrittelyssä. Se sisältää sisäänrakennetun Code
Interpreterin ja muistin **(esikatselu)**, joiden käytön mukaan veloitetaan **Copilot Credits -yksiköitä**.
Studion päivitystoiminto **(esikatselu)** voi luoda uudella harnessilla toimivan agentin tavallisesta agentista; älä
oleta, että Foundryn valintarajoitukset pätevät samalla tavalla eri alustoilla.

### Pidä tuotantopäätökset erillään

Valitse Microsoftin hallitsema silmukka, kun tuetut toiminnot riittävät. Valitse isännöity agentti,
kun haluat vastata itse sovelluskehyksestä, orkestroinnista, väliohjelmistoista, riippuvuuksista tai prosessimallista.
Tarkista kummassakin tapauksessa identiteetit, työkalujen käyttöoikeudet, hyväksyntärajat, jäljitys ja kustannukset ennen
käyttöönottoa. Hallittu suoritusympäristö ei poista vastuuta siitä, mitä työkalusi tekevät.

Microsoft 365 -käyttäjille tarkoitetut deklaratiiviset agentit perivät Microsoft 365:n tietoturvaan, vaatimustenmukaisuuteen ja
vastuulliseen tekoälyyn liittyvät hallintatoiminnot. Mukautetun moottorin agentit antavat sinulle hallinnan, mutta vastaat itse moottorisi tietoturvasta
ja vaatimustenmukaisuudesta. Foundry-agentteja voi julkaista myös Microsoft
Teamsiin ja Microsoft 365 Copilotiin: agentin käyttöpaikka ei määritä, kuka vastaa sen moottorista.

> **Keskeinen huomio:** Haluatko Microsoftin suorittavan päätöksentekosilmukan? Valitse deklaratiivinen agentti tai Foundryn
> kehoteagentti; harkitse Copilot harnessia **(esikatselu)** Foundryssa vasta hyväksyttyäsi sen
> esikatseluehdot. Haluatko vastata silmukasta itse? Valitse mukautetun moottorin agentti tai Foundryn isännöity agentti.

### Miksi tällä kurssilla käytetään isännöityä agenttia

Kehittäjien perehdytysagenttisi kattaa seuraavat vastuualueet: **työntekijähaku**, **tehtävien suosittelu** ja
**koodausavustaja** . Microsoft Agent Frameworkin avulla voit itse vastata niiden välisestä reitityksestä,
tehtävien siirroista ja usean agentin orkestroinnista sen sijaan, että olisit riippuvainen kiinteästä hallitusta silmukasta. **Tästä syystä
oppitunnilla 4 otetaan käyttöön isännöity agentti.** Käyttöönotto aloitetaan tarkoituksella yhdellä työkaluja käyttävällä
agentilla, joka kattaa työntekijähaun, oppimisen ja koodaamisen, eikä täydellä asiantuntijatyönkululla; oppitunneilla 2–3
opitaan tehtävien siirrot, ja oppitunnilla 7 lisätään verkotetut vertaisagentit. Isännöity agentti mahdollistaa siirtymisen mukautettuun
orkestrointiin ilman, että sinun tarvitsee hallita isännöintiinfrastruktuuria itse.

## Tekoälyagentin käyttötapaus

![Mitä rakennamme?](../../../translated_images/fi/what-are-we-building.1ff3b9a752eb8570.webp)

Tällä kurssilla rakennamme tekoälyagenttisovelluksen, joka auttaa uusia kehittäjiä perehtymään työhön tekoälyagenttien kehitystiimissämme!

Ennen kehitystyön aloittamista ensimmäinen askel onnistuneen tekoälyagenttisovelluksen luomisessa on määrittää selkeät skenaariot siitä, miten käyttäjien odotetaan työskentelevän tekoälyagenttiemme kanssa.

Tässä sovelluksessa käsittelemme seuraavia skenaarioita:

**Skenaario 1**:  Uusi työntekijä liittyy organisaatioomme ja haluaa tietää lisää uudesta tiimistään ja siitä, miten hän voi olla yhteydessä sen jäseniin.

**Skenaario 2:** Uusi työntekijä haluaa tietää, mikä olisi hänelle paras ensimmäinen tehtävä.

**Skenaario 3:** Uusi työntekijä haluaa kerätä oppimisresursseja ja koodiesimerkkejä, jotka auttavat häntä aloittamaan tehtävän suorittamisen.

## Työkalujen ja palvelujen tunnistaminen

Nyt kun olemme määrittäneet skenaariot, seuraava vaihe on yhdistää ne työkaluihin ja palveluihin, joita tekoälyagenttimme tarvitsevat tehtävien suorittamiseen.

Tämä prosessi kuuluu kontekstisuunnitteluun, sillä keskitymme varmistamaan, että tekoälyagenteillamme on oikea konteksti oikeaan aikaan tehtävien suorittamista varten.

Käydään skenaariot läpi yksi kerrallaan ja suunnitellaan agentit huolellisesti luettelemalla kunkin agentin tehtävä, työkalut ja tavoitellut tulokset.

![Agenttien suunnittelu](../../../translated_images/fi/agent-design.07edb7ae37f47803.webp)

### Skenaario 1 – työntekijähakuagentti

**Tehtävä** – Vastata organisaation työntekijöitä koskeviin kysymyksiin, jotka liittyvät esimerkiksi aloituspäivään, nykyiseen tiimiin, sijaintiin ja edelliseen tehtävään.

**Työkalut** – Nykyisten työntekijöiden luettelon ja organisaatiokaavion sisältävä tietovarasto

**Tulokset** – Pystyy hakemaan tietovarastosta tietoja vastatakseen yleisiin organisaatiota koskeviin kysymyksiin ja tiettyjä työntekijöitä koskeviin kysymyksiin.

### Skenaario 2 – tehtävien suositteluagentti

**Tehtävä** – Ehdottaa uuden työntekijän kehityskokemuksen perusteella 1–3 tehtävää, joiden parissa hän voi työskennellä.

**Työkalut** – GitHub MCP Server avoimien tehtävien hakemiseen ja kehittäjäprofiilin rakentamiseen

**Tulokset** – Yhdistää kehittäjän viimeaikaiset näkyvät commitit hänen määrittämänsä repositorion avoimiin tehtäviin. Jos saatavilla oleva historia on liian lyhyt suosituksen tekemiseen, selittää, mitä puuttuu.

### Skenaario 3 – koodausavustaja-agentti

**Tehtävä** – Etsiä tehtävien suositteluagentin ehdottamien avoimien tehtävien pohjalta resursseja ja luoda koodikatkelmia työntekijän avuksi.

**Työkalut** – Microsoft Learn MCP resurssien etsimiseen; koodausmalli räätälöityjen koodikatkelmien luomiseen.

**Tulokset** – Jos pyydät lisää koodausapua, työnkulku käyttää Microsoft Learn MCP:tä
resurssien etsimiseen ja siirtää sitten tehtävän koodausagentille, joka luo koodikatkelmia selityksineen.
Mukana toimitettu koodiesimerkki luo koodia mallin avulla; se ei suorita koodia Code
Interpreterissä.

## Agenttisovelluksen arkkitehtuurin suunnittelu

Nyt kun olemme määrittäneet kaikki agenttimme, luodaan arkkitehtuurikaavio, joka auttaa ymmärtämään, miten agentit toimivat yhdessä ja erikseen tehtävästä riippuen:

![Agenttiarkkitehtuuri](../../../translated_images/fi/agent-architecture.4fd5efa371e77a3c.webp)

Oppitunnilla 2 GitHub-tehtäväsuosittelija toimii erillään. Kopioi suositeltu tehtävä perehdytystyönkulkuun, jos haluat apua sen tutkimiseen tai koodaamiseen. Työnkulku itse ohjaa tehtäviä työntekijä-, oppimis- ja koodausasiantuntijoiden välillä.

## Seuraavat vaiheet

Nyt kun olemme suunnitelleet kaikki agentit ja agenttijärjestelmämme, siirrytään seuraavaan oppituntiin, jolla kehitämme nämä agentit!

## Resurssit

- [Foundry Agent Servicen yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Servicen kehoteagentit](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot harnessin käyttö kehoteagenttien kanssa (esikatselu)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harnessin julkistus ja isännöityjen agenttien palautumiskyky](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot harnessia käyttävät agentit Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilotin deklaratiivisten ja mukautetun moottorin agenttien vertailu](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworkin ja Foundry Agent Servicen integraatio](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundryn deklaratiivisten työnkulkujen käytöstä poistaminen ja siirtyminen](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Pitkäkestoisten isännöityjen agenttien palautumiskyky](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Seuraavaksi:** [Oppitunti 2 – Agenttien kehittäminen](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->