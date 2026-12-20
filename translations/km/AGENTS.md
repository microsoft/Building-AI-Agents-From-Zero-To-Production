# AGENTS.md

ការណែនាំសម្រាប់ភ្នាក់ងារសរសេរកូដ AI (និងអ្នករួមចំណែកជាមនុស្ស) ដែលធ្វើការ
ក្នុងឃ្លាំងកូដនេះ។ ប្រសិនបើអ្នកជាភ្នាក់ងារស្វ័យប្រវត្តិដែលកំពុងធ្វើការកែប្រែនៅទីនេះ សូមអានឯកសារនេះជាមុន ហើយអនុវត្តតាមវា។

## អំពីឃ្លាំងកូដនេះ

**ការកសាងភ្នាក់ងារ AI ពីសូន្យរហូតដល់ដំណាក់កាលផលិតកម្ម** គឺជាវគ្គសិក្សារបស់ Microsoft។ វាបង្រៀនអ្នកអភិវឌ្ឍន៍
ឱ្យរចនា បង្កើត វាយតម្លៃ ដាក់ឱ្យប្រើប្រាស់ និងប្រតិបត្តិភ្នាក់ងារ AI នៅលើ **Microsoft Foundry** ដោយប្រើ
**Microsoft Agent Framework (MAF)**. ខ្លឹមសារត្រូវបានរៀបចំជាលំដាប់មេរៀន ដែលមេរៀននីមួយៗមាន
`README.md` និងគំរូ Python ដែលអាចដំណើរការបាន។

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

ឯកសារនៅថតឫស៖ `README.md` (ចាប់ផ្តើមនៅទីនេះ), `MIGRATION-GUIDE.md` (ព័ត៌មានលម្អិតអំពីការផ្ទេរ SDK), `CHANGELOG.md`.

## ច្បាប់សំខាន់ៗ

1. **កុំបញ្ចូលសម្ងាត់ក្នុង commit.** មានតែ `*.env.example` ឯកសារ `.env` ប៉ុណ្ណោះដែលត្រូវបានតាមដាន; ឯកសារ
   ពិតប្រាកដត្រូវបានមិនរាប់បញ្ចូលដោយ git។ កុំសរសេរ endpoints, keys, tokens ឬ connection strings ដាក់ចូលក្នុងគំរូ ឬឯកសារណែនាំដោយផ្ទាល់។
2. **កុំកែប្រែ `translations/` ឬ `translated_images/`.** ឯកសារទាំងនេះត្រូវបានបង្កើតដោយស្វ័យប្រវត្តិដោយ
   GitHub Action សម្រាប់ការបកប្រែ។ កុំកែសម្រួលពួកវាដោយដៃ; កែប្រែតែឯកសារមេរៀនប្រភពនៅថតកម្រិតកំពូលប៉ុណ្ណោះ។
   ឯកសារ
