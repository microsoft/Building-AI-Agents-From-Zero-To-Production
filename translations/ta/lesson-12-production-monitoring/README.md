# பாடம் 12: தயாரிப்பு சூழலில் முகவர்களைக் கண்காணித்தல் (தடமறிதல், KQL, தொடர்ச்சியான மதிப்பீடு)

> **நிலை:** 10 டிசம்பர் 2026 அன்று சரிபார்க்கப்பட்டது. சேவையகப் பக்கத் தடமறிதல் பொதுப் பயன்பாட்டுக்கு வந்துள்ளது; கிளையன்ட் பக்க
> தடமறிதல், தொடர்ச்சியான மதிப்பீடு மற்றும் மதிப்பீட்டு எச்சரிக்கைகள் **(முன்னோட்டம்)**. இயக்கப்பட்ட படிகள்
> நேரடி Microsoft Foundry திட்டத்தில் இயக்கப்பட்டவை **சரிபார்க்கப்பட்டது**.

[பாடம் 3](../lesson-3-agent-evals/README.md) தொடங்குவதற்கு முன் முகவரை மதிப்பீடு செய்வது எப்படி என்று கற்பித்தது; மேலும்
கவனிப்புத்தன்மையை அறிமுகப்படுத்தியது. இந்தப் பாடம் **தொடங்கிய பிறகு**: உண்மையான பயனர்கள் என்ன
அனுபவிக்கிறார்கள், அது எவ்வளவு வேகமானது, எவ்வளவு செலவாகிறது, தரம் மாறுகிறதா என்பதைக் கைமுறையாகப் பதிவுகளைப் படிக்காமல் கண்டறிவது பற்றியது.

## நீங்கள் கற்றுக்கொள்வது

- பணியிடத்தை அடிப்படையாகக் கொண்ட **Application Insights** வளத்தை Foundry திட்டத்துடன் இணைக்கவும்; இதனால் ஒவ்வொரு முகவர் இயக்கமும் தடங்களை உருவாக்கும்.
- சேர்க்கவும் **கிளையன்ட் பக்கத் தடமறிதலை** (முன்னோட்டம்) இதனால் உங்கள் சொந்தக் குறியீடும் முகவர் இயக்கமும் ஒரே தடமறிதல் ID-ஐப் பகிரும்.
- தொலைமதிப்பீட்டுத் தரவை வினவ **KQL**: சமீபத்திய இயக்கங்கள், தாமதத்தின் சதவீதப் புள்ளிகள், பிழை விகிதம், டோக்கன் பயன்பாடு மற்றும் செலவு ஆகியவற்றைக் காண்க.
- இணைக்கவும் **தொடர்ச்சியான மதிப்பீட்டு விதியை** (முன்னோட்டம்) இதனால் நேரடி பதில்களில் ஒரு மாதிரி தானாக மதிப்பிடப்பட்டு, பின்னர் மதிப்பெண்களைப் படிக்கலாம்.
- என்பதை அறியவும் `azd ai agent monitor` செய்கிறது (ஹோஸ்ட் செய்யப்பட்ட முகவர்களுக்கு மட்டும்) எச்சரிக்கைகள் எங்கு பொருந்துகின்றன என்பதையும் அறியவும்.

## முன்தேவைகள்

- பாடங்கள் 1–3 முடிக்கப்பட்டிருக்க வேண்டும்; மேலும் Microsoft Foundry திட்டத்தில் `gpt-5.1` பயன்படுத்தல் இருக்க வேண்டும்; `az login` முடிக்கப்பட்டிருக்க வேண்டும்.
- Python 3.12+ மற்றும் `pip install -r requirements.txt` களஞ்சியத்தின் மூல அடைவில் இருக்க வேண்டும்; மேலும்
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights வளத்தையும் Log Analytics பணியிடத்தையும் உருவாக்குவதற்கான உரிமைகள், **Log Analytics Reader**
  வினவல்களை இயக்குவதற்கான அனுமதி அவற்றில் இருக்க வேண்டும்; மேலும் **Foundry User** திட்டத்தின் நிர்வகிக்கப்பட்ட அடையாளத்திற்காக (மதிப்பீட்டு விதிகளுக்குத் தேவை).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ஒதுக்கிடங்களை நிரப்பவும்.

## 1. Application Insights-ஐ திட்டத்துடன் இணைக்கவும்

