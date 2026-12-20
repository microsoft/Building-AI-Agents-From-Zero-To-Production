# Aralin 1: Pagdidisenyo ng AI Agent

Sa araling ito, magdidisenyo ka ng assistant para sa unang linggo ng isang developer sa trabaho. Pipili ka ng uri ng agent, magpapasya kung sino ang may kontrol sa pagruruta sa pagitan ng mga espesyalista, at itutugma ang bawat gawain sa onboarding sa mga tool at data na kailangan nito.

> **Bago mo simulan ang kurso.** Konseptuwal ang unang araling ito — walang code na kailangang patakbuhin.
> Simula sa [Aralin 2](../lesson-2-agent-development/README.md) kakailanganin mo ang: isang **Azure
> subscription** na may access sa **Microsoft Foundry**, isang naka-deploy na **`gpt-5.1` model**
> (`gpt-5-codex` para sa mga gawain sa coding), **Python 3.12+**, at ang **Azure CLI**
> (`az login`). Tingnan ang [Mga Kailangan Mo](../README.md#what-you-need) sa README ng kurso para sa buong
> listahan at mga link.

## Ano ang mga AI Agent?

![Ano ang mga AI Agent?](../../../translated_images/tl/what-are-ai-agents.47a544a1d03481ab.webp)

Gumagamit ang isang agent ng model at mga tagubilin upang magpasya kung paano isasagawa ang isang gawain. Halimbawa, kapag nagtanong ang isang bagong empleyado ng “Sino ang namamahala sa aking team?”, dapat hanapin ng employee agent ang sagot, hindi manghula.

- **Model at mga tagubilin:** Binibigyang-kahulugan ng model ang kahilingan; ipinapaliwanag ng mga tagubilin nito ang trabaho nito at kung kailan dapat sumangguni sa directory.
- **Mga tool:** Binibigyang-daan ng isang tool ang agent na gumawa ng isang bagay sa labas ng model, gaya ng paghahanap sa isang file o paghiling sa isang API ng mga bukas na issue.
- **State ng pag-uusap:** Dinadala ng state ang konteksto sa pagitan ng mga turn. Ang pag-alala sa isang bagay sa magkakahiwalay na pag-uusap ay nangangailangan ng tahasang disenyo para sa pag-iimbak at pagkuha; hindi ito awtomatikong nangyayari.

## Pagpili ng uri ng agent

Bago pumili ng mga tool, magpasya kung gaano kalaking bahagi ng agent ang kailangan mong kontrolin. Inilalarawan ng Microsoft ang mga
uri ng agent sa bawat platform, kaya hindi mapagpapalit ang mga pangalang Foundry prompt agent at Microsoft 365 declarative agent.
Magsimula sa tanong na ito para sa production: **sino ang may kontrol sa orchestration
at runtime — Microsoft o ikaw?** Ang orchestration ay ang lohikang pumipili ng susunod na pagtawag sa model,
tool, espesyalista o hakbang ng pag-apruba. Hindi kinakailangang ang Microsoft ang may kontrol sa lohikang iyon
kapag managed ang hosting: pinapatakbo ng hosted agent ang iyong code sa imprastrakturang pinamamahalaan ng Foundry.

### Magsimula sa platform at saklaw ng kontrol

Gamitin ang pangkalahatang gabay na ito upang itugma ang antas ng kontrol sa iyong senaryo ng onboarding, sa halip na
piliin agad ang pinakanababagong opsyon bilang default.

| Platform at opsyon | Ang ibinibigay mo | Sino ang may kontrol sa orchestration at execution? | Piliin ito kapag |
|---|---|---|---|
| **Foundry Agent Service: prompt agent** | Isang model, mga tagubilin at suportadong tool, na naka-save bilang configuration na may bersyon | Pinapatakbo ng Foundry ang agent at kinokoordina ang model at mga tool nito; tinatawag mo ito sa pamamagitan ng Responses API | Saklaw ng mga tagubilin at suportadong tool ang gawain, nang walang custom na runtime code |
| **Foundry Agent Service: voice-based prompt agent** | Ang configuration ng voice agent | Pinamamahalaan ng Foundry ang orchestration; kumokonekta ang mga client sa pamamagitan ng Voice Live | Kailangan mo ng real-time na pasalitang interaksyon nang hindi ikaw ang nagho-host ng voice orchestration |
| **Foundry Agent Service: hosted agent** | Ang iyong code at framework, na nakabalot bilang container | Ikaw ang may kontrol sa lohika ng application; ang Foundry ang nagbibigay ng endpoint, identity, scaling, mga session at observability | Kailangan mo ng custom na orchestration, middleware, state, branching, mga pag-apruba ng tao o mga multi-agent flow |
| **Microsoft 365 Copilot: declarative agent** | Mga tagubilin, kaalaman at aksyon | Ibinibigay ng Copilot ang orchestrator at mga model nito, nang walang karagdagang engine hosting | Gusto mong palawakin ang Copilot sa loob ng kasalukuyang orchestration at mga kontrol ng Microsoft 365 |
| **Microsoft 365 Copilot: custom engine agent** | Ang iyong mga model at orchestration | Ikaw ang may kontrol sa engine at nagsasaayos ng hosting sa labas ng Microsoft 365 | Kailangan mo ng mga kumplikado o autonomous na workflow, o kolaborasyon sa pagitan ng mga agent |

Ginagamit ng kursong ito ang **Microsoft Foundry**. Maaaring gumamit ang hosted agent ng Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK o ibang framework; ang container ang hangganan ng deployment,
hindi isang kinakailangang gumamit ng partikular na orchestration library. Ang resilience para sa mga hosted
agent na matagal tumatakbo ay naging generally available noong **28 Oktubre 2026**. Hindi awtomatikong nagiging resilient ang bawat
application dahil dito: isama pa rin sa iyong disenyo ang recovery at paghawak sa mga naulit na aksyon.

Ang direktang pagtawag sa **Responses API** ay isa pang opsyon kapag kontrolado ng iyong application ang
depinisyon at hindi ito nangangailangan ng naka-save na agent resource. Huwag ipagkamali ang pattern na iyon sa pag-deploy ng
prompt agent na may bersyon o ng hosted application. Ang Foundry declarative workflows (preview) ay itinigil
noong **1 Disyembre 2026**; para sa mga bagong custom workflow, gumamit ng code-based orchestration gamit ang Microsoft
Agent Framework sa isang hosted agent.

### Ituring ang Microsoft Copilot harness bilang pagpili ng runtime

Ang **Microsoft Copilot harness** ay nagbibigay ng agent loop na pinamamahalaan ng Microsoft. Pumipili ito ng mga hakbang habang
umuusad ang trabaho, tumatawag ng mga tool, gumagamit ng mga skill na maaaring gamitin muli, nagtatrabaho sa mga file sa sandbox at
nagbibigay ng mga gawaing may takdang saklaw sa mga built-in na subagent. Hindi ito pang-apat na uri ng Foundry agent.

Sa Foundry, pumasok ang harness sa **public preview noong 28 Oktubre 2026**. Piliin ito para sa isang
**prompt agent** na nangangailangan ng maraming hakbang gamit ang tool, skill, file o command nang hindi kailangang
patakbuhin ng iyong team ang loop. Nananatiling prompt agent ang resource, na tinatawag sa pamamagitan ng Responses API endpoint
na partikular sa agent nito. Kabilang sa mga kakayahan nito ang mga tool para sa file system, shell, web-fetch at subagent,
mga skill na nakabalot sa mga `SKILL.md` folder, at mga katugmang MCP tool. Bawat pag-uusap ay may
sariling workspace na nasa sandbox.

> **Mahalagang punto:** Sa Foundry, piliin ang Microsoft Copilot harness **(preview)** kapag
> ginagawa lamang ang agent; hindi suportado ang pagpapalit ng isang umiiral na agent. Hindi suportado ang bring-your-own-model
> sa runtime na ito. Hindi inirerekomenda ng Microsoft ang preview para sa mga production workload.

Ihambing ang dalawang runtime sa [lab para sa naka-save na agent](../lesson-2-agent-development/saved-agents/README.md):
humingi muna ng checklist sa isang default na prompt agent, pagkatapos ay hilingin sa harness na mag-save ng isa at basahin ito sa susunod na turn.

Nag-aalok din ang Copilot Studio ng Microsoft Copilot harness kasama ng standard harness nito.
Ang paggawa gamit ang natural na wika **(preview)** ay pumapalit sa tahasang paggawa ng topic; pinapalitan ng mga skill ang
mga prompt tool, at pinapalitan ng mga hook ang mga topic para sa lifecycle behavior. Kasama rito ang native na Code
Interpreter at memory **(preview)**, na may singil batay sa paggamit sa **Copilot Credits**.
Ang upgrade ng Studio **(preview)** ay maaaring gumawa ng bagong harness agent mula sa standard agent; huwag
ipagpalagay na eksaktong pareho ang mga limitasyon ng pagpili sa Foundry sa lahat ng platform.

### Ihiwalay ang mga desisyon para sa production

Pumili ng loop na pinamamahalaan ng Microsoft kapag sapat ang suportadong behavior. Pumili ng hosted agent
kapag kailangan mong kontrolin ang framework, orchestration, middleware, mga dependency o process model.
Sa alinmang kaso, suriin ang mga identity, pahintulot ng tool, hangganan ng pag-apruba, tracing at gastos bago
ang deployment. Hindi inaalis ng managed runtime ang responsibilidad sa ginagawa ng iyong mga tool.

Para sa mga user ng Microsoft 365, namamana ng mga declarative agent ang mga kontrol ng Microsoft 365 para sa seguridad, compliance at
Responsible AI. Binibigyan ka ng mga custom engine agent ng kontrol ngunit ikaw pa rin ang may responsibilidad sa seguridad
at compliance ng iyong engine. Maaari ring i-publish ang mga Foundry agent sa Microsoft
Teams at Microsoft 365 Copilot: hindi tinutukoy ng lugar kung saan ginagamit ng mga user ang agent kung sino ang may kontrol sa engine nito.

> **Mahalagang punto:** Gusto mo bang ang Microsoft ang magpatakbo ng decision loop? Pumili ng declarative agent o Foundry
> prompt agent; isaalang-alang ang Copilot harness **(preview)** sa Foundry matapos lamang tanggapin ang mga
> tuntunin ng preview nito. Kailangan mo bang kontrolin ang loop na iyon? Pumili ng custom engine agent o Foundry hosted agent.

### Bakit hosted agent ang ginagamit sa kursong ito

Saklaw ng iyong Developer Onboarding Agent ang mga responsibilidad sa **Employee Search**, **Task Recommendation** at
**Code Assistant** Binibigyang-daan ka ng Microsoft Agent Framework na kontrolin ang pagruruta,
mga handoff at multi-agent orchestration ng mga ito sa halip na umasa sa isang nakapirming managed loop. **Ito ang
dahilan kung bakit nagde-deploy ng hosted agent sa Aralin 4.** Sadyang nagsisimula ang deployment na iyon sa isang agent
na gumagamit ng tool para sa employee search, learning at coding, hindi sa buong specialist workflow; itinuturo ng mga Aralin 2–3
ang mga handoff, at nagdaragdag ang Aralin 7 ng mga peer na magkakaugnay sa network. Pinananatili ng hosted agent ang landas na iyon patungo sa custom na
orchestration nang hindi mo kailangang pamahalaan mismo ang imprastraktura ng hosting.

## Ang Use Case ng Ating AI Agent

![Ano ang Ating Binubuo?](../../../translated_images/tl/what-are-we-building.1ff3b9a752eb8570.webp)

Para sa kursong ito, bubuo tayo ng AI Agent application na tumutulong sa mga bagong developer na makapagsimula sa ating AI Agent Development Team!

Bago tayo gumawa ng anumang development work, ang unang hakbang sa pagbuo ng matagumpay na AI Agent application ay ang pagtukoy ng malinaw na mga senaryo kung paano natin inaasahang gagamitin ng mga user ang ating mga AI Agent.

Para sa application na ito, gagamitin natin ang mga senaryong ito:

**Senaryo 1**:  Isang bagong empleyado ang sumali sa ating organisasyon at gustong malaman ang higit pa tungkol sa team na sinalihan niya at kung paano makipag-ugnayan sa kanila.

**Senaryo 2:** Gustong malaman ng isang bagong empleyado kung ano ang pinakamagandang unang gawain para simulan niya.

**Senaryo 3:** Gustong mangalap ng isang bagong empleyado ng mga learning resource at code sample upang matulungan siyang simulan ang gawaing ito.

## Pagtukoy sa mga Tool at Serbisyo

Ngayong nabuo na natin ang mga senaryong ito, ang susunod na hakbang ay itugma ang mga ito sa mga tool at serbisyong kakailanganin ng ating mga AI agent upang makumpleto ang mga gawain.

Ang prosesong ito ay bahagi ng Context Engineering dahil magtutuon tayo sa pagtiyak na may tamang konteksto ang ating mga AI Agent sa tamang oras upang makumpleto ang mga gawain.

Gawin natin ito sa bawat senaryo at magsagawa ng mahusay na agentic design sa pamamagitan ng paglilista ng gawain, mga tool at ninanais na resulta ng bawat agent.

![Disenyo ng Agent](../../../translated_images/tl/agent-design.07edb7ae37f47803.webp)

### Senaryo 1 - Employee Search Agent

**Gawain** - Sagutin ang mga tanong tungkol sa mga empleyado sa organisasyon gaya ng petsa ng pagsali, kasalukuyang team, lokasyon at huling posisyon.

**Mga tool** - Datastore ng kasalukuyang listahan ng mga empleyado at org chart

**Mga resulta** - Nakakakuha ng impormasyon mula sa datastore upang sagutin ang mga pangkalahatang tanong tungkol sa organisasyon at mga partikular na tanong tungkol sa mga empleyado.

### Senaryo 2 - Task Recommendation Agent

**Gawain** - Batay sa karanasan ng bagong empleyado bilang developer, magmungkahi ng 1–3 issue na maaari niyang gawin.

**Mga tool** - GitHub MCP Server upang makuha ang mga bukas na issue at bumuo ng developer profile

**Mga resulta** - Itugma ang mga kamakailang nakikitang commit ng developer sa mga bukas na issue sa repository na tinukoy niya. Kung masyadong maikli ang available na history upang makagawa ng rekomendasyon, ipaliwanag kung ano ang kulang.

### Senaryo 3 - Code Assistant Agent

**Gawain** - Batay sa mga bukas na issue na inirekomenda ng "Task Recommendation" Agent, magsaliksik at magbigay ng mga resource at bumuo ng mga code snippet upang matulungan ang empleyado.

**Mga tool** - Microsoft Learn MCP para maghanap ng mga resource; isang coding model para bumuo ng mga custom na code snippet.

**Mga resulta** - Kung hihingi ka ng karagdagang tulong sa coding, ginagamit ng workflow ang Microsoft Learn MCP upang
maghanap ng mga resource, at pagkatapos ay ipinapasa sa Coding Agent ang pagbuo ng mga snippet na may mga paliwanag.
Ang kasamang coding sample ay bumubuo ng code gamit ang model; hindi nito pinapatakbo ang code na iyon sa Code
Interpreter.

## Pagdidisenyo ng Arkitektura ng Ating Agent Application

Ngayong natukoy na natin ang bawat isa sa ating mga agent, gumawa tayo ng architecture diagram na tutulong sa atin na maunawaan kung paano magtutulungan at magkakahiwalay na gagana ang bawat agent depende sa gawain:

![Arkitektura ng Agent](../../../translated_images/tl/agent-architecture.4fd5efa371e77a3c.webp)

Sa Aralin 2, magkahiwalay na tumatakbo ang GitHub task recommender. Kopyahin ang isang inirekomendang issue sa onboarding workflow kung gusto mo ng tulong sa pagsasaliksik o pag-code nito. Ang workflow mismo ang nagruruta sa pagitan ng mga espesyalista sa employee, learning at coding.

## Mga Susunod na Hakbang

Ngayong nadisenyo na natin ang bawat agent at ang ating agentic system, magpatuloy tayo sa susunod na aralin kung saan bubuuin natin ang bawat isa sa mga agent na ito!

## Mga Resource

- [Pangkalahatang gabay sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mga prompt agent sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gamitin ang Microsoft Copilot harness sa mga prompt agent (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunsyo ng Microsoft Copilot harness at resilience ng hosted agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mga agent na pinapagana ng Microsoft Copilot harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Paghambingin ang mga declarative at custom engine agent para sa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasyon ng Microsoft Agent Framework sa Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pagtigil at paglilipat ng Foundry declarative workflow](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Resilience para sa mga hosted agent na matagal tumatakbo](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Susunod:** [Aralin 2 — Pagbuo ng Agent](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->