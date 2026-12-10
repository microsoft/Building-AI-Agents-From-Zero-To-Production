# పాఠం 6: Microsoft Toolbox — ఏజెంట్ల కోసం నియంత్రిత టూల్స్

రచన [పాఠం 5](../lesson-5-hosted-agents-production/README.md) మీ హోస్ట్ చేసిన ఏజెంట్ నడుస్తుంది
మీ సంస్థకు అవసరమైన స్టోరేజ్ మరియు గవర్నెన్స్ విధానాలతో ప్రొడక్షన్‌లో. అయితే
పాఠం 4లోని ఏజెంట్‌ను గుర్తు చేసుకోండి: ప్రతి టూల్ **హార్డ్‌కోడ్ చేయబడింది** లోకి `main.py` — Microsoft Learn MCP URL,
ఫైల్-సెర్చ్ వెక్టర్ స్టోర్ మొదలైనవి. ఇది ఒక ఏజెంట్‌కు పనిచేస్తుంది. కానీ ఇది **స్కేల్** అవ్వదు
డజన్ల కొద్దీ ఏజెంట్లు, టీమ్‌లు ఉన్న సంస్థకు.

ఈ పాఠంలో **Microsoft Toolbox**: పరిచయం అవుతుంది. క్యూరేట్ చేసిన టూల్స్ సమూహాన్ని నిర్వచించి
టూల్స్‌ను **ఒకసారి**, కేంద్రీకృతంగా **నిర్వహించి**, ఏ ఏజెంట్‌కైనా ఒకే **నియంత్రిత
ఎండ్‌పాయింట్ ద్వారా అందించడానికి Foundry ఉపయోగించే మార్గం ఇది.**.

## అభ్యసన లక్ష్యాలు

ఈ పాఠం పూర్తయ్యే సమయానికి మీరు చేయగలిగేవి:

- Toolbox పరిష్కరించే టూల్స్ విస్తరణ సమస్యను వివరించడం.
- వివరించడం **సృష్టించు** మరియు **వినియోగించు** అనే స్తంభాలను, Toolboxలో ఉండగల టూల్ రకాలను.
- **సృష్టించు** Foundry SDKతో Toolbox వెర్షన్‌ను.
- **వినియోగించు** ఒకే MCP ఎండ్‌పాయింట్ ద్వారా Microsoft Agent Framework హోస్ట్ చేసిన ఏజెంట్‌లో Toolboxను.
- ఉపయోగించు **వెర్షనింగ్‌ను** ఏజెంట్ కోడ్ మార్చకుండా లేదా మళ్లీ డిప్లాయ్ చేయకుండా టూల్ మార్పులను విడుదల చేయడానికి.
- వర్తింపజేయు **గవర్నెన్స్‌ను**: RBAC, క్రెడెన్షియల్ ఇంజెక్షన్, గార్డ్‌రైల్ (RAI) పాలసీలతో.

---

## ముందస్తు అవసరాలు

1. పూర్తి చేసిన [పాఠం 4](../lesson-4-agentdeployment/README.md) మరియు వీలైతే
   [పాఠం 5](../lesson-5-hosted-agents-production/README.md).
2. అనుమతులతో కూడిన **Microsoft Foundry** ప్రాజెక్ట్; Toolbox వనరులను సృష్టించి నిర్వహించే అనుమతి ఉండాలి.
3. **Azure CLI** దానిలో అథెంటికేషన్ పూర్తి చేసి ఉండాలి: `az login`. Foundry Toolbox APIలకు కింది కోడ్‌లో చూపిన
   `https://ai.azure.com/.default` టోకెన్ స్కోప్ (అవసరం.).
4. **Python 3.12+** కోర్సు డిపెండెన్సీలు ఇన్‌స్టాల్ చేసి ఉండాలి (`pip install -r ../requirements.txt`).
5. ప్రస్తుత, రిటైర్ చేయని మోడల్ డిప్లాయ్‌మెంట్ (ఉదాహరణకు `gpt-5.1`). రిటైర్ చేసిన GPT-4oను నివారించండి / మరియు GPT-4.1ను ఉపయోగించండి.

