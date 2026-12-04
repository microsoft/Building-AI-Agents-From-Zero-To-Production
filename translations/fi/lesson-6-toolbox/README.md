# Oppitunti 6: Microsoft Toolbox — Hallinnoidut työkalut agenteille

Kuten [Oppitunti 5](../lesson-5-hosted-agents-production/README.md) osoittaa, isännöimäsi agentti toimii
tuotannossa säilytyksen ja hallinnan näkökulmasta, joita organisaatiosi tarvitsee. Mutta palaa oppitunnin 
4 agenttiin: jokainen työkalu oli **kovakoodattu** `main.py` — Microsoft Learn MCP URL, 
tiedostohakuvektorivarasto ja niin edelleen. Se toimii yhdelle agentille. Se ei **skaalaudu** 
organisaatioon, jossa on kymmeniä agenteja ja tiimejä.

Tässä oppitunnissa esitellään **Microsoft Toolbox**: tapa, jolla Foundry antaa sinun määritellä kuratoitu 
joukko työkaluja **kerran**, hallinnoida niitä **keskitetysti** ja tarjota ne mille tahansa agentille 
**yksittäisen, hallitun päästä-päähän -rajapinnan kautta**.

## Oppimistavoitteet

Tämän oppitunnin lopussa osaat:

- Selittää työkalujen leviämisen ongelman, jonka Toolbox ratkaisee.
- Kuvata **Build**- ja **Consume**-pilarit sekä työkalutyypit, joita toolbox voi sisältää.
- **Rakentaa** toolbox-version Foundry SDK:lla.
- **Käyttää** toolboxia Microsoft Agent Framework -isännöidyltä agentilta yksittäisen MCP-rajapinnan kautta.
- Käyttää **versiointia** työkalumuutosten toimittamiseen ilman agenttien koodin muutoksia tai uudelleenasennuksia.
- Soveltaa **hallintoa**: RBAC, tunnistetietojen injektointi ja suojakaaviot (RAI) -käytännöt.

---

## Esivaatimukset

1. Suoritettu [Lesson 4](../lesson-4-agentdeployment/README.md) ja mieluiten
   [Lesson 5](../lesson-5-hosted-agents-production/README.md).
2. **Microsoft Foundry** -projekti, jolla on oikeudet luoda ja hallita toolbox-resursseja.
3. **Azure CLI** kirjautunut: `az login`. Foundry toolbox -rajapinnat vaativat 
   `https://ai.azure.com/.default` tunnusalueen (näytetty alla olevassa koodissa).
4. **Python 3.12+** ja kurssin riippuvuudet asennettuna (`pip install -r ../requirements.txt`).
5. Ajantasainen, ei-eläkkeelle siirretty mallin käyttöönotto (esimerkiksi `gpt-5.1`). Vältä eläkkeelle siirrettyjä GPT-4o / GPT-4.1 malleja.

---

## 1. Ongelma: työkalujen leviäminen

Yksi agentti voi olla riippuvainen monista työkaluista — REST-rajapinnat, MCP-palvelimet, liittimet ja työnkulut — joilla jokaisella on oma todennusmallinsa ja omistajatiiminsä. Kun skaalaat organisaatiossa:


- **Tunnistetiedot kopioituvat** agenteille ja säilöille.
- **Hallinta on epäyhtenäistä** — jokainen agentti valvoo (tai unohtaa) käytännön itse.
- On **vähän näkyvyyttä** siitä, mitä työkaluja on olemassa tai kuka niitä käyttää.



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

Yrityksillä on jo infrastruktuuri — yhdyskäytävät, tunnistetietosäilöt, politiikat, havaittavuus.
Mikä puuttui, on kehittäjäkokemus, joka pakkaa sen **uudelleenkäytettäväksi,
löydettäväksi ja oletuksena hallituksi**. Se on Toolbox.

---

## 2. Mitä Toolbox on

**Toolbox** on **hallinnoitu Foundry-resurssi**. Määrittelet kuratoidun työkalusarjan kerran, hallitset
niitä keskitetysti Foundryssa ja tarjoat ne **yhden MCP-yhteensopivan päätepisteen kautta**, jota mikä tahansa
agentti voi käyttää. Suoritusajossa alusta hoitaa **tunnistetietojen injektoinnin, tokenin päivityksen ja
yrityspolitiikan toimeenpanon**.

Koska toolbox on hallinnoitu resurssi, voit lisätä, poistaa tai uudelleenkonfiguroida työkaluja **ilman
että agentin koodia tarvitsee muuttaa** — agentti yhdistyy aina samaan päätepisteeseen.

Toolbox kattaa työkalun elinkaaren neljän pilarin kautta; **Rakenna** ja **Käytä** ovat saatavilla
tänään:

