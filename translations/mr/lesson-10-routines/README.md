# धडा 10&#58; रूटीन किंवा इव्हेंटनुसार एजंट चालवा (पूर्वावलोकन)

> **पूर्वावलोकन.** रूटीन आणि `azd ai routine` extension पूर्वावलोकनात आहेत आणि बदलू शकतात&#46; हा धडा 10 डिसेंबर 2026 रोजी Microsoft Learn आणि लाइव्ह सेवेशी पडताळला होता (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

आतापर्यंत तुम्ही प्रत्येक एजंट रन स्वतः सुरू केला&#46; एक **रूटीन** ट्रिगर सक्रिय झाल्यावर Microsoft Foundry ला तुमच्यासाठी एजंट सुरू करण्यास सांगते&#58; ठरावीक वेळी, cron शेड्यूलनुसार किंवा इव्हेंट आल्यावर&#46; या धड्यात तुम्ही एक छोटा “स्टँडअप डाइजेस्ट” एजंट तयार कराल, तो एकदाच चालणाऱ्या रूटीनमधून आणि cron रूटीनमधून चालवाल, रन तपासाल आणि सर्व काही हटवाल&#46;

## काय पडताळले आहे

| भाग | स्थिती |
|------|--------|
| ऑफलाइन चाचण्या (`tests/test_routines.py`)&#58; YAML स्कीमा, cron ची किमान मर्यादा, हेल्पर लॉजिक, README कमांड्स, कोणतेही आयडेंटिफायर नाहीत | स्थानिक पातळीवर उत्तीर्ण; प्रत्येक pull request वर CI या चाचण्या चालवते |
| Python SDK वापरून एजंट आणि रूटीन तयार करणे; एकदाच चालणारे रूटीन आणि `*/5` cron रूटीन प्रत्येकी सक्रिय झाले आणि पूर्ण झाले; `enable`, `disable`, `dispatch`, `list`, `delete` | 10 डिसेंबर 2026 रोजी लाइव्ह चालवले |
| `azd ai routine create --file`, `show`, `delete` | लाइव्ह रन&#46; `list` रूटीन अस्तित्वात असतानाही “No routines found” परत केले; SDK वापरा `list` (पहा [समस्या निवारण](#troubleshooting)) |
| रूटीन रनसाठी एजंटचे उत्तर वाचणे | **पडताळलेले नाही.** रन रेकॉर्डमध्ये `response_id`, पण आमच्या चाचणीत Responses API मधून ते मिळवताना 404 आले |
| इव्हेंट ट्रिगर्स (`github_issue`, Teams `custom`) | **चालवलेले नाही.** त्यांना GitHub किंवा Teams कनेक्शन आवश्यक आहे; त्यांचे वर्णन फक्त Learn वरून केले आहे |
| `azd ai routine update`, आणि `create` सह `--trigger/--at/--time-zone` फ्लॅग्स | **लाइव्ह चालवलेले नाही** |

## अध्ययनाची उद्दिष्टे

- रूटीन म्हणजे काय आणि काय नाही ते स्पष्ट करा&#46;
- ट्रिगर निवडा (एकदाच चालणारा, आवर्ती, इव्हेंट) आणि त्याच्या मर्यादांचे पालन करा&#46;
- रूटीन YAML फाइल म्हणून लिहा किंवा कमांड लाइन अथवा Python मधून तयार करा&#46;
- रन इतिहास वाचा, रूटीन थांबवा आणि **ते हटवा** म्हणजे टोकन्सचा खर्च थांबेल&#46;

## पूर्वतयारी

- धडे 1&#45;2 (प्रॉम्प्ट एजंट) आणि, होस्ट केलेल्या परिस्थितीसाठी, [धडा 4](../lesson-4-agentdeployment/README.md) आणि [धडा 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry प्रोजेक्ट आणि `gpt-5.1` डिप्लॉयमेंट, एका [समर्थित प्रदेशात](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North किंवा Norway East नव्हे).
- प्रोजेक्टवरील **Foundry User** भूमिका (किंवा त्याहून उच्च) &#46;
- Python 3&#46;12&#43;, Azure CLI (`az login`) आणि Azure Developer CLI (`azd`) routines extension सह&#58; `azd ext install azure.ai.routines`.

> **खर्च.** तुम्ही रूटीन हटवेपर्यंत ते सक्रिय होत राहते आणि प्रत्येक सक्रियतेत मॉडेल चालते&#46; तुम्ही तयार केलेले प्रत्येक रूटीन हटवा&#46; &#42;&#42;स्वच्छता&#42;&#42; [स्वच्छता](#clean-up) विभाग शेवटी नव्हे, तर सुरुवातीपासूनच लक्षात ठेवा&#46;

## 1&#46; रूटीन म्हणजे काय

रूटीन हा साठवलेला नियम आहे&#58; **एक ट्रिगर** आणि **एक कृती**. ट्रिगर सक्रिय झाल्यावर Foundry तुम्ही साठवलेल्या इनपुटसह तुमच्या एजंटला कॉल करते&#46; रूटीन म्हणजे हे नाही&#58;

