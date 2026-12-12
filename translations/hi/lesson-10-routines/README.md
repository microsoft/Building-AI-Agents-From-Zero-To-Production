# पाठ 10: रूटीन के साथ एजेंट को शेड्यूल पर या किसी इवेंट पर चलाएँ (पूर्वावलोकन)

> **पूर्वावलोकन.** रूटीन और `azd ai routine` एक्सटेंशन पूर्वावलोकन में हैं और इनमें बदलाव हो सकता है। इस पाठ की जाँच 10 दिसंबर 2026 को Microsoft Learn और लाइव सेवा के आधार पर की गई थी (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

अब तक आप हर एजेंट रन खुद शुरू करते रहे हैं। एक **रूटीन** Microsoft Foundry को बताता है कि ट्रिगर सक्रिय होने पर आपके लिए एजेंट चलाए: किसी तय समय पर, cron शेड्यूल के अनुसार, या कोई इवेंट आने पर। इस पाठ में आप एक छोटा-सा "स्टैंडअप डाइजेस्ट" एजेंट बनाएँगे, उसे एक बार चलने वाले रूटीन और cron रूटीन से चलाएँगे, रन की जाँच करेंगे और सब कुछ हटाएँगे।

## क्या सत्यापित किया गया है

| भाग | स्थिति |
|------|--------|
| ऑफ़लाइन परीक्षण (`tests/test_routines.py`): YAML स्कीमा, cron की न्यूनतम अवधि, सहायक लॉजिक, README कमांड, कोई आइडेंटिफ़ायर नहीं | स्थानीय रूप से सफल; CI हर पुल रिक्वेस्ट पर इन्हें चलाता है |
| Python SDK से एजेंट और रूटीन बनाना; एक बार चलने वाला रूटीन और एक `*/5` cron रूटीन—दोनों सक्रिय हुए और पूरे हुए; `enable`, `disable`, `dispatch`, `list`, `delete` | 10 दिसंबर 2026 को लाइव चलाया गया |
| `azd ai routine create --file`, `show`, `delete` | लाइव रन। `list` ने "No routines found" लौटाया, जबकि रूटीन मौजूद थे; SDK का उपयोग करें `list` (देखें [समस्या-निवारण](#troubleshooting)) |
| रूटीन रन के लिए एजेंट का जवाब पढ़ना | **सत्यापित नहीं.** रन रिकॉर्ड में `response_id`मिलता है, लेकिन हमारे परीक्षण में Responses API से इसे प्राप्त करने पर 404 मिला |
| इवेंट ट्रिगर (`github_issue`Teams `custom`) | **नहीं चलाया गया.** इसके लिए GitHub या Teams कनेक्शन चाहिए; इनका वर्णन केवल Learn के आधार पर किया गया है |
| `azd ai routine update`और `create` के साथ `--trigger/--at/--time-zone` फ़्लैग | **लाइव नहीं चलाया गया** |

## सीखने के उद्देश्य

- समझाएँ कि रूटीन क्या है और क्या नहीं।
- ट्रिगर चुनें (एक बार, बार-बार, इवेंट) और उसकी सीमाओं का ध्यान रखें।
- रूटीन को YAML फ़ाइल के रूप में लिखें या कमांड लाइन अथवा Python से बनाएँ।
- रन इतिहास पढ़ें, रूटीन रोकें और **इसे हटाएँ** ताकि टोकन खर्च होना बंद हो जाए।

## ज़रूरी चीज़ें

- पाठ 1-2 (एक प्रॉम्प्ट एजेंट) और होस्ट किए गए मामले के लिए, [पाठ 4](../lesson-4-agentdeployment/README.md) और [पाठ 5](../lesson-5-hosted-agents-production/README.md).
- एक Microsoft Foundry प्रोजेक्ट, जिसमें `gpt-5.1` डिप्लॉयमेंट हो और जो [समर्थित क्षेत्र](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (में हो (UK West, Switzerland West, Japan West, UAE North या Norway East में नहीं)).
- प्रोजेक्ट पर **Foundry User** भूमिका (या उससे उच्चतर) हो।
- Python 3.12+, Azure CLI (`az login`) और Azure Developer CLI (`azd`) जिसमें routines एक्सटेंशन हो: `azd ext install azure.ai.routines`.

> **लागत.** रूटीन सक्रिय होता रहेगा और हर बार मॉडल चलाएगा, जब तक कि आप उसे हटा न दें। बनाए गए हर रूटीन को हटाएँ। [सफ़ाई](#clean-up) अनुभाग को सबसे पहले ध्यान में रखें, सबसे अंत में नहीं।

## 1. रूटीन क्या है

रूटीन एक संग्रहीत नियम है: **एक ट्रिगर** के साथ **एक कार्रवाई**. ट्रिगर सक्रिय होने पर Foundry, आपके द्वारा सहेजे गए इनपुट के साथ एजेंट को कॉल करता है। रूटीन यह नहीं है:

| यह नहीं है | क्यों |
|-----------|-----|
| एक [A2A](../lesson-7-multi-agent-a2a/README.md) कॉल | A2A में एक एजेंट दूसरे एजेंट को कॉल करता है और आप प्रतीक्षा करते हैं। रूटीन का कोई कॉलर नहीं होता: बाद में प्लेटफ़ॉर्म कॉलर बनता है। |
| आपकी मशीन पर CI जॉब या cron | यह Foundry में, एजेंट की पहचान के साथ चलता है, भले ही आपका लैपटॉप बंद हो। |
| होस्ट किए गए एजेंट का अपना लूप | होस्ट किया गया एजेंट कॉल किए जाने पर आपका कोड चलाता है। रूटीन तय करता है *कब* उसे कॉल करना है। केवल होस्ट किए गए एजेंट के लिए मौजूद रिमाइंडर टूल एजेंट को स्वयं शेड्यूल करने देता है। |

### ट्रिगर

| ट्रिगर `type` | कब सक्रिय होता है | सीमाएँ |
|----------------|-------|--------|
| `schedule` | 5 फ़ील्ड वाले cron एक्सप्रेशन पर | रन के बीच कम-से-कम 5 मिनट (सेवा इसे अस्वीकार करती है `*/2 * * * *`); `time_zone` ज़रूरी (IANA या Windows नाम) |
| `timer` | एक बार, UTC ऑफ़सेट वाले ISO 8601 समय पर | एक बार चलता है; दोहराया नहीं जाता |
| `github_issue` | कोई इश्यू खुलने या बंद होने पर | इसके लिए GitHub कनेक्शन, मालिक, रिपॉज़िटरी और `issue_event` |
| `custom` (Teams) | नए चैनल संदेश पर | इसके लिए Teams कनेक्शन और चैनल का विवरण चाहिए |

### कार्रवाई, इनपुट और पहचान

- कार्रवाई `invoke_agent_responses_api` (Responses प्रोटोकॉल) या `invoke_agent_invocations_api`है। लक्ष्य का नाम इनमें से ठीक एक का उपयोग करके दें: `agent_name` या `agent_endpoint_id`। प्रॉम्प्ट और होस्ट किए गए एजेंट काम करते हैं; वर्कफ़्लो एजेंट नहीं।
- `input` वह इनपुट है जो एजेंट को मिलता है। इवेंट ट्रिगर के लिए इवेंट पेलोड इसकी जगह लेता है।
- डिफ़ॉल्ट रूप से रूटीन **एजेंट की पहचान**. `authorization.identity: creator` के रूप में चलता है, लेकिन इसे केवल रूटीन बनाते समय सेट किया जा सकता है।
- डिस्पैच विफल होने पर फिर से प्रयास किए जाते हैं (5 प्रयासों तक)। रन तब पूरा माना जाता है जब एजेंट एंडपॉइंट 2xx स्थिति के साथ कॉल स्वीकार कर लेता है, न कि जब एजेंट अपना काम पूरा कर लेता है।

### YAML फ़ाइल या कमांड लाइन?

| उपयोग करें | कब |
|-----|------|
| YAML फ़ाइल (`--file`या `manage_routines.py create FILE`) | समीक्षा योग्य, दोहराने योग्य और सोर्स कंट्रोल में रखने योग्य |
| फ़्लैग (`azd ai routine create --trigger ...`) | एक त्वरित प्रयोग |

**टूल के अनुसार फ़ील्ड के नाम अलग-अलग होते हैं.** यहाँ की फ़ाइलें [`routines/`](../../../lesson-10-routines/routines) camelCase नामों का उपयोग करती हैं `azd` अपेक्षा करता है (`cronExpression`, `timeZone`, `agentName`). `azd` अस्वीकार किया गया snake_case में `--file` हमारे परीक्षण में। REST API और Python SDK उपयोग करते हैं snake_case (`cron_expression`), इसलिए `manage_routines.py` आपके लिए रूपांतरण करता है।

## 2. लक्ष्य एजेंट बनाएँ

इस नमूना एजेंट में केवल निर्देश हैं: यह कुछ नोट्स को तीन बुलेट वाले स्टैंडअप डाइजेस्ट में बदलता है। एंडपॉइंट सेट करें, फिर एजेंट बनाएँ।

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

## 3. भेजे बिना रूटीन का पूर्वावलोकन करें

`--dry-run` फ़ाइल की पुष्टि करता है (cron की न्यूनतम अवधि, समय क्षेत्र, एक ट्रिगर, एक एजेंट फ़ील्ड) और SDK बॉडी प्रिंट करता है। कुछ भी नहीं बनाया जाता।

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. अभी से पाँच मिनट बाद एक बार चलाएँ

`--run-in-minutes` फ़ाइल में दी गई placeholder तारीख़ को UTC में "अभी से N मिनट बाद" से बदलता है।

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

बनाने के तुरंत बाद, `runs` में पहले से एक रन दिखाई देता है, `Running` चरण में `queued`। समय बीत जाने पर फिर से देखें: यह बन जाता है `Finished` / `completed`, जिसमें `attempt_source` `timer_delivery`, एक `response_id` और एक `task_id`होता है। हमारे परीक्षण में रन, उसके ट्रिगर समय के लगभग एक सेकंड बाद समाप्त हुआ।

मांग पर रूटीन चलाएँ `dispatch`का उपयोग करके; इनपुट केवल इसी रन पर लागू होता है:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. शेड्यूल पर चलाएँ, फिर रोकें

सप्ताह के दिनों वाला रूटीन बनाएँ, उसे सूचीबद्ध करें, फिर बंद करके दोबारा चालू करें। बंद रूटीन कभी सक्रिय नहीं होता।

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

दोनों `*.disabled.yaml` फ़ाइलें, इनसे बनाए गए रूटीन दिखाती हैं `enabled: false`: शुक्रवार का साप्ताहिक सारांश और एक ऐसा रूटीन जो `authorization.identity: creator`का उपयोग करता है। इन्हें बंद अवस्था में बनाएँ, इनके लिए `show`से पढ़ें, और तभी चालू करें जब आप वाकई ऐसा चाहते हों।

## 6. यही काम `azd`

`azd` उन्हीं फ़ाइलों को पढ़ता है। कमांड के लिए प्रोजेक्ट एंडपॉइंट चाहिए (`-p`, या `azd ai project set`) और साइन-इन किया हुआ `az` सेशन। धीमी मशीन पर Azure CLI टोकन कैश होने तक पहला कॉल साइन-इन त्रुटि के साथ विफल हो सकता है; `az account get-access-token` एक बार चलाएँ और फिर कोशिश करें।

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

फ़्लैग त्वरित प्रयोगों के लिए हैं, उदाहरण के लिए `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`। ट्रिगर प्रकार, कार्रवाई प्रकार और डिस्पैच पहचान केवल बनाते समय सेट किए जा सकते हैं; `update` बाकी सब बदलता है। पूरी सूची के लिए चलाएँ `azd ai routine create --help` ।

## सफ़ाई

पहले **रूटीन, फिर एजेंट हटाएँ**. पीछे छोड़ा गया रूटीन ऐसे एजेंट को कॉल करता रहेगा जो अब मौजूद नहीं है, या यदि एजेंट मौजूद है तो टोकन खर्च करता रहेगा। जो नाम कभी बनाए ही नहीं गए, उनके लिए बस "not found" दिखाई देगा।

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

`list` एजेंट हटाने से पहले इसमें आपकी कोई चीज़ नहीं दिखनी चाहिए।

## ऑफ़लाइन हिस्सों का परीक्षण करें

रिपॉज़िटरी के रूट से: `python -m unittest discover -v -s tests -p test_routines.py`। इसके लिए Azure एक्सेस की ज़रूरत नहीं है।

## समस्या-निवारण

| लक्षण | कारण और समाधान |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron अंतराल 5 मिनट से कम है। इसका उपयोग करें `*/5` या इससे अधिक। |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | आपने `azd` बनाने वाली कमांड को एक snake_case फ़ाइल दी। camelCase का उपयोग करें या इसे इससे बनाएँ `manage_routines.py`. |
| `azd` विफल होता है `AzureDeveloperCLICredential: exit status 1` | धीमा `az` टोकन प्राप्त करना। `az account get-access-token` एक बार चलाएँ, फिर दोबारा कोशिश करें। |
| `azd ai routine list` में "No routines found" दिखता है | संस्करण 1.0.0 में ऐसा देखा गया, जबकि सेवा में रूटीन मौजूद थे। इसका उपयोग करें `python manage_routines.py list`. |
| एक बार चलने वाला रूटीन सक्रिय नहीं होता | `at` अतीत में है, उसमें UTC ऑफ़सेट नहीं है, या रूटीन बंद है। |
| रन का `response_id` | प्राप्त करते समय 404 `runs` हमारे परीक्षण में देखा गया; इसके बजाय रन रिकॉर्ड यहाँ से पढ़ें |
| अनुमति संबंधी त्रुटि | आपके पास प्रोजेक्ट पर Foundry User या उससे उच्चतर भूमिका होनी चाहिए। |

## अगले चरण

- रूटीन रन, लागत और विफलताओं की निगरानी करें [पाठ 12: प्रोडक्शन मॉनिटरिंग](../lesson-12-production-monitoring/README.md).
- एजेंट-से-एजेंट कॉल की तुलना करें [पाठ 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## स्रोत

- [रूटीन के साथ एजेंट चलाएँ (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [होस्ट किए गए एजेंटों के लिए रिमाइंडर टूल (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->