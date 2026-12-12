# AGENTS.md

ការណែនាំសម្រាប់ភ្នាក់ងារសរសេរកូដ AI (និងអ្នករួមចំណែកជាមនុស្ស) ដែលធ្វើការ​ក្នុងឃ្លាំងកូដនេះ។ ប្រសិនបើអ្នកជា
ភ្នាក់ងារស្វ័យប្រវត្តិដែលកំពុងធ្វើការកែប្រែនៅទីនេះ សូមអានឯកសារនេះជាមុន ហើយអនុវត្តតាម។

## អំពីឃ្លាំងកូដនេះ

**ការកសាងភ្នាក់ងារ AI ពីសូន្យរហូតដល់ដំណាក់កាលផលិតកម្ម** គឺជាវគ្គសិក្សារបស់ Microsoft។ វាបង្រៀនអ្នកអភិវឌ្ឍន៍
ឱ្យរចនា កសាង វាយតម្លៃ ដាក់ឱ្យប្រើប្រាស់ និងដំណើរការភ្នាក់ងារ AI នៅលើ **Microsoft Foundry** ដោយប្រើ
**Microsoft Agent Framework (MAF)**. ខ្លឹមសារត្រូវបានរៀបចំជាលំដាប់នៃមេរៀន ដែលមេរៀននីមួយៗមាន
`README.md` និងឧទាហរណ៍ Python ដែលអាចដំណើរការបាន។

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

ឯកសារដើម៖ `README.md` (ចាប់ផ្តើមនៅទីនេះ), `MIGRATION-GUIDE.md` (ព័ត៌មានលម្អិតអំពីការផ្លាស់ប្តូរ SDK), `CHANGELOG.md`.

## ច្បាប់សំខាន់ៗ

1. **កុំដាក់បញ្ចូលព័ត៌មានសម្ងាត់ក្នុង commit ជាដាច់ខាត.** មានតែ `*.env.example` ឯកសារ​ប៉ុណ្ណោះដែលត្រូវបានតាមដាន; ឯកសារ `.env` ពិតប្រាកដត្រូវបាន
   មិនរាប់បញ្ចូលដោយ git។ កុំសរសេរអាសយដ្ឋានចុងក្រោយ សោ ថូខឹន ឬខ្សែអក្សរតភ្ជាប់ជាប់ក្នុងឧទាហរណ៍ ឬឯកសារឡើយ។
2. **កុំប៉ះពាល់ដល់ `translations/` ឬ `translated_images/`.** ឯកសារទាំងនេះត្រូវបានបង្កើតដោយស្វ័យប្រវត្តិដោយ
   GitHub Action សម្រាប់ការបកប្រែ។ កុំកែវាដោយដៃឡើយ; សូមធ្វើការកែប្រែប្រភពតែក្នុងឯកសារ
   មេរៀនកម្រិតកំពូលប៉ុណ្ណោះ។
