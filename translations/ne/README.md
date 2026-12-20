# शून्यदेखि उत्पादनसम्म AI एजेन्टहरू निर्माण

![शून्यदेखि उत्पादनसम्म AI एजेन्टहरू निर्माण](../../translated_images/ne/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 बहुभाषिक समर्थन

#### अनुवादहरू व्यवस्थापन गरिएको [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[अरबी](../ar/README.md) | [बंगाली](../bn/README.md) | [बुल्गेरियाली](../bg/README.md) | [बर्मेली (म्यान्मार)](../my/README.md) | [चिनियाँ (सरलीकृत)](../zh-CN/README.md) | [चिनियाँ (परम्परागत, हङकङ)](../zh-HK/README.md) | [चिनियाँ (परम्परागत, मकाउ)](../zh-MO/README.md) | [चिनियाँ (परम्परागत, ताइवान)](../zh-TW/README.md) | [क्रोएसियाली](../hr/README.md) | [चेक](../cs/README.md) | [डेनिस](../da/README.md) | [डच](../nl/README.md) | [एस्टोनियाली](../et/README.md) | [फिनिस](../fi/README.md) | [फ्रान्सेली](../fr/README.md) | [जर्मन](../de/README.md) | [ग्रीक](../el/README.md) | [हिब्रु](../he/README.md) | [हिन्दी](../hi/README.md) | [हङ्गेरियाली](../hu/README.md) | [इन्डोनेसियाली](../id/README.md) | [इटालियन](../it/README.md) | [जापानी](../ja/README.md) | [कन्नड](../kn/README.md) | [खमेर](../km/README.md) | [कोरियाली](../ko/README.md) | [लिथुआनियाली](../lt/README.md) | [मलय](../ms/README.md) | [मलयालम](../ml/README.md) | [मराठी](../mr/README.md) | [नेपाली](./README.md) | [नाइजेरियाली पिजिन](../pcm/README.md) | [नर्वेजियाली](../no/README.md) | [फारसी (फारसी)](../fa/README.md) | [पोलिस](../pl/README.md) | [पोर्तुगाली (ब्राजिल)](../pt-BR/README.md) | [पोर्तुगाली (पोर्चुगल)](../pt-PT/README.md) | [पञ्जाबी (गुरुमुखी)](../pa/README.md) | [रोमानियाली](../ro/README.md) | [रूसी](../ru/README.md) | [सर्बियाली (सिरिलिक)](../sr/README.md) | [स्लोभाक](../sk/README.md) | [स्लोभेनियाली](../sl/README.md) | [स्पेनी](../es/README.md) | [स्वाहिली](../sw/README.md) | [स्विडिस](../sv/README.md) | [टागालोग (फिलिपिनो)](../tl/README.md) | [तमिल](../ta/README.md) | [तेलुगु](../te/README.md) | [थाई](../th/README.md) | [टर्की](../tr/README.md) | [युक्रेनी](../uk/README.md) | [उर्दू](../ur/README.md) | [भियतनामी](../vi/README.md)

> **स्थानीय रूपमा क्लोन गर्न चाहनुहुन्छ??**
>
> यो रिपोजिटरीमा ५० भन्दा बढी भाषाका अनुवादहरू छन्, जसले डाउनलोडको आकार निकै बढाउँछ। अनुवादबिना क्लोन गर्न sparse checkout प्रयोग गर्नुहोस्:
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
> यसले तपाईंलाई पाठ्यक्रम पूरा गर्न आवश्यक सबै सामग्री धेरै छिटो डाउनलोड गरेर उपलब्ध गराउँछ।
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI एजेन्ट विकास जीवनचक्रका आधारभूत कुरा सिकाउने पाठ्यक्रम

[![GitHub लाइसेन्स](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub योगदानकर्ताहरू](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub समस्याहरू](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub पुल अनुरोधहरू](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR हरू स्वागतयोग्य छन्](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 सुरु गर्दै

यो पाठ्यक्रममा AI एजेन्टहरू निर्माण र डिप्लोय गर्ने आधारभूत कुरा समेटिएका पाठहरू छन्।

हरेक पाठ अघिल्लो पाठमा आधारित छ, त्यसैले सुरुदेखि सुरु गरेर अन्त्यसम्म क्रमशः अघि बढ्न हामी सिफारिस गर्छौँ।

AI एजेन्टसम्बन्धी विषयहरूबारे थप जान्न चाहनुहुन्छ भने, तपाईं यो हेर्न सक्नुहुन्छ [शुरुआतीहरूका लागि AI एजेन्ट पाठ्यक्रम](https://aka.ms/ai-agents-beginners).

### अन्य सिक्नेहरूसँग भेट्नुहोस्, आफ्ना प्रश्नहरूको उत्तर पाउनुहोस्

AI एजेन्ट निर्माण गर्दा अल्झिनुभयो वा कुनै प्रश्न छ भने, हाम्रो समर्पित Discord च्यानलमा सामेल हुनुहोस् [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### तपाईंलाई चाहिने कुराहरू

पाठ 1 र 5 डिजाइन तथा उत्पादनसम्बन्धी निर्णयहरूमा केन्द्रित छन्। अन्य पाठहरूमा चलाउन मिल्ने नमुनाहरू छन्। तपाईं [यो रिपो फोर्क गर्न](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) आफ्नो प्रतिलिपि बनाउन सक्नुहुन्छ।

यो पाठ्यक्रममा हाल निम्न कुराहरू प्रयोग गरिन्छ:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — डिप्लोय गरिएको **GPT-5 शृङ्खलाको** मोडेल (उदाहरणका लागि `gpt-5.1`). **नगर्नुहोस्** सेवानिवृत्त GPT-4o / GPT-4.1 मोडेलहरू प्रयोग गर्नुहोस्।
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — नमुना चलाउनुअघि `az login` मार्फत साइन इन गर्नुहोस्
- **Python 3.12 वा त्यसपछिको संस्करण**

सुरु गर्नुअघि यी सेवाहरूमा पहुँच छ भनी सुनिश्चित गर्नुहोस्।

**मोडेलको जीवनचक्र:** Foundry मोडेलहरू प्रकाशित तालिकाअनुसार सेवानिवृत्त हुन्छन्। 10 डिसेम्बर 2026 सम्म, Microsoft Learn मा `gpt-5-codex` (कोडिङ एजेन्टको मोडेल) सेवानिवृत्त हुने मिति **17 मार्च 2027** र `gpt-5.1` मा **13 जुलाई 2027**; नयाँ GPT-5 र GPT-6 मोडेलहरू सामान्य रूपमा उपलब्ध छन्। धेरैजसो टेक्स्ट-एजेन्ट नमुनाहरूले वातावरणीय चलजस्तो `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` वा `MODEL_DEPLOYMENT`बाट डिप्लोयमेन्टको नाम पढ्छन्; केहीमा यो अनिवार्य हुन्छ भने अन्यमा पूर्वनिर्धारित मान हुन्छ। नयाँ मोडेलमा जान, त्यसलाई डिप्लोय गरेर नमुनाको चल वा सुरक्षित गरिएको एजेन्ट कन्फिगरेसन परिवर्तन गर्नुहोस्। केही manifest ले मोडेल सिधै सेट गर्छन्, जसमा पाठ 8 को `azure.yaml`पनि पर्छ। सुरु गर्नुअघि [मोडेल सेवानिवृत्ति तालिका](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) जाँच गर्नुहोस्। यस पाठ्यक्रममा उल्लेख गरिएको कुनै मोडेल सेवानिवृत्त हुन लाग्दा साप्ताहिक CI जाँचले चेतावनी दिन्छ।

### कन्टेनरमा विकास गर्नुहोस्

यो [devcontainer कन्फिगरेसन](../../.devcontainer/devcontainer.json) ले सार्वजनिक
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` इमेज प्रयोग गर्छ र Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI, तथा Python र Bicep का
VS Code एक्सटेन्सनहरू उपलब्ध गराउँछ। यो GitHub Codespaces मा पनि चल्छ। `3-` उपसर्गले
इमेजको प्रमुख संस्करण निश्चित गर्छ; `3.12` ले Python लाई पाठ्यक्रमको CI मा प्रयोग भएको संस्करणमा निश्चित गर्छ।
कन्टेनर सेटअपका लागि निजी रजिस्ट्री वा Azure मा साइन इन गर्नुपर्दैन।

1. स्थानीय रूपमा विकास गर्न, Docker Desktop (वा Docker-सँग मिल्ने अर्को रनटाइम) र VS Code को **Dev Containers** एक्सटेन्सन स्थापना गर्नुहोस्, अनि Docker सुरु गर्नुहोस्।
2. यो रिपोजिटरी VS Code मा खोल्नुहोस् र **Dev Containers: Reopen in Container** कमाण्ड प्यालेटबाट चलाउनुहोस्, वा रिपोजिटरीका लागि Codespace बनाउनुहोस्।
3. सेटअपले मूल Python आवश्यकताहरू `/home/vscode/.venvs/course`मा स्थापना गर्न पर्खनुहोस्; Python र नयाँ टर्मिनलहरूका लागि यो स्वतः चयन हुन्छ। आफ्नो होस्ट OS मा बनाइएको भर्चुअल वातावरण सक्रिय नगर्नुहोस्।
4. मूल `.env` फाइल [`.env.example`](../../.env.example)बनाउनुहोस्, पहिलेका मानहरू जस्ताको तस्तै राख्नुहोस्, र Microsoft Foundry परियोजना तथा मोडेल सेटिङहरू भर्नुहोस्।
5. कन्टेनर टर्मिनलमा `az login --use-device-code`मार्फत साइन इन गर्नुहोस्। डिप्लोयमेन्टसम्बन्धी पाठहरूका लागि `azd auth login --use-device-code`.

पाठका निर्देशनअनुसार नमुनाहरू चलाउनुहोस्। DevUI का पोर्टहरू **8090-8096**, A2A
सर्भरको पोर्ट **9000**, र ChatKit का पोर्टहरू **3000** तथा **8001** स्वतः फर्वार्ड हुन्छन्।
कन्टेनर सेटअपका बेला कुनै एजेन्ट सुरु गरिँदैन र Azure स्रोतहरू उपलब्ध गराइँदैन।

पाठ 4 मा ब्याकएन्ड, होस्ट गरिएको एजेन्ट र फ्रन्टएन्डका थप निर्भरताहरू छन्। यसको
[सेटअप निर्देशनहरू](./lesson-4-agentdeployment/README.md)पालना गर्नुहोस् र यसको Python कम्पोनेन्टहरूका लागि छुट्टाछुट्टै
भर्चुअल वातावरण प्रयोग गर्नुहोस्, ताकि प्रत्येकले आफ्नै आवश्यकताहरू प्रयोग गरोस्।
फ्रन्टएन्ड डाइरेक्टरीबाट `npm ci`
फ्रन्टएन्ड प्याकेजहरू स्थापना गर्नुहोस्।

डेभ कन्टेनरको Python 3.12 ले पाठ्यक्रमका नमुना र ChatKit चलाउन सक्छ। तर
होस्ट गरिएको रनटाइमका लागि, यसको Python 3.13 Dockerfile वा पाठको `azd` स्रोत
डिप्लोयमेन्ट प्रयोग गर्नुहोस्; दुवैले डेभ कन्टेनरबाट स्वतन्त्र रूपमा रनटाइम चयन गर्छन्।

ब्राउजरमा चल्ने GitHub Codespaces प्रयोग गर्दा, त्यस डाइरेक्टरीबाट फ्रन्टएन्ड सुरु गर्नुहोस्
र यसको फर्वार्ड गरिएको होस्टनामलाई स्पष्ट रूपमा अनुमति दिनुहोस्; यसका लागि चलाउनुहोस्
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

कन्टेनरले पाठ 4 का इमेजहरू बनाउन होस्टको Docker डेमन पहुँच गर्न सक्छ। यसमा
विश्वसनीय रिपोजिटरीहरू मात्र खोल्नुहोस्, किनभने Docker पहुँचले होस्ट डेमनमाथि नियन्त्रण दिन्छ।
तपाईंको होस्टबाट Azure प्रमाणहरू माउन्ट गरिँदैनन्; कन्टेनर फेरि बनाइसकेपछि
पुनः साइन इन गर्नुहोस्। पहिलेका `.env` फाइलहरू कन्टेनर सेटअपले कहिल्यै अधिलेखन गर्दैन।

> **💰 लागत र सफाइ.** व्यावहारिक पाठहरूले वास्तविक Azure स्रोतहरू सिर्जना गर्छन् — Microsoft Foundry
> परियोजना, मोडेल डिप्लोयमेन्ट, भेक्टर स्टोर, र (पाठ 4–6 मा) होस्ट गरिएका एजेन्ट र टुलबक्सहरू।
> यी स्रोतहरू रहुन्जेल लागत लाग्न सक्छ। कुनै पाठ वा पाठ्यक्रम पूरा गरेपछि, अब नचाहिने
> स्रोतहरू मेटाउनुहोस्। सबै कुरा छुट्टै स्रोत
> समूहमा राखेर काम सकिएपछि पूरा समूह मेटाउनु सबैभन्दा सजिलो उपाय हो:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> तपाईं Foundry पोर्टलबाट छुट्टाछुट्टै एजेन्ट, भेक्टर स्टोर र टुलबक्सहरू पनि मेटाउन सक्नुहुन्छ।

> **मोडेलसम्बन्धी टिप्पणी.** यो पाठ्यक्रमका सबै मोडेलहरू सेवा दिन **Microsoft Foundry**. प्रयोग गर्छ। यसले **गर्दैन**
> प्रयोग *GitHub Models*, जुन **30 जुलाई 2026 मा सेवानिवृत्त भयो** — Microsoft Foundry नै
> आधिकारिक स्थानान्तरण मार्ग हो। GitHub Models कल गर्ने पुरानो कोड छ भने, त्यसलाई Foundry को
> मोडेल डिप्लोयमेन्टतर्फ निर्देशित गर्नुहोस्।

यसबाट सुरु गर्नुहोस् [एजेन्टको प्रकार छनोट](./lesson-1-agent-design/README.md#choosing-an-agent-type)
गरेर Foundry prompt र होस्ट गरिएका एजेन्ट, Microsoft Copilot harness को **(पूर्वावलोकन)** मा
Foundry, र Microsoft 365 Copilot एजेन्टहरू तुलना गर्नुहोस्। यस पाठ्यक्रममा Developer Onboarding Agent को
तर्क तपाईंको कोडमै रहन्छ भने Foundry ले यसको उत्पादन होस्टिङ व्यवस्थापन गर्छ।

कोडमा यसको भिन्नता हेर्न [सुरक्षित गरिएको prompt agent र managed harness प्रयोगशाला](./lesson-2-agent-development/saved-agents/README.md)चलाउनुहोस्। पूर्वनिर्धारित prompt agent ले onboarding जाँचसूची फर्काउँछ। harness उदाहरणले यसलाई कुराकानीको कार्यक्षेत्रमा सुरक्षित गर्छ र अर्को पालोमा फेरि पढ्छ। आफ्नै Python प्रक्रिया Foundry बाट चलाउनुपर्ने अवस्थामा [पाठ 4](./lesson-4-agentdeployment/README.md) प्रयोग गर्नुहोस्। मोडेल, उपकरण वा पूर्वावलोकन रनटाइम रोज्नुअघि [Foundry उपलब्धता तालिका](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) जाँच गर्नुहोस्।

## 🗃️ पाठहरू

| **पाठ**         | **विवरण**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [एजेन्ट डिजाइन](./lesson-1-agent-design/README.md)       | हाम्रो “Developer Onboarding” एजेन्ट प्रयोगको परिचय र प्रभावकारी एजेन्टहरू कसरी डिजाइन गर्ने  |
| [एजेन्ट विकास](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework प्रयोग गरेर (MAF)मार्फत नयाँ विकासकर्ताहरूलाई काम सुरु गर्न मद्दत गर्ने विशेषीकृत एजेन्टहरूको समूह निर्माण गर्नुहोस्।       |
| [एजेन्ट मूल्याङ्कन](./lesson-3-agent-evals/README.md)  | Microsoft Foundry प्रयोग गरेर हाम्रा AI एजेन्टहरूले कस्तो काम गरिरहेका छन् र तिनलाई कसरी सुधार्न सकिन्छ भन्ने पत्ता लगाउनुहोस्। |
| [एजेन्ट डिप्लोयमेन्ट](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry का होस्ट गरिएका एजेन्ट र OpenAI ChatKit प्रयोग गरेर AI एजेन्टलाई उत्पादन वातावरणमा कसरी डिप्लोय गर्ने हेर्नुहोस्।       |
| [उत्पादनमा होस्ट गरिएका एजेन्टहरू](./lesson-5-hosted-agents-production/README.md)   | होस्ट गरिएको एजेन्टलाई उद्यम-स्तरको उत्पादनमा लैजानुहोस्: होस्ट गरिएका एजेन्ट बनाम क्षमता होस्टहरू, आफ्नै भण्डारण प्रयोग, मेमोरी र शासन।       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | उपकरणहरू एकपटक परिभाषित गरी केन्द्रीय रूपमा व्यवस्थापन गर्नुहोस्: एउटा toolbox बनाउनुहोस्, एकल MCP endpoint मार्फत agent बाट प्रयोग गर्नुहोस्, र उपकरणहरूलाई सुरक्षित रूपमा संस्करणित गर्नुहोस्।       |
| [बहु-Agent र A2A](./lesson-7-multi-agent-a2a/README.md)   | Agent हरूलाई सञ्जालमा जडित सेवाका रूपमा संयोजन गर्नुहोस्: खुला Agent-to-Agent (A2A) प्रोटोकलमार्फत एउटा agent उपलब्ध गराउनुहोस् र टाढाको agent लाई समकक्षका रूपमा प्रयोग गर्नुहोस्।       |
| [आफ्नै AKS मा होस्ट गरिएका Agent हरू (पूर्वावलोकन)](./lesson-8-hosted-agents-on-aks/README.md)   | तपाईंले सञ्चालन गर्ने Kubernetes cluster मा होस्ट गरिएको agent चलाउनुहोस्: आफ्नै AKS प्रयोग गर्नुहोस्, साझा सञ्चालन मोडेल अपनाउनुहोस्, cluster को पूर्व-जाँच गर्नुहोस् र परिनियोजन प्रक्रिया बुझ्नुहोस्।       |
| [Agent Optimizer (पूर्वावलोकन)](./lesson-9-agent-optimizer/README.md)   | मूल्याङ्कनमा आधारित चक्रमार्फत agent सुधार्नुहोस्: आधाररेखाको स्कोर निकाल्नुहोस्, Agent Optimizer लाई सम्भावित विकल्पहरू प्रस्ताव गर्न दिनुहोस्, त्यसपछि उत्कृष्ट विकल्प समीक्षा गरी लागू गर्नुहोस्।       |
| [रुटिनहरू (पूर्वावलोकन)](./lesson-10-routines/README.md)   | तालिकाअनुसार वा कुनै घटना हुँदा agent चलाउनुहोस्, रनको इतिहास हेर्नुहोस् र टोकन खर्च हुन नदिन रुटिनहरू मेटाउनुहोस्।       |
| [भ्वाइस Agent हरू](./lesson-11-voice-agents/README.md)   | Agent लाई आवाज दिनुहोस्: व्यवस्थापन गरिने भ्वाइस agent बनाउनुहोस्, माइक्रोफोनबिना Python बाट त्यससँग कुरा गर्नुहोस्, र घटना प्रवाह, विलम्बता तथा सुरक्षाबारे जान्नुहोस्।       |
| [उत्पादन अनुगमन](./lesson-12-production-monitoring/README.md)   | लन्चपछि agent सञ्चालन गर्नुहोस्: Application Insights मा trace पठाउनुहोस्, KQL बाट क्वेरी गर्नुहोस् र निरन्तर मूल्याङ्कनमार्फत प्रत्यक्ष ट्राफिकको स्कोर निकाल्नुहोस् (पूर्वावलोकन).       |
| [Agent हरूका लागि/CI/CD](./lesson-13-agent-cicd/README.md)   | Agent हरूको कार्यक्षमता खस्कन नदिनुहोस्: GitHub Actions मा मूल्याङ्कन र smoke test चलाउनुहोस् र परीक्षण गरिएको संस्करणलाई उत्पादनमा प्रवर्द्धन गर्नुहोस्।       |
| [मेमोरी र सीपहरू (पूर्वावलोकन)](./lesson-14-memory-and-skills/README.md)   | संवादहरूभरि agent लाई दीर्घकालीन स्मृति दिनुहोस् र agent हरूसँग जोड्न मिल्ने पुनःप्रयोगयोग्य, संस्करणित सीपहरू प्याकेज गर्नुहोस्।       |


## नमुनाहरूको प्रमाणीकरण

यो [पाठ्यक्रम प्रमाणीकरण कार्यप्रवाह](../../.github/workflows/smoke-test-hosted-agent.yml) pull request, push हुँदा `main`, र हरेक हप्ता चल्छ। साप्ताहिक रनले यस repository बाहिरका परिवर्तनहरू पनि पत्ता लगाउँछ, जसमा निर्भरता, नयाँ azd वा Foundry extension का रिलीजहरू र सरेका कागजातहरू पर्छन्। यी job हरूलाई प्याकेजहरू स्थापना गर्न नेटवर्क पहुँच चाहिन्छ, तर **Azure खाता, model deployment, PAT वा वास्तविक `.env`**.

| जाँच | स्थानीय रूपमा पुनः चलाउनुहोस् |
| --- | --- |
| Python नमुनाको व्यवहार र SDK अनुकूलता | एउटा **अलग भर्चुअल वातावरण** repository को मूल डाइरेक्टरीमा (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, त्यसको runtime सँग मेल खाने), र `lesson-4-agentdeployment/chatkit-server` (3.12)। प्रत्येकमा `python -m pip install -r requirements.txt`, `python -m pip check`चलाउनुहोस्, त्यसपछि `python -m unittest discover -v -s tests`. |
| Dev container | CI ले पूरै `.devcontainer` कन्फिगरेसन, यसका सुविधाहरू र `postCreateCommand`बनाउँछ, त्यसपछि चलाउँछ `python -m pip check` र पाठ्यक्रमको भर्चुअल वातावरणमा root test suite लाई `vscode` का रूपमा चलाउँछ। पुनः चलाउन VS Code वा Codespaces मा dev container फेरि बनाउनुहोस् र त्यसको terminal मा ती जाँचहरू चलाउनुहोस्। Repository contract test हरूमा पनि यसको Python संस्करण पाठ्यक्रमको CI matrix सँग मेल खानुपर्छ। |
| Repository contract हरू | root suite को अंश (`tests/test_repository_contracts.py`)। azd परिभाषाले नभएको entry point, Dockerfile वा project folder जनाएमा, कागजातमा नलेखिएको variable पढेमा वा CI ले नचलाउने test suite भएमा यो असफल हुन्छ। यसले स्रोतहरूमा प्रयोगबाट हटाइएका model, legacy client तथा प्रत्यक्ष identifier वा गोप्य जानकारी पनि खोज्छ। |
| ChatKit frontend | बाट `lesson-4-agentdeployment/chatkit-server/frontend`चलाउनुहोस् `npm ci` र `npm run build` Node.js 22 प्रयोग गरेर। |
| परिनियोजन प्याकेजिङ | CI ले वैकल्पिक registry Bicep compile गर्छ, Lesson 4 को hosted र Lesson 8 को AKS agent Docker image लाई तिनका निश्चित requirements बाट बनाउँछ, र प्रत्येकमा `/readiness` जाँच गर्छ। यसले `azd ai agent doctor --local-only` लाई पहुँचयोग्य नभएको परीक्षण endpoint प्रयोग गरी प्रत्येक `azure.yaml` मा पाठ्यक्रमको (होस्ट गरिएको, व्यवस्थापन गरिएको harness र [AKS मा होस्ट गरिएको](./lesson-8-hosted-agents-on-aks/README.md) हाल)मा चलाउँछ। Pull request ले निश्चित azd र extension संस्करण प्रयोग गर्छ (`.github/azd-extensions.txt`); साप्ताहिक रनले नवीनतम संस्करण पनि स्थापना गर्छ `azd ext install microsoft.foundry`। यसले agent परिनियोजन गर्दैन। |
| कार्यप्रवाहको syntax | CI ले पाठ्यक्रमको workflow र Lesson 13 का deploy तथा evaluation template मा actionlint चलाउँछ। स्थानीय रूपमा चलाउनुहोस् `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| कागजातमा उल्लेख गरिएका azd आदेशहरू | `python .github/scripts/check_azd_docs.py` ले Markdown उदाहरण र GitHub Actions `run:` block जाँच गर्छ र कुनै `azd` आदेश, subcommand वा flag स्थापित CLI मा नभए असफल हुन्छ। यसलाई `.github/azd-extensions.txt`मा सूचीबद्ध extension स्थापना गरेपछि चलाउनुहोस्; यसका लागि sign-in आवश्यक छैन। |
| Model lifecycle | साप्ताहिक रनमा `python .github/scripts/check_model_lifecycle.py` ले स्रोतहरूमा उल्लेख गरिएका सबै model लाई [Learn को अवकाश तालिका](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)सँग तुलना गर्छ। अवकाश हुनुभन्दा १८० दिनअघि चेतावनी दिन्छ र ६० दिनअघि असफल हुन्छ। |
| कागजात र syntax | CI ले ट्र्याक गरिएका Python फाइलहरू compile गर्छ र स्रोत Markdown मा स्थानीय path, anchor तथा सार्वजनिक link जाँच गर्छ। अनुवाद गरिएका सामग्रीहरू सम्पादन गरिँदैनन्। |

**Azure आवश्यक पर्ने कुरा:** स्थानीय जाँचबाट कुनै model तपाईंको क्षेत्रमा उपलब्ध छ कि छैन, कुनै identity ले तपाईंको डेटा पढ्न सक्छ कि सक्दैन, वा agent ले उपयोगी जवाफ दिन्छ कि दिँदैन भन्ने पुष्टि हुँदैन। **पहिल्यै रहेको** deployment को smoke test गर्न, चलाउनुहोस् **Foundry पाठ्यक्रम प्रमाणीकरण → कार्यप्रवाह चलाउनुहोस्** मा `main`छान्नुहोस् `hosted`, `prompt`वा `harness` र सम्बन्धित agent को नाम दिनुहोस्। prompt/harness जाँचले सुरक्षित गरिएको runtime पुष्टि गर्छ, agent-विशिष्ट Responses endpoint मार्फत prompt पठाउँछ, पूरा भएको र खाली नभएको पाठ आवश्यक ठान्छ, अनि त्यसको संवाद हटाउँछ। Hosted जाँचले [Lesson 4 का smoke case](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)प्रयोग गर्छ। यीमध्ये कुनै पनि job ले agent परिनियोजन गर्दैन।

repository variable कन्फिगर गर्नुहोस् `FOUNDRY_PROJECT_ENDPOINT`, र secret हरू `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` तथा `AZURE_SUBSCRIPTION_ID` एउटा [OIDC-federated GitHub identity](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) का लागि **Foundry User** अनुमतिसहित परीक्षण project मा। Model र tool call गर्दा शुल्क लाग्न सक्छ। गुणस्तर मूल्याङ्कनका लागि [Lesson 3](./lesson-3-agent-evals/README.md) प्रयोग गर्नुहोस्; smoke test सफल हुनु गुणस्तरको अंक होइन।

## 🎒 अन्य पाठ्यक्रमहरू

हाम्रो टोलीले अन्य पाठ्यक्रमहरू पनि तयार गर्छ! हेर्नुहोस्:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![सुरुआतीहरूका लागि LangChain4j](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![सुरुआतीहरूका लागि LangChain.js](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![सुरुआतीहरूका लागि LangChain](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agent हरू
[![सुरुआतीहरूका लागि AZD](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि Edge AI](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि MCP](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि AI Agent](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generative AI शृङ्खला
[![सुरुआतीहरूका लागि Generative AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generative AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generative AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generative AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### आधारभूत सिकाइ
[![सुरुआतीहरूका लागि ML](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि Data Science](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि Cybersecurity](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![सुरुआतीहरूका लागि Web Development](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि IoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![सुरुआतीहरूका लागि XR विकास](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot शृङ्खला
[![AI-सहयोगी प्रोग्रामिङका लागि Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C का लागि Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot Adventure](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## योगदान

यस परियोजनामा योगदान र सुझावहरू स्वागत छन्। अधिकांश योगदानका लागि तपाईंले
योगदानकर्ता इजाजतपत्र सम्झौता (CLA) मा सहमत हुनुपर्छ, जसले तपाईंलाई हाम्रो
योगदान प्रयोग गर्ने अधिकार छ र तपाईंले वास्तवमै हामीलाई त्यो अधिकार दिनुभएको छ भन्ने घोषणा गर्छ। विस्तृत जानकारीका लागि हेर्नुहोस् <https://cla.opensource.microsoft.com>.

तपाईंले pull request पेश गर्दा CLA bot ले तपाईंले
CLA उपलब्ध गराउनुपर्ने हो कि होइन स्वतः निर्धारण गरी PR मा उपयुक्त विवरण थप्नेछ (जस्तै, स्थिति जाँच वा टिप्पणी)। bot ले दिएका निर्देशनहरू
पालना गर्नुहोस्। हाम्रो CLA प्रयोग गर्ने सबै repository मा तपाईंले यो काम एकपटक मात्र गर्नुपर्नेछ।

यस परियोजनाले [Microsoft को खुला स्रोत आचार संहिता](https://opensource.microsoft.com/codeofconduct/).
अपनाएको छ। थप जानकारीका लागि [आचार संहितासम्बन्धी प्रायः सोधिने प्रश्नहरू](https://opensource.microsoft.com/codeofconduct/faq/) हेर्नुहोस् वा
सम्पर्क गर्नुहोस् [opencode@microsoft.com](mailto:opencode@microsoft.com) थप प्रश्न वा टिप्पणीका लागि।

## व्यापारचिह्नहरू

यस परियोजनामा परियोजना, उत्पादन वा सेवाका व्यापारचिह्न वा लोगो हुन सक्छन्। Microsoft का व्यापारचिह्न
वा लोगोको अधिकृत प्रयोग Microsoft का
[व्यापारचिह्न तथा ब्रान्डसम्बन्धी निर्देशिका](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
अनुसार हुनुपर्छ। यस परियोजनाका परिमार्जित संस्करणमा Microsoft का व्यापारचिह्न वा लोगो प्रयोग गर्दा भ्रम सिर्जना हुनु वा Microsoft को प्रायोजन रहेको भान पर्नु हुँदैन।
तेस्रो पक्षका व्यापारचिह्न वा लोगोको कुनै पनि प्रयोग ती तेस्रो पक्षका नीतिअनुसार हुनुपर्छ।

## मद्दत प्राप्त गर्नुहोस्

AI एपहरू बनाउँदा अलमलमा पर्नुभयो वा कुनै प्रश्न छन् भने, यहाँ सामेल हुनुहोस्:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

उत्पादनसम्बन्धी प्रतिक्रिया दिन वा निर्माण गर्दा भएका त्रुटिहरू जानकारी गराउन यहाँ जानुहोस्:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->