---

## 1. సమస్య: టూల్స్ విస్తరణ

ఒక ఏజెంట్ అనేక టూల్స్‌పై ఆధారపడవచ్చు — REST APIలు, MCP సర్వర్లు, కనెక్టర్లు, ఫ్లోలు — వీటిలో ప్రతి దానికీ
దాని స్వంత అథెంటికేషన్ విధానం, యాజమాన్య టీమ్ ఉంటాయి. సంస్థ అంతటా విస్తరించినప్పుడు:

- టీమ్‌లు **అదే టూల్స్‌ను మళ్లీ అమలు చేస్తాయి** స్వతంత్రంగా.
- **క్రెడెన్షియల్స్ నకిలీ అవుతాయి** ఏజెంట్లు, రిపోజిటరీలలో.
- **గవర్నెన్స్‌లో ఏకరూపత ఉండదు** — ప్రతి ఏజెంట్ పాలసీని స్వయంగా (అమలు చేస్తుంది లేదా మరిచిపోతుంది) .
- టూల్స్ ఏమున్నాయి, వాటిని ఎవరు ఉపయోగిస్తున్నారు అనే విషయంలో **చాలా తక్కువ దృశ్యమానత** ఉంటుంది.

డెవలపర్లు నిలిచిపోతారు — మోడళ్ల సామర్థ్యం తక్కువగా ఉండటం వల్ల కాదు; **టూల్ ఇంటిగ్రేషన్
అడ్డంకిగా మారడం వల్ల.**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

ఎంటర్‌ప్రైజ్‌లలో ఇప్పటికే ఇన్‌ఫ్రాస్ట్రక్చర్ ఉంది — గేట్‌వేలు, క్రెడెన్షియల్ వాల్ట్‌లు, పాలసీలు, ఆబ్జర్వబిలిటీ.
లేనిది, దాన్ని ఒక **మళ్లీ ఉపయోగించగల,
కనుగొనగల, డిఫాల్ట్‌గా నియంత్రితమైనదిగా ప్యాకేజ్ చేసే డెవలపర్ అనుభవం.**. అదే Toolbox.

---

## 2. Toolbox అంటే ఏమిటి

ఒక **Toolbox** అనేది **నిర్వహిత Foundry వనరు.**. మీరు క్యూరేట్ చేసిన టూల్స్ సమూహాన్ని ఒకసారి నిర్వచించి, వాటిని
Foundryలో కేంద్రీకృతంగా నిర్వహించి, వాటిని అందుబాటులో ఉంచుతారు **ఒకే MCP-అనుకూల ఎండ్‌పాయింట్ ద్వారా** దాన్ని ఏ
ఏజెంట్ అయినా వినియోగించగలదు. రన్‌టైమ్‌లో ప్లాట్‌ఫారమ్ **క్రెడెన్షియల్ ఇంజెక్షన్, టోకెన్ రిఫ్రెష్,
ఎంటర్‌ప్రైజ్ పాలసీ అమలును నిర్వహిస్తుంది.**.

Toolbox నిర్వహిత వనరు కాబట్టి, మీరు టూల్స్‌ను జోడించవచ్చు, తీసివేయవచ్చు లేదా మళ్లీ కాన్ఫిగర్ చేయవచ్చు **మీ ఏజెంట్‌లోని కోడ్‌ను
మార్చకుండానే** — ఏజెంట్ ఎప్పుడూ అదే ఎండ్‌పాయింట్‌కు కనెక్ట్ అవుతుంది.

Toolbox నాలుగు స్తంభాల ద్వారా టూల్ జీవితచక్రాన్ని నిర్వహిస్తుంది; **సృష్టించు** మరియు **వినియోగించు** ప్రస్తుతం అందుబాటులో ఉన్నాయి
:

