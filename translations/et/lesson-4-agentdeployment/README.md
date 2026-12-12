# Õppetund 4: Agendi juurutamine Microsoft Foundry majutatud agentide ja ChatKitiga

See õppetund näitab, kuidas juurutada tööriistu kasutav agent Microsoft Foundrysse majutatud agendina ning luua sellega suhtlemiseks ChatKitil põhinev kasutajaliides.

## Arhitektuur

Majutatud agent on **üks `DevOnboardingAgent`** (töötab keskkonnas `gpt-5.1`) mis vastab arendajate sisseelamist puudutavatele küsimustele kahe majutatud tööriista abil: **File Search** töötajaid sisaldava kataloogi vektorihoidlas otsimiseks ja **Microsoft Learn MCP** ChatKiti Reacti kasutajaliides suhtleb FastAPI tagarakendusega, mis pöördub agendi poole Foundry **Responses API kaudu**.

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

## Eeldused

1. **Microsoft Foundry projekt** piirkonnas, kus toetatakse majutatud agente ja teie kasutatavaid tööriistu
   (Kursuse näites kasutatakse piirkonda North Central US; kontrollige [praegust saadavust](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autenditud (`az login`)
3. **Azure Developer CLI** (`azd`) koos Microsoft Foundry laiendusega soovitatava juurutusviisi jaoks
4. **Python 3.13** majutatud käituskeskkonna jaoks (ChatKit toetab ka Python 3.12)ja **Node.js 22.12+** Vite'i jaoks
5. Olemasolev `gpt-5.1` juurutus ja töötajate kataloogi vektorihoidla **samas projektis**. Vajaduse korral kasutage [kursuse vektorihoidla seadistusskripti](../../../setup_vector_store.py) .
6. Juurutamiseks on vaja rolli **Foundry Project Manager** ning agendi identiteedile sobivat mudeli ja tööriistade kasutusõigust. Vt [majutatud agendi õigusi](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Kiirjuhend

> **Miks kasutada majutatud agenti?** Viibaagent laseb Foundryl käitada mudelist, juhistest
> ja toetatud tööriistadest koosnevat konfiguratsiooni; majutatud agent käitab teie enda koodi ja raamistikku.
> Sellel kursusel jäävad Microsoft Agent Frameworki orkestreerimine, sõltuvused ja tulevased
> üleandmised teie hallata, Foundry aga haldab majutust.
> Allolev juurutus algab ühe tööriistu kasutava sisseelamisagendiga, mitte õppetundide 2–3 täieliku mitme agendiga
> töövooga.
> Enne oma stsenaariumi jaoks käituskeskkonna valimist vaadake uuesti [agenditüübi valimist 1. õppetunnis](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Seadistage keskkonnamuutujad

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Juurutage majutatud agent

**Variant A: juurutage lähtekood käsuga `azd` (soovitatav; Dockerit ega registrit pole vaja).** Alustage asukohast
`lesson-4-agentdeployment`. Manifest kasutab olemasolevat projekti ja mudelit; ärge looge
ainult selle näite käitamiseks uut projekti. Kui kasutusel on `azd` 1.40.2 ja `azure.ai.agents` 1.3.1
laiendus, valib mitteinteraktiivne Pythoni projektimalli loomine vaikimisi koodi juurutamise. Siinne mall
valib selle juba ise: `codeConfiguration` määrab Python 3.13 ja `main.py`. `azd deploy` laadib üles
lähtekoodi kaugkoostamiseks; see **ei** koosta kõrval asuvat Dockerfile'i. Teenuse
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) jätab üleslaadimisest välja virtuaalkeskkonna, `.env` failid ja
muud kohalikud artefaktid. Juurutamise ja käivitamisega võivad kaasneda tasud.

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

Kasutage käsu jaoks uut sihtkataloogi `init`; käivitage järgnevad `azd` käsud ja tehke agendis muudatusi selles
lähtestatud koopias. Kasutage projekti **ressursi ID-d** välja jaoks `--project-id`, mitte selle HTTPS API lõpp-punkti.
Juurutus loeb `azd` keskkonda, **mitte** õppetunni faili `.env`. Foundry lisab `FOUNDRY_PROJECT_ENDPOINT`;
manifest sisaldab mudeli ja vektorihoidla väärtusi. Oodake, kuni teie versiooni olek on
**active**, seejärel määrake õppetunni failis `HOSTED_AGENT_NAME` väärtuseks `.env` juurutatud **agendi nimi**
allikast `show`. Kellegi teise agendi nime taaskasutamine looks tema agendist uue versiooni.
Lõpp-punkti, seansifailide ja logide uurimiseks vaadake jaotist [Juurutatud majutatud
agendi haldamine](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Vt ka [Agent Frameworkiga majutamine](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Variant B: registreerige oma Linuxi konteiner.** Kasutage olemasolevat registrit. Teil on vaja registrisse üleslaadimise õigust
ja Foundry projekti hallatud identiteedil on vaja rolli **AcrPull** (või **Container Registry Repository
Reader** ABAC-toega registris). Vt [konteineri nõuded ja õigused](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Määrake `IMAGE_URI` õppetunni failis `.env` registri sisselogimisserveriks, repositooriumiks ja kordumatuks sildiks.
Asukohast `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry valmistab iga registreeritud versiooni automaatselt ette. Valikuline [registri Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
loob ainult ACR-i ja ressursirühma; see ei seadista Foundryt ega määra registrirolle.

### 3. Käivitage ChatKiti tagarakendus

Avage **uus terminal repositooriumi juurkataloogis**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Server laadib faili `../.env`. Avage `http://127.0.0.1:8001/health` kohaliku valmisoleku kontrollimiseks
ilma Foundrysse päringut tegemata. Sõnumi saatmisel kasutab see teie arendajaidentiteeti ja nimetatud agendi vaikeväljalaset.
ChatKit hoiab oma kohalikku SQLite'i vestlusajalugu ja saadab viimased sõnumid
iga vestlusvooruga kaasa.

### 4. Käivitage ChatKiti kasutajaliides

Avage veel üks **uus terminal repositooriumi juurkataloogis**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Avage `http://localhost:3000`. Vite edastab puhverserverina `/chatkit` aadressile `127.0.0.1:8001`; kui muudate
tagarakenduse porti, määrake Vite'i käivitamisel `BACKEND_URL` . Mõlemad serverid on **ühe kasutaja kohalikud demorakendused**.
Ärge tehke puhverserverit ega tagarakendust teistele kasutajatele kättesaadavaks. Tootmiskeskkond vajab autentimist, kasutajapõhist
salvestuskonteksti, sama päritoluga `/chatkit` marsruuti ja kasutajaliidese koostamise ajal registreeritud avalikku `VITE_CHATKIT_API_DOMAIN_KEY`
. Brauser vajab ligipääsu ka OpenAI ChatKiti CDN-ile.

### 5. Testige rakendust

Avage `http://localhost:3000` oma brauseris ja proovige järgmisi päringuid:

**Töötajate otsing:**
- „Olen siin uus! Kas keegi on Microsoftis töötanud?”
- „Kellel on Azure Functionsiga kogemusi?”

**Õpperessursid:**
- „Koosta mulle Kubernetese õpitee”
- „Milliseid sertifikaate peaksin pilvearhitektuuri alal taotlema?”

**Abi programmeerimisel:**
- „Aita mul kirjutada Pythoni kood CosmosDB-ga ühenduse loomiseks”
- „Näita, kuidas luua Azure Function”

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

Majutatud agent on **üks agent** (`DevOnboardingAgent`, mis on määratletud failis `hosted-agent/main.py`) ja tegeleb kolme sisseelamisvaldkonnaga. Eraldi alamagentide orkestreerimise asemel pakub see iga võimekust tööriistana (või tugineb otse mudelile):

| Võimekus | Kuidas seda käsitletakse | Tööriist |
|-----------|------------------|------|
| **Töötajate otsing ja kontaktid** | Foundry majutatud File Search töötajate kataloogi vektorihoidlas | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Õppimine ja koolitus** | Microsoft Learn MCP server (majutatud MCP tööriist) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Programmeerimisabi** | Seda käsitleb otse `gpt-5.1` mudel — välist tööriista pole | — |

Agent luuakse abil `Agent(client=client, ...)` ja seda teenindatakse pordil 8088 abil
`ResponsesHostServer(agent).run()`. Majutusadapter haldab Responses-ajalugu; selle aluseks oleva mudeli
klient ei salvesta lisaks vestlusajaloo duplikaati.

> **Disainimärkus.** Selle õppetunni varasemates kavandites kasutati `HandoffBuilder` mitme agendiga töövoogu (Triage → spetsialistid). Kaasasolev agent on üks tööriistu kasutav agent, mida on lihtsam juurutada ja mille toimimist on sisseelamist puudutavates küsimustes ja vastustes lihtsam mõista. Mitme agendi orkestreerimise ja üleandmiste näite leiate õppetundidest 2 ja 3.

## Majutatud agendi esmane töötest (CI kontroll)

Majutatud agendi „edukas” juurutamine tõestab ainult seda, et juhtimistasand võttis
määratluse vastu — see **ei** tõesta, et agent ka tegelikult vastab. Puuduv sõltuvus,
vigane mudelisse suunamine või aegunud ühendus võib jätta agendi rohelisse, kuid vaikivasse olekusse.

Selle õppetunniga on kaasas kergekaaluline **esmane töötest** mis toimib kiire ja odava juurutusjärgse
kontrollina. See kasutab GitHub Actionit [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
viipade saatmiseks POST-päringutena agendi Foundry **Responses** lõpp-punkti
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ja tagastatud teksti kontrollimiseks. See tuvastab sekunditega vigased juurutused, autentimise regressioonid,
süsteemiviiba muutustest tekkinud kõrvalekalded ja vestluslõimede katkemise.

> Esmased töötestid **ei** asenda õppetunni
> [3](../lesson-3-agent-evals/README.md) täielikke hindamisi — need täiendavad neid. Esmased töötestid
> vastavad küsimusele *"kas agent on kättesaadav, vastab ja järgib viiba põhiootusi?"*;
> hindamised vastavad küsimusele *"kui hea on vastus?"*. Käivitage odav kontroll iga juurutamise järel.

### Mida testitakse

Testide loend asub failis [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ja kontrollib agendi kolme valdkonda, viibast kinnipidamist ning mitmevoorulist vestluslõime:

| Test | Mida see kontrollib |
|------|------------------|
| `reachability` | Agent vastab mittetühja teemakohase tekstiga |
| `employee-search` | Failiotsingu valdkond tagastab korrektse `200` (vastus sõltub andmetest) |
| `learning-path` | Õppevaldkonna vastus kordab teemat ja pakub õpitee |
| `coding-assistance` | Programmeerimisvaldkond tagastab Pythoni koodi meenutava vastuse |
| `prompt-adherence-offtopic` | Vastus väldib kindlaid koogiretseptiga seotud termineid; see on kaudne kontroll, mitte kvaliteedihinnang |
| `threading-turn-1/2` | Vestluse olek säilib voorude vahel järgmise abil: `previous_response_id` |

### Käivitage test CI-s

Töövoog [Foundry kursuse valideerimine](../../../.github/workflows/smoke-test-hosted-agent.yml)
kontrollib Pythoni käitumist, kasutajaliidese koostamist, juurutuspakendit ja dokumentatsiooni ilma Azure'i
kontota. Kohalikud käsud leiate jaotisest [Näidete valideerimine](../README.md#validate-the-samples) .
Azure'iga ühendatud esmane töötest on eraldi: valige Actionsis **Foundry course validation → Run
workflow** harus `main`, valige `hosted` ja suunake see olemasolevale agendile. See saadab tasulisi viipu;
see ei juuruta ressursse.

Seadistage esmase töötesti jaoks järgmised repositooriumi **muutujad** ja **saladused** :

| Liik | Nimi | Väärtus |
|------|------|-------|
| Muutuja | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Muutuja | `HOSTED_AGENT_NAME` | Juurutatud agendi nimi (nt `dev-onboarding` — peab vastama teie juurutusele) |
| Saladus | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC föderatiivne identiteet järgmise jaoks: `azure/login` |

Testi käitaja identiteet vajab rolli **Foundry User** ulatuses **Foundry projekt** et teha selle
näite Responses- ja vestlustoiminguid. Selle rolli varasem nimi oli **Azure AI User**;
selle rolli ID on muutumatu. Kasutage ümbernimetamise üleminekuajal rolli ID-d:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Käivitage test kohalikult

Sama testide loendi saate käivitada enne muudatuste üleslaadimist. Hankige andmetasandi tõend ulatusega
`https://ai.azure.com/` ja suunake testikäitaja oma juurutusele:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Väljumiskoodid: `0` kõik testid läbisid, `1` kontroll ebaõnnestus, `2` testikäitaja viga (vigane testide loend / tõend).

## Mida on valideeritud

Kontrollitud 10. detsembril 2026 ajutises Microsoft Foundry projektis, kus oli `gpt-5.1` juurutus.

| Samm | Tulemus |
|------|--------|
| `setup_vector_store.py` ootab indekseerimise lõpuni, seejärel vastab agent töötajate kataloogi puudutavatele küsimustele | Käivitatud tegelikus keskkonnas |
| Majutatud agent käivitati kohalikult: andmetel põhinev vastus kataloogi kohta ja vastus programmeerimisküsimusele | Käivitatud tegelikus keskkonnas |
| Variandi A lähtekoodi juurutamine, `show`, `doctor`, kaks käivitust ühes seansis, mis meenutavad esimest vestlusvooru | Käivitatud tegelikus keskkonnas laienduse `azure.ai.agents` varasema järguga (beta.22) ja uuesti versioonidega `azd` 1.40.2 ja `azure.ai.agents` 1.3.1 |
| Esmased töötestid failis `hosted-agent/tests/smoke-tests.json` juurutatud agendi vastu | Esimene käivitus läbis 7 testist 6, sest agent vastas teemavälisele päringule. Failis `main.py` täpsustati teemapiirangu juhiseid ja korduskäivituses läbiti seejärel 7 testist 7 mõlema tööriistakomplektiga |
| ChatKiti tagarakendus juurutatud agendiga: voogedastatud vastus ja vestluse taastamine pärast taaskäivitust | Käivitatud tegelikus keskkonnas ainult laienduse varasema järguga. Kasutajaliides koostati, kuid seda ei kasutatud brauseri kaudu |
| `azd ai agent delete --force` | Käivitatud tegelikus keskkonnas; agent ja selle versioonid eemaldati |
| Võrguühenduseta testid (`hosted-agent` 2, `chatkit-server` 4), konteineri koostamine ja `/readiness` kontrollsond | Testid ja konteineri koostamine läbivad kohapeal; `/readiness` tagastab HTTP 200 ja Dockeri seisundikontroll läbib. Need on seadistatud tõmbepäringute CI-kontrollidena; ümber kirjutatud töövoogu pole GitHubis veel käitatud |

**Käivitamata:** Variant B (`deploy.py` oma registrisse üleslaadimine ja tõmmise registreerimine), ning
käsitsi käivitatav GitHub Actionsi suitsutestimise töö ja GitHubi hostitud CI-konteineri koostamine.

## Tõrkeotsing

### Agent ei vasta
- Kontrolli, kas hostitud agent on Microsoft Foundrys juurutatud ja töötab
- Kontrolli, et `HOSTED_AGENT_NAME` vastab sinu juurutusele ja väljalaskeversioon on **aktiivne**

### Vektorpoodi puudutavad vead
- Veendu, et `VECTOR_STORE_ID` on õigesti seadistatud
- Kontrolli, kas vektorpood sisaldab töötajate andmeid

### Autentimisvead
- Käivita `az login` mandaatide värskendamiseks
- Veendu, et sul on juurdepääs Microsoft Foundry projektile

## Ressursid

- [Microsoft Foundry hostitud agendid](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKiti isehostitud näited](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Microsoft Foundry agentide suitsutestimine GitHub Actionsiga (blogi)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service'i ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service'i prompt-agendid](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copiloti raamistiku kasutamine prompt-agentidega (eelversioon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copiloti raamistiku teadaanne ja hostitud agentide vastupidavus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copiloti raamistikul põhinevad agendid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copiloti deklaratiivsete ja kohandatud mootoriga agentide võrdlus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integreerimine Foundry Agent Service'iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollipõhine juurdepääsu reguleerimine Microsoft Foundrys](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Järgmised sammud

Spetsiaalse **testagendi**, käivita `azd ai agent show --output json` seadistatud koopias
ning kinnita enne käivitamist nimi `azd ai agent delete --force`. See kustutab **kõik versioonid**
ja lõpetab agendi seansid. Eemalda kõik testvestlused ja töötajate kataloogi
vektorpoe **ning selle eraldi üles laaditud lähtefail** ainult juhul, kui lõid need selle harjutuse jaoks.
Eemalda kõik loodud pildid. Kustuta spetsiaalne labori
ressursirühm alles pärast seda, kui oled veendunud, et see ei sisalda ühiskasutatavaid projekte, mudeleid ega andmeid. Peata
kohalikud serverid ja kustuta `chatkit-server/chatkit_onboarding.db` kui sa ei vaja enam selle vestluse transkriptsiooni.

Sinu agent töötab Microsofti hallatavas taristus. Et viia see ettevõtte tootmiskeskkonda —
määrates, kus selle andmeid hoitakse (andmete suveräänsus, privaatvõrk, oma Azure'i
Cosmos DB / Storage / AI Search) ja selle tööriistade haldamine — jätka kursusega
**[Õppetund 5: tootmiskeskkonna hostitud agendid](../lesson-5-hosted-agents-production/README.md)**, mis
selgitab olulist erinevust järgmiste vahel: **Hosted Agents** ja **Capability Hosts**.

Pärast agendi juurutamist saad selle ka [rutiinide abil ajakava alusel käivitada](../lesson-10-routines/README.md)
(eelversioonis) ja [tootmiskeskkonnas jälgida](../lesson-12-production-monitoring/README.md).
Muudatuste suitsutestide ja hindamistega kontrollimiseks ning testitud versiooni kasutuselevõtuks vaata
[Õppetund 13: CI/CD agentidele](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->