| हे नाही | का |
|-----------|-----|
| एक [A2A](../lesson-7-multi-agent-a2a/README.md) कॉल | A2A म्हणजे तुम्ही वाट पाहत असताना एका एजंटने दुसऱ्याला कॉल करणे&#46; रूटीनमध्ये कॉलर नसतो&#58; प्लॅटफॉर्म नंतर कॉलर बनतो&#46; |
| तुमच्या मशीनवरील CI जॉब किंवा cron | तुमचा लॅपटॉप बंद असतानाही ते एजंटच्या ओळखीसह Foundry मध्ये चालते&#46; |
| होस्ट केलेल्या एजंटचे स्वतःचे लूप | होस्ट केलेला एजंट कॉल केल्यावर तुमचा कोड चालवतो&#46; रूटीन ठरवते *केव्हा* त्याला कॉल करायचे&#46; फक्त होस्ट केलेल्या एजंटसाठीचे reminder tool एजंटला स्वतःचे वेळापत्रक ठरवू देते&#46; |

### ट्रिगर्स

| ट्रिगर `type` | केव्हा सक्रिय होते | मर्यादा |
|----------------|-------|--------|
| `schedule` | 5&#45;फील्ड cron एक्सप्रेशनवर | रनमध्ये किमान 5 मिनिटांचे अंतर (सेवा नाकारते `*/2 * * * *`); `time_zone` आवश्यक (IANA किंवा Windows नाव) |
| `timer` | ISO 8601 वेळेनुसार एकदा, UTC ऑफसेटसह | एकदाच; पुन्हा चालत नाही |
| `github_issue` | इश्यू उघडल्यावर किंवा बंद केल्यावर | GitHub कनेक्शन, मालक, रिपॉझिटरी आणि `issue_event` |
| `custom` (Teams) | नवीन चॅनेल संदेशावर | Teams कनेक्शन आणि चॅनेल तपशील आवश्यक |

### कृती, इनपुट आणि ओळख

- कृती म्हणजे `invoke_agent_responses_api` (Responses प्रोटोकॉल) किंवा `invoke_agent_invocations_api`&#46; लक्ष्याचे नाव यापैकी अगदी एक वापरून द्या `agent_name` किंवा `agent_endpoint_id`&#46; प्रॉम्प्ट आणि होस्ट केलेले एजंट चालतात; वर्कफ्लो एजंट चालत नाहीत&#46;
- `input` हे एजंटला मिळते&#46; इव्हेंट ट्रिगर्ससाठी इव्हेंट पेलोड त्याची जागा घेतो&#46;
- डीफॉल्टनुसार रूटीन **एजंटची ओळख**. `authorization.identity: creator` तुमच्या ओळखीने चालवते, पण रूटीन तयार करतानाच तुम्ही ते सेट करू शकता&#46;
- अयशस्वी डिस्पॅच पुन्हा प्रयत्न केले जातात (जास्तीत जास्त 5 प्रयत्न)&#46; एजंट एंडपॉइंटने 2xx स्थितीसह कॉल स्वीकारल्यावर रन पूर्ण म्हणून नोंदवला जातो; एजंटने त्याचे काम पूर्ण केल्यावर नव्हे&#46;

### YAML फाइल की कमांड लाइन?

| वापरा | कधी |
|-----|------|
| YAML फाइल (`--file`, किंवा `manage_routines.py create FILE`) | पुनरावलोकन करता येते, पुन्हा वापरता येते, सोर्स कंट्रोलमध्ये ठेवता येते |
| फ्लॅग्स (`azd ai routine create --trigger ...`) | एक झटपट प्रयोग |

**फील्डची नावे टूलनुसार वेगळी असतात.** येथील फाइल्स [`routines/`](../../../lesson-10-routines/routines) camelCase नावे वापरतात `azd` अपेक्षित आहे (`cronExpression`, `timeZone`, `agentName`). `azd` नाकारले snake_case मध्ये `--file` आमच्या चाचणीत&#46; REST API आणि Python SDK वापरतात snake_case (`cron_expression`), त्यामुळे `manage_routines.py` तुमच्यासाठी रूपांतरित करते&#46;

## 2&#46; लक्ष्य एजंट तयार करा

नमुना एजंटमध्ये फक्त सूचना आहेत&#58; तो काही नोंदींचे तीन बुलेटमधील स्टँडअप डाइजेस्टमध्ये रूपांतर करतो&#46; एंडपॉइंट सेट करा, मग एजंट तयार करा&#46;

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

## 3&#46; न पाठवता रूटीनचे पूर्वावलोकन करा

`--dry-run` फाइलची पडताळणी करते (cron ची किमान मर्यादा, टाइम झोन, एक ट्रिगर, एक एजंट फील्ड) आणि SDK बॉडी दाखवते&#46; काहीही तयार होत नाही&#46;

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4&#46; आतापासून पाच मिनिटांनी एकदा चालवा

`--run-in-minutes` फाइलमधील प्लेसहोल्डर तारीख UTC मध्ये “आताची वेळ अधिक N मिनिटे” अशी बदलते&#46;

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

