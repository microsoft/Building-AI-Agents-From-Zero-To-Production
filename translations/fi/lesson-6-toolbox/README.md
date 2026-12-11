# Oppitunti 6&#58; Microsoft Toolbox — hallitut työkalut agenteille

Tekijä [Oppitunti 5](../lesson-5-hosted-agents-production/README.md) isännöity agenttisi toimii
tuotannossa tarvitsemallasi tallennus&#45; ja hallintakäytännöllä&#46; Mutta kun tarkastelet
Oppitunnin 4 agenttia&#58; jokainen työkalu oli **kovakoodattu** sisään `main.py` — Microsoft Learn MCP &#45;URL&#45;osoite,
tiedostohaku&#45;vektorivarasto ja niin edelleen&#46; Tämä toimii yhdelle agentille&#46; Se ei **kuitenkaan** skaalaudu
organisaatiolle, jossa on kymmeniä agentteja ja tiimejä&#46;

Tässä oppitunnissa esitellään **Microsoft Toolbox**: tapa, jolla Foundryssa määritetään kuratoitu joukko
työkaluja **kerran**, hallitaan niitä **keskitetysti**, ja tuodaan ne minkä tahansa agentin käyttöön yhden **yhteisen
hallinnoidun päätepisteen kautta**. Toolbox&#45;palvelu on yleisesti saatavilla [Toolbox&#45;palvelun yleiskatsaus](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
Yksittäisillä työkaluilla ja asiakasintegraatioilla voi olla eri julkaisutilanne&#46;

## Oppimistavoitteet

Tämän oppitunnin jälkeen osaat&#58;

- Selittää työkalujen hallitsemattoman lisääntymisen ongelman, jonka Toolbox ratkaisee&#46;
- Kuvailla, miten Toolbox&#45;työkaluja luodaan, etsitään, käytetään ja hallitaan&#46;
- **Luoda** toolbox&#45;version Foundry SDK&#58;lla&#46;
- **Käyttää** toolboxia paikallisesta Microsoft Agent Framework &#45;agentista yhden MCP&#45;päätepisteen kautta&#46;
- Hyödyntää **versiointia** työkalumuutosten julkaisemiseen ilman agenttikoodin muutoksia tai uudelleenkäyttöönottoja&#46;
- Soveltaa **hallintaa**: RBAC&#58;ta, tunnistetietojen lisäämistä ja suojakaiteiden (RAI) käytäntöjä&#46;

---

## Edellytykset

1. Suoritettu [Oppitunti 4](../lesson-4-agentdeployment/README.md) ja mieluiten myös
   [Oppitunti 5](../lesson-5-hosted-agents-production/README.md).
2. Microsoft Foundry **Microsoft Foundry** projekti, jossa sinulla on oikeus luoda ja hallita toolbox&#45;resursseja&#46;
3. **Azure CLI** kirjautuneena sisään&#58; `az login`&#46; Esimerkki pyytää tunnisteita
   `https://ai.azure.com/.default` käyttäen kehittäjäidentiteettiäsi&#46;
4. **Python 3.12+** ja kurssin riippuvuudet asennettuina (`python -m pip install -r requirements.txt`
   arkiston juurihakemistosta).
5. Mallin käyttöönotto (esimerkiksi `gpt-5.1`)&#46; Aseta juuressa `.env`arvoksi `FOUNDRY_PROJECT_ENDPOINT`
   projektisi päätepiste ja `FOUNDRY_MODEL` arvoksi **käyttöönoton nimi**.

---

## 1&#46; Ongelma&#58; työkalujen hallitsematon lisääntyminen

Yksittäinen agentti voi olla riippuvainen monista työkaluista — REST&#45;rajapinnoista, MCP&#45;palvelimista, liittimistä ja työnkuluista — joista jokaisella
on oma todennusmallinsa ja omistava tiiminsä&#46; Kun käyttö laajenee organisaatiossa&#58;

- Tiimit **toteuttavat samat työkalut uudelleen** itsenäisesti&#46;
- **Tunnistetiedot monistuvat** agenttien ja repositorioiden välillä&#46;
- **Hallintakäytännöt muuttuvat epäyhtenäisiksi** — jokainen agentti joko valvoo (tai unohtaa) käytännöt omalla tavallaan&#46;
- Lisäksi **näkyvyys on vähäistä** siihen, mitä työkaluja on olemassa tai kuka niitä käyttää&#46;

Kehittäjät juuttuvat — eivät siksi, etteivät mallit olisi kyvykkäitä, vaan koska **työkalujen integroinnista tulee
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

Yrityksillä on jo infrastruktuuri — yhdyskäytävät, tunnistetietojen holvit, käytännöt ja havainnointi&#46;
Puuttui kehittäjäkokemus, joka kokoaa sen uudelleenkäytettävään **löydettävään
ja oletusarvoisesti hallinnoituun muotoon**. Tämä on Toolbox&#46;

