# Aralin 1: Disenyo ng AI Agent

Sa araling ito, magdidisenyo ka ng assistant para sa unang linggo ng isang developer sa trabaho. Pipiliin mo ang uri ng agent, magpapasya kung sino ang namamahala sa routing sa pagitan ng mga espesyalista, at itutugma ang bawat gawain sa onboarding sa mga tool at data na kailangan nito.

> **Bago mo simulan ang kurso.** Konseptuwal ang unang araling ito — walang code na kailangang patakbuhin.
> Mula sa [Aralin 2](../lesson-2-agent-development/README.md) pasulong, kakailanganin mo ng: **Azure
> subscription** na may access sa **Microsoft Foundry**, isang naka-deploy na **`gpt-5.1` model**
> (`gpt-5-codex` para sa mga gawain sa coding), **Python 3.12+**, at ng **Azure CLI**
> (`az login`). Tingnan ang [Mga Kakailanganin Mo](../README.md#what-you-need) sa README ng kurso para sa kumpletong
> listahan at mga link.

## Ano ang mga AI Agent?

![Ano ang mga AI Agent?](../../../translated_images/tl/what-are-ai-agents.47a544a1d03481ab.webp)

Gumagamit ang isang agent ng model at mga tagubilin upang magpasya kung paano isasagawa ang isang gawain. Halimbawa, kapag nagtanong ang isang bagong empleyado ng “Sino ang namamahala sa aking team?”, dapat hanapin ng employee agent ang sagot, hindi hulaan ito.

- **Model at mga tagubilin:** Binibigyang-kahulugan ng model ang kahilingan; ipinapaliwanag ng mga tagubilin nito ang gawain nito at kung kailan dapat sumangguni sa directory.
- **Mga tool:** Hinahayaan ng isang tool ang agent na gumawa ng isang bagay sa labas ng model, gaya ng paghahanap sa isang file o pagtatanong sa isang API tungkol sa mga bukas na issue.
- **State ng pag-uusap:** Dinadala ng state ang konteksto sa pagitan ng mga turn. Ang pag-alala sa isang bagay sa magkakahiwalay na pag-uusap ay nangangailangan ng tahasang disenyo para sa pag-iimbak at pagkuha; hindi ito awtomatikong nangyayari.

## Pagpili ng uri ng agent

Bago pumili ng mga tool, magpasya kung gaano kalaking bahagi ng agent ang kailangan mong pangasiwaan. Inilalarawan ng Microsoft ang mga
uri ng agent sa bawat platform, kaya hindi maaaring basta ipagpalit ang mga pangalang Foundry prompt agent at Microsoft 365 declarative agent.
Magsimula sa tanong na ito para sa production: **sino ang namamahala sa orchestration
at runtime — Microsoft o ikaw?** Ang orchestration ay ang lohika na pumipili ng susunod na model call,
tool, espesyalista o hakbang sa pag-apruba. Hindi nangangahulugang ang Microsoft ang namamahala sa
lohikang iyon dahil lamang managed ang hosting: pinapatakbo ng isang hosted agent ang iyong code sa imprastrukturang pinamamahalaan ng Foundry.

### Magsimula sa platform at sa hangganan ng pananagutan

Gamitin ang pangkalahatang gabay na ito upang itugma ang antas ng kontrol sa iyong senaryo ng onboarding, sa halip na
awtomatikong piliin ang pinakanababagong opsyon.

| Platform at opsyon | Ang ibinibigay mo | Sino ang namamahala sa orchestration at execution? | Piliin ito kapag |
|---|---|---|---|
| **Foundry Agent Service: prompt agent** | Isang model, mga tagubilin at mga suportadong tool, na naka-save bilang configuration na may bersyon | Pinapatakbo ng Foundry ang agent at pinag-uugnay ang model at mga tool nito; tinatawag mo ito sa pamamagitan ng Responses API | Saklaw ng mga tagubilin at suportadong tool ang gawain, nang walang custom na runtime code |
| **Foundry Agent Service: voice-based prompt agent** | Ang configuration ng voice agent | Pinamamahalaan ng Foundry ang orchestration; kumokonekta ang mga client sa pamamagitan ng Voice Live | Kailangan mo ng real-time na pasalitang interaksyon nang hindi nagho-host ng voice orchestration |
| **Foundry Agent Service: hosted agent** | Ang iyong code at framework, na naka-package bilang container | Ikaw ang namamahala sa lohika ng application; ibinibigay ng Foundry ang endpoint, identity, scaling, mga session at observability | Kailangan mo ng custom na orchestration, middleware, state, branching, mga pag-apruba ng tao o multi-agent flow |
| **Microsoft 365 Copilot: declarative agent** | Mga tagubilin, kaalaman at aksyon | Ibinibigay ng Copilot ang orchestrator at mga model nito, nang hindi nangangailangan ng karagdagang engine hosting | Gusto mong palawakin ang Copilot sa loob ng umiiral nitong orchestration at mga kontrol ng Microsoft 365 |
| **Microsoft 365 Copilot: custom engine agent** | Ang iyong mga model at orchestration | Ikaw ang namamahala sa engine at nagsasaayos ng hosting sa labas ng Microsoft 365 | Kailangan mo ng mga kumplikado o autonomous na workflow, o pakikipagtulungan sa pagitan ng mga agent |

Ginagamit sa kursong ito ang **Microsoft Foundry**. Maaaring gumamit ang isang hosted agent ng Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK o ibang framework; ang container ang hangganan ng deployment,
hindi ito nangangahulugang kailangang gumamit ng isang partikular na orchestration library. Naging pangkalahatang available ang resilience para sa mga matagal na tumatakbong hosted
agent noong **28 Oktubre 2026**. Ang availability na iyon ay hindi awtomatikong
nagbibigay ng resilience sa bawat application: panatilihin sa iyong disenyo ang recovery at paghawak sa mga nauulit na aksyon.

Ang direktang pagtawag sa **Responses API** ay isa pang opsyon kapag ang iyong application ang namamahala sa
definition at hindi nangangailangan ng naka-save na agent resource. Huwag ipagkamali ang pattern na iyon sa pag-deploy ng
prompt agent na may bersyon o ng hosted application. Ang Foundry declarative workflows (preview) ay itinigil
noong **1 Disyembre 2026**; para sa mga bagong custom workflow, gumamit ng code-based orchestration gamit ang Microsoft
Agent Framework sa isang hosted agent.

### Ituring ang Microsoft Copilot harness bilang isang pagpipilian sa runtime

Ang **Microsoft Copilot harness** ay nagbibigay ng agent loop na pinamamahalaan ng Microsoft. Pinipili nito ang mga hakbang habang
umuusad ang trabaho, tumatawag ng mga tool, gumagamit ng mga skill na maaaring gamitin muli, nagtatrabaho sa mga file sa isang sandbox at
nagtatalaga ng mga gawaing may takdang saklaw sa mga built-in na subagent. Hindi ito ikaapat na uri ng Foundry agent.

Sa Foundry, pumasok ang harness sa **public preview noong 28 Oktubre 2026**. Piliin ito para sa isang
**prompt agent** na nangangailangan ng maraming hakbang gamit ang tool, skill, file o command nang hindi kailangang
patakbuhin ng iyong team ang loop. Nananatiling prompt agent ang resource, na tinatawag sa pamamagitan ng endpoint nito na
Responses API na partikular sa agent. Kabilang sa mga kakayahan nito ang mga
tool para sa file system, shell, web fetch at subagent, mga skill na naka-package sa mga `SKILL.md` folder, at mga katugmang MCP tool. Bawat pag-uusap ay may
hiwalay na sandboxed workspace.

> **Mahalagang punto:** Sa Foundry, piliin ang Microsoft Copilot harness **(preview)** sa oras lamang ng
> paglikha ng agent; hindi suportado ang paglipat ng isang umiiral na agent. Hindi
> suportado sa runtime na ito ang bring-your-own-model. Hindi inirerekomenda ng Microsoft ang preview para sa mga production workload.

Ihambing ang dalawang runtime sa [lab para sa naka-save na agent](../lesson-2-agent-development/saved-agents/README.md):
magtanong muna sa isang default na prompt agent ng checklist, pagkatapos ay hilingin sa harness na mag-save ng isa at basahin ito sa susunod na turn.

Inaalok din ng Copilot Studio ang Microsoft Copilot harness kasama ng standard harness nito.
Ang paggawa gamit ang natural na wika **(preview)** ay pumapalit sa tahasang paggawa ng mga topic; pinapalitan ng mga skill ang
prompt tool, at pinapalitan ng mga hook ang mga topic para sa lifecycle behavior. Kabilang dito ang native na Code
Interpreter at memory **(preview)**, na may pagsingil batay sa paggamit sa **Copilot Credits**.
Ang upgrade ng Studio **(preview)** ay maaaring gumawa ng bagong harness agent mula sa isang standard agent; huwag
ipagpalagay na pareho ang mga limitasyon sa pagpili ng Foundry sa lahat ng platform.

### Paghiwalayin ang mga desisyon para sa production

Pumili ng loop na pinamamahalaan ng Microsoft kapag sapat na ang suportadong gawi. Pumili ng hosted agent
kapag kailangan mong pangasiwaan ang framework, orchestration, middleware, mga dependency o process model.
Sa alinmang kaso, suriin ang mga identity, pahintulot ng tool, hangganan ng pag-apruba, tracing at gastos bago
mag-deploy. Hindi inaalis ng managed runtime ang pananagutan sa ginagawa ng iyong mga tool.

Para sa mga gumagamit ng Microsoft 365, minamana ng mga declarative agent ang mga kontrol sa seguridad, compliance at
Responsible AI ng Microsoft 365. Binibigyan ka ng mga custom engine agent ng kontrol ngunit nananatili sa iyo ang mga responsibilidad sa seguridad
at compliance ng iyong engine. Maaari ring i-publish ang mga Foundry agent sa Microsoft
Teams at Microsoft 365 Copilot: hindi tinutukoy ng lugar kung saan ginagamit ng mga tao ang isang agent kung sino ang namamahala sa engine nito.

> **Mahalagang punto:** Gusto mo bang ang Microsoft ang magpatakbo ng decision loop? Pumili ng declarative agent o Foundry
> prompt agent; isaalang-alang ang Copilot harness **(preview)** sa Foundry pagkatapos lamang tanggapin ang mga
> tuntunin ng preview nito. Kailangan mo bang pangasiwaan ang loop na iyon? Pumili ng custom engine agent o Foundry hosted agent.

### Bakit hosted agent ang ginagamit sa kursong ito

Saklaw ng iyong Developer Onboarding Agent ang mga responsibilidad ng **Employee Search**, **Task Recommendation** at
**Code Assistant** . Hinahayaan ka ng Microsoft Agent Framework na pangasiwaan ang routing,
mga handoff at multi-agent orchestration ng mga ito sa halip na umasa sa isang nakapirming managed loop. **Ito ang
dahilan kung bakit nagde-deploy ng hosted agent ang Aralin 4.** Sadyang nagsisimula ang deployment na iyon sa isang
agent na gumagamit ng tool para sa paghahanap ng empleyado, pag-aaral at coding, hindi sa buong workflow ng mga espesyalista; itinuturo ng Mga Aralin 2–3
ang mga handoff, at nagdaragdag ang Aralin 7 ng mga magkakaugnay na peer. Pinananatili ng hosted agent ang landas na iyon tungo sa custom
orchestration nang hindi mo kailangang pangasiwaan mismo ang imprastruktura ng hosting.

## Ang Use Case Natin para sa AI Agent

![Ano ang Binubuo Natin?](../../../translated_images/tl/what-are-we-building.1ff3b9a752eb8570.webp)

Para sa kursong ito, bubuo tayo ng AI Agent application na tumutulong sa mga bagong developer na makapagsimula sa ating AI Agent Development Team!

Bago tayo gumawa ng anumang development work, ang unang hakbang sa paglikha ng isang matagumpay na AI Agent application ay ang pagtukoy ng malinaw na mga senaryo kung paano natin inaasahang gagamitin ng mga tao ang ating mga AI Agent.

Para sa application na ito, gagamitin natin ang mga senaryong ito:

**Senaryo 1**:  Isang bagong empleyado ang sumali sa ating organisasyon at gustong malaman ang higit pa tungkol sa team na sinalihan niya at kung paano makipag-ugnayan dito.

**Senaryo 2:** Gustong malaman ng isang bagong empleyado kung ano ang pinakamagandang unang gawain na maaari niyang simulan.

**Senaryo 3:** Gustong mangalap ng isang bagong empleyado ng mga learning resource at sample ng code upang matulungan siyang simulan ang gawain.

## Pagtukoy sa mga Tool at Serbisyo

Ngayong nagawa na natin ang mga senaryong ito, ang susunod na hakbang ay itugma ang mga ito sa mga tool at serbisyong kakailanganin ng ating mga AI agent upang makumpleto ang mga gawain.

Ang prosesong ito ay nasa ilalim ng Context Engineering dahil magtutuon tayo sa pagtiyak na may tamang konteksto ang ating mga AI Agent sa tamang oras upang makumpleto ang mga gawain.

Gawin natin ito sa bawat senaryo at isagawa ang mahusay na agentic design sa pamamagitan ng paglilista ng gawain, mga tool at ninanais na resulta ng bawat agent.

![Disenyo ng Agent](../../../translated_images/tl/agent-design.07edb7ae37f47803.webp)

### Senaryo 1 - Employee Search Agent

**Gawain** - Sagutin ang mga tanong tungkol sa mga empleyado sa organisasyon gaya ng petsa ng pagsali, kasalukuyang team, lokasyon at huling posisyon.

**Mga tool** - Datastore ng kasalukuyang listahan ng mga empleyado at org chart

**Mga resulta** - Nakakakuha ng impormasyon mula sa datastore upang sagutin ang mga pangkalahatang tanong tungkol sa organisasyon at mga partikular na tanong tungkol sa mga empleyado.

### Senaryo 2 - Task Recommendation Agent

**Gawain** - Batay sa karanasan ng bagong empleyado bilang developer, magmungkahi ng 1–3 issue na maaari niyang pagtrabahuhan.

**Mga tool** - GitHub MCP Server upang makuha ang mga bukas na issue at bumuo ng developer profile

**Mga resulta** - Itugma ang mga kamakailang nakikitang commit ng isang developer sa mga bukas na issue sa isang repository na tinukoy niya. Kung masyadong maikli ang available na history upang makapagbigay ng rekomendasyon, ipaliwanag kung ano ang kulang.

### Senaryo 3 - Code Assistant Agent

**Gawain** - Batay sa mga bukas na issue na inirekomenda ng Task Recommendation Agent, magsaliksik at magbigay ng mga resource at bumuo ng mga code snippet upang matulungan ang empleyado.

**Mga tool** - Microsoft Learn MCP upang maghanap ng mga resource; isang coding model upang bumuo ng mga custom na code snippet.

**Mga resulta** - Kung hihingi ka ng karagdagang tulong sa coding, ginagamit ng workflow ang Microsoft Learn MCP upang
maghanap ng mga resource, pagkatapos ay ipinapasa ang gawain sa Coding Agent upang bumuo ng mga snippet na may paliwanag.
Bumubuo ng code ang kasamang coding sample gamit ang model; hindi nito pinapatakbo ang code na iyon sa Code
Interpreter.

## Pagdidisenyo ng Arkitektura ng Ating Agent Application

Ngayong natukoy na natin ang bawat Agent, gumawa tayo ng architecture diagram na tutulong sa atin na maunawaan kung paano magtutulungan at magkakahiwalay na gagana ang bawat agent depende sa gawain:

![Arkitektura ng Agent](../../../translated_images/tl/agent-architecture.4fd5efa371e77a3c.webp)

Sa Aralin 2, magkahiwalay na tumatakbo ang GitHub task recommender. Kopyahin ang isang inirekomendang issue sa onboarding workflow kung gusto mo ng tulong sa pagsasaliksik o pag-code nito. Ang workflow mismo ang nagruruta sa pagitan ng mga espesyalista sa empleyado, pag-aaral at coding.

## Mga Susunod na Hakbang

Ngayong nadisenyo na natin ang bawat agent at ang ating agentic system, magpatuloy tayo sa susunod na aralin kung saan bubuuin natin ang bawat agent na ito!

## Mga Resource

- [Pangkalahatang-ideya ng Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mga prompt agent sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gamitin ang Microsoft Copilot harness kasama ng mga prompt agent (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunsyo ng Microsoft Copilot harness at resilience ng hosted agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mga agent na pinapagana ng Microsoft Copilot harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Ihambing ang mga declarative at custom engine agent para sa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasyon ng Microsoft Agent Framework sa Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pagtigil at migration ng Foundry declarative workflow](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Resilience para sa mga matagal na tumatakbong hosted agent](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Susunod:** [Aralin 2 — Pagbuo ng Agent](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->