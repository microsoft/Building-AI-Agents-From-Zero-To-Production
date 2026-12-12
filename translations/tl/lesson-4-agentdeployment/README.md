# Aralin 4: Pag-deploy ng Agent gamit ang Microsoft Foundry Hosted Agents + ChatKit

Ipinapakita sa araling ito kung paano mag-deploy ng agent na gumagamit ng mga tool sa Microsoft Foundry bilang hosted agent, at gumawa ng frontend na nakabatay sa ChatKit upang makipag-ugnayan dito.

## Arkitektura

Ang hosted agent ay isang **iisang `DevOnboardingAgent`** (tumatakbo sa `gpt-5.1`) na sumasagot sa mga tanong tungkol sa onboarding ng developer gamit ang dalawang naka-host na tool: ang **File Search** na **Microsoft Learn MCP** tool. Nakikipag-ugnayan ang frontend na ChatKit React sa backend na FastAPI, na tumatawag sa agent sa pamamagitan ng Foundry **Responses API**.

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

## Mga Kinakailangan

1. **proyekto sa Microsoft Foundry** sa isang rehiyong sumusuporta sa hosted agents at sa mga tool na gagamitin mo
   (Halimbawa ng kurso ang North Central US; tingnan ang [kasalukuyang availability](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** na-authenticate (`az login`)
3. **Azure Developer CLI** (`azd`) kasama ang extension ng Microsoft Foundry para sa inirerekomendang pag-deploy
4. **Python 3.13** para sa hosted runtime (Sinusuportahan din ng ChatKit ang Python 3.12), at **Node.js 22.12+** para sa Vite
5. Isang `gpt-5.1` deployment at isang vector store ng direktoryo ng empleyado **sa parehong proyekto**. Gamitin ang [script ng pag-setup ng vector store ng kurso](../../../setup_vector_store.py) kung kinakailangan.
6. Ang **tungkulin ng Foundry Project Manager** para mag-deploy, at naaangkop na access sa modelo at mga tool para sa pagkakakilanlan ng agent. Tingnan ang [mga pahintulot ng hosted agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Mabilis na Pagsisimula

> **Bakit hosted agent?** Hinahayaan ng prompt agent ang Foundry na magpatakbo ng configuration ng modelo, mga tagubilin
> at mga sinusuportahang tool; pinapatakbo naman ng hosted agent ang sarili mong code at framework.
> Sa kursong ito, nananatili sa iyo ang pamamahala sa orchestration ng Microsoft Agent Framework, mga dependency at mga susunod na
> handoff, habang Foundry ang namamahala sa hosting.
> Nagsisimula sa ibaba ang deployment sa iisang onboarding agent na gumagamit ng tool, hindi sa buong multi-agent
> workflow mula sa Mga Aralin 2–3.
> Balikan ang [Pagpili ng uri ng agent sa Aralin 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> bago pumili ng runtime para sa sarili mong sitwasyon.

### 1. I-set Up ang mga Variable ng Environment

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. I-deploy ang Hosted Agent

**Opsyon A: I-deploy ang source gamit ang `azd` (inirerekomenda; hindi kailangan ng Docker o registry).** Magsimula sa
`lesson-4-agentdeployment`. Ginagamit ng manifest ang kasalukuyang proyekto at modelo; huwag maglaan ng
bagong proyekto para lang patakbuhin ang sample na ito. Gamit ang `azd` 1.40.2 at ang `azure.ai.agents` 1.3.1
extension, default sa code deployment ang isang non-interactive na Python scaffold. Naka-select na ito sa template:
tumutukoy sa Python 3.13 at `codeConfiguration` nag-a-upload `main.py`. `azd deploy` ng source para sa remote build; hindi nito
ginagawa ang **hindi** katabing Dockerfile. Hindi isinasama ng
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) ang virtual environment, `.env` mga file at
iba pang lokal na artifact sa pag-upload. Maaaring magkaroon ng singil ang mga deployment at invocation.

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

Gumamit ng bagong target na direktoryo para sa `init`; patakbuhin ang mga susunod na `azd` command at gumawa ng mga pagbabago sa agent sa kopyang iyon na
na-initialize. Gamitin ang resource ID ng proyekto **resource ID** para sa `--project-id`, hindi ang HTTPS API endpoint nito.
Binabasa ng deployment ang `azd` environment, **hindi** ang aralin mo `.env`. Ini-inject ng Foundry ang mga value ng modelo at vector store na nasa manifest. Hintaying maiulat ng bersyon mo na `FOUNDRY_PROJECT_ENDPOINT`;
aktibo
**pagkatapos ay itakda ang**, sa aralin `HOSTED_AGENT_NAME` bilang `.env` pangalan ng naka-deploy na agent **mula sa**
. Kapag ginamit mo ulit ang pangalan ng agent ng ibang tao, gagawa ka ng bersyon ng kanilang agent. `show`Para siyasatin ang endpoint, mga session file at log, tingnan ang
Pagpapatakbo ng naka-deploy na hosted [agent
Tingnan ang](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
hosting gamit ang Agent Framework [Opsyon B: Irehistro ang sarili mong Linux container](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Gumamit ng kasalukuyang registry. Kailangan mo ng pahintulot sa pag-push.** at kailangang may
AcrPull **o** (Container Registry Repository **Reader
sa registry na naka-enable ang ABAC** . Tingnan ang)mga kinakailangan at pahintulot ng container [Itakda ang](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
sa aralin `IMAGE_URI` sa login server ng registry, repository at isang natatanging tag. `.env` Mula sa
awtomatikong naglalaan ang Foundry ng bawat rehistradong bersyon. Gumagawa lang ng ACR at resource group ang opsyonal na `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Bicep ng registry [; hindi nito kino-configure ang Foundry o itinatalaga ang mga tungkulin sa registry.](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
3. Simulan ang ChatKit Backend

### Sa isang

bagong terminal sa root ng repository **Nilo-load ng server ang**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

. Bisitahin ang `../.env`para tingnan ang kahandaan sa lokal na environment `http://127.0.0.1:8001/health` nang hindi tumatawag sa Foundry. Ginagamit nito ang pagkakakilanlan mo bilang developer at ang default na release ng pinangalanang agent
kapag nagpadala ka ng mensahe. Pinananatili ng ChatKit ang sarili nitong lokal na SQLite transcript at ipinapadala ang mga kamakailang mensahe
sa bawat pag-uusap.
4. Simulan ang ChatKit Frontend

### Sa isa pang

bagong terminal sa root ng repository **Buksan ang**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

. Ipinapasa ng Vite ang mga kahilingan sa `http://localhost:3000`sa pamamagitan ng proxy `/chatkit` ; kung babaguhin mo ang `127.0.0.1:8001`port ng backend, itakda ang
kapag sinisimulan ang Vite. Ang dalawang server ay `BACKEND_URL` lokal na demo para sa iisang user **Huwag ilantad ang proxy o backend sa ibang user. Para sa production, kailangan ng authentication, konteksto ng store na partikular sa user,**.
route na same-origin
, at rehistradong pampublikong `/chatkit` sa oras ng pagbuo ng frontend. Kailangan din ng browser ng access sa OpenAI ChatKit CDN. `VITE_CHATKIT_API_DOMAIN_KEY`
5. Subukan ang Application

### Buksan ang

sa browser mo at subukan ang mga query na ito: `http://localhost:3000` Paghahanap ng Empleyado

**“Baguhan ako rito:**
- Mayroon bang nakapagtrabaho na sa Microsoft?”! “Sino ang may karanasan sa Azure Functions?”
- Mga Mapagkukunan sa Pag-aaral

**“Gumawa ng learning path para sa Kubernetes”:**
- “Anong mga certification ang dapat kong kunin para sa cloud architecture?”
- Tulong sa Coding

**“Tulungan akong magsulat ng Python code para kumonekta sa CosmosDB”:**
- “Ipakita sa akin kung paano gumawa ng Azure Function”
- Mga Tanong na Sumasaklaw sa Dalawang Tool

**“Magsisimula ako bilang cloud engineer. Sino ang dapat kong kontakin at ano ang dapat kong matutuhan?”:**
- Istruktura ng Proyekto

## Ang Agent at mga Tool Nito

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

## Ang hosted agent ay isang

iisang agent **, na tinukoy sa** (`DevOnboardingAgent`na humahawak sa tatlong domain ng onboarding. Sa halip na mag-orchestrate ng magkakahiwalay na sub-agent, inilalantad nito ang bawat kakayahan bilang tool `hosted-agent/main.py`) o direktang umaasa sa modelo (Kakayahan):

| Paano ito hinahawakan | Tool | Paghahanap at pakikipag-ugnayan sa mga empleyado |
|-----------|------------------|------|
| **File Search ng Foundry hosted sa vector store ng direktoryo ng empleyado** | Pag-aaral at pagsasanay | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Microsoft Learn MCP server** | naka-host na MCP tool (Tulong sa coding) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Direktang pinangangasiwaan ng** | modelo — walang panlabas na tool `gpt-5.1` Ginagawa ang agent gamit ang | — |

at pinapatakbo sa port 8088 gamit ang `Agent(client=client, ...)` . Hinahawakan ng host adapter ang history ng Responses; hindi rin nag-iimbak ng duplicate na transcript ang panloob na model
`ResponsesHostServer(agent).run()`client.
Tala sa disenyo

> **Gumamit ang mga naunang draft ng araling ito ng.** multi-agent workflow `HandoffBuilder` Triage → mga espesyalista (. Iisang agent na gumagamit ng tool ang inilabas na bersyon; mas simple itong i-deploy at unawain para sa Q&A na tulad ng onboarding. Para sa halimbawa ng multi-agent orchestration at mga handoff, tingnan ang Aralin 2 at Aralin 3.)Pagsubok sa Hosted Agent

## CI Gate (Ang matagumpay na pag-deploy ng hosted agent ay nagpapatunay lang na tinanggap ng control plane ang)

depinisyon — hindi nito
pinatutunayan **na talagang sumasagot ang agent. Maaaring magresulta sa agent na mukhang gumagana pero hindi sumasagot ang nawawalang dependency,** maling routing ng modelo o nag-expire na koneksyon.
May kasamang magaan na

smoke test **ang araling ito na nagsisilbing mabilis at murang pagsusuri pagkatapos ng deployment.** Ginagamit nito ang
AI Smoke Test [GitHub Action para mag-POST ng mga prompt sa Foundry](https://github.com/marketplace/actions/ai-smoke-test)
Responses **endpoint** at magpatunay sa ibinalik na teksto. Nahuhuli nito sa loob ng ilang segundo ang mga sirang deployment,
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
pag-urong sa auth, pagbabago sa system prompt at pagkasira ng threading.
Ang mga smoke test ay

> hindi **kapalit ng mga buong evaluation sa** Aralin 3
> [— pandagdag ang mga ito. Sinasagot ng smoke test ang tanong na](../lesson-3-agent-evals/README.md) maa-access ba ang agent, sumasagot ba ito at sumusunod ba ito sa mga pangunahing inaasahan sa prompt
> samantalang sinasagot ng mga *"evaluation ang tanong na gaano kahusay ang tugon?"*;
> . Patakbuhin ang murang pagsusuring ito sa bawat deployment. *"Ano ang sinusubukan?"*. Nasa

### ang catalog at sinusubukan nito ang tatlong domain ng agent, pati ang pagsunod sa prompt at multi-turn threading:

Pagsubok [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
Ano ang pinatutunayan nito

| Sumasagot ang agent gamit ang tekstong hindi blangko at may kaugnayan sa paksa | Nagbabalik ng maayos na tugon ang domain ng paghahanap ng file |
|------|------------------|
| `reachability` | nakadepende sa data ang tugon |
| `employee-search` | Ibinabalik ng domain ng pag-aaral ang paksa at gumagawa ng sagot na parang learning path `200` (Nagbabalik ang domain ng coding ng sagot na Python na mukhang code) |
| `learning-path` | Iniiwasan ng tugon ang mga partikular na terminong tungkol sa recipe ng cake; proxy lang ito, hindi pagsusuri sa kalidad |
| `coding-assistance` | Nananatili ang estado ng pag-uusap sa iba’t ibang turn sa pamamagitan ng |
| `prompt-adherence-offtopic` | Patakbuhin ito sa CI |
| `threading-turn-1/2` | Sinusuri ng `previous_response_id` |

### workflow sa validation ng Foundry course

ang gawi ng Python, mga build ng frontend, packaging ng deployment at dokumentasyon nang walang Azure [account. Tingnan ang](../../../.github/workflows/smoke-test-hosted-agent.yml)
Pag-validate sa mga sample
para sa mga lokal na command. [Hiwalay ang smoke test na nakakonekta sa Azure: sa Actions, piliin ang](../README.md#validate-the-samples) Foundry course validation → Run
workflow **sa
, piliin ang** at ituro ito sa kasalukuyang agent. Nagpapadala ito ng mga prompt na may bayad; `main`hindi ito nagde-deploy ng mga resource. `hosted` I-configure ang mga
variable

at **secret** ng repository para sa smoke job: **Uri** Pangalan

| Halaga | Variable | Variable |
|------|------|-------|
| Pangalan ng naka-deploy na agent | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| hal. | `HOSTED_AGENT_NAME` | — dapat tumugma sa deployment mo (Secret `dev-onboarding` Pederadong pagkakakilanlan ng OIDC para sa) |
| Kailangan ng pagkakakilanlan ng runner ang tungkuling | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Foundry User `azure/login` |

sa **saklaw ng proyekto sa Foundry** para sa mga operasyon ng Responses at conversation ng sample na ito. Dating Azure AI User ang pangalan ng tungkuling ito; **hindi nagbago ang role ID nito. Gamitin ang role ID habang isinasagawa ang pagpapalit ng pangalan:** Patakbuhin ito nang lokal
Maaari mong patakbuhin ang parehong catalog bago mag-push. Kumuha ng data-plane token na ang saklaw ay **at ituro ang runner sa deployment mo:**;
Mga exit code:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### naipasa ang lahat,

may nabigong assertion,
`https://ai.azure.com/` error ng runner

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

sirang catalog `0` token `1` Ano ang napatunayan `2` Sinuri noong Disyembre 10, 2026 gamit ang pansamantalang proyekto sa Microsoft Foundry na may (deployment. / Hakbang).

## Resulta

naghihintay sa pag-index, saka sumasagot ang agent sa mga tanong tungkol sa direktoryo ng empleyado `gpt-5.1` Patakbuhin nang live

| Pinatakbo nang lokal ang hosted agent: may sagot mula sa direktoryo at sagot tungkol sa coding | Patakbuhin nang live |
|------|--------|
| `setup_vector_store.py` Pag-deploy ng source sa Opsyon A, | , dalawang invocation sa iisang session na bumabalik sa unang turn |
| Patakbuhin nang live gamit ang mas naunang build ng | extension |
| beta.22 `show`, `doctor`at muli gamit ang | 1.40.2 at `azure.ai.agents` Mga smoke case sa (laban sa naka-deploy na agent) Nakapasa ang unang run sa 6 sa 7 dahil sumagot ang agent sa kahilingang wala sa paksa. Hinigpitan ang mga tagubilin sa saklaw sa `azd` at nakapasa ang muling pagsubok sa 7 sa 7 gamit ang dalawang toolchain `azure.ai.agents` 1.3.1 |
| ChatKit backend laban sa naka-deploy na agent: na-stream na tugon, replay ng pag-uusap pagkatapos ng restart `hosted-agent/tests/smoke-tests.json` Patakbuhin nang live gamit lang ang mas naunang build ng extension. Na-build ang frontend pero hindi ito sinubukan sa browser | Patakbuhin nang live; inalis ang agent at mga bersyon nito. `main.py` Pinatakbo nang live; inalis ang agent at mga bersyon nito. |
| Patakbuhin nang live gamit lang ang mas naunang build ng extension. Na-build ang frontend pero hindi ito sinubukan sa browser | Patakbuhin nang live; inalis ang agent at mga bersyon nito. |
| `azd ai agent delete --force` | Patakbuhin nang live; inalis ang agent at mga bersyon nito. |
| Mga offline na pagsubok (`hosted-agent` 2, `chatkit-server` 4), pagbuo ng container at `/readiness` probe | Matagumpay na tumatakbo nang lokal ang mga pagsubok at pagbuo ng container; `/readiness` nagbabalik ito ng HTTP 200 at pumapasa sa pagsusuri ng kalusugan ng Docker. Naka-configure ang mga ito bilang mga pagsusuri sa CI para sa pull request; hindi pa tumatakbo sa GitHub ang muling isinulat na workflow |

**Hindi pa pinatakbo:** Opsyon B (`deploy.py` pag-push sa sarili mong registry at pagpaparehistro ng image), ang
manwal na smoke job ng GitHub Actions at ang pagbuo ng container sa CI na naka-host sa GitHub.

## Pag-troubleshoot

### Hindi tumutugon ang agent
- Tiyaking naka-deploy at tumatakbo ang naka-host na agent sa Microsoft Foundry
- Tingnan kung `HOSTED_AGENT_NAME` ay tumutugma sa iyong deployment at kung ang bersyon ng release ay **aktibo**

### Mga error sa vector store
- Tiyaking `VECTOR_STORE_ID` ay naitakda nang tama
- Tiyaking naglalaman ang vector store ng data ng empleyado

### Mga error sa pagpapatotoo
- Patakbuhin ang `az login` upang i-refresh ang mga kredensyal
- Tiyaking may access ka sa proyekto sa Microsoft Foundry

## Mga mapagkukunan

- [Mga naka-host na agent ng Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Mga halimbawang self-hosted ng OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Subukan ang Microsoft Foundry Agents gamit ang GitHub Actions sa pamamagitan ng smoke test (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Pangkalahatang-ideya ng Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mga prompt agent sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gamitin ang Microsoft Copilot harness kasama ng mga prompt agent (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunsyo ng Microsoft Copilot harness at katatagan ng mga naka-host na agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mga agent na pinapagana ng Microsoft Copilot harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Paghambingin ang mga declarative at custom engine agent para sa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Pagsasama ng Microsoft Agent Framework sa Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrol sa pag-access batay sa tungkulin sa Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Mga susunod na hakbang

Para sa isang **nakalaang test agent**, patakbuhin `azd ai agent show --output json` sa inisyalisa nang kopya
at kumpirmahin ang pangalan bago patakbuhin `azd ai agent delete --force`. Buburahin nito ang **lahat ng bersyon**
at wawakasan ang mga session ng agent. Alisin ang anumang test na pag-uusap, ang
vector store **at ang hiwalay na na-upload na source file nito** kung ginawa mo lang ang mga ito para sa pagsasanay na ito.
Alisin ang anumang larawang ginawa mo. Tanggalin lamang ang nakalaang lab
resource group pagkatapos matiyak na wala itong mga nakabahaging proyekto, modelo, o data. Ihinto ang
mga lokal na server at tanggalin ang `chatkit-server/chatkit_onboarding.db` kung hindi mo na kailangan ang transcript nito.

Tumatakbo ang iyong agent sa imprastrakturang pinamamahalaan ng Microsoft. Para dalhin ito sa production para sa enterprise —
pagkontrol kung saan nakaimbak ang data nito (sovereignty ng data, pribadong networking, paggamit ng sarili mong Azure
Cosmos DB / Storage / AI Search) at pamamahala sa mga tool nito — magpatuloy sa
**[Aralin 5: Mga Naka-host na Agent para sa Production](../lesson-5-hosted-agents-production/README.md)**, na
nagpapaliwanag sa mahalagang pagkakaiba sa pagitan ng **Hosted Agents** at ng **Capability Hosts**.

Kapag na-deploy na ang agent, maaari mo rin itong [patakbuhin ayon sa iskedyul gamit ang routines](../lesson-10-routines/README.md)
(preview) at [subaybayan ito sa production](../lesson-12-production-monitoring/README.md).
Para kontrolin ang mga pagbabago gamit ang mga smoke test at pagsusuri, saka mag-promote ng nasubok na bersyon, tingnan ang
[Aralin 13: CI/CD para sa mga Agent](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->