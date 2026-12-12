# धडा 12: उत्पादन वातावरणातील एजंटचे निरीक्षण (ट्रेसिंग, KQL, सतत मूल्यमापन)

> **स्थिती:** 10 डिसेंबर 2026 रोजी तपासले. सर्व्हर-साइड ट्रेसिंग सर्वसाधारणपणे उपलब्ध आहे; क्लायंट-साइड
> ट्रेसिंग, सतत मूल्यमापन आणि Evaluation Alerts ही **(पूर्वावलोकन)**. चालवलेल्या पायऱ्या
> लाइव्ह Microsoft Foundry प्रोजेक्टच्या **काय प्रमाणित केले आहे**.

[धडा 3](../lesson-3-agent-evals/README.md) लॉन्चपूर्वी एजंटचे मूल्यमापन कसे करायचे हे शिकवले आणि
निरीक्षणक्षमतेची ओळख करून दिली. हा धडा **लॉन्चनंतर**: वास्तविक वापरकर्त्यांना काय
अनुभव येतो, त्याला किती वेळ आणि खर्च लागतो, तसेच नोंदी हाताने न वाचता गुणवत्तेत घसरण होते का, हे शोधण्याविषयी आहे.

## तुम्ही काय शिकाल

- वर्कस्पेस-आधारित **Application Insights** संसाधनाला Foundry प्रोजेक्टशी जोडणे, जेणेकरून प्रत्येक एजंट रनचे ट्रेस तयार होतील.
- जोडा **क्लायंट-साइड ट्रेसिंग** (पूर्वावलोकन) जेणेकरून तुमचा स्वतःचा कोड आणि एजंट रन यांना एकच ट्रेस ID मिळेल.
- टेलिमेट्रीची चौकशी करा **KQL**: अलीकडील रन, विलंबाची पर्सेंटाइल मूल्ये, त्रुटी दर, टोकन वापर आणि खर्च यासाठी.
- जोडा **सतत मूल्यमापनाचा नियम** (पूर्वावलोकन) जेणेकरून लाइव्ह प्रतिसादांच्या नमुन्याचे आपोआप गुणांकन होईल; त्यानंतर गुण वाचा.
- काय `azd ai agent monitor` करते हे जाणून घ्या (फक्त होस्ट केलेल्या एजंटसाठी) आणि अलर्ट कुठे लागू होतात ते समजून घ्या.

## पूर्वतयारी

