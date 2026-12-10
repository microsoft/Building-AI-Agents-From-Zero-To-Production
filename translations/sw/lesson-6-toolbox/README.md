# Somo la 6: Microsoft Toolbox — Zana Zinazodhibitiwa kwa Ajenti

Kufikia [Somo la 5](../lesson-5-hosted-agents-production/README.md) ajenti yako inayopangishwa inaendeshwa katika
mazingira ya uzalishaji ikiwa na usanidi wa hifadhi na udhibiti unaohitajika na shirika lako. Lakini angalia tena
ajenti ya Somo la 4: kila zana ilikuwa **imeandikwa moja kwa moja** ndani ya `main.py` — URL ya Microsoft Learn MCP, hifadhi ya vekta ya utafutaji wa faili, na
kadhalika. Hilo linafanya kazi kwa ajenti moja. Haliwezi **kupanuka** kwa
shirika lenye ajenti na timu nyingi.

Somo hili linatambulisha **Microsoft Toolbox**: njia ambayo Foundry hukuruhusu kufafanua mkusanyiko ulioteuliwa wa
zana **mara moja**, kuzisimamia **katikati**, na kuzipatia ajenti yoyote kupitia **nukta moja ya mwisho
inayodhibitiwa**.

## Malengo ya Kujifunza

Mwisho wa somo hili utaweza:

- Kueleza tatizo la kuenea kwa zana ambalo Toolbox hutatua.
- Kueleza nguzo za **Kujenga** na **Kutumia** na aina za zana ambazo toolbox inaweza kuwa nazo.
- **Kujenga** toleo la toolbox kwa kutumia Foundry SDK.
- **Kutumia** toolbox kutoka kwa ajenti inayopangishwa ya Microsoft Agent Framework kupitia nukta moja ya mwisho ya MCP.
- Kutumia **usimamizi wa matoleo** kusambaza mabadiliko ya zana bila kubadilisha msimbo wa ajenti au kuisambaza upya.
- Kutumia **udhibiti**: sera za RBAC, uingizaji wa vitambulisho, na kinga (RAI) .

---

## Mahitaji ya Awali

1. Umekamilisha [Somo la 4](../lesson-4-agentdeployment/README.md) na ikiwezekana
   [Somo la 5](../lesson-5-hosted-agents-production/README.md).
2. Mradi wa **Microsoft Foundry** wenye ruhusa ya kuunda na kusimamia rasilimali za toolbox.
3. **Azure CLI** iliyothibitishwa: `az login`. API za Foundry toolbox zinahitaji
   `https://ai.azure.com/.default` wigo wa tokeni (ulioonyeshwa katika msimbo hapa chini).
4. **Python 3.12+** iliyo na vitegemezi vya kozi vilivyosakinishwa (`pip install -r ../requirements.txt`).
5. Usambazaji wa modeli wa sasa ambao haujaondolewa (kwa mfano `gpt-5.1`). Epuka GPT-4o iliyoondolewa / GPT-4.1.

---

## 1. Tatizo: kuenea kwa zana

Ajenti moja inaweza kutegemea zana nyingi — REST API, seva za MCP, viunganishi na mitiririko — kila moja
ikiwa na modeli yake ya uthibitishaji na timu inayoiwajibikia. Kadiri matumizi yanavyoongezeka katika shirika:

- Timu **hutekeleza upya zana zilezile** bila kutegemeana.
- **Vitambulisho hunakiliwa** katika ajenti na hazina za msimbo.
- **Udhibiti hauwi thabiti** — kila ajenti hutekeleza (au husahau) sera yenyewe.
- Kuna **mwonekano mdogo** wa zana zilizopo au wanaozitumia.

Wasanidi husimama — si kwa sababu modeli hazina uwezo, bali kwa sababu **uunganishaji wa zana unakuwa
kikwazo**.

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

Mashirika tayari yana miundombinu — lango, hifadhi za vitambulisho, sera na uwezo wa kufuatilia mifumo.
Kilichokosekana ni njia ya wasanidi kuviweka pamoja kuwa kitu **kinachoweza kutumiwa tena,
kupatikana kwa urahisi, na kudhibitiwa kwa chaguomsingi**. Hiyo ndiyo Toolbox.

---

## 2. Toolbox ni nini

Neno **Toolbox** linamaanisha **rasilimali inayosimamiwa ya Foundry**. Unafafanua mkusanyiko ulioteuliwa wa zana mara moja,
unazisimamia katikati katika Foundry, na kuzipatia wengine kupitia **nukta moja ya mwisho inayooana na MCP** ambayo
ajenti yoyote inaweza kutumia. Wakati wa utekelezaji jukwaa hushughulikia **uingizaji wa vitambulisho, uonyeshaji upya wa tokeni, na
utekelezaji wa sera za shirika**.

Kwa kuwa toolbox ni rasilimali inayosimamiwa, unaweza kuongeza, kuondoa au kusanidi upya zana **bila
kubadilisha msimbo wa ajenti yako** — ajenti huunganishwa daima na nukta ileile ya mwisho.

