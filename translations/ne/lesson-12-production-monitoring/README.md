# पाठ १२: उत्पादन वातावरणमा एजेन्टहरू निगरानी गर्नुहोस् (ट्रेसिङ, KQL, निरन्तर मूल्याङ्कन)

> **स्थिति:** १० डिसेम्बर २०२६ मा जाँच गरिएको। सर्भर-साइड ट्रेसिङ सामान्य उपलब्धतामा छ; क्लाइन्ट-साइड
> ट्रेसिङ, निरन्तर मूल्याङ्कन र मूल्याङ्कन अलर्टहरू **(पूर्वावलोकन)**. चलाइएका चरणहरू
> लाइभ Microsoft Foundry परियोजनाविरुद्धका **के प्रमाणित गरिएको छ**.

[पाठ ३](../lesson-3-agent-evals/README.md) सुरु गर्नुअघि एजेन्टको मूल्याङ्कन गर्न सिकायो र
अवलोकनीयताको परिचय दियो। यो पाठ **सुरु गरेपछि**: वास्तविक प्रयोगकर्ताहरूले के
अनुभव गर्छन्, गति र लागत कति छ, र गुणस्तर घटिरहेको छ कि छैन भन्ने कुरा लगहरू हातैले नपढी पत्ता लगाउनेबारे हो।

## तपाईंले के सिक्नुहुनेछ

- कार्यस्थानमा आधारित **Application Insights** स्रोतलाई Foundry परियोजनासँग जोड्नुहोस्, ताकि प्रत्येक एजेन्ट चलाउँदा ट्रेसहरू उत्पन्न होऊन्।
- थप्नुहोस् **क्लाइन्ट-साइड ट्रेसिङ** (पूर्वावलोकन) ताकि तपाईंको आफ्नै कोड र एजेन्ट रनले एउटै ट्रेस ID साझा गरून्।
- टेलिमेट्री सोधपुछ गर्न **KQL**: हालका रन, विलम्बता पर्सेन्टाइल, त्रुटि दर, टोकन प्रयोग र लागत।
- जोड्नुहोस् **निरन्तर मूल्याङ्कन नियम** (पूर्वावलोकन) ताकि लाइभ प्रतिक्रियाहरूको नमुनालाई स्वचालित रूपमा अङ्क दिइयोस्, अनि अङ्कहरू हेर्नुहोस्।
- के `azd ai agent monitor` गर्छ भन्ने जान्नुहोस् (होस्ट गरिएका एजेन्टहरूमा मात्र) र अलर्टहरू कहाँ पर्छन्।

## पूर्वापेक्षाहरू

