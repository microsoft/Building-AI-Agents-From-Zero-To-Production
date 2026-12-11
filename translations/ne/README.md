# शून्यदेखि उत्पादनसम्म AI एजेन्टहरू निर्माण

![शून्यदेखि उत्पादनसम्म AI एजेन्टहरू निर्माण](../../translated_images/ne/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 बहुभाषिक समर्थन

#### अनुवादहरू यहाँबाट व्यवस्थापन गरिएका छन् [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[अरबी](../ar/README.md) | [बंगाली](../bn/README.md) | [बुल्गेरियाली](../bg/README.md) | [बर्मेली (म्यान्मार)](../my/README.md) | [चिनियाँ (सरलीकृत)](../zh-CN/README.md) | [चिनियाँ (परम्परागत, हङकङ)](../zh-HK/README.md) | [चिनियाँ (परम्परागत, मकाउ)](../zh-MO/README.md) | [चिनियाँ (परम्परागत, ताइवान)](../zh-TW/README.md) | [क्रोएसियाली](../hr/README.md) | [चेक](../cs/README.md) | [डेनिस](../da/README.md) | [डच](../nl/README.md) | [इस्टोनियाली](../et/README.md) | [फिनिस](../fi/README.md) | [फ्रान्सेली](../fr/README.md) | [जर्मन](../de/README.md) | [ग्रीक](../el/README.md) | [हिब्रु](../he/README.md) | [हिन्दी](../hi/README.md) | [हङ्गेरियाली](../hu/README.md) | [इन्डोनेसियाली](../id/README.md) | [इटालियन](../it/README.md) | [जापानी](../ja/README.md) | [कन्नड](../kn/README.md) | [खमेर](../km/README.md) | [कोरियाली](../ko/README.md) | [लिथुआनियाली](../lt/README.md) | [मलय](../ms/README.md) | [मलयालम](../ml/README.md) | [मराठी](../mr/README.md) | [नेपाली](./README.md) | [नाइजेरियन पिजिन](../pcm/README.md) | [नर्वेजियाली](../no/README.md) | [फारसी (फारसी)](../fa/README.md) | [पोलिस](../pl/README.md) | [पोर्चुगाली (ब्राजिल)](../pt-BR/README.md) | [पोर्चुगाली (पोर्चुगल)](../pt-PT/README.md) | [पञ्जाबी (गुरमुखी)](../pa/README.md) | [रोमानियाली](../ro/README.md) | [रुसी](../ru/README.md) | [सर्बियाली (सिरिलिक)](../sr/README.md) | [स्लोभाक](../sk/README.md) | [स्लोभेनियाली](../sl/README.md) | [स्पेनी](../es/README.md) | [स्वाहिली](../sw/README.md) | [स्विडिस](../sv/README.md) | [टागालोग (फिलिपिनो)](../tl/README.md) | [तमिल](../ta/README.md) | [तेलुगु](../te/README.md) | [थाई](../th/README.md) | [टर्किस](../tr/README.md) | [युक्रेनी](../uk/README.md) | [उर्दू](../ur/README.md) | [भियतनामी](../vi/README.md)

> **स्थानीय रूपमा क्लोन गर्न चाहनुहुन्छ??**
>
> यस रिपोजिटरीमा ५० भन्दा बढी भाषाका अनुवादहरू छन्, जसले डाउनलोडको आकार निकै बढाउँछ। अनुवादहरूबिना क्लोन गर्न sparse checkout प्रयोग गर्नुहोस्:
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
> यसले तपाईंलाई पाठ्यक्रम पूरा गर्न आवश्यक सबै कुरा दिन्छ र डाउनलोड निकै छिटो हुन्छ।
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI एजेन्ट विकास जीवनचक्रका आधारभूत कुरा सिकाउने पाठ्यक्रम

[![GitHub इजाजतपत्र](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub योगदानकर्ताहरू](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub समस्याहरू](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub पुल अनुरोधहरू](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![पुल अनुरोधहरू स्वागतयोग्य छन्](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 सुरु गर्दै

यस पाठ्यक्रममा AI एजेन्टहरू निर्माण र परिनियोजनका आधारभूत कुराहरू समेट्ने पाठहरू छन्।

हरेक पाठ अघिल्लो पाठमा आधारित हुन्छ, त्यसैले सुरुदेखि सुरु गरेर अन्त्यसम्म क्रमशः अघि बढ्न हामी सुझाव दिन्छौँ।

AI एजेन्टसम्बन्धी विषयहरूबारे थप जान्न चाहनुहुन्छ भने, तपाईं हेर्न सक्नुहुन्छ [शुरुआतीहरूका लागि AI एजेन्ट पाठ्यक्रम](https://aka.ms/ai-agents-beginners).

### अन्य शिक्षार्थीहरूलाई भेट्नुहोस् र आफ्ना प्रश्नहरूको उत्तर पाउनुहोस्

AI एजेन्ट निर्माण गर्दा अलमलमा पर्नुभयो वा कुनै प्रश्न छ भने, यहाँको हाम्रो विशेष Discord च्यानलमा सामेल हुनुहोस् [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### तपाईंलाई के चाहिन्छ

पाठ १ र ५ मा डिजाइन तथा उत्पादनसम्बन्धी निर्णयहरूमा ध्यान दिइन्छ। अन्य पाठहरूमा चलाउन मिल्ने नमुनाहरू समावेश छन्। तपाईं [यो रिपोजिटरी फोर्क गरेर](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) आफ्नै प्रतिलिपि बनाउन सक्नुहुन्छ।

हाल यो पाठ्यक्रममा निम्न कुराहरू प्रयोग गरिन्छ:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — परिनियोजित भएको परियोजना **GPT-5 शृङ्खला** मोडेल (उदाहरणका लागि `gpt-5.1`). प्रयोग **नगर्नुहोस्** सेवानिवृत्त GPT-4o र GPT-4.1 मोडेलहरू / ।
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — नमुना चलाउनुअघि `az login` मार्फत साइन इन गर्नुहोस्
- **Python 3.12 वा सोभन्दा पछिल्लो संस्करण**

सुरु गर्नुअघि यी सेवाहरूमा पहुँच छ भनी सुनिश्चित गर्नुहोस्।

**मोडेलको जीवनचक्र:** Foundry मोडेलहरू प्रकाशित तालिकाअनुसार सेवानिवृत्त हुन्छन्। १० डिसेम्बर २०२६ सम्ममा, Microsoft Learn मा निम्न कुरा उल्लेख छ `gpt-5-codex` (कोडिङ एजेन्टको मोडेल) सेवानिवृत्त हुँदैछ **१७ मार्च २०२७ मा** र `gpt-5.1` मा **१३ जुलाई २०२७**; नयाँ GPT-5 र GPT-6 मोडेलहरू सामान्य रूपमा उपलब्ध छन्। धेरैजसो टेक्स्ट-एजेन्ट नमुनाहरूले परिनियोजनको नाम वातावरणीय चलबाट पढ्छन्, जस्तै `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` वा `MODEL_DEPLOYMENT`; केही नमुनालाई यो अनिवार्य हुन्छ भने अरूमा पूर्वनिर्धारित मान दिइएको हुन्छ। नयाँ मोडेलमा जान, त्यसलाई परिनियोजन गरेर नमुनाको चल वा सुरक्षित गरिएको एजेन्ट कन्फिगरेसन परिवर्तन गर्नुहोस्। केही म्यानिफेस्टले मोडेल सिधै सेट गर्छन्, जस्तै पाठ ८ को `azure.yaml`। सुरु गर्नुअघि [मोडेल सेवानिवृत्ति तालिका](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) हेर्नुहोस्। यो पाठ्यक्रममा उल्लेख गरिएको कुनै मोडेल सेवानिवृत्त हुन लागेमा साप्ताहिक CI जाँचले चेतावनी दिन्छ।

### कन्टेनरमा विकास गर्नुहोस्

यो [devcontainer कन्फिगरेसनले](../../.devcontainer/devcontainer.json) Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI, साथै Python र Bicep का
VS Code एक्स्टेन्सनहरू उपलब्ध गराउँछ। यो GitHub Codespaces मा पनि काम गर्छ।

1. स्थानीय रूपमा विकास गर्न Docker Desktop (वा Docker सँग मिल्ने अर्को रनटाइम) र VS Code को **Dev Containers** एक्स्टेन्सन स्थापना गर्नुहोस्, त्यसपछि Docker सुरु गर्नुहोस्।
2. यो रिपोजिटरी VS Code मा खोल्नुहोस् र चलाउनुहोस् **Dev Containers: Reopen in Container** कमाण्ड प्यालेटबाट, वा यो रिपोजिटरीका लागि Codespace सिर्जना गर्नुहोस्।
3. सेटअप पूरा भएपछि Python र नयाँ टर्मिनलहरूका लागि स्वतः चयन हुने `/home/vscode/.venvs/course`मा रुट Python आवश्यकताहरू स्थापना हुन्छन्। आफ्नो होस्ट OS मा बनाइएको भर्चुअल वातावरण सक्रिय नगर्नुहोस्।
4. रुट `.env` बाट [`.env.example`](../../.env.example)फाइल सिर्जना गर्नुहोस्, पहिलेदेखिका मानहरू जोगाउँदै Microsoft Foundry परियोजना र मोडेल सेटिङहरू भर्नुहोस्।
5. कन्टेनर टर्मिनलमा `az login --use-device-code`मार्फत साइन इन गर्नुहोस्। परिनियोजनसम्बन्धी पाठहरूका लागि `azd auth login --use-device-code`.

पाठका निर्देशनहरू पालना गरेर नमुनाहरू चलाउनुहोस्। DevUI पोर्टहरू **8090-8096**, A2A
सर्भर पोर्ट **9000**, र ChatKit पोर्टहरू **3000** र **8001** स्वतः फर्वार्ड हुन्छन्।
कन्टेनर सेटअपका बेला कुनै एजेन्ट सुरु गरिँदैन र Azure स्रोतहरू पनि उपलब्ध गराइँदैनन्।

पाठ ४ मा थप ब्याकएन्ड, होस्ट गरिएका एजेन्ट र फ्रन्टएन्ड निर्भरताहरू छन्। यसको
[सेटअप निर्देशनहरू](./lesson-4-agentdeployment/README.md)पालना गर्नुहोस्, र प्रत्येक Python कम्पोनेन्टले आफ्नै आवश्यकताहरू प्रयोग गर्न छुट्टाछुट्टै
भर्चुअल वातावरणहरू प्रयोग गर्नुहोस्।
फ्रन्टएन्ड प्याकेजहरू स्थापना गर्न `npm ci`
यसको फ्रन्टएन्ड डाइरेक्टरीबाट चलाउनुहोस्।

डेभ कन्टेनरको Python 3.12 ले पाठ्यक्रमका नमुना र ChatKit चलाउन सक्छ। तर
होस्ट गरिएको रनटाइमका लागि यसको Python 3.13 Dockerfile वा पाठको `azd` सोर्स
परिनियोजन प्रयोग गर्नुहोस्; दुवैले डेभ कन्टेनरभन्दा स्वतन्त्र रूपमा रनटाइम चयन गर्छन्।

ब्राउजरमा चल्ने GitHub Codespaces प्रयोग गर्दा, फ्रन्टएन्डलाई त्यस डाइरेक्टरीबाट
यसरी चलाएर फर्वार्ड गरिएको होस्टनामलाई स्पष्ट रूपमा अनुमति दिनुहोस्
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

कन्टेनरले पाठ ४ का इमेजहरू बनाउन होस्टको Docker डेमनमा पहुँच गर्न सक्छ। यसलाई
विश्वसनीय रिपोजिटरीहरू मात्र खोल्नुहोस्, किनकि Docker पहुँचले होस्ट डेमनमाथि नियन्त्रण दिन्छ।
तपाईंको होस्टबाट Azure प्रमाणहरू माउन्ट गरिँदैनन्; कन्टेनर फेरि निर्माण गरेपछि
फाइलहरूमा साइन इन गर्नुहोस्। पहिलेदेखिका `.env` फाइलहरू कन्टेनर सेटअपले कहिल्यै अधिलेखन गर्दैन।

> **💰 लागत र सफाइ.** व्यावहारिक पाठहरूले वास्तविक Azure स्रोतहरू सिर्जना गर्छन् — Microsoft Foundry
> परियोजना, मोडेल परिनियोजन, भेक्टर स्टोर, र (पाठ ४–६ मा) होस्ट गरिएका एजेन्ट र टुलबक्सहरू।
> यी स्रोतहरू कायम रहुन्जेल लागत लाग्न सक्छ। कुनै पाठ — वा पाठ्यक्रम — सकिएपछि, तपाईंलाई नचाहिने
> स्रोतहरू मेटाउनुहोस्। सबै कुरा छुट्टै स्रोत
> समूहमा राखेर काम सकिएपछि पूरा समूह मेटाउनु सबैभन्दा सजिलो उपाय हो:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> तपाईं Foundry पोर्टलबाट व्यक्तिगत एजेन्ट, भेक्टर स्टोर र टुलबक्सहरू पनि मेटाउन सक्नुहुन्छ।

> **मोडेलहरूबारे टिप्पणी.** यो पाठ्यक्रमका सबै मोडेलहरू सेवा गर्न **Microsoft Foundry प्रयोग गर्छ**. । यसले **प्रयोग गर्दैन**
> GitHub Models *प्रयोग*, जुन सेवानिवृत्त भयो **३० जुलाई २०२६ मा** — Microsoft Foundry नै
> आधिकारिक स्थानान्तरण मार्ग हो। GitHub Models बोलाउने पुरानो कोड छ भने, त्यसलाई Foundry को
> मोडेल परिनियोजनतर्फ लक्षित गर्नुहोस्।

बाट सुरु गर्नुहोस् [एजेन्टको प्रकार छनोट](./lesson-1-agent-design/README.md#choosing-an-agent-type)
गरेर Foundry का prompt र hosted एजेन्ट, Microsoft Copilot harness **(पूर्वावलोकन)** Foundry मा
र Microsoft 365 Copilot एजेन्टहरू तुलना गर्नुहोस्। पाठ्यक्रमले Developer Onboarding Agent को
तर्क तपाईंको कोडमै राख्छ, जबकि Foundry ले यसको उत्पादन होस्टिङ व्यवस्थापन गर्छ।

कोडमा फरक हेर्न [सुरक्षित गरिएको prompt agent र managed harness प्रयोगशाला](./lesson-2-agent-development/saved-agents/README.md)चलाउनुहोस्। पूर्वनिर्धारित prompt agent ले अनबोर्डिङ जाँचसूची दिन्छ। harness उदाहरणले यसलाई कुराकानी कार्यक्षेत्रमा सुरक्षित गर्छ र अर्को चरणमा फेरि पढ्छ। तपाईंलाई Foundry बाट आफ्नै Python प्रक्रिया चलाउनुपर्ने भए [पाठ ४](./lesson-4-agentdeployment/README.md) प्रयोग गर्नुहोस्। मोडेल, उपकरण वा पूर्वावलोकन रनटाइम छनोट गर्नुअघि [Foundry उपलब्धता तालिका](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) हेर्नुहोस्।

## 🗃️ पाठहरू

| **पाठ**         | **विवरण**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [एजेन्ट डिजाइन](./lesson-1-agent-design/README.md)       | हाम्रो “Developer Onboarding” एजेन्ट प्रयोगको अवस्थाबारे परिचय र प्रभावकारी एजेन्टहरू कसरी डिजाइन गर्ने भन्ने जानकारी  |
| [एजेन्ट विकास](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework प्रयोग गरेर (MAF)मार्फत नयाँ विकासकर्ताहरूलाई अनबोर्ड गर्न सहयोग गर्ने विशेषीकृत एजेन्टहरूको समूह बनाउनुहोस्।       |
| [एजेन्ट मूल्याङ्कन](./lesson-3-agent-evals/README.md)  | Microsoft Foundry प्रयोग गरेर हाम्रा AI एजेन्टहरूले कस्तो प्रदर्शन गरिरहेका छन् र तिनलाई कसरी सुधार्ने भन्ने पत्ता लगाउनुहोस्। |
| [एजेन्ट परिनियोजन](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry का होस्ट गरिएका एजेन्ट र OpenAI ChatKit प्रयोग गरेर AI एजेन्टलाई उत्पादनमा कसरी परिनियोजन गर्ने हेर्नुहोस्।       |
| [उत्पादनका लागि होस्ट गरिएका एजेन्ट](./lesson-5-hosted-agents-production/README.md)   | होस्ट गरिएको एजेन्टलाई उद्यम-स्तरको उत्पादनमा लैजानुहोस्: होस्ट गरिएका एजेन्ट र क्षमता होस्टहरू, आफ्नै भण्डारण प्रयोग गर्ने, मेमोरी र शासन।       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | उपकरणहरू एकपटक परिभाषित गरी केन्द्रबाट व्यवस्थापन गर्नुहोस्: टुलबक्स बनाउनुहोस्, एउटा MCP endpoint मार्फत एजेन्टमा प्रयोग गर्नुहोस्, र उपकरणहरू सुरक्षित रूपमा संस्करणबद्ध गर्नुहोस्।       |
| [बहु-एजेन्ट र A2A](./lesson-7-multi-agent-a2a/README.md)   | एजेन्टहरूलाई नेटवर्क सेवाका रूपमा संयोजन गर्नुहोस्: खुला Agent-to-Agent मार्फत एजेन्ट उपलब्ध गराउनुहोस् (A2A) प्रोटोकल प्रयोग गरेर र टाढाको एजेन्टलाई सहकर्मीका रूपमा प्रयोग गरेर।       |
| [तपाईंको आफ्नै AKS मा होस्ट गरिएका एजेन्टहरू (पूर्वावलोकन)](./lesson-8-hosted-agents-on-aks/README.md)   | तपाईंले सञ्चालन गर्ने Kubernetes क्लस्टरमा होस्ट गरिएको एजेन्ट चलाउनुहोस्: आफ्नै AKS प्रयोग गर्नुहोस्, साझा सञ्चालन मोडेल अपनाउनुहोस्, क्लस्टरको पूर्व-जाँच गर्नुहोस् र डिप्लोयमेन्ट प्रक्रिया हेर्नुहोस्।       |
| [एजेन्ट अप्टिमाइजर (पूर्वावलोकन)](./lesson-9-agent-optimizer/README.md)   | मूल्याङ्कनमा आधारित चक्रद्वारा एजेन्ट सुधार्नुहोस्: आधाररेखाको अङ्क दिनुहोस्, Agent Optimizer लाई सम्भावित विकल्पहरू सुझाउन दिनुहोस्, अनि उत्कृष्ट विकल्प समीक्षा गरी लागू गर्नुहोस्।       |
| [रुटिनहरू (पूर्वावलोकन)](./lesson-10-routines/README.md)   | तालिकाअनुसार वा कुनै घटनाको प्रतिक्रियास्वरूप एजेन्ट चलाउनुहोस्, रन इतिहास हेर्नुहोस् र टोकन खर्च हुन नदिन रुटिनहरू मेटाउनुहोस्।       |
| [आवाज एजेन्टहरू](./lesson-11-voice-agents/README.md)   | एजेन्टलाई आवाज दिनुहोस्: व्यवस्थापित आवाज एजेन्ट सिर्जना गर्नुहोस्, माइक्रोफोनबिना Python बाट त्यससँग कुरा गर्नुहोस्, र घटना प्रवाह, विलम्बता तथा सुरक्षाबारे जान्नुहोस्।       |
| [उत्पादन अनुगमन](./lesson-12-production-monitoring/README.md)   | लन्चपछि एजेन्ट सञ्चालन गर्नुहोस्: Application Insights मा ट्रेस पठाउनुहोस्, KQL प्रयोग गरेर तिनलाई क्वेरी गर्नुहोस् र निरन्तर मूल्याङ्कनद्वारा लाइभ ट्राफिकको अङ्क दिनुहोस् (पूर्वावलोकन).       |
| [CI/एजेन्टहरूका लागि CD](./lesson-13-agent-cicd/README.md)   | एजेन्टहरूमा प्रतिगमन हुन नदिनुहोस्: GitHub Actions मा मूल्याङ्कन र स्मोक परीक्षण चलाउनुहोस् र परीक्षण गरिएको संस्करणलाई उत्पादनमा प्रवर्द्धन गर्नुहोस्।       |
| [मेमोरी र सीपहरू (पूर्वावलोकन)](./lesson-14-memory-and-skills/README.md)   | एजेन्टलाई संवादहरूभरि दीर्घकालीन मेमोरी दिनुहोस् र एजेन्टमा जोड्न सकिने पुनःप्रयोगयोग्य, संस्करणयुक्त सीपहरू प्याकेज गर्नुहोस्।       |


## नमुनाहरू प्रमाणित गर्नुहोस्

यो [पाठ्यक्रम प्रमाणीकरण कार्यप्रवाह](../../.github/workflows/smoke-test-hosted-agent.yml) पुल अनुरोधहरूमा, पुश गर्दा `main`र साप्ताहिक रूपमा चल्छ। साप्ताहिक रनले यस रिपोजिटरीबाहिरका परिवर्तनहरू पनि समात्छ, जसमा निर्भरताहरू, azd वा Foundry एक्सटेन्सनका नयाँ रिलिजहरू र सरेका कागजातहरू पर्छन्। प्याकेजहरू स्थापना गर्न यी कामहरूलाई नेटवर्क पहुँच चाहिन्छ, तर **Azure खाता, मोडेल डिप्लोयमेन्ट, PAT वा वास्तविक `.env`**.

| जाँच | स्थानीय रूपमा पुनः चलाउनुहोस् |
| --- | --- |
| Python नमुनाको व्यवहार र SDK अनुकूलता | एउटा **छुट्टै भर्चुअल वातावरण** रिपोजिटरीको मूल फोल्डरमा (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (यसको रनटाइमसँग मेल खाने 3.13), र `lesson-4-agentdeployment/chatkit-server` (3.12)। प्रत्येकमा चलाउनुहोस् `python -m pip install -r requirements.txt`, `python -m pip check`, त्यसपछि `python -m unittest discover -v -s tests`. |
| रिपोजिटरीका अनुबंधहरू | मूल परीक्षण सुइटको भाग (`tests/test_repository_contracts.py`)। azd परिभाषाले नभएको प्रवेश बिन्दु, Dockerfile वा परियोजना फोल्डर उल्लेख गरेमा, कागजातमा नलेखिएको भेरिएबल पढेमा, वा CI ले नचलाउने परीक्षण सुइट भएमा यो असफल हुन्छ। यसले स्रोतहरूमा पुराना मोडेल, लिगेसी क्लाइन्ट, लाइभ पहिचानकर्ता वा गोप्य जानकारी पनि खोज्छ। |
| ChatKit फ्रन्टएन्ड | बाट `lesson-4-agentdeployment/chatkit-server/frontend`चलाउनुहोस् `npm ci` र `npm run build` Node.js 22 सहित। |
| डिप्लोयमेन्ट प्याकेजिङ | CI ले वैकल्पिक रजिस्ट्री Bicep कम्पाइल गर्छ, पाठ 4 को होस्ट गरिएको र पाठ 8 को AKS एजेन्टका Docker इमेजहरू तिनका पिन गरिएका आवश्यकताबाट बनाउँछ, अनि जाँच गर्छ `/readiness` प्रत्येकमा। यसले चलाउँछ `azd ai agent doctor --local-only` हरेक `azure.yaml` मा पाठ्यक्रममा (होस्ट गरिएको, व्यवस्थापित हार्नेस र [AKS मा होस्ट गरिएको](./lesson-8-hosted-agents-on-aks/README.md) अहिले)। पुल अनुरोधहरूले पिन गरिएका azd र एक्सटेन्सन संस्करणहरू प्रयोग गर्छन् (`.github/azd-extensions.txt`); साप्ताहिक रनले नवीनतम संस्करण पनि स्थापना गर्छ `azd ext install microsoft.foundry`। यसले एजेन्ट डिप्लोय गर्दैन। |
| कार्यप्रवाहको सिन्ट्याक्स | CI ले पाठ्यक्रमको कार्यप्रवाह र पाठ 13 का डिप्लोयमेन्ट तथा मूल्याङ्कन टेम्प्लेटमा actionlint चलाउँछ। स्थानीय रूपमा चलाउनुहोस् `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| कागजातमा उल्लेखित azd आदेशहरू | `python .github/scripts/check_azd_docs.py` ले Markdown उदाहरण र GitHub Actions `run:` ब्लकहरू जाँच्छ, र स्थापित CLI मा नभएको `azd` आदेश, उपआदेश वा फ्ल्याग भएमा असफल हुन्छ। यसलाई `.github/azd-extensions.txt`मा सूचीबद्ध एक्सटेन्सनहरू स्थापना गरेपछि चलाउनुहोस्; साइन इन गर्नु पर्दैन। |
| मोडेल जीवनचक्र | साप्ताहिक रनमा `python .github/scripts/check_model_lifecycle.py` स्रोतहरूमा उल्लेख गरिएका प्रत्येक मोडेलको तुलना गर्छ [Learn को सेवा-समाप्ति तालिकासँग](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)। सेवा-समाप्ति हुनुभन्दा 180 दिनअघि चेतावनी दिन्छ र 60 दिनअघि असफल हुन्छ। |
| कागजात र सिन्ट्याक्स | CI ले ट्र्याक गरिएका Python फाइलहरू कम्पाइल गर्छ र स्रोत Markdown का स्थानीय पथ, एङ्कर तथा सार्वजनिक लिङ्कहरू जाँच्छ। उत्पन्न अनुवादहरू सम्पादन गरिँदैनन्। |

**Azure आवश्यक पर्ने कुरा:** स्थानीय जाँचहरूले तपाईंको क्षेत्रमा मोडेल उपलब्ध छ कि छैन, कुनै पहिचानले तपाईंको डेटा पढ्न सक्छ कि सक्दैन, वा एजेन्टले उपयोगी जवाफ दिन्छ कि दिँदैन भन्ने पुष्टि गर्न सक्दैनन्। कुनै **पहिल्यै रहेको** डिप्लोयमेन्टको स्मोक परीक्षण गर्न चलाउनुहोस् **Foundry पाठ्यक्रम प्रमाणीकरण → कार्यप्रवाह चलाउनुहोस्** मा `main`छान्नुहोस् `hosted`, `prompt`, वा `harness` र सम्बन्धित एजेन्टको नाम दिनुहोस्। प्रम्प्ट/हार्नेस जाँचले सुरक्षित गरिएको रनटाइम प्रमाणित गर्छ, एजेन्टको दायराभित्रको Responses endpoint मार्फत प्रम्प्ट पठाउँछ, गैर-रिक्त र पूरा भएको पाठ आवश्यक ठान्छ, अनि त्यसको संवाद सफा गर्छ। होस्ट गरिएको जाँचले प्रयोग गर्छ [पाठ 4 का स्मोक केसहरू](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)। कुनै पनि कामले एजेन्ट डिप्लोय गर्दैन।

रिपोजिटरी भेरिएबल कन्फिगर गर्नुहोस् `FOUNDRY_PROJECT_ENDPOINT`, र गोप्य मानहरू `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` र `AZURE_SUBSCRIPTION_ID` का लागि [OIDC-सङ्घीयकृत GitHub पहिचान](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) लाई **Foundry User** परीक्षण परियोजनामा पहुँच दिनुहोस्। मोडेल र उपकरण कल गर्दा शुल्क लाग्न सक्छ। प्रयोग गर्नुहोस् [पाठ 3](./lesson-3-agent-evals/README.md) गुणस्तर मूल्याङ्कनका लागि; सफल स्मोक परीक्षण गुणस्तरको अङ्क होइन।

## 🎒 अन्य पाठ्यक्रमहरू

हाम्रो टोलीले अन्य पाठ्यक्रमहरू पनि तयार गर्छ! हेर्नुहोस्:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![सुरुआतीहरूका लागि LangChain4j](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![सुरुआतीहरूका लागि LangChain.js](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![सुरुआतीहरूका लागि LangChain](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / एजेन्टहरू
[![सुरुआतीहरूका लागि AZD](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि Edge AI](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि MCP](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि AI एजेन्टहरू](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### जेनेरेटिभ AI शृङ्खला
[![सुरुआतीहरूका लागि जेनेरेटिभ AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![जेनेरेटिभ AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![जेनेरेटिभ AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![जेनेरेटिभ AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### मुख्य सिकाइ
[![सुरुआतीहरूका लागि ML](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि डेटा साइन्स](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि साइबर सुरक्षा](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![सुरुआतीहरूका लागि वेब विकास](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि IoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि XR विकास](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot शृङ्खला
[![AI-सहयोगी प्रोग्रामिङका लागि Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C का लागि Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot Adventure](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## योगदान

यस परियोजनामा योगदान र सुझावहरू स्वागत गरिन्छ। अधिकांश योगदानका लागि तपाईंले
योगदानकर्ता लाइसेन्स सम्झौता (CLA) मा सहमत हुनुपर्छ, जसले तपाईंलाई अधिकार छ र तपाईंले वास्तवमै हामीलाई अनुमति दिनुहुन्छ भन्ने घोषणा गर्छ
तपाईंको योगदान प्रयोग गर्ने अधिकार। विवरणका लागि यहाँ जानुहोस् <https://cla.opensource.microsoft.com>.

पुल अनुरोध पेश गर्दा, CLA बोटले तपाईंले
CLA दिनुपर्ने हो कि होइन स्वचालित रूपमा निर्धारण गर्छ र PR लाई उपयुक्त रूपमा चिन्ह लगाउँछ (उदाहरणका लागि, स्थिति जाँच वा टिप्पणी)। बोटले दिएको निर्देशनहरू
पालना गर्नुहोस्। हाम्रो CLA प्रयोग गर्ने सबै रिपोजिटरीहरूमा यो प्रक्रिया एक पटक मात्र गर्नुपर्छ।

यस परियोजनाले अपनाएको छ [Microsoft को खुला स्रोत आचारसंहिता](https://opensource.microsoft.com/codeofconduct/).
थप जानकारीका लागि हेर्नुहोस् [आचारसंहितासम्बन्धी प्रायः सोधिने प्रश्नहरू](https://opensource.microsoft.com/codeofconduct/faq/) वा
सम्पर्क गर्नुहोस् [opencode@microsoft.com](mailto:opencode@microsoft.com) थप प्रश्न वा टिप्पणी भएमा।

## ट्रेडमार्कहरू

यस परियोजनामा परियोजना, उत्पादन वा सेवाका ट्रेडमार्क वा लोगो हुन सक्छन्। Microsoft का ट्रेडमार्क वा लोगोको अधिकृत प्रयोग
ले पालना गर्नुपर्छ र त्यसअनुसार हुनुपर्छ
[Microsoft का ट्रेडमार्क तथा ब्रान्डसम्बन्धी निर्देशनहरू](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
यस परियोजनाका परिमार्जित संस्करणहरूमा Microsoft का ट्रेडमार्क वा लोगो प्रयोग गर्दा भ्रम सिर्जना हुनु हुँदैन वा Microsoft को प्रायोजन भएको सङ्केत गर्नु हुँदैन।
तेस्रो पक्षका ट्रेडमार्क वा लोगोको प्रयोग तिनै तेस्रो पक्षका नीतिहरूअनुसार हुन्छ।

## सहायता प्राप्त गर्नुहोस्

यदि तपाईं अल्झिनुभयो वा AI एपहरू बनाउनेबारे कुनै प्रश्न छन् भने, यसमा सहभागी हुनुहोस्:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

उत्पादनबारे प्रतिक्रिया दिन वा निर्माण गर्दा भएका त्रुटिहरू रिपोर्ट गर्न यहाँ जानुहोस्:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->