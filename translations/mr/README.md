# शून्यापासून उत्पादनापर्यंत AI एजंट तयार करणे

![शून्यापासून उत्पादनापर्यंत AI एजंट तयार करणे](../../translated_images/mr/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 बहुभाषिक समर्थन

#### अनुवादांचे व्यवस्थापन [Co-op Translator द्वारे केले जाते](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[अरबी](../ar/README.md) | [बंगाली](../bn/README.md) | [बल्गेरियन](../bg/README.md) | [बर्मी (म्यानमार)](../my/README.md) | [चीनी (सरलीकृत)](../zh-CN/README.md) | [चीनी (पारंपरिक, हाँगकाँग)](../zh-HK/README.md) | [चीनी (पारंपरिक, मकाऊ)](../zh-MO/README.md) | [चीनी (पारंपरिक, तैवान)](../zh-TW/README.md) | [क्रोएशियन](../hr/README.md) | [झेक](../cs/README.md) | [डॅनिश](../da/README.md) | [डच](../nl/README.md) | [एस्टोनियन](../et/README.md) | [फिनिश](../fi/README.md) | [फ्रेंच](../fr/README.md) | [जर्मन](../de/README.md) | [ग्रीक](../el/README.md) | [हिब्रू](../he/README.md) | [हिंदी](../hi/README.md) | [हंगेरियन](../hu/README.md) | [इंडोनेशियन](../id/README.md) | [इटालियन](../it/README.md) | [जपानी](../ja/README.md) | [कन्नड](../kn/README.md) | [ख्मेर](../km/README.md) | [कोरियन](../ko/README.md) | [लिथुआनियन](../lt/README.md) | [मलय](../ms/README.md) | [मल्याळम](../ml/README.md) | [मराठी](./README.md) | [नेपाळी](../ne/README.md) | [नायजेरियन पिजिन](../pcm/README.md) | [नॉर्वेजियन](../no/README.md) | [पर्शियन (फारसी)](../fa/README.md) | [पोलिश](../pl/README.md) | [पोर्तुगीज (ब्राझील)](../pt-BR/README.md) | [पोर्तुगीज (पोर्तुगाल)](../pt-PT/README.md) | [पंजाबी (गुरुमुखी)](../pa/README.md) | [रोमानियन](../ro/README.md) | [रशियन](../ru/README.md) | [सर्बियन (सिरिलिक)](../sr/README.md) | [स्लोव्हाक](../sk/README.md) | [स्लोव्हेनियन](../sl/README.md) | [स्पॅनिश](../es/README.md) | [स्वाहिली](../sw/README.md) | [स्वीडिश](../sv/README.md) | [टागालॉग (फिलिपिनो)](../tl/README.md) | [तमिळ](../ta/README.md) | [तेलुगू](../te/README.md) | [थाई](../th/README.md) | [तुर्की](../tr/README.md) | [युक्रेनियन](../uk/README.md) | [उर्दू](../ur/README.md) | [व्हिएतनामी](../vi/README.md)

> **स्थानिक पातळीवर क्लोन करणे पसंत आहे?**
>
> या रिपॉझिटरीमध्ये ५० हून अधिक भाषांमधील अनुवाद समाविष्ट आहेत, त्यामुळे डाउनलोडचा आकार लक्षणीयरीत्या वाढतो. अनुवादांशिवाय क्लोन करण्यासाठी sparse checkout वापरा:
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
> यामुळे अभ्यासक्रम पूर्ण करण्यासाठी आवश्यक असलेल्या सर्व गोष्टी खूप जलद डाउनलोडसह मिळतात.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI एजंट विकास जीवनचक्राची मूलतत्त्वे शिकवणारा अभ्यासक्रम

[![GitHub परवाना](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub योगदानकर्ते](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub समस्या](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub पुल रिक्वेस्ट](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR चे स्वागत आहे](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 सुरुवात करा

या अभ्यासक्रमात AI एजंट तयार करणे आणि तैनात करणे याच्या मूलभूत गोष्टींवरील धडे आहेत.

प्रत्येक धडा मागील धड्यावर आधारित आहे, त्यामुळे सुरुवातीपासून सुरू करून शेवटपर्यंत क्रमाने शिकण्याची आम्ही शिफारस करतो.

AI एजंटविषयी अधिक जाणून घ्यायचे असल्यास, तुम्ही पाहू शकता [नवशिक्यांसाठी AI एजंट्सचा अभ्यासक्रम](https://aka.ms/ai-agents-beginners).

### इतर विद्यार्थ्यांना भेटा आणि तुमच्या प्रश्नांची उत्तरे मिळवा

AI एजंट तयार करताना अडचण आल्यास किंवा काही प्रश्न असल्यास, आमच्या समर्पित Discord चॅनेलमध्ये सामील व्हा: [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### तुम्हाला आवश्यक असलेल्या गोष्टी

धडे 1 आणि 5 मध्ये डिझाइन आणि उत्पादनविषयक निर्णयांवर लक्ष केंद्रित केले आहे. इतर धड्यांमध्ये चालवता येणारी उदाहरणे आहेत. तुम्ही [या रेपोचा फोर्क तयार करू शकता](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) आणि त्याची स्वतःची प्रत बनवू शकता.

या अभ्यासक्रमात सध्या पुढील गोष्टी वापरल्या जातात:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — तैनात केलेला **GPT-5 मालिकेतील** मॉडेल असलेला प्रकल्प (उदाहरणार्थ `gpt-5.1`). **नको** निवृत्त GPT-4o / आणि GPT-4.1 मॉडेल्स वापरू नका.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — नमुना चालवण्यापूर्वी `az login` याद्वारे साइन इन करा
- **Python 3.12 किंवा त्यानंतरची आवृत्ती**

सुरुवात करण्यापूर्वी तुम्हाला या सेवांचा वापर करता येतो याची खात्री करा.

**मॉडेल जीवनचक्र:** Foundry मॉडेल्स जाहीर केलेल्या वेळापत्रकानुसार निवृत्त होतात. १० डिसेंबर २०२६ रोजी Microsoft Learn नुसार, `gpt-5-codex` (कोडिंग एजंटचे मॉडेल) निवृत्त होणार आहे **१७ मार्च २०२७ रोजी** आणि `gpt-5.1` तसेच **१३ जुलै २०२७ रोजी**; नवीन GPT-5 आणि GPT-6 मॉडेल्स सर्वसाधारणपणे उपलब्ध आहेत. बहुतेक टेक्स्ट-एजंट नमुने पर्यावरण चलातून तैनातीचे नाव वाचतात, जसे की `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` किंवा `MODEL_DEPLOYMENT`; काही नमुन्यांना हे आवश्यक असते, तर इतरांमध्ये डीफॉल्ट मूल्य दिलेले असते. नवीन मॉडेल वापरण्यासाठी ते तैनात करा आणि नमुन्यातील चल किंवा जतन केलेले एजंट कॉन्फिगरेशन बदला. काही मॅनिफेस्टमध्ये मॉडेल थेट नमूद केलेले असते; यात धडा 8 मधील `azure.yaml`देखील समाविष्ट आहे. सुरुवात करण्यापूर्वी [मॉडेल निवृत्तीचे वेळापत्रक](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) तपासा. या अभ्यासक्रमात नमूद केलेले एखादे मॉडेल निवृत्तीच्या जवळ आल्यास साप्ताहिक CI तपासणी सूचना देते.

### कंटेनरमध्ये विकास करा

ही [devcontainer कॉन्फिगरेशन](../../.devcontainer/devcontainer.json) सार्वजनिक
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` इमेज वापरते आणि Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`)आणि VS Code साठी Docker CLI, तसेच Python व Bicep
एक्स्टेंशन्स उपलब्ध करून देते. हे GitHub Codespaces मध्येही कार्य करते. त्यातील `3-` प्रीफिक्स
इमेजची मुख्य आवृत्ती निश्चित करतो; `3.12` अभ्यासक्रमाच्या CI मध्ये वापरल्या जाणाऱ्या आवृत्तीवर Python निश्चित करतो.
कंटेनर सेटअपसाठी खाजगी रजिस्ट्री किंवा Azure मध्ये साइन इन करण्याची गरज नाही.

1. स्थानिक विकासासाठी Docker Desktop (किंवा Docker-सुसंगत अन्य रनटाइम) आणि VS Code चे **Dev Containers** एक्स्टेंशन स्थापित करा, त्यानंतर Docker सुरू करा.
2. ही रिपॉझिटरी VS Code मध्ये उघडा आणि कमांड पॅलेटमधून **Dev Containers: Reopen in Container** चालवा, किंवा रिपॉझिटरीसाठी Codespace तयार करा.
3. सेटअप पूर्ण होईपर्यंत थांबा. ते रूट Python आवश्यकता येथे स्थापित करेल: `/home/vscode/.venvs/course`, Python आणि नवीन टर्मिनलसाठी आपोआप निवडलेले. तुमच्या होस्ट OS वर तयार केलेले व्हर्च्युअल एन्व्हायर्नमेंट सक्रिय करू नका.
4. रूट `.env` तयार करा [`.env.example`](../../.env.example)येथून, आधीची मूल्ये जशीच्या तशी ठेवून, Microsoft Foundry प्रकल्प आणि मॉडेल सेटिंग्ज भरा.
5. कंटेनर टर्मिनलमध्ये, यासह साइन इन करा `az login --use-device-code`. तैनातीच्या धड्यांसाठी, हे देखील चालवा `azd auth login --use-device-code`.

नमुने चालवण्यासाठी धड्यातील सूचनांचे पालन करा. DevUI पोर्ट्स **8090-8096**, A2A
सर्व्हर पोर्ट **9000**, आणि ChatKit पोर्ट्स **3000** तसेच **8001** आपोआप फॉरवर्ड केले जातात.
कंटेनर सेटअपदरम्यान कोणतेही एजंट सुरू केले जात नाहीत किंवा Azure संसाधने तयार केली जात नाहीत.

धडा 4 मध्ये अतिरिक्त बॅकएंड, होस्टेड-एजंट आणि फ्रंटएंड अवलंबित्वे आहेत. त्याच्या
[सेटअप सूचनांचे](./lesson-4-agentdeployment/README.md)पालन करा; त्यातील प्रत्येक Python घटकासाठी स्वतंत्र
व्हर्च्युअल एन्व्हायर्नमेंट वापरा, जेणेकरून प्रत्येक घटक त्याच्या स्वतःच्या आवश्यकता वापरेल.
यासह फ्रंटएंड पॅकेजेस स्थापित करा `npm ci`
त्याच्या फ्रंटएंड डिरेक्टरीमधून.

डेव्ह कंटेनरमधील Python 3.12 अभ्यासक्रमातील नमुने आणि ChatKit चालवू शकते. मात्र,
होस्टेड रनटाइमसाठी, त्याची Python 3.13 Dockerfile किंवा धड्यातील `azd` स्रोत
तैनाती वापरा; दोन्ही डेव्ह कंटेनरपासून स्वतंत्रपणे रनटाइम निवडतात.

ब्राउझर-आधारित GitHub Codespaces वापरताना, त्या डिरेक्टरीमधून फ्रंटएंड सुरू करा
आणि चालवून त्याचे फॉरवर्ड केलेले होस्टनाव स्पष्टपणे अनुमत करा
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

कंटेनर धडा 4 च्या इमेज तयार करण्यासाठी होस्ट Docker डेमनमध्ये प्रवेश करू शकतो. त्यात फक्त
विश्वासार्ह रिपॉझिटरी उघडा, कारण Docker प्रवेशामुळे होस्ट डेमनवर नियंत्रण मिळते.
तुमच्या होस्टवरील Azure क्रेडेन्शियल्स माउंट केले जात नाहीत; कंटेनर पुन्हा तयार केल्यानंतर
त्यात पुन्हा साइन इन करा. आधीपासूनच्या `.env` फाइल्स कंटेनर सेटअपद्वारे कधीही ओव्हरराइट केल्या जात नाहीत.

> **💰 खर्च आणि साफसफाई.** या प्रात्यक्षिक धड्यांमुळे Azure वरील वास्तविक संसाधने तयार होतात — Microsoft Foundry
> प्रकल्प, मॉडेल तैनाती, व्हेक्टर स्टोअर आणि (धडे 4–6 मध्ये) होस्टेड एजंट व टूलबॉक्स.
> ही संसाधने अस्तित्वात असताना खर्च होऊ शकतो. एखादा धडा — किंवा अभ्यासक्रम — पूर्ण झाल्यावर,
> यापुढे गरज नसलेली संसाधने हटवा. सर्व काही एका समर्पित संसाधन
> गटात ठेवून काम संपल्यावर तो संपूर्ण गट हटवणे हा सर्वात सोपा मार्ग आहे:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Foundry पोर्टलमधून तुम्ही स्वतंत्र एजंट, व्हेक्टर स्टोअर आणि टूलबॉक्सही हटवू शकता.

> **मॉडेल्सविषयी टीप.** या अभ्यासक्रमातील सर्व मॉडेल्स सेवा देण्यासाठी **Microsoft Foundry**. वापरतात. तो **वापरत**
> नाही *GitHub Models,*, जे निवृत्त झाले **३० जुलै २०२६ रोजी** — Microsoft Foundry हा
> अधिकृत स्थलांतराचा मार्ग आहे. GitHub Models ला कॉल करणारा जुना कोड असल्यास, त्याऐवजी Foundry
> मॉडेल तैनातीशी जोडा.

यापासून सुरुवात करा [एजंटचा प्रकार निवडणे](./lesson-1-agent-design/README.md#choosing-an-agent-type)
यातून Foundry प्रॉम्प्ट आणि होस्टेड एजंट, Microsoft Copilot harness **(पूर्वावलोकन)** Foundry मधील
आणि Microsoft 365 Copilot एजंट यांची तुलना करा. या अभ्यासक्रमात Developer Onboarding Agent चे
लॉजिक तुमच्या कोडमध्येच राहते, तर Foundry त्याचे उत्पादन होस्टिंग व्यवस्थापित करते.

कोडमधील फरक पाहण्यासाठी, चालवा [जतन केलेला प्रॉम्प्ट एजंट आणि व्यवस्थापित harness प्रयोगशाळा](./lesson-2-agent-development/saved-agents/README.md). डीफॉल्ट प्रॉम्प्ट एजंट ऑनबोर्डिंग चेकलिस्ट देतो. harness उदाहरण ती संभाषणाच्या कार्यक्षेत्रात जतन करते आणि पुढील फेरीत पुन्हा वाचते. याचा वापर करा [धडा 4](./lesson-4-agentdeployment/README.md) जेव्हा Foundry कडून तुमची स्वतःची Python प्रक्रिया चालवून घ्यायची असेल. मॉडेल, साधन किंवा पूर्वावलोकन रनटाइम निवडण्यापूर्वी [Foundry उपलब्धता तक्ता](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) तपासा.

## 🗃️ धडे

| **धडा**         | **वर्णन**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [एजंट डिझाइन](./lesson-1-agent-design/README.md)       | आमच्या “Developer Onboarding” एजंट वापरप्रकरणाची ओळख आणि प्रभावी एजंट कसे डिझाइन करायचे  |
| [एजंट विकास](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework वापरून (MAF)नवीन विकासकांना ऑनबोर्ड होण्यासाठी मदत करणारे विशेष एजंट तयार करा.       |
| [एजंट मूल्यमापन](./lesson-3-agent-evals/README.md)  | Microsoft Foundry वापरून, आमचे AI एजंट किती चांगले काम करत आहेत आणि त्यात सुधारणा कशी करावी हे जाणून घ्या. |
| [एजंट तैनाती](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry होस्टेड एजंट आणि OpenAI ChatKit वापरून, AI एजंट उत्पादन वातावरणात कसा तैनात करायचा ते पाहा.       |
| [उत्पादनासाठी होस्ट केलेले एजंट](./lesson-5-hosted-agents-production/README.md)   | होस्टेड एजंट्स विरुद्ध क्षमता होस्ट्स, स्वतःचे स्टोरेज, मेमरी आणि प्रशासन वापरून होस्टेड एजंटला एंटरप्राइझ उत्पादन वातावरणात घेऊन जा.       |
| [Microsoft टूलबॉक्स](./lesson-6-toolbox/README.md)   | साधने एकदाच परिभाषित करा आणि त्यांचे व्यवस्थापन केंद्रस्थानी करा: टूलबॉक्स तयार करा, एका MCP एंडपॉइंटद्वारे एजंटकडून त्याचा वापर करा आणि साधनांची आवृत्ती सुरक्षितपणे व्यवस्थापित करा.       |
| [बहु-एजंट आणि A2A](./lesson-7-multi-agent-a2a/README.md)   | एजंटना नेटवर्कवर उपलब्ध सेवा म्हणून एकत्रित करा: ओपन Agent-to-Agent (A2A) प्रोटोकॉलद्वारे एजंट उपलब्ध करा आणि दूरस्थ एजंटचा समकक्ष म्हणून वापर करा.       |
| [तुमच्या स्वतःच्या AKS वर होस्ट केलेले एजंट (पूर्वावलोकन)](./lesson-8-hosted-agents-on-aks/README.md)   | तुम्ही व्यवस्थापित करत असलेल्या Kubernetes क्लस्टरवर होस्ट केलेला एजंट चालवा: तुमचे स्वतःचे AKS वापरा, सामायिक कार्यपद्धतीचा अवलंब करा, क्लस्टरची पूर्वतपासणी करा आणि तैनातीची प्रक्रिया जाणून घ्या.       |
| [एजंट ऑप्टिमायझर (पूर्वावलोकन)](./lesson-9-agent-optimizer/README.md)   | मूल्यमापन-आधारित चक्र वापरून एजंट सुधारा: प्रारंभिक कामगिरीला गुण द्या, Agent Optimizer कडून पर्याय सुचवून घ्या, नंतर सर्वोत्तम पर्यायाचे पुनरावलोकन करून तो लागू करा.       |
| [रूटिन्स (पूर्वावलोकन)](./lesson-10-routines/README.md)   | वेळापत्रकानुसार किंवा एखाद्या घटनेला प्रतिसाद म्हणून एजंट चालवा, रनचा इतिहास वाचा आणि टोकन खर्च थांबवण्यासाठी रूटिन्स हटवा.       |
| [व्हॉइस एजंट्स](./lesson-11-voice-agents/README.md)   | एजंटला आवाज द्या: व्यवस्थापित व्हॉइस एजंट तयार करा, मायक्रोफोनशिवाय Python मधून त्याच्याशी बोला आणि इव्हेंटचा प्रवाह, विलंब व सुरक्षितता समजून घ्या.       |
| [उत्पादन निरीक्षण](./lesson-12-production-monitoring/README.md)   | एजंट सुरू केल्यानंतर त्याचे संचालन करा: Application Insights कडे ट्रेसेस पाठवा, KQL वापरून त्यांची चौकशी करा आणि सततच्या मूल्यमापनाद्वारे थेट ट्रॅफिकला गुण द्या (पूर्वावलोकन).       |
| [एजंटसाठी CI/CD](./lesson-13-agent-cicd/README.md)   | एजंटची कामगिरी खालावू देऊ नका: GitHub Actions मध्ये मूल्यमापने आणि स्मोक चाचण्या चालवा आणि चाचणी केलेली आवृत्ती उत्पादन वातावरणात आणा.       |
| [मेमरी आणि कौशल्ये (पूर्वावलोकन)](./lesson-14-memory-and-skills/README.md)   | संभाषणांमध्ये एजंटला दीर्घकालीन स्मृती द्या आणि एजंटना जोडता येतील अशी पुन्हा वापरता येणारी, आवृत्तीबद्ध कौशल्ये तयार करा.       |


## नमुन्यांची पडताळणी करा

ही [अभ्यासक्रम पडताळणी कार्यपद्धती](../../.github/workflows/smoke-test-hosted-agent.yml) पुल रिक्वेस्ट, पुश आणि `main`वर साप्ताहिक चालते. या साप्ताहिक रनमध्ये या रेपॉबाहेरील बदल आढळतात; त्यात अवलंबित्वे, azd किंवा Foundry एक्स्टेंशनच्या नवीन आवृत्त्या आणि बदललेली दस्तऐवजस्थाने यांचा समावेश आहे. पॅकेजेस स्थापित करण्यासाठी या जॉबना नेटवर्क प्रवेश आवश्यक आहे, पण त्यांना **Azure खाते, मॉडेल तैनाती, PAT किंवा वास्तविक `.env`**.

| तपासणी | स्थानिक पातळीवर पुनरुत्पादन |
| --- | --- |
| Python नमुन्यांचे वर्तन आणि SDK सुसंगतता | वापरा **स्वतंत्र व्हर्च्युअल वातावरण** रेपॉझिटरीच्या मूळ फोल्डरमध्ये (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, त्याच्या रनटाइमशी जुळणारी आवृत्ती)आणि `lesson-4-agentdeployment/chatkit-server` (3.12). प्रत्येकामध्ये चालवा `python -m pip install -r requirements.txt`, `python -m pip check`आणि नंतर `python -m unittest discover -v -s tests`. |
| डेव्ह कंटेनर | CI संपूर्ण `.devcontainer` कॉन्फिगरेशन तयार करते, त्यात त्याची वैशिष्ट्ये आणि `postCreateCommand`यांचा समावेश असतो; त्यानंतर चालवते `python -m pip check` आणि मूळ टेस्ट सूट `vscode` अभ्यासक्रमाच्या व्हर्च्युअल वातावरणात. पुनरुत्पादनासाठी VS Code किंवा Codespaces मध्ये डेव्ह कंटेनर पुन्हा तयार करा आणि त्याच्या टर्मिनलमध्ये या तपासण्या चालवा. रेपॉझिटरीच्या करार चाचण्यांसाठीही Python आवृत्ती अभ्यासक्रमाच्या CI मॅट्रिक्सशी जुळणे आवश्यक आहे. |
| रेपॉझिटरी करार | मूळ टेस्ट सूटचा भाग (`tests/test_repository_contracts.py`). azd व्याख्या नसलेल्या एंट्री पॉइंट, Dockerfile किंवा प्रोजेक्ट फोल्डरकडे निर्देश करत असल्यास, दस्तऐवजीकरण नसलेला व्हेरिएबल वाचत असल्यास किंवा CI मध्ये न चालवला जाणारा टेस्ट सूट असल्यास ही तपासणी अयशस्वी होते. निवृत्त मॉडेल्स, जुने क्लायंट आणि प्रत्यक्ष वापरातील ओळखचिन्हे किंवा गुपिते यांसाठीही ती स्रोत तपासते. |
| ChatKit फ्रंटएंड | पासून `lesson-4-agentdeployment/chatkit-server/frontend`चालवा `npm ci` आणि `npm run build` Node.js 22 सह. |
| तैनातीचे पॅकेजिंग | CI पर्यायी रजिस्ट्री Bicep कंपाइल करते, पिन केलेल्या आवश्यकतांमधून Lesson 4 चे होस्ट केलेले आणि Lesson 8 चे AKS एजंट Docker इमेज तयार करते आणि तपासणी करते `/readiness` प्रत्येकावर. ती चालवते `azd ai agent doctor --local-only` प्रत्येक `azure.yaml` अभ्यासक्रमातील (होस्ट केलेल्या, व्यवस्थापित हार्नेस आणि [AKS वर होस्ट केलेल्या](./lesson-8-hosted-agents-on-aks/README.md) सध्या)पुल रिक्वेस्टमध्ये पिन केलेल्या azd आणि एक्स्टेंशन आवृत्त्या वापरल्या जातात (`.github/azd-extensions.txt`); साप्ताहिक रनमध्ये नवीनतम आवृत्त्याही स्थापित केल्या जातात `azd ext install microsoft.foundry`. ती एजंट तैनात करत नाही. |
| वर्कफ्लो सिंटॅक्स | CI अभ्यासक्रमाच्या वर्कफ्लोवर आणि Lesson 13 च्या तैनाती व मूल्यमापन टेम्पलेट्सवर actionlint चालवते. स्थानिक पातळीवर चालवा `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| दस्तऐवजीकरण केलेल्या azd कमांड्स | `python .github/scripts/check_azd_docs.py` Markdown उदाहरणे आणि GitHub Actions `run:` ब्लॉक्स तपासतात; स्थापित CLI मध्ये नसलेली `azd` कमांड, सबकमांड किंवा फ्लॅग आढळल्यास तपासणी अयशस्वी होते. मध्ये नमूद केलेली एक्स्टेंशन्स स्थापित केल्यानंतर हे चालवा `.github/azd-extensions.txt`; साइन-इनची गरज नाही. |
| मॉडेल जीवनचक्र | साप्ताहिक रनमध्ये `python .github/scripts/check_model_lifecycle.py` स्रोतांमध्ये नमूद केलेल्या प्रत्येक मॉडेलची तुलना [Learn च्या निवृत्ती वेळापत्रकाशी](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)करते. निवृत्तीच्या 180 दिवस आधी इशारा देते आणि 60 दिवस आधी तपासणी अयशस्वी करते. |
| दस्तऐवजीकरण आणि सिंटॅक्स | CI ट्रॅक केलेल्या Python फाइल्स कंपाइल करते आणि स्रोत Markdown मधील स्थानिक पथ, अँकर आणि सार्वजनिक लिंक्स तपासते. स्वयंचलितपणे तयार केलेल्या भाषांतरांमध्ये संपादन केले जात नाही. |

**Azure कशासाठी आवश्यक आहे:** स्थानिक तपासण्यांमधून मॉडेल तुमच्या प्रदेशात उपलब्ध आहे की नाही, एखादी ओळख तुमचा डेटा वाचू शकते की नाही किंवा एजंट उपयुक्त उत्तर देतो की नाही हे ठरवता येत नाही. एखाद्या **विद्यमान** तैनातीची स्मोक चाचणी करण्यासाठी चालवा **Foundry अभ्यासक्रम पडताळणी → वर्कफ्लो चालवा** वर `main`निवडा `hosted`, `prompt`किंवा `harness` आणि संबंधित एजंटचे नाव द्या. प्रॉम्प्ट/हार्नेस तपासणी सेव्ह केलेल्या रनटाइमची पडताळणी करते, एजंट-व्याप्तीच्या Responses एंडपॉइंटद्वारे प्रॉम्प्ट पाठवते, पूर्ण झालेले आणि रिकामे नसलेले मजकूर उत्तर आवश्यक ठरवते आणि संभाषण साफ करते. होस्ट केलेल्या तपासणीत [Lesson 4 मधील स्मोक चाचणी प्रकरणे](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)वापरली जातात. यांपैकी कोणताही जॉब एजंट तैनात करत नाही.

रेपॉझिटरी व्हेरिएबल कॉन्फिगर करा `FOUNDRY_PROJECT_ENDPOINT`आणि सिक्रेट्स `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` आणि `AZURE_SUBSCRIPTION_ID` यांसाठी [OIDC-फेडरेटेड GitHub ओळख](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) सह **Foundry User** चाचणी प्रोजेक्टला प्रवेश. मॉडेल आणि साधनांच्या कॉलमुळे शुल्क लागू शकते. गुणवत्ता मूल्यमापनासाठी वापरा [Lesson 3](./lesson-3-agent-evals/README.md) ; यशस्वी स्मोक चाचणी म्हणजे गुणवत्ता गुणांकन नव्हे.

## 🎒 इतर अभ्यासक्रम

आमचा संघ इतर अभ्यासक्रम तयार करतो! पहा:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![नवशिक्यांसाठी LangChain4j](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![नवशिक्यांसाठी LangChain.js](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![नवशिक्यांसाठी LangChain](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / एजंट्स
[![नवशिक्यांसाठी AZD](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![नवशिक्यांसाठी Edge AI](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![नवशिक्यांसाठी MCP](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![नवशिक्यांसाठी AI एजंट्स](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### जनरेटिव्ह AI मालिका
[![नवशिक्यांसाठी जनरेटिव्ह AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![जनरेटिव्ह AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![जनरेटिव्ह AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![जनरेटिव्ह AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### मूलभूत शिक्षण
[![नवशिक्यांसाठी ML](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![नवशिक्यांसाठी डेटा सायन्स](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![नवशिक्यांसाठी AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![नवशिक्यांसाठी सायबरसुरक्षा](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![नवशिक्यांसाठी वेब डेव्हलपमेंट](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![नवशिक्यांसाठी IoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![नवशिक्यांसाठी XR विकास](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot मालिका
[![AI जोडीदार प्रोग्रामिंगसाठी Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C साठी Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot साहस](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## योगदान

या प्रकल्पात योगदान आणि सूचना स्वागतार्ह आहेत. बहुतांश योगदानांसाठी तुम्ही
योगदानकर्ता परवाना करार (CLA) यावर सहमती देणे आवश्यक आहे. त्यात तुम्हाला तुमचे योगदान देण्याचा अधिकार आहे आणि तुम्ही आम्हाला
तुमचे योगदान वापरण्याचे अधिकार प्रत्यक्षात देता, असे नमूद केलेले असते. तपशीलांसाठी भेट द्या <https://cla.opensource.microsoft.com>.

तुम्ही पुल रिक्वेस्ट सबमिट केल्यावर, तुम्हाला
CLA द्यावा लागेल का हे CLA बॉट आपोआप ठरवेल आणि PR वर योग्य नोंद करेल (उदा., स्थिती तपासणी, टिप्पणी). बॉटने दिलेल्या सूचनांचे
फक्त पालन करा. आमचा CLA वापरणाऱ्या सर्व रेपॉजिटरींसाठी हे तुम्हाला एकदाच करावे लागेल.

या प्रकल्पाने [Microsoft ओपन सोर्स आचारसंहिता](https://opensource.microsoft.com/codeofconduct/).
स्वीकारली आहे. अधिक माहितीसाठी पहा [आचारसंहितेवरील वारंवार विचारले जाणारे प्रश्न](https://opensource.microsoft.com/codeofconduct/faq/) किंवा
संपर्क साधा [opencode@microsoft.com](mailto:opencode@microsoft.com) अतिरिक्त प्रश्न किंवा टिप्पण्यांसाठी.

## ट्रेडमार्क

या प्रकल्पात प्रकल्प, उत्पादने किंवा सेवांचे ट्रेडमार्क किंवा लोगो असू शकतात. Microsoft चे अधिकृत
ट्रेडमार्क किंवा लोगो वापरताना
[Microsoft च्या ट्रेडमार्क आणि ब्रँड मार्गदर्शक तत्त्वांचे](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
पालन केले पाहिजे. या प्रकल्पाच्या सुधारित आवृत्त्यांमध्ये Microsoft चे ट्रेडमार्क किंवा लोगो वापरल्याने गोंधळ निर्माण होता कामा नये किंवा Microsoft चे प्रायोजन असल्याचा आभास होता कामा नये.
तृतीय पक्षांचे ट्रेडमार्क किंवा लोगो वापरताना त्या तृतीय पक्षांच्या धोरणांचे पालन करावे.

## मदत मिळवा

तुम्हाला अडचण आल्यास किंवा AI अॅप्स तयार करण्याबद्दल काही प्रश्न असल्यास, येथे सामील व्हा:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

उत्पादनाबद्दल अभिप्राय द्यायचा असल्यास किंवा तयार करताना त्रुटी आढळल्यास येथे भेट द्या:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->