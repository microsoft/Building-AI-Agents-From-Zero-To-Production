# பாடம் 12: தயாரிப்பு சூழலில் முகவர்களைக் கண்காணித்தல் (tracing, KQL, தொடர்ச்சியான மதிப்பீடு)

> **நிலை:** 10 டிசம்பர் 2026 அன்று சரிபார்க்கப்பட்டது. சேவையகப் பக்க tracing பொதுப் பயன்பாட்டிற்கு வந்துள்ளது; கிளையன்ட் பக்க
> tracing, தொடர்ச்சியான மதிப்பீடு மற்றும் Evaluation Alerts ஆகியவை **(முன்னோட்டம்)**. இயக்கப்பட்ட படிகள்
> நேரடி Microsoft Foundry திட்டத்தில் **சரிபார்க்கப்பட்டது**.

[பாடம் 3](../lesson-3-agent-evals/README.md) தொடங்குவதற்கு முன் ஒரு முகவரை மதிப்பீடு செய்வது எப்படி என்று கற்பித்தது; மேலும்
கண்காணிப்புத் திறனை அறிமுகப்படுத்தியது. இந்தப் பாடம் **தொடங்கிய பிறகு**: உண்மையான பயனர்கள் என்ன
அனுபவிக்கிறார்கள், அது எவ்வளவு வேகமாகவும் செலவு மிக்கதாகவும் உள்ளது, தரம் மாறுகிறதா என்பதையும் பதிவுகளை கையால் படிக்காமலேயே நீங்கள் அறிந்துகொள்வது பற்றியது.

## நீங்கள் கற்றுக்கொள்வது

- workspace-அடிப்படையிலான **Application Insights** வளத்தை Foundry திட்டத்துடன் இணைத்து, ஒவ்வொரு முகவர் இயக்கமும் traces உருவாக்குவதை உறுதிசெய்யவும்.
- சேர்க்கவும் **கிளையன்ட் பக்க tracing** (முன்னோட்டம்) இதனால் உங்கள் சொந்தக் குறியீடும் முகவர் இயக்கமும் ஒரே trace ID-ஐப் பகிரும்.
- தொலைத்தொடர்புத் தரவை வினவவும் **KQL**: சமீபத்திய இயக்கங்கள், தாமத நேரப் பர்சென்டைல்கள், பிழை விகிதம், token பயன்பாடு மற்றும் செலவு ஆகியவற்றைப் பார்க்கவும்.
- இணைக்கவும் **தொடர்ச்சியான மதிப்பீட்டு விதியை** (முன்னோட்டம்) இதனால் நேரடி பதில்களின் ஒரு மாதிரி தானாக மதிப்பிடப்படும்; பின்னர் மதிப்பெண்களைப் படிக்கவும்.
- என்ன `azd ai agent monitor` செய்கிறது (ஹோஸ்ட் செய்யப்பட்ட முகவர்கள் மட்டும்) என்பதையும், எச்சரிக்கைகள் எங்கு பொருந்துகின்றன என்பதையும் அறிந்துகொள்ளவும்.

## முன்நிபந்தனைகள்

- பாடங்கள் 1–3 முடிக்கப்பட்டிருக்க வேண்டும்; மேலும் `gpt-5.1` deployment உள்ள Microsoft Foundry திட்டம்; `az login` முடிக்கப்பட்டிருக்க வேண்டும்.
- Python 3.12+ மற்றும் `pip install -r requirements.txt` களஞ்சியத்தின் மூலக் கோப்புறையில் இருக்க வேண்டும்; மேலும்
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights வளத்தையும் Log Analytics பணியிடத்தையும் உருவாக்குவதற்கான உரிமைகள், **Log Analytics Reader**
  வினவல்களை இயக்க அவற்றின் மீது அந்தப் பங்கு, மேலும் **Foundry User** திட்டத்தின் நிர்வகிக்கப்பட்ட அடையாளத்திற்கான பங்கு (மதிப்பீட்டு விதிகளுக்குத் தேவை).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ஒதுக்கிடங்களை நிரப்பவும்.

## 1. Application Insights-ஐ திட்டத்துடன் இணைக்கவும்

