# धडा 9: Agent Optimizer वापरून तुमचा एजंट अधिक कार्यक्षम करा (पूर्वावलोकन)

मध्ये [धडा 3](../lesson-3-agent-evals/README.md) तुम्ही एजंटचे मोजमाप केले. आता Microsoft Foundry ला
Foundry **ते तुमच्यासाठी सुधारू द्या**. हा **एजंट ऑप्टिमायझर** तुमचा एजंट एका छोट्या चाचणी संचावर चालवतो,
उत्तरांना गुण देतो, अधिक चांगल्या कॉन्फिगरेशन सुचवतो, त्यांनाही गुण देतो आणि कोणते जिंकले ते सांगतो.
तुम्ही विजेत्याचे पुनरावलोकन करून ते लागू करता आणि पुन्हा तैनात करता.

> **पूर्वावलोकन.** एजंट ऑप्टिमायझर आणि `azd ai agent optimize` कमांड **पूर्वावलोकनात आहेत**
> (Microsoft Learn ने 10 डिसेंबर 2026 रोजी तपासले). तुमच्यासाठी याचा अर्थ असा की: कमांड, फ्लॅग आणि आउटपुट
> रिलीजदरम्यान बदलू शकतात;
> [Microsoft Azure पूर्वावलोकनांसाठी पूरक वापराच्या अटी](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> लागू होतात आणि तुमच्या सदस्यत्वाला त्यासाठी परवानगी द्यावी लागू शकते (Learn मध्ये HTTP 400 ची नोंद आहे
> `optimize` याचा अर्थ “सदस्यत्व अनुमत यादीत नाही” असा आहे). कोणत्याही फ्लॅगवर अवलंबून राहण्यापूर्वी टूलच्या आवृत्त्या निश्चित करा आणि
> `azd ai agent optimize --help` पुन्हा वाचा. प्रत्येक रन **तुमचे मॉडेल आणि तुमचा
> एजंट**, वापरतो, त्यामुळे शुल्क आकारले जाते.

> **या रेपॉझिटरीमध्ये काय पडताळले आहे.** 10 डिसेंबर 2026 रोजी प्रत्यक्ष रनमध्ये `azd` 1.40.2 आणि
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (थेट फ्लॅग `gpt-5.1` दोन्ही
> मॉडेलसाठी, 2 उमेदवार), `status`, `status --candidate`, `list`, `download`, `apply`, एक
> विजेत्याला पुन्हा तैनात करणे आणि invoke करणे, तसेच साफसफाईच्या कमांड (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **प्रत्यक्ष रनमध्ये पडताळलेले नाही:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`आणि `cancel` सुरू असलेल्या जॉबवर
> (पूर्ण झालेल्या जॉबवर cancel केल्यास त्रुटी मिळते). ऑफलाइन चाचण्या कमांड, फ्लॅग आणि नमुना फाइल्स तपासतात.

## अध्ययनाची उद्दिष्टे

हा धडा पूर्ण झाल्यावर तुम्ही हे करू शकाल:

- एजंट ऑप्टिमायझर काय बदलतो हे स्पष्ट करणे (सूचना, टूलची वर्णने, मॉडेल) आणि ते काय
  कधीही बदलत नाही (तुमचा कोड, टूल लॉजिक, पॅरामीटरचे प्रकार).
- होस्ट केलेला एजंट **ऑप्टिमायझरसाठी तयार** करणे `load_config()` आणि एक `.agent_configs/baseline/` फोल्डर.
- कार्य-स्तरीय निकषांसह छोटा मूल्यमापन डेटासेट लिहिणे आणि हा क्रम चालवणे: बेसलाइन, डेटासेट,
  मूल्यमापक, उद्दिष्ट, उमेदवार, स्थिती, लागू करणे किंवा तैनात करणे, डाउनलोड, रद्द करणे आणि यादी पाहणे.
- निकालांचा तक्ता वाचून गुणांमधील वाढ खरी आहे का ते ठरवणे.
- यांपैकी निवड करणे: **ऑप्टिमायझेशन**, **सूचना स्वतः संपादित करणे** आणि **धडा 3 चे मूल्यमापन चालवणे**.

---

## पूर्वतयारी

1. [धडा 3](../lesson-3-agent-evals/README.md) (मूल्यमापन) आणि
   [धडा 4](../lesson-4-agentdeployment/README.md) (तुम्ही स्रोत कोडमधून होस्ट केलेला एजंट तैनात केला).
2. ज्या प्रदेशात
   [होस्ट केलेले एजंट उपलब्ध आहेत असा Microsoft Foundry प्रकल्प](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   नॉर्वे ईस्ट वगळता, होस्ट केलेले एजंट उपलब्ध असलेल्या सर्व ठिकाणी होस्टेड-एजंट ऑप्टिमायझेशन उपलब्ध आहे.
3. भूमिका: **Foundry User** प्रकल्पावर (तैनात करणे, invoke करणे आणि ऑप्टिमायझेशन चालवणे यासाठी). एखादा
   प्रकल्प किंवा मॉडेल डिप्लॉयमेंट तयार करण्यासाठी आणखी (Owner, किंवा भूमिका-असाइनमेंट भूमिका असलेली Contributor भूमिका).
4. एक **`gpt-5.1` डिप्लॉयमेंट** प्रकल्पात आवश्यक आहे. या धड्यात एजंटसाठी त्याचा वापर केला आहे; *मूल्यमापन मॉडेल*
   (उत्तरांना गुण देते) आणि *ऑप्टिमायझेशन मॉडेल* (उमेदवार लिहिते). तिन्हींसाठी `gpt-5.1` वापरा.
   मॉडेलचे [निवृत्तीचे वेळापत्रक](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   मॉडेलवर अवलंबून राहून योजना करण्यापूर्वी तपासा.
5. टूल्स: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** आणि
   **`azure.ai.agents` 1.3.1** एक्स्टेन्शन (`azd extension install azure.ai.agents`), Python 3.12+.
6. **खर्च.** 8 कामे, 1 मूल्यमापक आणि 2 उमेदवार असलेल्या एका रनमध्ये एजंटचे मूल्यमापन
   (1 बेसलाइन + 2 उमेदवार) x 8 पंक्तींवर केले जाते आणि परीक्षक प्रत्येक उत्तराला गुण देतो. Learn चे अंदाजाचे सूत्र
   येथे आहे: [एजंट ऑप्टिमायझरचा खर्च आणि टोकन वापर](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   अंदाज किंवा पोर्टलवरील आकडा ही खर्चाची मर्यादा नाही. तुम्ही तयार केलेल्या गोष्टी हटवा (पहा
   [साफसफाई](#clean-up)).

> **सुरक्षिततेला प्रथम प्राधान्य.** रनदरम्यान ऑप्टिमायझर **तुमच्या एजंटची टूल्स प्रत्यक्ष वापरतो**, आणि
> एजंटच्या परवानग्या वापरतो. प्रत्यक्ष प्रणालीमध्ये काहीही लिहिणाऱ्या, पाठवणाऱ्या किंवा हटवणाऱ्या टूल्स असलेल्या एजंटचे ऑप्टिमायझेशन कधीही करू नका.
> या धड्यातील टूल्स फक्त काल्पनिक, मेमरीतील डेटा वाचतात.

---

## 1. ऑप्टिमायझर काय करतो (आणि काय करत नाही)

तुम्ही ऑप्टिमायझरला देता **बेसलाइन** (तुमचा एजंट आज लोड करत असलेले कॉन्फिगरेशन), एक **डेटासेट**
(तपासण्यांसह कामे), **मूल्यमापक** (गुण कसे द्यायचे) आणि एक **उद्दिष्ट**. त्यानंतर तो पुनरावृत्ती करतो:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| तो बदलतो | तो बदलत नाही |
| --- | --- |
| **सूचना** (`instructions.md`) | तुमचा Python कोड, फ्रेमवर्क किंवा होस्टिंग अडॅप्टर |
| **टूलची वर्णने** आणि पॅरामीटरची वर्णने (`tools.json`) | टूल लॉजिक, पॅरामीटरचे प्रकार, डीफॉल्ट आणि आवश्यक फील्ड |
| **स्किल्स** (एक `skills/` फोल्डर; फक्त होस्ट केलेल्या एजंटसाठी, या धड्यात वापरलेले नाही) | तुमचा डेटा, ज्ञान स्रोत किंवा इन्फ्रास्ट्रक्चर |
| **मॉडेल** (फक्त शोधण्यासाठी तुम्ही त्याला इतर डिप्लॉयमेंट दिल्यास `--target-model`) | डेटासेट आणि मूल्यमापक |

तुमचा एजंट वापरतो `load_config()` स्टार्ट-अपच्या वेळी. कोणताही रन सक्रिय नसताना ते बेसलाइन परत करते; रन सुरू असताना सेवा
त्याच *कोडला* उमेदवाराकडे निर्देशित करते, त्यामुळे उमेदवार वापरून पाहण्यासाठी तुम्हाला कोड कधीही संपादित करावा लागत नाही.

### कोणत्या प्रकारचा एजंट?

Learn च्या आढाव्यानुसार **प्रॉम्प्ट एजंटचे** ऑप्टिमायझेशन Foundry पोर्टलमधून केले जाते (आणि **Optimize**
टॅबमधून) तर **होस्ट केलेल्या एजंटचे** ऑप्टिमायझेशन Azure Developer CLI मधून केले जाते. हा धडा CLI वापरतो, त्यामुळे लक्ष्य आहे
एक छोटा **होस्ट केलेला एजंट**. प्रॉम्प्ट एजंटमध्ये कोड बदलण्याची गरज नसते आणि सबमिट करण्यापूर्वी पोर्टल खर्चाचा अंदाज दाखवते
म्हणून नंतर प्रॉम्प्ट एजंटसाठी पोर्टल वापरून पाहणे योग्य ठरेल
([जलद प्रारंभ: प्रॉम्प्ट एजंट ऑप्टिमाइझ करा](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### ऑप्टिमाइझ करायचे, स्वतः संपादित करायचे की मूल्यमापन करायचे?

| परिस्थिती | वापरा |
| --- | --- |
| एजंट चांगला आहे की नाही हे अजून माहीत नाही | आधी [धडा 3 चे](../lesson-3-agent-evals/README.md) मूल्यमापन करा. विश्वासार्ह बेसलाइनशिवाय ऑप्टिमाइझ करणे म्हणजे पैसे वाया घालवणे. |
| एक स्पष्ट त्रुटी (चुकीचा सूर, एखादा नियम नसणे) | सूचना स्वतः संपादित करा. हे जलद आणि मोफत आहे. |
| अनेक कामांमध्ये अनेक लहान कमतरता आहेत, किंवा अनेक पुनर्लेखने आणि मॉडेल्सची योग्य तुलना करून पाहायची आहे | ऑप्टिमायझर: तो प्रत्येक उमेदवाराची त्याच डेटासेटवर चाचणी करतो. |
| कमतरता टूल कोड, डेटा किंवा पुनर्प्राप्तीमध्ये आहे | कोड किंवा डेटा दुरुस्त करा. ऑप्टिमायझर फक्त मॉडेल काय वाचते ते बदलतो. |
| एजंटला आधीच जवळपास सर्वोच्च गुण मिळत आहेत | फायदा होण्यासारखे काही नाही: Learn 0.03 पेक्षा कमी वाढीला “नॉइज” म्हणते. |

---

## 2. नमुना: जाणूनबुजून कमकुवत ठेवलेला ऑनबोर्डिंग एजंट

`onboarding-agent/` हा काल्पनिक कंपनीसाठीचा एक छोटा होस्ट केलेला एजंट आहे (Contoso). त्यात तीन
फक्त-वाचन टूल्स (सहकारी शोधणे, शिक्षणाचा मार्ग शोधणे, तपासणीसूची मिळवणे)आहेत. त्याची बेसलाइन यात कमकुवत आहे
हेतू, त्यामुळे ऑप्टिमायझरकडे दुरुस्त करण्यासाठी काहीतरी आहे:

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

`main.py` हे संपूर्ण इंटिग्रेशन आहे:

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

बेसलाइन सूचनांमध्ये “दहा किंवा त्यापेक्षा कमी शब्द” असे म्हटले असल्यामुळे एजंट तपासणीसूची देऊ शकत नाही किंवा
कार्यरत कोड परत करू शकत नाही; त्यामुळे प्रत्येक कामाच्या `ground_truth` निकषांनुसार पूर्णता कमी आहे. ऑप्टिमायझर हीच तफावत भरून काढतो.

### डेटासेट

डेटासेट म्हणजे **JSONL**: प्रत्येक ओळीत एक काम, एक अद्वितीय `name`, एक `query`, आणि ऐच्छिक कार्य-स्तरीय
`criteria` (प्रत्येक एक `name` आणि विशिष्ट, चाचणी करता येण्याजोगा `instruction`). तुम्ही निवडलेले मूल्यमापक प्रत्येक
कामावर चालतात; निकष प्रत्येक कामासाठी तपासण्या जोडतात.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

शिकत असताना 3 ते 10 कामांपर्यंत मर्यादित ठेवा. काठावरच्या परिस्थिती समाविष्ट करा (अज्ञात विषय, व्याप्तीबाहेरील
विनंती), कारण कमकुवत सूचना अशा ठिकाणी अपयशी ठरतात.

---

## 3. प्रत्यक्ष सराव

सर्व काही येथून चालवा `lesson-9-agent-optimizer`. एक **नवीन, अद्वितीय एजंट नाव**. Foundry एजंट
प्रकल्पामध्ये नावानुसार अद्वितीय असतात, त्यामुळे तेच नाव पुन्हा वापरल्यास त्या एजंटची नवीन आवृत्ती तयार होते.

### पायरी 1. azd प्रकल्प तयार करा आणि बेसलाइन तैनात करा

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

*प्रत्यक्ष निरीक्षण: बेसलाइन संक्षिप्त उत्तर देते, दहा किंवा त्यापेक्षा कमी शब्दांत.*

> जर `init` तुम्ही लॉग इन केलेले नसल्याचे सांगत असेल किंवा GitHub वरून टेम्पलेट क्लोन करण्याचा प्रयत्न करत असेल, तर ते चालवा
> git रेपॉझिटरीमध्ये (या अभ्यासक्रमाच्या तुमच्या क्लोनमध्ये) आणि पुन्हा प्रयत्न करा; `--debug` वापरल्यावर आमच्यासाठी ते यशस्वी झाले, जेव्हा
> साधा कॉल यशस्वी झाला नाही. हे आमच्या वातावरणातील अस्थिर साइन-इन होते; दस्तऐवजीकृत वर्तन नव्हते.

### पायरी 2. ऑप्टिमायझर चालवा

सर्वात सोप्या पद्धतीत डेटासेट आणि मूल्यमापक थेट दिले जातात. `builtin.task_adherence` परीक्षक ठरवतो
एजंटने विचारल्याप्रमाणे केले का; `builtin.response_completeness` प्रत्येक उत्तराची तुलना
पंक्तीतील `ground_truth`निकषांशी करतो; यामुळे बेसलाइनमधील अतिसंक्षिप्तपणा उघड होतो.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| फ्लॅग | अर्थ |
| --- | --- |
| `--dataset` | स्थानिक JSONL फाइल किंवा नोंदणीकृत डेटासेट, जसे `name:version`. |
| `--evaluator` | अंतर्निर्मित किंवा सानुकूल मूल्यमापक. आणखी जोडण्यासाठी हा फ्लॅग पुन्हा द्या. |
| `--eval-model` | उत्तरांना गुण **देणारे** मॉडेल. |
| `--optimize-model` | उमेदवार **लिहिणारे** मॉडेल (`gpt-5.1` या अभ्यासक्रमात). आवश्यक. |
| `--goal` | `improve_quality` (डीफॉल्ट) किंवा `reduce_cost`. |
| `--max-candidates` | तयार करायच्या उमेदवारांची संख्या. Learn नुसार: 2 उमेदवारांना सुमारे 5 ते 10 मिनिटे लागतात; डीफॉल्ट 5 आहे. |
| `--target-model` | सर्व्हिंग मॉडेल म्हणून शोधण्यासाठी इतर डिप्लॉयमेंट. याचा वापर `--goal reduce_cost`सोबत करा. एजंटच्या सध्याच्या मॉडेलसारखेच असलेले मॉडेल काढून टाकले जाते. |
| `--no-wait` | सबमिट करून वाट न पाहता ऑपरेशन ID परत करा. |

> `azd` 1.40.2 मध्ये `azure.ai.agents` 1.3.1 **जुना एजंट नाकारला जातो `eval.yaml`**. तुमच्या
> जुन्या नोंदींमध्ये त्याचा उल्लेख असल्यास, `azd ai eval init` (पहा
> [मूल्यमापन डेटासेट आणि मूल्यमापक तयार करा](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> आणि पास करा `--eval <name>`, किंवा ऑप्टिमायझेशन विनंती फाइलसह `--config` वापरा.

### पायरी 3. रनवर लक्ष ठेवा

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

8 कामांवरील 2 उमेदवारांच्या रनला साधारण 8 ते 16 मिनिटे लागतात. पडताळणी पूर्ण होण्यापूर्वी शोध थांबल्यास उमेदवाराची स्थिती `-`
अशी दिसू शकते; तरी रन यशस्वी होतो.

### पायरी 4. उमेदवाराचे पुनरावलोकन करा

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### पायरी 5. विजेता लागू करा, बदलांचा आढावा घ्या आणि पुन्हा तैनात करा

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` उमेदवार येथे लिहितो `.agent_configs/<candidate-id>/` आणि `azd deploy` ते तैनात करतो.
`azd ai agent optimize deploy --candidate <candidate-id>` आवृत्ती थेट
API द्वारे तयार करतो आणि तुमच्या फाइल्सना हात लावत नाही. Learn शिफारस करते की `apply` त्यानंतर `deploy` जलद
चाचणीपेक्षा अधिक काही करायचे असल्यास, कारण मग बदलाचे पुनरावलोकन करता येते आणि तो स्रोत नियंत्रणात राहतो.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### पायरी 6. बेसलाइन आणि ऑप्टिमाइझ केलेल्या आवृत्तीची तुलना करा

तोच प्रश्न पुन्हा विचारा आणि पायरी 1 शी तुलना करा.

### पायरी 7. रन व्यवस्थापित करा

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` फक्त जॉब रांगेत किंवा प्रगतीपथावर असतानाच काम करते. `download` उमेदवाराने घोषित केलेली फाइल आणते
उदाहरणार्थ, ट्रेस-विश्लेषण अहवाल (यासारखी); मार्ग मिळवण्यासाठी वापरा
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. निकाल वाचा

पडताळणीदरम्यानचा प्रत्यक्ष रन (8 कामे, 2 मूल्यमापक, `--max-candidates 2`सुमारे 16 मिनिटे):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

ते कसे वाचायचे:

- गुणांकन 0.0 ते 1.0 या श्रेणीतले संयुक्त मापन आहे. 0.03 पेक्षा कमी वाढीला Learn निरर्थक बदल मानते. ही वाढ
  (+0.28) मोठी आहे, पण ती **8 कार्यांवर**, आधारित आहे; म्हणून तिला पुरावा नव्हे, तर संकेत माना.
- **प्रति कार्य खर्च** महत्त्वाचा आहे. विजेत्याचा प्रति कार्य खर्च बेसलाइनपेक्षा सुमारे 2.7 पट जास्त आहे.
- **डिप्लॉय करण्यापूर्वी diff तपासा.** विजयी सूचना एका ओळीवरून सुमारे 66 ओळींपर्यंत वाढल्या
  आणि डेटासेटमधून घेतलेली नावे व उत्तरे उद्धरणचिन्हांत दिली. हे म्हणजे **तुमच्या चाचणी संचावर अतिजुळवणी**.
  ऑप्टिमायझरने कधीही न पाहिलेल्या कार्यांवर लागू केलेल्या एजंटची पुन्हा चाचणी करा (वेगळ्या ठेवलेल्या फाइलवर किंवा धडा 3 च्या
  मूल्यांकनावर) तो वापरण्यापूर्वी.
- प्रत्येक उमेदवाराचे गुणांकन बेसलाइनपेक्षा कमी असल्यास, डिप्लॉय करू नका. हा वैध निकाल आहे.
- बेसलाइनचे गुणांकन आधीच 1.0 असल्यास, काम लवकर थांबते (“सर्व उमेदवारांना आधीच
  परिपूर्ण गुण मिळतात”). दोन प्रमाणीकरण चाचण्यांत हे दिसले: परीक्षकाच्या अपेक्षा आधीच पूर्ण करणाऱ्या बेसलाइनमध्ये
  ऑप्टिमायझरला सुधारण्यासाठी काहीच नसते; त्यामुळे डेटासेट अधिक कठीण करा किंवा ऑप्टिमायझेशन टाळा.

प्रमाणीकरणातून मिळालेले व्यावहारिक निष्कर्ष:

- `builtin.task_adherence` एकट्याने संक्षिप्त बेसलाइनला 1.0 गुण दिले, कारण एजंटने स्वतःच्या
  सूचनेचे पालन केले. जोडल्याने `builtin.response_completeness` आणि प्रत्येक ओळीसाठी एक `ground_truth` यामुळेच
  कमकुवतपणा उघड झाला. तुम्हाला ज्या गोष्टीत सुधारणा करायची आहे, तिचे मोजमाप करणारे मूल्यांकनकर्ते निवडा.
- प्रति-कार्य डाउनलोड केलेल्या निकालांमध्ये परीक्षकाच्या कारणमीमांसेत कार्य-स्तरीय
  `criteria`चा उल्लेख नव्हता; त्यामुळे त्यांच्यावरच अवलंबून राहू नका; `ground_truth` आणि मूल्यांकनकर्ते वापरा.
- एका चाचणीत केवळ-टूल्स उमेदवाराला बेसलाइनपेक्षा कमी गुण मिळाले. उमेदवार अधिक वाईटही असू शकतात.
- `apply` लिहितो `.agent_configs/<candidate>/`, एक `baseline_opt_<job>` बॅकअप फोल्डर तयार करतो आणि
  `OPTIMIZATION_CANDIDATE_ID` सेवेअंतर्गत `env` मध्ये सेट करतो `azure.yaml`, आणि अशा प्रकारे
  `load_config()` उमेदवार निवडतो `azd deploy <service-name>`.
- CLI पुन्हा लिहितो `metadata.yaml` हे, ही किल्ली वापरून `tool_file` (एकवचनी).
- `azd ai agent init` तुमचा प्रोजेक्ट एंडपॉइंट लिहिला `azure.yaml`; ती फाइल सोर्स कंट्रोलमध्ये ठेवू नका.

---

## साफसफाई

ऑप्टिमायझरच्या चाचण्यांमुळे तुमच्या प्रोजेक्टमध्ये संसाधने राहतात. काम पूर्ण झाल्यावर ती हटवा:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

हे azd प्रोजेक्ट फोल्डरमधून चालवा. `<service-name>` खालील किल्ली आहे `services:` मध्ये `azure.yaml`,
जी डिप्लॉय केलेल्या एजंटच्या किल्लीपेक्षा वेगळी असू शकते `name:`. एजंटचे नाव हे सेवा नावही नसल्यास azd ते नाकारते.
ठेवा `--force` एजंटला एकदा वापरल्यानंतर: हे नसल्यास सेवा
HTTP 409 त्रुटी देऊ शकते, कारण सत्रांमुळे हटवणे अवरोधित होते.

तयार होणारी एकमेव गोष्ट एजंट नाही. प्रत्येक जॉब एक **मूल्यांकन**
(`agent_optimization_eval_...`)एक `opt-inline-...` **डेटासेट**, आणि एक `eval-data-<timestamp>`
प्रत्येक मूल्यांकन चाचणीसाठी डेटासेटही नोंदवतो. या धड्याच्या प्रमाणीकरणात, तीन जॉबमुळे 3 मूल्यांकने आणि
43 डेटासेट (40 मूल्यांकन चाचण्या)राहिली. मूल्यांकनासाठीच्या कमांड्स `azure.ai.evaluations`
एक्स्टेन्शनमधून येतात आणि डेटासेटसाठीच्या कमांड्स स्वतंत्र `azure.ai.dataset` एक्स्टेन्शनमधून येतात. दोन्ही
**बीटा**, आहेत आणि `microsoft.foundry` पॅकेजमध्ये त्यांपैकी कोणतेही समाविष्ट नाही. ती इन्स्टॉल करा, मग
azd प्रोजेक्ट फोल्डरमधील उरलेली साधने हटवा:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

मूल्यांकन हटवल्याने त्याच्या चाचण्या हटतात, पण डेटासेट हटत नाहीत; म्हणून दोन्ही हटवा. हा `eval-data-`
उपसर्ग इतर `azd ai eval` वर्कफ्लोंनी मागे ठेवलेल्या डेटासेटसाठीही वापरला जातो; उदाहरणार्थ
[धडा 13](../lesson-13-agent-cicd/README.md)मध्ये. म्हणून उपसर्गानुसार हटवण्यापूर्वी डेटासेट उघडून त्यातील ओळी आणि निर्मितीची
वेळ तपासा. आवृत्ती 1.3.1 मध्ये `optimize delete` कमांड नाही, त्यामुळे जॉब
`optimize list` इतिहासात राहतात.

---

## समस्यानिवारण

| लक्षण | संभाव्य कारण | उपाय |
| --- | --- | --- |
| `optimize` HTTP 400 परत करतो | पूर्वावलोकनासाठी सबस्क्रिप्शनला परवानगी नाही | प्रवेशासाठी Microsoft मधील तुमच्या संपर्क व्यक्तीला विचारा (Learn). |
| `legacy optimization/eval configuration is not supported` | जुना एजंट `eval.yaml` किंवा `--config` फाइलमध्ये वरच्या स्तरावर `agent` की असलेली | फ्लॅग्ज वापरा, `--eval`, किंवा सध्याची ऑप्टिमायझेशन विनंती फाइल वापरा. |
| `a dataset is required` / `at least one evaluator is required` | गहाळ `--dataset` किंवा `--evaluator` | दोन्ही द्या. |
| `optimization_model ... required` | नाही `--optimize-model` | डिप्लॉय केलेला `gpt-5.1` मॉडेल द्या. |
| सुरू होताना कॉन्फिगरेशन सापडले नाही | `.agent_configs/baseline` डिप्लॉय केलेले नाही | फोल्डर `main.py` च्या शेजारी ठेवा आणि `.agentignore`. |
| जॉब अडकला | सेवेची समस्या | `azd ai agent optimize cancel <operation-id>` आणि पुन्हा प्रयत्न करा. |
| HTTP 429 | सामायिक मॉडेल कोटा | थांबा आणि पुन्हा प्रयत्न करा; कमी ओळी आणि उमेदवार वापरा. |

---

## स्रोत

- [एजंट ऑप्टिमायझर म्हणजे काय?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [तुमचा एजंट ऑप्टिमायझरसाठी तयार करा](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [एजंटच्या सूचना, कौशल्ये, टूल्स आणि मॉडेल्स ऑप्टिमाइझ करा](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [मूल्यांकन डेटासेट आणि मूल्यांकनकर्ते तयार करा](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [एजंट ऑप्टिमायझरचा खर्च आणि टोकन वापर](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [द्रुत प्रारंभ: होस्ट केलेला एजंट ऑप्टिमाइझ करा](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## पुढील पायऱ्या

- परत जा [धडा 3: एजंट मूल्यांकने](../lesson-3-agent-evals/README.md) अधिक सक्षम मूल्यांकनकर्ते तयार करण्यासाठी.
- पुढे चला [धडा 12: उत्पादन निरीक्षण](../lesson-12-production-monitoring/README.md) उत्पादनातील ऑप्टिमाइझ केलेल्या एजंटवर लक्ष ठेवण्यासाठी.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->