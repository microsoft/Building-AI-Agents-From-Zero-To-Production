# पाठ १४: Foundry एजेन्टहरूका लागि दीर्घकालीन स्मृति र पुनःप्रयोगयोग्य सीपहरू (पूर्वावलोकन)

> **स्थिति: पूर्वावलोकन। १० डिसेम्बर २०२६ मा सिकाइ सामग्री जाँचिएको.** स्मृति भण्डारहरू, स्मृति खोज्ने उपकरण, Foundry
> सीपहरू र Microsoft Copilot harness सबै पूर्वावलोकन सुविधाहरू हुन्। नाम, सीमाहरू र क्षेत्रहरू
> परिवर्तन हुन सक्छन्। हेर्नुहोस् [Microsoft Azure पूर्वावलोकनका लागि पूरक प्रयोगका सर्तहरू](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## तपाईंले के सिक्नुहुनेछ

- कसरी एउटा **स्मृति भण्डारले** कुराकानीहरूमा प्रयोगकर्ताबारे तथ्यहरू राख्छ, र यो कसरी फरक छ
  मा हुने कुराकानी भण्डारणभन्दा [पाठ ५](../lesson-5-hosted-agents-production/README.md).
- प्रयोगकर्ताअनुसार स्मृतिको दायरा कसरी निर्धारण गर्ने, स्मृति खोज्ने उपकरणमार्फत एजेन्टसँग कसरी जोड्ने, र
  प्रयोगकर्ताका स्मृतिहरू कसरी मेटाउने।
- कसरी एउटा **सीप** (संस्करणयुक्त `SKILL.md` प्याकेज)बनाउने, संस्करण २ प्रकाशित गर्ने, र निश्चित गरिएको
  संस्करण एजेन्टसँग जोड्ने।
- सीपहरू तपाईंले नियमन गरेका उपकरणहरू र MCP सर्भरहरूभन्दा कसरी फरक छन् [पाठ ६](../lesson-6-toolbox/README.md).

## पूर्वापेक्षाहरू

| आवश्यकता | विवरण |
|------|--------|
| Foundry परियोजना | स्मृतिलाई समर्थन गर्ने क्षेत्रमा रहेको Microsoft Foundry परियोजना (र सीप जोड्ने चरणका लागि Copilot harness)। यसमा Learn का पृष्ठहरू जाँच्नुहोस् [स्रोतहरू](#sources). |
| भूमिका | परियोजनामा Foundry User |
| च्याट मोडेल | एउटा `gpt-5.1` डिप्लोयमेन्ट (`FOUNDRY_MODEL`) |
| इम्बेडिङ मोडेल | उही परियोजनामा इम्बेडिङ डिप्लोयमेन्ट (`MEMORY_EMBEDDING_MODEL`)। Learn को उदाहरणमा `text-embedding-3-small`प्रयोग गरिएको छ। छनोट गर्नुअघि मोडेल अवकाश तालिका जाँच्नुहोस्। |
| उपकरणहरू | Python 3.12+, Azure CLI मा साइन इन गरिएको (`az login`), `azd` १.४०.२ वा सोभन्दा पछिल्लो संस्करणको `azure.ai.skills` १.०.१ एक्सटेन्सन |
| प्याकेजहरू | `pip install -r requirements.txt` (प्रयोग गर्छ `azure-ai-projects` 2.11.0) |
| लागत | इम्बेडिङ डिप्लोयमेन्ट, मोडेल कलहरू र स्मृति निष्कर्षणका लागि शुल्क लाग्छ। क्षमता कम राख्नुहोस् र अन्त्यमा सफाइ गर्नुहोस्। |

## १. अवधारणाहरू

### स्मृति र कुराकानी इतिहासबीचको भिन्नता

| | कुराकानी भण्डारण (पाठ ५) | स्मृति भण्डार (यो पाठ, पूर्वावलोकन) | तपाईं आफैँले भण्डारण गर्ने इतिहास |
|---|---|---|---|
| यसमा हुन्छ | एउटै कुराकानीका प्रत्येक पालो | प्रयोगकर्ताबारे सारांशित तथ्यहरू, सारांशहरू र सिकेका निर्देशनहरू | तपाईंले डिजाइन गरेको जुनसुकै कुरा |
| अवधि | एउटा कुराकानी | कुराकानीहरूभरि, यस कुञ्जीमार्फत `scope` | तपाईंले नमेटाएसम्म |
| निष्कर्षण | केही छैन (पुनःचलाउनु) | च्याट मोडेलले स्वचालित रूपमा गर्छ, त्यसपछि खोजका लागि इम्बेड गरिन्छ | तपाईं लेख्नुहुन्छ |
| आवश्यकता | कुराकानी ID | च्याट मोडेल, इम्बेडिङ मोडेल, प्रति प्रयोगकर्ता एउटा दायरा | डाटाबेस र पुनःप्राप्ति कोड |
| मेटाउने | कुराकानी मेटाउनुहोस् | `delete_scope` एउटा प्रयोगकर्ताका लागि, वा भण्डार मेटाउनुहोस् | तपाईंको कोड |

एजेन्टले व्यक्तिबारे *सिकेका* तथ्यहरूका लागि स्मृति प्रयोग गर्नुहोस्। व्यवस्थित
कम्पनीको ज्ञानका लागि Foundry IQ वा AI Search, र प्रयोगकर्ताका आफ्नै कागजात खोज्न फाइल खोजी प्रयोग गर्नुहोस्।

### सीप, उपकरण र MCP बीचको भिन्नता

| | उपकरण वा MCP सर्भर ([पाठ ६](../lesson-6-toolbox/README.md)) | सीप (यो पाठ, पूर्वावलोकन) |
|---|---|---|
| यो के हो | कल गर्न सकिने एउटा अन्तिम बिन्दु, जसले *गर्छ* केही काम | एउटा फोल्डर, जसमा `SKILL.md` मोडेललाई बताउने *कसरी* केही काम गर्ने भन्ने कुरा हुन्छ |
| संस्करण व्यवस्थापन | उपकरण बाकसका संस्करणहरू | अपरिवर्तनीय सीप संस्करणहरू र परिवर्तन गर्न सकिने पूर्वनिर्धारित संस्करण |
| कोड चलाउँछ | हो, सर्भरमा | होइन, यो निर्देशन हो (साथै वैकल्पिक सन्दर्भ फाइलहरू) |

Microsoft Copilot harness प्रयोग गर्ने prompt agent मा सीप निश्चित गर्न सकिन्छ (पूर्वावलोकन), जोडिएको
उपकरण बाकसमा, वा एजेन्ट परियोजनामा डाउनलोड गरिएको।

## २. स्मृति

### इम्बेडिङ डिप्लोयमेन्ट सिर्जना गर्नुहोस्

स्मृति भण्डारका लागि इम्बेडिङ डिप्लोयमेन्ट चाहिन्छ। आफ्नो Foundry खातामा एउटा सिर्जना गर्नुहोस् (डिप्लोयमेन्टहरू रहने ठाउँ
सदस्यतामा होइन, खातामा)। यस पाठका लागि क्षमता १ पर्याप्त छ। यदि `Standard` उपलब्ध छैन
तपाईंको क्षेत्रमा भने, प्रयोग गर्नुहोस् `GlobalStandard`.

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

### वातावरण सेट गर्नुहोस्

प्रतिलिपि गर्नुहोस् `.env.example`, आवश्यक विवरण भर्नुहोस् र त्यसलाई export गर्नुहोस्। एउटा सत्रका लागि उदाहरण:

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

### भण्डार र एजेन्ट सिर्जना गर्नुहोस्, त्यसपछि डेमो चलाउनुहोस्

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` स्मृति भण्डार सिर्जना गर्छ (`MemoryStoreDefaultDefinition` तपाईंका च्याट र इम्बेडिङ मोडेलहरू प्रयोग गरेर,
प्रयोगकर्ता प्रोफाइल र च्याट सारांश सक्षम राखेर) र prompt agent सिर्जना गर्छ `MemorySearchPreviewTool`। उपकरणको
दायरा हो `{{$userId}}`, जुन Foundry ले तपाईंले प्रत्येक कलमा पठाउने `x-memory-user-id` हेडरबाट भर्छ।

`demo` तीनवटा कुराकानी चलाउँछ:

1. Alice ले आफू शाकाहारी भएको, डार्क रोस्ट कफी मन पराउने र Python मा काम गर्ने बताउँछिन्।
2. स्क्रिप्ट पर्खन्छ **एकपटक** (पूर्वनिर्धारित रूपमा ७० सेकेन्ड) किनकि निष्कर्षण एसिन्क्रोनस हुन्छ र
   `update_delay`.
3. Alice का लागि एउटा बिल्कुल नयाँ कुराकानीमा के अर्डर गर्ने भनेर सोधिन्छ। एजेन्टले उनका तथ्यहरू सम्झन्छ।
4. Bob का लागि नयाँ कुराकानीमा उही प्रश्न सोधिन्छ। एजेन्टलाई उनीबारे केही थाहा हुँदैन।

देखिएको नतिजा (संक्षिप्त गरिएको):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### प्रयोगकर्ताका स्मृतिहरू निरीक्षण गर्नुहोस् र मेटाउनुहोस्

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

पाँचवटा वस्तुमा प्रोफाइलका तथ्यहरू, एउटा च्याट सारांश र दुईवटा *कार्यविधिसम्बन्धी* वस्तुहरू (सिकेका
निर्देशनहरू)थिए। कार्यविधिसम्बन्धी स्मृति पूर्वनिर्धारित रूपमा सक्रिय हुन्छ, त्यसैले तपाईंले टाइप गरेका तथ्यभन्दा बढी अपेक्षा गर्नुहोस्।

### गोपनीयता र सुरक्षा

- स्मृति भण्डारहरूमा व्यक्तिगत डेटा हुन्छ। के राखिन्छ भनेर प्रयोगकर्तालाई बताउनुहोस् र त्यसलाई मेटाउने उपाय दिनुहोस्
  (`delete_scope` प्रति प्रयोगकर्ता; भण्डार मेटाएपछि फिर्ता ल्याउन सकिँदैन).
- प्रयोग गर्नुहोस् `user_profile_details` संवेदनशील डेटा हटाउन, र `default_ttl_seconds` (सिर्जना गर्दा सेट गरिएको)
  स्वचालित म्याद समाप्तिका लागि।
- prompt injection बाट स्मृति दूषित हुन सक्छ। Content Safety प्रयोग गर्नुहोस् र प्रतिकूल परीक्षण गर्नुहोस्।
- सीमाहरू: प्रति भण्डार १०० दायरा र प्रति दायरा १०,००० स्मृतिहरू। VNet सँग समर्थित छैन।

## ३. सीपहरू

यो फोल्डरका दुई सीप संस्करणहरू हुन् `skills/dev-onboarding/v1` र `v2`। संस्करण २ ले
अनिवार्य सुरक्षा-तालिम चरण थप्छ। प्रत्येक फोल्डरमा एउटा `SKILL.md` हुन्छ `name` र `description` फ्रन्ट
म्याटर (दुवैलाई उद्धरणचिह्नबिना राख्नुहोस्; नाममा साना अक्षर, अंक र हाइफन मात्र हुनुपर्छ, अधिकतम ६४ वर्ण).

### azd प्रयोग गर्दा

कमान्ड समूहको नाम `azd ai skill` (एकवचन)हो। फ्रन्ट-म्याटरको `name` नाम सीपको नामसँग मिल्नैपर्छ,
त्यसैले सिर्जना गर्ने सीपसँग `name` मिल्ने फोल्डरको प्रतिलिपि प्रयोग गर्नुहोस्।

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

`update` अवस्थित संस्करण परिवर्तन गर्दैन; अर्को संस्करण सिर्जना गर्छ। `--set-default-version` यसले
रोलब्याकका लागि पूर्वनिर्धारित संस्करण परिवर्तन गर्छ।

### SDK प्रयोग गर्दा

`manage_skill.py` प्रयोग गर्छ `project.beta.skills`। यसले फोल्डरलाई zip गर्छ (सहित `SKILL.md` अभिलेखको
मूलमा), नाम जाँच गर्छ र त्यसलाई अपलोड गर्छ।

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

संस्करण अपलोड गर्दा त्यो पूर्वनिर्धारित पनि बनेको थियो, त्यसैले रोलब्याक गर्न चाहँदा चलाउनुहोस् `default` ।

### एजेन्टसँग जोड्नुहोस् र प्रश्न सोध्नुहोस्

जोड्नका लागि Microsoft Copilot harness लाई समर्थन गर्ने क्षेत्र र परियोजना चाहिन्छ (पूर्वावलोकन)। एउटा
संस्करण निश्चित गर्नुहोस्, ताकि पूर्वनिर्धारित संस्करण बदलिँदा एजेन्ट नबद्लियोस्:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

उत्तरले सीपको जाँचसूची पालना गर्‍यो, जसमा संस्करण २ को सुरक्षा चरण पनि समावेश थियो। Harness एजेन्टहरू
आफ्नै एजेन्ट अन्तिम बिन्दुमार्फत मात्र पहुँचयोग्य हुन्छन् र प्रत्येक कलमा कुराकानी चाहिन्छ, जुन
`ask` सम्हाल्छ।

## ४. सफाइ गर्नुहोस्

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API प्रयोग गरेर सीप एजेन्ट मेटाउनुहोस् (`force`), त्यसपछि इम्बेडिङ डिप्लोयमेन्ट मेटाउनुहोस्:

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
| `SKU 'Standard' ... not supported in this region` | प्रयोग गर्नुहोस् `--sku-name GlobalStandard`. |
| Alice को दोस्रो सत्रले कुरा सम्झँदैन | निष्कर्षण एसिन्क्रोनस हुन्छ। `MEMORY_UPDATE_DELAY`भन्दा बढी समय पर्खनुहोस्, वा `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` प्रमाणीकरण त्रुटिसहित असफल हुन्छ | azd ले आफ्नै साइन-इन प्रयोग गर्छ: चलाउनुहोस् `azd auth login`। SDK स्क्रिप्टले प्रयोग गर्छ `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | प्रयोग गर्नुहोस् `get_openai_client(agent_name=...)` को रूपमा `manage_skill.py ask` गर्छ। |
| `conversation parameter is required` | पहिले कुराकानी सिर्जना गर्नुहोस् र त्यसको ID पठाउनुहोस्। |
| सीप अपलोड अस्वीकृत भयो | उद्धरणचिह्नबिनाको `name` र `description`, नाम सीपको नामसँग मिल्नुपर्छ, र अधिकतम ५१२ फाइल हुनुपर्छ। |

## के जाँच गरिएको छ

**प्रत्यक्ष रूपमा (१० डिसेम्बर २०२६, अस्थायी परियोजना, North Central US):** इम्बेडिङ डिप्लोयमेन्ट सिर्जना गर्ने,
स्मृति भण्डार र एजेन्ट; एउटै प्रयोगकर्ताका कुराकानीहरूबीचका कुरा सम्झने र अर्को प्रयोगकर्ताका लागि अलग राख्ने;
`search_memories`, `delete_scope`भण्डार र एजेन्ट मेटाउने; SDK बाट सीप सिर्जना गर्ने, दोस्रो संस्करण बनाउने, सूची हेर्ने,
संस्करणहरू, पूर्वनिर्धारित संस्करण बदल्ने, Copilot harness एजेन्टसँग जोड्ने, एउटा `ask`र मेटाउने; इम्बेडिङ
डिप्लोयमेन्ट मेटाउने।

**प्रत्यक्ष रूपमा प्रमाणित नगरिएको:** परीक्षण वातावरणमा `azd ai skill` कमान्डहरू (azd प्रमाणीकरण असफल भयो
त्यसैले CLI मद्दत मात्र प्रयोग गरेर अफलाइन जाँच गरिएका छन्), `azd ai skill download`र
उपकरण बाकसमा सीप जोड्ने।

**अफलाइन:** `tests/test_memory_and_skills.py` सीपको फ्रन्ट म्याटर र संस्करणहरू, README
कमान्डहरू र नमुना सहायकहरू जाँच्छ, नेटवर्क प्रयोग नगरी।

## स्रोतहरू

- [Foundry Agent Service मा स्मृति](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [स्मृति सिर्जना र प्रयोग गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [सीपहरू](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot harness सँग उपकरण र सीपहरू प्रयोग गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [मोडेल अवकाश तालिका](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills ढाँचा](https://agentskills.io)

## अर्का चरणहरू

फर्कनुहोस् [पाठ ५](../lesson-5-hosted-agents-production/README.md) कुराकानी भण्डारणका लागि, वा
जानुहोस् [पाठ ६](../lesson-6-toolbox/README.md) उपकरणहरू नियमन गर्न र सीपहरू उपकरण बाकसमा जोड्न।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->