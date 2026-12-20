# Oppitunti 7: moniagenttinen orkestrointi ja agenttien välinen viestintä (A2A)

Oppitunnin [6. oppitunnissa](../lesson-6-toolbox/README.md) voit rakentaa hallittuja työkaluja ja isännöityjä agentteja.
Todellisissa järjestelmissä käytetään kuitenkin harvoin **yhtä** agenttia. Järjestelmän kasvaessa yhdistät **useita** agentteja — osan
omistat itse, osan omistavat muut tiimit ja osa toimii kokonaan muissa organisaatioissa. Tässä oppitunnissa käsitellään
sitä, miten agentit toimivat **yhdessä**.

Olet jo tutustunut yhteen moniagenttisen suunnittelun muotoon
[2. oppitunnin `agent-orchestration.py`](../lesson-2-agent-development/README.md): **siirtokuvioon**
, jossa luokittelija ohjaa pyynnöt asiantuntijoille **yhden prosessin sisällä**. Tässä oppitunnissa siirrytään
yksi taso ylemmäs — **agenttien väliseen viestintään (A2A)**, , joka on avoin protokolla itsenäisesti toimiville
**verkotetuille palveluille** ja jonka avulla ne kutsuvat toisiaan prosessi-, tiimi- ja organisaatiorajojen yli.

## Oppimistavoitteet

Tämän oppitunnin lopussa osaat:

- Selittää eron seuraavien välillä: **prosessinsisäinen orkestrointi** (siirto/työnkulut) ja
  **agenttien välinen viestintä (A2A)** sekä valita tilanteeseen sopivan vaihtoehdon.
- Kuvailla A2A:n perusrakennuspalikat: **Agent Card**, **taidot**, **tehtävät**, ja **löytäminen**.
- **Julkaista** Microsoft Agent Framework -agentin A2A-palveluna käyttämällä `A2AExecutor`.
- **Käyttää** etäagenttia verkotettuna vertaisena käyttämällä `A2AAgent`.
- Soveltaa A2A:han yritysympäristön vaatimuksia: **tietoturva, identiteetti, hallinta, havainnoitavuus ja kustannukset**.

---

## Edellytykset

1. Suoritettu [2. oppitunti](../lesson-2-agent-development/README.md) (agenttien kehitys ja orkestrointi).
2. Palvelinta varten **palvelimelle**, tarvitset **Microsoft Foundry** -projektin, jossa on `gpt-5-codex` käyttöönotto, sekä
   **Azure CLI:n** kirjautuneena sisään `az login`. Paikallinen asiakas ei tarvitse Azure-tunnistetietoja.
3. **Python 3.12+** ja kurssin riippuvuudet asennettuina (`python -m pip install -r requirements.txt`
   arkiston juuresta). `agent-framework-a2a` **Sovitin** on esijulkaisu; esimerkissä käytetään
   A2A Python SDK:n 1.x-versiota ja sen `http-server` lisäosaa sekä Uvifornia HTTP-palvelimena.
4. Aseta `FOUNDRY_PROJECT_ENDPOINT` juuressa olevaan tiedostoon `.env`. Jos koodin käyttöönotolla on mukautettu
   nimi, aseta `FOUNDRY_CODING_MODEL` kyseiseksi nimeksi; oletusarvo on `gpt-5-codex`.

---

## 1. Kaksi tapaa saada agentit toimimaan yhdessä

Yhtä ainoaa moniagenttikuviota ei ole. Valitse ratkaisu, joka vastaa omaa **rajaustasi**:

| Kuvio | Missä agentit toimivat | Miten ne yhdistyvät | Käyttötilanne |
|---------|------------------|------------------|----------|
| **Siirto / Työnkulku** (2. oppitunti) | Yksi prosessi, yksi koodikanta | Muistissa oleva graafi (`HandoffBuilder`, `WorkflowBuilder`) | Omistat kaikki agentit ja otat ne käyttöön yhdessä. |
| **Agenttien välinen viestintä (A2A)** (tämä oppitunti) | Erilliset palvelut, erilliset elinkaaret | Avoin **A2A-protokolla** HTTP:n yli, ja agentit löydetään **Agent Cardien avulla** | Agentit ovat eri tiimien/tai organisaatioiden omistamia, skaalautuvat itsenäisesti tai ne on toteutettu eri viitekehyksillä. |

Siirto tarkoittaa **reititystä sovelluksen sisällä**. A2A tarkoittaa **agenttien yhdistämistä
itsenäisiksi palveluiksi** — agenttien kohdalla samaa kuin siirtyminen funktiokutsuista mikropalveluihin.

