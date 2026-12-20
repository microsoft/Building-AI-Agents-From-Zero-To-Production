# पाठ १४: Foundry एजेन्टहरूका लागि दीर्घकालीन मेमोरी र पुनःप्रयोगयोग्य सीपहरू (पूर्वावलोकन)

> **स्थिति: पूर्वावलोकन। १० डिसेम्बर २०२६ मा Learn जाँच गरिएको.** मेमोरी स्टोरहरू, मेमोरी खोजी उपकरण, Foundry
> सीपहरू र Microsoft Copilot harness सबै पूर्वावलोकन सुविधाहरू हुन्। नाम, सीमाहरू र क्षेत्रहरू
> परिवर्तन हुन सक्छन्। हेर्नुहोस् [Microsoft Azure पूर्वावलोकनका लागि पूरक प्रयोगका सर्तहरू](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## तपाईंले के सिक्नुहुनेछ

- कसरी एउटा **मेमोरी स्टोरले** कुराकानीहरूभर प्रयोगकर्ताका तथ्यहरू राख्छ, र यो कसरी
  कुराकानी भण्डारणभन्दा फरक छ, जुन [पाठ ५](../lesson-5-hosted-agents-production/README.md).
- प्रयोगकर्ताअनुसार मेमोरीको दायरा कसरी निर्धारण गर्ने, मेमोरी खोजी उपकरण प्रयोग गरी एजेन्टमा कसरी जोड्ने, र
  प्रयोगकर्ताका मेमोरीहरू कसरी मेटाउने।
- कसरी एउटा **सीप** (संस्करणयुक्त `SKILL.md` प्याकेज)बनाउने, संस्करण २ प्रकाशित गर्ने, र निश्चित
  संस्करण एजेन्टमा जोड्ने।
- सीपहरू कसरी फरक छन् भन्ने कुरा [पाठ ६](../lesson-6-toolbox/README.md).

## पूर्वापेक्षाहरू

| आवश्यकता | विवरण |
|------|--------|
| Foundry परियोजना | मेमोरीलाई समर्थन गर्ने क्षेत्रमा Microsoft Foundry परियोजना (र सीप जोड्ने चरणका लागि Copilot harness)। Learn का पृष्ठहरूमा जाँच गर्नुहोस् [स्रोतहरू](#sources). |
| भूमिका | परियोजनामा Foundry User |
| च्याट मोडेल | एउटा `gpt-5.1` डिप्लोयमेन्ट (`FOUNDRY_MODEL`) |
| एम्बेडिङ मोडेल | सोही परियोजनामा एम्बेडिङ डिप्लोयमेन्ट (`MEMORY_EMBEDDING_MODEL`)। Learn को उदाहरणमा `text-embedding-3-small`छ। छनोट गर्नुअघि मोडेल अवकाश तालिका जाँच गर्नुहोस्। |
| उपकरणहरू | Python 3.12+, Azure CLI मा साइन इन गरिएको (`az login`), `azd` १.४०.२ वा पछिल्लो संस्करण `azure.ai.skills` १.०.१ एक्स्टेन्सन |
| प्याकेजहरू | `pip install -r requirements.txt` (प्रयोग गर्छ `azure-ai-projects` 2.11.0) |
| लागत | एम्बेडिङ डिप्लोयमेन्ट, मोडेल कल र मेमोरी निष्कर्षणको शुल्क लाग्छ। क्षमता कम राख्नुहोस् र अन्त्यमा सफा गर्नुहोस्। |

## १. अवधारणाहरू

### मेमोरी बनाम कुराकानी इतिहास

| | कुराकानी भण्डारण (पाठ ५) | मेमोरी स्टोर (यो पाठ, पूर्वावलोकन) | तपाईंले आफैँ भण्डारण गर्ने इतिहास |
|---|---|---|---|
| यसमा हुन्छ | एउटा कुराकानीका प्रत्येक पालो | सारांशित प्रयोगकर्ता तथ्यहरू, सारांश र सिकिएका निर्देशनहरू | तपाईंले डिजाइन गरेको जे पनि |
| अवधि | एउटा कुराकानी | कुराकानीहरूभर, यसरी कुञ्जीकरण गरिएको `scope` | तपाईंले नमेटाउँदासम्म |
| निष्कर्षण | कुनै पनि छैन (पुनःचालन) | च्याट मोडेलले स्वचालित रूपमा गर्छ, त्यसपछि खोजीका लागि एम्बेड गर्छ | तपाईंले लेख्नुहुन्छ |
| आवश्यक पर्छ | कुराकानी ID | च्याट मोडेल, एम्बेडिङ मोडेल, प्रत्येक प्रयोगकर्ताका लागि एउटा दायरा | डेटाबेस र पुनःप्राप्ति कोड |
| मेटाउनुहोस् | कुराकानी मेटाउनुहोस् | `delete_scope` एउटा प्रयोगकर्ताका लागि, वा स्टोर मेटाउनुहोस् | तपाईंको कोड |

एजेन्टले कुनै व्यक्तिबारे *सिकेका* तथ्यहरूका लागि मेमोरी प्रयोग गर्नुहोस्। व्यवस्थित
कम्पनी ज्ञानका लागि Foundry IQ वा AI Search, र प्रयोगकर्ताका आफ्नै कागजातका लागि फाइल खोजी प्रयोग गर्नुहोस्।

### सीप बनाम उपकरण बनाम MCP

| | उपकरण वा MCP सर्भर ([पाठ ६](../lesson-6-toolbox/README.md)) | सीप (यो पाठ, पूर्वावलोकन) |
|---|---|---|
| यो के हो | कल गर्न मिल्ने एउटा अन्तबिन्दु, जसले *गर्छ* केही काम | एउटा फोल्डर, जसमा `SKILL.md` मोडेललाई बताउने *कसरी* केही काम गर्ने भन्ने कुरा हुन्छ |
| संस्करणकरण | उपकरण बाकसका संस्करणहरू | अपरिवर्तनीय सीप संस्करणहरू र सार्न मिल्ने पूर्वनिर्धारित संस्करण |
| कोड चलाउँछ | हो, सर्भरमा | होइन, यो निर्देशन हो (र वैकल्पिक सन्दर्भ फाइलहरू) |

Microsoft Copilot harness प्रयोग गर्ने prompt agent मा सीपलाई निश्चित गर्न सकिन्छ (पूर्वावलोकन), जोड्न सकिन्छ
उपकरण बाकसमा, वा एजेन्ट परियोजनामा डाउनलोड गर्न सकिन्छ।

## २. मेमोरी

### एम्बेडिङ डिप्लोयमेन्ट सिर्जना गर्नुहोस्

मेमोरी स्टोरलाई एम्बेडिङ डिप्लोयमेन्ट चाहिन्छ। आफ्नो Foundry खातामा एउटा सिर्जना गर्नुहोस् (डिप्लोयमेन्टहरू यहाँ हुन्छन्
खातामा, सदस्यतामा होइन)। यो पाठका लागि क्षमता १ पर्याप्त छ। यदि `Standard` उपलब्ध छैन भने
आफ्नो क्षेत्रमा, प्रयोग गर्नुहोस् `GlobalStandard`.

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

प्रतिलिपि गर्नुहोस् `.env.example`, आवश्यक मानहरू भर्नुहोस्, र निर्यात गर्नुहोस्। एउटा सत्रको उदाहरण:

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

### स्टोर र एजेन्ट सिर्जना गर्नुहोस्, त्यसपछि डेमो चलाउनुहोस्

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` मेमोरी स्टोर सिर्जना गर्छ (`MemoryStoreDefaultDefinition` तपाईंका च्याट र एम्बेडिङ मोडेलहरू प्रयोग गरेर,
प्रयोगकर्ता प्रोफाइल र च्याट सारांश सक्षम गरी) र prompt agent मा `MemorySearchPreviewTool`। उपकरणको
दायरा `{{$userId}}`हो, जुन Foundry ले तपाईंले प्रत्येक कलमा पठाउने `x-memory-user-id` हेडरबाट भर्छ।

`demo` तीनवटा कुराकानी चलाउँछ:

1. Alice आफू शाकाहारी भएको, गाढा रोस्ट कफी मन पराउने र Python मा काम गर्ने बताउँछिन्।
2. स्क्रिप्टले पर्खन्छ **एकपटक** (पूर्वनिर्धारित ७० सेकेन्ड) किनभने निष्कर्षण असमकालिक हुन्छ र
   `update_delay`.
3. Alice का लागि एउटा नयाँ कुराकानीमा के अर्डर गर्ने भनेर सोधिन्छ। एजेन्टले उनका तथ्यहरू सम्झन्छ।
4. Bob का लागि नयाँ कुराकानीमा उही प्रश्न सोधिन्छ। एजेन्टलाई उनीबारे केही थाहा हुँदैन।

अवलोकित नतिजा (छोट्याइएको):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### प्रयोगकर्ताका मेमोरीहरू निरीक्षण गरी मेटाउनुहोस्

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

समावेश भएका पाँच वस्तुमा प्रोफाइल तथ्यहरू, च्याट सारांश र दुईवटा *प्रक्रियात्मक* वस्तुहरू (सिकिएका
निर्देशनहरू)थिए। प्रक्रियात्मक मेमोरी पूर्वनिर्धारित रूपमा सक्रिय हुन्छ, त्यसैले तपाईंले टाइप गरेका तथ्यभन्दा बढी अपेक्षा गर्नुहोस्।

### गोपनीयता र सुरक्षा

- मेमोरी स्टोरहरूमा व्यक्तिगत डेटा हुन्छ। के राखिन्छ भनेर प्रयोगकर्तालाई बताउनुहोस् र उनीहरूलाई मेटाउने उपाय दिनुहोस्
  (`delete_scope` प्रयोगकर्ताअनुसार; स्टोर मेटाएपछि पुनःप्राप्त गर्न सकिँदैन).
- संवेदनशील डेटा समावेश हुन नदिन `user_profile_details` प्रयोग गर्नुहोस्, र `default_ttl_seconds` (सिर्जना गर्दा सेट गरिएको)
  स्वचालित म्याद समाप्तिका लागि प्रयोग गर्नुहोस्।
- prompt injection ले मेमोरीमा विषाक्तता ल्याउन सक्छ। Content Safety प्रयोग गर्नुहोस् र प्रतिकूल अवस्थाहरूमा परीक्षण गर्नुहोस्।
- सीमाहरू: प्रति स्टोर १०० दायरा र प्रति दायरा १०,००० मेमोरी। VNet सँग समर्थित छैन।

## ३. सीपहरू

यो फोल्डरमा रहेका दुई सीप संस्करणहरू `skills/dev-onboarding/v1` र `v2`हुन्। संस्करण २ ले
अनिवार्य सुरक्षा-प्रशिक्षण चरण थप्छ। प्रत्येक फोल्डरमा `SKILL.md` सहितको `name` र `description` फ्रन्ट
म्याटर (दुवैमा उद्धरणचिह्न हुनु हुँदैन; नाममा साना अक्षर, अंक र हाइफन हुनुपर्छ, अधिकतम ६४ वर्ण).

### azd प्रयोग गर्दा

कमाण्ड समूह `azd ai skill` (एकवचन)हो। फ्रन्ट-म्याटरको `name` सीपको नामसँग मिल्नैपर्छ,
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

`update` अवस्थित संस्करण कहिल्यै परिवर्तन गर्दैन; यसले अर्को संस्करण सिर्जना गर्छ। `--set-default-version` पूर्वनिर्धारितलाई
रोलब्याकका लागि सार्छ।

### SDK प्रयोग गर्दा

`manage_skill.py` प्रयोग गर्छ `project.beta.skills`। यसले फोल्डरलाई जिप गर्छ (सहित `SKILL.md` अभिलेखको
मूलमा), नाम जाँच गर्छ र अपलोड गर्छ।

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

संस्करण अपलोड गर्दा त्यो पूर्वनिर्धारित पनि बन्यो, त्यसैले रोलब्याक गर्न चाहँदा चलाउनुहोस् `default` ।

### एजेन्टमा जोड्नुहोस् र सोध्नुहोस्

जोड्नका लागि Microsoft Copilot harness लाई समर्थन गर्ने क्षेत्र र परियोजना चाहिन्छ (पूर्वावलोकन)। एउटा
संस्करण निश्चित गर्नुहोस्, ताकि पूर्वनिर्धारित परिवर्तन हुँदा एजेन्ट नबदलियोस्:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

जवाफले सीपको जाँचसूची पालना गर्‍यो, जसमा संस्करण २ को सुरक्षा चरण पनि समावेश थियो। Harness एजेन्टहरू
आफ्नै एजेन्ट अन्तबिन्दुमार्फत मात्र पहुँचयोग्य हुन्छन् र प्रत्येक कलमा कुराकानी चाहिन्छ, जुन
`ask` ले व्यवस्थापन गर्छ।

## ४. सफाइ

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API प्रयोग गरी सीप एजेन्ट मेटाउनुहोस् (`force`), त्यसपछि एम्बेडिङ डिप्लोयमेन्ट मेटाउनुहोस्:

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
| Alice को दोस्रो सत्रले सम्झँदैन | निष्कर्षण असमकालिक हुन्छ। भन्दा बढी समय पर्खनुहोस् `MEMORY_UPDATE_DELAY`, वा बढाउनुहोस् `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` प्रमाणीकरण त्रुटिसहित असफल हुन्छ | azd ले आफ्नै साइन-इन राख्छ: चलाउनुहोस् `azd auth login`। SDK स्क्रिप्टले प्रयोग गर्छ `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | प्रयोग गर्नुहोस् `get_openai_client(agent_name=...)` को रूपमा `manage_skill.py ask` गर्छ। |
| `conversation parameter is required` | पहिले एउटा कुराकानी सिर्जना गरेर त्यसको ID पास गर्नुहोस्। |
| सीप अपलोड अस्वीकृत भयो | उद्धरणचिह्न नभएको `name` र `description`, नाम सीपको नामसँग मिल्नुपर्छ, अधिकतम ५१२ फाइल। |

## के जाँच गरिएको छ

**प्रत्यक्ष (१० डिसेम्बर २०२६, अस्थायी परियोजना, North Central US):** एम्बेडिङ डिप्लोयमेन्ट सिर्जना गर्ने,
मेमोरी स्टोर र एजेन्ट; एउटै प्रयोगकर्ताका लागि कुराकानीहरूबीच स्मरण र अर्को प्रयोगकर्तासँग पृथकीकरण;
`search_memories`, `delete_scope`, स्टोर र एजेन्ट मेटाउने; SDK बाट सीप सिर्जना, दोस्रो संस्करण, सूचीकरण,
संस्करणहरू, पूर्वनिर्धारित परिवर्तन, Copilot harness एजेन्टमा जोड्ने, एउटा `ask`, र मेटाउने; एम्बेडिङ
डिप्लोयमेन्ट मेटाउने।

**प्रत्यक्ष रूपमा प्रमाणित नगरिएको:** द `azd ai skill` कमाण्डहरू (परीक्षण
वातावरणमा azd प्रमाणीकरण असफल भयो, त्यसैले CLI मद्दतमा मात्र अफलाइन जाँच गरियो), `azd ai skill download`, र
उपकरण बाकसमा सीप जोड्ने कुरा।

**अफलाइन:** `tests/test_memory_and_skills.py` ले सीपको फ्रन्ट म्याटर र संस्करणहरू, README
कमाण्डहरू र नमुना सहायकहरू नेटवर्कबिना जाँच गर्छ।

## स्रोतहरू

- [Foundry Agent Service मा मेमोरी](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [मेमोरी सिर्जना र प्रयोग गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [सीपहरू](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot harness सँग उपकरण र सीपहरू प्रयोग गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [मोडेल अवकाश तालिका](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills ढाँचा](https://agentskills.io)

## अर्का चरणहरू

फर्कनुहोस् [पाठ ५](../lesson-5-hosted-agents-production/README.md) कुराकानी भण्डारणका लागि, वा
जानुहोस् [पाठ ६](../lesson-6-toolbox/README.md) उपकरणहरूको व्यवस्थापन र उपकरण बाकसमा सीपहरू जोड्न।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->