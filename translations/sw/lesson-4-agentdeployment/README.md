# Somo la 4: Utekelezaji wa Agent kwa Microsoft Foundry Hosted Agents + ChatKit

Somo hili linaonyesha jinsi ya kupeleka agent inayotumia zana kwenye Microsoft Foundry kama hosted agent na kuunda frontend inayotumia ChatKit ili kuwasiliana nayo.

## Muundo

Hosted agent ni **agent moja `DevOnboardingAgent`** (inayoendeshwa kwenye `gpt-5.1`) ambayo hujibu maswali ya kuwajulisha wasanidi wapya kwa kutumia zana mbili zilizopangishwa: zana ya **File Search** kwenye hifadhi ya vekta ya saraka ya wafanyakazi, na zana ya **Microsoft Learn MCP** . Frontend ya React ya ChatKit huwasiliana na backend ya FastAPI, ambayo huiita agent kupitia Foundry **Responses API**.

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

1. **Mradi wa Microsoft Foundry** katika eneo linalotumia hosted agents na zana unazotumia
   (North Central US ndilo eneo linalotumika katika mfano wa kozi; angalia [upatikanaji wa sasa](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** iliyoidhinishwa (`az login`)
3. **Azure Developer CLI** (`azd`) pamoja na kiendelezi cha Microsoft Foundry kwa ajili ya uwekaji unaopendekezwa
4. **Python 3.13** kwa mazingira ya uendeshaji yaliyopangishwa (ChatKit pia hutumia Python 3.12), na **Node.js 22.12+** kwa Vite
5. Utekelezaji wa `gpt-5.1` na hifadhi ya vekta ya saraka ya wafanyakazi **katika mradi huo huo**. Tumia [script ya usanidi wa hifadhi ya vekta ya kozi](../../../setup_vector_store.py) ikihitajika.
6. Jukumu la **Foundry Project Manager** ili kupeleka, pamoja na ufikiaji unaofaa wa modeli na zana kwa utambulisho wa agent. Tazama [ruhusa za hosted agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Anza Haraka

> **Kwa nini hosted agent?** Prompt agent huruhusu Foundry kuendesha usanidi wa modeli, maagizo
> na zana zinazotumika; hosted agent huendesha msimbo na mfumo wako mwenyewe.
> Kozi hii inadumisha umiliki wa uratibu wa Microsoft Agent Framework, vitegemezi na makabidhiano ya baadaye
> huku Foundry ikisimamia upangishaji.
> Uwekaji ulio hapa chini huanza na agent moja ya kuwajulisha wafanyakazi wapya inayotumia zana, si mtiririko kamili wa kazi wa ma-agent wengi
> kutoka Somo la 2–3.
> Pitia tena [Kuchagua aina ya agent katika Somo la 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> kabla ya kuchagua mazingira ya uendeshaji kwa hali yako mwenyewe.

### 1. Sanidi Vigezo vya Mazingira

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Peleka Hosted Agent

**Chaguo A: Peleka msimbo chanzo kwa kutumia `azd` (inapendekezwa; hakuna Docker wala sajili inayohitajika).** Anza katika
`lesson-4-agentdeployment`. Manifest hutumia mradi na modeli iliyopo; usitengeneze
mradi mpya kwa ajili tu ya kuendesha mfano huu. Kwa kutumia `azd` 1.40.2 na `azure.ai.agents` 1.3.1
kiendelezi, scaffold ya Python isiyoingiliana huweka utekelezaji wa msimbo kama chaguo-msingi. Hapa kiolezo
tayari kimeichagua: `codeConfiguration` hubainisha Python 3.13 na `main.py`. `azd deploy` hupakia
msimbo chanzo kwa ajili ya ujenzi wa mbali; haifanyi **hivyo** kwa Dockerfile iliyo karibu nayo. Huduma ya
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) haijumuishi mazingira halisi ya Python, `.env` faili za
na vipengee vingine vya ndani kwenye upakiaji. Uwekaji na miito inaweza kutozwa.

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

Tumia saraka lengwa mpya kwa ajili ya `init`; endesha amri za baadaye `azd` na ufanye mabadiliko ya agent katika nakala hiyo
iliyoanzishwa. Tumia kitambulisho cha rasilimali cha mradi **kwa** , si `--project-id`mwisho wake wa API wa HTTPS.
Uwekaji husoma `azd` mazingira, **si** somo lako `.env`. Foundry huingiza `FOUNDRY_PROJECT_ENDPOINT`;
manifest hutoa thamani za modeli na hifadhi ya vekta. Subiri hadi toleo lako lionyeshe hali ya
**active**, kisha weka `HOSTED_AGENT_NAME` katika somo `.env` kuwa **jina la agent iliyowekwa**
kutoka `show`. Kutumia tena jina la agent ya mtu mwingine kutaunda toleo la agent yake.
Ili kukagua mwisho wa huduma, faili za kipindi na kumbukumbu, tazama [Kuendesha hosted
agent iliyowekwa](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Tazama [upangishaji kwa Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Chaguo B: Sajili kontena lako la Linux.** Tumia sajili iliyopo. Unahitaji ruhusa ya kusukuma picha
na utambulisho unaosimamiwa wa mradi wa Foundry unahitaji **AcrPull** (au jukumu la **Container Registry Repository
Reader** kwenye sajili iliyowezeshwa kwa ABAC). Tazama [mahitaji na ruhusa za kontena](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Weka `IMAGE_URI` katika somo `.env` kuwa seva ya kuingia ya sajili, hifadhi na lebo ya kipekee.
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

Foundry huandaa kila toleo lililosajiliwa kiotomatiki. Bicep ya hiari ya [sajili](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
huunda ACR na kikundi cha rasilimali pekee; haisanidi Foundry wala kukabidhi majukumu ya sajili.

### 3. Anzisha Backend ya ChatKit

Katika **terminal mpya kwenye mzizi wa hazina**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Seva hupakia `../.env`. Tembelea `http://127.0.0.1:8001/health` ili kukagua utayari wa ndani
bila kuita Foundry. Inatumia utambulisho wako wa msanidi na toleo chaguomsingi la agent iliyotajwa
unapotuma ujumbe. ChatKit huhifadhi nakala yake ya mazungumzo ya ndani katika SQLite na kutuma ujumbe wa hivi karibuni
kwa kila zamu.

### 4. Anzisha Frontend ya ChatKit

Katika **terminal nyingine mpya kwenye mzizi wa hazina**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Fungua `http://localhost:3000`. Vite hutuma maombi kupitia proksi `/chatkit` kwenda `127.0.0.1:8001`; ukibadilisha
mlango wa backend, weka `BACKEND_URL` unapoanzisha Vite. Seva zote mbili ni **maonyesho ya ndani ya mtumiaji mmoja**.
Usiweke proksi au backend wazi kwa watumiaji wengine. Mfumo wa uzalishaji unahitaji uthibitishaji, muktadha wa hifadhi unaomhusu mtumiaji
mmoja, njia ya `/chatkit` asili moja, na `VITE_CHATKIT_API_DOMAIN_KEY`
ya umma iliyosajiliwa wakati wa ujenzi wa frontend. Kivinjari pia kinahitaji ufikiaji wa CDN ya OpenAI ChatKit.

### 5. Jaribu Programu

Fungua `http://localhost:3000` kwenye kivinjari chako na ujaribu maswali haya:

**Utafutaji wa Wafanyakazi:**
- "Mimi ni mgeni hapa! Je, kuna mtu yeyote aliyefanya kazi Microsoft?"
- "Nani ana uzoefu na Azure Functions?"

**Rasilimali za Kujifunza:**
- "Nipangie njia ya kujifunza Kubernetes"
- "Nipaswa kufuata vyeti gani kwa usanifu wa cloud?"

**Msaada wa Usimbaji:**
- "Nisaidie kuandika msimbo wa Python wa kuunganisha kwenye CosmosDB"
- "Nionyeshe jinsi ya kuunda Azure Function"

**Maswali yanayohusisha zana mbili:**
- "Ninaanza kazi kama mhandisi wa cloud. Nipaswa kuwasiliana na nani na kujifunza nini?"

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

## Agent na Zana Zake

Hosted agent ni **agent moja** (`DevOnboardingAgent`, iliyofafanuliwa katika `hosted-agent/main.py`) inayoshughulikia maeneo matatu ya kuwajulisha wafanyakazi wapya. Badala ya kuratibu ma-agent wasaidizi tofauti, inaweka kila uwezo kama zana (au hutegemea modeli moja kwa moja):

| Uwezo | Jinsi unavyoshughulikiwa | Zana |
|-----------|------------------|------|
| **Utafutaji wa wafanyakazi na miunganisho** | File Search iliyopangishwa na Foundry kwenye hifadhi ya vekta ya saraka ya wafanyakazi | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Kujifunza na mafunzo** | Seva ya Microsoft Learn MCP (zana ya MCP iliyopangishwa) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Msaada wa usimbaji** | Hushughulikiwa na `gpt-5.1` modeli moja kwa moja — hakuna zana ya nje | — |

Agent huundwa kwa kutumia `Agent(client=client, ...)` na hutolewa kwenye mlango 8088 kwa kutumia
`ResponsesHostServer(agent).run()`. Kiunganishi cha host hushughulikia historia ya Responses; modeli ya ndani
haihifadhi pia nakala ya ziada ya mazungumzo.

> **Dokezo la usanifu.** Rasimu za awali za somo hili zilitumia mtiririko wa kazi wa `HandoffBuilder` ma-agent wengi (Triage → ma-agent bingwa). Agent iliyotolewa ni agent moja inayotumia zana, ambayo ni rahisi zaidi kupeleka na kuelewa kwa maswali na majibu ya kuwajulisha wafanyakazi wapya. Kwa mfano wa uratibu na makabidhiano ya ma-agent wengi, tazama Somo la 2 na Somo la 3.

## Jaribio la Haraka la Hosted Agent (Kigezo cha CI)

Kuweka hosted agent na kufanikiwa" kunathibitisha tu kwamba control plane ilikubali
ufafanuzi — hakuthibitishi **kwamba** agent inajibu kweli. Kifurushi tegemezi kinachokosekana,
uelekezaji mbaya wa modeli, au muunganisho ulioisha muda wake unaweza kuacha agent ikiwa na hali ya kijani lakini kimya.

Somo hili linajumuisha **jaribio la haraka** jepesi linalofanya kazi kama kigezo cha haraka na cha gharama nafuu baada ya uwekaji
. Linatumia [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action kutuma POST ya vidokezo kwa **Responses** mwisho wa huduma wa Foundry
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
na kuthibitisha maandishi yaliyorejeshwa. Hugundua uwekaji ulioharibika, matatizo ya uthibitishaji,
mkengeuko wa prompt ya mfumo, na hitilafu za threading kwa sekunde chache.

> Majaribio ya haraka **si** mbadala wa tathmini kamili katika
> [Somo la 3](../lesson-3-agent-evals/README.md) — ni nyongeza. Majaribio ya haraka
> hujibu swali *"je, agent inafikika, inajibu na inafuata matarajio ya msingi ya prompt?"*;
> tathmini hujibu swali *"jibu ni zuri kiasi gani?"*. Endesha kigezo cha gharama nafuu kwa kila uwekaji.

### Kinachojaribiwa

Katalogi iko katika [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
na hujaribu maeneo matatu ya agent pamoja na ufuataji wa prompt na threading ya zamu nyingi:

| Jaribio | Linachothibitisha |
|------|------------------|
| `reachability` | Agent inajibu kwa maandishi yasiyo tupu na yanayohusu mada |
| `employee-search` | Eneo la utafutaji wa faili hutoa jibu zuri la `200` (jibu hutegemea data) |
| `learning-path` | Eneo la kujifunza hurudia mada na kutoa jibu lenye muundo wa njia |
| `coding-assistance` | Eneo la usimbaji hutoa jibu la Python lenye muundo wa msimbo |
| `prompt-adherence-offtopic` | Jibu halitumii maneno mahususi ya mapishi ya keki; hiki ni kipimo mbadala, si tathmini ya ubora |
| `threading-turn-1/2` | Hali ya mazungumzo hudumishwa kati ya zamu kupitia `previous_response_id` |

### Iendeshe katika CI

Mtiririko wa kazi wa [uthibitishaji wa kozi ya Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
hukagua tabia ya Python, miundo ya frontend, vifurushi vya uwekaji na nyaraka bila
akaunti ya Azure. Tazama [Kuthibitisha sampuli](../README.md#validate-the-samples) kwa amri za ndani.
Jaribio la haraka linalounganishwa na Azure ni tofauti: katika Actions, chagua **Foundry course validation → Run
workflow** kwenye `main`, chagua `hosted` na uelekeze kwenye agent iliyopo. Hutuma vidokezo vinavyotozwa;
halipeleki rasilimali.

Sanidi **vigezo** vya hazina hivi na **siri** kwa kazi ya jaribio la haraka:

| Aina | Jina | Thamani |
|------|------|-------|
| Kigezo | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Kigezo | `HOSTED_AGENT_NAME` | Jina la agent iliyowekwa (kwa mfano, `dev-onboarding` — lazima lilingane na uwekaji wako) |
| Siri | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Utambulisho wa OIDC uliounganishwa kwa `azure/login` |

Utambulisho wa runner unahitaji jukumu la **Foundry User** katika **wigo wa mradi wa Foundry** kwa shughuli za
Responses na mazungumzo za sampuli hii. Jukumu hili hapo awali liliitwa **Azure AI User**;
kitambulisho chake cha jukumu hakijabadilika. Tumia kitambulisho cha jukumu wakati wa mabadiliko ya jina:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Iendeshe ndani ya kompyuta yako

Unaweza kuendesha katalogi hiyo hiyo kabla ya kusukuma mabadiliko. Pata tokeni ya data-plane yenye upeo wa
`https://ai.azure.com/` na uelekeze runner kwenye uwekaji wako:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Misimbo ya kutoka: `0` zote zimefaulu, `1` uthibitishaji mmoja umeshindwa, `2` hitilafu ya runner (katalogi isiyo sahihi / tokeni).

## Kinachothibitishwa

Imekaguliwa tarehe 10 Desemba 2026 dhidi ya mradi wa Microsoft Foundry wa muda mfupi wenye uwekaji wa `gpt-5.1` .

| Hatua | Matokeo |
|------|--------|
| `setup_vector_store.py` husubiri uorodheshaji, kisha agent hujibu maswali kuhusu saraka ya wafanyakazi | Endesha moja kwa moja |
| Hosted agent ikitekelezwa ndani ya kompyuta: jibu la saraka lenye ushahidi na jibu la usimbaji | Endesha moja kwa moja |
| Uwekaji wa msimbo chanzo wa Chaguo A, `show`, `doctor`, miito miwili katika kipindi kimoja inayokumbuka zamu ya kwanza | Endesha moja kwa moja kwa muundo wa awali wa `azure.ai.agents` kiendelezi (beta.22) na tena kwa kutumia `azd` 1.40.2 na `azure.ai.agents` 1.3.1 |
| Mifano ya jaribio la haraka katika `hosted-agent/tests/smoke-tests.json` dhidi ya agent iliyowekwa | Jaribio la kwanza lilifaulu 6 kati ya 7 kwa sababu agent ilijibu ombi lisilohusiana na mada. Maagizo ya upeo katika `main.py` yaliimarishwa, kisha jaribio la marudio likafaulu 7 kati ya 7, kwenye minyororo yote miwili ya zana |
| Backend ya ChatKit dhidi ya agent iliyowekwa: jibu lililotiririshwa, kurejesha mazungumzo baada ya kuwasha upya | Endesha moja kwa moja kwa muundo wa awali wa kiendelezi pekee. Frontend iliundwa, lakini haikuendeshwa kupitia kivinjari |
| `azd ai agent delete --force` | Endesha moja kwa moja; agent na matoleo yake yaliondolewa |
| Majaribio ya nje ya mtandao (`hosted-agent` 2, `chatkit-server` 4), ujenzi wa kontena na `/readiness` ukaguzi | Majaribio na ujenzi wa kontena hufaulu kwenye kompyuta ya ndani; `/readiness` hurejesha HTTP 200 na ukaguzi wa afya wa Docker hufaulu. Haya yamewekwa kama ukaguzi wa CI wa maombi ya kuvuta; mtiririko wa kazi ulioandikwa upya bado haujaendeshwa kwenye GitHub |

**Haijaendeshwa:** Chaguo B (`deploy.py` kusukuma kwenye sajili yako mwenyewe na kusajili picha ya kontena), pamoja na
kazi ya majaribio ya mikono ya GitHub Actions na ujenzi wa kontena wa CI unaopangishwa na GitHub.

## Utatuzi wa matatizo

### Wakala hajibu
- Thibitisha kuwa wakala anayepangishwa amesambazwa na anaendeshwa katika Microsoft Foundry
- Hakikisha kuwa `HOSTED_AGENT_NAME` inalingana na usanidi wako na kwamba toleo la uzinduzi ni **amilifu**

### Hitilafu za hifadhi ya vekta
- Hakikisha kuwa `VECTOR_STORE_ID` imewekwa kwa usahihi
- Thibitisha kuwa hifadhi ya vekta ina data ya wafanyakazi

### Hitilafu za uthibitishaji
- Endesha `az login` ili kufanya upya vitambulisho
- Hakikisha kuwa una ufikiaji wa mradi wa Microsoft Foundry

## Nyenzo

- [Mawakala wanaopangishwa wa Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Mifano ya OpenAI ChatKit inayojipangisha](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Kitendo cha GitHub cha Jaribio la AI Smoke](https://github.com/marketplace/actions/ai-smoke-test)
- [Jaribu mawakala wa Microsoft Foundry kwa GitHub Actions (makala)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Muhtasari wa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mawakala wa prompt katika Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Tumia Microsoft Copilot harness pamoja na mawakala wa prompt (hakikisho)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tangazo la Microsoft Copilot harness na ustahimilivu wa mawakala wanaopangishwa](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mawakala wanaotumia Microsoft Copilot harness katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Linganisha mawakala wa declarative na wa injini maalum wa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Muunganisho wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Udhibiti wa ufikiaji unaotegemea majukumu katika Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Hatua zinazofuata

Kwa ajili ya **wakala maalum wa majaribio**, endesha `azd ai agent show --output json` katika nakala iliyoanzishwa
na uthibitishe jina kabla ya kuiendesha `azd ai agent delete --force`. Hii inafuta **matoleo yote**
na kusitisha vipindi vya wakala. Ondoa mazungumzo yoyote ya majaribio, hifadhi ya saraka ya wafanyakazi
ya vekta **na faili yake ya chanzo iliyopakiwa kando** ikiwa tu uliviumba kwa ajili ya zoezi hili.
Ondoa picha zozote ulizounda. Futa kikundi maalum cha rasilimali cha maabara
tu baada ya kuthibitisha kuwa hakina miradi, miundo au data inayotumiwa kwa pamoja. Simamisha
seva za ndani na ufute `chatkit-server/chatkit_onboarding.db` ikiwa huhitaji tena nakala yake ya mazungumzo.

Wakala wako huendeshwa kwenye miundombinu inayosimamiwa na Microsoft. Ili kuutumia katika mazingira ya uzalishaji ya biashara kubwa —
kudhibiti mahali data yake inahifadhiwa (uhuru wa data, mitandao ya faragha, kutumia Azure yako mwenyewe
Cosmos DB / Storage / AI Search) na kusimamia zana zake — endelea kwenye
**[Somo la 5: Mawakala Waliopangishwa wa Uzalishaji](../lesson-5-hosted-agents-production/README.md)**, ambalo
linaeleza tofauti muhimu kati ya **Hosted Agents** na **Capability Hosts**.

Baada ya wakala kusambazwa, unaweza pia [kuuendesha kwa ratiba ukitumia taratibu](../lesson-10-routines/README.md)
(hakikisho) na [kuufuatilia katika mazingira ya uzalishaji](../lesson-12-production-monitoring/README.md).
Ili kudhibiti mabadiliko kwa kutumia majaribio ya smoke na tathmini, kisha kupeleka toleo lililojaribiwa, angalia
[Somo la 13: CI/CD kwa Mawakala](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->