तयार केल्यानंतर लगेच, `runs` आधीपासूनच एक रन दाखवते, `Running` या स्थितीत `queued`&#46; वेळ झाल्यानंतर पुन्हा तपासा&#58; ते `Finished` / `completed`होते, त्यात `attempt_source` `timer_delivery`, एक `response_id` आणि एक `task_id`असते&#46; आमच्या चाचणीत रन ट्रिगर वेळेनंतर सुमारे एक सेकंदात संपला&#46;

मागणीनुसार रूटीन सक्रिय करा `dispatch`; इनपुट फक्त या रनसाठी लागू होते&#58;

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5&#46; शेड्यूलनुसार चालवा, मग थांबवा

आठवड्याच्या दिवसांसाठीचे रूटीन तयार करा, त्याची यादी पाहा, मग ते बंद करून पुन्हा सुरू करा&#46; बंद केलेले रूटीन कधीही सक्रिय होत नाही&#46;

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

दोन `*.disabled.yaml` फाइल्समध्ये तयार केलेली रूटीन दिसतात `enabled: false`&#58; शुक्रवारचा सारांश आणि एक वापरणारे `authorization.identity: creator`&#46; ती बंद स्थितीत तयार करा, `show`ने वाचा आणि तुम्हाला खरोखर हवे असेल तेव्हाच सुरू करा&#46;

## 6&#46; हेच `azd`

`azd` त्याच फाइल्स वाचते&#46; कमांड्सना प्रोजेक्ट एंडपॉइंट आवश्यक आहे (`-p`, किंवा `azd ai project set`) आणि साइन&#45;इन केलेले `az` सेशन&#46; संथ मशीनवर Azure CLI टोकन कॅश होईपर्यंत पहिला कॉल साइन&#45;इन त्रुटीसह अयशस्वी होऊ शकतो; एकदा चालवा `az account get-access-token` आणि पुन्हा प्रयत्न करा&#46;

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

फ्लॅग्स झटपट प्रयोगांसाठी आहेत, उदाहरणार्थ `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`&#46; ट्रिगर प्रकार, कृती प्रकार आणि डिस्पॅच ओळख फक्त तयार करतानाच सेट करता येते; `update` उरलेले बदलते&#46; पूर्ण यादीसाठी चालवा `azd ai routine create --help` &#46;

## स्वच्छता

हटवा **आधी रूटीन, मग एजंट**. मागे ठेवलेले रूटीन अस्तित्वात नसलेल्या एजंटला कॉल करत राहते किंवा एजंट अस्तित्वात असल्यास टोकन्सचा खर्च करत राहते&#46; कधीही तयार न झालेल्या नावांसाठी फक्त “not found” असा संदेश दिसतो&#46;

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

`list` एजंट हटवण्यापूर्वी तुमची कोणतीही गोष्ट दिसू नये&#46;

## ऑफलाइन भागांची चाचणी करा

रिपॉझिटरीच्या रूटमधून&#58; `python -m unittest discover -v -s tests -p test_routines.py`&#46; यासाठी Azure प्रवेशाची आवश्यकता नाही&#46;

## समस्या निवारण

| लक्षण | कारण आणि उपाय |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron अंतर 5 मिनिटांपेक्षा कमी आहे&#46; वापरा `*/5` किंवा त्याहून अधिक&#46; |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | तुम्ही `azd` create कमांडला एक snake_case फाइल दिली&#46; camelCase वापरा किंवा याने तयार करा `manage_routines.py`. |
| `azd` अयशस्वी होते `AzureDeveloperCLICredential: exit status 1` | संथ `az` टोकन मिळवणे&#46; एकदा चालवा `az account get-access-token` मग पुन्हा प्रयत्न करा&#46; |
| `azd ai routine list` “No routines found” असे सांगते | सेवेकडे रूटीन असतानाही 1&#46;0&#46;0 मध्ये असे दिसले&#46; वापरा `python manage_routines.py list`. |
| एकदाच चालणारे रूटीन कधीही सक्रिय होत नाही | `at` भूतकाळातील वेळ आहे, UTC ऑफसेट नाही किंवा रूटीन बंद आहे&#46; |
| रनचे `response_id` | मिळवताना 404 `runs` आमच्या चाचणीत दिसले; त्याऐवजी येथून रन रेकॉर्ड वाचा&#46; |
| परवानगी त्रुटी | तुम्हाला प्रोजेक्टवर Foundry User किंवा त्याहून उच्च भूमिका आवश्यक आहे&#46; |

## पुढील पायऱ्या

- रूटीन रन, खर्च आणि अयशस्वी रन यांचे निरीक्षण करा [धडा 12&#58; उत्पादन निरीक्षण](../lesson-12-production-monitoring/README.md).
- एजंट&#45;टू&#45;एजंट कॉलशी तुलना करा [धडा 7&#58; A2A](../lesson-7-multi-agent-a2a/README.md).

## स्रोत

- [रूटीन वापरून एजंट चालवा (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [होस्ट केलेल्या एजंटसाठी Reminder tool (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->