| Pilari | Tila | Mitä se mahdollistaa |
|--------|--------|-----------------|
| **Rakenna** | Saatavilla tänään | Valitse työkaluja, konfiguroi todennus keskitetysti, julkaise uudelleenkäytettävä toolbox, jota mikä tahansa tiimi voi käyttää. |
| **Käytä** | Saatavilla tänään | Yhdistä mikä tahansa agentti yhteen MCP-yhteensopivaan päätepisteeseen löytääksesi ja käyttääksesi dynaamisesti kaikkia toolboxin työkaluja. |

Käyttöpintaa on **avoin**: mikä tahansa MCP-yhteensopiva suoritusympäristö tai asiakas voi käyttää toolboxia —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio tai
oma koodi.

### Työkalutyypit, joita toolbox voi sisältää

Verkkohaku · MCP · Azure AI Search · Kooditulkitseja · Tiedostohaku · OpenAPI · **Agentilta-agentille
(A2A)** · Fabric IQ · Työkaluhaku · Work IQ · Selainautomaatiot · Taitoviitteet, plus
**Guardrail (RAI) -käytäntö** työkalulaatikon tasolla.

> **Vinkki:** Lisää `description` **jokaiseen** työkaluun, jotta malli osaa valita oikean. Työkalulaatikko
> sallii enintään **yhden nimeämättömän työkalun per tyyppi** — anna jokaiselle saman tyyppiselle lisäinstanssille
> uniikki `name`, muuten saat `invalid_payload`-virheen.

---

## 3. Rakenna työkalulaatikko

Työkalulaatikoita hallitaan Foundry SDK:illa (Python/.NET/JavaScript), REST-rajapinnan, `azd`, ja
**Microsoft Foundry Toolkit for VS Code** avulla. Tässä on Python (`azure-ai-projects`) -kaava:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

Huomaa, mitä **et** tee: agentissa ei ole salaisuuksia. Tunnistetiedot pidetään Foundryn
**yhteys** (`project_connection_id`) ja alustalla injektoitu kutsuhetkellä.

> **Esikatselumuistutus.** Toolboxin **hallinta** (versioiden luominen/päivittäminen) on esikatselutoiminto.
> Edellä näkyvät `project.toolboxes.*`-toiminnot tulevat esikatselu-SDK-rakennuksissa, REST-rajapinnassa, `azd`,
> ja **Foundry Toolkit VS Codeen** — niitä **ei** ole kiinnitettyyn `azure-ai-projects`, jota käytetään
> muualla tässä kurssissa. Käsittele yllä olevaa koodipalaa Build-vaiheen muotona; klikattavan polun
> luomiseksi luo työkalupakki **Foundry-portaalissa** tai **Foundry Toolkitissä**. Alla oleva
> **Consume**-vaihe toimii tällä hetkellä kurssin kiinnitetyllä SDK:lla.

---

## 4. Kuluta työkalupakki agentiltasi

Työkalupakki tarjoaa **MCP-päätepisteen**. On kaksi mallia:

| Rooli | Päätepiste | Milloin käytetään |
|------|----------|-------------|
| **Työkalupakin kuluttaja** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Yhdistä agenteihin. Tarjoaa aina **oletusversion**. |
| **Työkalupakin kehittäjä** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Testaa tietty versio ennen edistämistä. |

> **Yhdistä agentit *kuluttaja*-päätepisteeseen.** Koska se tarjoaa aina oletusversion, voit
> edistää uusia versioita **muuttamatta agenttikoodia tai uudelleenasentamatta**.

### Integrointi Microsoft Agent Frameworkin isännöimään agenttiin

Muista, että Oppitunnissa 4 agentti lisäsi yhden kovakoodatun MCP-työkalun `client.get_mcp_tool(...)` kanssa. Toolboxin avulla
sen sijaan osoitat **yhden** `MCPStreamableHTTPTool` työkalupakin päätepisteeseen — ja agentti saa
**kaikki** työkalut työkalupakissa, jotka hallitaan keskitetysti:

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

