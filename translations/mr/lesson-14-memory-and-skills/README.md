# धडा 14: Foundry एजंटसाठी दीर्घकालीन मेमरी आणि पुन्हा वापरता येणारी कौशल्ये (पूर्वावलोकन)

> **स्थिती: पूर्वावलोकन. 10 डिसेंबर 2026 रोजी Learn तपासले.** मेमरी स्टोअर्स, मेमरी शोधण्याचे टूल, Foundry
> स्किल्स आणि Microsoft Copilot हार्नेस ही सर्व पूर्वावलोकन वैशिष्ट्ये आहेत. नावे, मर्यादा आणि प्रदेश
> बदलू शकतात. पहा [Microsoft Azure पूर्वावलोकनांसाठी पूरक वापराच्या अटी](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## तुम्ही काय शिकाल

- कसे **मेमरी स्टोअर** संभाषणांदरम्यान वापरकर्त्याविषयीची तथ्ये जतन करते, आणि ते यापेक्षा कसे वेगळे आहे
  मधील संभाषण साठवण [धडा 5](../lesson-5-hosted-agents-production/README.md).
- प्रत्येक वापरकर्त्यासाठी मेमरीची व्याप्ती कशी ठरवायची, मेमरी शोधण्याचे टूल वापरून ती एजंटला कशी जोडायची, आणि
  वापरकर्त्याच्या मेमरी कशा हटवायच्या.
- कसे तयार करायचे **स्किल** (आवृत्तीबद्ध `SKILL.md` पॅकेज), आवृत्ती 2 प्रकाशित करायची आणि निश्चित केलेली
  आवृत्ती एजंटला जोडायची.
- धड्यात तुम्ही नियंत्रित केलेल्या टूल्स आणि MCP सर्व्हरपेक्षा स्किल्स कशी वेगळी आहेत [धडा 6](../lesson-6-toolbox/README.md).

## पूर्वतयारी

| आवश्यकता | तपशील |
|------|--------|
| Foundry प्रोजेक्ट | मेमरीला समर्थन देणाऱ्या प्रदेशातील Microsoft Foundry प्रोजेक्ट (आणि स्किल जोडण्याच्या टप्प्यासाठी Copilot हार्नेस). Learn ची पाने येथे तपासा [स्रोत](#sources). |
| भूमिका | प्रोजेक्टवरील Foundry User |
| चॅट मॉडेल | एक `gpt-5.1` डिप्लॉयमेंट (`FOUNDRY_MODEL`) |
| एम्बेडिंग मॉडेल | त्याच प्रोजेक्टमधील एम्बेडिंग डिप्लॉयमेंट (`MEMORY_EMBEDDING_MODEL`). Learn च्या उदाहरणात वापरले आहे `text-embedding-3-small`. निवडण्यापूर्वी मॉडेलची निवृत्ती वेळापत्रिका तपासा. |
| टूल्स | Python 3.12+, Azure CLI मध्ये साइन इन केलेले (`az login`), `azd` 1.40.2 किंवा त्यानंतरची आवृत्ती, यासह `azure.ai.skills` 1.0.1 एक्स्टेंशन |
| पॅकेजेस | `pip install -r requirements.txt` (वापरते `azure-ai-projects` 2.11.0) |
| खर्च | एम्बेडिंग डिप्लॉयमेंट, मॉडेल कॉल्स आणि मेमरी एक्स्ट्रॅक्शनसाठी शुल्क आकारले जाते. क्षमता कमी ठेवा आणि शेवटी संसाधने साफ करा. |

## 1. संकल्पना

### मेमरी विरुद्ध संभाषणाचा इतिहास

| | संभाषण साठवण (धडा 5) | मेमरी स्टोअर (हा धडा, पूर्वावलोकन) | तुम्ही स्वतः साठवलेला इतिहास |
|---|---|---|---|
| यात असते | एका संभाषणातील प्रत्येक टर्न | सारांशित वापरकर्ता तथ्ये, सारांश आणि शिकवलेल्या सूचना | तुम्ही तयार केलेले काहीही |
| कालावधी | एक संभाषण | संभाषणांदरम्यान, यानुसार की केलेले `scope` | तुम्ही ते हटवेपर्यंत |
| एक्स्ट्रॅक्शन | काहीही नाही (पुन्हा प्ले) | चॅट मॉडेलद्वारे आपोआप केले जाते, त्यानंतर शोधासाठी एम्बेड केले जाते | तुम्ही लिहिता |
| आवश्यकता | संभाषण ID | चॅट मॉडेल, एम्बेडिंग मॉडेल, प्रत्येक वापरकर्त्यासाठी व्याप्ती | डेटाबेस आणि पुनर्प्राप्ती कोड |
| हटवणे | संभाषण हटवा | `delete_scope` एका वापरकर्त्यासाठी, किंवा स्टोअर हटवा | तुमचा कोड |

एजंटने *शिकलेल्या* एखाद्या व्यक्तीबद्दलच्या तथ्यांसाठी मेमरी वापरा. क्युरेट केलेल्या माहितीसाठी Foundry IQ किंवा AI Search वापरा
कंपनीचे ज्ञान आणि वापरकर्त्याच्या स्वतःच्या दस्तऐवजांमध्ये शोध घेण्यासाठी फाइल सर्च वापरा.

### स्किल्स विरुद्ध टूल्स विरुद्ध MCP

| | टूल किंवा MCP सर्व्हर ([धडा 6](../lesson-6-toolbox/README.md)) | स्किल (हा धडा, पूर्वावलोकन) |
|---|---|---|
| ते काय आहे | कॉल करता येणारा एंडपॉइंट, जो *करतो* एखादे काम | मॉडेलला सांगणारा `SKILL.md` फोल्डर *कसे* एखादे काम करायचे ते |
| आवृत्ती व्यवस्थापन | टूलबॉक्स आवृत्त्या | अपरिवर्तनीय स्किल आवृत्त्या आणि बदलता येणारी डीफॉल्ट आवृत्ती |
| कोड चालवते | होय, सर्व्हरवर | नाही, त्या सूचना आहेत (तसेच पर्यायी संदर्भ फायली) |

Microsoft Copilot हार्नेस वापरणाऱ्या प्रॉम्प्ट एजंटवर स्किल निश्चित आवृत्तीची करता येते (पूर्वावलोकन), जोडता येते
टूलबॉक्समध्ये, किंवा एजंट प्रोजेक्टमध्ये डाउनलोड करता येते.

## 2. मेमरी

### एम्बेडिंग डिप्लॉयमेंट तयार करा

मेमरी स्टोअरसाठी एम्बेडिंग डिप्लॉयमेंट आवश्यक आहे. तुमच्या Foundry खात्यात ते तयार करा (डिप्लॉयमेंट खाते स्तरावर असतात
सबस्क्रिप्शन स्तरावर नाहीत). या धड्यासाठी क्षमता 1 पुरेशी आहे. जर `Standard` उपलब्ध नसेल
तुमच्या प्रदेशात, वापरा `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### पर्यावरण सेट करा

कॉपी करा `.env.example`, आवश्यक माहिती भरा आणि एक्सपोर्ट करा. एका सत्राचे उदाहरण:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### स्टोअर आणि एजंट तयार करा, मग डेमो चालवा

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` मेमरी स्टोअर तयार करते (`MemoryStoreDefaultDefinition` तुमच्या चॅट आणि एम्बेडिंग मॉडेलसह,
वापरकर्ता प्रोफाइल आणि चॅट सारांश सक्षम करून) आणि प्रॉम्प्ट एजंटसह `MemorySearchPreviewTool`. टूलची
व्याप्ती आहे `{{$userId}}`, जी Foundry प्रत्येक कॉलवर तुम्ही पाठवत असलेल्या `x-memory-user-id` हेडरमधून भरते.

`demo` तीन संभाषणे चालवते:

1. Alice सांगते की ती शाकाहारी आहे, तिला डार्क रोस्ट कॉफी आवडते आणि ती Python मध्ये काम करते.
2. स्क्रिप्ट थांबते **एकदा** (डीफॉल्टनुसार 70 s) कारण एक्स्ट्रॅक्शन असिंक्रोनस आहे आणि
   `update_delay`.
3. Alice साठी अगदी नवीन संभाषणात काय ऑर्डर करावे असे विचारले जाते. एजंटला तिची तथ्ये आठवतात.
4. Bob साठी नवीन संभाषणात तोच प्रश्न विचारला जातो. एजंटला त्याच्याबद्दल काहीच माहीत नसते.

निरीक्षित आउटपुट (संक्षिप्त):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### वापरकर्त्याच्या मेमरी तपासा आणि हटवा

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

पाच आयटममध्ये प्रोफाइलची तथ्ये, चॅटचा सारांश आणि दोन *कार्यपद्धतीविषयक* आयटम (शिकवलेल्या
सूचना)होत्या. कार्यपद्धतीविषयक मेमरी डीफॉल्टनुसार सुरू असते, त्यामुळे तुम्ही टाइप केलेल्या तथ्यांपेक्षा अधिक अपेक्षित ठेवा.

### गोपनीयता आणि सुरक्षितता

- मेमरी स्टोअरमध्ये वैयक्तिक डेटा असतो. काय जतन केले जाते ते वापरकर्त्यांना सांगा आणि त्यांना तो हटवण्याचा मार्ग द्या
  (`delete_scope` प्रत्येक वापरकर्त्यासाठी; स्टोअर हटवणे पूर्ववत करता येत नाही).
- वापरा `user_profile_details` संवेदनशील डेटा वगळण्यासाठी, आणि `default_ttl_seconds` (तयार करताना सेट केलेले)
  स्वयंचलित कालबाह्यतेसाठी.
- प्रॉम्प्ट इंजेक्शनद्वारे मेमरीमध्ये दूषित माहिती घातली जाऊ शकते. Content Safety वापरा आणि प्रतिकूल परिस्थितींच्या चाचण्या करा.
- मर्यादा: प्रत्येक स्टोअरमध्ये 100 व्याप्ती आणि प्रत्येक व्याप्तीमध्ये 10,000 मेमरी. VNet सह समर्थित नाही.

## 3. स्किल्स

या फोल्डरमधील स्किलच्या दोन आवृत्त्या आहेत `skills/dev-onboarding/v1` आणि `v2`. आवृत्ती 2 मध्ये एक
अनिवार्य सुरक्षा-प्रशिक्षण टप्पा जोडला आहे. प्रत्येक फोल्डरमध्ये `SKILL.md` असलेली एक `name` आणि `description` फ्रंट
मॅटर फाइल आहे (दोन्ही अवतरणचिन्हांशिवाय; नावात लोअरकेस अक्षरे, अंक आणि हायफन असतात; कमाल 64 अक्षरे).

### azd वापरून

कमांड ग्रुपचे नाव `azd ai skill` (एकवचनी आहे). फ्रंट-मॅटरमधील `name` नाव स्किलच्या नावाशी जुळले पाहिजे,
म्हणून तुम्ही तयार करत असलेल्या स्किलशी `name` जुळणाऱ्या फोल्डरची प्रत वापरा.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` विद्यमान आवृत्ती कधीही बदलत नाही; ती पुढची आवृत्ती तयार करते. `--set-default-version` यामुळे
रोलबॅकसाठी डीफॉल्ट बदलते.

### SDK वापरून

`manage_skill.py` वापरते `project.beta.skills`. ते फोल्डरची झिप फाइल बनवते (ज्यामध्ये `SKILL.md` आर्काइव्हच्या
मूळस्थानी असते), नाव तपासते आणि ते अपलोड करते.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

आवृत्ती अपलोड केल्याने ती डीफॉल्टही झाली, म्हणून रोलबॅक करायचा असल्यास `default` चालवा.

### एजंटला जोडा आणि विचारा

जोडण्यासाठी Microsoft Copilot हार्नेसला समर्थन देणारा प्रदेश आणि प्रोजेक्ट आवश्यक आहे (पूर्वावलोकन). एक
आवृत्ती निश्चित करा, जेणेकरून डीफॉल्ट बदलल्यावर एजंटची आवृत्ती बदलणार नाही:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

उत्तरात स्किलची तपासणीसूची पाळली गेली, ज्यात आवृत्ती 2 मधील सुरक्षा टप्प्याचाही समावेश होता. हार्नेस एजंट्स
फक्त त्यांच्या स्वतःच्या एजंट एंडपॉइंटद्वारेच उपलब्ध असतात आणि प्रत्येक कॉलसाठी संभाषण आवश्यक असते; हे हाताळते.
`ask` त्याचे व्यवस्थापन करते.

## 4. साफसफाई

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API वापरून स्किल एजंट हटवा (`force`), मग एम्बेडिंग डिप्लॉयमेंट हटवा:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## समस्यानिवारण

| लक्षण | उपाय |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | वापरा `--sku-name GlobalStandard`. |
| Alice च्या दुसऱ्या सत्रात आधीची माहिती आठवत नाही | एक्स्ट्रॅक्शन असिंक्रोनस आहे. यापेक्षा जास्त वेळ प्रतीक्षा करा `MEMORY_UPDATE_DELAY`, किंवा वाढवा `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` प्रमाणीकरण त्रुटीसह अयशस्वी होते | azd चे साइन-इन स्वतंत्र असते: चालवा `azd auth login`. SDK स्क्रिप्ट वापरते `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | वापरा `get_openai_client(agent_name=...)` म्हणून `manage_skill.py ask` करते. |
| `conversation parameter is required` | आधी संभाषण तयार करा आणि त्याचा ID द्या. |
| स्किल अपलोड नाकारले | अवतरणचिन्हे नसलेले `name` आणि `description`, नाव स्किलच्या नावाशी जुळणारे, कमाल 512 फाइल्स. |

## काय पडताळले आहे

**प्रत्यक्ष (10 डिसेंबर 2026, तात्पुरता प्रोजेक्ट, North Central US):** एम्बेडिंग डिप्लॉयमेंट तयार करणे,
मेमरी स्टोअर आणि एजंट तयार करणे; एका वापरकर्त्यासाठी संभाषणांदरम्यान माहिती आठवणे आणि दुसऱ्या वापरकर्त्यापासून वेगळे ठेवणे;
`search_memories`, `delete_scope`, स्टोअर आणि एजंट हटवणे; SDK स्किल तयार करणे, दुसरी आवृत्ती, यादी,
आवृत्त्या, डीफॉल्ट बदलणे, Copilot हार्नेस एजंटला जोडणे, एक `ask`, आणि हटवणे; एम्बेडिंग
डिप्लॉयमेंट हटवणे.

**प्रत्यक्ष पडताळलेले नाही:** या `azd ai skill` कमांड्स (चाचणी
पर्यावरणात azd प्रमाणीकरण अयशस्वी झाले, त्यामुळे फक्त CLI मदतीशी ऑफलाइन तुलना करून त्या तपासल्या), `azd ai skill download`आहेत, तसेच
टूलबॉक्सला स्किल जोडणे.

**ऑफलाइन:** `tests/test_memory_and_skills.py` स्किलचे फ्रंट मॅटर आणि आवृत्त्या, README
कमांड्स आणि नमुना हेल्पर्स तपासते; नेटवर्क वापरत नाही.

## स्रोत

- [Foundry Agent Service मधील मेमरी](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [मेमरी तयार करा आणि वापरा](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [स्किल्स](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot हार्नेससह टूल्स आणि स्किल्स वापरा](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [मॉडेल निवृत्ती वेळापत्रक](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills स्वरूप](https://agentskills.io)

## पुढील पायऱ्या

परत जा [धडा 5](../lesson-5-hosted-agents-production/README.md) संभाषण साठवण्यासाठी, किंवा
जा [धडा 6](../lesson-6-toolbox/README.md) टूल्स नियंत्रित करण्यासाठी आणि टूलबॉक्सला स्किल्स जोडण्यासाठी.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->