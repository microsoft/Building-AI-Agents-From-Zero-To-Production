# Oppitunti 4: Agentin käyttöönotto Microsoft Foundryn isännöidyillä agenteilla ja ChatKitilla

Tässä oppitunnissa näytetään, miten työkaluja käyttävä agentti otetaan käyttöön Microsoft Foundryssa isännöitynä agenttina ja miten sen kanssa vuorovaikutukseen luodaan ChatKit-pohjainen käyttöliittymä.

## Arkkitehtuuri

Isännöity agentti on **yksi `DevOnboardingAgent`** (joka suoritetaan ympäristössä `gpt-5.1`) ja vastaa kehittäjien perehdytyskysymyksiin kahden isännöidyn työkalun avulla: **File Search** -työkalulla, joka käyttää työntekijähakemiston vektoritietovarastoa, ja **Microsoft Learn MCP** -työkalulla. ChatKit React -käyttöliittymä kommunikoi FastAPI-taustapalvelun kanssa, joka kutsuu agenttia Foundryn **Responses API:n kautta**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Edellytykset

1. **Microsoft Foundry -projekti** alueella, joka tukee isännöityjä agentteja ja käyttämiäsi työkaluja
   (Kurssin esimerkissä käytetään North Central US -aluetta; tarkista [ajantasainen saatavuus](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** todennettuna (`az login`)
3. **Azure Developer CLI** (`azd`) ja sen Microsoft Foundry -laajennus suositeltua käyttöönottoa varten
4. **Python 3.13** isännöityä suoritusympäristöä varten (ChatKit tukee myös Python 3.12:ta)sekä **Node.js 22.12+** Viteä varten
5. Käyttöön otettu `gpt-5.1` ja työntekijähakemiston vektoritietovarasto **samassa projektissa**. Käytä tarvittaessa [kurssin vektoritietovaraston määritysskriptiä](../../../setup_vector_store.py) .
6. Käyttöönottoa varten **Foundry Project Manager** -rooli sekä agentin identiteetille asianmukaiset käyttöoikeudet malliin ja työkaluihin. Katso [isännöidyn agentin käyttöoikeudet](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Pika-aloitus

> **Miksi isännöity agentti?** Kehoteagentin avulla Foundry voi suorittaa mallin, ohjeiden
> ja tuettujen työkalujen muodostaman kokoonpanon; isännöity agentti suorittaa omaa koodiasi ja käyttämääsi kehystä.
> Tällä kurssilla Microsoft Agent Frameworkin orkestrointi, riippuvuudet ja tulevat
> siirrot agenttien välillä pysyvät omassa hallinnassasi, kun taas Foundry hallinnoi isännöintiä.
> Alla olevassa käyttöönotossa aloitetaan yhdellä työkaluja käyttävällä perehdytysagentilla, ei oppituntien 2–3
> täydellä monen agentin työnkululla.
> Palaa kohtaan [Agenttityypin valinta oppitunnissa 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> ennen kuin valitset suoritusympäristön omaan käyttötarkoitukseesi.

### 1. Määritä ympäristömuuttujat

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Ota isännöity agentti käyttöön

**Vaihtoehto A: Ota lähdekoodi käyttöön työkalulla `azd` (suositus; ei vaadi Dockeria tai rekisteriä).** Aloita hakemistosta
`lesson-4-agentdeployment`. Manifesti käyttää olemassa olevaa projektia ja mallia; älä luo
uutta projektia vain tämän esimerkin suorittamista varten. Kun käytössä on `azd` 1.40.2 ja `azure.ai.agents` 1.3.1
1.3.1-laajennus, ei-interaktiivinen Python-pohja käyttää oletusarvoisesti koodin käyttöönottoa. Tässä mallipohja
valitsee sen jo: `codeConfiguration` määrittää Python 3.13:n ja `main.py`. `azd deploy` lataa
lähdekoodin etäkoontia varten; se **ei** koosta viereistä Dockerfile-tiedostoa. Palvelun
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) jättää virtuaaliympäristön, `.env` tiedostot ja
muut paikalliset artefaktit latauksen ulkopuolelle. Käyttöönotot ja kutsut voivat aiheuttaa kustannuksia.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Käytä uutta kohdehakemistoa komennolle `init`; suorita myöhemmät `azd` komennot ja tee agentin muutokset tässä
alustetussa kopiossa. Käytä projektin **resurssitunnusta** kohteessa `--project-id`, älä sen HTTPS-rajapinnan päätepistettä.
Käyttöönotto lukee ympäristön `azd` muuttujat, **ei** oppitunnin tiedostoa `.env`. Foundry lisää `FOUNDRY_PROJECT_ENDPOINT`;
manifesti määrittää mallin ja vektorivaraston arvot. Odota, että versiosi tilaksi ilmoitetaan
**aktiivinen**, ja aseta sitten `HOSTED_AGENT_NAME` oppitunnin tiedostossa `.env` arvoksi **käyttöön otetun agentin nimi**
lähteestä `show`. Toisen käyttäjän agentin nimen käyttäminen loisi uuden version hänen agentistaan.
Päätepisteen, istuntotiedostojen ja lokien tarkastelusta on lisätietoja ohjeessa [Käyttöön otetun isännöidyn
agentin hallinta](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Katso myös [isännöinti Agent Frameworkilla](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Vaihtoehto B: Rekisteröi oma Linux-säilö.** Käytä olemassa olevaa rekisteriä. Tarvitset siirto-oikeuden,
ja Foundry-projektin hallittu identiteetti tarvitsee **AcrPull** (tai **Container Registry Repository
Reader** -roolin ABAC-yhteensopivassa rekisterissä). Katso [säilöjen vaatimukset ja käyttöoikeudet](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Aseta `IMAGE_URI` oppitunnin tiedostossa `.env` arvoksi rekisterin kirjautumispalvelin, tietovarasto ja yksilöllinen tunniste.
Hakemistosta `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry valmistelee jokaisen rekisteröidyn version automaattisesti. Valinnainen [rekisterin Bicep-määritys](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
luo vain ACR:n ja resurssiryhmän; se ei määritä Foundrya eikä määritä rekisterirooleja.

<a id="3-start-the-chatkit-backend"></a>

### 3. Käynnistä ChatKit-taustapalvelin

Avaa **uusi pääte tietovaraston juurihakemistossa**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Palvelin lataa tiedoston `../.env`. Tarkista osoitteessa `http://127.0.0.1:8001/health` paikallinen valmius
kutsumatta Foundrya. Kun lähetät viestin, palvelin käyttää kehittäjäidentiteettiäsi ja nimetyn agentin oletusjulkaisua
. ChatKit säilyttää oman paikallisen SQLite-keskustelutallenteensa ja lähettää viimeisimmät viestit
jokaisella keskusteluvuorolla.

### 4. Käynnistä ChatKit-käyttöliittymä

Avaa toinen **uusi pääte tietovaraston juurihakemistossa**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Avaa `http://localhost:3000`. Vite välittää pyynnöt osoitteesta `/chatkit` osoitteeseen `127.0.0.1:8001`; jos muutat
taustapalvelimen porttia, aseta `BACKEND_URL` käynnistäessäsi Viten. Molemmat palvelimet ovat **yhden käyttäjän paikallisia demoja**.
Taustapalvelin hyväksyy `/chatkit` pyyntöjä vain selaimen täsmällisestä alkuperästä
`http://localhost:3000` ja vain, kun `application/json` on sisältötyyppi. Pyynnöt, joiden Origin puuttuu, on
`null`tai on eri, hylätään. Tämä koskee myös komentoriviltä tehtyjä API-kutsuja, joilla ei ole alkuperää.
Nämä selaimen pyyntötarkistukset eivät ole todennusta.
Älä altista välityspalvelinta tai taustapalvelinta muille käyttäjille. Tuotantokäyttö edellyttää todennusta, käyttäjäkohtaista
säilökontekstia, saman alkuperän `/chatkit` reittiä sekä rekisteröityä julkista `VITE_CHATKIT_API_DOMAIN_KEY`
käyttöliittymän koontivaiheessa. Selaimen on myös päästävä OpenAI ChatKit CDN:ään.

### 5. Testaa sovellusta

Avaa `http://localhost:3000` selaimessa ja kokeile näitä kyselyitä:

**Työntekijähaku:**
- "Olen uusi täällä! Onko kukaan työskennellyt Microsoftilla?"
- "Kenellä on kokemusta Azure Functionsista?"

**Oppimisresurssit:**
- "Luo oppimispolku Kubernetesille"
- "Mitä sertifiointeja minun kannattaisi tavoitella pilviarkkitehtuurin alalla?"

**Ohjelmointiapu:**
- "Auta minua kirjoittamaan Python-koodia, jolla muodostetaan yhteys CosmosDB:hen"
- "Näytä, miten Azure Function luodaan"

**Kahteen työkaluun liittyvät kysymykset:**
- "Olen aloittamassa pilvi-insinöörinä. Keihin minun kannattaisi verkostoitua ja mitä minun pitäisi oppia?"

## Projektin rakenne

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## Agentti ja sen työkalut

Isännöity agentti on **yksittäinen agentti** (`DevOnboardingAgent`, joka on määritelty tiedostossa `hosted-agent/main.py`) ja joka käsittelee perehdytyksen kolmea osa-aluetta. Sen sijaan, että se ohjaisi erillisiä aliagentteja, se tarjoaa jokaisen toiminnon työkaluna (tai tukeutuu suoraan malliin):

| Toiminto | Toteutus | Työkalu |
|-----------|------------------|------|
| **Työntekijöiden haku ja verkostoituminen** | Foundryn isännöimä File Search työntekijähakemiston vektoritietovarastossa | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Oppiminen ja koulutus** | Microsoft Learn MCP -palvelin (isännöity MCP-työkalu) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Ohjelmointiapu** | Käsitellään suoraan `gpt-5.1` mallilla — ei ulkoista työkalua | — |

Agentti luodaan komennolla `Agent(client=client, ...)` ja sitä palvellaan portissa 8088 komennolla
`ResponsesHostServer(agent).run()`. Isäntäsovitin käsittelee Responses-historian; sisäisen mallin
asiakas ei myöskään tallenna keskustelusta erillistä kopiota.

> **Suunnitteluhuomio.** Tämän oppitunnin aiemmissa luonnoksissa käytettiin `HandoffBuilder` monen agentin työnkulkua (Triage → asiantuntijat). Toimitettu agentti on yksittäinen työkaluja käyttävä agentti, joka on helpompi ottaa käyttöön ja hahmottaa perehdytykseen liittyvässä kysymys-vastauskäytössä. Esimerkkejä usean agentin orkestroinnista ja tehtävien siirroista on oppitunneilla 2 ja 3.

<a id="smoke-testing-the-hosted-agent-ci-gate"></a>

## Isännöidyn agentin toimintatestaus (CI-portti)

Isännöidyn agentin ”onnistunut” käyttöönotto todistaa vain, että hallintataso hyväksyi
määrityksen — se **ei** todista, että agentti todella vastaa. Puuttuva riippuvuus,
virheellinen mallin reititys tai vanhentunut yhteys voi jättää agentin vihreään mutta vastaamattomaan tilaan.

Tämän oppitunnin mukana toimitetaan kevyt **toimintatesti** , joka toimii nopeana ja edullisena käyttöönoton jälkeisenä
tarkistuksena. Se käyttää [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action -toimintoa, joka lähettää kehotteet agentin Foundry-palvelun **Responses** päätepisteeseen POST-pyyntöinä
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ja tarkistaa palautetun tekstin. Se havaitsee muutamassa sekunnissa rikkoutuneet käyttöönotot, todennuksen taantumat,
järjestelmäkehotteen ajautumisen ja keskusteluketjujen rikkoutumisen.

> Toimintatestit **eivät** korvaa täysimittaisia arviointeja, joita käsitellään
> [oppitunnilla 3](../lesson-3-agent-evals/README.md) — ne täydentävät niitä. Toimintatestit
> vastaavat kysymykseen *"onko agentti tavoitettavissa, vastaako se ja noudattaako se kehotteiden perusvaatimuksia?"*;
> arvioinnit vastaavat kysymykseen *"kuinka hyvä vastaus on?"*. Suorita edullinen tarkistus jokaisen käyttöönoton yhteydessä.

### Mitä testataan

Luettelo sijaitsee tiedostossa [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ja testaa agentin kolmea osa-aluetta sekä kehotteiden noudattamista ja monivuoroisten keskustelujen käsittelyä:

| Testi | Mitä se tarkistaa |
|------|------------------|
| `reachability` | Agentti vastaa aiheeseen liittyvällä, ei-tyhjällä tekstillä |
| `employee-search` | Tiedostohaun toimialue palauttaa onnistuneen `200` (vastaus riippuu datasta) |
| `learning-path` | Oppimisen toimialue toistaa aiheen ja tuottaa polkumaisen vastauksen |
| `coding-assistance` | Koodauksen toimialue palauttaa koodinmuotoisen Python-vastauksen |
| `prompt-adherence-offtopic` | Vastauksessa ei esiinny tiettyjä kakkureseptien termejä; tämä on epäsuora mittari, ei laadunarviointi |
| `threading-turn-1/2` | Keskustelun tila säilytetään vuorojen välillä seuraavan avulla: `previous_response_id` |

### Suorittaminen CI-ympäristössä

Työnkulku [Foundry-kurssin validointi](../../../.github/workflows/smoke-test-hosted-agent.yml)
tarkistaa Pythonin toiminnan, käyttöliittymän koonnit, käyttöönottopaketoinnin ja dokumentaation ilman Azure-palvelun
tiliä. Paikalliset komennot ovat kohdassa [Esimerkkien validointi](../README.md#validate-the-samples) .
Azureen yhdistetty perustesti on erillinen: valitse Actionsissa **Foundry course validation → Run
workflow** kohteessa `main`, valitse `hosted` ja kohdista se olemassa olevaan agenttiin. Testi lähettää laskutettavia kehotteita;
se ei ota resursseja käyttöön.

Määritä perustestityötä varten seuraavat tietovaraston **muuttujat** ja **salaisuudet** :

| Tyyppi | Nimi | Arvo |
|------|------|-------|
| Muuttuja | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Muuttuja | `HOSTED_AGENT_NAME` | Käyttöön otetun agentin nimi (esim. `dev-onboarding` — nimen on vastattava käyttöönottoasi) |
| Salaisuus | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC-federoitu identiteetti kohteelle `azure/login` |

Suorittajan identiteetti tarvitsee **Foundry User** -roolin **Foundry-projektin laajuudessa** tämän
esimerkin Responses- ja keskustelutoimintoja varten. Roolin aiempi nimi oli **Azure AI User**;
sen roolitunnus ei ole muuttunut. Käytä roolitunnusta nimenmuutoksen käyttöönoton aikana:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Suorittaminen paikallisesti

Voit suorittaa saman luettelon ennen muutosten lähettämistä. Hanki datatason tunnus, jonka laajuutena on
`https://ai.azure.com/` ja kohdista suoritin käyttöönottoosi:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Paluukoodit: `0` kaikki läpäisty, `1` väittämä epäonnistui, `2` suorittimen virhe (virheellinen luettelo / tunnus).

## Mitä validoidaan

Tarkistettu 10. joulukuuta 2026 tilapäisessä Microsoft Foundry -projektissa, jossa on `gpt-5.1` -käyttöönotto.

| Vaihe | Tulos |
|------|--------|
| `setup_vector_store.py` odottaa indeksointia, minkä jälkeen agentti vastaa työntekijähakemistoa koskeviin kysymyksiin | Suoritettu todellisessa ympäristössä |
| Isännöidyn agentin paikallinen suoritus: lähteisiin perustuva hakemistovastaus ja koodausvastaus | Suoritettu todellisessa ympäristössä |
| Vaihtoehdon A lähdekoodin käyttöönotto, `show`, `doctor`, kaksi kutsua samassa istunnossa, joissa muistetaan ensimmäinen vuoro | Suoritettu todellisessa ympäristössä laajennuksen `azure.ai.agents` aiemmalla koontiversiolla (beta.22) ja uudelleen versioilla `azd` 1.40.2 ja `azure.ai.agents` 1.3.1 |
| Pikatestit tiedostossa `hosted-agent/tests/smoke-tests.json` käyttöönotettua agenttia vastaan | Ensimmäisessä ajossa läpäistiin 6 testiä 7:stä, koska agentti vastasi aiheeseen liittymättömään pyyntöön. Tiedoston `main.py` rajausohjeita tiukennettiin, minkä jälkeen uusinta-ajossa läpäistiin kaikki 7 testiä molemmilla työkaluketjuilla |
| ChatKit-taustapalvelu käyttöönotettua agenttia vastaan: suoratoistettu vastaus ja keskustelun toisto uudelleenkäynnistyksen jälkeen | Ajettiin oikeassa ympäristössä vain laajennuksen aiemmalla koontiversiolla. Käyttöliittymä koottiin, mutta sitä ei käytetty selaimella |
| `azd ai agent delete --force` | Ajettiin oikeassa ympäristössä; agentti ja sen versiot poistettiin |
| Offline-testit (`hosted-agent` 2, `chatkit-server` 4), säilön koonti ja `/readiness` -tarkistus | Testit ja säilön koonti onnistuvat paikallisesti; `/readiness` palauttaa HTTP 200 -vastauksen ja Dockerin kuntotarkistus onnistuu. Nämä on määritetty pull request -pyyntöjen CI-tarkistuksiksi; uudelleen kirjoitettua työnkulkua ei ole vielä ajettu GitHubissa |

**Ei ajettu:** Vaihtoehto B (`deploy.py` imagen siirtäminen omaan rekisteriin ja rekisteröiminen),
manuaalinen GitHub Actions -pikatestityö ja GitHubin isännöimä CI-säilön koonti.

## Vianmääritys

### Agentti ei vastaa
- Varmista, että isännöity agentti on otettu käyttöön ja että se on käynnissä Microsoft Foundryssa
- Tarkista, että `HOSTED_AGENT_NAME` vastaa käyttöönottoasi ja että julkaisuversio on **aktiivinen**

### Vektorisäilön virheet
- Varmista, että `VECTOR_STORE_ID` on määritetty oikein
- Varmista, että vektorisäilö sisältää työntekijätiedot

### Todennusvirheet
- Suorita `az login` valtuustietojen päivittämiseksi
- Varmista, että sinulla on pääsy Microsoft Foundry -projektiin

## Resurssit

- [Microsoft Foundryn isännöidyt agentit](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKitin itse isännöidyt esimerkit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Microsoft Foundry -agenttien pikatestaus GitHub Actionsilla (blogi)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Servicen yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Servicen kehoteagentit](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot -ajoympäristön käyttö kehoteagenttien kanssa (esiversio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot -ajoympäristön julkistus ja isännöityjen agenttien häiriönsietokyky](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot -ajoympäristöön perustuvat agentit Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilotin deklaratiivisten ja mukautettua moottoria käyttävien agenttien vertailu](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworkin integrointi Foundry Agent Serviceen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Roolipohjainen käyttöoikeuksien hallinta Microsoft Foundryssa](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Seuraavat vaiheet

Jos käytössä on **erillinen testiagentti**, suorita `azd ai agent show --output json` alustetussa kopiossa
ja tarkista nimi ennen komennon suorittamista `azd ai agent delete --force`. Tämä poistaa **kaikki versiot**
ja päättää agentin istunnot. Poista mahdolliset testikeskustelut, employee-directory-niminen
vektorisäilö **ja sen erikseen ladattu lähdetiedosto** vain, jos loit ne tätä harjoitusta varten.
Poista kaikki luomasi imaget. Poista erillinen laboratorio
resurssiryhmä vasta varmistettuasi, ettei se sisällä yhteisiä projekteja, malleja tai tietoja. Pysäytä
paikalliset palvelimet ja poista `chatkit-server/chatkit_onboarding.db` jos et enää tarvitse sen transkriptiota.

Agenttisi toimii Microsoftin hallinnoimassa infrastruktuurissa. Jos haluat ottaa sen käyttöön yrityksen tuotantoympäristössä –
hallita sen tietojen sijaintia (tietosuvereniteetti, yksityiset verkkoyhteydet, oma Azure
Cosmos DB / Storage / AI Search) ja hallinnoida sen työkaluja – siirry kohtaan
**[Oppitunti 5: Tuotannossa isännöidyt agentit](../lesson-5-hosted-agents-production/README.md)**, jossa
selitetään keskeinen ero **Hosted Agents** ja **Capability Hosts -ratkaisujen välillä**.

Kun agentti on otettu käyttöön, voit myös [suorittaa sen aikataulun mukaan rutiinien avulla](../lesson-10-routines/README.md)
(esikatselu) ja [valvoa sitä tuotannossa](../lesson-12-production-monitoring/README.md).
Jos haluat hyväksyä muutokset vasta savutestien ja arviointien jälkeen ja siirtää sitten testatun version eteenpäin, katso
[Oppitunti 13: CI/CD agenteille](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->