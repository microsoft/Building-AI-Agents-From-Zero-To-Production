# पाठ 12: प्रोडक्शन में एजेंटों की निगरानी करें (ट्रेसिंग, KQL, सतत मूल्यांकन)

> **स्थिति:** 10 दिसंबर 2026 को जाँचा गया। सर्वर-साइड ट्रेसिंग आम तौर पर उपलब्ध है; क्लाइंट-साइड
> ट्रेसिंग, सतत मूल्यांकन और मूल्यांकन अलर्ट **(पूर्वावलोकन)**. चलाए गए चरण
> लाइव Microsoft Foundry प्रोजेक्ट के विरुद्ध **क्या सत्यापित है**.

[पाठ 3](../lesson-3-agent-evals/README.md) ने आपको लॉन्च से पहले एजेंट का मूल्यांकन करना सिखाया और
ऑब्ज़र्वेबिलिटी का परिचय दिया। यह पाठ इस बारे में है कि लॉन्च **के बाद**: आपको पता चलता है कि वास्तविक उपयोगकर्ता क्या
अनुभव करते हैं, यह कितना तेज़ और महँगा है, और क्या गुणवत्ता में गिरावट आ रही है—वह भी लॉग को हाथ से पढ़े बिना।

## आप क्या सीखेंगे

- Foundry प्रोजेक्ट से workspace-आधारित **Application Insights** संसाधन कनेक्ट करें, ताकि हर एजेंट रन ट्रेस तैयार करे।
- जोड़ें **क्लाइंट-साइड ट्रेसिंग** (पूर्वावलोकन) ताकि आपका अपना कोड और एजेंट रन एक ही ट्रेस ID साझा करें।
- टेलीमेट्री को **KQL**: से क्वेरी करें: हाल के रन, विलंबता पर्सेंटाइल, त्रुटि दर, टोकन उपयोग और लागत।
- एक **सतत मूल्यांकन नियम** (पूर्वावलोकन) संलग्न करें, ताकि लाइव प्रतिक्रियाओं के नमूने का अपने-आप स्कोर किया जाए, फिर स्कोर देखें।
- जानें कि `azd ai agent monitor` क्या करता है (केवल होस्ट किए गए एजेंटों के लिए) और अलर्ट की भूमिका कहाँ है।

## पूर्वापेक्षाएँ