Log Analytics பணியிடத்தையும் பணியிடத்தை அடிப்படையாகக் கொண்ட Application Insights வளத்தையும் உருவாக்கி, பின்னர் அவற்றை இணைக்கவும்:
Foundry போர்ட்டலில் **செயல்படுத்து > நிர்வாகம்** (அல்லது **உருவாக்கு > முகவர்கள் > தடங்கள்**) என்பதைத் தேர்ந்தெடுத்து **இணை** ஒரு
Application Insights வளத்தை. பின்னர் அறிவுறுத்தல் மற்றும் ஹோஸ்ட் செய்யப்பட்ட முகவர்களுக்கான சேவையகப் பக்கத் தடங்கள் தானாகவே அனுப்பப்படும்;
நீங்கள் குறியீடு எதையும் சேர்க்க வேண்டியதில்லை.

போர்ட்டலில் இதை ஒரே கிளிக்கில் செய்யலாம். இதற்கான ஸ்கிரிப்டை எழுத, வளங்களை உருவாக்க `az`பின்னர் திட்ட
வகையின் இணைப்பைச் சேர்க்கவும் `AppInsights` (இணைப்பு என்பது ARM-இல் திட்டத்தின் குழந்தை வளமாகும்):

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

இணைப்பு சரத்தை `.env` இல் `APPLICATIONINSIGHTS_CONNECTION_STRING` ஆகவும், கூறின் ARM ID-ஐ
`APPINSIGHTS_RESOURCE_ID`ஆகவும் வைக்கவும். App Insights வளத்தை உருவாக்கும்போது உங்கள் வளக் குழுவில் *தோல்வி முரண்பாடுகள்* ஸ்மார்ட் கண்டறிதல்
எச்சரிக்கை விதியும் உருவாகும்; அதை [சுத்தம் செய்தல்](#clean-up).

## 2. முகவரை உருவாக்கி தடங்களை வெளியிடவும்

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (கிளையன்ட் பக்கத் தடமறிதல், **முன்னோட்டம்**) Azure Monitor ஏற்றுமதியை உள்ளமைத்து, மூன்று
கேள்விகளைத் திட்டத்தின் Responses endpoint வழியாகக் கேட்டு, ஒரு **தடமறிதல் ID-ஐ**. கோரிக்கைகள்
உடன் திட்ட endpoint வழியாகச் செல்ல வேண்டும் `agent_reference`இல்லையெனில், தொடர்ச்சியான மதிப்பீட்டால் அவற்றைக் காண முடியாது.
வினவல்களும் பதில்களும் **இல்லை** நீங்கள் `--record-content`ஐ வழங்கினால் மட்டுமே பதிவுசெய்யப்படும்; இதை உருவாக்கநிலையில் மட்டும் பயன்படுத்தவும்.
`--entra-auth` இணைப்பு சரத்தின் விசைக்குப் பதிலாக உங்கள் Entra அடையாளத்தைப் பயன்படுத்தி ஏற்றுமதி செய்கிறது (நேரடி சூழலில் சரிபார்க்கப்படவில்லை).

Application Insights-இல் தொலைமதிப்பீட்டுத் தரவு தோன்ற சில நிமிடங்கள் ஆகும். ஒருமுறை காத்திருந்து, பின்னர் வினவவும். Application Insights-ஐ
இணைத்த உடனேயே, சேவை சேவையகப் பக்க இடைவெளிகளை அதற்கு அனுப்பத் தொடங்க சில நிமிடங்கள் ஆகலாம்:
நேரடி சோதனையில், இணைத்த உடனே அனுப்பப்பட்ட முதல் மூன்று இயக்கங்களில் கிளையன்ட் பக்க இடைவெளிகள் மட்டுமே இருந்தன;
சிறிது நேரம் கழித்து அனுப்பப்பட்ட இயக்கங்களில் இரண்டும் இருந்தன. சேவையகப் பக்க இடைவெளிகள் இல்லாவிட்டால், சிறிது காத்திருந்து மேலும் கேள்விகளை அனுப்பவும்.

## 3. KQL மூலம் தொலைமதிப்பீட்டுத் தரவை வினவவும்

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

மேலுள்ள விலைகள் ஒதுக்கிடங்கள்; தற்போதைய விவரங்களுக்கு Foundry விலைப் பக்கத்தைப் பயன்படுத்தவும்.
முகவர் இடைவெளிகள் `dependencies` அட்டவணையில் சேரும். நேரடி இயக்கத்தில் கவனிக்கப்பட்ட, வினவல்கள் பயன்படுத்தும் புலங்கள்:

| புலம் `customDimensions` | பொருள் |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | இடைவெளியை உருவாக்கிய முகவரும் அதன் பதிப்பும் |
| `gen_ai.request.model`, `gen_ai.response.model` | கோரப்பட்ட மாதிரியும் பதிலளித்த மாதிரியும் (பதிலில் தேதி பின்னொட்டு உள்ளது) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | ஒவ்வொரு மாதிரி அழைப்பிலும் உள்ள டோக்கன்கள், `chat` இடைவெளிகளில் |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ஒரு தடமறிதலை உரையாடல் அல்லது பதிலுடன் இணைக்கவும் |

மக்களை வியப்பில் ஆழ்த்தும் இரண்டு விஷயங்கள்:

- **ஒவ்வொரு இயக்கமும் இருமுறை தோன்றும்.** சேவை வெளியிடுவது `invoke_agent <name>:<version>` மேலும், கிளையன்ட் பக்கத் தடமறிதல் இயக்கத்தில் இருந்தால்,
  உங்கள் செயல்முறை வெளியிடுவது `invoke_agent <name>`. சேவை இடைவெளியில் `gen_ai.agent.version`இருக்கும்; இயக்கம், அளவு மற்றும்
  பிழை வினவல்கள் ஒவ்வொரு இயக்கமும் ஒருமுறை மட்டுமே எண்ணப்படுவதற்காக அந்த இடைவெளியை மட்டும் பயன்படுத்துகின்றன.
- **மாதிரிப் பெயர்களில் தேதி பின்னொட்டு இருக்கும்** (எடுத்துக்காட்டாக `gpt-5.1-2025-11-13`)எனவே, பயன்பாட்டுப் பெயரால் அல்ல, மாதிரிப்படி தொகுக்கவும்.

நேரடி இயக்கத்தில் கவனிக்கப்பட்டவை (3 கேள்விகள்): `chat` p50 சுமார் 1.7 வினாடி, சேவை `invoke_agent` p50 சுமார் 2.5 வினாடி, மேலும்
266 உள்ளீட்டு டோக்கன்களும் 505 வெளியீட்டு டோக்கன்களும். எதுவும் தோல்வியடையாததால், பிழை வினவல் வரிசைகள் எதையும் வழங்கவில்லை. கருவி அழைப்புத்
தோல்வி வினவல்கள் (`execute_tool`) இதே முறையில் எழுதப்பட்டுள்ளன; ஆனால் அவை **நேரடி சூழலில் சரிபார்க்கப்படவில்லை**: செயல்விளக்க முகவரிடம் கருவிகள் எதுவும் இல்லை.

## 4. தொடர்ச்சியான மதிப்பீட்டின் மூலம் நேரடி போக்குவரத்தை மதிப்பிடவும் (முன்னோட்டம்)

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

விதி செயல்பட்டு `responseCompleted`பதில்களின் ஒரு சதவீதத்தை மாதிரியாக எடுக்கிறது (`--sampling-rate`) மேலும் செலவைக் கட்டுப்படுத்துகிறது
`--max-hourly-runs` (சேவையின் இயல்புநிலை ஒரு மணி நேரத்துக்கு 100 இயக்கங்கள்). மாதிரியாகத் தேர்ந்தெடுக்கப்பட்ட ஒவ்வொரு பதிலும் ஒரு மதிப்பீட்டு
இயக்கமாகி, மதிப்பீட்டாளர்களால் மதிப்பிடப்படும் (இயல்புநிலை: பொருத்தம், பணியைப் பின்பற்றுதல், வன்முறை). உண்மையான
போக்குவரத்தில் குறைந்த மாதிரி விகிதத்தைப் பயன்படுத்தவும். ஒரு `scheduled` மாற்றுரு (`--interval-hours`, `--max-traces`) சமீபத்திய தடங்களை நேர அடிப்படையில் மதிப்பிடுகிறது; இது
**முன்னோட்டம்** மேலும் **நேரடி சூழலில் சரிபார்க்கப்படவில்லை**.

நேரடி முடிவு: மூன்று பதில்கள் உருவாக்கப்பட்டு, மூன்று இயக்கங்கள் முடிக்கப்பட்டன. முகவர் சரியாக
மறுத்த, தலைப்புக்குப் பொருந்தாத கோரிக்கைக்கு பொருத்தத்தில் 1.0 மதிப்பெண் கிடைத்தது; அந்த வரம்பை அது எட்டவில்லை. தோல்விகளில் செயல்படுவதற்கு முன் அவற்றைப் படிக்க வேண்டும் என்பதை இது நினைவூட்டுகிறது:
மறுப்பது சரியான நடத்தையாக இருக்கலாம்.

**எந்த API?** இந்தப் பாடம் பயன்படுத்துவது `openai_client.evals.create` உடன் `project_client.evaluation_rules.create_or_update`
ஏனெனில், இன்று Learn-இன் தொடர்ச்சியான மதிப்பீட்டுப் பக்கம் இதைத்தான் ஆவணப்படுத்துகிறது. OpenAI SDK அச்சிடுவது
`DeprecationWarning` Evals API நீக்கப்படுகிறது என்ற செய்தி; Learn அதைப் பற்றிக் குறிப்பிடவில்லை. பக்கத்தை மீண்டும் சரிபார்க்கவும்
இதன் அடிப்படையில் உருவாக்குவதற்கு முன்; இந்தப் பாடம் மாற்று ஒன்றை ஊகித்துச் சொல்லாது.

## 5. இதைப் பயன்படுத்தி நேரடி பதிவுகளைக் கண்காணிக்கவும் `azd ai agent monitor`

ஒரு **ஹோஸ்ட் செய்யப்பட்ட** முகவருக்கு (பாடங்கள் 4, 5 மற்றும் 8) கொள்கலன் பதிவுகளைத் தொடர்ச்சியாகப் பெறலாம்:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

இந்தப் பாடத்தில் உள்ள prompt முகவருக்கு இது வேலை செய்யாது. கொடிகள் `azd ai agent monitor
--help` (azd agents 1.3.1) உடன் சரிபார்க்கப்பட்டன; ஆனால் கட்டளை **நேரடி சூழலில் சரிபார்க்கப்படவில்லை**.

## 6. எச்சரிக்கைகளும் டாஷ்போர்டும் (அடுத்தது எங்கே)

நேரடி சூழலில் சரிபார்க்கப்படவில்லை; ஆனால் Application Insights உருவாக்கும்போது *தோல்வி முரண்பாடுகள்* எச்சரிக்கை விதியும் உருவாக்கப்படுகிறது.
Foundry-இன் **உருவாக்கு > முகவர்கள் > கண்காணி** தாவலில் தொடர்ச்சியான மதிப்பீடுகளும், திட்டமிடப்பட்ட சிவப்புக் குழு சோதனையும் (முன்னோட்டம்)
மற்றும் மதிப்பீட்டு எச்சரிக்கைகளும் (முன்னோட்டம்)உங்கள் சொந்த KQL அடிப்படையிலான Azure Monitor எச்சரிக்கை விதிகள் (எடுத்துக்காட்டாக, பிழை விகிதம்
ஒரு வரம்பை விட அதிகமாக இருப்பது) அடுத்த படியாகும்; அவற்றை `kql_queries.py`.

## சரிபார்க்கப்பட்டது

10 டிசம்பர் 2026 அன்று azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 மற்றும் openai 3.63.0 ஆகியவற்றைக் கொண்டு, நேரடி திட்டத்தில் சரிபார்க்கப்பட்டது:
வளங்கள், திட்ட இணைப்பு ஆகியவற்றை உருவாக்குதல், `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` மற்றும் `errors` இறுதி வடிகட்டியுடன் `gen_ai.agent.version`, சரிபார்க்கப்பட்டது
இரண்டு வகை இடைவெளிகளின் மூல எண்ணிக்கையுடன் ஒப்பிட்டு; `trace`, `latency` மற்றும் `tokens` முந்தைய இயக்கத்தில்),
`create_evaluation_rule.py` (மதிப்பீட்டாளர்கள், தொடர்ச்சியான இயக்கம், பட்டியல், முடிவுகள், இடைநிறுத்தம், மீண்டும் தொடக்கம், நீக்கம்) மற்றும் சுத்தம் செய்தல்.
அந்த `errors` வினவல் எந்த வரிசைகளையும் வழங்கவில்லை; எதுவும் தோல்வியடையாததால், அதன் தோல்வி வழி நேரடி சூழலில் சோதிக்கப்படவில்லை.
**நேரடி சூழலில் சரிபார்க்கப்படவில்லை:** திட்டமிடப்பட்ட விதி, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
கருவி அழைப்புத் தோல்வி வினவல்கள், எச்சரிக்கை விதிகள் மற்றும் போர்ட்டல் காட்சிகள். இதில் உள்ள ஆஃப்லைன் சோதனைகளுக்கு
`tests/test_production_monitoring.py` நெட்வொர்க் தேவையில்லை.

