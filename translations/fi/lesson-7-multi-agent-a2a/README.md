# Oppitunti 7: Moniagenttien orkestrointi ja agenttien välinen viestintä (A2A)

Tekijä [Oppitunti 6](../lesson-6-toolbox/README.md) voit rakentaa hallittuja työkaluja ja isännöityjä agentteja.
Todellisissa järjestelmissä käytetään kuitenkin harvoin **yhtä** agenttia. Kun järjestelmä kasvaa, yhdistelet **useita** agentteja — osa niistä on sinun
omistamiasi, osa muiden tiimien omistamia ja osa toimii kokonaan muissa organisaatioissa. Tässä oppitunnissa käsitellään sitä,
miten agentit toimivat **yhdessä**.

Olet jo tutustunut yhteen moniagenttisuunnittelun muotoon
[oppitunnin 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md):n **luovutus**
malliin, jossa triage-agentti ohjaa pyynnöt erikoisagenteille **yhden prosessin sisällä**. Tässä oppitunnissa siirrytään
yksi taso ylemmäs — aiheeseen **agenttien välinen viestintä (A2A)**, , avoimeen protokollaan agenteille, jotka toimivat itsenäisinä
**verkotettuina palveluina** ja kutsuvat toisiaan prosessi-, tiimi- ja organisaatiorajojen yli.

## Oppimistavoitteet

Oppitunnin päätteeksi osaat:

- Selittää eron **prosessinsisäisen orkestroinnin** (luovutus/työnkulkujen) ja
  **agenttien välisen (A2A)** viestinnän välillä sekä valita niistä sopivan.
- Kuvailla A2A:n rakennuspalikat: **Agent-kortti**, **taidot**, **tehtävät**, ja **löytäminen**.
- **Julkaista** Microsoft Agent Framework -agentin A2A-palveluna käyttämällä `A2AExecutor`.
- **Käyttää** etäagenttia verkotettuna vertaisena käyttämällä `A2AAgent`.
- Soveltaa A2A:han liittyviä yritystason näkökohtia: **tietoturva, identiteetti, hallinta, havainnoitavuus ja kustannukset**.

---

## Edellytykset

1. Suoritettu [Oppitunti 2](../lesson-2-agent-development/README.md) (agenttien kehitys ja orkestrointi).
2. Palvelinta varten **palvelin**, a **Microsoft Foundry** projekti, jossa on `gpt-5-codex` käyttöönotto, ja
   **Azure CLI** kirjautuneena sisään tunnistetiedoilla `az login`. Paikallinen asiakas ei tarvitse Azure-tunnistetietoja.
3. **Python 3.12+** ja kurssin riippuvuudet asennettuina (`python -m pip install -r requirements.txt`
   tietovaraston juurihakemistosta). `agent-framework-a2a` **Sovitin** on esijulkaisuversiossa; esimerkissä käytetään
   A2A Python SDK:n 1.x-versiota ja sen `http-server` lisäosaa sekä Uvicornia HTTP-palvelun ylläpitoon.
4. Aseta `FOUNDRY_PROJECT_ENDPOINT` juurihakemistossa `.env`. Jos koodauskäyttöönotollasi on mukautettu
   nimi, aseta `FOUNDRY_CODING_MODEL` tähän nimeen; oletusarvo on `gpt-5-codex`.

---

## 1. Agenttien yhteistoiminnan kaksi tapaa

Yhtä ainoaa moniagenttimallia ei ole. Valitse käyttötarpeeseesi sopiva **raja**:

| Malli | Missä agentit toimivat | Miten ne yhdistetään | Käyttötilanne |
|---------|------------------|------------------|----------|
| **Luovutus / Työnkulku** (Oppitunti 2) | Yksi prosessi, yksi koodikanta | Muistissa oleva graafi (`HandoffBuilder`, `WorkflowBuilder`) | Omistat kaikki agentit ja otat ne käyttöön yhdessä. |
| **Agenttien välinen viestintä (A2A)** (tämä oppitunti) | Erilliset palvelut, erilliset elinkaaret | Avoin **A2A-protokolla** HTTP:n kautta, löydettävissä **Agent-korttien** | Agentit ovat eri tiimien tai/organisaatioiden omistamia, skaalautuvat itsenäisesti tai ne on toteutettu eri kehysten avulla. |

Luovutus tarkoittaa **reititystä sovelluksen sisällä**. A2A tarkoittaa **agenttien yhdistämistä
itsenäisiksi palveluiksi** — agenttien vastinetta siirtymiselle funktiokutsuista mikropalveluihin.