Log Analytics பணியிடத்தையும் workspace-அடிப்படையிலான Application Insights வளத்தையும் உருவாக்கி, பின்னர் அவற்றை இணைக்கவும்:
Foundry போர்ட்டலில் **இயக்குதல் > நிர்வாகம்** (அல்லது **உருவாக்கு > முகவர்கள் > Traces**) என்பதைத் தேர்ந்தெடுத்து **இணை** ஒரு
Application Insights வளத்தை. பின்னர் prompt மற்றும் ஹோஸ்ட் செய்யப்பட்ட முகவர்களுக்கான சேவையகப் பக்க traces தானாகப் பாயும்;
நீங்கள் எந்தக் குறியீடும் சேர்க்க வேண்டியதில்லை.

போர்ட்டலில் இதை ஒரே கிளிக்கில் செய்யலாம். இதை script மூலம் செய்ய, வளங்களை உருவாக்க `az`, பின்னர் திட்டத்தின்
வகை இணைப்பைச் சேர்க்கவும் `AppInsights` (இந்த இணைப்பு ARM-இல் திட்டத்தின் கீழ்நிலை வளமாகும்):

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

இணைப்புச் சரத்தை இதில் வைக்கவும் `.env` என `APPLICATIONINSIGHTS_CONNECTION_STRING` கூறைச் சார்ந்த ARM id-ஐ இதில் வைக்கவும்
`APPINSIGHTS_RESOURCE_ID`. App Insights வளத்தை உருவாக்கும்போது உங்கள் வளக் குழுவில் *Failure Anomalies* ஸ்மார்ட்-டிடெக்டர்
எச்சரிக்கை விதியும் உருவாகும்; அதை இதில் நினைவில் கொள்ளவும் [சுத்தம் செய்](#clean-up).

## 2. முகவரை உருவாக்கி traces வெளியிடவும்

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (கிளையன்ட் பக்க tracing, **முன்னோட்டம்**) Azure Monitor exporter-ஐ அமைத்து, மூன்று
கேள்விகளை திட்டத்தின் Responses endpoint வழியாகக் கேட்டு, **Trace ID**. கோரிக்கைகள்
உடன் திட்ட endpoint வழியாகச் செல்ல வேண்டும் `agent_reference`; இல்லையெனில் தொடர்ச்சியான மதிப்பீட்டால் அவற்றைக் காண முடியாது.
நீங்கள் **அனுப்பாவிட்டால், prompts மற்றும் பதில்கள்** பதிவுசெய்யப்படாது `--record-content`; இதை மேம்பாட்டு சூழலில் மட்டும் பயன்படுத்தவும்.
`--entra-auth` இணைப்புச் சரத்தின் விசைக்குப் பதிலாக உங்கள் Entra அடையாளத்தைப் பயன்படுத்தி ஏற்றுமதி செய்கிறது (நேரடிச் சூழலில் சரிபார்க்கப்படவில்லை).

தொலைத்தொடர்புத் தரவு Application Insights-இல் தோன்ற சில நிமிடங்கள் ஆகும். ஒருமுறை காத்திருந்து, பின்னர் வினவவும். நீங்கள்
Application Insights-ஐ இணைத்த உடனே, சேவையகப் பக்க spans-ஐ அதற்கு அனுப்பத் தொடங்கச் சேவைக்கு சில நிமிடங்கள் ஆகலாம்:
நேரடி சரிபார்ப்பில், இணைத்த உடனே அனுப்பப்பட்ட முதல் மூன்று இயக்கங்களில் கிளையன்ட் பக்க spans மட்டுமே இருந்தன;
பின்னர் அனுப்பப்பட்ட இயக்கங்களில் இரண்டும் இருந்தன. சேவையகப் பக்க spans இல்லையெனில், சிறிது நேரம் காத்திருந்து மேலும் கேள்விகளை அனுப்பவும்.

## 3. KQL மூலம் தொலைத்தொடர்புத் தரவை வினவவும்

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

மேலே உள்ள விலைகள் ஒதுக்கிட மதிப்புகள்; Foundry விலைப் பக்கத்திலிருந்து தற்போதைய மதிப்புகளைப் பயன்படுத்தவும்.
முகவர் spans `dependencies` அட்டவணையில் சேரும். வினவல்கள் பயன்படுத்தும் புலங்கள், நேரடி இயக்கத்தில் அனைத்தும் காணப்பட்டன:

| புலம் `customDimensions` | பொருள் |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | எந்த முகவரும் பதிப்பும் span-ஐ உருவாக்கியது |
| `gen_ai.request.model`, `gen_ai.response.model` | கோரப்பட்ட மாதிரியும் பதிலளித்த மாதிரியும் (பதிலில் தேதி பின்னொட்டு உள்ளது) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | ஒவ்வொரு மாதிரி அழைப்பிற்குமான token-கள், `chat` spans-இல் |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ஒரு trace-ஐ உரையாடல் அல்லது பதிலுடன் இணைக்கவும் |

மக்களை வியப்பில் ஆழ்த்தும் இரண்டு விஷயங்கள்:

- **ஒவ்வொரு இயக்கமும் இருமுறை தோன்றும்.** சேவை வெளியிடுவது `invoke_agent <name>:<version>` மற்றும், கிளையன்ட் பக்க tracing பயன்படுத்தப்படும்போது,
  உங்கள் செயல்முறை வெளியிடுவது `invoke_agent <name>`. சேவை span-இல் `gen_ai.agent.version`இருக்கும்; இயக்கம், அளவு மற்றும்
  பிழை வினவல்கள் அவற்றில் ஒன்றை மட்டும் வைத்துக்கொள்ளும்; இதனால் ஒவ்வொரு இயக்கமும் ஒருமுறை மட்டுமே கணக்கிடப்படும்.
- **மாதிரிப் பெயர்களில் தேதி பின்னொட்டு இருக்கும்** (எடுத்துக்காட்டாக `gpt-5.1-2025-11-13`), ஆகவே deployment பெயரால் அல்ல, மாதிரியால் குழுவாக்கவும்.

நேரடி இயக்கத்தில் காணப்பட்டது (3 கேள்விகள்): `chat` p50 சுமார் 1.7 வி., சேவை `invoke_agent` p50 சுமார் 2.5 வி., மேலும்
266 உள்ளீட்டு token-களும் 505 வெளியீட்டு token-களும். எதுவும் தோல்வியடையாததால் பிழை வினவல் எந்த வரிகளையும் வழங்கவில்லை. கருவி அழைப்பு
தோல்வி வினவல்கள் (`execute_tool`) இதே முறையில் எழுதப்பட்டுள்ளன, ஆனால் அவை **நேரடிச் சூழலில் சரிபார்க்கப்படவில்லை**: செயல்விளக்க முகவரிடம் கருவிகள் இல்லை.

## 4. தொடர்ச்சியான மதிப்பீட்டைக் கொண்டு நேரடி போக்குவரத்தை மதிப்பிடவும் (முன்னோட்டம்)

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

விதி செயல்படுவது `responseCompleted`இல், பதில்களின் ஒரு சதவீதத்தை மாதிரியாகத் தேர்ந்தெடுக்கிறது (`--sampling-rate`) மேலும் செலவை வரம்பிடுகிறது
`--max-hourly-runs` (சேவையின் இயல்புநிலை மணிக்கு 100 இயக்கங்கள்). மாதிரியாகத் தேர்ந்தெடுக்கப்பட்ட ஒவ்வொரு பதிலும் ஒரு மதிப்பீட்டு இயக்கமாகிறது
மதிப்பீட்டாளர்களால் மதிப்பிடப்படும் (இயல்புநிலை: பொருத்தம், பணியைப் பின்பற்றுதல், வன்முறை). உண்மையான
போக்குவரத்தில் குறைந்த மாதிரி விகிதத்தைப் பயன்படுத்தவும். ஒரு `scheduled` மாற்று வகை (`--interval-hours`, `--max-traces`) சமீபத்திய traces-ஐ கால அட்டவணைப்படி மதிப்பிடும்; இது
**முன்னோட்டம்** மேலும் **நேரடிச் சூழலில் சரிபார்க்கப்படவில்லை**.

நேரடி முடிவு: மூன்று பதில்கள் மூன்று நிறைவடைந்த இயக்கங்களை உருவாக்கின. முகவர் சரியாக
மறுத்த, தலைப்புக்கு அப்பாற்பட்ட கோரிக்கை பொருத்தத்தில் 1.0 மதிப்பெண் பெற்றது; அந்த வரம்பில் தோல்வியடைந்தது. தோல்விகளின் மீது
செயல்படுவதற்கு முன் அவற்றைப் படிக்க வேண்டும் என்பதை இது நினைவூட்டுகிறது: மறுப்பதே சரியான நடத்தையாக இருக்கலாம்.

**எந்த API??** இந்தப் பாடம் பயன்படுத்துவது `openai_client.evals.create` மேலும் `project_client.evaluation_rules.create_or_update`
ஏனெனில் இன்றைய நிலவரப்படி Learn தொடர்ச்சியான மதிப்பீட்டுப் பக்கம் ஆவணப்படுத்துவது அதைத்தான். OpenAI SDK பின்வருமாறு அச்சிடுகிறது:
`DeprecationWarning` Evals API நிராகரிக்கப்பட்டுவிட்டது என்ற எச்சரிக்கையை; Learn அதைக் குறிப்பிடவில்லை. பக்கத்தை மீண்டும் சரிபார்க்கவும்
இதன் அடிப்படையில் உருவாக்குவதற்கு முன்; இந்தப் பாடம் மாற்று எதையும் ஊகித்துச் சொல்லாது.

## 5. நேரடி பதிவுகளைப் பார்க்கவும் `azd ai agent monitor`

ஒரு **ஹோஸ்ட் செய்யப்பட்ட** முகவருக்கு (பாடங்கள் 4, 5 மற்றும் 8) கொள்கலன் பதிவுகளை நேரடியாகப் பார்க்கலாம்:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

இந்தப் பாடத்தில் உள்ள prompt முகவருக்கு இது வேலை செய்யாது. கொடிகள் சரிபார்க்கப்பட்டன `azd ai agent monitor
--help` (azd agents 1.3.1) ஆனால் கட்டளை **நேரடிச் சூழலில் சரிபார்க்கப்படவில்லை**.

## 6. எச்சரிக்கைகளும் டாஷ்போர்டும் (அடுத்து எங்கு செல்வது)

Application Insights உருவாக்கப்படும்போது *Failure Anomalies* எச்சரிக்கை விதியும் உருவாகிறது என்பதைத் தவிர, நேரடிச் சூழலில் சரிபார்க்கப்படவில்லை.
Foundry-இன் **உருவாக்கு > முகவர்கள் > கண்காணி** தாவல், மீண்டும் நிகழும் மதிப்பீடுகள், திட்டமிடப்பட்ட red teaming (முன்னோட்டம்)
மற்றும் Evaluation Alerts ஆகியவற்றைக் காட்டுகிறது (முன்னோட்டம்). உங்கள் சொந்த KQL வினவல்களை அடிப்படையாகக் கொண்ட Azure Monitor எச்சரிக்கை விதிகள் (எடுத்துக்காட்டாக, பிழை விகிதம்
ஒரு வரம்பை மீறும்போது) அடுத்த படியாகும்; அவற்றை இதில் உள்ள வினவல்களிலிருந்து உருவாக்கவும் `kql_queries.py`.

## சரிபார்க்கப்பட்டவை

10 டிசம்பர் 2026 அன்று azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 மற்றும் openai 3.63.0 ஆகியவற்றுடன், நேரடி திட்டத்தில் சரிபார்க்கப்பட்டது:
வளங்களை உருவாக்குதல், திட்ட இணைப்பு, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` மற்றும் `errors` இறுதி வடிகட்டியுடன் `gen_ai.agent.version`, சரிபார்க்கப்பட்டது
இரண்டு வகையான span-களின் மூல எண்ணிக்கையுடன் ஒப்பிட்டு; `trace`, `latency` மற்றும் `tokens` முந்தைய இயக்கத்தில்),
`create_evaluation_rule.py` (மதிப்பீட்டாளர்கள், தொடர்ச்சி, பட்டியல், முடிவுகள், இடைநிறுத்தம், மீண்டும் தொடக்கம், நீக்குதல்) மற்றும் சுத்தம் செய்தல்.
இந்த `errors` வினவல் எந்த வரிகளையும் வழங்கவில்லை; ஏனெனில் எதுவும் தோல்வியடையவில்லை. ஆகவே அதன் தோல்விப் பாதை நேரடிச் சூழலில் சோதிக்கப்படவில்லை.
**நேரடிச் சூழலில் சரிபார்க்கப்படவில்லை:** திட்டமிடப்பட்ட விதி, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
கருவி அழைப்பு தோல்வி வினவல்கள், எச்சரிக்கை விதிகள் மற்றும் போர்ட்டல் காட்சிகள். இதில் உள்ள ஆஃப்லைன் சோதனைகளுக்கு
`tests/test_production_monitoring.py` நெட்வொர்க் தேவையில்லை.

## சுத்தம் செய்

இந்த வரிசையில் நீக்கவும். பில்லிங் நிறுத்த முதலில் திட்டமிடப்பட்ட விதிகளை நீக்கவும்:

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

## சிக்கல் தீர்த்தல்

| அறிகுறி | சரிசெய்தல் |
|---|---|
| வினவல்கள் எந்த வரிகளையும் வழங்கவில்லை | இயக்கத்திற்குப் பிறகு சில நிமிடங்கள் காத்திருக்கவும்; நேர வரம்பையும் `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | சரிபார்க்கவும். கணினி மெதுவாக இருந்தால், இதை அமைக்கவும் `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| மதிப்பீட்டு இயக்கங்கள் தோல்வியடைந்த நிலையில் முடிகின்றன | agent-ஐ திட்ட Responses endpoint வழியாக அழைக்கவும்; அதனுடன் `agent_reference`. |
| மதிப்பீட்டு விதி மறுக்கப்படுகிறது | திட்டத்தின் நிர்வகிக்கப்பட்ட அடையாளத்திற்கு வழங்கவும் **Foundry User** Foundry வளத்தின் மீது. |
| வினவல் அனுமதிக்கப்படவில்லை | சேர்க்கவும் **Log Analytics Reader** (பாதுகாக்கப்பட்ட அட்டவணைகளுக்கு Privileged Monitoring Data Reader-ஐயும் சேர்க்கவும்). |
| வினவல் API-யிலிருந்து HTTP 429 | உதவிக் கருவி காத்திருந்து மீண்டும் முயற்சிக்கிறது; நேரச் சாளரத்தைக் குறைக்கவும். |
| எண்ணிக்கைகள் இரட்டிப்பாகத் தெரிகின்றன | நீங்கள் கிளையன்ட் மற்றும் சேவை spans இரண்டையும் எண்ணுகிறீர்கள்; இதன் அடிப்படையில் வடிகட்டவும் `gen_ai.agent.version`. |

## ஆதாரங்கள்

- [Foundry முகவர்களுக்கான tracing அமைத்தல்](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [கிளையன்ட் பக்க tracing (முன்னோட்டம்)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [தொடர்ச்சியான மற்றும் திட்டமிடப்பட்ட மதிப்பீடு (முன்னோட்டம்)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [முகவர் கண்காணிப்பு டாஷ்போர்டு](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## அடுத்த படிகள்

- முகவரை மேம்படுத்த இந்தக் குறியீடுகளைப் பயன்படுத்தவும் [பாடம் 9](../../../lesson-9-agent-optimizer).
- மதிப்பீடுகளின் அடிப்படையில் வெளியீடுகளை அனுமதித்து, பாதுகாப்பாக வெளியிடவும் [பாடம் 13](../../../lesson-13-agent-cicd).
- மீண்டும் நிகழும் அல்லது நிகழ்வு சார்ந்த இயக்கங்களைத் திட்டமிடவும் [பாடம் 10: நடைமுறைகள்](../lesson-10-routines/README.md) (முன்னோட்டம்).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**மறுப்பு**:
இந்த ஆவணம் AI மொழிபெயர்ப்பு சேவை [Co-op Translator](https://github.com/Azure/co-op-translator) பயன்படுத்தி மொழிபெயர்க்கப்பட்டுள்ளது. நாங்கள் துல்லியத்திற்காக முயற்சி செய்துள்ளோம், ஆனால் தானாக செய்யப்படும் மொழிபெயர்ப்புகளில் பிழைகள் அல்லது தவறுகள் இருக்கலாம் என்பதை கவனத்தில் கொள்ளவும். அசல் ஆவணம் அதன் தாய்மொழியில் அதிகாரப்பூர்வ ஆதாரமாக கருதப்பட வேண்டும். முக்கியமான தகவல்களுக்கு, தொழில்நுட்பமான மனித மொழிபெயர்ப்பு பரிந்துரைக்கப்படுகிறது. இந்த மொழிபெயர்ப்பைப் பயன்படுத்துவதால் ஏற்படும் எந்த தவறான புரிதல்கள் அல்லது தவறான விளக்கத்திற்கும் நாங்கள் பொறுப்பில்வில்லை.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->