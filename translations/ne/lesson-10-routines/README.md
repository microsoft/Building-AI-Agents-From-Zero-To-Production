# पाठ १०: रुटिनहरू प्रयोग गरी एजेन्टहरूलाई तालिका वा घटनाअनुसार चलाउनुहोस् (पूर्वावलोकन)

> **पूर्वावलोकन.** रुटिनहरू र `azd ai routine` एक्सटेन्सन पूर्वावलोकनमा छन् र परिवर्तन हुन सक्छन्। यो पाठ १० डिसेम्बर २०२६ मा Microsoft Learn र लाइभ सेवासँग मिलाएर जाँचिएको थियो (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

अहिलेसम्म तपाईंले एजेन्टका सबै रन आफैँ सुरु गर्नुभएको छ। एउटा **रुटिन** ले ट्रिगर सक्रिय हुँदा तपाईंको सट्टा एजेन्ट चलाउन Microsoft Foundry लाई निर्देशन दिन्छ: तोकिएको समयमा, cron तालिकाअनुसार, वा कुनै घटना आएपछि। यस पाठमा तपाईं सानो «स्ट्यान्डअप डाइजेस्ट» एजेन्ट बनाउनुहुन्छ, एकपटक चल्ने रुटिन र cron रुटिनबाट चलाउनुहुन्छ, रनहरू जाँच्नुहुन्छ, र सबै कुरा मेटाउनुहुन्छ।

## के प्रमाणित गरिएको छ

| भाग | स्थिति |
|------|--------|
| अफलाइन परीक्षणहरू (`tests/test_routines.py`)YAML स्किमा, cron को न्यूनतम अन्तराल, सहायक तर्क, README आदेशहरू, कुनै पहिचानकर्ता छैनन् | स्थानीय रूपमा सफल; CI ले प्रत्येक pull request मा परीक्षण चलाउँछ |
| Python SDK प्रयोग गरेर एजेन्ट र रुटिनहरू बनाउने; एकपटक चल्ने रुटिन र `*/5` cron रुटिन दुवै सक्रिय भएर पूरा भए; `enable`, `disable`, `dispatch`, `list`, `delete` | १० डिसेम्बर २०२६ मा लाइभ रूपमा चलाइयो |
| `azd ai routine create --file`, `show`, `delete` | लाइभ रूपमा चलाउँदा `list` रुटिनहरू हुँदाहुँदै «No routines found» फर्कायो; SDK प्रयोग गर्नुहोस् `list` (हेर्नुहोस् [समस्या निवारण](#troubleshooting)) |
| रुटिन रनका लागि एजेन्टको जवाफ पढ्ने | **प्रमाणित गरिएको छैन.** रन रेकर्डले एउटा `response_id`दिन्छ, तर हाम्रो परीक्षणमा Responses API बाट त्यो ल्याउँदा 404 आयो |
| घटना ट्रिगरहरू (`github_issue`Teams `custom`) | **चलाइएको छैन.** यसका लागि GitHub वा Teams जडान चाहिन्छ; यहाँ Learn को आधारमा मात्र वर्णन गरिएको छ |
| `azd ai routine update`, र `create` सहित `--trigger/--at/--time-zone` फ्ल्यागहरू | **लाइभ रूपमा चलाइएको छैन** |

## सिकाइका उद्देश्यहरू

- रुटिन के हो र के होइन भनेर व्याख्या गर्नुहोस्।
- एउटा ट्रिगर छान्नुहोस् (एकपटक चल्ने, आवर्ती, घटना) र यसका सीमाहरू पालना गर्नुहोस्।
- YAML फाइलका रूपमा रुटिन लेख्नुहोस् वा कमान्ड लाइन अथवा Python बाट बनाउनुहोस्।
- रन इतिहास पढ्नुहोस्, रुटिन रोक्नुहोस्, र **त्यसलाई मेटाउनुहोस्** ताकि टोकन खर्च हुन बन्द होस्।

## पूर्वापेक्षाहरू

- पाठ १–२ (प्रॉम्प्ट एजेन्ट) र होस्ट गरिएको अवस्थामा, [पाठ ४](../lesson-4-agentdeployment/README.md) र [पाठ ५](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry परियोजना, जसमा `gpt-5.1` डिप्लोयमेन्ट होस्, [समर्थित क्षेत्रमा](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North वा Norway East होइन).
- परियोजनामा **Foundry User** भूमिका (वा सोभन्दा माथिको भूमिका) चाहिन्छ।
- Python 3.12+, Azure CLI (`az login`) र Azure Developer CLI (`azd`) रुटिन्स एक्सटेन्सनसहित: `azd ext install azure.ai.routines`.

> **लागत.** तपाईंले मेटाएसम्म रुटिन चलिरहन्छ, र प्रत्येक पटक चल्दा मोडेल चल्छ। तपाईंले बनाएका सबै रुटिन मेटाउनुहोस्। [सफाइ](#clean-up) खण्ड तपाईंको ध्यानमा पहिले आउनुपर्छ, अन्तिममा होइन।

## १. रुटिन भनेको के हो

रुटिन भनेको भण्डारण गरिएको नियम हो: **एउटा ट्रिगर** साथै **एउटा कार्य**. ट्रिगर सक्रिय हुँदा Foundry ले तपाईंले भण्डारण गरेको इनपुटसहित एजेन्टलाई बोलाउँछ। रुटिन यीमध्ये होइन:

| यो होइन | किन |
|-----------|-----|
| एउटा [A2A](../lesson-7-multi-agent-a2a/README.md) कल | A2A मा तपाईं पर्खिरहँदा एउटा एजेन्टले अर्को एजेन्टलाई बोलाउँछ। रुटिनमा बोलाउने पक्ष हुँदैन: पछि प्लेटफर्मले बोलाउँछ। |
| तपाईंको मेसिनमा चल्ने CI काम वा cron | तपाईंको ल्यापटप बन्द हुँदा पनि, एजेन्टको पहिचान प्रयोग गरेर यो Foundry मा चल्छ। |
| होस्ट गरिएको एजेन्टको आफ्नै लूप | होस्ट गरिएको एजेन्ट बोलाइँदा तपाईंको कोड चलाउँछ। रुटिनले निर्णय गर्छ *कहिले* यसलाई बोलाउने। होस्ट गरिएको एजेन्टका लागि मात्र उपलब्ध रिमाइन्डर उपकरणले एजेन्टलाई आफैँ तालिका बनाउन दिन्छ। |

### ट्रिगरहरू

| ट्रिगर `type` | कहिले सक्रिय हुन्छ | सीमाहरू |
|----------------|-------|--------|
| `schedule` | ५-फिल्डको cron अभिव्यक्तिमा | रनहरूबीच कम्तीमा ५ मिनेटको अन्तर (सेवाले अस्वीकार गर्छ `*/2 * * * *`); `time_zone` आवश्यक (IANA वा Windows नाम) |
| `timer` | UTC अफसेटसहितको ISO 8601 समयमा एकपटक | एकपटक मात्र; दोहोरिँदैन |
| `github_issue` | कुनै issue खोल्दा वा बन्द गर्दा | GitHub जडान, मालिक, रिपोजिटरी र `issue_event` |
| `custom` (Teams) | नयाँ च्यानल सन्देश आउँदा | Teams जडान र च्यानल विवरण चाहिन्छ |

### कार्य, इनपुट र पहिचान

- कार्य भनेको `invoke_agent_responses_api` (Responses प्रोटोकल) वा `invoke_agent_invocations_api`हो। लक्ष्यको नाम यीमध्ये ठ्याक्कै एउटाबाट दिनुहोस् `agent_name` वा `agent_endpoint_id`। प्रॉम्प्ट र होस्ट गरिएका एजेन्टले काम गर्छन्; workflow एजेन्टले गर्दैनन्।
- `input` एजेन्टले प्राप्त गर्ने कुरा हो। घटना ट्रिगरहरूमा घटनाको payload ले यसको ठाउँ लिन्छ।
- पूर्वनिर्धारित रूपमा रुटिन एजेन्टको **पहिचानका रूपमा**. `authorization.identity: creator` चलाउँछ, तर रुटिन बनाउँदा मात्र तपाईं यसलाई सेट गर्न सक्नुहुन्छ।
- असफल dispatch पुनः प्रयास गरिन्छ (५ पटकसम्म)। एजेन्टले आफ्नो काम पूरा गर्दा होइन, एजेन्टको endpoint ले 2xx स्थितिसहित कल स्वीकार गर्दा रनलाई पूरा भएको मानिन्छ।

### YAML फाइल कि कमान्ड लाइन?

| प्रयोग गर्नुहोस् | कहिले |
|-----|------|
| YAML फाइल (`--file`वा `manage_routines.py create FILE`) | समीक्षा गर्न मिल्ने, दोहोर्‍याउन मिल्ने, स्रोत नियन्त्रणमा राख्न मिल्ने |
| फ्ल्यागहरू (`azd ai routine create --trigger ...`) | छिटो प्रयोग |

**उपकरणअनुसार फिल्डका नाम फरक हुन्छन्.** मा रहेका फाइलहरूले [`routines/`](../../../lesson-10-routines/routines) camelCase नामहरू प्रयोग गर्छन् `azd` अपेक्षा गर्छ (`cronExpression`, `timeZone`, `agentName`). `azd` अस्वीकार गरियो snake_case मा `--file` हाम्रो परीक्षणमा। REST API र Python SDK ले snake_case (`cron_expression`)प्रयोग गर्छन्, त्यसैले `manage_routines.py` तपाईंका लागि रूपान्तरण गर्छ।

## २. लक्ष्य एजेन्ट बनाउनुहोस्

नमूना एजेन्टमा निर्देशन मात्र छन्: यसले केही टिपोटलाई तीन बुँदाको स्ट्यान्डअप डाइजेस्टमा बदल्छ। endpoint सेट गर्नुहोस्, त्यसपछि एजेन्ट बनाउनुहोस्।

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

## ३. नपठाईकन रुटिनको पूर्वावलोकन गर्नुहोस्

`--dry-run` फाइलको मान्यता जाँच गर्छ (cron को न्यूनतम अन्तराल, समय क्षेत्र, एउटा ट्रिगर, एउटा एजेन्ट फिल्ड) र SDK अनुरोधको विवरण देखाउँछ। केही पनि सिर्जना हुँदैन।

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## ४. अबको पाँच मिनेटमा एकपटक चलाउनुहोस्

`--run-in-minutes` फाइलको नमुना मितिलाई UTC मा «अहिलेभन्दा N मिनेटपछि» ले बदल्छ।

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

सिर्जना गरेलगत्तै, `runs` पहिल्यै एउटा रन देखाउँछ, `Running` चरणमा `queued`। समय बितेपछि फेरि चलाउनुहोस्: यो `Finished` / `completed`हुन्छ, जसमा `attempt_source` `timer_delivery`एउटा `response_id` र एउटा `task_id`हुन्छ। हाम्रो परीक्षणमा रन ट्रिगर समयको करिब एक सेकेन्डपछि समाप्त भयो।

मागअनुसार रुटिन सक्रिय गर्नुहोस् `dispatch`; इनपुट यो रनमा मात्र लागू हुन्छ:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## ५. तालिकाअनुसार चलाउनुहोस्, त्यसपछि रोक्नुहोस्

सप्ताहका दिन चल्ने रुटिन बनाउनुहोस्, सूची हेर्नुहोस्, त्यसपछि निष्क्रिय र पुनः सक्रिय गर्नुहोस्। निष्क्रिय रुटिन कहिल्यै चल्दैन।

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

दुईवटा `*.disabled.yaml` फाइलहरूले यी प्रयोग गरेर बनाइएका रुटिन देखाउँछन् `enabled: false`: शुक्रबारको साप्ताहिक सारांश, र अर्कोले प्रयोग गर्ने `authorization.identity: creator`। तिनलाई निष्क्रिय अवस्थामा बनाउनुहोस्, पढ्न प्रयोग गर्नुहोस् `show`, र चलाउने निश्चित भएपछि मात्र सक्रिय गर्नुहोस्।

## ६. यही कुरा `azd`

`azd` ले उही फाइलहरू पढ्छ। आदेशहरूलाई परियोजनाको endpoint चाहिन्छ (`-p`, वा `azd ai project set`) र साइन इन गरिएको `az` सेसन चाहिन्छ। ढिलो मेसिनमा Azure CLI टोकन क्यास नभएसम्म पहिलो कल साइन-इन त्रुटिसहित असफल हुन सक्छ; चलाउनुहोस् `az account get-access-token` एकपटक र फेरि प्रयास गर्नुहोस्।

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

फ्ल्यागहरू छिटो प्रयोगका लागि हुन्, उदाहरणका लागि `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`। ट्रिगर प्रकार, कार्य प्रकार र dispatch पहिचान सिर्जना गर्दा मात्र सेट गर्न सकिन्छ; `update` ले बाँकी कुरा परिवर्तन गर्छ। पूर्ण सूचीका लागि चलाउनुहोस् `azd ai routine create --help` ।

## सफाइ

पहिले **रुटिनहरू, त्यसपछि एजेन्ट मेटाउनुहोस्**. पछाडि छोडिएको रुटिनले अस्तित्वमै नरहेको एजेन्टलाई बोलाइरहन्छ, वा एजेन्ट बाँकी भए टोकन खर्च गरिरहन्छ। सिर्जना नभएका नामले «not found» मात्र देखाउँछन्।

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

`list` एजेन्ट मेटाउनुअघि तपाईंका कुनै पनि रुटिन बाँकी नरहेको देखाउनुपर्छ।

## अफलाइन भागहरू परीक्षण गर्नुहोस्

रिपोजिटरीको मूल डाइरेक्टरीबाट: `python -m unittest discover -v -s tests -p test_routines.py`यसका लागि Azure पहुँच चाहिँदैन।

## समस्या निवारण

| लक्षण | कारण र समाधान |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron अन्तराल ५ मिनेटभन्दा कम छ। प्रयोग गर्नुहोस् `*/5` वा त्योभन्दा लामो अन्तराल। |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | तपाईंले `azd` बनाउने आदेशलाई एउटा snake_case फाइल दिनुभयो। camelCase प्रयोग गर्नुहोस् वा यसबाट बनाउनुहोस् `manage_routines.py`. |
| `azd` चलाउँदा `AzureDeveloperCLICredential: exit status 1` | ढिलो `az` टोकन ल्याउने काम। चलाउनुहोस् `az account get-access-token` एकपटक, त्यसपछि फेरि प्रयास गर्नुहोस्। |
| `azd ai routine list` «No routines found» देखाउँछ | सेवामा रुटिनहरू हुँदाहुँदै संस्करण 1.0.0 मा यस्तो देखिएको थियो। प्रयोग गर्नुहोस् `python manage_routines.py list`. |
| एकपटक चल्ने रुटिन कहिल्यै सक्रिय हुँदैन | `at` विगतको समय हो, UTC अफसेट छैन, वा रुटिन निष्क्रिय छ। |
| रनको `response_id` | ल्याउँदा 404 आयो `runs` हाम्रो परीक्षणमा यस्तो देखियो; यसको सट्टा रन रेकर्ड यहाँबाट पढ्नुहोस् |
| अनुमति त्रुटि | परियोजनामा तपाईंलाई Foundry User वा त्योभन्दा माथिको भूमिका चाहिन्छ। |

## अर्का कदमहरू

- रुटिनका रन, लागत र असफलताहरू यहाँ हेर्नुहोस् [पाठ १२: उत्पादन अनुगमन](../lesson-12-production-monitoring/README.md).
- एजेन्ट-देखि-एजेन्ट कलसँग तुलना गर्नुहोस् [पाठ ७: A2A](../lesson-7-multi-agent-a2a/README.md).

## स्रोतहरू

- [रुटिन प्रयोग गरी एजेन्टहरू चलाउनुहोस् (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [होस्ट गरिएका एजेन्टका लागि रिमाइन्डर उपकरण (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->