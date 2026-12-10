# शून्य से प्रोडक्शन तक AI एजेंट बनाना

![शून्य से प्रोडक्शन तक AI एजेंट बनाना](../../translated_images/hi/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 बहुभाषी समर्थन

#### अनुवादों का रखरखाव [Co-op Translator द्वारा किया जाता है](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[अरबी](../ar/README.md) | [बंगाली](../bn/README.md) | [बल्गेरियाई](../bg/README.md) | [बर्मी (म्यांमार)](../my/README.md) | [चीनी (सरलीकृत)](../zh-CN/README.md) | [चीनी (पारंपरिक, हांगकांग)](../zh-HK/README.md) | [चीनी (पारंपरिक, मकाऊ)](../zh-MO/README.md) | [चीनी (पारंपरिक, ताइवान)](../zh-TW/README.md) | [क्रोएशियाई](../hr/README.md) | [चेक](../cs/README.md) | [डेनिश](../da/README.md) | [डच](../nl/README.md) | [एस्टोनियाई](../et/README.md) | [फ़िनिश](../fi/README.md) | [फ़्रेंच](../fr/README.md) | [जर्मन](../de/README.md) | [यूनानी](../el/README.md) | [हिब्रू](../he/README.md) | [हिंदी](./README.md) | [हंगेरियन](../hu/README.md) | [इंडोनेशियाई](../id/README.md) | [इतालवी](../it/README.md) | [जापानी](../ja/README.md) | [कन्नड़](../kn/README.md) | [खमेर](../km/README.md) | [कोरियाई](../ko/README.md) | [लिथुआनियाई](../lt/README.md) | [मलय](../ms/README.md) | [मलयालम](../ml/README.md) | [मराठी](../mr/README.md) | [नेपाली](../ne/README.md) | [नाइजीरियाई पिजिन](../pcm/README.md) | [नॉर्वेजियन](../no/README.md) | [फ़ारसी (फ़ारसी)](../fa/README.md) | [पोलिश](../pl/README.md) | [पुर्तगाली (ब्राज़ील)](../pt-BR/README.md) | [पुर्तगाली (पुर्तगाल)](../pt-PT/README.md) | [पंजाबी (गुरुमुखी)](../pa/README.md) | [रोमानियाई](../ro/README.md) | [रूसी](../ru/README.md) | [सर्बियाई (सिरिलिक)](../sr/README.md) | [स्लोवाक](../sk/README.md) | [स्लोवेनियाई](../sl/README.md) | [स्पैनिश](../es/README.md) | [स्वाहिली](../sw/README.md) | [स्वीडिश](../sv/README.md) | [टैगलॉग (फ़िलिपीनो)](../tl/README.md) | [तमिल](../ta/README.md) | [तेलुगु](../te/README.md) | [थाई](../th/README.md) | [तुर्की](../tr/README.md) | [यूक्रेनी](../uk/README.md) | [उर्दू](../ur/README.md) | [वियतनामी](../vi/README.md)

> **स्थानीय रूप से क्लोन करना पसंद है?**
>
> इस रिपॉज़िटरी में 50 से अधिक भाषाओं में अनुवाद शामिल हैं, जिससे डाउनलोड का आकार काफ़ी बढ़ जाता है। अनुवादों के बिना क्लोन करने के लिए स्पार्स चेकआउट का उपयोग करें:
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
> इससे आपको पाठ्यक्रम पूरा करने के लिए आवश्यक सब कुछ बहुत तेज़ डाउनलोड के साथ मिल जाएगा।
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI एजेंट विकास जीवनचक्र की मूल बातें सिखाने वाला पाठ्यक्रम

[![GitHub लाइसेंस](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![GitHub योगदानकर्ता](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub समस्याएँ](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub पुल अनुरोध](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![पुल अनुरोधों का स्वागत है](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 शुरुआत करें

इस पाठ्यक्रम में AI एजेंट बनाने और तैनात करने की मूल बातें सिखाने वाले पाठ शामिल हैं।

हर पाठ पिछले पाठ पर आधारित है, इसलिए हमारा सुझाव है कि शुरुआत से शुरू करें और अंत तक क्रम से आगे बढ़ें।

यदि आप AI एजेंट के विषयों के बारे में और जानना चाहते हैं, तो आप यह पाठ्यक्रम देख सकते हैं: [शुरुआती लोगों के लिए AI एजेंट पाठ्यक्रम](https://aka.ms/ai-agents-beginners).

### अन्य शिक्षार्थियों से मिलें और अपने सवालों के जवाब पाएँ

यदि आप अटक जाएँ या AI एजेंट बनाने के बारे में कोई सवाल हो, तो हमारे समर्पित Discord चैनल से जुड़ें: [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### आपको क्या चाहिए

हर पाठ का अपना कोड नमूना है, जिसे आप स्थानीय रूप से चला सकते हैं। आप [इस रिपॉज़िटरी का फ़ोर्क बना सकते हैं](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) ताकि अपनी प्रति बना सकें।

इस पाठ्यक्रम में फ़िलहाल निम्नलिखित का उपयोग किया जाता है:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — ऐसा प्रोजेक्ट जिसमें तैनात **GPT-5 श्रृंखला का** मॉडल हो (उदाहरण के लिए `gpt-5.1`)। **नहीं** सेवानिवृत्त GPT-4o / GPT-4.1 मॉडल का उपयोग करें।
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — नमूना चलाने से पहले `az login` से साइन इन करें
- **Python 3.12 या बाद का संस्करण**

शुरू करने से पहले सुनिश्चित करें कि आपको इन सेवाओं का उपयोग करने की अनुमति है।

> **💰 लागत और सफ़ाई.** व्यावहारिक पाठों में वास्तविक Azure संसाधन बनाए जाते हैं — Microsoft Foundry
> प्रोजेक्ट, मॉडल परिनियोजन, वेक्टर स्टोर, और (पाठ 4–6 में) होस्ट किए गए एजेंट और टूलबॉक्स।
> इनके मौजूद रहने के दौरान लागत लग सकती है। कोई पाठ — या पूरा पाठ्यक्रम — पूरा करने पर उन
> संसाधनों को हटा दें जिनकी अब आपको आवश्यकता नहीं है। सबसे आसान तरीका है कि सब कुछ एक समर्पित संसाधन
> समूह में रखें और काम पूरा होने पर पूरा समूह हटा दें:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> आप Foundry पोर्टल से अलग-अलग एजेंट, वेक्टर स्टोर और टूलबॉक्स भी हटा सकते हैं।

> **मॉडलों के बारे में टिप्पणी.** इस पाठ्यक्रम में सभी मॉडल इनके माध्यम से उपलब्ध कराए जाते हैं: **Microsoft Foundry**. यह **नहीं**
> करता *GitHub Models का उपयोग*, जो 30 जुलाई, 2026 को **सेवानिवृत्त हो रहा है** — Microsoft Foundry
> आधिकारिक माइग्रेशन मार्ग है। यदि आपके पास GitHub Models को कॉल करने वाला पुराना कोड है, तो उसे इसके बजाय Foundry के
> मॉडल परिनियोजन की ओर निर्देशित करें।

मॉडल होस्टिंग और सेवाओं के बारे में और विकल्प जल्द आ रहे हैं। 

## 🗃️ पाठ

| **पाठ**         | **विवरण**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [एजेंट डिज़ाइन](./lesson-1-agent-design/README.md)       | हमारे "डेवलपर ऑनबोर्डिंग" एजेंट उपयोग मामले और प्रभावी एजेंट डिज़ाइन करने के तरीके का परिचय  |
| [एजेंट विकास](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework का उपयोग करके (MAF)नए डेवलपरों को ऑनबोर्ड करने में मदद के लिए विशेषज्ञ एजेंटों का एक समूह बनाएँ।       |
| [एजेंट मूल्यांकन](./lesson-3-agent-evals/README.md)  | Microsoft Foundry का उपयोग करके पता लगाएँ कि हमारे AI एजेंट कितना अच्छा प्रदर्शन कर रहे हैं और उन्हें कैसे बेहतर बनाया जाए। |
| [एजेंट परिनियोजन](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry के होस्ट किए गए एजेंट और OpenAI ChatKit का उपयोग करके देखें कि AI एजेंट को प्रोडक्शन में कैसे तैनात किया जाता है।       |
| [प्रोडक्शन में होस्ट किए गए एजेंट](./lesson-5-hosted-agents-production/README.md)   | होस्ट किए गए एजेंट को एंटरप्राइज़ प्रोडक्शन तक ले जाएँ: होस्ट किए गए एजेंट बनाम क्षमता होस्ट, अपना स्टोरेज लाएँ, मेमोरी और गवर्नेंस।       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | टूल एक बार परिभाषित करें और उन्हें केंद्र में नियंत्रित करें: एक टूलबॉक्स बनाएँ, एक MCP एंडपॉइंट के ज़रिए उसे किसी एजेंट से उपयोग करें और टूल को सुरक्षित रूप से संस्करणित करें।       |
| [मल्टी-एजेंट और A2A](./lesson-7-multi-agent-a2a/README.md)   | एजेंटों को नेटवर्क वाली सेवाओं के रूप में संयोजित करें: किसी एजेंट को खुले Agent-to-Agent (A2A) प्रोटोकॉल पर उपलब्ध कराएँ और किसी दूरस्थ एजेंट को समकक्ष के रूप में उपयोग करें।       |


## 🎒 अन्य पाठ्यक्रम

हमारी टीम अन्य पाठ्यक्रम तैयार करती है! इन्हें देखें:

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
 
### जनरेटिव AI शृंखला
[![शुरुआती लोगों के लिए जनरेटिव AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![जनरेटिव AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![जनरेटिव AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![जनरेटिव AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### मुख्य शिक्षण सामग्री
[![शुरुआती लोगों के लिए मशीन लर्निंग](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआती लोगों के लिए डेटा साइंस](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआती लोगों के लिए AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआती लोगों के लिए साइबर सुरक्षा](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![शुरुआती लोगों के लिए वेब डेवलपमेंट](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआती लोगों के लिए IoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआती लोगों के लिए XR विकास](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot शृंखला
[![AI-सहायित प्रोग्रामिंग के लिए Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C के लिए Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot एडवेंचर](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## योगदान

यह प्रोजेक्ट योगदानों और सुझावों का स्वागत करता है। अधिकांश योगदानों के लिए आपको एक
योगदानकर्ता लाइसेंस अनुबंध (CLA) पर सहमति देनी होगी, जिसमें यह घोषित किया जाता है कि आपके पास हमें अपने योगदान का उपयोग करने के अधिकार देने का अधिकार है और आप वास्तव में ये अधिकार प्रदान करते हैं। विवरण के लिए देखें
अपने योगदान के उपयोग के अधिकार। विवरण के लिए यहाँ जाएँ <https://cla.opensource.microsoft.com>.

जब आप पुल अनुरोध सबमिट करते हैं, तो CLA बॉट अपने आप तय करेगा कि आपको
CLA प्रदान करना है या नहीं, और पुल अनुरोध को उचित रूप से चिह्नित करेगा (जैसे, स्थिति जाँच, टिप्पणी)। बस निर्देशों का पालन करें
जो बॉट द्वारा दिए जाते हैं। हमारे CLA का उपयोग करने वाले सभी रिपॉज़िटरी में आपको यह केवल एक बार करना होगा।

इस प्रोजेक्ट ने [Microsoft ओपन सोर्स आचार संहिता](https://opensource.microsoft.com/codeofconduct/).
अपनाई है। अधिक जानकारी के लिए देखें [आचार संहिता के अक्सर पूछे जाने वाले प्रश्न](https://opensource.microsoft.com/codeofconduct/faq/) या
संपर्क करें [opencode@microsoft.com](mailto:opencode@microsoft.com) यदि आपके कोई अन्य सवाल या टिप्पणियाँ हों।

## ट्रेडमार्क

इस प्रोजेक्ट में परियोजनाओं, उत्पादों या सेवाओं के ट्रेडमार्क या लोगो शामिल हो सकते हैं। Microsoft के ट्रेडमार्क या लोगो का अधिकृत उपयोग
के अधीन है और उसका पालन करना आवश्यक है
[Microsoft के ट्रेडमार्क और ब्रांड दिशानिर्देशों का](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
इस परियोजना के संशोधित संस्करणों में Microsoft ट्रेडमार्क या लोगो का उपयोग भ्रम पैदा नहीं करना चाहिए या Microsoft के प्रायोजन का संकेत नहीं देना चाहिए।
तीसरे पक्ष के ट्रेडमार्क या लोगो का कोई भी उपयोग उन तीसरे पक्षों की नीतियों के अधीन है।

## सहायता प्राप्त करना

यदि आप अटक जाएँ या AI ऐप बनाने के बारे में आपके कोई प्रश्न हों, तो यहाँ शामिल हों:

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

यदि आपको उत्पाद संबंधी प्रतिक्रिया देनी हो या निर्माण के दौरान कोई त्रुटि आए, तो यहाँ जाएँ:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->