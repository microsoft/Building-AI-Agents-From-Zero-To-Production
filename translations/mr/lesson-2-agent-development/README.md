# धडा 2: एजंट विकास

धडा 1 मध्ये तुम्ही ऑनबोर्डिंगच्या प्रश्नांचा टूल्सशी संबंध जोडला. येथे तुम्ही तुमचा पहिला स्थानिक एजंट कॉन्फिगर कराल, कर्मचारी निर्देशिकेतील माहितीसह उत्तराची पडताळणी कराल आणि समन्वयक विनंती एखाद्या विशेषज्ञ एजंटकडे कशी सोपवतो ते पाहाल.

## टूल्स आणि सेटअप सूचना

### Microsoft Foundry

नमुने तुमच्या Python प्रक्रियेत चालतात आणि [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) मॉडेल इन्फरन्स आणि होस्टेड टूल्ससाठी वापरतात. त्यांचा DevUI उघडल्याने एजंट डिप्लॉय होत नाही. संदेश पाठवणे आणि फाइल्स साठवणे यासाठी शुल्क लागू शकते.

### OpenAI मॉडेल्स

या अभ्यासक्रमातील एजंट कोड नमुने OpenAI मॉडेल्स वापरण्यासाठी सेट केले आहेत, ते यामार्फत [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

सूचनांचे पालन करा: [Microsoft Foundry संसाधने सेट करा](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) डिप्लॉय करण्यासाठी `gpt-5.1` चॅटसाठी. कोडिंगच्या विनंत्यांसाठी, त्याच प्रोजेक्टमध्ये `gpt-5-codex` देखील डिप्लॉय करा. नोंद करून ठेवा **डिप्लॉयमेंटची नावे**, जी मॉडेलच्या नावांशी जुळतीलच असे नाही.

### Microsoft Agent Framework

आधी सांगितल्याप्रमाणे, आपण [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) आमचे AI Agents तयार करण्यासाठी आणि त्यांचे ऑर्केस्ट्रेशन करण्यासाठी वापरणार आहोत.

रिपॉझिटरीच्या मूळ डिरेक्टरीमधून, खालील आवृत्तीचा वापर करून व्हर्च्युअल एन्व्हायर्नमेंट तयार करा: **Python 3.12 किंवा त्यानंतरची आवृत्ती** आणि ते सक्रिय करा. त्यानंतर अभ्यासक्रमासाठी निश्चित केलेली पॅकेजेस इन्स्टॉल करा:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure सह प्रमाणीकरण करा

एजंट Microsoft Foundry सह प्रमाणीकरणासाठी तुमची Azure CLI क्रेडेन्शियल्स वापरतात
(`AzureCliCredential`)म्हणून कोणताही नमुना चालवण्यापूर्वी तुम्ही साइन इन केलेले असणे आवश्यक आहे:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

तुमच्या खात्याला Foundry प्रोजेक्टवर **Foundry User** भूमिका असल्याची खात्री करा, जेणेकरून ते एजंट तयार करू
आणि त्यांची चाचणी घेऊ शकेल. या भूमिकेला पूर्वी **Azure AI User**; असे म्हटले जात असे; तिचा भूमिका ID आणि मूलभूत
परवानग्या बदललेल्या नाहीत. पाहा: [Foundry भूमिका-आधारित प्रवेश नियंत्रण](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
नाव बदलण्याची प्रक्रिया सुरू असताना पोर्टलमध्ये जुने नाव दिसत असल्यास.

### .env व्हेरिएबल्स सेट करा

या अभ्यासक्रमातील कोड नमुने चालवण्यासाठी, तुम्हाला एक `.env` फाइल या प्रोजेक्टच्या मूळ डिरेक्टरीमध्ये तयार करावी लागेल. 

हे सोपे करण्यासाठी, तुम्ही दिलेली `.env.example` फाइल कॉपी करू शकता:

```bash
cp .env.example .env
``` 

या डिप्लॉयमेंट सेटिंग्ज भरा:

| व्हेरिएबल | त्याचा अर्थ | ते कुठे मिळेल |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | तुमच्या Foundry **प्रोजेक्टचा** एंडपॉइंट, ज्याचा शेवट `/api/projects/<project>` | Foundry पोर्टल → तुमचा प्रोजेक्ट → **आढावा** → *एंडपॉइंट्स* |
| `FOUNDRY_MODEL` | तुमचे एजंट ज्या मॉडेल डिप्लॉयमेंटवर चालतात त्याचे नाव (उदाहरणार्थ `gpt-5.1`) | Foundry पोर्टल → **मॉडेल्स + एंडपॉइंट्स** |
| `FOUNDRY_CODING_MODEL` | कोडिंगसाठी वापरलेले डिप्लॉयमेंट (डीफॉल्टने `gpt-5-codex`) | तोच प्रोजेक्ट → **मॉडेल्स + एंडपॉइंट्स** |

### कर्मचारी व्हेक्टर स्टोअर तयार करा

कर्मचारी एजंट, हँडऑफ वर्कफ्लो आणि धडा 3 मध्ये कर्मचारी निर्देशिकेचा शोध घेतला जातो; ही निर्देशिका
Microsoft Foundry **व्हेक्टर स्टोअरमध्ये**. एकदाच तयार करा आणि त्याने दाखवलेला ID तुमच्या `.env`
मध्ये `VECTOR_STORE_ID` (म्हणून कॉपी करा. ही कमांड रिपॉझिटरीच्या मूळ डिरेक्टरीमधून चालवा, म्हणजे तिला तुमची `.env`):

```bash
python setup_vector_store.py
```

दोन्ही सेटअप एंट्री पॉइंट्स समान [`data/employees.md`](../data/employees.md) नवीन स्टोअरमध्ये अपलोड करतात; त्यांपैकी फक्त एकच चालवा. तुम्ही स्वतःचे स्टोरेज खाते वापरत असल्यास, तपासा: [फाइल शोधण्याच्या परवानग्या](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), यासह **Storage Blob Data Contributor** अपलोडसाठी.

### नमुना चालवा

प्रत्येक एजंट स्वतःचा स्थानिक DevUI चालवतो. उदाहरणार्थ:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

उघडा `http://localhost:8090`. DevUI ने bearer token मागितल्यास, टर्मिनलमधील **स्थानिक DevUI टोकन** पेस्ट करा; तुमची Azure किंवा GitHub क्रेडेन्शियल्स नव्हे. “AI Engineering Team चे व्यवस्थापन कोण करतो?” असा प्रश्न विचारा आणि उत्तराची [`data/employees.md`](../data/employees.md)शी पडताळणी करा. Ctrl+C वापरून सर्व्हर थांबवा. धडा 3 साठी हाच व्हेक्टर स्टोअर पुन्हा वापरा; अभ्यासक्रम पूर्ण झाल्यावर तो आणि अपलोड केलेली फाइल प्रोजेक्टमधून काढून टाका.

## या धड्यातील एजंट्स

प्रत्येक नमुना हा Microsoft Agent Framework ने तयार केलेला स्वतंत्र एजंट आहे. एकत्रितपणे ते
तुम्ही यामध्ये तयार केलेल्या प्रसंगांची अंमलबजावणी करतात: [धडा 1](../lesson-1-agent-design/README.md):

| नमुना | धडा 1 मधील प्रसंग | वापरलेले टूल | पोर्ट |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | प्रसंग 1 — कर्मचारी शोध | Foundry-होस्ट केलेला **फाइल शोध** व्हेक्टर स्टोअरवरील | 8090 |
| `task-recommendation-agent.py` | प्रसंग 2 — कार्य शिफारस | **GitHub MCP** सर्व्हर (होस्टेड MCP टूल) | 8095 |
| `azure-learning-agent.py` | प्रसंग 3 — कोड सहाय्यक (संशोधन) | **Microsoft Learn MCP** सर्व्हर (होस्टेड MCP टूल) | 8092 |
| `coding-agent.py` | प्रसंग 3 — कोड सहाय्यक (कोड) | कोडिंग मॉडेल थेट; Code Interpreter टूल नाही | 8093 |
| `learning-recommendation-agent.py` | सहाय्यक एजंट | Learn MCP + तर्कशक्ती | 8091 |
| `agent-orchestration.py` | लोक, शिक्षण आणि कोडिंगविषयक प्रश्न योग्य ठिकाणी पाठवतो (GitHub ला कॉल करत नाही) | बहु-एजंट **हँडऑफ** ऑर्केस्ट्रेशन | 8094 |

हँडऑफ वापरून पाहण्यासाठी, सुरू करा `python lesson-2-agent-development/agent-orchestration.py` आणि पोर्ट 8094 उघडा. “HTTP-triggered Azure Function चे Python उदाहरण दाखवा.” असे विचारा. दस्तऐवजीकरणासाठी विनंती शिक्षण एजंटकडे आणि त्यानंतर कोड स्निपेटसाठी कोडिंग एजंटकडे सोपवली जाते का ते पाहा. स्वतः चालवण्यापूर्वी तयार केलेल्या कोडचे पुनरावलोकन करा.

> **कार्य शिफारस एजंटबद्दल टीप.** `task-recommendation-agent.py` ला तुमच्या
> `GITHUB_PERSONAL_ACCESS_TOKEN` मध्ये एक आवश्यक आहे `.env` (येथे तयार करा:
> <https://github.com/settings/personal-access-tokens/new>). तो तुम्ही निर्दिष्ट केलेल्या रिपॉझिटरीमधील डेव्हलपरचे अलीकडील
> GitHub कमिट्स आणि उघड्या इश्यूज वाचतो. मर्यादित परवानग्या असलेले, अल्पकालीन
> फक्त-वाचन टोकन वापरा, ज्याला केवळ इच्छित रिपॉझिटरींचा **Contents** आणि **Issues** प्रवेश द्या.
> एजंट हे टोकन Foundry मार्फत GitHub कडे पाठवतो. ते DevUI मध्ये पेस्ट करू नका.

या प्रक्रियेत चालणाऱ्या एजंट्सची Foundry मधील आवृत्ती असलेल्या संसाधनाशी तुलना करण्यासाठी, पुढे जा: [सेव्ह केलेले prompt agent आणि Microsoft Copilot harness ची उदाहरणे](./saved-agents/README.md). वापरकर्त्याला टाइप करण्याऐवजी एजंटशी बोलू द्यायचे असल्यास, पाहा: [धडा 11: व्हॉइस एजंट्स](../lesson-11-voice-agents/README.md).

## संसाधने

- [Foundry Agent Service चा आढावा](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service मधील prompt agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [prompt agents सोबत Microsoft Copilot harness वापरणे (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ची घोषणा आणि होस्टेड-एजंटची लवचिकता](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio मधील Microsoft Copilot harness द्वारे समर्थित एजंट्स](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot साठी declarative आणि custom engine एजंट्सची तुलना](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework चे Foundry Agent Service सोबत एकत्रीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry मधील भूमिका-आधारित प्रवेश नियंत्रण](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->