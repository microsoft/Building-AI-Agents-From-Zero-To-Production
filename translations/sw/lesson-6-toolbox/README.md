# Somo la 6: Microsoft Toolbox — Zana Zinazosimamiwa kwa Ajenti

Na [Somo la 5](../lesson-5-hosted-agents-production/README.md) ajenti yako inayopangishwa inaendeshwa katika
uzalishaji ikiwa na usanidi wa hifadhi na usimamizi unaohitaji shirika lako. Lakini angalia tena
ajenti ya Somo la 4: kila zana ilikuwa **imewekwa moja kwa moja** ndani ya `main.py` — URL ya Microsoft Learn MCP, hifadhi ya vekta ya utafutaji wa faili, na kadhalika. Hilo hufanya kazi kwa ajenti moja. Lakini
halina **uwezo wa** kupanuka kwa
shirika lenye ajenti na timu nyingi.

Somo hili linaanzisha **Microsoft Toolbox**: njia ambayo Foundry hukuwezesha kufafanua seti teule ya
zana **mara moja**, kuzisimamia **kati**, na kuzifikisha kwa ajenti yoyote kupitia sehemu moja ya mwisho **inayosimamiwa
na sera**. Huduma ya [Toolbox inapatikana kwa ujumla](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
zana mahususi na miunganisho ya wateja inaweza kuwa na hali tofauti ya uchapishaji.

## Malengo ya Kujifunza

Mwisho wa somo hili utaweza:

- Kueleza tatizo la wingi wa zana ambalo Toolbox hutatua.
- Kueleza jinsi ya kuunda, kugundua, kutumia na kusimamia zana za toolbox.
- **Kuunda** toleo la toolbox kwa kutumia Foundry SDK.
- **Kutumia** toolbox kutoka kwa ajenti ya ndani ya Microsoft Agent Framework kupitia sehemu moja ya mwisho ya MCP.
- Kutumia **matoleo** kusambaza mabadiliko ya zana bila kubadilisha msimbo wa ajenti au kuisambaza upya.
- Kutumia **usimamizi**: wa RBAC, uwekaji wa vitambulisho na sera za ulinzi (za RAI) .

---

## Mahitaji ya Awali

1. Kukamilisha [Somo la 4](../lesson-4-agentdeployment/README.md) na ikiwezekana
   [Somo la 5](../lesson-5-hosted-agents-production/README.md).
2. Mradi wa **Microsoft Foundry** wenye ruhusa ya kuunda na kusimamia rasilimali za toolbox.
3. **Azure CLI** imeingia: `az login`. Mfano unaomba tokeni za
   `https://ai.azure.com/.default` kwa kutumia utambulisho wako wa msanidi programu.
4. **Python 3.12+** ikiwa na vitegemezi vya kozi vilivyosakinishwa (`python -m pip install -r requirements.txt`
   kutoka kwenye mzizi wa hazina).
5. Usambazaji wa modeli (kwa mfano `gpt-5.1`). Katika mzizi `.env`, weka `FOUNDRY_PROJECT_ENDPOINT`
   kwenye mwisho wa mradi wako na `FOUNDRY_MODEL` kwenye **jina la usambazaji**.

---

## 1. Tatizo: wingi wa zana

Ajenti moja inaweza kutegemea zana nyingi — API za REST, seva za MCP, viunganishi na mtiririko wa kazi — kila moja
ikiwa na modeli yake ya uthibitishaji na timu inayomiliki. Unapopanua matumizi katika shirika:

- Timu **huunda upya zana zilezile** kwa kujitegemea.
- **Vitambulisho hujirudia** katika ajenti na hazina mbalimbali.
- **Usimamizi wa sera huwa usio thabiti** — kila ajenti hutekeleza (au kusahau) sera kivyake.
- Kuna **mwonekano mdogo** wa zana zilizopo au watumiaji wake.

Wasanidi programu hukwama — si kwa sababu modeli hazina uwezo, bali kwa sababu **muunganisho wa zana huwa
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

Biashara tayari zina miundombinu — lango, hifadhi za vitambulisho, sera na ufuatiliaji.
Kilichokosekana ni uzoefu wa msanidi programu unaoiweka kwenye kifurushi kinachoweza **kutumika tena,
kugundulika na kusimamiwa kwa chaguomsingi**. Hiyo ndiyo Toolbox.

---

## 2. Toolbox ni nini

A **Toolbox** ni rasilimali ya Foundry **inayosimamiwa**. Unafafanua seti teule ya zana mara moja, kuzisimamia
kati katika Foundry, na kuzifikisha kupitia **sehemu moja ya mwisho inayooana na MCP** ambayo ajenti yoyote
inaweza kutumia. Wakati wa utekelezaji, mfumo hushughulikia **uwekaji wa vitambulisho, uhuishaji upya wa tokeni na
utekelezaji wa sera za biashara**.

Kwa kuwa toolbox ni rasilimali inayosimamiwa, unaweza kuongeza, kuondoa au kusanidi upya zana **bila
kubadilisha msimbo wa ajenti yako** — ajenti huunganisha kwenye sehemu ileile ya mwisho kila wakati.

Muhtasari wa [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
unaeleza njia nne za kutumia zana:

| Nguzo | Inachowezesha |
|--------|-----------------|
| **Kuunda** | Kuchagua zana, kusanidi miunganisho yake na kuchapisha toleo. |
| **Kugundua** | Kutumia utafutaji wa zana kupata zana husika bila kuorodhesha kila ufafanuzi katika kila ombi la modeli. |
| **Kutumia** | Kuunganisha ajenti kwenye sehemu moja ya mwisho inayooana na MCP ili kugundua na kuita zana. |
| **Kusimamia** | Kusimamia ufikiaji, sera na uhamishaji wa matoleo kwa pamoja. |

Kiolesura cha matumizi ni **wazi**: muda wowote wa utekelezaji au mteja unaooana na MCP unaweza kutumia toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio au
msimbo maalum.

Toolbox hushirikiwa na aina mbalimbali za ajenti; hazihifadhiwi kwa ajili ya ajenti zinazopangishwa pekee.
Ajenti ya prompt inayotumia Microsoft Copilot harness **(hakikisho)** inaweza kuita toolbox, lakini
utambulisho wa mfano wake unahitaji jukumu la **Foundry User** kwenye mradi, kando na jukumu la mtumiaji wako.
Weka jukumu hilo baada tu ya ajenti kuwepo; tazama
[mahitaji ya awali ya utambulisho wa harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Aina za zana zinazoweza kuwa kwenye toolbox

Utafutaji wa Wavuti · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Ajenti-kwa-Ajenti
(A2A)** · Fabric IQ · Utafutaji wa Zana · Work IQ · Uendeshaji Otomatiki wa Kivinjari · Marejeleo ya Ujuzi (hakikisho), pamoja na
**sera ya Guardrail (RAI) inayotumika** katika safu ya toolbox.

> **Kidokezo:** Tumia majina tofauti na maelezo yaliyo wazi ili modeli iweze kutofautisha zana zinazofanana.
> Angalia [mwongozo wa toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> kwa maelezo ya usaidizi kulingana na zana, eneo, modeli na mteja.

---

## 3. Kuunda toolbox

Ukitumia `azure-ai-projects` kifurushi cha kozi, tumia `project.toolboxes.create_version` na darasa la zana maalumu kwa toolbox. Mfano ufuatao huchapisha toleo lenye utafutaji wa nyaraka za Microsoft Learn wa kusoma tu.
Utafutaji wa nyaraka za Microsoft Learn.
Kuiendesha huandika kwenye mradi wako wa Foundry **Ikiwa tayari**. una toolbox, ruka hatua hii na utumie sehemu yake ya mwisho ya watumiaji.
Seva ya umma ya Learn MCP haihitaji kitambulisho cha huduma ya chini. Kwa seva iliyolindwa,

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

sanidi
muunganisho wa Foundry **na uurejelee kupitia** ; usiweke API `project_connection_id`key kwenye ajenti yako. Unaweza pia kusimamia toolbox kwa kutumia REST API,
, au Foundry Toolkit. `azd`4. Kutumia toolbox kutoka kwa ajenti yako

---

## Toolbox hutoa sehemu ya mwisho ya

MCP **Kuna mifumo miwili:**. Jukumu

| Sehemu ya mwisho | Wakati wa kutumia | Mtumiaji wa Toolbox |
|------|----------|-------------|
| **Unganisha ajenti. Hutumia toleo la** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | chaguomsingi kila wakati **Msanidi wa Toolbox**. |
| **Jaribu toleo mahususi kabla ya kulitangaza.** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Unganisha ajenti kwenye sehemu ya mwisho ya |

> **mtumiaji *Kwa kuwa hutumia toleo chaguomsingi kila wakati, unaweza* kutangaza matoleo mapya.** bila kubadilisha msimbo wa ajenti au kuisambaza upya
> Unganisha ajenti ya ndani **hutumia**.

### , inayotolewa na kifurushi cha

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) toleo la majaribio ya awali `FoundryToolbox`. Tofauti na zana ya MCP iliyopangishwa inayoitwa na huduma ya modeli,
adapta hii huendeshwa katika mchakato wa ajenti yako. Huthibitisha `agent-framework-foundry-hosting` ugunduzi wa zana na
miito ya zana **yote** na huweka mipangilio ya idhini ya kila zana ya toolbox kwenye maombi ya idhini ya Agent Framework.
Weka vigeu hivi kwenye mzizi wako

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

. Tumia sehemu ya mwisho ya HTTPS inayoaminika ya toolbox yako mwenyewe: `.env`adapta hutuma tokeni ya mtoa huduma ya Foundry kwenye URL hiyo.
Thibitisha kwanza

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Tumia mteja wa MCP aliyeingia aliye na.** sehemu ya mwisho mahususi kwa toleo **na** ili kukagua majina ya zana. Kuorodhesha kunathibitisha ugunduzi, si ufikiaji wa huduma ya chini: jaribu mwito wa zana ya
> `tools/list` kusoma tu kabla ya kutangaza toleo.
> Endesha mfano wa matumizi

### Kutoka kwenye mzizi wa hazina:

Fungua URL ya DevUI ya ndani iliyoonyeshwa kwa port

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Ukiombwa, tumia tokeni ya DevUI iliyoonyeshwa kwenye **8096**. terminal yako; ni ya kipindi hiki cha ndani pekee. Kwa mfano ulio hapo juu, uliza “Tafuta kwenye Microsoft
Learn mahitaji ya awali ya toolbox ya Foundry.” Kagua jina la zana na hoja zake kabla ya
kuidhinisha utafutaji. Ugunduzi au mwito ukirudisha
au `401` , kagua ni utambulisho upi `403`unaofikia toolbox na, kando, ni muunganisho upi unaofikia huduma yake ya chini.
Ili kukagua usanidi wa mfano

bila Azure **endesha**, Hutumia seva ya MCP ya loopback na tokeni ya kubuni, si mradi wa Foundry. `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
5. Matoleo: sambaza mabadiliko ya zana kwa usalama

---

## Matoleo ya Toolbox hukupa udhibiti dhahiri wa wakati mabadiliko yanapoanza kutumika:

Unda

1. **toleo jipya la toolbox lenye seti ya zana iliyosasishwa.** Lijaribu
2. **kwa kutumia sehemu ya mwisho mahususi ya toleo ya** msanidi programu. (Litangaze) unapokuwa tayari.
3. **Kila ajenti inayoelekezwa kwenye sehemu ya mwisho ya** mtumiaji `default_version` hupata toleo lililotangazwa kiotomatiki —

bila **mabadiliko ya msimbo wala kusambaza upya** Toleo la kwanza unalounda hutangazwa kiotomatiki kuwa chaguomsingi. **Huu ni usimamizi wa zana unaolingana na usambazaji wa bluu-kijani: unathibitisha mabadiliko kivyake,
kisha unabadilisha chaguomsingi kwa watumiaji wote kwa wakati mmoja.**. (6. Usimamizi: jinsi Toolbox inavyobooresha udhibiti)

Toolbox/inasimamiwa kwa chaguomsingi
Njia za usimamizi unazopaswa kujua:

---

## RBAC

Wape jukumu la **Foundry User**. kwenye mradi wa toolbox kwa

- **msanidi programu.** anayesimamia matoleo na, kwa mtiririko wa OAuth, kila **mtumiaji wa mwisho** ambaye utambulisho wake hutumika kupitia wakala. **Ajenti za prompt pia zinahitaji jukumu hilo kwenye utambulisho wa mfano wao. Kwa ajenti zinazopangishwa,** thibitisha utambulisho unaopiga simu na mahitaji ya uthibitishaji ya muunganisho badala ya kudhani
  kwamba ruhusa zako za msanidi programu zinatumika pia wakati wa utekelezaji. **Vitambulisho vya kati** Vitambulisho vya zana huhifadhiwa kwenye
  miunganisho
  ya Foundry, si kwenye msimbo wa ajenti
  au faili. Mfumo huviingiza na kuhuisha tokeni wakati wa utekelezaji.
- **Guardrails.** Sera ya RAI **Ambatisha sera yenye jina la AI inayowajibika kwenye toleo la toolbox kupitia**, . Hutumika katika
  safu ya toolbox `.env` bila kutegemea kichujio chochote cha maudhui cha kiwango cha modeli, na huchunguza ingizo na matokeo ya zana.
- **Idhini ya MCP (huripoti sera ya kila zana. Sehemu ya mwisho ya toolbox).** haizuii
  `policies.rai_config.rai_policy_name`kwa **:**, muda wa utekelezaji wa ajenti
  lazima usimame na usubiri
- **uamuzi wa mtumiaji kabla ya kila mwito. Usibadilishe sera ya metadata ya adapta iwe “usiwahi kuhitaji” kwa jumla. Tazama.** `tools/list` Tekeleza idhini ya zana **Mtandao wa faragha**
  Toolbox inasaidia usanidi wa mtandao pepe kwa biashara zinazotaka `tools/call` kuweka trafiki ndani ya mtandao wao. `require_approval="always"`Mwonekano **Kwa kuwa zana huorodheshwa katikati, hatimaye unapata orodha ya zana zilizopo** na watumiaji wake.
  Mazoezi ya vitendo
  Fanyia upya Somo la 4 [Ajenti ya Somo la 4 huweka zana ya Microsoft Learn MCP moja kwa moja kwenye msimbo. Eleza jinsi](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **ungehamishia zana hiyo kwenye.** toolbox na kuelekeza
  kwenye sehemu yake ya mwisho ya watumiaji wa toolbox. Nini hubadilika kwenye
- **? Ni nini hakitakuwapo tena humo?.** Panga ongezeko la toleo
  Unahitaji kuongeza zana ya Utafutaji wa Wavuti kwenye toolbox inayotumika na ajenti tano. Eleza mfuatano wa kuunda → kujaribu → kutangaza na ueleze kwa nini ajenti hizo tano hazihitaji kusambazwa upya.

---

## Chagua utambulisho wa uthibitishaji

1. **Kwa ajenti inayopangishwa inayopiga zana ya MCP inayotumia OAuth kupitia.** toolbox, orodhesha utambulisho unaohitaji jukumu la
   Foundry User `agent-tools` na sababu zake. `main.py` Mahali pa kuweka guardrail
   Eleza tofauti kati ya kichujio cha maudhui cha kiwango cha modeli na guardrail ya `main.py`toolbox, na utoe hali moja ambayo guardrail ya toolbox inahitajika hasa.
2. **Kuhusiana: ujuzi.** Toolbox hushiriki
   zana
   vitu ambavyo ajenti inaweza kuita
3. **..** Ujuzi
   hushiriki **maelekezo** kifurushi chenye matoleo ya maarifa ambayo ajenti hufuata
4. **Somo la 14.** hakikisho
   hulinganisha vitu hivyo viwili na kuonyesha jinsi ya kuunda na kuweka matoleo ya ujuzi.

---

## Nyenzo

Unda, jaribu na sambaza toolbox katika Foundry **Katalogi ya zana — Foundry Agent Service** (Microsoft Agent Framework — Mtoa huduma wa Microsoft Foundry)zana **Muhtasari wa Guardrails** Anza kutumia Foundry katika VS Code **Foundry Toolkit** (Itifaki ya Muktadha wa Modeli). [Muhtasari wa Foundry Agent Service](../lesson-14-memory-and-skills/README.md) (Ajenti za prompt katika Foundry Agent Service) Tumia Microsoft Copilot harness pamoja na ajenti za prompt

---

## hakikisho

- [Tangazo la Microsoft Copilot harness na uthabiti wa ajenti zinazopangishwa](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Ajenti zinazoendeshwa na Microsoft Copilot harness katika Copilot Studio](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Nyenzo (Nyenzo)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Nyenzo](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Nyenzo (Nyenzo)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Nyenzo](https://modelcontextprotocol.io/)
- [Nyenzo](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Nyenzo](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Nyenzo (Nyenzo)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Nyenzo](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Nyenzo](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Linganisha mawakala wa injini za deklaratibu na maalum kwa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Ujumuishaji wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Iliyotangulia:** [Somo la 5 — Mawakala Wanaopangishwa kwa Mazingira ya Uzalishaji](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Inayofuata:** [Somo la 7 — Mawakala Wengi na A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->