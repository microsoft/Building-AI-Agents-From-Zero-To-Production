# AGENTS.md

ដឹកនាំសម្រាប់ភ្នាក់ងារកូដ AI (និងអ្នករួមចំណែកមនុស្ស) ដែលធ្វើការនៅក្នុងឃ្លាំងនេះ។ ប្រសិនបើអ្នកជាភ្នាក់ងារដែលអូតូចល័តកំពុងធ្វើការផ្លាស់ប្តូរនៅទីនេះ សូមអានឯកសារនេះជាមុនហើយធ្វើតាមវា។


## តើឃ្លាំងនេះជាអ្វី

**ការបង្កើតភ្នាក់ងារ AI ចាប់ពីសូន្យដល់ផលិតកម្ម** គឺជាកូសឺរមួយរបស់ Microsoft សម្រាប់អប់រំ។ វាអប់រំពលរដ្ឋអ្នកអភិវឌ្ឍន៍
ដើម្បីរចនា សាងសង់ វាយតម្លៃ ប្រកាស និងបញ្ចូលការប្រើប្រាស់ភ្នាក់ងារ AI លើ **Microsoft Foundry** ដោយប្រើ
**Microsoft Agent Framework (MAF)**។ មាតិកាត្រូវបានរៀបចំជាសេចក្តីសង្ខេបម៉ាស្សារដែលមានមេរៀនមួយៗ
`README.md` និងឧទាហរណ៍ Python អាចរត់បាន។

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

ឯកសារដើម: `README.md` (ចាប់ផ្តើមពីទីនេះ), `MIGRATION-GUIDE.md` (ព័ត៌មានលម្អិតការផ្លាស់ប្តូរ SDK), `CHANGELOG.md`។

## បទប្បញ្ញត្តិក្រហម

1. **កុំបញ្ចូលអាវុធសម្ងាត់នៅក្នុងកូដដែលបាន commit ទៅឡើយ។** មានតែឯកសារ `*.env.example` ប៉ុណ្ណោះដែលត្រូវបានតាមដាន; ឯកសារ `.env` ពិតប្រាកដ
   បានរំលងដោយ git។ សូមកុំសរសេរចុងបញ្ជា keys, tokens ឬខ្សែសង្វាក់ភ្ជាប់ណាមួយដោយដៃនៅក្នុងគំរូឬឯកសារ។
2. **សូមកុំប៉ះ `translations/` ឬ `translated_images/`។** អ៊ីវទាំងនេះត្រូវបានបង្កើតដោយស្វ័យប្រវត្តិដោយ
   សកម្មភាព GitHub ជាភាសាផ្សេង។ កុំស្វែងកែប្រែវាដោយដៃឡើយ; សូមធ្វើការផ្លាស់ប្ដូរផ្នែកគន្លងប្រយោគនៅមេរៀនកម្ពស់លើ។
   ឯកសារត្រឹមតែ។
3. **កុំប្រើគំរូដែលបានលែងប្រើ។** ប្រើ **`gpt-5.1`** សម្រាប់ជជែក/វាយតម្លៃ និង **`gpt-5-codex`** សម្រាប់កូដ។
   កុំ**បញ្ចូល** `gpt-4o`, `gpt-4.1`, ឬគំរូដែលបានដកចេញណាមួយ និងកុំប្រើ *GitHub Models*
   (ដកចេញថ្ងៃទី ៣០ ខែកក្កដា ឆ្នាំ ២០២៦) — គំរូទាំងអស់ត្រូវបានបម្រើតាមរយៈ Microsoft Foundry។