| స్తంభం | స్థితి | ఇది ఏమి అందిస్తుంది |
|--------|--------|-----------------|
| **సృష్టించు** | ప్రస్తుతం అందుబాటులో ఉంది | టూల్స్ ఎంచుకోండి, అథెంటికేషన్‌ను కేంద్రీకృతంగా కాన్ఫిగర్ చేయండి, ఏ టీమ్ అయినా వినియోగించగల పునర్వినియోగ Toolboxను ప్రచురించండి. |
| **వినియోగించు** | ప్రస్తుతం అందుబాటులో ఉంది | ఏజెంట్‌నైనా ఒక MCP-అనుకూల ఎండ్‌పాయింట్‌కు కనెక్ట్ చేసి, Toolboxలోని అన్ని టూల్స్‌ను డైనమిక్‌గా కనుగొని అమలు చేయండి. |

వినియోగానికి అందుబాటులో ఉన్న ఉపరితలం **ఓపెన్**: ఏ MCP-అనుకూల రన్‌టైమ్ లేదా క్లయింట్ అయినా Toolboxను ఉపయోగించవచ్చు —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio, లేదా
కస్టమ్ కోడ్.

### Toolboxలో ఉండగల టూల్ రకాలు

వెబ్ సెర్చ్ · MCP · Azure AI Search · కోడ్ ఇంటర్‌ప్రెటర్ · ఫైల్ సెర్చ్ · OpenAPI · **ఏజెంట్-టు-ఏజెంట్
(A2A)** · Fabric IQ · టూల్ సెర్చ్ · Work IQ · బ్రౌజర్ ఆటోమేషన్ · స్కిల్ రిఫరెన్స్‌లు; వీటితో పాటు
**గార్డ్‌రైల్ (RAI) పాలసీ** Toolbox స్థాయిలో వర్తింపజేయబడుతుంది.

> **చిట్కా:** ఒక `description` ను **ప్రతి** టూల్‌కు జోడించండి; అప్పుడు మోడల్ సరైనదాన్ని ఎంచుకోగలదు. Toolboxలో
> அనుమతించబడేది **ప్రతి రకానికి పేరులేని ఒక టూల్ మాత్రమే** — అదే రకానికి చెందిన ప్రతి అదనపు ఇన్‌స్టెన్స్‌కు
> ప్రత్యేకమైన `name`పేరు ఇవ్వండి, లేదంటే `invalid_payload` ఎర్రర్ వస్తుంది.

---

## 3. Toolboxను సృష్టించండి

Foundry SDKలతో Toolboxలను నిర్వహిస్తారు (Python/.NET/JavaScript), REST API, `azd`మరియు
**VS Code కోసం Microsoft Foundry Toolkit**. ఇదిగో Python (`azure-ai-projects`) పద్ధతి:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

మీరు ఏమి **చేయరో** గమనించండి: ఏజెంట్‌లో సీక్రెట్‌లు ఉండవు. క్రెడెన్షియల్స్ Foundry
**కనెక్షన్‌లో** (`project_connection_id`) ఉంచబడతాయి; కాల్ చేసే సమయంలో ప్లాట్‌ఫారమ్ వాటిని ఇంజెక్ట్ చేస్తుంది.

> **ప్రివ్యూ గమనిక.** Toolbox **నిర్వహణ** (సృష్టించడం,/వెర్షన్‌లను నవీకరించడం) ప్రివ్యూ సామర్థ్యం.
> పైన చూపిన `project.toolboxes.*` ఆపరేషన్‌లు ప్రివ్యూ SDK బిల్డ్‌లు, REST API, `azd`,
> మరియు **VS Code కోసం Foundry Toolkitలో** అందుబాటులో ఉన్నాయి — అవి **లేవు** ఈ కోర్సులో ఇతర చోట్ల `azure-ai-projects` ఉపయోగించే పిన్ చేసిన SDKలో.
> పై స్నిపెట్‌ను Build దశ ఎలా ఉంటుందో చూపేదిగా పరిగణించండి; క్లిక్‌లతో చేసే మార్గం కోసం Toolboxను
> లో సృష్టించండి **Foundry పోర్టల్‌లో** లేదా **Foundry Toolkitలో.**. క్రింది
> **Consume** దశ ఈ రోజు కోర్సు పిన్ చేసిన SDKతో పనిచేస్తుంది.

