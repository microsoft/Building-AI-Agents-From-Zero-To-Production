# पाठ 12: प्रोडक्शन में एजेंटों की निगरानी (ट्रेसिंग, KQL, निरंतर मूल्यांकन)

> **स्थिति:** 10 दिसंबर 2026 को जाँचा गया। सर्वर-साइड ट्रेसिंग सामान्य उपलब्धता में है; क्लाइंट-साइड
> ट्रेसिंग, निरंतर मूल्यांकन और मूल्यांकन अलर्ट **(पूर्वावलोकन)**. चलाए गए चरण
> लाइव Microsoft Foundry प्रोजेक्ट पर **क्या सत्यापित है**.

[पाठ 3](../lesson-3-agent-evals/README.md) ने आपको लॉन्च से पहले एजेंट का मूल्यांकन करना सिखाया और
ऑब्ज़र्वेबिलिटी का परिचय दिया। यह पाठ **लॉन्च के बाद**: आप जान पाते हैं कि वास्तविक उपयोगकर्ता क्या
अनुभव करते हैं, इसमें कितना समय और लागत आती है, और गुणवत्ता में गिरावट तो नहीं आ रही—वह भी लॉग को हाथ से पढ़े बिना।

## आप क्या सीखेंगे

- किसी workspace-based **Application Insights** संसाधन को Foundry प्रोजेक्ट से जोड़ें, ताकि एजेंट के हर रन से ट्रेस बनें।
- जोड़ें **क्लाइंट-साइड ट्रेसिंग** (पूर्वावलोकन) ताकि आपका अपना कोड और एजेंट रन एक ही ट्रेस ID साझा करें।
- टेलीमेट्री को **KQL**: से क्वेरी करें: हाल के रन, लेटेंसी पर्सेंटाइल, त्रुटि दर, टोकन उपयोग और लागत।
- एक **निरंतर मूल्यांकन नियम** (पूर्वावलोकन) संलग्न करें, ताकि लाइव प्रतिक्रियाओं के एक नमूने का अपने-आप स्कोर किया जाए, फिर स्कोर देखें।
- जानें कि `azd ai agent monitor` क्या करता है (केवल होस्ट किए गए एजेंटों के लिए) और अलर्ट की भूमिका कहाँ है।

## पूर्वापेक्षाएँ

