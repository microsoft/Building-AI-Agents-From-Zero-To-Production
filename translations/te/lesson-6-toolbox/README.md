# పాఠం 6: Microsoft Toolbox — ఏజెంట్ల కోసం నియంత్రిత సాధనాలు

దీనిని అందించింది [పాఠం 5](../lesson-5-hosted-agents-production/README.md) మీ హోస్ట్ చేసిన ఏజెంట్ నడుస్తోంది
మీ సంస్థకు అవసరమైన నిల్వ మరియు పాలనా విధానాలతో ఉత్పత్తి వాతావరణంలో. కానీ
పాఠం 4లోని ఏజెంట్‌ను తిరిగి చూడండి: ప్రతి సాధనం **హార్డ్‌కోడ్ చేయబడింది** లో `main.py` — Microsoft Learn MCP URL,
ఫైల్-సెర్చ్ వెక్టర్ స్టోర్ మొదలైనవి. ఇది ఒక ఏజెంట్‌కు పని చేస్తుంది. కానీ ఇది **విస్తరించదు** అనేక ఏజెంట్లు, బృందాలు ఉన్న
సంస్థకు.

ఈ పాఠం పరిచయం చేసేది **Microsoft Toolbox**: Foundryలో మీరు ఎంపిక చేసిన సాధనాల సమూహాన్ని నిర్వచించడానికి ఉపయోగించే విధానం
సాధనాలను **ఒకసారి**, వాటిని కేంద్రంగా నిర్వహించి **కేంద్రంగా**, ఏ ఏజెంట్‌కైనా అందించడానికి **ఒకే,
నియంత్రిత ఎండ్‌పాయింట్ ద్వారా**. ఈ [Toolbox సేవ సాధారణంగా అందుబాటులో ఉంది](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
వ్యక్తిగత సాధనాలు మరియు క్లయింట్ ఇంటిగ్రేషన్‌ల విడుదల స్థితి భిన్నంగా ఉండవచ్చు.

## అభ్యాస లక్ష్యాలు

ఈ పాఠం ముగిసే సమయానికి మీరు చేయగలిగేవి:

- Toolbox పరిష్కరించే సాధనాల గందరగోళ సమస్యను వివరించండి.
- Toolbox సాధనాలను ఎలా నిర్మించాలి, కనుగొనాలి, ఉపయోగించాలి, నియంత్రించాలి అనేది వివరించండి.
- **నిర్మించండి** Foundry SDKతో toolbox సంస్కరణను.
- **ఉపయోగించండి** ఒకే MCP ఎండ్‌పాయింట్ ద్వారా స్థానిక Microsoft Agent Framework ఏజెంట్ నుంచి toolboxను.
- వినియోగించండి **సంస్కరణ నిర్వహణను** ఏజెంట్ కోడ్ మార్పులు లేదా మళ్లీ డిప్లాయ్ చేయకుండానే సాధన మార్పులను విడుదల చేయడానికి.
- వర్తింపజేయండి **పాలనను**: RBAC, ఆధారాల ఇంజెక్షన్, రక్షణ నియమాల (RAI) విధానాలతో సహా.

---

## ముందస్తు అవసరాలు

1. పూర్తి చేసిన [పాఠం 4](../lesson-4-agentdeployment/README.md) మరియు సాధ్యమైతే
   [పాఠం 5](../lesson-5-hosted-agents-production/README.md).
2. ఒక **Microsoft Foundry** toolbox వనరులను సృష్టించి నిర్వహించడానికి అనుమతులు ఉన్న ప్రాజెక్ట్.
3. **Azure CLI** ప్రామాణీకరించబడి ఉండాలి: `az login`. నమూనా టోకెన్‌లను అభ్యర్థించేది
   `https://ai.azure.com/.default` మీ డెవలపర్ గుర్తింపును ఉపయోగించి.
4. **Python 3.12+** కోర్సు డిపెండెన్సీలు ఇన్‌స్టాల్ చేయబడి ఉండాలి (`python -m pip install -r requirements.txt`
   రిపాజిటరీ రూట్ నుంచి).
5. ఒక మోడల్ డిప్లాయ్‌మెంట్ (ఉదాహరణకు `gpt-5.1`). రూట్‌లో `.env`సెట్ చేయండి `FOUNDRY_PROJECT_ENDPOINT`
   మీ ప్రాజెక్ట్ ఎండ్‌పాయింట్‌కు, అలాగే `FOUNDRY_MODEL` ను **డిప్లాయ్‌మెంట్ పేరుకు**.

---

## 1. సమస్య: సాధనాల గందరగోళం

ఒక ఏజెంట్ అనేక సాధనాలపై ఆధారపడవచ్చు — REST APIలు, MCP సర్వర్‌లు, కనెక్టర్లు, ఫ్లోలు — వీటిలో ప్రతిదానికి
దాని స్వంత ప్రామాణీకరణ విధానం, బాధ్యత వహించే బృందం ఉంటాయి. సంస్థ అంతటా విస్తరించినప్పుడు:

- బృందాలు **అదే సాధనాలను మళ్లీ అమలు చేస్తాయి** స్వతంత్రంగా.
- **ఆధారాలు నకలవుతాయి** ఏజెంట్లు, రిపోల అంతటా.
- **పాలన అస్థిరంగా మారుతుంది** — ప్రతి ఏజెంట్ తనంతట తానే (అమలు చేస్తుంది లేదా మరచిపోతుంది) విధానాన్ని.
- ఉంది **తక్కువ దృశ్యమానత** ఏ సాధనాలు ఉన్నాయో, వాటిని ఎవరు ఉపయోగిస్తున్నారో తెలుసుకోవడంలో.

డెవలపర్లు ఆగిపోతారు — మోడల్‌లు సామర్థ్యం లేనివి కావడం వల్ల కాదు, కానీ **సాధనాల ఇంటిగ్రేషన్
అడ్డంకిగా మారుతుంది**.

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

సంస్థల్లో ఇప్పటికే మౌలిక సదుపాయాలు ఉన్నాయి — గేట్‌వేలు, ఆధారాల వాల్ట్‌లు, విధానాలు, పరిశీలన సామర్థ్యం.
లోటుగా ఉన్నది, వీటన్నింటినీ ఒకటిగా ప్యాకేజీ చేసే డెవలపర్ అనుభవం **మళ్లీ ఉపయోగించదగినదిగా,
కనుగొనదగినదిగా, డిఫాల్ట్‌గా నియంత్రితంగా**. అదే Toolbox.

---

## 2. Toolbox అంటే ఏమిటి

ఒక **Toolbox** అనేది **నిర్వహిత Foundry వనరు**. మీరు ఎంపిక చేసిన సాధనాల సమూహాన్ని ఒకసారి నిర్వచించి, వాటిని నిర్వహించవచ్చు
Foundryలో కేంద్రంగా, వాటిని అందించవచ్చు **ఒకే MCP-అనుకూల ఎండ్‌పాయింట్ ద్వారా** దేనినైనా ఏ
ఏజెంట్ అయినా ఉపయోగించగలదు. రన్‌టైమ్‌లో ప్లాట్‌ఫారమ్ నిర్వహించేవి **ఆధారాల ఇంజెక్షన్, టోకెన్ రిఫ్రెష్, అలాగే
సంస్థ విధానాల అమలు**.

Toolbox నిర్వహిత వనరు కాబట్టి, మీరు సాధనాలను జోడించవచ్చు, తీసివేయవచ్చు లేదా మళ్లీ కాన్ఫిగర్ చేయవచ్చు **లేకుండానే
మీ ఏజెంట్‌లో కోడ్ మార్చడం** — ఏజెంట్ ఎల్లప్పుడూ అదే ఎండ్‌పాయింట్‌కు కనెక్ట్ అవుతుంది.

ఈ [Toolbox అవలోకనం](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
సాధనాలతో పని చేసే నాలుగు మార్గాలను వివరిస్తుంది:

| స్తంభం | ఇది ఏమి సాధ్యం చేస్తుంది |
|--------|-----------------|
| **నిర్మించడం** | సాధనాలను ఎంచుకుని, వాటి కనెక్షన్‌లను కాన్ఫిగర్ చేసి, ఒక సంస్కరణను ప్రచురించండి. |
| **కనుగొనడం** | ప్రతి మోడల్ అభ్యర్థనలో ప్రతి నిర్వచనాన్ని జాబితా చేయకుండా, సంబంధిత సాధనాలను కనుగొనడానికి సాధన శోధనను ఉపయోగించండి. |
| **వినియోగించడం** | సాధనాలను కనుగొని పిలవడానికి ఏజెంట్‌ను ఒక MCP-అనుకూల ఎండ్‌పాయింట్‌కు కనెక్ట్ చేయండి. |
| **పాలన** | యాక్సెస్, విధానాలు, సంస్కరణ ప్రమోషన్‌ను కేంద్రంగా నిర్వహించండి. |

వినియోగ ఇంటర్‌ఫేస్ **ఓపెన్**: ఏ MCP-అనుకూల రన్‌టైమ్ లేదా క్లయింట్ అయినా toolboxను ఉపయోగించవచ్చు —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio లేదా
కస్టమ్ కోడ్.

Toolboxలు ఏజెంట్ రకాలన్నింటికీ భాగస్వామ్యంగా ఉంటాయి; హోస్ట్ చేసిన ఏజెంట్లకే పరిమితం కావు.
Microsoft Copilot harnessను ఉపయోగించే prompt agent **(ప్రివ్యూ)** toolboxను పిలవగలదు, కానీ దాని స్వంత
ఇన్‌స్టెన్స్ గుర్తింపుకు అవసరమైనది **Foundry User** ప్రాజెక్ట్‌లోని పాత్ర; ఇది మీ వినియోగదారు పాత్రకు వేరుగా ఉంటుంది.
ఏజెంట్ ఉనికిలోకి వచ్చిన తర్వాతే ఆ పాత్రను కేటాయించండి; చూడండి
[harness గుర్తింపు ముందస్తు అవసరాలు](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolboxలో ఉండగల సాధనాల రకాలు

వెబ్ శోధన · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **ఏజెంట్-నుంచి-ఏజెంట్
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill సూచనలు (ప్రివ్యూ), అలాగే
**రక్షణ నియమం (RAI) విధానం** toolbox స్థాయిలో వర్తింపజేయబడుతుంది.

> **చిట్కా:** సారూప్య సాధనాలను మోడల్ గుర్తించగలిగేలా ప్రత్యేకమైన పేర్లు, స్పష్టమైన వివరణలు ఉపయోగించండి.
> చూడండి [toolbox మార్గదర్శిని](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> సాధనాలు, ప్రాంతాలు, మోడల్‌లు, క్లయింట్‌ల వారీగా మద్దతు వివరాల కోసం.

---

## 3. Toolboxను నిర్మించండి

కోర్సు యొక్క `azure-ai-projects` ప్యాకేజీతో, ఉపయోగించండి `project.toolboxes.create_version` మరియు ఒక
toolbox-ప్రత్యేక సాధన తరగతి. కింది ఉదాహరణ చదవడానికి మాత్రమే అనుమతించే
Microsoft Learn డాక్యుమెంటేషన్ శోధనను కలిగిన సంస్కరణను ప్రచురిస్తుంది. **దీన్ని అమలు చేస్తే మీ Foundry ప్రాజెక్ట్‌లో వ్రాయబడుతుంది**. మీకు ఇప్పటికే
ఒక toolbox ఉంటే, ఈ దశను దాటవేసి దాని వినియోగదారు ఎండ్‌పాయింట్‌ను ఉపయోగించండి.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

పబ్లిక్ Learn MCP సర్వర్‌కు దిగువస్థాయి ఆధారం అవసరం లేదు. రక్షిత సర్వర్ కోసం,
Foundry **కనెక్షన్‌ను** కాన్ఫిగర్ చేసి దాన్ని సూచించండి `project_connection_id`; మీ ఏజెంట్‌లో API
కీని పెట్టవద్దు. REST APIని ఉపయోగించి కూడా toolboxలను నిర్వహించవచ్చు, `azd`, లేదా Foundry Toolkitని ఉపయోగించవచ్చు.

---

## 4. మీ ఏజెంట్ నుంచి toolboxను వినియోగించండి

Toolbox ఒక **MCP ఎండ్‌పాయింట్‌ను**. అందిస్తుంది. దీనికి రెండు విధానాలు ఉన్నాయి:

| పాత్ర | ఎండ్‌పాయింట్ | ఎప్పుడు ఉపయోగించాలి |
|------|----------|-------------|
| **Toolbox వినియోగదారు** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | ఏజెంట్‌లను కనెక్ట్ చేయండి. ఎల్లప్పుడూ అందించేది **డిఫాల్ట్ సంస్కరణను**. |
| **Toolbox డెవలపర్** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | ప్రమోట్ చేయడానికి ముందు ఒక నిర్దిష్ట సంస్కరణను పరీక్షించండి. |

> **ఏజెంట్‌లను కనెక్ట్ చేయండి *వినియోగదారు* ఎండ్‌పాయింట్‌కు.** ఇది ఎల్లప్పుడూ డిఫాల్ట్ సంస్కరణను అందిస్తుంది కాబట్టి, మీరు
> కొత్త సంస్కరణలను ప్రమోట్ చేయవచ్చు **ఏజెంట్ కోడ్ మార్చకుండా లేదా మళ్లీ డిప్లాయ్ చేయకుండా**.

### స్థానిక ఏజెంట్‌ను కనెక్ట్ చేయండి

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) ఉపయోగిస్తుంది `FoundryToolbox`, దీనిని అందించేది
ప్రి-రిలీజ్ `agent-framework-foundry-hosting` ప్యాకేజీ. మోడల్ సేవ పిలిచే హోస్ట్ చేసిన MCP సాధనానికి భిన్నంగా,
ఈ అడాప్టర్ మీ ఏజెంట్ ప్రాసెస్‌లో నడుస్తుంది. ఇది ప్రామాణీకరిస్తుంది **రెండింటినీ** సాధనాల గుర్తింపును, సాధనాల కాల్‌లను
మరియు toolboxలోని ప్రతి సాధన ఆమోద సెట్టింగ్‌లను Agent Framework ఆమోద అభ్యర్థనలకు మ్యాప్ చేస్తుంది.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

మీ రూట్‌లో ఈ వేరియబుళ్లను సెట్ చేయండి `.env`. మీ స్వంత toolbox యొక్క విశ్వసనీయ HTTPS ఎండ్‌పాయింట్‌ను ఉపయోగించండి:
అడాప్టర్ ఆ URLకు Foundry బేరర్ టోకెన్‌ను పంపుతుంది.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **ముందుగా ధృవీకరించండి.** దీనితో ప్రామాణీకరించిన MCP క్లయింట్‌ను ఉపయోగించండి **సంస్కరణ-ప్రత్యేక** ఎండ్‌పాయింట్‌తో పాటు
> `tools/list` సాధనాల పేర్లను పరిశీలించడానికి. జాబితా కనిపించడం అనేది గుర్తింపునే నిర్ధారిస్తుంది, దిగువస్థాయి యాక్సెస్‌ను కాదు: సంస్కరణను ప్రమోట్ చేయడానికి ముందు
> చదవడానికి మాత్రమే అనుమతించే సాధన కాల్‌ను పరీక్షించండి.

### వినియోగ నమూనాను అమలు చేయండి

రిపాజిటరీ రూట్ నుంచి:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

పోర్ట్ **8096**. కోసం చూపించిన స్థానిక DevUI URLను తెరవండి
ప్రాంప్ట్ వస్తే, మీ
టెర్మినల్‌లో చూపించిన DevUI టోకెన్‌ను ఉపయోగించండి; అది ఈ స్థానిక సెషన్‌కు మాత్రమే. పై ఉదాహరణ కోసం, “Microsoft
Learnలో Foundry toolboxకు అవసరమైన ముందస్తు అంశాలను శోధించండి” అని అడగండి. ఆమోదించే ముందు సాధన పేరు, ఆర్గ్యుమెంట్‌లను సమీక్షించండి. గుర్తింపు లేదా కాల్ తిరిగి ఇస్తే `401` లేదా `403`, ఏ గుర్తింపు
toolboxను యాక్సెస్ చేస్తుందో, అలాగే ఏ కనెక్షన్ దాని దిగువస్థాయి సేవను యాక్సెస్ చేస్తుందో వేరువేరుగా తనిఖీ చేయండి.

నమూనా వైరింగ్‌ను తనిఖీ చేయడానికి **Azure లేకుండా**, అమలు చేయండి `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
ఇది Foundry ప్రాజెక్ట్‌ను కాకుండా loopback MCP సర్వర్‌ను, కృత్రిమ టోకెన్‌ను ఉపయోగిస్తుంది.

---

## 5. సంస్కరణ నిర్వహణ: సాధన మార్పులను సురక్షితంగా విడుదల చేయండి

మార్పులు ఎప్పుడు అమల్లోకి రావాలో Toolbox సంస్కరణ నిర్వహణ మీకు స్పష్టమైన నియంత్రణ ఇస్తుంది:

1. **సృష్టించండి** నవీకరించిన సాధన సమూహంతో కొత్త toolbox సంస్కరణను.
2. **పరీక్షించండి** దాన్ని సంస్కరణ-ప్రత్యేక (డెవలపర్) ఎండ్‌పాయింట్‌తో.
3. **ప్రమోట్ చేయండి** దాన్ని `default_version` మీరు సిద్ధమైనప్పుడు.

దానికి అనుసంధానమైన ప్రతి ఏజెంట్ **వినియోగదారు** ఎండ్‌పాయింట్ ఆటోమేటిక్‌గా ప్రమోట్ చేసిన సంస్కరణను పొందుతుంది — **కోడ్
మార్పులు లేకుండా, మళ్లీ డిప్లాయ్ చేయకుండా**. (మీరు సృష్టించే మొదటి సంస్కరణ ఆటోమేటిక్‌గా డిఫాల్ట్‌కు ప్రమోట్ అవుతుంది.)

ఇది సాధన పాలనలో బ్లూ/గ్రీన్ డిప్లాయ్‌కు సమానం: మార్పును వేరుగా ధృవీకరించి,
ఆపై వినియోగదారులందరికీ ఒకేసారి డిఫాల్ట్‌ను మార్చండి.

---

## 6. పాలన: Toolbox నియంత్రణను ఎలా మెరుగుపరుస్తుంది

Toolbox **డిఫాల్ట్‌గా నియంత్రితమవుతుంది**. మీరు తెలుసుకోవాల్సిన పాలనా నియంత్రణలు:

- **RBAC.** ఈ పాత్రను కేటాయించండి **Foundry User** toolbox ప్రాజెక్ట్‌లోని పాత్రను **డెవలపర్‌కు** సంస్కరణలను నిర్వహించే, అలాగే
  OAuth ఫ్లోలలో, ప్రతి **తుది వినియోగదారుకు** ఎవరి గుర్తింపు ప్రాక్సీ చేయబడుతుందో.
  Prompt agentలకు వాటి స్వంత ఇన్‌స్టెన్స్ గుర్తింపుపైనా ఈ పాత్ర కేటాయింపు అవసరం. హోస్ట్ చేసిన ఏజెంట్‌లకు,
  మీ డెవలపర్ అనుమతులు రన్‌టైమ్‌కూ వర్తిస్తాయని అనుకోకుండా, కాల్ చేసే గుర్తింపు, కనెక్షన్ ప్రామాణీకరణ అవసరాలను
  ధృవీకరించండి.
- **కేంద్రికృత ఆధారాలు.** సాధన ఆధారాలు Foundry **కనెక్షన్‌లలో ఉంటాయి**, ఏజెంట్ కోడ్‌లో కాదు
  లేదా `.env` ఫైళ్లలో. ప్లాట్‌ఫారమ్ రన్‌టైమ్‌లో వాటిని ఇంజెక్ట్ చేసి టోకెన్‌లను రిఫ్రెష్ చేస్తుంది.
- **రక్షణ నియమాలు (RAI విధానం).** ఒక పేరుగల బాధ్యతాయుత AI విధానాన్ని toolbox సంస్కరణకు జోడించండి
  `policies.rai_config.rai_policy_name`. ఇది **toolbox స్థాయిలో**, ఏదైనా
  మోడల్-స్థాయి కంటెంట్ ఫిల్టర్‌కు స్వతంత్రంగా, సాధన ఇన్‌పుట్‌లు, అవుట్‌పుట్‌లను పరిశీలిస్తూ నడుస్తుంది.
- **MCP ఆమోదం.** `tools/list` ప్రతి సాధన విధానాన్ని నివేదిస్తుంది. అయితే toolbox ఎండ్‌పాయింట్ **చేయదు**
  నిరోధించదు `tools/call` కోసం `require_approval="always"`: **ఏజెంట్ రన్‌టైమ్** ప్రతి కాల్‌కు ముందు నిలిపి, వేచి ఉండాలి
  వినియోగదారు నిర్ణయం కోసం. అడాప్టర్ మెటాడేటా విధానాన్ని “ఎప్పుడూ అవసరం లేదు” అనే பொதுவான அமைப்பால் மீற வேண்டாம். చూడండి
  . [సాధన ఆமోదத்தை அமல்படுத்தவும்](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **தனியார் நெட்வொர்க்கிங்.** தங்கள் நெட்வொர்க்கிற்குள் போக்குவரத்தை
  வைத்திருக்க வேண்டிய நிறுவனங்களுக்காக Toolbox மெய்நிகர் நெட்வொர்க் அமைப்புகளை ஆதரிக்கிறது.
- **காட்சிப்படுத்தல்.** சாதனங்கள் மையமாக பட்டியலிடப்படுவதால், இறுதியாக என்னென்ன
  உள்ளன, அவற்றை யார் பயன்படுத்துகிறார்கள் என்பதற்கான பட்டியல் கிடைக்கும்.

---

## செய்முறைப் பயிற்சிகள்

1. **பாடம் 4-ஐ மறுசீரமைக்கவும்.** பாடம் 4 ஏஜென்ட் Microsoft Learn MCP கருவியை ஹார்ட்கோட் செய்கிறது. அந்த கருவியை
   ஒரு toolbox-க்கு மாற்றி, `agent-tools` அதைச் சுட்டுமாறு `main.py` toolbox consumer
   எண்ட்பாயிண்ட்டுக்கு மாற்றுவது எப்படி என்று திட்டமிடுங்கள். இதில் என்ன மாறும் `main.py`? அதில் இனி எது இருக்காது?
2. **ஒரு பதிப்பு உயர்வைத் திட்டமிடுங்கள்.** ஐந்து ஏஜென்ட்கள் பயன்படுத்தும் நேரடி toolbox-க்கு Web Search கருவியைச் சேர்க்க வேண்டும்.
   உருவாக்கு → சோதனை → உயர்த்து என்ற வரிசையை விவரித்து, அந்த ஐந்து ஏஜென்ட்களில் எதையும் ஏன்
   மீண்டும் டிப்ளாய் செய்ய வேண்டியதில்லை என்பதை விளக்குங்கள்.
3. **அங்கீகார அடையாளங்களைத் தேர்ந்தெடுக்கவும்.** OAuth-அடிப்படையிலான MCP கருவியை ஒரு
   toolbox வழியாக அழைக்கும் ஹோஸ்ட் செய்யப்பட்ட ஏஜென்டுக்கு, எந்த அடையாளங்களுக்கு **Foundry User** பங்கு தேவை, ஏன் என்று பட்டியலிடுங்கள்.
4. **காப்பு விதி அமைப்பு.** மாடல்-நிலை உள்ளடக்க வடிகட்டிக்கும்
   toolbox காப்பு விதிக்கும் உள்ள வேறுபாட்டை விளக்கி, குறிப்பாக toolbox காப்பு விதி தேவைப்படும் ஒரு சூழலைக் குறிப்பிடுங்கள்.

---

## தொடர்புடையது: திறன்கள்

ஒரு toolbox பகிர்வது **கருவிகளை** (ஏஜென்ட் அழைக்கக்கூடிய అంశங்கள்). ஒரு **திறன்** பகிர்வது **வழிமுறைகளை** (ஏஜென்ட் பின்பற்றும் அறிவின் பதிப்பு செய்யப்பட்ட தொகுப்பு). [పాఠం 14](../lesson-14-memory-and-skills/README.md) (ప్రివ్యూ) ఈ రెండింటినీ పోల్చి, ఒక నైపుణ్యాన్ని ఎలా సృష్టించి సంస్కరణలు చేయాలో చూపిస్తుంది.

---

## వనరులు

- [Foundryలో toolboxను సృష్టించడం, పరీక్షించడం, డిప్లాయ్ చేయడం](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [సాధనాల కేటలాగ్ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry ప్రొవైడర్ (సాధనాలు)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [రక్షణ నియమాల అవలోకనం](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Codeలో Foundryతో ప్రారంభించండి (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service అవలోకనం](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Serviceలో Prompt agentలు](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt agentలతో Microsoft Copilot harnessను ఉపయోగించండి (ప్రివ్యూ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ప్రకటన మరియు హోస్ట్ చేసిన ఏజెంట్‌ల స్థితిస్థాపకత](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studioలో Microsoft Copilot harness ఆధారిత ఏజెంట్‌లు](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot కోసం డిక్లరేటివ్ మరియు కస్టమ్ ఇంజిన్ ఏజెంట్లను పోల్చండి](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Serviceతో Microsoft Agent Framework ఇంటిగ్రేషన్](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**మునుపటి:** [పాఠం 5 — ప్రొడక్షన్‌లో హోస్ట్ చేయబడిన ఏజెంట్లు](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **తదుపరి:** [పాఠం 7 — బహుళ-ఏజెంట్ & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->