- पाठ १–३ पूरा; एउटा Microsoft Foundry परियोजना जसमा `gpt-5.1` डिप्लोयमेन्ट छ; `az login` पूरा।
- Python 3.12+ र `pip install -r requirements.txt` रिपोजिटरीको मूल डाइरेक्टरीमा, साथै
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights स्रोत र Log Analytics कार्यस्थान सिर्जना गर्ने अधिकार, **Log Analytics Reader**
  तिनमा क्वेरी चलाउनका लागि, र **Foundry User** परियोजनाको व्यवस्थापित पहिचानका लागि (मूल्याङ्कन नियमलाई आवश्यक).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` र प्लेसहोल्डरहरू भर्नुहोस्।

## १. Application Insights लाई परियोजनासँग जोड्नुहोस्

Log Analytics कार्यस्थान र कार्यस्थानमा आधारित Application Insights स्रोत सिर्जना गर्नुहोस्, त्यसपछि त्यसलाई जोड्नुहोस्:
Foundry पोर्टलमा **सञ्चालन गर्नुहोस् > व्यवस्थापन** (वा **निर्माण गर्नुहोस् > एजेन्टहरू > ट्रेसहरू**) र **जोड्नुहोस्** एउटा
Application Insights स्रोत। त्यसपछि प्रम्प्ट र होस्ट गरिएका एजेन्टका सर्भर-साइड ट्रेसहरू स्वचालित रूपमा प्रवाह हुन्छन्;
तपाईंले कुनै कोड थप्नु पर्दैन।

पोर्टलले यो काम एकै क्लिकमा गर्छ। स्क्रिप्टबाट गर्न, स्रोतहरू सिर्जना गर्नुहोस् `az`, त्यसपछि एउटा परियोजना
श्रेणीको जडान थप्नुहोस् `AppInsights` (यो जडान ARM मा परियोजनाको चाइल्ड हो):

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

जडान स्ट्रिङ यसमा राख्नुहोस् `.env` को रूपमा `APPLICATIONINSIGHTS_CONNECTION_STRING` र कम्पोनेन्टको ARM ID यस रूपमा राख्नुहोस्
`APPINSIGHTS_RESOURCE_ID`. App Insights स्रोत सिर्जना गर्दा तपाईंको स्रोत समूहमा *विफलता विसङ्गतिहरू* स्मार्ट-डिटेक्टर
अलर्ट नियम पनि सिर्जना हुन्छ; यसलाई [सफा गर्नुहोस्](#clean-up).

## २. एजेन्ट सिर्जना गरी ट्रेसहरू उत्पन्न गर्नुहोस्

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (क्लाइन्ट-साइड ट्रेसिङ, **पूर्वावलोकन**) ले Azure Monitor exporter कन्फिगर गर्छ, तीनवटा
प्रश्न परियोजनाको Responses endpoint मार्फत सोध्छ र **ट्रेस ID**. प्रिन्ट गर्छ। अनुरोधहरू
परियोजनाको endpoint मार्फत जानुपर्छ र तिनमा `agent_reference`हुनुपर्छ; अन्यथा निरन्तर मूल्याङ्कनले ती देख्न सक्दैन।
प्रम्प्ट र उत्तरहरू **रेकर्ड** हुँदैनन्, जबसम्म तपाईंले `--record-content`पास गर्नुहुन्न; यसलाई विकासका बेला मात्र प्रयोग गर्नुहोस्।
`--entra-auth` जडान-स्ट्रिङ कुञ्जीको सट्टा तपाईंको Entra पहिचान प्रयोग गरेर निर्यात गर्छ (लाइभ रूपमा प्रमाणित गरिएको छैन).

टेलिमेट्री Application Insights मा देखिन केही मिनेट लाग्छ। एकपटक पर्खनुहोस्, त्यसपछि क्वेरी गर्नुहोस्। Application Insights
जोडेपछि, सर्भर-साइड स्प्यानहरू त्यहाँ रुट हुन थाल्न सेवाले केही मिनेट लिन सक्छ:
लाइभ जाँचमा, जडान गरेलगत्तै पठाइएका पहिलो तीन रनमा क्लाइन्ट-साइड स्प्यान मात्र आए, र
पछि पठाइएका रनमा दुवै प्रकारका स्प्यान आए। सर्भर-साइड स्प्यान नदेखिएमा, केहीबेर पर्खेर थप प्रश्नहरू पठाउनुहोस्।

## ३. KQL प्रयोग गरी टेलिमेट्री सोधपुछ गर्नुहोस्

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

माथिका मूल्यहरू प्लेसहोल्डर हुन्; Foundry को मूल्य निर्धारण पृष्ठमा रहेका हालका तथ्याङ्क प्रयोग गर्नुहोस्।
एजेन्टका स्प्यानहरू `dependencies` तालिकामा आउँछन्। क्वेरीहरूले प्रयोग गर्ने क्षेत्रहरू, सबै लाइभ रनमा देखिएका:

| भित्रको क्षेत्र `customDimensions` | अर्थ |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | कुन एजेन्ट र संस्करणले स्प्यान उत्पन्न गर्‍यो |
| `gen_ai.request.model`, `gen_ai.response.model` | अनुरोध गरिएको मोडेल र जवाफ दिएको मोडेल (प्रतिक्रियामा मिति प्रत्यय हुन्छ) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | प्रति मोडेल कलका टोकनहरू, `chat` स्प्यानहरूमा |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ट्रेसलाई कुराकानी वा प्रतिक्रियासँग जोड्नुहोस् |

मानिसहरूलाई अचम्म लाग्ने दुई कुरा:

- **प्रत्येक रन दुई पटक देखिन्छ.** सेवाले `invoke_agent <name>:<version>` उत्पन्न गर्छ र, क्लाइन्ट-साइड ट्रेसिङ हुँदा,
  तपाईंको प्रक्रियाले `invoke_agent <name>`उत्पन्न गर्छ। सेवा स्प्यानमा `gen_ai.agent.version`हुन्छ; रन, मात्रा र
  त्रुटि क्वेरीहरूले प्रत्येक रन एकपटक मात्र गनियोस् भनेर त्यो एउटा मात्र राख्छन्।
- **मोडेलका नाममा मिति प्रत्यय हुन्छ** (उदाहरणका लागि `gpt-5.1-2025-11-13`), त्यसैले डिप्लोयमेन्टको नामले होइन, मोडेलअनुसार समूह बनाउनुहोस्।

लाइभ रनमा देखिएको (३ प्रश्न): `chat` p50 करिब १.७ सेकेन्ड, सेवा `invoke_agent` p50 करिब २.५ सेकेन्ड, र
२६६ इनपुट तथा ५०५ आउटपुट टोकन। केही पनि असफल नभएकाले त्रुटि क्वेरीले कुनै पङ्क्ति फर्काएन। उपकरण-कल
विफलता क्वेरीहरू (`execute_tool`) पनि त्यस्तै लेखिन्छन्, तर तिनलाई **लाइभ रूपमा प्रमाणित गरिएको छैन**: डेमो एजेन्टसँग कुनै उपकरण छैन।

## ४. निरन्तर मूल्याङ्कनबाट लाइभ ट्राफिकलाई अङ्क दिनुहोस् (पूर्वावलोकन)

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
`--max-hourly-runs` (मा सीमित गर्छ; सेवाको पूर्वनिर्धारित मान प्रतिघण्टा १०० रन हो). नमुना लिइएको प्रत्येक प्रतिक्रिया एउटा मूल्याङ्कन
रन बन्छ, जसलाई मूल्याङ्कनकर्ताहरूले अङ्क दिन्छन् (पूर्वनिर्धारित: सान्दर्भिकता, कार्यपालना, हिंसा). वास्तविक
ट्राफिकमा न्यून नमुना दर प्रयोग गर्नुहोस्। एउटा `scheduled` भेरियन्टले (`--interval-hours`, `--max-traces`) टाइमरअनुसार हालका ट्रेसहरूलाई अङ्क दिन्छ; यो
**पूर्वावलोकन** हो र **लाइभ रूपमा प्रमाणित गरिएको छैन**.

लाइभ नतिजा: तीन प्रतिक्रियाबाट तीनवटा पूरा भएका रन बने। एजेन्टले सही रूपमा
अस्वीकार गरेको विषयबाहिरको अनुरोधले सान्दर्भिकतामा १.० अङ्क पायो र त्यो थ्रेसहोल्ड पूरा गर्न सकेन। यसले असफलतामा
कारबाही गर्नुअघि त्यसलाई पढ्नुपर्छ भन्ने सम्झाउँछ: अस्वीकार गर्नु उचित व्यवहार हुन सक्छ।

**कुन API?** पाठ्यक्रमले `openai_client.evals.create` थप `project_client.evaluation_rules.create_or_update`
प्रयोग गर्छ, किनकि Learn को निरन्तर-मूल्याङ्कन पृष्ठले हाल यही विधि उल्लेख गर्छ। OpenAI SDK ले
`DeprecationWarning` Evals API बहिष्कृत भएको सूचना दिन्छ, र Learn मा त्यसबारे उल्लेख छैन। पृष्ठलाई फेरि जाँच्नुहोस्
यसमा आधारित भएर निर्माण गर्नुअघि; यो पाठले विकल्पबारे अड्कल गर्दैन।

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

यो पाठको प्रम्प्ट एजेन्टका लागि काम गर्दैन। फ्ल्यागहरू जाँचिएका थिए `azd ai agent monitor
--help` (azd agents 1.3.1) सँग, तर कमान्ड **लाइभ रूपमा प्रमाणित गरिएको छैन**.

## ६. अलर्ट र ड्यासबोर्ड (अब कहाँ जाने)

Application Insights सिर्जना गर्दा एउटा *विफलता विसङ्गतिहरू* अलर्ट नियम पनि सिर्जना हुन्छ भन्नेबाहेक, लाइभ रूपमा प्रमाणित गरिएको छैन।
Foundry को **निर्माण गर्नुहोस् > एजेन्टहरू > निगरानी** ट्याबमा आवर्ती मूल्याङ्कन र निर्धारित रेड-टिमिङ (पूर्वावलोकन)
तथा मूल्याङ्कन अलर्टहरू (पूर्वावलोकन)देखिन्छन्। तपाईंको आफ्नै KQL मा आधारित Azure Monitor अलर्ट नियमहरू (जस्तै, त्रुटि दर
थ्रेसहोल्डभन्दा माथि) अर्को चरण हुन्; तिनलाई `kql_queries.py`.

## के प्रमाणित गरिएको छ

मा रहेका क्वेरीहरूबाट बनाउनुहोस्। १० डिसेम्बर २०२६ मा azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 र openai 3.63.0 प्रयोग गरी लाइभ परियोजनाविरुद्ध प्रमाणित गरिएको:
स्रोतहरू सिर्जना गर्ने, परियोजना जडान गर्ने, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` र `errors` मा अन्तिम फिल्टर राख्ने `gen_ai.agent.version`, जाँच गरिएको
दुवै प्रकारका स्प्यानको कच्चा गणनाविरुद्ध; `trace`, `latency` र `tokens` अघिल्लो रनमा),
`create_evaluation_rule.py` (मूल्याङ्कनकर्ता, निरन्तर, सूची, नतिजा, रोक्नुहोस्, पुनः सुरु गर्नुहोस्, मेटाउनुहोस्) र सफाइ।
यो `errors` क्वेरीले कुनै पङ्क्ति फर्काएन, किनकि केही पनि असफल भएको थिएन; त्यसैले यसको विफलता मार्ग लाइभ रूपमा जाँचिएन।
**लाइभ रूपमा प्रमाणित गरिएको छैन:** निर्धारित नियम, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
उपकरण-कल विफलता क्वेरीहरू, अलर्ट नियम र पोर्टल दृश्यहरू।
`tests/test_production_monitoring.py` भित्रका अफलाइन परीक्षणहरूलाई नेटवर्क चाहिँदैन।