- धडे 1–3 पूर्ण; Microsoft Foundry प्रोजेक्टमध्ये `gpt-5.1` डिप्लॉयमेंट; `az login` पूर्ण.
- Python 3.12+ आणि `pip install -r requirements.txt` रिपॉझिटरीच्या रूटमध्ये, तसेच
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights संसाधन आणि Log Analytics वर्कस्पेस तयार करण्याचे अधिकार, **Log Analytics Reader**
  क्वेरी चालवण्यासाठी त्यांच्यावर, आणि **Foundry User** प्रोजेक्टच्या व्यवस्थापित ओळखीसाठी (मूल्यमापनाच्या नियमांसाठी आवश्यक).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` आणि प्लेसहोल्डर भरा.

## 1. Application Insights प्रोजेक्टशी जोडा

Log Analytics वर्कस्पेस आणि वर्कस्पेस-आधारित Application Insights संसाधन तयार करा, नंतर ते जोडा:
Foundry पोर्टलमध्ये निवडा **Operate > Admin** (किंवा **Build > Agents > Traces**) आणि **Connect** एक
Application Insights संसाधन. त्यानंतर प्रॉम्प्ट आणि होस्ट केलेल्या एजंटसाठीचे सर्व्हर-साइड ट्रेस आपोआप प्रवाहित होतात;
तुम्हाला कोड जोडण्याची गरज नाही.

पोर्टल हे एका क्लिकमध्ये करते. स्क्रिप्टद्वारे करायचे असल्यास, संसाधने तयार करा `az`, नंतर प्रोजेक्ट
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

कनेक्शन स्ट्रिंग येथे ठेवा `.env` असे `APPLICATIONINSIGHTS_CONNECTION_STRING` आणि घटकाचा ARM ID येथे ठेवा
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

`enable_tracing.py` (क्लायंट-साइड ट्रेसिंग, **पूर्वावलोकन**) Azure Monitor exporter कॉन्फिगर करते, तीन
प्रश्न प्रोजेक्टच्या Responses endpoint द्वारे विचारते आणि **ट्रेस ID**. विनंत्या
असलेल्या प्रोजेक्ट endpoint द्वारेच पाठवल्या पाहिजेत `agent_reference`, अन्यथा सतत मूल्यमापन त्यांना पाहू शकणार नाही.
प्रॉम्प्ट आणि उत्तरे **नोंदवली** जात नाहीत, जोपर्यंत तुम्ही `--record-content`पास करत नाही; हे फक्त विकासासाठी वापरा.
`--entra-auth` कनेक्शन-स्ट्रिंग कीऐवजी तुमची Entra ओळख वापरून निर्यात करते (लाइव्ह पडताळणी केलेली नाही).

Application Insights मध्ये टेलिमेट्री दिसण्यासाठी काही मिनिटे लागतात. एकदा थांबा, मग क्वेरी करा. तुम्ही
Application Insights जोडल्यानंतर, सर्व्हर-साइड स्पॅन्स तिकडे पाठवणे सुरू होण्यास सेवेला काही मिनिटे लागू शकतात:
लाइव्ह तपासणीदरम्यान, जोडणीनंतर लगेच पाठवलेल्या पहिल्या तीन रनमध्ये फक्त क्लायंट-साइड स्पॅन्स दिसले;
नंतर पाठवलेल्या रनमध्ये दोन्ही प्रकार दिसले. सर्व्हर-साइड स्पॅन्स दिसत नसल्यास, थोडा वेळ थांबून आणखी प्रश्न पाठवा.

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

वरील किंमती केवळ नमुना म्हणून दिल्या आहेत; Foundry किंमत पृष्ठावरील सध्याचे आकडे वापरा.
एजंटचे स्पॅन्स या `dependencies` टेबलमध्ये येतात. क्वेरी वापरत असलेली फील्ड, लाइव्ह रनमध्ये पाहिलेली:

| मधील फील्ड `customDimensions` | अर्थ |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | कोणत्या एजंटने आणि आवृत्तीने स्पॅन तयार केला |
| `gen_ai.request.model`, `gen_ai.response.model` | विचारलेले मॉडेल आणि उत्तर देणारे मॉडेल (प्रतिसादामध्ये तारखेचा प्रत्यय असतो) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | प्रत्येक मॉडेल कॉलमधील टोकन्स, `chat` स्पॅन्सवर |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ट्रेसला संभाषण किंवा प्रतिसादाशी जोडणे |

लोकांना आश्चर्यचकित करणाऱ्या दोन गोष्टी:

- **प्रत्येक रन दोनदा दिसतो.** सेवा तयार करते `invoke_agent <name>:<version>` आणि, क्लायंट-साइड ट्रेसिंग असल्यास,
  तुमची प्रक्रिया तयार करते `invoke_agent <name>`. सर्व्हिस स्पॅनमध्ये `gen_ai.agent.version`असते; रन, व्हॉल्यूम आणि
  त्रुटीच्या क्वेरींमध्ये प्रत्येक रनची मोजणी एकदाच होण्यासाठी फक्त तोच स्पॅन ठेवला जातो.
- **मॉडेलच्या नावांना तारखेचा प्रत्यय असतो** (उदाहरणार्थ `gpt-5.1-2025-11-13`), त्यामुळे डिप्लॉयमेंटच्या नावाऐवजी मॉडेलनुसार गट करा.

लाइव्ह रनमध्ये पाहिलेले (3 प्रश्न): `chat` p50 सुमारे 1.7 सेकंद, सर्व्हिस `invoke_agent` p50 सुमारे 2.5 सेकंद, आणि
266 इनपुट तसेच 505 आउटपुट टोकन्स. काहीही अयशस्वी झाले नसल्यामुळे त्रुटीच्या क्वेरीने कोणत्याही ओळी परत केल्या नाहीत. टूल-कॉल
अपयशाच्या क्वेरी (`execute_tool`) याच प्रकारे लिहिल्या आहेत, पण त्यांची **लाइव्ह पडताळणी केलेली नाही**: डेमो एजंटकडे कोणतीही टूल्स नाहीत.

## 4. सतत मूल्यमापनाद्वारे लाइव्ह ट्रॅफिकचे गुणांकन करा (पूर्वावलोकन)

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

नियम यावर सक्रिय होतो `responseCompleted`, प्रतिसादांची ठरावीक टक्केवारी नमुन्यात घेतो (`--sampling-rate`) आणि खर्चावर मर्यादा घालतो
`--max-hourly-runs` (सेवेचा डीफॉल्ट दर तासाला 100 रन आहे). प्रत्येक नमुना घेतलेला प्रतिसाद एक मूल्यमापन
रन बनतो, ज्याचे मूल्यमापनकर्ते गुणांकन करतात (डीफॉल्ट: प्रासंगिकता, कार्यपालन, हिंसा). प्रत्यक्ष
ट्रॅफिकमध्ये कमी नमुना दर वापरा. एक `scheduled` व्हेरियंट (`--interval-hours`, `--max-traces`) टायमरनुसार अलीकडील ट्रेसना गुण देतो; तो
**पूर्वावलोकन** आहे आणि त्याची **लाइव्ह पडताळणी केलेली नाही**.

लाइव्ह निकाल: तीन प्रतिसादांमधून तीन पूर्ण झालेले रन तयार झाले. एजंटने योग्यरीत्या
नकार दिलेल्या विषयांतराच्या विनंतीला प्रासंगिकतेसाठी 1.0 गुण मिळाला आणि तो उंबरठा पूर्ण करू शकला नाही. यावरून अपयशांवर कृती करण्यापूर्वी ती वाचणे महत्त्वाचे असल्याचे लक्षात येते:
नकार देणे हे योग्य वर्तन असू शकते.

**कोणता API?** या अभ्यासक्रमात `openai_client.evals.create` आणि `project_client.evaluation_rules.create_or_update`
वापरले आहेत, कारण Learn वरील सतत मूल्यमापनाच्या पृष्ठावर सध्या यांचेच दस्तऐवजीकरण आहे. OpenAI SDK मध्ये
`DeprecationWarning` Evals API कालबाह्य झाल्याचा संदेश दिसतो, आणि Learn मध्ये त्याचा उल्लेख नाही. पृष्ठ पुन्हा तपासा
यावर आधारित काही तयार करण्यापूर्वी; हा धडा पर्यायाचा अंदाज बांधत नाही.

## 5. लाइव्ह लॉग याच्या मदतीने पाहा `azd ai agent monitor`

एखाद्या **होस्ट केलेल्या** एजंटसाठी (धडे 4, 5 आणि 8) तुम्ही कंटेनर लॉग स्ट्रीम करू शकता:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

या धड्यातील प्रॉम्प्ट एजंटसाठी हे काम करत नाही. फ्लॅग तपासले होते `azd ai agent monitor
--help` (azd agents 1.3.1) पण कमांडची **लाइव्ह पडताळणी केलेली नाही**.

## 6. अलर्ट आणि डॅशबोर्ड (पुढे काय)

Application Insights तयार केल्यावर *Failure Anomalies* अलर्ट नियमही तयार होतो, एवढेच लाइव्ह पडताळले आहे.
Foundry मधील **Build > Agents > Monitor** टॅबमध्ये आवर्ती मूल्यमापने आणि नियोजित रेड टीमिंग (पूर्वावलोकन)
तसेच Evaluation Alerts (पूर्वावलोकन)दिसतात. तुमच्या स्वतःच्या KQL वर आधारित Azure Monitor अलर्ट नियम (उदाहरणार्थ, त्रुटी दर
ठरावीक मर्यादेपेक्षा जास्त) हे पुढचे पाऊल आहे; ते तयार करण्यासाठी येथील क्वेरी वापरा `kql_queries.py`.

## काय प्रमाणित केले आहे

10 डिसेंबर 2026 रोजी azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 आणि openai 3.63.0 वापरून, लाइव्ह प्रोजेक्टवर पडताळले:
संसाधने आणि प्रोजेक्ट कनेक्शन तयार करणे, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` आणि `errors` अंतिम फिल्टरसह `gen_ai.agent.version`, तपासले
दोन्ही प्रकारच्या स्पॅन्सच्या कच्च्या मोजणीशी; `trace`, `latency` आणि `tokens` आधीच्या रनमध्ये),
`create_evaluation_rule.py` (मूल्यमापनकर्ते, सतत, यादी, निकाल, थांबवा, पुन्हा सुरू करा, हटवा) आणि साफसफाई.
ही `errors` क्वेरीने कोणत्याही ओळी परत केल्या नाहीत, कारण काहीही अयशस्वी झाले नव्हते; त्यामुळे तिची अपयशाची स्थिती लाइव्ह तपासली गेली नाही.
**लाइव्ह पडताळणी केलेली नाही:** नियोजित नियम, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
टूल-कॉल अपयशाच्या क्वेरी, अलर्ट नियम आणि पोर्टल दृश्ये. ऑफलाइन चाचण्यांसाठी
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