## சுத்தம் செய்தல்

இந்த வரிசையில் நீக்கவும். கட்டணம் வசூலாவது நிற்க, முதலில் திட்டமிடப்பட்ட விதிகளை நீக்கவும்:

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

## சிக்கல்தீர்ப்பு

| அறிகுறி | தீர்வு |
|---|---|
| வினவல்கள் எந்த வரிசைகளையும் வழங்கவில்லை | இயக்கத்துக்குப் பிறகு சில நிமிடங்கள் காத்திருக்கவும்; நேர வரம்பையும் `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | மெதுவான கணினி; அமைக்கவும் `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| மதிப்பீட்டு இயக்கங்கள் தோல்வியடைந்ததாக முடிகின்றன | agent-ஐ ஒரு `agent_reference`. |
| மதிப்பீட்டு விதி அனுமதி மறுக்கப்படுகிறது | திட்டத்தின் நிர்வகிக்கப்பட்ட அடையாளத்துக்கு வழங்கவும் **Foundry User** Foundry வளத்தில். |
| வினவலுக்கு அனுமதி மறுக்கப்படுகிறது | சேர்க்கவும் **Log Analytics Reader** (மேலும் பாதுகாக்கப்பட்ட அட்டவணைகளுக்கு Privileged Monitoring Data Reader). |
| வினவல் API-இலிருந்து HTTP 429 பிழை | உதவி நிரல் காத்திருந்து மீண்டும் முயற்சிக்கிறது; நேரச் சாளரத்தைக் குறைக்கவும். |
| எண்ணிக்கைகள் இரட்டிப்பாகத் தெரிகின்றன | நீங்கள் கிளையன்ட் மற்றும் சேவை இடைவெளிகள் இரண்டையும் எண்ணுகிறீர்கள்; இதன்படி வடிகட்டவும் `gen_ai.agent.version`. |

