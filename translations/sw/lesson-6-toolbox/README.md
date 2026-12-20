# Somo la 6: Microsoft Toolbox — Zana Zinazodhibitiwa kwa Ajenti

Na [Somo la 5](../lesson-5-hosted-agents-production/README.md) ajenti yako inayopangishwa hutekelezwa katika
mazingira ya uzalishaji ikiwa na usanidi wa hifadhi na utawala unaohitaji shirika lako. Lakini ukiangalia nyuma
ajenti ya Somo la 4: kila zana ilikuwa **imewekwa moja kwa moja** kwenye `main.py` — URL ya Microsoft Learn MCP, hifadhi ya vekta ya utafutaji wa faili, na kadhalika. Hilo hufanya kazi kwa ajenti moja. Lakini
haliwezi **kupimwa kwa** shirika lenye ajenti na timu nyingi.
Somo hili linaanzisha

Microsoft Toolbox **njia ambayo Foundry hukuwezesha kufafanua seti iliyoratibiwa ya**: zana
mara moja **kuzisimamia**, katikati **na kuzifanya zipatikane kwa ajenti yoyote kupitia**, mwisho mmoja, **unaosimamiwa
Huduma ya**. Toolbox inapatikana kwa ujumla [zana mahususi na miunganisho ya mteja inaweza kuwa na hali tofauti ya uchapishaji.](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
Malengo ya Kujifunza

## Mwishoni mwa somo hili utaweza:

Kueleza tatizo la kuenea kwa zana ambalo Toolbox hutatua.

- Kueleza jinsi ya kuunda, kugundua, kutumia na kusimamia zana za toolbox.
- Kuunda
- **toleo la toolbox kwa kutumia Foundry SDK.** Kutumia
- **toolbox kutoka kwa ajenti ya ndani ya Microsoft Agent Framework kupitia mwisho mmoja wa MCP.** Kutumia
- matoleo **kusafirisha mabadiliko ya zana bila kubadilisha msimbo wa ajenti au kuisambaza upya.** Kutumia
- utawala **wa RBAC, uingizaji wa vitambulisho na**: sera za (RAI.) Masharti ya Awali

---

## Umekamilisha

1. Somo la 4 [na ikiwezekana](../lesson-4-agentdeployment/README.md) Somo la 5
   [Mradi wa](../lesson-5-hosted-agents-production/README.md).
2. Microsoft Foundry **wenye ruhusa ya kuunda na kusimamia rasilimali za toolbox.** Azure CLI
3. **imethibitishwa:** . Sampuli huomba tokeni za `az login`kwa kutumia utambulisho wako wa msanidi programu.
   `https://ai.azure.com/.default` Python 3.12
4. **ikiwa na vitegemezi vya kozi vilivyosakinishwa+** kutoka kwenye mzizi wa hazina (`python -m pip install -r requirements.txt`
   Usambazaji wa modeli).
5. kwa mfano (. Katika mzizi `gpt-5.1`), weka `.env`kwenye mwisho wa mradi wako na `FOUNDRY_PROJECT_ENDPOINT`
   kwenye `FOUNDRY_MODEL` jina la usambazaji **1. Tatizo: kuenea kwa zana**.

---

## Ajenti moja inaweza kutegemea zana nyingi — API za REST, seva za MCP, viunganishi na mtiririko — kila moja

ikiwa na mfumo wake wa uthibitishaji na timu inayomiliki. Unapopanua matumizi katika shirika:
Timu

- hutekeleza upya zana zilezile **kwa kujitegemea.** Vitambulisho hurudiwa
- **katika ajenti na hazina mbalimbali.** Utawala huwa usio thabiti
- **— kila ajenti hutekeleza** au kusahau (sera kivyake.) Kuna
- mwonekano mdogo **wa zana zilizopo au wanaozitumia.** Watengenezaji hukwama — si kwa sababu modeli hazina uwezo, bali kwa sababu

ujumuishaji wa zana huwa **kikwazo
Biashara tayari zina miundombinu — lango, hifadhi za vitambulisho, sera na uangalizi.**.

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

Kilichokosekana ni uzoefu wa msanidi programu unaofungasha haya kuwa kitu
kinachoweza kutumiwa tena, **kinachoweza kugunduliwa na kinachosimamiwa kwa chaguomsingi
Hiyo ndiyo Toolbox.**. 2. Toolbox ni nini

---

## A

Toolbox **ni** rasilimali ya Foundry inayosimamiwa **Unafafanua seti iliyoratibiwa ya zana mara moja, na kuzisimamia**. katikati katika Foundry, kisha kuzifanya zipatikane kupitia
mwisho mmoja unaooana na MCP **ambao ajenti yoyote inaweza kutumia. Wakati wa utekelezaji, mfumo hushughulikia** uingizaji wa vitambulisho, kufanya upya tokeni na
utekelezaji wa sera za biashara **Kwa kuwa toolbox ni rasilimali inayosimamiwa, unaweza kuongeza, kuondoa au kusanidi upya zana
bila**.

kubadilisha msimbo katika ajenti yako **— ajenti huunganishwa kila mara kwenye mwisho uleule.
Muhtasari wa** Toolbox

unaeleza njia nne za kutumia zana: [Nguzo](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
Inachowezesha

| Jenga | Chagua zana, sanidi miunganisho yake na uchapishe toleo. |
|--------|-----------------|
| **Gundua** | Tumia utafutaji wa zana kupata zana zinazofaa bila kuorodhesha kila ufafanuzi katika kila ombi la modeli. |
| **Tumia** | Unganisha ajenti kwenye mwisho mmoja unaooana na MCP ili kugundua na kuita zana. |
| **Simamia** | Simamia ufikiaji, sera na uendelezaji wa matoleo katikati. |
| **Kiolesura cha matumizi ni** | wazi |

runtime au mteja wowote unaooana na MCP unaweza kutumia toolbox — **Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio au**: msimbo maalum.
Toolbox hushirikiwa kati ya aina mbalimbali za ajenti; hazijahifadhiwa kwa ajenti zinazopangishwa pekee.
Ajenti ya prompt inayotumia harness ya Microsoft Copilot

ya hakikisho
inaweza kuita toolbox, lakini utambulisho wa instansi yake **(unahitaji jukumu la)** Foundry User
kwenye mradi, tofauti na jukumu lako la mtumiaji. **Weka jukumu hilo baada tu ya ajenti kuwepo; tazama** masharti ya awali ya utambulisho wa harness
Aina za zana zinazoweza kuwa katika toolbox
[Utafutaji wa Wavuti · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI ·](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Agent-to-Agent

A2A **· Fabric IQ · Tool Search · Work IQ · Browser Automation · marejeleo ya Skill
(hakikisho)** , pamoja na sera ya (Guardrail)RAI
**inayotumika katika safu ya toolbox. (Kidokezo) Tumia majina tofauti na maelezo yaliyo wazi ili modeli iweze kutofautisha zana zinazofanana.** Angalia

> **mwongozo wa toolbox:** kwa maelezo ya usaidizi kulingana na zana, eneo, modeli na mteja.
> 3. Jenga toolbox [Kwa kutumia](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> kifurushi cha kozi, tumia

---

## na darasa maalum la zana la toolbox. Mfano ufuatao huchapisha toleo lenye utafutaji wa hati za Microsoft Learn wa kusoma pekee.

Kuiendesha huandika kwenye mradi wako wa Foundry `azure-ai-projects` Ikiwa tayari `project.toolboxes.create_version` una toolbox, ruka hatua hii na utumie mwisho wake wa mtumiaji.
Seva ya umma ya Learn MCP haihitaji kitambulisho cha huduma ya chini. Kwa seva iliyolindwa,
sanidi muunganisho wa Foundry **na uurejelee; usiweke API**. key katika ajenti yako. Unaweza pia kusimamia toolbox kwa kutumia REST API,
, au Foundry Toolkit.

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

4. Tumia toolbox kutoka kwa ajenti yako
Toolbox hutoa **mwisho wa MCP** Kuna mifumo miwili: `project_connection_id`Jukumu
Mwisho `azd`Wakati wa kutumia

---

## Mtumiaji wa Toolbox

Unganisha ajenti. Hutoa toleo la **chaguomsingi**. Msanidi wa Toolbox

| Jaribu toleo mahususi kabla ya kulipandisha. | Unganisha ajenti kwenye mwisho wa | mtumiaji |
|------|----------|-------------|
| **Kwa kuwa daima hutoa toleo chaguomsingi, unaweza** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | kupandisha matoleo mapya **bila kubadilisha msimbo wa ajenti au kuisambaza upya**. |
| **Unganisha ajenti ya ndani** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | hutumia |

> **, inayotolewa na kifurushi cha *toleo la awali* . Tofauti na zana ya MCP inayopangishwa na kuitwa na huduma ya modeli,.** adapta hii huendeshwa katika mchakato wa ajenti yako. Huthibitisha
> ugunduzi wa zana na miito ya zana **na hupanga mipangilio ya idhini ya kila zana ya toolbox kuwa maombi ya idhini ya Agent Framework.**.

### Weka vigeu hivi katika mzizi wako

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) . Tumia mwisho wa HTTPS unaoaminika wa toolbox yako mwenyewe: `FoundryToolbox`adapta hutuma tokeni ya Foundry bearer kwenye URL hiyo.
Thibitisha kwanza `agent-framework-foundry-hosting` Tumia mteja wa MCP uliothibitishwa wenye
mwisho mahususi wa toleo na **kukagua majina ya zana. Kuorodhesha huthibitisha ugunduzi, si ufikiaji wa huduma ya chini: jaribu kuita zana ya** kusoma pekee kabla ya kupandisha toleo.
Endesha sampuli ya matumizi

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Kutoka kwenye mzizi wa hazina: `.env`Fungua URL ya ndani ya DevUI iliyoonyeshwa kwa kituo
Ukiombwa, tumia tokeni ya DevUI iliyoonyeshwa kwenye

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **kituo chako; ni ya kipindi hiki cha ndani pekee. Kwa mfano ulio juu, uliza “Tafuta kwenye Microsoft.** Learn masharti ya awali ya toolbox ya Foundry.” Kagua jina na hoja za zana kabla ya **kuidhinisha utafutaji. Ikiwa ugunduzi au mwito utarejesha** au
> `tools/list` , angalia ni utambulisho upi
> unaofikia toolbox na, kivyake, ni muunganisho upi unaofikia huduma yake ya chini.

### Kukagua muunganisho wa sampuli

bila Azure

```bash
python lesson-6-toolbox/toolbox_agent.py
```

endesha **8096**. Inatumia seva ya MCP ya loopback na tokeni ya kubuni, si mradi wa Foundry.
5. Matoleo: sambaza mabadiliko ya zana kwa usalama
Matoleo ya Toolbox hukupa udhibiti wazi wa wakati mabadiliko yanapoanza kutumika:
Unda `401` toleo jipya la toolbox lenye seti ya zana iliyosasishwa. `403`Lijaribu
kwa kutumia mwisho mahususi wa toleo wa

msanidi **.**, Lipandishe `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
kwenye

---

## ukiwa tayari.

Kila ajenti inayoelekezwa kwenye mwisho wa

1. **mtumiaji** hupokea toleo lililopandishwa kiotomatiki —
2. **hakuna** mabadiliko ya msimbo wala kusambaza upya (Toleo la kwanza unalounda hupandishwa kiotomatiki kuwa chaguomsingi.) Hii ni sawa na uenezaji wa blue
3. **green katika usimamizi wa zana: unathibitisha mabadiliko kivyake,** kisha unabadilisha chaguomsingi kwa watumiaji wote kwa wakati mmoja. `default_version` 6. Utawala: jinsi Toolbox inavyoboresha udhibiti

Toolbox **inasimamiwa kwa chaguomsingi** Mambo ya utawala unayopaswa kujua: **RBAC
Toa jukumu la**. (Foundry User)

kwenye mradi wa toolbox kwa/msanidi
anayesimamia matoleo na, kwa mtiririko wa OAuth, kila

---

## mtumiaji wa mwisho

ambaye utambulisho wake unatumika kupitia proksi. **Ajenti za prompt pia zinahitaji jukumu hilo liwekwe kwenye utambulisho wa instansi zao. Kwa ajenti zinazopangishwa,**. thibitisha utambulisho unaopiga simu na masharti ya uthibitishaji wa muunganisho badala ya kudhani

- **ruhusa zako za msanidi zinaendelea kutumika wakati wa utekelezaji..** Vitambulisho vya kati **Vitambulisho vya zana huhifadhiwa katika miunganisho ya Foundry** si katika msimbo wa ajenti **au faili. Mfumo huviingiza na kufanya tokeni upya wakati wa utekelezaji.** Guardrails
  Sera ya RAI **Ambatisha sera yenye jina ya AI inayowajibika kwenye toleo la toolbox kupitia** . Hutumika katika
  safu ya toolbox
  bila kutegemea kichujio chochote cha maudhui cha kiwango cha modeli, ikichunguza ingizo na matokeo ya zana.
  Idhini ya MCP
- **huripoti sera ya kila zana. Mwisho wa toolbox.** hauzuii **kwa**, : runtime ya
  ajenti `.env` lazima isimame na kusubiri
- **uamuzi wa mtumiaji kabla ya kila mwito. Usibadilishe sera ya metadata ya adapta iwe “usihitaji kamwe”. Tazama (Tekeleza idhini ya zana).** Mtandao binafsi
  `policies.rai_config.rai_policy_name`Toolbox hutumia usanidi wa mtandao pepe kwa biashara zinazohitaji **kuweka trafiki ndani ya mtandao wao.**, Mwonekano
  Kwa kuwa zana zimeorodheshwa katikati, hatimaye unapata orodha ya zana
- **zilizopo na wanaozitumia..** `tools/list` Mazoezi ya Vitendo **Rekebisha Somo la 4**
  Ajenti ya Somo la 4 huweka zana ya Microsoft Learn MCP moja kwa moja kwenye msimbo. Eleza kwa muhtasari jinsi `tools/call` ungehamishia zana hiyo kwenye `require_approval="always"`toolbox na kuelekeza upya **kwenye mwisho wa mtumiaji wa toolbox. Nini kinabadilika katika** ? Ni nini ambacho hakitahifadhiwa tena humo?
  Panga uboreshaji wa toleo
  Unahitaji kuongeza zana ya Web Search kwenye toolbox inayotumika na ajenti tano. [Eleza mlolongo wa kuunda → kujaribu → kupandisha na kwa nini hakuna hata mmoja kati ya ajenti hizo tano](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **anayehitaji kusambazwa upya..** Chagua utambulisho wa uthibitishaji
  Kwa ajenti inayopangishwa inayopiga zana ya MCP inayotumia OAuth kupitia
- **toolbox, orodhesha utambulisho unaohitaji jukumu la.** Foundry User
  na sababu zake.

---

## Mahali pa kuweka guardrail

1. **Eleza tofauti kati ya kichujio cha maudhui cha kiwango cha modeli na guardrail ya.** toolbox, kisha utoe hali moja inayohitaji guardrail ya toolbox hasa.
   Kuhusiana: skills `agent-tools` Toolbox hushiriki `main.py` zana
   vitu ambavyo ajenti inaweza kuita `main.py`.
2. **Skill.** hushiriki
   maelekezo
   kifurushi chenye matoleo ya maarifa ambayo ajenti hufuata
3. **Somo la 14.** hakikisho
   hulinganisha hivi viwili na kuonyesha jinsi ya kuunda na kuweka toleo la skill. **Nyenzo** Unda, jaribu na sambaza toolbox katika Foundry
4. **Katalogi ya zana — Foundry Agent Service.** Microsoft Agent Framework — mtoa huduma wa Microsoft Foundry
   zana

---

## Muhtasari wa Guardrails

Anza kutumia Foundry katika VS Code **Foundry Toolkit** (Model Context Protocol)Muhtasari wa Foundry Agent Service **Ajenti za prompt katika Foundry Agent Service** Tumia harness ya Microsoft Copilot pamoja na ajenti za prompt **hakikisho** (Tangazo la harness ya Microsoft Copilot na uimara wa ajenti zinazopangishwa). [Ajenti zinazoendeshwa na harness ya Microsoft Copilot katika Copilot Studio](../lesson-14-memory-and-skills/README.md) (Microsoft Toolbox — Zana Zinazosimamiwa kwa Ajenti) Na

---

## Somo la 5

- [ajenti yako inayopangishwa hutekelezwa katika](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [mazingira ya uzalishaji ikiwa na usanidi wa hifadhi na utawala unaohitaji shirika lako. Lakini ukiangalia nyuma](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [ajenti ya Somo la 4: kila zana ilikuwa (imewekwa moja kwa moja)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [kwenye](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [— URL ya Microsoft Learn MCP, hifadhi ya vekta ya utafutaji wa faili, na kadhalika. Hilo hufanya kazi kwa ajenti moja. Lakini (haliwezi)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [kupimwa kwa](https://modelcontextprotocol.io/)
- [shirika lenye ajenti na timu nyingi.](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Somo hili linaanzisha](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Toolbox (njia ambayo Foundry hukuwezesha kufafanua seti iliyoratibiwa ya)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [zana](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [mara moja](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Linganisha mawakala deklarativi na mawakala wa injini maalum wa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Ujumuishaji wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Iliyotangulia:** [Somo la 5 — Mawakala Waliopangishwa kwa Matumizi ya Uzalishaji](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Inayofuata:** [Somo la 7 — Mawakala Wengi na A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->