## समस्यानिवारण

| लक्षण | उपाय |
|---|---|
| क्वेरी कोणत्याही ओळी परत करत नाहीत | रननंतर काही मिनिटे थांबा; वेळेची मर्यादा तपासा आणि `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | मशीन धीमे आहे; सेट करा `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| मूल्यमापन रन अयशस्वी ठरतात | प्रोजेक्ट Responses endpoint द्वारे एजंटला कॉल करा आणि त्यासोबत `agent_reference`. |
| मूल्यमापनाचा नियम नाकारला जातो | प्रोजेक्टच्या व्यवस्थापित ओळखीला द्या **Foundry User** Foundry संसाधनावर. |
| क्वेरीला परवानगी नाकारली जाते | जोडा **Log Analytics Reader** (आणि संरक्षित टेबलसाठी Privileged Monitoring Data Reader). |
| क्वेरी API कडून HTTP 429 | हेल्पर थांबून पुन्हा प्रयत्न करतो; वेळेची मर्यादा कमी करा. |
| मोजण्या दुप्पट दिसतात | तुम्ही क्लायंट आणि सर्व्हिस स्पॅन्स दोन्ही मोजत आहात; यावर फिल्टर करा `gen_ai.agent.version`. |

## स्रोत

- [Foundry एजंटसाठी ट्रेसिंग सेट करा](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [क्लायंट-साइड ट्रेसिंग (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [सतत आणि नियोजित मूल्यमापन (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [एजंट डॅशबोर्डचे निरीक्षण करा](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## पुढील पायऱ्या

- एजंट सुधारण्यासाठी हे संकेत वापरा [धडा 9](../../../lesson-9-agent-optimizer).
- मूल्यमापनावर आधारित रिलीज मंजूर करा आणि सुरक्षितपणे पाठवा [धडा 13](../../../lesson-13-agent-cicd).
- आवर्ती किंवा इव्हेंट-आधारित रन नियोजित करा [धडा 10: रूटीन](../lesson-10-routines/README.md) (पूर्वावलोकन).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->