## ஆதாரங்கள்

- [Foundry முகவர்களுக்கான தடமறிதலை அமைத்தல்](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [கிளையன்ட் பக்கத் தடமறிதல் (முன்னோட்டம்)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [தொடர்ச்சியான மற்றும் திட்டமிடப்பட்ட மதிப்பீடு (முன்னோட்டம்)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [முகவர் கண்காணிப்பு டாஷ்போர்டு](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## அடுத்த படிகள்

- முகவரை மேம்படுத்த இந்தச் சைகைகளைப் பயன்படுத்தவும் [பாடம் 9](../../../lesson-9-agent-optimizer).
- மதிப்பீடுகளின் அடிப்படையில் வெளியீடுகளை அனுமதித்து, பாதுகாப்பாக வெளியிடவும் [பாடம் 13](../../../lesson-13-agent-cicd).
- திட்டமிட்ட அல்லது நிகழ்வு சார்ந்த இயக்கங்களை அமைக்கவும் [பாடம் 10: வழக்கமான இயக்கங்கள்](../lesson-10-routines/README.md) (முன்னோட்டம்).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**மறுப்பு**:
இந்த ஆவணம் AI மொழிபெயர்ப்பு சேவை [Co-op Translator](https://github.com/Azure/co-op-translator) பயன்படுத்தி மொழிபெயர்க்கப்பட்டுள்ளது. நாங்கள் துல்லியத்திற்காக முயற்சி செய்துள்ளோம், ஆனால் தானாக செய்யப்படும் மொழிபெயர்ப்புகளில் பிழைகள் அல்லது தவறுகள் இருக்கலாம் என்பதை கவனத்தில் கொள்ளவும். அசல் ஆவணம் அதன் தாய்மொழியில் அதிகாரப்பூர்வ ஆதாரமாக கருதப்பட வேண்டும். முக்கியமான தகவல்களுக்கு, தொழில்நுட்பமான மனித மொழிபெயர்ப்பு பரிந்துரைக்கப்படுகிறது. இந்த மொழிபெயர்ப்பைப் பயன்படுத்துவதால் ஏற்படும் எந்த தவறான புரிதல்கள் அல்லது தவறான விளக்கத்திற்கும் நாங்கள் பொறுப்பில்வில்லை.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->