- पाठ 1-3 पूरे हों; Microsoft Foundry प्रोजेक्ट में `gpt-5.1` डिप्लॉयमेंट हो; `az login` पूरा हो।
- Python 3.12+ और `pip install -r requirements.txt` रिपॉज़िटरी के रूट में, साथ ही
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights संसाधन और Log Analytics workspace बनाने के अधिकार, **Log Analytics Reader**
  क्वेरी चलाने के लिए उन पर, और **Foundry User** प्रोजेक्ट की managed identity के लिए (जो मूल्यांकन नियमों के लिए आवश्यक है).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` और प्लेसहोल्डर भरें।

## 1. Application Insights को प्रोजेक्ट से जोड़ें

एक Log Analytics workspace और workspace-based Application Insights संसाधन बनाएँ, फिर उन्हें कनेक्ट करें:
Foundry पोर्टल में चुनें **संचालन > व्यवस्थापन** (या **बनाएँ > एजेंट > ट्रेस**) और **कनेक्ट करें** एक
Application Insights संसाधन। इसके बाद प्रॉम्प्ट और होस्ट किए गए एजेंटों के सर्वर-साइड ट्रेस अपने-आप वहाँ पहुँचते हैं;
आपको कोई कोड जोड़ने की ज़रूरत नहीं है।

पोर्टल यह काम एक क्लिक में करता है। इसे स्क्रिप्ट से करने के लिए, संसाधन बनाएँ `az`का उपयोग करके, फिर प्रोजेक्ट का
कनेक्शन जोड़ें `AppInsights` (कनेक्शन, ARM में प्रोजेक्ट का चाइल्ड होता है):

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

कनेक्शन स्ट्रिंग यहाँ रखें `.env` को `APPLICATIONINSIGHTS_CONNECTION_STRING` के रूप में और कॉम्पोनेंट का ARM ID यहाँ
`APPINSIGHTS_RESOURCE_ID`के रूप में रखें। App Insights संसाधन बनाने पर आपके संसाधन समूह में एक *विफलता विसंगतियाँ* स्मार्ट-डिटेक्टर
अलर्ट नियम भी बनता है; इसे अपने [सफ़ाई](#clean-up).

## 2. एजेंट बनाएँ और ट्रेस भेजें

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (क्लाइंट-साइड ट्रेसिंग, **पूर्वावलोकन**) Azure Monitor एक्सपोर्टर कॉन्फ़िगर करता है, तीन
प्रोजेक्ट Responses एंडपॉइंट के ज़रिए प्रश्न पूछता है और **ट्रेस ID**. अनुरोधों को
एंडपॉइंट से होकर जाना चाहिए, जिसमें `agent_reference`हो; वरना निरंतर मूल्यांकन उन्हें नहीं देख पाएगा।
प्रॉम्प्ट और जवाब **नहीं** रिकॉर्ड किए जाते, जब तक आप `--record-content`पास न करें; इसका उपयोग केवल डेवलपमेंट में करें।
`--entra-auth` कनेक्शन-स्ट्रिंग की के बजाय आपकी Entra पहचान का उपयोग करके एक्सपोर्ट करता है (लाइव सत्यापित नहीं).

Application Insights में टेलीमेट्री दिखने में कुछ मिनट लगते हैं। एक बार प्रतीक्षा करें, फिर क्वेरी करें। Application Insights
कनेक्ट करने के तुरंत बाद, सेवा को सर्वर-साइड स्पैन वहाँ भेजना शुरू करने में कई मिनट लग सकते हैं:
लाइव जाँच में, कनेक्ट करने के तुरंत बाद भेजे गए पहले तीन रन में केवल क्लाइंट-साइड स्पैन आए, और
बाद में भेजे गए रन में दोनों आए। अगर सर्वर-साइड स्पैन न दिखें, तो थोड़ी देर बाद और प्रश्न भेजें।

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

ऊपर दी गई कीमतें उदाहरण के लिए हैं; Foundry मूल्य निर्धारण पृष्ठ के वर्तमान आँकड़ों का उपयोग करें।
एजेंट स्पैन `dependencies` टेबल में आते हैं। क्वेरी में उपयोग किए गए फ़ील्ड, जिन्हें लाइव रन में देखा गया:

| फ़ील्ड `customDimensions` | अर्थ |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | किस एजेंट और संस्करण ने स्पैन बनाया |
| `gen_ai.request.model`, `gen_ai.response.model` | अनुरोधित मॉडल और जवाब देने वाला मॉडल (जवाब में तारीख का प्रत्यय होता है) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | हर मॉडल कॉल के टोकन, `chat` स्पैन पर |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ट्रेस को बातचीत या जवाब से जोड़ें |

दो बातें लोगों को अक्सर चौंकाती हैं:

- **हर रन दो बार दिखता है.** सेवा भेजती है `invoke_agent <name>:<version>` और, क्लाइंट-साइड ट्रेसिंग के साथ,
  आपकी प्रक्रिया भेजती है `invoke_agent <name>`. सेवा स्पैन में `gen_ai.agent.version`होता है; रन, मात्रा और
  त्रुटि वाली क्वेरी में केवल वही रखा जाता है, ताकि हर रन की गिनती एक बार हो।
- **मॉडल के नाम में तारीख का प्रत्यय होता है** (उदाहरण के लिए `gpt-5.1-2025-11-13`), इसलिए मॉडल के आधार पर समूह बनाएँ, डिप्लॉयमेंट नाम के आधार पर नहीं।

लाइव रन में देखा गया (3 प्रश्न): `chat` p50 लगभग 1.7 सेकंड, सेवा `invoke_agent` p50 लगभग 2.5 सेकंड, और
266 इनपुट और 505 आउटपुट टोकन। त्रुटि क्वेरी में कोई पंक्ति नहीं आई, क्योंकि कुछ भी विफल नहीं हुआ। टूल-कॉल
विफलता संबंधी क्वेरी (`execute_tool`) इसी तरह लिखी जाती हैं, लेकिन **लाइव सत्यापित नहीं**: डेमो एजेंट में कोई टूल नहीं है।

## 4. निरंतर मूल्यांकन से लाइव ट्रैफ़िक का स्कोर करें (पूर्वावलोकन)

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

नियम इस पर चलता है `responseCompleted`, प्रतिक्रियाओं का एक प्रतिशत नमूने के रूप में लेता है (`--sampling-rate`) और लागत को सीमित करता है
`--max-hourly-runs` (सेवा का डिफ़ॉल्ट एक घंटे में 100 रन है). हर नमूना ली गई प्रतिक्रिया एक मूल्यांकन
रन बन जाती है, जिसका मूल्यांकनकर्ता स्कोर करते हैं (डिफ़ॉल्ट: प्रासंगिकता, कार्य-अनुपालन, हिंसा). वास्तविक
ट्रैफ़िक में नमूना लेने की दर कम रखें। एक `scheduled` वेरिएंट (`--interval-hours`, `--max-traces`) हाल के ट्रेस का समयबद्ध अंतराल पर स्कोर करता है; यह
**पूर्वावलोकन में है** और इसे **लाइव सत्यापित नहीं किया गया**.

लाइव परिणाम: तीन प्रतिक्रियाओं से तीन पूरे हुए रन बने। एजेंट ने जिस विषय से हटकर आए अनुरोध को सही ढंग से
अस्वीकार किया, उसे प्रासंगिकता पर 1.0 का स्कोर मिला और वह उस सीमा पर विफल रहा। यह याद दिलाता है कि कार्रवाई करने से पहले विफलताओं को पढ़ें:
अस्वीकार करना सही व्यवहार भी हो सकता है।

**कौन-सा API??** इस पाठ में उपयोग किया गया है `openai_client.evals.create` के साथ `project_client.evaluation_rules.create_or_update`
क्योंकि आज Learn का निरंतर-मूल्यांकन पृष्ठ इसी का दस्तावेज़ीकरण करता है। OpenAI SDK यह प्रिंट करता है
`DeprecationWarning` कि Evals API को अप्रचलित घोषित किया गया है, और Learn में उसका उल्लेख नहीं है। पृष्ठ को फिर से जाँचें
इस पर काम शुरू करने से पहले; यह पाठ किसी विकल्प का अनुमान नहीं लगाता।

## 5. लाइव लॉग देखें `azd ai agent monitor`

किसी **होस्ट किए गए** एजेंट के लिए (पाठ 4, 5 और 8 में) आप कंटेनर लॉग स्ट्रीम कर सकते हैं:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

यह इस पाठ के प्रॉम्प्ट एजेंट के लिए काम नहीं करता। फ़्लैग की जाँच `azd ai agent monitor
--help` (azd agents 1.3.1) के साथ की गई, लेकिन कमांड **लाइव सत्यापित नहीं किया गया**.

## 6. अलर्ट और डैशबोर्ड (आगे क्या)

लाइव सत्यापित नहीं, सिवाय इसके कि Application Insights बनाने पर एक *विफलता विसंगतियाँ* अलर्ट नियम भी बनता है।
Foundry का **बनाएँ > एजेंट > निगरानी** टैब में आवर्ती मूल्यांकन, निर्धारित रेड टीमिंग (पूर्वावलोकन)
और मूल्यांकन अलर्ट (पूर्वावलोकन)दिखते हैं। अपने KQL पर आधारित Azure Monitor अलर्ट नियम— (उदाहरण के लिए त्रुटि दर इससे अधिक
किसी सीमा से) —अगला कदम हैं; इन्हें `kql_queries.py`.

## क्या सत्यापित है

10 दिसंबर 2026 को azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 और openai 3.63.0 के साथ, एक लाइव प्रोजेक्ट पर सत्यापित:
संसाधन बनाना, प्रोजेक्ट कनेक्शन, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` और `errors` पर अंतिम फ़िल्टर के साथ `gen_ai.agent.version`, जाँचा गया
दोनों प्रकार के स्पैन की कच्ची गिनती से; `trace`, `latency` और `tokens` पहले के एक रन पर),
`create_evaluation_rule.py` (मूल्यांकनकर्ता, निरंतर, सूची, परिणाम, रोकें, फिर शुरू करें, हटाएँ) और साफ़ करें।
विफलता वाली `errors` क्वेरी में कोई पंक्ति नहीं आई, क्योंकि कुछ भी विफल नहीं हुआ; इसलिए लाइव में इसकी विफलता की स्थिति जाँची नहीं गई।
**लाइव सत्यापित नहीं:** निर्धारित नियम, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
टूल-कॉल विफलता क्वेरी, अलर्ट नियम और पोर्टल दृश्य।
`tests/test_production_monitoring.py` में ऑफ़लाइन परीक्षणों के लिए नेटवर्क की ज़रूरत नहीं है।