Vastaava `.env` (huom: käytä **nykyistä** mallia, kuten `gpt-5.1`, **ei** lopetettua
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **Varmista ensin.** Ennen koko agentin kytkemistä, yhdistä MCP-asiakas-SDK (`pip install mcp`) kohtaan
> versiosidonnaisella **version-specific** päätepisteellä ja listaa työkalut varmistaaksesi, että ne latautuvat odotetusti.

### Suorita kulutusnäyte

Tämä oppitunti sisältää suoritettavan kuluttajapuolen esimerkin, [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). Se käyttää
samaa `FoundryChatClient.get_mcp_tool(...)`-mallia, jonka opit Oppitunnissa 2, mutta osoittaa yhden
MCP-työkalun **työkalupakki**-päätepisteeseesi — joten agentti saa kaikki työkalupakissa hallinnoidut työkalut:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

Avaa tulostettu `http://localhost:8096` URL ja esitä kysymys, joka käyttää jotakin
työkalupakkisi työkaluista. Lisää tai päivitä työkalu työkalupakkiin ja kysy uudelleen — **ilman että muutat tätä
koodia** — nähdäksesi keskitetyn hallinnan ja versioinnin toiminnassa.

---

## 5. Versiohallinta: vie työkalumuutokset turvallisesti

Työkalupakin versiointi antaa sinulle selkeän hallinnan siitä, milloin muutokset astuvat voimaan:

1. **Luo** uusi työkalupakin versio päivitetyn työkalusetin kanssa.
2. **Testaa** se versiokohtaisella (kehittäjän) päätepisteellä.
3. **Julkaise** se `default_version`, kun olet valmis.

Jokainen agentti, joka osoittaa **kuluttaja-**päätepisteeseen, ottaa kohdellun version automaattisesti käyttöön — **ei
koodimuutoksia, ei uudelleenasennusta**. (Ensimmäinen luomasi versio promotoidaan automaattisesti oletukseksi.)

Tämä on työkaluhallinnan vastine blue/green -käyttöönotolle: validoit muutoksen eristyksessä,
ja käännät sitten oletuksen kaikille kuluttajille kerralla.

---

## 6. Hallinnointi: miten Toolbox parantaa hallintaa

Toolbox on **oletuksena hallinnoitu**. Tunnetut hallinnointivivut:

- **RBAC.** Myönnä **Foundry User** -rooli projektiin jokaiselle identiteetille: **kehittäjälle** joka
  hallinnoi toolbox-versioita, **agentin hallitulle identiteetille** (isännöidyissä agenteissa, jotka kutsuvat työkaluja
  ajon aikana), sekä OAuth-prosessien kohdalla **lopulliselle käyttäjälle**, jonka identiteettiä käytetään välityspalvelimena.
- **Keskitetyt tunnistetiedot.** Työkalujen tunnistetiedot sijaitsevat Foundryn **yhteyksissä**, eivät agenttikoodissa
  tai `.env`-tiedostoissa. Alusta syöttää ne ja päivittää tokenit ajon aikana.
- **Turvarajat (RAI-politiikka).** Liitä nimetty vastuullisen tekoälyn politiikka toolbox-version kautta
  `policies.rai_config.rai_policy_name`. Se toimii **toolbox-kerroksessa**, itsenäisesti mallikohtaisesta
  sisältösuodattimesta, jolla suodatetaan työkalun tulot ja lähdöt.
- **MCP-hyväksyntä.** Yksittäisen työkalun `require_approval` määrittää, tarvitseeko MCP-työkalukutsu hyväksynnän —
  sama hyväksyntätyönkulku, jonka näit [Opetus 5 §7](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **Yksityinen verkko.** Toolbox tukee yritysten virtuaaliverkkokonfiguraatioita, jotka
  pitävät liikenteen oman verkon sisällä.
- **Näkyvyys.** Koska työkalut on keskitetysti katalogoitu, saat vihdoin inventaarion olemassaolevista
  työkaluista ja niiden käyttäjistä.

---

## Käytännön harjoitukset

1. **Uudelleenjärjestä Opetus 4.** Opetus 4:n agentti kovakoodaa Microsoft Learn MCP -työkalun. Suunnittele,
   miten siirtäisit kyseisen työkalun `agent-tools` toolboxiin ja osoittaisit `main.py` toolbox-kuluttajan
   päätepisteeseen. Mitä muuttuu `main.py`? Mitä ei enää ole siellä?
2. **Suunnittele versionkorotus.** Sinun täytyy lisätä Web Search -työkalu elävään toolboxiin, jota käyttää viisi
   agenttia. Kuvaile luonti → testaus → promotio -sarja ja selitä, miksi kukaan viidestä agentista
   ei tarvitse uudelleenasentaa.
3. **Valitse tunnisteet.** Isännöidylle agentille, joka kutsuu OAuth-pohjaista MCP-työkalua toolboxin kautta,
   listaa, mitkä identiteetit tarvitsevat **Foundry User** -roolin ja miksi.
4. **Turvarajan sijoittaminen.** Selitä ero mallikohtaisen sisältösuodattimen ja
   toolbox-turvarajan välillä, ja anna yksi tilanne, jossa toolbox-turvaraja on erityisen tarpeen.

---

## Resurssit

- [Luo, testaa ja ota toolbox käyttöön Foundryssa](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Työkaluluettelo — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry provider (tools)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Turvarajat yleiskatsaus](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Aloita Foundry kanssa VS Codessa (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**Edellinen:** [Opetus 5 — Tuotannossa isännöidyt agentit](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Seuraava:** [Opetus 7 — Multi-Agent & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->