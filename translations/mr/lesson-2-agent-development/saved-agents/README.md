# दोन Foundry प्रॉम्प्ट रनटाइमसह तीच ऑनबोर्डिंग टास्क चालवा

एक [जतन केलेला प्रॉम्प्ट एजंट](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) ला तुमच्या Foundry प्रोजेक्टमध्ये नाव आणि आवृत्ती असते. Foundry त्याच्या सूचना चालवते. हे Lesson 2 DevUI नमुन्यापेक्षा वेगळे आहे, जिथे Python मॉडेल कॉल्सचे ऑर्केस्ट्रेशन करते, तसेच [Lesson 4 चा होस्ट केलेला एजंट](../../lesson-4-agentdeployment/README.md)यापेक्षा वेगळे आहे, जिथे Foundry चालवते **तुमचा कोड**.

| हे करून पाहा | कशाकडे लक्ष द्यावे |
| --- | --- |
| [डीफॉल्ट प्रॉम्प्ट रनटाइम](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | आवृत्ती असलेला एजंट चेकलिस्टमधील प्रश्नाचे उत्तर देतो. कंटेनर, कस्टम ऑर्केस्ट्रेशन किंवा हार्नेस टूल्सची गरज नाही. |
| [Microsoft Copilot हार्नेस (पूर्वावलोकन)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | तरीही हा प्रॉम्प्ट एजंटच आहे. तो चेकलिस्ट त्याच्या व्यवस्थापित वर्कस्पेसमध्ये लिहू शकतो आणि पुढील टर्नमध्ये ती वाचू शकतो. चालवण्यासाठी Docker इमेज किंवा स्थानिक हार्नेसची गरज नाही. |

## १. डीफॉल्ट प्रॉम्प्ट एजंट तयार करा

इंस्टॉल करा [रूट आवश्यकता](../../../../requirements.txt)साइन इन करा `az login`आणि कॉपी करा [`.env.example`](../../../../.env.example) मध्ये `.env` रिपॉझिटरी रूटमध्ये. सेट करा `FOUNDRY_PROJECT_ENDPOINT` आणि `FOUNDRY_MODEL` तुमच्या **प्रोजेक्ट** एंडपॉइंट आणि **डिप्लॉयमेंट नाव**. तुमच्या ओळखीला त्या प्रोजेक्टसाठी **Foundry User** प्रवेश आवश्यक आहे.

रिपॉझिटरी रूटमधून:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

हे दिसते का ते पाहा `Created onboarding-…, version …` आणि त्यानंतर रिकामी नसलेली चेकलिस्ट. ही स्क्रिप्ट वैशिष्ट्यपूर्ण नावाचा एजंट तयार करते, संभाषण सुरू करते, एजंटच्या Responses एंडपॉइंटला कॉल करते आणि बाहेर पडताना संभाषण व नमुना एजंट हटवते. SDK चे `allow_preview=True` यामुळे सक्षम होते **एजंट-व्याप्त क्लायंट**; यामुळे Copilot हार्नेस सक्षम होत नाही. या कॉलमुळे मॉडेलचा वापर होतो. साफसफाई होण्यापूर्वी तुम्ही प्रक्रिया थांबवल्यास, Foundry मध्ये फक्त छापलेला नमुना एजंट हटवा.

## २. व्यवस्थापित Copilot हार्नेस वापरून पाहा (सार्वजनिक पूर्वावलोकन)

वापरा **नवीन एजंट नाव**: या पूर्वावलोकनादरम्यान विद्यमान एजंट आवृत्ती बदलून तुम्ही हार्नेस जोडू किंवा काढू शकत नाही. आधी तपासा [समर्थित प्रदेश आणि मॉडेल्स](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) डिप्लॉयमेंटने reasoning आणि tool calling ला समर्थन दिले पाहिजे; स्वतःचे मॉडेल वापरणारी डिप्लॉयमेंट समर्थित नाहीत. या पूर्वावलोकनासाठी उत्पादन SLA नाही.

वापरा **विद्यमान शिक्षण प्रोजेक्ट** आणि मॉडेल डिप्लॉयमेंट. इंस्टॉल करा [azd आणि Foundry विस्तार](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)साइन इन करा `azd auth login`आणि उघडा `managed-harness` टर्मिनलमध्ये. त्या शेलसाठी पूर्वावलोकन सक्षम करा:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash मध्ये, वापरा `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. azd पर्यावरण स्पष्टपणे सेट करा: ते रिपॉझिटरीच्या Python पासून `.env`वेगळे आहे. खालील प्लेसहोल्डर्स तुमच्या विद्यमान मूल्यांनी बदला. जर `onboarding-checklist` आधीच वापरलेले असेल, तर सेवेचे `name` यामधील `azure.yaml` डिप्लॉयमेंटपूर्वी नवीन नावावर बदला.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

प्रकाशित आवृत्ती तपासा: तिच्या व्याख्येमध्ये असावे `kind: prompt`, `harness.type: microsoft_copilot_preview`, आणि हार्नेस टूलसेटमध्ये फक्त फाइल वाचणे/आणि लिहिणे सक्षम असावे. या उदाहरणाला शेल, वेब प्रवेश, सबएजंट्स किंवा टूल कनेक्शनची गरज नाही.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

फाइल लिहिल्याचा केवळ दावा न पाहता, प्रतिसाद ट्रेसमधील फाइल ऑपरेशन्स तपासा. SDK आउटपुटमध्ये, ती `function_call` यांसारख्या आयटम्स असतात `create` आणि `view`, आणि प्रत्येकानंतर `function_call_output`असते. दुसऱ्या टर्नमध्ये **तेच संभाषण**. वापरले पाहिजे. नवीन संभाषणाला स्वतंत्र वर्कस्पेस मिळते आणि ते फाइल पाहू शकत नाही; हा टिकाऊ दस्तऐवज-साठा नाही. SDK कोडमध्ये, प्रत्येक विनंतीसाठी एजंटचा **चा** Responses एंडपॉइंट आणि स्पष्ट संभाषण वापरा. येथे प्रोजेक्ट-स्तरीय Responses एंडपॉइंट पर्यायी नाही.

चेकलिस्ट मजकूर म्हणून परत वाचणे आणि डाउनलोड करता येणारी फाइल परत देणे या वेगळ्या गोष्टी आहेत. तयार केलेल्या फाइल्स परत देण्यासाठी किंवा Toolbox वापरण्यासाठी, **एजंट ओळख** लाही प्रोजेक्टवरील Foundry User परवानगी आवश्यक आहे; ती फक्त विकासकाला देणे पुरेसे नाही. या लॅबला यांपैकी कोणत्याही क्षमतेची गरज नाही.

पूर्ण झाल्यावर, चालवा `azd ai agent delete` या उदाहरणाच्या डिरेक्टरीमध्ये. पुष्टीकरण प्रॉम्प्टमधील लक्ष्याचे नाव तपासा; **नका** सामायिक प्रोजेक्ट किंवा रिसोर्स ग्रुप हटवू. स्क्रिप्टमध्ये, `--no-prompt` लाही आवश्यक आहे `--force` स्पष्ट संमती म्हणून. पहा [Copilot हार्नेस वापरणे](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) सध्याच्या टूल, फाइल, ओळख आणि पूर्वावलोकन मर्यादांसाठी.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->