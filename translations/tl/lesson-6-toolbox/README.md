# Aralin 6: Microsoft Toolbox — Mga Pinamamahalaang Tool para sa mga Agent

Mula sa [Aralin 5](../lesson-5-hosted-agents-production/README.md) tumatakbo ang naka-host mong agent sa
produksyon, gamit ang storage at pamamahala na kailangan ng iyong organisasyon. Pero balikan ang
agent sa Aralin 4: naka- **hardcode** ang bawat tool sa `main.py` — ang URL ng Microsoft Learn MCP, ang
vector store para sa paghahanap ng file, at iba pa. Gumagana ito para sa iisang agent. Hindi ito **makaka** sukat sa
organisasyong may dose-dosenang agent at team.

Ipinapakilala sa araling ito ang **Microsoft Toolbox**: ang paraan ng Foundry para bigyang-kahulugan ang isang piniling hanay ng mga
tool **nang minsanan**, at pamahalaan ang mga ito **nang sentralisado**, at ilantad ang mga ito sa anumang agent sa pamamagitan ng iisang **pinamamahalaan
na endpoint**. Karaniwang magagamit na ang [serbisyo ng Toolbox](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
maaaring magkaiba ang yugto ng paglabas ng mga indibidwal na tool at integrasyon ng client.

## Mga Layunin sa Pagkatuto

Sa pagtatapos ng araling ito, magagawa mong:

- Ipaliwanag ang problemang dulot ng pagdami ng tool na nilulutas ng Toolbox.
- Ilarawan kung paano buuin, tuklasin, gamitin, at pamahalaan ang mga tool ng toolbox.
- **Bumuo** ng bersyon ng toolbox gamit ang Foundry SDK.
- **Gumamit** ng toolbox mula sa lokal na Microsoft Agent Framework agent sa pamamagitan ng iisang MCP endpoint.
- Gamitin **ang paglalagay ng bersyon** upang maglabas ng mga pagbabago sa tool nang walang pagbabago sa code ng agent o muling pag-deploy.
- Ilapat **ang pamamahala**: RBAC, paglalagay ng kredensyal, at mga pananggalang (RAI) na patakaran.

---

## Mga Kinakailangan

1. Nakumpleto na ang [Aralin 4](../lesson-4-agentdeployment/README.md) at mas mainam kung
   [Aralin 5](../lesson-5-hosted-agents-production/README.md).
2. Isang **proyektong Microsoft Foundry** na may pahintulot na gumawa at mamahala ng mga resource ng toolbox.
3. **Azure CLI** na naka-authenticate: `az login`. Humihingi ng mga token ang sample para sa
   `https://ai.azure.com/.default` gamit ang developer identity mo.
4. **Python 3.12+** na may naka-install na mga dependency ng kurso (`python -m pip install -r requirements.txt`
   mula sa root ng repository).
5. Isang model deployment (halimbawa `gpt-5.1`). Sa root `.env`, itakda ang `FOUNDRY_PROJECT_ENDPOINT`
   sa endpoint ng proyekto mo at ang `FOUNDRY_MODEL` sa **pangalan ng deployment**.

---

## 1. Ang problema: pagdami ng tool

Maaaring umasa ang iisang agent sa maraming tool — REST API, MCP server, connector, at flow — na bawat isa ay may sariling
modelo ng authentication at responsableng team. Habang lumalawak ito sa isang organisasyon:

- Muling **ipinatutupad ng mga team ang parehong tool** nang magkakahiwalay.
- **Nadodoble ang mga kredensyal** sa iba't ibang agent at repository.
- **Nagiging hindi magkakatugma ang pamamahala** — bawat agent ay nagpapatupad o (nakalilimot sa) patakaran nang mag-isa.
- Kaunti ang **nakikitang impormasyon** tungkol sa mga umiiral na tool o kung sino ang gumagamit sa mga ito.

Nabibinbin ang mga developer — hindi dahil kulang ang kakayahan ng mga modelo, kundi dahil **nagiging
hadlang ang integrasyon ng tool**.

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

May imprastraktura na ang mga negosyo — gateway, vault ng kredensyal, patakaran, at observability.
Ang kulang ay karanasan ng developer na nagbabalot sa mga ito bilang isang bagay na **magagamit muli,
madaling matuklasan, at pinamamahalaan bilang default**. Iyan ang Toolbox.

---

## 2. Ano ang Toolbox

Ang **Toolbox** ay isang **pinamamahalaang Foundry resource**. Minsanang magtakda ng piniling hanay ng mga tool, pamahalaan
ang mga ito nang sentralisado sa Foundry, at ilantad ang mga ito sa pamamagitan ng **iisang endpoint na tugma sa MCP** na magagamit ng anumang
agent. Sa runtime, pinangangasiwaan ng platform ang **paglalagay ng kredensyal, pagre-refresh ng token, at
pagpapatupad ng patakaran ng negosyo**.

Dahil pinamamahalaang resource ang toolbox, maaari kang magdagdag, mag-alis, o muling mag-configure ng mga tool **nang hindi
binabago ang code ng agent mo** — palaging kumokonekta ang agent sa iisang endpoint.

Inilalarawan ng [pangkalahatang-ideya ng Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
ang apat na paraan ng paggamit sa mga tool:

| Haligi | Pinapahintulutan nito |
|--------|-----------------|
| **Bumuo** | Pumili ng mga tool, i-configure ang mga koneksyon ng mga ito, at mag-publish ng bersyon. |
| **Tumuklas** | Gamitin ang paghahanap ng tool para maghanap ng mga kaugnay na tool nang hindi inililista ang bawat kahulugan sa bawat kahilingan sa modelo. |
| **Gumamit** | Ikonekta ang isang agent sa iisang endpoint na tugma sa MCP para tumuklas at tumawag ng mga tool. |
| **Pamahalaan** | Pamahalaan nang sentralisado ang access, mga patakaran, at pag-promote ng bersyon. |

Ang interface para sa paggamit ay **bukas**: maaaring gumamit ng toolbox ang anumang runtime o client na tugma sa MCP —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio, o
pasadyang code.

Maaaring ibahagi ang mga toolbox sa iba't ibang uri ng agent; hindi lang para sa mga naka-host na agent ang mga ito.
Maaaring tumawag ng toolbox ang isang prompt agent na gumagamit ng Microsoft Copilot harness **(preview)** ngunit kailangan ng sarili nitong
instance identity ang papel na **Foundry User** sa proyekto, bukod pa sa papel ng user mo.
Italaga lang ang papel na iyon kapag umiiral na ang agent; tingnan ang
[mga kinakailangan sa identity ng harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Mga uri ng tool na maaaring lamanin ng toolbox

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · mga sanggunian sa Skill (preview), pati na rin ang
**Guardrail (RAI) policy** na inilalapat sa antas ng toolbox.

> **Tip:** Gumamit ng magkakaibang pangalan at malinaw na paglalarawan para matukoy ng modelo ang pagkakaiba ng magkakahawig na tool.
> Tingnan ang [gabay sa toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> para sa suporta batay sa tool, rehiyon, modelo, at client.

---

## 3. Bumuo ng toolbox

Gamit ang `azure-ai-projects` package ng kurso, gamitin ang `project.toolboxes.create_version` at isang klase ng tool na partikular sa toolbox. Nagpa-publish ang sumusunod na halimbawa ng bersyong naglalaman ng paghahanap ng dokumentasyon sa Microsoft Learn na read-only.
naghahanap sa dokumentasyon ng Microsoft Learn na read-only.
Ang pagpapatakbo nito ay magsusulat sa proyekto mo sa Foundry **Kapag pinatakbo ito, may isusulat sa proyekto mo sa Foundry**. Kung mayroon ka nang
toolbox, laktawan ang hakbang na ito at gamitin ang consumer endpoint nito.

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
i-configure ang isang Foundry **koneksyon** at tukuyin ang `project_connection_id`nito; huwag maglagay ng API
key sa agent mo. Maaari ka ring mamahala ng mga toolbox gamit ang REST API, `azd`, o Foundry Toolkit.

---

## 4. Gumamit ng toolbox mula sa agent mo

Naglalantad ang toolbox ng **MCP endpoint**. May dalawang paraan:

| Papel | Endpoint | Kailan gagamitin |
|------|----------|-------------|
| **Toolbox consumer** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Ikonekta ang mga agent. Palaging naghahatid ng **default na bersyon**. |
| **Toolbox developer** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Subukan ang isang partikular na bersyon bago ito i-promote. |

> **Ikonekta ang mga agent sa *consumer* endpoint.** Dahil palagi nitong inihahatid ang default na bersyon, maaari kang
> mag-promote ng mga bagong bersyon **nang hindi binabago ang code ng agent o muling nagde-deploy**.

### Ikonekta ang lokal na agent

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) ay gumagamit ng `FoundryToolbox`, na nasa
prerelease `agent-framework-foundry-hosting` package. Di-gaya ng naka-host na MCP tool na tinatawag ng serbisyo ng modelo,
tumatakbo ang adapter na ito sa proseso ng agent mo. Ina-authenticate nito ang **parehong** pagtuklas ng tool at mga pagtawag sa tool
at itinutugma ang mga setting ng pag-apruba ng bawat tool sa toolbox sa mga kahilingan sa pag-apruba ng Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Itakda ang mga variable na ito sa root mo `.env`. Gamitin ang pinagkakatiwalaang HTTPS endpoint ng sarili mong toolbox:
nagpapadala ang adapter ng Foundry bearer token sa URL na iyon.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Mag-verify muna.** Gumamit ng authenticated na MCP client na may **partikular sa bersyon na** endpoint at
> `tools/list` para siyasatin ang mga pangalan ng tool. Pinatutunayan ng paglilista ang pagtuklas, hindi ang downstream access: subukan ang isang
> read-only na pagtawag sa tool bago i-promote ang bersyon.

### Patakbuhin ang sample para sa paggamit

Mula sa root ng repository:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Buksan ang lokal na DevUI URL na ipinakita para sa port **8096**. Kung hihingin, gamitin ang DevUI token na ipinakita sa
terminal mo; para lang ito sa lokal na session na ito. Para sa halimbawa sa itaas, hilingin ang “Search Microsoft
Learn for the prerequisites for a Foundry toolbox.” Suriin ang pangalan at mga argumento ng tool bago
aprubahan ang paghahanap. Kung magbalik ang pagtuklas o pagtawag ng `401` o `403`, tingnan kung aling identity ang
uma-access sa toolbox at, nang hiwalay, kung aling koneksyon ang uma-access sa downstream service nito.

Para tingnan ang wiring ng sample **nang walang Azure**, patakbuhin ang `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Gumagamit ito ng loopback MCP server at sintetikong token, hindi ng proyekto sa Foundry.

---

## 5. Paglalagay ng bersyon: ligtas na maglabas ng mga pagbabago sa tool

Nagbibigay ang paglalagay ng bersyon sa Toolbox ng tahasang kontrol kung kailan magkakabisa ang mga pagbabago:

1. **Gumawa** ng bagong bersyon ng toolbox na may na-update na hanay ng mga tool.
2. **Subukan** ito gamit ang partikular sa bersyong (developer) endpoint.
3. **I-promote** ito sa `default_version` kapag handa ka na.

Awtomatikong makukuha ng bawat agent na nakaturo sa **consumer** endpoint ang na-promote na bersyon — **walang
pagbabago sa code at walang muling pag-deploy**. (Awtomatikong nagiging default ang unang bersyong gagawin mo.)

Katumbas sa pamamahala ng tool ang blue/green deployment: hiwalay mong sinusuri ang pagbabago,
pagkatapos ay sabay-sabay na inililipat ang default para sa lahat ng consumer.

---

## 6. Pamamahala: kung paano pinahuhusay ng Toolbox ang kontrol

Ang Toolbox ay **pinamamahalaan bilang default**. Narito ang mga paraan ng pamamahalang dapat mong malaman:

- **RBAC.** Ibigay ang papel na **Foundry User** sa proyekto ng toolbox sa **developer** na
  namamahala ng mga bersyon at, para sa mga daloy ng OAuth, sa bawat **end user** na ang identity ay ipinapasa bilang proxy.
  Kailangan ding italaga ito sa sariling instance identity ng mga prompt agent. Para sa mga naka-host na agent,
  beripikahin ang tumatawag na identity at ang mga kinakailangan sa authentication ng koneksyon sa halip na ipagpalagay
  na magagamit sa runtime ang mga pahintulot ng developer mo.
- **Mga kredensyal na sentralisado.** Nasa mga **koneksyon**, ng Foundry ang mga kredensyal ng tool, hindi sa code ng agent
  o `.env` mga file. Inilalagay ng platform ang mga ito at nagre-refresh ng mga token sa runtime.
- **Mga pananggalang (patakaran ng RAI).** Mag-attach ng pinangalanang patakaran para sa responsableng AI sa isang bersyon ng toolbox sa pamamagitan ng
  `policies.rai_config.rai_policy_name`. Tumatakbo ito sa **antas ng toolbox**, nang hiwalay sa anumang
  filter ng nilalaman sa antas ng modelo, habang sinusuri ang mga input at output ng tool.
- **Pag-apruba ng MCP.** `tools/list` iniuulat ang patakaran para sa bawat tool. Hindi **hinaharangan**
  ng endpoint ng toolbox `tools/call` ang mga tawag `require_approval="always"`para sa **runtime ng agent** kailangang huminto at maghintay
  sa pasya ng user bago ang bawat tawag. Huwag palitan ng pangkalahatang “never require” ang patakaran ng metadata ng adapter. Tingnan ang
  Ipatupad ang pag-apruba sa tool [Ipatupad ang pag-apruba sa tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Pribadong networking.** Sinusuportahan ng Toolbox ang mga configuration ng virtual network para sa mga negosyong
  nagpapanatili ng trapiko sa loob ng kanilang network.
- **Visibility.** Dahil naka-catalog nang sentralisado ang mga tool, sa wakas ay makakakuha ka ng talaan ng kung ano ang
  umiiral at kung sino ang gumagamit nito.

---

## Mga praktikal na pagsasanay

1. **I-refactor ang Aralin 4.** Naka-hardcode sa agent ng Aralin 4 ang Microsoft Learn MCP tool. Ilarawan kung paano mo
   ilipat ang tool na iyon sa isang `agent-tools` toolbox at ituro muli ang `main.py` sa consumer ng toolbox
   endpoint. Ano ang magbabago sa `main.py`? Ano ang hindi na mananatili roon?
2. **Magdisenyo ng pagtaas ng bersyon.** Kailangan mong magdagdag ng Web Search tool sa isang aktibong toolbox na ginagamit ng limang
   agent. Ilarawan ang pagkakasunod-sunod na paggawa → pagsubok → pag-promote at ipaliwanag kung bakit hindi kailangang muling i-deploy ang alinman sa limang agent.
   hindi kailangang muling i-deploy.
3. **Piliin ang mga identity para sa authentication.** Para sa naka-host na agent na tumatawag sa OAuth-based na MCP tool sa pamamagitan ng
   toolbox, ilista kung aling mga identity ang nangangailangan ng papel na **Foundry User** at kung bakit.
4. **Paglalagay ng pananggalang.** Ipaliwanag ang pagkakaiba ng filter ng nilalaman sa antas ng modelo at
   pananggalang ng toolbox, at magbigay ng sitwasyong partikular na nangangailangan ng pananggalang ng toolbox.

---

## Kaugnay: skills

Nagbabahagi ang toolbox ng **mga tool** (mga bagay na matatawag ng agent). Ang **skill** ay nagbabahagi ng **mga tagubilin** (isang naka-bersyong pakete ng kaalamang sinusunod ng agent). [Aralin 14](../lesson-14-memory-and-skills/README.md) (preview) ang naghahambing sa dalawa at nagpapakita kung paano gumawa at maglagay ng bersyon sa isang skill.

---

## Mga Mapagkukunan

- [Gumawa, sumubok, at mag-deploy ng toolbox sa Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Katalogo ng tool — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — provider ng Microsoft Foundry (mga tool)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Pangkalahatang-ideya ng mga pananggalang](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Magsimula sa Foundry sa VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Pangkalahatang-ideya ng Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mga prompt agent sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gamitin ang Microsoft Copilot harness kasama ng mga prompt agent (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunsyo ng Microsoft Copilot harness at katatagan ng naka-host na agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mga agent na pinapagana ng Microsoft Copilot harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Ihambing ang mga declarative at custom na engine agent para sa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasyon ng Microsoft Agent Framework sa Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Nakaraan:** [Aralin 5 — Mga Naka-host na Agent para sa Production](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Susunod:** [Aralin 7 — Multi-Agent at A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->