Toolbox hushughulikia mzunguko wa maisha wa zana kupitia nguzo nne; **Kujenga** na **Kutumia** zinapatikana
kwa sasa:

| Nguzo | Hali | Inachowezesha |
|--------|--------|-----------------|
| **Kujenga** | Inapatikana sasa | Chagua zana, sanidi uthibitishaji katikati, na uchapishe toolbox inayoweza kutumiwa tena na timu yoyote. |
| **Kutumia** | Inapatikana sasa | Unganisha ajenti yoyote na nukta moja ya mwisho inayooana na MCP ili kugundua na kuita zana zote katika toolbox kwa mabadiliko yanayotokea. |

Njia ya kutumia iko **wazi**: mazingira au kiteja chochote kinachooana na MCP kinaweza kutumia toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio, au
msimbo maalum.

### Aina za zana ambazo toolbox inaweza kuwa nazo

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · marejeleo ya ujuzi, pamoja na
**sera ya kinga (RAI) ya udhibiti** inayotumika katika tabaka la toolbox.

> **Kidokezo:** Ongeza `description` kwa **kila** zana ili modeli iweze kuchagua iliyo sahihi. Toolbox
> inaruhusu zaidi kabisa **zana moja isiyo na jina kwa kila aina** — kipe kila kielelezo cha ziada cha aina ileile
> cha kipekee `name`, la sivyo utapata hitilafu ya `invalid_payload` .

---

## 3. Jenga toolbox

Toolbox zinasimamiwa kwa Foundry SDK (Python/.NET/JavaScript), REST API, `azd`, na
**Microsoft Foundry Toolkit for VS Code**. Huu hapa ni muundo wa Python (`azure-ai-projects`) :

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

Angalia kile ambacho **hufanyi** : hakuna siri ndani ya ajenti. Vitambulisho vinahifadhiwa na
**muunganisho** (`project_connection_id`) wa Foundry na kuingizwa na jukwaa wakati wa kuita.

> **Dokezo la onyesho la awali.** Uwezo wa **kusimamia** (kuunda/kusasisha matoleo) ya Toolbox ni wa onyesho la awali.
> Operesheni za `project.toolboxes.*` zilizoonyeshwa hapo juu zinapatikana katika miundo ya SDK ya onyesho la awali, REST API, `azd`,
> na **Foundry Toolkit for VS Code** — **hazimo** katika toleo lililobandikwa la `azure-ai-projects` linalotumika
> sehemu nyingine za kozi hii. Chukulia kipande cha msimbo hapo juu kama muundo wa hatua ya Kujenga; kwa
> njia ya kubofya hatua kwa hatua, unda toolbox katika **tovuti ya Foundry** au **Foundry Toolkit**. Hatua ya
> **Kutumia** hapa chini inafanya kazi na SDK iliyobandikwa ya kozi kwa sasa.

---

## 4. Tumia toolbox kutoka kwa ajenti yako

Toolbox hutoa **nukta ya mwisho ya MCP**. Kuna miundo miwili:

| Jukumu | Nukta ya mwisho | Wakati wa kutumia |
|------|----------|-------------|
| **Mtumiaji wa toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Unganisha ajenti. Daima hutoa **toleo la chaguomsingi**. |
| **Msanidi wa toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Jaribu toleo mahususi kabla ya kulifanya kuwa chaguomsingi. |

> **Unganisha ajenti kwenye nukta ya mwisho ya *mtumiaji* wa toolbox.** Kwa kuwa daima hutoa toleo la chaguomsingi,
> unaweza kufanya matoleo mapya kuwa chaguomsingi **bila kubadilisha msimbo wa ajenti au kuisambaza upya**.

### Kuunganisha na ajenti inayopangishwa ya Microsoft Agent Framework

Kumbuka kwamba ajenti ya Somo la 4 iliongeza zana moja ya MCP iliyoandikwa moja kwa moja kwa kutumia `client.get_mcp_tool(...)`. Ukiwa na
Toolbox badala yake unaelekeza **moja** `MCPStreamableHTTPTool` kwenye nukta ya mwisho ya toolbox — na ajenti
inapata **kila** zana katika toolbox, inayodhibitiwa katikati:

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

