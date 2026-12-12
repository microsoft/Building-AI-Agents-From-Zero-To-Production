# 4 pamoka: agento diegimas naudojant „Microsoft Foundry Hosted Agents“ ir „ChatKit“

Šioje pamokoje parodoma, kaip įdiegti įrankius naudojantį agentą „Microsoft Foundry“ kaip priglobtą agentą ir sukurti „ChatKit“ pagrįstą sąsają, skirtą su juo sąveikauti.

## Architektūra

Priglobtas agentas yra **vienas `DevOnboardingAgent`** (veikiantis `gpt-5.1`) kuris atsako į klausimus apie naujų darbuotojų įvedimą į darbą, naudodamas du priglobtus įrankius: **„File Search“** įrankį darbuotojų katalogo vektorių saugykloje ir **„Microsoft Learn MCP“** įrankį. „ChatKit“ React sąsaja kreipiasi į „FastAPI“ vidinę programą, kuri iškviečia agentą per „Foundry“ **„Responses API“**.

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

1. **„Microsoft Foundry“ projektas** regione, kuriame palaikomi priglobti agentai ir jūsų naudojami įrankiai
   (Šiame kurse pavyzdžiu naudojamas North Central US; patikrinkite [dabartinį pasiekiamumą](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **„Azure CLI“** autentifikuota (`az login`)
3. **„Azure Developer CLI“** (`azd`) su „Microsoft Foundry“ plėtiniu rekomenduojamam diegimui
4. **Python 3.13** priglobtai vykdymo aplinkai („ChatKit“ taip pat palaiko Python 3.12), ir **Node.js 22.12+** skirtą „Vite“
5. A `gpt-5.1` diegimas ir darbuotojų katalogo vektorių saugykla **tame pačiame projekte**. Jei reikia, naudokite [kurso vektorių saugyklos parengimo scenarijų](../../../setup_vector_store.py) .
6. „Foundry“ **„Project Manager“** vaidmuo, reikalingas diegti, ir tinkama prieiga prie modelio bei įrankių, skirta agento tapatybei. Žr. [priglobto agento teises](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Greita pradžia

> **Kodėl priglobtas agentas??** Raginimo agentas leidžia „Foundry“ vykdyti modelio, instrukcijų
> ir palaikomų įrankių konfigūraciją; priglobtas agentas vykdo jūsų kodą ir karkasą.
> Šiame kurse išlaikoma „Microsoft Agent Framework“ orkestravimo, priklausomybių ir būsimų
> perdavimų kontrolė, o „Foundry“ rūpinasi priegloba.
> Toliau aprašomas diegimas pradedamas nuo vieno įrankius naudojančio naujų darbuotojų įvedimo į darbą agento, o ne nuo visos kelių agentų
> eigos iš 2–3 pamokų.
> Prieš pasirinkdami vykdymo aplinką savo scenarijui, peržiūrėkite [1 pamokoje pateiktą informaciją apie agento tipo pasirinkimą](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Aplinkos kintamųjų nustatymas

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Priglobto agento diegimas

**A parinktis: diegti šaltinio kodą naudojant `azd` (rekomenduojama; nereikia nei „Docker“, nei registro).** Pradėkite nuo
`lesson-4-agentdeployment`. Apraše naudojamas esamas projektas ir modelis; vien tam, kad paleistumėte šį pavyzdį, nekurkite naujo projekto. Naudojant
1.40.2 ir `azd` plėtinį `azure.ai.agents` 1.3.1
neinteraktyvus Python projektas pagal numatytuosius nustatymus diegiamas kaip kodas. Šiame pavyzdyje šis būdas jau pasirinktas šablone:
nurodo Python 3.13 ir `codeConfiguration` įkelia `main.py`. `azd deploy` šaltinio kodą, kad jis būtų sukurtas nuotoliniu būdu; jis
ne **sukuria šalia esantį „Dockerfile“. Paslaugos** neįtraukia virtualiosios aplinkos,
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) failų ir `.env` kitų vietinių artefaktų į įkėlimą. Diegimas ir iškvietimai gali būti apmokestinami.
Naudokite naują paskirties katalogą, skirtą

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

; vėliau vykdykite `init`komandas ir keiskite agentą būtent toje `azd` inicijuotoje kopijoje. Naudokite projekto
išteklių ID, skirtą **, o ne jo HTTPS API galinį punktą.** Diegimas skaito `--project-id`aplinkos kintamąjį,
o ne `azd` jūsų pamokos **. „Foundry“ įterpia** modelio ir vektorių saugyklos reikšmes pateikia aprašas. Palaukite, kol jūsų versija bus pažymėta kaip `.env`aktyvi, `FOUNDRY_PROJECT_ENDPOINT`;
tada pamokoje nustatykite
**į**, įdiegto agento pavadinimą `HOSTED_AGENT_NAME` iš `.env` . Naudojant kito asmens agento pavadinimą būtų sukurta jo agento versija. **Norėdami patikrinti galinį punktą, sesijos failus ir žurnalus, žr.**
„Operate a deployed hosted `show`agent“
Taip pat žr. [prieglobą naudojant „Agent Framework“
B parinktis: užregistruoti savo „Linux“ konteinerį](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Naudokite esamą registrą. Jums reikia teisės įkelti vaizdus, o „Foundry“ projekto valdoma tapatybė turi turėti [„AcrPull“](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**arba.** „Container Registry Repository“
„Reader“ **registre, kuriame įgalintas ABAC** (. Žr. **konteinerio reikalavimus ir teises
Pamokoje nustatykite** į registro prisijungimo serverį, saugyklą ir unikalią žymą.)Iš [„Foundry“ automatiškai parengia kiekvieną užregistruotą versiją. Pasirinktinis](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
registro Bicep `IMAGE_URI` sukuria tik ACR ir išteklių grupę; jis nekonfigūruoja „Foundry“ ir nepriskiria registro vaidmenų. `.env` 3. Paleisti „ChatKit“ vidinę programą
Naujame `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

terminale, atidarytame saugyklos šakniniame kataloge [Serveris įkelia](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
. Apsilankykite

### ir patikrinkite vietinės aplinkos parengtį

neatliekant iškvietimų į „Foundry“. Siunčiant pranešimą naudojama jūsų kūrėjo tapatybė ir nurodyto agento numatytoji versija. „ChatKit“ saugo savo vietinę „SQLite“ pokalbio istoriją ir su kiekvienu ėjimu siunčia paskutinius pranešimus. **4. Paleisti „ChatKit“ sąsają**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Kitame `../.env`naujame terminale, atidarytame saugyklos šakniniame kataloge `http://127.0.0.1:8001/health` Atidarykite
. „Vite“ tarpinis serveris nukreipia
į
; pakeitę

### vidinės programos prievadą, paleisdami „Vite“ nustatykite

. Abu serveriai yra **vietinės demonstracinės versijos, skirtos vienam naudotojui**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Neatskleiskite tarpinio serverio ar vidinės programos kitiems naudotojams. Gamybinėje aplinkoje reikia autentifikavimo, konkrečiam naudotojui skirtos `http://localhost:3000`saugyklos konteksto, tos pačios kilmės `/chatkit` maršruto ir registruoto viešojo `127.0.0.1:8001`sąsajos kūrimo metu. Naršyklei taip pat reikia prieigos prie „OpenAI ChatKit CDN“.
5. Išbandyti programą `BACKEND_URL` Naršyklėje atidarykite **ir išbandykite šias užklausas:**.
Darbuotojų paieška
„Esu čia naujokas `/chatkit` Ar kas nors dirbo „Microsoft“?“ `VITE_CHATKIT_API_DOMAIN_KEY`
„Kas turi darbo su „Azure Functions“ patirties?“

### Mokymosi ištekliai

„Sukurk „Kubernetes“ mokymosi planą“ `http://localhost:3000` „Kokius sertifikatus turėčiau įgyti, jei noriu dirbti su debesijos architektūra?“

**Programavimo pagalba:**
- „Padėk parašyti Python kodą, skirtą prisijungti prie „CosmosDB““! „Parodyk, kaip sukurti „Azure Function““
- Klausimai, apimantys du įrankius

**„Pradedu dirbti debesijos inžinieriumi. Su kuo turėčiau susisiekti ir ko turėčiau išmokti?“:**
- Projekto struktūra
- Agentas ir jo įrankiai

**Priglobtas agentas yra:**
- vienas agentas
- , apibrėžtas faile

**ir apimantis tris naujų darbuotojų įvedimo į darbą sritis. Užuot koordinavęs atskirus antrinius agentus, jis pateikia kiekvieną funkciją kaip įrankį:**
- arba pasikliauja tiesiogiai modeliu

## Funkcija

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

## Kaip ji įgyvendinama

Įrankis **Darbuotojų paieška ir ryšiai** (`DevOnboardingAgent`„Foundry“ priglobta „File Search“ darbuotojų katalogo vektorių saugykloje `hosted-agent/main.py`) Mokymasis ir mokymai („Microsoft Learn MCP“ serveris):

| priglobtas MCP įrankis | Programavimo pagalba | Apdoroja |
|-----------|------------------|------|
| **pats modelis — išorinio įrankio nėra** | Agentas sukuriamas naudojant | `client.get_file_search_tool(vector_store_ids=[...])` |
| **ir pateikiamas 8088 prievade naudojant** | . Prieglobos adapteris tvarko „Responses“ istoriją; vidinis modelio (klientas papildomos pokalbio istorijos nekaupia.) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Pastaba apie sprendimą** | Ankstesniuose šios pamokos juodraščiuose buvo naudojama `gpt-5.1` kelių agentų eiga | — |

Triage → specialists `Agent(client=client, ...)` . Išleistoje versijoje pateikiamas vienas įrankius naudojantis agentas, kurį paprasčiau įdiegti ir suprasti, kai atsakoma į naujų darbuotojų įvedimo į darbą klausimus. Kelių agentų orkestravimo ir perdavimų pavyzdžių rasite 2 ir 3 pamokose.
`ResponsesHostServer(agent).run()`Priglobto agento veikimo patikra
CI vartai

> **Sėkmingas priglobto agento diegimas įrodo tik tai, kad valdymo plokštuma priėmė.** apibrėžtį — tai `HandoffBuilder` ne (įrodo, kad agentas iš tikrųjų atsako. Dėl trūkstamos priklausomybės,)neteisingo modelio maršrutizavimo ar pasibaigusio ryšio galiojimo agentas gali būti pažymėtas kaip sėkmingai veikiantis, bet tylėti.

## Šioje pamokoje pateikiamas lengvasis (veikimo patikros testas,)

kuris yra greitas ir pigus testas po diegimo
vartams. Jis naudoja **„AI Smoke Test“** „GitHub Action“ raginimams siųsti agento „Foundry“
„Responses“

galiniam punktui POST užklausomis **ir patikrinti grąžintą tekstą. Per kelias sekundes aptinkami neveikiantys diegimai, autentifikavimo regresijos,** sisteminio raginimo nukrypimai ir gijų veikimo sutrikimai.
Veikimo patikros testai [nėra](https://github.com/marketplace/actions/ai-smoke-test)
visapusiškų vertinimų iš **3 pamokos** pakaitalas — jie juos papildo. Veikimo patikros testai atsako į klausimą:
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ar agentas pasiekiamas, atsako ir laikosi pagrindinių raginimo lūkesčių
vertinimai atsako į klausimą:

> kiek geras yra atsakymas **. Šiuos pigius vartus vykdykite po kiekvieno diegimo.** Kas tikrinama
> [Katalogas pateikiamas faile](../lesson-3-agent-evals/README.md) ir tikrina tris agento sritis, raginimų laikymąsi bei kelių ėjimų gijas:
> Testas *"Ką jis patikrina?"*;
> Agentas pateikia netuščius, temą atitinkančius atsakymus *"„File Search“ srities atsakymas yra tinkamas?"*. atsakymas priklauso nuo duomenų

### Mokymosi srities atsakyme pakartojama tema ir pateikiamas mokymosi plano tipo atsakymas

Programavimo srities atsakyme pateikiamas į kodą panašus Python pavyzdys [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
Atsakyme nevartojami konkretūs torto recepto terminai; tai tik pakaitinis rodiklis, o ne kokybės vertinimas

| Pokalbio būsena išsaugoma tarp ėjimų naudojant | Vykdyti CI aplinkoje |
|------|------------------|
| `reachability` | „Foundry“ kurso patvirtinimo darbo eiga |
| `employee-search` | tikrina Python veikimą, sąsajos kūrimą, diegimo pakavimą ir dokumentaciją, nereikalaujant „Azure“ `200` (paskyros. Žr.) |
| `learning-path` | pavyzdžių patvirtinimą |
| `coding-assistance` | vietinėms komandoms. |
| `prompt-adherence-offtopic` | Su „Azure“ susietas veikimo patikros testas vykdomas atskirai: „Actions“ pasirinkite |
| `threading-turn-1/2` | „Foundry course validation“ → „Run `previous_response_id` |

### workflow“

šakai [, pasirinkite](../../../.github/workflows/smoke-test-hosted-agent.yml)
ir nurodykite esamą agentą. Siunčiami apmokestinami raginimai;
ištekliai nediegiami. [Šiam](../README.md#validate-the-samples) veikimo patikros darbui sukonfigūruokite šiuos saugyklos
kintamuosius **ir
paslaptis:** Tipas `main`Pavadinimas `hosted` Reikšmė
Kintamasis

Kintamasis **Įdiegto agento pavadinimas** pvz., **— turi sutapti su jūsų diegimu** Paslaptis

| OIDC federacinė tapatybė, skirta | Vykdytojo tapatybei reikia vaidmens | „Foundry User“ |
|------|------|-------|
| ties | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| „Foundry“ projekto aprėptimi | `HOSTED_AGENT_NAME` | šio (pavyzdžio „Responses“ ir pokalbio operacijoms. Anksčiau šis vaidmuo vadinosi `dev-onboarding` „Azure AI User“;) |
| jo vaidmens ID nepasikeitė. Vaidmenų pervadinimo laikotarpiu naudokite vaidmens ID: | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Vykdyti vietoje `azure/login` |

Tą patį katalogą galite vykdyti prieš įkeldami pakeitimus. Gaukite duomenų plokštumos prieigos raktą, apribotą iki **ir nurodykite vykdytojui savo diegimą:** Išėjimo kodai: **visi bandymai sėkmingi,** teiginio patikra nepavyko,
vykdytojo klaida **netinkamas katalogas**;
prieigos raktas

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Kas patvirtinta

Patikrinta 2026 m. gruodžio 10 d. bandomajame „Microsoft Foundry“ projekte su
`https://ai.azure.com/` diegimu.

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Veiksmas `0` Rezultatas `1` palaukia, kol baigsis indeksavimas, tada agentas atsako į klausimus apie darbuotojų katalogą `2` Tiesiogiai vykdyta (Priglobto agento vykdymas vietoje: pagrįstas katalogo atsakymas ir atsakymas į programavimo klausimą / Tiesiogiai vykdyta).

## Šaltinio diegimas pagal A parinktį,

, du iškvietimai vienoje sesijoje, kur antrasis primena pirmąjį ėjimą `gpt-5.1` Tiesiogiai vykdyta naudojant ankstesnį

| plėtinio | beta.22 versijos |
|------|--------|
| `setup_vector_store.py` leidimą ir pakartotinai naudojant | 1.40.2 bei |
| „Smoke cases in“ | įdiegtas agentas |
| Pirmojo vykdymo metu pavyko 6 iš 7 testų, nes agentas atsakė į ne pagal temą pateiktą užklausą. Instrukcijos dėl apimties faile `show`, `doctor`buvo sugriežtintos, o pakartotinai paleidus bandymus jie pavyko visi 7 abiejose įrankių grandinėse | „ChatKit“ vidinė programa su įdiegtu agentu: srautinis atsakymas, pokalbio atkūrimas po paleidimo iš naujo `azure.ai.agents` Tiesiogiai vykdyta tik su ankstesne plėtinio versija. Sąsaja buvo sukurta, bet neišbandyta naršyklėje (Tiesiogiai vykdyta; agentas ir jo versijos buvo pašalinti) Tiesiogiai vykdyta; agentas ir jo versijos buvo pašalinti `azd` Tiesiogiai vykdyta; agentas ir jo versijos buvo pašalinti `azure.ai.agents` 1.3.1 |
| Tiesiogiai vykdyta; agentas ir jo versijos buvo pašalinti `hosted-agent/tests/smoke-tests.json` Tiesiogiai vykdyta; agentas ir jo versijos buvo pašalinti | Tiesiogiai vykdyta; agentas ir jo versijos buvo pašalinti `main.py` Tiesiogiai vykdyta; agentas ir jo versijos buvo pašalinti |
| Tiesiogiai vykdyta; agentas ir jo versijos buvo pašalinti | Tiesiogiai vykdyta tik su ankstesne plėtinio versija. Sąsaja buvo sukurta, bet neišbandyta naršyklėje |
| `azd ai agent delete --force` | Tiesiogiai vykdyta; agentas ir jo versijos buvo pašalinti |
| Bandymai neprisijungus (`hosted-agent` 2, `chatkit-server` 4), konteinerio kūrimas ir `/readiness` patikra | Testai ir konteinerio kūrimas vietinėje aplinkoje sėkmingi; `/readiness` grąžina HTTP 200, o Docker būklės patikra sėkminga. Jie sukonfigūruoti kaip „pull request“ CI patikros; perrašyta darbo eiga „GitHub“ dar nebuvo vykdoma |

**Nevykdyta:** B variantas (`deploy.py` vaizdo perkėlimas į savo registrą ir jo registravimas), taip pat
rankinis „GitHub Actions“ dūmų testavimo darbas ir „GitHub“ priglobtas CI konteinerio kūrimas.

## Trikčių šalinimas

### Agentas neatsako
- Patikrinkite, ar priglobtas agentas įdiegtas ir veikia „Microsoft Foundry“
- Patikrinkite, ar `HOSTED_AGENT_NAME` atitinka jūsų diegimą ir ar leidimo versija yra **aktyvi**

### Vektorių saugyklos klaidos
- Įsitikinkite, kad `VECTOR_STORE_ID` nustatytas teisingai
- Patikrinkite, ar vektorių saugykloje yra darbuotojų duomenų

### Autentifikavimo klaidos
- Paleiskite `az login` kad atnaujintumėte kredencialus
- Įsitikinkite, kad turite prieigą prie „Microsoft Foundry“ projekto

## Ištekliai

- [„Microsoft Foundry“ priglobti agentai](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [„Microsoft Agent Framework“](https://github.com/microsoft/agent-framework)
- [Savarankiško „OpenAI ChatKit“ prieglobos pavyzdžiai](https://github.com/openai/openai-chatkit-advanced-samples)
- [„Azure Developer CLI“](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [„AI Smoke Test“ „GitHub Action“](https://github.com/marketplace/actions/ai-smoke-test)
- [„Microsoft Foundry“ agentų dūmų testavimas naudojant „GitHub Actions“ (tinklaraštis)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [„Foundry Agent Service“ apžvalga](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Užklausų agentai „Foundry Agent Service“](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [„Microsoft Copilot“ karkaso naudojimas su užklausų agentais (peržiūra)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [„Microsoft Copilot“ karkaso pranešimas ir priglobto agento atsparumas](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentai, veikiantys su „Microsoft Copilot“ karkasu, „Copilot Studio“](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Deklaratyviųjų ir tinkintojo variklio agentų, skirtų „Microsoft 365 Copilot“, palyginimas](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [„Microsoft Agent Framework“ integravimas su „Foundry Agent Service“](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Vaidmenimis pagrįsta prieigos kontrolė „Microsoft Foundry“](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Tolesni veiksmai

Jei turite **specialų testavimo agentą,**, vykdykite `azd ai agent show --output json` inicijuotoje kopijoje
ir prieš vykdydami patvirtinkite pavadinimą `azd ai agent delete --force`. Taip pašalinamos **visos versijos**
ir nutraukiami agento seansai. Pašalinkite visus bandomuosius pokalbius, darbuotojų katalogo
vektorių saugyklą **ir atskirai įkeltą jos šaltinio failą** tik jei juos sukūrėte šiai užduočiai.
Pašalinkite visus sukurtus vaizdus. Pašalinkite atskirą laboratorijos
išteklių grupę tik įsitikinę, kad joje nėra bendrinamų projektų, modelių ar duomenų. Sustabdykite
vietinius serverius ir pašalinkite `chatkit-server/chatkit_onboarding.db` jei jums nebereikia jo stenogramos.

Jūsų agentas veikia „Microsoft“ valdoma infrastruktūra. Norėdami jį pritaikyti įmonės produkcinei aplinkai —
kontroliuodami, kur saugomi jo duomenys (duomenų suverenumą, privatų tinklą, savo „Azure“
Cosmos DB / Storage / AI Search) ir valdyti jo įrankius — tęskite
**[5 pamoka: priglobti agentai produkcinėje aplinkoje](../lesson-5-hosted-agents-production/README.md)**, kurioje
paaiškinamas esminis skirtumas tarp **priglobtų agentų** ir **galimybių prieglobos komponentų.**.

Įdiegę agentą taip pat galite [vykdyti jį pagal tvarkaraštį naudodami procedūras](../lesson-10-routines/README.md)
(peržiūra) ir [stebėti jį produkcinėje aplinkoje](../lesson-12-production-monitoring/README.md).
Norėdami apriboti pakeitimus dūmų testais ir vertinimais, o tada išleisti patikrintą versiją, žr.
[13 pamoka: CI/CD agentams](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->