Tässä rakentamasi mukautettu moniagenttien orkestrointi ja verkotetut A2A-vertaisagentit sopivat Foundryn
**isännöityjen agenttien** käyttötapaan; Microsoft 365 Copilotin **mukautetut moottoriagentit** tukevat myös
agenttien välisiä käyttötapauksia.
Foundryn Microsoft Copilot -testiohjelma **(esiversiossa)** voi delegoida tehtäviä sisäänrakennetuille aliagenteille, mutta
tämä ei ole sama raja kuin itsenäisesti käyttöönotetuilla, verkotetuilla A2A-vertaisagenteilla.
Foundryn [hallittu A2A-työkalu](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
on erillinen tapa **kutsua** etäagentteja: `a2a` protokollan 1.0 versio on yleisesti saatavilla;
`a2a_preview` protokollan 0.3 versio on edelleen esiversiossa. Tässä suoritat itse **palvelimen ja asiakkaan**;
eikä esimerkki ota kumpaakaan käyttöön.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Ne voidaan yhdistää.** rakentamasi orkestroija, joka käyttää `HandoffBuilder` voi sisältää **etä-A2A-agentteja**
> osallistujina — prosessinsisäinen reititys voi ohjata palveluihin, jotka toimivat missä tahansa.

---

## 2. A2A:n rakennuspalikat

A2A on **avoin protokolla** (eikä Microsoft-kohtainen), joten Microsoft
Agent Framework, LangGraph, mukautettu koodi tai toisen yrityksen teknologiapino voi käyttää A2A-agenttia. Neljä käsitettä ovat olennaisia:

- **Agent-kortti** — pieni JSON-asiakirja, joka julkaistaan osoitteessa
  `/.well-known/agent-card.json`ja jossa ilmoitetaan agentin **nimi, kuvaus, URL-osoite, versio,
  taidot ja ominaisuudet**. Näin asiakas **saa selville** etäagentin kyvyt.
- **Taidot** — agentin ilmoitetut toimintamahdollisuudet (`id`, `name`, `description`, `tags`,
  `examples`). Asiakkaat (ja mallit) käyttävät niitä päättäessään, kannattaako agenttia kutsua.
- **Tehtävät** — palvelu voi palauttaa viestin suoraan tai seurata pyyntöä **tehtävänä** (lähetetty →
  käynnissä → valmis/epäonnistunut). Tämä palvelin seuraa tehtäviä muistissa ja julkaisee agentin
  virtautettuna tekstinä **artefaktin**: eli tulosteen, jonka asiakas lukee valmiista tehtävästä.
- **Löytäminen** — asiakas, jolle annetaan vain URL-osoite, hakee Agent-kortin ja tietää, miten agenttia kutsutaan.

---

## 3. Agentin tarjoaminen A2A-palveluna — `a2a_server.py`

Palvelimen **rakentamispuoli/palvelee** koodausavustajaa kääreen avulla, jonka muodostaa `A2AExecutor`.
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` Sen Agent-kortti
ilmoittaa `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: asiakas
saa selville sekä viestin lähetyspaikan että sen koodauksen. Lisäksi palvelin liittää kaksi reittiä:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Huomaa, että agentin koodi on **ennallaan** — `A2AExecutor` sovittaa nykyisen agenttisi protokollaan.
Esimerkin `FoundryTextExecutor` säilyttää yhden Responses-virran yksityiskohdan: lopullinen
tekstin tilannevedos **korvaa** virrasta saadut katkelmat sen sijaan, että vastaus lisättäisiin toistamiseen.
Agent-kortti tekee agentista **löydettävän** kaikille A2A-asiakkaille.

---

## 4. Etäagentin käyttäminen — `a2a_client.py`

Käyttöpuoli **käyttää** etäagenttia **URL-osoitteen perusteella**, hakee sen Agent-kortin ja kutsuu sitä
täsmälleen kuten paikallista agenttia. Katso [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

Tässä `url` on luotetun palvelimen perus-URL-osoite. Jos annat vain `url` sen `A2AAgent` muodostetaan
minimaalinen kortti julkaistun kortin hakemisen sijaan.

Tämä on A2A:n koko tarkoitus: kutsujan näkökulmasta etäagentti toimii kuten mikä tahansa muu
`agent_framework` agentti, joten voit lisätä sen työnkulkuun tai siirtää sille tehtävän — vaikka se toimii
eri prosessissa ja eri koneella sekä on toisen tiimin omistama.

### Suorita kokonaisuus alusta loppuun

Suorita nämä komennot **tietovaraston juurihakemistosta**, käyttämällä kurssiympäristöä molemmissa pääteikkunoissa.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Näet koodausavustajan vastauksen saapuvan A2A-protokollan kautta. Avaa
`http://localhost:9000/.well-known/agent-card.json` selaimessa, niin näet julkaistun Agent-kortin.
Jos portti 9000 on varattu, vaihda sekä `A2A_PORT` että `A2A_SERVER_URL` kohdassa `.env`. Jätä `A2A_HOST`
loopback-osoitteeseen: esittelyssä ei ole **tunnistautumista**. Pysäytä palvelin painamalla Ctrl+C.

**Ilman Azurea:** suorita `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A:n
testi käynnistää palvelimen vapaaseen loopback-porttiin, löytää Agent-kortin ja lähettää aidon
JSON-RPC-pyynnön kautta `A2AAgent`. Mallin avulla toimivan agentin tilalla on deterministinen agentti.

---

## 5. Yritystason näkökohdat

Agenttien muuttaminen verkotetuiksi palveluiksi tuo mukanaan samat haasteet kuin mikä tahansa hajautettu järjestelmä —
sekä muutamia tekoälyyn liittyviä erityishaasteita:

- **Identiteetti ja todennus.** Agent-kortin `security_schemes` ja `security_requirements`
  **kuvaavat**, todennusta, mutta eivät valvo sitä. Ota käyttöön todennus ennen käyttöönottoa ja
  valtuuta jokaisen kutsujan tehtävä- ja kontekstitunnukset. Asiakkaat voivat liittää tunnistetiedot käyttämällä
  `auth_interceptor`-asetusta; käytä HTTPS:ää ja luotettuja agenttien URL-osoitteita verkotetuissa vertaisissa.
- **Hallinta.** Yhdistä A2A [oppitunnin 6 Toolboxiin](../lesson-6-toolbox/README.md): etä
  agentti voidaan julkaista **A2A-työkaluna** hallittuun työkalupakkiin, jolloin roolipohjainen käyttöoikeuksien hallinta (RBAC), tunnistetietojen lisääminen
  ja suojakäytäntöjen soveltaminen tapahtuvat keskitetysti.
- **Havainnoitavuus.** Pyyntö ylittää nyt prosessirajoja, joten välitä jäljitystiedot kutsun läpi.
  Ota käyttöön [Foundryn havainnoitavuus / OpenTelemetry](../lesson-3-agent-evals/README.md) sekä **orkestroijassa** että
  jokaisessa etäagentissa, jotta saat yhden päästä päähän ulottuvan jäljityksen.
- **Versiointi.** Agent-kortissa on `version`. Käsittele sitä rajapinnan tavoin: yhteensopivat lisäykset ovat turvallisia;
  taidon sopimuksen rikkova muutos edellyttää uutta versiota ja kuluttajille varattua siirtymäaikaa.
- **Luotettavuus.** Etäagentit voivat vikaantua toisistaan riippumatta. Aseta aikakatkaisut (`A2AAgent(timeout=...)`) ja
  käsittele osittaiset virheet. `InMemoryTaskStore` menettää tehtävät uudelleenkäynnistyksen yhteydessä; tuotantoreplikat tarvitsevat
  jaetun, pysyvän tallennuksen sekä omistajuuden tarkistukset.
- **Kustannukset.** Etäagentti voi tehdä nolla, yhden tai useita mallikutsuja. Hajautus voi moninkertaistaa tokenien
  kulutuksen; suosi reititystä **yhdelle** sopivalle agentille sen sijaan, että lähettäisit pyynnön monille agenteille.

Jos agentin pitäisi suorittua myöhemmin aikataulun tai tapahtuman perusteella sen sijaan, että se kutsuisi heti vertaisagenttia, katso
[Oppitunti 10: rutiinit](../lesson-10-routines/README.md) (esiversio).

---

## Käytännön harjoitukset

1. **Lisää toinen palvelu.** Kopioi `a2a_server.py` tuodaksesi **työntekijähaku** -agentin käyttöön portissa
   9001 omalla Agent-kortillaan ja taidoillaan. Käynnistä molemmat palvelut ja kutsu kumpaakin asiakkaasta.
2. **Orkestroi etävertaisagentteja.** Rakenna pieni `HandoffBuilder` (tai yksinkertainen reititin) jonka osallistujina
   on kaksi `A2AAgent`palveluihisi osoittavaa agenttia. Reititä kysely oikealle agentille.
3. **Suojaa se.** Lisää `auth_interceptor` asiakkaaseen ja vaadi palvelimella haltijatunniste.
   Mitä tapahtuu, jos tunniste puuttuu? Mihin tallentaisit tunnisteen tuotannossa?
4. **Luovutus vai A2A.** Kirjoita kaksi lyhyttä kappaletta: milloin käyttäisit edelleen oppitunnin 2 prosessinsisäistä
   luovutusta, ja milloin A2A:n lisämonimutkaisuus on perusteltua? Anna kummastakin konkreettinen esimerkki.

---

## Resurssit

- [A2A-agenttien itseisännöinti — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Työnkulkujen ominaisuudet ja moniagenttien orkestrointi — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A-protokollan määritys](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Yhdistä Foundry Agent Servicestä A2A-päätepisteeseen](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Servicen yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Kehoteagentit Foundry Agent Servicessä](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot -testiohjelman käyttäminen kehoteagenttien kanssa (esiversio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot -testiohjelman julkistus ja isännöityjen agenttien vikasietoisuus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot -testiohjelman tehostamat agentit Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilotin deklaratiivisten agenttien ja mukautettujen moottoriagenttien vertailu](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworkin integrointi Foundry Agent Serviceen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Yhdistä etä-A2A-agentteihin Microsoft Agent Frameworkin avulla](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Edellinen:** [Oppitunti 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->