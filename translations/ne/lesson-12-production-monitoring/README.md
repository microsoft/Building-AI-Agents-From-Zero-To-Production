# पाठ १२: उत्पादनमा एजेन्टहरू अनुगमन गर्नुहोस् (ट्रेसिङ, KQL, निरन्तर मूल्याङ्कन)

> **स्थिति:** १० डिसेम्बर २०२६ मा जाँच गरिएको। सर्भर-साइड ट्रेसिङ सामान्य रूपमा उपलब्ध छ; क्लाइन्ट-साइड
> ट्रेसिङ, निरन्तर मूल्याङ्कन र मूल्याङ्कन अलर्टहरू **(पूर्वावलोकन)**. चलाइएका चरणहरू
> लाइभ Microsoft Foundry परियोजनामा **के प्रमाणीकरण गरियो**.

[पाठ ३](../lesson-3-agent-evals/README.md) ले एजेन्ट सुरु गर्नुअघि त्यसको मूल्याङ्कन गर्न सिकाएको थियो र
अवलोकनयोग्यता प्रस्तुत गरेको थियो। यो पाठ **सुरु गरेपछि**: वास्तविक प्रयोगकर्ताले के
अनुभव गर्छन्, यो कति छिटो र कति महँगो छ, र गुणस्तरमा परिवर्तन आएको छ कि छैन भन्ने कुरा लगहरू हातैले नपढी पत्ता लगाउनेबारे हो।

## तपाईंले के सिक्नुहुनेछ

- Foundry परियोजनामा कार्यक्षेत्र-आधारित **Application Insights** स्रोत जडान गर्नुहोस्, ताकि प्रत्येक एजेन्ट रनले ट्रेसहरू उत्पादन गरोस्।
- थप्नुहोस् **क्लाइन्ट-साइड ट्रेसिङ** (पूर्वावलोकन) ताकि तपाईंको आफ्नै कोड र एजेन्ट रनले एउटै ट्रेस ID साझा गरून्।
- टेलिमेट्रीलाई **KQL**: मार्फत क्वेरी गर्नुहोस्: हालका रनहरू, विलम्बता पर्सेन्टाइलहरू, त्रुटि दर, टोकन प्रयोग र लागत।
- जडान गर्नुहोस् **निरन्तर मूल्याङ्कन नियम** (पूर्वावलोकन) ताकि लाइभ प्रतिक्रियाहरूको नमुनालाई स्वचालित रूपमा अङ्क दिइयोस्, अनि अङ्कहरू हेर्नुहोस्।
- केवल `azd ai agent monitor` गर्छ (होस्ट गरिएका एजेन्टहरूमा) र अलर्टहरू कहाँ लागू हुन्छन् भन्ने जान्नुहोस्।

## पूर्वापेक्षाहरू

