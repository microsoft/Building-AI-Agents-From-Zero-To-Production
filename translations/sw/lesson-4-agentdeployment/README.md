# Somo la 4: Usambazaji wa Wakala kwa kutumia Microsoft Foundry Hosted Agents + ChatKit

Somo hili linaonyesha jinsi ya kusambaza wakala anayetumia zana kwenye Microsoft Foundry kama wakala anayopangishwa, na kuunda kiolesura cha mbele kinachotumia ChatKit ili kuwasiliana naye.

## Muundo wa mfumo

Wakala anayopangishwa ni **mmoja `DevOnboardingAgent`** (unaoendeshwa kwenye `gpt-5.1`) unaojibu maswali ya kuwakaribisha wasanidi programu wapya kwa kutumia zana mbili zinazopangishwa: zana ya **Kutafuta Faili** inayotumia hifadhi ya vekta ya saraka ya wafanyakazi, na zana ya **Microsoft Learn MCP** . Kiolesura cha mbele cha React ChatKit huwasiliana na backend ya FastAPI, ambayo huiita wakala kupitia **Responses API ya Foundry**.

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

## Mahitaji ya awali

1. **Mradi wa Microsoft Foundry** katika eneo linaloauni hosted agents na zana unazotumia
   (North Central US ni mfano wa kozi; angalia [upatikanaji wa sasa](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** iliyoidhinishwa (`az login`)
3. **Azure Developer CLI** (`azd`) pamoja na kiendelezi cha Microsoft Foundry kwa usambazaji unaopendekezwa
4. **Python 3.13** kwa mazingira ya runtime yanayopangishwa (ChatKit pia inasaidia Python 3.12), na **Node.js 22.12+** kwa Vite
5. Usambazaji wa `gpt-5.1` na hifadhi ya vekta ya saraka ya wafanyakazi **katika mradi huo huo**. Tumia [hati ya usanidi wa hifadhi ya vekta ya kozi](../../../setup_vector_store.py) ikihitajika.
6. Jukumu la **Foundry Project Manager** la kusambaza, pamoja na ufikiaji unaofaa wa modeli na zana kwa utambulisho wa wakala. Angalia [ruhusa za hosted agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Anza Haraka

> **Kwa nini utumie wakala anayopangishwa?** Wakala wa prompt huruhusu Foundry kuendesha usanidi wa modeli, maagizo
> na zana zinazotumika; wakala anayopangishwa huendesha msimbo na mfumo wako mwenyewe.
> Kozi hii inadumisha umiliki wa uratibu wa Microsoft Agent Framework, vitegemezi na uhamishaji wa baadaye
> huku Foundry ikisimamia upangishaji.
> Usambazaji ulio hapa chini unaanza na wakala mmoja wa kuwakaribisha watumiaji anayetumia zana, si mtiririko kamili wa kazi wa mawakala wengi
> wa Masomo ya 2–3.
> Pitia tena [Kuchagua aina ya wakala katika Somo la 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> kabla ya kuchagua mazingira ya runtime kwa hali yako mwenyewe.

### 1. Sanidi Vigezo vya Mazingira

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Sambaza Wakala Anayopangishwa

**Chaguo A: Sambaza msimbo wa chanzo kwa kutumia `azd` (inapendekezwa; hakuna Docker wala sajili inayohitajika).** Anza katika
`lesson-4-agentdeployment`. Manifest hutumia mradi na modeli iliyopo; usitengeneze
mradi mpya kwa ajili tu ya kuendesha mfano huu. Kwa kutumia `azd` 1.40.2 na kiendelezi cha `azure.ai.agents` 1.3.1
, scaffold ya Python isiyoingiliana huchagua usambazaji wa msimbo kwa chaguomsingi. Hapa kiolezo
tayari kimeuchagua: `codeConfiguration` hubainisha Python 3.13 na `main.py`. `azd deploy` kupakia
msimbo wa chanzo kwa ajili ya ujenzi wa mbali; hau **jengi** Dockerfile iliyo karibu. Faili ya huduma ya
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) huondoa mazingira pepe, `.env` faili za
na vizalia vingine vya ndani kwenye upakiaji. Usambazaji na uendeshaji vinaweza kutozwa.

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

Tumia saraka mpya ya lengwa kwa `init`; endesha amri za baadaye `azd` na ufanye mabadiliko ya wakala katika nakala hiyo
iliyoanzishwa. Tumia **kitambulisho cha rasilimali** cha mradi kwa `--project-id`, si mwisho wake wa HTTPS API.
Usambazaji husoma `azd` mazingira, **si** ya somo lako `.env`. Foundry huingiza `FOUNDRY_PROJECT_ENDPOINT`;
; manifest hutoa thamani za modeli na hifadhi ya vekta. Subiri toleo lako liripoti kuwa
**linatumika**, kisha weka `HOSTED_AGENT_NAME` katika somo `.env` kuwa **jina la wakala aliyesambazwa**
kutoka `show`. Kutumia tena jina la wakala wa mtu mwingine kungeunda toleo la wakala wake.
Ili kukagua endpoint, faili za kipindi na kumbukumbu, angalia [Kuendesha hosted
agent iliyosambazwa](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Angalia [upangishaji kwa kutumia Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Chaguo B: Sajili kontena lako la Linux.** Tumia sajili iliyopo. Unahitaji ruhusa ya kusukuma picha
na utambulisho unaosimamiwa wa mradi wa Foundry unahitaji **AcrPull** (au **Container Registry Repository
Reader** kwenye sajili inayotumia ABAC). Angalia [mahitaji na ruhusa za kontena](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Weka `IMAGE_URI` katika somo `.env` iwe seva ya kuingia ya sajili, hazina na lebo ya kipekee.
Kutoka `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry huandaa kila toleo lililosajiliwa kiotomatiki. Hiari ya [Bicep ya sajili](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
huunda tu ACR na kikundi cha rasilimali; haisanidi Foundry wala kugawa majukumu ya sajili.

### 3. Anzisha Backend ya ChatKit

Katika **dirisha jipya la terminal kwenye mzizi wa hazina**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Seva hupakia `../.env`. Tembelea `http://127.0.0.1:8001/health` ili kuangalia utayari wa ndani
bila kuiita Foundry. Hutumia utambulisho wako wa msanidi na toleo chaguomsingi la wakala aliyetajwa
unapotuma ujumbe. ChatKit huhifadhi nakala yake ya ndani ya mazungumzo katika SQLite na kutuma ujumbe wa hivi karibuni
pamoja na kila zamu.

### 4. Anzisha Kiolesura cha Mbele cha ChatKit

Katika **dirisha jingine jipya la terminal kwenye mzizi wa hazina**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Fungua `http://localhost:3000`. Vite hutuma maombi ya wakala kupitia proksi `/chatkit` kwenda `127.0.0.1:8001`; ukibadilisha
bandari ya backend, weka `BACKEND_URL` unapoanzisha Vite. Seva zote mbili ni **mifano ya ndani ya mtumiaji mmoja**.
Backend hupokea `/chatkit` maombi kutoka kwenye asili halisi ya kivinjari pekee
`http://localhost:3000` yenye aina ya maudhui ya `application/json` . Maombi yasiyo na Origin,
`null`, au yenye Origin tofauti hukataliwa, ikiwemo miito ya API ya mstari wa amri isiyo na asili.
Ukaguzi huu wa maombi ya kivinjari si uthibitishaji.
Usiweke proksi au backend wazi kwa watumiaji wengine. Mfumo wa uzalishaji unahitaji uthibitishaji, muktadha wa hifadhi maalum kwa mtumiaji,
ruta ya asili hiyo hiyo, na `/chatkit` iliyosajiliwa `VITE_CHATKIT_API_DOMAIN_KEY`
wakati wa kujenga kiolesura cha mbele. Kivinjari pia kinahitaji kufikia CDN ya OpenAI ChatKit.

### 5. Jaribu Programu

Fungua `http://localhost:3000` kwenye kivinjari chako na ujaribu maswali haya:

**Kutafuta Wafanyakazi:**
- "Mimi ni mgeni hapa! Je, kuna mtu aliyewahi kufanya kazi Microsoft?"
- "Nani ana uzoefu na Azure Functions?"

**Nyenzo za Kujifunza:**
- "Niandalie njia ya kujifunza Kubernetes"
- "Nifuatilie vyeti gani kwa usanifu wa wingu?"

**Msaada wa Usimbaji:**
- "Nisaidie kuandika msimbo wa Python wa kuunganisha kwenye CosmosDB"
- "Nionyeshe jinsi ya kuunda Azure Function"

**Maswali yanayohusisha zana mbili:**
- "Naanza kazi kama mhandisi wa wingu. Ni nani ninayepaswa kuwasiliana naye, na ninapaswa kujifunza nini?"

## Muundo wa Mradi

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

## Wakala na Zana Zake

Wakala anayopangishwa ni **wakala mmoja** (`DevOnboardingAgent`, aliyefafanuliwa katika `hosted-agent/main.py`) anayoshughulikia nyanja tatu za kuwakaribisha wafanyakazi wapya. Badala ya kuratibu mawakala wasaidizi tofauti, hutoa kila uwezo kama zana (au hutegemea modeli moja kwa moja):

| Uwezo | Jinsi unavyoshughulikiwa | Zana |
|-----------|------------------|------|
| **Kutafuta wafanyakazi na miunganisho** | File Search inayopangishwa na Foundry kwenye hifadhi ya vekta ya saraka ya wafanyakazi | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Kujifunza na mafunzo** | Seva ya Microsoft Learn MCP (zana ya MCP inayopangishwa) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Usaidizi wa usimbaji** | Hushughulikiwa na `gpt-5.1` modeli moja kwa moja — hakuna zana ya nje | — |

Wakala huundwa kwa kutumia `Agent(client=client, ...)` na hutolewa kwenye bandari ya 8088 kwa kutumia
`ResponsesHostServer(agent).run()`. Adapta ya mwenyeji hushughulikia historia ya Responses; modeli ya ndani
mteja haihifadhi nakala nyingine ya mazungumzo.

> **Dokezo la usanifu.** Rasimu za awali za somo hili zilitumia mtiririko wa kazi wa `HandoffBuilder` mawakala wengi (Upangaji → wataalamu). Wakala uliotolewa ni wakala mmoja anayetumia zana, ambaye ni rahisi zaidi kusambaza na kuelewa kwa maswali na majibu ya kuwakaribisha watumiaji. Kwa mfano wa uratibu na uhamishaji kati ya mawakala wengi, angalia Somo la 2 na Somo la 3.

## Jaribio la Awali la Wakala Anayopangishwa (Kizuizi cha CI)

Kusambaza wakala anayopangishwa kwa "mafanikio" kunathibitisha tu kuwa safu ya udhibiti imekubali
ufafanuzi — hakuthibitishi **kwamba** wakala anajibu kweli. Kifurushi tegemezi kisichopo,
uelekezaji mbaya wa modeli, au muunganisho uliokwisha muda unaweza kuacha wakala akionekana amefaulu lakini hajibu.

Somo hili linajumuisha **jaribio la awali** jepesi ambalo hufanya kazi kama kizuizi cha haraka na cha gharama nafuu baada ya usambazaji
. Hutumia [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action kutuma maombi ya POST yenye vidokezo kwa endpoint ya Foundry ya **Responses** na kukagua maandishi yaliyorejeshwa. Hugundua usambazaji ulioharibika, hitilafu za uthibitishaji,
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
mabadiliko ya prompt ya mfumo na matatizo ya kuunganisha mazungumzo ndani ya sekunde chache.
—

> Majaribio ya awali **si** mbadala wa tathmini kamili katika
> [Somo la 3](../lesson-3-agent-evals/README.md) — ni nyongeza yake. Majaribio ya awali hujibu swali la
> je, *"wakala anafikika, anajibu na kufuata matarajio ya msingi ya prompt?"*;
> ilhali tathmini hujibu swali la *"jibu ni zuri kwa kiwango gani?"*. Endesha kizuizi hiki cha gharama nafuu kwa kila usambazaji.

### Kinachojaribiwa

Katalogi iko kwenye [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
na hujaribu nyanja tatu za wakala pamoja na kufuata prompt na kuunganisha mazungumzo ya zamu nyingi:

| Jaribio | Kinachothibitishwa |
|------|------------------|
| `reachability` | Wakala hujibu kwa maandishi yasiyo tupu na yanayohusiana na mada |
| `employee-search` | Nyanja ya kutafuta faili hurejesha `200` (jibu linalotegemea data) |
| `learning-path` | Nyanja ya kujifunza hutaja mada na kutoa jibu la aina ya njia ya kujifunza |
| `coding-assistance` | Nyanja ya usimbaji hurejesha jibu la Python lenye muundo wa msimbo |
| `prompt-adherence-offtopic` | Jibu halitumii maneno mahususi ya mapishi ya keki; huu ni wakilishi tu, si tathmini ya ubora |
| `threading-turn-1/2` | Hali ya mazungumzo huhifadhiwa kati ya zamu kupitia `previous_response_id` |

### Kuiendesha katika CI

Mtiririko wa kazi wa [uthibitishaji wa kozi ya Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
hukagua tabia ya Python, miundo ya kiolesura cha mbele, vifurushi vya usambazaji na nyaraka bila akaunti ya Azure. Angalia
Angalia [Kuthibitisha mifano](../README.md#validate-the-samples) kwa amri za ndani.
Jaribio la awali linalounganishwa na Azure ni tofauti: katika Actions, chagua **Uthibitishaji wa kozi ya Foundry → Run
workflow** kwenye `main`, chagua `hosted` na uelekeze kwenye wakala uliopo. Hutuma vidokezo vinavyotozwa;
halisambazi rasilimali.

Sanidi hizi **vigezo** na **siri** za hazina kwa kazi ya jaribio la awali:

| Aina | Jina | Thamani |
|------|------|-------|
| Kigezo | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Kigezo | `HOSTED_AGENT_NAME` | Jina la wakala aliyesambazwa (kwa mfano `dev-onboarding` — lazima lilingane na usambazaji wako) |
| Siri | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Utambulisho wa shirikisho wa OIDC kwa `azure/login` |

Utambulisho wa runner unahitaji jukumu la **Foundry User** katika **wigo wa mradi wa Foundry** kwa ajili ya shughuli za Responses na mazungumzo za
mfano huu. Jukumu hili hapo awali liliitwa **Azure AI User**;
kitambulisho chake cha jukumu hakijabadilika. Tumia kitambulisho cha jukumu wakati wa mabadiliko ya jina:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Kuiendesha ndani ya kompyuta yako

Unaweza kuendesha katalogi hiyo hiyo kabla ya kusukuma mabadiliko. Pata tokeni ya data-plane yenye wigo wa
`https://ai.azure.com/` na uelekeze runner kwenye usambazaji wako:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Misimbo ya kutoka: `0` zote zimefaulu, `1` madai yameshindwa, `2` hitilafu ya runner (katalogi isiyo sahihi / tokeni).

## Kilichothibitishwa

Ilikaguliwa tarehe 10 Desemba 2026 dhidi ya mradi wa majaribio wa Microsoft Foundry wenye usambazaji wa `gpt-5.1` .

| Hatua | Matokeo |
|------|--------|
| `setup_vector_store.py` husubiri uorodheshaji ukamilike, kisha wakala hujibu maswali kuhusu saraka ya wafanyakazi | Endesha moja kwa moja |
| Uendeshaji wa wakala anayopangishwa ndani ya kompyuta: jibu la saraka lenye ushahidi na jibu la usimbaji | Endesha moja kwa moja |
| Usambazaji wa msimbo wa chanzo wa Chaguo A, `show`, `doctor`, miito miwili ndani ya kipindi kimoja inayokumbuka zamu ya kwanza | Endesha moja kwa moja kwa kutumia toleo la awali la kiendelezi cha `azure.ai.agents` extension (beta.22) na tena kwa kutumia `azd` 1.40.2 na `azure.ai.agents` 1.3.1 |
| Majaribio ya awali katika `hosted-agent/tests/smoke-tests.json` dhidi ya wakala aliyesambazwa | Jaribio la kwanza lilifaulu 6 kati ya 7 kwa sababu wakala alijibu ombi lisilohusiana na mada. Maagizo ya upeo katika `main.py` yalibana zaidi, na kurudia jaribio kulifaulu 7 kati ya 7 katika mifumo yote miwili ya zana |
| Backend ya ChatKit dhidi ya wakala uliowekwa kwenye mazingira ya uzalishaji: jibu lililotiririshwa, na kurejesha mazungumzo baada ya kuwasha upya | Iendeshe moja kwa moja kwa kutumia tu toleo la awali la kiendelezi. Kiolesura cha mbele kilijengwa, lakini hakikuendeshwa kupitia kivinjari |
| `azd ai agent delete --force` | Iendeshe moja kwa moja; wakala na matoleo yake yaliondolewa |
| Majaribio ya nje ya mtandao (`hosted-agent` 2, `chatkit-server` 4), ujenzi wa kontena na `/readiness` uchunguzi | Majaribio na ujenzi wa kontena hufaulu ndani ya mashine; `/readiness` hurejesha HTTP 200 na ukaguzi wa afya wa Docker hufaulu. Haya yamewekwa kama ukaguzi wa CI wa pull request; mtiririko wa kazi ulioandikwa upya bado haujaendeshwa kwenye GitHub |

**Haijaendeshwa:** Chaguo B (`deploy.py` kusukuma picha kwenye sajili yako mwenyewe na kusajili picha hiyo), pamoja na
kazi ya majaribio ya haraka ya GitHub Actions inayoendeshwa mwenyewe, na ujenzi wa kontena wa CI unaoendeshwa na GitHub.

## Utatuzi wa matatizo

### Wakala hajibu
- Thibitisha kuwa wakala mwenyeji amewekwa na anaendesha katika Microsoft Foundry
- Hakikisha kuwa `HOSTED_AGENT_NAME` inalingana na utumaji wako na kwamba toleo **linatumika**

### Hitilafu za hifadhi ya vekta
- Hakikisha kuwa `VECTOR_STORE_ID` imewekwa kwa usahihi
- Thibitisha kuwa hifadhi ya vekta ina data ya wafanyakazi

### Hitilafu za uthibitishaji
- Endesha `az login` ili kuonyesha upya vitambulisho
- Hakikisha una ufikiaji wa mradi wa Microsoft Foundry

## Rasilimali

- [Mawakala wenyeji wa Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Mifano ya OpenAI ChatKit inayopangishwa na mtumiaji mwenyewe](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Kitendo cha GitHub cha Jaribio la AI](https://github.com/marketplace/actions/ai-smoke-test)
- [Jaribu Mawakala wa Microsoft Foundry kwa kutumia GitHub Actions (makala ya blogu)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Muhtasari wa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mawakala wa prompt katika Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Tumia mfumo wa Microsoft Copilot pamoja na mawakala wa prompt (hakikisho)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tangazo la mfumo wa Microsoft Copilot na ustahimilivu wa mawakala wenyeji](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mawakala wanaotumia mfumo wa Microsoft Copilot katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Linganisha mawakala wa declarative na wa injini maalum kwa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Muunganisho wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Udhibiti wa ufikiaji unaotegemea jukumu katika Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Hatua zinazofuata

Kwa **wakala maalum wa majaribio**, endesha `azd ai agent show --output json` katika nakala iliyotayarishwa
na uthibitishe jina kabla ya kuiendesha `azd ai agent delete --force`. Hii hufuta **matoleo yote**
na kusitisha vipindi vya wakala. Ondoa mazungumzo yoyote ya majaribio, hifadhi ya
vekta ya saraka ya wafanyakazi **na faili yake ya chanzo iliyopakiwa kando** ikiwa tu uliviumba kwa ajili ya zoezi hili.
Ondoa picha zozote ulizounda. Futa kikundi maalum cha rasilimali cha maabara
tu baada ya kuthibitisha kuwa hakina miradi, miundo au data inayotumiwa kwa pamoja. Simamisha seva za
ndani na ufute `chatkit-server/chatkit_onboarding.db` ikiwa huhitaji tena nakala yake ya mazungumzo.

Wakala wako unaendeshwa kwenye miundombinu inayosimamiwa na Microsoft. Ili kuutumia katika mazingira ya uzalishaji ya biashara —
kudhibiti mahali data yake inapohifadhiwa ((uhuru wa data, mitandao binafsi, Azure yako mwenyewe
Cosmos DB / Storage / AI Search) na kusimamia zana zake — endelea kwenye
**[Somo la 5: Mawakala Wenyeji wa Mazingira ya Uzalishaji](../lesson-5-hosted-agents-production/README.md)**, ambalo
linaeleza tofauti muhimu kati ya **Mawakala Wenyeji** na **Mazingira ya Uwezo**.

Baada ya wakala kuwekwa, unaweza pia [kuuendesha kwa ratiba ukitumia routines](../lesson-10-routines/README.md)
(hakikisho) na [kuufuatilia katika mazingira ya uzalishaji](../lesson-12-production-monitoring/README.md).
Ili kuweka mabadiliko chini ya masharti ya majaribio ya haraka na tathmini, kisha kupeleka toleo lililojaribiwa, angalia
[Somo la 13: CI/CD kwa Mawakala](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->