- पाठ 1-3 पूरे हों; Microsoft Foundry प्रोजेक्ट में `gpt-5.1` परिनियोजन हो; `az login` पूरा हो।
- Python 3.12+ और `pip install -r requirements.txt` रिपॉज़िटरी के मूल फ़ोल्डर में, साथ ही
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights संसाधन और Log Analytics workspace बनाने के अधिकार, **Log Analytics Reader**
  क्वेरी चलाने के लिए उन पर, और **Foundry User** प्रोजेक्ट की प्रबंधित पहचान के लिए (जो मूल्यांकन नियमों के लिए आवश्यक है).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` और प्लेसहोल्डर भरें।

## 1. Application Insights को प्रोजेक्ट से कनेक्ट करें

Log Analytics workspace और workspace-आधारित Application Insights संसाधन बनाएँ, फिर उन्हें कनेक्ट करें:
Foundry पोर्टल में चुनें **संचालन > व्यवस्थापन** (या **बनाएँ > एजेंट > ट्रेस**) और **कनेक्ट करें** एक
Application Insights संसाधन। इसके बाद प्रॉम्प्ट और होस्ट किए गए एजेंटों के सर्वर-साइड ट्रेस अपने-आप वहाँ पहुँचते हैं;
आपको कोई कोड जोड़ने की ज़रूरत नहीं है।

पोर्टल यह काम एक क्लिक में करता है। इसे स्क्रिप्ट से करने के लिए, संसाधन बनाएँ `az`के साथ, फिर प्रोजेक्ट का
श्रेणी वाला कनेक्शन जोड़ें `AppInsights` (ARM में यह कनेक्शन प्रोजेक्ट का चाइल्ड होता है):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

कनेक्शन स्ट्रिंग को इसमें रखें `.env` के रूप में `APPLICATIONINSIGHTS_CONNECTION_STRING` और कंपोनेंट की ARM ID को इसमें रखें
`APPINSIGHTS_RESOURCE_ID`। App Insights संसाधन बनाने पर आपके संसाधन समूह में एक *विफलता विसंगतियाँ* स्मार्ट-डिटेक्टर
अलर्ट नियम भी बनता है; इसे इसमें याद रखें [सफ़ाई](#clean-up).

## 2. एजेंट बनाएँ और ट्रेस उत्सर्जित करें

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (क्लाइंट-साइड ट्रेसिंग, **पूर्वावलोकन**) Azure Monitor exporter कॉन्फ़िगर करता है, प्रोजेक्ट Responses endpoint के ज़रिए तीन
प्रश्न पूछता है और एक **ट्रेस ID**. अनुरोधों को
प्रोजेक्ट endpoint से जाना चाहिए, जिसमें `agent_reference`हो; अन्यथा सतत मूल्यांकन उन्हें नहीं देख पाएगा।
प्रॉम्प्ट और उत्तर **नहीं** रिकॉर्ड किए जाते, जब तक आप यह पास न करें `--record-content`; इसका उपयोग केवल विकास के दौरान करें।
`--entra-auth` कनेक्शन-स्ट्रिंग कुंजी के बजाय आपकी Entra पहचान से निर्यात करता है (लाइव में सत्यापित नहीं).

टेलीमेट्री को Application Insights में दिखने में कुछ मिनट लगते हैं। एक बार प्रतीक्षा करें, फिर क्वेरी करें। Application Insights
कनेक्ट करने के तुरंत बाद, सेवा को सर्वर-साइड स्पैन वहाँ भेजना शुरू करने में कई मिनट लग सकते हैं:
लाइव जाँच में, कनेक्ट करने के तुरंत बाद भेजे गए पहले तीन रन में केवल क्लाइंट-साइड स्पैन आए, और
बाद में भेजे गए रन में दोनों प्रकार के स्पैन आए। अगर सर्वर-साइड स्पैन न दिखें, तो थोड़ी देर बाद और प्रश्न भेजें।

## 3. KQL से टेलीमेट्री क्वेरी करें

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

ऊपर दी गई कीमतें प्लेसहोल्डर हैं; Foundry मूल्य निर्धारण पृष्ठ से मौजूदा आँकड़े लें।
एजेंट स्पैन इस `dependencies` तालिका में आते हैं। क्वेरी में उपयोग किए गए फ़ील्ड, जिन्हें लाइव रन में देखा गया:

| फ़ील्ड `customDimensions` | अर्थ |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | किस एजेंट और संस्करण ने स्पैन बनाया |
| `gen_ai.request.model`, `gen_ai.response.model` | अनुरोधित मॉडल और उत्तर देने वाला मॉडल (प्रतिक्रिया में तारीख का प्रत्यय होता है) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | प्रति मॉडल कॉल टोकन, `chat` स्पैन पर |
| `gen_ai.conversation.id`, `gen_ai.response.id` | किसी ट्रेस को बातचीत या प्रतिक्रिया से जोड़ें |

दो बातें लोगों को चौंकाती हैं:

- **हर रन दो बार दिखाई देता है.** सेवा उत्सर्जित करती है `invoke_agent <name>:<version>` और, क्लाइंट-साइड ट्रेसिंग के साथ,
  आपकी प्रक्रिया उत्सर्जित करती है `invoke_agent <name>`। सेवा स्पैन में `gen_ai.agent.version`होता है; रन, मात्रा और
  त्रुटि क्वेरी में केवल उसी को रखा जाता है, ताकि हर रन की गिनती एक बार हो।
- **मॉडल के नाम में तारीख का प्रत्यय होता है** (उदाहरण के लिए `gpt-5.1-2025-11-13`), इसलिए मॉडल के आधार पर समूह बनाएँ, परिनियोजन नाम के आधार पर नहीं।

लाइव रन में देखा गया (3 प्रश्न): `chat` लगभग 1.7 सेकंड p50, सेवा `invoke_agent` लगभग 2.5 सेकंड p50, और
266 इनपुट तथा 505 आउटपुट टोकन। त्रुटि क्वेरी ने कोई पंक्ति नहीं लौटाई, क्योंकि कुछ भी विफल नहीं हुआ। टूल-कॉल
विफलता क्वेरी (`execute_tool`) इसी तरह लिखी जाती हैं, लेकिन वे **लाइव में सत्यापित नहीं**: डेमो एजेंट में कोई टूल नहीं है।

## 4. सतत मूल्यांकन से लाइव ट्रैफ़िक का स्कोर करें (पूर्वावलोकन)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

नियम इसके आधार पर सक्रिय होता है `responseCompleted`, प्रतिक्रियाओं का एक प्रतिशत नमूने में लेता है (`--sampling-rate`) और लागत की सीमा तय करता है
`--max-hourly-runs` (सेवा का डिफ़ॉल्ट एक घंटे में 100 रन है)। हर नमूना ली गई प्रतिक्रिया एक मूल्यांकन
रन बन जाती है, जिसका मूल्यांकनकर्ताओं द्वारा स्कोर किया जाता है (डिफ़ॉल्ट: प्रासंगिकता, कार्य-पालन, हिंसा)। वास्तविक
ट्रैफ़िक में नमूने की दर कम रखें। एक `scheduled` वैरिएंट (`--interval-hours`, `--max-traces`) टाइमर के आधार पर हाल के ट्रेस का स्कोर करता है; यह
**पूर्वावलोकन** है और **लाइव में सत्यापित नहीं**.

लाइव परिणाम: तीन प्रतिक्रियाओं से तीन रन पूरे हुए। एजेंट ने जिस विषय-बाह्य अनुरोध को सही ढंग से
अस्वीकार किया, उसे प्रासंगिकता में 1.0 का स्कोर मिला और वह उस सीमा पर विफल रहा। इससे याद रहता है कि कार्रवाई करने से पहले
विफलताओं को पढ़ें: अस्वीकार करना सही व्यवहार हो सकता है।

**कौन-सा API??** पाठ में `openai_client.evals.create` के साथ `project_client.evaluation_rules.create_or_update`
का उपयोग किया गया है, क्योंकि आज Learn का सतत-मूल्यांकन पृष्ठ यही दस्तावेज़ करता है। OpenAI SDK एक संदेश दिखाता है
`DeprecationWarning` कि Evals API अप्रचलित है, और Learn में उसका उल्लेख नहीं है। इस पर काम शुरू करने से पहले
पृष्ठ फिर से जाँचें; यह पाठ किसी विकल्प का अनुमान नहीं लगाता।

## 5. लाइव लॉग को इससे देखें `azd ai agent monitor`

किसी **होस्ट किए गए** एजेंट के लिए (पाठ 4, 5 और 8 में) आप कंटेनर लॉग स्ट्रीम कर सकते हैं:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

यह इस पाठ के प्रॉम्प्ट एजेंट के लिए काम नहीं करता। फ़्लैग की जाँच इनके विरुद्ध की गई थी `azd ai agent monitor
--help` (azd agents 1.3.1) लेकिन कमांड को **लाइव में सत्यापित नहीं किया गया**.

## 6. अलर्ट और डैशबोर्ड (आगे कहाँ जाएँ)

लाइव में सत्यापित नहीं, सिवाय इसके कि Application Insights बनाने पर एक *विफलता विसंगतियाँ* अलर्ट नियम भी बनता है।
Foundry का **बनाएँ > एजेंट > निगरानी** टैब में आवर्ती मूल्यांकन, निर्धारित रेड टीमिंग (पूर्वावलोकन)
और मूल्यांकन अलर्ट (पूर्वावलोकन)दिखते हैं। अपने KQL पर Azure Monitor अलर्ट नियम, (उदाहरण के लिए, त्रुटि दर इस सीमा से ऊपर
होने पर) अगला चरण हैं; इन्हें इसमें दी गई क्वेरी से बनाएँ `kql_queries.py`.

## क्या सत्यापित है

10 दिसंबर 2026 को azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 और openai 3.63.0 के साथ, लाइव प्रोजेक्ट के विरुद्ध सत्यापित:
संसाधन बनाना, प्रोजेक्ट कनेक्शन, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` और `errors` जिसमें अंतिम फ़िल्टर यह था `gen_ai.agent.version`, जाँचा गया
दोनों प्रकार के स्पैन की कच्ची गिनती के विरुद्ध; `trace`, `latency` और `tokens` पहले के एक रन पर),
`create_evaluation_rule.py` (मूल्यांकनकर्ता, सतत, सूची, परिणाम, रोकें, फिर शुरू करें, हटाएँ) और सफ़ाई।
क्वेरी `errors` ने कोई पंक्ति नहीं लौटाई, क्योंकि कुछ भी विफल नहीं हुआ; इसलिए विफलता वाला रास्ता लाइव में जाँचा नहीं गया।
**लाइव में सत्यापित नहीं:** निर्धारित नियम, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
टूल-कॉल विफलता क्वेरी, अलर्ट नियम और पोर्टल दृश्य।
`tests/test_production_monitoring.py` के ऑफ़लाइन परीक्षणों के लिए नेटवर्क की ज़रूरत नहीं है।