## सफ़ाई

इस क्रम में हटाएँ। सबसे पहले निर्धारित नियम, ताकि उनका बिल बनना बंद हो:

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
| क्वेरी में कोई पंक्ति नहीं आती | रन के बाद कुछ मिनट प्रतीक्षा करें; समय सीमा और `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | धीमी मशीन; सेट करें `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| मूल्यांकन रन विफल हो जाते हैं | एजेंट को प्रोजेक्ट Responses एंडपॉइंट के ज़रिए कॉल करें, जिसमें `agent_reference`. |
| मूल्यांकन नियम अस्वीकृत होता है | प्रोजेक्ट की managed identity को दें **Foundry User** Foundry संसाधन पर। |
| क्वेरी की अनुमति नहीं है | जोड़ें **Log Analytics Reader** (और संरक्षित टेबल के लिए Privileged Monitoring Data Reader). |
| क्वेरी API से HTTP 429 | हेल्पर प्रतीक्षा करके फिर कोशिश करता है; समय सीमा घटाएँ। |
| गिनती दोगुनी दिखती है | आप क्लाइंट और सेवा, दोनों के स्पैन गिन रहे हैं; इस पर फ़िल्टर करें `gen_ai.agent.version`. |

## स्रोत

- [Foundry एजेंटों के लिए ट्रेसिंग सेटअप करें](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [क्लाइंट-साइड ट्रेसिंग (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [निरंतर और निर्धारित मूल्यांकन (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [एजेंट निगरानी डैशबोर्ड](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## अगले चरण

- एजेंट को बेहतर बनाने के लिए इन संकेतों का उपयोग करें [पाठ 9](../../../lesson-9-agent-optimizer).
- मूल्यांकनों के आधार पर रिलीज़ को स्वीकृति दें और सुरक्षित रूप से शिप करें [पाठ 13](../../../lesson-13-agent-cicd).
- आवर्ती या इवेंट-आधारित रन निर्धारित करें [पाठ 10: रूटीन](../lesson-10-routines/README.md) (पूर्वावलोकन).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->