## सफा गर्नुहोस्

यस क्रममा मेटाउनुहोस्। बिलिङ रोक्न पहिले निर्धारित नियमहरू मेटाउनुहोस्:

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
| क्वेरीले कुनै पङ्क्ति फर्काउँदैन | रनपछि केही मिनेट पर्खनुहोस्; समयावधि र `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | सुस्त मेसिन; सेट गर्नुहोस् `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| मूल्याङ्कन रन असफल हुन्छन् | परियोजनाको Responses endpoint मार्फत एजेन्टलाई कल गर्नुहोस् र `agent_reference`. |
| मूल्याङ्कन नियम अस्वीकृत हुन्छ | परियोजनाको व्यवस्थापित पहिचानलाई **Foundry User** Foundry स्रोतमा दिनुहोस्। |
| क्वेरीमा पहुँच निषेध गरिएको छ | थप्नुहोस् **Log Analytics Reader** (र सुरक्षित तालिकाहरूका लागि Privileged Monitoring Data Reader). |
| क्वेरी API बाट HTTP 429 | सहायकले अनुरोधहरू बीच पर्खन्छ र पुनः प्रयास गर्छ; समयावधि घटाउनुहोस्। |
| गणना दोब्बर देखिन्छ | तपाईं क्लाइन्ट र सेवा स्प्यान दुवै गन्दै हुनुहुन्छ; यसमा फिल्टर गर्नुहोस् `gen_ai.agent.version`. |

## स्रोतहरू

- [Foundry एजेन्टका लागि ट्रेसिङ सेटअप गर्नुहोस्](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [क्लाइन्ट-साइड ट्रेसिङ (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [निरन्तर र निर्धारित मूल्याङ्कन (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [एजेन्ट निगरानी ड्यासबोर्ड](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## अर्का चरणहरू

- एजेन्टलाई सुधार्न यी सङ्केतहरू प्रयोग गर्नुहोस् [पाठ ९](../../../lesson-9-agent-optimizer).
- मूल्याङ्कनका आधारमा रिलिज रोक्नुहोस् र सुरक्षित रूपमा पठाउनुहोस् [पाठ १३](../../../lesson-13-agent-cicd).
- आवर्ती वा घटना-आधारित रनहरू निर्धारित गर्नुहोस् [पाठ १०: रुटिनहरू](../lesson-10-routines/README.md) (पूर्वावलोकन).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->