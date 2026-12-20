# Aralin 6: Microsoft Toolbox — Mga Pinamamahalaang Tool para sa mga Agent

Ni [Aralin 5](../lesson-5-hosted-agents-production/README.md) tumatakbo ang iyong naka-host na agent sa
produksyon gamit ang postura sa storage at pamamahala na kailangan ng iyong organisasyon. Pero balikan ang
agent sa Aralin 4: bawat tool ay **hardcode** sa `main.py` — ang Microsoft Learn MCP URL, ang
file-search vector store, at iba pa. Gumagana iyon para sa iisang agent. Hindi ito **uma** abot sa
organisasyong may dose-dosenang agent at team.

Ipinapakilala ng araling ito ang **Microsoft Toolbox**: paraan ng Foundry para tukuyin ang isang piniling hanay ng
mga tool **nang isang beses**, pamahalaan ang mga ito **nang sentralisado**, at ilantad ang mga ito sa anumang agent sa pamamagitan ng iisang **pinamamahalaan
endpoint**. Ang [serbisyo ng Toolbox ay karaniwang magagamit na](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
maaaring magkaiba ang release status ng mga indibidwal na tool at integrasyon ng kliyente.

## Mga Layunin sa Pagkatuto

Sa pagtatapos ng araling ito, magagawa mong:

- Ipaliwanag ang problemang dulot ng pagdami ng mga tool na nilulutas ng Toolbox.
- Ilarawan kung paano bumuo, tumuklas, gumamit, at mamahala ng mga tool ng toolbox.
- **Bumuo** ng bersyon ng toolbox gamit ang Foundry SDK.
- **Gumamit** ng toolbox mula sa lokal na Microsoft Agent Framework agent sa pamamagitan ng iisang MCP endpoint.
- Gamitin **ang pagbe-bersyon** para maglabas ng mga pagbabago sa tool nang hindi binabago o muling dine-deploy ang code ng agent.
- Ilapat ang **pamamahala**: RBAC, pag-iniksyon ng kredensyal, at mga patakarang (RAI) .

---

## Mga Kinakailangan

1. Nakumpleto na ang [Aralin 4](../lesson-4-agentdeployment/README.md) at pinakamainam kung
   [Aralin 5](../lesson-5-hosted-agents-production/README.md).
2. Isang **proyekto sa Microsoft Foundry** na may pahintulot na gumawa at mamahala ng mga resource ng toolbox.
3. **Azure CLI** na naka-authenticate: `az login`. Humihingi ng mga token ang halimbawa para sa
   `https://ai.azure.com/.default` gamit ang pagkakakilanlan mo bilang developer.
4. **Python 3.12+** na may naka-install na mga dependency ng kurso (`python -m pip install -r requirements.txt`
   mula sa root ng repository).
5. Isang deployment ng modelo (halimbawa `gpt-5.1`). Sa root `.env`, itakda ang `FOUNDRY_PROJECT_ENDPOINT`
   sa endpoint ng iyong proyekto at ang `FOUNDRY_MODEL` sa **pangalan ng deployment**.

---

## 1. Ang problema: pagdami ng mga tool

Maaaring umasa ang iisang agent sa maraming tool — mga REST API, MCP server, connector, at flow — na bawat isa ay may
sariling modelo ng authentication at team na responsable rito. Habang lumalawak sa buong organisasyon:

- Muling **ipinatutupad ng mga team ang parehong mga tool** nang magkakahiwalay.
- **Nadodoble ang mga kredensyal** sa iba't ibang agent at repo.
- **Nagiging hindi magkakatugma ang pamamahala** — ipinapatupad o (nalilimutan) ng bawat agent ang patakaran nang kanya-kanya.
- Kaunti **ang nakikitang impormasyon** tungkol sa mga umiiral na tool o kung sino ang gumagamit sa mga ito.

Natatagalan ang mga developer — hindi dahil kulang sa kakayahan ang mga modelo, kundi dahil nagiging **pagsasama ng mga tool ang
hadlang**.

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

Mayroon na ang mga negosyo ng imprastraktura — mga gateway, vault ng kredensyal, patakaran, at observability.
Ang kulang ay karanasan ng developer na nag-iimpake nito bilang isang bagay na **magagamit muli
madaling matuklasan, at pinamamahalaan bilang default**. Iyon ang Toolbox.

---

## 2. Ano ang Toolbox

Ang **Toolbox** ay isang **pinamamahalaang resource ng Foundry**. Tutukuyin mo nang isang beses ang piniling hanay ng mga tool, pamamahalaan
ang mga ito nang sentralisado sa Foundry, at ilalantad sa pamamagitan ng **iisang endpoint na tugma sa MCP** na magagamit ng anumang
agent. Sa runtime, pinangangasiwaan ng platform ang **pag-iniksyon ng kredensyal, pag-refresh ng token, at
pagpapatupad ng patakaran ng negosyo**.

Dahil pinamamahalaang resource ang toolbox, maaari kang magdagdag, mag-alis, o muling mag-configure ng mga tool **nang hindi
binabago ang code sa iyong agent** — palaging kumokonekta ang agent sa parehong endpoint.

Inilalarawan ng [pangkalahatang-ideya ng Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
ang apat na paraan ng paggamit sa mga tool:

| Haligi | Nagagawa nito |
|--------|-----------------|
| **Bumuo** | Pumili ng mga tool, i-configure ang mga koneksyon ng mga ito, at mag-publish ng bersyon. |
| **Tumuklas** | Gumamit ng paghahanap ng tool para maghanap ng mga kaugnay na tool nang hindi inililista ang bawat kahulugan sa bawat kahilingan sa modelo. |
| **Gumamit** | Ikonekta ang isang agent sa iisang endpoint na tugma sa MCP para tumuklas at tumawag ng mga tool. |
| **Mamamahala** | Sentralisadong pamahalaan ang access, mga patakaran, at pag-promote ng bersyon. |

Ang interface ng paggamit ay **bukas**: maaaring gumamit ng toolbox ang anumang runtime o kliyenteng tugma sa MCP —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio, o
pasadyang code.

Ibinabahagi ang mga toolbox sa iba't ibang uri ng agent; hindi lamang ito para sa mga naka-host na agent.
Maaaring tumawag ng toolbox ang isang prompt agent na gumagamit ng Microsoft Copilot harness **(preview)** pero kailangan ng sarili nitong
pagkakakilanlan ng instance ang tungkuling **Foundry User** sa proyekto, hiwalay sa tungkulin ng iyong user.
Italaga lang ang tungkuling iyon kapag umiiral na ang agent; tingnan ang mga
[kinakailangan sa pagkakakilanlan ng harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Mga uri ng tool na maaaring lamanin ng toolbox

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · mga sanggunian sa Skill (preview), at pati isang
**Guardrail (RAI) na patakaran** na inilalapat sa antas ng toolbox.

> **Tip:** Gumamit ng magkakaibang pangalan at malinaw na paglalarawan para matukoy ng modelo ang pagkakaiba ng magkakatulad na tool.
> Tingnan ang [gabay sa toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> para sa suporta ayon sa tool, rehiyon, modelo, at kliyente.

---

## 3. Bumuo ng toolbox

Gamit ang `azure-ai-projects` package ng kurso, gamitin ang `project.toolboxes.create_version` at isang
partikular na klase ng tool ng toolbox. Nagpa-publish ang sumusunod na halimbawa ng bersyong naglalaman ng read-only na paghahanap sa dokumentasyon ng
Microsoft Learn. **Isusulat nito ang mga resulta sa iyong proyekto sa Foundry kapag pinatakbo**. Kung mayroon ka nang
toolbox, laktawan ang hakbang na ito at gamitin ang endpoint nito para sa consumer.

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

Hindi nangangailangan ng kredensyal sa downstream ang pampublikong Learn MCP server. Para sa protektadong server,
mag-configure ng koneksyon sa Foundry **at tukuyin ang sanggunian nito** ; huwag maglagay ng API `project_connection_id`key sa iyong agent. Maaari mo ring pamahalaan ang mga toolbox gamit ang REST API,
, o ang Foundry Toolkit. `azd`4. Gumamit ng toolbox mula sa iyong agent

---

## Inilalantad ng toolbox ang isang

MCP endpoint **May dalawang pattern:**. Tungkulin

| Endpoint | Kailan gagamitin | Consumer ng toolbox |
|------|----------|-------------|
| **Ikonekta ang mga agent. Palaging naghahatid ng** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | default na bersyon **Developer ng toolbox**. |
| **Subukan ang isang partikular na bersyon bago ito i-promote.** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Ikonekta ang mga agent sa endpoint ng |

> **consumer *Dahil palagi nitong inihahatid ang default na bersyon, maaari kang* mag-promote ng mga bagong bersyon.** nang hindi binabago ang code ng agent o muling nagde-deploy
> Ikonekta ang lokal na agent **na gumagamit ng**.

### , na ibinibigay ng

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) prerelease `FoundryToolbox`package. Di-gaya ng naka-host na MCP tool na tinatawag ng serbisyo ng modelo,
tumatakbo ang adapter na ito sa proseso ng iyong agent. Nag-a-authenticate ito sa `agent-framework-foundry-hosting` parehong
pagtuklas ng tool at mga tawag sa tool **at itinatapat ang mga setting ng pag-apruba ng bawat tool sa toolbox sa mga kahilingan sa pag-apruba ng Agent Framework.** Itakda ang mga variable na ito sa root ng iyong
. Gamitin ang pinagkakatiwalaang HTTPS endpoint ng sarili mong toolbox:

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

nagpapadala ang adapter ng Foundry bearer token sa URL na iyon. `.env`Suriin muna
Gumamit ng authenticated na MCP client kasama ang endpoint na partikular sa bersyon at

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **para siyasatin ang mga pangalan ng tool. Pinatutunayan ng paglilista ang pagtuklas, hindi ang access sa downstream: subukan ang.** pagtawag sa read-only na tool bago i-promote ang bersyon. **Patakbuhin ang halimbawa ng paggamit** Mula sa root ng repository:
> `tools/list` Buksan ang lokal na DevUI URL na naka-print para sa port
> Kung hihilingin, gamitin ang DevUI token na naka-print sa iyong terminal; para lang ito sa lokal na session na ito. Para sa halimbawa sa itaas, hilingin ang “Search Microsoft Learn for the prerequisites for a Foundry toolbox.” Suriin ang pangalan at mga argumento ng tool bago aprubahan ang paghahanap. Kung hindi gumana ang pagtuklas o tawag at ibinalik nito ang

### o

, tingnan kung aling pagkakakilanlan ang

```bash
python lesson-6-toolbox/toolbox_agent.py
```

nag-a-access sa toolbox at, hiwalay dito, kung aling koneksyon ang nag-a-access sa downstream service nito. **8096**. Para tingnan ang pagkakakabit ng halimbawa
nang walang Azure
patakbuhin ang
Gumagamit ito ng loopback MCP server at sintetikong token, hindi ng proyekto sa Foundry. `401` 5. Pagbe-bersyon: ligtas na maglabas ng mga pagbabago sa tool `403`Nagbibigay sa iyo ang pagbe-bersyon ng Toolbox ng tahasang kontrol sa kung kailan magkakabisa ang mga pagbabago:
Gumawa ng

bagong bersyon ng toolbox na may na-update na hanay ng mga tool. **Subukan ito sa endpoint na partikular sa bersyong**, developer `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
.

---

## I-promote ito sa

kapag handa ka na.

1. **Awtomatikong makukuha ng bawat agent na nakaturo sa endpoint ng** consumer
2. **ang na-promote na bersyon — walang** pagbabago sa code at walang muling pag-deploy (Awtomatikong pino-promote bilang default ang unang bersyong gagawin mo.) Katumbas ito ng blue
3. **green deployment para sa pamamahala ng tool: pinapatunayan mo ang pagbabago nang hiwalay,** at pagkatapos ay itinatakda ang default para sa lahat ng consumer nang sabay-sabay. `default_version` 6. Pamamahala: kung paano pinahuhusay ng Toolbox ang kontrol

Pinamamahalaan ang Toolbox **bilang default** Narito ang mga paraan ng pamamahalang dapat mong malaman: **RBAC
Italaga ang tungkuling**. (Foundry User)

sa proyekto ng toolbox sa/developer
na

---

## namamahala ng mga bersyon at, para sa mga OAuth flow, sa bawat

end user **na ang pagkakakilanlan ay ipinapadaan bilang proxy.**. Kailangan ding italaga ang tungkulin sa sariling pagkakakilanlan ng instance ng mga prompt agent. Para sa mga naka-host na agent,

- **tiyakin ang mga kinakailangan sa authentication ng tumatawag na pagkakakilanlan at koneksyon sa halip na ipagpalagay.** na magagamit sa runtime ang mga pahintulot mo bilang developer. **Mga kredensyal na sentralisado** Nasa mga **koneksyon** ng Foundry ang mga kredensyal ng tool,
  hindi sa code ng agent **o mga file. Ini-inject ng platform ang mga ito at nire-refresh ang mga token sa runtime.** Mga Guardrail
  Patakaran ng RAI
  Mag-attach ng pinangalanang patakaran para sa responsableng AI sa isang bersyon ng toolbox sa pamamagitan ng
  . Tumatakbo ito sa
- **antas ng toolbox.** nang hiwalay sa anumang **filter ng nilalaman sa antas ng modelo, at sinusuri ang mga input at output ng tool.**, Pag-apruba ng MCP
  iniuulat ang patakaran ng bawat tool. Hindi `.env` hinaharangan
- **ng endpoint ng toolbox (ang mga tawag para sa).** : kailangang huminto ang
  `policies.rai_config.rai_policy_name`runtime ng agent **at maghintay**, sa pasya ng user bago ang bawat tawag. Huwag palitan ang patakaran ng metadata ng adapter ng pangkalahatang “huwag kailanman mangailangan”. Tingnan ang
  Pagpapatupad ng pag-apruba sa tool
- **Pribadong networking.** `tools/list` Sinusuportahan ng Toolbox ang mga konfigurasyon ng virtual network para sa mga negosyong **nagpapanatili ng trapiko sa loob ng kanilang network.**
  Visibility `tools/call` Dahil nakatala ang mga tool sa isang sentral na katalogo, magkakaroon ka na sa wakas ng imbentaryo ng mga `require_approval="always"`umiiral at kung sino ang gumagamit sa mga ito. **Mga praktikal na pagsasanay** I-refactor ang Aralin 4
  Hardcode ng agent sa Aralin 4 ang Microsoft Learn MCP tool. Iguhit kung paano mo
  ilipat ang tool na iyon sa isang [toolbox at ituro muli ang](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **sa consumer.** endpoint ng toolbox. Ano ang magbabago sa
  ? Ano ang hindi na mananatili roon?
- **Magdisenyo ng pagtaas ng bersyon.** Kailangan mong magdagdag ng Web Search tool sa isang aktibong toolbox na ginagamit ng limang
  agent. Ilarawan ang pagkakasunod-sunod na gumawa → sumubok → mag-promote at ipaliwanag kung bakit hindi kailangang muling i-deploy ang alinman sa limang agent.

---

## Piliin ang mga pagkakakilanlang gagamitin sa authentication

1. **Para sa naka-host na agent na tumatawag sa MCP tool na nakabatay sa OAuth sa pamamagitan ng.** toolbox, ilista kung aling mga pagkakakilanlan ang nangangailangan ng tungkuling
   Foundry User `agent-tools` at kung bakit. `main.py` Paglalagay ng guardrail
   Ipaliwanag ang pagkakaiba ng filter ng nilalaman sa antas ng modelo at ng `main.py`guardrail ng toolbox, at magbigay ng isang sitwasyong partikular na nangangailangan ng guardrail ng toolbox.
2. **Kaugnay: mga skill.** Nagbabahagi ang toolbox ng
   mga tool
   — mga bagay na maaaring tawagin ng agent
3. **. Nagbabahagi naman ang isang.** skill
   ng **mga tagubilin** — isang naka-bersyong pakete ng kaalamang sinusunod ng agent
4. **Inihahambing ng Aralin 14.** preview
   ang dalawa at ipinapakita kung paano gumawa at mag-bersyon ng skill.

---

## Mga Mapagkukunan

Gumawa, sumubok, at mag-deploy ng toolbox sa Foundry **Katalogo ng tool — Foundry Agent Service** (Microsoft Agent Framework — provider ng Microsoft Foundry)mga tool **Pangkalahatang-ideya ng Guardrails** Magsimula sa Foundry sa VS Code **Foundry Toolkit** (Model Context Protocol). [Pangkalahatang-ideya ng Foundry Agent Service](../lesson-14-memory-and-skills/README.md) (Mga prompt agent sa Foundry Agent Service) Gamitin ang Microsoft Copilot harness kasama ng mga prompt agent

---

## preview

- [Anunsyo ng Microsoft Copilot harness at katatagan ng naka-host na agent](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Mga agent na pinapagana ng Microsoft Copilot harness sa Copilot Studio](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Mga agent na pinapagana ng Microsoft Copilot harness sa Copilot Studio (Mga sanggunian)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Gumawa, sumubok, at mag-deploy ng toolbox sa Foundry](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Katalogo ng tool — Foundry Agent Service (Microsoft Agent Framework — provider ng Microsoft Foundry)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [mga tool](https://modelcontextprotocol.io/)
- [Pangkalahatang-ideya ng Guardrails](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Magsimula sa Foundry sa VS Code](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Foundry Toolkit (Model Context Protocol)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pangkalahatang-ideya ng Foundry Agent Service](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mga prompt agent sa Foundry Agent Service](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Paghahambing ng mga declarative at custom engine agent para sa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Pagsasama ng Microsoft Agent Framework sa Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Nakaraan:** [Aralin 5 — Mga naka-host na agent para sa production](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Susunod:** [Aralin 7 — Maramihang Agent at A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->