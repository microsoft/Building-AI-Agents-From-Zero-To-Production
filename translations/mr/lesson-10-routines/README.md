# धडा 10: routines वापरून एजंटना ठरलेल्या वेळेवर किंवा एखादी घटना घडल्यावर चालवा (पूर्वावलोकन)

> **पूर्वावलोकन.** Routines आणि `azd ai routine` extension पूर्वावलोकनात आहेत आणि त्यात बदल होऊ शकतात. हा धडा 10 डिसेंबर 2026 रोजी Microsoft Learn आणि लाइव्ह सेवेशी पडताळला होता (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

आतापर्यंत तुम्ही प्रत्येक एजंट रन स्वतः सुरू केला. एक **रूटीन** ट्रिगर सक्रिय झाल्यावर Microsoft Foundry ला तुमच्यासाठी एजंट सुरू करण्यास सांगते: ठरावीक वेळी, cron वेळापत्रकानुसार किंवा एखादी घटना आल्यावर. या धड्यात तुम्ही एक छोटा “standup digest” एजंट तयार कराल, तो एकदाच चालणाऱ्या रूटीनमधून आणि cron रूटीनमधून चालवाल, रन तपासाल आणि सर्वकाही हटवाल.

## काय पडताळले आहे

| भाग | स्थिती |
|------|--------|
| ऑफलाइन चाचण्या (`tests/test_routines.py`): YAML schema, cron ची किमान मर्यादा, सहाय्यक लॉजिक, README मधील कमांड, कोणतेही identifiers नाहीत | स्थानिक पातळीवर पास; CI प्रत्येक pull request वर या चाचण्या चालवते |
| Python SDK वापरून एजंट आणि routines तयार करणे; एकदाच चालणारे रूटीन आणि एक `*/5` cron रूटीन, दोन्ही सुरू झाले आणि पूर्ण झाले; `enable`, `disable`, `dispatch`, `list`, `delete` | 10 डिसेंबर 2026 रोजी लाइव्ह रन |
| `azd ai routine create --file`, `show`, `delete` | लाइव्ह रनमध्ये `list` routines अस्तित्वात असतानाही “No routines found” परत आले; SDK वापरा `list` (पहा [समस्यानिवारण](#troubleshooting)) |
| रूटीन रनसाठी एजंटचे उत्तर वाचणे | **पडताळलेले नाही.** रन रेकॉर्डमध्ये `response_id`मिळते, पण आमच्या चाचणीत Responses API मधून ते मिळवताना 404 परत आले |
| इव्हेंट ट्रिगर्स (`github_issue`Teams `custom`) | **चालवले नाही.** यांसाठी GitHub किंवा Teams कनेक्शन आवश्यक आहे; त्यांचे वर्णन फक्त Learn वरून घेतले आहे |
| `azd ai routine update`आणि `create` यासह `--trigger/--at/--time-zone` फ्लॅग्ज | **लाइव्ह चालवले नाही** |

## अध्ययन उद्दिष्टे

- रूटीन म्हणजे काय आणि काय नाही, हे स्पष्ट करा.
- ट्रिगर निवडा (एकदाच चालणारा, आवर्ती, इव्हेंट) आणि त्याच्या मर्यादांचे पालन करा.
- YAML फाइल म्हणून रूटीन लिहा किंवा कमांड लाइन अथवा Python मधून तयार करा.
- रन इतिहास वाचा, रूटीनला विराम द्या आणि **ते हटवा** म्हणजे टोकन्स खर्च होणे थांबेल.

## पूर्वतयारी

- धडे 1–2 (प्रॉम्प्ट एजंट) आणि होस्ट केलेल्या वापरासाठी, [धडा 4](../lesson-4-agentdeployment/README.md) आणि [धडा 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry प्रोजेक्ट, ज्यामध्ये `gpt-5.1` डिप्लॉयमेंट असेल आणि तो [समर्थित प्रदेशात असेल](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North किंवा Norway East नाही).
- प्रोजेक्टवर **Foundry User** भूमिका (किंवा त्याहून उच्च) पातळीची भूमिका.
- Python 3.12+, Azure CLI (`az login`) आणि Azure Developer CLI (`azd`) routines extension सह: `azd ext install azure.ai.routines`.

> **खर्च.** तुम्ही रूटीन हटवेपर्यंत ते वारंवार सुरू होत राहते आणि प्रत्येक वेळी मॉडेल चालते. तुम्ही तयार केलेले प्रत्येक रूटीन हटवा. तुमच्या मनात सर्वप्रथम [साफसफाई](#clean-up) हा विभाग यायला हवा, शेवटी नव्हे.

## 1. रूटीन म्हणजे काय

रूटीन म्हणजे साठवलेला एक नियम: **एक ट्रिगर** आणि **एक कृती**. ट्रिगर सक्रिय झाल्यावर Foundry तुम्ही साठवलेल्या इनपुटसह एजंटला कॉल करते. रूटीन म्हणजे हे नाही:

| हे नाही | का |
|-----------|-----|
| एक [A2A](../lesson-7-multi-agent-a2a/README.md) कॉल | A2A मध्ये तुम्ही वाट पाहत असताना एक एजंट दुसऱ्या एजंटला कॉल करतो. रूटीनमध्ये कॉल करणारा कोणी नसतो: नंतर प्लॅटफॉर्म कॉल करतो. |
| तुमच्या मशीनवरील CI जॉब किंवा cron | तुमचा लॅपटॉप बंद असतानाही, एजंटची ओळख वापरून ते Foundry मध्ये चालते. |
| होस्ट केलेल्या एजंटचे स्वतःचे लूप | होस्ट केलेला एजंट कॉल केल्यावर तुमचा कोड चालवतो. रूटीन ठरवते *कधी* त्याला कॉल करायचे. फक्त होस्ट केलेल्या एजंटसाठी असलेले reminder tool एजंटला स्वतःसाठी वेळापत्रक ठरवू देते. |

### ट्रिगर्स

| ट्रिगर `type` | सक्रिय होतो | मर्यादा |
|----------------|-------|--------|
| `schedule` | 5-फील्ड cron expression वर | रनदरम्यान किमान 5 मिनिटांचे अंतर (सेवा नाकारते `*/2 * * * *`); `time_zone` आवश्यक (IANA किंवा Windows नाव) |
| `timer` | ISO 8601 वेळेनुसार एकदा, UTC ऑफसेटसह | एकदाच; पुन्हा चालत नाही |
| `github_issue` | एखादा issue उघडल्यावर किंवा बंद केल्यावर | GitHub कनेक्शन, owner, repository आणि `issue_event` |
| `custom` (Teams) | नवीन channel संदेश आल्यावर | Teams कनेक्शन आणि channel तपशील आवश्यक |

### कृती, इनपुट आणि ओळख

- कृती म्हणजे `invoke_agent_responses_api` (Responses protocol) किंवा `invoke_agent_invocations_api`. लक्ष्याचे नाव यांपैकी नेमके एक वापरून द्या: `agent_name` किंवा `agent_endpoint_id`. Prompt आणि hosted एजंट चालतात; workflow एजंट चालत नाहीत.
- `input` एजंटला मिळणारा इनपुट आहे. इव्हेंट ट्रिगर्ससाठी इव्हेंट payload त्याची जागा घेतो.
- मुळात रूटीन **एजंटची ओळख**. `authorization.identity: creator` वापरून चालते; पण रूटीन तयार करतानाच तुम्ही ते तुमच्या ओळखीने चालवण्यासाठी सेट करू शकता.
- अयशस्वी dispatch पुन्हा प्रयत्न केले जातात (कमाल 5 प्रयत्न). एजंट endpoint ने 2xx स्थितीसह कॉल स्वीकारल्यावर रन पूर्ण म्हणून नोंदवला जातो; एजंटचे काम पूर्ण झाल्यावर नव्हे.

### YAML फाइल की कमांड लाइन?

| वापरा | केव्हा |
|-----|------|
| YAML फाइल (`--file`किंवा `manage_routines.py create FILE`) | पुनरावलोकन करता येते, पुन्हा वापरता येते, source control मध्ये ठेवता येते |
| फ्लॅग्ज (`azd ai routine create --trigger ...`) | जलद प्रयोग |

**टूलनुसार फील्डची नावे वेगळी असतात.** मधील फाइल्स [`routines/`](../../../lesson-10-routines/routines) camelCase नावे वापरतात `azd` अपेक्षित आहे (`cronExpression`, `timeZone`, `agentName`). `azd` नाकारले गेले snake_case मध्ये `--file` आमच्या चाचणीत snake_case. REST API आणि Python SDK वापरतात snake_case (`cron_expression`), त्यामुळे `manage_routines.py` तुमच्यासाठी रूपांतर करते.

## 2. लक्ष्य एजंट तयार करा

नमुना एजंटमध्ये फक्त सूचना आहेत: तो काही नोंदींचे तीन बुलेट असलेल्या standup digest मध्ये रूपांतर करतो. endpoint सेट करा, मग एजंट तयार करा.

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

## 3. न पाठवता रूटीनचे पूर्वावलोकन करा

`--dry-run` फाइलची पडताळणी करते (cron ची किमान मर्यादा, time zone, एक ट्रिगर, एक agent फील्ड) आणि SDK body छापते. काहीही तयार होत नाही.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. आतापासून पाच मिनिटांनी एकदा चालवा

`--run-in-minutes` फाइलमधील placeholder तारीख UTC मधील “आतापासून N मिनिटांनी” या वेळेने बदलते.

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

तयार केल्यानंतर लगेच, `runs` आधीच एक रन दाखवते, `Running` या टप्प्यात `queued`. वेळ झाल्यानंतर पुन्हा चालवा: ते `Finished` / `completed`होते, ज्यामध्ये `attempt_source` `timer_delivery`एक `response_id` आणि एक `task_id`असते. आमच्या चाचणीत रन ट्रिगर वेळेनंतर सुमारे एक सेकंदात संपला.

मागणीनुसार रूटीन सुरू करा `dispatch`; इनपुट फक्त या रनसाठी लागू होतो:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. वेळापत्रकानुसार चालवा, मग विराम द्या

आठवड्याच्या दिवसांसाठीचे रूटीन तयार करा, त्याची यादी पहा, मग ते अक्षम आणि पुन्हा सक्षम करा. अक्षम केलेले रूटीन कधीही सुरू होत नाही.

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

या दोन `*.disabled.yaml` फाइल्समध्ये वापरून तयार केलेली routines दिसतात `enabled: false`: शुक्रवारचा आठवडाअखेरचा सारांश आणि `authorization.identity: creator`वापरणारे एक रूटीन. ती अक्षम स्थितीत तयार करा, त्यांची सामग्री वाचा `show`, आणि हेतू असेल तेव्हाच सक्षम करा.

## 6. तेच `azd`

`azd` त्याच फाइल्स वाचते. या कमांडसाठी project endpoint आवश्यक आहे (`-p`, किंवा `azd ai project set`) आणि साइन-इन केलेले `az` सत्र. धीम्या मशीनवर Azure CLI टोकन कॅश होईपर्यंत पहिला कॉल साइन-इन त्रुटीसह अयशस्वी होऊ शकतो; `az account get-access-token` एकदा चालवा आणि पुन्हा प्रयत्न करा.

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

फ्लॅग्ज जलद प्रयोगांसाठी आहेत, उदाहरणार्थ `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. ट्रिगर प्रकार, कृती प्रकार आणि dispatch ओळख फक्त तयार करतानाच सेट करता येतात; `update` उरलेल्या सेटिंग्ज बदलते. संपूर्ण यादीसाठी चालवा `azd ai routine create --help` .

## साफसफाई

प्रथम **routines, मग एजंट**. मागे राहिलेले रूटीन अस्तित्वात नसलेल्या एजंटला कॉल करत राहते किंवा एजंट अस्तित्वात असल्यास टोकन्स खर्च करत राहते. कधीही तयार न झालेल्या नावांसाठी फक्त “not found” असा संदेश येतो.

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

`list` एजंट हटवण्यापूर्वी तुमचे काहीही दिसत नाही, हे दाखवायला हवे.

## ऑफलाइन भागांची चाचणी करा

repository च्या root मधून: `python -m unittest discover -v -s tests -p test_routines.py`. यासाठी Azure प्रवेशाची गरज नाही.

## समस्यानिवारण

| लक्षण | कारण आणि उपाय |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron interval 5 मिनिटांपेक्षा कमी आहे. वापरा `*/5` किंवा त्यापेक्षा मोठा interval. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | तुम्ही `azd` तयार करण्याच्या कमांडला एक snake_case फाइल दिली. camelCase वापरा किंवा ती तयार करण्यासाठी वापरा `manage_routines.py`. |
| `azd` यासह अयशस्वी होते `AzureDeveloperCLICredential: exit status 1` | मंद `az` टोकन मिळवणे. चालवा `az account get-access-token` एकदा, मग पुन्हा प्रयत्न करा. |
| `azd ai routine list` “No routines found” असे सांगते | सेवेत routines असतानाही आवृत्ती 1.0.0 मध्ये असे दिसले. वापरा `python manage_routines.py list`. |
| एकदाच चालणारे रूटीन कधीही सुरू होत नाही | `at` भूतकाळातील वेळ आहे, UTC ऑफसेट नाही किंवा रूटीन अक्षम आहे. |
| रनचे `response_id` | मिळवताना 404. आमच्या चाचणीत असे दिसले; रन रेकॉर्ड येथून वाचा `runs` त्याऐवजी. |
| परवानगी त्रुटी | प्रोजेक्टवर Foundry User किंवा त्याहून उच्च भूमिका आवश्यक आहे. |

## पुढील पायऱ्या

- यामध्ये रूटीन रन, खर्च आणि अयशस्वी रनवर लक्ष ठेवा [धडा 12: उत्पादन निरीक्षण](../lesson-12-production-monitoring/README.md).
- एजंट-टू-एजंट कॉलशी तुलना करा [धडा 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## स्रोत

- [routines वापरून एजंट चालवा (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [होस्ट केलेल्या एजंटसाठी Reminder tool (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->