## सफ़ाई

इस क्रम में हटाएँ। पहले निर्धारित नियम, ताकि उनके लिए शुल्क लगना बंद हो:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## समस्या निवारण

| लक्षण | समाधान |
|---|---|
| क्वेरी कोई पंक्ति नहीं लौटातीं | रन के बाद कुछ मिनट प्रतीक्षा करें; समय सीमा और `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | धीमी मशीन; सेट करें `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| मूल्यांकन रन विफल स्थिति में समाप्त होते हैं | किसी `agent_reference`. |
| मूल्यांकन नियम की अनुमति नहीं मिलती | प्रोजेक्ट की प्रबंधित पहचान को दें **Foundry User** Foundry संसाधन पर। |
| क्वेरी निषिद्ध है | जोड़ें **Log Analytics Reader** (और सुरक्षित तालिकाओं के लिए Privileged Monitoring Data Reader). |
| क्वेरी API से HTTP 429 | हेल्पर प्रतीक्षा करके फिर कोशिश करता है; समय सीमा घटाएँ। |
| गिनतियाँ दोगुनी दिखती हैं | आप क्लाइंट और सेवा दोनों के स्पैन गिन रहे हैं; फ़िल्टर लगाएँ `gen_ai.agent.version`. |

## स्रोत

- [Foundry एजेंटों के लिए ट्रेसिंग सेट अप करें](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [क्लाइंट-साइड ट्रेसिंग (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [सतत और निर्धारित मूल्यांकन (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [एजेंट निगरानी डैशबोर्ड](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## अगले चरण

- एजेंट को बेहतर बनाने के लिए इन संकेतों का उपयोग करें [पाठ 9](../../../lesson-9-agent-optimizer).
- मूल्यांकन के आधार पर रिलीज़ को मंज़ूरी दें और सुरक्षित रूप से जारी करें [पाठ 13](../../../lesson-13-agent-cicd).
- इसके साथ आवर्ती या इवेंट-आधारित रन निर्धारित करें [पाठ 10: रूटीन](../lesson-10-routines/README.md) (पूर्वावलोकन).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->