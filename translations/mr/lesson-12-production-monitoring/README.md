# पाठ 12: उत्पादनातील एजंटचे निरीक्षण (ट्रेसिंग, KQL, सतत मूल्यमापन)

> **स्थिती:** 10 डिसेंबर 2026 रोजी तपासले. सर्व्हर-साइड ट्रेसिंग सर्वसाधारणपणे उपलब्ध आहे; क्लायंट-साइड
> ट्रेसिंग, सतत मूल्यमापन आणि Evaluation Alerts हे **(पूर्वावलोकन)**. चालवलेल्या पायऱ्या
> लाइव्ह Microsoft Foundry प्रोजेक्टच्या **काय प्रमाणित केले आहे**.

[पाठ 3](../lesson-3-agent-evals/README.md) एजंट सुरू करण्यापूर्वी त्याचे मूल्यमापन कसे करायचे हे शिकवले आणि
निरीक्षणाची ओळख करून दिली. हा पाठ **लॉन्चनंतर**: प्रत्यक्ष वापरकर्ते काय
अनुभवतात, त्याला किती वेळ आणि खर्च लागतो, तसेच गुणवत्ता घसरते का हे तुम्हाला लॉग हाताने न वाचता कळते.

## तुम्ही काय शिकाल

- workspace-based **Application Insights** संसाधन Foundry प्रोजेक्टशी जोडा, म्हणजे प्रत्येक एजंट रनचे ट्रेस तयार होतील.
- जोडा **क्लायंट-साइड ट्रेसिंग** (पूर्वावलोकन) म्हणजे तुमचा स्वतःचा कोड आणि एजंट रन यांचा ट्रेस ID समान असेल.
- टेलिमेट्रीची चौकशी **KQL**: अलीकडील रन, विलंबाची पर्सेंटाइल्स, त्रुटी दर, टोकन वापर आणि खर्च.
- जोडा **सतत मूल्यमापनाचा नियम** (पूर्वावलोकन) म्हणजे लाइव्ह प्रतिसादांच्या नमुन्याचे गुणांकन आपोआप होईल; त्यानंतर गुण वाचा.
- काय `azd ai agent monitor` करते (फक्त होस्ट केलेल्या एजंटसाठी) आणि सूचना कुठे उपयोगी पडतात.

## पूर्वतयारी

