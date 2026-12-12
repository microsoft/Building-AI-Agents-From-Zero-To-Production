# មេរៀនទី 13៖ ដាក់ឱ្យប្រើប្រាស់ភ្នាក់ងារជាមួយ CI/CD

ក្នុងមេរៀនទី 4 និងទី 5 អ្នកបានដាក់ឱ្យប្រើប្រាស់ភ្នាក់ងារ Developer Onboarding ដោយដៃជាមួយ `azd deploy`។ វាដំណើរការសម្រាប់ការចេញផ្សាយដំបូង។ ប៉ុន្តែវាមិនដំណើរការសម្រាប់លើកទីដប់ទេ៖ គ្មាននរណាចាំថាកំណែណាកំពុងដំណើរការ គ្មាននរណាដំណើរការការត្រួតពិនិត្យឡើងវិញទេ ហើយការផ្លាស់ប្តូរ prompt ដែលមានបញ្ហាក៏ទៅដល់អ្នកប្រើប្រាស់ មុនពេលនរណាម្នាក់បានអានវា។

ក្នុងមេរៀននេះ អ្នកនឹងបង្កើត pipeline សម្រាប់ភ្នាក់ងារដដែលនេះ។ រាល់ pull request នឹងត្រូវបានវាយតម្លៃ។ រាល់ merge នឹងត្រូវបាន build, test, deploy ទៅ staging, smoke test ហើយដាក់ឱ្យប្រើប្រាស់នៅ production តែបន្ទាប់ពីមានមនុស្សម្នាក់អនុម័តប៉ុណ្ណោះ។ អ្នកនឹងទទួលបាន GitHub Actions workflow ដែលអាចចម្លងប្រើបានចំនួនពីរ ឯកសារ smoke test ដែលអាចដំណើរការឡើងវិញលើកុំព្យូទ័រយួរដៃរបស់អ្នក ការវាយតម្លៃតូចមួយ និងសៀវភៅណែនាំសម្រាប់ rollback។

