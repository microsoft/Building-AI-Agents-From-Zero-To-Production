# पाठ 2: एजेंट विकास

पाठ 1 में आपने ऑनबोर्डिंग से जुड़े प्रश्नों को टूल से जोड़ा था। यहाँ आप अपना पहला स्थानीय एजेंट कॉन्फ़िगर करेंगे, कर्मचारी निर्देशिका में उत्तर की पुष्टि करेंगे और देखेंगे कि कोई समन्वयक अनुरोध को विशेषज्ञ एजेंट तक कैसे पहुँचाता है।

## टूल और सेटअप निर्देश

### Microsoft Foundry

नमूने आपकी Python प्रक्रिया में चलते हैं और [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) का उपयोग मॉडल इन्फ़रेंस और होस्ट किए गए टूल के लिए करते हैं। उनका DevUI खोलने से एजेंट परिनियोजित नहीं होता। संदेश भेजने और फ़ाइलें संग्रहीत करने पर शुल्क लग सकता है।

### OpenAI मॉडल

इस पाठ में एजेंट कोड के नमूने, [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

का उपयोग करके OpenAI मॉडल के साथ चलने के लिए सेट किए गए हैं। [Microsoft Foundry संसाधन सेट अप करें](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) को परिनियोजित करने के लिए `gpt-5.1` चैट के लिए। कोडिंग अनुरोधों के लिए, इसी प्रोजेक्ट में `gpt-5-codex` को भी परिनियोजित करें। **परिनियोजन नाम**, लिख लें; ये मॉडल के नामों से अलग हो सकते हैं।

### Microsoft Agent Framework

जैसा कि पहले बताया गया है, हम [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) का उपयोग अपने AI एजेंट बनाने और उनका समन्वय करने, दोनों के लिए करेंगे।

रिपॉज़िटरी के मूल फ़ोल्डर से, **Python 3.12 या बाद का संस्करण** इंस्टॉल करके वर्चुअल एनवायरनमेंट बनाएँ और उसे सक्रिय करें। फिर पाठ के लिए निर्धारित पैकेज इंस्टॉल करें:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure से प्रमाणित करें

एजेंट आपके Azure CLI क्रेडेंशियल का उपयोग करके Microsoft Foundry से प्रमाणित होते हैं
(`AzureCliCredential`)इसलिए कोई भी नमूना चलाने से पहले आपको साइन इन करना होगा:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

सुनिश्चित करें कि आपके खाते को Foundry प्रोजेक्ट में **Foundry User** भूमिका मिली हो, ताकि वह एजेंट बना
और उनका परीक्षण कर सके। पहले इस भूमिका का नाम **Azure AI User**; था; इसकी भूमिका ID और मुख्य
अनुमतियाँ अपरिवर्तित हैं। देखें [Foundry की भूमिका-आधारित पहुँच नियंत्रण](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
यदि नाम बदलने की प्रक्रिया के दौरान पोर्टल में अब भी पुराना नाम दिखाई दे।

### .env चर सेट अप करें

इस पाठ के कोड नमूने चलाने के लिए, आपको इस प्रोजेक्ट की मूल डायरेक्टरी में `.env` फ़ाइल बनानी होगी। 

इसे आसान बनाने के लिए, आप दी गई `.env.example` फ़ाइल की प्रतिलिपि बना सकते हैं:

```bash
cp .env.example .env
``` 

इन परिनियोजन सेटिंग को भरें:

| चर | यह क्या है | इसे कहाँ ढूँढ़ें |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | आपके Foundry **प्रोजेक्ट का** एंडपॉइंट, जिसका अंत `/api/projects/<project>` | Foundry पोर्टल → आपका प्रोजेक्ट → **अवलोकन** → *एंडपॉइंट* |
| `FOUNDRY_MODEL` | वह मॉडल परिनियोजन नाम जिस पर आपके एजेंट चलते हैं (उदाहरण के लिए `gpt-5.1`) | Foundry पोर्टल → **मॉडल + एंडपॉइंट** |
| `FOUNDRY_CODING_MODEL` | कोडिंग के लिए उपयोग किया जाने वाला परिनियोजन (डिफ़ॉल्ट रूप से `gpt-5-codex`) | वही प्रोजेक्ट → **मॉडल + एंडपॉइंट** |

### कर्मचारी वेक्टर स्टोर बनाएँ

कर्मचारी एजेंट, हैंडऑफ़ वर्कफ़्लो और पाठ 3, सभी एक कर्मचारी निर्देशिका में खोज करते हैं, जो
Microsoft Foundry **वेक्टर स्टोर**. में रखी है। इसे एक बार बनाएँ और इससे मिलने वाली ID को अपने `.env`
में `VECTOR_STORE_ID` (के रूप में कॉपी करें। इसे रिपॉज़िटरी के मूल फ़ोल्डर से चलाएँ, ताकि यह आपका `.env`):

```bash
python setup_vector_store.py
```

दोनों सेटअप एंट्री पॉइंट एक ही [`data/employees.md`](../data/employees.md) को नए स्टोर पर अपलोड करते हैं; इनमें से केवल एक चलाएँ। यदि आप अपना स्टोरेज खाता इस्तेमाल करते हैं, तो [फ़ाइल खोज अनुमतियाँ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)जाँचें, जिनमें **Storage Blob Data Contributor** अपलोड के लिए शामिल है।

### नमूना चलाएँ

हर एजेंट अपना स्थानीय DevUI चलाता है। उदाहरण के लिए:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

खोलें `http://localhost:8090`। यदि DevUI आपसे bearer token माँगे, तो Azure या GitHub क्रेडेंशियल के बजाय टर्मिनल से मिला **स्थानीय DevUI टोकन** चिपकाएँ। “Who manages the AI Engineering Team?” पूछें और निर्देशिका में दिए उत्तर से इसकी जाँच करें। Ctrl+C से सर्वर रोकें। पाठ 3 के लिए वेक्टर स्टोर का दोबारा उपयोग करें; पाठ पूरा होने पर उसे और अपलोड की गई फ़ाइल को प्रोजेक्ट से हटा दें। [`data/employees.md`](../data/employees.md)पाठ 3 के लिए वेक्टर स्टोर का दोबारा उपयोग करें; पाठ पूरा होने पर उसे और अपलोड की गई फ़ाइल को प्रोजेक्ट से हटा दें।

## इस पाठ के एजेंट

हर नमूना Microsoft Agent Framework से बनाया गया एक स्वतंत्र एजेंट है। ये मिलकर
आपके द्वारा डिज़ाइन किए गए परिदृश्यों को लागू करते हैं, जो [पाठ 1](../lesson-1-agent-design/README.md):

| नमूना | पाठ 1 का परिदृश्य | इस्तेमाल किया गया टूल | पोर्ट |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | परिदृश्य 1 — कर्मचारी खोज | Foundry द्वारा होस्ट की गई **फ़ाइल खोज** वेक्टर स्टोर पर | 8090 |
| `task-recommendation-agent.py` | परिदृश्य 2 — कार्य सुझाव | **GitHub MCP** सर्वर (होस्ट किया गया MCP टूल) | 8095 |
| `azure-learning-agent.py` | परिदृश्य 3 — कोड सहायक (अनुसंधान) | **Microsoft Learn MCP** सर्वर (होस्ट किया गया MCP टूल) | 8092 |
| `coding-agent.py` | परिदृश्य 3 — कोड सहायक (कोड) | सीधे कोडिंग मॉडल; कोई Code Interpreter टूल नहीं | 8093 |
| `learning-recommendation-agent.py` | सहायक एजेंट | Learn MCP + तर्क क्षमता | 8091 |
| `agent-orchestration.py` | लोगों, सीखने और कोडिंग से जुड़े प्रश्नों को भेजता है (GitHub को कॉल नहीं करता) | बहु-एजेंट **हैंडऑफ़** समन्वय | 8094 |

हैंडऑफ़ आज़माने के लिए, `python lesson-2-agent-development/agent-orchestration.py` शुरू करें और पोर्ट 8094 खोलें। पूछें, “मुझे HTTP-ट्रिगर वाले Azure Function का Python उदाहरण दिखाएँ।” देखें कि अनुरोध पहले दस्तावेज़ों के लिए सीखने वाले एजेंट और फिर कोड स्निपेट के लिए कोडिंग एजेंट को सौंपा जाता है। बनाए गए कोड को स्वयं चलाने से पहले उसकी समीक्षा करें।

> **कार्य सुझाव एजेंट के बारे में ध्यान दें.** `task-recommendation-agent.py` को एक
> `GITHUB_PERSONAL_ACCESS_TOKEN` में चाहिए `.env` (यहाँ बनाएँ
> <https://github.com/settings/personal-access-tokens/new>). यह आपके द्वारा निर्दिष्ट रिपॉज़िटरी में डेवलपर के हालिया
> GitHub कमिट और खुले मुद्दे पढ़ता है। कम अवधि वाला, बारीक अनुमतियों का
> केवल पढ़ने की अनुमति वाला टोकन इस्तेमाल करें, जिसे **Contents** और **Issues** की पहुँच केवल इच्छित रिपॉज़िटरी तक हो।
> एजेंट टोकन को Foundry के ज़रिए GitHub तक भेजता है। इसे DevUI में न चिपकाएँ।

इन-प्रोसेस एजेंटों की तुलना Foundry में किसी संस्करणित संसाधन से करने के लिए, आगे बढ़ें: [सहेजे गए प्रॉम्प्ट एजेंट और Microsoft Copilot harness के उदाहरण](./saved-agents/README.md)। उपयोगकर्ता को टाइप करने के बजाय किसी एजेंट से बात करने देने के लिए देखें [पाठ 11: वॉइस एजेंट](../lesson-11-voice-agents/README.md).

## संसाधन

- [Foundry Agent Service का अवलोकन](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service में प्रॉम्प्ट एजेंट](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [प्रॉम्प्ट एजेंट के साथ Microsoft Copilot harness का उपयोग करें (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness की घोषणा और होस्ट किए गए एजेंट की विश्वसनीयता](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio में Microsoft Copilot harness द्वारा संचालित एजेंट](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot के लिए घोषणात्मक और कस्टम इंजन एजेंट की तुलना करें](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service के साथ Microsoft Agent Framework का एकीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry में भूमिका-आधारित पहुँच नियंत्रण](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->