# पाठ ७: बहु-एजेन्ट अर्केस्ट्रेसन र Agent-to-Agent (A2A)

पाठ [पाठ ६](../lesson-6-toolbox/README.md) सम्ममा तपाईं नियन्त्रित टुल र होस्ट गरिएका एजेन्टहरू बनाउन सक्नुहुन्छ।
तर वास्तविक प्रणालीहरूले विरलै **एउटै** एजेन्ट प्रयोग गर्छन्। विस्तार गर्दा तपाईं **धेरै** एजेन्टहरू संयोजन गर्नुहुन्छ — केही
तपाईंका आफ्नै, केही अन्य टोलीका, र केही पूर्ण रूपमा अन्य संस्थाहरूमा चलिरहेका हुन्छन्। यो पाठ एजेन्टहरूले
कसरी **सँगै काम गर्छन् भन्नेबारे हो**.

तपाईंले बहु-एजेन्ट डिजाइनको एउटा रूप यसअघि नै भेट्नुभएको छ:
[पाठ २ को `agent-orchestration.py`](../lesson-2-agent-development/README.md): अर्थात् **ह्यान्डअफ**
ढाँचा, जसमा ट्रायाज एजेन्टले विशेषज्ञहरूलाई अनुरोध पठाउँछ **एउटै प्रक्रियाभित्र**. यो पाठ
एक तह माथि जान्छ — **Agent-to-Agent (A2A)**, स्वतन्त्र रूपमा चल्ने एजेन्टहरूका लागि खुला प्रोटोकलतर्फ, जुन
**सञ्जालमा जोडिएका सेवाहरू** हुन् र प्रक्रिया, टोली तथा संस्थागत सीमाहरू पार गरेर एकअर्कालाई कल गर्छन्।

## सिकाइ उद्देश्यहरू

यो पाठको अन्त्यसम्ममा तपाईंले निम्न गर्न सक्नुहुनेछ:

- यी बीचको भिन्नता बुझाउन: **प्रक्रियाभित्रको अर्केस्ट्रेसन** (ह्यान्डअफ/कार्यप्रवाहहरू) र
  **Agent-to-Agent (A2A)** सञ्चार, अनि उचित विकल्प छनोट गर्न।
- A2A का आधारभूत घटकहरू वर्णन गर्न: **Agent Card**, **सीपहरू**, **कार्यहरू**, र **खोज**.
- **उपलब्ध गराउन** Microsoft Agent Framework एजेन्टलाई A2A सेवाका रूपमा, यस प्रयोग गरेर `A2AExecutor`.
- **प्रयोग गर्न** टाढाको एजेन्टलाई सञ्जालमा जोडिएको समकक्षका रूपमा, यस प्रयोग गरेर `A2AAgent`.
- A2A मा उद्यमसम्बन्धी पक्षहरू लागू गर्न: **सुरक्षा, पहिचान, सुशासन, अवलोकनीयता र लागत**.

---

## पूर्वआवश्यकताहरू

1. पूरा गरेको [पाठ २](../lesson-2-agent-development/README.md) (एजेन्ट विकास र अर्केस्ट्रेसन).
2. एउटा **Microsoft Foundry** परियोजना, जसमा हालको मोडल डिप्लोयमेन्ट छ (उदाहरणका लागि `gpt-5.1`, र
   `gpt-5-codex` कोडिङ नमूनाका लागि)। प्रयोगबाट हटाइएका GPT-4o / GPT-4.1 बाट बच्नुहोस्।
3. **Azure CLI** प्रमाणीकरण गरिएको: `az login`.
4. **Python 3.12+** मा पाठ्यक्रमका डिपेन्डेन्सीहरू इन्स्टल गरिएको (`pip install -r ../requirements.txt`).
   पाठ ७ ले पूर्वावलोकनका `agent-framework-a2a`, `a2a-sdk`, र `uvicorn` प्याकेजहरू थप्छ।
5. `FOUNDRY_PROJECT_ENDPOINT` र `FOUNDRY_MODEL` तपाईंको सेटिङमा राखिएको `.env` (पाठ्यक्रमको README हेर्नुहोस्).