Ya kulingana `.env` (kumbuka: tumia modeli **ya sasa** kama `gpt-5.1`, **si** iliyoondolewa
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **Thibitisha kwanza.** Kabla ya kuunganisha ajenti nzima, unganisha SDK ya kiteja cha MCP (`pip install mcp`) kwenye
> nukta ya mwisho **mahususi ya toleo** na uorodheshe zana ili kuthibitisha kwamba zinapakiwa kama inavyotarajiwa.

### Endesha sampuli ya matumizi

Somo hili lina sampuli inayoweza kuendeshwa ya upande wa matumizi, [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). Inatumia
muundo uleule wa `FoundryChatClient.get_mcp_tool(...)` uliojifunza katika Somo la 2, lakini inaelekeza
zana moja ya MCP kwenye nukta ya mwisho ya **toolbox** yako — hivyo ajenti inapata kila zana inayodhibitiwa katika toolbox:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

Fungua URL ya `http://localhost:8096` iliyochapishwa na uulize swali linalotumia mojawapo ya
zana za toolbox yako. Ongeza au boresha zana kwenye toolbox kisha uulize tena — **bila kubadilisha
msimbo huu** — ili kuona udhibiti wa kati na usimamizi wa matoleo ukifanya kazi.

---

## 5. Usimamizi wa matoleo: sambaza mabadiliko ya zana kwa usalama

Usimamizi wa matoleo wa Toolbox unakupa udhibiti wa wazi wa wakati mabadiliko yanapoanza kutumika:

1. **Unda** toleo jipya la toolbox lenye mkusanyiko wa zana uliosasishwa.
2. **Lijaribu** dhidi ya nukta ya mwisho ya (msanidi) iliyo mahususi kwa toleo.
3. **Lifanye** kuwa `default_version` ukiwa tayari.

Kila ajenti iliyoelekezwa kwenye nukta ya mwisho ya **mtumiaji** inachukua toleo lililofanywa chaguomsingi kiotomatiki — **hakuna
mabadiliko ya msimbo wala usambazaji upya**. (Toleo la kwanza unalounda hufanywa kuwa chaguomsingi kiotomatiki.)

Hii ni sawa na usambazaji wa blue/green katika udhibiti wa zana: unathibitisha mabadiliko kando,
kisha unabadilisha chaguomsingi kwa watumiaji wote kwa wakati mmoja.

---

## 6. Udhibiti: jinsi Toolbox inavyoboresha udhibiti

Toolbox **inadhibitiwa kwa chaguomsingi**. Njia za udhibiti unazopaswa kujua:

- **RBAC.** Toa jukumu la **Foundry User** kwenye mradi kwa kila utambulisho: **msanidi** ambaye
  husimamia matoleo ya toolbox, **utambulisho unaosimamiwa wa ajenti** (kwa ajenti zinazopangishwa zinazopiga zana wakati wa
  utekelezaji), na, kwa mitiririko ya OAuth, **mtumiaji wa mwisho** ambaye utambulisho wake hupitishwa kwa niaba yake.
- **Vitambulisho vya kati.** Vitambulisho vya zana huhifadhiwa katika **miunganisho**, ya Foundry, si katika msimbo wa ajenti
  au faili za `.env` . Jukwaa huviingiza na kuonyesha upya tokeni wakati wa utekelezaji.
- **Kinga (sera ya RAI).** Ambatisha sera ya AI inayowajibika yenye jina kwa toleo la toolbox kupitia
  `policies.rai_config.rai_policy_name`. Inatekelezwa katika **tabaka la toolbox**, bila kutegemea
  kichujio chochote cha maudhui katika ngazi ya modeli, ikichunguza ingizo na matokeo ya zana.
- **Idhini ya MCP.** Kwa kila zana, `require_approval` hudhibiti ikiwa mwito wa zana ya MCP unahitaji idhini —
  dhana ileile ya mtiririko wa idhini uliyoiona katika [Somo la 5 §7](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **Mitandao ya faragha.** Toolbox inasaidia usanidi wa mtandao pepe kwa mashirika ambayo
  huweka trafiki ndani ya mtandao wao.
- **Mwonekano.** Kwa kuwa zana zimeorodheshwa katikati, hatimaye unapata orodha ya
  zilizopo na wanaozitumia.

---

## Mazoezi ya vitendo

1. **Rekebisha muundo wa Somo la 4.** Ajenti ya Somo la 4 ina zana ya Microsoft Learn MCP iliyoandikwa moja kwa moja. Eleza kwa muhtasari jinsi
   ungehamisha zana hiyo hadi kwenye toolbox ya `agent-tools` na kuelekeza upya `main.py` kwenye nukta ya mwisho ya mtumiaji
   wa toolbox. Ni nini kinachobadilika katika `main.py`? Ni nini hakihifadhiwi tena hapo?
2. **Panga ongezeko la toleo.** Unahitaji kuongeza zana ya Web Search kwenye toolbox inayotumika na
   ajenti tano. Eleza mfuatano wa kuunda → kujaribu → kufanya chaguomsingi na ueleze kwa nini hakuna ajenti kati ya hizo tano
   inayohitaji kusambazwa upya.
3. **Chagua utambulisho wa uthibitishaji.** Kwa ajenti inayopangishwa inayopiga zana ya MCP inayotumia OAuth kupitia
   toolbox, orodhesha utambulisho unaohitaji jukumu la **Foundry User** na sababu yake.
4. **Uwekaji wa kinga.** Eleza tofauti kati ya kichujio cha maudhui cha ngazi ya modeli na
   kinga ya toolbox, na utoe mfano mmoja unaohitaji kinga ya toolbox hasa.

---

## Rasilimali

- [Unda, jaribu na usambaze toolbox katika Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Katalogi ya zana — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — mtoa huduma wa Microsoft Foundry (zana)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Muhtasari wa kinga](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Anza kutumia Foundry katika VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**Iliyotangulia:** [Somo la 5 — Ajenti Zinazopangishwa za Uzalishaji](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Inayofuata:** [Somo la 7 — Ajenti Nyingi na A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->