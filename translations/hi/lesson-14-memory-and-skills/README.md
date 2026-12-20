# पाठ 14: Foundry एजेंटों के लिए दीर्घकालिक मेमोरी और पुनः उपयोग योग्य स्किल (पूर्वावलोकन)

> **स्थिति: पूर्वावलोकन। 10 दिसंबर 2026 को Learn पर जाँचा गया.** मेमोरी स्टोर, मेमोरी खोज टूल, Foundry
> स्किल और Microsoft Copilot harness, सभी पूर्वावलोकन सुविधाएँ हैं। नाम, सीमाएँ और क्षेत्र
> बदल सकते हैं। देखें [Microsoft Azure पूर्वावलोकनों के लिए पूरक उपयोग की शर्तें](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## आप क्या सीखेंगे

- कैसे एक **मेमोरी स्टोर** बातचीतों के दौरान उपयोगकर्ता के बारे में तथ्य सहेजता है, और यह इससे कैसे अलग है
  में बातचीत का संग्रहण [पाठ 5](../lesson-5-hosted-agents-production/README.md).
- प्रति उपयोगकर्ता मेमोरी का दायरा कैसे तय करें, मेमोरी खोज टूल से उसे एजेंट से कैसे जोड़ें, और
  उपयोगकर्ता की मेमोरी कैसे मिटाएँ।
- कैसे बनाएँ **स्किल** (एक संस्करणित `SKILL.md` पैकेज), संस्करण 2 प्रकाशित करें, और किसी तय
  संस्करण को एजेंट से जोड़ें।
- स्किल, उन टूल और MCP सर्वर से कैसे अलग हैं जिन्हें आपने नियंत्रित किया था [पाठ 6](../lesson-6-toolbox/README.md).

## आवश्यकताएँ

| आवश्यकता | विवरण |
|------|--------|
| Foundry प्रोजेक्ट | मेमोरी का समर्थन करने वाले क्षेत्र में Microsoft Foundry प्रोजेक्ट (और स्किल जोड़ने के चरण के लिए Copilot harness). Learn के पृष्ठों में देखें [स्रोत](#sources). |
| भूमिका | प्रोजेक्ट पर Foundry User |
| चैट मॉडल | एक `gpt-5.1` डिप्लॉयमेंट (`FOUNDRY_MODEL`) |
| एम्बेडिंग मॉडल | उसी प्रोजेक्ट में एक एम्बेडिंग डिप्लॉयमेंट (`MEMORY_EMBEDDING_MODEL`). Learn का उदाहरण उपयोग करता है `text-embedding-3-small`. चुनने से पहले मॉडल रिटायरमेंट शेड्यूल देखें। |
| टूल | Python 3.12+, Azure CLI में साइन इन (`az login`), `azd` 1.40.2 या उसके बाद का संस्करण, साथ में `azure.ai.skills` 1.0.1 एक्सटेंशन |
| पैकेज | `pip install -r requirements.txt` (उपयोग करता है `azure-ai-projects` 2.11.0) |
| लागत | एम्बेडिंग डिप्लॉयमेंट, मॉडल कॉल और मेमोरी एक्सट्रैक्शन के लिए बिल लिया जाता है। क्षमता कम रखें और अंत में सफ़ाई करें। |

## 1. अवधारणाएँ

### मेमोरी बनाम बातचीत का इतिहास

| | बातचीत का संग्रहण (पाठ 5) | मेमोरी स्टोर (यह पाठ, पूर्वावलोकन) | वह इतिहास जिसे आप स्वयं संग्रहित करते हैं |
|---|---|---|---|
| इसमें होता है | एक बातचीत का हर टर्न | उपयोगकर्ता के संक्षिप्त किए गए तथ्य, सारांश और सीखे गए निर्देश | आपकी बनाई हुई कोई भी चीज़ |
| अवधि | एक बातचीत | बातचीतों में, एक `scope` | के आधार पर कुंजीबद्ध, जब तक आप इसे मिटाएँ नहीं |
| एक्सट्रैक्शन | कोई नहीं (दोबारा चलाना) | चैट मॉडल यह काम आपके लिए करता है, फिर खोज के लिए एम्बेड करता है | आप लिखते हैं |
| ज़रूरतें | बातचीत ID | चैट मॉडल, एम्बेडिंग मॉडल, प्रति उपयोगकर्ता एक दायरा | डेटाबेस और पुनर्प्राप्ति कोड |
| मिटाना | बातचीत मिटाएँ | `delete_scope` किसी एक उपयोगकर्ता के लिए, या स्टोर मिटाएँ | आपका कोड |

मेमोरी का उपयोग उन तथ्यों के लिए करें जिन्हें एजेंट ने *सीखा* किसी व्यक्ति के बारे में। व्यवस्थित
कंपनी की जानकारी के लिए Foundry IQ या AI Search का और उपयोगकर्ता के अपने दस्तावेज़ों के लिए फ़ाइल खोज का उपयोग करें।

### स्किल बनाम टूल बनाम MCP

| | टूल या MCP सर्वर ([पाठ 6](../lesson-6-toolbox/README.md)) | स्किल (यह पाठ, पूर्वावलोकन) |
|---|---|---|
| यह क्या है | एक ऐसा कॉल करने योग्य एंडपॉइंट जो *कोई* काम करता है | एक फ़ोल्डर जिसमें `SKILL.md` मॉडल को बताता है *कि कैसे* कोई काम करना है |
| संस्करण निर्धारण | टूलबॉक्स के संस्करण | अपरिवर्तनीय स्किल संस्करण और साथ में बदला जा सकने वाला डिफ़ॉल्ट |
| कोड चलाता है | हाँ, सर्वर पर | नहीं, यह निर्देश हैं (साथ में वैकल्पिक संदर्भ फ़ाइलें) |

Microsoft Copilot harness का उपयोग करने वाले प्रॉम्प्ट एजेंट पर स्किल को निश्चित संस्करण पर रखा जा सकता है (पूर्वावलोकन), इससे जोड़ा जा सकता है
टूलबॉक्स से, या एजेंट प्रोजेक्ट में डाउनलोड किया जा सकता है।

## 2. मेमोरी

### एम्बेडिंग डिप्लॉयमेंट बनाएँ

मेमोरी स्टोर के लिए एम्बेडिंग डिप्लॉयमेंट ज़रूरी है। अपने Foundry खाते में एक बनाएँ (डिप्लॉयमेंट इस पर रहते हैं
खाते पर, सब्सक्रिप्शन पर नहीं). इस पाठ के लिए क्षमता 1 पर्याप्त है। यदि `Standard` उपलब्ध न हो
आपके क्षेत्र में, तो उपयोग करें `GlobalStandard`.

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

### पर्यावरण सेट करें

इसे कॉपी करें `.env.example`, इसमें मान भरें और इसे एक्सपोर्ट करें। एक सत्र का उदाहरण:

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

### स्टोर और एजेंट बनाएँ, फिर डेमो चलाएँ

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` मेमोरी स्टोर बनाता है (`MemoryStoreDefaultDefinition` आपके चैट और एम्बेडिंग मॉडल के साथ,
उपयोगकर्ता प्रोफ़ाइल और चैट सारांश सक्षम करके) और एक प्रॉम्प्ट एजेंट, जिसमें `MemorySearchPreviewTool`होता है। टूल का
दायरा है `{{$userId}}`, जिसे Foundry हर कॉल पर आपके द्वारा भेजे गए `x-memory-user-id` हेडर से भरता है।

`demo` तीन बातचीत चलाता है:

1. Alice बताती है कि वह शाकाहारी है, उसे डार्क रोस्ट कॉफ़ी पसंद है और वह Python में काम करती है।
2. स्क्रिप्ट प्रतीक्षा करती है **एक बार** (डिफ़ॉल्ट रूप से 70 सेकंड) क्योंकि एक्सट्रैक्शन असिंक्रोनस है और
   `update_delay`.
3. Alice के लिए एक बिल्कुल नई बातचीत पूछती है कि क्या ऑर्डर करना चाहिए। एजेंट को उसके तथ्य याद रहते हैं।
4. Bob के लिए एक नई बातचीत वही सवाल पूछती है। एजेंट उसके बारे में कुछ नहीं जानता।

देखा गया आउटपुट (संक्षिप्त किया गया):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### उपयोगकर्ता की मेमोरी देखें और मिटाएँ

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

पाँच आइटम में प्रोफ़ाइल तथ्य, एक चैट सारांश और दो *प्रक्रियात्मक* आइटम शामिल थे (सीखे गए
निर्देश). प्रक्रियात्मक मेमोरी डिफ़ॉल्ट रूप से चालू होती है, इसलिए आपके टाइप किए तथ्यों से अधिक की अपेक्षा करें।

### गोपनीयता और सुरक्षा

- मेमोरी स्टोर में व्यक्तिगत डेटा होता है। उपयोगकर्ताओं को बताएँ कि क्या सहेजा जाता है और उन्हें इसे मिटाने का तरीका दें
  (`delete_scope` प्रति उपयोगकर्ता; स्टोर मिटाना पूर्ववत नहीं किया जा सकता).
- उपयोग करें `user_profile_details` संवेदनशील डेटा को बाहर रखने के लिए, और `default_ttl_seconds` (बनाते समय सेट करें)
  स्वचालित समाप्ति के लिए।
- प्रॉम्प्ट इंजेक्शन से मेमोरी दूषित हो सकती है। Content Safety का उपयोग करें और प्रतिकूल स्थितियों में परीक्षण करें।
- सीमाएँ: प्रति स्टोर 100 दायरे और प्रति दायरा 10,000 मेमोरी। VNet के साथ समर्थित नहीं।

## 3. स्किल

इस फ़ोल्डर में स्किल के दो संस्करण हैं `skills/dev-onboarding/v1` और `v2`. संस्करण 2 में एक
अनिवार्य सुरक्षा-प्रशिक्षण चरण जोड़ा गया है। हर फ़ोल्डर में एक `SKILL.md` होता है, जिसमें `name` और `description` फ़्रंट
मैटर (दोनों बिना उद्धरण के; नाम में छोटे अक्षर, अंक और हाइफ़न, अधिकतम 64 अक्षर).

### azd के साथ

कमांड समूह `azd ai skill` (एकवचन)है। फ़्रंट-मैटर का `name` स्किल के नाम से मेल खाना
ज़रूरी है, इसलिए उस फ़ोल्डर की कॉपी का उपयोग करें जिसका `name` आपके बनाए स्किल से मेल खाता हो।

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

`update` किसी मौजूदा संस्करण को कभी नहीं बदलता; यह अगला संस्करण बनाता है। `--set-default-version` यह
रोलबैक के लिए डिफ़ॉल्ट बदलता है।

### SDK के साथ

`manage_skill.py` उपयोग करता है `project.beta.skills`. यह फ़ोल्डर को ज़िप करता है (साथ में `SKILL.md` आर्काइव के
रूट पर), नाम की जाँच करता है और उसे अपलोड करता है।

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

संस्करण अपलोड करने से वह डिफ़ॉल्ट भी बन गया, इसलिए चलाएँ `default` जब आप रोलबैक करना चाहें।

### एजेंट से जोड़ें और पूछें

जोड़ने के लिए ऐसा क्षेत्र और प्रोजेक्ट चाहिए जो Microsoft Copilot harness का समर्थन करता हो (पूर्वावलोकन). एक
संस्करण निश्चित करें ताकि डिफ़ॉल्ट बदलने पर एजेंट न बदले:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

उत्तर में स्किल की जाँच-सूची का पालन किया गया, जिसमें संस्करण 2 का सुरक्षा चरण भी शामिल था। Harness एजेंट
केवल अपने एजेंट एंडपॉइंट के ज़रिए पहुँच योग्य होते हैं और हर कॉल पर बातचीत ज़रूरी होती है, जिसे
`ask` संभालता है।

## 4. सफ़ाई करें

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API से स्किल एजेंट मिटाएँ (`force`), फिर एम्बेडिंग डिप्लॉयमेंट मिटाएँ:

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

## समस्या निवारण

| लक्षण | समाधान |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | उपयोग करें `--sku-name GlobalStandard`. |
| Alice का दूसरा सत्र याद नहीं रखता | एक्सट्रैक्शन असिंक्रोनस है। इससे अधिक प्रतीक्षा करें `MEMORY_UPDATE_DELAY`, या बढ़ाएँ `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` प्रमाणीकरण त्रुटि के साथ विफल होता है | azd अपना अलग साइन-इन रखता है: चलाएँ `azd auth login`. SDK स्क्रिप्ट उपयोग करती है `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | उपयोग करें `get_openai_client(agent_name=...)` के रूप में `manage_skill.py ask` करता है। |
| `conversation parameter is required` | पहले बातचीत बनाएँ और उसकी ID पास करें। |
| स्किल अपलोड अस्वीकार हुआ | बिना उद्धरण वाला `name` और `description`, नाम स्किल के नाम के बराबर, अधिकतम 512 फ़ाइलें। |

## क्या सत्यापित किया गया

**लाइव (10 दिसंबर 2026, अस्थायी प्रोजेक्ट, North Central US):** एम्बेडिंग डिप्लॉयमेंट बनाना,
मेमोरी स्टोर और एजेंट; एक उपयोगकर्ता के लिए बातचीतों में जानकारी याद रखना और दूसरे उपयोगकर्ता को अलग रखना;
`search_memories`, `delete_scope`, स्टोर और एजेंट मिटाना; SDK से स्किल बनाना, दूसरा संस्करण, सूची बनाना,
संस्करण, डिफ़ॉल्ट बदलना, Copilot harness एजेंट से जोड़ना, एक `ask`, और मिटाना; एम्बेडिंग
डिप्लॉयमेंट मिटाना।

**लाइव सत्यापन नहीं किया गया:** वे `azd ai skill` कमांड (परीक्षण
परिवेश में azd प्रमाणीकरण विफल रहा, इसलिए CLI सहायता के आधार पर केवल ऑफ़लाइन जाँचे गए), `azd ai skill download`, और
स्किल को टूलबॉक्स से जोड़ना।

**ऑफ़लाइन:** `tests/test_memory_and_skills.py` स्किल फ्रंट मैटर और संस्करण, README
कमांड और नमूना हेल्पर की जाँच करता है, नेटवर्क का उपयोग किए बिना।

## स्रोत

- [Foundry Agent Service में मेमोरी](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [मेमोरी बनाएँ और उपयोग करें](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [स्किल](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot harness के साथ टूल और स्किल का उपयोग करें](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [मॉडल रिटायरमेंट शेड्यूल](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills फ़ॉर्मैट](https://agentskills.io)

## अगले चरण

वापस जाएँ [पाठ 5](../lesson-5-hosted-agents-production/README.md) बातचीत के संग्रहण के लिए, या
पर जाएँ [पाठ 6](../lesson-6-toolbox/README.md) टूल नियंत्रित करने और स्किल को टूलबॉक्स से जोड़ने के लिए।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->