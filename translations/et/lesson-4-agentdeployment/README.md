# 4. õppetund: agendi juurutamine Microsoft Foundry Hosted Agentsi ja ChatKiti abil

Selles õppetunnis näidatakse, kuidas juurutada tööriistu kasutav agent Microsoft Foundrys majutatud agendina ja luua ChatKitil põhinev kasutajaliides sellega suhtlemiseks.

## Arhitektuur

Majutatud agent on **üksik `DevOnboardingAgent`** (mis töötab `gpt-5.1`) ja vastab arendajate sisseelamisega seotud küsimustele kahe majutatud tööriista abil: **File Searchi** tööriist töötajate kataloogi vektorsalve jaoks ja **Microsoft Learn MCP** tööriist. ChatKiti Reacti kasutajaliides suhtleb FastAPI taustaprogrammiga, mis kutsub agenti Foundry **Responses API kaudu**.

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

## Eeltingimused

1. **Microsoft Foundry projekt** piirkonnas, mis toetab majutatud agente ja kasutatavaid tööriistu
   (Kursuse näites kasutatakse piirkonda North Central US; vaadake [praegust saadavust](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autenditud (`az login`)
3. **Azure Developer CLI** (`azd`) koos Microsoft Foundry laiendusega, mida soovitatakse juurutamiseks
4. **Python 3.13** majutatud käituskeskkonna jaoks (ChatKit toetab ka Python 3.12)ja **Node.js 22.12+** Vite'i jaoks
5. A `gpt-5.1` juurutus ja töötajate kataloogi vektorsalv **samas projektis**. Vajaduse korral kasutage [kursuse vektorsalve häälestusskripti](../../../setup_vector_store.py) .
6. Microsoft Foundry **Project Manageri** roll juurutamiseks ning agendi identiteedi jaoks sobiv mudeli- ja tööriistajuurdepääs. Vt [majutatud agendi õigused](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Kiirkäivitus

> **Miks kasutada majutatud agenti?** Prompt-agent laseb Foundryl käitada mudeli, juhiste
> ja toetatud tööriistade konfiguratsiooni; majutatud agent käitab teie enda koodi ja raamistikku.
> Selles kursuses jäävad Microsoft Agent Frameworki orkestreerimine, sõltuvused ja tulevased
> üleandmised teie hallata, samal ajal kui Foundry haldab majutust.
> Allpool kirjeldatud juurutus algab ühe tööriistu kasutava sisseelamisagendiga, mitte õppetundide 2–3 täieliku mitme agendiga
> töövooga.
> Enne oma stsenaariumi käituskeskkonna valimist tutvuge uuesti teemaga [Agenditüübi valimine 1. õppetunnis](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Keskkonnamuutujate seadistamine

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Majutatud agendi juurutamine

**Variant A: lähtekoodi juurutamine käsuga `azd` (soovitatav; Dockerit ega registrit pole vaja).** Alustage failist
`lesson-4-agentdeployment`. Manifest kasutab olemasolevat projekti ja mudelit; ärge looge selle näite käitamiseks uut projekti. Kui kasutate versiooni
1.40.2 ja `azd` laiendust, kasutab mitteinteraktiivne Pythoni karkass vaikimisi koodi juurutamist. Siin on mall selle juba valinud: `azure.ai.agents` 1.3.1
määrab Python 3.13 ja
laadib `codeConfiguration` lähtekoodi üles kaugkoostamiseks; see ei `main.py`. `azd deploy` koosta kõrval olevat Dockerfile'i. Teenuse
välistab virtuaalkeskkonna, **failid ja** muud kohalikud failid üleslaadimisest. Juurutuse ja käivitamise eest võidakse tasu võtta.
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) Uue sihtkataloogi kasutamiseks käsuga `.env` kasutage puhast sihtkataloogi; käivitage hilisemad
käsud ja muutke agenti selles lähtestatud koopias.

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

Kasutage projekti `init`ressursi ID-d `azd` käsu
jaoks, **mitte selle HTTPS API lõpp-punkti.** Juurutus loeb `--project-id`keskkonda,
mitte `azd` teie õppetunni **. Foundry lisab** manifest määrab mudeli ja vektorsalve väärtused. Oodake, kuni teie versiooni olek on `.env`aktiivne, `FOUNDRY_PROJECT_ENDPOINT`;
seejärel määrake õppetunnis
**selleks**, juurutatud agendi nimi, `HOSTED_AGENT_NAME` mis on pärit failist `.env` . Kellegi teise agendi nime taaskasutamisel luuakse tema agendi versioon. **Lõpp-punkti, seansifailide ja logide vaatamiseks tutvuge teemaga**
Juurutatud majutatud agendi kasutamine `show`.
Vt ka [majutamist Agent Frameworkiga
.](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Variant B: oma Linuxi konteineri registreerimine [Kasutage olemasolevat registrit. Teil peab olema üleslaadimisõigus](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ja Foundry projekti hallataval identiteedil peab olema.** AcrPull
või **Container Registry Repository** (Readeri **roll ABAC-i toega registris
. Vt** konteineri nõudeid ja õigusi). [Määrake õppetunnis](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
registri sisselogimisserver, hoidla ja kordumatu silt. `IMAGE_URI` Failist `.env` alates loob Foundry iga registreeritud versiooni automaatselt. Valikuline
registri Bicep `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

loob ainult ACR-i ja ressursirühma; see ei seadista Foundryt ega määra registrirolle. [3. ChatKiti taustaprogrammi käivitamine](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
Avage

### uus terminal hoidla juurkataloogis

. **Server laadib**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

. Avage aadress `../.env`kohaliku valmisoleku kontrollimiseks `http://127.0.0.1:8001/health` ilma Foundryt kasutamata. Sõnumi saatmisel kasutab see teie arendajaidentiteeti ja nimetatud agendi vaikeversiooni.
ChatKit säilitab oma kohaliku SQLite'i vestluse transkripti ja saadab iga vooruga hiljutised sõnumid.
4. ChatKiti kasutajaliidese käivitamine
Avage teises

### uues terminalis hoidla juurkataloogis

. **Avage**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

. Vite edastab päringud `http://localhost:3000`aadressile `/chatkit` ; kui muudate `127.0.0.1:8001`taustaprogrammi porti, määrake Vite'i käivitamisel
. Mõlemad serverid on `BACKEND_URL` ühe kasutajaga kohalikud demod **.**.
Taustaprogramm võtab vastu `/chatkit` päringuid ainult täpselt määratud brauseri päritolust,
`http://localhost:3000` millel on `application/json` sisuga päise väärtus. Päringud, mille päritolu puudub, on
`null`või erineb, lükatakse tagasi; see hõlmab ka päritoluta käsurea API-kutseid.
Need brauseripäringute kontrollid ei ole autentimine.
Ärge tehke puhverserverit ega taustaprogrammi teistele kasutajatele kättesaadavaks. Tootmiskeskkonnas on vaja autentimist, kasutajapõhist
salvekonteksti, sama päritoluga `/chatkit` marsruuti ja registreeritud avalikku `VITE_CHATKIT_API_DOMAIN_KEY`
väärtust kasutajaliidese koostamise ajal. Brauseril peab olema juurdepääs ka OpenAI ChatKiti CDN-ile.

### 5. Rakenduse testimine

Avage `http://localhost:3000` brauseris ja proovige järgmisi päringuid:

**Töötajate otsing:**
- „Olen siin uus.! Kas keegi on Microsoftis töötanud?”
- „Kellel on Azure Functionsi kasutamise kogemusi?”

**Õppematerjalid:**
- „Koosta Kubernetesega seotud õpitee.”
- „Milliseid sertifikaate peaksin pilvearhitektuuri alal taotlema?”

**Kodeerimisabi:**
- „Aita mul kirjutada Pythonis kood CosmosDB-ga ühenduse loomiseks.”
- „Näita, kuidas Azure Functionit luua.”

**Kaht tööriista hõlmavad küsimused:**
- „Alustan tööd pilveinsenerina. Kellega peaksin ühendust võtma ja mida õppima?”

## Projekti struktuur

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

## Agent ja selle tööriistad

Majutatud agent on **üksik agent** (`DevOnboardingAgent`, mis on määratletud failis `hosted-agent/main.py`) ja katab kolme sisseelamise valdkonna. Eraldi alamagentide orkestreerimise asemel pakub see iga võimaluse tööriistana (või toetub otse mudelile):

| Võimalus | Kuidas seda käsitletakse | Tööriist |
|-----------|------------------|------|
| **Töötajate otsing ja kontaktide leidmine** | Foundry majutatud File Search töötajate kataloogi vektorsalves | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Õppimine ja koolitus** | Microsoft Learn MCP server (majutatud MCP-tööriist) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Kodeerimisabi** | Käsitleb `gpt-5.1` mudel otse — välist tööriista pole | — |

Agent luuakse käsuga `Agent(client=client, ...)` ja seda teenindatakse pordis 8088 käsuga
`ResponsesHostServer(agent).run()`. Hostiadapter haldab Responsesi ajalugu; sisemine mudel
klient ei salvesta lisaks teist koopiat vestluse transkriptist.

> **Kujundusmärkus.** Selle õppetunni varasemates versioonides kasutati `HandoffBuilder` mitme agendiga töövoogu (Triage → spetsialistid). Avaldatud agent on üks tööriistu kasutav agent, mida on sisseelamisega seotud küsimuste jaoks lihtsam juurutada ja hallata. Mitme agendiga orkestreerimise ja üleandmiste näite leiate 2. ja 3. õppetunnist.

## Majutatud agendi suitsutestimine (CI kontrollvärav)

Majutatud agendi edukas juurutamine tõendab vaid seda, et juhtkiht võttis
määratluse vastu; see ei **tõenda,** et agent tegelikult vastab. Puuduv sõltuvus,
vale mudeli marsruutimine või aegunud ühendus võib jätta agendi küll edukana näiva, kuid vaikivana.

Selles õppetunnis on kaasas kergekaaluline **suitsutest** kiire ja odava juurutamisjärgse
kontrollina. See kasutab [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Actionit, et saata agendile Foundry **Responsesi** lõpp-punkti kaudu POST-päringuid
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ja kontrollida tagastatud teksti. See tuvastab katkised juurutused, autentimise regressioonid,
süsteemiviiba kõrvalekalded ja lõimede rikked sekunditega.

> Suitsutestid **ei ole** täielike hindamiste asendus, mida kirjeldatakse
> [3. õppetunnis](../lesson-3-agent-evals/README.md) — need täiendavad neid. Suitsutestid
> vastavad küsimusele, *"kas agent on kättesaadav, vastab ja järgib viiba põhilisi ootusi?"*;
> hindamised selgitavad, *"kui hea vastus on?"*. . Käivitage odav kontroll iga juurutuse korral.

### Mida testitakse

Testide kataloog asub failis [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ja kontrollib agendi kolme valdkonda ning viipade järgimist ja mitmevoorulist lõimestamist:

| Test | Mida kontrollitakse |
|------|------------------|
| `reachability` | Agent vastab mittetühja ja teemakohase tekstiga |
| `employee-search` | File Searchi valdkond tagastab sisuka `200` (vastus sõltub andmetest) |
| `learning-path` | Õppimise valdkond kordab teemat ja koostab õpitee-laadse vastuse |
| `coding-assistance` | Kodeerimise valdkond tagastab Pythonis koodilaadse vastuse |
| `prompt-adherence-offtopic` | Vastus väldib konkreetseid koogiretseptidega seotud termineid; see on asendusnäitaja, mitte kvaliteedihindamine |
| `threading-turn-1/2` | Vestluse olek säilib voorude vahel käsuga `previous_response_id` |

### Käivitamine CI-s

Töövoog [Foundry kursuse valideerimine](../../../.github/workflows/smoke-test-hosted-agent.yml)
kontrollib Pythoni käitumist, kasutajaliidese koostamist, juurutuspakendit ja dokumentatsiooni Azure'i
kontota. Vt [Näidiste valideerimine](../README.md#validate-the-samples) kohalike käskude kohta.
Azure'iga ühendatud suitsutest on eraldi: valige Actionsis **Foundry kursuse valideerimine → Run
workflow** menüüst `main`, valige `hosted` ja suunake see olemasolevale agendile. Test saadab tasulisi päringuid;
see ei juuruta ressursse.

Seadistage selle suitsutesti jaoks hoidla järgmised **muutujad** ja **saladused** :

| Tüüp | Nimi | Väärtus |
|------|------|-------|
| Muutuja | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Muutuja | `HOSTED_AGENT_NAME` | Juurutatud agendi nimi (nt `dev-onboarding` — peab vastama teie juurutusele) |
| Saladus | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC födereeritud identiteedi jaoks `azure/login` |

Käitaja identiteedil peab olema **Foundry Useri** roll **Foundry projekti ulatuses** selle
näidise Responsesi ja vestlustoimingute jaoks. Selle rolli varasem nimi oli **Azure AI User**;
rolli ID on muutmata. Kasutage ümbernimetamise ajal rolli ID-d:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Kohalik käivitamine

Enne üleslaadimist saate käivitada sama testikataloogi. Hankige andmetasandi luba, mille ulatus on
`https://ai.azure.com/` ja suunake käitaja oma juurutusele:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Väljumiskoodid: `0` kõik testid läbisid, `1` väide ebaõnnestus, `2` käitaja viga (vigane kataloog / luba).

## Mida valideeriti

Kontrollitud 10. detsembril 2026 ajutise Microsoft Foundry projekti põhjal, milles oli `gpt-5.1` juurutus.

| Etapp | Tulemus |
|------|--------|
| `setup_vector_store.py` ootab indekseerimise lõppu, seejärel vastab agent töötajate kataloogi puudutavatele küsimustele | Käivita otse |
| Majutatud agent töötab kohalikult: kataloogist põhjendatud vastus ja kodeerimisvastus | Käivita otse |
| Variandi A lähtekoodi juurutus, `show`, `doctor`kaks päringut ühes seansis, kus meenutatakse esimest vooru | Käivita otse laienduse varasema versiooniga `azure.ai.agents` laiendus (beta.22) ja uuesti versiooniga `azd` 1.40.2 ning `azure.ai.agents` 1.3.1 |
| suitsutesti juhud failis `hosted-agent/tests/smoke-tests.json` juurutatud agendi vastu | Esimene käivitus läbis 6 testi 7-st, sest agent vastas teemavälisele päringule. Failis `main.py` olevaid ulatuse juhiseid täpsustati ja korduskäivitus läbis seejärel mõlema tööriistaahela puhul 7 testi 7-st. |
| ChatKiti taustsüsteem juurutatud agendi vastu: voogvastus, vestluse taasesitus pärast taaskäivitust | Käivita reaalajas ainult varasema laienduse järguga. Eesrakendus koostati, kuid seda ei kasutatud brauseri kaudu |
| `azd ai agent delete --force` | Käivita reaalajas; agent ja selle versioonid eemaldati |
| Võrguühenduseta testid (`hosted-agent` 2, `chatkit-server` 4), konteineri järk ja `/readiness` kontrollpäring | Testid ja konteineri järk läbivad lokaalselt; `/readiness` tagastab HTTP 200 ja Dockeri tervisekontroll õnnestub. Need on konfigureeritud tõmbepäringute CI-kontrollidena; ümber kirjutatud töövoogu pole GitHubis veel käivitatud |

**Käivitamata:** Valik B (`deploy.py` tõmmise oma registrisse üleslaadimine ja selle registreerimine), lisaks
käsitsi käivitatav GitHub Actionsi suitsutesti töö ja GitHubi hostitud CI-konteineri järk.

## Tõrkeotsing

### Agent ei vasta
- Veendu, et Microsoft Foundry hostitud agent on juurutatud ja töötab
- Kontrolli, et `HOSTED_AGENT_NAME` vastab sinu juurutusele ja et väljalaskeversioon on **aktiivne**

### Vektorsalvesti tõrked
- Veendu, et `VECTOR_STORE_ID` on õigesti määratud
- Kontrolli, et vektorsalvestis on töötajate andmed

### Autentimistõrked
- Käivita `az login` mandaatide värskendamiseks
- Veendu, et sul on juurdepääs Microsoft Foundry projektile

## Ressursid

- [Microsoft Foundry hostitud agendid](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKiti isemajutatud näited](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI suitsutesti GitHubi toiming](https://github.com/marketplace/actions/ai-smoke-test)
- [Microsoft Foundry agentide suitsutest GitHub Actionsiga (ajaveeb)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service'i ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'i prompt-agendid](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copiloti tööriistakomplekti kasutamine prompt-agentidega (eelvaade)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copiloti tööriistakomplekti teadaanne ja hostitud agentide töökindlus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copiloti tööriistakomplektiga töötavad agendid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copiloti deklaratiivsete ja kohandatud mootoriga agentide võrdlus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integratsioon Foundry Agent Service'iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollipõhine juurdepääsu reguleerimine Microsoft Foundrys](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Järgmised sammud

Spetsiaalse **testagendi puhul**, käivita `azd ai agent show --output json` lähtestatud koopias
ja kinnita nimi enne käivitamist `azd ai agent delete --force`. See kustutab **kõik versioonid**
ja lõpetab agendi seansid. Eemalda kõik testvestlused ja töötajate kataloogi
vektorsalvesti **ning selle eraldi üles laaditud lähtefail** ainult juhul, kui lõid need selle harjutuse jaoks.
Eemalda kõik enda loodud tõmmised. Kustuta spetsiaalne labori
ressursirühm alles pärast seda, kui oled veendunud, et see ei sisalda ühiseid projekte, mudeleid ega andmeid. Peata
kohalikud serverid ja kustuta `chatkit-server/chatkit_onboarding.db` kui sa selle transkripti enam ei vaja.

Sinu agent töötab Microsofti hallatavas taristus. Et viia see ettevõtte tootmiskeskkonda —
kontrollides, kus selle andmeid hoitakse (andmete suveräänsus, privaatvõrgundus, oma Azure'i
Cosmos DB / Storage / AI Search) ja hallates selle tööriistu — jätka kursusega
**[5. õppetund: tootmiskeskkonna hostitud agendid](../lesson-5-hosted-agents-production/README.md)**, mis
selgitab olulist erinevust **hostitud agentide** ja **võimekuse hostide vahel**.

Kui agent on juurutatud, saad ka [käivitada selle ajakava alusel rutiinidega](../lesson-10-routines/README.md)
(eelvaates) ja [jälgida seda tootmiskeskkonnas](../lesson-12-production-monitoring/README.md).
Muudatuste suitsutestide ja hindamistega kontrollimise ning seejärel testitud versiooni kasutuselevõtu kohta vaata
[13. õppetund: CI/CD agentidele](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->