# शून्य से प्रोडक्शन तक AI एजेंट बनाना

![शून्य से प्रोडक्शन तक AI एजेंट बनाना](../../translated_images/hi/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 बहुभाषी सहायता

#### अनुवादों का रखरखाव [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[अरबी](../ar/README.md) | [बंगाली](../bn/README.md) | [बल्गेरियाई](../bg/README.md) | [बर्मी (म्यांमार)](../my/README.md) | [चीनी (सरलीकृत)](../zh-CN/README.md) | [चीनी (पारंपरिक, हांगकांग)](../zh-HK/README.md) | [चीनी (पारंपरिक, मकाऊ)](../zh-MO/README.md) | [चीनी (पारंपरिक, ताइवान)](../zh-TW/README.md) | [क्रोएशियाई](../hr/README.md) | [चेक](../cs/README.md) | [डेनिश](../da/README.md) | [डच](../nl/README.md) | [एस्टोनियाई](../et/README.md) | [फ़िनिश](../fi/README.md) | [फ़्रेंच](../fr/README.md) | [जर्मन](../de/README.md) | [यूनानी](../el/README.md) | [हिब्रू](../he/README.md) | [हिंदी](./README.md) | [हंगेरियाई](../hu/README.md) | [इंडोनेशियाई](../id/README.md) | [इतालवी](../it/README.md) | [जापानी](../ja/README.md) | [कन्नड़](../kn/README.md) | [खमेर](../km/README.md) | [कोरियाई](../ko/README.md) | [लिथुआनियाई](../lt/README.md) | [मलय](../ms/README.md) | [मलयालम](../ml/README.md) | [मराठी](../mr/README.md) | [नेपाली](../ne/README.md) | [नाइजीरियाई पिजिन](../pcm/README.md) | [नॉर्वेजियन](../no/README.md) | [फ़ारसी (फ़ारसी)](../fa/README.md) | [पोलिश](../pl/README.md) | [पुर्तगाली (ब्राज़ील)](../pt-BR/README.md) | [पुर्तगाली (पुर्तगाल)](../pt-PT/README.md) | [पंजाबी (गुरमुखी)](../pa/README.md) | [रोमानियाई](../ro/README.md) | [रूसी](../ru/README.md) | [सर्बियाई (सिरिलिक)](../sr/README.md) | [स्लोवाक](../sk/README.md) | [स्लोवेनियाई](../sl/README.md) | [स्पैनिश](../es/README.md) | [स्वाहिली](../sw/README.md) | [स्वीडिश](../sv/README.md) | [टैगलॉग (फ़िलिपीनो)](../tl/README.md) | [तमिल](../ta/README.md) | [तेलुगु](../te/README.md) | [थाई](../th/README.md) | [तुर्की](../tr/README.md) | [यूक्रेनी](../uk/README.md) | [उर्दू](../ur/README.md) | [वियतनामी](../vi/README.md)

> **स्थानीय रूप से क्लोन करना पसंद करते हैं??**
>
> इस रिपॉज़िटरी में 50 से अधिक भाषाओं के अनुवाद शामिल हैं, जिससे डाउनलोड का आकार काफ़ी बढ़ जाता है। अनुवादों के बिना क्लोन करने के लिए sparse checkout का उपयोग करें:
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
> इससे आपको तेज़ डाउनलोड के साथ कोर्स पूरा करने के लिए आवश्यक सब कुछ मिल जाएगा।
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI Agent Development Lifecycle की बुनियादी बातें सिखाने वाला कोर्स

[![GitHub लाइसेंस](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub योगदानकर्ता](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub समस्याएँ](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub पुल अनुरोध](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR का स्वागत है](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 शुरुआत करना

इस कोर्स में AI एजेंट बनाने और उन्हें डिप्लॉय करने की बुनियादी बातों पर पाठ शामिल हैं।

हर पाठ पिछले पाठ पर आधारित है, इसलिए हमारा सुझाव है कि शुरुआत से शुरू करें और अंत तक क्रमवार आगे बढ़ें।

यदि आप AI Agent से जुड़े विषयों के बारे में और जानना चाहते हैं, तो यह देखें: [शुरुआती लोगों के लिए AI Agents कोर्स](https://aka.ms/ai-agents-beginners).

### अन्य शिक्षार्थियों से मिलें, अपने सवालों के जवाब पाएँ

यदि आप अटक जाएँ या AI एजेंट बनाने के बारे में कोई सवाल हो, तो हमारे समर्पित Discord चैनल से जुड़ें: [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### आपको किन चीज़ों की ज़रूरत होगी

पाठ 1 और 5 डिज़ाइन और प्रोडक्शन संबंधी निर्णयों पर केंद्रित हैं। अन्य पाठों में चलाए जा सकने वाले नमूने शामिल हैं। आप [इस रिपो को फ़ोर्क करके](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) अपनी प्रति बना सकते हैं।

इस कोर्स में वर्तमान में निम्नलिखित का उपयोग किया जाता है:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — जिसमें डिप्लॉय किया हुआ **GPT-5 श्रृंखला का** मॉडल हो (उदाहरण के लिए `gpt-5.1`). **नहीं** सेवानिवृत्त GPT-4o / GPT-4.1 मॉडल का उपयोग करें।
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — साइन इन करें `az login` कोई भी नमूना चलाने से पहले
- **Python 3.12 या नया संस्करण**

शुरू करने से पहले सुनिश्चित करें कि आपको इन सेवाओं का ऐक्सेस है।

**मॉडल जीवनचक्र:** Foundry मॉडल प्रकाशित समय-सारणी के अनुसार सेवानिवृत्त होते हैं। 10 दिसंबर 2026 तक, Microsoft Learn पर कोडिंग एजेंट का मॉडल `gpt-5-codex` (की सेवानिवृत्ति की तारीख) 17 मार्च 2027 **और** 13 जुलाई 2027 को `gpt-5.1` है। **नए GPT-5 और GPT-6 मॉडल आम तौर पर उपलब्ध हैं। अधिकांश टेक्स्ट-एजेंट नमूने डिप्लॉयमेंट का नाम किसी परिवेश चर से पढ़ते हैं, जैसे**; या `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` ; कुछ नमूनों में यह आवश्यक है, जबकि अन्य में डिफ़ॉल्ट मान दिया गया है। नए मॉडल पर जाने के लिए, उसे डिप्लॉय करें और नमूने का चर या सहेजा गया एजेंट कॉन्फ़िगरेशन बदलें। कुछ मेनिफ़ेस्ट में मॉडल सीधे निर्दिष्ट होता है, जिनमें पाठ 8 का `MODEL_DEPLOYMENT`भी शामिल है। शुरू करने से पहले `azure.yaml`मॉडल सेवानिवृत्ति की समय-सारणी [देखें। साप्ताहिक CI जाँच चेतावनी देती है, जब इस कोर्स में उल्लिखित किसी मॉडल की सेवानिवृत्ति नज़दीक हो।](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) कोर्स में उल्लिखित कोई मॉडल सेवानिवृत्ति के करीब होने पर साप्ताहिक CI जाँच चेतावनी देती है।

### कंटेनर में विकास करें

यह [devcontainer कॉन्फ़िगरेशन](../../.devcontainer/devcontainer.json) सार्वजनिक
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` इमेज का उपयोग करता है और Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI, तथा VS Code के लिए Python और Bicep एक्सटेंशन उपलब्ध कराता है। यह GitHub Codespaces में भी काम करता है।
उपसर्ग `3-` इमेज का प्रमुख संस्करण निर्धारित करता है;
कोर्स CI में उपयोग किए गए संस्करण पर Python को निर्धारित करता है। `3.12` कंटेनर सेटअप के लिए किसी निजी रजिस्ट्री या Azure में साइन इन करने की आवश्यकता नहीं है।
कंटेनर सेटअप के लिए किसी निजी रजिस्ट्री या Azure में साइन इन करने की आवश्यकता नहीं है।

1. स्थानीय विकास के लिए Docker Desktop (या Docker-संगत अन्य रनटाइम) और VS Code का **Dev Containers** एक्सटेंशन इंस्टॉल करें, फिर Docker शुरू करें।
2. इस रिपॉज़िटरी को VS Code में खोलें और चलाएँ **Dev Containers: Reopen in Container** Command Palette से, या रिपॉज़िटरी के लिए Codespace बनाएँ।
3. सेटअप द्वारा रूट Python आवश्यकताएँ इंस्टॉल होने दें; ये `/home/vscode/.venvs/course`में अपने-आप चुनी जाती हैं और Python तथा नए टर्मिनलों के लिए उपयोग होती हैं। अपने होस्ट OS पर बनाया गया वर्चुअल एनवायरनमेंट सक्रिय न करें।
4. रूट स्तर पर एक `.env` फ़ाइल बनाएँ [`.env.example`](../../.env.example)में, पहले से मौजूद मानों को सुरक्षित रखते हुए, और Microsoft Foundry प्रोजेक्ट तथा मॉडल सेटिंग भरें।
5. कंटेनर टर्मिनल में, साइन इन करें `az login --use-device-code`। डिप्लॉयमेंट वाले पाठों के लिए यह भी चलाएँ `azd auth login --use-device-code`.

नमूने चलाने के लिए पाठ में दिए गए निर्देशों का पालन करें। DevUI पोर्ट **8090-8096**, A2A
सर्वर पोर्ट **9000**, और ChatKit पोर्ट **3000** और **8001** अपने-आप फ़ॉरवर्ड हो जाते हैं।
कंटेनर सेटअप के दौरान कोई एजेंट शुरू नहीं होता और Azure संसाधन प्रोविज़न नहीं किए जाते।

पाठ 4 में अतिरिक्त बैकएंड, होस्ट किए गए एजेंट और फ़्रंटएंड निर्भरताएँ हैं। इसके
[सेटअप निर्देशों](./lesson-4-agentdeployment/README.md)का पालन करें। इसके Python घटकों के लिए अलग-अलग
वर्चुअल एनवायरनमेंट का उपयोग करें, ताकि हर घटक अपनी आवश्यकताओं का उपयोग करे।
फ़्रंटएंड पैकेज इंस्टॉल करें `npm ci`
उसकी फ़्रंटएंड डायरेक्टरी से।

डेव कंटेनर का Python 3.12 कोर्स के नमूने और ChatKit चला सकता है।
लेकिन होस्ट किए गए रनटाइम के लिए, उसके Python 3.13 Dockerfile या पाठ के `azd` सोर्स
डिप्लॉयमेंट का उपयोग करें; दोनों रनटाइम को डेव कंटेनर से स्वतंत्र रूप से चुनते हैं।

ब्राउज़र-आधारित GitHub Codespaces का उपयोग करते समय, फ़्रंटएंड को उस डायरेक्टरी से शुरू करें
और यह कमांड चलाकर उसके फ़ॉरवर्ड किए गए होस्टनेम को स्पष्ट रूप से अनुमति दें
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

कंटेनर पाठ 4 की इमेज बनाने के लिए होस्ट Docker daemon को ऐक्सेस कर सकता है। इसमें केवल
विश्वसनीय रिपॉज़िटरी खोलें, क्योंकि Docker ऐक्सेस से होस्ट daemon पर नियंत्रण मिल जाता है।
आपके होस्ट के Azure क्रेडेंशियल माउंट नहीं किए जाते; कंटेनर को दोबारा बनाने के
बाद उसमें फिर से साइन इन करें। मौजूदा `.env` फ़ाइलें कंटेनर सेटअप द्वारा कभी ओवरराइट नहीं की जातीं।

> **💰 लागत और सफ़ाई.** व्यावहारिक पाठ वास्तविक Azure संसाधन बनाते हैं — Microsoft Foundry
> प्रोजेक्ट, मॉडल डिप्लॉयमेंट, वेक्टर स्टोर, और (पाठ 4–6 में) होस्ट किए गए एजेंट और टूलबॉक्स।
> जब तक ये मौजूद रहेंगे, इन पर लागत आ सकती है। पाठ — या पूरा कोर्स — पूरा करने पर, जिन
> संसाधनों की अब ज़रूरत न हो, उन्हें हटा दें। सबसे आसान तरीका है कि सब कुछ एक समर्पित संसाधन
> समूह में रखें और काम पूरा होने पर पूरा समूह हटा दें:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> आप Foundry पोर्टल से अलग-अलग एजेंट, वेक्टर स्टोर और टूलबॉक्स भी हटा सकते हैं।

> **मॉडल के बारे में टिप्पणी.** इस कोर्स में सभी मॉडल इनके माध्यम से उपलब्ध कराए जाते हैं: **Microsoft Foundry**. यह **नहीं**
> का उपयोग करता *GitHub Models*, जो 30 जुलाई 2026 को सेवानिवृत्त हुआ **— Microsoft Foundry ही** आधिकारिक माइग्रेशन मार्ग है। यदि आपके पुराने कोड में GitHub Models को कॉल किया गया है, तो उसे Foundry के
> मॉडल डिप्लॉयमेंट की ओर निर्देशित करें
> ।

शुरुआत करें [एजेंट का प्रकार चुनना](./lesson-1-agent-design/README.md#choosing-an-agent-type)
से, ताकि Foundry प्रॉम्प्ट और होस्ट किए गए एजेंटों, Microsoft Copilot harness के **(पूर्वावलोकन)** की तुलना
Foundry में, और Microsoft 365 Copilot एजेंटों से कर सकें। इस कोर्स में Developer Onboarding Agent का
तर्क आपके कोड में रहता है, जबकि Foundry उसकी प्रोडक्शन होस्टिंग संभालता है।

कोड में अंतर देखने के लिए चलाएँ [सहेजे गए प्रॉम्प्ट एजेंट और प्रबंधित harness की लैब](./lesson-2-agent-development/saved-agents/README.md)। डिफ़ॉल्ट प्रॉम्प्ट एजेंट ऑनबोर्डिंग चेकलिस्ट देता है। harness उदाहरण इसे बातचीत के वर्कस्पेस में सहेजता है और अगली बारी में वापस पढ़ता है। इसका उपयोग करें [पाठ 4](./lesson-4-agentdeployment/README.md) इसके बजाय, जब आपको Foundry से अपनी Python प्रक्रिया चलवानी हो। मॉडल, टूल या पूर्वावलोकन रनटाइम चुनने से पहले [Foundry उपलब्धता तालिका](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) देखें।

## 🗃️ पाठ

| **पाठ**         | **विवरण**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [एजेंट डिज़ाइन](./lesson-1-agent-design/README.md)       | हमारे “Developer Onboarding” एजेंट उपयोग के उदाहरण का परिचय और प्रभावी एजेंट डिज़ाइन करने का तरीका  |
| [एजेंट विकास](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework का उपयोग करके (MAF)नए डेवलपरों की ऑनबोर्डिंग में मदद के लिए विशेषीकृत एजेंटों का एक समूह बनाएँ।       |
| [एजेंट मूल्यांकन](./lesson-3-agent-evals/README.md)  | Microsoft Foundry का उपयोग करके पता लगाएँ कि हमारे AI एजेंट कितना अच्छा प्रदर्शन कर रहे हैं और उन्हें कैसे बेहतर बनाया जाए। |
| [एजेंट डिप्लॉयमेंट](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry के होस्ट किए गए एजेंट और OpenAI ChatKit का उपयोग करके देखें कि AI एजेंट को प्रोडक्शन में कैसे डिप्लॉय किया जाए।       |
| [प्रोडक्शन में होस्ट किए गए एजेंट](./lesson-5-hosted-agents-production/README.md)   | होस्ट किए गए एजेंट को एंटरप्राइज़ प्रोडक्शन तक ले जाएँ: होस्ट किए गए एजेंट बनाम क्षमता होस्ट, अपना स्टोरेज लाएँ, मेमोरी और गवर्नेंस।       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | टूल्स को एक बार परिभाषित करें और उन्हें केंद्रीय रूप से प्रबंधित करें: एक टूलबॉक्स बनाएँ, एक MCP एंडपॉइंट के ज़रिए किसी एजेंट से उसका उपयोग करें और टूल्स के सुरक्षित संस्करण बनाएँ।       |
| [मल्टी-एजेंट और A2A](./lesson-7-multi-agent-a2a/README.md)   | एजेंटों को नेटवर्क सेवाओं के रूप में संयोजित करें: खुले Agent-to-Agent (A2A) प्रोटोकॉल के ज़रिए किसी एजेंट को उपलब्ध कराएँ और दूरस्थ एजेंट का सहकर्मी के रूप में उपयोग करें।       |
| [अपने AKS पर होस्ट किए गए एजेंट (पूर्वावलोकन)](./lesson-8-hosted-agents-on-aks/README.md)   | अपने द्वारा संचालित Kubernetes क्लस्टर पर होस्ट किया गया एजेंट चलाएँ: अपना AKS उपयोग करें, साझा संचालन मॉडल अपनाएँ, क्लस्टर की पूर्व-जाँच करें और परिनियोजन की चरण-दर-चरण प्रक्रिया देखें।       |
| [Agent Optimizer (पूर्वावलोकन)](./lesson-9-agent-optimizer/README.md)   | मूल्यांकन-आधारित चक्र से एजेंट को बेहतर बनाएँ: आधार-प्रदर्शन का आकलन करें, Agent Optimizer से संभावित विकल्प सुझवाएँ, फिर सबसे अच्छे विकल्प की समीक्षा करके उसे लागू करें।       |
| [रूटीन (पूर्वावलोकन)](./lesson-10-routines/README.md)   | किसी शेड्यूल पर या किसी घटना के जवाब में एजेंट चलाएँ, रन इतिहास देखें और रूटीन हटाएँ ताकि वे टोकन खर्च करना बंद कर दें।       |
| [वॉइस एजेंट](./lesson-11-voice-agents/README.md)   | एजेंट को आवाज़ दें: प्रबंधित वॉइस एजेंट बनाएँ, माइक्रोफ़ोन के बिना Python से उससे बात करें और इवेंट प्रवाह, विलंबता तथा सुरक्षा को समझें।       |
| [प्रोडक्शन मॉनिटरिंग](./lesson-12-production-monitoring/README.md)   | लॉन्च के बाद एजेंट का संचालन करें: ट्रेस Application Insights पर भेजें, KQL से उनकी क्वेरी करें और निरंतर मूल्यांकन से लाइव ट्रैफ़िक का आकलन करें (पूर्वावलोकन).       |
| [एजेंटों के लिए CI/एजेंटों को पीछे जाने से रोकें: GitHub Actions में मूल्यांकन और स्मोक टेस्ट चलाएँ और परीक्षित संस्करण को प्रोडक्शन में आगे बढ़ाएँ।](./lesson-13-agent-cicd/README.md)   | मेमोरी और स्किल्स       |
| [पूर्वावलोकन (एजेंट को बातचीतों के दौरान दीर्घकालिक मेमोरी दें और पुनः उपयोग योग्य, संस्करणबद्ध स्किल्स को पैकेज करके एजेंटों से जोड़ें।)](./lesson-14-memory-and-skills/README.md)   | नमूनों का सत्यापन करें       |


## यह

कोर्स सत्यापन वर्कफ़्लो [पुल अनुरोधों पर, पुश होने पर](../../.github/workflows/smoke-test-hosted-agent.yml) और साप्ताहिक रूप से चलता है। साप्ताहिक रन इस रिपॉज़िटरी के बाहर हुए बदलावों को पकड़ता है, जिनमें निर्भरताएँ, azd या Foundry एक्सटेंशन की नई रिलीज़ और स्थानांतरित दस्तावेज़ शामिल हैं। पैकेज इंस्टॉल करने के लिए इन जॉब्स को नेटवर्क एक्सेस चाहिए, लेकिन इन्हें `main`किसी Azure खाते, मॉडल परिनियोजन, PAT या असली **चेक `.env`**.

| स्थानीय रूप से दोहराएँ | Python नमूने का व्यवहार और SDK संगतता |
| --- | --- |
| एक | अलग वर्चुअल एनवायरनमेंट **रिपॉज़िटरी के रूट में** Python 3.12 (3.13 का उपयोग करें, जो इसके रनटाइम से मेल खाता है), `lesson-4-agentdeployment/hosted-agent` (और)। हर एक में, चलाएँ `lesson-4-agentdeployment/chatkit-server` (3.12)फिर `python -m pip install -r requirements.txt`, `python -m pip check`डेव कंटेनर `python -m unittest discover -v -s tests`. |
| CI पूरा | कॉन्फ़िगरेशन बनाता है, जिसमें इसकी सुविधाएँ और `.devcontainer` शामिल हैं `postCreateCommand`फिर चलाता है `python -m pip check` और रूट टेस्ट सूट को `vscode` कोर्स के वर्चुअल एनवायरनमेंट में। इसे दोहराने के लिए VS Code या Codespaces में डेव कंटेनर फिर से बनाएँ और उसके टर्मिनल में ये जाँचें चलाएँ। रिपॉज़िटरी के कॉन्ट्रैक्ट टेस्ट के लिए भी Python का संस्करण कोर्स के CI मैट्रिक्स से मेल खाना चाहिए। |
| रिपॉज़िटरी कॉन्ट्रैक्ट | रूट सूट का हिस्सा (`tests/test_repository_contracts.py`)। यह तब विफल होता है जब azd की परिभाषा किसी अनुपलब्ध एंट्री पॉइंट, Dockerfile या प्रोजेक्ट फ़ोल्डर की ओर निर्देशित हो, किसी गैर-दस्तावेज़ित वेरिएबल को पढ़े, या उसमें ऐसा टेस्ट सूट हो जिसे CI नहीं चलाता। यह स्रोतों में अप्रचलित मॉडल, पुराने क्लाइंट और लाइव पहचानकर्ता या सीक्रेट भी खोजता है। |
| ChatKit फ़्रंटएंड | से `lesson-4-agentdeployment/chatkit-server/frontend`चलाएँ `npm ci` और `npm run build` Node.js 22 के साथ। |
| परिनियोजन पैकेजिंग | CI वैकल्पिक रजिस्ट्री Bicep को कंपाइल करता है, Lesson 4 के होस्ट किए गए एजेंट और Lesson 8 के AKS एजेंट की Docker इमेज उनके पिन किए गए आवश्यकताओं से बनाता है, और जाँच करता है `/readiness` हर एक पर। यह चलाता है `azd ai agent doctor --local-only` हर `azure.yaml` कोर्स के (होस्ट किए गए, प्रबंधित हार्नेस और [AKS पर होस्ट किए गए](./lesson-8-hosted-agents-on-aks/README.md) अभी)पुल अनुरोधों में पिन किए गए azd और एक्सटेंशन संस्करण इस्तेमाल होते हैं (`.github/azd-extensions.txt`); साप्ताहिक रन नवीनतम संस्करण भी इंस्टॉल करता है `azd ext install microsoft.foundry`। यह कोई एजेंट परिनियोजित नहीं करता। |
| वर्कफ़्लो सिंटैक्स | CI कोर्स वर्कफ़्लो और Lesson 13 के परिनियोजन तथा मूल्यांकन टेम्पलेट पर actionlint चलाता है। स्थानीय रूप से चलाएँ `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| दस्तावेज़ीकृत azd कमांड | `python .github/scripts/check_azd_docs.py` Markdown उदाहरणों और GitHub Actions `run:` ब्लॉक्स की जाँच करता है और तब विफल होता है जब कोई `azd` कमांड, सबकमांड या फ़्लैग इंस्टॉल किए गए CLI में मौजूद न हो। इसे `.github/azd-extensions.txt`में सूचीबद्ध एक्सटेंशन इंस्टॉल करने के बाद चलाएँ; साइन इन करने की ज़रूरत नहीं है। |
| मॉडल जीवनचक्र | साप्ताहिक रन में, `python .github/scripts/check_model_lifecycle.py` स्रोतों में उल्लिखित हर मॉडल की तुलना [Learn के सेवानिवृत्ति शेड्यूल](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)से करता है। यह सेवानिवृत्ति से 180 दिन पहले चेतावनी देता है और 60 दिन पहले विफल होता है। |
| दस्तावेज़ और सिंटैक्स | CI ट्रैक की गई Python फ़ाइलों को कंपाइल करता है और स्रोत Markdown में स्थानीय पथ, एंकर और सार्वजनिक लिंक जाँचता है। जनरेट किए गए अनुवादों को संपादित नहीं किया जाता। |

**Azure की आवश्यकता कहाँ है:** स्थानीय जाँचें यह तय नहीं कर सकतीं कि कोई मॉडल आपके क्षेत्र में उपलब्ध है या नहीं, कोई पहचान आपके डेटा को पढ़ सकती है या नहीं, या एजेंट उपयोगी उत्तर देता है या नहीं। किसी **मौजूदा** परिनियोजन का स्मोक टेस्ट करने के लिए चलाएँ **Foundry कोर्स सत्यापन → वर्कफ़्लो चलाएँ** पर `main`चुनें `hosted`, `prompt`या `harness` और संबंधित एजेंट का नाम दें। प्रॉम्प्ट/हार्नेस जाँच सहेजे गए रनटाइम की पुष्टि करती है, उसके एजेंट-विशिष्ट Responses एंडपॉइंट के ज़रिए प्रॉम्प्ट भेजती है, पूरा हुआ गैर-रिक्त टेक्स्ट अनिवार्य करती है और उसकी बातचीत को साफ़ करती है। होस्ट की गई जाँच में [Lesson 4 के स्मोक केस](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)इस्तेमाल होते हैं। इनमें से कोई भी जॉब एजेंट परिनियोजित नहीं करता।

रिपॉज़िटरी वेरिएबल कॉन्फ़िगर करें `FOUNDRY_PROJECT_ENDPOINT`और सीक्रेट `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` तथा `AZURE_SUBSCRIPTION_ID` के लिए [OIDC-फ़ेडरेटेड GitHub पहचान](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) जिसे **Foundry User** के साथ टेस्ट प्रोजेक्ट तक पहुँच प्राप्त हो। मॉडल और टूल कॉल पर शुल्क लग सकता है। गुणवत्ता का मूल्यांकन करने के लिए [Lesson 3](./lesson-3-agent-evals/README.md) का उपयोग करें; सफल स्मोक टेस्ट गुणवत्ता का स्कोर नहीं है।

## 🎒 अन्य कोर्स

हमारी टीम अन्य कोर्स भी बनाती है! देखें:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![शुरुआती लोगों के लिए LangChain4j](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![शुरुआती लोगों के लिए LangChain.js](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![शुरुआती लोगों के लिए LangChain](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / एजेंट
[![शुरुआती लोगों के लिए AZD](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआती लोगों के लिए Edge AI](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआती लोगों के लिए MCP](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआती लोगों के लिए AI एजेंट](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### जनरेटिव AI सीरीज़
[![शुरुआती लोगों के लिए जनरेटिव AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![जनरेटिव AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![जनरेटिव AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![जनरेटिव AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### मुख्य शिक्षण
[![शुरुआती लोगों के लिए ML](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआती लोगों के लिए डेटा साइंस](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआती लोगों के लिए AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआती लोगों के लिए साइबर सुरक्षा](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![शुरुआती लोगों के लिए वेब डेवलपमेंट](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआती लोगों के लिए IoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआती लोगों के लिए XR डेवलपमेंट](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot सीरीज़
[![AI-सहायता प्राप्त प्रोग्रामिंग के लिए Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C के लिए Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot एडवेंचर](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## योगदान करना

यह प्रोजेक्ट योगदानों और सुझावों का स्वागत करता है। अधिकांश योगदानों के लिए आपको एक
योगदानकर्ता लाइसेंस समझौते (CLA) से सहमत होना होगा, जिसमें आप घोषित करते हैं कि आपके पास हमें यह अधिकार देने का अधिकार है और आप वास्तव में हमें
अपने योगदान का उपयोग करने के अधिकार देते हैं। विवरण के लिए जाएँ <https://cla.opensource.microsoft.com>.

पुल अनुरोध सबमिट करने पर, CLA बॉट अपने आप तय करेगा कि आपको
CLA देना ज़रूरी है या नहीं और PR को उपयुक्त रूप से चिह्नित करेगा (उदाहरण के लिए, स्थिति जाँच या टिप्पणी)। बस उन निर्देशों का पालन करें
जो बॉट देगा। हमारे CLA का उपयोग करने वाले सभी रिपॉज़िटरी में आपको यह केवल एक बार करना होगा।

इस प्रोजेक्ट ने [Microsoft ओपन सोर्स आचार संहिता](https://opensource.microsoft.com/codeofconduct/).
को अपनाया है। अधिक जानकारी के लिए देखें [आचार संहिता के अक्सर पूछे जाने वाले प्रश्न](https://opensource.microsoft.com/codeofconduct/faq/) या
संपर्क करें [opencode@microsoft.com](mailto:opencode@microsoft.com) यदि आपके कोई अन्य प्रश्न या टिप्पणियाँ हों।

## ट्रेडमार्क

इस प्रोजेक्ट में प्रोजेक्टों, उत्पादों या सेवाओं के ट्रेडमार्क या लोगो हो सकते हैं। Microsoft के
ट्रेडमार्क या लोगो का अधिकृत उपयोग इन शर्तों के अधीन है और उसे
[Microsoft के ट्रेडमार्क और ब्रांड दिशानिर्देशों](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
का पालन करना चाहिए। इस प्रोजेक्ट के संशोधित संस्करणों में Microsoft के ट्रेडमार्क या लोगो का उपयोग ऐसा नहीं होना चाहिए जिससे भ्रम पैदा हो या Microsoft के प्रायोजन का संकेत मिले।
तृतीय-पक्ष ट्रेडमार्क या लोगो का कोई भी उपयोग उन तृतीय पक्षों की नीतियों के अधीन है।

## सहायता प्राप्त करें

यदि आप अटक जाएँ या AI ऐप बनाने के बारे में आपके कोई प्रश्न हों, तो यहाँ जुड़ें:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

उत्पाद पर प्रतिक्रिया देने या निर्माण के दौरान आने वाली त्रुटियों की जानकारी देने के लिए यहाँ जाएँ:

[![Microsoft Foundry डेवलपर फ़ोरम](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->