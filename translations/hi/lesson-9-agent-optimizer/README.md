# पाठ 9: Agent Optimizer के साथ अपने एजेंट को बेहतर बनाएँ (पूर्वावलोकन)

में [पाठ 3](../lesson-3-agent-evals/README.md) में आपने एक एजेंट का मूल्यांकन किया था। अब आप Microsoft को उसे
Foundry **आपके लिए बेहतर बनाने देते हैं**. यह **एजेंट ऑप्टिमाइज़र** आपके एजेंट को एक छोटे परीक्षण सेट पर चलाता है,
उत्तर स्कोर करता है, बेहतर कॉन्फ़िगरेशन सुझाता है, उन्हें भी स्कोर करता है और बताता है कि कौन-सा विजेता रहा।
आप विजेता की समीक्षा करते हैं, उसे लागू करते हैं और फिर से डिप्लॉय करते हैं।

> **पूर्वावलोकन.** एजेंट ऑप्टिमाइज़र और `azd ai agent optimize` कमांड **पूर्वावलोकन में हैं**
> (Microsoft Learn ने 10 दिसंबर 2026 को जाँच की)। आपके लिए इसका अर्थ है: कमांड, फ़्लैग और आउटपुट
> रिलीज़ के बीच
> [Microsoft Azure पूर्वावलोकनों के पूरक उपयोग की शर्तें](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> लागू होती हैं, और आपकी सदस्यता को इसके लिए अनुमति प्राप्त करनी पड़ सकती है (Learn में HTTP 400 त्रुटि दर्ज है, जिसमें
> `optimize` का संदेश है: "सदस्यता अनुमति सूची में नहीं है"). अपने टूल के संस्करण निर्धारित रखें और किसी फ़्लैग पर भरोसा करने से पहले
> `azd ai agent optimize --help` दस्तावेज़ फिर से पढ़ें। हर रन **आपके मॉडल और आपके
> एजेंट**, को कॉल करता है, इसलिए शुल्क लगता है।

> **इस रिपॉज़िटरी में क्या सत्यापित किया गया है.** 10 दिसंबर 2026 को लाइव रन में `azd` 1.40.2 और
> `azure.ai.agents` 1.3.1 के साथ: init, deploy, invoke, `optimize` (सीधे फ़्लैग, `gpt-5.1` दोनों
> मॉडल, 2 उम्मीदवार), `status`, `status --candidate`, `list`, `download`, `apply`,
> विजेता को फिर से डिप्लॉय करके invoke करना और क्लीन-अप कमांड (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **लाइव सत्यापित नहीं:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, और `cancel` चल रहे जॉब पर
> (पूरे हो चुके जॉब पर cancel करने से त्रुटि मिलती है). ऑफ़लाइन परीक्षण कमांड, फ़्लैग और नमूना फ़ाइलों की जाँच करते हैं।

## सीखने के उद्देश्य

इस पाठ के अंत तक आप यह कर सकेंगे:

- समझाना कि एजेंट ऑप्टिमाइज़र क्या बदलता है (निर्देश, टूल विवरण, मॉडल) और वह क्या
  कभी नहीं बदलता (आपका कोड, टूल लॉजिक, पैरामीटर प्रकार).
- होस्ट किए गए एजेंट को **ऑप्टिमाइज़र के लिए तैयार** बनाना `load_config()` के साथ `.agent_configs/baseline/` फ़ोल्डर।
- कार्य-स्तर के मानदंड वाला एक छोटा मूल्यांकन डेटासेट लिखना और यह चक्र चलाना: बेसलाइन, डेटासेट,
  मूल्यांकनकर्ता, लक्ष्य, उम्मीदवार, स्थिति, लागू करना या डिप्लॉय करना, डाउनलोड करना, रद्द करना और सूची बनाना।
- परिणाम तालिका पढ़ना और तय करना कि स्कोर में बढ़ोतरी वास्तविक है या नहीं।
- चुनना कि **ऑप्टिमाइज़**, **निर्देशों को स्वयं संपादित** करना है **या पाठ 3 का मूल्यांकन चलाना है**.

---

## पूर्वापेक्षाएँ

1. [पाठ 3](../lesson-3-agent-evals/README.md) (के मूल्यांकन) और
   [पाठ 4](../lesson-4-agentdeployment/README.md) (में आपने स्रोत से होस्ट किया गया एजेंट डिप्लॉय किया था).
2. ऐसा Microsoft Foundry प्रोजेक्ट, जो उस क्षेत्र में हो जहाँ
   [होस्ट किए गए एजेंट उपलब्ध हों](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   होस्ट किए गए एजेंटों का ऑप्टिमाइज़ेशन उन सभी स्थानों पर उपलब्ध है जहाँ होस्ट किए गए एजेंट उपलब्ध हैं, सिवाय Norway East के।
3. भूमिकाएँ: **Foundry User** प्रोजेक्ट पर (डिप्लॉय करने, invoke करने और ऑप्टिमाइज़ेशन चलाने के लिए)प्रोजेक्ट
   बनाने या मॉडल डिप्लॉयमेंट के लिए इससे अधिक की आवश्यकता होती है: (Owner, या Contributor के साथ भूमिका-असाइनमेंट भूमिका).
4. एक **`gpt-5.1` डिप्लॉयमेंट** प्रोजेक्ट में। इस पाठ में इसका उपयोग एजेंट के लिए, *मूल्यांकन मॉडल*
   (उत्तर स्कोर करता है) और *ऑप्टिमाइज़ेशन मॉडल* (उम्मीदवार तैयार करता है). तीनों के लिए `gpt-5.1` का उपयोग करें।
   मॉडल की [सेवानिवृत्ति समय-सारणी](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   देख लें, इससे पहले कि आप किसी मॉडल के आधार पर योजना बनाएँ।
5. टूल: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** और
   **`azure.ai.agents` 1.3.1** एक्सटेंशन (`azd extension install azure.ai.agents`), Python 3.12+।
6. **लागत.** 8 कार्यों, 1 मूल्यांकनकर्ता और 2 उम्मीदवारों वाला एक रन एजेंट का मूल्यांकन
   (1 बेसलाइन + 2 उम्मीदवारों) x 8 पंक्तियों पर करता है, और निर्णायक हर उत्तर को स्कोर करता है। Learn का अनुमान सूत्र
   यहाँ है: [एजेंट ऑप्टिमाइज़र की लागत और टोकन उपयोग](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   अनुमान और पोर्टल में दिखाई गई राशि—इनमें से कोई भी खर्च की सीमा नहीं है। बनाई गई चीज़ें हटाएँ (देखें
   [साफ़-सफ़ाई](#clean-up)).

> **पहले सुरक्षा.** रन के दौरान ऑप्टिमाइज़र **वास्तव में आपके एजेंट के टूल कॉल करता है**, एजेंट की
> अनुमतियों के साथ। ऐसे एजेंट को कभी ऑप्टिमाइज़ न करें जिसके टूल किसी
> वास्तविक सिस्टम में लिखते, संदेश भेजते या मिटाते हों। इस पाठ के टूल केवल काल्पनिक, मेमोरी में रखे डेटा को पढ़ते हैं।

---

## 1. ऑप्टिमाइज़र क्या करता है (और क्या नहीं करता)

आप ऑप्टिमाइज़र को देते हैं **बेसलाइन** (वह कॉन्फ़िगरेशन जिसे आपका एजेंट आज लोड करता है), एक **डेटासेट**
(जाँचों वाले कार्य), **मूल्यांकनकर्ता** (स्कोर करने का तरीका) और एक **लक्ष्य**. फिर यह चक्र चलाता है:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| यह बदलता है | यह नहीं बदलता |
| --- | --- |
| **निर्देश** (`instructions.md`) | आपका Python कोड, फ़्रेमवर्क या होस्टिंग अडैप्टर |
| **टूल विवरण** और पैरामीटर विवरण (`tools.json`) | टूल लॉजिक, पैरामीटर प्रकार, डिफ़ॉल्ट और आवश्यक फ़ील्ड |
| **स्किल्स** (एक `skills/` फ़ोल्डर, केवल होस्ट किए गए एजेंटों के लिए; इस पाठ में उपयोग नहीं होता) | आपका डेटा, ज्ञान स्रोत या इन्फ़्रास्ट्रक्चर |
| **मॉडल** (केवल तभी, जब आप उसे खोजने के लिए अन्य डिप्लॉयमेंट दें `--target-model`) | डेटासेट और मूल्यांकनकर्ता |

आपका एजेंट इन्हें कॉल करता है `load_config()` स्टार्टअप के समय। कोई रन सक्रिय न होने पर यह बेसलाइन लौटाता है; किसी
रन के दौरान सेवा *उसी कोड* को उम्मीदवार पर चलाती है, इसलिए उम्मीदवार आज़माने के लिए आपको कोड में बदलाव नहीं करना पड़ता।

### किस प्रकार का एजेंट?

Learn का अवलोकन कहता है कि **प्रॉम्प्ट एजेंट** Foundry पोर्टल से ऑप्टिमाइज़ किए जाते हैं (के **Optimize**
टैब से) और **होस्ट किए गए एजेंट** Azure Developer CLI से। यह पाठ CLI का उपयोग करता है, इसलिए लक्ष्य है
एक छोटा **होस्ट किया गया एजेंट**. प्रॉम्प्ट एजेंटों को कोड में कोई बदलाव नहीं चाहिए और सबमिट करने से पहले पोर्टल लागत का अनुमान दिखाता है
इसलिए बाद में किसी प्रॉम्प्ट एजेंट के लिए पोर्टल आज़माना अच्छा विकल्प है
([त्वरित प्रारंभ: प्रॉम्प्ट एजेंट को ऑप्टिमाइज़ करें](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### ऑप्टिमाइज़ करें, हाथ से संपादित करें या मूल्यांकन करें?

| स्थिति | उपयोग करें |
| --- | --- |
| आपको अभी नहीं पता कि एजेंट अच्छा है या नहीं | पहले [पाठ 3 का](../lesson-3-agent-evals/README.md) मूल्यांकन करें। भरोसेमंद बेसलाइन के बिना ऑप्टिमाइज़ करने से पैसे बर्बाद होते हैं। |
| एक स्पष्ट बग (गलत लहजा, कोई नियम छूटना) | निर्देशों को स्वयं संपादित करें। यह तेज़ और मुफ़्त है। |
| कई कार्यों में छोटी-छोटी कमियाँ हैं, या आप निष्पक्ष रूप से कई पुनर्लेखन और मॉडल आज़माना चाहते हैं | ऑप्टिमाइज़र: यह हर उम्मीदवार को उसी डेटासेट पर परखता है। |
| कमज़ोरी टूल कोड, डेटा या पुनर्प्राप्ति में है | कोड या डेटा ठीक करें। ऑप्टिमाइज़र केवल वही बदलता है जिसे मॉडल पढ़ता है। |
| एजेंट का स्कोर पहले से ही शीर्ष के करीब है | लाभ की गुंजाइश नहीं: Learn, 0.03 से कम लाभ को "शोर" मानता है। |

---

## 2. नमूना: जान-बूझकर कमज़ोर बनाया गया ऑनबोर्डिंग एजेंट

`onboarding-agent/` एक काल्पनिक कंपनी के लिए बनाया गया छोटा होस्ट किया गया एजेंट है (Contoso)। इसमें तीन
केवल-पढ़ने वाले टूल (सहकर्मियों को ढूँढ़ना, सीखने का मार्ग ढूँढ़ना, चेकलिस्ट प्राप्त करना)हैं। इसकी बेसलाइन कमज़ोर है
ताकि ऑप्टिमाइज़र के पास सुधारने के लिए कुछ हो:

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` पूरा इंटिग्रेशन यही है:

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

क्योंकि बेसलाइन निर्देश कहते हैं "दस शब्द या उससे कम", एजेंट चेकलिस्ट सूचीबद्ध नहीं कर सकता या
काम करने वाला कोड नहीं लौटा सकता, इसलिए हर कार्य के मानदंडों के अनुसार इसकी `ground_truth` पूर्णता कम है। ऑप्टिमाइज़र इसी अंतर को पाटता है।

### डेटासेट

डेटासेट **JSONL**: होता है: हर पंक्ति में एक कार्य और एक विशिष्ट `name`होता है, एक `query`और वैकल्पिक कार्य-स्तर के
`criteria` (प्रत्येक एक `name` के साथ-साथ एक विशिष्ट, जाँचने योग्य `instruction`)। आपके चुने गए मूल्यांकनकर्ता हर
कार्य पर चलते हैं; मानदंड प्रति-कार्य जाँचें जोड़ते हैं।

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

सीखते समय इसे 3 से 10 कार्यों तक रखें। किनारी मामलों को शामिल करें (अज्ञात विषय, दायरे से बाहर का
अनुरोध)क्योंकि कमज़ोर निर्देश अक्सर ऐसी ही स्थितियों में विफल होते हैं।

---

## 3. करके देखें

सब कुछ यहाँ से चलाएँ: `lesson-9-agent-optimizer`. एक **नया, अद्वितीय एजेंट नाम**. Foundry एजेंट
प्रोजेक्ट के भीतर नाम से अद्वितीय होते हैं, इसलिए किसी नाम का फिर से उपयोग करने पर उस एजेंट का नया संस्करण बनता है।

### चरण 1. azd प्रोजेक्ट बनाएँ और बेसलाइन डिप्लॉय करें

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*देखा गया परिणाम: बेसलाइन संक्षिप्त उत्तर देता है, दस शब्द या उससे कम में.*

> अगर `init` कहता है कि आप साइन इन नहीं हैं या GitHub से टेम्पलेट क्लोन करने की कोशिश करता है, तो इसे
> किसी git रिपॉज़िटरी के भीतर (इस पाठ्यक्रम की अपनी क्लोन की गई कॉपी में) चलाकर फिर से कोशिश करें; `--debug` से हमारे यहाँ यह सफल हुआ
> जबकि साधारण कॉल सफल नहीं हुई। यह हमारे परिवेश में साइन-इन की अस्थिरता थी, न कि दस्तावेज़ित व्यवहार।

### चरण 2. ऑप्टिमाइज़र चलाएँ

सबसे सरल रूप में डेटासेट और मूल्यांकनकर्ता सीधे दिए जाते हैं। `builtin.task_adherence` यह निर्णय करता है
कि एजेंट ने अनुरोध के अनुसार काम किया या नहीं; `builtin.response_completeness` हर उत्तर की तुलना
पंक्ति के `ground_truth`से करता है, जिससे बहुत संक्षिप्त बेसलाइन की कमी सामने आती है।

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| फ़्लैग | अर्थ |
| --- | --- |
| `--dataset` | स्थानीय JSONL फ़ाइल, या पंजीकृत डेटासेट जैसे `name:version`. |
| `--evaluator` | अंतर्निर्मित या कस्टम मूल्यांकनकर्ता। और जोड़ने के लिए फ़्लैग दोहराएँ। |
| `--eval-model` | वह मॉडल जो **स्कोर** उत्तर देता है। |
| `--optimize-model` | वह मॉडल जो **तैयार करता है** उम्मीदवार (`gpt-5.1` इस पाठ्यक्रम में)आवश्यक। |
| `--goal` | `improve_quality` (डिफ़ॉल्ट) या `reduce_cost`. |
| `--max-candidates` | बनाए जाने वाले उम्मीदवारों की संख्या। Learn के अनुसार: 2 उम्मीदवारों में लगभग 5 से 10 मिनट लगते हैं; डिफ़ॉल्ट 5 है। |
| `--target-model` | सेविंग मॉडल के रूप में खोजने के लिए अन्य डिप्लॉयमेंट। इसे `--goal reduce_cost`के साथ उपयोग करें। एजेंट के मौजूदा मॉडल के समान मॉडल हटा दिया जाता है। |
| `--no-wait` | सबमिट करें और प्रतीक्षा करने के बजाय ऑपरेशन ID लौटाएँ। |

> `azd` 1.40.2 में `azure.ai.agents` 1.3.1 **लेगसी एजेंट को अस्वीकार करता है `eval.yaml`**. यदि आपके
> पुराने नोट में इसका उल्लेख है, तो मूल्यांकन बनाएँ और `azd ai eval init` (देखें
> [मूल्यांकन डेटासेट और मूल्यांकनकर्ता बनाएँ](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> और पास करें `--eval <name>`, या ऑप्टिमाइज़ेशन अनुरोध फ़ाइल के साथ `--config` का उपयोग करें।

### चरण 3. रन पर नज़र रखें

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

8 कार्यों पर 2 उम्मीदवारों वाले रन में लगभग 8 से 16 मिनट लगते हैं। कोई उम्मीदवार `-`
दिखा सकता है, यदि खोज सत्यापन पूरा होने से पहले रुक जाए; फिर भी रन सफल होता है।

### चरण 4. किसी उम्मीदवार की समीक्षा करें

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### चरण 5. विजेता लागू करें, बदलावों की समीक्षा करें और फिर से डिप्लॉय करें

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` उम्मीदवार को लिखता है `.agent_configs/<candidate-id>/` में और `azd deploy` उसे डिप्लॉय करता है।
`azd ai agent optimize deploy --candidate <candidate-id>` संस्करण सीधे
API के ज़रिए बनाता है, आपकी फ़ाइलों को छुए बिना। Learn सुझाव देता है कि `apply` फिर `deploy` का उपयोग करें—त्वरित
परीक्षण से आगे के सभी कामों के लिए, क्योंकि तब बदलाव की समीक्षा की जा सकती है और उसे स्रोत नियंत्रण में रखा जा सकता है।

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### चरण 6. बेसलाइन और ऑप्टिमाइज़ किए गए संस्करण की तुलना करें

वही प्रश्न फिर से पूछें और चरण 1 के परिणाम से तुलना करें।

### चरण 7. रन प्रबंधित करें

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` तभी काम करता है जब कोई जॉब कतार में हो या चल रहा हो। `download` किसी फ़ाइल को प्राप्त करता है, जिसे उम्मीदवार
घोषित करता है (उदाहरण के लिए, ट्रेस-विश्लेषण रिपोर्ट); पथ यहाँ से प्राप्त करें:
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. परिणाम पढ़ें

सत्यापन के दौरान वास्तविक रन (8 कार्य, 2 मूल्यांकनकर्ता, `--max-candidates 2`, लगभग 16 मिनट):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

इसे पढ़ने का तरीका:

- स्कोर 0.0 से 1.0 तक का एक संयुक्त स्कोर है। Learn 0.03 से कम के लाभ को शोर मानता है। यह लाभ
  (+0.28) बड़ा है, लेकिन यह **8 कार्यों**, पर मिला है, इसलिए इसे संकेत मानें, प्रमाण नहीं।
- **प्रति कार्य लागत** महत्त्वपूर्ण है। विजेता की प्रति कार्य लागत बेसलाइन से लगभग 2.7 गुना अधिक है।
- **डिप्लॉय करने से पहले diff की समीक्षा करें.** विजेता के निर्देश एक पंक्ति से बढ़कर लगभग 66 पंक्तियों के हो गए
  और इसमें डेटासेट से लिए गए नाम और उत्तर उद्धृत थे। यह है **अपने टेस्ट सेट पर ओवरफिटिंग**.
  लागू किए गए एजेंट को उन कार्यों पर फिर से जाँचें जिन्हें ऑप्टिमाइज़र ने नहीं देखा (किसी अलग रखी गई फ़ाइल पर, या Lesson 3 के
  मूल्यांकन) उसे रिलीज़ करने से पहले।
- अगर हर उम्मीदवार का स्कोर बेसलाइन से कम हो, तो डिप्लॉय न करें। यह एक वैध परिणाम है।
- जब बेसलाइन का स्कोर पहले से 1.0 हो, तो काम जल्दी ही रुक जाता है ("सभी उम्मीदवार पहले से ही हासिल कर चुके हैं
  पूर्ण स्कोर"). दो सत्यापन रन में यह देखा गया: ऐसी बेसलाइन जो पहले से ही जज की शर्तें पूरी करती है
  ऑप्टिमाइज़र को सुधारने के लिए कुछ नहीं देती, इसलिए डेटासेट को कठिन बनाएँ या ऑप्टिमाइज़ करना छोड़ दें।

सत्यापन से मिले व्यावहारिक निष्कर्ष:

- `builtin.task_adherence` अकेले ने संक्षिप्त बेसलाइन को 1.0 स्कोर दिया, क्योंकि एजेंट ने अपने
  में दिए निर्देशों का पालन किया था। जोड़ने से `builtin.response_completeness` के साथ एक `ground_truth` प्रति पंक्ति ने कमज़ोरी उजागर की। ऐसे मूल्यांकनकर्ता चुनें जो उस चीज़ को मापें जिसे आप बेहतर बनाना चाहते हैं।
  डाउनलोड किए गए प्रति-कार्य परिणामों में जज के तर्कों ने कार्य-स्तर के
- का उल्लेख नहीं किया, इसलिए केवल उन पर निर्भर न रहें; इस्तेमाल करें
  `criteria`और मूल्यांकनकर्ताओं का। `ground_truth` एक रन में केवल-टूल वाले उम्मीदवार का स्कोर बेसलाइन से कम था। उम्मीदवारों का प्रदर्शन खराब भी हो सकता है।
- उम्मीदवार एक रन में बेसलाइन से कम स्कोर पर रहा। उम्मीदवारों का प्रदर्शन खराब भी हो सकता है।
- `apply` लिखता है `.agent_configs/<candidate>/`, एक `baseline_opt_<job>` बैकअप फ़ोल्डर, और सेट करता है
  `OPTIMIZATION_CANDIDATE_ID` सेवा के अंतर्गत `env` में `azure.yaml`, जिससे
  `load_config()` ऑप्टिमाइज़र उम्मीदवार चुनता है `azd deploy <service-name>`.
- CLI फिर से लिखता है `metadata.yaml` कुंजी का उपयोग करके `tool_file` (एकवचन).
- `azd ai agent init` ने आपके प्रोजेक्ट का endpoint इसमें लिखा `azure.yaml`; इस फ़ाइल को सोर्स कंट्रोल से बाहर रखें।

---

## साफ़-सफ़ाई

ऑप्टिमाइज़र रन आपके प्रोजेक्ट में संसाधन छोड़ जाते हैं। काम पूरा होने पर उन्हें मिटा दें:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

इसे azd प्रोजेक्ट फ़ोल्डर से चलाएँ। `<service-name>` कुंजी है, जो इसके अंतर्गत है `services:` में `azure.yaml`,
जो डिप्लॉय किए गए एजेंट के नाम से अलग हो सकता है `name:`. azd ऐसे एजेंट नाम को अस्वीकार करता है जो साथ ही
सेवा का नाम न हो। इसे बनाए रखें `--force` एजेंट को एक बार चलाने के बाद: इसके बिना सेवा जवाब दे सकती है
HTTP 409 के साथ, क्योंकि सेशन मिटाने से रोकते हैं।

बनाई गई एकमात्र चीज़ एजेंट नहीं है। हर जॉब एक **मूल्यांकन**
(`agent_optimization_eval_...`)भी पंजीकृत करता है, एक `opt-inline-...` **डेटासेट**, और एक `eval-data-<timestamp>`
हर मूल्यांकन रन के लिए डेटासेट। इस पाठ के सत्यापन में, तीन जॉब से 3 मूल्यांकन और
43 डेटासेट (40 मूल्यांकन रन)छूटे। मूल्यांकन कमांड `azure.ai.evaluations`
एक्सटेंशन से आते हैं और डेटासेट कमांड अलग `azure.ai.dataset` एक्सटेंशन से। दोनों
**बीटा**, हैं और `microsoft.foundry` पैकेज में इनमें से कोई भी शामिल नहीं है। इन्हें इंस्टॉल करें, फिर azd प्रोजेक्ट फ़ोल्डर से
बची हुई चीज़ें मिटाएँ:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

मूल्यांकन मिटाने से उसके रन हट जाते हैं, लेकिन डेटासेट नहीं, इसलिए दोनों हटाएँ। `eval-data-`
उपसर्ग का उपयोग उन डेटासेट के लिए भी होता है जिन्हें अन्य `azd ai eval` वर्कफ़्लो पीछे छोड़ देते हैं, उदाहरण के लिए
[Lesson 13](../lesson-13-agent-cicd/README.md)में, इसलिए उपसर्ग के आधार पर मिटाने से पहले डेटासेट खोलें और उसकी पंक्तियाँ तथा निर्माण
समय जाँचें। 1.3.1 में कोई `optimize delete` कमांड नहीं है, इसलिए जॉब
`optimize list` इतिहास में बने रहते हैं।

---

## समस्या निवारण

| लक्षण | संभावित कारण | समाधान |
| --- | --- | --- |
| `optimize` HTTP 400 देता है | सब्सक्रिप्शन को प्रीव्यू के लिए अनुमति नहीं है | पहुँच के लिए अपने Microsoft संपर्क से अनुरोध करें (Learn). |
| `legacy optimization/eval configuration is not supported` | एक पुराना एजेंट `eval.yaml` या ऐसी `--config` फ़ाइल जिसमें शीर्ष-स्तर की `agent` कुंजी हो | फ़्लैग इस्तेमाल करें, `--eval`या मौजूदा ऑप्टिमाइज़ेशन अनुरोध फ़ाइल का उपयोग करें। |
| `a dataset is required` / `at least one evaluator is required` | अनुपस्थित `--dataset` या `--evaluator` | दोनों पास करें। |
| `optimization_model ... required` | नहीं `--optimize-model` | डिप्लॉय किया हुआ `gpt-5.1` मॉडल पास करें। |
| स्टार्ट-अप पर कोई कॉन्फ़िगरेशन नहीं मिला | `.agent_configs/baseline` डिप्लॉय नहीं किया गया है | फ़ोल्डर को इसके पास रखें `main.py` और इससे बाहर रखें `.agentignore`. |
| जॉब अटका हुआ है | सेवा संबंधी समस्या | `azd ai agent optimize cancel <operation-id>` और फिर से प्रयास करें। |
| HTTP 429 | साझा मॉडल कोटा | प्रतीक्षा करें और फिर से प्रयास करें; कम पंक्तियाँ और उम्मीदवार इस्तेमाल करें। |

---

## स्रोत

- [एजेंट ऑप्टिमाइज़र क्या है?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [अपने एजेंट को ऑप्टिमाइज़र के लिए तैयार करें](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [एजेंट के निर्देश, कौशल, टूल और मॉडल ऑप्टिमाइज़ करें](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [मूल्यांकन डेटासेट और मूल्यांकनकर्ता बनाएँ](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [एजेंट ऑप्टिमाइज़र की लागत और टोकन उपयोग](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [त्वरित शुरुआत: होस्ट किए गए एजेंट को ऑप्टिमाइज़ करें](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## अगले चरण

- वापस जाएँ [पाठ 3: एजेंट मूल्यांकन](../lesson-3-agent-evals/README.md) बेहतर मूल्यांकनकर्ता बनाने के लिए।
- आगे बढ़ें [पाठ 12: प्रोडक्शन मॉनिटरिंग](../lesson-12-production-monitoring/README.md) प्रोडक्शन में ऑप्टिमाइज़ किए गए एजेंट पर नज़र रखने के लिए।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->