---

## १. एजेन्टहरूले सँगै काम गर्ने दुई तरिका

एउटै मात्र "बहु-एजेन्ट" ढाँचा छैन। आफ्नो **सीमासँग**:

| ढाँचा | एजेन्टहरू कहाँ चल्छन् | कसरी जोडिन्छन् | कहिले प्रयोग गर्ने |
|---------|------------------|------------------|----------|
| **ह्यान्डअफ / कार्यप्रवाह** (पाठ २) | एउटा प्रक्रिया, एउटा कोडबेस | मेमोरीभित्रको ग्राफ (`HandoffBuilder`, `WorkflowBuilder`) | सबै एजेन्ट तपाईंका हुन् र तिनलाई सँगै डिप्लोय गर्नुहुन्छ। |
| **Agent-to-Agent (A2A)** (यो पाठ) | छुट्टाछुट्टै सेवाहरू, छुट्टाछुट्टै जीवनचक्र | खुला **A2A प्रोटोकल** HTTP मार्फत, जसको खोज यसमार्फत गरिन्छ: **Agent Cards** | एजेन्टहरू फरक टोलीहरूका/संस्थाहरूका हुन्, स्वतन्त्र रूपमा विस्तार हुन्छन् वा फरक फ्रेमवर्कमा लेखिएका छन्। |

ह्यान्डअफको विषय हो **अनुप्रयोगभित्रको राउटिङ**. A2A को विषय हो **एजेन्टहरूलाई
स्वतन्त्र सेवाका रूपमा संयोजन गर्नु** — यो फङ्सन कलबाट माइक्रोसर्भिसतर्फ जाने कुराको एजेन्ट संस्करण हो।

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **तिनलाई संयोजन गर्न सकिन्छ.** तपाईंले यसबाट बनाएको अर्केस्ट्रेटरमा `HandoffBuilder` सहभागीका रूपमा **टाढाका A2A एजेन्टहरू**
> हुन सक्छन् — जहाँसुकै चल्न सक्ने सेवाहरूसम्म प्रक्रियाभित्रैबाट राउटिङ गरिन्छ।

---

## २. A2A का आधारभूत घटकहरू

A2A एउटा **खुला प्रोटोकल** (Microsoft मा मात्र सीमित नभएको)हो, त्यसैले A2A एजेन्टलाई Microsoft
Agent Framework, LangGraph, कस्टम कोड वा अर्को कम्पनीको स्ट्याकले प्रयोग गर्न सक्छ। चार अवधारणा महत्त्वपूर्ण छन्:

- **Agent Card** — यहाँ प्रकाशित एउटा सानो JSON कागजात
  `/.well-known/agent-card.json`, जसले एजेन्टको **नाम, विवरण, URL, संस्करण,
  सीप र क्षमताहरू सार्वजनिक गर्छ**. यसबाट क्लाइन्टले **पत्ता लगाउँछ** कि टाढाको एजेन्टले के गर्न सक्छ।
- **सीपहरू** — एजेन्टले गर्न सक्ने घोषित कामहरू (`id`, `name`, `description`, `tags`,
  `examples`)। क्लाइन्टहरू (र मोडलहरू) यसलाई कल गर्ने कि नगर्ने निर्णय गर्न यी प्रयोग गर्छन्।
- **कार्यहरू** — A2A एजेन्टलाई गरिने कल एउटा **कार्य** हो, जसको जीवनचक्र हुन्छ (पेस गरिएको → काम हुँदै →
  पूरा भएको/असफल भएको)। सर्भरले कार्यहरू **कार्य भण्डारमा**; ट्र्याक गर्छ; स्ट्रिमिङ अपडेटहरू समर्थित छन्।
- **खोज** — URL मात्र दिइएको क्लाइन्टले Agent Card ल्याएर एजेन्टलाई कसरी कल गर्ने भन्ने थाहा पाउँछ।

---

## ३. एजेन्टलाई A2A सेवाका रूपमा उपलब्ध गराउने — `a2a_server.py`