---

## 4. మీ ఏజెంట్‌లో Toolboxను వినియోగించండి

Toolbox ఒక **MCP ఎండ్‌పాయింట్‌ను**. అందిస్తుంది. దీనికి రెండు పద్ధతులు ఉన్నాయి:

| పాత్ర | ఎండ్‌పాయింట్ | ఎప్పుడు ఉపయోగించాలి |
|------|----------|-------------|
| **Toolbox వినియోగదారు** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | ఏజెంట్లను కనెక్ట్ చేయండి. ఎల్లప్పుడూ అందించేది **డిఫాల్ట్ వెర్షన్**. |
| **Toolbox డెవలపర్** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | ప్రచారం చేయడానికి ముందు నిర్దిష్ట వెర్షన్‌ను పరీక్షించండి. |

> **ఏజెంట్లను *వినియోగదారు* ఎండ్‌పాయింట్‌కు కనెక్ట్ చేయండి.** ఇది ఎల్లప్పుడూ డిఫాల్ట్ వెర్షన్‌ను అందిస్తుంది కాబట్టి, మీరు
> కొత్త వెర్షన్‌లను ప్రచారం చేయవచ్చు **ఏజెంట్ కోడ్ మార్చకుండా లేదా మళ్లీ డిప్లాయ్ చేయకుండా.**.

### Microsoft Agent Framework హోస్ట్ చేసిన ఏజెంట్‌తో ఇంటిగ్రేట్ చేయడం

పాఠం 4లోని ఏజెంట్ ఒకే హార్డ్‌కోడ్ చేసిన MCP టూల్‌ను జోడించిందని గుర్తుంచుకోండి `client.get_mcp_tool(...)`. దీనితో
దానికి బదులుగా Toolboxను సూచించండి **ఒకే** `MCPStreamableHTTPTool` Toolbox ఎండ్‌పాయింట్‌కు — అప్పుడు ఏజెంట్‌కు
లభిస్తాయి **అన్ని** కేంద్రీకృతంగా నియంత్రించబడే Toolbox టూల్స్:

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

