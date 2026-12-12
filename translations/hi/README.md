# शून्य से प्रोडक्शन तक AI एजेंट बनाना

![शून्य से प्रोडक्शन तक AI एजेंट बनाना](../../translated_images/hi/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 बहु-भाषा समर्थन

#### अनुवादों का रखरखाव [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[अरबी](../ar/README.md) | [बंगाली](../bn/README.md) | [बल्गेरियाई](../bg/README.md) | [बर्मी (म्यांमार)](../my/README.md) | [चीनी (सरलीकृत)](../zh-CN/README.md) | [चीनी (पारंपरिक, हांगकांग)](../zh-HK/README.md) | [चीनी (पारंपरिक, मकाऊ)](../zh-MO/README.md) | [चीनी (पारंपरिक, ताइवान)](../zh-TW/README.md) | [क्रोएशियाई](../hr/README.md) | [चेक](../cs/README.md) | [डेनिश](../da/README.md) | [डच](../nl/README.md) | [एस्टोनियाई](../et/README.md) | [फ़िनिश](../fi/README.md) | [फ़्रेंच](../fr/README.md) | [जर्मन](../de/README.md) | [यूनानी](../el/README.md) | [हिब्रू](../he/README.md) | [हिंदी](./README.md) | [हंगेरियाई](../hu/README.md) | [इंडोनेशियाई](../id/README.md) | [इतालवी](../it/README.md) | [जापानी](../ja/README.md) | [कन्नड़](../kn/README.md) | [खमेर](../km/README.md) | [कोरियाई](../ko/README.md) | [लिथुआनियाई](../lt/README.md) | [मलय](../ms/README.md) | [मलयालम](../ml/README.md) | [मराठी](../mr/README.md) | [नेपाली](../ne/README.md) | [नाइजीरियाई पिजिन](../pcm/README.md) | [नॉर्वेजियाई](../no/README.md) | [फ़ारसी (फ़ारसी)](../fa/README.md) | [पोलिश](../pl/README.md) | [पुर्तगाली (ब्राज़ील)](../pt-BR/README.md) | [पुर्तगाली (पुर्तगाल)](../pt-PT/README.md) | [पंजाबी (गुरमुखी)](../pa/README.md) | [रोमानियाई](../ro/README.md) | [रूसी](../ru/README.md) | [सर्बियाई (सिरिलिक)](../sr/README.md) | [स्लोवाक](../sk/README.md) | [स्लोवेनियाई](../sl/README.md) | [स्पैनिश](../es/README.md) | [स्वाहिली](../sw/README.md) | [स्वीडिश](../sv/README.md) | [टैगलॉग (फ़िलिपीनो)](../tl/README.md) | [तमिल](../ta/README.md) | [तेलुगु](../te/README.md) | [थाई](../th/README.md) | [तुर्की](../tr/README.md) | [यूक्रेनी](../uk/README.md) | [उर्दू](../ur/README.md) | [वियतनामी](../vi/README.md)

> **स्थानीय रूप से क्लोन करना पसंद करते हैं?**
>
> इस रिपॉज़िटरी में 50 से अधिक भाषाओं के अनुवाद शामिल हैं, जिससे डाउनलोड का आकार काफी बढ़ जाता है। अनुवादों के बिना क्लोन करने के लिए sparse checkout का उपयोग करें:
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
> इससे आपको पाठ्यक्रम पूरा करने के लिए आवश्यक सभी चीज़ें बहुत तेज़ डाउनलोड के साथ मिल जाएँगी।
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI एजेंट विकास जीवनचक्र की बुनियादी बातें सिखाने वाला पाठ्यक्रम

[![GitHub लाइसेंस](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub योगदानकर्ता](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub समस्याएँ](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub पुल अनुरोध](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![पुल अनुरोधों का स्वागत है](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 शुरुआत करें

इस पाठ्यक्रम में AI एजेंट बनाने और तैनात करने की बुनियादी बातों पर पाठ शामिल हैं।

हर पाठ पिछले पाठ पर आधारित है, इसलिए हमारा सुझाव है कि शुरुआत से शुरू करें और अंत तक क्रम से आगे बढ़ें।

यदि आप AI एजेंट के विषयों के बारे में और जानना चाहते हैं, तो [शुरुआती लोगों के लिए AI एजेंट पाठ्यक्रम](https://aka.ms/ai-agents-beginners).

### अन्य शिक्षार्थियों से मिलें, अपने सवालों के जवाब पाएँ

यदि आप अटक जाएँ या AI एजेंट बनाने के बारे में आपके कोई सवाल हों, तो हमारे समर्पित Discord चैनल से जुड़ें: [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### आपको क्या चाहिए

पाठ 1 और 5 डिज़ाइन तथा प्रोडक्शन संबंधी निर्णयों पर केंद्रित हैं। अन्य पाठों में चलाए जा सकने वाले नमूने शामिल हैं। आप [इस रिपॉज़िटरी को फ़ोर्क कर सकते हैं](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) ताकि उसकी अपनी प्रति बना सकें।

इस पाठ्यक्रम में फ़िलहाल इनका उपयोग किया गया है:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — ऐसा प्रोजेक्ट जिसमें तैनात **GPT-5 श्रृंखला का** मॉडल (उदाहरण के लिए `gpt-5.1`). **नहीं** सेवानिवृत्त GPT-4o / GPT-4.1 मॉडल का उपयोग करें।
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — नमूना चलाने से पहले `az login` से साइन इन करें
- **Python 3.12 या बाद का संस्करण**

शुरू करने से पहले सुनिश्चित करें कि आपको इन सेवाओं का ऐक्सेस प्राप्त है।

**मॉडल जीवनचक्र:** Foundry मॉडल प्रकाशित समय-सारणी के अनुसार सेवानिवृत्त होते हैं। 10 दिसंबर 2026 की स्थिति के अनुसार, Microsoft Learn में सूचीबद्ध है कि `gpt-5-codex` (कोडिंग एजेंट का मॉडल) सेवानिवृत्त होगा **17 मार्च 2027 को** और `gpt-5.1` 13 जुलाई 2027 को **सेवानिवृत्त होगा**; नए GPT-5 और GPT-6 मॉडल आम तौर पर उपलब्ध हैं। ज़्यादातर टेक्स्ट-एजेंट नमूने परिनियोजन का नाम किसी पर्यावरण चर से पढ़ते हैं, जैसे `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` या `MODEL_DEPLOYMENT`; कुछ में यह आवश्यक है, जबकि अन्य में डिफ़ॉल्ट मान दिया गया है। नए मॉडल पर जाने के लिए, उसे तैनात करें और नमूने का चर या सहेजा गया एजेंट कॉन्फ़िगरेशन बदलें। कुछ मैनिफ़ेस्ट में मॉडल सीधे सेट होता है, जिनमें पाठ 8 का मैनिफ़ेस्ट भी शामिल है `azure.yaml`. शुरू करने से पहले [मॉडल सेवानिवृत्ति की समय-सारणी](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) देखें। साप्ताहिक CI जाँच चेतावनी देती है कि इस पाठ्यक्रम में उल्लिखित कोई मॉडल सेवानिवृत्ति के करीब है।

### कंटेनर में विकास करें

यह [devcontainer कॉन्फ़िगरेशन](../../.devcontainer/devcontainer.json) Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI, और Python तथा Bicep के
VS Code एक्सटेंशन उपलब्ध कराता है। यह GitHub Codespaces में भी काम करता है।

1. स्थानीय विकास के लिए Docker Desktop (या Docker-संगत कोई अन्य रनटाइम) और VS Code का **Dev Containers** एक्सटेंशन इंस्टॉल करें, फिर Docker शुरू करें।
2. इस रिपॉज़िटरी को VS Code में खोलें और चलाएँ **Dev Containers: Reopen in Container** Command Palette से, या रिपॉज़िटरी के लिए Codespace बनाएँ।
3. सेटअप को रूट Python आवश्यकताएँ इंस्टॉल करने दें, जो Python और नए टर्मिनलों के लिए अपने-आप चुने जाते हैं `/home/vscode/.venvs/course`. अपने होस्ट OS पर बनाया गया वर्चुअल एनवायरनमेंट सक्रिय न करें।
4. रूट में एक `.env` बनाएँ [`.env.example`](../../.env.example), किसी भी मौजूदा मान को सुरक्षित रखते हुए, और अपनी Microsoft Foundry परियोजना तथा मॉडल सेटिंग भरें।
5. कंटेनर टर्मिनल में, इससे साइन इन करें `az login --use-device-code`. परिनियोजन वाले पाठों के लिए, यह भी चलाएँ `azd auth login --use-device-code`.

नमूने चलाने के लिए पाठ के निर्देशों का पालन करें। DevUI के पोर्ट **8090-8096**, A2A के
सर्वर पोर्ट **9000**, और ChatKit के पोर्ट **3000** तथा **8001** अपने-आप फ़ॉरवर्ड हो जाते हैं।
कंटेनर सेटअप के दौरान कोई एजेंट शुरू नहीं किया जाता और न ही कोई Azure संसाधन बनाया जाता है।

पाठ 4 के लिए अतिरिक्त बैकएंड, होस्टेड-एजेंट और फ़्रंटएंड निर्भरताएँ आवश्यक हैं। इसके
[सेटअप निर्देशों](./lesson-4-agentdeployment/README.md)का पालन करें। इसके Python घटकों के लिए अलग-अलग
वर्चुअल एनवायरनमेंट इस्तेमाल करें, ताकि हर घटक अपनी आवश्यकताओं का उपयोग करे।
इसके फ़्रंटएंड डायरेक्टरी से `npm ci`
का उपयोग करके फ़्रंटएंड पैकेज इंस्टॉल करें।

डेव कंटेनर का Python 3.12 पाठ्यक्रम के नमूने और ChatKit चला सकता है। लेकिन
होस्टेड रनटाइम के लिए, उसके Python 3.13 Dockerfile या पाठ के `azd` सोर्स
डिप्लॉयमेंट का उपयोग करें; दोनों डेव कंटेनर से स्वतंत्र रूप से रनटाइम चुनते हैं।

ब्राउज़र-आधारित GitHub Codespaces का उपयोग करते समय, फ़्रंटएंड को उसकी डायरेक्टरी से शुरू करें
और यह कमांड चलाकर उसके फ़ॉरवर्ड किए गए होस्टनेम को स्पष्ट रूप से अनुमति दें
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

कंटेनर पाठ 4 की इमेज बनाने के लिए होस्ट के Docker daemon तक पहुँच सकता है। इसमें केवल
विश्वसनीय रिपॉज़िटरी खोलें, क्योंकि Docker का ऐक्सेस होस्ट daemon पर नियंत्रण देता है।
Azure क्रेडेंशियल आपके होस्ट से माउंट नहीं किए जाते; कंटेनर में दोबारा साइन इन करें
इसे फिर से बनाने के बाद। मौजूदा `.env` फ़ाइलें कंटेनर सेटअप के दौरान कभी ओवरराइट नहीं की जातीं।

> **💰 लागत और सफ़ाई.** व्यावहारिक पाठों में असली Azure संसाधन बनाए जाते हैं — Microsoft Foundry
> प्रोजेक्ट, मॉडल डिप्लॉयमेंट, वेक्टर स्टोर, और (पाठ 4–6 में) होस्टेड एजेंट तथा टूलबॉक्स।
> इनके मौजूद रहने के दौरान लागत लग सकती है। पाठ — या पाठ्यक्रम — पूरा करने पर उन
> संसाधनों को हटा दें जिनकी अब आपको ज़रूरत नहीं है। सबसे आसान तरीका है कि सब कुछ एक समर्पित संसाधन
> समूह में रखें और काम पूरा होने पर पूरे समूह को हटा दें:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> आप Foundry पोर्टल से अलग-अलग एजेंट, वेक्टर स्टोर और टूलबॉक्स भी हटा सकते हैं।

> **मॉडल के बारे में नोट.** इस पाठ्यक्रम में सभी मॉडल इनके माध्यम से उपलब्ध कराए जाते हैं: **Microsoft Foundry**. यह **नहीं**
> का उपयोग करता *GitHub Models*, है, जो 30 जुलाई 2026 को सेवानिवृत्त हो गया **—** Microsoft Foundry आधिकारिक माइग्रेशन मार्ग है। यदि आपके पास ऐसा पुराना कोड है जो GitHub Models को कॉल करता है, तो उसे Foundry के
> मॉडल डिप्लॉयमेंट पर निर्देशित करें
> .

शुरुआत करें [एजेंट का प्रकार चुनना](./lesson-1-agent-design/README.md#choosing-an-agent-type)
से, ताकि Foundry प्रॉम्प्ट और होस्टेड एजेंट, Microsoft Copilot harness **(पूर्वावलोकन)** की तुलना की जा सके
Foundry में, और Microsoft 365 Copilot एजेंटों से। इस पाठ्यक्रम में Developer Onboarding Agent का
तर्क आपके कोड में रहता है, जबकि Foundry उसके प्रोडक्शन होस्टिंग का प्रबंधन करता है।

कोड में यह अंतर देखने के लिए, चलाएँ [सहेजे गए प्रॉम्प्ट एजेंट और प्रबंधित harness की लैब](./lesson-2-agent-development/saved-agents/README.md). डिफ़ॉल्ट प्रॉम्प्ट एजेंट ऑनबोर्डिंग चेकलिस्ट देता है। harness उदाहरण उसे बातचीत के वर्कस्पेस में सहेजता है और अगली बारी में वापस पढ़ता है। जब आपको Foundry से अपनी Python प्रक्रिया चलवानी हो, तो इसके बजाय [पाठ 4](./lesson-4-agentdeployment/README.md) का उपयोग करें। मॉडल, टूल या पूर्वावलोकन रनटाइम चुनने से पहले [Foundry उपलब्धता तालिका](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) देखें।

## 🗃️ पाठ

| **पाठ**         | **विवरण**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [एजेंट डिज़ाइन](./lesson-1-agent-design/README.md)       | हमारे "डेवलपर ऑनबोर्डिंग" एजेंट उपयोग-मामले का परिचय और प्रभावी एजेंट डिज़ाइन करने का तरीका  |
| [एजेंट विकास](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework का उपयोग करके (MAF), नए डेवलपरों की ऑनबोर्डिंग में सहायता के लिए विशिष्ट एजेंटों का एक समूह बनाएँ।       |
| [एजेंट मूल्यांकन](./lesson-3-agent-evals/README.md)  | Microsoft Foundry का उपयोग करके पता लगाएँ कि हमारे AI एजेंट कितना अच्छा प्रदर्शन कर रहे हैं और उन्हें कैसे बेहतर बनाया जाए। |
| [एजेंट परिनियोजन](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry होस्टेड एजेंट और OpenAI ChatKit का उपयोग करके देखें कि AI एजेंट को प्रोडक्शन में कैसे तैनात किया जाए।       |
| [प्रोडक्शन होस्टेड एजेंट](./lesson-5-hosted-agents-production/README.md)   | होस्टेड एजेंट को एंटरप्राइज़ प्रोडक्शन तक ले जाएँ: होस्टेड एजेंट बनाम क्षमता होस्ट, अपना स्टोरेज लाएँ, मेमोरी और गवर्नेंस।       |
| [Microsoft टूलबॉक्स](./lesson-6-toolbox/README.md)   | टूल एक बार परिभाषित करें और उन्हें केंद्रीय रूप से नियंत्रित करें: टूलबॉक्स बनाएँ, एक MCP एंडपॉइंट के ज़रिए एजेंट से उसका उपयोग करें, और टूल को सुरक्षित रूप से संस्करणित करें।       |
| [मल्टी-एजेंट और A2A](./lesson-7-multi-agent-a2a/README.md)   | एजेंटों को नेटवर्कयुक्त सेवाओं के रूप में संयोजित करें: खुले Agent-to-Agent (A2A) प्रोटोकॉल का उपयोग करके किसी दूरस्थ एजेंट को सहकर्मी के रूप में इस्तेमाल करें।       |
| [अपने AKS पर होस्ट किए गए एजेंट (पूर्वावलोकन)](./lesson-8-hosted-agents-on-aks/README.md)   | अपने प्रबंधित Kubernetes क्लस्टर पर होस्ट किया गया एजेंट चलाएँ: अपना AKS लाएँ, साझा परिचालन मॉडल अपनाएँ, क्लस्टर की पूर्व-जाँच करें और परिनियोजन की प्रक्रिया जानें।       |
| [एजेंट ऑप्टिमाइज़र (पूर्वावलोकन)](./lesson-9-agent-optimizer/README.md)   | मूल्यांकन-आधारित चक्र से एजेंट को बेहतर बनाएँ: आधाररेखा का स्कोर निकालें, Agent Optimizer से संभावित विकल्प सुझवाएँ, फिर सर्वश्रेष्ठ विकल्प की समीक्षा करके उसे लागू करें।       |
| [रूटीन (पूर्वावलोकन)](./lesson-10-routines/README.md)   | किसी शेड्यूल पर या किसी घटना के जवाब में एजेंट चलाएँ, रन इतिहास पढ़ें और टोकन खर्च रोकने के लिए रूटीन हटाएँ।       |
| [वॉइस एजेंट](./lesson-11-voice-agents/README.md)   | एजेंट को आवाज़ दें: प्रबंधित वॉइस एजेंट बनाएँ, माइक्रोफ़ोन के बिना Python से उससे बात करें और इवेंट फ़्लो, विलंबता तथा सुरक्षा को समझें।       |
| [प्रोडक्शन मॉनिटरिंग](./lesson-12-production-monitoring/README.md)   | लॉन्च के बाद एजेंट को संचालित करें: ट्रेस को Application Insights पर भेजें, KQL से क्वेरी करें और सतत मूल्यांकन के साथ लाइव ट्रैफ़िक का स्कोर निकालें (पूर्वावलोकन).       |
| [CI/एजेंटों के लिए CD](./lesson-13-agent-cicd/README.md)   | एजेंटों को प्रतिगमन से बचाएँ: GitHub Actions में मूल्यांकन और स्मोक टेस्ट चलाएँ और परीक्षित संस्करण को प्रोडक्शन में बढ़ावा दें।       |
| [मेमोरी और स्किल्स (पूर्वावलोकन)](./lesson-14-memory-and-skills/README.md)   | एजेंट को बातचीतों के पार दीर्घकालिक मेमोरी दें और फिर से उपयोग की जा सकने वाली, संस्करणित स्किल्स पैकेज करें जिन्हें आप एजेंटों से जोड़ते हैं।       |


## नमूनों का सत्यापन करें

यह [पाठ्यक्रम सत्यापन वर्कफ़्लो](../../.github/workflows/smoke-test-hosted-agent.yml) पुल अनुरोधों पर, यहाँ पुश करने पर `main`और हर सप्ताह चलता है। साप्ताहिक रन इस रिपॉज़िटरी के बाहर के बदलावों को पकड़ता है, जिनमें निर्भरताएँ, नए azd या Foundry एक्सटेंशन रिलीज़ और बदला हुआ दस्तावेज़ शामिल हैं। इन जॉब्स को पैकेज इंस्टॉल करने के लिए नेटवर्क पहुँच चाहिए, लेकिन **Azure खाते, मॉडल परिनियोजन, PAT या वास्तविक `.env`**.

| जाँच | स्थानीय रूप से दोहराएँ |
| --- | --- |
| Python नमूने का व्यवहार और SDK संगतता | एक **अलग वर्चुअल एनवायरनमेंट** रिपॉज़िटरी रूट में (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, इसके रनटाइम से मेल खाने वाला)और `lesson-4-agentdeployment/chatkit-server` (3.12)। हर एक में, चलाएँ `python -m pip install -r requirements.txt`, `python -m pip check`और फिर `python -m unittest discover -v -s tests`. |
| रिपॉज़िटरी अनुबंध | रूट सूट का हिस्सा (`tests/test_repository_contracts.py`)। यह तब विफल होता है, जब कोई azd परिभाषा ऐसे एंट्री पॉइंट, Dockerfile या प्रोजेक्ट फ़ोल्डर की ओर संकेत करे जो मौजूद न हो, किसी ऐसी वैरिएबल को पढ़े जिसका दस्तावेज़ न हो, या उसका टेस्ट सूट CI में न चलता हो। यह पुराने मॉडल, लेगेसी क्लाइंट और लाइव आइडेंटिफ़ायर या सीक्रेट के लिए स्रोतों को भी स्कैन करता है। |
| ChatKit फ़्रंटएंड | से `lesson-4-agentdeployment/chatkit-server/frontend`चलाएँ `npm ci` और `npm run build` Node.js 22 के साथ। |
| परिनियोजन पैकेजिंग | CI वैकल्पिक रजिस्ट्री Bicep को कंपाइल करता है, Lesson 4 के होस्ट किए गए एजेंट और Lesson 8 के AKS एजेंट की Docker इमेज को उनकी पिन की गई आवश्यकताओं से बनाता है, और जाँचता है `/readiness` हर एक पर। यह चलाता है `azd ai agent doctor --local-only` हर उस `azure.yaml` के लिए जो पाठ्यक्रम में है (होस्ट किया गया, प्रबंधित हार्नेस और [AKS पर होस्ट किया गया](./lesson-8-hosted-agents-on-aks/README.md) आज)। पुल अनुरोधों में पिन किए गए azd और एक्सटेंशन संस्करण इस्तेमाल होते हैं (`.github/azd-extensions.txt`); साप्ताहिक रन नवीनतम संस्करण भी इंस्टॉल करता है `azd ext install microsoft.foundry`। यह एजेंट परिनियोजित नहीं करता। |
| वर्कफ़्लो सिंटैक्स | CI पाठ्यक्रम वर्कफ़्लो और Lesson 13 के परिनियोजन तथा मूल्यांकन टेम्पलेट पर actionlint चलाता है। स्थानीय रूप से, चलाएँ `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| दस्तावेज़ीकृत azd कमांड | `python .github/scripts/check_azd_docs.py` Markdown उदाहरणों और GitHub Actions `run:` ब्लॉकों की जाँच करता है और तब विफल होता है, जब कोई `azd` कमांड, सबकमांड या फ़्लैग इंस्टॉल किए गए CLI में मौजूद न हो। इसे यहाँ सूचीबद्ध एक्सटेंशन इंस्टॉल करने के बाद चलाएँ `.github/azd-extensions.txt`; इसके लिए साइन इन करना ज़रूरी नहीं है। |
| मॉडल जीवनचक्र | साप्ताहिक रन में, `python .github/scripts/check_model_lifecycle.py` स्रोतों में नामित हर मॉडल की तुलना [Learn के रिटायरमेंट शेड्यूल से करता है](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)। यह रिटायरमेंट से 180 दिन पहले चेतावनी देता है और 60 दिन पहले विफल हो जाता है। |
| दस्तावेज़ीकरण और सिंटैक्स | CI ट्रैक की गई Python फ़ाइलों को कंपाइल करता है और स्रोत Markdown में स्थानीय पथों, एंकरों तथा सार्वजनिक लिंक की जाँच करता है। जनरेट किए गए अनुवादों में संपादन नहीं किया जाता। |

**Azure की आवश्यकता कब होती है:** स्थानीय जाँचें यह सुनिश्चित नहीं कर सकतीं कि कोई मॉडल आपके क्षेत्र में उपलब्ध है, कोई आइडेंटिटी आपका डेटा पढ़ सकती है, या कोई एजेंट उपयोगी जवाब देता है। किसी **मौजूदा** परिनियोजन का स्मोक टेस्ट करने के लिए चलाएँ **Foundry पाठ्यक्रम सत्यापन → वर्कफ़्लो चलाएँ** पर `main`चुनें `hosted`, `prompt`या `harness` और संबंधित एजेंट का नाम दें। प्रॉम्प्ट/हार्नेस जाँच सेव किए गए रनटाइम की पुष्टि करती है, उसके एजेंट-स्कोप वाले Responses एंडपॉइंट से प्रॉम्प्ट भेजती है, पूरे हुए और गैर-रिक्त टेक्स्ट की अपेक्षा करती है और उसकी बातचीत को साफ़ करती है। होस्ट की गई जाँच इनका उपयोग करती है [Lesson 4 के स्मोक केस](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)। कोई भी जॉब एजेंट परिनियोजित नहीं करता।

रिपॉज़िटरी वैरिएबल कॉन्फ़िगर करें `FOUNDRY_PROJECT_ENDPOINT`और सीक्रेट `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` तथा `AZURE_SUBSCRIPTION_ID` के लिए [OIDC-फ़ेडरेटेड GitHub आइडेंटिटी](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) जिसे **Foundry User** की जाँच प्रोजेक्ट तक पहुँच हो। मॉडल और टूल कॉल से शुल्क लग सकता है। उपयोग करें [Lesson 3](./lesson-3-agent-evals/README.md) गुणवत्ता मूल्यांकन के लिए; सफल स्मोक टेस्ट गुणवत्ता स्कोर नहीं होता।

## 🎒 अन्य पाठ्यक्रम

हमारी टीम अन्य पाठ्यक्रम भी बनाती है! देखें:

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
 
### जनरेटिव AI श्रृंखला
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
[![शुरुआती लोगों के लिए XR विकास](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot श्रृंखला
[![AI जोड़ी-प्रोग्रामिंग के लिए Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C के लिए Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot एडवेंचर](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## योगदान देना

यह प्रोजेक्ट योगदानों और सुझावों का स्वागत करता है। अधिकांश योगदानों के लिए आपको एक
योगदानकर्ता लाइसेंस समझौते (CLA) से सहमत होना होगा, जिसमें आप घोषित करते हैं कि आपके पास हमें यह अधिकार देने का अधिकार है और आप वास्तव में हमें यह अधिकार देते हैं
कि हम आपके योगदान का उपयोग कर सकें। विवरण के लिए यहाँ जाएँ <https://cla.opensource.microsoft.com>.

पुल अनुरोध सबमिट करने पर, CLA बॉट अपने-आप यह निर्धारित करेगा कि आपको
CLA देना होगा या नहीं और PR को उचित रूप से चिह्नित करेगा (जैसे, स्टेटस चेक, टिप्पणी)। बस दिए गए निर्देशों का पालन करें
जो बॉट देगा। हमारे CLA का उपयोग करने वाली सभी रिपॉज़िटरी में आपको यह केवल एक बार करना होगा।

इस प्रोजेक्ट ने इसे अपनाया है [Microsoft ओपन सोर्स आचार संहिता](https://opensource.microsoft.com/codeofconduct/).
अधिक जानकारी के लिए देखें [आचार संहिता के अक्सर पूछे जाने वाले प्रश्न](https://opensource.microsoft.com/codeofconduct/faq/) या
संपर्क करें [opencode@microsoft.com](mailto:opencode@microsoft.com) यदि आपके कोई और प्रश्न या टिप्पणियाँ हों।

## ट्रेडमार्क

इस प्रोजेक्ट में प्रोजेक्ट, उत्पादों या सेवाओं के ट्रेडमार्क या लोगो हो सकते हैं। Microsoft के ट्रेडमार्क
या लोगो का अधिकृत उपयोग
[Microsoft के ट्रेडमार्क और ब्रांड दिशानिर्देशों](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
के अधीन है और उनका पालन करना आवश्यक है। इस प्रोजेक्ट के संशोधित संस्करणों में Microsoft के ट्रेडमार्क या लोगो का उपयोग करने से भ्रम पैदा नहीं होना चाहिए या Microsoft के प्रायोजन का संकेत नहीं मिलना चाहिए।
तृतीय-पक्ष ट्रेडमार्क या लोगो का कोई भी उपयोग उन तृतीय पक्षों की नीतियों के अधीन है।

## सहायता प्राप्त करें

यदि आप अटक जाएँ या AI ऐप बनाने के बारे में आपके कोई प्रश्न हों, तो यहाँ जुड़ें:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

यदि उत्पाद के बारे में आपकी कोई प्रतिक्रिया हो या ऐप बनाते समय कोई त्रुटि आए, तो यहाँ जाएँ:

[![Microsoft Foundry डेवलपर फ़ोरम](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->