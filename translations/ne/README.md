# शून्यदेखि उत्पादनसम्म AI एजेन्टहरू निर्माण

![शून्यदेखि उत्पादनसम्म AI एजेन्टहरू निर्माण](../../translated_images/ne/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 बहुभाषिक समर्थन

#### अनुवादहरू व्यवस्थापन गर्ने [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[अरबी](../ar/README.md) | [बङ्गाली](../bn/README.md) | [बुल्गेरियाली](../bg/README.md) | [बर्मेली (म्यानमार)](../my/README.md) | [चिनियाँ (सरलीकृत)](../zh-CN/README.md) | [चिनियाँ (परम्परागत, हङकङ)](../zh-HK/README.md) | [चिनियाँ (परम्परागत, मकाउ)](../zh-MO/README.md) | [चिनियाँ (परम्परागत, ताइवान)](../zh-TW/README.md) | [क्रोएसियाली](../hr/README.md) | [चेक](../cs/README.md) | [डेनिस](../da/README.md) | [डच](../nl/README.md) | [एस्टोनियाली](../et/README.md) | [फिनिस](../fi/README.md) | [फ्रान्सेली](../fr/README.md) | [जर्मन](../de/README.md) | [ग्रीक](../el/README.md) | [हिब्रु](../he/README.md) | [हिन्दी](../hi/README.md) | [हङ्गेरियाली](../hu/README.md) | [इन्डोनेसियाली](../id/README.md) | [इटालियन](../it/README.md) | [जापानी](../ja/README.md) | [कन्नड](../kn/README.md) | [खमेर](../km/README.md) | [कोरियाली](../ko/README.md) | [लिथुआनियाली](../lt/README.md) | [मले](../ms/README.md) | [मलयालम](../ml/README.md) | [मराठी](../mr/README.md) | [नेपाली](./README.md) | [नाइजेरियन पिजिन](../pcm/README.md) | [नर्वेजियाली](../no/README.md) | [फारसी (फारसी)](../fa/README.md) | [पोलिस](../pl/README.md) | [पोर्चुगिज (ब्राजिल)](../pt-BR/README.md) | [पोर्चुगिज (पोर्चुगल)](../pt-PT/README.md) | [पञ्जाबी (गुरमुखी)](../pa/README.md) | [रोमानियाली](../ro/README.md) | [रुसी](../ru/README.md) | [सर्बियाली (सिरिलिक)](../sr/README.md) | [स्लोभाक](../sk/README.md) | [स्लोभेनियाली](../sl/README.md) | [स्पेनी](../es/README.md) | [स्वाहिली](../sw/README.md) | [स्विडिस](../sv/README.md) | [टागालोग (फिलिपिनो)](../tl/README.md) | [तमिल](../ta/README.md) | [तेलुगु](../te/README.md) | [थाई](../th/README.md) | [टर्किस](../tr/README.md) | [युक्रेनी](../uk/README.md) | [उर्दू](../ur/README.md) | [भियतनामी](../vi/README.md)

> **स्थानीय रूपमा क्लोन गर्न चाहनुहुन्छ??**
>
> यस रिपोजिटरीमा ५० भन्दा बढी भाषाका अनुवादहरू छन्, जसले डाउनलोडको आकार उल्लेखनीय रूपमा बढाउँछ। अनुवादहरूबिना क्लोन गर्न, sparse checkout प्रयोग गर्नुहोस्:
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
> यसले तपाईंलाई धेरै छिटो डाउनलोडमै पाठ्यक्रम पूरा गर्न आवश्यक पर्ने सबै सामग्री दिन्छ।
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI एजेन्ट विकास जीवनचक्रका आधारभूत कुराहरू सिकाउने पाठ्यक्रम

[![GitHub लाइसेन्स](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![GitHub योगदानकर्ताहरू](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub समस्याहरू](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub पुल अनुरोधहरू](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![पुल अनुरोधहरू स्वागतयोग्य छन्](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 सुरु गर्दै

यस पाठ्यक्रममा AI एजेन्टहरू निर्माण र डिप्लोय गर्ने आधारभूत कुराहरू समेटिएका पाठहरू छन्।

प्रत्येक पाठ अघिल्लो पाठमा आधारित छ, त्यसैले सुरुदेखि सुरु गरेर अन्त्यसम्म क्रमशः अघि बढ्न हामी सुझाव दिन्छौँ।

यदि तपाईं AI एजेन्टसम्बन्धी विषयहरूबारे थप जान्न चाहनुहुन्छ भने, तपाईं हेर्न सक्नुहुन्छ [शुरुआतीहरूका लागि AI Agents पाठ्यक्रम](https://aka.ms/ai-agents-beginners).

### अन्य शिक्षार्थीहरूलाई भेट्नुहोस् र आफ्ना प्रश्नहरूको जवाफ पाउनुहोस्

यदि तपाईंलाई कठिनाइ भयो वा AI एजेन्टहरू निर्माण गर्नेबारे कुनै प्रश्न छ भने, यहाँको हाम्रो विशेष Discord च्यानलमा सहभागी हुनुहोस् [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### तपाईंलाई आवश्यक पर्ने कुराहरू

प्रत्येक पाठमा स्थानीय रूपमा चलाउन सकिने आफ्नै कोड नमुना छ। तपाईं [यो रिपो फोर्क गरेर](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) आफ्नै प्रति बनाउन सक्नुहुन्छ।

यो पाठ्यक्रममा हाल निम्न कुराहरू प्रयोग हुन्छन्:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — डिप्लोय गरिएको **GPT-5 श्रृंखला** मोडेल (उदाहरणका लागि `gpt-5.1`)। **नगर्नुहोस्** अप्रचलित GPT-4o / GPT-4.1 मोडेलहरू प्रयोग गर्नुहोस्।
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — चलाउनुअघि यसमा साइन इन गर्नुहोस् `az login` कुनै पनि नमुना चलाउनु अघि
- **Python 3.12 वा सोभन्दा पछिल्लो संस्करण**

सुरु गर्नुअघि यी सेवाहरूमा पहुँच छ भन्ने सुनिश्चित गर्नुहोस्।

> **💰 लागत र सफाइ.** व्यावहारिक पाठहरूले वास्तविक Azure स्रोतहरू सिर्जना गर्छन् — Microsoft Foundry
> प्रोजेक्ट, एउटा मोडेल डिप्लोयमेन्ट, एउटा भेक्टर स्टोर, र (पाठ ४–६ मा) होस्ट गरिएका एजेन्टहरू र टुलबक्सहरू।
> यी स्रोतहरू रहँदासम्म लागत लाग्न सक्छ। पाठ — वा पाठ्यक्रम — पूरा गरेपछि,
> आवश्यक नपर्ने स्रोतहरू मेटाउनुहोस्। सबै कुरा एउटै समर्पित स्रोत
> समूहमा राखेर काम सकिएपछि पूरै समूह मेटाउनु सबैभन्दा सजिलो तरिका हो:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> तपाईं Foundry पोर्टलबाट व्यक्तिगत एजेन्टहरू, भेक्टर स्टोरहरू र टुलबक्सहरू पनि मेटाउन सक्नुहुन्छ।

> **मोडेलहरूबारे टिप्पणी.** यस पाठ्यक्रमका सबै मोडेलहरू उपलब्ध गराउन **Microsoft Foundry**. प्रयोग हुन्छ। यसले **गर्दैन**
> प्रयोग *GitHub Models*, जुन २०२६ जुलाई ३० मा बन्द हुँदैछ **२०२६ जुलाई ३०** — Microsoft Foundry नै
> आधिकारिक स्थानान्तरण मार्ग हो। GitHub Models कल गर्ने पुरानो कोड छ भने, त्यसलाई Foundry को
> मोडेल डिप्लोयमेन्टमा निर्देशित गर्नुहोस्।

मोडेल होस्टिङ र सेवासम्बन्धी थप विकल्पहरू चाँडै उपलब्ध हुनेछन्। 

## 🗃️ पाठहरू

| **पाठ**         | **विवरण**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [एजेन्ट डिजाइन](./lesson-1-agent-design/README.md)       | हाम्रो «डेभलपर अनबोर्डिङ» एजेन्ट प्रयोगको परिचय र प्रभावकारी एजेन्टहरू कसरी डिजाइन गर्ने भन्नेबारे  |
| [एजेन्ट विकास](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework प्रयोग गरेर (MAF), नयाँ डेभलपरहरूलाई अनबोर्ड हुन मद्दत गर्ने विशेषीकृत एजेन्टहरूको समूह निर्माण गर्नुहोस्।       |
| [एजेन्ट मूल्याङ्कन](./lesson-3-agent-evals/README.md)  | Microsoft Foundry प्रयोग गरेर, हाम्रा AI एजेन्टहरूले कस्तो प्रदर्शन गरिरहेका छन् र तिनलाई कसरी सुधार्ने भन्ने पत्ता लगाउनुहोस्। |
| [एजेन्ट डिप्लोयमेन्ट](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry का होस्ट गरिएका एजेन्टहरू र OpenAI ChatKit प्रयोग गरेर, AI एजेन्टलाई उत्पादनमा कसरी डिप्लोय गर्ने हेर्नुहोस्।       |
| [उत्पादनका लागि होस्ट गरिएका एजेन्टहरू](./lesson-5-hosted-agents-production/README.md)   | होस्ट गरिएको एजेन्टलाई संस्थागत उत्पादन परिवेशमा लैजानुहोस्: होस्ट गरिएका एजेन्टहरू बनाम क्षमता होस्टहरू, आफ्नै भण्डारण ल्याउनुहोस्, मेमोरी र गभर्नेन्स।       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | टुलहरू एकपटक परिभाषित गरी केन्द्रीय रूपमा व्यवस्थापन गर्नुहोस्: टुलबक्स निर्माण गर्नुहोस्, एउटा MCP एन्डपोइन्टमार्फत एजेन्टबाट प्रयोग गर्नुहोस्, र टुलहरूको संस्करण सुरक्षित रूपमा व्यवस्थापन गर्नुहोस्।       |
| [बहु-एजेन्ट र A2A](./lesson-7-multi-agent-a2a/README.md)   | एजेन्टहरूलाई सञ्जालमा जोडिएका सेवाका रूपमा संयोजन गर्नुहोस्: खुला Agent-to-Agent मार्फत एजेन्ट उपलब्ध गराउनुहोस् (A2A) प्रोटोकल, र टाढाको एजेन्टलाई समकक्षका रूपमा प्रयोग गर्नुहोस्।       |


## 🎒 अन्य पाठ्यक्रमहरू

हाम्रो टोलीले अन्य पाठ्यक्रमहरू पनि तयार गर्छ! हेर्नुहोस्:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![शुरुआतीहरूका लागि LangChain4j](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![शुरुआतीहरूका लागि LangChain.js](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![शुरुआतीहरूका लागि LangChain](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / एजेन्टहरू
[![शुरुआतीहरूका लागि AZD](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआतीहरूका लागि Edge AI](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआतीहरूका लागि MCP](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआतीहरूका लागि AI एजेन्टहरू](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### जेनेरेटिभ AI शृङ्खला
[![शुरुआतीहरूका लागि जेनेरेटिभ AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![जेनेरेटिभ AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![जेनेरेटिभ AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![जेनेरेटिभ AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### आधारभूत सिकाइ
[![शुरुआतीहरूका लागि ML](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआतीहरूका लागि डेटा विज्ञान](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआतीहरूका लागि AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआतीहरूका लागि साइबर सुरक्षा](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![शुरुआतीहरूका लागि वेब विकास](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआतीहरूका लागि IoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![शुरुआतीहरूका लागि XR विकास](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot शृङ्खला
[![AI जोडी-प्रोग्रामिङका लागि Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C का लागि Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot साहसिक यात्रा](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## योगदान

यस परियोजनामा योगदान र सुझावहरू स्वागत गरिन्छ। अधिकांश योगदानका लागि तपाईंले एउटा
योगदानकर्ता लाइसेन्स सम्झौता (CLA) मा सहमति जनाउनुपर्छ, जसमा तपाईंलाई आफ्नो योगदान प्रयोग गर्ने अधिकार छ र तपाईंले हामीलाई वास्तवमै त्यो अधिकार प्रदान गर्नुहुन्छ भन्ने घोषणा गरिन्छ। विस्तृत जानकारीका लागि हेर्नुहोस्
तपाईंको योगदान प्रयोग गर्ने अधिकार। विस्तृत जानकारीका लागि यहाँ जानुहोस् <https://cla.opensource.microsoft.com>.

पुल अनुरोध पेस गर्दा, तपाईंले उपलब्ध गराउनुपर्ने
CLA छ कि छैन CLA बटले स्वतः निर्धारण गर्छ र पुल अनुरोधलाई उचित रूपमा चिन्हित गर्छ (जस्तै, स्थिति जाँच, टिप्पणी)। बटले दिएका निर्देशनहरू पालना गर्नुहोस्
। हाम्रो CLA प्रयोग गर्ने सबै रिपोमा यो प्रक्रिया एकपटक मात्र पूरा गर्नुपर्नेछ।

यस परियोजनाले अपनाएको छ [Microsoft खुला स्रोत आचार संहिता](https://opensource.microsoft.com/codeofconduct/).
थप जानकारीका लागि हेर्नुहोस् [आचार संहिता FAQ](https://opensource.microsoft.com/codeofconduct/faq/) वा
सम्पर्क गर्नुहोस् [opencode@microsoft.com](mailto:opencode@microsoft.com) थप प्रश्न वा टिप्पणी भएमा।

## ट्रेडमार्कहरू

यस परियोजनामा परियोजना, उत्पादन वा सेवाका ट्रेडमार्क वा लोगोहरू हुन सक्छन्। Microsoft का ट्रेडमार्कहरू वा लोगोहरूको अधिकृत प्रयोग
ट्रेडमार्क वा लोगोहरू Microsoft का नियमअनुसार हुनुपर्छ र पालना गर्नैपर्छ
[Microsoft को ट्रेडमार्क तथा ब्रान्ड दिशानिर्देशहरू](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
यस परियोजनाका परिमार्जित संस्करणहरूमा Microsoft का ट्रेडमार्क वा लोगोको प्रयोगले भ्रम सिर्जना गर्नु वा Microsoft को प्रायोजन रहेको संकेत गर्नु हुँदैन।
तेस्रो पक्षका ट्रेडमार्क वा लोगोको कुनै पनि प्रयोग ती तेस्रो पक्षका नीतिहरूको अधीनमा हुन्छ।

## सहायता प्राप्त गर्नुहोस्

AI एपहरू निर्माण गर्दा कुनै समस्या परेमा वा कुनै प्रश्न भएमा, यहाँ सामेल हुनुहोस्:

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

उत्पादनसम्बन्धी प्रतिक्रिया दिन वा निर्माण गर्दा भएका त्रुटिहरू रिपोर्ट गर्न यहाँ जानुहोस्:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->