3. **កុំប្រើម៉ូដែលដែលលែងប្រើ.** ប្រើ **`gpt-5.1`** សម្រាប់ការជជែក/សម្រាប់ការវាយតម្លៃ និង **`gpt-5-codex`** សម្រាប់ការសរសេរកូដ។
   កុំ **ណែនាំ** ឱ្យប្រើ `gpt-4o`, `gpt-4.1`ឬម៉ូដែលណាមួយដែលត្រូវបានដកចេញពីការប្រើប្រាស់ ហើយកុំប្រើ *GitHub Models*
   (ដែលត្រូវបានដកចេញពីការប្រើប្រាស់នៅថ្ងៃទី 30 ខែកក្កដា ឆ្នាំ 2026) — ម៉ូដែលទាំងអស់ត្រូវបានផ្ដល់សេវាតាមរយៈ Microsoft Foundry។ ម៉ូដែលត្រូវបានដកចេញពីការប្រើប្រាស់តាម
   [កាលវិភាគដែលបានផ្សព្វផ្សាយនៅ Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   គិតត្រឹមថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026, `gpt-5-codex` ត្រូវបានដកចេញពីការប្រើប្រាស់នៅថ្ងៃទី 17 ខែមីនា ឆ្នាំ 2027 ហើយ `gpt-5.1` នៅថ្ងៃទី 13 ខែកក្កដា ឆ្នាំ 2027។ ការដំណើរការប្រចាំសប្ដាហ៍
   `check_model_lifecycle.py` ព្រមានជាមុន 180 ថ្ងៃ និងបរាជ័យនៅពេលនៅសល់ 60 ថ្ងៃ។ នៅពេលកើតឡើង សូមដាក់ឱ្យប្រើប្រាស់
   ជំនួស ប្ដូរតម្លៃលំនាំដើម `.env.example` ឯកសារ `azure.yaml` និងឯកសារណែនាំជាមួយគ្នា ហើយធ្វើការត្រួតពិនិត្យផ្ទាល់នៅក្នុង
   មេរៀនម្តងទៀត មុនពេលបញ្ចូលការកែប្រែ។
4. **ប្រើចំណុចប្រទាក់ SDK បច្ចុប្បន្ន.** គំរូកំណត់គោលដៅកញ្ចប់សមាសភាគ Agent Framework ដែលបានកំណត់ជំនាន់នៅក្នុង `requirements.txt`
   ដោយប្រើ `FoundryChatClient` និង **Responses API**. កុំដាក់បញ្ចូលឡើងវិញនូវ
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` លំនាំចាស់ៗ។
5. **ប្រើពាក្យបច្ចុប្បន្នឱ្យបានត្រឹមត្រូវ**: *Microsoft Foundry* (មិនមែន "Azure AI Foundry" ទេ), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *ភ្នាក់ងារដែលបានបង្ហោះលើចង្កោម AKS ផ្ទាល់ខ្លួនរបស់អ្នក (BYO AKS, កំណែសាកល្បង)*.

## ការរៀបចំ

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

តម្រូវការ៖ **Python 3.12+**, កម្មវិធី **Azure CLI**, និងសិទ្ធិចូលប្រើ **Microsoft Foundry** project
ដែលមានម៉ូដែលស៊េរី GPT-5 ដែលបានដាក់ឱ្យប្រើប្រាស់។ ឯកសារ README របស់មេរៀននីមួយៗរាយបញ្ជីតម្រូវការជាមុន និងអថេរ env ផ្ទាល់ខ្លួន
ដែលវាត្រូវការ (សូមមើល `.env.example` នៅកម្រិតមេរៀន ប្រសិនបើមាន).

## ដំណើរការគំរូ

គំរូភាគច្រើននៅក្នុងមេរៀនទី 2 បើក **DevUI** នៅលើច្រកពិសេសមួយ (ឧទាហរណ៍ 8090–8096); A2A
server នៅក្នុងមេរៀនទី 7 ស្ដាប់នៅលើច្រក 9000។ ពិនិត្យ docstring របស់គំរូនីមួយៗ/និង README ដើម្បីមើលពាក្យបញ្ជា
និងច្រកពិតប្រាកដ។ ដោយសារគំរូហៅទៅកាន់ endpoints ផ្ទាល់របស់ Foundry ពួកវាត្រូវការតម្លៃ `.env` ដែលត្រឹមត្រូវ និង `az login`.

## ការផ្ទៀងផ្ទាត់ការកែប្រែ

ប្រើ [ពាក្យបញ្ជាផ្ទៀងផ្ទាត់នៅក្នុង README](./README.md#validate-the-samples).
ដំណើរការឈុតតេស្តកិច្ចសន្យា Python នីមួយៗនៅក្នុងបរិស្ថានរបស់វា `requirements.txt`.

- **ការត្រួតពិនិត្យស្ថិរភាព (ត្រូវតែឆ្លងកាត់មុនពេល commit):** ចងក្រងជាបៃកូដសម្រាប់គំរូទាំងអស់។
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  នៅលើ Windows PowerShell៖
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **តំណ Markdown:** CI ពិនិត្យ Markdown ប្រភពទាំងអស់ដោយប្រើ lychee។ ពិនិត្យតំណភ្ជាប់ក្នុងស្រុកក្រៅបណ្ដាញ
  និងតំណភ្ជាប់សាធារណៈដោយប្រើ `.github/lychee.toml`.
- **តេស្តកិច្ចសន្យាក្រៅបណ្ដាញ:** `tests/test_repository_contracts.py` ធ្វើឱ្យការបង្កើតបរាជ័យ ប្រសិនបើ azd
  `azure.yaml` ចង្អុលទៅ project, entry point ឬ Dockerfile ដែលមិនមាន, អានអថេរដែលគ្មាន README ឬ
  `.env.example` បានរៀបរាប់ ឬប្រសិនបើឈុតតេស្តមិនមាននៅក្នុង CI matrix។ វាក៏ស្កេនប្រភពរក
  ម៉ូដែលដែលលែងប្រើ clients ចាស់ៗ endpoints របស់ GitHub Models និង identifiers ឬ secrets ផ្ទាល់។ សារ
  របស់វាបញ្ជាក់ឈ្មោះឯកសារ និងច្បាប់ ប៉ុន្តែមិនបង្ហាញតម្លៃដែលត្រូវគ្នាទេ។
- **និយមន័យ azd និងពាក្យបញ្ជាដែលមានឯកសារពន្យល់:** ការងារ `manifests` CI ដំឡើង extensions របស់ azd ដែលបានរាយបញ្ជី
  ក្នុង `.github/azd-extensions.txt`ដំណើរការ `azd ai agent doctor --local-only` លើរាល់ `azure.yaml` អ្វីដែល
  វារកឃើញ ហើយដំណើរការ `python .github/scripts/check_azd_docs.py`ដែលពិនិត្យឧទាហរណ៍ Markdown និង
  GitHub Actions `run:` ដើម្បីទប់ស្កាត់ `azd` ពាក្យបញ្ជា, subcommands និង flags ដែលមិនមានក្នុង
  CLI ដែលបានដំឡើង។ Pull requests ប្រើកំណែ azd និង
  extensions ដែលបានកំណត់ជំនាន់; កាលវិភាគប្រចាំសប្ដាហ៍ក៏ដំណើរការកំណែថ្មីបំផុតផងដែរ (`azd ext install
  microsoft.foundry`)ដូច្នេះការផ្លាស់ប្ដូរពី upstream នឹងបង្ហាញនៅទីនោះ មុនពេលវាទៅដល់អ្នកសិក្សា។ ដាក់
  `docs-check: skip` នៅបន្ទាត់មុនប្លុកកូដ ដើម្បីលើកលែងឧទាហរណ៍ដោយចេតនានៃពាក្យបញ្ជាដែលលែងប្រើ។
  នៅក្នុងម៉ាស៊ីនក្នុងស្រុក ដំឡើង extensions ដូចគ្នា រួចដំណើរការស្គ្រីបពីថតឫសរបស់ឃ្លាំងកូដ។
- **វដ្តជីវិតម៉ូដែល:** តាមកាលវិភាគប្រចាំសប្ដាហ៍ និងការដំណើរការដោយដៃ (មិនមែនលើ pull requests ទេ ព្រោះវាអាន
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ស្វែងរកឈ្មោះម៉ូដែលទាំងអស់ដែលប្រើក្នុង
  ប្រភព ហើយប្រៀបធៀបវាជាមួយកាលវិភាគដកចេញពីការប្រើប្រាស់របស់ Learn។ វាព្រមាន 180 ថ្ងៃមុនពេលដកចេញ ហើយបរាជ័យ
  60 ថ្ងៃមុន ឬនៅពេលម៉ូដែលត្រូវបានដកចេញពីការប្រើប្រាស់។ ម៉ូដែលដែលវគ្គសិក្សាហាមឃាត់ត្រូវបានមិនរាប់បញ្ចូល។
- **ការសាកល្បងដំណើរការរហ័ស:** `.github/workflows/smoke-test-hosted-agent.yml` អាចហៅទៅកាន់ deployment ដែលបានបង្ហោះ និងមានស្រាប់,
  prompt លំនាំដើម ឬ deployment របស់ harness ដែលគ្រប់គ្រង (`workflow_dispatch` លើ `main`, OIDC).
  ការត្រួតពិនិត្យ PR មិនត្រូវការព័ត៌មានសម្គាល់ Azure ឬការដាក់ឱ្យប្រើប្រាស់ទេ។ មេរៀនបង្ហោះ AKS
  (មេរៀនទី 8) ត្រូវបានគ្របដណ្ដប់តែដោយការត្រួតពិនិត្យក្រៅបណ្ដាញប៉ុណ្ណោះ៖ តេស្តឯកតា និង `azd ai agent doctor --local-only`.

CI រកឃើញដោយស្វ័យប្រវត្តិនូវ `.py` ឯកសារ និង `azure.yaml` និយមន័យ ដូច្នេះគំរូថ្មីត្រូវបានគ្របដណ្ដប់ដោយមិនចាំបាច់កែប្រែ
workflow។ ឈុតតេស្តថ្មី (នៅក្នុង `tests/` ថត `requirements.txt`) ដែលត្រូវការ មានធាតុមួយនៅក្នុង
`python-samples` matrix; តេស្តកិច្ចសន្យានឹងបរាជ័យរហូតដល់បានបន្ថែមវា។ កុំ commit កូដដែលបរាជ័យ
`py_compile`.

## ទម្រង់ commit

- សរសេរ commit ដែលផ្ដោតលើចំណុចជាក់លាក់ ដោយប្រើសារច្បាស់លាស់ជាទម្រង់បញ្ជា។
- បញ្ចូលបន្ទាត់ co-author trailer ក្នុង commit ដែលមានជំនួយពីភ្នាក់ងារ៖
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- កុំបញ្ចូល caches ដែលបានបង្កើត, បរិស្ថាននិម្មិត ឬ `.env` ឯកសារ (ដែល git មិនរាប់បញ្ចូលទាំងអស់).

## កន្លែងធ្វើការកែប្រែជាក់លាក់

| ការកែប្រែ | ទីតាំង |
|--------|----------|
| ខ្លឹមសារវគ្គសិក្សា / អត្ថបទមេរៀន | `lesson-*/README.md` (តែប្រភពប៉ុណ្ណោះ — កុំ `translations/`) |
| កូដដែលអាចដំណើរការបាន | `lesson-*/**.py`, `setup_vector_store.py` |
| ភាពអាស្រ័យ | `requirements.txt` ឯកសារ (រក្សាកំណែឱ្យនៅថេរ). Dependabot បើកការធ្វើបច្ចុប្បន្នភាពប្រចាំសប្ដាហ៍ជាក្រុម; បញ្ចូលវាតែពេល workflow ផ្ទៀងផ្ទាត់របស់វគ្គសិក្សាឆ្លងកាត់ប៉ុណ្ណោះ |
| ឯកសារអថេរ env | `.env.example`, នៅកម្រិតមេរៀន `.env.example` |
| CI / ការត្រួតពិនិត្យស្ថិរភាព | `.github/workflows/` |
| ជំនាញវគ្គសិក្សាសម្រាប់ជំនួយការ AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->