- पाठ 1-3 पूर्ण; Microsoft Foundry प्रोजेक्टमध्ये `gpt-5.1` डिप्लॉयमेंट; `az login` पूर्ण.
- Python 3.12+ आणि `pip install -r requirements.txt` रिपॉझिटरीच्या रूटमध्ये; तसेच
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights संसाधन आणि Log Analytics workspace तयार करण्याचे अधिकार, **Log Analytics Reader**
  क्वेरी चालवण्यासाठी त्यांच्यावर, आणि **Foundry User** प्रोजेक्टच्या व्यवस्थापित ओळखीसाठी (मूल्यमापन नियमांसाठी आवश्यक).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` आणि प्लेसहोल्डर भरा.

## 1. Application Insights प्रोजेक्टशी जोडा

Log Analytics workspace आणि workspace-based Application Insights संसाधन तयार करा, नंतर ते जोडा:
Foundry पोर्टलमध्ये **ऑपरेट > प्रशासन** (किंवा **बिल्ड > एजंट्स > ट्रेस**) आणि **जोडा** असे
Application Insights संसाधन. त्यानंतर प्रॉम्प्ट आणि होस्ट केलेल्या एजंटचे सर्व्हर-साइड ट्रेस आपोआप पाठवले जातात;
तुम्हाला कोड जोडण्याची गरज नाही.

पोर्टल हे एका क्लिकमध्ये करते. स्क्रिप्टने करायचे असल्यास, संसाधने तयार करण्यासाठी `az`वापरा, नंतर प्रोजेक्ट
श्रेणीचे कनेक्शन जोडा `AppInsights` (हे कनेक्शन ARM मध्ये प्रोजेक्टचे चाइल्ड आहे):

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

कनेक्शन स्ट्रिंग येथे ठेवा `.env` म्हणून `APPLICATIONINSIGHTS_CONNECTION_STRING` आणि घटकाचा ARM ID येथे
`APPINSIGHTS_RESOURCE_ID`. App Insights संसाधन तयार केल्यावर तुमच्या संसाधन गटात *Failure Anomalies* स्मार्ट-डिटेक्टर
अलर्ट नियमही तयार होतो; तो लक्षात ठेवा [साफसफाई](#clean-up).

## 2. एजंट तयार करा आणि ट्रेस पाठवा

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (क्लायंट-साइड ट्रेसिंग, **पूर्वावलोकन**) Azure Monitor एक्सपोर्टर कॉन्फिगर करते, तीन
प्रश्न प्रोजेक्टच्या Responses एंडपॉइंटद्वारे विचारते आणि **ट्रेस ID**. विनंत्या
एंडपॉइंटद्वारेच पाठवल्या पाहिजेत; त्यात `agent_reference`नसल्यास, सतत मूल्यमापनाला त्या दिसणार नाहीत.
प्रॉम्प्ट आणि उत्तरे **नाहीत** जोपर्यंत तुम्ही `--record-content`पाठवत नाही; तो फक्त विकासादरम्यान वापरा.
`--entra-auth` कनेक्शन-स्ट्रिंग कीऐवजी तुमची Entra ओळख वापरून एक्सपोर्ट करते (लाइव्हमध्ये पडताळलेले नाही).

टेलिमेट्री Application Insights मध्ये दिसण्यासाठी काही मिनिटे लागतात. एकदा थांबा, मग क्वेरी करा. Application Insights
जोडल्यानंतर, सर्व्हर-साइड स्पॅन्स त्याकडे पाठवण्यास सेवा सुरू होण्यासाठी काही मिनिटे घेऊ शकते:
लाइव्ह तपासणीमध्ये, जोडणीनंतर लगेच पाठवलेल्या पहिल्या तीन रनमध्ये फक्त क्लायंट-साइड स्पॅन्स आले, आणि
नंतर पाठवलेल्या रनमध्ये दोन्ही प्रकारचे स्पॅन्स आले. सर्व्हर-साइड स्पॅन्स दिसत नसल्यास, थोडा वेळ थांबून आणखी प्रश्न पाठवा.

## 3. KQL वापरून टेलिमेट्रीची चौकशी करा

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

वरील किंमती केवळ प्लेसहोल्डर आहेत; Foundry किंमत पृष्ठावरील सध्याचे आकडे वापरा.
एजंट स्पॅन्स `dependencies` टेबलमध्ये येतात. क्वेरींमध्ये वापरलेली फील्ड्स, सर्व लाइव्ह रनमध्ये दिसली:

| मधील फील्ड `customDimensions` | अर्थ |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | कोणत्या एजंटने आणि आवृत्तीने स्पॅन तयार केला |
| `gen_ai.request.model`, `gen_ai.response.model` | वापरण्यास सांगितलेले मॉडेल आणि उत्तर देणारे मॉडेल (प्रतिसादामध्ये तारीख प्रत्यय असतो) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | प्रति मॉडेल कॉल टोकन्स, `chat` स्पॅन्सवर |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ट्रेसला संभाषण किंवा प्रतिसादाशी जोडते |

दोन गोष्टी लोकांना आश्चर्यचकित करतात:

- **प्रत्येक रन दोनदा दिसतो.** सेवा तयार करते `invoke_agent <name>:<version>` आणि क्लायंट-साइड ट्रेसिंग सक्षम असल्यास,
  तुमची प्रक्रिया तयार करते `invoke_agent <name>`. सेवा स्पॅनमध्ये `gen_ai.agent.version`असते; रन, व्हॉल्यूम आणि
  त्रुटीच्या क्वेरी प्रत्येक रनची मोजणी एकदाच व्हावी म्हणून फक्त तोच स्पॅन ठेवतात.
- **मॉडेलच्या नावांना तारीख प्रत्यय असतो** (उदाहरणार्थ `gpt-5.1-2025-11-13`), म्हणून डिप्लॉयमेंटच्या नावाऐवजी मॉडेलनुसार गट करा.

लाइव्ह रनमध्ये दिसलेले (3 प्रश्न): `chat` p50 सुमारे 1.7 सेकंद, सेवा `invoke_agent` p50 सुमारे 2.5 सेकंद, आणि
266 इनपुट तसेच 505 आउटपुट टोकन्स. काहीही अयशस्वी झाले नसल्यामुळे त्रुटी क्वेरीने कोणत्याही रकाना परत केल्या नाहीत. टूल-कॉल
अपयशाच्या क्वेरी (`execute_tool`) याच पद्धतीने लिहिल्या आहेत, पण त्या **लाइव्हमध्ये पडताळलेल्या नाहीत**: डेमो एजंटकडे कोणतीही टूल्स नाहीत.

## 4. सतत मूल्यमापनाने लाइव्ह ट्रॅफिकचे गुणांकन करा (पूर्वावलोकन)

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

हा नियम `responseCompleted`वर लागू होतो, प्रतिसादांची टक्केवारी नमुन्यात घेतो (`--sampling-rate`) आणि खर्चाला मर्यादा घालतो
`--max-hourly-runs` (सेवेचा डीफॉल्ट दर तासाला 100 रन आहे). प्रत्येक नमुना घेतलेला प्रतिसाद एक मूल्यमापन
रन बनतो, ज्याचे मूल्यमापनकर्ते गुणांकन करतात (डीफॉल्ट: प्रासंगिकता, कार्यपालन, हिंसा). प्रत्यक्ष
ट्रॅफिकमध्ये कमी नमुना दर वापरा. एक `scheduled` व्हेरियंट (`--interval-hours`, `--max-traces`) ठरावीक अंतराने अलीकडील ट्रेसचे गुणांकन करते; हे
**पूर्वावलोकन** आहे आणि **लाइव्हमध्ये पडताळलेले नाही**.

लाइव्ह निकाल: तीन प्रतिसादांमधून तीन पूर्ण झालेले रन तयार झाले. एजंटने योग्यरीत्या
नाकारलेल्या विषयाबाहेरील विनंतीला प्रासंगिकतेसाठी 1.0 गुण मिळाले आणि तो निकष पूर्ण झाला नाही. अपयशांवर कृती करण्यापूर्वी ती वाचा, याची ही आठवण आहे:
नकार देणे हे योग्य वर्तन असू शकते.

**कोणते API??** या अभ्यासक्रमात `openai_client.evals.create` आणि `project_client.evaluation_rules.create_or_update`
वापरले आहे, कारण Learn वरील सतत मूल्यमापनाचे पृष्ठ सध्या त्याचेच दस्तऐवजीकरण करते. OpenAI SDK मध्ये
`DeprecationWarning` Evals API नापसंत केले असल्याची सूचना दिसते आणि Learn मध्ये त्याचा उल्लेख नाही. पृष्ठ पुन्हा तपासा
यावर आधारित काही तयार करण्यापूर्वी; हा पाठ पर्यायाचा अंदाज लावत नाही.

## 5. लाइव्ह लॉगचे निरीक्षण याने करा `azd ai agent monitor`

साठी **होस्ट केलेल्या** एजंटसाठी (पाठ 4, 5 आणि 8) तुम्ही कंटेनर लॉग्स स्ट्रीम करू शकता:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

या पाठातील प्रॉम्प्ट एजंटसाठी हे काम करत नाही. फ्लॅग्सची तपासणी `azd ai agent monitor
--help` (azd agents 1.3.1) विरुद्ध केली, पण कमांड **लाइव्हमध्ये पडताळलेली नाही**.

## 6. अलर्ट आणि डॅशबोर्ड (पुढे कुठे जायचे)

लाइव्हमध्ये पडताळलेले नाही; मात्र Application Insights तयार केल्यावर *Failure Anomalies* अलर्ट नियमही तयार होतो.
Foundry मधील **बिल्ड > एजंट्स > मॉनिटर** टॅबमध्ये आवर्ती मूल्यमापने, नियोजित रेड टीमिंग (पूर्वावलोकन)
आणि Evaluation Alerts (पूर्वावलोकन)दिसतात. तुमच्या स्वतःच्या KQL वर आधारित Azure Monitor अलर्ट नियम, (उदाहरणार्थ त्रुटी दर
मर्यादेपेक्षा जास्त असल्यास,) हे पुढचे पाऊल आहे; ते `kql_queries.py`.

## काय प्रमाणित केले आहे

10 डिसेंबर 2026 रोजी azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 आणि openai 3.63.0 वापरून, लाइव्ह प्रोजेक्टवर प्रमाणित केले:
संसाधने आणि प्रोजेक्ट कनेक्शन तयार करणे, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` आणि `errors` यासाठी अंतिम फिल्टर `gen_ai.agent.version`वर ठेवून तपासले;
दोन्ही प्रकारच्या स्पॅन्सच्या कच्च्या मोजणीशी `trace`, `latency` आणि `tokens` मागील रनमध्ये),
`create_evaluation_rule.py` (मूल्यमापनकर्ते, continuous, list, results, pause, resume, delete) आणि साफसफाई.
ही `errors` क्वेरीने कोणताही रकाना परत केला नाही, कारण काहीही अयशस्वी झाले नव्हते; त्यामुळे तिचा अपयशाचा मार्ग लाइव्हमध्ये तपासला गेला नाही.
**लाइव्हमध्ये पडताळलेले नाही:** नियोजित नियम, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
टूल-कॉल अपयशाच्या क्वेरी, अलर्ट नियम आणि पोर्टलमधील दृश्ये. मधील ऑफलाइन चाचण्यांना
`tests/test_production_monitoring.py` नेटवर्कची गरज नाही.

