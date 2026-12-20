# दो Foundry प्रॉम्प्ट रनटाइम के साथ वही ऑनबोर्डिंग कार्य चलाएँ

एक [सहेजा गया प्रॉम्प्ट एजेंट](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) का आपके Foundry प्रोजेक्ट में एक नाम और संस्करण होता है। Foundry उसके निर्देश चलाता है। यह Lesson 2 के DevUI नमूने से अलग है, जहाँ Python मॉडल कॉल का ऑर्केस्ट्रेशन करता है, और [Lesson 4 का होस्ट किया गया एजेंट](../../lesson-4-agentdeployment/README.md), जहाँ Foundry चलाता है **आपका कोड**.

| इसे आज़माएँ | क्या देखें |
| --- | --- |
| [डिफ़ॉल्ट प्रॉम्प्ट रनटाइम](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | एक संस्करणयुक्त एजेंट चेकलिस्ट से जुड़े प्रश्न का उत्तर देता है। कोई कंटेनर, कस्टम ऑर्केस्ट्रेशन या हार्नेस टूल नहीं। |
| [Microsoft Copilot हार्नेस (पूर्वावलोकन)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | यह अब भी एक प्रॉम्प्ट एजेंट है। यह चेकलिस्ट को अपने प्रबंधित कार्यक्षेत्र में लिख सकता है और अगली बारी में उसे पढ़ सकता है। चलाने के लिए किसी Docker इमेज या स्थानीय हार्नेस की आवश्यकता नहीं है। |

## 1. डिफ़ॉल्ट प्रॉम्प्ट एजेंट बनाएँ

इंस्टॉल करें [रूट आवश्यकताएँ](../../../../requirements.txt), साइन इन करें `az login`, और कॉपी करें [`.env.example`](../../../../.env.example) में `.env` रिपॉज़िटरी के रूट में। सेट करें `FOUNDRY_PROJECT_ENDPOINT` और `FOUNDRY_MODEL` को अपने **प्रोजेक्ट** एंडपॉइंट और **डिप्लॉयमेंट नाम**. आपकी पहचान को **Foundry User** के लिए एक्सेस चाहिए।

रिपॉज़िटरी के रूट से:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

यह देखें `Created onboarding-…, version …` जिसके बाद एक गैर-खाली चेकलिस्ट हो। स्क्रिप्ट एक विशिष्ट नाम वाला एजेंट बनाती है, बातचीत शुरू करती है, एजेंट के Responses एंडपॉइंट को कॉल करती है और बाहर निकलते समय बातचीत तथा नमूना एजेंट को हटाती है। SDK का `allow_preview=True` सक्षम करता है **एजेंट-स्कोप वाला क्लाइंट**; यह Copilot हार्नेस को सक्षम नहीं करता। इस कॉल से मॉडल का उपयोग होता है। यदि आप सफ़ाई पूरी होने से पहले प्रक्रिया रोकते हैं, तो Foundry में केवल प्रिंट किए गए नमूना एजेंट को हटाएँ।

## 2. प्रबंधित Copilot हार्नेस आज़माएँ (सार्वजनिक पूर्वावलोकन)

एक **नया एजेंट नाम**: इस पूर्वावलोकन के दौरान किसी मौजूदा एजेंट संस्करण में बदलाव करके आप हार्नेस जोड़ या हटा नहीं सकते। पहले जाँचें [समर्थित क्षेत्र और मॉडल](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) । डिप्लॉयमेंट में reasoning और tool calling समर्थित होने चाहिए; अपने मॉडल लाएँ वाले डिप्लॉयमेंट समर्थित नहीं हैं। इस पूर्वावलोकन के लिए कोई उत्पादन SLA नहीं है।

एक **मौजूदा लर्निंग प्रोजेक्ट** और मॉडल डिप्लॉयमेंट का उपयोग करें। इंस्टॉल करें [azd और Foundry एक्सटेंशन](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), साइन इन करें `azd auth login`, और खोलें `managed-harness` टर्मिनल में। उस शेल के लिए पूर्वावलोकन सक्षम करें:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash में, इसका उपयोग करें `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`। azd वातावरण को स्पष्ट रूप से सेट करें: यह रिपॉज़िटरी के Python से अलग है `.env`। नीचे दिए गए प्लेसहोल्डर को अपने मौजूदा मानों से बदलें। यदि `onboarding-checklist` पहले से उपयोग में है, तो डिप्लॉयमेंट से पहले सेवा का `name` में `azure.yaml` को नए नाम पर बदलें।

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

प्रकाशित संस्करण जाँचें: इसकी परिभाषा में होना चाहिए `kind: prompt`, `harness.type: microsoft_copilot_preview`, और हार्नेस टूलसेट में केवल फ़ाइल पढ़ने की/और लिखने की सुविधा सक्षम होनी चाहिए। उदाहरण में शेल, वेब एक्सेस, सबएजेंट या टूल कनेक्शन की आवश्यकता नहीं है।

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

रिस्पॉन्स ट्रेस में फ़ाइल ऑपरेशन देखें, केवल इस दावे पर निर्भर न रहें कि फ़ाइल लिखी गई थी। SDK आउटपुट में, ये `function_call` जैसे आइटम होते हैं `create` और `view`, जिनमें से हर एक के बाद एक `function_call_output`होता है। दूसरी बारी में उसी **बातचीत**. का उपयोग करना चाहिए। नई बातचीत को अलग कार्यक्षेत्र मिलता है और वह फ़ाइल नहीं देख सकती; यह स्थायी दस्तावेज़ संग्रहण नहीं है। SDK कोड में **एजेंट के** Responses एंडपॉइंट का उपयोग करें और हर अनुरोध में स्पष्ट रूप से बातचीत दें। यहाँ प्रोजेक्ट-स्तरीय Responses एंडपॉइंट का विकल्प इस्तेमाल नहीं किया जा सकता।

चेकलिस्ट को पाठ के रूप में वापस पढ़ना, डाउनलोड करने योग्य फ़ाइल लौटाने से अलग है। जनरेट की गई फ़ाइलें लौटाने या Toolbox का उपयोग करने के लिए **एजेंट पहचान** को भी प्रोजेक्ट पर Foundry User की आवश्यकता होती है; केवल डेवलपर को यह अनुमति देना पर्याप्त नहीं है। इस लैब को इनमें से किसी भी क्षमता की आवश्यकता नहीं है।

काम पूरा होने पर, चलाएँ `azd ai agent delete` इस उदाहरण की डायरेक्टरी में। पुष्टि वाले प्रॉम्प्ट पर लक्ष्य नाम की समीक्षा करें; **न** साझा प्रोजेक्ट या संसाधन समूह को हटाएँ। किसी स्क्रिप्ट में, `--no-prompt` को भी स्पष्ट सहमति के रूप में `--force` की आवश्यकता है। देखें [Copilot हार्नेस का उपयोग करें](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) वर्तमान टूल, फ़ाइल, पहचान और पूर्वावलोकन सीमाओं के लिए।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->