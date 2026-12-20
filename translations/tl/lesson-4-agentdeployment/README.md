# Aralin 4: Pag-deploy ng Agent gamit ang Microsoft Foundry Hosted Agents + ChatKit

Ipinapakita sa araling ito kung paano mag-deploy ng agent na gumagamit ng mga tool sa Microsoft Foundry bilang hosted agent at gumawa ng frontend na nakabatay sa ChatKit para makipag-ugnayan dito.

## Arkitektura

Ang hosted agent ay isang **nag-iisang `DevOnboardingAgent`** (tumatakbo sa `gpt-5.1`) na sumasagot sa mga tanong tungkol sa onboarding ng developer gamit ang dalawang naka-host na tool: **File Search** tool para sa vector store ng direktoryo ng empleyado, at ang **Microsoft Learn MCP** tool. Nakikipag-ugnayan ang ChatKit React frontend sa isang FastAPI backend, na tumatawag sa agent sa pamamagitan ng Foundry **Responses API**.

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

1. **project sa Microsoft Foundry** sa rehiyong sumusuporta sa mga hosted agent at sa mga tool na gagamitin mo
   (North Central US ang halimbawang rehiyon sa kurso; tingnan ang [kasalukuyang availability](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** na naka-authenticate (`az login`)
3. **Azure Developer CLI** (`azd`) na may extension ng Microsoft Foundry para sa inirerekomendang deployment
4. **Python 3.13** para sa hosted runtime (Sinusuportahan din ng ChatKit ang Python 3.12), at **Node.js 22.12+** para sa Vite
5. Isang `gpt-5.1` deployment at vector store ng direktoryo ng empleyado **sa iisang proyekto**. Gamitin ang [script ng pag-set up ng vector store ng kurso](../../../setup_vector_store.py) kung kinakailangan.
6. Ang **Foundry Project Manager** na role para mag-deploy, at ang naaangkop na access sa modelo at mga tool para sa identity ng agent. Tingnan ang [mga pahintulot ng hosted agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Mabilisang Pagsisimula

> **Bakit hosted agent?** Pinapatakbo ng Foundry ang configuration ng modelo, mga tagubilin
> at mga sinusuportahang tool gamit ang prompt agent; pinapatakbo naman ng hosted agent ang sarili mong code at framework.
> Nananatili sa kursong ito ang pagmamay-ari sa orchestration ng Microsoft Agent Framework, mga dependency, at mga susunod na
> handoff habang pinamamahalaan ng Foundry ang hosting.
> Nagsisimula ang deployment sa ibaba sa iisang onboarding agent na gumagamit ng tool, hindi sa buong multi-agent
> workflow mula sa Mga Aralin 2–3.
> Balikan ang [Pagpili ng uri ng agent sa Aralin 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> bago pumili ng runtime para sa sarili mong sitwasyon.

### 1. Mag-set Up ng mga Environment Variable

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. I-deploy ang Hosted Agent

**Opsyon A: I-deploy ang source gamit ang `azd` (inirerekomenda; hindi kailangan ng Docker o registry).** Magsimula sa
`lesson-4-agentdeployment`. Ginagamit ng manifest ang kasalukuyang proyekto at modelo; huwag maglaan ng
bagong proyekto para lang patakbuhin ang halimbawang ito. Gamit ang `azd` 1.40.2 at ang `azure.ai.agents` 1.3.1
extension, default sa code deployment ang isang non-interactive na Python scaffold. Dito,
pinipili na ito ng template: `codeConfiguration` tumutukoy ito ng Python 3.13 at `main.py`. `azd deploy` ina-upload ang
source para sa remote build; hindi nito **ginagawa ang** Dockerfile na katabi. Hindi isinasama ng
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) sa upload ang virtual environment, `.env` mga file at
iba pang lokal na artifact. Maaaring magkaroon ng mga singil ang mga deployment at invocation.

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

Gumamit ng bagong target na direktoryo para sa `init`; patakbuhin ang mga susunod na `azd` command at baguhin ang agent sa kopyang iyon na
na-initialize. Gamitin ang resource ID ng proyekto **resource ID** para sa `--project-id`, hindi ang HTTPS API endpoint nito.
Binabasa ng deployment ang `azd` environment, **hindi ang** iyong aralin `.env`. Ini-inject ng Foundry ang `FOUNDRY_PROJECT_ENDPOINT`;
ibinibigay ng manifest ang mga value ng modelo at vector store. Hintaying maiulat ng iyong bersyon na
**aktibo**, at pagkatapos ay itakda ang `HOSTED_AGENT_NAME` sa aralin `.env` sa **pangalan ng na-deploy na agent**
mula sa `show`. Kung gagamitin muli ang pangalan ng agent ng iba, gagawa ito ng bersyon ng agent nila.
Para siyasatin ang endpoint, mga session file, at log, tingnan ang [Pagpapatakbo sa isang na-deploy na hosted
agent](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Tingnan ang [hosting gamit ang Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Opsyon B: Irehistro ang sarili mong Linux container.** Gumamit ng kasalukuyang registry. Kailangan mo ng pahintulot na mag-push
at kailangan ng managed identity ng proyekto sa Foundry ng **AcrPull** (o **Container Registry Repository
Reader** sa registry na pinagana ang ABAC). Tingnan ang [mga kinakailangan at pahintulot para sa container](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Itakda ang `IMAGE_URI` sa aralin `.env` sa login server ng registry, repository, at natatanging tag.
Mula sa `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Awtomatikong inilalaan ng Foundry ang bawat rehistradong bersyon. Ang opsyonal na [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ay gumagawa lamang ng ACR at resource group; hindi nito kino-configure ang Foundry o itinatalaga ang mga role sa registry.

### 3. Simulan ang ChatKit Backend

Sa isang **bagong terminal sa root ng repository**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Nilo-load ng server ang `../.env`. Bisitahin ang `http://127.0.0.1:8001/health` para tingnan kung handa na ito nang lokal
nang hindi tumatawag sa Foundry. Ginagamit nito ang identity ng developer mo at ang default na release ng pinangalanang agent
kapag nagpapadala ka ng mensahe. Iniimbak ng ChatKit ang sariling lokal na SQLite transcript nito at ipinapadala ang mga kamakailang mensahe
sa bawat turn.

### 4. Simulan ang ChatKit Frontend

Sa isa pang **bagong terminal sa root ng repository**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Buksan ang `http://localhost:3000`. Ipinapasa ng Vite ang mga request mula sa `/chatkit` papunta sa `127.0.0.1:8001`; kung babaguhin mo ang
port ng backend, itakda ang `BACKEND_URL` kapag sinisimulan ang Vite. Ang dalawang server ay **mga lokal na demo para sa iisang user**.
Tumatanggap lang ang backend ng `/chatkit` mga request mula sa eksaktong pinagmulan ng browser
`http://localhost:3000` na may `application/json` content type. Tinatanggihan ang mga request na walang Origin,
`null`, o may ibang Origin, pati na ang mga API call mula sa command line na walang origin.
Hindi pagpapatotoo ang mga pagsusuring ito sa request ng browser.
Huwag ilantad ang proxy o backend sa ibang user. Kailangan ng production ng authentication, konteksto ng store na nakatalaga sa user,
ruta na same-origin `/chatkit` at rehistradong pampublikong `VITE_CHATKIT_API_DOMAIN_KEY`
sa oras ng pagbuo ng frontend. Kailangan din ng browser ng access sa OpenAI ChatKit CDN.

### 5. Subukan ang Application

Buksan ang `http://localhost:3000` sa browser mo at subukan ang mga query na ito:

**Paghahanap ng Empleyado:**
- "Bago lang ako rito! May nagtrabaho na ba sa Microsoft?"
- "Sino ang may karanasan sa Azure Functions?"

**Mga Mapagkukunan sa Pag-aaral:**
- "Gumawa ng learning path para sa Kubernetes"
- "Anong mga sertipikasyon ang dapat kong kunin para sa cloud architecture?"

**Tulong sa Coding:**
- "Tulungan akong magsulat ng Python code para kumonekta sa CosmosDB"
- "Ipakita sa akin kung paano gumawa ng Azure Function"

**Mga tanong na gumagamit ng dalawang tool:**
- "Magsisimula ako bilang cloud engineer. Sino ang dapat kong kontakin at ano ang dapat kong pag-aralan?"

## Estruktura ng Proyekto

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

## Ang Agent at ang mga Tool Nito

Ang hosted agent ay isang **nag-iisang agent** (`DevOnboardingAgent`, na tinukoy sa `hosted-agent/main.py`) na sumasaklaw sa tatlong domain ng onboarding. Sa halip na mag-orchestrate ng magkakahiwalay na sub-agent, inilalantad nito ang bawat kakayahan bilang tool (o direktang umaasa sa modelo):

| Kakayahan | Paano ito pinangangasiwaan | Tool |
|-----------|------------------|------|
| **Paghahanap at pagkonekta sa mga empleyado** | Hosted File Search ng Foundry sa vector store ng direktoryo ng empleyado | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Pag-aaral at pagsasanay** | Microsoft Learn MCP server (naka-host na MCP tool) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Tulong sa coding** | Direktang pinangangasiwaan ng `gpt-5.1` modelo — walang panlabas na tool | — |

Ginagawa ang agent gamit ang `Agent(client=client, ...)` at pinatatakbo sa port 8088 gamit ang
`ResponsesHostServer(agent).run()`. Pinangangasiwaan ng host adapter ang history ng Responses; hindi rin nag-iimbak ng duplicate na transcript ang panloob na model
client.

> **Tala sa disenyo.** Gumamit ang mga naunang draft ng araling ito ng `HandoffBuilder` multi-agent workflow (Triage → mga espesyalista). Iisang agent na gumagamit ng tool ang inilabas, na mas madaling i-deploy at unawain para sa Q&A na gaya ng onboarding. Para sa halimbawa ng multi-agent orchestration at mga handoff, tingnan ang Aralin 2 at Aralin 3.

## Smoke Test sa Hosted Agent (CI Gate)

Ang matagumpay na pag-deploy ng hosted agent ay nagpapatunay lamang na tinanggap ng control plane ang
kahulugan nito — hindi **nito** napatutunayang aktuwal na sumasagot ang agent. Maaaring mag-iwan ng agent na nagpapakitang maayos pero walang tugon ang nawawalang dependency,
maling pag-route ng modelo, o nag-expire na koneksyon.

May kasama ang araling ito na magaan na **smoke test** na nagsisilbing mabilis at murang gate pagkatapos ng deployment
. Ginagamit nito ang [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action para mag-POST ng mga prompt sa Foundry **Responses** endpoint
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
at magsagawa ng mga assertion sa ibinalik na text. Nahuhuli nito sa loob ng ilang segundo ang mga sirang deployment, problema sa authentication,
paglihis sa system prompt, at pagkasira ng threading.

> Ang mga smoke test ay **hindi** kapalit ng mga buong evaluation sa
> [Aralin 3](../lesson-3-agent-evals/README.md) — pandagdag ang mga ito. Sinasagot ng smoke test ang tanong na
> sagot *"maa-access ba ang agent, tumutugon ba ito, at sumusunod ba ito sa mga pangunahing inaasahan sa prompt?"*;
> samantalang sinasagot ng mga evaluation ang tanong na *"gaano kahusay ang tugon?"*. Patakbuhin ang murang gate sa bawat deployment.

### Ano ang sinusubukan

Nasa [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ang catalog at sinusubok nito ang tatlong domain ng agent pati ang pagsunod sa prompt at multi-turn threading:

| Pagsubok | Ano ang bineberipika nito |
|------|------------------|
| `reachability` | Sumasagot ang agent ng tekstong hindi blangko at may kaugnayan sa paksa |
| `employee-search` | Nagbabalik ng maayos na tugon ang domain ng File Search `200` (nakabatay sa datos ang tugon) |
| `learning-path` | Binabanggit sa tugon ng domain ng pag-aaral ang paksa at nagbibigay ito ng sagot na parang learning path |
| `coding-assistance` | Nagbabalik ang domain ng coding ng sagot sa Python na kahugis ng code |
| `prompt-adherence-offtopic` | Iniiwasan ng tugon ang mga partikular na terminong may kaugnayan sa recipe ng cake; proxy lamang ito, hindi pagsusuri ng kalidad |
| `threading-turn-1/2` | Napapanatili ang estado ng pag-uusap sa mga turn gamit ang `previous_response_id` |

### Patakbuhin ito sa CI

Sinusuri ng [workflow ng pagpapatunay ng kurso sa Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
ang gawi ng Python, build ng frontend, packaging ng deployment, at dokumentasyon nang walang Azure
account. Tingnan ang [Pagpapatunay sa mga sample](../README.md#validate-the-samples) para sa mga lokal na command.
Hiwalay ang smoke test na nakakonekta sa Azure: sa Actions, piliin ang **Foundry course validation → Run
workflow** sa `main`, piliin ang `hosted` at ituro ito sa kasalukuyang agent. Nagpapadala ito ng mga prompt na may bayad;
hindi ito nagde-deploy ng mga resource.

I-configure ang mga **variable** at **secret** na ito ng repository para sa smoke job:

| Uri | Pangalan | Halaga |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | Pangalan ng na-deploy na agent (hal., `dev-onboarding` — dapat tumugma ito sa deployment mo) |
| Secret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC federated identity para sa `azure/login` |

Kailangan ng runner identity ang **Foundry User** role sa **saklaw ng proyekto sa Foundry** para sa mga operasyon ng Responses at pag-uusap ng
sample na ito. Dating tinatawag na **Azure AI User**;
ang role na ito; hindi nagbabago ang role ID nito. Gamitin ang role ID habang ipinapatupad ang pagpapalit ng pangalan:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Patakbuhin ito nang lokal

Maaari mong patakbuhin ang parehong catalog bago mag-push. Kumuha ng data-plane token na nakatakda ang scope sa
`https://ai.azure.com/` at ituro ang runner sa deployment mo:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Mga exit code: `0` tagumpay ang lahat, `1` may nabigong assertion, `2` error sa runner (maling catalog / token).

## Ano ang napatunayan

Sinuri noong 10 Disyembre 2026 gamit ang pansamantalang proyekto sa Microsoft Foundry na may `gpt-5.1` deployment.

| Hakbang | Resulta |
|------|--------|
| `setup_vector_store.py` naghihintay matapos ang pag-index, saka sumasagot ang agent sa mga tanong tungkol sa direktoryo ng empleyado | Aktuwal na tumatakbo |
| Lokal na pagpapatakbo ng hosted agent: sagot tungkol sa direktoryong may batayan at sagot sa coding | Aktuwal na tumatakbo |
| Source deployment na Opsyon A, `show`, `doctor`, dalawang invocation sa iisang session na umaalala sa unang turn | Aktuwal na tumatakbo gamit ang mas naunang build ng `azure.ai.agents` extension (beta.22) at muli gamit ang `azd` 1.40.2 at `azure.ai.agents` 1.3.1 |
| Mga smoke case sa `hosted-agent/tests/smoke-tests.json` laban sa na-deploy na agent | Nakapasa ang unang run sa 6 sa 7 dahil sinagot ng agent ang kahilingang wala sa paksa. Pinahigpit ang mga tagubilin sa saklaw sa `main.py` at pumasa ang muling pagpapatakbo sa 7 sa 7, sa parehong toolchain |
| ChatKit backend laban sa naka-deploy na agent: naka-stream na tugon, muling pag-play ng pag-uusap pagkatapos mag-restart | Patakbuhin nang live gamit lamang ang naunang build ng extension. Binuo ang frontend, ngunit hindi ito sinubukan sa browser |
| `azd ai agent delete --force` | Patakbuhin nang live; inalis ang agent at mga bersyon nito |
| Mga offline na pagsubok (`hosted-agent` 2, `chatkit-server` 4), build ng container at `/readiness` pagsusuri | Matagumpay na pumapasa nang lokal ang mga pagsubok at build ng container; `/readiness` nagbabalik ng HTTP 200 at pumapasa sa pagsusuri ng kalusugan ng Docker. Naka-configure ang mga ito bilang mga pagsusuri ng CI para sa pull request; hindi pa tumatakbo sa GitHub ang muling isinulat na workflow |

**Hindi pinatakbo:** Opsyon B (`deploy.py` itulak sa sarili mong registry at irehistro ang image), ang
manu-manong smoke job ng GitHub Actions, at ang build ng container ng CI na naka-host sa GitHub.

## Pag-troubleshoot

### Hindi tumutugon ang agent
- Tiyaking naka-deploy at tumatakbo sa Microsoft Foundry ang naka-host na agent
- Tiyaking `HOSTED_AGENT_NAME` tumutugma sa deployment mo at na **aktibo**

### Mga error sa vector store
- Tiyaking `VECTOR_STORE_ID` naitakda nang tama
- Tiyaking naglalaman ang vector store ng datos ng mga empleyado

### Mga error sa pagpapatotoo
- Patakbuhin ang `az login` para i-refresh ang mga kredensyal
- Tiyaking may access ka sa proyekto sa Microsoft Foundry

## Mga mapagkukunan

- [Mga naka-host na agent sa Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Mga self-hosted na halimbawa ng OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Subukan ang mga Microsoft Foundry Agent gamit ang GitHub Actions (artikulo sa blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Pangkalahatang-ideya ng Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mga prompt agent sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gamitin ang Microsoft Copilot harness kasama ng mga prompt agent (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunsyo ng Microsoft Copilot harness at katatagan ng mga naka-host na agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mga agent na pinapagana ng Microsoft Copilot harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Paghambingin ang mga declarative at custom engine agent para sa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Pagsasama ng Microsoft Agent Framework sa Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrol sa pag-access batay sa papel sa Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Mga susunod na hakbang

Para sa isang **nakalaang pansubok na agent**, patakbuhin `azd ai agent show --output json` sa inisyalisa nang kopya
at kumpirmahin ang pangalan bago patakbuhin `azd ai agent delete --force`. Buburahin nito ang **lahat ng bersyon**
at wawakasan ang mga session ng agent. Alisin ang anumang pansubok na pag-uusap, ang employee-directory
vector store **at ang hiwalay na na-upload nitong source file** kung ginawa mo lamang ang mga ito para sa pagsasanay na ito.
Alisin ang anumang image na ginawa mo. Burahin lamang ang nakalaang
resource group para sa laboratoryo kapag nakumpirma mong wala itong mga nakabahaging proyekto, modelo, o datos. Ihinto ang
mga lokal na server at burahin ang `chatkit-server/chatkit_onboarding.db` kung hindi mo na kailangan ang transcript nito.

Tumatakbo ang agent mo sa imprastrakturang pinamamahalaan ng Microsoft. Para gamitin ito sa enterprise production —
kontrolin kung saan nakaimbak ang datos nito (soberanya ng datos, pribadong networking, sarili mong Azure
Cosmos DB / Storage / AI Search) at pamamahala sa mga tool nito — magpatuloy sa
**[Aralin 5: Mga Naka-host na Agent para sa Production](../lesson-5-hosted-agents-production/README.md)**, na
nagpapaliwanag sa mahalagang pagkakaiba ng **Mga Naka-host na Agent** at **Mga Capability Host**.

Kapag na-deploy na ang agent, maaari mo rin itong [patakbuhin ayon sa iskedyul gamit ang mga routine](../lesson-10-routines/README.md)
(preview) at [subaybayan sa production](../lesson-12-production-monitoring/README.md).
Para kontrolin ang mga pagbabago gamit ang mga smoke test at pagsusuri, at pagkatapos ay i-promote ang nasubukang bersyon, tingnan ang
[Aralin 13: CI/CD para sa mga Agent](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->