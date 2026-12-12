# पाठ १०: रुटिनमार्फत निर्धारित समय वा घटनामा एजेन्टहरू चलाउनुहोस् (पूर्वावलोकन)

> **पूर्वावलोकन.** रुटिनहरू र `azd ai routine` एक्स्टेन्सन पूर्वावलोकनमा छन् र परिवर्तन हुन सक्छन्। यो पाठ १० डिसेम्बर २०२६ मा Microsoft Learn र प्रत्यक्ष सेवासँग जाँच गरिएको थियो (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

अहिलेसम्म तपाईंले हरेक एजेन्ट रन आफैँ सुरु गर्नुभएको छ। एउटा **रुटिनले** ट्रिगर सक्रिय हुँदा Microsoft Foundry लाई तपाईंका लागि एजेन्ट चलाउन भन्छ: कुनै समयमा, क्रोन तालिकाअनुसार, वा कुनै घटना आएपछि। यस पाठमा तपाईं एउटा सानो «स्ट्यान्डअप डाइजेस्ट» एजेन्ट बनाउनुहुन्छ, एकपटक चल्ने र क्रोन रुटिनबाट चलाउनुहुन्छ, रनहरू जाँच्नुहुन्छ र सबै कुरा मेटाउनुहुन्छ।

## के प्रमाणित गरिएको छ

| भाग | स्थिति |
|------|--------|
| अफलाइन परीक्षणहरू (`tests/test_routines.py`): YAML स्किमा, क्रोनको न्यूनतम अन्तराल, सहायक तर्क, README आदेशहरू, कुनै पहिचानकर्ता छैनन् | स्थानीय रूपमा सफल; CI ले हरेक पुल अनुरोधमा यी परीक्षण चलाउँछ |
| Python SDK प्रयोग गरी एजेन्ट र रुटिनहरू सिर्जना गरियो; एकपटक चल्ने र `*/5` क्रोन रुटिन दुवै चलाइयो र पूरा भए; `enable`, `disable`, `dispatch`, `list`, `delete` | १० डिसेम्बर २०२६ मा प्रत्यक्ष रूपमा चलाइयो |
| `azd ai routine create --file`, `show`, `delete` | प्रत्यक्ष रन। `list` रुटिनहरू हुँदाहुँदै पनि «कुनै रुटिन भेटिएन» फर्कायो; SDK प्रयोग गर्नुहोस् `list` (हेर्नुहोस् [समस्या समाधान](#troubleshooting)) |
| रुटिन रनका लागि एजेन्टको जवाफ पढ्ने | **प्रमाणित गरिएको छैन.** रन रेकर्डले एउटा `response_id`दिन्छ, तर हाम्रो परीक्षणमा Responses API बाट यसलाई ल्याउँदा 404 फर्कियो |
| घटना ट्रिगरहरू (`github_issue`, Teams `custom`) | **चलाइएको छैन.** यीका लागि GitHub वा Teams जडान चाहिन्छ; यहाँ Learn को आधारमा मात्र वर्णन गरिएको छ |
| `azd ai routine update`, र `create` सहित `--trigger/--at/--time-zone` फ्ल्यागहरू | **प्रत्यक्ष रूपमा चलाइएको छैन** |

## सिकाइका उद्देश्यहरू

- रुटिन के हो र के होइन भनेर व्याख्या गर्नुहोस्।
- ट्रिगर छान्नुहोस् (एकपटक चल्ने, दोहोरिने, घटना-आधारित) र यसका सीमाहरूको पालना गर्नुहोस्।
- YAML फाइलका रूपमा रुटिन लेख्नुहोस् वा कमाण्ड लाइन अथवा Python बाट सिर्जना गर्नुहोस्।
- रन इतिहास पढ्नुहोस्, रुटिन रोक्नुहोस्, र **मेटाउनुहोस्** ताकि यसले टोकन खर्च गर्न बन्द गरोस्।

## पूर्वापेक्षाहरू

- पाठ १–२ (प्रम्प्ट एजेन्ट) र, होस्ट गरिएको अवस्थामा, [पाठ ४](../lesson-4-agentdeployment/README.md) र [पाठ ५](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry परियोजना, जसमा `gpt-5.1` डिप्लोयमेन्ट भएको होस् र त्यो [समर्थित क्षेत्रमा](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North वा Norway East बाहेक).
- परियोजनामा **Foundry User** भूमिका (वा सोभन्दा माथिको भूमिका) हुनुपर्छ।
- Python 3.12+, Azure CLI (`az login`) र routines एक्स्टेन्सनसहितको Azure Developer CLI: (`azd`) सहित `azd ext install azure.ai.routines`.

> **लागत.** तपाईंले नमेटाएसम्म रुटिन चलिरहन्छ र हरेक पटक चल्दा मोडेल रन हुन्छ। तपाईंले सिर्जना गरेका सबै रुटिन मेटाउनुहोस्। [सफा गर्ने](#clean-up) खण्डलाई अन्तिममा होइन, सुरुबाटै ध्यानमा राख्नुहोस्।

## १. रुटिन के हो

रुटिन भनेको भण्डारण गरिएको नियम हो: **एउटा ट्रिगर** सँगै **एउटा कार्य**. ट्रिगर सक्रिय हुँदा, Foundry ले तपाईंले भण्डारण गरेको इनपुटसहित एजेन्टलाई कल गर्छ। रुटिन भनेको यी होइन:

| यो होइन | किन |
|-----------|-----|
| एउटा [A2A](../lesson-7-multi-agent-a2a/README.md) कल | A2A मा तपाईं प्रतीक्षा गरिरहँदा एउटा एजेन्टले अर्को एजेन्टलाई कल गर्छ। रुटिनको कुनै कल गर्ने व्यक्ति हुँदैन: पछि प्लेटफर्मले नै कल गर्छ। |
| CI कार्य वा तपाईंको मेसिनमा रहेको क्रोन | यो Foundry भित्र एजेन्टको पहिचान प्रयोग गरेर चल्छ, तपाईंको ल्यापटप बन्द हुँदा पनि। |
| होस्ट गरिएको एजेन्टको आफ्नै लूप | होस्ट गरिएको एजेन्टलाई कल गर्दा यसले तपाईंको कोड चलाउँछ। रुटिनले *कहिले* यसलाई कल गर्ने भनेर निर्णय गर्छ। होस्ट गरिएका एजेन्टका लागि मात्र उपलब्ध रिमाइन्डर टुलले एजेन्टलाई आफैँले समयतालिका बनाउन दिन्छ। |

### ट्रिगरहरू

| ट्रिगर `type` | कहिले सक्रिय हुन्छ | सीमाहरू |
|----------------|-------|--------|
| `schedule` | ५-फिल्डको क्रोन अभिव्यक्तिमा | रनहरूबीच कम्तीमा ५ मिनेटको अन्तर (सेवाले अस्वीकार गर्छ `*/2 * * * *`); `time_zone` आवश्यक (IANA वा Windows नाम) |
| `timer` | UTC अफसेटसहितको ISO 8601 समयअनुसार एकपटक | एकपटक मात्र; दोहोरिँदैन |
| `github_issue` | इशु खोलिँदा वा बन्द गरिँदा | GitHub जडान, मालिक, रिपोजिटरी र `issue_event` |
| `custom` (Teams) | नयाँ च्यानल सन्देशमा | Teams जडान र च्यानल विवरण चाहिन्छ |

### कार्य, इनपुट र पहिचान

- कार्य भनेको `invoke_agent_responses_api` (Responses प्रोटोकल) वा `invoke_agent_invocations_api`हो। लक्ष्यको नाम ठ्याक्कै यीमध्ये एउटामात्र प्रयोग गरी दिनुहोस्: `agent_name` वा `agent_endpoint_id`। प्रम्प्ट र होस्ट गरिएका एजेन्टले काम गर्छन्; वर्कफ्लो एजेन्टले गर्दैनन्।
- `input` एजेन्टले प्राप्त गर्ने कुरा हो। घटना ट्रिगरमा घटनाको पेलोडले यसको ठाउँ लिन्छ।
- पूर्वनिर्धारित रूपमा रुटिन **एजेन्टको पहिचान**. `authorization.identity: creator` अनुसार चल्छ; तर तपाईंले रुटिन सिर्जना गर्दा मात्र यसलाई तपाईंको पहिचानअनुसार चलाउन सेट गर्न सक्नुहुन्छ।
- असफल डिस्प्याचहरू पुनः प्रयास गरिन्छ (५ पटकसम्म प्रयास). एजेन्टले आफ्नो काम पूरा गर्दा होइन, एजेन्टको एन्डपोइन्टले 2xx स्थितिसहितको कल स्वीकार गर्दा रन पूरा भएको मानिन्छ।

### YAML फाइल कि कमाण्ड लाइन?

| प्रयोग गर्नुहोस् | कहिले |
|-----|------|
| YAML फाइल (`--file`, वा `manage_routines.py create FILE`) | समीक्षा गर्न र दोहोर्‍याउन मिल्ने, सोर्स कन्ट्रोलमा राख्न सकिने |
| फ्ल्यागहरू (`azd ai routine create --trigger ...`) | छिटो परीक्षण |

**टुलअनुसार फिल्डका नाम फरक हुन्छन्.** मा भएका फाइलहरूले [`routines/`](../../../lesson-10-routines/routines) camelCase नामहरू प्रयोग गर्छन् `azd` ले अपेक्षा गर्छ (`cronExpression`, `timeZone`, `agentName`). `azd` अस्वीकार गरियो snake_case मा `--file` हाम्रो परीक्षणमा। REST API र Python SDK ले snake_case (`cron_expression`)प्रयोग गर्छन्, त्यसैले `manage_routines.py` आफैँ रूपान्तरण गर्छ।

## २. लक्ष्य एजेन्ट सिर्जना गर्नुहोस्

नमूना एजेन्टमा निर्देशनहरू मात्र छन्: यसले केही टिपोटलाई तीन बुँदाको स्ट्यान्डअप डाइजेस्टमा रूपान्तरण गर्छ। एन्डपोइन्ट सेट गरेर एजेन्ट सिर्जना गर्नुहोस्।

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## ३. पठाउनु अघि रुटिनको पूर्वावलोकन गर्नुहोस्

`--dry-run` फाइलको प्रमाणीकरण गर्छ (क्रोनको न्यूनतम अन्तराल, समय क्षेत्र, एउटा ट्रिगर, एउटा एजेन्ट फिल्ड) र SDK अनुरोधको मुख्य भाग देखाउँछ। केही पनि सिर्जना हुँदैन।

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## ४. अबको पाँच मिनेटपछि एकपटक चलाउनुहोस्

`--run-in-minutes` फाइलमा भएको मिति-प्लेसहोल्डरलाई UTC मा «अहिलेभन्दा N मिनेटपछि» ले प्रतिस्थापन गर्छ।

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

सिर्जना गरेको लगत्तै, `runs` एउटा रन देखाइसकेको हुन्छ, `Running` अवस्थामा `queued`. समय बितेपछि फेरि चलाउनुहोस्: यो `Finished` / `completed`हुन्छ, जसमा `attempt_source` `timer_delivery`, एउटा `response_id` र एउटा `task_id`हुन्छ। हाम्रो परीक्षणमा रन ट्रिगर समयको करिब एक सेकेन्डपछि समाप्त भयो।

रुटिनलाई मागअनुसार चलाउनुहोस् `dispatch`; इनपुट यो रनका लागि मात्र लागू हुन्छ:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## ५. तालिकाअनुसार चलाउनुहोस्, त्यसपछि रोक्नुहोस्

हप्ताका दिनमा चल्ने रुटिन सिर्जना गर्नुहोस्, यसको सूची हेर्नुहोस्, त्यसपछि यसलाई निष्क्रिय पारेर फेरि सक्रिय गर्नुहोस्। निष्क्रिय रुटिन कहिल्यै चल्दैन।

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

दुईवटा `*.disabled.yaml` फाइलले यसरी सिर्जना गरिएका रुटिन देखाउँछन्: `enabled: false`: शुक्रबारको समापन, र अर्को `authorization.identity: creator`प्रयोग गर्ने एउटा। तिनलाई निष्क्रिय अवस्थामा सिर्जना गर्नुहोस्, `show`प्रयोग गरी हेर्नुहोस्, र आवश्यक हुँदा मात्र सक्रिय गर्नुहोस्।

## ६. यही कुरा `azd`

`azd` ले ती नै फाइलहरू पढ्छ। आदेशहरूलाई परियोजनाको एन्डपोइन्ट चाहिन्छ (`-p`, वा `azd ai project set`) र साइन इन गरिएको `az` सत्र चाहिन्छ। ढिलो मेसिनमा Azure CLI टोकन क्यास नहुँदासम्म पहिलो कल साइन-इन त्रुटिसहित असफल हुन सक्छ; एकपटक चलाउनुहोस् `az account get-access-token` र फेरि प्रयास गर्नुहोस्।

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

फ्ल्यागहरू छिटो परीक्षणका लागि हुन्, उदाहरणका लागि `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. ट्रिगरको प्रकार, कार्यको प्रकार र डिस्प्याचको पहिचान सिर्जना गर्दामात्र सेट गर्न सकिन्छ; `update` ले बाँकी कुरा परिवर्तन गर्छ। `azd ai routine create --help` पूरा सूचीका लागि चलाउनुहोस्।

## सफा गर्ने

मेटाउनुहोस् **पहिले रुटिनहरू, त्यसपछि एजेन्ट**. मेटाउन छुटेको रुटिनले अस्तित्वमा नरहेको एजेन्टलाई कल गरिरहन्छ, वा एजेन्ट भएमा टोकन खर्च गरिरहन्छ। सिर्जना नै नभएका नामहरूले «भेटिएन» भन्ने सन्देश मात्र दिन्छन्।

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` एजेन्ट मेटाउनुअघि तपाईंका कुनै पनि रुटिन नदेखाइनुपर्ने हो।

## अफलाइन भागहरू परीक्षण गर्नुहोस्

रिपोजिटरीको मूल डाइरेक्टरीबाट: `python -m unittest discover -v -s tests -p test_routines.py`. यसका लागि Azure पहुँच चाहिँदैन।

## समस्या समाधान

| समस्या | कारण र समाधान |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | क्रोन अन्तराल ५ मिनेटभन्दा कम छ। प्रयोग गर्नुहोस् `*/5` वा त्योभन्दा लामो अन्तराल। |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | तपाईंले `azd` सिर्जना गर्ने आदेशमा एउटा snake_case फाइल दिनुभयो। camelCase प्रयोग गर्नुहोस्, वा यसबाट सिर्जना गर्नुहोस् `manage_routines.py`. |
| `azd` चलाउँदा `AzureDeveloperCLICredential: exit status 1` | ढिलो `az` टोकन ल्याइन्छ। चलाउनुहोस् `az account get-access-token` एकपटक, त्यसपछि फेरि प्रयास गर्नुहोस्। |
| `azd ai routine list` मा «कुनै रुटिन भेटिएन» भन्छ | सेवामा रुटिन हुँदाहुँदै पनि 1.0.0 मा यस्तो देखियो। प्रयोग गर्नुहोस् `python manage_routines.py list`. |
| एकपटक चल्ने रुटिन कहिल्यै चल्दैन | `at` विगतको समय हो, UTC अफसेट छैन, वा रुटिन निष्क्रिय छ। |
| रनको `response_id` | ल्याउँदा 404 `runs` हाम्रो परीक्षणमा यस्तो देखियो; यसको सट्टा |
| बाट रन रेकर्ड पढ्नुहोस्। | अनुमति त्रुटि |

## तपाईंलाई परियोजनामा Foundry User वा सोभन्दा माथिको भूमिका चाहिन्छ।

- रुटिन रन, लागत र असफलताहरू हेर्नुहोस् [पाठ १२: उत्पादन अनुगमन](../lesson-12-production-monitoring/README.md).
- एजेन्ट-देखि-एजेन्ट कलसँग तुलना गर्नुहोस् [पाठ ७: A2A](../lesson-7-multi-agent-a2a/README.md).

## स्रोतहरू

- [रुटिनमार्फत एजेन्टहरू चलाउनुहोस् (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [होस्ट गरिएका एजेन्टका लागि रिमाइन्डर टुल (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->