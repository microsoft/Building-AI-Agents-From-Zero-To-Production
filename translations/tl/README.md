# Pagbuo ng mga AI Agent mula sa Simula hanggang sa Produksyon

![Pagbuo ng mga AI Agent mula sa Simula hanggang sa Produksyon](../../translated_images/tl/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Suporta sa Maramihang Wika

#### Mga pagsasaling pinananatili ng [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabe](../ar/README.md) | [Bengali](../bn/README.md) | [Bulgarian](../bg/README.md) | [Burmese (Myanmar)](../my/README.md) | [Tsino (Pinasimple)](../zh-CN/README.md) | [Tsino (Tradisyonal, Hong Kong)](../zh-HK/README.md) | [Tsino (Tradisyonal, Macau)](../zh-MO/README.md) | [Tsino (Tradisyonal, Taiwan)](../zh-TW/README.md) | [Kroasyano](../hr/README.md) | [Tseko](../cs/README.md) | [Dano](../da/README.md) | [Olandes](../nl/README.md) | [Estoniano](../et/README.md) | [Finnish](../fi/README.md) | [Pranses](../fr/README.md) | [Aleman](../de/README.md) | [Griyego](../el/README.md) | [Hebreo](../he/README.md) | [Hindi](../hi/README.md) | [Hungaro](../hu/README.md) | [Indones](../id/README.md) | [Italyano](../it/README.md) | [Hapones](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreano](../ko/README.md) | [Litwano](../lt/README.md) | [Malay](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepali](../ne/README.md) | [Nigerian Pidgin](../pcm/README.md) | [Norwegian](../no/README.md) | [Persyano (Farsi)](../fa/README.md) | [Polako](../pl/README.md) | [Portuges (Brazil)](../pt-BR/README.md) | [Portuges (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Romaniano](../ro/README.md) | [Ruso](../ru/README.md) | [Serbyo (Cyrillic)](../sr/README.md) | [Eslovako](../sk/README.md) | [Eslobenyo](../sl/README.md) | [Espanyol](../es/README.md) | [Swahili](../sw/README.md) | [Suweko](../sv/README.md) | [Tagalog (Filipino)](./README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Turko](../tr/README.md) | [Ukranyano](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamese](../vi/README.md)

> **Mas piliing i-clone nang lokal?**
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
> Makukuha mo rito ang lahat ng kailangan para matapos ang kurso, at mas mabilis ang pag-download.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kursong nagtuturo ng mga batayan ng lifecycle ng pagbuo ng AI Agent

[![Lisensya ng GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![Mga contributor sa GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Mga isyu sa GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Mga pull request sa GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Tinatanggap ang mga PR](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Discord ng Microsoft Foundry](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 Pagsisimula

May mga aralin ang kursong ito tungkol sa mga batayan ng pagbuo at pag-deploy ng mga AI Agent.

Bawat aralin ay nakabatay sa nauna rito, kaya inirerekomenda naming magsimula sa simula at sundan ang mga aralin hanggang dulo.

Kung gusto mong matuto pa tungkol sa mga paksa ng AI Agent, maaari mong tingnan ang [Kurso ng AI Agents para sa mga Baguhan](https://aka.ms/ai-agents-beginners).

### Makakilala ng Iba Pang Mag-aaral at Masagot ang mga Tanong Mo

Kung mahirapan ka o may mga tanong tungkol sa pagbuo ng mga AI Agent, sumali sa nakalaan naming Discord Channel sa [Discord ng Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Mga Kailangan

May sariling sample code ang bawat aralin na maaari mong patakbuhin nang lokal. Maaari mong [i-fork ang repo na ito](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) para gumawa ng sarili mong kopya.

Kasalukuyang ginagamit ng kursong ito ang sumusunod:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — isang proyektong may naka-deploy na **serye ng GPT-5** modelo (halimbawa `gpt-5.1`). Huwag **gamitin** ang hindi na ginagamit na mga modelo ng GPT-4o / at GPT-4.1.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — mag-sign in gamit ang `az login` bago magpatakbo ng anumang sample
- **Python 3.12 o mas bago**

Tiyaking mayroon kang access sa mga serbisyong ito bago magsimula.

> **💰 Gastos at paglilinis.** Lumilikha ng mga totoong Azure resource ang mga praktikal na aralin — isang Microsoft Foundry
> project, isang model deployment, isang vector store, at (sa Mga Aralin 4–6) mga naka-host na agent at toolbox.
> Maaaring may gastos ang mga ito habang umiiral. Kapag natapos mo na ang isang aralin — o ang buong kurso — burahin ang mga
> resource na hindi mo na kailangan. Ang pinakamadaling paraan ay ilagay ang lahat sa isang nakatalagang resource
> group at burahin ang buong group kapag tapos ka na:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Maaari mo ring burahin ang mga indibidwal na agent, vector store, at toolbox mula sa Foundry portal.

> **Tandaan tungkol sa mga modelo.** Inihahatid ng kursong ito ang lahat ng modelo sa pamamagitan ng **Microsoft Foundry**. Hindi **ito**
> gumagamit ng *GitHub Models*, na ihihinto sa **Hulyo 30, 2026** — ang Microsoft Foundry ang
> opisyal na landas para sa paglipat. Kung mayroon kang lumang code na tumatawag sa GitHub Models, ituro ito sa isang Foundry
> model deployment sa halip.

Malapit nang magkaroon ng iba pang opsyon para sa pagho-host ng modelo at mga serbisyo. 

## 🗃️ Mga Aralin

| **Aralin**         | **Paglalarawan**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Disenyo ng Agent](./lesson-1-agent-design/README.md)       | Panimula sa aming gamit na halimbawa ng “Developer Onboarding” Agent at kung paano magdisenyo ng mahuhusay na agent  |
| [Pagbuo ng Agent](./lesson-2-agent-development/README.md)  | Gamit ang Microsoft Agent Framework (MAF), bumuo ng isang pangkat ng mga espesyalisadong agent para tulungan ang mga bagong developer na makapagsimula.       |
| [Pagsusuri ng mga Agent](./lesson-3-agent-evals/README.md)  | Gamit ang Microsoft Foundry, alamin kung gaano kahusay ang performance ng aming mga AI Agent at kung paano ito mapapahusay. |
| [Pag-deploy ng Agent](./lesson-4-agentdeployment/README.md)   | Gamit ang mga naka-host na agent ng Microsoft Foundry at OpenAI ChatKit, alamin kung paano mag-deploy ng AI Agent sa produksyon.       |
| [Mga Naka-host na Agent para sa Produksyon](./lesson-5-hosted-agents-production/README.md)   | Dalhin ang naka-host na agent sa enterprise production: Mga Naka-host na Agent kumpara sa mga Capability Host, sarili mong storage, memory, at pamamahala.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Itakda ang mga tool nang isang beses at pamahalaan ang mga ito nang sentral: bumuo ng toolbox, gamitin ito mula sa isang agent sa pamamagitan ng iisang MCP endpoint, at ligtas na lagyan ng bersyon ang mga tool.       |
| [Maramihang Agent at A2A](./lesson-7-multi-agent-a2a/README.md)   | Buuin ang mga agent bilang magkakaugnay na serbisyo: ilantad ang isang agent sa pamamagitan ng bukas na Agent-to-Agent (A2A) protocol at gamitin ang isang remote agent bilang kapantay.       |


## 🎒 Iba Pang mga Kurso

Gumagawa ang aming team ng iba pang mga kurso! Tingnan ang:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j para sa mga Baguhan](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js para sa mga Baguhan](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain para sa mga Baguhan](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Mga Agent
[![AZD para sa mga Baguhan](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI para sa mga Baguhan](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP para sa mga Baguhan](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI Agents para sa mga Baguhan](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serye ng Generative AI
[![Generative AI para sa mga Baguhan](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generative AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generative AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generative AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Pangunahing Pag-aaral
[![ML para sa mga Baguhan](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Data Science para sa mga Baguhan](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI para sa mga Baguhan](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cybersecurity para sa mga Baguhan](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Web Development para sa mga Baguhan](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT para sa mga Baguhan](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR Development para sa mga Baguhan](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serye ng Copilot
[![Copilot para sa AI Paired Programming](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot para sa C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Pakikipagsapalaran sa Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Pag-aambag

Tinatanggap ng proyektong ito ang mga kontribusyon at mungkahi. Karamihan sa mga kontribusyon ay nangangailangan ng pagsang-ayon mo sa isang
Kasunduan sa Lisensya ng Contributor (CLA) na nagsasaad na may karapatan kang ipagkaloob, at aktuwal mong ipinagkakaloob sa amin,
ang mga karapatang gamitin ang iyong kontribusyon. Para sa mga detalye, bisitahin ang <https://cla.opensource.microsoft.com>.

Kapag nagsumite ka ng pull request, awtomatikong tutukuyin ng CLA bot kung kailangan mong magbigay ng
CLA at lalagyan nito ng naaangkop na detalye ang PR (hal., pagsusuri ng status, komento). Sundin lamang ang mga tagubilin
na ibibigay ng bot. Isang beses mo lang itong kailangang gawin para sa lahat ng repo na gumagamit ng aming CLA.

Pinagtibay ng proyektong ito ang [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
Para sa higit pang impormasyon, tingnan ang [FAQ ng Code of Conduct](https://opensource.microsoft.com/codeofconduct/faq/) o
makipag-ugnayan sa [opencode@microsoft.com](mailto:opencode@microsoft.com) kung mayroon ka pang mga tanong o komento.

## Mga Trademark

Maaaring may mga trademark o logo ang proyektong ito para sa mga proyekto, produkto, o serbisyo. Ang awtorisadong paggamit sa mga trademark o logo ng Microsoft
ay napapailalim sa at dapat sumunod sa
[Mga Alituntunin sa Trademark at Brand ng Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Ang paggamit ng mga trademark o logo ng Microsoft sa mga binagong bersyon ng proyektong ito ay hindi dapat magdulot ng kalituhan o magpahiwatig na itinataguyod ito ng Microsoft.
Ang anumang paggamit ng mga trademark o logo ng mga third party ay napapailalim sa mga patakaran ng mga third party na iyon.

## Paghingi ng Tulong

Kung nahihirapan ka o may mga tanong tungkol sa pagbuo ng mga AI app, sumali sa:

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

Kung mayroon kang feedback tungkol sa produkto o nakaranas ng mga error habang bumubuo, bisitahin ang:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->