> **ស្ថានភាព:** បានពិនិត្យនៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026។ `azd ai eval` ពាក្យបញ្ជា (ផ្នែកបន្ថែម `azure.ai.evaluations` 1.0.0-beta.2) និង `microsoft/ai-agent-evals` GitHub Action ស្ថិតក្នុងស្ថានភាព **បែតា**, ហើយផ្នែកខ្លះនៃការណែនាំ Learn CI/CD សម្រាប់ hosted agents ត្រូវបានសម្គាល់ថាជា **(កំណែសាកល្បង)**. ពាក្យបញ្ជា និងលទ្ធផលអាចផ្លាស់ប្តូរ។ ទំព័រ Learn មានរាយនៅក្នុង [ប្រភព](#sources).

> **អ្វីដែលបានផ្ទៀងផ្ទាត់:** ការធ្វើតេស្ត offline នៅក្នុង `tests/test_agent_cicd.py` និង `actionlint` បានពិនិត្យ workflow template ទាំងពីរ។ ពាក្យបញ្ជាដែល workflow ដំណើរការត្រូវបានសាកល្បងដោយដៃជាមួយគម្រោង Microsoft Foundry សាកល្បងនៅលើ azd 1.40.2 និង `azure.ai.agents` 1.3.1. **មិនមានការដំណើរការ workflow ដែលបង្ហោះដោយ GitHub ទេ ហើយ `azd pipeline config` មិនត្រូវបានដំណើរការទេ.** បញ្ជីពេញលេញមាននៅក្នុង [អ្វីដែលបានផ្ទៀងផ្ទាត់](#what-is-validated).

## គោលបំណងសិក្សា

បន្ទាប់ពីរៀនមេរៀននេះ អ្នកអាច៖

- ពន្យល់ពីភាពខុសគ្នារវាងការដាក់ឱ្យប្រើប្រាស់ភ្នាក់ងារ និងកម្មវិធីធម្មតា។
- រៀបចំការចូលពី GitHub ទៅ Azure ដោយមិនប្រើពាក្យសម្ងាត់ (OIDC)ហើយដឹងច្បាស់ថា `azd pipeline config` បង្កើតអ្វី។
- ដាក់លក្ខខណ្ឌលើ pull request ដោយផ្អែកលើអត្រាឆ្លងកាត់ការវាយតម្លៃជាមួយ `azd ai eval`.
- ដាក់ឱ្យប្រើប្រាស់ទៅ staging, ធ្វើ smoke test ហើយដាក់ឱ្យប្រើប្រាស់នៅ production ដោយមានការអនុម័ត ដោយមិនបញ្ជូនចរាចរទៅកំណែដែលមិនទាន់បានសាកល្បង។
- ធ្វើ rollback ដោយប្តូរ endpoint ឱ្យចង្អុលទៅកំណែដែលដឹងថាល្អ។
- រក្សា pipeline ឱ្យមានតម្លៃទាប មានសុវត្ថិភាពសម្រាប់ pull request ពី fork និងរឹងមាំប្រឆាំងនឹងការវាយប្រហារលើខ្សែសង្វាក់ផ្គត់ផ្គង់។

## តម្រូវការជាមុន

| អ្នកត្រូវការ | មូលហេតុ |
| --- | --- |
| ភ្នាក់ងារ hosted ពីមេរៀនទី 4 ដែលបានដាក់ឱ្យប្រើប្រាស់យ៉ាងហោចណាស់ម្តង | pipeline នឹងដាក់ឱ្យប្រើប្រាស់ `lesson-4-agentdeployment/hosted-agent`. |
| [មេរៀនទី 3](../lesson-3-agent-evals/README.md) (ការវាយតម្លៃ) | លក្ខខណ្ឌត្រួតពិនិត្យប្រើគំនិតនៃ evaluator ដែលផ្តល់ពិន្ទុដោយចៅក្រមឡើងវិញ។ |
| ឃ្លាំង GitHub ដែលអ្នកអាចគ្រប់គ្រងបាន និងមាន environments | Environments រក្សាទុកការអនុម័ត និងអថេរតាមដំណាក់កាល។ នៅលើគម្រោង GitHub Free environments មានសម្រាប់តែឃ្លាំងសាធារណៈប៉ុណ្ណោះ។ |
| Azure Developer CLI (`azd`) 1.40.2 ឬថ្មីជាងនេះ | template កំណត់ប្រើ 1.40.2។ |
| ផ្នែកបន្ថែម `azure.ai.agents` ដំឡើងវាដោយប្រើ (1.3.1) | ដំឡើងវាដោយប្រើ `azd extension install azure.ai.agents --version 1.3.1`. |
| ផ្នែកបន្ថែម `azure.ai.evaluations` ផ្នែកបន្ថែម (**បែតា**, 1.0.0-beta.2) | ដំឡើងវាដោយប្រើ `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`។ `microsoft.foundry` កញ្ចប់ផ្នែកបន្ថែមមិនរួមបញ្ចូលវាទេ ដូច្នេះសូមដំឡើងវាដាច់ដោយឡែក។ |
| Python 3.13 | ការធ្វើតេស្តរបស់ភ្នាក់ងារមេរៀនទី 4 ដំណើរការលើ 3.13 ក្នុង CI។ |
| GitHub CLI (`gh`) | កំណត់អថេរ និងផ្ទៀងផ្ទាត់ action pin។ |
| `jq` និង `yq` (ស្រេចចិត្ត) | ដំណើរការជំហាន workflow ឡើងវិញលើម៉ាស៊ីនរបស់អ្នក។ template ប្រើច្បាប់ចម្លងដែលមានរួចហើយនៅលើ runner ដែល GitHub បង្ហោះ។ |
| សិទ្ធិបង្កើតការចុះបញ្ជីកម្មវិធី Microsoft Entra និងកំណត់តួនាទីលើគម្រោង Foundry | OIDC ត្រូវការអត្តសញ្ញាណសម្រាប់ pipeline។ សូមសួរអ្នកគ្រប់គ្រង ប្រសិនបើអ្នកមិនអាចធ្វើបាន។ |

template ទាញយកឈ្មោះការដាក់ឱ្យប្រើប្រាស់ម៉ូដែលពីអថេរ `MODEL_DEPLOYMENT` ហើយវគ្គសិក្សាប្រើ `gpt-5.1` សម្រាប់ chat និងសម្រាប់ចៅក្រមវាយតម្លៃ។ ម៉ូដែលត្រូវបានបញ្ឈប់តាមកាលវិភាគដែលបានប្រកាស ដូច្នេះសូមពិនិត្យ [កាលវិភាគបញ្ឈប់ម៉ូដែល](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) មុនពេលជ្រើសរើសការដាក់ឱ្យប្រើប្រាស់សម្រាប់ pipeline ដែលនឹងដំណើរការរយៈពេលច្រើនខែ។

## ភាពខុសគ្នារវាងការដាក់ឱ្យប្រើប្រាស់ភ្នាក់ងារ និងកម្មវិធី

pipeline របស់ភ្នាក់ងារមានដំណាក់កាលដូចកម្មវិធីផ្សេងទៀតដែរ៖ build, test, deploy, release។ អ្វីដែលផ្លាស់ប្តូរគឺអ្វីដែលដំណាក់កាលនីមួយៗអាចធានាបាន។

| ចំណុចពិចារណា | pipeline កម្មវិធីធម្មតា | pipeline ភ្នាក់ងារ |
| --- | --- | --- |
| អត្ថន័យនៃការធ្វើតេស្តជាប់ | ធាតុបញ្ចូលដូចគ្នា លទ្ធផលដូចគ្នា។ អ្នកបញ្ជាក់ឱ្យស្មើគ្នា។ | prompt ដូចគ្នាអាចទទួលបានពាក្យពេចន៍ខុសគ្នារាល់ពេល។ **ករណី smoke test** ប្រើការផ្គូផ្គងអក្សរតូចធំ និងអក្សរធំដោយមិនប្រកាន់ និងមិនតឹងរ៉ឹង ដើម្បីបញ្ជាក់ថាភ្នាក់ងារដំណើរការ និងស្ថិតក្នុងវិសាលភាព។ ចំណែក **ការវាយតម្លៃ** វាយពិន្ទុគុណភាព៖ ម៉ូដែលចៅក្រមវាយតម្លៃចម្លើយលើសំណុំទិន្នន័យ ហើយលក្ខខណ្ឌគឺអត្រាជាប់ មិនមែន «បៃតងទាំងអស់» ទេ។ |
| អ្វីដែលផ្លាស់ប្តូរដោយគ្មាន commit | ស្ទើរតែគ្មានអ្វីទេ៖ dependency ត្រូវបានចាក់សោ។ | ការដាក់ឱ្យប្រើប្រាស់ម៉ូដែល (ត្រូវបានបញ្ឈប់ កូតាផ្លាស់ប្តូរ)ចំណែក endpoint ឧបករណ៍ និងមាតិកា vector store ក៏ផ្លាស់ប្តូរដែរ។ commit ដដែលអាចដំណើរការខុសគ្នានៅសប្តាហ៍ក្រោយ ដូច្នេះសូមដំណើរការការត្រួតពិនិត្យតាមកាលវិភាគផងដែរ ([មេរៀនទី 12](../lesson-12-production-monitoring/README.md)). |
| Deploy ធៀបនឹង release | ការដាក់ឱ្យប្រើប្រាស់គឺជាការចេញផ្សាយ។ | `azd deploy` បង្កើតភ្នាក់ងារកំណែថ្មីដែលមិនអាចកែប្រែបាន **កំណែ**. endpoint របស់ភ្នាក់ងារបម្រើកំណែថ្មីបំផុត លុះត្រាតែអ្នក pin កំណែណាមួយ។ ការចេញផ្សាយគឺជាការផ្លាស់ប្តូរការបញ្ជូន ដូច្នេះសូម pin production ជាមុន។ |
| Rollback | ដាក់ build ចាស់ឱ្យប្រើប្រាស់ឡើងវិញ។ | ប្តូរ endpoint ឱ្យចង្អុលទៅកំណែចាស់។ កំណែនៅតែមានរហូតដល់អ្នកលុបវា ហើយលេខកំណែមិនត្រូវបានប្រើឡើងវិញទេ។ |
| អត្តសញ្ញាណ | អត្តសញ្ញាណសម្រាប់ការដាក់ឱ្យប្រើប្រាស់តែមួយ។ | អត្តសញ្ញាណ pipeline ធ្វើការដាក់ឱ្យប្រើប្រាស់។ អត្តសញ្ញាណផ្ទាល់របស់ភ្នាក់ងារនីមួយៗហៅម៉ូដែល និងឧបករណ៍នៅពេលដំណើរការ។ ផ្តល់តែតួនាទីដែលចាំបាច់ដល់ភ្នាក់ងារនីមួយៗ។ |
| Environments | ជាញឹកញាប់គឺកម្មវិធីមួយដែលមាន slot ច្រើន។ | Learn ណែនាំឱ្យប្រើគម្រោង Foundry មួយក្នុងមួយ environment។ |
| តម្លៃនៃការដំណើរការតេស្ត | នាទី CPU។ | ថូខិនម៉ូដែលផងដែរ។ ការវាយតម្លៃ 5 ជួរប្រើថូខិនចៅក្រមប្រហែល 10 ទៅ 12 ពាន់ ហើយចំណាយពេលប្រហែលមួយនាទីក្នុងការសាកល្បងឡើងវិញសម្រាប់មេរៀននេះ។ |

## អ្វីខ្លះមានក្នុងមេរៀននេះ

| ផ្លូវ | អ្វីដែលវាធ្វើ |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push ទៅ `main`: build និង test, deploy ទៅ staging, smoke test បន្ទាប់មកដាក់ឱ្យប្រើប្រាស់នៅ production ក្រោយពេលទទួលបានការអនុម័ត។ |
| `workflows/evaluate-agent.yml` | លក្ខខណ្ឌ pull request៖ ការត្រួតពិនិត្យ offline សម្រាប់គ្រប់គ្នា និងការវាយតម្លៃផ្ទាល់សម្រាប់ pull request ពីឃ្លាំងដូចគ្នា។ |
| `smoke-cases.json` | ករណី smoke test ចំនួនប្រាំដែលអាចដំណើរការឡើងវិញបាន តាមទម្រង់ដែល workflow smoke test របស់វគ្គសិក្សាប្រើ។ |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | និយមន័យការវាយតម្លៃ និងសំណុំទិន្នន័យប្រាំជួររបស់វា។ |
| `evals/evidence.jq` | បង្កើតវត្ថុតាងពីបញ្ជីអនុញ្ញាត ដើម្បីកុំឱ្យចម្លើយរបស់ភ្នាក់ងារចាកចេញពីការដំណើរការ។ |
| `rollback.md` | សៀវភៅណែនាំ rollback។ |

workflow ស្ថិតនៅក្នុងថតនេះ មិនមែននៅក្នុង `.github/workflows/`ទេ ដូច្នេះវាមិនដំណើរការនៅក្នុងឃ្លាំងវគ្គសិក្សាឡើយ។ ចម្លងវាទៅក្នុងឃ្លាំងផ្ទាល់ខ្លួនរបស់អ្នក ដើម្បីប្រើប្រាស់ ([ជំហានទី 5](#step-5-copy-and-adapt-the-templates)).

## សង្ខេប pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| លក្ខខណ្ឌត្រួតពិនិត្យ | ទីតាំង | បញ្ឈប់ pipeline នៅពេល |
| --- | --- | --- |
| Unit test | `build-test`, `offline-checks` | ការធ្វើតេស្តភ្នាក់ងារណាមួយបរាជ័យ ឬភ្នាក់ងារមិនមានការធ្វើតេស្ត។ |
| `azd ai agent doctor --local-only` | `build-test` | និយមន័យគម្រោង ឬឯកសារវេចខ្ចប់មានបញ្ហា។ មិនចាំបាច់ចូល Azure ទេ។ |
| ករណី smoke test | `deploy-staging`, `promote-production` | កំណែដែលបានដាក់ឱ្យប្រើប្រាស់មិនឆ្លើយតប ឬចេញពីតួនាទីរបស់វា។ |
| អត្រាជាប់ការវាយតម្លៃ | `live-eval` | តិចជាង 80 ភាគរយនៃជួរបានជាប់។ |
| ការអនុម័ត environment | `evaluation`, `production` | អ្នកត្រួតពិនិត្យដែលតម្រូវមិនទាន់បានអនុម័ត។ |
| ការត្រួតពិនិត្យកំណែដែលកំពុងបម្រើ | `promote-production` | endpoint មិនបម្រើកំណែដែលអ្នកទើបដាក់ឱ្យប្រើប្រាស់ទេ។ |

## ជំហានទី 1៖ ដំណើរការការត្រួតពិនិត្យលើម៉ាស៊ីនរបស់អ្នក

ដំណើរការអ្វីដែល `build-test` job ដំណើរការ ដើម្បីកុំឱ្យ pipeline ក្រហមធ្វើឱ្យអ្នកភ្ញាក់ផ្អើល។

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

បន្ទាប់មកដំណើរការការត្រួតពិនិត្យគម្រោង offline។ វាមិនត្រូវការចូលប្រព័ន្ធទេ៖ តម្លៃក្លែងក្លាយត្រូវបានប្រើជំនួសគម្រោង Foundry។

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

ពាក្យបញ្ជាចេញដោយលេខ 0 នៅពេលការត្រួតពិនិត្យយ៉ាងហោចណាស់មួយបានជាប់ ហើយគ្មានការត្រួតពិនិត្យណាបរាជ័យ លេខ 1 នៅពេលការត្រួតពិនិត្យណាមួយបរាជ័យ និងលេខ 2 នៅពេលការត្រួតពិនិត្យទាំងអស់ត្រូវបានរំលង។ `azd env new` ធ្វើឱ្យ environment ថ្មីក្លាយជាលំនាំដើម ដូច្នេះនៅពេលអ្នកបញ្ចប់ សូមលុបថត `.azure/offline` ហើយដំណើរការ `azd env select <your-environment>` ដើម្បីត្រឡប់ទៅ environment ផ្ទាល់ខ្លួនរបស់អ្នកវិញ។

## ជំហានទី 2៖ សាកល្បងករណី smoke test ឡើងវិញ

`smoke-cases.json` មានទម្រង់ដូចគ្នានឹងឯកសារដែល workflow smoke test របស់វគ្គសិក្សាប្រើ។ ករណីនីមួយៗផ្ញើ prompt ទៅកាន់ Responses endpoint របស់ភ្នាក់ងារ ហើយពិនិត្យចម្លើយ៖

| ការអះអាង | អត្ថន័យ |
| --- | --- |
| `status` | ស្ថានភាព HTTP ត្រូវតែត្រូវគ្នា។ |
| `contains_any` | យ៉ាងហោចណាស់ពាក្យមួយត្រូវតែបង្ហាញ។ |
| `contains_all` | ពាក្យទាំងអស់ត្រូវតែបង្ហាញ។ |
| `contains_none` | គ្មានពាក្យណាមួយអាចបង្ហាញបានទេ។ |

ការផ្គូផ្គងមិនប្រកាន់អក្សរតូចធំ ឬអក្សរធំទេ ដូច្នេះអាចទ្រាំទ្រការប្រើពាក្យផ្សេងរបស់ភ្នាក់ងារបាន។ `save_response_id_as` និង `use_previous_response_id` ភ្ជាប់វេនសន្ទនាពីរ ដែលជារបៀបដែល `threading-turn-2` ពិនិត្យថាភ្នាក់ងារចងចាំអ្វីដែលអ្នកបាននិយាយ។

កំណត់ចំនួនករណី smoke test ឱ្យតិច និងចំណាយទាប។ វាបញ្ជាក់ថាភ្នាក់ងារដំណើរការ និងស្ថិតក្នុងវិសាលភាព។ ការវាយតម្លៃជាអ្នកវាយតម្លៃគុណភាព។

pipeline ដំណើរការករណីទាំងនេះដោយប្រើ action `JFolberth/ai-smoketest` ។ អ្នកអាចដំណើរការស្គ្រីប runner ដដែល ដោយ pin ទៅ commit ដូចគ្នា ពីកុំព្យូទ័រយួរដៃរបស់អ្នក។ ដំបូងដាក់ឱ្យប្រើប្រាស់ភ្នាក់ងារ ហើយអានកំណែដែលវាបានបង្កើត៖

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

លទ្ធផល `show` រួមមាន ID ដូច្នេះសូមអានតែវាលដែលអ្នកត្រូវការ៖ `name`, `version` និង `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

ជំនួស `--agent-version 1` ដោយកំណែដែល `show` បានរាយការណ៍។ ទុកទង់ចោលដើម្បីសាកល្បងកំណែដែល endpoint កំពុងបម្រើ។ កំណត់ `FOUNDRY_PROJECT_ENDPOINT` ទៅជា `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`។ លុប `smoke-tests.py` នៅពេលអ្នករួចរាល់។ វាជាច្បាប់ចម្លងដែលបានទាញយក មិនមែនជាផ្នែកនៃមេរៀនទេ។

## ជំហានទី 3៖ ឱ្យ GitHub ចូល Azure ដោយគ្មានសោសម្ងាត់

OpenID Connect (OIDC) អនុញ្ញាតឱ្យ workflow ប្តូរថូខិន GitHub ដែលមានអាយុខ្លីទៅជាថូខិន Azure។ អ្នកមិនរក្សាទុកពាក្យសម្ងាត់ទេ។ Azure ជឿទុកចិត្តលើ **ព័ត៌មានសម្ងាត់សហព័ន្ធ** ដែលបញ្ជាក់ថា៖ ថូខិនពីឃ្លាំងនេះ ជាមួយ subject នេះ អាចដើរតួជាកម្មវិធីនេះបាន។ action `azure/login` ធ្វើការប្តូរថូខិន។ `azd config set auth.useAzCliAuth true` បន្ទាប់មកធ្វើឱ្យ azd ប្រើសម័យ Azure CLI នោះឡើងវិញ។

អ្នកមានវិធីពីរយ៉ាងក្នុងការបង្កើតអត្តសញ្ញាណ៖

| | `azd pipeline config` | ដោយដៃ (portal ឬ `az`) |
| --- | --- | --- |
| កម្រិតខិតខំ | ពាក្យបញ្ជាអន្តរកម្មមួយ។ | ជំហានច្រើនជាង។ |
| តួនាទី | តាមលំនាំដើម ផ្តល់តួនាទី Contributor និង User Access Administrator។ `--principal-role` ផ្លាស់ប្តូរតួនាទី។ | អ្នកផ្តល់តួនាទីដែល Learn រាយបញ្ជី៖ **Foundry User** និង **Contributor** លើគម្រោង Foundry។ |
| ព័ត៌មានសម្ងាត់សហព័ន្ធ | មានតែ subject សាខា និង pull request ប៉ុណ្ណោះ។ | មួយសម្រាប់ subject នីមួយៗដែលអ្នកប្រើ រួមទាំង environments។ |
| អថេរ | សរសេរអថេរឃ្លាំង។ | អ្នកសរសេរវាដោយខ្លួនឯង។ |
| សមស្របសម្រាប់ | ការរៀនក្នុង subscription សាកល្បង។ | subscription ដែលប្រើរួមគ្នា និង production។ |

### អ្វីដែល `azd pipeline config` ធ្វើ

`azd pipeline config` គឺជាដំណើរការអន្តរកម្ម។ វាមិនអាចដំណើរការជាមួយ `--no-prompt`បានទេ ទោះបី azd បើករបៀបគ្មានការជំរុញដោយស្វ័យប្រវត្តិក្នុង CI ក៏ដោយ។ ដោយសារវាផ្លាស់ប្តូរ tenant របស់អ្នក មេរៀននេះ **មិនបាន** ដំណើរការវាទេ។ ការពិពណ៌នាខាងក្រោមយកពីជំនួយពាក្យបញ្ជា និងកូដប្រភព azd 1.40.2។

```bash
azd pipeline config
```

ពាក្យបញ្ជា៖

1. បង្កើត ឬប្រើឡើងវិញនូវ (`--principal-id`, `--principal-name`)ការចុះបញ្ជីកម្មវិធី Microsoft Entra និង service principal។
2. កំណត់តួនាទីឱ្យវា។ តាមលំនាំដើមគឺ Contributor និង User Access Administrator លើ subscription របស់អ្នក ដែលលើសពីតម្រូវការរបស់ pipeline ដាក់ឱ្យប្រើប្រាស់យ៉ាងច្រើន។
3. បន្ថែមព័ត៌មានសម្ងាត់សហព័ន្ធជាមួយ issuer `https://token.actions.githubusercontent.com` និង audience `api://AzureADTokenExchange`។ subject គឺ `repo:<owner>/<repo>:pull_request`, សាខាបច្ចុប្បន្នរបស់អ្នក និង `main`.
4. កំណត់ repository **អថេរ**, មិនមែនជាសម្ងាត់ទេ៖ `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` និង `AZURE_CLIENT_ID`។ ID ទាំងនេះមិនមែនជាព័ត៌មានសម្ងាត់ទេ។ សម្ងាត់មានតែនៅក្នុង `pipeline.secrets` នៅក្នុង `azure.yaml`.
5. បន្ថែមឯកសារ `.github/workflows/azure-dev.yml` ចាប់ផ្តើម នៅពេលឃ្លាំងរបស់អ្នកមិនទាន់មានឯកសារនេះ។ វាមិនបាន pin ហើយមាន `id-token: write`កម្រិតកំពូល ដូច្នេះសូមប្រើ template របស់មេរៀននេះជំនួសវិញ។

វា **មិន** បង្កើតលិខិតសម្គាល់សហព័ន្ធសម្រាប់បរិស្ថាន GitHub ទេ។ ប្រសិនបើអ្នកប្រើ azd ជំនាន់ចាស់ ហើយប៉ារ៉ាម៉ែត្រ Bicep ឬ Terraform របស់អ្នកមានសញ្ញាសម្រង់ សញ្ញា backslash ឬបន្ទាត់ថ្មី សូមដំណើរការវាម្តងទៀតបន្ទាប់ពីធ្វើបច្ចុប្បន្នភាពទៅ azd 1.40.2 ព្រោះការចេញផ្សាយនេះបានផ្លាស់ប្តូររបៀបរក្សាទុកតម្លៃទាំងនោះ (សូមមើលកំណត់ចំណាំការចេញផ្សាយនៅក្នុង [ប្រភព](#sources)).

កុំប្រើ `--auth-type client-credentials` សម្រាប់ pipeline នេះ។ វាបង្កើតសម្ងាត់ដែលមានអាយុកាលយូរ ដែលជាអ្វីដែល OIDC ជៀសវាងបានយ៉ាងច្បាស់។

### បន្ថែមលិខិតសម្គាល់បរិស្ថាន

ការងារដែលប្រកាស `environment:` ទទួលបានប្រធានបទ OIDC `repo:<owner>/<repo>:environment:<name>`។ បរិស្ថាននីមួយៗក្នុងចំណោមបរិស្ថានទាំងបីនៅក្នុងគំរូ ត្រូវការលិខិតសម្គាល់សហព័ន្ធផ្ទាល់ខ្លួន៖

| ការងារ | បរិស្ថាន | ប្រធានបទ |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

រក្សាទុកវាជា `credential-production.json`បន្ទាប់មកធ្វើម្តងទៀតសម្រាប់ពីរផ្សេងទៀត ដោយប្រើឈ្មោះ និងប្រធានបទផ្ទាល់ខ្លួនរបស់វា។ ជំហាននេះមិនត្រូវបានដំណើរការសម្រាប់មេរៀននេះទេ៖

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

បន្ទាប់មកផ្ដល់តួនាទីដែល Learn រាយបញ្ជីសម្រាប់ការដាក់ពង្រាយកូដដល់អត្តសញ្ញាណនេះ **Foundry User** និង **Contributor**, លើគម្រោង Foundry គោលដៅ។ កំណត់វិសាលភាពការផ្ដល់តួនាទីទៅត្រឹមគម្រោង មិនមែនការជាវទេ។ ការដាក់ពង្រាយកុងតឺន័រត្រូវការតួនាទី Azure Container Registry បន្ថែម។ ប្រើគម្រោង Foundry ផ្សេង និងគួរប្រើអត្តសញ្ញាណផ្សេងសម្រាប់ផលិតកម្មផងដែរ។

## ជំហានទី 4៖ បង្កើតបរិស្ថាន និងអថេរ

បង្កើតបរិស្ថាននៅក្នុង **Settings** > **Environments**:

| បរិស្ថាន | ប្រើដោយ | ការការពារ |
| --- | --- | --- |
| `evaluation` | ការវាយតម្លៃផ្ទាល់របស់ pull request | អ្នកពិនិត្យដែលត្រូវការ។ pull request ពីឃ្លាំងតែមួយអាចកែសម្រួលឯកសារ workflow បាន ដូច្នេះការអនុម័តនេះគឺជាវិធានការគ្រប់គ្រងដែលរារាំងកូដដែលមិនទាន់បានពិនិត្យ មិនឱ្យចូលប្រើ Azure។ |
| `staging` | ដាក់ពង្រាយទៅ staging | សាខាសម្រាប់ដាក់ពង្រាយ៖ `main` ប៉ុណ្ណោះ។ |
| `production` | ផ្សព្វផ្សាយទៅ production | អ្នកពិនិត្យដែលត្រូវការ (រហូតដល់ប្រាំមួយនាក់), **ទប់ស្កាត់ការពិនិត្យដោយខ្លួនឯង**, សាខាសម្រាប់ដាក់ពង្រាយ៖ `main` ប៉ុណ្ណោះ។ |

របស់ការងារ `environment:` កំណត់ថាវាអានអថេរ និងសម្ងាត់របស់បរិស្ថានណា ហើយសម្ងាត់របស់បរិស្ថាននឹងទៅដល់ការងារបានតែក្រោយការអនុម័តត្រូវបានឆ្លងកាត់ប៉ុណ្ណោះ។ នេះហើយជាមូលហេតុដែលគំរូអានតម្លៃ Foundry ពីបរិស្ថាននីមួយៗ។ ករណីលើកលែងតែមួយគឺ `AGENT_EVAL_ENABLED`៖ `live-eval` របស់ការងារ `if:` ត្រូវបានវាយតម្លៃមុនពេលស្គាល់បរិស្ថានរបស់វា ដូច្នេះការកំណត់ប្ដូរនោះត្រូវតែជា **ឃ្លាំងកូដ** អថេរ។

បន្ថែមអថេរទាំងនេះទៅក្នុង **នីមួយៗ** បរិស្ថាន ដោយប្រើតម្លៃផ្ទាល់ខ្លួនរបស់បរិស្ថាននោះ។ ប្រើ `gh variable set` ឬទំព័រការកំណត់៖

| ឈ្មោះ | តម្លៃ |
| --- | --- |
| `AZURE_CLIENT_ID` | របស់ការចុះឈ្មោះកម្មវិធី (ម៉ាស៊ីនភ្ញៀវ) ID។ |
| `AZURE_TENANT_ID` | ID អ្នកជួល Entra របស់អ្នក។ |
| `AZURE_SUBSCRIPTION_ID` | ការជាវដែលមានគម្រោង Foundry។ |
| `AZURE_LOCATION` | តំបន់របស់គម្រោង ឧទាហរណ៍ `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID ធនធាន Azure របស់គម្រោង, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | ឈ្មោះការដាក់ពង្រាយម៉ូដែលក្នុងគម្រោងនោះ ឧទាហរណ៍ `gpt-5.1`. |
| `VECTOR_STORE_ID` | vector store ដែលភ្នាក់ងារ Lesson 4 ស្វែងរក។ |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

បន្ទាប់មកបើកការវាយតម្លៃផ្ទាល់។ វាត្រូវបានបិទ លុះត្រាតែអ្នកកំណត់អថេរឃ្លាំងកូដនេះ៖

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### សម្ងាត់ ឬអថេរ?

| តម្លៃ | រក្សាទុកជា | មូលហេតុ |
| --- | --- | --- |
| ID ម៉ាស៊ីនភ្ញៀវ អ្នកជួល និងការជាវ | អថេរ (ឬសម្ងាត់បរិស្ថាន ប្រសិនបើអង្គភាពរបស់អ្នកចូលចិត្តប្រើបែបនេះ) | ពួកវាសម្គាល់អត្តសញ្ញាណ។ វាមិនមែនជាលិខិតសម្គាល់ទេ៖ ប្រធានបទរបស់លិខិតសម្គាល់សហព័ន្ធជាអ្នកកំណត់ថានរណាអាចចូលបាន។ គំរូអាន `secrets.X || vars.X`ដូច្នេះប្រើជម្រើសណាមួយក៏បាន។ |
| ចំណុចបញ្ចប់ Foundry, ID គម្រោង, ឈ្មោះម៉ូដែល | អថេរ | ការកំណត់រចនាសម្ព័ន្ធ។ |
| ពាក្យសម្ងាត់ សោ សម្ងាត់ម៉ាស៊ីនភ្ញៀវ | គ្មានកន្លែងណាទេ។ | OIDC លុបបំបាត់តម្រូវការទាំងនេះ។ ប្រសិនបើអ្នកបន្ថែមមួយ សូមរក្សាទុកវាជាសម្ងាត់បរិស្ថាន ហើយកុំបង្ហាញវាដាច់ខាត។ |

## ជំហានទី 5៖ ចម្លង និងកែសម្រួលគំរូ

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

កែប្រែចំណុចទាំងនេះមុនពេល push៖

| ទីតាំង | អ្វី |
| --- | --- |
| `env:` នៅផ្នែកខាងលើនៃឯកសារនីមួយៗ | `AGENT_DIR`, `SERVICE` (ឈ្មោះសេវាកម្មនៅក្នុង `azure.yaml`), `SMOKE_CASES`និងកំណែដែលបានខ្ទាស់។ |
| `paths:` តម្រង | តម្រងមិនអាចអាន `env`បានទេ ដូច្នេះកែផ្លូវដែលសរសេរជាតម្លៃថេរផងដែរ។ |
| `PASS_RATE`, `MAX_ROWS` | កម្រិតកំណត់របស់ gate និងដែនកំណត់ទំហំសំណុំទិន្នន័យនៅក្នុង `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` និងសំណុំទិន្នន័យផ្ទាល់ខ្លួនរបស់អ្នក។ |

action នីមួយៗក្នុងគំរូត្រូវបានខ្ទាស់ទៅ commit SHA ពេញលេញ ដោយមានកំណែនៅក្នុងមតិយោបល់ខាងចុង។ ពិនិត្យមើល pin នីមួយៗដោយខ្លួនឯង។ ពាក្យបញ្ជានេះបង្ហាញ commit ដែល tag ចង្អុលទៅ៖

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

សម្រាប់ `actions/checkout` នៅ `v7.0.1` វាបង្ហាញ `3d3c42e5aac5ba805825da76410c181273ba90b1`ដែលជាតម្លៃនៅក្នុងគំរូ។

## របៀបដែល workflow ដាក់ពង្រាយដំណើរការ

`deploy-hosted-agent.yml` ដំណើរការនៅពេល push ទៅ `main` ដែលមានការផ្លាស់ប្ដូរភ្នាក់ងារ ករណី smoke test ឬ workflow និងតាមការបញ្ជាផងដែរ។ តម្លៃ `permissions` កម្រិតកំពូលរបស់វាគឺទទេ។ ការងារនីមួយៗស្នើសុំតែសិទ្ធិដែលខ្លួនត្រូវការ ហើយមានតែការងារដាក់ពង្រាយពីរប៉ុណ្ណោះដែលទទួលបាន `id-token: write`.

### បង្កើត និងសាកល្បង

`build-test` មិនមានសិទ្ធិចូលប្រើ Azure ទេ។ វាដំឡើង dependency របស់ភ្នាក់ងារ ដំណើរការតេស្តឯកតា (ហើយបរាជ័យប្រសិនបើគ្មានតេស្ត ព្រោះ pipeline ដែលគ្មានតេស្តមិនអាចទប់ស្កាត់អ្វីបានទេ)ធ្វើសុពលកម្ម `smoke-cases.json` ដោយប្រើ `jq`បន្ទាប់មកដំណើរការ `azd ai agent doctor --local-only` ដោយប្រើតម្លៃកន្លែងដាក់។

### ដាក់ពង្រាយទៅ staging

`deploy-staging` ដំណើរការក្នុងបរិស្ថាន `staging` ម្ដងមួយ (`cancel-in-progress: false`ដូច្នេះការដំណើរការថ្មីជាងនឹងរង់ចាំ ជំនួសឱ្យការកាត់ផ្ដាច់ការដាក់ពង្រាយពាក់កណ្ដាលផ្លូវ)។ វាចូលប្រព័ន្ធដោយប្រើ OIDC បន្ទាប់មក៖

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` ដំណើរការលើ runner ថ្មី ដូច្នេះ workflow កំណត់តម្លៃទាំងអស់ដែល `azure.yaml` ត្រូវការ៖ អ្នកជួល ចំណុចបញ្ចប់និង ID គម្រោង ការដាក់ពង្រាយម៉ូដែល និង vector store។ Workflow សរសេរលទ្ធផល `show` ទៅឯកសារមួយនៅក្រោម `$RUNNER_TEMP` ហើយបង្ហាញតែកំណែ និងស្ថានភាពប៉ុណ្ណោះ។ ស្ថានភាពត្រូវតែជា `active`។ បន្ទាប់មក smoke test ដំណើរការលើកំណែនោះតែមួយគត់។

មុនពេលដាក់ពង្រាយ workflow ធានាថា `azure.yaml` ត្រូវបានរាយនៅក្នុង `.agentignore`របស់ភ្នាក់ងារ។ azd វេចខ្ចប់ `azure.yaml` ជាមួយកូដ លុះត្រាតែអ្នកដកវាចេញ ហើយការងារ production កែសម្រួល `azure.yaml` នៅក្នុង workspace របស់ runner។ បើមិនដកវាចេញទេ ការផ្លាស់ប្ដូរការបញ្ជូននឹងផ្លាស់ប្ដូរកញ្ចប់ ហើយបង្កើតកំណែថ្មី។

### ផ្សព្វផ្សាយទៅ production

`promote-production` រង់ចាំអ្នកពិនិត្យ។ អ្នកពិនិត្យអាចអនុម័តជាច្រើនម៉ោងក្រោយពេល push ដូច្នេះការងារចាប់ផ្ដើមដោយមានការត្រួតពិនិត្យ៖ ប្រសិនបើ `main` មាន commit ថ្មីជាង commit ដែលការដំណើរការនេះបានបង្កើត វានឹងឈប់។ សូមអនុម័តការដំណើរការថ្មីជាងនោះជំនួសវិញ។ បន្ទាប់មក៖

1. **ស្វែងរកកំណែដែល production កំពុងបម្រើឥឡូវនេះ.** runner ថ្មីមិនមានស្ថានភាព azd សម្រាប់ភ្នាក់ងារទេ ដូច្នេះការងារស្នើ REST API របស់ Foundry ឱ្យប្រាប់ថាចំណុចបញ្ចប់កំពុងបម្រើកំណែណា។ 404 មានន័យថានេះជាការចេញផ្សាយដំបូង។
2. **ខ្ទាស់ production ទៅកំណែនោះ.** ចំណុចបញ្ចប់ប្រើកំណែថ្មីបំផុត លុះត្រាតែមានឧបករណ៍ជ្រើសរើសកំណែកំណត់ផ្សេង ហើយ `azd deploy` អនុវត្តឧបករណ៍ជ្រើសរើសនៅក្នុង `azure.yaml`។ ដូច្នេះការងារសរសេរច្បាប់ចរាចរណ៍ 100 ភាគរយសម្រាប់កំណែបច្ចុប្បន្នទៅក្នុង `azure.yaml`បន្ទាប់មកដំណើរការ `azd ai agent endpoint update "$SERVICE" --force --no-prompt` និងពិនិត្យលទ្ធផលដោយប្រើ `azd ai agent endpoint show "$SERVICE" -o json`។ គ្មានកំណែថ្មីត្រូវបានបង្កើតទេ។
3. **ដាក់ពង្រាយបេក្ខជន.** `azd deploy --no-prompt` បង្កើតកំណែថ្មី។ Production នៅតែបម្រើកំណែដែលបានខ្ទាស់ដដែល។
4. **សាកល្បងបេក្ខជនដោយប្រើ smoke test** តាមរយៈ session ដែលបានខ្ទាស់កំណែ។ Session ដែលបានខ្ទាស់នឹងនៅលើបេក្ខជន ខណៈ compute របស់វាដំណើរការ។ បន្ទាប់ពីអស់ពេលទំនេរ (15 នាទីតាមលំនាំដើម) វានឹងបន្តនៅលើកំណែរបស់ចំណុចបញ្ចប់។
5. **ផ្សព្វផ្សាយ.** សរសេរច្បាប់ចរាចរណ៍ 100 ភាគរយសម្រាប់បេក្ខជន ហើយដំណើរការ `endpoint update` ម្ដងទៀត។
6. **ផ្ទៀងផ្ទាត់.** សំណើថ្មីដោយគ្មាន session ត្រូវត្រឡប់មកពីកំណែដែលបានផ្សព្វផ្សាយ។ ចម្លើយបង្ហាញកំណែនោះនៅក្នុង `agent_reference.version`.
7. **ធ្វើ smoke test ម្ដងទៀត តាមរបៀបដែលអតិថិជនឃើញវា**, ដោយគ្មានកំណែ។
8. **ត្រឡប់ក្រោយពេលបរាជ័យ.** ប្រសិនបើជំហានណាមួយក្រោយការផ្សព្វផ្សាយបរាជ័យ ការងារនឹងខ្ទាស់ទៅកំណែមុនម្ដងទៀត។ វាមិនលុបបេក្ខជនទេ។ សូមមើល [rollback.md](rollback.md).

មានចំណុចសំខាន់បី ហើយការសាកល្បងឡើងវិញសម្រាប់មេរៀននេះបានសង្កេតឃើញចំណុចនីមួយៗ៖

- ឧបករណ៍ជ្រើសរើសគឺជាតម្លៃថេរ។ azd មិនពង្រីក `${VAR}` នៅក្នុង `agentEndpoint`ទេ ដូច្នេះការងារកែសម្រួលឯកសារនៅក្នុង workspace របស់ runner។ ការកែប្រែនេះមិនត្រូវបាន commit ទេ។
- ឧបករណ៍ជ្រើសរើសទទួលយកច្បាប់តែមួយនៅ 100 ភាគរយ។ ការបែងចែកជាពីរច្បាប់ត្រូវបានបដិសេធដោយ HTTP 400 ដូច្នេះគំរូបញ្ជូនចរាចរណ៍ទាំងអស់ទៅកាន់កំណែតែមួយ។
- ការចេញផ្សាយដំបូងមិនអាចដាក់ឱ្យឆ្លង gate បានទេ។ គ្មានអ្វីឱ្យខ្ទាស់ ហើយឧបករណ៍ជ្រើសរើសលំនាំដើមបម្រើកំណែថ្មីបំផុត។ ការអនុម័ត និង smoke test នៅ staging នៅតែជួយការពារវា។

## ជំហានទី 6៖ ដាក់ gate លើ pull request ដោយប្រើការវាយតម្លៃ

`evaluate-agent.yml` មានការងារពីរ។

**`offline-checks`** ដំណើរការសម្រាប់ pull request ទាំងអស់ រួមទាំងពី fork ផងដែរ។ វាដំណើរការតេស្តរបស់ភ្នាក់ងារ ធ្វើសុពលកម្ម smoke test ពិនិត្យថានិយមន័យការវាយតម្លៃមានគោលដៅភ្នាក់ងារមួយ និង evaluator យ៉ាងតិចមួយ ហើយបរាជ័យប្រសិនបើសំណុំទិន្នន័យទទេ មានជួរដែលគ្មាន `query`ឬមានច្រើនជាង `MAX_ROWS` ជួរ។ វាមិនចំណាយ token ទេ។

**`live-eval`** ដំណើរការតែក្នុងករណីដែលលក្ខខណ្ឌទាំងអស់នេះពិត៖ អថេរឃ្លាំងកូដ `AGENT_EVAL_ENABLED` គឺ `true`pull request មកពីឃ្លាំងកូដដូចគ្នា វាមិនមែនជា draft ហើយអ្នកនិពន្ធមិនមែនជា Dependabot។ pull request ពី fork និង Dependabot មិនទទួលបានសម្ងាត់ ឬ token OIDC ទេ ដូច្នេះវាមិនអាចទៅដល់ការងារនោះបានឡើយ។ ការងារនេះ៖

1. ដាក់ពង្រាយកូដរបស់ pull request ជា **ភ្នាក់ងារបណ្ដោះអាសន្ន** ដែលមានឈ្មោះ `<agent>-pr<number>-<run id>`ដោយផ្ដល់ឈ្មោះថ្មីដល់សេវាកម្មនៅក្នុងច្បាប់ចម្លងរបស់ runner នៃ `azure.yaml`។ pull request នីមួយៗសាកល្បងកូដផ្ទាល់ខ្លួន ហើយមិនប៉ះពាល់ដល់ភ្នាក់ងារពិតទេ។
2. សាកល្បងភ្នាក់ងារបណ្ដោះអាសន្នដោយ smoke test។ សំណើថោកៗចំនួនប្រាំបញ្ជាក់ថាការដាក់ពង្រាយដំណើរការ មុនពេលការវាយតម្លៃចំណាយ token របស់អ្នកវិនិច្ឆ័យ។
3. ចុះឈ្មោះការវាយតម្លៃដោយប្រើឈ្មោះដែលមានតែមួយសម្រាប់ការដំណើរការនេះ ចាប់ផ្ដើមវា ហើយរង់ចាំ៖

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. បង្កើត artifact **ភស្តុតាង** ដោយប្រើ `evals/evidence.jq`សរសេរតារាងសង្ខេបទៅក្នុងការងារ ហើយបរាជ័យលើ check ប្រសិនបើ gate បរាជ័យ។
5. តែងតែធ្វើ ទោះបីបរាជ័យ ឬត្រូវបានបោះបង់ក៏ដោយ ដោយលុបការវាយតម្លៃ និងភ្នាក់ងារបណ្ដោះអាសន្ន៖

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### របៀបគណនាអត្រាជាប់

`--fail-on "pass-rate=0.8"` ចែកចំនួនជួរដែលជាប់ដោយចំនួនជួរសរុប។ ជួរដែលបរាជ័យ មានកំហុស ឬត្រូវបានរំលង សុទ្ធតែរាប់បញ្ចូលក្នុងចំនួនដែលប៉ះពាល់ដល់ការដំណើរការ ដូច្នេះជួរដែលខូចមួយមានផលប៉ះពាល់ដូចចម្លើយខុសមួយ។

និយមន័យនៅក្នុង `evals/azure.eval.yaml` ប្រើ evaluator ដែលមានស្រាប់ `builtin.relevance` ដែលដាក់ពិន្ទុចម្លើយនីមួយៗពី 1 ដល់ 5។ ជួរមួយជាប់នៅពេលពិន្ទុរបស់វាដល់កម្រិតកំណត់របស់ evaluator ដែលស្មើ 3 លុះត្រាតែអ្នកកំណត់ `initializationParameters.threshold`។ ការសាកល្បងឡើងវិញបានបញ្ជាក់ថាកម្រិតកំណត់តាម evaluator នីមួយៗត្រូវបានអនុវត្ត។ ម៉ូដែលអ្នកវិនិច្ឆ័យមកពី `MODEL_DEPLOYMENT`ដូច្នេះការដំណើរការមិនត្រូវការការដាក់ពង្រាយផ្សេងទៀតទេ។

មានចំណុចពីរដែលធ្វើឱ្យការសាកល្បងឡើងវិញចំណាយពេល៖

- **ផ្គូផ្គងចម្លើយទៅ `{{sample.output_text}}`.** ការផ្គូផ្គងលំនាំដើមបញ្ជូនទៅ `sample.output_items`ដែលបង្កកំហុសលើជួរដែលភ្នាក់ងារហៅឧបករណ៍ MCP ដែលបង្ហោះ។ ជួរដែលមានកំហុសត្រូវបានរាប់បញ្ចូលក្នុងអត្រាជាប់។
- **ប្រើឈ្មោះការវាយតម្លៃ មិនមែន ID របស់វា សម្រាប់ការដំណើរការដំបូង.** `azd ai eval run start` ត្រូវការ `--eval <name>` និង `--path`។ `create` របស់ runner ថ្មីតែងតែបង្កើតក្រុមវាយតម្លៃថ្មី ដែលជាមូលហេតុដែលការដំណើរការនីមួយៗមានឈ្មោះផ្ទាល់ខ្លួន ហើយលុបវាចោល។

### កូដចេញ

Learn បញ្ជាក់ថាពាក្យបញ្ជាចេញលេខ 1 សម្រាប់ការរំលោភគុណភាព និងបញ្ហាប្រតិបត្តិការ។ ក្នុងការសាកល្បងឡើងវិញ azd 1.40.2 ជាមួយ `azure.ai.evaluations` 1.0.0-beta.2 ចេញលេខ **2** សម្រាប់ការរំលោភគុណភាព និង **1** សម្រាប់កំហុសប្រតិបត្តិការ។ Workflow ចាត់ទុកកូដចេញដែលមិនមែនសូន្យទាំងអស់ថាជាការបរាជ័យ ដូច្នេះវាមិនពឹងផ្អែកលើភាពខុសគ្នានេះទេ។ ស្គ្រីបផ្ទាល់ខ្លួនរបស់អ្នកក៏គួរធ្វើដូចគ្នា។

### អ្វីដែលភស្តុតាងមានផ្ទុក

ការនាំចេញដើមមានចម្លើយពេញលេញរបស់ភ្នាក់ងារ តំណរបាយការណ៍ និងឈ្មោះអ្នកប្រើ ដូច្នេះលំហូរការងារមិនដែលផ្ទុកវាឡើងទេ។ `evals/evidence.jq` ចម្លងតែបញ្ជីអនុញ្ញាតប៉ុណ្ណោះ៖ ការកំណត់ gate ស្ថានភាព និងចំនួននៃការដំណើរការ ការប្រើប្រាស់ថូខឹន ហើយសម្រាប់ជួរនីមួយៗមានសំណួរ កំណែភ្នាក់ងារ កម្មវិធីវាយតម្លៃ ពិន្ទុ កម្រិតកំណត់ ស្លាក និងហេតុផលរបស់អ្នកវិនិច្ឆ័យដែលកាត់ឱ្យនៅត្រឹម 300 តួអក្សរ។ ហេតុផលអាចដកស្រង់ពាក្យមួយចំនួនពីចម្លើយ ដូច្នេះចាត់ទុកឯកសារនេះថាមានព័ត៌មានរសើប។ វាត្រូវបានរក្សាទុករយៈពេល 14 ថ្ងៃ។ ឯកសារដើមត្រូវបានលុបក្នុងជំហានសម្អាត។

### ដំណើរការ gate ដោយខ្លួនឯង

មុនពេលអ្នកទុកចិត្ត CI សូមដំណើរការ gate លើភ្នាក់ងារដែលបានដាក់ពង្រាយរបស់អ្នក។ `evals/azure.eval.yaml` គោលដៅ `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

យក `<run-id>` ពី `run start` លទ្ធផល។ បញ្ជូនកូដចេញរបស់ gate ទៅ `--arg gate_exit`. `export.json` មានចម្លើយពេញលេញ និងតំណរបាយការណ៍ ដូច្នេះវាត្រូវបានមិនរាប់បញ្ចូលពី Git។ លុបវាចោលនៅពេលអ្នករួចរាល់។ នៅលើ PowerShell សូមជំនួស `"$FOUNDRY_PROJECT_ENDPOINT"` ដោយ `$env:FOUNDRY_PROJECT_ENDPOINT` ហើយប្រើ `cd lesson-13-agent-cicd\evals`.

### ជម្រើសផ្សេងៗ (បេតា)

Learn ក៏ពិពណ៌នាអំពី `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)ដែលទទួលយកលេខសម្គាល់ភ្នាក់ងារជា `name:version`។ វាជា **បេតា**, វាជាស្លាកដែលអាចផ្លាស់ប្តូរបាន ហើយមេរៀននេះមិនបានដំណើរការវាទេ។ ប្រសិនបើអ្នកយកវាមកប្រើ សូមកំណត់វាទៅ commit ដែលបានពិនិត្យរួច ដូចគ្រប់ action ផ្សេងទៀតនៅទីនេះ។

### ចំណាំអំពី Evals API

OpenAI Python SDK បង្ហាញសេចក្តីជូនដំណឹងថា Evals API របស់ OpenAI platform ត្រូវបានលែងប្រើ ហើយនឹងបិទនៅថ្ងៃទី 30 ខែវិច្ឆិកា ឆ្នាំ 2026។ ការដំណើរការវាយតម្លៃសម្រាប់មេរៀននេះនៅតែជោគជ័យនៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 ហើយទំព័រ Learn សម្រាប់ `azd ai eval` និង GitHub Action ដែលបានពិនិត្យនៅថ្ងៃនោះ មិនបាននិយាយពីការលែងប្រើនេះទេ។ មេរៀននេះប្រើ `azd ai eval`ដែលជា​វិធីសាស្ត្រដែល Learn ណែនាំសម្រាប់ pipelines។ សូមអានទំព័រ Learn ឡើងវិញនៅក្នុង [ប្រភព](#sources) មុនពេលអ្នកយកវាទៅប្រើបន្ត ហើយតាមដានការផ្លាស់ប្តូរ។

## ការការពារសាខា

ការពារ `main` ក្នុង **ការកំណត់** > **សាខា** (ឬសំណុំច្បាប់):

- តម្រូវឱ្យមាន pull request មុនពេលបញ្ចូល ហើយតម្រូវឱ្យមានការអនុម័តពី Code Owners។ បន្ថែមធាតុ `CODEOWNERS` សម្រាប់ `.github/workflows/` ដើម្បីឱ្យការផ្លាស់ប្តូរលំហូរការងារត្រូវបានពិនិត្យដោយអ្នកដែលទទួលខុសត្រូវលើ pipeline។
- តម្រូវឱ្យមានការត្រួតពិនិត្យស្ថានភាព **ការត្រួតពិនិត្យក្រៅបណ្តាញ** និង **វាយតម្លៃភ្នាក់ងាររបស់ pull request**.
- តម្រូវឱ្យសាខាទាន់សម័យមុនពេលបញ្ចូល។
- ទប់ស្កាត់ការបង្ខំរុញ និងការលុប។

ការងារដែលត្រូវការ ហើយត្រូវបាន **រំលង** បង្ហាញ `Success` ហើយមិនរារាំងការបញ្ចូលទេ។ នេះជាមូលហេតុដែល pull request ពី fork, pull request ជាសេចក្តីព្រាង និងករណីដែលមិនបានកំណត់ `AGENT_EVAL_ENABLED` អាចឆ្លងកាត់ gate ផ្ទាល់បាន។ សម្រាប់ការរួមចំណែកពី fork សូមពិនិត្យការផ្លាស់ប្តូរ រួចរុញសាខាទៅកាន់ឃ្លាំងរបស់អ្នក ដើម្បីឱ្យ pull request មកពីឃ្លាំងតែមួយ ហើយដំណើរការ gate។ ចាត់ទុកការខ្វះ `AGENT_EVAL_ENABLED` ថាជា gate ដែលត្រូវបានបិទ មិនមែនជាការឆ្លងកាត់ទេ។

## ការគ្រប់គ្រងថ្លៃដើម

| វិធានការ | របៀបដែលគំរូប្រើវា |
| --- | --- |
| តម្រងផ្លូវ | លំហូរការងារទាំងពីរដំណើរការតែនៅពេលភ្នាក់ងារ ការវាយតម្លៃ ករណីសាកល្បង smoke ឬឯកសារលំហូរការងារមានការផ្លាស់ប្តូរ។ |
| ការប្រតិបត្តិដំណាលគ្នា | ការវាយតម្លៃលុបចោលការដំណើរការចាស់ជាងនៃ pull request ដូចគ្នា។ ការងារដាក់ពង្រាយត្រូវរង់ចាំជាជួរ ដូច្នេះការដាក់ពង្រាយមិនត្រូវបានកាត់ផ្តាច់នៅពាក់កណ្តាលឡើយ។ |
| ច្បាប់រំលង | pull request ជាសេចក្តីព្រាង pull request ពី fork និង pull request របស់ Dependabot មិនចាប់ផ្តើមការងារផ្ទាល់ទេ។ |
| កុងតាក់ | ការងារផ្ទាល់នៅតែបិទ រហូតដល់ `AGENT_EVAL_ENABLED` ត្រូវបាន `true`. |
| កំណត់ចំនួនជួរ | `MAX_ROWS` (25) បរាជ័យក្នុងការងារក្រៅបណ្តាញ មុនពេលចំណាយថូខឹនណាមួយ។ |
| សំណុំទិន្នន័យតូចៗ | ការវាយតម្លៃប្រាំជួរប្រើថូខឹនសម្រាប់អ្នកវិនិច្ឆ័យប្រហែល 10 ទៅ 12 ពាន់ ហើយចំណាយពេល 50 ទៅ 75 វិនាទី។ |

ការហៅអ្នកវិនិច្ឆ័យរាប់បញ្ចូលក្នុងកូតាថូខឹនក្នុងមួយនាទីរបស់ការដាក់ពង្រាយ ដូច្នេះ pull request ពីរដែលកំពុងវាយតម្លៃក្នុងពេលតែមួយ អាចទទួលបាន HTTP 429 នៅលើការដាក់ពង្រាយតូចមួយ។ ប្រសិនបើបញ្ហានោះកើតឡើង សូមប្រើការដាក់ពង្រាយដាច់ដោយឡែកសម្រាប់ CI។ ប្រសិនបើ runner ឈប់ដំណើរការមុនជំហានសម្អាត ភ្នាក់ងារ និងការវាយតម្លៃបណ្តោះអាសន្ននឹងនៅសល់។ ម្តងម្កាល សូមស្វែងរកធាតុដែលនៅសល់៖ ភ្នាក់ងារមានឈ្មោះ `<agent>-pr<number>-<run id>`ហើយការវាយតម្លៃមានឈ្មោះ `pr<number>-<run id>-<attempt>`។ ការលុបការវាយតម្លៃមិនលុបសំណុំទិន្នន័យដែលវាបានអានទេ៖ បន្ទាប់ពីដំណើរការពាក្យបញ្ជាក្នុងមេរៀននេះឡើងវិញ សំណុំទិន្នន័យដែលមានឈ្មោះ `eval-data-<timestamp>` ដែលត្រូវគ្នានឹង `evals/dataset.jsonl` នៅតែមានក្នុងគម្រោង ដូច្នេះសូមសម្អាតវាផងដែរ (មើល [សម្អាត](#clean-up))។ កុំកំណត់ឱ្យ gate នៃ pull request ដំណើរការឡើងវិញតាមកាលវិភាគ។ ការវាយតម្លៃផលិតកម្មជាបន្តគឺជា [មេរៀន 12](../lesson-12-production-monitoring/README.md).

## ត្រឡប់ទៅកំណែមុន

`rollback.md` គឺជាសៀវភៅណែនាំប្រតិបត្តិការ។ សង្ខេបខ្លី៖ ការត្រឡប់ទៅកំណែមុនគឺជាការផ្លាស់ប្តូរផ្លូវបញ្ជូន មិនមែនការដាក់ពង្រាយឡើងវិញទេ។ កំណត់ endpoint ទៅកំណែចុងក្រោយដែលដំណើរការល្អដោយប្រើ `azd ai agent endpoint update`បន្ទាប់មកផ្ទៀងផ្ទាត់ថាកំណែណាជាអ្នកឆ្លើយតប។ កុំប្រញាប់លុបកំណែដែលមានបញ្ហា។ Learn បញ្ជាក់ច្បាស់ថាការលុបមិនមែនជាការត្រឡប់ទៅកំណែមុនទេ។

## ពង្រឹង pipeline

| ការអនុវត្ត | មូលហេតុ |
| --- | --- |
| កំណត់ action នីមួយៗទៅ commit SHA ពេញលេញ ដោយដាក់កំណែនៅក្នុងមតិយោបល់ខាងចុង | ស្លាកអាចផ្លាស់ប្តូរ។ ស្លាកដែលត្រូវបានគេបំពាននឹងដំណើរការក្នុង pipeline របស់អ្នកដោយប្រើសិទ្ធិរបស់អ្នក។ |
| អនុញ្ញាតឱ្យ Dependabot ធ្វើបច្ចុប្បន្នភាព pin | មើលផ្នែកកូដខាងក្រោម។ វាធ្វើបច្ចុប្បន្នភាព SHA និងមតិយោបល់ជាមួយគ្នា។ |
| បើកគោលការណ៍ឃ្លាំងដែលតម្រូវឱ្យ action ប្រើ commit SHA ពេញលេញ | បន្ទាប់មក platform នឹងបដិសេធ action ដែលមិនបាន pin ជំនួសឱ្យការពឹងផ្អែកលើការពិនិត្យ។ |
| `permissions: {}` នៅផ្នែកខាងលើ បន្ទាប់មកកំណត់តាមការងារ | ការងារមួយមិនទទួលបានអ្វីដែលខ្លួនមិនបានស្នើសុំទេ។ `id-token: write` បង្ហាញតែលើការងារដែលចូលប្រើ Azure ប៉ុណ្ណោះ។ |
| `persist-credentials: false` នៅពេល checkout | ថូខឹនរបស់ការងារមិនទុកចោលក្នុងឃ្លាំងដែលបាន checkout ទេ។ |
| កុំប្រើ `pull_request_target` ជាមួយកូដពី pull request | វាដំណើរការដោយមានសម្ងាត់។ គំរូទាំងនេះប្រើ `pull_request`. |
| កុំដាក់ `${{ github.event.* }}` អត្ថបទនៅក្នុង `run:` | ចំណងជើង និងឈ្មោះសាខាដែលមិនទុកចិត្ត អាចក្លាយជាកូដ shell។ បញ្ជូនវាតាមរយៈ `env:`. |
| កុំបង្ហាញ `azd env get-values` ឬ `azd ai agent show` លទ្ធផល | វាមានលេខសម្គាល់ និង endpoint។ បង្ហាញតែវាលពីរដែលអ្នកត្រូវការប៉ុណ្ណោះ។ |
| កុំដាក់លេខសម្គាល់ក្នុងជំហាន `env:` ប្លុកដែលអ្នកមិនអាចលាក់បាន | GitHub បង្ហាញតម្លៃ `env:` របស់ជំហាននៅផ្នែកខាងលើនៃកំណត់ហេតុ ដូច្នេះគំរូទាំងនេះបញ្ជូនលេខសម្គាល់ការដំណើរការតាមរយៈឯកសារនៅក្នុង `$RUNNER_TEMP`. |
| ពិនិត្យការផ្លាស់ប្តូរទៅកាន់ `.github/workflows/` តាមរយៈ Code Owners | pull request ពីឃ្លាំងតែមួយអាចកែសម្រួលលំហូរការងារដែលទទួលបានសិទ្ធិចូល Azure។ ការអនុម័តរបស់ `evaluation` បរិស្ថានគឺជាវិធានការត្រួតពិនិត្យទីពីរ។ |

Dependabot អានតែលំហូរការងារនៅក្រោម `.github/workflows/`ប៉ុណ្ណោះ ដូច្នេះសូមចម្លងគំរូជាមុន។ រក្សាទុកវាជា `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## ការដោះស្រាយបញ្ហា

| រោគសញ្ញា | មូលហេតុ | ដំណោះស្រាយ |
| --- | --- | --- |
| `azure/login` បរាជ័យដោយមាន `AADSTS70021`គ្មានកំណត់ត្រាអត្តសញ្ញាណសហព័ន្ធដែលត្រូវគ្នា | ប្រធានបទ OIDC របស់ការងារមិនមានលិខិតសម្គាល់សហព័ន្ធទេ។ ការងារដែលប្រើ `environment:` ប្រើប្រធានបទបរិស្ថាន ហើយ `azd pipeline config` មិនបង្កើតធាតុទាំងនោះទេ។ | បន្ថែមលិខិតសម្គាល់សម្រាប់ `repo:<owner>/<repo>:environment:<name>` ([ជំហានទី 3](#add-the-environment-credentials)). |
| `azure/login` មិនអាចទទួលបានថូខឹន ID | ការងារខ្វះ `id-token: write`. | បន្ថែមសិទ្ធិនោះទៅតែការងារនេះប៉ុណ្ណោះ។ |
| `azd deploy` ឬ `azd ai agent delete` បរាជ័យដោយមានកំហុសការអនុញ្ញាត (ជាទូទៅ HTTP 403) | អត្តសញ្ញាណមិនមានតួនាទី Foundry User ឬ Contributor លើគម្រោងទេ។ | ផ្តល់តួនាទីទាំងពីរនៅកម្រិតគម្រោង។ |
| `azd ai agent show` បរាជ័យលើបរិស្ថាន azd ថ្មី | `show` អានតម្លៃដែល `azd deploy` សរសេរទៅបរិស្ថាន azd ហើយ runner ថ្មីមិនទាន់មានតម្លៃទាំងនោះទេ។ | ដំណើរការ `show` បន្ទាប់ពី `azd deploy` ក្នុងការងារតែមួយ។ `azd ai agent endpoint show` ដំណើរការបានលើបរិស្ថានថ្មី។ |
| `azd ai agent doctor` (ដោយគ្មាន `--local-only`) បរាជ័យលើ **ភ្នាក់ងារដែលបង្ហោះត្រូវបានធ្វើឱ្យសកម្ម** | ភ្នាក់ងារមិនទាន់ត្រូវបានដាក់ពង្រាយទៅគម្រោងនោះទេ។ | ដំណើរការ `azd deploy`។ Pipeline ប្រើតែ `--local-only` មុនពេលដាក់ពង្រាយ។ |
| «បញ្ឈប់ ប្រសិនបើ commit ថ្មីជាងនេះបានចូលមក» | អ្នកបានអនុម័ត ឬដំណើរការឡើងវិញនូវការដំណើរការចាស់ជាង។ | អនុម័តការដំណើរការថ្មីបំផុត។ ការត្រឡប់ទៅកំណែមុនគឺជាការកំណត់ pin ឡើងវិញ មិនមែនការដំណើរការឡើងវិញទេ ([rollback.md](rollback.md)). |
| ករណី smoke បរាជ័យលើ `contains_any` | អាចជាការថយចុះពិតប្រាកដ ឬការប្រែប្រួលនៃពាក្យពេចន៍។ | អានចម្លើយនៅក្នុងកំណត់ហេតុការងារ រួចដំណើរការករណីដដែលពីកុំព្យូទ័រយួរដៃរបស់អ្នក ([ជំហានទី 2](#step-2-replay-the-smoke-cases))បន្ទាប់មកកែការណែនាំ ឬពង្រីកពាក្យដែលត្រូវគ្នា។ |
| ការវាយតម្លៃមាន `errored` ជួរ | ការផ្គូផ្គងចម្លើយលំនាំដើមមានកំហុសលើជួរដែលប្រើការហៅឧបករណ៍។ | ផ្គូផ្គង `response` ទៅកាន់ `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` បរាជ័យ | ការដំណើរការដំបូងត្រូវការឈ្មោះការវាយតម្លៃ និង `--path`. | បញ្ជូនឈ្មោះ ដូចដែលលំហូរការងារធ្វើ។ |
| ជំហាន gate ចេញដោយកូដ 2 | ការរំលោភលើគុណភាព (មើល [កូដចេញ](#exit-codes)). | អានតារាងសង្ខេបការងារ បន្ទាប់មកកែភ្នាក់ងារ ឬកម្រិតកំណត់។ |
| `azd ai eval` ព្រមានថាមិនអាចអានស្ថានភាព extension បាន | `delete` បានដំណើរការនៅក្រៅគម្រោង azd។ ការព្រមាននេះមិនបង្កគ្រោះថ្នាក់ទេ។ | មិនអើពើនឹងវា។ ពិនិត្យថាការវាយតម្លៃត្រូវបានលុបហើយ។ |
| ការវាយតម្លៃទទួលបាន HTTP 429 | កូតារបស់ការដាក់ពង្រាយអ្នកវិនិច្ឆ័យអស់ហើយ។ | រង់ចាំហើយដំណើរការឡើងវិញ បង្កើនកូតា ឬប្រើការដាក់ពង្រាយដាច់ដោយឡែកសម្រាប់ CI។ |
| «គ្មានតេស្ត/តេស្ត_*.កំហុស py» | ភ្នាក់ងារមិនមានតេស្តឯកតាទេ។ | បន្ថែមតេស្ត។ Pipeline ដែលគ្មានតេស្ត មិនអាច gate អ្វីបានទេ។ |
| ភ្នាក់ងារដែលនៅសល់មានឈ្មោះ `<agent>-pr<number>-<run id>` | ជំហានសម្អាតមិនបានដំណើរការទេ។ | លុបពួកវានៅក្នុងវិបផតថល Foundry។ |

## សម្អាត

ប្រសិនបើអ្នកបានបង្កើត pipeline ពិតប្រាកដសម្រាប់អនុវត្ត សូមលុបអ្វីៗដែលអ្នកបានបង្កើត៖

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

ពាក្យបញ្ជាដំបូងលុបភ្នាក់ងារដែល `dev-onboarding` សេវាកម្មក្នុង `azure.yaml` ពិពណ៌នា រួមជាមួយគ្រប់កំណែរបស់វា។ ដំណើរការវានៅក្នុងថតភ្នាក់ងារ៖ azd ស្វែងរកឈ្មោះសេវាកម្មក្នុង `azure.yaml`ដូច្នេះឈ្មោះភ្នាក់ងារដែលខុសពីឈ្មោះសេវាកម្មនឹងត្រូវបដិសេធ។ បន្ថែម `--version <number>` ដើម្បីលុបកំណែតែមួយ។ `azd ai eval delete` លុបការវាយតម្លៃ និងការដំណើរការរបស់វា មិនមែនសំណុំទិន្នន័យដែលវាបានអានទេ។ សំណុំទិន្នន័យដែលមានឈ្មោះ `eval-data-<timestamp>` ដែលជួររបស់វាត្រូវគ្នានឹង `evals/dataset.jsonl` នៅតែមានក្នុងគម្រោង ដូច្នេះសូមរាយបញ្ជី ហើយលុបវាផងដែរ។ ពាក្យបញ្ជាសំណុំទិន្នន័យមកពី extension បេតាដាច់ដោយឡែក ហើយ `azure.ai.dataset` និង [មេរៀន 9](../lesson-9-agent-optimizer/README.md#clean-up) បង្ហាញពីរបៀបដំឡើងវា ពាក្យបញ្ជា និងមូលហេតុដែលត្រូវពិនិត្យជួររបស់សំណុំទិន្នន័យមុនលុបដោយប្រើបុព្វបទរបស់វា។ បន្ទាប់មកលុបបរិស្ថាននៅក្នុង **ការកំណត់** > **បរិស្ថាន** និងអថេរ `AGENT_EVAL_ENABLED` ហើយលុបលំហូរការងារដែលបានចម្លង។ ការលុបការចុះឈ្មោះកម្មវិធីនឹងលុបលិខិតសម្គាល់សហព័ន្ធរបស់វា។

## អ្វីដែលបានផ្ទៀងផ្ទាត់

បានពិនិត្យនៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 ជាមួយ azd 1.40.2, `azure.ai.agents` 1.3.1 និង `azure.ai.evaluations` 1.0.0-beta.2 (**បេតា**).

**ដំណើរការផ្ទាល់** លើគម្រោង Microsoft Foundry សាកល្បង ដោយដំណើរការពាក្យបញ្ជាដែលលំហូរការងារដំណើរការដោយដៃ ដោយប្រើអត្តសញ្ញាណអ្នកអភិវឌ្ឍន៍៖

- យក Lesson 4 `azure.yaml` ទៅក្នុងថតសាកល្បងដោយប្រើ `azd ai agent init --template`បន្ទាប់មក `azd deploy --no-prompt`.
- ករណី smoke ទាំងប្រាំ (បានជោគជ័យ 5 ក្នុងចំណោម 5)ទាំងតាមរយៈស្គ្រីប runner នៅក្នុង [ជំហានទី 2](#step-2-replay-the-smoke-cases) និងជាសំណើធម្មតានៅក្នុង [`rollback.md`](rollback.md)ទាំងក្នុង bash និង PowerShell។
- កំណត់ pin របស់ endpoint ទៅកំណែមួយ ដាក់ពង្រាយកំណែថ្មី លើកកម្ពស់វា ពិនិត្យកំណែដែលកំពុងបម្រើតាមរយៈ `agent_reference.version`ត្រឡប់ទៅកំណែមុន ហើយ `azd ai agent delete --version`.
- ការផ្លាស់ប្តូរ `.agentignore` ៖ ដោយប្រើ `.agentignore`, `azd package` ផ្ទាល់របស់ Lesson 4 វាដាក់ `azure.yaml` ក្នុងកញ្ចប់កូដ។ ដោយដក `azure.yaml` ចេញ ការផ្លាស់ប្តូរកម្មវិធីជ្រើសរើសកំណែ ហើយដំណើរការ `azd deploy --no-prompt` ម្តងទៀត មិនបានបង្កើតកំណែថ្មីទេ។
- gate នៃការវាយតម្លៃ៖ `create`, `run start`, `run show --wait --fail-on`, `run output export`និង `delete`រួមទាំងតម្រងភស្តុតាង កម្រិតកំណត់តាមអ្នកវាយតម្លៃនីមួយៗ និងកូដចេញ។
- លំហូរការងារដែលបង្កើតភ្នាក់ងារបណ្តោះអាសន្នសម្រាប់ pull request នីមួយៗ រួមទាំងការសម្អាត។
- `azd ai agent doctor --local-only` (ជោគជ័យ 7 បរាជ័យ 0 រំលង 8).

**បានពិនិត្យក្រៅបណ្ដាញ:** `tests/test_agent_cicd.py` ញែកដំណើរការការងារទាំងពីរ និងពិនិត្យ pins, សិទ្ធិ, triggers, ករណី smoke test, ឯកសារវាយតម្លៃ, តម្រងភស្តុតាង និងពាក្យបញ្ជា និង flags នៅក្នុង README នេះ។ `actionlint` កំណែ 1.7.12 មិនបានរាយការណ៍អ្វីដោយ ShellCheck សម្រាប់ template ទាំងពីរទេ។

**មិនបានដំណើរការ:**

- ការដំណើរការលំហូរការងារដែលបង្ហោះដោយ GitHub ដូច្នេះការអនុម័តបរិស្ថាន ការចូលប្រើ OIDC ពី runner ឥរិយាបថ concurrency ខណៈពេល job កំពុងរង់ចាំការអនុម័ត និងការផ្ទុក artifact មិនទាន់បានសាកល្បងទេ។
- `azd pipeline config` និង `az ad app federated-credential create`។ ការពិពណ៌នារបស់ពួកវាត្រូវបានយកពីអត្ថបទជំនួយ និងកូដប្រភព azd។
- នេះ `microsoft/ai-agent-evals` សកម្មភាព។
- សំណុំតួនាទី Azure អប្បបរមា។ ការសាកល្បងឡើងវិញបានប្រើអត្តសញ្ញាណអ្នកអភិវឌ្ឍន៍។
- ថាតើការលុប agent ក៏លុបអត្តសញ្ញាណ agent របស់ Entra ដែរឬទេ។
- គម្រោង staging និង production ដាច់ដោយឡែកពីគ្នា។ ការសាកល្បងឡើងវិញបានប្រើគម្រោងតែមួយសម្រាប់ដំណាក់កាលទាំងពីរ។

## ប្រភព

- [រៀបចំ CI/CD សម្រាប់ hosted agents ដោយប្រើ Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (មើលជាមុន)
- [រៀបចំ CI/CD សម្រាប់ hosted agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [របៀបដំណើរការការវាយតម្លៃក្នុង GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (មើលជាមុន)
- [ដំណើរការការវាយតម្លៃ agent ដោយប្រើ azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (មើលជាមុន)
- [ទិដ្ឋភាពទូទៅនៃផ្នែកបន្ថែមការវាយតម្លៃ Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [ដំឡើង hosted agents ទៅ production ដោយប្រើ Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [គ្រប់គ្រង hosted agents](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [វដ្តជីវិតនៃការអភិវឌ្ឍ agent ក្នុង Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Hosted agents ក្នុង Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [កាលវិភាគបញ្ឈប់ការប្រើប្រាស់ម៉ូដែល](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [ផ្ទៀងផ្ទាត់ទៅ Azure ពី GitHub Actions ដោយប្រើ OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [ស្វែងយល់អំពីការគាំទ្រ Azure Developer CLI សម្រាប់ CI/បំពង់បង្ហូរ CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [កំណត់ត្រាចេញផ្សាយ azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [អំពីការពង្រឹងសុវត្ថិភាពដោយប្រើ OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [គ្រប់គ្រងបរិស្ថានសម្រាប់ការដាក់ឱ្យប្រើប្រាស់](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [ឯកសារយោងអំពីការប្រើប្រាស់ប្រកបដោយសុវត្ថិភាព](https://docs.github.com/en/actions/reference/security/secure-use)
- [រក្សា actions របស់អ្នកឱ្យទាន់សម័យដោយប្រើ Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [ប្រើលក្ខខណ្ឌដើម្បីគ្រប់គ្រងការប្រតិបត្តិ job](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) និង [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## ជំហានបន្ទាប់

- តាមដាន agent បន្ទាប់ពីការចេញផ្សាយ៖ [មេរៀនទី 12៖ ការតាមដាន production](../lesson-12-production-monitoring/README.md).
- កែលម្អ agent ពី traces របស់វា មុនការចេញផ្សាយលើកក្រោយ៖ [មេរៀនទី 9៖ Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- ដំណើរការការងារតាមកាលវិភាគជាមួយ agent របស់អ្នក៖ [មេរៀនទី 10៖ routines](../lesson-10-routines/README.md).
- ផ្តល់ memory និង skills ឱ្យ agent៖ [មេរៀនទី 14៖ memory និង skills](../lesson-14-memory-and-skills/README.md).
- ពិនិត្យមើលការដាក់ឱ្យប្រើប្រាស់ឡើងវិញ៖ [មេរៀនទី 4](../lesson-4-agentdeployment/README.md) និង [មេរៀនទី 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->