यसको **Build/serve** पक्षले कुनै पनि Microsoft Agent Framework एजेन्टलाई यसले र्‍याप गर्छ `A2AExecutor` र यसलाई माउन्ट गर्छ
एउटा A2A HTTP अनुप्रयोगमा। हेर्नुहोस् [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py)। मुख्य जोडाइ:

```python
from agent_framework.a2a import A2AExecutor
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

agent = client.as_agent(name="coding-assistant", instructions="...")

agent_card = AgentCard(
    name="Coding Assistant",
    description="Generates runnable code samples...",
    url="http://localhost:9000/",
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text"],
    default_output_modes=["text"],
    skills=[AgentSkill(id="generate-code", name="Generate code",
                       description="Write a runnable code snippet.", tags=["code"])],
)

request_handler = DefaultRequestHandler(
    agent_executor=A2AExecutor(agent),
    task_store=InMemoryTaskStore(),
)
app = A2AStarletteApplication(agent_card=agent_card, http_handler=request_handler).build()
# served with uvicorn on port 9000
```

ध्यान दिनुहोस्, एजेन्टको कोड **अपरिवर्तित छ** — `A2AExecutor` ले तपाईंको विद्यमान एजेन्टलाई प्रोटोकलअनुकूल बनाउँछ।
Agent Card ले नै यसलाई **खोज्न सकिने** बनाउँछ, कुनै पनि A2A क्लाइन्टका लागि।

---

## ४. टाढाको एजेन्ट प्रयोग गर्ने — `a2a_client.py`