---

## 2&#46; Mikä Toolbox on

Toolbox **Toolbox** on **hallittu Foundry&#45;resurssi**. Määrität kuratoidun työkalujoukon kerran ja hallitset
sitä keskitetysti Foundryssa sekä tuot työkalut käyttöön **yhdestä MCP&#45;yhteensopivasta päätepisteestä** jota mikä tahansa
agentti voi käyttää&#46; Ajoympäristössä alusta huolehtii **tunnistetietojen lisäämisestä, tunnisteiden uusimisesta ja
yrityskäytäntöjen valvonnasta**.

Koska toolbox on hallittu resurssi, voit lisätä, poistaa tai määrittää työkalut uudelleen **ilman
agentin koodin muuttamista** — agentti muodostaa aina yhteyden samaan päätepisteeseen&#46;

Toolboxin [yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
kuvaa neljä tapaa työskennellä työkalujen kanssa&#58;

| Osa&#45;alue | Mitä se mahdollistaa |
|--------|-----------------|
| **Luominen** | Valitse työkalut, määritä niiden yhteydet ja julkaise versio&#46; |
| **Löytäminen** | Etsi sopivia työkaluja työkaluhakua käyttäen, ilman että jokaisen työkalun määritelmä luetellaan kunkin mallipyynnön yhteydessä&#46; |
| **Käyttö** | Yhdistä agentti yhteen MCP&#45;yhteensopivaan päätepisteeseen työkalujen etsimistä ja kutsumista varten&#46; |
| **Hallinta** | Hallitse käyttöoikeuksia, käytäntöjä ja versioiden ylennystä keskitetysti&#46; |

Käyttörajapinta on **avoin**: Mikä tahansa MCP&#45;yhteensopiva ajoympäristö tai asiakas voi käyttää toolboxia —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio tai
mukautettu koodi&#46;

Toolboxit ovat agenttityypeille yhteisiä, eikä niitä ole varattu isännöidyille agenteille&#46;
Microsoft Copilot &#45;harnessia käyttävä kehoteagentti **(esikatselu)** voi kutsua toolboxia, mutta sen oma
instanssin identiteetti tarvitsee projektissa **Foundry User** &#45;roolin erillään käyttäjäroolistasi&#46;
Määritä tämä rooli vasta agentin luomisen jälkeen; katso
[harness&#45;identiteetin edellytykset](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolboxiin sisällytettävät työkalutyypit

Verkkohaku · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **agenttien välinen viestintä
(A2A)** · Fabric IQ · työkaluhaku · Work IQ · selainautomaatio · taitoviitteet (esikatselu), sekä
**suojakaide (RAI) &#45;käytäntö** sovellettuna toolbox&#45;tasolla&#46;

> **Vinkki:** Käytä erottuvia nimiä ja selkeitä kuvauksia, jotta malli osaa erottaa samankaltaiset työkalut toisistaan&#46;
> Katso [toolbox&#45;oppaasta](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> työkalujen, alueiden, mallien ja asiakkaiden tuki&#46;

---

## 3&#46; Toolboxin luominen

Kurssin `azure-ai-projects` paketin avulla käytä `project.toolboxes.create_version` ja toolbox&#45;kohtaista työkaluluokkaa&#46; Seuraava esimerkki julkaisee version, joka sisältää vain lukuun tarkoitetun
Microsoft Learn &#45;dokumentaatiohaun&#46;
Suorittaminen kirjoittaa Foundry&#45;projektiisi **Jos sinulla jo**. on toolbox, ohita tämä vaihe ja käytä sen kuluttajan päätepistettä&#46;
Julkinen Learn MCP &#45;palvelin ei tarvitse jatkopalvelun tunnistetietoja&#46; Jos käytät suojattua palvelinta,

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

määritä Foundry&#45;
yhteys **ja viittaa sen** arvoon; älä lisää API&#45; `project_connection_id`avainta agenttiisi&#46; Voit hallita toolboxeja myös REST API&#58;lla,
tai Foundry Toolkitilla&#46; `azd`4&#46; Toolboxin käyttäminen agentissa

---

## Toolbox tarjoaa

MCP&#45;päätepisteen **MCP&#45;päätepiste**. Käyttötapoja on kaksi&#58;

| Rooli | Päätepiste | Milloin käytetään |
|------|----------|-------------|
| **Toolbox&#45;kuluttaja** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Yhdistä agentteja&#46; Tarjoaa aina **oletusversion**. |
| **Toolbox&#45;kehittäjä** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Testaa tiettyä versiota ennen sen ylentämistä&#46; |

> **Yhdistä agentit *kuluttajan* päätepisteeseen.** Koska se tarjoaa aina oletusversion, voit
> ylentää uusia versioita **muuttamatta agenttikoodia tai ottamatta agenttia uudelleen käyttöön**.

### Paikallisen agentin yhdistäminen

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) käyttää `FoundryToolbox`&#45;arvoa, jonka tarjoaa
esijulkaisuversio `agent-framework-foundry-hosting` &#45;paketti&#46; Toisin kuin mallipalvelun kutsuma isännöity MCP&#45;työkalu,
tämä sovitin toimii agenttiprosessissasi&#46; Se todentaa **sekä** työkalujen etsimisen että työkalukutsut
ja muuntaa toolboxin työkalukohtaiset hyväksyntäasetukset Agent Frameworkin hyväksyntäpyynnöiksi&#46;

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Aseta nämä muuttujat juuressasi olevaan `.env`&#45;tiedostoon&#46; Käytä oman toolboxisi luotettua HTTPS&#45;päätepistettä&#58;
sovitin lähettää Foundry bearer &#45;tunnisteen kyseiseen URL&#45;osoitteeseen&#46;

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Varmista ensin.** Tarkastele työkalujen nimiä todennetulla MCP&#45;asiakasohjelmalla, joka käyttää **versiokohtaista** päätepistettä ja
> `tools/list` &#45;arvoa&#46; Luettelo todistaa työkalujen löytymisen, ei jatkopalvelun käyttöoikeutta&#58; testaa vain lukuun tarkoitettu työkalukutsu ennen version ylentämistä&#46;
> Suorita kulutusesimerkki

### Suorita arkiston juurihakemistosta&#58;

Avaa paikallinen DevUI&#45;URL&#45;osoite, joka tulostetaan portille

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Jos sitä pyydetään, käytä DevUI&#45;tunnistetta, joka tulostettiin **8096**. päätteeseesi; se koskee vain tätä paikallista istuntoa&#46; Kysy yllä olevassa esimerkissä&#58; ”Etsi Microsoft
Learnistä Foundry&#45;toolboxin edellytykset&#46;” Tarkista työkalun nimi ja argumentit ennen haun
hyväksymistä&#46; Jos työkalun etsintä tai kutsu palauttaa
&#45; tai `401` &#45;arvon, tarkista, mikä identiteetti `403`käyttää toolboxia ja erikseen, mikä yhteys käyttää sen jatkopalvelua&#46;
Esimerkin asetusten tarkistaminen

ilman Azurea **suorita**, Se käyttää paikallista MCP&#45;palvelinta ja synteettistä tunnistetta, ei Foundry&#45;projektia&#46; `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
5&#46; Versiointi&#58; julkaise työkalumuutokset turvallisesti

---

## Toolboxin versiointi antaa sinulle täsmällisen hallinnan muutosten voimaantuloon&#58;

Luo

1. **uusi toolbox&#45;versio päivitetyllä työkalujoukolla&#46;** Testaa
2. **sitä versiokohtaisessa** kehittäjän (päätepisteessä&#46;) Ylenna
3. **se** &#45;päätepisteeseen, kun olet valmis&#46; `default_version` Jokainen

kuluttajan **päätepisteeseen osoittava agentti ottaa ylennetyn version automaattisesti käyttöön —** ei **koodimuutoksia eikä uudelleenkäyttöönottoa
&#40;Ensimmäinen luomasi versio ylennetään automaattisesti oletusversioksi&#46;&#41;**. (Tämä vastaa työkalujen hallinnassa sinisen ja)

vihreän käyttöönoton mallia&#58; validoit muutoksen erillään,/ja vaihdat sitten oletusversion kerralla kaikkien kuluttajien käyttöön&#46;
6&#46; Hallinta&#58; miten Toolbox parantaa ohjausta

---

## Toolbox on

oletusarvoisesti hallinnoitu **Sinun kannattaa tuntea seuraavat hallintakeinot&#58;**. RBAC

- **Myönnä toolboxin projektissa.** Foundry User **&#45;rooli** kehittäjälle, joka **hallitsee versioita ja OAuth&#45;virroissa kullekin** loppukäyttäjälle
  jonka identiteettiä käytetään välityspalvelimena&#46; **Kehoteagentit tarvitsevat roolin myös omalle instanssi&#45;identiteetilleen&#46; Isännöityjen agenttien kohdalla** tarkista kutsuvan identiteetin ja yhteyden todennusvaatimukset sen sijaan, että olettaisit
  kehittäjän käyttöoikeuksien siirtyvän suoritusaikaan&#46;
  Keskitetyt tunnistetiedot
  Työkalujen tunnistetiedot tallennetaan Foundry&#45;
- **yhteyksiin.** ei agenttikoodiin **tai**, tiedostoihin&#46; Alusta lisää ne ja uusii tunnisteet ajonaikaisesti&#46;
  Suojakaiteet `.env` RAI&#45;käytäntö
- **Liitä nimetty vastuullisen tekoälyn käytäntö toolbox&#45;versioon käyttämällä (&#45;arvoa&#46; Se toimii).** toolbox&#45;tasolla
  `policies.rai_config.rai_policy_name`riippumatta mistä tahansa **mallitason sisältösuodattimesta ja tarkistaa työkalujen syötteet ja tulosteet&#46;**, MCP&#45;hyväksyntä
  ilmoittaa työkalukohtaisesta käytännöstä&#46; Toolbox&#45;päätepiste
- **ei.** `tools/list` estä **&#45;arvon perusteella&#58;**
  agentin ajoympäristön `tools/call` on pysähdyttävä ja odotettava `require_approval="always"`käyttäjän päätöstä ennen jokaista kutsua&#46; Älä korvaa sovittimen metatietokäytäntöä yleisellä ”älä koskaan vaadi” &#45;asetuksella&#46; Katso **Työkalujen hyväksynnän valvonta** Yksityinen verkkoyhteys
  Toolbox tukee virtuaaliverkon määrityksiä yrityksille, jotka
  haluavat pitää liikenteen oman verkkonsa sisällä&#46; [Näkyvyys](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Koska työkalut luetteloidaan keskitetysti, saat viimein inventaarion siitä, mitä.** on olemassa ja kuka käyttää sitä&#46;
  Käytännön harjoitukset
- **Rakenna Oppitunnin 4 ratkaisu uudelleen.** Oppitunnin 4 agentti kovakoodaa Microsoft Learn MCP &#45;työkalun&#46; Luonnostele, miten
  siirtäisit työkalun

---

## toolboxiin ja määrittäisit uudelleen

1. **toolbox&#45;kuluttajan.** päätepisteeseen&#46; Mikä muuttuu
   &#45;tiedostossa? Mitä ei enää ole siellä? `agent-tools` Suunnittele version päivitys `main.py` Sinun on lisättävä Verkkohaku&#45;työkalu viiden agentin käyttämään aktiiviseen toolboxiin&#46; Kuvaile luonti → testaus → ylennys &#45;järjestys ja selitä, miksi yhtäkään viidestä agentista ei tarvitse ottaa uudelleen käyttöön&#46;
   Valitse todennuksen identiteetit `main.py`Luettele isännöidylle agentille, joka kutsuu OAuth&#45;pohjaista MCP&#45;työkalua
2. **toolboxin kautta, mitkä identiteetit tarvitsevat.** Foundry User
   &#45;roolin ja miksi&#46;
   Suojakaiteen sijoittelu
3. **Selitä mallitason sisältösuodattimen ja.** toolboxin suojakaiteen ero ja anna yksi esimerkki tilanteesta, jossa tarvitset nimenomaan toolboxin suojakaidetta&#46;
   Aiheeseen liittyvää&#58; taidot **Toolbox jakaa** työkaluja
4. **asioita, joita agentti voi kutsua.** &#46;
   Taito

---

## jakaa

ohjeita **versionhallittua tietopakettia, jota agentti noudattaa** (Oppitunti 14)esikatselu **vertailee näitä kahta ja näyttää, miten taito luodaan ja versioidaan&#46;** Resurssit **Toolboxin luominen, testaaminen ja käyttöönotto Foundryssa** (Työkaluluettelo — Foundry Agent Service). [Microsoft Agent Framework — Microsoft Foundry &#45;palveluntarjoaja](../lesson-14-memory-and-skills/README.md) (työkalut) Suojakaiteiden yleiskatsaus

---

## Aloita Foundryn käyttö VS Codessa

- [Foundry Toolkit](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Model Context Protocol](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Foundry Agent Service &#45;yleiskatsaus (Kehoteagentit Foundry Agent Servicessä)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Microsoft Copilot &#45;harnessin käyttäminen keoteagenttien kanssa](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [esikatselu (Microsoft Copilot &#45;harnessin julkistus ja isännöityjen agenttien vikasietoisuus)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Microsoft Copilot &#45;harnessin käyttämät agentit Copilot Studiossa](https://modelcontextprotocol.io/)
- [MCP&#45;päätepisteen](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [kuluttajan](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [kehittäjän (toolbox&#45;versioon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [&#45;arvo](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [&#45;arvo](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Vertaa Microsoft 365 Copilotin deklaratiivisia ja mukautetun moottorin agentteja](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworkin integrointi Foundry Agent Serviceen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Edellinen:** [Oppitunti 5 — tuotantokäyttöön isännöidyt agentit](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Seuraava:** [Oppitunti 7 — moniagenttisuus ja A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->