Tässä rakentamasi mukautettu moniagenttinen orkestrointi ja verkotetut A2A-vertaisagentit sopivat Foundryn
**isännöityjen agenttien** polkuun; Microsoft 365 Copilotin **mukautetut moottoriagentit** tukevat myös
agenttien välisiä käyttötapauksia.
Microsoft Copilot -suoritusympäristö **(esikatseluversio)** Foundryssa voi delegoida tehtäviä sisäänrakennetuille aliagenteille, mutta
rajaus ei ole sama kuin itsenäisesti käyttöönotettujen, verkotettujen A2A-vertaisagenttien.
Foundryn [hallittu A2A-työkalu](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
on erillinen tapa **kutsua** etäagentteja: `a2a` protokollan 1.0-versiolle on yleinen saatavuus;
`a2a_preview` protokollan 0.3-versio on edelleen esikatselussa. Tässä ajat itse **palvelinta ja asiakasta**;
kumpaakaan ei oteta käyttöön esimerkin avulla.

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

> **Ne voidaan yhdistää.** käyttämälläsi orkestroijalla `HandoffBuilder` voi olla **etä-A2A-agentteja**
> osallistujina — prosessinsisäinen reititys ohjaa palveluihin, jotka voivat toimia missä tahansa.

---

## 2. A2A:n perusrakennuspalikat

A2A on **avoin protokolla** (eikä Microsoft-kohtainen), joten Microsoft
Agent Framework, LangGraph, mukautettu koodi tai toisen yrityksen teknologiapino voi käyttää A2A-agenttia. Neljä käsitettä ovat olennaisia:

- **Agent Card** — pieni JSON-asiakirja, joka julkaistaan osoitteessa
  `/.well-known/agent-card.json`ja jossa ilmoitetaan agentin **nimi, kuvaus, URL-osoite, versio,
  taidot ja ominaisuudet**. . Näin asiakas **saa selville** , mitä etäagentti voi tehdä.
- **Taidot** — agentin ilmoitetut tehtävät (`id`, `name`, `description`, `tags`,
  `examples`). Asiakkaat (ja mallit) käyttävät niitä päättäessään, kutsuvatko agenttia.
- **Tehtävät** — palvelu voi palauttaa viestin suoraan tai seurata pyyntöä **tehtävänä** (lähetetty →
  käsittelyssä → valmis/epäonnistunut). Tämä palvelin seuraa tehtäviä muistissa ja julkaisee agentin
  virtautetun tekstin **artefaktina**: , jonka asiakas lukee suoritetusta tehtävästä.
- **Löytäminen** — pelkän URL-osoitteen saanut asiakas noutaa Agent Cardin ja tietää, miten agenttia kutsutaan.

---

## 3. Agentin julkaiseminen A2A-palveluna — `a2a_server.py`

Palvelinpuoli **käärii/palvelimeksi** koodausavustajan ja käyttää `A2AExecutor`.
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` Sen Agent Card
määrittää `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: asiakas
saa selville sekä viestin lähetysosoitteen että sen koodausmuodon. Lisäksi palvelin liittää kaksi reittiä:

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

Huomaa, että agentin koodi on **muuttumaton** — `A2AExecutor` mukauttaa nykyisen agenttisi protokollaan.
Esimerkin `FoundryTextExecutor` säilyttää yhden Responses-virran ominaisuuden: lopullinen
tekstin tilannevedos **korvaa** virran osat sen sijaan, että vastaus lisättäisiin toistamiseen.
Agent Card tekee agentista **löydettävän** mille tahansa A2A-asiakkaalle.

---

## 4. Etäagentin käyttäminen — `a2a_client.py`

Asiakaspuoli **käyttää** etäagenttia **URL-osoitteen perusteella**, , noutaa sen Agent Cardin ja kutsuu sitä
aivan kuten paikallista agenttia. Katso [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Tässä `url` on luotetun palvelimen perus-URL-osoite. Jos annat vain `url` arvon `A2AAgent` , ohjelma muodostaisi
minimaalisen kortin julkaistun kortin noutamisen sijaan.

Tämä on A2A:n koko tarkoitus: kutsujan näkökulmasta etäagentti toimii kuten mikä tahansa muu
`agent_framework` agentti, joten voit lisätä sen työnkulkuun tai siirtää sille tehtävän — vaikka se toimisi
eri prosessissa ja eri koneella ja olisi toisen tiimin omistuksessa.

### Suorita alusta loppuun

Suorita nämä komennot **arkiston juuressa**, käyttäen kurssiympäristöä molemmissa päätteissä.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Näet koodausavustajan vastauksen saapuvan A2A-protokollan kautta. Avaa
`http://localhost:9000/.well-known/agent-card.json` selaimessa nähdäksesi julkaistun Agent Cardin.
Jos portti 9000 on varattu, muuta sekä `A2A_PORT` että `A2A_SERVER_URL` kohdassa `.env`. Pidä `A2A_HOST`
silmukkarajapinnassa: demossa ei ole **todennusta**. . Pysäytä palvelin painamalla Ctrl+C.

**Ilman Azurea:** suorita `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A:n
testi käynnistää palvelimen vapaassa silmukkarajapinnan portissa, etsii Agent Cardin ja lähettää oikean
JSON-RPC-pyynnön `A2AAgent`. Malliin perustuvan agentin tilalla käytetään determinististä agenttia.

---

## 5. Yritysympäristön vaatimukset

Agenttien muuttaminen verkotetuiksi palveluiksi tuo mukanaan samat vaatimukset kuin mikä tahansa hajautettu järjestelmä —
sekä muutamia tekoälylle ominaisia vaatimuksia:

- **Identiteetti ja todennus.** Agent Cardin `security_schemes` ja `security_requirements`
  **kentissä kuvataan**, todennusta, mutta niitä ei valvota. Ennen käyttöönottoa ota todennus käyttöön ja
  valtuuta kunkin kutsujan tehtävät ja kontekstitunnukset. Asiakkaat voivat liittää tunnistetietoja käyttämällä
  `auth_interceptor`-otsaketta; käytä HTTPS:ää ja luotettuja agenttien URL-osoitteita verkotetuissa yhteyksissä.
- **Hallinta.** Yhdistä A2A [6. oppitunnin Toolboxiin](../lesson-6-toolbox/README.md): etä
  agentti voidaan julkaista **A2A-työkaluna** hallittuun työkalupakkiin, jolloin RBAC, tunnistetietojen lisääminen
  ja suojakäytäntöjen käyttö voidaan toteuttaa keskitetysti.
- **Havainnoitavuus.** Pyyntö kulkee nyt prosessirajojen yli, joten välitä jäljitystiedot koko kutsun läpi.
  Ota käyttöön [Foundryn havainnoitavuus / OpenTelemetry](../lesson-3-agent-evals/README.md) sekä **orkestroijassa** että
  kussakin etäagentissa, jotta saat yhden päästä päähän ulottuvan jäljityksen.
- **Versiointi.** Agent Card sisältää `version`-kentän. Käsittele sitä API:n tavoin: lisäykset ovat turvallisia;
  taidon sopimuksen rikkovat muutokset edellyttävät uutta versiota ja kuluttajille siirtymäaikaa.
- **Luotettavuus.** Etäagentit voivat vikaantua toisistaan riippumatta. Aseta aikakatkaisut (`A2AAgent(timeout=...)`) ja
  käsittele osittaiset häiriöt. `InMemoryTaskStore` menettää tehtävät uudelleenkäynnistyksessä; tuotantoreplikat tarvitsevat
  jaetun, pysyvän tallennustilan ja omistajuuden tarkistukset.
- **Kustannukset.** Etäagentti voi tehdä nolla, yhden tai useita mallikutsuja. Rinnakkaisreititys voi moninkertaistaa tokenien
  kulutuksen; reititä mieluummin **yhdelle** sopivalle agentille kuin lähetä pyyntö monelle.

Jos agentin pitäisi käynnistyä myöhemmin aikataulun tai tapahtuman perusteella sen sijaan, että se kutsuu vertaisagenttia heti, katso
[Oppitunti 10: rutiinit](../lesson-10-routines/README.md) (esikatselu).

---

## Käytännön harjoitukset

1. **Lisää toinen palvelu.** Kopioi `a2a_server.py` julkaistaksesi **employee-search** -agentin portissa
   9001, omalla Agent Cardilla ja omilla taidoillaan. Käynnistä molemmat palvelut ja kutsu kumpaakin asiakkaasta.
2. **Orkestroi etäagentteja.** Rakenna pieni `HandoffBuilder` (tai tavallinen reititin) jonka osallistujat
   sisältävät kaksi `A2AAgent`-arvoa, jotka osoittavat kumpaankin palveluusi. Reititä kysely sopivalle agentille.
3. **Suojaa palvelu.** Lisää `auth_interceptor` asiakkaaseen ja vaadi palvelimella bearer-token.
   Mitä tapahtuu, jos token puuttuu? Mihin tallentaisit tokenin tuotantoympäristössä?
4. **Siirto vai A2A.** Kirjoita kaksi lyhyttä kappaletta: milloin käyttäisit edelleen 2. oppitunnin prosessinsisäistä
   siirtoa ja milloin A2A:n tuoma lisämonimutkaisuus on perusteltua? Anna kummastakin konkreettinen esimerkki.

---

## Resurssit

- [Itse isännöidyt A2A-agentit — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Työnkulkuominaisuudet ja moniagenttinen orkestrointi — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A-protokollan määritys](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Yhdistä A2A-päätepisteeseen Foundry Agent Servicesta](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service -yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agentit Foundry Agent Servicessa](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot -suoritusympäristön käyttäminen prompt-agenttien kanssa (esikatselu)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot -suoritusympäristön julkistus ja isännöityjen agenttien vikasietoisuus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot -suoritusympäristön käyttämät agentit Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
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