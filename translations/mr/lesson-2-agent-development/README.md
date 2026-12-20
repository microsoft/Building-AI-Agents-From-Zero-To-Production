# धडा २: एजंट विकास

धडा १ मध्ये तुम्ही ऑनबोर्डिंगमधील प्रश्नांची साधनांशी सांगड घातली. येथे तुम्ही तुमचा पहिला स्थानिक एजंट कॉन्फिगर कराल, कर्मचारी निर्देशिकेतील माहितीसह उत्तराची पडताळणी कराल आणि समन्वयक विनंती तज्ज्ञ एजंटकडे कशी सोपवतो ते पाहाल.

## साधने आणि सेटअप सूचना

### Microsoft Foundry

नमुने तुमच्या Python प्रक्रियेत चालतात आणि वापरतात [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) मॉडेल इन्फरन्स आणि होस्ट केलेल्या साधनांसाठी. त्यांचा DevUI उघडल्याने एजंट तैनात होत नाही. संदेश पाठवणे आणि फाइल साठवणे यासाठी शुल्क लागू शकते.

### OpenAI मॉडेल्स

या अभ्यासक्रमातील एजंट कोड नमुने OpenAI मॉडेल्सचा वापर करण्यासाठी सेट केले आहेत, ते उपलब्ध करून दिले जातात [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

अनुसरण करा [Microsoft Foundry संसाधने सेट अप करा](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) तैनात करण्यासाठी `gpt-5.1` चॅटसाठी. कोडिंगच्या विनंत्यांसाठी, त्याच प्रोजेक्टमध्ये हे देखील तैनात करा `gpt-5-codex` नोंद करून ठेवा **तैनातीची नावे**, जी मॉडेलच्या नावांपेक्षा वेगळी असू शकतात.

### Microsoft Agent Framework

आधी सांगितल्याप्रमाणे, आपण वापरणार आहोत [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) आपले AI एजंट तयार करण्यासाठी आणि त्यांचे समन्वयन करण्यासाठी.

रिपॉझिटरीच्या मूळ निर्देशिकेतून, तयार करा **Python 3.12 किंवा त्यानंतरची आवृत्ती** आभासी वातावरण आणि ते सक्रिय करा. त्यानंतर अभ्यासक्रमासाठी निश्चित केलेली पॅकेजेस स्थापित करा:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure सह प्रमाणीकरण करा

एजंट Azure CLI क्रेडेन्शियल्स वापरून Microsoft Foundry सह प्रमाणीकरण करतात
(`AzureCliCredential`)म्हणून, कोणताही नमुना चालवण्यापूर्वी तुम्ही साइन इन केलेले असणे आवश्यक आहे:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

तुमच्या खात्याला Foundry प्रोजेक्टमध्ये **Foundry User** भूमिका दिलेली आहे याची खात्री करा, जेणेकरून ते एजंट तयार करू शकेल
आणि त्यांची चाचणी करू शकेल. या भूमिकेला पूर्वी असे म्हटले जात असे **Azure AI User**; तिचा भूमिका ID आणि मुख्य
परवानग्या बदललेल्या नाहीत. पहा [Foundry मधील भूमिका-आधारित प्रवेश नियंत्रण](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
नाव बदलण्याची प्रक्रिया सुरू असताना पोर्टलमध्ये अजूनही जुने नाव दिसत असल्यास.

### .env व्हेरिएबल्स सेटअप करा

या अभ्यासक्रमातील कोड नमुने चालवण्यासाठी, तुम्हाला तयार करावी लागेल `.env` या प्रोजेक्टच्या मूळ निर्देशिकेत एक फाइल. 

हे सोपे करण्यासाठी, तुम्ही दिलेली `.env.example` फाइल कॉपी करू शकता:

```bash
cp .env.example .env
``` 

ही तैनाती सेटिंग्ज भरा:

| व्हेरिएबल | ते काय आहे | ते कुठे मिळेल |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | तुमच्या Foundry **प्रोजेक्टचा** एंडपॉइंट, ज्याचा शेवट `/api/projects/<project>` | Foundry पोर्टल → तुमचा प्रोजेक्ट → **आढावा** → *एंडपॉइंट्स* |
| `FOUNDRY_MODEL` | तुमचे एजंट ज्या मॉडेल तैनातीवर चालतात तिचे नाव (उदाहरणार्थ `gpt-5.1`) | Foundry पोर्टल → **मॉडेल्स + एंडपॉइंट्स** |
| `FOUNDRY_CODING_MODEL` | कोडिंगसाठी वापरली जाणारी तैनाती (डीफॉल्टने असे असते `gpt-5-codex`) | तोच प्रोजेक्ट → **मॉडेल्स + एंडपॉइंट्स** |

### कर्मचारी व्हेक्टर स्टोअर तयार करा

कर्मचारी एजंट, हस्तांतरण कार्यप्रवाह आणि धडा ३ हे एका कर्मचारी निर्देशिकेत शोध घेतात; ती निर्देशिका येथे साठवलेली असते
Microsoft Foundry **व्हेक्टर स्टोअर**. ते एकदाच तयार करा आणि ते दाखवणारा ID तुमच्या `.env`
मध्ये असे म्हणून कॉपी करा `VECTOR_STORE_ID` (रिपॉझिटरीच्या मूळ निर्देशिकेतून चालवा, म्हणजे त्याला तुमचे सेटअप सापडेल `.env`):

```bash
python setup_vector_store.py
```

दोन्ही सेटअप एंट्री पॉइंट्स समान अपलोड करतात [`data/employees.md`](../data/employees.md) नवीन स्टोअरमध्ये; त्यांपैकी फक्त एकच चालवा. तुम्ही स्वतःचे स्टोरेज खाते वापरत असल्यास, तपासा [फाइल शोध परवानग्या](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)ज्यामध्ये यांचाही समावेश आहे **Storage Blob Data Contributor** अपलोडसाठी.

### नमुना चालवा

प्रत्येक एजंट स्वतःचा स्थानिक DevUI चालवतो. उदाहरणार्थ:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

उघडा `http://localhost:8090`. DevUI ने bearer token मागितल्यास, Azure किंवा GitHub क्रेडेन्शियल्स नव्हे, तर टर्मिनलमधील **स्थानिक DevUI टोकन** पेस्ट करा. “AI Engineering Team चे व्यवस्थापक कोण आहेत?” असा प्रश्न विचारा आणि उत्तराची पडताळणी करा [`data/employees.md`](../data/employees.md). Ctrl+C वापरून सर्व्हर थांबवा. धडा ३ साठी हेच व्हेक्टर स्टोअर पुन्हा वापरा; अभ्यासक्रम पूर्ण झाल्यावर ते आणि अपलोड केलेली फाइल प्रोजेक्टमधून काढून टाका.

## या धड्यातील एजंट

प्रत्येक नमुना Microsoft Agent Framework वापरून तयार केलेला स्वतंत्र एजंट आहे. एकत्रितपणे, ते
तुम्ही तयार केलेल्या परिस्थितींची अंमलबजावणी करतात [धडा १](../lesson-1-agent-design/README.md):

| नमुना | धडा १ मधील परिस्थिती | वापरलेले साधन | पोर्ट |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | परिस्थिती १ — कर्मचारी शोध | Foundry द्वारे होस्ट केलेला **फाइल शोध** व्हेक्टर स्टोअरवरील | 8090 |
| `task-recommendation-agent.py` | परिस्थिती २ — कार्य शिफारस | **GitHub MCP** सर्व्हर (होस्ट केलेले MCP साधन) | 8095 |
| `azure-learning-agent.py` | परिस्थिती ३ — कोड सहाय्यक (संशोधन) | **Microsoft Learn MCP** सर्व्हर (होस्ट केलेले MCP साधन) | 8092 |
| `coding-agent.py` | परिस्थिती ३ — कोड सहाय्यक (कोड) | कोड इंटरप्रिटर साधनाशिवाय थेट कोडिंग मॉडेल | 8093 |
| `learning-recommendation-agent.py` | सहाय्यक एजंट | Learn MCP + तर्कशक्ती | 8091 |
| `agent-orchestration.py` | लोक, शिक्षण आणि कोडिंगविषयक प्रश्न योग्य ठिकाणी पाठवतो (GitHub ला कॉल करत नाही) | बहु-एजंट **हस्तांतरण** समन्वयन | 8094 |

हस्तांतरण वापरून पाहण्यासाठी, सुरू करा `python lesson-2-agent-development/agent-orchestration.py` आणि पोर्ट 8094 उघडा. “HTTP-triggered Azure Function चे Python उदाहरण दाखवा.” असे विचारा. प्रथम दस्तऐवजीकरणासाठी शिक्षण एजंटकडे आणि नंतर कोड स्निपेटसाठी कोडिंग एजंटकडे विनंती सोपवली जाते का ते पाहा. तयार केलेला कोड स्वतः चालवण्यापूर्वी तपासा.

> **कार्य शिफारस एजंटविषयी टीप.** `task-recommendation-agent.py` यासाठी आवश्यक आहे
> `GITHUB_PERSONAL_ACCESS_TOKEN` तुमच्या `.env` (येथे एक तयार करा
> <https://github.com/settings/personal-access-tokens/new>). तो तुम्ही निर्दिष्ट केलेल्या रिपॉझिटरीतील विकसकाचे अलीकडील
> GitHub कमिट्स आणि उघडे इश्यू वाचतो. मर्यादित व्याप्तीचे, अल्पकालीन
> फक्त-वाचनासाठी प्रवेश असलेले टोकन वापरा **Contents** आणि **Issues** यांचा प्रवेश फक्त इच्छित रिपॉझिटरीजपुरता मर्यादित ठेवा.
> एजंट Foundry द्वारे टोकन GitHub कडे पाठवतो. ते DevUI मध्ये पेस्ट करू नका.

या प्रक्रियेतील एजंट्सची Foundry मधील आवृत्ती नियंत्रण असलेल्या संसाधनाशी तुलना करण्यासाठी, पुढे जा [जतन केलेल्या प्रॉम्प्ट एजंट आणि Microsoft Copilot harness उदाहरणांकडे](./saved-agents/README.md). वापरकर्त्याला टाइप करण्याऐवजी एजंटशी बोलू द्यायचे असल्यास, पहा [धडा ११: व्हॉइस एजंट](../lesson-11-voice-agents/README.md).

## संसाधने

- [Foundry Agent Service चा आढावा](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service मधील प्रॉम्प्ट एजंट](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [प्रॉम्प्ट एजंटसह Microsoft Copilot harness वापरा (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ची घोषणा आणि होस्ट केलेल्या एजंटची लवचिकता](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio मधील Microsoft Copilot harness द्वारे समर्थित एजंट](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot साठी घोषणात्मक आणि कस्टम इंजिन एजंट्सची तुलना करा](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service सह Microsoft Agent Framework चे एकत्रीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry मधील भूमिका-आधारित प्रवेश नियंत्रण](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->