# Talaan ng mga pagbabago

Lahat ng kapansin-pansing pagbabago sa **Pagbuo ng mga AI Agent mula sa Simula hanggang sa Production** ay nakadokumento rito.

Nakabatay ang format sa [Panatilihin ang Talaan ng mga Pagbabago](https://keepachangelog.com/en/1.1.0/).
Isa itong patuloy na umuunlad na kurikulum sa halip na isang software package na may bersyon, kaya pinagsama-sama ang mga entry
ayon sa petsa kung kailan nailabas ang isang hanay ng mga pagbabago sa halip na ayon sa semantic version number.

## 11 Disyembre 2026

- In-update ang pampublikong batayang imahe ng dev-container sa
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, habang pinananatili ang
  Python 3.12 runtime ng kurso at ang tahasang pag-pin sa major na bersyon ng imahe.
- Nagdagdag ng saklaw ng CI na bumubuo sa buong dev container, nagpapatakbo ng setup command nito,
  sinusuri ang mga dependency at nagpapatakbo ng root test suite bilang hindi-root na `vscode` user.
  Pinipigilan ng isang offline contract test ang mga update sa imahe na palihim na magpalit ng Python
  nang hindi ina-update ang CI matrix ng kurso.

## 10 Disyembre 2026

- Idinagdag ang [Lesson 8: Mga Hosted Agent sa Sarili Mong AKS Cluster](./lesson-8-hosted-agents-on-aks/README.md)
  para sa **preview na** opsyon na magdala ng sarili mong AKS. Tinutukoy nito kung kailan ito pipiliin, ang pinagsasaluhang modelo ng pagpapatakbo
  at mga identity, mga limitasyon ng preview (kabilang ang kawalan ng deployment ng source code, kaya kailangan ng
  container image), networking at mga pahintulot, at gabay sa pag-deploy, pagtawag at pagsubaybay.
  May kasama itong sample agent na nakabatay sa container at may `azure.yaml` na gumagamit ng
  `agentHosting`, pati offline na `aks_preflight.py` tool na sumusuri kung natutugunan ng AKS cluster ang
  mga nakadokumentong kinakailangan. May bagong `aks-hosted-agents` skill at mga offline test din. Ang
  sample agent at ang container image nito ay sinubukan sa isang live na `gpt-5.1` deployment sa labas ng AKS.
  Sinusunod ng paglalaan ng cluster, deployment sa AKS at pagsubaybay ang Microsoft Learn at ang opisyal na
  sample, at hindi sinubukan ang mga ito mula simula hanggang wakas dahil kailangan ng subscription na may naka-enable na preview at
  mga bayad na Kata node.
- Idinagdag ang [lab ng naka-save na prompt agent at Microsoft Copilot harness](./lesson-2-agent-development/saved-agents/README.md).
  Maaaring paghambingin ng mga mag-aaral ang isang naka-bersyong kahulugan ng prompt, isang preview harness na may workspace ng file para sa bawat pag-uusap,
  at ang kasalukuyang naka-host na Python runtime. Pinapahintulutan ng sample ng harness ang pagbasa at pagsulat ng/file
  nang hindi pinapagana ang mga shell command, pagkuha mula sa web o mga subagent.
- In-update ang mga executable sample para gumamit ng magkakatugma at naka-pin na bahagi ng SDK. Itinama ang pagpaparehistro ng DevUI,
  pag-i-index ng vector store, mga input sa pagsusuri, naka-host na deployment, pag-replay ng pag-uusap sa ChatKit,
  pagtuklas sa Toolbox na may authentication, at paghawak sa kahilingan at/tugon ng A2A.
- Pinalawak ang [CI ng kurso](./README.md#validate-the-samples) mula sa byte-compilation at mga link sa binagong dokumento
  patungo sa mga runtime contract test, pagsusuri sa frontend, pagbuo ng container na nagpapasimula sa mga naka-host na agent ng Lesson 4
  at Lesson 8 AKS, pagsusuri sa mga kahulugan ng azd, at lahat ng pinananatiling Markdown.
  Hindi kailangan ng mga pull request at lingguhang run ang mga kredensyal ng Azure. Maaaring itutok ng hiwalay at manu-manong smoke test
  ang pagsusuri sa kasalukuyang naka-host, default na prompt, o pinamamahalaang harness deployment. Sinusuri ang mga workflow ng GitHub Actions
  gamit ang actionlint, kabilang ang mga template ng deployment at pagsusuri ng Lesson 13.
  Natuklasan ng unang run na naka-host sa GitHub ang dalawang depektong hindi nakita sa mga lokal na run: muling binuo ng lychee 0.24 ang
  archive nito, kaya inilipat ang link checker sa `lychee-action` 2.9.0, at muling sumusubok ngayon ang mga container probe
  sa anumang error sa koneksyon, dahil nire-reset ng Docker sa Linux ang koneksyon sa naka-publish na port
  hanggang sa magsimulang makinig ang server sa loob ng container.
- Pinalawak ang Dependabot mula sa GitHub Actions upang masaklaw din ang pitong naka-pin na hanay ng kinakailangan ng Python, ang ChatKit
  frontend at ang mga batayang imahe ng container. Pinagsasama ang mga update sa lingguhang pull request, pagkatapos ng
  pitong araw na palugit, para masubukan ng workflow ng pagpapatunay ng kurso ang mga ito bago i-merge.
- Inilipat ang napatunayang toolchain sa **azd 1.40.2** at sa **extension ng Foundry agents na 1.3.1**
  (na dating `1.0.0-beta.22`). Sinusubukan ng mga pull request ang mga naka-pin na bersyong ito. Sinusubukan din ng lingguhang run ang
  pinakabagong azd at ang `azd ext install microsoft.foundry`, na siyang paraan ng pag-install na itinuturo ng mga lesson, kaya natutukoy doon ang bagong upstream release
  bago ito makarating sa mga mag-aaral. Hindi kasama sa
  `microsoft.foundry` bundle ang Beta evaluations extension
  (`azure.ai.evaluations`, na ginagamit ng `azd ai eval`) o ang Beta dataset extension
  (`azure.ai.dataset`, na ginagamit ng `azd ai dataset`); tahasang ini-install ng mga lesson na nangangailangan sa mga ito ang mga extension.
  Ipinakita ng malinis na install run na hindi pumapasa sa pagsusuri ng dokumentasyon ang mga dataset command sa paglilinis ng Lesson 9
  hangga't hindi naka-pin ang extension na iyon.
- Nagdagdag ng mga offline repository contract test (`tests/test_repository_contracts.py`). Nang patakbuhin ang
  pagsusuri ng CI laban sa sinadyang sirang manifest, lumabas na `azd ai agent doctor --local-only` hindi
  sinusuri kung umiiral ang entry point para sa code-deploy, kaya sinusuri ng mga test ang folder ng proyekto, entry point, Dockerfile at mga dokumentadong variable ng bawat azd definition. Nabibigo rin ang mga ito kapag hindi
  naisama sa CI ang isang test suite, at sinusuri ang mga source para sa mga retiradong modelo, lumang client, at live na identifier o lihim.
  Bawat tuntunin ay pinatunayang bumabagsak kapag may sinadyang paglabag nang hindi inilalabas ang tumugmang halaga.
  Idinagdag ang pagsusuri sa dokumentasyon,
- , na lumulutas sa `.github/scripts/check_azd_docs.py`mga command sa `azd` mga halimbawa ng Markdown at mga block ng GitHub Actions
  gamit ang `run:` ng naka-install na CLI, at nabibigo `--help`kapag
  may hindi kilalang subcommand o flag. Tumatakbo ito sa CI gamit ang mga bersyon ng extension na naka-pin sa
  `.github/azd-extensions.txt`, at linggu-linggo gamit ang pinakabagong release, kaya natutukoy ang pinalitang flag
  bago ito maranasan ng mag-aaral. Sinuri ng huling lokal na run, sa malinis na azd configuration na naglalaman lamang ng mga
  naka-pin na extension, ang 337 command (na may 64 na magkakaibang) at walang lumang command. Iniulat ng naunang pagsubok sa
  dokumentong may anim na sinadyang error ang lahat ng anim.
- Idinokumento ang lifecycle ng modelo at nagdagdag ng lingguhang pananggalang. Nakalista sa Microsoft Learn ang `gpt-5-codex` pagreretiro ng
  sa 17 Marso 2027 at ng `gpt-5.1` sa 13 Hulyo 2027, kaya isinasaad na ito ngayon sa root README at `AGENTS.md` at
  ipinaliliwanag kung paano lumipat sa mas bagong modelo. `.github/scripts/check_model_lifecycle.py` Binabasa ng
  ang iskedyul ng pagreretiro ng Learn, hinahanap ang bawat modelong binabanggit ng mga source, at nagbibigay ng babala 180 araw bago ang pagreretiro at
  nabibigo 60 araw bago ito. Tumatakbo ito sa lingguhang iskedyul sa halip na sa mga pull request. Hindi binago ang mga modelo ng kurso
  at kailangan pa ring mapagpasyahan ang gagawin bago ang mga petsang iyon.
- Sinubukan ang Lessons 1–7 gamit ang live na proyekto ng Microsoft Foundry (`gpt-5.1`) at inayos ang mga natuklasan.
  Binabasa na ngayon ng client ng Lesson 7 ang A2A Agent Card bago tawagin ang server, at hindi na inuulit ng server
  ang huling sagot. Sa unang live smoke run, sumagot ang naka-host na agent ng Lesson 4 sa isang kahilingan
  na wala sa saklaw, kaya pinahigpit ang mga tagubilin nito sa saklaw at pumapasa na ngayon ang buong smoke set. Hindi pinatakbo ang isang
  sample ng Lesson 2 na nangangailangan ng personal na GitHub token, at hindi sinubukan nang live ang mga hakbang sa sarili mong
  storage at capability host ng Lesson 5.
- Idinagdag ang [Lesson 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (na preview), na may
  paulit-ulit na proseso ng pag-optimize batay sa pagsusuri at pagrerepaso ng mga kandidato. Pinahusay ng live na nanguna ang nasukat na
  iskor ngunit nag-overfit sa maliit na dataset, kaya hinihingi ng lesson ang pagsusuri gamit ang hiwalay na datos bago ito gamitin.
- Idinagdag ang [Lesson 10: Mga Routine](./lesson-10-routines/README.md) (na preview), na may mga naka-iskedyul at
  na-trigger ng event na pagtakbo ng agent, kasaysayan ng mga run, pamamahala ng lifecycle at paglilinis. Sinubukan nang live ang mga one-time at limang-minutong
  cron routine; nakadokumento ngunit hindi napatunayan ang mga landas na na-trigger ng event.
- Idinagdag ang [Lesson 11: Mga Voice Agent](./lesson-11-voice-agents/README.md), na sumasaklaw sa GA managed voice
  na landas at sa mga limitasyon ng preview para sa realtime, telephony at mga kaugnay na feature. Sinubukan nang live ang mga client na typed-text at WAV; hindi pa napatutunayan ang malinis na
  pag-install `azd deploy` at input mula sa mikropono.
- Idinagdag ang [Lesson 12: Pagsubaybay sa Production](./lesson-12-production-monitoring/README.md), na sumasaklaw sa
  mga trace ng Application Insights, KQL at tuloy-tuloy na pagsusuri. Muling pinatakbo nang live ang mga huling na-filter na query para sa mga run, dami at
  error, at isang beses lang binibilang ng mga ito ang mga agent span sa server.
- Idinagdag ang [Lesson 13: CI/CD para sa mga Agent](./lesson-13-agent-cicd/README.md), na may mga template ng GitHub Actions
  para sa mga offline na pagsusuri ng pull request, smoke test sa staging, mga evaluation gate, pag-promote at rollback.
  Muling pinatakbo ang mga command laban sa pansamantalang proyekto; hindi pinatakbo ang alinman sa GitHub-hosted run o
  `azd pipeline config` deployment.
- Idinagdag ang [Lesson 14: Memorya at mga Skill](./lesson-14-memory-and-skills/README.md) (na preview), na sumasaklaw sa
  memorya sa pagitan ng mga pag-uusap, paghihiwalay ng mga user, pagbura ng memorya at mga reusable skill na may bersyon. Sinubukan nang live ang mga workflow ng
  SDK; `azd ai skill` hindi pa napatutunayan ang mga operasyon ng CLI.

## 2 Disyembre 2026

### Idinagdag ang
- **Pagpili ng uri ng agent** sa Lesson 1: Foundry prompt, voice-based prompt at mga naka-host na agent;
  mga direktang tawag sa Responses API; mga declarative at custom engine agent ng Microsoft 365 Copilot; at
  ang Microsoft Copilot harness bilang pagpili ng runtime, hindi bilang isa pang uri ng agent.
- Maiikling paliwanag sa Lessons 4–7 kung bakit gumagamit ng naka-host na agent ang Developer Onboarding Agent, kung paano sumasaklaw ang mga toolbox sa iba't ibang uri ng agent, at kung paano naiiba ang mga built-in na subagent sa mga naka-network na A2A peer.
  Paghahambing para sa production, item sa checklist ng pamamahala sa runtime at pagsasanay sa pag-uuri ng senaryo
- sa Lesson 5, kasama ang kasalukuyang mga link sa source sa bawat lesson.
  Binago

### Pinatunayan ang update batay sa dokumentasyon ng Microsoft
- Learn noong **2 Disyembre 2026**. Nananatili sa
  preview ang Copilot harness sa Foundry **(na may pagpili lamang sa oras ng paglikha, walang)**, suporta sa sariling modelo at walang rekomendasyong gamitin sa production.
  Nilinaw ang pag-upgrade ng Copilot Studio
- na preview **(na lumilikha ng bagong harness agent mula sa)**, karaniwang agent, kumpara sa pagpili ng runtime sa Foundry na para lamang sa oras ng paglikha.
  Itinama ang lumang gabay:
- Azure AI User → Foundry User **libre;**, pagsubaybay na laging naka-on →/telemetry na tahasang kino-configure at maaaring may singil; kasalukuyang isinasagawa ang migration → ang sample na nailipat na; at mga pahayag tungkol sa Code Interpreter → ang inilabas na coding sample na modelo lamang ang ginagamit.
  Inihiwalay ang pribadong networking sa batayang
  pagpili ng standard storage: sinusuportahan ng sariling virtual networking ang dalawa. Pinanatili ang pagkakaiba ng Hosted Agent at Capability Host.
- Tinukoy bilang historikal o halimbawang materyal ang mga naunang sipi ng Toolbox SDK at naglagay ng link sa kasalukuyang gabay sa pamamahala nang hindi binabago ang mga sample ng code o naka-pin na dependency. Nilinaw na itinatala ng gabay sa migration/ang mga pirma ng SDK noong Hulyo, hindi ang kasalukuyang mga bersyon ng dependency.
  Pinalitan sa root README ang placeholder para sa mga opsyon sa pagho-host sa hinaharap ng pangkalahatang-ideya ng mga uri ng agent,
- at ginawang past tense ang gabay tungkol sa pagreretiro ng GitHub Models.
  Inayos ang mga nailipat na link sa resource ng ChatKit at A2A, nilagyan ng link ang dokumentasyon ng Learn MCP sa halip na endpoint nito para sa programmatic access, at inalis ang hindi umiiral na entry ng implementation plan sa Lesson 4.
  Hindi na sinusuportahan
- Inalis ang
  Foundry declarative workflow
- na preview na
  itinigil noong 1 Disyembre 2026

### Gumamit ng / orchestration na nakabatay sa code gamit ang Microsoft Agent Framework sa isang naka-host na agent. Hindi nito itinitigil ang mga workflow ng Agent
- **Framework. Tingnan ang (gabay sa migration ng serbisyo) nananatiling sanggunian sa SDK noong Hulyo 2026, hindi gabay sa pagbabago ng serbisyo..** 13 Hulyo 2026
  Idinagdag ang
  Kalinisan ng repository para sa pampublikong pagbabahagi [— pinatibay ang](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` gamit ang nakalaang seksyon para sa

## Python

### mga notebook
- **mga lihim** at OS `.gitignore` mga baryasyon ng env-file, habang pinananatiling
  naka-track ang bawat / . Idinagdag ang / , isang / gabay para sa contributor (na agent, at mga file ng skill ng kurso. `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)Binago `*.env.example`
  Inihanda ang repository para sa pampublikong pagbabahagi: inalis ang mga personal at live-environment identifier `CHANGELOG.md`gaya ng pangalan ng account, proyekto, resource group at identity `AGENTS.md` mula sa mga inilathalang dokumento, at inilipat palabas ng repository ang panloob na/ulat ng pagsusuri sa kakulangan sa modernisasyon
  narito ang buod nito para sa mga mag-aaral sa

### talaan ng mga pagbabago
- Isang kumpletong teknikal, terminolohikal at kurikular na update na iniayon ang kurso sa
  (platform na Microsoft Foundry 2026. Tingnan ang) para sa mga detalye ng migration sa antas ng code.
  Idinagdag ang/Lesson 5 – Mga Naka-host na Agent para sa Production (: Hosted Agent kumpara sa
  Capability Host, sariling Cosmos DB).

## [2026 Foundry modernisation]

Storage
**AI Search, memorya at pagpapanatili ng thread,** mga workflow ng pag-apruba sa Hosted MCP, at checklist ng pamamahala. `MIGRATION-GUIDE.md` Lesson 6 – Microsoft Toolbox

### : minsanang tukuyin at sentral na pamahalaan ang mga tool
- **, kasama ang runnable na sample ng paggamit** (`lesson-5-hosted-agents-production/`)na kumokonekta sa toolbox sa pamamagitan ng iisang MCP endpoint.
  Lesson 7 – Multi-Agent at A2A / : ilantad ang isang agent sa pamamagitan ng bukas na / Agent-to-Agent
  protocol na A2A
- **at gumamit ng remote agent bilang peer** (`lesson-6-toolbox/`). Napatunayan nang live mula simula hanggang wakas.
  (dagdag) (`toolbox_agent.py`) (dagdag)
  (dagdag)
- **(dagdag)** (`lesson-7-multi-agent-a2a/`)(dagdag)
  (dagdag) ((dagdag)) (dagdag) (`a2a_server.py`) (dagdag)
  (`a2a_client.py`)(dagdag)
- **Ahente ng Rekomendasyon sa Gawain** (`lesson-2-agent-development/task-recommendation-agent.py`):
  ipinatutupad ang Lesson 1 Scenario 2 gamit ang GitHub remote MCP server bilang tool.
- **Script sa pag-setup ng vector store** (`setup_vector_store.py`): lumilikha at naglalagay ng laman sa vector store
  na kailangan ng ahente sa paghahanap ng empleyado (na nabanggit dati ngunit nawawala).
- **CI smoke test + static gate** (`.github/workflows/smoke-test-hosted-agent.yml`): isang `static` job ang nagpapatakbo
  `py_compile` at markdown-link-check sa bawat PR/push; isang `smoke` job ang nagpapatakbo ng AI Smoke Test
  action laban sa naka-deploy na naka-host na agent (OIDC, `workflow_dispatch`).
- **Mga paunang kailangan at gabay sa pag-setup** na idinagdag sa bawat lesson at sa root README
  (Python 3.12 pataas, `az login`, gabay sa mga modelo, gastos at paglilinis).
- **Bagong pangunahing dokumento**: `MIGRATION-GUIDE.md`.

### Mga pagbabago
- **Pagpapalit ng brand**: *Azure AI Foundry* → **Microsoft Foundry** sa buong kurso.
- **Paglipat ng SDK** sa kasalukuyang surface ng Microsoft Agent Framework — gumagamit na ngayon ang mga sample ng
  `agent-framework` `1.2.0` kasama ang `FoundryChatClient` at ang **Responses API**, na pumapalit sa
  naunang `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mga pattern.
- **Mga naka-pin na dependency**: `requirements.txt` ay nagpi-pin na ngayon sa `agent-framework`, `agent-framework-foundry`
  at mga kaugnay na package sa halip na mag-install ng mga pre-release na hindi naka-pin, kaya nagiging reproducible ang mga sample.
- **Mga variable ng kapaligiran** na iniayon sa kabuuan ng `deploy.py`, `agent.yaml`, `main.py` at ng
  `.env.example` mga file.
- Mga diagram ng arkitektura sa README at ang/katalogo ng mga sitwasyon ng ahente ay muling isinulat upang tumugma sa inilabas na code.

### Mga inayos
- Inayos ang sirang link sa root README papunta sa Lesson 4 (`lesson-4-agentdeployment`).
- Isinulat ang dating walang laman na README ng Lesson 3 (mga pagsusuri + observability).
- Pinalitan ang hindi na inirerekomendang `asyncio.get_event_loop().run_until_complete` pattern sa
  ahente ng learning-recommendation.

### Hindi na inirerekomenda / Inalis
- Inalis ang lahat ng paggamit sa hindi na ginagamit na **GPT-4o / GPT-4.1** mga modelo. Gumagamit na ngayon ang mga sample para sa Chat at pagsusuri ng
  **gpt-5.1**; gumagamit naman ang mga sample para sa coding ng **gpt-5-codex**.
- Idinokumento na **GitHub Models** ay ihihinto na (Hulyo 30, 2026); nagbibigay ang kurso ng access sa lahat ng modelo
  sa pamamagitan ng Microsoft Foundry at hindi ito nakadepende sa GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->