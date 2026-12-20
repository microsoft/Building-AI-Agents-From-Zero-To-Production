# 4 pamoka. Agento diegimas naudojant „Microsoft Foundry Hosted Agents“ ir „ChatKit“

Šioje pamokoje parodoma, kaip įdiegti įrankius naudojantį agentą „Microsoft Foundry“ kaip talpinamąjį agentą ir sukurti „ChatKit“ pagrįstą sąsają, skirtą su juo sąveikauti.

## Architektūra

Talpinamasis agentas yra **vienas `DevOnboardingAgent`** (veikiantis `gpt-5.1`) kuris atsako į naujų darbuotojų įvedimo į darbą klausimus naudodamas du talpinamuosius įrankius: **„File Search“** įrankį darbuotojų katalogo vektorinėje saugykloje ir **„Microsoft Learn MCP“** įrankį. „ChatKit“ sąsaja, sukurta naudojant „React“, bendrauja su „FastAPI“ galine sąsaja, kuri iškviečia agentą per „Foundry“ **„Responses API“**.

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

## Būtinosios sąlygos

1. **„Microsoft Foundry“ projektas** regione, kuriame palaikomi talpinamieji agentai ir jūsų naudojami įrankiai
   (Kurso pavyzdyje naudojamas „North Central US“ regionas; patikrinkite [dabartinį pasiekiamumą](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **„Azure CLI“** autentifikuota (`az login`)
3. **„Azure Developer CLI“** (`azd`) su „Microsoft Foundry“ plėtiniu, kurio reikia rekomenduojamam diegimui
4. **„Python 3.13“** talpinamajai vykdymo aplinkai („ChatKit“ taip pat palaiko „Python 3.12“), o **„Node.js 22.12“+** skirta „Vite“
5. A `gpt-5.1` diegimas ir darbuotojų katalogo vektorinė saugykla **tame pačiame projekte**. Jei reikia, naudokite [kurso vektorinės saugyklos sąrankos scenarijų](../../../setup_vector_store.py) .
6. „ **Foundry Project Manager“** vaidmuo diegimui ir atitinkama prieiga prie modelio bei įrankių, skirta agento tapatybei. Žr. [talpinamojo agento teises](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Greitoji pradžia

> **Kodėl verta rinktis talpinamąjį agentą?** Užklausos agentas leidžia „Foundry“ vykdyti modelio, instrukcijų
> ir palaikomų įrankių konfigūraciją; talpinamasis agentas vykdo jūsų kodą ir karkasą.
> Šiame kurse išsaugoma „Microsoft Agent Framework“ orkestravimo, priklausomybių ir būsimų
> perdavimų kontrolė, o talpinimą valdo „Foundry“.
> Toliau pateikiamas diegimas pradedamas nuo vieno įrankius naudojančio naujų darbuotojų įvedimo į darbą agento, o ne nuo visos kelių agentų
> darbo eigos iš 2–3 pamokų.
> Prieš pasirinkdami savo scenarijui vykdymo aplinką, peržiūrėkite [1 pamokos skyrių „Agento tipo pasirinkimas“](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Aplinkos kintamųjų nustatymas

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Talpinamojo agento diegimas

**A parinktis: šaltinio diegimas naudojant `azd` (rekomenduojama; nereikia „Docker“ ar registro).** Pradėkite nuo
`lesson-4-agentdeployment`. Manifestas naudoja esamą projektą ir modelį; nekurkite
naujo projekto vien tam, kad paleistumėte šį pavyzdį. Naudojant `azd` 1.40.2 ir `azure.ai.agents` 1.3.1
plėtinį, neinteraktyvioje „Python“ aplinkos kūrimo komandoje pagal numatytuosius nustatymus pasirenkamas kodo diegimas. Šiame pavyzdyje šablone jis jau pasirinktas:
nurodoma „Python 3.13“ ir `codeConfiguration` įkeliami `main.py`. `azd deploy` šaltinio failai, skirti nuotoliniam kūrimui; tai
ne **sukuria greta esantį „Dockerfile“. Tarnybos** iš įkėlimo neįtraukia virtualiosios aplinkos,
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) failų ir `.env` kitų vietinių artefaktų. Už diegimą ir iškvietimus gali būti taikomi mokesčiai.
Naudokite naują tikslinį katalogą, skirtą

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

; vėliau vykdykite `init`komandas ir keiskite agentą būtent šioje `azd` inicijuotoje kopijoje. Projektui naudokite
išteklių ID **skirtą** , o ne jo HTTPS API galinį punktą. `--project-id`Diegimas nuskaito
aplinką, `azd` o ne **jūsų pamokos** . „Foundry“ įterpia `.env`manifestas pateikia modelio ir vektorinės saugyklos reikšmes. Palaukite, kol jūsų versijos būsena taps `FOUNDRY_PROJECT_ENDPOINT`;
aktyvi
**tada pamokos aplinkoje nustatykite**, kaip `HOSTED_AGENT_NAME` įdiegto agento pavadinimą `.env` iš **. Naudojant kito asmens agento pavadinimą būtų sukurta jo agento versija.**
Norėdami peržiūrėti galinį punktą, seanso failus ir žurnalus, žr. `show`„Įdiegto talpinamojo agento valdymas“
Peržiūrėkite [talpinimą naudojant „Agent Framework“
A parinktis: savo „Linux“ konteinerio registravimas](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Naudokite esamą registrą. Jums reikia teisių įkelti [o „Foundry“ projekto valdomai tapatybei reikia turėti](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**„AcrPull“.** arba
„Container Registry Repository“ **„Reader“** (ABAC įgalintame registre **. Žr.
konteinerio reikalavimus ir teises** Nustatykite)pamokos aplinkoje [registro prisijungimo serverį, saugyklą ir unikalią žymą.](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Iš `IMAGE_URI` „Foundry“ automatiškai parengia kiekvieną užregistruotą versiją. Pasirinktinis `.env` registro „Bicep“
sukuria tik ACR ir išteklių grupę; jis nekonfigūruoja „Foundry“ ir nepriskiria registro vaidmenų. `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

3. „ChatKit“ galinės sąsajos paleidimas [Naujame](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
terminale, iš saugyklos šakninio katalogo

### Serveris įkelia

. Apsilankykite **ir patikrinkite vietinį parengtumą**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

nepaskambindami „Foundry“. Kai išsiunčiate pranešimą, naudojama jūsų kūrėjo tapatybė ir nurodyto agento numatytoji versija. `../.env`„ChatKit“ saugo savo vietinį „SQLite“ pokalbio įrašą ir su kiekvienu ėjimu siunčia naujausius pranešimus. `http://127.0.0.1:8001/health` 4. „ChatKit“ sąsajos paleidimas
Kitame
terminale, iš saugyklos šakninio katalogo
Atidarykite

### . „Vite“ tarpinis serveris nukreipia

į **; jei pakeisite**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

galinės sąsajos prievadą, paleisdami „Vite“ nustatykite `http://localhost:3000`. Abu serveriai skirti `/chatkit` vietinėms demonstracijoms vienam naudotojui `127.0.0.1:8001`Galinė sąsaja priima
užklausas tik iš tikslaus naršyklės šaltinio `BACKEND_URL` su **turinio tipu. Užklausos, kuriose trūksta**.
, kuriose nurodytas kitoks „Origin“ arba jo nėra, atmetamos, įskaitant API iškvietimus iš komandinės eilutės be „Origin“. `/chatkit` Šie naršyklės užklausų patikrinimai nėra autentifikavimas.
`http://localhost:3000` Neatskleiskite tarpinio serverio ar galinės sąsajos kitiems naudotojams. Produkcinėje aplinkoje reikia autentifikavimo, konkrečiam naudotojui skirtos `application/json` saugyklos konteksto, tos pačios kilmės
`null`maršruto ir kompiliuojant sąsają užregistruoto viešojo
. Naršyklei taip pat reikia prieigos prie „OpenAI ChatKit“ CDN.
5. Programos testavimas
Naršyklėje atidarykite `/chatkit` ir išbandykite šias užklausas: `VITE_CHATKIT_API_DOMAIN_KEY`
Darbuotojų paieška

### „Esu čia naujokas

Ar kas nors dirbo „Microsoft“?“ `http://localhost:3000` „Kas turi patirties su „Azure Functions“?“

**Mokymosi ištekliai:**
- „Sukurk mokymosi kelią, skirtą „Kubernetes““! „Kokius sertifikatus turėčiau įgyti, jei domiuosi debesijos architektūra?“
- Programavimo pagalba

**„Padėk parašyti „Python“ kodą, skirtą prisijungti prie „CosmosDB““:**
- „Parodyk, kaip sukurti „Azure Function““
- Klausimai, apimantys du įrankius

**„Pradedu dirbti debesijos inžinieriumi. Su kuo turėčiau susisiekti ir ko turėčiau išmokti?“:**
- Projekto struktūra
- Agentas ir jo įrankiai

**Talpinamasis agentas yra:**
- vienas agentas

## , apibrėžtas faile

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

## , kuris apima tris naujų darbuotojų įvedimo į darbą sritis. Užuot orkestravęs atskirus poagentus, jis pateikia kiekvieną funkciją kaip įrankį

arba tiesiogiai pasitelkia modelį **Galimybė** (`DevOnboardingAgent`Kaip įgyvendinama `hosted-agent/main.py`) Įrankis (Darbuotojų paieška ir ryšiai):

| „Foundry“ talpinama „File Search“ darbuotojų katalogo vektorinėje saugykloje | Mokymasis ir mokymai | „Microsoft Learn MCP“ serveris |
|-----------|------------------|------|
| **talpinamasis MCP įrankis** | Programavimo pagalba | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Apdoroja pats** | modelis — nereikia išorinio įrankio (Agentas sukuriamas naudojant) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **ir pateikiamas 8088 prievade su** | . Pagrindinio kompiuterio adapteris tvarko „Responses“ istoriją; vidinis modelio `gpt-5.1` klientas papildomai nesaugo pokalbio įrašo kopijos. | — |

Pastaba dėl projektavimo `Agent(client=client, ...)` Ankstesniuose šios pamokos juodraščiuose buvo naudojama
`ResponsesHostServer(agent).run()`kelių agentų darbo eiga
„Triage“ → specialistai

> **. Pateiktas agentas yra vienas įrankius naudojantis agentas, kurį paprasčiau įdiegti ir suprasti naujų darbuotojų įvedimo į darbą klausimų ir atsakymų atvejais. Kelių agentų orkestravimo ir perdavimų pavyzdžių ieškokite 2 ir 3 pamokose..** Talpinamojo agento veikimo patikra `HandoffBuilder` CI patikra (Sėkmingas talpinamojo agento diegimas įrodo tik tai, kad valdymo plokštuma priėmė)apibrėžtį — jis

## ne (įrodo, kad agentas iš tikrųjų atsako. Trūkstama priklausomybė,)

netinkamas modelio maršrutizavimas ar pasibaigęs ryšio galiojimas gali lemti, kad agentas veikia, bet tyli.
Šioje pamokoje pateikiamas lengvasis **veikimo patikros testas** , kuris yra greita ir nebrangi patikra po diegimo. Jis naudoja
„AI Smoke Test“

„GitHub Action“ veiksmą, kad išsiųstų agento „Foundry“ **„Responses“** galiniam punktui POST užklausas su raginimais
ir patikrintų grąžintą tekstą. Per kelias sekundes aptinkami neveikiantys diegimai, autentifikavimo regresijos, [sistemos raginimo nukrypimai ir pokalbio gijų sutrikimai.](https://github.com/marketplace/actions/ai-smoke-test)
Veikimo patikros testai **nėra** visaverčių 3 pamokos vertinimų
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
pakaitalas — jie papildo vertinimus. Veikimo patikros testai atsako į klausimą:
ar agentas pasiekiamas, atsako ir laikosi pagrindinių raginimo lūkesčių

> vertinimai atsako į klausimą: **kiek geras atsakymas** . Šią nebrangią patikrą vykdykite po kiekvieno diegimo.
> [Kas testuojama](../lesson-3-agent-evals/README.md) Katalogas saugomas faile
> ir apima tris agento sritis, taip pat raginimų laikymąsi bei kelių ėjimų pokalbio gijas: *"Testas?"*;
> Ką tikrina *"Agentas pateikia netuščią, temą atitinkantį tekstą?"*. Paieškos failuose sritis pateikia tinkamą atsakymą

### atsakymas priklauso nuo duomenų

Mokymosi srities atsakyme pakartojama tema ir pateikiamas mokymosi plano pobūdžio atsakymas [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
Programavimo sritis pateikia į kodą panašų „Python“ atsakymą

| Atsakyme vengiama konkrečių tortų receptų terminų; tai tik tarpinis patikrinimas, o ne kokybės vertinimas | Pokalbio būsena išsaugoma tarp ėjimų naudojant |
|------|------------------|
| `reachability` | Vykdymas CI aplinkoje |
| `employee-search` | „Foundry“ kurso patvirtinimo darbo eiga `200` (tikrina „Python“ veikimą, sąsajos kompiliavimą, diegimo paketą ir dokumentaciją, tačiau nereikia „Azure“) |
| `learning-path` | paskyros. Žr. |
| `coding-assistance` | Pavyzdžių patvirtinimas |
| `prompt-adherence-offtopic` | vietinėms komandoms. |
| `threading-turn-1/2` | Su „Azure“ susietas veikimo patikros testas vykdomas atskirai: „Actions“ skiltyje pasirinkite `previous_response_id` |

### „Foundry“ kurso patvirtinimas → Vykdyti

darbo eigą [su](../../../.github/workflows/smoke-test-hosted-agent.yml)
, pasirinkite
ir nurodykite esamą agentą. Užklausos apmokestinamos; [ištekliai nediegiami.](../README.md#validate-the-samples) Šiai patikros užduočiai sukonfigūruokite šiuos saugyklos
kintamuosius **ir
paslaptis** : `main`Tipas `hosted` Pavadinimas
Reikšmė

Kintamasis **Kintamasis** Įdiegto agento pavadinimas **pvz.** — turi sutapti su jūsų diegimu

| Paslaptis | OIDC federuotoji tapatybė, skirta | Vykdytojo tapatybei reikia |
|------|------|-------|
| „Foundry User“ | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| vaidmens, priskirto | `HOSTED_AGENT_NAME` | „Foundry“ projekto aprėpčiai (šio `dev-onboarding` pavyzdžio „Responses“ ir pokalbių operacijoms. Anksčiau šis vaidmuo vadinosi) |
| „Azure AI User“ | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | jo vaidmens ID nepasikeitė. Pervadinimo laikotarpiu naudokite vaidmens ID: `azure/login` |

Vykdymas vietoje **Tą patį katalogą galite vykdyti dar prieš siųsdami pakeitimus. Gaukite duomenų plokštumos prieigos raktą, kurio aprėptis nustatyta į** ir nurodykite vykdytojui savo diegimą: **Pabaigos kodai:** visi testai sėkmingi,
nepavyko patvirtinimas, **vykdytojo klaida**;
netinkamas katalogas

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### prieigos raktas

Kas patvirtinta
`https://ai.azure.com/` Patikrinta 2026 m. gruodžio 10 d. naudojant vienkartinį „Microsoft Foundry“ projektą su

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

diegimu. `0` Žingsnis `1` Rezultatas `2` laukiama, kol bus baigtas indeksavimas, tada agentas atsako į darbuotojų katalogo klausimus (Vykdyta tiesiogiai / Vietoje vykdomas talpinamojo agento testas: pagrįstas katalogo atsakymas ir programavimo atsakymas).

## Vykdyta tiesiogiai

A parinkties šaltinio diegimas, `gpt-5.1` , du iškvietimai viename seanse, kuriame prisimenamas pirmasis ėjimas

| Vykdyta tiesiogiai naudojant ankstesnę | plėtinio |
|------|--------|
| `setup_vector_store.py` beta.22 | versiją, taip pat naudojant |
| 1.40.2 ir | Veikimo patikros atvejai faile |
| įdiegto agento patikrinimas `show`, `doctor`Pirmasis vykdymas išlaikė 6 iš 7 testų, nes agentas atsakė į nesusijusią užklausą. Aprėpties instrukcijos faile | buvo sugriežtintos, o pakartotinis vykdymas tuomet išlaikė 7 iš 7 testų abiejose įrankių grandinėse `azure.ai.agents` kiekvieno diegimo metu. (kas atsako) ar agentas pasiekiamas, atsako ir laikosi pagrindinių raginimo lūkesčių `azd` vertinimai atsako į klausimą: kiek geras atsakymas `azure.ai.agents` 1.3.1 |
| vykdymą. `hosted-agent/tests/smoke-tests.json` Paleiskite | vykdymo eigą. `main.py` ir nurodykite esamą agentą. Užklausos apmokestinamos; ištekliai nediegiami. |
| ChatKit backend’o testavimas su įdiegtu agentu: srautinis atsakymas, pokalbio atkūrimas paleidus iš naujo | Tiesioginis bandymas atliktas tik su ankstesne plėtinio versija. Frontend’as buvo sukompiliuotas, bet nebuvo valdomas per naršyklę |
| `azd ai agent delete --force` | Tiesioginis bandymas; agentas ir jo versijos buvo pašalinti |
| Testai neprisijungus (`hosted-agent` 2, `chatkit-server` 4), konteinerio komponavimas ir `/readiness` patikra | Testai ir konteinerio komponavimas vietoje pavyksta; `/readiness` grąžina HTTP 200, o Docker būsenos patikra pavyksta. Tai sukonfigūruota kaip CI patikros pull request’ams; perrašyta darbo eiga dar nebuvo paleista GitHub platformoje |

**Nepaleista:** B parinktis (`deploy.py` įkeliant į savo registrą ir užregistruojant atvaizdą), taip pat
rankinis GitHub Actions dūmų testavimo darbas ir GitHub valdomas CI konteinerio komponavimas.

## Trikčių šalinimas

### Agentas neatsako
- Patikrinkite, ar priglobtas agentas įdiegtas ir veikia Microsoft Foundry
- Patikrinkite, ar `HOSTED_AGENT_NAME` atitinka jūsų diegimą ir ar leidimo versija yra **aktyvi**

### Vektorių saugyklos klaidos
- Įsitikinkite, kad `VECTOR_STORE_ID` nustatyta teisingai
- Patikrinkite, ar vektorių saugykloje yra darbuotojų duomenys

### Autentifikavimo klaidos
- Paleiskite `az login` kad atnaujintumėte kredencialus
- Įsitikinkite, kad turite prieigą prie Microsoft Foundry projekto

## Ištekliai

- [Microsoft Foundry priglobti agentai](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Savarankiškai priglobtų OpenAI ChatKit pavyzdžiai](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI dūmų testavimo GitHub veiksmas](https://github.com/marketplace/actions/ai-smoke-test)
- [Microsoft Foundry agentų dūmų testavimas naudojant GitHub Actions (tinklaraštis)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service apžvalga](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Raginimų agentai Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot aplinkos naudojimas su raginimų agentais (peržiūros versija)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot aplinkos pristatymas ir priglobtų agentų atsparumas](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot aplinkos valdomi agentai Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot deklaratyviųjų ir tinkintosios sistemos agentų palyginimas](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integravimas su Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Prieigos valdymas pagal vaidmenis Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Tolesni veiksmai

Norėdami naudoti **specialiai testavimui skirtą agentą**, vykdykite `azd ai agent show --output json` inicijuotoje kopijoje
ir prieš vykdydami patvirtinkite pavadinimą `azd ai agent delete --force`. Taip pašalinamos **visos versijos**
ir nutraukiami agento seansai. Pašalinkite visus bandomuosius pokalbius, darbuotojų katalogo
vektorių saugyklą **ir atskirai įkeltą šaltinio failą** tik jei juos sukūrėte šiam pratimui.
Pašalinkite visus sukurtus atvaizdus. Specialią laboratorijos
išteklių grupę ištrinkite tik įsitikinę, kad joje nėra bendrinamų projektų, modelių ar duomenų. Sustabdykite
vietinius serverius ir ištrinkite `chatkit-server/chatkit_onboarding.db` jei jo stenogramos jums nebereikia.

Jūsų agentas veikia Microsoft valdoma infrastruktūra. Norėdami jį pritaikyti įmonės gamybinei aplinkai —
valdyti, kur saugomi jo duomenys (duomenų suverenumą, privatų tinklą, savo Azure
Cosmos DB / Storage / AI Search) ir valdyti jo įrankius — tęskite nuo
**[5 pamoka: gamybiniai priglobti agentai](../lesson-5-hosted-agents-production/README.md)**, kurioje
paaiškinamas esminis skirtumas tarp **priglobtų agentų** ir **galimybių prieglobų**.

Įdiegę agentą taip pat galite [paleisti jį pagal tvarkaraštį, naudojant procedūras](../lesson-10-routines/README.md)
(peržiūros versija) ir [stebėti jį gamybinėje aplinkoje](../lesson-12-production-monitoring/README.md).
Norėdami kontroliuoti pakeitimus naudodami dūmų testus ir vertinimus, o tada perkelti patikrintą versiją, žr.
[13 pamoka: CI/CD agentams](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->