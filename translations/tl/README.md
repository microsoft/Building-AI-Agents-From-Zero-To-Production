# Pagbuo ng mga AI Agent mula Simula hanggang Produksyon

![Pagbuo ng mga AI Agent mula Simula hanggang Produksyon](../../translated_images/tl/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Suporta sa Maramihang Wika

#### Mga pagsasaling pinananatili ng [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabe](../ar/README.md) | [Bengali](../bn/README.md) | [Bulgarian](../bg/README.md) | [Burmese (Myanmar)](../my/README.md) | [Tsino (Pinasimple)](../zh-CN/README.md) | [Tsino (Tradisyonal, Hong Kong)](../zh-HK/README.md) | [Tsino (Tradisyonal, Macau)](../zh-MO/README.md) | [Tsino (Tradisyonal, Taiwan)](../zh-TW/README.md) | [Croatian](../hr/README.md) | [Czech](../cs/README.md) | [Danish](../da/README.md) | [Dutch](../nl/README.md) | [Estonian](../et/README.md) | [Finnish](../fi/README.md) | [Pranses](../fr/README.md) | [Aleman](../de/README.md) | [Griyego](../el/README.md) | [Hebreo](../he/README.md) | [Hindi](../hi/README.md) | [Hungarian](../hu/README.md) | [Indonesian](../id/README.md) | [Italyano](../it/README.md) | [Hapon](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreano](../ko/README.md) | [Lithuanian](../lt/README.md) | [Malay](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepali](../ne/README.md) | [Nigerian Pidgin](../pcm/README.md) | [Norwegian](../no/README.md) | [Persian (Farsi)](../fa/README.md) | [Polish](../pl/README.md) | [Portuges (Brazil)](../pt-BR/README.md) | [Portuges (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Romanian](../ro/README.md) | [Ruso](../ru/README.md) | [Serbian (Cyrillic)](../sr/README.md) | [Slovak](../sk/README.md) | [Slovenian](../sl/README.md) | [Espanyol](../es/README.md) | [Swahili](../sw/README.md) | [Swedish](../sv/README.md) | [Tagalog (Filipino)](./README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Turko](../tr/README.md) | [Ukrainian](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamese](../vi/README.md)

> **Mas Gustong I-clone nang Lokal?**
>
> May mga pagsasalin sa mahigit 50 wika ang repositoryong ito, kaya mas malaki ang ida-download. Para mag-clone nang walang mga pagsasalin, gamitin ang sparse checkout:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Makukuha mo rito ang lahat ng kailangan para matapos ang kurso, at mas mabilis itong mada-download.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kursong nagtuturo sa mga batayan ng siklo ng pagbuo ng AI Agent

[![Lisensya sa GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Mga contributor sa GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Mga isyu sa GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Mga pull request sa GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Tinatanggap ang mga PR](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Pagsisimula

May mga aralin ang kursong ito tungkol sa mga batayan ng pagbuo at pag-deploy ng mga AI Agent.

Bawat aralin ay nakabatay sa nauna, kaya inirerekomenda naming magsimula sa simula at magpatuloy hanggang dulo.

Kung gusto mong mag-explore pa tungkol sa mga paksa ng AI Agent, maaari mong tingnan ang [Kurso sa AI Agent para sa mga Nagsisimula](https://aka.ms/ai-agents-beginners).

### Makilala ang Ibang Mag-aaral at Masagot ang mga Tanong Mo

Kung makaranas ka ng problema o may mga tanong tungkol sa pagbuo ng mga AI Agent, sumali sa nakalaang Discord Channel namin sa [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Mga Kailangan Mo

Nakatuon ang Aralin 1 at 5 sa mga desisyon sa disenyo at produksyon. May mga halimbawang maaaring patakbuhin ang ibang aralin. Maaari mong [i-fork ang repositoryong ito](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) para gumawa ng sarili mong kopya.

Kasalukuyang ginagamit sa kursong ito ang sumusunod:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — isang proyekto na may naka-deploy na **serye ng GPT-5** modelo (halimbawa `gpt-5.1`). Huwag **gamitin** ang hindi na sinusuportahang mga modelong GPT-4o / at GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — mag-sign in gamit ang `az login` bago magpatakbo ng anumang halimbawa
- **Python 3.12 o mas bago**

Tiyaking may access ka sa mga serbisyong ito bago magsimula.

**Siklo ng buhay ng modelo:** Itinitigil ang mga modelo sa Foundry ayon sa nakatakdang iskedyul. Noong Disyembre 10, 2026, nakalista sa Microsoft Learn na ihihinto ang modelo ng `gpt-5-codex` (coding agent) sa **Marso 17, 2027** at `gpt-5.1` sa **Hulyo 13, 2027**; karaniwang available na ang mga mas bagong modelong GPT-5 at GPT-6. Binabasa ng karamihan sa mga halimbawa ng text agent ang pangalan ng deployment mula sa environment variable gaya ng `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` o `MODEL_DEPLOYMENT`; kailangan ito ng ilan, samantalang may default ang iba. Para lumipat sa mas bagong modelo, i-deploy ito at baguhin ang variable ng halimbawa o ang naka-save na configuration ng agent. Direktang nagtatakda ng modelo ang ilang manifest, kabilang ang para sa Aralin 8 na `azure.yaml`. Tingnan ang [iskedyul ng paghinto sa paggamit ng modelo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) bago ka magsimula. Nagbibigay ng babala ang lingguhang CI check kapag malapit nang ihinto ang isang modelong binabanggit sa kursong ito.

### Mag-develop sa Container

Ang [configuration ng devcontainer](../../.devcontainer/devcontainer.json) ay nagbibigay ng Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI, at mga extension ng Python at Bicep
para sa VS Code. Gumagana rin ito sa GitHub Codespaces.

1. Para sa lokal na pag-develop, i-install ang Docker Desktop (o ibang runtime na tugma sa Docker) at ang extension na VS Code **Dev Containers** , pagkatapos ay simulan ang Docker.
2. Buksan ang repositoryong ito sa VS Code at patakbuhin ang **Dev Containers: Muling Buksan sa Container** mula sa Command Palette, o gumawa ng Codespace para sa repositoryo.
3. Hintaying mai-install ng setup ang mga kinakailangan ng Python sa root sa `/home/vscode/.venvs/course`, na awtomatikong pinipili para sa Python at mga bagong terminal. Huwag i-activate ang virtual environment na ginawa sa host OS mo.
4. Gumawa ng root `.env` mula sa [`.env.example`](../../.env.example), panatilihin ang anumang umiiral na value, at ilagay ang mga setting para sa proyekto at modelo mo sa Microsoft Foundry.
5. Sa terminal ng container, mag-sign in gamit ang `az login --use-device-code`. Para sa mga aralin sa deployment, patakbuhin din ang `azd auth login --use-device-code`.

Sundin ang mga tagubilin sa aralin para magpatakbo ng mga halimbawa. Awtomatikong ipinapasa ang mga port ng DevUI **8090-8096**, at A2A
port ng server **9000**, at mga port ng ChatKit **3000** at **8001** .
Walang sinisimulang agent at walang Azure resource na inilalaan habang sine-set up ang container.

May mga karagdagang dependency sa backend, hosted agent, at frontend ang Aralin 4. Sundin ang mga
[tagubilin sa setup](./lesson-4-agentdeployment/README.md), at gumamit ng magkakahiwalay na
virtual environment para sa mga bahagi nitong Python upang magamit ng bawat isa ang sarili nitong mga kinakailangan.
I-install ang mga frontend package gamit ang `npm ci`
mula sa direktoryo nitong frontend.

Kayang patakbuhin ng Python 3.12 ng dev container ang mga halimbawa ng kurso at ChatKit. Para sa
mismong hosted runtime, gamitin ang Dockerfile nito para sa Python 3.13 o ang `azd` source
deployment ng aralin; magkahiwalay na pinipili ng dalawa ang runtime mula sa dev container.

Kapag gumagamit ng GitHub Codespaces na nakabatay sa browser, simulan ang frontend mula sa direktoryong iyon
at tahasang pahintulutan ang ipinasa nitong hostname sa pamamagitan ng pagpapatakbo ng
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Maaaring i-access ng container ang Docker daemon ng host para buuin ang mga image ng Aralin 4. Buksan lamang ang
mga pinagkakatiwalaang repositoryo rito, dahil nagbibigay ng kontrol sa daemon ng host ang access sa Docker.
Hindi ikinakabit sa container ang mga kredensyal ng Azure mula sa host mo; mag-sign in muli sa loob ng container
pagkatapos itong buuin muli. Hindi kailanman ino-overwrite ng setup ng container ang mga umiiral na `.env` file.

> **💰 Gastos at paglilinis.** Lumilikha ng totoong Azure resource ang mga hands-on na aralin — isang proyekto sa Microsoft Foundry
> , isang model deployment, isang vector store, at (sa mga Aralin 4–6) mga hosted agent at toolbox.
> Maaaring magkaroon ng gastos ang mga ito habang umiiral. Kapag natapos mo na ang isang aralin — o ang kurso — burahin ang mga
> resource na hindi mo na kailangan. Pinakasimple kung ilalagay mo ang lahat sa isang nakalaang resource
> group at buburahin ang buong grupo kapag tapos ka na:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Maaari mo ring burahin ang mga indibidwal na agent, vector store, at toolbox mula sa portal ng Foundry.

> **Tandaan tungkol sa mga modelo.** Inihahatid ng kursong ito ang lahat ng modelo sa pamamagitan ng **Microsoft Foundry**. Hindi ito **gumagamit**
> ng *GitHub Models*, na itinigil noong **Hulyo 30, 2026** — ang Microsoft Foundry ang
> opisyal na landas ng paglipat. Kung mayroon kang lumang code na tumatawag sa GitHub Models, ituro ito sa isang Foundry
> model deployment sa halip.

Magsimula sa [Pagpili ng uri ng agent](./lesson-1-agent-design/README.md#choosing-an-agent-type)
para paghambingin ang mga prompt at hosted agent ng Foundry, ang Microsoft Copilot harness **(na preview)** sa
Foundry, at ang mga agent ng Microsoft 365 Copilot. Pinananatili ng kurso sa code mo ang
lohika ng Developer Onboarding Agent habang pinamamahalaan naman ng Foundry ang pagho-host nito sa produksyon.

Para makita ang pagkakaiba sa code, patakbuhin ang [laboratoryo ng naka-save na prompt agent at pinamamahalaang harness](./lesson-2-agent-development/saved-agents/README.md). Nagbabalik ang default na prompt agent ng checklist para sa onboarding. Sine-save ito ng halimbawa ng harness sa isang workspace ng pag-uusap at kinukuha muli sa susunod na turn. Gamitin ang [Aralin 4](./lesson-4-agentdeployment/README.md) sa halip kapag kailangan mong patakbuhin ng Foundry ang sarili mong proseso sa Python. Tingnan ang [talahanayan ng availability ng Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) bago pumili ng modelo, tool, o preview runtime.

## 🗃️ Mga Aralin

| **Aralin**         | **Paglalarawan**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Disenyo ng Agent](./lesson-1-agent-design/README.md)       | Panimula sa use case ng aming “Developer Onboarding” Agent at kung paano magdisenyo ng mga epektibong agent  |
| [Pagbuo ng Agent](./lesson-2-agent-development/README.md)  | Gamit ang Microsoft Agent Framework (MAF), bumuo ng hanay ng mga espesyalisadong agent para tulungan ang mga bagong developer na magsimula.       |
| [Pagsusuri ng mga Agent](./lesson-3-agent-evals/README.md)  | Gamit ang Microsoft Foundry, alamin kung gaano kahusay ang takbo ng aming mga AI Agent at kung paano pa mapagbubuti ang mga ito. |
| [Pag-deploy ng Agent](./lesson-4-agentdeployment/README.md)   | Gamit ang mga hosted agent ng Microsoft Foundry at OpenAI ChatKit, alamin kung paano mag-deploy ng AI Agent sa produksyon.       |
| [Mga Hosted Agent sa Produksyon](./lesson-5-hosted-agents-production/README.md)   | Ihanda ang hosted agent para sa produksyon sa enterprise: Hosted Agents kumpara sa Capability Hosts, sarili mong storage, memory, at pamamahala.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Itakda nang minsanan ang mga tool at pamahalaan ang mga ito sa iisang lugar: bumuo ng toolbox, gamitin ito mula sa isang agent sa pamamagitan ng iisang MCP endpoint, at ligtas na lagyan ng bersyon ang mga tool.       |
| [Multi-Agent at A2A](./lesson-7-multi-agent-a2a/README.md)   | Bumuo ng mga agent bilang magkakaugnay na serbisyo: maglantad ng agent gamit ang bukas na Agent-to-Agent (A2A) protocol at gumamit ng remote agent bilang kapantay.       |
| [Mga Naka-host na Agent sa Sarili Mong AKS (Preview)](./lesson-8-hosted-agents-on-aks/README.md)   | Magpatakbo ng naka-host na agent sa Kubernetes cluster na pinamamahalaan mo: sarili mong AKS, ang pinagsasaluhang modelo ng pagpapatakbo, pagsusuri bago ang cluster, at gabay sa pag-deploy.       |
| [Agent Optimizer (Preview)](./lesson-9-agent-optimizer/README.md)   | Pagandahin ang agent gamit ang paikot na prosesong ginagabayan ng pagsusuri: bigyan ng marka ang baseline, hayaang magmungkahi ng mga kandidato ang Agent Optimizer, at pagkatapos ay suriin at ilapat ang pinakamahusay.       |
| [Mga Routine (Preview)](./lesson-10-routines/README.md)   | Magpatakbo ng agent ayon sa iskedyul o bilang tugon sa isang event, basahin ang kasaysayan ng pagpapatakbo, at magtanggal ng mga routine para hindi na gumamit ng mga token.       |
| [Mga Voice Agent](./lesson-11-voice-agents/README.md)   | Bigyan ng boses ang agent: gumawa ng pinamamahalaang voice agent, kausapin ito mula sa Python nang walang mikropono, at talakayin ang daloy ng event, latency, at seguridad.       |
| [Pagsubaybay sa Production](./lesson-12-production-monitoring/README.md)   | Pamahalaan ang agent pagkatapos ilunsad: magpadala ng mga trace sa Application Insights, mag-query gamit ang KQL, at bigyan ng marka ang live na trapiko gamit ang tuloy-tuloy na pagsusuri (preview).       |
| [CI/CD para sa mga Agent](./lesson-13-agent-cicd/README.md)   | Pigilan ang pag-urong ng kakayahan ng mga agent: magpatakbo ng mga pagsusuri at smoke test sa GitHub Actions at mag-promote ng nasubukang bersyon sa production.       |
| [Memorya at mga Kasanayan (Preview)](./lesson-14-memory-and-skills/README.md)   | Bigyan ang agent ng pangmatagalang memorya sa iba’t ibang pag-uusap, at mag-package ng mga muling magagamit at may bersyong kasanayang ikinakabit mo sa mga agent.       |


## Patunayan ang mga sample

Ang [workflow sa pagpapatunay ng kurso](../../.github/workflows/smoke-test-hosted-agent.yml) ay tumatakbo sa mga pull request, push sa `main`, at linggu-linggo. Natutukoy ng lingguhang pagpapatakbo ang mga pagbabagong nasa labas ng repositoryong ito, kabilang ang mga dependency, bagong release ng azd o extension ng Foundry, at mga nailipat na dokumentasyon. Kailangan ng mga trabahong ito ng access sa network para mag-install ng mga package, pero **walang Azure account, pag-deploy ng modelo, PAT o totoong `.env`**.

| Suriin | Ulitin nang lokal |
| --- | --- |
| Gawi ng mga Python sample at pagiging tugma ng SDK | Gumamit ng **hiwalay na virtual environment** sa root ng repository (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, alinsunod sa runtime nito), at `lesson-4-agentdeployment/chatkit-server` (3.12). Sa bawat isa, patakbuhin ang `python -m pip install -r requirements.txt`, `python -m pip check`, pagkatapos ay `python -m unittest discover -v -s tests`. |
| Mga kontrata ng repository | Bahagi ng root suite (`tests/test_repository_contracts.py`). Mabibigo ito kapag tumutukoy ang isang depinisyon ng azd sa nawawalang entry point, Dockerfile o folder ng proyekto, nagbabasa ng hindi dokumentadong variable, o may test suite na hindi pinapatakbo ng CI. Sinusuri rin nito ang mga source para sa mga retiradong modelo, legacy na client, at live na identifier o lihim na impormasyon. |
| Frontend ng ChatKit | Mula sa `lesson-4-agentdeployment/chatkit-server/frontend`, patakbuhin ang `npm ci` at `npm run build` gamit ang Node.js 22. |
| Pag-package ng deployment | Kino-compile ng CI ang opsyonal na registry Bicep, binubuo ang mga Docker image ng Lesson 4 hosted at Lesson 8 AKS agent mula sa mga naka-pin na requirement ng mga ito, at sinusuri ang `/readiness` sa bawat isa. Pinapatakbo nito ang `azd ai agent doctor --local-only` gamit ang hindi mare-route na test endpoint sa bawat `azure.yaml` sa kurso (naka-host, pinamamahalaang harness at [naka-host sa AKS](./lesson-8-hosted-agents-on-aks/README.md) sa kasalukuyan). Gumagamit ang mga pull request ng mga naka-pin na bersyon ng azd at extension (`.github/azd-extensions.txt`); ini-install din ng lingguhang pagpapatakbo ang pinakabago gamit ang `azd ext install microsoft.foundry`. Hindi ito nagde-deploy ng agent. |
| Syntax ng workflow | Pinapatakbo ng CI ang actionlint sa workflow ng kurso at sa mga template ng pag-deploy at pagsusuri ng Lesson 13. Para patakbuhin ito nang lokal, gamitin ang `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Mga dokumentadong utos ng azd | `python .github/scripts/check_azd_docs.py` sinusuri ang mga halimbawang Markdown at block ng GitHub Actions `run:` , at mabibigo kapag wala sa naka-install na CLI ang isang `azd` utos, subcommand o flag. Patakbuhin ito pagkatapos i-install ang mga extension na nakalista sa `.github/azd-extensions.txt`; hindi kailangan mag-sign in. |
| Siklo ng buhay ng modelo | Sa lingguhang pagpapatakbo, `python .github/scripts/check_model_lifecycle.py` ikinukumpara ang bawat modelong binabanggit ng mga source sa [iskedyul ng pagreretiro ng Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Nagbibigay ito ng babala 180 araw bago ang pagreretiro at nabibigo 60 araw bago nito. |
| Dokumentasyon at syntax | Kinokompile ng CI ang mga sinusubaybayang Python file at sinusuri ang mga lokal na path, anchor, at pampublikong link sa source Markdown. Hindi ine-edit ang mga nabuong salin. |

**Ano ang nangangailangan ng Azure:** hindi matitiyak ng mga lokal na pagsusuri kung available ang isang modelo sa iyong rehiyon, kung mababasa ng isang identity ang iyong data, o kung kapaki-pakinabang ang sagot ng isang agent. Para magsagawa ng smoke test sa isang **umiiral na** deployment, patakbuhin ang **Pagpapatunay ng kurso sa Foundry → Patakbuhin ang workflow** sa `main`. Piliin ang `hosted`, `prompt`, o `harness` at ibigay ang kaukulang pangalan ng agent. Sinusuri ng prompt/harness ang naka-save na runtime, nagpapadala ng prompt sa Responses endpoint na nakalaan sa agent nito, hinihingi ang nakumpleto at di-walang-lamang teksto, at nililinis ang pag-uusap nito. Ginagamit ng hosted na pagsusuri ang mga [smoke case ng Lesson 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Wala sa dalawang trabahong ito ang nagde-deploy ng agent.

I-configure ang variable ng repository `FOUNDRY_PROJECT_ENDPOINT`, at ang mga lihim na value `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` at `AZURE_SUBSCRIPTION_ID` para sa isang [GitHub identity na federated sa OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) na may **access na Foundry User** sa test project. Maaaring magkaroon ng bayad ang mga tawag sa modelo at tool. Gamitin ang [Lesson 3](./lesson-3-agent-evals/README.md) para sa pagsusuri ng kalidad; hindi sukatan ng kalidad ang matagumpay na smoke test.

## 🎒 Iba Pang Kurso

Gumagawa ang aming team ng iba pang kurso! Tingnan ang:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j for Beginners](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js for Beginners](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain for Beginners](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agents
[![AZD for Beginners](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI for Beginners](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP for Beginners](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI Agents for Beginners](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serye ng Generative AI
[![Generative AI for Beginners](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generative AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generative AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generative AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Pangunahing Pag-aaral
[![ML for Beginners](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Data Science for Beginners](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI for Beginners](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cybersecurity for Beginners](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Web Dev for Beginners](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT for Beginners](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR Development for Beginners](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serye ng Copilot
[![Copilot for AI Paired Programming](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot for C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot Adventure](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Pag-aambag

Tinatanggap ng proyektong ito ang mga kontribusyon at mungkahi. Karaniwang kailangan sa karamihan ng kontribusyon na sumang-ayon ka sa isang
Kasunduan sa Lisensya ng Contributor (CLA) na nagsasaad na may karapatan ka, at talagang ipinagkakaloob mo sa amin, ang
mga karapatang gamitin ang iyong kontribusyon. Para sa mga detalye, bisitahin ang <https://cla.opensource.microsoft.com>.

Kapag nagsumite ka ng pull request, awtomatikong tutukuyin ng CLA bot kung kailangan mong magbigay ng
CLA at lalagyan nito ng angkop na impormasyon ang PR (hal., status check, komento). Sundin lamang ang mga tagubiling
ibinigay ng bot. Isang beses mo lang ito kailangang gawin para sa lahat ng repositoryong gumagamit ng aming CLA.

Pinagtibay ng proyektong ito ang [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
Para sa higit pang impormasyon, tingnan ang [FAQ ng Code of Conduct](https://opensource.microsoft.com/codeofconduct/faq/) o
makipag-ugnayan sa [opencode@microsoft.com](mailto:opencode@microsoft.com) kung mayroon ka pang mga tanong o komento.

## Mga Trademark

Maaaring maglaman ang proyektong ito ng mga trademark o logo para sa mga proyekto, produkto, o serbisyo. Ang awtorisadong paggamit sa mga trademark o logo ng Microsoft
ay napapailalim sa at dapat sumunod sa
[Mga Alituntunin sa Trademark at Brand ng Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Hindi dapat magdulot ng kalituhan o magpahiwatig ng pag-sponsor ng Microsoft ang paggamit ng mga trademark o logo ng Microsoft sa mga binagong bersyon ng proyektong ito.
Ang anumang paggamit ng mga trademark o logo ng ibang partido ay napapailalim sa mga patakaran ng mga partidong iyon.

## Paghingi ng Tulong

Kung nahihirapan ka o may mga tanong tungkol sa pagbuo ng mga AI app, sumali sa:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

Kung mayroon kang puna sa produkto o may naranasang error habang gumagawa, bisitahin ang:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->