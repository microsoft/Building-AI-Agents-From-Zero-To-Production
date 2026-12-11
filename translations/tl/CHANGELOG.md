# Talaan ng mga pagbabago

Lahat ng kapansin-pansing pagbabago sa **Pagbuo ng mga AI Agent mula sa Simula hanggang Production** ay nakadokumento rito.

Nakabatay ang format sa [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Isa itong patuloy na umuunlad na kurikulum sa halip na isang software package na may mga bersyon, kaya pinagsama-sama ang mga entry
batay sa petsa kung kailan naisama ang isang pangkat ng mga pagbabago, sa halip na sa isang semantikong numero ng bersyon.

## 10 Disyembre 2026

- Idinagdag [Aralin 8: Mga Hosted Agent sa Sarili Mong AKS Cluster](./lesson-8-hosted-agents-on-aks/README.md)
  para sa **preview** na opsyong magdala ng sarili mong AKS. Tinutukoy rito kung kailan ito dapat piliin, ang pinagsasaluhang modelo ng pagpapatakbo
  at mga pagkakakilanlan, ang mga limitasyon ng preview (kabilang ang kawalan ng deployment ng source code, kaya kailangan ang isang
  container image), networking at mga pahintulot, at isang gabay sa pag-deploy, pagtawag at pagsubaybay
  kasama ang isang halimbawang agent na nakabatay sa container at may `azure.yaml` na gumagamit ng
  `agentHosting`, at isang offline `aks_preflight.py` tool na sumusuri sa isang AKS cluster ayon sa
  mga nakadokumentong kinakailangan. May kasama ring bagong `aks-hosted-agents` skill at mga offline na pagsubok. Sinubukan ang
  halimbawang agent at ang container image nito sa isang live na `gpt-5.1` deployment sa labas ng AKS.
  Sinusunod ng paglalaan ng cluster, pag-deploy sa AKS at pagsubaybay ang Microsoft Learn at ang opisyal na
  sample, at hindi pa nasubukan ang mga ito mula simula hanggang dulo dahil nangangailangan ang mga ito ng subscription na may naka-enable na preview at
  mga Kata node na may bayad.
- Idinagdag ang isang [lab para sa naka-save na prompt agent at Microsoft Copilot harness](./lesson-2-agent-development/saved-agents/README.md).
  Maaaring paghambingin ng mga mag-aaral ang isang may-bersyong depinisyon ng prompt, isang preview harness na may workspace ng file para sa bawat pag-uusap, at ang kasalukuyang naka-host na Python runtime. Pinapahintulutan ng sample ng harness ang pagbasa at pagsulat ng
  file workspace, at pinapagana ng sample ng harness ang pagbasa ng file/at pagsulat
  nang hindi pinapagana ang mga shell command, pagkuha ng datos sa web o mga subagent.
- In-update ang mga executable na sample upang gumamit ng mga katugma at naka-pin na bahagi ng SDK. Itinama ang pagpaparehistro ng DevUI,
  pag-i-index ng vector store, mga input sa pagsusuri, naka-host na deployment, pag-replay ng pag-uusap sa ChatKit,
  pagtuklas ng Toolbox na may pagpapatotoo at paghawak sa kahilingan ng A2A/at tugon.
- Pinalawak ang [CI ng kurso](./README.md#validate-the-samples) mula sa byte-compilation at mga link sa binagong dokumento
  patungo sa mga runtime contract test, pagsusuri ng frontend, mga build ng container na nagpapaandar sa mga naka-host na agent ng Aralin 4
  at Aralin 8 na AKS, pagsusuri sa depinisyon ng azd, at lahat ng pinananatiling Markdown.
  Hindi nangangailangan ng mga kredensyal ng Azure ang mga pull request at lingguhang pagpapatakbo. Maaaring
  ituro ng hiwalay na manu-manong smoke test ang isang kasalukuyang naka-host, default na prompt, o pinamamahalaang harness deployment. Nililint ang mga workflow ng GitHub Actions
  gamit ang actionlint, kabilang ang mga template ng deployment at pagsusuri ng Aralin 13.
  May natuklasang dalawang depekto sa unang pagpapatakbo sa GitHub-hosted na kapaligiran na hindi nakita sa mga lokal na pagpapatakbo: muling binuo ng lychee 0.24 ang archive nito,
  kaya inilipat ang link checker sa `lychee-action` 2.9.0, at inuulit na ngayon ng mga pagsusuri sa container
  ang anumang error sa koneksyon dahil nire-reset ng Docker sa Linux ang koneksyon sa isang naka-publish na port
  hanggang sa makinig na ang server sa loob ng container.
- Pinalawak ang Dependabot lampas sa GitHub Actions upang saklawin ang pitong naka-pin na hanay ng kinakailangan sa Python, ang frontend ng ChatKit
  at ang mga batayang imahe ng container. Pinagsasama-sama ang mga update sa lingguhang pull request pagkatapos ng
  pitong araw na palugit, upang masubukan muna ng workflow ng pagpapatunay ng kurso ang mga ito bago pagsamahin.
- Inilipat ang napatunayang toolchain sa **azd 1.40.2** at sa extension ng **Foundry agents 1.3.1**
  (na dati ay `1.0.0-beta.22`). Sinusubok sa mga pull request ang mga naka-pin na bersyong ito. Sinusubok din sa lingguhang pagpapatakbo ang
  pinakabagong azd at `azd ext install microsoft.foundry`, na siyang paraan ng pag-install na itinuturo ng mga aralin
  upang lumitaw roon ang bagong upstream release bago ito makarating sa mga mag-aaral. Hindi kasama sa
  `microsoft.foundry` bundle ang extension na Beta evaluations
  (`azure.ai.evaluations`, na ginagamit ng `azd ai eval`) o ang extension na Beta dataset
  (`azure.ai.dataset`, na ginagamit ng `azd ai dataset`); tahasang ini-install ng mga araling nangangailangan sa mga ito.
  Ipinakita ng malinis na pag-install na nabigo sa pagsusuri ng dokumentasyon ang mga command sa paglilinis ng Aralin 9
  hanggang sa mai-pin ang extension na iyon.
- Idinagdag ang mga offline na contract test ng repository (`tests/test_repository_contracts.py`). Nang patakbuhin ang pagsusuri ng CI
  laban sa manifest na sadyang may sira, ipinakita nitong `azd ai agent doctor --local-only` ay hindi
  nagsusuri kung mayroon ang entry point ng code-deploy, kaya sinusuri ng mga test ang folder ng proyekto, entry point, Dockerfile at mga dokumentadong variable ng bawat depinisyon ng azd.
  Nabibigo rin ang mga ito kapag hindi naka-wire sa CI ang isang test suite, at ini-scan ang source para sa mga retiradong modelo, lumang client, at mga live na identifier o lihim.
  Tinitiyak ng mga patakarang ito na nagdudulot ng pagkabigo ang isang paunang inilagay na paglabag nang hindi inililimbag ang katugmang halaga.
  Nakumpirma sa bawat tuntunin na nabibigo ito kapag may paunang inilagay na paglabag, nang hindi inililimbag ang katugmang halaga.
- Idinagdag ang pagsusuri ng dokumentasyon, `.github/scripts/check_azd_docs.py`, na lumulutas sa mga `azd` command sa
  mga halimbawa ng Markdown at mga bloke ng GitHub Actions `run:` batay sa naka-install na CLI `--help`, at nabibigo
  kapag may hindi kilalang subcommand o flag. Tumatakbo ito sa CI gamit ang mga bersyon ng extension na naka-pin sa
  `.github/azd-extensions.txt`, at linggu-linggo gamit ang pinakabagong release, kaya nahuhuli ang pagpapalit ng pangalan ng flag
  bago ito maranasan ng isang mag-aaral. Sa huling lokal na pagpapatakbo, sa malinis na konfigurasyon ng azd na naglalaman lamang ng mga
  naka-pin na extension, nasuri ang 337 command (na may 64 na natatanging) at walang mga lipas na command. Sa naunang pagsusuri
  na may anim na paunang inilagay na error, naiulat ang lahat ng anim.
- Idinokumento ang lifecycle ng modelo at nagdagdag ng lingguhang pagsusuri. Nakalista sa Microsoft Learn ang `gpt-5-codex` pagreretiro ng
  sa 17 Marso 2027 at ng `gpt-5.1` sa 13 Hulyo 2027, kaya nakasaad na ito ngayon sa root README at `AGENTS.md` at ipinapaliwanag kung paano lumipat sa mas bagong modelo.
  nagpapaliwanag kung paano lumipat sa mas bagong modelo. `.github/scripts/check_model_lifecycle.py` binabasa ang iskedyul ng pagreretiro ng Learn
  , hinahanap ang bawat modelong binabanggit ng mga source, at nagbibigay-babala 180 araw bago ang pagreretiro at
  nabibigo 60 araw bago ito. Tumatakbo ito sa lingguhang iskedyul, hindi sa mga pull request. Hindi binago ang mga modelo ng kurso
  at kailangan pa ring pagpasyahan kung ano ang gagawin bago ang mga petsang iyon.
- Sinubukan ang Aralin 1–7 laban sa isang live na proyekto ng Microsoft Foundry (`gpt-5.1`) at inayos ang mga natuklasan.
  Binabasa na ngayon ng client ng Aralin 7 ang A2A Agent Card bago tawagin ang server, at hindi na inuulit ng server
  ang huling sagot. Hindi angkop na kahilingan ang sinagot ng unang live na smoke run ng naka-host na agent ng Aralin 4, kaya mas mahigpit na ngayon ang mga tagubilin sa saklaw nito
  at pumapasa na ngayon ang buong smoke test. Hindi pinatakbo ang isang sample sa Aralin 2 na nangangailangan ng personal na GitHub token, at hindi sinubukan nang live ang mga hakbang sa sariling
  storage at capability host ng Aralin 5.
  Hindi rin sinubukan nang live ang mga hakbang sa sariling storage at capability host ng Aralin 5.
- Idinagdag [Aralin 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (preview), na may
  paikot na proseso ng pag-optimize at pagsusuri ng kandidato na ginagabayan ng pagsusuri. Pinahusay ng nanalong live na kandidato ang nasukat na
  iskor ngunit nag-overfit sa maliit na dataset, kaya hinihingi ng aralin ang pagsusuri sa datos na hindi ginamit sa pagbuo bago ito gamitin.
- Idinagdag [Aralin 10: Routines](./lesson-10-routines/README.md) (preview), na may mga naka-iskedyul at
  na-trigger ng event na pagpapatakbo ng agent, kasaysayan ng pagpapatakbo, pamamahala ng lifecycle at paglilinis. Sinubukan nang live ang mga routine na minsanan at kada limang minuto
  ; nakadokumento ngunit hindi pa napatutunayan ang mga landas na na-trigger ng event.
- Idinagdag [Aralin 11: Mga Voice Agent](./lesson-11-voice-agents/README.md), na sumasaklaw sa GA na landas ng pinamamahalaang voice
  at sa mga hangganan ng preview para sa realtime, telephony at mga kaugnay na feature. Sinubukan nang live ang mga client na typed-text at WAV; hindi pa napatutunayan ang malinis na
  pagpapatakbo at input mula sa mikropono. `azd deploy` Hindi pa napatutunayan ang input mula sa mikropono.
- Idinagdag [Aralin 12: Pagsubaybay sa Production](./lesson-12-production-monitoring/README.md), na sumasaklaw sa
  mga trace ng Application Insights, KQL at tuluy-tuloy na pagsusuri. Muling pinatakbo nang live ang huling mga query para sa mga na-filter na pagpapatakbo, dami at
  error, at binibilang nang isang beses lamang ang mga span ng agent sa panig ng server.
- Idinagdag [Aralin 13: CI/CD para sa mga Agent](./lesson-13-agent-cicd/README.md), na may mga template ng GitHub Actions
  para sa mga offline na pagsusuri ng pull request, smoke test sa staging, mga gate ng pagsusuri, pag-promote at pag-rollback.
  Muling pinatakbo ang mga command laban sa isang pansamantalang proyekto; walang pagpapatakbo sa GitHub-hosted na kapaligiran o
  `azd pipeline config` isinagawa.
- Idinagdag [Aralin 14: Memorya at mga Skill](./lesson-14-memory-and-skills/README.md) (preview), na sumasaklaw sa
  memorya sa pagitan ng mga pag-uusap, paghihiwalay ng user, pagbura ng memorya at mga bersyong magagamit-muli na skill. Sinubukan nang live ang mga workflow ng
  SDK; `azd ai skill` hindi pa napatutunayan ang mga pagpapatakbo ng CLI.

## 2 Disyembre 2026

### Idinagdag
- **Pagpili ng uri ng agent** sa Aralin 1: Foundry prompt, voice-based prompt at mga naka-host na agent;
  mga direktang tawag sa Responses API; mga declarative at custom engine agent ng Microsoft 365 Copilot; at
  ang Microsoft Copilot harness bilang pagpili ng runtime, hindi bilang isa pang uri ng agent.
- Maiikling ugnayan sa Aralin 4–7 na nagpapaliwanag kung bakit gumagamit ng naka-host na
  agent ang Developer Onboarding Agent, kung paano sumasaklaw ang mga toolbox sa iba't ibang uri ng agent, at kung paano naiiba ang mga built-in na subagent sa mga magkakaugnay na A2A peer sa network.
- Paghahambing para sa production, aytem ng checklist sa pamamahala ng runtime at pagsasanay sa pag-uuri ng sitwasyon
  sa Aralin 5, pati mga kasalukuyang link sa source sa bawat aralin.

### Binago
- Napatunayan ang pag-update batay sa dokumentasyon ng Microsoft **2 Disyembre 2026**. Nananatili sa Microsoft
  Foundry ang Copilot harness bilang **(preview)**, na may pagpili lamang sa oras ng paglikha, walang suporta sa
  sariling dalang modelo at walang rekomendasyon para sa production.
- Inihiwalay ang preview sa pag-upgrade ng Copilot Studio **(preview)**, na lumilikha ng bagong harness agent mula sa isang
  karaniwang agent, mula sa pagpili ng runtime sa Foundry na ginagawa lamang sa oras ng paglikha.
- Itinama ang lumang gabay: **Azure AI User → Foundry User**, libre/palaging naka-on na pagsubaybay →
  tahasang naka-configure na telemetry na maaaring may singil, kasalukuyang isinasagawa ang paglipat → ang nailipat na
  sample, at mga pahayag tungkol sa Code Interpreter → ang inilabas na sample ng coding na modelo lamang.
- Inihiwalay ang pribadong networking sa pangunahing/pagpili ng karaniwang storage: parehong sinusuportahan ng BYO virtual networking
  . Pinanatili ang pagkakaiba ng Hosted Agent at Capability Host.
- Itinukoy na historikal o halimbawa lamang ang mga naunang sipi ng Toolbox SDK at naglagay ng link sa kasalukuyang gabay
  sa pamamahala nang hindi binabago ang mga sample ng code o naka-pin na dependency. Nilinaw na itinatala ng gabay sa paglipat
  ang mga lagda ng SDK noong Hulyo, hindi ang kasalukuyang mga bersyon ng dependency.
- Pinalitan ang placeholder sa root README tungkol sa mga opsyon sa pagho-host sa hinaharap ng pangkalahatang-ideya ng uri ng agent at
  ginawang panahong nakalipas ang gabay sa pagreretiro ng GitHub Models.
- Inayos ang mga nailipat na link sa mga resource ng ChatKit at A2A, naglagay ng link sa dokumentasyon ng Learn MCP sa halip na sa
  programmatic endpoint nito, at inalis sa Aralin 4 ang entry ng planong pagpapatupad na wala naman.

### Hindi na sinusuportahan / Inalis
- **mga declarative workflow ng Foundry (preview) na nagretiro noong 1 Disyembre 2026.** Gumamit ng orchestration na nakabatay sa code
  kasama ang Microsoft Agent Framework sa isang naka-host na agent. Hindi nito pinatitigil ang paggamit ng mga workflow ng Agent
  Framework. Tingnan ang [gabay sa paglipat ng serbisyo](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` nananatiling sanggunian para sa SDK noong Hulyo 2026, hindi gabay sa pagbabago ng serbisyo.

## 13 Hulyo 2026

### Idinagdag
- **Kalinisan ng repository para sa pampublikong pagbabahagi** — pinatibay ang `.gitignore` gamit ang nakalaang seksyon para sa
  Python / notebook / lihim / OS (mga baryante ng env file, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), habang pinananatiling `*.env.example`
  nasusubaybayan ang lahat. Idinagdag ang `CHANGELOG.md`, isang `AGENTS.md` gabay para sa contributor/at skill ng kurso
  mga file.

### Binago
- Inihanda ang repository para sa pampublikong pagbabahagi: inalis ang mga personal at live na identifier ng kapaligiran
  (gaya ng pangalan ng account, proyekto, resource group at identity) mula sa mga inilathalang dokumento, at inilipat sa labas ng repository ang panloob na
  paggawa ng makabago/ulat ng pagsusuri sa mga kakulangan (matatagpuan ang buod nito para sa mga mag-aaral sa
  talaang ito ng mga pagbabago).

## [2026 Foundry modernisation]

Kumpletong teknikal, terminolohikal at pangkurikulum na pag-update upang iayon ang kurso sa
**platform ng Microsoft Foundry 2026** . Tingnan ang `MIGRATION-GUIDE.md` para sa mga detalye ng paglipat sa antas ng code.

### Idinagdag
- **Aralin 5 – Mga Naka-host na Agent para sa Production** (`lesson-5-hosted-agents-production/`): Hosted Agent at
  Capability Host, sariling dalang Cosmos DB / Storage / AI Search, memorya at pagpapatuloy ng thread,
  mga workflow ng pag-apruba sa Hosted MCP, at checklist sa pamamahala.
- **Aralin 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): minsanang pagtukoy ng mga tool at sentralisadong pamamahala sa mga ito
  , kasama ang executable na sample sa paggamit (`toolbox_agent.py`) na kumokonekta sa toolbox sa pamamagitan ng
  iisang MCP endpoint.
- **Aralin 7 – Multi-Agent at A2A** (`lesson-7-multi-agent-a2a/`): ilantad ang isang agent sa pamamagitan ng bukas na
  Agent-to-Agent (A2A) protocol (`a2a_server.py`) at gumamit ng remote agent bilang peer
  (`a2a_client.py`). Napatunayan nang live mula simula hanggang dulo.
- **Agent para sa Rekomendasyon ng Gawain** (`lesson-2-agent-development/task-recommendation-agent.py`):
  ipinatutupad ang Sitwasyon 2 ng Aralin 1 gamit ang remote MCP server ng GitHub bilang tool.
- **Script sa pag-set up ng Vector store** (`setup_vector_store.py`): lumilikha at naglalagay ng datos sa vector store
  na kailangan ng agent sa paghahanap ng empleyado (na binanggit dati ngunit wala).
- **CI smoke test + static gate** (`.github/workflows/smoke-test-hosted-agent.yml`): isang `static` job ang nagpapatakbo
  `py_compile` at markdown-link-check sa bawat PR/; isang `smoke` job ang nagpapatakbo ng AI Smoke Test
  action sa isang naka-deploy na hosted agent (OIDC, `workflow_dispatch`).
- **Mga paunang kinakailangan at gabay sa pag-setup** idinagdag sa bawat lesson at sa root README
  (Python 3.12+, `az login`, gabay sa modelo, gastos at paglilinis).
- **Bagong pangunahing dokumento**: `MIGRATION-GUIDE.md`.

### Binago
- **Pagpapalit ng brand**: *Azure AI Foundry* → **Microsoft Foundry** sa buong kurso.
- **Paglipat ng SDK** sa kasalukuyang interface ng Microsoft Agent Framework — ginagamit na ngayon ng mga halimbawa ang
  `agent-framework` `1.2.0` kasama ang `FoundryChatClient` at ang **Responses API**, na pumapalit sa
  mga naunang `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` pattern.
- **Mga naka-pin na dependency**: `requirements.txt` nagtatakda na ngayon ng tiyak na bersyon para sa `agent-framework`, `agent-framework-foundry`
  at mga kaugnay na package sa halip na mag-install ng mga pre-release na walang naka-pin na bersyon, kaya nagiging reproducible ang mga halimbawa.
- **Mga variable ng kapaligiran** iniayon sa `deploy.py`, `agent.yaml`, `main.py` at sa
  `.env.example` mga file.
- Mga diagram ng arkitektura sa README at ang/katalogo ng mga sitwasyon ng agent ay muling isinulat upang tumugma sa inilabas na code.

### Naayos
- Inayos ang sirang link sa root README papunta sa Lesson 4 (`lesson-4-agentdeployment`).
- Isinulat ang README ng Lesson 3 na dati'y walang laman (mga pagsusuri + observability).
- Pinalitan ang hindi na ginagamit na `asyncio.get_event_loop().run_until_complete` pattern sa
  learning-recommendation agent.

### Hindi na ginagamit / Inalis
- Inalis ang lahat ng paggamit sa retiradong **GPT-4o / GPT-4.1** mga modelo. Ginagamit na ngayon ng mga sample sa chat at pagsusuri ang
  **gpt-5.1**; ginagamit naman ng mga sample sa coding ang **gpt-5-codex**.
- Idinetalye na **GitHub Models** ay ihihinto sa paggamit (Hulyo 30, 2026); sinusuportahan ng kurso ang lahat ng modelo
  sa pamamagitan ng Microsoft Foundry at hindi ito umaasa sa GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->