3. **កុំប្រើម៉ូដែលដែលលែងគាំទ្រ.** ប្រើ **`gpt-5.1`** សម្រាប់ការជជែក/ការវាយតម្លៃ និង **`gpt-5-codex`** សម្រាប់ការសរសេរកូដ។
   កុំ **ណែនាំ** ឱ្យប្រើ `gpt-4o`, `gpt-4.1`ឬម៉ូដែលណាមួយដែលលែងប្រើ ហើយកុំប្រើ *GitHub Models*
   (ដែលបានបញ្ចប់ការគាំទ្រនៅថ្ងៃទី 30 ខែកក្កដា ឆ្នាំ 2026) — ម៉ូដែលទាំងអស់ត្រូវបានបម្រើតាមរយៈ Microsoft Foundry។ ម៉ូដែលនឹងលែងប្រើតាម
   [កាលវិភាគដែលបានផ្សព្វផ្សាយរបស់ Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   គិតត្រឹមថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026, `gpt-5-codex` នឹងលែងប្រើនៅថ្ងៃទី 17 ខែមីនា ឆ្នាំ 2027 ហើយ `gpt-5.1` នៅថ្ងៃទី 13 ខែកក្កដា ឆ្នាំ 2027។ ការដំណើរការប្រចាំសប្តាហ៍
   `check_model_lifecycle.py` ព្រមានជាមុន 180 ថ្ងៃ និងបរាជ័យនៅ 60 ថ្ងៃមុន។ នៅពេលករណីនេះកើតឡើង សូមដាក់ឱ្យប្រើ
   ម៉ូដែលជំនួស កែតម្លៃលំនាំដើម `.env.example` ឯកសារ `azure.yaml` និងឯកសារណែនាំជាមួយគ្នា ហើយធ្វើ
   ការត្រួតពិនិត្យផ្ទាល់របស់មេរៀនឡើងវិញ មុនពេលបញ្ចូលការផ្លាស់ប្តូរ។
4. **ប្រើផ្ទៃ API របស់ SDK បច្ចុប្បន្ន.** ឧទាហរណ៍ប្រើកញ្ចប់សមាសភាគ Agent Framework ដែលបានកំណត់កំណែថេរក្នុង `requirements.txt`
   ដោយប្រើ `FoundryChatClient` និង **Responses API**. កុំបញ្ចូលឡើងវិញនូវ
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` លំនាំចាស់ៗ។
5. **រក្សាពាក្យបច្ចេកទេសឱ្យទាន់សម័យ**: *Microsoft Foundry* (មិនមែន "Azure AI Foundry" ទេ), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *ភ្នាក់ងារដែលបង្ហោះនៅលើចង្កោម AKS ផ្ទាល់ខ្លួនរបស់អ្នក (BYO AKS, កំណែសាកល្បង)*.

## ការដំឡើង

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

តម្រូវការ៖ **Python 3.12+**, កម្មវិធី **Azure CLI**, និងសិទ្ធិចូលប្រើ **Microsoft Foundry** project
ដែលមានម៉ូដែល GPT-5-series ដែលបានដាក់ឱ្យប្រើប្រាស់។ README របស់មេរៀននីមួយៗរាយបញ្ជីតម្រូវការជាមុន និងអថេរបរិស្ថានផ្ទាល់ខ្លួន
ដែលវាត្រូវការ (សូមមើលកម្រិតមេរៀន `.env.example` ប្រសិនបើមាន).

## ការដំណើរការឧទាហរណ៍

ឧទាហរណ៍ភាគច្រើននៃមេរៀនទី 2 បើកដំណើរការ **DevUI** ក្នុងច្រកពិសេសមួយ (ឧទាហរណ៍ 8090–8096); ចំណែក
ម៉ាស៊ីនមេក្នុងមេរៀនទី 7 ស្តាប់នៅច្រក 9000។ ពិនិត្យ docstring របស់ឧទាហរណ៍នីមួយៗ/និង README ដើម្បីរកពាក្យបញ្ជា
និងច្រកពិតប្រាកដ។ ដោយសារឧទាហរណ៍ហៅទៅកាន់អាសយដ្ឋានចុងក្រោយ Foundry ដែលកំពុងដំណើរការ វាត្រូវការ `.env` ដែលត្រឹមត្រូវ និង `az login`.

## ការផ្ទៀងផ្ទាត់ការផ្លាស់ប្តូរ

ប្រើ [ពាក្យបញ្ជាផ្ទៀងផ្ទាត់ក្នុង README](./README.md#validate-the-samples).
ដំណើរការឈុតតេស្តកិច្ចសន្យា Python នីមួយៗក្នុងបរិស្ថានរបស់មេរៀននោះ `requirements.txt`.

- **ការត្រួតពិនិត្យស្ថិតិ (ត្រូវតែជោគជ័យមុនពេល commit):** ចងក្រងជាបៃកូដរាល់ឧទាហរណ៍។
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  នៅលើ Windows PowerShell៖
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **តំណ Markdown:** CI ពិនិត្យ Markdown ប្រភពទាំងអស់ដោយប្រើ lychee។ ពិនិត្យយុថ្កាក្នុងស្រុកដោយមិនភ្ជាប់អ៊ីនធឺណិត
  និងតំណសាធារណៈដោយប្រើ `.github/lychee.toml`.
- **តេស្តកិច្ចសន្យាក្រៅបណ្តាញ:** `tests/test_repository_contracts.py` ធ្វើឱ្យការបង្កើតបរាជ័យនៅពេល azd
  `azure.yaml` ចង្អុលទៅគម្រោង ចំណុចចូល ឬ Dockerfile ដែលមិនមាន អានអថេរដែលគ្មាន README ឬ
  `.env.example` ឯកសារកត់ត្រា ឬនៅពេលបាត់ឈុតតេស្តពីម៉ាទ្រីស CI។ វាក៏ស្កេនប្រភពរក
  ម៉ូដែលដែលលែងប្រើ អតិថិជនចាស់ៗ អាសយដ្ឋាន GitHub Models និងអត្តសញ្ញាណផ្ទាល់ ឬព័ត៌មានសម្ងាត់ផងដែរ។ សារ
  របស់វាបង្ហាញឈ្មោះឯកសារ និងច្បាប់ ប៉ុន្តែមិនបង្ហាញតម្លៃដែលត្រូវគ្នាទេ។
- **និយមន័យ azd និងពាក្យបញ្ជាដែលមានឯកសារពន្យល់:** កម្មវិធី `manifests` ការងារ CI ដំឡើងផ្នែកបន្ថែម azd ដែលបានរាយបញ្ជី
  នៅក្នុង `.github/azd-extensions.txt`ដំណើរការ `azd ai agent doctor --local-only` លើរាល់ `azure.yaml` ដែលវា
  រកឃើញ ហើយដំណើរការ `python .github/scripts/check_azd_docs.py`ដែលពិនិត្យឧទាហរណ៍ Markdown និង
  GitHub Actions `run:` រារាំង `azd` ពាក្យបញ្ជា ពាក្យបញ្ជារង និងទង់ដែលមិនមានក្នុង
  CLI ដែលបានដំឡើង។ Pull request ប្រើកំណែ azd និង
  ផ្នែកបន្ថែមដែលបានកំណត់ជាក់លាក់; កាលវិភាគប្រចាំសប្តាហ៍ក៏ដំណើរការកំណែថ្មីបំផុតផងដែរ (`azd ext install
  microsoft.foundry`)ដូច្នេះ ការផ្លាស់ប្តូរពីខាងលើនឹងបង្ហាញនៅទីនោះ មុនពេលទៅដល់អ្នកសិក្សា។ សូមដាក់
  `docs-check: skip` នៅលើបន្ទាត់មុនប្លុកកូដ ដើម្បីលើកលែងឧទាហរណ៍ចេតនាដែលប្រើពាក្យបញ្ជាដែលលែងប្រើ។
  នៅក្នុងម៉ាស៊ីនផ្ទាល់ខ្លួន សូមដំឡើងផ្នែកបន្ថែមដូចគ្នា រួចដំណើរការស្គ្រីបពីឫសឃ្លាំងកូដ។
- **វដ្តជីវិតរបស់ម៉ូដែល:** តាមកាលវិភាគប្រចាំសប្តាហ៍ និងការដំណើរការដោយដៃ (មិនមែនលើ pull request ទេ ព្រោះវាអាន
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ស្វែងរកឈ្មោះម៉ូដែលទាំងអស់ដែលប្រើក្នុង
  ប្រភព ហើយប្រៀបធៀបវាជាមួយកាលវិភាគបញ្ចប់ការគាំទ្ររបស់ Learn។ វាព្រមាន 180 ថ្ងៃមុនពេលបញ្ចប់ការគាំទ្រ ហើយបរាជ័យ
  60 ថ្ងៃមុន ឬនៅពេលម៉ូដែលលែងប្រើ។ ម៉ូដែលដែលវគ្គសិក្សាហាមប្រើ នឹងមិនត្រូវបានរាប់បញ្ចូលទេ។
- **តេស្តសាកល្បង:** `.github/workflows/smoke-test-hosted-agent.yml` អាចហៅទៅកាន់ការដាក់ឱ្យប្រើប្រាស់ដែលមានស្រាប់ និងបានបង្ហោះ
  prompt លំនាំដើម ឬការដាក់ឱ្យប្រើប្រាស់ដោយប្រើ harness ដែលគ្រប់គ្រង (`workflow_dispatch` លើ `main`, OIDC).
  ការត្រួតពិនិត្យ PR មិនតម្រូវឱ្យមានព័ត៌មានសម្ងាត់ ឬការដាក់ឱ្យប្រើប្រាស់ Azure ទេ។ មេរៀនបង្ហោះ AKS
  (មេរៀនទី 8) ត្រូវបានគ្របដណ្តប់តែក្រៅបណ្តាញប៉ុណ្ណោះ៖ តេស្តឯកតា និង `azd ai agent doctor --local-only`.

CI រកឃើញដោយស្វ័យប្រវត្តិនូវ `.py` ឯកសារ និង `azure.yaml` និយមន័យ ដូច្នេះឧទាហរណ៍ថ្មីៗត្រូវបានគ្របដណ្តប់ដោយមិនចាំបាច់កែ
លំហូរការងារឡើយ។ ឈុតតេស្តថ្មីមួយ (ត្រូវការ `tests/` ថតនៅជាប់នឹង `requirements.txt`) ត្រូវមានធាតុមួយក្នុង
`python-samples` ម៉ាទ្រីស; តេស្តកិច្ចសន្យានឹងបរាជ័យរហូតដល់បានបន្ថែមវា។ កុំ commit កូដដែលបរាជ័យក្នុង
`py_compile`.

## គោលការណ៍ commit

- សរសេរ commit ដែលផ្តោតច្បាស់លាស់ ដោយប្រើសារខ្លីៗដែលបញ្ជាក់សកម្មភាព។
- បញ្ចូលបន្ទាត់បញ្ជាក់អ្នកនិពន្ធរួមក្នុង commit ដែលមានជំនួយពីភ្នាក់ងារ៖
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- កុំ commit ឃ្លាំងសម្ងាត់ដែលបង្កើតដោយស្វ័យប្រវត្តិ បរិស្ថាននិម្មិត ឬ `.env` ឯកសារ (ដែល git មិនរាប់បញ្ចូលទាំងអស់).

## កន្លែងដែលត្រូវធ្វើការផ្លាស់ប្តូរជាក់លាក់

| ការផ្លាស់ប្តូរ | ទីតាំង |
|--------|----------|
| ខ្លឹមសារវគ្គសិក្សា / អត្ថបទមេរៀន | `lesson-*/README.md` (តែនៅក្នុងប្រភពប៉ុណ្ណោះ — កុំកែ `translations/`) |
| កូដដែលអាចដំណើរការបាន | `lesson-*/**.py`, `setup_vector_store.py` |
| ភាពអាស្រ័យ | `requirements.txt` ឯកសារ (រក្សាកំណែឱ្យបានកំណត់ជាក់លាក់). Dependabot បើកការធ្វើបច្ចុប្បន្នភាពជាក្រុមរៀងរាល់សប្តាហ៍; បញ្ចូលវាតែពេលលំហូរការងារផ្ទៀងផ្ទាត់វគ្គសិក្សាជោគជ័យប៉ុណ្ណោះ |
| ឯកសារអំពីអថេរបរិស្ថាន | `.env.example`, កម្រិតមេរៀន `.env.example` |
| CI / ការត្រួតពិនិត្យស្ថិតិ | `.github/workflows/` |
| ជំនាញវគ្គសិក្សាសម្រាប់ជំនួយការ AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->