4. **ប្រើផ្ទៃ SDK បច្ចុប្បន្ន។** ឧទាហរណ៍គោលដៅ `agent-framework` (បានចាក់បញ្ចាំងនៅ `requirements.txt`)
   ជាមួយ `FoundryChatClient` និង **Responses API**។ កុំបញ្ចូលបែបបទចាស់
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` ម្តងទៀត។
5. **រក្សាគន្លងពាក្យឱ្យទាន់សម័យ**៖ *Microsoft Foundry* (មិនមែន "Azure AI Foundry" ទេ), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*។

## ការតំឡើង

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

តម្រូវការ៖ **Python 3.12+**, **Azure CLI**, និងការចូលដំណើរការជាប្រព័ន្ធ **Microsoft Foundry**
ជាមួយគំរូស៊េរី GPT-5 ដែលបានដាក់បញ្ចូល។ គ្រប់សម័យរៀន README បង្ហាញអំពីតម្រូវការផ្ទាល់ខ្លួននិងអថេរបរិស្ថានដែល
ត្រូវការ (សូមមើល `.env.example` កម្រិតម៉េរៀងនៅពេលមាន)។

## ការប្រតិបត្តិឧទាហរណ៍

ឧទាហរណ៍ភាគច្រើនរបស់មេរៀនទី ២ បើក **DevUI** មួយក្នុងម៉ាស៊ីនតាមផ្នែកថែទាំដែលផ្ដល់ផលិតផល (ឧទាហរណ៍ ៨០៩០–៨០៩៦); ម៉ាស៊ីនបម្រើ A2A
នៅមេរៀន ៧ ស្តាប់នៅលើផ្នែក ៩០០០។ សូមពិនិត្យឯកសារឬ README របស់គំរូនីមួយៗសម្រាប់ពាក្យបញ្ជា និងផ្នែកថែទាំច្បាស់លាស់។
ដោយសារឧទាហរណ៍ទាក់ទងទៅកាន់ប៉ុស្តិ៍ Foundry ដោយផ្ទាល់វាត្រូវការប័ណ្ណសម្គាល់ `.env` និង `az login` ដែលត្រឹមត្រូវ។

## ការផ្ទៀងផ្ទាត់ការផ្លាស់ប្តូរ

មិនមានសុីវីលមួយណាដែលធ្វើតេស្ទ៍ឯកត្តា; ការផ្ទៀងផ្ទាត់គឺចាស់ជាង + មានសកម្មភាព៖

- **ច្រកចេញ (ត្រូវជោគជ័យមុនបញ្ជូន commit):** បម្រើការប្រែសម្រួល byte-compile សម្រាប់ឧទាហរណ៍ទាំងអស់។
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  នៅ PowerShell របស់ Windows:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **តំណរភ្ជាប់ Markdown:** ការងារ CI `static` ប្រតិបត្តិ `markdown-link-check`
  (ការកំណត់: `.github/workflows/markdown-link-check-config.json`)។ ពិនិត្យមើលតំណថ្មីក្រៅសម្គាល់ណាមួយ
  ដំណោះស្រាយ (HTTP 200)។
- **តេស្តផ្ដើម:** `.github/workflows/smoke-test-hosted-agent.yml` ប្រតិបត្តិសកម្មភាព AI Smoke Test
  លើភ្នាក់ងារផ្ទុករួច (`workflow_dispatch`, OIDC)។ តម្រូវឲ្យមានការចូលប្រើ Azure សម្រាប់ការប្រតិបត្តិភ្នាក់ងារផ្ទាល់។

CI (`static` ការងារ) ស្វែងរកឯកសារ `.py` ដោយស្វ័យប្រវត្តិ ដូច្នេះ ឧទាហរណ៍ថ្មីៗត្រូវបានគ្របដណ្ដប់ដោយគ្មានការកែសម្រួល
  ក្នុងកម្មវិធីធ្វើតេស្ត។ កុំបញ្ជូនកូដដែលបរាជ័យ `py_compile`។

## លំនាំការបញ្ជូនកូដ

- សរសេរការបញ្ជូនកូដផ្តោតលើប្រធានបទជាមួយសារជាក់លាក់ និងបន្ទាន់។
- រួមបញ្ចូលទ្រនាប់អ្នករួមសរសេរនៅលើកូដដែលសហការដោយភ្នាក់ងារ៖
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- មិនត្រូវ commit cache ក៏ដូចជាស្ថានវិជ្ជមាននានា ឬឯកសារ `.env` ដែលបានបង្កើតឡើង (ស្វែងរក git-ignored ទាំងអស់)។

## ស្ថានទីធ្វើការផ្លាស់ប្តូរពិសេស

| ផ្លាស់ប្តូរ | ទីតាំង |
|--------|----------|
| រឿងរ៉ាវវគ្គបង្រៀន / អត្ថបទមេរៀន | `lesson-*/README.md` (មានតែប្រភព — មិនដែលជា `translations/`) |
| កូដអាចដំណើរការ | `lesson-*/**.py`, `setup_vector_store.py` |
| អាស្រ័យទាក់ទង | `requirements.txt` (រក្សាកំណែទាំងត្រឹមត្រូវ) |
| ឯកសារបរិយាយអថេរ Env | `.env.example`, មេរៀន-កម្រិត `.env.example` |
| CI / ការផ្ទៀងផ្ទាត់ static | `.github/workflows/` |
| ជំនាញវគ្គសម្រាប់ជំនួយការពហុបញ្ញា | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->