## साफसफाई

या क्रमाने हटवा. बिलिंग थांबवण्यासाठी सर्वप्रथम नियोजित नियम हटवा:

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

| लक्षण | उपाय |
|---|---|
| क्वेरींमध्ये कोणतेही रकाने परत येत नाहीत | रननंतर काही मिनिटे थांबा; वेळेची मर्यादा आणि `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | मशीन धीमी आहे; सेट करा `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| मूल्यमापन रन अयशस्वी होतात | एजंटला प्रोजेक्टच्या Responses एंडपॉइंटद्वारे, `agent_reference`. |
| सह कॉल करा. मूल्यमापन नियमाला परवानगी नाकारली जाते | प्रोजेक्टच्या व्यवस्थापित ओळखीला **Foundry User** Foundry संसाधनावर द्या. |
| क्वेरी प्रतिबंधित आहे | जोडा **Log Analytics Reader** (आणि संरक्षित टेबल्ससाठी Privileged Monitoring Data Reader). |
| क्वेरी API कडून HTTP 429 | हेल्पर थांबून पुन्हा प्रयत्न करतो; विंडो कमी करा. |
| मोजणी दुप्पट दिसते | तुम्ही क्लायंट आणि सेवा स्पॅन्स मोजत आहात; यावर फिल्टर करा `gen_ai.agent.version`. |

## स्रोत

- [Foundry एजंटसाठी ट्रेसिंग सेट अप करा](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [क्लायंट-साइड ट्रेसिंग (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [सतत आणि नियोजित मूल्यमापन (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [एजंट निरीक्षण डॅशबोर्ड](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## पुढील पायऱ्या

- एजंट सुधारण्यासाठी या सिग्नलचा वापर करा [पाठ 9](../../../lesson-9-agent-optimizer).
- मूल्यमापनांवर रिलीज मंजूर करून सुरक्षितपणे प्रसिद्ध करा [पाठ 13](../../../lesson-13-agent-cicd).
- आवर्ती किंवा इव्हेंट-आधारित रन नियोजित करा [पाठ 10: रूटीन](../lesson-10-routines/README.md) (पूर्वावलोकन).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->