# शून्यापासून प्रॉडक्शनपर्यंत AI एजंट तयार करणे

![शून्यापासून प्रॉडक्शनपर्यंत AI एजंट तयार करणे](../../translated_images/mr/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 बहुभाषिक समर्थन

#### अनुवादांचे व्यवस्थापन [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[अरबी](../ar/README.md) | [बंगाली](../bn/README.md) | [बल्गेरियन](../bg/README.md) | [बर्मी (म्यानमार)](../my/README.md) | [चिनी (सरलीकृत)](../zh-CN/README.md) | [चिनी (पारंपरिक, हाँगकाँग)](../zh-HK/README.md) | [चिनी (पारंपरिक, मकाऊ)](../zh-MO/README.md) | [चिनी (पारंपरिक, तैवान)](../zh-TW/README.md) | [क्रोएशियन](../hr/README.md) | [चेक](../cs/README.md) | [डॅनिश](../da/README.md) | [डच](../nl/README.md) | [एस्टोनियन](../et/README.md) | [फिनिश](../fi/README.md) | [फ्रेंच](../fr/README.md) | [जर्मन](../de/README.md) | [ग्रीक](../el/README.md) | [हिब्रू](../he/README.md) | [हिंदी](../hi/README.md) | [हंगेरियन](../hu/README.md) | [इंडोनेशियन](../id/README.md) | [इटालियन](../it/README.md) | [जपानी](../ja/README.md) | [कन्नड](../kn/README.md) | [ख्मेर](../km/README.md) | [कोरियन](../ko/README.md) | [लिथुआनियन](../lt/README.md) | [मलय](../ms/README.md) | [मल्याळम](../ml/README.md) | [मराठी](./README.md) | [नेपाळी](../ne/README.md) | [नायजेरियन पिड्जिन](../pcm/README.md) | [नॉर्वेजियन](../no/README.md) | [पर्शियन (फारसी)](../fa/README.md) | [पोलिश](../pl/README.md) | [पोर्तुगीज (ब्राझील)](../pt-BR/README.md) | [पोर्तुगीज (पोर्तुगाल)](../pt-PT/README.md) | [पंजाबी (गुरमुखी)](../pa/README.md) | [रोमानियन](../ro/README.md) | [रशियन](../ru/README.md) | [सर्बियन (सिरिलिक)](../sr/README.md) | [स्लोव्हाक](../sk/README.md) | [स्लोव्हेनियन](../sl/README.md) | [स्पॅनिश](../es/README.md) | [स्वाहिली](../sw/README.md) | [स्वीडिश](../sv/README.md) | [टागालॉग (फिलिपिनो)](../tl/README.md) | [तमिळ](../ta/README.md) | [तेलुगू](../te/README.md) | [थाई](../th/README.md) | [तुर्की](../tr/README.md) | [युक्रेनियन](../uk/README.md) | [उर्दू](../ur/README.md) | [व्हिएतनामी](../vi/README.md)

> **स्थानिक पातळीवर क्लोन करायचे आहे??**
>
> या रिपॉझिटरीमध्ये ५० हून अधिक भाषांतील अनुवाद आहेत, त्यामुळे डाउनलोडचा आकार लक्षणीयरीत्या वाढतो. अनुवादांशिवाय क्लोन करण्यासाठी sparse checkout वापरा:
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
> यामुळे हा अभ्यासक्रम पूर्ण करण्यासाठी आवश्यक असलेल्या सर्व गोष्टी मिळतात आणि डाउनलोड खूप जलद होते.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI एजंट विकास जीवनचक्राची मूलतत्त्वे शिकवणारा अभ्यासक्रम

[![GitHub परवाना](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![GitHub योगदानकर्ते](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub समस्या](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub पुल रिक्वेस्ट](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![पुल रिक्वेस्टचे स्वागत आहे](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 सुरुवात करा

या अभ्यासक्रमातील धडे AI एजंट तयार करणे आणि तैनात करणे यांची मूलतत्त्वे शिकवतात.

प्रत्येक धडा आधीच्या धड्यावर आधारित आहे; त्यामुळे सुरुवातीपासून सुरू करून शेवटपर्यंत क्रमाने अभ्यास करण्याची आम्ही शिफारस करतो.

AI एजंट विषयांबद्दल अधिक जाणून घ्यायचे असल्यास, तुम्ही पाहू शकता [नवशिक्यांसाठी AI एजंट्सचा अभ्यासक्रम](https://aka.ms/ai-agents-beginners).

### इतर विद्यार्थ्यांना भेटा, तुमच्या प्रश्नांची उत्तरे मिळवा

AI एजंट तयार करताना अडचण आल्यास किंवा काही प्रश्न असल्यास, आमच्या समर्पित Discord चॅनेलमध्ये सामील व्हा: [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### तुम्हाला आवश्यक असलेल्या गोष्टी

प्रत्येक धड्यासोबत स्वतःच्या संगणकावर चालवता येईल असा कोड नमुना आहे. तुम्ही [या रिपॉझिटरीचा फोर्क तयार करून](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) तुमची स्वतःची प्रत बनवू शकता.

या अभ्यासक्रमात सध्या पुढील गोष्टी वापरल्या आहेत:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — तैनात केलेल्या **GPT-5 मालिकेतील** मॉडेलसह प्रोजेक्ट (उदाहरणार्थ `gpt-5.1`). वापरू **नका** निवृत्त GPT-4o / आणि GPT-4.1 मॉडेल्स.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — साइन इन करण्यासाठी `az login` कोणताही नमुना चालवण्यापूर्वी
- **Python 3.12 किंवा त्यानंतरची आवृत्ती**

सुरू करण्यापूर्वी तुम्हाला या सेवांमध्ये प्रवेश असल्याची खात्री करा.

> **💰 खर्च आणि साफसफाई.** प्रत्यक्ष सरावाच्या धड्यांमध्ये Azure संसाधने तयार होतात — Microsoft Foundry
> प्रोजेक्ट, मॉडेलची तैनाती, व्हेक्टर स्टोअर आणि (धडे ४–६ मध्ये) होस्ट केलेले एजंट आणि टूलबॉक्स.
> ही संसाधने अस्तित्वात असताना त्यांचा खर्च होऊ शकतो. एखादा धडा — किंवा अभ्यासक्रम — पूर्ण झाल्यावर,
> यापुढे आवश्यक नसलेली संसाधने हटवा. सर्वकाही एका खास संसाधन
> गटात ठेवून, काम पूर्ण झाल्यावर तो संपूर्ण गट हटवणे हा सर्वात सोपा मार्ग आहे:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> तुम्ही Foundry पोर्टलमधून स्वतंत्र एजंट, व्हेक्टर स्टोअर आणि टूलबॉक्सदेखील हटवू शकता.

> **मॉडेल्सबद्दल टीप.** या अभ्यासक्रमात सर्व मॉडेल्स दिली जातात **Microsoft Foundry**. हे **नाही**
> वापरत *GitHub Models*, जे ३० जुलै २०२६ रोजी बंद केले जात आहे **— Microsoft Foundry हा** अधिकृत स्थलांतराचा मार्ग आहे. तुमच्याकडे GitHub Models वापरणारा जुना कोड असल्यास, तो Foundry मधील
> मॉडेल तैनातीकडे वळवा
> त्याऐवजी.

मॉडेल होस्टिंग आणि सेवांसाठी आणखी पर्याय लवकरच उपलब्ध होतील. 

## 🗃️ धडे

| **धडा**         | **वर्णन**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [एजंटची रचना](./lesson-1-agent-design/README.md)       | आमच्या “डेव्हलपर ऑनबोर्डिंग” एजंट वापर प्रकरणाची ओळख आणि प्रभावी एजंट्सची रचना कशी करावी  |
| [एजंट विकास](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework वापरून (MAF)नवीन डेव्हलपर्सना सुरुवात करण्यात मदत करण्यासाठी विशेषीकृत एजंट्सचा संच तयार करा.       |
| [एजंटचे मूल्यमापन](./lesson-3-agent-evals/README.md)  | Microsoft Foundry वापरून, आमचे AI एजंट किती चांगले काम करत आहेत आणि त्यांत सुधारणा कशी करता येईल हे जाणून घ्या. |
| [एजंट तैनाती](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry मधील होस्ट केलेले एजंट आणि OpenAI ChatKit वापरून, AI एजंट प्रॉडक्शनमध्ये कसा तैनात करायचा ते पाहा.       |
| [प्रॉडक्शनमधील होस्ट केलेले एजंट](./lesson-5-hosted-agents-production/README.md)   | होस्ट केलेला एजंट एंटरप्राइझ प्रॉडक्शनमध्ये न्या: होस्ट केलेले एजंट विरुद्ध क्षमता होस्ट्स, स्वतःचे स्टोरेज वापरणे, मेमरी आणि प्रशासन.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | टूल्स एकदाच परिभाषित करा आणि त्यांचे केंद्रीयरित्या प्रशासन करा: टूलबॉक्स तयार करा, एका MCP एंडपॉइंटद्वारे एजंटकडून त्याचा वापर करा आणि टूल्सची आवृत्ती सुरक्षितपणे व्यवस्थापित करा.       |
| [मल्टी-एजंट आणि A2A](./lesson-7-multi-agent-a2a/README.md)   | एजंट्सना नेटवर्कद्वारे जोडलेल्या सेवा म्हणून एकत्र करा: खुल्या Agent-to-Agent प्रोटोकॉलवर एजंट उपलब्ध करून द्या (A2A) आणि दूरस्थ एजंटचा समकक्ष म्हणून वापर करा.       |


## 🎒 इतर अभ्यासक्रम

आमची टीम इतर अभ्यासक्रम तयार करते! हे पाहा:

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
[![नवशिक्यांसाठी वेब विकास](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![नवशिक्यांसाठी IoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![नवशिक्यांसाठी XR विकास](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot मालिका
[![AI-सहाय्यित जोडीनुसार प्रोग्रामिंगसाठी Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C साठी Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot साहस](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## योगदान

या प्रकल्पात योगदान आणि सूचना स्वागतार्ह आहेत. बहुतेक योगदानांसाठी तुम्ही
योगदानकर्ता परवाना करार (CLA) यावर सहमती देणे आवश्यक आहे. यात तुम्हाला तुमचे योगदान वापरण्याचे अधिकार आहेत आणि तुम्ही ते अधिकार आम्हाला प्रत्यक्षात देता, असे घोषित केले जाते.
तुमचे योगदान वापरण्याचे अधिकार. तपशीलांसाठी, येथे भेट द्या <https://cla.opensource.microsoft.com>.

पुल रिक्वेस्ट सबमिट केल्यावर, CLA बॉट तुम्हाला
CLA देणे आवश्यक आहे का हे आपोआप ठरवेल आणि PR वर योग्य माहिती जोडेल (उदा., स्थिती तपासणी, टिप्पणी). बॉटने दिलेल्या सूचनांचे फक्त पालन करा
. आमचा CLA वापरणाऱ्या सर्व रिपॉझिटरींसाठी तुम्हाला हे एकदाच करावे लागेल.

या प्रकल्पाने स्वीकारले आहे [Microsoft मुक्त स्रोत आचारसंहिता](https://opensource.microsoft.com/codeofconduct/).
अधिक माहितीसाठी पाहा [आचारसंहिता: वारंवार विचारले जाणारे प्रश्न](https://opensource.microsoft.com/codeofconduct/faq/) किंवा
संपर्क साधा [opencode@microsoft.com](mailto:opencode@microsoft.com) आणखी काही प्रश्न किंवा टिप्पण्या असल्यास.

## ट्रेडमार्क

या प्रकल्पात प्रकल्प, उत्पादने किंवा सेवांसाठीचे ट्रेडमार्क किंवा लोगो असू शकतात. Microsoft चे अधिकृत
ट्रेडमार्क किंवा लोगो वापरणे हे
[Microsoft च्या ट्रेडमार्क आणि ब्रँड मार्गदर्शक तत्त्वांच्या अधीन आहे आणि त्यांचे पालन करणे आवश्यक आहे](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
या प्रकल्पाच्या सुधारित आवृत्त्यांमध्ये Microsoft ट्रेडमार्क किंवा लोगोचा वापर केल्याने गोंधळ निर्माण होऊ नये किंवा Microsoft चे प्रायोजकत्व असल्याचा आभास निर्माण होऊ नये.
तृतीय-पक्ष ट्रेडमार्क किंवा लोगोचा कोणताही वापर त्या तृतीय पक्षांच्या धोरणांच्या अधीन आहे.

## मदत मिळवा

AI अॅप्स तयार करताना अडचण आल्यास किंवा काही प्रश्न असल्यास, येथे सामील व्हा:

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

उत्पादनाबद्दल अभिप्राय द्यायचा असल्यास किंवा तयार करताना त्रुटी आढळल्यास, येथे भेट द्या:

[![Microsoft Foundry डेव्हलपर फोरम](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->