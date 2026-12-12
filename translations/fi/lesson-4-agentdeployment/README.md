# Oppitunti 4: Agentin käyttöönotto Microsoft Foundry Hosted Agents- ja ChatKit-palveluilla

Tässä oppitunnissa näytetään, miten työkaluja käyttävä agentti otetaan käyttöön Microsoft Foundryssa isännöitynä agenttina ja miten luodaan ChatKit-pohjainen käyttöliittymä sen kanssa toimimiseen.

## Arkkitehtuuri

Isännöity agentti on **yksittäinen `DevOnboardingAgent`** (käynnissä `gpt-5.1`) ja vastaa kehittäjien perehdytykseen liittyviin kysymyksiin kahden isännöidyn työkalun avulla: **File Search** työntekijähakemiston vektoritietovarastoa käyttävä työkalu sekä **Microsoft Learn MCP** -työkalu. ChatKit React -käyttöliittymä käyttää FastAPI-taustapalvelua, joka kutsuu agenttia Foundryn **Responses API -rajapinnan**.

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
   (Kurssin esimerkissä käytetään North Central US -aluetta. Tarkista [ajantasainen saatavuus](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** kirjautuneena (`az login`)
3. **Azure Developer CLI** (`azd`) Microsoft Foundry -laajennuksella suositeltua käyttöönottoa varten
4. **Python 3.13** isännöityä suoritusympäristöä varten (ChatKit tukee myös Python 3.12:ta), ja **Node.js 22.12+** Viteä varten
5. A `gpt-5.1` käyttöönotto ja työntekijähakemiston vektoritietovarasto **samassa projektissa**. Käytä tarvittaessa [kurssin vektoritietovaraston määrityskomentosarjaa](../../../setup_vector_store.py) .
6. Rooli **Foundry Project Manager** käyttöönottoa varten sekä agentin identiteetille sopivat malli- ja työkalukäyttöoikeudet. Katso [isännöidyn agentin käyttöoikeudet](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Pika-aloitus

> **Miksi isännöity agentti?** Kehoteagentti antaa Foundryn suorittaa mallin, ohjeiden
> ja tuettujen työkalujen määrityksen; isännöity agentti suorittaa omaa koodiasi ja kehystäsi.
> Tässä kurssissa Microsoft Agent Frameworkin orkestrointi, riippuvuudet ja tulevat
> siirrot pysyvät omassa hallinnassasi, kun Foundry huolehtii isännöinnistä.
> Alla oleva käyttöönotto alkaa yhdestä perehdytysagentista, joka käyttää työkaluja, eikä oppituntien 2–3
> täydestä moniagenttisesta työnkulusta.
> Tutustu uudelleen aiheeseen [Agenttityypin valinta oppitunnissa 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> ennen suoritusympäristön valitsemista omaan käyttötapaukseesi.

### 1. Määritä ympäristömuuttujat

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Ota isännöity agentti käyttöön

**Vaihtoehto A: Ota lähdekoodi käyttöön komennolla `azd` (suositeltu vaihtoehto; Dockeria tai rekisteriä ei tarvita).** Aloita kohdasta
`lesson-4-agentdeployment`. Manifesti käyttää olemassa olevaa projektia ja mallia; älä luo
uutta projektia vain tämän esimerkin suorittamista varten. Kun käytössä on `azd` 1.40.2 ja `azure.ai.agents` 1.3.1
laajennus, vuorovaikutukseton Python-runkoprojekti käyttää oletusarvoisesti koodin käyttöönottoa. Tässä mallipohjassa
se on jo valittu: `codeConfiguration` määrittää Python 3.13:n ja `main.py`. `azd deploy` lataa
lähdekoodin etäkoontia varten; se ei **rakenna** vieressä olevaa Dockerfile-tiedostoa. Palvelun
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) jättää virtuaaliympäristön, `.env` tiedostot ja
muut paikalliset artefaktit latauksen ulkopuolelle. Käyttöönotosta ja kutsuista voi aiheutua kustannuksia.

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

Käytä kohteena tyhjää hakemistoa komennolle `init`; suorita myöhemmät `azd` komennot ja tee agentin muutokset tässä
alustetussa kopiossa. Käytä projektin **resurssitunnusta** arvolle `--project-id`, älä sen HTTPS API -päätepistettä.
Käyttöönotto lukee `azd` ympäristömuuttujan, **ei** oppitunnin `.env`. Foundry lisää `FOUNDRY_PROJECT_ENDPOINT`;
manifesti antaa mallin ja vektoritietovaraston arvot. Odota, kunnes versiosi tilana näkyy
**aktiivinen**, ja määritä sitten `HOSTED_AGENT_NAME` oppitunnissa `.env` käyttämään **käyttöönotetun agentin nimeä**
kohdasta `show`. Jos käytät jonkun toisen agentin nimeä, luot siitä uuden version.
Katso ohjeet päätepisteen, istuntotiedostojen ja lokien tarkasteluun kohdasta [Käyttöönotetun isännöidyn agentin
käyttö](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Katso [Agent Frameworkin isännöinti](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Vaihtoehto B: Rekisteröi oma Linux-säilö.** Käytä olemassa olevaa rekisteriä. Tarvitset siihen kirjoitusoikeuden,
ja Foundry-projektin hallitulla identiteetillä on oltava **AcrPull- tai** (Container Registry Repository **Reader
-rooli ABAC-yhteensopivassa rekisterissä** -rooli). Katso [säilöä koskevat vaatimukset ja käyttöoikeudet](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Määritä `IMAGE_URI` oppitunnissa `.env` rekisterin kirjautumispalvelimeksi, säilöksi ja yksilölliseksi tunnisteeksi.
Kohteesta `lesson-4-agentdeployment`:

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
luo vain ACR:n ja resurssiryhmän; se ei määritä Foundrya eikä anna rekisterirooleja.

### 3. Käynnistä ChatKit-taustapalvelu

Avaa **uusi pääte repositorion juuressa**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Palvelin lataa `../.env`. Tarkista paikallinen valmius osoitteesta `http://127.0.0.1:8001/health` ilman Foundry-kutsua
Kun lähetät viestin, se käyttää kehittäjäidentiteettiäsi ja nimetyn agentin oletusversiota.
ChatKit tallentaa keskusteluhistorian omaan paikalliseen SQLite-tietokantaansa ja lähettää viimeisimmät viestit
jokaisen vuoron mukana.

### 4. Käynnistä ChatKit-käyttöliittymä

Avaa toisessa **uudessa päätteessä repositorion juuressa**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Avaa `http://localhost:3000`. Vite välittää pyynnöt edelleen osoitteeseen `/chatkit` osoitteeseen `127.0.0.1:8001`; jos muutat
taustapalvelun porttia, määritä `BACKEND_URL` Viteä käynnistettäessä. Molemmat palvelimet ovat **paikallisia yhden käyttäjän esittelyversioita**.
Älä altista välityspalvelinta tai taustapalvelua muille käyttäjille. Tuotantokäyttö edellyttää todennusta, käyttäjäkohtaista
tietovarastokontekstia, saman alkuperän `/chatkit` reittiä ja rekisteröityä julkista `VITE_CHATKIT_API_DOMAIN_KEY`
arvoa käyttöliittymän koontivaiheessa. Selaimella on myös oltava pääsy OpenAI ChatKit CDN:ään.

### 5. Testaa sovellusta

Avaa `http://localhost:3000` selaimessasi ja kokeile seuraavia kyselyitä:

**Työntekijöiden haku:**
- "Olen uusi täällä! Onko kukaan työskennellyt Microsoftilla?"
- "Kenellä on kokemusta Azure Functionsista?"

**Oppimateriaalit:**
- "Luo oppimispolku Kubernetesille"
- "Mitä sertifikaatteja minun kannattaisi suorittaa pilviarkkitehtuurista?"

**Ohjelmointiapu:**
- "Auta minua kirjoittamaan Python-koodia CosmosDB-yhteyden muodostamiseen"
- "Näytä, miten Azure Function luodaan"

**Kahteen työkaluun liittyvät kysymykset:**
- "Aloitan pilvi-insinöörinä. Kehen minun pitäisi ottaa yhteyttä ja mitä minun pitäisi opiskella?"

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

Isännöity agentti on **yksittäinen agentti** (`DevOnboardingAgent`, joka on määritetty tiedostossa `hosted-agent/main.py`) ja käsittelee kolmea perehdytyksen aihealuetta. Erillisten aliagenttien orkestroinnin sijaan se tarjoaa kunkin toiminnon työkaluna (tai luottaa suoraan malliin):

| Toiminto | Toteutustapa | Työkalu |
|-----------|------------------|------|
| **Työntekijähaku ja yhteyshenkilöt** | Foundryn isännöimä File Search työntekijähakemiston vektoritietovarastossa | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Oppiminen ja koulutus** | Microsoft Learn MCP -palvelin (isännöity MCP-työkalu) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Ohjelmointiapu** | Käsitellään `gpt-5.1` suoraan mallissa – ei ulkoista työkalua | — |

Agentti luodaan käyttämällä `Agent(client=client, ...)` ja sitä palvellaan portissa 8088 käyttäen
`ResponsesHostServer(agent).run()`. Isäntäadapteri käsittelee Responses-historian; sisäinen mallin
asiakas ei tallenna lisäksi päällekkäistä keskusteluhistoriaa.

> **Suunnitteluhuomautus.** Tämän oppitunnin aiemmissa luonnoksissa käytettiin `HandoffBuilder` moniagenttista työnkulkua (Lajittelu → erikoisagentit). Julkaistussa agentissa käytetään yhtä työkaluja hyödyntävää agenttia, joka on helpompi ottaa käyttöön ja jonka toimintaa on helpompi ymmärtää perehdytyskysymyksissä. Esimerkkejä moniagenttisesta orkestroinnista ja siirroista on oppitunneissa 2 ja 3.

## Isännöidyn agentin savutestaus (CI-portti)

Isännöidyn agentin onnistunut käyttöönotto osoittaa vain, että ohjaustaso hyväksyi
määrityksen – se ei **osoita** agentin vastaavan todellisuudessa. Puuttuva riippuvuus,
virheellinen mallin reititys tai vanhentunut yhteys voi jättää agentin näennäisesti toimivaksi mutta hiljaiseksi.

Tässä oppitunnissa on kevyt **savustesti,** joka toimii nopeana ja edullisena käyttöönoton jälkeisenä
porttina. Se käyttää [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action -toimintoa POST-pyyntöjen lähettämiseen agentin Foundry **Responses-** päätepisteeseen
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ja palautetun tekstin tarkistamiseen. Se havaitsee rikkinäiset käyttöönotot, todennuksen taantumat,
järjestelmäkehotteen muutokset ja ketjutusongelmat sekunneissa.

> Savutestit **eivät** korvaa oppitunnin 3 kattavia arviointeja
> [—](../lesson-3-agent-evals/README.md) vaan täydentävät niitä. Savutestit
> vastaavat kysymykseen: *"onko agenttiin yhteys, vastaako se ja noudattaako se kehotteen perusodotuksia?"*;
> arvioinnit vastaavat kysymykseen: *"kuinka hyvä vastaus on?"*. Suorita edullinen tarkistus jokaisen käyttöönoton yhteydessä.

### Mitä testataan

Testiluettelo on tiedostossa [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ja se kattaa agentin kolme aihealuetta sekä kehotteen noudattamisen ja monivuoroisen ketjutuksen:

| Testi | Mitä se tarkistaa |
|------|------------------|
| `reachability` | Agentti vastaa aiheeseen liittyvällä, ei-tyhjällä tekstillä |
| `employee-search` | Tiedostohaun aihealue tuottaa toimivan vastauksen, `200` (joka riippuu tiedoista) |
| `learning-path` | Oppimisaihealue toistaa aiheen ja tuottaa oppimispolun kaltaisen vastauksen |
| `coding-assistance` | Ohjelmointiaihealue tuottaa Python-koodin muotoisen vastauksen |
| `prompt-adherence-offtopic` | Vastaus ei sisällä tiettyjä kakkuohjeisiin liittyviä termejä; tämä on välillinen tarkistus, ei laadun arviointi |
| `threading-turn-1/2` | Keskustelutila säilyy vuorojen välillä käyttäen `previous_response_id` |

### Suorita CI:ssä

Työnkulku [Foundry-kurssin validointityönkulku](../../../.github/workflows/smoke-test-hosted-agent.yml)
tarkistaa Pythonin toiminnan, käyttöliittymän koonnit, käyttöönoton paketoinnin ja dokumentaation ilman Azure-
tiliä. Katso [Esimerkkien validointi](../README.md#validate-the-samples) paikallisia komentoja varten.
Azureen yhdistetty savutesti on erillinen: valitse Actionsissa **Foundry-kurssin validointi → Suorita
työnkulku** haarakkeessa `main`, valitse `hosted` ja osoita se olemassa olevaan agenttiin. Se lähettää maksullisia kehotteita;
se ei ota resursseja käyttöön.

Määritä savutestiä varten repositorion **muuttujat** ja **salaisuudet** :

| Tyyppi | Nimi | Arvo |
|------|------|-------|
| Muuttuja | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Muuttuja | `HOSTED_AGENT_NAME` | Käyttöönotetun agentin nimi (esim. `dev-onboarding` — nimen on vastattava käyttöönottoasi) |
| Salaisuus | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC:n yhdistetty identiteetti `azure/login` |

Suorittajan identiteetillä on oltava **Foundry User** -rooli seuraavassa laajuudessa: **Foundry-projekti** tätä
esimerkin Responses- ja keskustelutoimintoja varten. Tämän roolin aiempi nimi oli **Azure AI User;**;
sen roolitunnus ei ole muuttunut. Käytä roolitunnusta nimenmuutoksen siirtymäaikana:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Suorita paikallisesti

Voit suorittaa saman testiluettelon ennen lähettämistä. Hanki tietotason tunnus, jonka laajuutena on
`https://ai.azure.com/` ja määritä suorittaja käyttämään käyttöönottoasi:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Palautuskoodit: `0` kaikki testit läpäisty, `1` väite epäonnistui, `2` suorittajan virhe (virheellinen luettelo / tunnus).

## Mitä on validoitu

Tarkistettu 10. joulukuuta 2026 tilapäisessä Microsoft Foundry -projektissa, jossa oli `gpt-5.1` käyttöönotto.

| Vaihe | Tulos |
|------|--------|
| `setup_vector_store.py` odottaa indeksoinnin valmistumista, minkä jälkeen agentti vastaa työntekijähakemistoa koskeviin kysymyksiin | Suoritettu livenä |
| Isännöidyn agentin suoritus paikallisesti: hakemistotietoihin perustuva vastaus ja ohjelmointivastaus | Suoritettu livenä |
| Lähdekoodin käyttöönotto vaihtoehdolla A, `show`, `doctor`, kaksi kutsua samassa istunnossa, jossa ensimmäinen vuoro muistetaan | Suoritettu livenä aiemmalla `azure.ai.agents` laajennusversiolla (beta.22) ja uudelleen versiolla `azd` 1.40.2; lisäksi `azure.ai.agents` 1.3.1 |
| savutestit tiedostossa `hosted-agent/tests/smoke-tests.json` käyttöönotettua agenttia vasten | Ensimmäinen ajo läpäisi 6 testiä 7:stä, koska agentti vastasi aiheen ulkopuoliseen pyyntöön. Tiedoston `main.py` aiheenmukaisuusohjeita tiukennettiin, ja uusinta-ajo läpäisi tämän jälkeen kaikki 7 testiä molemmilla työkaluketjuilla |
| ChatKit-taustapalvelu käyttöönotettua agenttia vasten: virtautettu vastaus ja keskustelun toisto uudelleenkäynnistyksen jälkeen | Suoritettu livenä vain aiemmalla laajennusversiolla. Käyttöliittymä koottiin, mutta sitä ei testattu selaimessa |
| `azd ai agent delete --force` | Suoritettu livenä; agentti ja sen versiot poistettiin |
| Offline-testit (`hosted-agent` 2, `chatkit-server` 4), säilön koonti ja `/readiness` koetin | Testit ja säilön koonti onnistuvat paikallisesti; `/readiness` palauttaa HTTP 200 -vastauksen ja Dockerin kuntotarkistus läpäistään. Nämä on määritetty pull requestien CI-tarkistuksiksi; uudelleenkirjoitettua työnkulkua ei ole vielä suoritettu GitHubissa |

**Ei suoritettu:** Vaihtoehto B (`deploy.py` kuvan vieminen omaan rekisteriin ja rekisteröinti),
manuaalinen GitHub Actionsin savutestaustyö ja GitHubin isännöimä CI-säilön koonti.

## Vianmääritys

### Agentti ei vastaa
- Varmista, että isännöity agentti on otettu käyttöön ja käynnissä Microsoft Foundryssä
- Tarkista, että `HOSTED_AGENT_NAME` vastaa käyttöönottoasi ja että julkaisuversio on **aktiivinen**

### Vektoritietokannan virheet
- Varmista, että `VECTOR_STORE_ID` on määritetty oikein
- Varmista, että vektoritietokanta sisältää työntekijöiden tiedot

### Todennusvirheet
- Suorita `az login` päivittääksesi tunnistetiedot
- Varmista, että sinulla on käyttöoikeus Microsoft Foundry -projektiin

## Resurssit

- [Microsoft Foundryn isännöidyt agentit](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKitin itse isännöidyt esimerkit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI-savutestaus-GitHub-toiminto](https://github.com/marketplace/actions/ai-smoke-test)
- [Microsoft Foundry -agenttien savutestaus GitHub Actionsilla (blogi)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Servicen yleiskatsaus](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Kehoteagentit Foundry Agent Servicessä](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot -kehyksen käyttäminen kehoteagenttien kanssa (esiversio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot -kehyksen julkistus ja isännöityjen agenttien vikasietoisuus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot -kehyksen käyttämiä agentteja Copilot Studiossa](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilotin deklaratiivisten ja mukautetun moottorin agenttien vertailu](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworkin integrointi Foundry Agent Serviceen](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Roolipohjainen käyttöoikeuksien hallinta Microsoft Foundryssä](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Seuraavat vaiheet

Jos haluat **erillisen testiagentin**, suorittaa `azd ai agent show --output json` alustetussa kopiossa
ja vahvistaa nimen ennen suorittamista `azd ai agent delete --force`. Tämä poistaa **kaikki versiot**
ja päättää agentin istunnot. Poista kaikki testikeskustelut, työntekijähakemiston
vektoritietokanta **ja sen erikseen ladattu lähdetiedosto** vain, jos loit ne tätä harjoitusta varten.
Poista luomasi kuvat. Poista erillinen harjoitus
resurssiryhmä vasta varmistettuasi, ettei se sisällä jaettuja projekteja, malleja tai tietoja. Pysäytä
paikalliset palvelimet ja poista `chatkit-server/chatkit_onboarding.db` jos et enää tarvitse sen keskustelutekstiä.

Agenttisi toimii Microsoftin hallinnoimassa infrastruktuurissa. Jos haluat siirtyä yritystason tuotantokäyttöön —
hallita tietojensa sijaintia (tietojen sijainnin hallinnan, yksityisen verkkoyhteyden, oman Azure
Cosmos DB:n / Storagen / AI Searchin) ja työkalujen hallinnan osalta — jatka oppaaseen
**[Oppitunti 5: Tuotantokäyttöön tarkoitetut isännöidyt agentit](../lesson-5-hosted-agents-production/README.md)**, jossa
selitetään olennainen ero seuraavien välillä: **Hosted Agents** ja **Capability Hosts**.

Kun agentti on otettu käyttöön, voit myös [suorittaa sen aikataulun mukaan rutiineilla](../lesson-10-routines/README.md)
(esiversiossa) ja [valvoa sitä tuotannossa](../lesson-12-production-monitoring/README.md).
Jos haluat suojata muutokset savutesteillä ja arvioinneilla ja ottaa sitten testatun version käyttöön, katso
[Oppitunti 13: CI/CD agenteille](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->