- पाठ १–३ पूरा; Microsoft Foundry परियोजनामा `gpt-5.1` डिप्लोयमेन्ट; `az login` पूरा भएको।
- Python 3.12+ र `pip install -r requirements.txt` रिपोजिटरीको मूल डाइरेक्टरीमा, साथै
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights स्रोत र Log Analytics कार्यक्षेत्र सिर्जना गर्ने अधिकार, **Log Analytics Reader**
  क्वेरीहरू चलाउन तिनमा, र **Foundry User** परियोजनाको व्यवस्थित पहिचानका लागि (मूल्याङ्कन नियमहरूले आवश्यक पर्ने).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` र प्लेसहोल्डरहरू भर्नुहोस्।

## १. परियोजनामा Application Insights जडान गर्नुहोस्

Log Analytics कार्यक्षेत्र र कार्यक्षेत्र-आधारित Application Insights स्रोत सिर्जना गर्नुहोस्, त्यसपछि यसलाई जडान गर्नुहोस्:
Foundry पोर्टलमा **सञ्चालन > प्रशासन** (वा **निर्माण > एजेन्टहरू > ट्रेसहरू**) मा जानुहोस् र **जडान गर्नुहोस्** एउटा
Application Insights स्रोत। त्यसपछि प्रम्प्ट र होस्ट गरिएका एजेन्टहरूका सर्भर-साइड ट्रेसहरू स्वचालित रूपमा प्रवाहित हुन्छन्;
तपाईंले कुनै कोड थप्नु पर्दैन।

पोर्टलले यो काम एकै क्लिकमा गर्छ। स्क्रिप्टमार्फत गर्न, स्रोतहरू सिर्जना गर्नुहोस् `az`, त्यसपछि परियोजनाको
श्रेणीको `AppInsights` (जडान थप्नुहोस्: ARM मा जडान परियोजनाको अधीनस्थ हुन्छ):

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

जडान स्ट्रिङ यहाँ राख्नुहोस् `.env` को रूपमा `APPLICATIONINSIGHTS_CONNECTION_STRING` र कम्पोनेन्टको ARM ID यहाँ
`APPINSIGHTS_RESOURCE_ID`को रूपमा। App Insights स्रोत सिर्जना गर्दा तपाईंको स्रोत समूहमा *विफलता विसङ्गतिहरू* स्मार्ट-डिटेक्टर
अलर्ट नियम पनि सिर्जना हुन्छ; यसलाई [सफा गर्नुहोस्](#clean-up).

## २. एजेन्ट सिर्जना गर्नुहोस् र ट्रेसहरू निकाल्नुहोस्

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (क्लाइन्ट-साइड ट्रेसिङले **पूर्वावलोकन**) Azure Monitor निर्यातक कन्फिगर गर्छ, परियोजनाको Responses एन्डपोइन्टमार्फत तीनवटा
प्रश्न सोध्छ र **ट्रेस ID**. प्रिन्ट गर्छ। अनुरोधहरू
परियोजनाको एन्डपोइन्टमार्फत जानुपर्छ र `agent_reference`हुनुपर्छ; अन्यथा निरन्तर मूल्याङ्कनले ती देख्न सक्दैन।
तपाईंले **नगरेसम्म** पठाउनुहुन्न भने प्रम्प्ट र जवाफहरू `--record-content`रेकर्ड हुँदैनन्; यसलाई विकासका बेला मात्र प्रयोग गर्नुहोस्।
`--entra-auth` जडान-स्ट्रिङ कुञ्जीको सट्टा तपाईंको Entra पहिचान प्रयोग गरेर निर्यात गर्छ (लाइभमा प्रमाणित गरिएको छैन).

टेलिमेट्री Application Insights मा देखिन केही मिनेट लाग्छ। एकपटक पर्खनुहोस्, त्यसपछि क्वेरी गर्नुहोस्। तपाईंले
Application Insights जडान गरेलगत्तै, सर्भर-साइड स्प्यानहरू त्यहाँ पठाउन सेवा सुरु हुन केही मिनेट लाग्न सक्छ:
लाइभ जाँचमा, जडान गरेलगत्तै पठाइएका पहिलो तीन रनले केवल क्लाइन्ट-साइड स्प्यानहरू पठाए, र
पछि पठाइएका रनहरूले दुवै प्रकार पठाए। सर्भर-साइड स्प्यानहरू नदेखिएमा, केही बेर पर्खेर थप प्रश्नहरू पठाउनुहोस्।

## ३. टेलिमेट्रीलाई KQL मार्फत क्वेरी गर्नुहोस्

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

माथिका मूल्यहरू नमुना मात्र हुन्; Foundry मूल्य निर्धारण पृष्ठका हालका तथ्याङ्क प्रयोग गर्नुहोस्।
एजेन्ट स्प्यानहरू `dependencies` तालिकामा पुग्छन्। क्वेरीहरूले प्रयोग गर्ने फिल्डहरू, सबै लाइभ रनमा देखिएका:

| फिल्ड `customDimensions` | अर्थ |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | कुन एजेन्ट र संस्करणले स्प्यान उत्पादन गर्‍यो |
| `gen_ai.request.model`, `gen_ai.response.model` | अनुरोध गरिएको मोडेल र जवाफ दिने मोडेल (प्रतिक्रियामा मिति प्रत्यय हुन्छ) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | प्रति मोडेल कल टोकनहरू, `chat` स्प्यानहरूमा |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ट्रेसलाई कुराकानी वा प्रतिक्रियासँग जोड्नुहोस् |

मानिसहरूलाई अचम्म लाग्ने दुई कुरा:

- **प्रत्येक रन दुईपटक देखिन्छ।.** सेवाले `invoke_agent <name>:<version>` उत्पादन गर्छ र, क्लाइन्ट-साइड ट्रेसिङ हुँदा,
  तपाईंको प्रक्रियाले `invoke_agent <name>`उत्पादन गर्छ। सेवा स्प्यानमा `gen_ai.agent.version`हुन्छ; रन, मात्रा र
  त्रुटि क्वेरीहरूले प्रत्येक रन एकपटक मात्र गणना गर्न त्यसलाई मात्र राख्छन्।
- **मोडेलका नाममा मिति प्रत्यय हुन्छ** (उदाहरणका लागि `gpt-5.1-2025-11-13`), त्यसैले डिप्लोयमेन्ट नाम होइन, मोडेलअनुसार समूहबद्ध गर्नुहोस्।

लाइभ रनमा देखिएको (३ प्रश्न): `chat` p50 करिब १.७ सेकेन्ड, सेवा `invoke_agent` p50 करिब २.५ सेकेन्ड, र
२६६ इनपुट र ५०५ आउटपुट टोकन। केही पनि असफल नभएकाले त्रुटि क्वेरीले कुनै पङ्क्ति फर्काएन। टुल-कल
विफलता क्वेरीहरू (`execute_tool`) यस्तै तरिकाले लेखिन्छन्, तर ती **लाइभमा प्रमाणित गरिएका छैनन्**: डेमो एजेन्टसँग कुनै टुल छैन।

## ४. निरन्तर मूल्याङ्कनमार्फत लाइभ ट्राफिकलाई अङ्क दिनुहोस् (पूर्वावलोकन)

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

नियमले `responseCompleted`मा सक्रिय भई प्रतिक्रियाहरूको निश्चित प्रतिशत नमुना लिन्छ (`--sampling-rate`) र लागतलाई
`--max-hourly-runs` (सीमित गर्छ; सेवाको पूर्वनिर्धारित सीमा प्रतिघण्टा १०० रन हो). नमुनामा परेको प्रत्येक प्रतिक्रिया एउटा मूल्याङ्कन
रन बन्छ, जसलाई मूल्याङ्कनकर्ताहरूले अङ्क दिन्छन् (पूर्वनिर्धारित: सान्दर्भिकता, कार्यपालन, हिंसा). वास्तविक
ट्राफिकमा कम नमुना दर प्रयोग गर्नुहोस्। एउटा `scheduled` भेरियन्टले (`--interval-hours`, `--max-traces`) टाइमरका आधारमा हालका ट्रेसहरूको अङ्क निर्धारण गर्छ; यो
**पूर्वावलोकन** हो र **लाइभमा प्रमाणित गरिएको छैन**.

लाइभ नतिजा: तीन प्रतिक्रियाबाट तीनवटा पूरा भएका रन बने। एजेन्टले सही रूपमा
अस्वीकार गरेको विषयबाहिरको अनुरोधले सान्दर्भिकतामा १.० अङ्क पायो र त्यो सीमा पूरा गर्न सकेन। असफलतामा कारबाही गर्नुअघि
तिनलाई पढ्नुपर्छ भन्ने यो सम्झना हो: अस्वीकार गर्नु सही व्यवहार हुन सक्छ।

**कुन API??** पाठ्यक्रमले `openai_client.evals.create` सँगै `project_client.evaluation_rules.create_or_update`
प्रयोग गर्छ, किनकि Learn को निरन्तर-मूल्याङ्कन पृष्ठले हाल यही कुरा दस्तावेजीकरण गरेको छ। OpenAI SDK ले
`DeprecationWarning` Evals API बहिष्कृत गरिएको छ भन्ने सूचना देखाउँछ, र Learn मा यसको उल्लेख छैन। पृष्ठ
मा आधारित भएर काम सुरु गर्नुअघि फेरि जाँच्नुहोस्; यो पाठले प्रतिस्थापनको अनुमान गर्दैन।

## ५. लाइभ लगहरू हेर्नुहोस् `azd ai agent monitor`

एउटा **होस्ट गरिएको** एजेन्टका लागि (पाठ ४, ५ र ८ मा) तपाईं कन्टेनर लगहरू स्ट्रिम गर्न सक्नुहुन्छ:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

यो पाठको प्रम्प्ट एजेन्टमा काम गर्दैन। फ्ल्यागहरू `azd ai agent monitor
--help` (azd agents 1.3.1) सँग जाँचिएका थिए, तर आदेश **लाइभमा प्रमाणित गरिएको छैन**.

## ६. अलर्टहरू र ड्यासबोर्ड (अबको चरण)

लाइभमा प्रमाणित गरिएको छैन; तर Application Insights सिर्जना गर्दा *विफलता विसङ्गतिहरू* अलर्ट नियम पनि सिर्जना हुन्छ।
Foundry को **निर्माण > एजेन्टहरू > अनुगमन** ट्याबले आवर्ती मूल्याङ्कन र निर्धारित रेड-टिमिङ (पूर्वावलोकन)
र मूल्याङ्कन अलर्टहरू (पूर्वावलोकन)देखाउँछ। तपाईंका आफ्नै KQL क्वेरीहरूमा आधारित Azure Monitor अलर्ट नियमहरू— (उदाहरणका लागि त्रुटि दर
सीमाभन्दा माथि) भएमा—अर्को चरण हुन्; तिनलाई `kql_queries.py`.

## के प्रमाणीकरण गरियो

मा भएका क्वेरीहरूबाट बनाउनुहोस्।
१० डिसेम्बर २०२६ मा azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 र openai 3.63.0 प्रयोग गरी लाइभ परियोजनामा प्रमाणीकरण गरिएको: `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` स्रोतहरू सिर्जना गर्ने, परियोजना जडान, `errors` र `gen_ai.agent.version`सहित, अन्तिम फिल्टर
मा राखेर जाँच गरिएको `trace`, `latency` ; दुवै प्रकारका स्प्यानको कच्चा गणनासँग `tokens` को तुलना गरिएको; र),
`create_evaluation_rule.py` (पहिलेको रनमा) मूल्याङ्कनकर्ताहरू, निरन्तर, सूची, नतिजा, रोक्ने, पुनः सुरु गर्ने, मेटाउने
र सफाइ। `errors` क्वेरीले कुनै पङ्क्ति फर्काएन, किनकि केही पनि असफल भएन; त्यसैले यसको विफलता मार्ग लाइभमा परीक्षण गरिएन।
**लाइभमा प्रमाणित गरिएको छैन:** निर्धारित नियम, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
टुल-कल विफलता क्वेरीहरू, अलर्ट नियम र पोर्टल दृश्यहरू।
`tests/test_production_monitoring.py` मा भएका अफलाइन परीक्षणहरूलाई नेटवर्क आवश्यक पर्दैन।

## सफा गर्नुहोस्

यस क्रममा मेटाउनुहोस्। बिलिङ रोकिनका लागि पहिले निर्धारित नियमहरू मेटाउनुहोस्:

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

## समस्या समाधान

| लक्षण | समाधान |
|---|---|
| क्वेरीहरूले कुनै पङ्क्ति फर्काउँदैनन् | रनपछि केही मिनेट पर्खनुहोस्; समयसीमा र `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | पुष्टि गर्नुहोस्। मेसिन ढिलो भएमा `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| मूल्याङ्कन रनहरू असफल हुन्छन् | परियोजनाको Responses एन्डपोइन्टमार्फत एजेन्टलाई कल गर्नुहोस् र `agent_reference`. |
| मूल्याङ्कन नियम अस्वीकृत हुन्छ | परियोजनाको व्यवस्थित पहिचानलाई **Foundry User** Foundry स्रोतमा भूमिका दिनुहोस्। |
| क्वेरीमा पहुँच अस्वीकृत हुन्छ | थप्नुहोस् **Log Analytics Reader** (र सुरक्षित तालिकाहरूका लागि Privileged Monitoring Data Reader). |
| क्वेरी API बाट HTTP 429 आउँछ | सहायकले पर्खाइ बढाउँदै पुनः प्रयास गर्छ; समयसीमा घटाउनुहोस्। |
| गणना दोब्बर देखिन्छ | तपाईं क्लाइन्ट र सेवा स्प्यान दुवै गणना गर्दै हुनुहुन्छ; `gen_ai.agent.version`. |

## मा फिल्टर गर्नुहोस्

- [Foundry एजेन्टहरूका लागि ट्रेसिङ सेटअप गर्नुहोस्](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [क्लाइन्ट-साइड ट्रेसिङ (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [निरन्तर र निर्धारित मूल्याङ्कन (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [एजेन्टहरू अनुगमन गर्ने ड्यासबोर्ड](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## अर्का चरणहरू

- एजेन्टलाई सुधार्न यी सङ्केतहरू [पाठ ९](../../../lesson-9-agent-optimizer).
- मा प्रयोग गर्नुहोस्। मूल्याङ्कनका आधारमा रिलिजहरू स्वीकृत गरेर सुरक्षित रूपमा डिप्लोय गर्नुहोस् [पाठ १३](../../../lesson-13-agent-cicd).
- मा। आवर्ती वा घटनाद्वारा सुरु हुने रनहरू [पाठ १०: रुटिनहरू](../lesson-10-routines/README.md) (मार्फत निर्धारित गर्नुहोस्: पूर्वावलोकन).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->