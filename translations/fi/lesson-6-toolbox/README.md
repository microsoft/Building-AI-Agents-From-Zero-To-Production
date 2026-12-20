# Oppitunti 6: Microsoft Toolbox — hallinnoidut työkalut agenteille

Viimeistään [oppitunnilla 5](../lesson-5-hosted-agents-production/README.md) isännöity agenttisi toimii
tuotannossa organisaatiosi tarvitsemien tallennus- ja hallintakäytäntöjen mukaisesti. Mutta katsotaanpa uudelleen
oppitunnin 4 agenttia: jokainen työkalu oli **kovakoodattu** tiedostoon `main.py` — Microsoft Learnin MCP-URL, tiedostohaun vektorisäilö ja niin edelleen. Tämä toimii yhdelle agentille. Se
ei kuitenkaan **skaalaudu** organisaatioon, jossa on
kymmeniä agentteja ja tiimejä.

Tällä oppitunnilla esitellään **Microsoft Toolbox**: Foundryn tapa määrittää kuratoitu joukko
työkaluja **kerran**, hallita niitä **keskitetysti**, ja tarjota ne kaikille agenteille **yhden
hallinnoidun päätepisteen kautta**. Lisätietoa: [Toolbox-palvelu on yleisesti saatavilla](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
yksittäisten työkalujen ja asiakasintegraatioiden julkaisutila voi olla eri.

## Oppimistavoitteet

Tämän oppitunnin jälkeen osaat:

- Selittää, millaisen työkalujen hallitsemattoman lisääntymisen ongelman Toolbox ratkaisee.
- Kuvata, miten Toolbox-työkaluja rakennetaan, löydetään, käytetään ja hallitaan.
- **Rakentaa** Toolbox-version Foundry SDK:n avulla.
- **Käyttää** Toolboxia paikallisesta Microsoft Agent Framework -agentista yhden MCP-päätepisteen kautta.
- Käyttää **versiointia** työkalumuutosten julkaisemiseen muuttamatta agentin koodia tai ottamatta agenttia uudelleen käyttöön.
- Soveltaa **hallintakäytäntöjä**: RBAC:tä, tunnistetietojen injektointia ja vastuullisen tekoälyn (RAI) suojauskäytäntöjä.

---

## Esitiedot

1. Suoritettu [oppitunti 4](../lesson-4-agentdeployment/README.md) ja mieluiten myös
   [oppitunti 5](../lesson-5-hosted-agents-production/README.md).
2. Tarvitset **Microsoft Foundry** -projektin, jossa sinulla on oikeus luoda ja hallita Toolbox-resursseja.
3. **Azure CLI** todennettuna: `az login`. Esimerkki pyytää tokeneita resurssille
   `https://ai.azure.com/.default` käyttäen kehittäjäidentiteettiäsi.
4. **Python 3.12+** ja kurssin riippuvuudet asennettuina (`python -m pip install -r requirements.txt`
   tietovaraston juuresta).
5. Mallin käyttöönotto (esimerkiksi `gpt-5.1`). Aseta juuritason `.env`-tiedostossa `FOUNDRY_PROJECT_ENDPOINT`
   arvoksi projektisi päätepiste ja `FOUNDRY_MODEL` arvoksi **käyttöönoton nimi**.

---

## 1. Ongelma: työkalujen hallitsematon lisääntyminen

Yksi agentti voi olla riippuvainen monista työkaluista — REST-rajapinnoista, MCP-palvelimista, yhdistimistä ja työnkuluista — joista jokaisella
on oma todennusmallinsa ja omistajatiiminsä. Kun toimintaa laajennetaan organisaatiossa:

- Tiimit **toteuttavat samat työkalut uudelleen** toisistaan riippumatta.
- **Tunnistetietoja monistetaan** agentteihin ja tietovarastoihin.
- **Hallinnasta tulee epäyhtenäistä** — jokainen agentti valvoo (tai unohtaa) käytäntöjä itsenäisesti.
- On **vaikea nähdä** mitä työkaluja on olemassa tai kuka niitä käyttää.

Kehittäjien työ pysähtyy — ei siksi, etteivätkö mallit olisi riittävän kyvykkäitä, vaan siksi, että **työkalujen integroinnista tulee
pullonkaula**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Yrityksillä on jo infrastruktuuri: yhdyskäytävät, tunnistetietosäilöt, käytännöt ja havainnoitavuus.
Puuttui kehittäjäkokemus, joka paketoi sen kokonaisuudeksi, joka on **uudelleenkäytettävä,
löydettävissä ja oletusarvoisesti hallinnoitu**. Tämä on Toolbox.

---

## 2. Mikä Toolbox on

Yksi **Toolbox** on **hallinnoitu Foundry-resurssi**. Määrität kuratoidun joukon työkaluja kerran ja hallitset niitä
ne keskitetysti Foundryssa ja tarjoa ne **yhden MCP-yhteensopivan päätepisteen kautta** jota mikä tahansa
agentti voi käyttää. Suorituksen aikana alusta huolehtii **tunnistetietojen lisäämisestä, tunnusten uusimisesta ja
yrityksen käytäntöjen valvonnasta**.

Koska toolbox on hallittu resurssi, voit lisätä, poistaa tai määrittää työkaluja uudelleen **muuttamatta
agenttisi koodia** – agentti muodostaa aina yhteyden samaan päätepisteeseen.

Oppaassa [Toolboxin yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
kuvataan neljä tapaa käyttää työkaluja:

| Osa-alue | Mitä se mahdollistaa |
|--------|-----------------|
| **Rakentaminen** | Valitse työkalut, määritä niiden yhteydet ja julkaise versio. |
| **Löytäminen** | Etsi sopivia työkaluja työkaluhakua käyttämällä ilman, että kaikkia määritelmiä tarvitsee luetella jokaisessa mallipyynnössä. |
| **Käyttö** | Yhdistä agentti yhteen MCP-yhteensopivaan päätepisteeseen työkalujen löytämiseksi ja kutsumiseksi. |
| **Hallinta** | Hallitse käyttöoikeuksia, käytäntöjä ja versioiden edistämistä keskitetysti. |

Käyttörajapinta on **avoin**: mikä tahansa MCP-yhteensopiva suoritusympäristö tai asiakas voi käyttää toolboxia –
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio tai
oma koodi.

Toolboxit ovat yhteiskäytössä eri agenttityyppien kesken, eikä niitä ole varattu vain isännöidyille agenteille.
Microsoft Copilot -harnessia käyttävä kehoteagentti **(esiversio)** voi kutsua toolboxia, mutta sen omalla
instanssi-identiteetillä on oltava **Foundry User** -rooli projektissa erillään omasta käyttäjäroolistasi.
Määritä kyseinen rooli vasta agentin luomisen jälkeen. Katso
[harnessin identiteetin edellytykset](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolboxiin sisällytettävät työkalutyypit

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill references (esiversio), sekä
**Guardrail (RAI) -käytäntö** jota sovelletaan toolbox-tasolla.

> **Vinkki:** Käytä toisistaan erottuvia nimiä ja selkeitä kuvauksia, jotta malli pystyy erottamaan samankaltaiset työkalut toisistaan.
> Katso [toolbox-oppaasta](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> työkalu-, alue-, malli- ja asiakaskohtaiset tukitiedot.

---

## 3. Rakenna toolbox

Käytä kurssin `azure-ai-projects` -paketin avulla `project.toolboxes.create_version` ja
toolboxille tarkoitettua työkaluluokkaa. Seuraava esimerkki julkaisee version, joka sisältää vain luku -oikeudella toimivan
Microsoft Learn -dokumentaatiohaun. **Sen suorittaminen kirjoittaa tietoja Foundry-projektiisi**. Jos sinulla on jo
toolbox, ohita tämä vaihe ja käytä sen kuluttajapäätepistettä.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

Julkinen Learn MCP -palvelin ei tarvitse jatkoyhteyden tunnistetietoja. Suojattua palvelinta varten
määritä Foundry- **yhteys** ja viittaa sen `project_connection_id`; älä sijoita API-
avainta agenttiisi. Voit hallita toolboxeja myös käyttämällä REST API:a, `azd`-työkalua tai Foundry Toolkitia.

---

## 4. Käytä toolboxia agentistasi

Toolbox tarjoaa **MCP-päätepisteen**. Käyttötapoja on kaksi:

| Rooli | Päätepiste | Milloin käytetään |
|------|----------|-------------|
| **Toolboxin kuluttaja** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Yhdistä agentteja. Tarjoaa aina **oletusversion**. |
| **Toolboxin kehittäjä** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Testaa tiettyä versiota ennen sen edistämistä. |

> **Yhdistä agentit *kuluttajan* päätepisteeseen.** Koska se tarjoaa aina oletusversion, voit
> ylentää uusia versioita **muuttamatta agentin koodia tai ottamatta sitä uudelleen käyttöön**.

### Yhdistä paikallinen agentti

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) käyttää `FoundryToolbox`, joka toimitetaan
ennakkojulkaisuna saatavan `agent-framework-foundry-hosting` paketin mukana. Toisin kuin mallipalvelun kutsuma isännöity MCP-työkalu,
tämä sovitin suoritetaan agentin prosessissa. Se todentaa **sekä** työkalujen löytämisen että niiden kutsut
ja muuntaa työkalukokoelman työkalukohtaiset hyväksyntäasetukset Agent Frameworkin hyväksyntäpyynnöiksi.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Määritä nämä muuttujat juurihakemiston tiedostossa `.env`. Käytä oman työkalukokoelmasi luotettua HTTPS-päätepistettä:
sovitin lähettää Foundryn bearer-tokenin kyseiseen URL-osoitteeseen.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Tarkista ensin.** Käytä todennettua MCP-asiakasta, **versiokohtaista** päätepistettä ja
> `tools/list` työkalujen nimien tarkistamiseen. Listaus osoittaa, että työkalut löytyvät, mutta ei sitä, että jatkopalveluja voi käyttää: testaa
> vain luku -työkalukutsu ennen version ylentämistä.

### Suorita käyttöesimerkki

Suorita repositorion juurihakemistossa:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Avaa paikallinen DevUI-URL, joka tulostetaan portille **8096**. Käytä pyydettäessä DevUI-tokenia, joka tulostettiin
päätteeseen. Se on tarkoitettu vain tähän paikalliseen istuntoon. Kysy yllä olevassa esimerkissä: ”Hae Microsoft
Learnista Foundry-työkalukokoelman edellytykset.” Tarkista työkalun nimi ja argumentit ennen
haun hyväksymistä. Jos työkalujen löytäminen tai kutsu palauttaa `401` tai `403`, tarkista, mikä identiteetti
käyttää työkalukokoelmaa ja erikseen, mikä yhteys käyttää sen jatkopalvelua.

Jos haluat tarkistaa esimerkin kytkennät **ilman Azurea**, suorita `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Se käyttää paikallista MCP-palvelinta ja synteettistä tokenia, ei Foundry-projektia.

---

## 5. Versiointi: julkaise työkalumuutokset turvallisesti

Työkalukokoelman versioinnin avulla voit hallita tarkasti, milloin muutokset tulevat voimaan:

1. **Luo** uusi työkalukokoelman versio, jossa on päivitetty työkalujoukko.
2. **Testaa** sitä versiokohtaisessa (kehittäjän) päätepisteessä.
3. **Ylennä** se kohteeseen `default_version` kun olet valmis.

Jokainen agentti, joka on kytketty **kuluttajan** päätepisteeseen, ottaa ylennetyn version automaattisesti käyttöön — **ei
koodimuutoksia eikä uudelleenkäyttöönottoa**. (Ensimmäinen luomasi versio ylennetään automaattisesti oletusversioksi.)

Tämä vastaa työkalujen hallinnassa blue/green-käyttöönottoa: vahvistat muutoksen erillään
ja vaihdat sitten oletusversion kaikille kuluttajille kerralla.

---

## 6. Hallinta: miten Toolbox parantaa hallittavuutta

Toolboxia **hallitaan oletusarvoisesti**. Tärkeimmät hallintakeinot:

- **RBAC.** Myönnä **Foundry User** -rooli työkalukokoelman projektissa **kehittäjälle** joka
  hallinnoi versioita, sekä OAuth-virroissa jokaiselle **loppukäyttäjälle** jonka identiteetti välitetään eteenpäin.
  Myös prompt-agentit tarvitsevat roolimäärityksen oman instanssinsa identiteetille. Tarkista isännöityjen agenttien kohdalla
  kutsuva identiteetti ja yhteyden todennusvaatimukset sen sijaan, että olettaisit
  kehittäjäoikeuksiesi siirtyvän ajonaikaiseen ympäristöön.
- **Keskitetyt tunnistetiedot.** Työkalujen tunnistetiedot sijaitsevat Foundryn **yhteyksissä**, eivät agentin koodissa
  tai `.env` tiedostoissa. Alusta lisää ne ja päivittää tunnukset ajon aikana.
- **Suojaukset (vastuullisen tekoälyn käytäntö).** Liitä nimetty vastuullisen tekoälyn käytäntö työkalupakin versioon asetuksella
  `policies.rai_config.rai_policy_name`. Käytäntö toimii **työkalupakin tasolla**, mallitason sisältösuodattimista
  riippumatta ja tarkistaa työkalujen syötteet ja tulosteet.
- **MCP-hyväksyntä.** `tools/list` ilmoittaa työkalukohtaisen käytännön. Työkalupakin päätepiste **ei**
  estä `tools/call` käytännöllä `require_approval="always"`: **agentin suoritusympäristön** on keskeytettävä toiminta ja odotettava
  käyttäjän päätöstä ennen jokaista kutsua. Älä ohita sovittimen metatietokäytäntöä
  yleisellä asetuksella ”ei koskaan vaadita”. Katso [Työkalujen hyväksynnän pakottaminen](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Yksityinen verkottuminen.** Työkalupakki tukee virtuaaliverkkomäärityksiä yrityksille, jotka
  pitävät liikenteen verkkonsa sisällä.
- **Näkyvyys.** Koska työkalut luetteloidaan keskitetysti, saat vihdoin luettelon siitä, mitä
  on olemassa ja kuka niitä käyttää.

---

## Käytännön harjoitukset

1. **Muokkaa oppitunnin 4 toteutusta.** Oppitunnin 4 agentissa Microsoft Learn MCP -työkalu on määritetty kiinteästi. Hahmottele, miten
   siirtäisit kyseisen työkalun `agent-tools` työkalupakkiin ja ohjaisit `main.py` työkalupakin kuluttajille tarkoitettuun
   päätepisteeseen. Mitä muuttuu tiedostossa `main.py`? Mitä siellä ei enää ole?
2. **Suunnittele versiopäivitys.** Sinun on lisättävä Web Search -työkalu käytössä olevaan työkalupakkiin, jota käyttää viisi
   agenttia. Kuvaile luonti → testaus → tuotantoon siirto -vaiheet ja selitä, miksi yhtäkään viidestä agentista
   ei tarvitse ottaa uudelleen käyttöön.
3. **Valitse todennusidentiteetit.** Luettele isännöidyn agentin tapauksessa, jossa agentti kutsuu OAuth-pohjaista MCP-työkalua
   työkalupakin kautta, mitkä identiteetit tarvitsevat **Foundry User** -roolin ja miksi.
4. **Suojauksen sijoittaminen.** Selitä mallitason sisältösuodattimen ja
   työkalupakin suojauksen ero ja anna esimerkki tilanteesta, jossa tarvitaan nimenomaan työkalupakin suojausta.

---

## Aiheeseen liittyen: osaamiset

Työkalupakki jakaa **työkaluja** (asioita, joita agentti voi kutsua). Yksittäinen **osaaminen** jakaa **ohjeita** (versioitu tietotaitopaketti, jota agentti noudattaa). [Oppitunti 14](../lesson-14-memory-and-skills/README.md) (esiversio) vertaa näitä kahta ja näyttää, miten osaaminen luodaan ja versioidaan.

---

## Resurssit

- [Työkalupakin luominen, testaaminen ja käyttöönotto Foundryssa](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Työkaluluettelo — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry -palveluntarjoaja (työkalut)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Suojausten yleiskatsaus](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Foundryn käytön aloittaminen VS Codessa (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service -yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Servicen kehoteagentit](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot -suoritusympäristön käyttö kehoteagenttien kanssa (esiversio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot -ohjauskehyksen julkistus ja isännöityjen agenttien toimintavarmuus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot -ohjauskehykseen perustuvat agentit Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilotin deklaratiivisten ja mukautettua moottoria käyttävien agenttien vertailu](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworkin integrointi Foundry Agent Serviceen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Edellinen:** [Oppitunti 5 — Isännöidyt agentit tuotannossa](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Seuraava:** [Oppitunti 7 — Moniagenttijärjestelmät ja A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->