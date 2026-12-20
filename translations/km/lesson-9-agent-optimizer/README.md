# មេរៀនទី 9៖ បង្កើនប្រសិទ្ធភាពភ្នាក់ងាររបស់អ្នកដោយប្រើ Agent Optimizer (កំណែសាកល្បង)

នៅក្នុង [មេរៀនទី 3](../lesson-3-agent-evals/README.md) អ្នកបានវាយតម្លៃភ្នាក់ងារមួយ។ ឥឡូវនេះ អ្នកអាចឱ្យ Microsoft
Foundry **កែលម្អវាជំនួសអ្នក**. កម្មវិធី **agent optimizer** ដំណើរការភ្នាក់ងាររបស់អ្នកលើសំណុំតេស្តតូចមួយ
ដាក់ពិន្ទុចម្លើយ ស្នើការកំណត់រចនាសម្ព័ន្ធដែលប្រសើរជាងមុន ដាក់ពិន្ទុការកំណត់ទាំងនោះផងដែរ ហើយប្រាប់អ្នកថាការកំណត់ណាឈ្នះ។
អ្នកពិនិត្យមើលជម្រើសឈ្នះ អនុវត្តវា ហើយដាក់ពង្រាយឡើងវិញ។

> **កំណែសាកល្បង.** agent optimizer និងពាក្យបញ្ជា `azd ai agent optimize` ស្ថិតក្នុង **កំណែសាកល្បង**
> (Microsoft Learn បានពិនិត្យនៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026). សម្រាប់អ្នក នេះមានន័យថា៖ ពាក្យបញ្ជា ទង់ជម្រើស និងលទ្ធផលអាច
> ផ្លាស់ប្តូររវាងកំណែនីមួយៗ។
> [លក្ខខណ្ឌបន្ថែមនៃការប្រើប្រាស់សម្រាប់ Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ត្រូវបានអនុវត្ត ហើយការជាវរបស់អ្នកអាចត្រូវបានអនុញ្ញាតឱ្យប្រើវាជាមុន (Learn រាយការណ៍ថាមាន HTTP 400 លើ
> `optimize` ដែលមានន័យថា «ការជាវមិនស្ថិតក្នុងបញ្ជីអនុញ្ញាត»). កំណត់ជាប់នូវកំណែឧបករណ៍របស់អ្នក ហើយអានម្តងទៀតនូវ
> `azd ai agent optimize --help` មុនពេលពឹងផ្អែកលើទង់ជម្រើសណាមួយ។ រាល់ការដំណើរការ **ហៅប្រើម៉ូដែលរបស់អ្នក និង
> ភ្នាក់ងារ**, ដូច្នេះវានឹងមានការគិតថ្លៃ។

> **អ្វីដែលបានផ្ទៀងផ្ទាត់នៅក្នុងឃ្លាំងកូដនេះ.** បានដំណើរការផ្ទាល់នៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 ដោយប្រើ `azd` 1.40.2 និង
> `azure.ai.agents` 1.3.1៖ init, deploy, invoke, `optimize` (ទង់ជម្រើសផ្ទាល់ `gpt-5.1` សម្រាប់
> ម៉ូដែលទាំងពីរ និងបេក្ខភាព 2), `status`, `status --candidate`, `list`, `download`, `apply`នាក់
> ដាក់ពង្រាយឡើងវិញ បន្ទាប់មក invoke ជម្រើសឈ្នះ និងពាក្យបញ្ជាសម្អាត (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **មិនបានផ្ទៀងផ្ទាត់ដោយដំណើរការផ្ទាល់ទេ:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, និង `cancel` លើការងារដែលកំពុងដំណើរការ
> (ការបោះបង់ការងារដែលបានបញ្ចប់នឹងត្រឡប់កំហុស). ការធ្វើតេស្តក្រៅប្រព័ន្ធពិនិត្យមើលពាក្យបញ្ជា ទង់ជម្រើស និងឯកសារគំរូ។

## គោលបំណងនៃការរៀន

នៅចុងបញ្ចប់នៃមេរៀននេះ អ្នកនឹងអាច៖

- ពន្យល់ថា agent optimizer ផ្លាស់ប្តូរអ្វីខ្លះ (សេចក្តីណែនាំ ការពិពណ៌នាឧបករណ៍ និងម៉ូដែល) និងអ្វីដែលវា
  មិនដែលផ្លាស់ប្តូរ (កូដរបស់អ្នក តក្កវិជ្ជាឧបករណ៍ និងប្រភេទប៉ារ៉ាម៉ែត្រ).
- ធ្វើឱ្យភ្នាក់ងារដែលបានបង្ហោះ **រួចរាល់សម្រាប់ optimizer** ដោយប្រើ `load_config()` និងថត `.agent_configs/baseline/` ។
- សរសេរសំណុំទិន្នន័យវាយតម្លៃតូចមួយដែលមានលក្ខណៈវិនិច្ឆ័យកម្រិតភារកិច្ច ហើយដំណើរការវដ្ត៖ baseline, dataset,
  evaluator, goal, candidates, status, apply ឬ deploy, download, cancel និង list។
- អានតារាងលទ្ធផល ហើយសម្រេចថាតើការកើនឡើងពិន្ទុពិតប្រាកដឬអត់។
- ជ្រើសរើសរវាង **ការបង្កើនប្រសិទ្ធភាព**, **ការកែសម្រួលសេចក្តីណែនាំដោយខ្លួនឯង** និង **ការដំណើរការការវាយតម្លៃក្នុងមេរៀនទី 3**.

---

## តម្រូវការជាមុន

1. [មេរៀនទី 3](../lesson-3-agent-evals/README.md) (ការវាយតម្លៃ) និង
   [មេរៀនទី 4](../lesson-4-agentdeployment/README.md) (អ្នកបានដាក់ពង្រាយភ្នាក់ងារដែលបានបង្ហោះពីកូដប្រភព).
2. គម្រោង Microsoft Foundry នៅក្នុងតំបន់ដែល
   [មានភ្នាក់ងារដែលបានបង្ហោះ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   ការបង្កើនប្រសិទ្ធភាពភ្នាក់ងារដែលបានបង្ហោះមាននៅគ្រប់ទីកន្លែងដែលមានភ្នាក់ងារដែលបានបង្ហោះ លើកលែងតែ Norway East។
3. តួនាទី៖ **Foundry User** លើគម្រោង (សម្រាប់ដាក់ពង្រាយ invoke និងដំណើរការការបង្កើនប្រសិទ្ធភាព). ការបង្កើត
   គម្រោង ឬការដាក់ពង្រាយម៉ូដែល ត្រូវការសិទ្ធិ (Owner ឬ Contributor បូកនឹងតួនាទីសម្រាប់កំណត់តួនាទី).
4. ការដាក់ពង្រាយ **`gpt-5.1` ម៉ូដែល** នៅក្នុងគម្រោង។ មេរៀននេះប្រើវាសម្រាប់ភ្នាក់ងារ *ម៉ូដែល eval*
   (ដាក់ពិន្ទុចម្លើយ) និង *ម៉ូដែលបង្កើនប្រសិទ្ធភាព* (បង្កើតបេក្ខភាព). ប្រើ `gpt-5.1` សម្រាប់ទាំងបី។
   ពិនិត្យមើល [កាលវិភាគបញ្ឈប់ប្រើម៉ូដែល](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   មុនពេលរៀបចំផែនការដោយផ្អែកលើម៉ូដែលណាមួយ។
5. ឧបករណ៍៖ Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** និងផ្នែកបន្ថែម
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12 ឬថ្មីជាងនេះ។
6. **ថ្លៃចំណាយ.** ការដំណើរការមួយដែលមានភារកិច្ច 8, evaluator 1 និងបេក្ខភាព 2 នឹងវាយតម្លៃភ្នាក់ងារលើ
   (baseline 1 + បេក្ខភាព 2) x 8 ជួរ ហើយអ្នកវិនិច្ឆ័យដាក់ពិន្ទុគ្រប់ចម្លើយ។ រូបមន្តប៉ាន់ស្មានរបស់ Learn
   មាននៅក្នុង [ថ្លៃចំណាយនិងការប្រើប្រាស់ token របស់ Agent optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   ការប៉ាន់ស្មាន និងតួលេខក្នុងផតថល មិនមែនជាកម្រិតកំណត់ចំណាយទេ។ លុបអ្វីដែលអ្នកបានបង្កើត (សូមមើល
   [ការសម្អាត](#clean-up)).

> **សុវត្ថិភាពជាចម្បង.** ក្នុងអំឡុងពេលដំណើរការ optimizer **ហៅប្រើឧបករណ៍របស់ភ្នាក់ងារអ្នកជាក់ស្តែង**, ដោយប្រើសិទ្ធិរបស់
> ភ្នាក់ងារ។ កុំបង្កើនប្រសិទ្ធភាពភ្នាក់ងារដែលឧបករណ៍របស់វាសរសេរ ផ្ញើ ឬលុបអ្វីមួយនៅក្នុង
> ប្រព័ន្ធជាក់ស្តែងឡើយ។ ឧបករណ៍ក្នុងមេរៀននេះអានតែទិន្នន័យប្រឌិតដែលរក្សាទុកក្នុងអង្គចងចាំប៉ុណ្ណោះ។

---

## 1. អ្វីដែល optimizer ធ្វើ (និងមិនធ្វើ)

អ្នកផ្តល់ឱ្យ optimizer នូវ **baseline** (ការកំណត់រចនាសម្ព័ន្ធដែលភ្នាក់ងាររបស់អ្នកផ្ទុកប្រើសព្វថ្ងៃ)មួយ **dataset**
(ភារកិច្ចដែលមានការត្រួតពិនិត្យ), **evaluators** (របៀបដាក់ពិន្ទុ) និង **គោលដៅ**. បន្ទាប់មក វាធ្វើវដ្ត៖

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| វាផ្លាស់ប្តូរ | វាមិនផ្លាស់ប្តូរ |
| --- | --- |
| **សេចក្តីណែនាំ** (`instructions.md`) | កូដ Python framework ឬអាដាប់ទ័របង្ហោះរបស់អ្នក |
| **ការពិពណ៌នាឧបករណ៍** និងការពិពណ៌នាប៉ារ៉ាម៉ែត្រ (`tools.json`) | តក្កវិជ្ជាឧបករណ៍ ប្រភេទប៉ារ៉ាម៉ែត្រ តម្លៃលំនាំដើម និងវាលដែលចាំបាច់ |
| **ជំនាញ** (ថត `skills/` សម្រាប់តែភ្នាក់ងារដែលបានបង្ហោះប៉ុណ្ណោះ មិនប្រើក្នុងមេរៀននេះទេ) | ទិន្នន័យ ប្រភពចំណេះដឹង ឬហេដ្ឋារចនាសម្ព័ន្ធរបស់អ្នក |
| **ម៉ូដែល** (តែក្នុងករណីដែលអ្នកផ្តល់ deployment ផ្សេងទៀតឱ្យវាស្វែងរកប៉ុណ្ណោះ `--target-model`) | dataset និង evaluators |

ភ្នាក់ងាររបស់អ្នកហៅប្រើ `load_config()` នៅពេលចាប់ផ្តើមដំណើរការ។ បើគ្មានការដំណើរការណាមួយសកម្ម វានឹងត្រឡប់ baseline; ក្នុងអំឡុងពេល
ដំណើរការ សេវាកម្មនឹងភ្ជាប់ *កូដដដែល* ទៅនឹងបេក្ខភាពមួយ ដូច្នេះអ្នកមិនចាំបាច់កែសម្រួលកូដដើម្បីសាកល្បងវាទេ។

### តើប្រភេទភ្នាក់ងារមួយណា?

ទិដ្ឋភាពទូទៅរបស់ Learn និយាយថា **prompt agents** ត្រូវបានបង្កើនប្រសិទ្ធភាពពីផតថល Foundry (តាមរយៈផ្ទាំង **Optimize**
នេះ) ហើយ **hosted agents** តាមរយៈ Azure Developer CLI។ មេរៀននេះប្រើ CLI ដូច្នេះគោលដៅគឺ
ជា **ភ្នាក់ងារដែលបានបង្ហោះតូចមួយ**. Prompt agents មិនត្រូវការការផ្លាស់ប្តូរកូដទេ ហើយផតថលបង្ហាញការប៉ាន់ស្មានថ្លៃចំណាយ
មុនពេលអ្នកដាក់ស្នើ ដែលជាហេតុផលល្អក្នុងការសាកល្បងប្រើផតថលសម្រាប់ prompt agent នៅពេលក្រោយ
([Quickstart៖ បង្កើនប្រសិទ្ធភាព prompt agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### បង្កើនប្រសិទ្ធភាព កែដោយដៃ ឬវាយតម្លៃ?

| ស្ថានភាព | ប្រើ |
| --- | --- |
| អ្នកមិនទាន់ដឹងថាភ្នាក់ងារដំណើរការល្អឬអត់ | ការវាយតម្លៃ [មេរៀនទី 3](../lesson-3-agent-evals/README.md) ជាមុនសិន។ ការបង្កើនប្រសិទ្ធភាពដោយគ្មាន baseline ដែលអ្នកទុកចិត្ត គឺខ្ជះខ្ជាយប្រាក់។ |
| កំហុសច្បាស់លាស់មួយ (ទម្រង់និយាយមិនត្រឹមត្រូវ ច្បាប់មួយខ្វះ) | កែសម្រួលសេចក្តីណែនាំដោយខ្លួនឯង។ វាលឿនជាង និងឥតគិតថ្លៃ។ |
| មានចំណុចខ្សោយតូចៗច្រើនលើភារកិច្ចផ្សេងៗ ឬអ្នកចង់សាកល្បងសេចក្តីណែនាំ និងម៉ូដែលកែសរសេរជាច្រើនដោយយុត្តិធម៌ | ប្រើ optimizer៖ វាសាកល្បងបេក្ខភាពនីមួយៗលើ dataset ដូចគ្នា។ |
| ចំណុចខ្សោយស្ថិតនៅក្នុងកូដឧបករណ៍ ទិន្នន័យ ឬការទាញយកព័ត៌មាន | កែសម្រួលកូដ ឬទិន្នន័យ។ Optimizer ផ្លាស់ប្តូរតែអ្វីដែលម៉ូដែលអានប៉ុណ្ណោះ។ |
| ភ្នាក់ងារមានពិន្ទុខ្ពស់ស្រាប់ | គ្មានអ្វីដែលត្រូវកែលម្អទេ៖ Learn ចាត់ទុកការកើនឡើងក្រោម 0.03 ថាជា «សំឡេងរំខាន»។ |

---

## 2. គំរូ៖ ភ្នាក់ងារណែនាំដំបូងដែលចេតនាធ្វើឱ្យខ្សោយ

`onboarding-agent/` គឺជាភ្នាក់ងារតូចមួយដែលបានបង្ហោះ សម្រាប់ក្រុមហ៊ុនប្រឌិតមួយឈ្មោះ (Contoso). វាមានឧបករណ៍បី
ដែលអានបានតែប៉ុណ្ណោះ (ស្វែងរកមិត្តរួមការងារ ស្វែងរកផ្លូវសិក្សា និងទទួលបញ្ជីត្រួតពិនិត្យ). Baseline របស់វាខ្សោយលើ
គោលបំណង ដើម្បីឱ្យ optimizer មានអ្វីមួយត្រូវកែ៖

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

`main.py` គឺជាការរួមបញ្ចូលទាំងមូល៖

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

ដោយសារសេចក្តីណែនាំ baseline និយាយថា «ដប់ពាក្យ ឬតិចជាងនេះ» ភ្នាក់ងារមិនអាចរាយបញ្ជីត្រួតពិនិត្យ ឬ
ត្រឡប់កូដដែលដំណើរការបានទេ ដូច្នេះភាពពេញលេញតាមលក្ខណៈវិនិច្ឆ័យនៃភារកិច្ចនីមួយៗ `ground_truth` មានកម្រិតទាប។ នោះគឺជាចន្លោះដែល optimizer បំពេញ។

### សំណុំទិន្នន័យ

សំណុំទិន្នន័យគឺជា **JSONL**: ដែលមានមួយភារកិច្ចក្នុងមួយបន្ទាត់ ជាមួយ `name`តែមួយគត់ `query`និងលក្ខណៈវិនិច្ឆ័យកម្រិតភារកិច្ចជាជម្រើស
`criteria` (នីមួយៗជា `name` បូកនឹងការត្រួតពិនិត្យជាក់លាក់ដែលអាចធ្វើតេស្តបាន `instruction`). Evaluator ដែលអ្នកជ្រើសរើសនឹងដំណើរការលើគ្រប់
ភារកិច្ច; លក្ខណៈវិនិច្ឆ័យបន្ថែមការត្រួតពិនិត្យតាមភារកិច្ចនីមួយៗ។

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

ពេលកំពុងរៀន សូមកំណត់ឱ្យមានត្រឹម 3 ទៅ 10 ភារកិច្ច។ ដាក់បញ្ចូលករណីចុងក្រោយ (ប្រធានបទដែលមិនស្គាល់ សំណើដែលហួសវិសាលភាព
មួយ)ព្រោះជាកន្លែងដែលសេចក្តីណែនាំខ្សោយបរាជ័យ។

---

## 3. អនុវត្តផ្ទាល់

ដំណើរការអ្វីៗទាំងអស់ពី `lesson-9-agent-optimizer`. ប្រើឈ្មោះភ្នាក់ងារ **ថ្មី និងមិនស្ទួន**. Foundry agents
មានឈ្មោះតែមួយគត់ក្នុងគម្រោងមួយ ដូច្នេះការប្រើឈ្មោះដដែលនឹងបង្កើតកំណែថ្មីនៃភ្នាក់ងារនោះ។

### ជំហានទី 1. បង្កើតគម្រោង azd ហើយដាក់ពង្រាយ baseline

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

*បានសង្កេតឃើញ៖ baseline ឆ្លើយខ្លីៗ ដោយប្រើដប់ពាក្យ ឬតិចជាងនេះ.*

> ប្រសិនបើ `init` ប្រាប់ថាអ្នកមិនបានចូលគណនី ឬព្យាយាមក្លូនគំរូពី GitHub សូមដំណើរការវានៅក្នុង
> ឃ្លាំង git (ច្បាប់ចម្លងវគ្គសិក្សានេះដែលអ្នកបាន clone) រួចសាកល្បងម្តងទៀត; នៅពេលប្រើ `--debug` វាបានដំណើរការសម្រាប់យើង
> ខណៈការហៅធម្មតាមិនដំណើរការ។ នេះជាបញ្ហាចូលគណនីមិនទៀងទាត់ក្នុងបរិស្ថានរបស់យើង មិនមែនជាឥរិយាបថដែលបានចងក្រងជាឯកសារទេ។

### ជំហានទី 2. ដំណើរការ optimizer

ទម្រង់សាមញ្ញបំផុតបញ្ជូន dataset និង evaluators ដោយផ្ទាល់។ `builtin.task_adherence` វិនិច្ឆ័យ
ថាតើភ្នាក់ងារបានធ្វើតាមការស្នើសុំឬអត់; `builtin.response_completeness` ប្រៀបធៀបចម្លើយនីមួយៗនឹង
របស់ជួរនីមួយៗ `ground_truth`ដែលជួយបង្ហាញថា baseline ឆ្លើយខ្លីពេក។

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| ទង់ជម្រើស | អត្ថន័យ |
| --- | --- |
| `--dataset` | ឯកសារ JSONL ក្នុងម៉ាស៊ីនមូលដ្ឋាន ឬ dataset ដែលបានចុះបញ្ជីជា `name:version`. |
| `--evaluator` | evaluator ស្រាប់ ឬកំណត់ដោយខ្លួនឯង។ ប្រើទង់ជម្រើសនេះម្តងទៀត ដើម្បីបន្ថែម evaluator ផ្សេងទៀត។ |
| `--eval-model` | ម៉ូដែលដែល **ដាក់ពិន្ទុ** ចម្លើយ។ |
| `--optimize-model` | ម៉ូដែលដែល **សរសេរ** បេក្ខភាព (`gpt-5.1` នៅក្នុងវគ្គសិក្សានេះ). តម្រូវឱ្យមាន។ |
| `--goal` | `improve_quality` (លំនាំដើម) ឬ `reduce_cost`. |
| `--max-candidates` | ចំនួនបេក្ខភាពដែលត្រូវបង្កើត។ តាម Learn៖ បេក្ខភាព 2 ចំណាយពេលប្រហែល 5 ទៅ 10 នាទី; តម្លៃលំនាំដើមគឺ 5។ |
| `--target-model` | deployment ផ្សេងទៀតដែលត្រូវស្វែងរកជាម៉ូដែលបម្រើសេវា។ ប្រើវាជាមួយ `--goal reduce_cost`. ម៉ូដែលដែលដូចគ្នានឹងម៉ូដែលបច្ចុប្បន្នរបស់ភ្នាក់ងារនឹងត្រូវដកចេញ។ |
| `--no-wait` | ដាក់ស្នើ ហើយត្រឡប់ operation ID ជំនួសឱ្យការរង់ចាំ។ |

> `azd` 1.40.2 ជាមួយ `azure.ai.agents` 1.3.1 **បដិសេធ agent ចាស់ `eval.yaml`**. ប្រសិនបើក្នុងកំណត់ចំណាំ
> ចាស់ៗរបស់អ្នកមានការលើកឡើងពីវា សូមបង្កើតការវាយតម្លៃដោយប្រើ `azd ai eval init` (សូមមើល
> [បង្កើតសំណុំទិន្នន័យវាយតម្លៃ និង evaluators](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ហើយបញ្ជូន `--eval <name>`ឬប្រើ `--config` ជាមួយឯកសារសំណើបង្កើនប្រសិទ្ធភាព។

### ជំហានទី 3. តាមដានការដំណើរការ

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

ការដំណើរការបេក្ខភាព 2 លើភារកិច្ច 8 ចំណាយពេលប្រហែល 8 ទៅ 16 នាទី។ បេក្ខភាពមួយអាចបង្ហាញ `-`
ប្រសិនបើការស្វែងរកជាប់គាំងមុនពេលបញ្ចប់ការផ្ទៀងផ្ទាត់; ការដំណើរការនៅតែជោគជ័យ។

### ជំហានទី 4. ពិនិត្យមើលបេក្ខភាព

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### ជំហានទី 5. អនុវត្តជម្រើសឈ្នះ ពិនិត្យភាពខុសគ្នា ហើយដាក់ពង្រាយឡើងវិញ

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` សរសេរបេក្ខភាពទៅក្នុង `.agent_configs/<candidate-id>/` ហើយ `azd deploy` ដាក់ឱ្យដំណើរការ។
`azd ai agent optimize deploy --candidate <candidate-id>` បង្កើតកំណែដោយផ្ទាល់តាមរយៈ
API ដោយមិនប៉ះពាល់ឯកសាររបស់អ្នក។ Learn ណែនាំឱ្យ `apply` បន្ទាប់មក `deploy` សម្រាប់អ្វីៗដែលលើសពីការសាកល្បងរហ័ស
ព្រោះការផ្លាស់ប្តូរនោះអាចពិនិត្យឡើងវិញបាន និងរក្សាទុកក្នុង source control។

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### ជំហានទី 6. ប្រៀបធៀប baseline និងកំណែដែលបានបង្កើនប្រសិទ្ធភាព

Invoke សំណួរដូចគ្នាម្តងទៀត ហើយប្រៀបធៀបនឹងជំហានទី 1។

### ជំហានទី 7. គ្រប់គ្រងការដំណើរការ

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` ដំណើរការបានតែពេលការងារកំពុងរង់ចាំ ឬកំពុងដំណើរការប៉ុណ្ណោះ។ `download` ទាញយកឯកសារដែលបេក្ខភាពមួយ
ប្រកាសថាមាន (ឧទាហរណ៍ របាយការណ៍វិភាគ trace); ទទួល paths ពី
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. អានលទ្ធផល

ការដំណើរការពិតពីការផ្ទៀងផ្ទាត់ (ភារកិច្ច 8, evaluators 2, `--max-candidates 2`ប្រហែល 16 នាទី):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

របៀបអានវា៖

- ពិន្ទុគឺជាពិន្ទុរួមចាប់ពី 0.0 ដល់ 1.0។ Learn ចាត់ទុកការកើនឡើងក្រោម 0.03 ថាជាសំឡេងរំខាន។ ការកើនឡើងនេះ
  (+0.28) មានទំហំច្រើន ប៉ុន្តែវាកើតឡើងលើ **កិច្ចការ 8**, ដូច្នេះ ចាត់ទុកវាជាសញ្ញា មិនមែនជាភស្តុតាងទេ។
- **ថ្លៃដើមក្នុងមួយកិច្ចការ** មានសារៈសំខាន់។ ជម្រើសឈ្នះមានថ្លៃដើមក្នុងមួយកិច្ចការប្រហែល 2.7 ដងនៃគោលដៅមូលដ្ឋាន។
- **ពិនិត្យ diff មុនពេលដាក់ឱ្យប្រើប្រាស់.** សេចក្ដីណែនាំដែលឈ្នះបានរីកធំឡើងពីមួយបន្ទាត់ទៅប្រហែល 66
  ហើយមានឈ្មោះនិងចម្លើយដែលដកស្រង់ពីសំណុំទិន្នន័យ។ នោះគឺជា **ការកែតម្រូវហួសទៅនឹងសំណុំទិន្នន័យសាកល្បងរបស់អ្នក**.
  សាកល្បងភ្នាក់ងារដែលបានអនុវត្តឡើងវិញលើកិច្ចការដែលកម្មវិធីបង្កើនប្រសិទ្ធភាពមិនធ្លាប់ឃើញ (ឯកសារដែលទុកសម្រាប់ផ្ទៀងផ្ទាត់ ឬការវាយតម្លៃក្នុងមេរៀនទី 3
  ការវាយតម្លៃ) មុនពេលដាក់ឱ្យប្រើប្រាស់។
- ប្រសិនបើជម្រើសបេក្ខភាពទាំងអស់ទទួលបានពិន្ទុទាបជាងគោលដៅមូលដ្ឋាន សូមកុំដាក់ឱ្យប្រើប្រាស់។ នោះជាលទ្ធផលត្រឹមត្រូវមួយ។
- នៅពេលគោលដៅមូលដ្ឋានទទួលបានពិន្ទុ 1.0 រួចហើយ ការងារនឹងបញ្ឈប់មុនកំណត់ («ជម្រើសបេក្ខភាពទាំងអស់សម្រេចបាន
  ពិន្ទុពេញលេញរួចហើយ»). ការដំណើរការផ្ទៀងផ្ទាត់ពីរលើកបានបង្ហាញរឿងនេះ៖ គោលដៅមូលដ្ឋានដែលបំពេញតាមអ្នកវាយតម្លៃរួចហើយ
  មិនផ្ដល់អ្វីឱ្យកម្មវិធីបង្កើនប្រសិទ្ធភាពកែលម្អទេ ដូច្នេះធ្វើឱ្យសំណុំទិន្នន័យកាន់តែពិបាក ឬរំលងការបង្កើនប្រសិទ្ធភាព។

លទ្ធផលជាក់ស្ដែងពីការផ្ទៀងផ្ទាត់៖

- `builtin.task_adherence` តែឯងបានផ្ដល់ពិន្ទុ 1.0 ដល់គោលដៅមូលដ្ឋានដែលមានសេចក្ដីណែនាំខ្លី ព្រោះភ្នាក់ងារបានធ្វើតាមសេចក្ដីណែនាំរបស់វា
  ការបន្ថែម `builtin.response_completeness` បូកនឹង `ground_truth` ក្នុងមួយជួរដេក គឺជាអ្វីដែល
  បានបង្ហាញចំណុចខ្សោយ។ ជ្រើសរើសអ្នកវាយតម្លៃដែលវាស់វែងអ្វីដែលអ្នកចង់កែលម្អ។
- ក្នុងលទ្ធផលតាមកិច្ចការដែលបានទាញយក មូលហេតុដែលអ្នកវាយតម្លៃបានផ្ដល់មិនបានយោងទៅលើកម្រិតកិច្ចការ
  `criteria`ទេ ដូច្នេះកុំផ្អែកតែលើវា; ប្រើ `ground_truth` និងអ្នកវាយតម្លៃ។
- ជម្រើសបេក្ខភាពដែលប្រើតែឧបករណ៍ក្នុងការដំណើរការមួយទទួលបានពិន្ទុទាបជាងគោលដៅមូលដ្ឋាន។ ជម្រើសបេក្ខភាពអាចអន់ជាងដើម។
- `apply` សរសេរ `.agent_configs/<candidate>/`, ថតបម្រុងទុកមួយ ហើយកំណត់ `baseline_opt_<job>` នៅក្រោមសេវា
  `OPTIMIZATION_CANDIDATE_ID` ក្នុង `env` ដែលជារបៀបដែល `azure.yaml`ជ្រើសរើសជម្រើសបេក្ខភាពបន្ទាប់ពី
  `load_config()` ។ `azd deploy <service-name>`.
- CLI សរសេរជាន់លើ `metadata.yaml` ដោយប្រើសោ `tool_file` (ឯកវចនៈ).
- `azd ai agent init` បានសរសេរ endpoint របស់គម្រោងអ្នកទៅក្នុង `azure.yaml`; កុំដាក់ឯកសារនោះក្នុងការគ្រប់គ្រងកំណែកូដ។

---

## សម្អាត

ការដំណើរការរបស់កម្មវិធីបង្កើនប្រសិទ្ធភាពទុកធនធាននៅក្នុងគម្រោងរបស់អ្នក។ លុបវាចោលនៅពេលបញ្ចប់៖

```bash
azd ai agent delete <service-name> --force --no-prompt
```

ដំណើរការវាពីថតគម្រោង azd។ `<service-name>` គឺជាសោនៅក្រោម `services:` ក្នុង `azure.yaml`,
ដែលអាចខុសពីរបស់ភ្នាក់ងារដែលបានដាក់ឱ្យប្រើប្រាស់ `name:`។ azd បដិសេធឈ្មោះភ្នាក់ងារដែលមិនមែនជាឈ្មោះ
សេវាផងដែរ។ រក្សាទុក `--force` បន្ទាប់ពីបានហៅភ្នាក់ងាររួច៖ បើគ្មានវា សេវាអាចឆ្លើយតបដោយ
HTTP 409 ព្រោះសម័យប្រើប្រាស់រារាំងការលុប។

ភ្នាក់ងារមិនមែនជាវត្ថុតែមួយគត់ដែលត្រូវបានបង្កើតទេ។ ការងារនីមួយៗក៏ចុះបញ្ជី **ការវាយតម្លៃ**
(`agent_optimization_eval_...`)មួយ `opt-inline-...` **សំណុំទិន្នន័យ**, និងមួយ `eval-data-<timestamp>`
សំណុំទិន្នន័យសម្រាប់រាល់ការដំណើរការវាយតម្លៃ។ ក្នុងការផ្ទៀងផ្ទាត់មេរៀននេះ ការងារបីបានបន្សល់ទុកការវាយតម្លៃ 3 និង
សំណុំទិន្នន័យ 43 (ការដំណើរការវាយតម្លៃ 40). ពាក្យបញ្ជាវាយតម្លៃមកពី `azure.ai.evaluations`
ផ្នែកបន្ថែម ហើយពាក្យបញ្ជាសំណុំទិន្នន័យមកពីផ្នែកបន្ថែម `azure.ai.dataset` ដាច់ដោយឡែក។ ទាំងពីរជា
**បេតា**, ហើយ `microsoft.foundry` កញ្ចប់មិនរួមបញ្ចូលទាំងពីរទេ។ ដំឡើងវា រួចលុប
ធនធានដែលនៅសល់ចេញពីថតគម្រោង azd៖

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

ការលុបការវាយតម្លៃនឹងលុបការដំណើរការរបស់វា ប៉ុន្តែមិនលុបសំណុំទិន្នន័យទេ ដូច្នេះត្រូវលុបទាំងពីរ។ បុព្វបទ `eval-data-`
ក៏ត្រូវបានប្រើសម្រាប់សំណុំទិន្នន័យដែល `azd ai eval` លំហូរការងារផ្សេងទៀតទុកចោលផងដែរ ឧទាហរណ៍នៅក្នុង
[មេរៀនទី 13](../lesson-13-agent-cicd/README.md), ដូច្នេះបើកសំណុំទិន្នន័យ ហើយពិនិត្យជួរដេក និងពេលវេលាបង្កើត
មុនពេលលុបតាមបុព្វបទ។ មិនមានពាក្យបញ្ជា `optimize delete` នៅក្នុងកំណែ 1.3.1 ទេ ដូច្នេះការងារនៅតែស្ថិតក្នុង
`optimize list` ប្រវត្តិ។

---

## ការដោះស្រាយបញ្ហា

| រោគសញ្ញា | មូលហេតុដែលអាចកើតមាន | ដំណោះស្រាយ |
| --- | --- | --- |
| `optimize` ត្រឡប់ HTTP 400 | ការជាវមិនត្រូវបានអនុញ្ញាតសម្រាប់កំណែសាកល្បងជាមុន | ស្នើសុំសិទ្ធិចូលប្រើពីអ្នកទំនាក់ទំនង Microsoft របស់អ្នក (រៀន). |
| `legacy optimization/eval configuration is not supported` | ភ្នាក់ងារចាស់ `eval.yaml` ឬឯកសារ `--config` ដែលមានសោ `agent` នៅកម្រិតកំពូល | ប្រើ flags, `--eval`ឬឯកសារសំណើបង្កើនប្រសិទ្ធភាពបច្ចុប្បន្ន។ |
| `a dataset is required` / `at least one evaluator is required` | បាត់ `--dataset` ឬ `--evaluator` | បញ្ជូនទាំងពីរ។ |
| `optimization_model ... required` | គ្មាន `--optimize-model` | បញ្ជូន `gpt-5.1` ម៉ូដែលដែលបានដាក់ឱ្យប្រើប្រាស់។ |
| រកមិនឃើញការកំណត់រចនាសម្ព័ន្ធនៅពេលចាប់ផ្ដើម | `.agent_configs/baseline` មិនត្រូវបានដាក់ឱ្យប្រើប្រាស់ទេ | រក្សាថតនេះនៅជាប់នឹង `main.py` ហើយកុំដាក់ក្នុង `.agentignore`. |
| ការងារជាប់គាំង | បញ្ហាសេវា | `azd ai agent optimize cancel <operation-id>` ហើយព្យាយាមម្ដងទៀត។ |
| HTTP 429 | កូតាម៉ូដែលដែលប្រើរួមគ្នា | រង់ចាំហើយព្យាយាមម្ដងទៀត; ប្រើជួរដេកនិងជម្រើសបេក្ខភាពតិចជាងនេះ។ |

---

## ប្រភព

- [តើកម្មវិធីបង្កើនប្រសិទ្ធភាពភ្នាក់ងារជាអ្វី?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [រៀបចំភ្នាក់ងាររបស់អ្នកឱ្យត្រៀមសម្រាប់កម្មវិធីបង្កើនប្រសិទ្ធភាព](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [បង្កើនប្រសិទ្ធភាពសេចក្ដីណែនាំ ជំនាញ ឧបករណ៍ និងម៉ូដែលរបស់ភ្នាក់ងារ](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [បង្កើតសំណុំទិន្នន័យវាយតម្លៃ និងអ្នកវាយតម្លៃ](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [ថ្លៃដើមនិងការប្រើប្រាស់ថូខិនរបស់កម្មវិធីបង្កើនប្រសិទ្ធភាពភ្នាក់ងារ](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [ការណែនាំរហ័ស៖ បង្កើនប្រសិទ្ធភាពភ្នាក់ងារដែលបង្ហោះ](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## ជំហានបន្ទាប់

- ត្រឡប់ទៅ [មេរៀនទី 3៖ ការវាយតម្លៃភ្នាក់ងារ](../lesson-3-agent-evals/README.md) ដើម្បីបង្កើតអ្នកវាយតម្លៃដែលមានប្រសិទ្ធភាពជាងមុន។
- បន្តទៅ [មេរៀនទី 12៖ ការត្រួតពិនិត្យក្នុងបរិយាកាសផលិតកម្ម](../lesson-12-production-monitoring/README.md) ដើម្បីតាមដានភ្នាក់ងារដែលបានបង្កើនប្រសិទ្ធភាពក្នុងបរិយាកាសផលិតកម្ម។

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->