# धडा 9: Agent Optimizer वापरून तुमचा एजंट अधिक सक्षम करा (पूर्वावलोकन)

मध्ये [धडा 3](../lesson-3-agent-evals/README.md) तुम्ही एजंटचे मोजमाप केले. आता Microsoft ला
Foundry **ते तुमच्यासाठी सुधारू द्या**. हे **एजंट ऑप्टिमायझर** तुमच्या एजंटकडून चाचण्यांचा एक छोटा संच चालवतो,
उत्तरांना गुण देतो, अधिक चांगली संरचना सुचवतो, त्यांनाही गुण देतो आणि कोणती संरचना जिंकली ते सांगतो.
तुम्ही विजयी संरचनेचे पुनरावलोकन करून ती लागू करता आणि पुन्हा तैनात करता.

> **पूर्वावलोकन.** एजंट ऑप्टिमायझर आणि `azd ai agent optimize` कमांड हे **पूर्वावलोकनात**
> (Microsoft Learn ने 10 डिसेंबर 2026 रोजी तपासले). तुमच्यासाठी याचा अर्थ असा: कमांड, फ्लॅग आणि आउटपुट
> रिलिझनुसार बदलू शकतात,
> [Microsoft Azure पूर्वावलोकनांसाठीच्या पूरक वापराच्या अटी](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> लागू होतात आणि तुमच्या सबस्क्रिप्शनला यासाठी परवानगी द्यावी लागू शकते (Learn मध्ये HTTP 400 त्रुटीची नोंद आहे, जेव्हा
> `optimize` असा संदेश येतो: "सबस्क्रिप्शन अनुमत यादीत नाही"). फ्लॅगवर अवलंबून राहण्यापूर्वी तुमच्या टूलच्या आवृत्त्या निश्चित करा आणि
> `azd ai agent optimize --help` पुन्हा वाचा. प्रत्येक रन **तुमची मॉडेल्स आणि तुमचा
> एजंट**, वापरतो, त्यामुळे शुल्क आकारले जाते.

> **या रिपॉझिटरीमध्ये काय पडताळले आहे.** 10 डिसेंबर 2026 रोजी `azd` 1.40.2 आणि
> `azure.ai.agents` 1.3.1 वापरून प्रत्यक्ष रन: init, deploy, invoke, `optimize` (थेट फ्लॅग, `gpt-5.1` दोन्ही
> मॉडेल्ससाठी, 2 उमेदवार), `status`, `status --candidate`, `list`, `download`, `apply`,
> विजेत्याला पुन्हा तैनात करून invoke करणे आणि क्लीन-अप कमांड (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **प्रत्यक्ष तपासलेले नाही:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, तसेच `cancel` चालू असलेल्या जॉबवर
> (पूर्ण झालेल्या जॉबवरील cancel कमांड त्रुटी देते). ऑफलाइन चाचण्या कमांड, फ्लॅग आणि नमुना फाइल्स तपासतात.

## अध्ययनाची उद्दिष्टे

हा धडा पूर्ण केल्यावर तुम्हाला हे करता येईल:

- एजंट ऑप्टिमायझर काय बदलतो हे स्पष्ट करणे (सूचना, टूलची वर्णने, मॉडेल) आणि तो काय
  कधीही बदलत नाही (तुमचा कोड, टूल लॉजिक, पॅरामीटरचे प्रकार).
- होस्ट केलेला एजंट **ऑप्टिमायझरसाठी तयार** करणे `load_config()` आणि एक `.agent_configs/baseline/` फोल्डर.
- टास्क-स्तरीय निकषांसह छोटा मूल्यमापन डेटासेट लिहून संपूर्ण प्रक्रिया चालवणे: बेसलाइन, डेटासेट,
  मूल्यमापक, उद्दिष्ट, उमेदवार, स्थिती, लागू करणे किंवा तैनात करणे, डाउनलोड, रद्द करणे आणि यादी पाहणे.
- निकालांचा तक्ता वाचून गुणांतील वाढ खरी आहे का ते ठरवणे.
- यापैकी निवड करणे: **ऑप्टिमायझेशन**, **स्वतः सूचना संपादित करणे** आणि **धडा 3 चे मूल्यमापन चालवणे**.

---

## पूर्वतयारी

1. [धडा 3](../lesson-3-agent-evals/README.md) (मूल्यमापन) आणि
   [धडा 4](../lesson-4-agentdeployment/README.md) (तुम्ही सोर्समधून होस्ट केलेला एजंट तैनात केला).
2. ज्या प्रदेशात Microsoft Foundry प्रोजेक्ट उपलब्ध आहे
   [होस्ट केलेले एजंट उपलब्ध आहेत](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   होस्टेड-एजंट ऑप्टिमायझेशन होस्ट केलेले एजंट उपलब्ध असलेल्या सर्व ठिकाणी उपलब्ध आहे; मात्र Norway East अपवाद आहे.
3. भूमिका: **Foundry User** प्रोजेक्टवर (तैनात करणे, invoke करणे आणि ऑप्टिमायझेशन चालवणे यासाठी)प्रोजेक्ट किंवा मॉडेल तैनाती तयार करण्यासाठी अधिक
   परवानग्या आवश्यक आहेत (Owner, किंवा भूमिका-नियुक्तीची भूमिका असलेला Contributor).
4. एक **`gpt-5.1` तैनाती** प्रोजेक्टमध्ये. या धड्यात एजंटसाठी तिचा वापर होतो, *मूल्यमापन मॉडेल*
   (उत्तरांना गुण देते) आणि *ऑप्टिमायझेशन मॉडेल* (उमेदवार तयार करते). तिन्हीसाठी `gpt-5.1` वापरा.
   मॉडेलचे [निवृत्ती वेळापत्रक](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   तुमचे नियोजन करण्यापूर्वी तपासा.
5. टूल्स: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** आणि
   **`azure.ai.agents` 1.3.1** एक्स्टेंशन (`azd extension install azure.ai.agents`), Python 3.12 किंवा त्यापुढील आवृत्ती.
6. **खर्च.** 8 टास्क, 1 मूल्यमापक आणि 2 उमेदवारांसह एका रनमध्ये एजंटचे मूल्यमापन
   (1 बेसलाइन + 2 उमेदवार) x 8 ओळींवर केले जाते आणि परीक्षक प्रत्येक उत्तराला गुण देतो. Learn चे अंदाजाचे सूत्र
   येथे आहे [एजंट ऑप्टिमायझरचा खर्च आणि टोकनचा वापर](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   अंदाज किंवा पोर्टलवरील आकडा, यांपैकी काहीही खर्चाची मर्यादा नाही. तुम्ही तयार केलेल्या गोष्टी हटवा (पहा
   [क्लीन अप](#clean-up)).

> **सुरक्षिततेला प्रथम प्राधान्य.** रनदरम्यान ऑप्टिमायझर **तुमच्या एजंटची टूल्स प्रत्यक्ष चालवतो**, आणि त्याला
> एजंटच्या परवानग्या असतात. प्रत्यक्ष प्रणालीत काही लिहिणारी, पाठवणारी किंवा हटवणारी टूल्स असलेल्या एजंटचे ऑप्टिमायझेशन कधीही करू नका.
> या धड्यातील टूल्स फक्त काल्पनिक, मेमरीतील डेटा वाचतात.

---

## 1. ऑप्टिमायझर काय करतो (आणि काय करत नाही)

तुम्ही ऑप्टिमायझरला देता **बेसलाइन** (म्हणजे तुमचा एजंट सध्या लोड करत असलेली संरचना), एक **डेटासेट**
(तपासण्यांसह टास्क), **मूल्यमापक** (गुण कसे द्यायचे हे ठरवण्यासाठी) आणि एक **उद्दिष्ट**. त्यानंतर तो पुनरावृत्ती करतो:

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
| **टूलची वर्णने** आणि पॅरामीटरची वर्णने (`tools.json`) | टूल लॉजिक, पॅरामीटरचे प्रकार, डीफॉल्ट मूल्ये आणि आवश्यक फील्ड |
| **स्किल्स** (एक `skills/` फोल्डर; फक्त होस्ट केलेल्या एजंटसाठी, या धड्यात वापरलेले नाही) | तुमचा डेटा, ज्ञानाचे स्रोत किंवा पायाभूत सुविधा |
| **मॉडेल** (फक्त तुम्ही त्याला शोधण्यासाठी इतर तैनाती दिल्यास `--target-model`) | डेटासेट आणि मूल्यमापक |

तुमचा एजंट कॉल करतो `load_config()` सुरू होताना. कोणताही रन सक्रिय नसल्यास तो बेसलाइन परत करतो; रनदरम्यान
सेवा *तोच कोड* उमेदवाराकडे निर्देशित करते, त्यामुळे उमेदवार वापरून पाहण्यासाठी तुम्हाला कोड संपादित करण्याची गरज पडत नाही.

### कोणत्या प्रकारचा एजंट?

Learn च्या आढाव्यानुसार **प्रॉम्प्ट एजंटचे** ऑप्टिमायझेशन Foundry पोर्टलमधून केले जाते (— **Optimize**
टॅब वापरून) आणि **होस्ट केलेल्या एजंटचे** Azure Developer CLI मधून. हा धडा CLI वापरतो, त्यामुळे लक्ष्य आहे
एक छोटा **होस्ट केलेला एजंट**. प्रॉम्प्ट एजंटसाठी कोड बदलण्याची गरज नसते आणि सबमिट करण्यापूर्वी पोर्टल खर्चाचा अंदाज दाखवते
म्हणून नंतर प्रॉम्प्ट एजंटसाठी पोर्टल वापरून पाहणे योग्य ठरते
([द्रुत प्रारंभ: प्रॉम्प्ट एजंटचे ऑप्टिमायझेशन](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### ऑप्टिमाइझ करायचे, हाताने संपादित करायचे की मूल्यमापन करायचे?

| परिस्थिती | वापरा |
| --- | --- |
| एजंट चांगला आहे की नाही हे अजून माहीत नाही | प्रथम [धडा 3 चे](../lesson-3-agent-evals/README.md) मूल्यमापन करा. विश्वासार्ह बेसलाइनशिवाय ऑप्टिमायझेशन केल्यास पैसे वाया जातात. |
| एक स्पष्ट दोष (चुकीचा सूर, एखादा नियम गहाळ) | सूचना स्वतः संपादित करा. हे जलद आणि विनामूल्य आहे. |
| अनेक टास्कमध्ये अनेक लहान कमतरता आहेत, किंवा अनेक पुनर्लेखने आणि मॉडेल्सची निष्पक्षपणे चाचणी करायची आहे | ऑप्टिमायझर: तो प्रत्येक उमेदवाराची त्याच डेटासेटवर चाचणी करतो. |
| कमतरता टूल कोड, डेटा किंवा पुनर्प्राप्तीमध्ये आहे | कोड किंवा डेटा दुरुस्त करा. ऑप्टिमायझर फक्त मॉडेल काय वाचते ते बदलतो. |
| एजंटला आधीपासूनच जवळजवळ सर्वाधिक गुण मिळतात | फायदा होणार नाही: Learn 0.03 पेक्षा कमी वाढीला "आवाज" म्हणते. |

---

## 2. नमुना: मुद्दाम कमकुवत ठेवलेला ऑनबोर्डिंग एजंट

`onboarding-agent/` हा काल्पनिक कंपनीसाठीचा एक छोटा होस्टेड एजंट आहे (Contoso). त्यात तीन
फक्त-वाचन टूल्स (सहकारी शोधणे, शिकण्याचा मार्ग शोधणे, तपासणीसूची मिळवणे)आहेत. त्याची बेसलाइन कमकुवत आहे
म्हणून ऑप्टिमायझरकडे दुरुस्त करण्यासाठी काहीतरी आहे:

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

`main.py` हेच संपूर्ण एकत्रीकरण आहे:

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

बेसलाइन सूचनांमध्ये "दहा शब्द किंवा त्यापेक्षा कमी" असे म्हटल्यामुळे एजंट तपासणीसूची देऊ शकत नाही किंवा
कार्यरत कोड परत करू शकत नाही; त्यामुळे प्रत्येक टास्कच्या `ground_truth` निकषांनुसार पूर्णता कमी आहे. हीच कमतरता ऑप्टिमायझर दूर करतो.

### डेटासेट

डेटासेट म्हणजे **JSONL**: प्रत्येक ओळीत एक टास्क आणि एक अद्वितीय `name`, एक `query`, आणि पर्यायी टास्क-स्तरीय
`criteria` (प्रत्येक एक `name` तसेच विशिष्ट, तपासता येण्याजोगे `instruction`). तुम्ही निवडलेले मूल्यमापक प्रत्येक
टास्कवर चालतात; निकषांमुळे प्रत्येक टास्कसाठी तपासण्या जोडल्या जातात.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

शिकत असताना 3 ते 10 टास्क ठेवा. सीमावर्ती परिस्थिती समाविष्ट करा (अज्ञात विषय, कार्यक्षेत्राबाहेरील
विनंती), कारण अशा ठिकाणी कमकुवत सूचना अपयशी ठरतात.

---

## 3. प्रत्यक्ष सराव

सर्व काही येथून चालवा `lesson-9-agent-optimizer`. एक **नवीन, अद्वितीय एजंट नाव**. Foundry एजंट
प्रोजेक्टमध्ये नावानुसार अद्वितीय असतात, त्यामुळे तेच नाव पुन्हा वापरल्यास त्या एजंटची नवीन आवृत्ती तयार होते.

### पायरी 1. azd प्रोजेक्ट तयार करा आणि बेसलाइन तैनात करा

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

*निरीक्षण: बेसलाइन संक्षिप्त उत्तर देते; दहा शब्द किंवा त्यापेक्षा कमी.*

> जर `init` तुम्ही लॉग इन केलेले नाही असे सांगत असेल किंवा GitHub वरून टेम्पलेट क्लोन करण्याचा प्रयत्न करत असेल, तर ते चालवा
> git रिपॉझिटरीमध्ये (या कोर्सच्या तुमच्या क्लोनमध्ये) आणि पुन्हा प्रयत्न करा; `--debug` वापरल्यावर आमच्यासाठी ते यशस्वी झाले
> साध्या कमांडने काम केले नाही. आमच्या वातावरणात साइन-इन अस्थिर होते; हे दस्तऐवजीकरण केलेले वर्तन नव्हते.

### पायरी 2. ऑप्टिमायझर चालवा

सर्वात सोप्या पद्धतीत डेटासेट आणि मूल्यमापक थेट दिले जातात. `builtin.task_adherence` परीक्षक तपासतो
एजंटने विनंतीप्रमाणे केले की नाही; `builtin.response_completeness` प्रत्येक उत्तराची तुलना
ओळीतील `ground_truth`निकषांशी करतो; त्यामुळे बेसलाइनची अतिसंक्षिप्त उत्तरे उघड होतात.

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
| `--dataset` | स्थानिक JSONL फाइल, किंवा नोंदणीकृत डेटासेट, जसे `name:version`. |
| `--evaluator` | अंगभूत किंवा सानुकूल मूल्यमापक. अधिक जोडण्यासाठी हा फ्लॅग पुन्हा द्या. |
| `--eval-model` | उत्तरांना **गुण** देणारे मॉडेल. |
| `--optimize-model` | उमेदवार **तयार** करणारे मॉडेल (`gpt-5.1` या कोर्समध्ये). आवश्यक. |
| `--goal` | `improve_quality` (डीफॉल्ट) किंवा `reduce_cost`. |
| `--max-candidates` | तयार करायच्या उमेदवारांची संख्या. Learn नुसार: 2 उमेदवारांना सुमारे 5 ते 10 मिनिटे लागतात; डीफॉल्ट 5 आहे. |
| `--target-model` | सर्व्हिंग मॉडेल म्हणून शोधायच्या इतर तैनाती. यासोबत `--goal reduce_cost`वापरा. एजंटच्या सध्याच्या मॉडेलसारखेच मॉडेल वगळले जाते. |
| `--no-wait` | सबमिट करून वाट पाहण्याऐवजी ऑपरेशन ID परत करा. |

> `azd` 1.40.2 मध्ये `azure.ai.agents` 1.3.1 **जुना एजंट नाकारतो `eval.yaml`**. तुमच्या
> जुन्या नोंदींमध्ये त्याचा उल्लेख असल्यास, यासह मूल्यमापन तयार करा `azd ai eval init` (पहा
> [मूल्यमापन डेटासेट आणि मूल्यमापक तयार करा](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> आणि `--eval <name>`द्या, किंवा ऑप्टिमायझेशन विनंती फाइलसह `--config` वापरा.

### पायरी 3. रनवर लक्ष ठेवा

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

8 टास्कवर 2 उमेदवारांसाठी रनला साधारण 8 ते 16 मिनिटे लागतात. पडताळणी पूर्ण होण्यापूर्वी शोध थांबल्यास उमेदवाराची स्थिती `-`
अशी दिसू शकते; तरीही रन यशस्वी होतो.

### पायरी 4. उमेदवाराचे पुनरावलोकन करा

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### पायरी 5. विजेता लागू करा, फरक तपासा आणि पुन्हा तैनात करा

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` उमेदवार लिहिते `.agent_configs/<candidate-id>/` आणि `azd deploy` ते तैनात करते.
`azd ai agent optimize deploy --candidate <candidate-id>` थेट
API द्वारे आवृत्ती तयार करते आणि तुमच्या फाइल्सना स्पर्श करत नाही. Learn शिफारस करते `apply` त्यानंतर `deploy` जलद
चाचणीपेक्षा अधिक काहीही करायचे असल्यास, कारण त्यामुळे बदलाचे पुनरावलोकन करता येते आणि तो सोर्स कंट्रोलमध्ये राहतो.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### पायरी 6. बेसलाइन आणि ऑप्टिमाइझ केलेल्या आवृत्तीची तुलना करा

तोच प्रश्न पुन्हा विचारा आणि पायरी 1 मधील उत्तराशी तुलना करा.

### पायरी 7. रन व्यवस्थापित करा

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` फक्त जॉब रांगेत असताना किंवा प्रगतीपथावर असताना कार्य करते. `download` उमेदवाराने घोषित केलेली फाइल आणते
घोषित करते (उदाहरणार्थ ट्रेस-विश्लेषण अहवाल); मार्ग मिळवण्यासाठी वापरा
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. निकाल वाचा

पडताळणीतील प्रत्यक्ष रन (8 टास्क, 2 मूल्यमापक, `--max-candidates 2`, सुमारे 16 मिनिटे):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

ते कसे वाचायचे:

- स्कोअर 0.0 ते 1.0 पर्यंतचा संमिश्र माप आहे. Learn 0.03 पेक्षा कमी वाढीला केवळ योगायोग मानते. ही वाढ
  (+0.28) मोठी आहे, पण ती **8 कार्यांवर**, आहे, म्हणून तिला संकेत माना, पुरावा नव्हे.
- **प्रति कार्य खर्च** महत्त्वाचा आहे. विजेत्या पर्यायाचा प्रति कार्य खर्च बेसलाइनपेक्षा सुमारे 2.7 पट जास्त आहे.
- **तैनात करण्यापूर्वी बदलांचा आढावा घ्या.** विजयी सूचना एका ओळीवरून सुमारे 66 ओळींच्या झाल्या
  आणि त्यात डेटासेटमधून घेतलेली उद्धृत नावे आणि उत्तरे होती. हे म्हणजे **तुमच्या चाचणी संचाशी अतिजुळवून घेणे**.
  लागू केलेल्या एजंटची ऑप्टिमायझरने कधीही न पाहिलेल्या कार्यांवर पुन्हा चाचणी घ्या (एखादी राखीव फाइल किंवा Lesson 3 चे
  मूल्यमापन) तैनात करण्यापूर्वी.
- प्रत्येक उमेदवाराचा स्कोअर बेसलाइनपेक्षा कमी असेल, तर तैनात करू नका. हा एक वैध निष्कर्ष आहे.
- बेसलाइनचा स्कोअर आधीच 1.0 असेल, तर प्रक्रिया लवकर थांबते ("सर्व उमेदवार आधीच मिळवतात
  परिपूर्ण स्कोअर"). दोन प्रमाणीकरण चाचण्यांत हे दिसून आले: परीक्षकाच्या निकषांची पूर्तता करणारी बेसलाइन
  ऑप्टिमायझरला सुधारण्यासाठी काहीच देत नाही; त्यामुळे डेटासेट अधिक कठीण करा किंवा ऑप्टिमायझेशन टाळा.

प्रमाणीकरणातून मिळालेले व्यावहारिक निष्कर्ष:

- `builtin.task_adherence` एकट्याने संक्षिप्त बेसलाइनला 1.0 स्कोअर दिला, कारण एजंटने त्याच्या
  स्वतःच्या सूचनेचे पालन केले. जोडल्याने `builtin.response_completeness` आणि प्रत्येक ओळीसाठी एक `ground_truth` यामुळेच
  कमकुवतपणा उघड झाला. तुम्हाला जे सुधारायचे आहे ते मोजणारे मूल्यांकनकर्ता निवडा.
- डाउनलोड केलेल्या प्रति-कार्य निकालांमध्ये परीक्षकाच्या कारणांमध्ये कार्य-स्तरीय
  `criteria`चा उल्लेख नव्हता; त्यामुळे त्यांवरच अवलंबून राहू नका; `ground_truth` आणि मूल्यांकनकर्ते वापरा.
- एका रनमध्ये केवळ साधने वापरणाऱ्या उमेदवाराचा स्कोअर बेसलाइनपेक्षा कमी होता. उमेदवारांची कामगिरी आणखी खराबही असू शकते.
- `apply` लिहिते `.agent_configs/<candidate>/`, एक `baseline_opt_<job>` बॅकअप फोल्डर आणि
  `OPTIMIZATION_CANDIDATE_ID` सेवा अंतर्गत `env` मध्ये `azure.yaml`, ज्याद्वारे
  `load_config()` नंतर उमेदवार निवडते. `azd deploy <service-name>`.
- CLI पुन्हा लिहिते `metadata.yaml` ही key वापरून `tool_file` (एकवचनी).
- `azd ai agent init` तुमचा प्रोजेक्ट endpoint येथे लिहिला `azure.yaml`; ती फाइल source control मध्ये ठेवू नका.

---

## साफसफाई

ऑप्टिमायझरचे रन तुमच्या प्रोजेक्टमध्ये संसाधने ठेवतात. काम पूर्ण झाल्यावर ती हटवा:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

हे azd प्रोजेक्ट फोल्डरमधून चालवा. `<service-name>` ही key `services:` अंतर्गत `azure.yaml`,
आहे; ती तैनात केलेल्या एजंटच्या `name:`पेक्षा वेगळी असू शकते. एजंटचे नाव
सेवेचे नाव नसल्यास azd ते नाकारते. एजंटला invoke केल्यानंतर `--force` ठेवा: ते नसल्यास सेवा उत्तर देऊ शकते
HTTP 409, कारण सत्रांमुळे हटवणे अवरोधित होते.

तयार होणारी एकमेव गोष्ट एजंट नाही. प्रत्येक जॉब एक **मूल्यमापन**
(`agent_optimization_eval_...`)तसेच एक `opt-inline-...` **डेटासेट**, आणि एक `eval-data-<timestamp>`
प्रत्येक मूल्यमापन रनसाठी डेटासेटही नोंदवतो. या धड्याच्या प्रमाणीकरणात, तीन जॉबमुळे 3 मूल्यमापन आणि
43 डेटासेट (40 मूल्यमापन रन)राहिले. मूल्यमापनाच्या कमांड्स `azure.ai.evaluations`
एक्स्टेंशनमधून, तर डेटासेटच्या कमांड्स वेगळ्या `azure.ai.dataset` एक्स्टेंशनमधून येतात. दोन्ही
**बीटा**, आहेत आणि `microsoft.foundry` पॅकेजमध्ये दोन्ही नाहीत. ती इन्स्टॉल करा, मग azd प्रोजेक्ट फोल्डरमधील
उरलेले घटक हटवा:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

मूल्यमापन हटवल्याने त्याचे रन हटतात, पण डेटासेट हटत नाहीत; त्यामुळे दोन्ही हटवा. हा `eval-data-`
प्रिफिक्स इतर `azd ai eval` वर्कफ्लोजमधून मागे राहिलेल्या डेटासेटसाठीही वापरला जातो, उदाहरणार्थ
[Lesson 13](../lesson-13-agent-cicd/README.md)मध्ये; म्हणून डेटासेट उघडून प्रिफिक्सनुसार हटवण्यापूर्वी त्यातील ओळी आणि निर्मितीची
वेळ तपासा. 1.3.1 मध्ये `optimize delete` कमांड नाही, त्यामुळे जॉब
`optimize list` इतिहासात राहतात.

---

## समस्यानिवारण

| लक्षण | संभाव्य कारण | उपाय |
| --- | --- | --- |
| `optimize` HTTP 400 परत करते | पूर्वावलोकनासाठी सबस्क्रिप्शनला परवानगी नाही | प्रवेशासाठी तुमच्या Microsoft संपर्काशी विचारा (Learn). |
| `legacy optimization/eval configuration is not supported` | जुना एजंट `eval.yaml` किंवा `--config` फाइलमध्ये शीर्ष-स्तरीय `agent` key | असलेली फाइल `--eval`फ्लॅग्स वापरा, किंवा सध्याची ऑप्टिमायझेशन विनंती फाइल वापरा. |
| `a dataset is required` / `at least one evaluator is required` | गहाळ `--dataset` किंवा `--evaluator` | दोन्ही द्या. |
| `optimization_model ... required` | नाही `--optimize-model` | तैनात केलेले `gpt-5.1` मॉडेल द्या. |
| सुरू करताना कॉन्फिगरेशन आढळले नाही | `.agent_configs/baseline` तैनात केलेले नाही | फोल्डर `main.py` च्या शेजारी ठेवा आणि त्यातून बाहेर ठेवा `.agentignore`. |
| जॉब अडकला | सेवेची समस्या | `azd ai agent optimize cancel <operation-id>` आणि पुन्हा प्रयत्न करा. |
| HTTP 429 | सामायिक मॉडेल कोटा | थांबा आणि पुन्हा प्रयत्न करा; कमी ओळी आणि उमेदवार वापरा. |

---

## स्रोत

- [एजंट ऑप्टिमायझर म्हणजे काय?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [तुमचा एजंट ऑप्टिमायझरसाठी तयार करा](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [एजंटच्या सूचना, कौशल्ये, साधने आणि मॉडेल्स ऑप्टिमाइझ करा](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [मूल्यमापन डेटासेट आणि मूल्यांकनकर्ते तयार करा](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [एजंट ऑप्टिमायझरचा खर्च आणि टोकन वापर](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [द्रुत प्रारंभ: होस्ट केलेला एजंट ऑप्टिमाइझ करा](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## पुढील पायऱ्या

- परत जा [Lesson 3: एजंटचे मूल्यमापन](../lesson-3-agent-evals/README.md) अधिक प्रभावी मूल्यांकनकर्ते तयार करण्यासाठी.
- पुढे जा [Lesson 12: उत्पादन निरीक्षण](../lesson-12-production-monitoring/README.md) उत्पादनातील ऑप्टिमाइझ केलेल्या एजंटवर लक्ष ठेवण्यासाठी.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->