यसको **Consume** पक्ष टाढाको एजेन्टसँग जोडिन्छ **URL मार्फत**, त्यसको Agent Card ल्याउँछ र त्यसलाई
ठ्याक्कै स्थानीय एजेन्ट जस्तै कल गर्छ। हेर्नुहोस् [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

A2A को मुख्य उद्देश्य यही हो: कल गर्ने पक्षका लागि टाढाको एजेन्ट अन्य कुनै पनि
`agent_framework` एजेन्ट जस्तै व्यवहार गर्छ, त्यसैले तपाईं यसलाई कार्यप्रवाहमा राख्न वा यसलाई ह्यान्डअफ गर्न सक्नुहुन्छ — यद्यपि यो चल्छ
फरक प्रक्रियामा, फरक मेसिनमा र फरक टोलीको स्वामित्वमा।

### सुरुदेखि अन्त्यसम्म चलाउनुहोस्

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

तपाईंले कोडिङ सहायकको प्रतिक्रिया A2A प्रोटोकलमार्फत आएको देख्नुहुनेछ। खोल्नुहोस्
`http://localhost:9000/.well-known/agent-card.json` प्रकाशित Agent Card हेर्न ब्राउजरमा।

---

## ५. उद्यमसम्बन्धी पक्षहरू

एजेन्टहरूलाई सञ्जालमा जोडिएका सेवामा परिणत गर्दा कुनै पनि वितरित प्रणालीमा जस्तै सरोकारहरू आउँछन् —
साथै AI-विशिष्ट केही सरोकारहरू पनि:

- **पहिचान र प्रमाणीकरण.** प्रमाणीकरणबिना A2A एजेन्ट कहिल्यै उपलब्ध नगराउनुहोस्। Agent Card मा हुन्छ
  `security` / `security_schemes`, र `A2AAgent` ले एउटा स्वीकार गर्छ `auth_interceptor` ताकि कल गर्नेहरूले
  प्रमाणपत्रहरू संलग्न गरून् (OAuth bearer tokens, API keys)। Entra ID प्रयोग गर्नुहोस् / उत्पादन वातावरणमा सेवाहरूबीचको प्रमाणीकरणका लागि managed identities
  प्रयोग गर्नुहोस्; सेवालाई गेटवे पछाडि राख्नुहोस्।
- **सुशासन.** A2A लाई यससँग संयोजन गर्नुहोस्: [पाठ ६ को Toolbox](../lesson-6-toolbox/README.md): टाढाको
  एजेन्टलाई **A2A टुलका रूपमा** नियन्त्रित टुलबक्सभित्र प्रकाशित गर्न सकिन्छ, ताकि RBAC, प्रमाणपत्र इन्जेक्सन
  र सुरक्षात्मक नीति केन्द्रीय रूपमा लागू होऊन्।
- **अवलोकनीयता.** अनुरोध अब प्रक्रिया सीमाहरू पार गर्छ, त्यसैले कलभरि ट्रेसिङ प्रवाह गर्नुहोस्।
  सक्षम पार्नुहोस् [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) यी **दुवैमा** अर्थात्
  अर्केस्ट्रेटर र प्रत्येक टाढाको एजेन्टमा, ताकि तपाईंले सुरुदेखि अन्त्यसम्मको एउटै ट्रेस पाउनुहोस्।
- **संस्करण व्यवस्थापन.** Agent Card मा एउटा हुन्छ `version`। यसलाई API जस्तै व्यवहार गर्नुहोस्: थप गर्ने परिवर्तनहरू सुरक्षित हुन्छन्;
  सीपको सम्झौता तोड्ने परिवर्तनका लागि नयाँ संस्करण र प्रयोगकर्ताहरूका लागि माइग्रेसन अवधि आवश्यक हुन्छ।
- **विश्वसनीयता.** टाढाका एजेन्टहरू स्वतन्त्र रूपमा असफल हुन्छन्। टाइमआउट सेट गर्नुहोस् (`A2AAgent(timeout=...)`), सम्हाल्नुहोस्
  आंशिक विफलता, र एउटा ढिलो समकक्षले सम्पूर्ण अर्केस्ट्रेसन रोक्न नदिनुहोस्।
- **लागत.** प्रत्येक टाढाको एजेन्ट कल छुट्टै मोडल इनभोकेसन हो। फ्यान-आउटले टोकन खर्च बढाउँछ —
  त्यसका लागि बजेट छुट्याउनुहोस्, र धेरैलाई प्रसारण गर्नुको सट्टा **एउटा** सबैभन्दा उपयुक्त एजेन्टमा राउट गर्नुहोस्।

---

## अभ्यासहरू

1. **दोस्रो सेवा थप्नुहोस्.** प्रतिलिपि बनाउनुहोस् `a2a_server.py` यसलाई उपलब्ध गराउन: **employee-search** एजेन्टलाई पोर्टमा
   9001, आफ्नै Agent Card र सीपहरूसहित। दुवै चलाउनुहोस् र क्लाइन्टबाट प्रत्येकलाई कल गराउनुहोस्।
2. **टाढाका समकक्षहरू अर्केस्ट्रेट गर्नुहोस्.** एउटा सानो बनाउनुहोस् `HandoffBuilder` (वा साधारण राउटर) जसका सहभागीहरूमा
   दुईवटा पर्छन् `A2AAgent`जुन तपाईंका दुई सेवातर्फ निर्देशित छन्। क्वेरीलाई उचित सेवामा राउट गर्नुहोस्।
3. **यसलाई सुरक्षित बनाउनुहोस्.** क्लाइन्टमा एउटा थप्नुहोस् `auth_interceptor` र सर्भरमा bearer token आवश्यक बनाउनुहोस्।
   टोकन नभए के बिग्रन्छ? उत्पादन वातावरणमा टोकन कहाँ राख्नुहुन्छ?
4. **ह्यान्डअफ बनाम A2A.** दुई छोटा अनुच्छेद लेख्नुहोस्: पाठ २ को प्रक्रियाभित्रको
   ह्यान्डअफ कहिले कायम राख्नुहुन्छ र A2A को थप जटिलता कहिले उचित हुन्छ? प्रत्येकको ठोस उदाहरण दिनुहोस्।

---

## स्रोतहरू

- [Agent-to-Agent (A2A) — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [बहु-एजेन्ट अर्केस्ट्रेसन — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [A2A प्रोटोकल विनिर्देश](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service — बहु-एजेन्ट ढाँचाहरू](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**अघिल्लो:** [पाठ ६ — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->