దానికి సంబంధించిన `.env` (గమనిక: **ప్రస్తుత** వంటి మోడల్‌ను ఉపయోగించండి `gpt-5.1`, **కాదు** రిటైర్ చేసిన
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **ముందుగా ధృవీకరించండి.** పూర్తి ఏజెంట్‌ను అనుసంధానించే ముందు, MCP క్లయింట్ SDKను (`pip install mcp`) కు కనెక్ట్ చేసి
> ఆ **వెర్షన్-నిర్దిష్ట** ఎండ్‌పాయింట్‌లో టూల్స్‌ను జాబితా చేసి, అవి ఆశించినట్లు లోడ్ అవుతున్నాయో నిర్ధారించండి.

### Consume నమూనాను అమలు చేయండి

ఈ పాఠంలో అమలు చేయగల వినియోగ-వైపు నమూనా ఉంది, [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). ఇది ఉపయోగించేది
అదే `FoundryChatClient.get_mcp_tool(...)` పాఠం 2లో నేర్చుకున్న పద్ధతినే; కానీ ఒకే
MCP టూల్‌ను మీ **Toolbox** ఎండ్‌పాయింట్‌కు చూపిస్తుంది — అప్పుడు ఏజెంట్‌కు Toolboxలోని అన్ని నియంత్రిత టూల్స్ లభిస్తాయి:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

ముద్రించిన `http://localhost:8096` URLను తెరిచి, మీ
Toolboxలోని టూల్స్‌లో ఒకదాన్ని ఉపయోగించే ప్రశ్న అడగండి. Toolboxలో టూల్‌ను జోడించండి లేదా అప్‌గ్రేడ్ చేసి మళ్లీ అడగండి — **ఈ
కోడ్‌ను** మార్చకుండా — కేంద్రీకృత గవర్నెన్స్, వెర్షనింగ్ ఎలా పనిచేస్తాయో చూడండి.

---

## 5. వెర్షనింగ్: టూల్ మార్పులను సురక్షితంగా విడుదల చేయండి

Toolbox వెర్షనింగ్, మార్పులు ఎప్పుడు అమల్లోకి రావాలో స్పష్టంగా నియంత్రించే సామర్థ్యాన్ని ఇస్తుంది:

1. **సృష్టించండి** నవీకరించిన టూల్ సమూహంతో కొత్త Toolbox వెర్షన్‌ను.
2. **పరీక్షించండి** దాన్ని వెర్షన్-నిర్దిష్ట (డెవలపర్) ఎండ్‌పాయింట్‌లో.
3. **ప్రచారం చేయండి** దాన్ని `default_version` మీరు సిద్ధమైనప్పుడు.

కు మళ్లించిన ప్రతి ఏజెంట్ **వినియోగదారు** ఎండ్‌పాయింట్, ప్రచారం చేసిన వెర్షన్‌ను ఆటోమేటిక్‌గా పొందుతుంది — **ఎలాంటి
కోడ్ మార్పులు, మళ్లీ డిప్లాయ్ చేయడం అవసరం లేదు**. (మీరు సృష్టించే మొదటి వెర్షన్ ఆటోమేటిక్‌గా డిఫాల్ట్‌గా ప్రచారం అవుతుంది.)

ఇది బ్లూ/గ్రీన్ డిప్లాయ్‌మెంట్‌కు సమానమైన టూల్-గవర్నెన్స్ పద్ధతి: మార్పును విడిగా ధృవీకరించి,
తర్వాత వినియోగదారులందరికీ ఒకేసారి డిఫాల్ట్‌ను మారుస్తారు.

---

## 6. గవర్నెన్స్: Toolbox నియంత్రణను ఎలా మెరుగుపరుస్తుంది

Toolbox **డిఫాల్ట్‌గా నియంత్రించబడుతుంది**. మీరు తెలుసుకోవాల్సిన గవర్నెన్స్ నియంత్రణలు:

- **RBAC.** ప్రతి గుర్తింపుకూ ప్రాజెక్ట్‌లో **Foundry User** పాత్రను ఇవ్వండి: **డెవలపర్‌కు** అది
  Toolbox వెర్షన్‌లను నిర్వహిస్తుంది; హోస్ట్ చేసిన ఏజెంట్లు టూల్స్‌ను రన్‌టైమ్‌లో పిలిచేటప్పుడు **ఏజెంట్ నిర్వహిత గుర్తింపుకు** (వారి
  రన్‌టైమ్‌లో)మరియు OAuth ఫ్లోల కోసం, **ప్రాక్సీ చేయబడే గుర్తింపు కలిగిన తుది వినియోగదారుకు** .
- **కేంద్రీకృత క్రెడెన్షియల్స్.** టూల్ క్రెడెన్షియల్స్ Foundry **కనెక్షన్‌లలో ఉంటాయి**, ఏజెంట్ కోడ్‌లో కాదు
  లేదా `.env` ఫైళ్లలో. ప్లాట్‌ఫారమ్ వాటిని ఇంజెక్ట్ చేసి, రన్‌టైమ్‌లో టోకెన్‌లను రిఫ్రెష్ చేస్తుంది.
- **గార్డ్‌రైల్‌లు (RAI పాలసీ).** పేరు పెట్టిన బాధ్యతాయుత AI పాలసీని Toolbox వెర్షన్‌కు దీని ద్వారా జత చేయండి
  `policies.rai_config.rai_policy_name`. అది **Toolbox స్థాయిలో**, ఏదైనా
  మోడల్-స్థాయి కంటెంట్ ఫిల్టర్‌తో సంబంధం లేకుండా, టూల్ ఇన్‌పుట్‌లు, అవుట్‌పుట్‌లను పరిశీలిస్తూ పనిచేస్తుంది.
- **MCP ఆమోదం.** ప్రతి టూల్‌కు సంబంధించిన `require_approval` నియంత్రణ, MCP టూల్ కాల్‌కు ఆమోదం అవసరమా లేదా అనేది నిర్ణయిస్తుంది —
  మీరు చూసిన అదే ఆమోద-వర్క్‌ఫ్లో భావన [పాఠం 5 §7లో](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **ప్రైవేట్ నెట్‌వర్కింగ్.** తమ నెట్‌వర్క్‌లోనే ట్రాఫిక్‌ను
  ఉంచుకునే ఎంటర్‌ప్రైజ్‌ల కోసం Toolbox వర్చువల్ నెట్‌వర్క్ కాన్ఫిగరేషన్‌లకు మద్దతు ఇస్తుంది.
- **దృశ్యమానత.** టూల్స్ కేంద్రీకృతంగా కేటలాగ్ చేయబడతాయి కాబట్టి, ఏవి
  ఉన్నాయి, వాటిని ఎవరు వినియోగిస్తున్నారు అనే జాబితా చివరకు మీకు లభిస్తుంది.

---

## ప్రయోగాత్మక వ్యాయామాలు

1. **పాఠం 4ను మళ్లీ రూపొందించండి.** పాఠం 4లోని ఏజెంట్ Microsoft Learn MCP టూల్‌ను హార్డ్‌కోడ్ చేస్తుంది. ఆ టూల్‌ను
   ఎలా `agent-tools` Toolboxలోకి తరలించి, మళ్లీ మళ్లించాలో వివరించండి `main.py` Toolbox వినియోగదారు
   ఎండ్‌పాయింట్‌కు. దేనిలో మార్పులు చేస్తారు `main.py`? ఇకపై ఏది అక్కడ ఉండదు?
2. **వెర్షన్ అప్‌డేట్‌ను రూపొందించండి.** ఐదు ఏజెంట్లు ఉపయోగిస్తున్న లైవ్ Toolboxకు Web Search టూల్‌ను జోడించాలి.
   సృష్టించు → పరీక్షించు → ప్రచారం చేయు క్రమాన్ని వివరించి, ఆ ఐదు ఏజెంట్లలో ఏదీ
   మళ్లీ డిప్లాయ్ చేయాల్సిన అవసరం ఎందుకు లేదో వివరించండి.
3. **అథెంటికేషన్ గుర్తింపులను ఎంచుకోండి.** OAuth-ఆధారిత MCP టూల్‌ను
   ద్వారా పిలిచే హోస్ట్ చేసిన ఏజెంట్ కోసం, ఏ గుర్తింపులకు **Foundry User** పాత్ర అవసరమో, ఎందుకో జాబితా చేయండి.
4. **గార్డ్‌రైల్ ఎక్కడ ఉండాలి.** మోడల్-స్థాయి కంటెంట్ ఫిల్టర్‌కు,
   Toolbox గార్డ్‌రైల్‌కు మధ్య తేడాను వివరించి, Toolbox గార్డ్‌రైల్ ప్రత్యేకంగా అవసరమయ్యే ఒక సందర్భాన్ని చెప్పండి.

---

## వనరులు

- [Foundryలో Toolboxను సృష్టించడం, పరీక్షించడం, డిప్లాయ్ చేయడం](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [టూల్ కేటలాగ్ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry ప్రొవైడర్ (టూల్స్)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [గార్డ్‌రైల్‌ల అవలోకనం](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Codeలో Foundryతో ప్రారంభించండి (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**మునుపటి:** [పాఠం 5 — ప్రొడక్షన్ హోస్ట్ చేసిన ఏజెంట్లు](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **తదుపరి:** [పాఠం 7 — బహుళ ఏజెంట్లు & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->