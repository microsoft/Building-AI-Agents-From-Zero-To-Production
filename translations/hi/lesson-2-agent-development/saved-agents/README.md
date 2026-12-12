# दो Foundry प्रॉम्प्ट रनटाइम के साथ वही ऑनबोर्डिंग कार्य चलाएँ

एक [सहेजे गए प्रॉम्प्ट एजेंट](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) का आपके Foundry प्रोजेक्ट में एक नाम और संस्करण होता है। Foundry इसके निर्देश चलाता है। यह Lesson 2 के DevUI नमूने से अलग है, जहाँ Python मॉडल कॉल्स का ऑर्केस्ट्रेशन करता है, और [Lesson 4 के होस्ट किए गए एजेंट](../../lesson-4-agentdeployment/README.md), जहाँ Foundry चलाता है **आपका कोड**.

| इसे आज़माएँ | क्या देखना है |
| --- | --- |
| [डिफ़ॉल्ट प्रॉम्प्ट रनटाइम](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | संस्करणित एजेंट चेकलिस्ट के सवाल का जवाब देता है। कोई कंटेनर, कस्टम ऑर्केस्ट्रेशन या harness टूल नहीं। |
| [Microsoft Copilot harness (पूर्वावलोकन)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | यह अब भी एक प्रॉम्प्ट एजेंट है। यह चेकलिस्ट को अपने प्रबंधित कार्यक्षेत्र में लिख सकता है और अगली बारी में उसे पढ़ सकता है। चलाने के लिए किसी Docker इमेज या स्थानीय harness की ज़रूरत नहीं है। |

## 1. डिफ़ॉल्ट प्रॉम्प्ट एजेंट बनाएँ

इंस्टॉल करें [रूट आवश्यकताएँ](../../../../requirements.txt), साइन इन करें `az login`, और कॉपी करें [`.env.example`](../../../../.env.example) में `.env` रिपॉज़िटरी के रूट में। सेट करें `FOUNDRY_PROJECT_ENDPOINT` और `FOUNDRY_MODEL` को अपने **प्रोजेक्ट** एंडपॉइंट और **डिप्लॉयमेंट नाम**. आपकी पहचान को **Foundry User** की उस प्रोजेक्ट तक पहुँच चाहिए।

रिपॉज़िटरी के रूट से:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

इसकी तलाश करें `Created onboarding-…, version …` जिसके बाद एक गैर-रिक्त चेकलिस्ट हो। स्क्रिप्ट एक विशिष्ट नाम वाला एजेंट बनाती है, बातचीत शुरू करती है, एजेंट के Responses endpoint को कॉल करती है, और बाहर निकलते समय बातचीत और नमूना एजेंट को हटा देती है। SDK का `allow_preview=True` सक्षम करता है **एजेंट-स्कोप वाला क्लाइंट**; यह Copilot harness को सक्षम नहीं करता। इस कॉल में मॉडल का उपयोग होता है। यदि आप सफ़ाई पूरी होने से पहले प्रक्रिया रोकते हैं, तो Foundry में केवल प्रिंट किए गए नमूना एजेंट को हटाएँ।

## 2. प्रबंधित Copilot harness आज़माएँ (सार्वजनिक पूर्वावलोकन)

एक **नया एजेंट नाम**: इस्तेमाल करें; इस पूर्वावलोकन के दौरान मौजूदा एजेंट संस्करण को बदलकर harness जोड़ा या हटाया नहीं जा सकता। पहले जाँचें [समर्थित क्षेत्र और मॉडल](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) । डिप्लॉयमेंट में रीजनिंग और टूल कॉलिंग का समर्थन होना चाहिए; अपना मॉडल स्वयं लाएँ वाले डिप्लॉयमेंट समर्थित नहीं हैं। इस पूर्वावलोकन के लिए कोई उत्पादन SLA नहीं है।

एक **मौजूदा शिक्षण प्रोजेक्ट** और मॉडल डिप्लॉयमेंट का इस्तेमाल करें। इंस्टॉल करें [azd और Foundry एक्सटेंशन](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), साइन इन करें `azd auth login`, और खोलें `managed-harness` टर्मिनल में। उस शेल के लिए पूर्वावलोकन सक्षम करें:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash में, इस्तेमाल करें `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`। azd परिवेश स्पष्ट रूप से सेट करें: यह रिपॉज़िटरी के Python परिवेश से अलग है `.env`। नीचे दिए गए प्लेसहोल्डर को अपने मौजूदा मानों से बदलें। यदि `onboarding-checklist` पहले से इस्तेमाल हो रहा है, तो सेवा का `name` बदलें `azure.yaml` डिप्लॉयमेंट से पहले एक नए नाम पर।

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

प्रकाशित संस्करण जाँचें: इसकी परिभाषा में यह होना चाहिए `kind: prompt`, `harness.type: microsoft_copilot_preview`, और harness टूलसेट में केवल फ़ाइल पढ़ने और/लिखने की अनुमति सक्षम होनी चाहिए। इस उदाहरण को शेल, वेब एक्सेस, सबएजेंट या टूल कनेक्शन की ज़रूरत नहीं है।

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

फ़ाइल संचालन प्रतिक्रिया ट्रेस में देखें, केवल इस दावे पर भरोसा न करें कि फ़ाइल लिखी गई थी। SDK आउटपुट में, ये `function_call` जैसी आइटम होती हैं `create` और `view`, जिनमें से हर एक के बाद एक `function_call_output`होता है। दूसरी बारी में **वही बातचीत**. इस्तेमाल होनी चाहिए। नई बातचीत का कार्यक्षेत्र अलग होता है और उसमें फ़ाइल दिखाई नहीं देती; यह टिकाऊ दस्तावेज़ संग्रहण नहीं है। SDK कोड में हर अनुरोध पर एजेंट का **एजेंट का** Responses endpoint इस्तेमाल करें और स्पष्ट रूप से बातचीत निर्दिष्ट करें। यहाँ प्रोजेक्ट-स्तरीय Responses endpoint इसका विकल्प नहीं है।

चेकलिस्ट को पाठ के रूप में वापस पढ़ना, डाउनलोड करने योग्य फ़ाइल लौटाने से अलग है। तैयार की गई फ़ाइलें लौटाने या Toolbox इस्तेमाल करने के लिए **एजेंट पहचान** को भी प्रोजेक्ट पर Foundry User की ज़रूरत है; केवल डेवलपर को यह अनुमति देना पर्याप्त नहीं है। इस लैब में इन दोनों क्षमताओं की ज़रूरत नहीं है।

काम पूरा होने पर चलाएँ `azd ai agent delete` इस उदाहरण की डायरेक्टरी में। पुष्टि के संकेत पर लक्ष्य नाम जाँचें; साझा प्रोजेक्ट या संसाधन समूह को **नहीं** हटाएँ। किसी स्क्रिप्ट में, `--no-prompt` को भी स्पष्ट सहमति के रूप में `--force` की ज़रूरत है। देखें [Copilot harness का इस्तेमाल करें](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) मौजूदा टूल, फ़ाइल, पहचान और पूर्वावलोकन सीमाओं के लिए।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->