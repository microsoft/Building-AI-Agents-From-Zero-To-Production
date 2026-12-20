# មេរៀនទី 13៖ ដាក់ឱ្យប្រើភ្នាក់ងារជាមួយ CI/CD

ក្នុងមេរៀនទី 4 និងទី 5 អ្នកបានដាក់ឱ្យប្រើភ្នាក់ងារ Developer Onboarding ដោយដៃជាមួយ `azd deploy`។ វាដំណើរការសម្រាប់ការចេញផ្សាយលើកដំបូង។ ប៉ុន្តែវាមិនដំណើរការសម្រាប់លើកទីដប់ទេ៖ គ្មាននរណាចាំថាកំណែណាកំពុងដំណើរការទេ គ្មាននរណារត់ការត្រួតពិនិត្យឡើងវិញទេ ហើយការផ្លាស់ប្តូរ prompt ដែលមានបញ្ហាក៏ទៅដល់អ្នកប្រើ មុនពេលនរណាម្នាក់អានវា។

ក្នុងមេរៀននេះ អ្នកនឹងរៀបចំ pipeline សម្រាប់ភ្នាក់ងារដដែល។ សំណើ pull request នីមួយៗត្រូវបានវាយតម្លៃ។ ការបញ្ចូលចូលគ្នានីមួយៗត្រូវបាន build សាកល្បង ដាក់ឱ្យប្រើក្នុង staging សាកល្បង smoke ហើយដំឡើងទៅ production តែបន្ទាប់ពីមានអ្នកអនុម័តប៉ុណ្ណោះ។ អ្នកនឹងទទួលបាន workflow GitHub Actions ពីរដែលអាចចម្លងប្រើបានភ្លាមៗ ឯកសារសាកល្បង smoke ដែលអ្នកអាចដំណើរការឡើងវិញលើកុំព្យូទ័រយួរដៃរបស់អ្នក ការវាយតម្លៃខ្នាតតូចមួយ និងសៀវភៅណែនាំសម្រាប់ rollback។

> **ស្ថានភាព:** បានផ្ទៀងផ្ទាត់នៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026។ `azd ai eval` ពាក្យបញ្ជា (ផ្នែកបន្ថែម `azure.ai.evaluations` 1.0.0-beta.2) និង `microsoft/ai-agent-evals` GitHub Action គឺ **បែតា**, ហើយផ្នែកខ្លះនៃការណែនាំ Learn CI/CD សម្រាប់ភ្នាក់ងារដែលបានបង្ហោះ ត្រូវបានសម្គាល់ថា **(ជាការមើលជាមុន)**. ពាក្យបញ្ជា និងលទ្ធផលអាចផ្លាស់ប្តូរ។ ទំព័រ Learn ត្រូវបានរាយក្នុង [ប្រភព](#sources).

> **អ្វីដែលបានផ្ទៀងផ្ទាត់:** ការសាកល្បងក្រៅបណ្ដាញក្នុង `tests/test_agent_cicd.py` និង `actionlint` ពិនិត្យមើលគំរូ workflow ទាំងពីរ។ ពាក្យបញ្ជាដែល workflow ដំណើរការត្រូវបានសាកល្បងឡើងវិញដោយដៃ លើគម្រោង Microsoft Foundry បណ្ដោះអាសន្ន ដោយប្រើ azd 1.40.2 និង `azure.ai.agents` 1.3.1. **មិនមានការដំណើរការ workflow ដែលបង្ហោះលើ GitHub ទេ ហើយ `azd pipeline config` មិនត្រូវបានដំណើរការទេ.** បញ្ជីពេញលេញមាននៅក្នុង [អ្វីដែលបានផ្ទៀងផ្ទាត់](#what-is-validated).

## គោលបំណងនៃការសិក្សា

បន្ទាប់ពីរៀនមេរៀននេះ អ្នកអាច៖

- ពន្យល់ពីភាពខុសគ្នារវាងការដាក់ឱ្យប្រើភ្នាក់ងារ និងការដាក់ឱ្យប្រើកម្មវិធីធម្មតា។
- រៀបចំការចូល Azure ពី GitHub ដោយមិនប្រើពាក្យសម្ងាត់ (OIDC)ហើយដឹងច្បាស់ថា `azd pipeline config` បង្កើតអ្វី។
- ដាក់លក្ខខណ្ឌឱ្យសំណើ pull request ត្រូវឆ្លងកាត់អត្រាជោគជ័យនៃការវាយតម្លៃដោយប្រើ `azd ai eval`.
- ដាក់ឱ្យប្រើក្នុង staging សាកល្បង smoke ហើយដំឡើងទៅ production ដោយរង់ចាំការអនុម័ត ដោយមិនបញ្ជូនចរាចរទៅកំណែដែលមិនទាន់បានសាកល្បង។
- ធ្វើ rollback ដោយប្ដូរ endpoint ឱ្យចង្អុលទៅកំណែដែលដឹងថាដំណើរការល្អ។
- រក្សា pipeline ឱ្យមានតម្លៃទាប មានសុវត្ថិភាពសម្រាប់សំណើ pull request ពី fork និងរឹងមាំប្រឆាំងនឹងការវាយប្រហារតាមខ្សែសង្វាក់ផ្គត់ផ្គង់។

## តម្រូវការជាមុន

| អ្នកត្រូវមាន | មូលហេតុ |
| --- | --- |
| ភ្នាក់ងារដែលបានបង្ហោះក្នុងមេរៀនទី 4 ហើយបានដាក់ឱ្យប្រើយ៉ាងហោចណាស់ម្តង | pipeline ដាក់ឱ្យប្រើ `lesson-4-agentdeployment/hosted-agent`. |
| [មេរៀនទី 3](../lesson-3-agent-evals/README.md) (ការវាយតម្លៃ) | លក្ខខណ្ឌត្រួតពិនិត្យប្រើគំនិតនៃការវាយតម្លៃដោយអ្នកវិនិច្ឆ័យដែលផ្ដល់ពិន្ទុ។ |
| ឃ្លាំង GitHub ដែលអ្នកអាចគ្រប់គ្រងបាន និងមានបរិស្ថាន | បរិស្ថានផ្ទុកការអនុម័ត និងអថេរតាមដំណាក់កាល។ នៅលើគម្រោង GitHub Free បរិស្ថានមានសម្រាប់ឃ្លាំងសាធារណៈប៉ុណ្ណោះ។ |
| Azure Developer CLI (`azd`) 1.40.2 ឬថ្មីជាងនេះ | គំរូកំណត់ជាប់នឹង 1.40.2។ |
| ផ្នែកបន្ថែម `azure.ai.agents` នេះ (1.3.1) | ដំឡើងវាដោយប្រើ `azd extension install azure.ai.agents --version 1.3.1`. |
| ផ្នែកបន្ថែម `azure.ai.evaluations` នេះ (**បែតា**, 1.0.0-beta.2) | ដំឡើងវាដោយប្រើ `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`។ ផ្នែកបន្ថែម `microsoft.foundry` នេះមិនរួមបញ្ចូលកញ្ចប់នោះទេ ដូច្នេះត្រូវដំឡើងវាដោយឡែក។ |
| Python 3.13 | ការសាកល្បងរបស់ភ្នាក់ងារមេរៀនទី 4 ដំណើរការលើ 3.13 ក្នុង CI។ |
| GitHub CLI (`gh`) | កំណត់អថេរ និងផ្ទៀងផ្ទាត់ការកំណត់ជាប់នៃ action។ |
| `jq` និង `yq` (ស្រេចចិត្ត) | សាកល្បងជំហាន workflow ឡើងវិញលើម៉ាស៊ីនរបស់អ្នក។ គំរូប្រើច្បាប់ចម្លងដែលមានស្រាប់លើ runner ដែលបង្ហោះដោយ GitHub។ |
| សិទ្ធិបង្កើតការចុះឈ្មោះកម្មវិធី Microsoft Entra និងកំណត់តួនាទីលើគម្រោង Foundry | OIDC ត្រូវការអត្តសញ្ញាណសម្រាប់ pipeline។ សូមសួរអ្នកគ្រប់គ្រង ប្រសិនបើអ្នកមិនអាចធ្វើបាន។ |

គំរូអានឈ្មោះដាក់ប្រើម៉ូដែលពីអថេរ `MODEL_DEPLOYMENT` ហើយវគ្គសិក្សាប្រើ `gpt-5.1` សម្រាប់ការជជែក និងសម្រាប់អ្នកវិនិច្ឆ័យការវាយតម្លៃ។ ម៉ូដែលត្រូវបានបញ្ឈប់តាមកាលវិភាគដែលបានប្រកាស ដូច្នេះសូមពិនិត្យ [កាលវិភាគបញ្ឈប់ម៉ូដែល](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) មុនពេលជ្រើសរើសការដាក់ប្រើសម្រាប់ pipeline ដែលនឹងដំណើរការរយៈពេលច្រើនខែ។

## ភាពខុសគ្នារវាងការដាក់ឱ្យប្រើភ្នាក់ងារ និងកម្មវិធី

Pipeline របស់ភ្នាក់ងារមានដំណាក់កាលដូចគ្នានឹងកម្មវិធីផ្សេងទៀតដែរ៖ build, test, deploy, release។ អ្វីដែលផ្លាស់ប្តូរគឺអ្វីដែលដំណាក់កាលនីមួយៗអាចធានាបាន។

| បញ្ហា | Pipeline កម្មវិធីធម្មតា | Pipeline ភ្នាក់ងារ |
| --- | --- | --- |
| អត្ថន័យនៃការឆ្លងការសាកល្បង | ធាតុបញ្ចូលដូចគ្នា លទ្ធផលដូចគ្នា។ អ្នកអះអាងថាស្មើគ្នា។ | prompt ដូចគ្នា ប៉ុន្តែបានពាក្យពេចន៍ខុសគ្នារាល់លើក។ **ករណី smoke** ប្រើអត្ថបទរងៗដែលមិនប្រកាន់អក្សរធំតូច ដើម្បីបញ្ជាក់ថាភ្នាក់ងារដំណើរការ និងនៅក្នុងវិសាលភាព។ ការវាយតម្លៃ **វាយតម្លៃ** គុណភាព៖ ម៉ូដែលអ្នកវិនិច្ឆ័យផ្ដល់ពិន្ទុចម្លើយលើសំណុំទិន្នន័យ ហើយលក្ខខណ្ឌត្រួតពិនិត្យគឺជាអត្រាឆ្លង មិនមែន «ទាំងអស់បៃតង» ទេ។ |
| អ្វីដែលផ្លាស់ប្តូរដោយគ្មាន commit | ស្ទើរតែគ្មានអ្វីទេ៖ dependency ត្រូវបានចាក់សោ។ | ការដាក់ប្រើម៉ូដែល (ត្រូវបានបញ្ឈប់តាមកំណែ ហើយកូតាផ្លាស់ប្តូរ)ចំណុចបញ្ចប់ឧបករណ៍ និងមាតិកា vector store។ commit ដដែលអាចដំណើរការខុសគ្នានៅសប្ដាហ៍ក្រោយ ដូច្នេះត្រូវដំណើរការការត្រួតពិនិត្យតាមកាលវិភាគផងដែរ ([មេរៀនទី 12](../lesson-12-production-monitoring/README.md)). |
| ការដាក់ឱ្យប្រើ និងការចេញផ្សាយ | ការដាក់ឱ្យប្រើ គឺជាការចេញផ្សាយ។ | `azd deploy` បង្កើតភ្នាក់ងារកំណែថ្មីដែលមិនអាចកែប្រែបាន **កំណែ**. endpoint របស់ភ្នាក់ងារផ្ដល់កំណែថ្មីបំផុត លុះត្រាតែអ្នកកំណត់កំណែជាក់លាក់។ ការចេញផ្សាយគឺជាការផ្លាស់ប្តូរការបញ្ជូន ដូច្នេះត្រូវកំណត់ production ជាមុន។ |
| Rollback | ដាក់ build ចាស់ឱ្យប្រើឡើងវិញ។ | ប្ដូរ endpoint ឱ្យចង្អុលទៅកំណែចាស់ជាង។ កំណែនៅសល់រហូតដល់អ្នកលុបវា ហើយលេខកំណែមិនត្រូវបានប្រើឡើងវិញទេ។ |
| អត្តសញ្ញាណ | អត្តសញ្ញាណដាក់ឱ្យប្រើមួយ។ | អត្តសញ្ញាណ pipeline ជាអ្នកដាក់ឱ្យប្រើ។ អត្តសញ្ញាណផ្ទាល់របស់ភ្នាក់ងារនីមួយៗហៅម៉ូដែល និងឧបករណ៍នៅពេលដំណើរការ។ ផ្ដល់តែតួនាទីដែលត្រូវការដល់ភ្នាក់ងារនីមួយៗ។ |
| បរិស្ថាន | ជាញឹកញាប់ គឺកម្មវិធីមួយដែលមាន slot ច្រើន។ | Learn ណែនាំឱ្យប្រើគម្រោង Foundry មួយសម្រាប់បរិស្ថាននីមួយៗ។ |
| តម្លៃនៃការដំណើរការសាកល្បង | នាទី CPU។ | ក៏មាន token ម៉ូដែលផងដែរ។ ការវាយតម្លៃដែលមានប្រាំជួរប្រើ token អ្នកវិនិច្ឆ័យប្រហែល 10 ទៅ 12 ពាន់ ហើយចំណាយពេលប្រហែលមួយនាទីក្នុងការសាកល្បងឡើងវិញសម្រាប់មេរៀននេះ។ |

## អ្វីខ្លះមានក្នុងមេរៀននេះ

| ផ្លូវ | អ្វីដែលវាធ្វើ |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push ទៅកាន់ `main`៖ build និងសាកល្បង ដាក់ឱ្យប្រើក្នុង staging សាកល្បង smoke បន្ទាប់មកដំឡើងទៅ production បន្ទាប់ពីទទួលបានការអនុម័ត។ |
| `workflows/evaluate-agent.yml` | លក្ខខណ្ឌត្រួតពិនិត្យ pull request៖ ការត្រួតពិនិត្យក្រៅបណ្ដាញសម្រាប់អ្នករាល់គ្នា និងការវាយតម្លៃផ្ទាល់សម្រាប់ pull request ពីឃ្លាំងតែមួយ។ |
| `smoke-cases.json` | ករណីសាកល្បង smoke ចំនួនប្រាំដែលអាចដំណើរការឡើងវិញបាន តាមទម្រង់ដែល workflow smoke របស់វគ្គសិក្សាប្រើ។ |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | និយមន័យការវាយតម្លៃ និងសំណុំទិន្នន័យប្រាំជួររបស់វា។ |
| `evals/evidence.jq` | បង្កើតវត្ថុភស្តុតាង build ពីបញ្ជីអនុញ្ញាត ដូច្នេះចម្លើយរបស់ភ្នាក់ងារមិនចាកចេញពីការដំណើរការទេ។ |
| `rollback.md` | សៀវភៅណែនាំ rollback។ |

Workflow ស្ថិតក្នុងថតនេះ មិនមែនក្នុង `.github/workflows/`ទេ ដូច្នេះវាមិនដំណើរការនៅក្នុងឃ្លាំងរបស់វគ្គសិក្សាឡើយ។ ចម្លងវាទៅក្នុងឃ្លាំងផ្ទាល់ខ្លួនដើម្បីប្រើវា ([ជំហានទី 5](#step-5-copy-and-adapt-the-templates)).

## ទិដ្ឋភាពទូទៅនៃ pipeline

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
| ការសាកល្បងឯកតា | `build-test`, `offline-checks` | ការសាកល្បងភ្នាក់ងារណាមួយបរាជ័យ ឬភ្នាក់ងារគ្មានការសាកល្បង។ |
| `azd ai agent doctor --local-only` | `build-test` | និយមន័យគម្រោង ឬឯកសារវេចខ្ចប់មានបញ្ហា។ គ្មានការចូល Azure ទេ។ |
| ករណី smoke | `deploy-staging`, `promote-production` | កំណែដែលបានដាក់ឱ្យប្រើមិនឆ្លើយតប ឬចេញក្រៅតួនាទីរបស់វា។ |
| អត្រាឆ្លងការវាយតម្លៃ | `live-eval` | តិចជាង 80 ភាគរយនៃជួរបានឆ្លង។ |
| ការអនុម័តបរិស្ថាន | `evaluation`, `production` | អ្នកពិនិត្យដែលត្រូវការ មិនទាន់បានអនុម័ត។ |
| ការត្រួតពិនិត្យកំណែដែលកំពុងបម្រើ | `promote-production` | endpoint មិនបម្រើកំណែដែលអ្នកទើបដំឡើងទេ។ |

## ជំហានទី 1៖ ដំណើរការការត្រួតពិនិត្យលើម៉ាស៊ីនរបស់អ្នក

ដំណើរការអ្វីដែល job `build-test` ដំណើរការ ដើម្បីកុំឱ្យ pipeline ក្រហមធ្វើឱ្យអ្នកភ្ញាក់ផ្អើល។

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

បន្ទាប់មកដំណើរការការត្រួតពិនិត្យគម្រោងក្រៅបណ្ដាញ។ វាមិនត្រូវការចូលប្រព័ន្ធទេ៖ តម្លៃកន្លែងដាក់ជំនួសគម្រោង Foundry។

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

ពាក្យបញ្ជាចេញដោយលេខ 0 នៅពេលយ៉ាងហោចណាស់ការត្រួតពិនិត្យមួយបានឆ្លង ហើយគ្មានការត្រួតពិនិត្យណាបរាជ័យ លេខ 1 នៅពេលការត្រួតពិនិត្យណាមួយបរាជ័យ និងលេខ 2 នៅពេលការត្រួតពិនិត្យទាំងអស់ត្រូវបានរំលង។ `azd env new` ធ្វើឱ្យបរិស្ថានថ្មីក្លាយជាបរិស្ថានលំនាំដើម ដូច្នេះពេលបញ្ចប់ សូមលុបថត `.azure/offline` ហើយដំណើរការ `azd env select <your-environment>` ដើម្បីត្រឡប់ទៅបរិស្ថានផ្ទាល់ខ្លួនរបស់អ្នក។

## ជំហានទី 2៖ សាកល្បងករណី smoke ឡើងវិញ

`smoke-cases.json` មានទម្រង់ដូចគ្នានឹងឯកសារដែល workflow smoke របស់វគ្គសិក្សាប្រើ។ ករណីនីមួយៗផ្ញើ prompt ទៅ endpoint Responses របស់ភ្នាក់ងារ ហើយពិនិត្យចម្លើយ៖

| ការអះអាង | អត្ថន័យ |
| --- | --- |
| `status` | ស្ថានភាព HTTP ត្រូវតែត្រូវគ្នា។ |
| `contains_any` | យ៉ាងហោចណាស់ពាក្យមួយត្រូវតែបង្ហាញ។ |
| `contains_all` | ពាក្យទាំងអស់ត្រូវតែបង្ហាញ។ |
| `contains_none` | មិនត្រូវមានពាក្យណាមួយបង្ហាញទេ។ |

ការផ្គូផ្គងមិនប្រកាន់អក្សរធំតូចទេ ដូច្នេះអាចទ្រាំទ្រការប្ដូរពាក្យពេចន៍ក្នុងចម្លើយរបស់ភ្នាក់ងារ។ `save_response_id_as` និង `use_previous_response_id` ភ្ជាប់វេនសន្ទនាពីរ ដែលជា​របៀបដែល `threading-turn-2` ពិនិត្យថាភ្នាក់ងារចងចាំអ្វីដែលអ្នកបាននិយាយ។

រក្សាករណី smoke ឱ្យមានចំនួនតិច និងមានតម្លៃទាប។ វាបញ្ជាក់ថាភ្នាក់ងារដំណើរការ និងស្ថិតក្នុងវិសាលភាព។ ការវាយតម្លៃជាអ្នកវិនិច្ឆ័យគុណភាព។

Pipeline ដំណើរការករណីទាំងនេះដោយប្រើ `JFolberth/ai-smoketest` action។ អ្នកអាចដំណើរការស្គ្រីប runner ដដែល ដែលបានកំណត់ជាប់នឹង commit ដដែល ពីកុំព្យូទ័រយួរដៃរបស់អ្នក។ ដំបូងដាក់ឱ្យប្រើភ្នាក់ងារ ហើយអានកំណែដែលវាបង្កើត៖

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

ជំនួស `--agent-version 1` ដោយកំណែដែល `show` បានរាយការណ៍។ មិនដាក់ flag នោះមានន័យថាសាកល្បងកំណែដែល endpoint កំពុងបម្រើ។ កំណត់ `FOUNDRY_PROJECT_ENDPOINT` ជា `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`។ លុប `smoke-tests.py` នៅពេលរួចរាល់។ វាជាច្បាប់ចម្លងដែលបានទាញយក មិនមែនជាផ្នែកមួយនៃមេរៀនទេ។

## ជំហានទី 3៖ ឱ្យ GitHub ចូល Azure ដោយមិនប្រើសម្ងាត់

OpenID Connect (OIDC) អនុញ្ញាតឱ្យ workflow ប្ដូរ token GitHub ដែលមានអាយុកាលខ្លីទៅជា token Azure។ អ្នកមិនរក្សាទុកពាក្យសម្ងាត់ទេ។ Azure ជឿទុកចិត្តលើ **ព័ត៌មានសម្ងាត់សហព័ន្ធ** ដែលបញ្ជាក់ថា៖ token ពីឃ្លាំងនេះ ជាមួយ subject នេះ អាចប្រើជាកម្មវិធីនេះបាន។ `azure/login` action `azd config set auth.useAzCliAuth true` បន្ទាប់មកធ្វើឱ្យ azd ប្រើ session Azure CLI នោះឡើងវិញ។

អ្នកមានវិធីពីរដើម្បីបង្កើតអត្តសញ្ញាណ៖

| | `azd pipeline config` | ដោយដៃ (portal ឬ `az`) |
| --- | --- | --- |
| ការខិតខំ | ពាក្យបញ្ជាអន្តរកម្មមួយ។ | ជំហានច្រើនជាង។ |
| តួនាទី | ផ្ដល់ Contributor និង User Access Administrator តាមលំនាំដើម។ `--principal-role` ប្ដូរតួនាទី។ | អ្នកផ្ដល់តួនាទីដែល Learn រាយ៖ **Foundry User** និង **Contributor** លើគម្រោង Foundry។ |
| ព័ត៌មានសម្ងាត់សហព័ន្ធ | មានតែ subject សាខា និង pull request ប៉ុណ្ណោះ។ | មួយសម្រាប់ subject នីមួយៗដែលអ្នកប្រើ រួមទាំងបរិស្ថាន។ |
| អថេរ | សរសេរអថេរឃ្លាំង។ | អ្នកសរសេរវា។ |
| ស័ក្តិសមសម្រាប់ | ការរៀនក្នុង subscription sandbox។ | Subscription ដែលប្រើរួម និង production។ |

### អ្វីដែល `azd pipeline config` ធ្វើ

`azd pipeline config` គឺជាដំណើរការអន្តរកម្ម។ វាមិនអាចដំណើរការជាមួយ `--no-prompt`បានទេ ទោះបី azd បើករបៀបមិនសួរបញ្ជាក់ដោយខ្លួនឯងក្នុង CI ក៏ដោយ។ ដោយសារវាផ្លាស់ប្ដូរ tenant របស់អ្នក មេរៀននេះ **មិនបាន** ដំណើរការវាទេ។ ការពិពណ៌នាខាងក្រោមយកពីជំនួយពាក្យបញ្ជា និងកូដប្រភព azd 1.40.2។

```bash
azd pipeline config
```

ពាក្យបញ្ជានេះ៖

1. បង្កើត ឬប្រើឡើងវិញ (`--principal-id`, `--principal-name`)ការចុះឈ្មោះកម្មវិធី Microsoft Entra និង service principal។
2. កំណត់តួនាទីឱ្យវា។ តាមលំនាំដើម គឺ Contributor និង User Access Administrator លើ subscription របស់អ្នក ដែលលើសពីតម្រូវការរបស់ pipeline ដាក់ឱ្យប្រើច្រើន។
3. បន្ថែមព័ត៌មានសម្ងាត់សហព័ន្ធដែលមាន issuer `https://token.actions.githubusercontent.com` និង audience `api://AzureADTokenExchange`។ Subject គឺ `repo:<owner>/<repo>:pull_request`សាខាបច្ចុប្បន្នរបស់អ្នក និង `main`.
4. កំណត់ repository **អថេរ**, មិនមែនសម្ងាត់ទេ៖ `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` និង `AZURE_CLIENT_ID`។ ID ទាំងនេះមិនមែនជាព័ត៌មានសម្ងាត់ទេ។ សម្ងាត់មានតែនៅក្នុង `pipeline.secrets` ប៉ុណ្ណោះ ក្នុង `azure.yaml`.
5. បន្ថែម `.github/workflows/azure-dev.yml` ចាប់ផ្ដើម នៅពេលឃ្លាំងរបស់អ្នកមិនមាន។ វាមិនបានកំណត់ជាប់ ហើយមាន `id-token: write`កម្រិតកំពូល ដូច្នេះសូមប្រើគំរូក្នុងមេរៀននេះជំនួស។

វាមិន **បង្កើត** ព័ត៌មានសម្ងាត់សហព័ន្ធសម្រាប់បរិស្ថាន GitHub ទេ។ ប្រសិនបើអ្នកប្រើ azd ជំនាន់ចាស់ ហើយប៉ារ៉ាម៉ែត្រ Bicep ឬ Terraform របស់អ្នកមានសញ្ញាដកស្រង់ សញ្ញា backslash ឬបន្ទាត់ថ្មី សូមដំណើរការវាម្តងទៀតបន្ទាប់ពីដំឡើងកំណែ azd 1.40.2 ព្រោះការចេញផ្សាយនេះបានប្តូររបៀបរក្សាទុកតម្លៃទាំងនោះ (មើលកំណត់ចំណាំការចេញផ្សាយនៅ [ប្រភព](#sources)).

កុំប្រើ `--auth-type client-credentials` សម្រាប់ pipeline នេះ។ វាបង្កើតសម្ងាត់ដែលមានអាយុកាលវែង ដែលជាអ្វីដែល OIDC ជៀសវាងបាន។

### បន្ថែមព័ត៌មានសម្ងាត់បរិស្ថាន

ការងារដែលកំណត់ `environment:` ទទួលបានប្រធានបទ OIDC `repo:<owner>/<repo>:environment:<name>`។ បរិស្ថានទាំងបីក្នុងគំរូនីមួយៗត្រូវការព័ត៌មានសម្ងាត់សហព័ន្ធផ្ទាល់ខ្លួន៖

| ការងារ | បរិស្ថាន | ប្រធានបទ |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

រក្សាទុកវាជា `credential-production.json`បន្ទាប់មកធ្វើដូចគ្នាសម្រាប់ពីរផ្សេងទៀត ដោយប្រើឈ្មោះនិងប្រធានបទរៀងៗខ្លួន។ ជំហាននេះមិនត្រូវបានដំណើរការសម្រាប់មេរៀននេះទេ៖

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

បន្ទាប់មកផ្តល់តួនាទីដែល Learn រាយបញ្ជីសម្រាប់ការដាក់ពង្រាយកូដដល់អត្តសញ្ញាណ **អ្នកប្រើ Foundry** និង **អ្នករួមចំណែក**, លើគម្រោង Foundry គោលដៅ។ កំណត់វិសាលភាពការផ្តល់តួនាទីទៅត្រឹមគម្រោង មិនមែនការជាវទេ។ ការដាក់ពង្រាយកុងតឺន័រត្រូវការតួនាទី Azure Container Registry បន្ថែម។ ប្រើគម្រោង Foundry ដាច់ដោយឡែក ហើយគួរប្រើអត្តសញ្ញាណដាច់ដោយឡែកផងដែរ សម្រាប់បរិស្ថានផលិតកម្ម។

## ជំហានទី 4៖ បង្កើតបរិស្ថាននិងអថេរ

បង្កើតបរិស្ថាននៅក្នុង **ការកំណត់** > **បរិស្ថាន**:

| បរិស្ថាន | ប្រើដោយ | ការការពារ |
| --- | --- | --- |
| `evaluation` | ការវាយតម្លៃផ្ទាល់របស់ pull request | អ្នកពិនិត្យដែលត្រូវអនុម័ត។ Pull request ពីឃ្លាំងតែមួយអាចកែប្រែឯកសារ workflow បាន ដូច្នេះការអនុម័តនេះគឺជាវិធានការដែលរារាំងកូដមិនទាន់បានពិនិត្យមិនឱ្យចូលដល់ Azure។ |
| `staging` | ដាក់ពង្រាយទៅ staging | សាខាសម្រាប់ដាក់ពង្រាយ៖ `main` ប៉ុណ្ណោះ។ |
| `production` | ដំឡើងទៅ production | អ្នកពិនិត្យដែលត្រូវអនុម័ត (រហូតដល់ប្រាំមួយនាក់), **ទប់ស្កាត់ការពិនិត្យដោយខ្លួនឯង**, សាខាសម្រាប់ដាក់ពង្រាយ៖ `main` ប៉ុណ្ណោះ។ |

របស់ការងារ `environment:` កំណត់ថាវាអានអថេរនិងសម្ងាត់របស់បរិស្ថានណា ហើយសម្ងាត់បរិស្ថាននឹងទៅដល់ការងារបានតែបន្ទាប់ពីការអនុម័តរបស់វាឆ្លងកាត់ប៉ុណ្ណោះ។ នេះជាមូលហេតុដែលគំរូអានតម្លៃ Foundry ពីបរិស្ថាននីមួយៗ។ ករណីលើកលែងតែមួយគឺ `AGENT_EVAL_ENABLED`៖ `live-eval` របស់ការងារ `if:` ត្រូវបានវាយតម្លៃមុនពេលដឹងថាជាបរិស្ថានណា ដូច្នេះកុងតាក់នោះត្រូវជា **ឃ្លាំង** អថេរ។

បន្ថែមអថេរទាំងនេះទៅ **គ្រប់** បរិស្ថាន ដោយប្រើតម្លៃផ្ទាល់ខ្លួនរបស់បរិស្ថាននោះ។ ប្រើ `gh variable set` ឬទំព័រការកំណត់៖

| ឈ្មោះ | តម្លៃ |
| --- | --- |
| `AZURE_CLIENT_ID` | លេខសម្គាល់កម្មវិធីរបស់ការចុះបញ្ជីកម្មវិធី (អតិថិជន) ។ |
| `AZURE_TENANT_ID` | លេខសម្គាល់អ្នកជួល Entra របស់អ្នក។ |
| `AZURE_SUBSCRIPTION_ID` | ការជាវដែលមានគម្រោង Foundry។ |
| `AZURE_LOCATION` | តំបន់របស់គម្រោង ឧទាហរណ៍ `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | លេខសម្គាល់ធនធាន Azure របស់គម្រោង `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | ឈ្មោះការដាក់ពង្រាយម៉ូដែលក្នុងគម្រោងនោះ ឧទាហរណ៍ `gpt-5.1`. |
| `VECTOR_STORE_ID` | កន្លែងផ្ទុកវ៉ិចទ័រដែលភ្នាក់ងារ Lesson 4 ស្វែងរក។ |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

បន្ទាប់មកបើកការវាយតម្លៃផ្ទាល់។ វានៅបិទរហូតដល់អ្នកកំណត់អថេរឃ្លាំងនេះ៖

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### សម្ងាត់ ឬអថេរ?

| តម្លៃ | រក្សាទុកជា | មូលហេតុ |
| --- | --- | --- |
| លេខសម្គាល់អតិថិជន អ្នកជួល និងការជាវ | អថេរ (ឬជាសម្ងាត់បរិស្ថាន ប្រសិនបើស្ថាប័នរបស់អ្នកចូលចិត្តបែបនេះ) | ពួកវាកំណត់អត្តសញ្ញាណអត្តសញ្ញាណ។ ពួកវាមិនមែនជាព័ត៌មានសម្ងាត់ទេ៖ ប្រធានបទរបស់ព័ត៌មានសម្ងាត់សហព័ន្ធជាអ្នកកំណត់ថាអ្នកណាអាចចូលបាន។ គំរូអាន `secrets.X || vars.X`ដូច្នេះប្រើវិធីណាក៏បាន។ |
| ចំណុចបញ្ចប់ Foundry លេខសម្គាល់គម្រោង ឈ្មោះម៉ូដែល | អថេរ | ការកំណត់រចនាសម្ព័ន្ធ។ |
| ពាក្យសម្ងាត់ សោ សម្ងាត់អតិថិជន | គ្មានកន្លែងណាទេ។ | OIDC លុបបំបាត់វា។ ប្រសិនបើអ្នកបន្ថែមមួយ សូមរក្សាទុកវាជាសម្ងាត់បរិស្ថាន ហើយកុំបង្ហាញវាឡើយ។ |

## ជំហានទី 5៖ ចម្លងនិងកែសម្រួលគំរូ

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
| `paths:` តម្រង | តម្រងមិនអាចអាន `env`បានទេ ដូច្នេះសូមប្តូរផ្លូវដែលសរសេរជាតម្លៃថេរផងដែរ។ |
| `PASS_RATE`, `MAX_ROWS` | កម្រិតកំណត់របស់ gate និងព្រំដែនទំហំសំណុំទិន្នន័យនៅក្នុង `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` និងសំណុំទិន្នន័យផ្ទាល់ខ្លួនរបស់អ្នក។ |

សកម្មភាពទាំងអស់ក្នុងគំរូត្រូវបានខ្ទាស់ទៅ SHA នៃ commit ពេញលេញ ដោយមានកំណែនៅក្នុងមតិយោបល់ខាងក្រោយ។ សូមពិនិត្យការខ្ទាស់នីមួយៗដោយខ្លួនឯង។ ពាក្យបញ្ជាបង្ហាញ commit ដែល tag ចង្អុលទៅ៖

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

សម្រាប់ `actions/checkout` នៅ `v7.0.1` វាបង្ហាញ `3d3c42e5aac5ba805825da76410c181273ba90b1`ដែលជាតម្លៃក្នុងគំរូ។

## របៀបដំណើរការរបស់ deploy workflow

`deploy-hosted-agent.yml` ដំណើរការនៅពេល push ទៅ `main` ដែលធ្វើការផ្លាស់ប្តូរលើ agent ករណី smoke test ឬ workflow ហើយក៏អាចបញ្ជាឱ្យដំណើរការតាមតម្រូវការផងដែរ។ កម្រិតកំពូលរបស់វា `permissions` នៅទទេ។ ការងារនីមួយៗស្នើសុំតែអ្វីដែលខ្លួនត្រូវការ ហើយមានតែការងារដាក់ពង្រាយពីរប៉ុណ្ណោះដែលទទួលបាន `id-token: write`.

### សាងសង់និងសាកល្បង

`build-test` មិនមានសិទ្ធិចូល Azure ទេ។ វាដំឡើងភាពអាស្រ័យរបស់ agent ហើយដំណើរការតេស្តឯកតារបស់វា (ហើយបរាជ័យប្រសិនបើគ្មានតេស្ត ព្រោះ pipeline ដែលគ្មានតេស្តមិនអាចទប់ស្កាត់អ្វីបានទេ)ផ្ទៀងផ្ទាត់ `smoke-cases.json` ដោយប្រើ `jq`បន្ទាប់មកដំណើរការ `azd ai agent doctor --local-only` ដោយប្រើតម្លៃជំនួស។

### ដាក់ពង្រាយទៅ staging

`deploy-staging` ដំណើរការនៅក្នុងបរិស្ថាន `staging` ម្តងមួយៗ (`cancel-in-progress: false`ដូច្នេះការដំណើរការថ្មីជាងនឹងរង់ចាំ ជំនួសឱ្យការកាត់ផ្តាច់ការដាក់ពង្រាយនៅពាក់កណ្ដាល)។ វាចូលដោយប្រើ OIDC បន្ទាប់មក៖

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` ដំណើរការនៅលើ runner ថ្មី ដូច្នេះ workflow កំណត់តម្លៃទាំងអស់ដែល `azure.yaml` ត្រូវការ៖ អ្នកជួល ចំណុចបញ្ចប់និងលេខសម្គាល់គម្រោង ការដាក់ពង្រាយម៉ូដែល និងកន្លែងផ្ទុកវ៉ិចទ័រ។ workflow សរសេរលទ្ធផល `show` ទៅក្នុងឯកសារនៅក្រោម `$RUNNER_TEMP` ហើយបង្ហាញតែកំណែនិងស្ថានភាពប៉ុណ្ណោះ។ ស្ថានភាពត្រូវតែជា `active`។ បន្ទាប់មកករណី smoke test ដំណើរការលើកំណែនោះតែមួយគត់។

មុនពេលដាក់ពង្រាយ workflow ធានាថា `azure.yaml` ត្រូវបានរាយបញ្ជីក្នុង `.agentignore`របស់ agent។ azd វេចខ្ចប់ `azure.yaml` ជាមួយកូដ លុះត្រាតែអ្នកដកវាចេញ ហើយការងារ production កែប្រែ `azure.yaml` នៅក្នុង workspace របស់ runner។ បើមិនដកចេញទេ ការផ្លាស់ប្តូរផ្លូវនឹងធ្វើឱ្យកញ្ចប់ផ្លាស់ប្តូរ ហើយបង្កើតកំណែថ្មី។

### ដំឡើងទៅ production

`promote-production` រង់ចាំអ្នកពិនិត្យ។ អ្នកពិនិត្យអាចអនុម័តជាច្រើនម៉ោងក្រោយពេល push ដូច្នេះការងារចាប់ផ្តើមដោយមានការការពារ៖ ប្រសិនបើ `main` មាន commit ថ្មីជាង commit ដែលការដំណើរការនេះបានសាងសង់ វានឹងឈប់។ សូមអនុម័តការដំណើរការថ្មីជាងនោះជំនួសវិញ។ បន្ទាប់មក៖

1. **ស្វែងរកកំណែដែល production កំពុងបម្រើនៅពេលនេះ.** runner ថ្មីគ្មានស្ថានភាព azd សម្រាប់ agent ទេ ដូច្នេះការងារសួរ Foundry REST API ថាចំណុចបញ្ចប់កំពុងបម្រើកំណែណា។ 404 មានន័យថានេះជាការចេញផ្សាយលើកដំបូង។
2. **ខ្ទាស់ production ទៅកំណែនោះ.** ចំណុចបញ្ចប់ប្រើកំណែថ្មីបំផុត លុះត្រាតែកម្មវិធីជ្រើសរើសកំណែបញ្ជាក់ផ្សេង ហើយ `azd deploy` អនុវត្តកម្មវិធីជ្រើសរើសនៅក្នុង `azure.yaml`។ ដូច្នេះការងារសរសេរច្បាប់ចរាចរណ៍ 100 ភាគរយសម្រាប់កំណែបច្ចុប្បន្នទៅក្នុង `azure.yaml`បន្ទាប់មកដំណើរការ `azd ai agent endpoint update "$SERVICE" --force --no-prompt` ហើយពិនិត្យលទ្ធផលដោយប្រើ `azd ai agent endpoint show "$SERVICE" -o json`។ មិនបង្កើតកំណែថ្មីទេ។
3. **ដាក់ពង្រាយកំណែសាកល្បង.** `azd deploy --no-prompt` បង្កើតកំណែថ្មី។ Production នៅតែបម្រើកំណែដែលបានខ្ទាស់។
4. **ធ្វើ smoke test លើកំណែសាកល្បង** តាមរយៈ session ដែលបានខ្ទាស់កំណែ។ Session ដែលបានខ្ទាស់នឹងនៅលើកំណែសាកល្បង ខណៈពេលដែល compute របស់វាកំពុងដំណើរការ។ បន្ទាប់ពីអស់ពេលទំនេរ (15 នាទីតាមលំនាំដើម) វានឹងបន្តនៅលើកំណែរបស់ចំណុចបញ្ចប់។
5. **ដំឡើងជាផ្លូវការ.** សរសេរច្បាប់ចរាចរណ៍ 100 ភាគរយសម្រាប់កំណែសាកល្បង ហើយដំណើរការ `endpoint update` ម្តងទៀត។
6. **ផ្ទៀងផ្ទាត់.** សំណើថ្មីដែលគ្មាន session ត្រូវតែត្រឡប់មកពីកំណែដែលបានដំឡើងជាផ្លូវការ។ ការឆ្លើយតបរាយការណ៍កំណែនោះនៅក្នុង `agent_reference.version`.
7. **ធ្វើ smoke test ម្តងទៀតដូចដែលអតិថិជនឃើញ**, ដោយគ្មានកំណែ។
8. **ត្រឡប់វិញនៅពេលបរាជ័យ.** ប្រសិនបើជំហានណាមួយបន្ទាប់ពីការដំឡើងជាផ្លូវការបរាជ័យ ការងារនឹងខ្ទាស់ទៅកំណែមុនម្តងទៀត។ វាមិនលុបកំណែសាកល្បងទេ។ មើល [rollback.md](rollback.md).

មានចំណុចបីដែលសំខាន់ ហើយការសាកល្បងឡើងវិញសម្រាប់មេរៀននេះបានសង្កេតឃើញចំណុចទាំងអស់៖

- កម្មវិធីជ្រើសរើសគឺជាតម្លៃថេរ។ azd មិនពង្រីក `${VAR}` នៅក្នុង `agentEndpoint`ទេ ដូច្នេះការងារកែឯកសារនៅក្នុង workspace របស់ runner។ ការកែប្រែនេះមិនត្រូវបាន commit ឡើយ។
- កម្មវិធីជ្រើសរើសទទួលយកច្បាប់តែមួយក្នុងអត្រា 100 ភាគរយ។ ការបែងចែកជាពីរច្បាប់ត្រូវបានបដិសេធដោយ HTTP 400 ដូច្នេះគំរូបញ្ជូនចរាចរណ៍ទាំងអស់ទៅកំណែមួយ។
- ការចេញផ្សាយលើកដំបូងមិនអាចដាក់ក្រោម gate បានទេ។ គ្មានអ្វីឱ្យខ្ទាស់ ហើយកម្មវិធីជ្រើសរើសលំនាំដើមបម្រើកំណែថ្មីបំផុត។ ការអនុម័តនិង smoke test នៅ staging នៅតែការពារវា។

## ជំហានទី 6៖ ដាក់ pull request ក្រោម gate ដោយប្រើការវាយតម្លៃ

`evaluate-agent.yml` មានការងារពីរ។

**`offline-checks`** ដំណើរការសម្រាប់ pull request ទាំងអស់ រួមទាំងពី fork។ វាដំណើរការតេស្តរបស់ agent ផ្ទៀងផ្ទាត់ករណី smoke test ពិនិត្យថានិយមន័យការវាយតម្លៃមានគោលដៅ agent មួយ និង evaluator យ៉ាងតិចមួយ ហើយបរាជ័យប្រសិនបើសំណុំទិន្នន័យទទេ មានជួរដេកដែលគ្មាន `query`ឬមានច្រើនជាង `MAX_ROWS` ជួរដេក។ វាមិនចំណាយ token ទេ។

**`live-eval`** ដំណើរការតែនៅពេលលក្ខខណ្ឌទាំងអស់នេះពិត៖ អថេរឃ្លាំង `AGENT_EVAL_ENABLED` គឺជា `true`pull request មកពីឃ្លាំងតែមួយ វាមិនមែនជា draft ហើយអ្នកនិពន្ធមិនមែនជា Dependabot។ pull request ពី fork និង Dependabot មិនទទួលបានសម្ងាត់ឬ OIDC token ទេ ដូច្នេះពួកវាមិនអាចទៅដល់ការងារនេះបានឡើយ។ ការងារនេះ៖

1. ដាក់ពង្រាយកូដរបស់ pull request ជា **agent បណ្ដោះអាសន្ន** ដែលមានឈ្មោះ `<agent>-pr<number>-<run id>`ដោយផ្តល់ឈ្មោះថ្មីដល់សេវាកម្មក្នុងច្បាប់ចម្លងរបស់ runner នៃ `azure.yaml`។ Pull request នីមួយៗសាកល្បងកូដផ្ទាល់ខ្លួន ហើយមិនប៉ះពាល់ដល់ agent ពិតទេ។
2. ធ្វើ smoke test លើ agent បណ្ដោះអាសន្ន។ សំណើថោកៗចំនួនប្រាំបញ្ជាក់ថាការដាក់ពង្រាយដំណើរការមុនពេលការវាយតម្លៃចំណាយ token របស់អ្នកវាយតម្លៃ។
3. ចុះបញ្ជីការវាយតម្លៃដោយប្រើឈ្មោះដែលមានតែមួយសម្រាប់ការដំណើរការនេះ ចាប់ផ្តើមវា ហើយរង់ចាំ៖

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. បង្កើតវត្ថុបុរាណ **ភស្តុតាង** ដោយប្រើ `evals/evidence.jq`សរសេរតារាងសង្ខេបទៅក្នុងការងារ ហើយធ្វើឱ្យការត្រួតពិនិត្យបរាជ័យ ប្រសិនបើ gate បរាជ័យ។
5. តែងតែ លុបការវាយតម្លៃនិង agent បណ្ដោះអាសន្ន ទោះបីបរាជ័យឬត្រូវបានលុបចោលក៏ដោយ៖

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### របៀបគណនាអត្រាជោគជ័យ

`--fail-on "pass-rate=0.8"` គណនាចំនួនជួរដេកដែលជោគជ័យចែកនឹងចំនួនជួរដេកសរុប។ ជួរដេកដែលបរាជ័យ មានកំហុស ឬរំលង សុទ្ធតែរាប់បញ្ចូលក្នុងការគណនា ដូច្នេះជួរដេកខូចមួយមានផលប៉ះពាល់ដូចចម្លើយខុសមួយដែរ។

និយមន័យនៅក្នុង `evals/azure.eval.yaml` ប្រើ `builtin.relevance` evaluator ដែលភ្ជាប់មកជាមួយ ដើម្បីដាក់ពិន្ទុចម្លើយនីមួយៗពី 1 ដល់ 5។ ជួរដេកជោគជ័យនៅពេលពិន្ទុរបស់វាស្មើឬលើសកម្រិតកំណត់របស់ evaluator ដែលជា 3 លុះត្រាតែអ្នកកំណត់ `initializationParameters.threshold`។ ការសាកល្បងឡើងវិញបានបញ្ជាក់ថាកម្រិតកំណត់តាម evaluator នីមួយៗត្រូវបានអនុវត្ត។ ម៉ូដែលអ្នកវិនិច្ឆ័យមកពី `MODEL_DEPLOYMENT`ដូច្នេះការដំណើរការមិនត្រូវការការដាក់ពង្រាយផ្សេងទៀតទេ។

មានចំណុចពីរដែលចំណាយពេលក្នុងការសាកល្បងឡើងវិញ៖

- **ផ្គូផ្គងការឆ្លើយតបទៅនឹង `{{sample.output_text}}`.** ការផ្គូផ្គងលំនាំដើមបញ្ជូន `sample.output_items`ដែលបង្កកំហុសលើជួរដេកដែល agent បានហៅឧបករណ៍ MCP ដែលបានបង្ហោះ។ ជួរដេកដែលមានកំហុសត្រូវបានរាប់បញ្ចូលក្នុងអត្រាជោគជ័យ។
- **ប្រើឈ្មោះការវាយតម្លៃ មិនមែនលេខសម្គាល់របស់វា សម្រាប់ការដំណើរការលើកដំបូង.** `azd ai eval run start` ត្រូវការ `--eval <name>` និង `--path`។ runner ថ្មីរបស់ `create` តែងតែបង្កើតក្រុមការវាយតម្លៃថ្មី ដូច្នេះការដំណើរការនីមួយៗមានឈ្មោះផ្ទាល់ខ្លួន ហើយលុបវាចោល។

### កូដចេញ

Learn បញ្ជាក់ថាពាក្យបញ្ជាចេញដោយលេខ 1 សម្រាប់ការរំលោភគុណភាព និងការបរាជ័យប្រតិបត្តិការ។ ក្នុងការសាកល្បងឡើងវិញ azd 1.40.2 ជាមួយ `azure.ai.evaluations` 1.0.0-beta.2 ចេញដោយលេខ **2** សម្រាប់ការរំលោភគុណភាព និងលេខ **1** សម្រាប់កំហុសប្រតិបត្តិការ។ workflow ចាត់ទុកលេខកូដចេញដែលមិនមែនសូន្យទាំងអស់ថាជាការបរាជ័យ ដូច្នេះវាមិនពឹងផ្អែកលើភាពខុសគ្នានេះទេ។ ស្គ្រីបផ្ទាល់ខ្លួនរបស់អ្នកក៏គួរធ្វើដូចគ្នាដែរ។

### អ្វីដែលភស្តុតាងមានរួមបញ្ចូល

ការនាំចេញដើមមានចម្លើយពេញលេញរបស់ agent តំណរបាយការណ៍ និងឈ្មោះអ្នកប្រើ ដូច្នេះ workflow មិនដែលផ្ទុកវាឡើងទេ។ `evals/evidence.jq` ចម្លងតែបញ្ជីដែលបានអនុញ្ញាតប៉ុណ្ណោះ៖ ការកំណត់ gate ស្ថានភាព និងចំនួននៃការដំណើរការ ការប្រើប្រាស់ token ហើយសម្រាប់ជួរនីមួយៗ មានសំណួរ កំណែ agent អ្នកវាយតម្លៃ ពិន្ទុ កម្រិតកំណត់ ស្លាក និងមូលហេតុរបស់អ្នកវិនិច្ឆ័យដែលកាត់ត្រឹម 300 តួអក្សរ។ មូលហេតុនោះអាចដកស្រង់ពាក្យពីរបីម៉ាត់ពីចម្លើយ ដូច្នេះចាត់ទុកឯកសារនេះថាមានព័ត៌មានរសើប។ វាត្រូវបានរក្សាទុករយៈពេល 14 ថ្ងៃ។ ឯកសារដើមត្រូវបានលុបក្នុងជំហានសម្អាត។

### ដំណើរការ gate ដោយខ្លួនឯង

មុនពេលទុកចិត្ត CI សូមដំណើរការ gate លើ agent ដែលបានដាក់ឱ្យប្រើប្រាស់របស់អ្នក។ `evals/azure.eval.yaml` គោលដៅ `dev-onboarding`.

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

យក `<run-id>` ពី `run start` លទ្ធផល។ បញ្ជូនកូដចេញរបស់ gate ទៅកាន់ `--arg gate_exit`. `export.json` មានចម្លើយពេញលេញ និងតំណរបាយការណ៍ ដូច្នេះវាត្រូវបានដាក់ក្នុង git-ignore។ លុបវានៅពេលអ្នកប្រើរួច។ នៅលើ PowerShell សូមជំនួស `"$FOUNDRY_PROJECT_ENDPOINT"` ដោយ `$env:FOUNDRY_PROJECT_ENDPOINT` ហើយប្រើ `cd lesson-13-agent-cicd\evals`.

### ជម្រើសផ្សេងៗ (បែតា)

Learn ក៏ពិពណ៌នាអំពី `microsoft/ai-agent-evals` សកម្មភាព GitHub (`v3-beta`)ដែលទទួលយកលេខសម្គាល់ agent ជា `name:version`។ វាជា **បែតា**, វាជាស្លាកដែលអាចផ្លាស់ប្ដូរបាន ហើយមេរៀននេះមិនបានដំណើរការវាទេ។ ប្រសិនបើអ្នកជ្រើសយកវា សូមបិទកំណែឱ្យជាប់នឹង commit ដែលបានពិនិត្យ ដូចសកម្មភាពផ្សេងទៀតទាំងអស់នៅទីនេះ។

### កំណត់ចំណាំអំពី Evals API

OpenAI Python SDK បង្ហាញសេចក្ដីជូនដំណឹងថា Evals API របស់វេទិកា OpenAI ត្រូវបានលែងប្រើ ដោយមានកាលបរិច្ឆេទបិទនៅថ្ងៃទី 30 ខែវិច្ឆិកា ឆ្នាំ 2026។ ការដំណើរការវាយតម្លៃសម្រាប់មេរៀននេះនៅតែជោគជ័យនៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 ហើយទំព័រ Learn សម្រាប់ `azd ai eval` និង GitHub Action ដែលបានពិនិត្យនៅថ្ងៃនោះ មិនបានលើកឡើងពីការលែងប្រើនេះទេ។ មេរៀននេះប្រើ `azd ai eval`ដែលជា​វិធីដែល Learn ចងក្រងជាឯកសារសម្រាប់ pipeline។ សូមពិនិត្យទំព័រ Learn ឡើងវិញនៅក្នុង [ប្រភព](#sources) មុនពេលយកវាទៅប្រើបន្ត ហើយតាមដានមើលការផ្លាស់ប្ដូរ។

## ការការពារសាខា

ការពារ `main` នៅក្នុង **ការកំណត់** > **សាខា** (ឬសំណុំច្បាប់):

- តម្រូវឱ្យមាន pull request មុនពេលបញ្ចូល ហើយតម្រូវឱ្យមានការអនុម័តពី Code Owners។ បន្ថែមធាតុ `CODEOWNERS` សម្រាប់ `.github/workflows/` ដូច្នេះការផ្លាស់ប្ដូរ workflow ត្រូវការការពិនិត្យពីអ្នកដែលទទួលខុសត្រូវលើ pipeline។
- តម្រូវឱ្យមានការត្រួតពិនិត្យស្ថានភាព **ការត្រួតពិនិត្យក្រៅប្រព័ន្ធ** និង **វាយតម្លៃ agent របស់ pull request**.
- តម្រូវឱ្យសាខាទាន់សម័យមុនពេលបញ្ចូល។
- ទប់ស្កាត់ការបង្ខំ push និងការលុប។

ការងារដែលត្រូវបានតម្រូវ ហើយ **រំលង** ត្រូវបានរាយការណ៍ថា `Success` ហើយមិនរារាំងការបញ្ចូលទេ។ ដូច្នេះហើយ pull request ពី fork, pull request ជាសេចក្ដីព្រាង និងករណីដែលមិនបានកំណត់ `AGENT_EVAL_ENABLED` អាចឆ្លងកាត់ gate ផ្ទាល់បាន។ សម្រាប់ការរួមចំណែកពី fork សូមពិនិត្យការផ្លាស់ប្ដូរ រួច push សាខាទៅកាន់ repository របស់អ្នក ដើម្បីឱ្យ pull request មកពី repository ដូចគ្នា ហើយដំណើរការ gate។ ចាត់ទុកការខ្វះ `AGENT_EVAL_ENABLED` ថាជា gate ដែលបានបិទ មិនមែនជាការឆ្លងកាត់ទេ។

## ការគ្រប់គ្រងចំណាយ

| វិធីសាស្ត្រ | របៀបដែលគំរូប្រើវា |
| --- | --- |
| តម្រងផ្លូវ | workflow ទាំងពីរដំណើរការតែនៅពេល agent ការវាយតម្លៃ ករណីសាកល្បង smoke ឬឯកសារ workflow មានការផ្លាស់ប្ដូរប៉ុណ្ណោះ។ |
| ការប្រតិបត្តិដំណាលគ្នា | ការវាយតម្លៃលុបចោលការដំណើរការចាស់ជាងនៃ pull request ដូចគ្នា។ ការងារដាក់ឱ្យប្រើប្រាស់វិញត្រូវបានតម្រង់ជាជួរ ដូច្នេះការដាក់ឱ្យប្រើប្រាស់មិនត្រូវបានកាត់ផ្ដាច់នៅពាក់កណ្ដាលឡើយ។ |
| ច្បាប់រំលង | pull request ជាសេចក្ដីព្រាង pull request ពី fork និង pull request របស់ Dependabot មិនចាប់ផ្ដើមការងារផ្ទាល់ទេ។ |
| កុងតាក់ | ការងារផ្ទាល់នៅតែបិទរហូតដល់ `AGENT_EVAL_ENABLED` គឺ `true`. |
| កម្រិតកំណត់ចំនួនជួរ | `MAX_ROWS` (25) បរាជ័យការងារក្រៅប្រព័ន្ធ មុនពេលប្រើ token ណាមួយ។ |
| សំណុំទិន្នន័យតូចៗ | ការវាយតម្លៃដែលមានប្រាំជួរប្រើ token របស់អ្នកវិនិច្ឆ័យប្រហែល 10 ទៅ 12 ពាន់ ហើយចំណាយពេល 50 ទៅ 75 វិនាទី។ |

ការហៅអ្នកវិនិច្ឆ័យប្រើប្រាស់កូតា token ក្នុងមួយនាទីរបស់ deployment ដូច្នេះ pull request ពីរដែលវាយតម្លៃក្នុងពេលតែមួយអាចទទួល HTTP 429 នៅលើ deployment តូចមួយ។ ប្រសិនបើរឿងនេះកើតឡើង សូមប្រើ deployment ដាច់ដោយឡែកសម្រាប់ CI។ ប្រសិនបើ runner ឈប់ដំណើរការមុនជំហានសម្អាត agent និងការវាយតម្លៃបណ្ដោះអាសន្ននឹងនៅសល់។ ម្ដងម្កាល សូមស្វែងរកអ្វីដែលនៅសល់៖ agent មានឈ្មោះ `<agent>-pr<number>-<run id>`ការវាយតម្លៃមានឈ្មោះ `pr<number>-<run id>-<attempt>`។ ការលុបការវាយតម្លៃមិនលុបសំណុំទិន្នន័យដែលវាបានអានទេ៖ បន្ទាប់ពីដំណើរការពាក្យបញ្ជារបស់មេរៀននេះឡើងវិញ សំណុំទិន្នន័យដែលមានឈ្មោះ `eval-data-<timestamp>` ដែលត្រូវនឹង `evals/dataset.jsonl` នៅតែមាននៅក្នុង project ដូច្នេះសូមស្វែងរក និងសម្អាតវាផងដែរ (មើល [ការសម្អាត](#clean-up))។ កុំកំណត់ឱ្យ gate របស់ pull request ដំណើរការឡើងវិញតាមកាលវិភាគ។ ការវាយតម្លៃបន្តបន្ទាប់លើ production គឺ [មេរៀនទី 12](../lesson-12-production-monitoring/README.md).

## ត្រឡប់ទៅកំណែមុន

`rollback.md` ជាសៀវភៅណែនាំប្រតិបត្តិការ។ សេចក្ដីសង្ខេបខ្លី៖ ការត្រឡប់ទៅកំណែមុនគឺជាការផ្លាស់ប្ដូរការបញ្ជូន មិនមែនការដាក់ឱ្យប្រើប្រាស់ឡើងវិញទេ។ កំណត់ endpoint ឱ្យប្រើកំណែចុងក្រោយដែលដំណើរការល្អដោយប្រើ `azd ai agent endpoint update`បន្ទាប់មកផ្ទៀងផ្ទាត់ថាកំណែណាកំពុងឆ្លើយតប។ កុំប្រញាប់លុបកំណែដែលមានបញ្ហា។ Learn បញ្ជាក់ច្បាស់ថាការលុបមិនមែនជាការត្រឡប់ទៅកំណែមុនទេ។

## ពង្រឹង pipeline

| ការអនុវត្ត | មូលហេតុ |
| --- | --- |
| កំណត់សកម្មភាពនីមួយៗឱ្យជាប់នឹង SHA ពេញលេញរបស់ commit ហើយដាក់កំណែនៅក្នុងមតិយោបល់ខាងចុង | ស្លាកអាចផ្លាស់ប្ដូរបាន។ ស្លាកដែលត្រូវបានលួចគ្រប់គ្រងអាចដំណើរការក្នុង pipeline របស់អ្នកដោយប្រើសិទ្ធិរបស់អ្នក។ |
| អនុញ្ញាតឱ្យ Dependabot ធ្វើបច្ចុប្បន្នភាព pin | មើល snippet ខាងក្រោម។ វាធ្វើបច្ចុប្បន្នភាព SHA និងមតិយោបល់ជាមួយគ្នា។ |
| បើកគោលការណ៍ repository ដែលតម្រូវឱ្យសកម្មភាពប្រើ SHA ពេញលេញរបស់ commit | បន្ទាប់មកវេទិកានឹងបដិសេធសកម្មភាពដែលមិនបាន pin ជំនួសឱ្យការពឹងផ្អែកលើការពិនិត្យ។ |
| `permissions: {}` នៅផ្នែកខាងលើ បន្ទាប់មកកំណត់តាមការងារនីមួយៗ | ការងារមួយមិនទទួលបានអ្វីដែលវាមិនបានស្នើសុំទេ។ `id-token: write` បង្ហាញតែនៅលើការងារដែលចូល Azure ប៉ុណ្ណោះ។ |
| `persist-credentials: false` នៅពេល checkout | token របស់ការងារមិនត្រូវបានទុកនៅក្នុង repository ដែលបាន checkout ទេ។ |
| កុំប្រើ `pull_request_target` ជាមួយកូដពី pull request ឡើយ | វាដំណើរការដោយប្រើ secrets។ គំរូទាំងនេះប្រើ `pull_request`. |
| កុំដាក់ `${{ github.event.* }}` អត្ថបទនៅក្នុង `run:` | ចំណងជើង និងឈ្មោះសាខាដែលមិនទុកចិត្តអាចក្លាយជាកូដ shell។ បញ្ជូនវាតាមរយៈ `env:`. |
| កុំបង្ហាញ `azd env get-values` ឬ `azd ai agent show` លទ្ធផលដើម | វាមានលេខសម្គាល់ និង endpoint។ បង្ហាញតែវាលទាំងពីរដែលអ្នកត្រូវការ។ |
| កុំដាក់លេខសម្គាល់នៅក្នុងជំហាន `env:` ដែលអ្នកមិនអាចលាក់បាន | GitHub បង្ហាញតម្លៃ `env:` របស់ជំហាននៅផ្នែកខាងលើនៃ log របស់វា ដូច្នេះគំរូទាំងនេះបញ្ជូនលេខសម្គាល់ run តាមរយៈឯកសារនៅក្នុង `$RUNNER_TEMP`. |
| ពិនិត្យការផ្លាស់ប្ដូរទៅកាន់ `.github/workflows/` តាមរយៈ Code Owners | pull request ពី repository ដូចគ្នាអាចកែ workflow ដែលទទួលសិទ្ធិចូល Azure បាន។ ការអនុម័តពី `evaluation` environment គឺជាវិធានការត្រួតពិនិត្យទីពីរ។ |

Dependabot អានតែ workflow នៅក្រោម `.github/workflows/`ប៉ុណ្ណោះ ដូច្នេះសូមចម្លងគំរូជាមុនសិន។ រក្សាទុកវាជា `.github/dependabot.yml`:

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
| `azure/login` បរាជ័យដោយមាន `AADSTS70021`គ្មានកំណត់ត្រាអត្តសញ្ញាណសហព័ន្ធដែលត្រូវគ្នា | OIDC subject របស់ការងារមិនមាន federated credential ទេ។ ការងារដែលប្រើ `environment:` ប្រើ subject របស់ environment ហើយ `azd pipeline config` មិនបង្កើត subject ទាំងនោះទេ។ | បន្ថែម credential សម្រាប់ `repo:<owner>/<repo>:environment:<name>` ([ជំហានទី 3](#add-the-environment-credentials)). |
| `azure/login` មិនអាចទទួលបាន ID token | ការងារខ្វះ `id-token: write`. | បន្ថែមសិទ្ធិនោះតែទៅការងារនេះប៉ុណ្ណោះ។ |
| `azd deploy` ឬ `azd ai agent delete` បរាជ័យដោយមានកំហុសសិទ្ធិចូលប្រើ (ជាទូទៅ HTTP 403) | អត្តសញ្ញាណមិនមានសិទ្ធិ Foundry User ឬ Contributor នៅលើ project ទេ។ | ផ្ដល់តួនាទីទាំងពីរនៅកម្រិត project។ |
| `azd ai agent show` បរាជ័យនៅលើ environment azd ថ្មី | `show` អានតម្លៃដែល `azd deploy` សរសេរទៅក្នុង environment azd ហើយ runner ថ្មីមិនទាន់មានតម្លៃទាំងនោះទេ។ | ដំណើរការ `show` បន្ទាប់ពី `azd deploy` នៅក្នុងការងារដូចគ្នា។ `azd ai agent endpoint show` ដំណើរការលើ environment ថ្មីបាន។ |
| `azd ai agent doctor` (ដោយគ្មាន `--local-only`) បរាជ័យលើ **Hosted agent កំពុងដំណើរការ** | agent មិនទាន់ត្រូវបានដាក់ឱ្យប្រើប្រាស់ទៅក្នុង project នោះទេ។ | ដំណើរការ `azd deploy`។ Pipeline ប្រើតែ `--local-only` មុនពេលដាក់ឱ្យប្រើប្រាស់។ |
| "ឈប់ប្រសិនបើមាន commit ថ្មីជាងនេះត្រូវបានបញ្ចូល" | អ្នកបានអនុម័ត ឬដំណើរការឡើងវិញនូវ run ចាស់ជាង។ | អនុម័ត run ថ្មីបំផុត។ ការត្រឡប់ទៅកំណែមុនគឺជាការកំណត់ pin ឡើងវិញ មិនមែនការដំណើរការឡើងវិញទេ ([rollback.md](rollback.md)). |
| ករណី smoke បរាជ័យនៅលើ `contains_any` | អាចជាការថយចុះពិតប្រាកដ ឬការប្រែប្រួលពាក្យ។ | អានចម្លើយនៅក្នុង log របស់ការងារ រួចដំណើរការករណីដដែលពីកុំព្យូទ័ររបស់អ្នក ([ជំហានទី 2](#step-2-replay-the-smoke-cases))បន្ទាប់មកកែសេចក្ដីណែនាំ ឬពង្រីកពាក្យដែលត្រូវគ្នា។ |
| ការវាយតម្លៃមាន `errored` ជួរ | ការផ្គូផ្គងចម្លើយតាមលំនាំដើមមានកំហុសលើជួរដែលហៅ tool។ | ផ្គូផ្គង `response` ទៅជា `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` បរាជ័យ | ការដំណើរការលើកដំបូងត្រូវការឈ្មោះការវាយតម្លៃ និង `--path`. | បញ្ជូនឈ្មោះ ដូចដែល workflow ធ្វើ។ |
| ជំហាន gate ចេញដោយលេខ 2 | ការរំលោភលើគុណភាព (មើល [កូដចេញ](#exit-codes)). | អានតារាងសង្ខេបការងារ រួចកែ agent ឬកម្រិតកំណត់។ |
| `azd ai eval` ព្រមានថាមិនអាចអានស្ថានភាពផ្នែកបន្ថែមបាន | `delete` បានដំណើរការនៅខាងក្រៅ project azd។ ការព្រមាននេះមិនបង្កបញ្ហាទេ។ | មិនអើពើវា។ ពិនិត្យមើលថាការវាយតម្លៃត្រូវបានលុបហើយ។ |
| ការវាយតម្លៃជួប HTTP 429 | កូតារបស់ deployment អ្នកវិនិច្ឆ័យអស់ហើយ។ | រង់ចាំហើយដំណើរការឡើងវិញ បង្កើនកូតា ឬប្រើ deployment ដាច់ដោយឡែកសម្រាប់ CI។ |
| "គ្មានតេស្ត/តេស្ត_*.មានកំហុស py" | agent មិនមាន unit test ទេ។ | បន្ថែមតេស្ត។ Pipeline ដែលគ្មានតេស្ត មិនអាចធ្វើជា gate លើអ្វីបានទេ។ |
| agent ដែលនៅសល់មានឈ្មោះ `<agent>-pr<number>-<run id>` | ជំហានសម្អាតមិនបានដំណើរការទេ។ | លុបពួកវានៅក្នុង Foundry portal។ |

## សម្អាត

ប្រសិនបើអ្នកបានបង្កើត pipeline ពិតប្រាកដសម្រាប់អនុវត្ត សូមលុបអ្វីៗដែលអ្នកបានបង្កើត៖

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

ពាក្យបញ្ជាដំបូងលុប agent ដែល `dev-onboarding` service នៅក្នុង `azure.yaml` ពិពណ៌នា ដោយលុបគ្រប់កំណែរបស់វា។ ដំណើរការវានៅក្នុងថត agent៖ azd ស្វែងរកឈ្មោះ service នៅក្នុង `azure.yaml`ដូច្នេះឈ្មោះ agent ដែលខុសពីឈ្មោះ service នឹងត្រូវបដិសេធ។ បន្ថែម `--version <number>` ដើម្បីលុបកំណែតែមួយ។ `azd ai eval delete` លុបការវាយតម្លៃ និងការដំណើរការរបស់វា ប៉ុន្តែមិនលុបសំណុំទិន្នន័យដែលវាបានអានទេ។ សំណុំទិន្នន័យដែលមានឈ្មោះ `eval-data-<timestamp>` ដែលជួររបស់វាត្រូវនឹង `evals/dataset.jsonl` នៅតែមានក្នុង project ដូច្នេះសូមរាយបញ្ជី និងលុបវាផងដែរ។ ពាក្យបញ្ជាសំណុំទិន្នន័យមកពីផ្នែកបន្ថែមបែតាដាច់ដោយឡែក ហើយ `azure.ai.dataset` និង [មេរៀនទី 9](../lesson-9-agent-optimizer/README.md#clean-up) បង្ហាញពីរបៀបដំឡើងវា ពាក្យបញ្ជា និងមូលហេតុដែលគួរពិនិត្យជួររបស់សំណុំទិន្នន័យ មុនពេលលុបតាមបុព្វបទរបស់វា។ បន្ទាប់មកលុប environment នៅក្នុង **ការកំណត់** > **Environment** និង `AGENT_EVAL_ENABLED` អថេរ ហើយលុប workflow ដែលបានចម្លង។ ការលុប app registration នឹងលុប federated credential របស់វាផងដែរ។

## អ្វីដែលបានផ្ទៀងផ្ទាត់

បានពិនិត្យនៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 ជាមួយ azd 1.40.2, `azure.ai.agents` 1.3.1 និង `azure.ai.evaluations` 1.0.0-beta.2 (**បែតា**).

**ដំណើរការផ្ទាល់** លើ project Microsoft Foundry សាកល្បង ដោយដំណើរការពាក្យបញ្ជាដែល workflow ដំណើរការដោយដៃ ជាមួយអត្តសញ្ញាណអ្នកអភិវឌ្ឍន៍៖

- យក Lesson 4 `azure.yaml` ទៅក្នុងថតសាកល្បងជាមួយ `azd ai agent init --template`បន្ទាប់មក `azd deploy --no-prompt`.
- ករណី smoke ទាំងប្រាំ (ជោគជ័យ 5 ក្នុងចំណោម 5)ទាំងតាមរយៈស្គ្រីប runner នៅក្នុង [ជំហានទី 2](#step-2-replay-the-smoke-cases) និងជាសំណើធម្មតានៅក្នុង [`rollback.md`](rollback.md)នៅក្នុង bash និង PowerShell។
- កំណត់ endpoint ឱ្យប្រើកំណែមួយ ដាក់កំណែថ្មីឱ្យប្រើប្រាស់ ផ្សព្វផ្សាយវា ពិនិត្យកំណែដែលកំពុងបម្រើតាមរយៈ `agent_reference.version`ត្រឡប់ទៅកំណែមុន ហើយ `azd ai agent delete --version`.
- ការផ្លាស់ប្ដូរ `.agentignore` ៖ ដោយប្រើ `.agentignore`, `azd package` ផ្ទាល់របស់ Lesson 4 បានដាក់ `azure.yaml` ក្នុងកញ្ចប់កូដ។ ដោយមិនរាប់បញ្ចូល `azure.yaml` ការផ្លាស់ប្ដូរឧបករណ៍ជ្រើសកំណែ ហើយដំណើរការ `azd deploy --no-prompt` ម្ដងទៀត មិនបានបង្កើតកំណែថ្មីទេ។
- gate ការវាយតម្លៃ៖ `create`, `run start`, `run show --wait --fail-on`, `run output export`និង `delete`រួមទាំងតម្រងភស្តុតាង កម្រិតកំណត់តាមអ្នកវាយតម្លៃ និងកូដចេញ។
- លំហូរការងារដែលបង្កើត agent បណ្ដោះអាសន្នមួយសម្រាប់ pull request នីមួយៗ និងសម្អាតវាចោល។
- `azd ai agent doctor --local-only` (ជោគជ័យ 7 បរាជ័យ 0 រំលង 8).

**បានពិនិត្យក្រៅបណ្ដាញ:** `tests/test_agent_cicd.py` ញែកលំហូរការងារទាំងពីរ ហើយពិនិត្យ pins, permissions, triggers, ករណី smoke test, ឯកសារវាយតម្លៃ, តម្រងភស្តុតាង និងពាក្យបញ្ជា និង flags នៅក្នុង README នេះ។ `actionlint` កំណែ 1.7.12 មិនបានរាយការណ៍បញ្ហាអ្វីពី ShellCheck សម្រាប់គំរូទាំងពីរទេ។

**មិនបានដំណើរការ:**

- ការដំណើរការលំហូរការងារដែលបង្ហោះលើ GitHub ដែលមានន័យថា ការអនុម័តបរិស្ថាន ការចូលដោយប្រើ OIDC ពី runner អាកប្បកិរិយា concurrency ខណៈការងាររង់ចាំការអនុម័ត និងការបង្ហោះ artifact មិនទាន់ត្រូវបានសាកល្បងទេ។
- `azd pipeline config` និង `az ad app federated-credential create`. ការពិពណ៌នារបស់ពួកវាផ្អែកលើអត្ថបទជំនួយ និងកូដប្រភព azd។
- នេះ `microsoft/ai-agent-evals` សកម្មភាព។
- សំណុំតួនាទី Azure អប្បបរមា។ ការសាកល្បងឡើងវិញបានប្រើអត្តសញ្ញាណអ្នកអភិវឌ្ឍន៍។
- ថាតើការលុបភ្នាក់ងារមួយ ក៏លុបអត្តសញ្ញាណភ្នាក់ងារ Entra របស់វាដែរឬទេ។
- គម្រោង staging និង production ដាច់ដោយឡែកពីគ្នា។ ការសាកល្បងឡើងវិញបានប្រើគម្រោងតែមួយសម្រាប់ដំណាក់កាលទាំងពីរ។

## ប្រភព

- [រៀបចំ CI/CD សម្រាប់ភ្នាក់ងារដែលបង្ហោះ ដោយប្រើ Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (មើលជាមុន)
- [រៀបចំ CI/CD សម្រាប់ភ្នាក់ងារដែលបង្ហោះ](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [របៀបដំណើរការការវាយតម្លៃក្នុង GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (មើលជាមុន)
- [ដំណើរការការវាយតម្លៃភ្នាក់ងារដោយប្រើ azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (មើលជាមុន)
- [ទិដ្ឋភាពទូទៅនៃផ្នែកបន្ថែម Microsoft Foundry evaluations](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [ដំឡើងឋានៈភ្នាក់ងារដែលបង្ហោះទៅ production ដោយប្រើ Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [គ្រប់គ្រងភ្នាក់ងារដែលបង្ហោះ](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [វដ្តជីវិតនៃការអភិវឌ្ឍភ្នាក់ងារនៅក្នុង Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [ភ្នាក់ងារដែលបង្ហោះក្នុង Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [កាលវិភាគចូលនិវត្តន៍ម៉ូដែល](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [ផ្ទៀងផ្ទាត់ភាពត្រឹមត្រូវទៅ Azure ពី GitHub Actions ដោយប្រើ OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [ស្វែងយល់ពីការគាំទ្ររបស់ Azure Developer CLI សម្រាប់ CI/បំពង់ CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [កំណត់ចំណាំចេញផ្សាយ azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [អំពីការពង្រឹងសុវត្ថិភាពដោយប្រើ OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [គ្រប់គ្រងបរិស្ថានសម្រាប់ការដាក់ពង្រាយ](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [ឯកសារយោងសម្រាប់ការប្រើប្រាស់ប្រកបដោយសុវត្ថិភាព](https://docs.github.com/en/actions/reference/security/secure-use)
- [ធ្វើឱ្យ actions របស់អ្នកទាន់សម័យជាមួយ Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [ប្រើ conditions ដើម្បីគ្រប់គ្រងការប្រតិបត្តិការងារ](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) និង [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## ជំហានបន្ទាប់

- តាមដានភ្នាក់ងារបន្ទាប់ពីការចេញផ្សាយ៖ [មេរៀនទី 12៖ ការតាមដាន production](../lesson-12-production-monitoring/README.md).
- កែលម្អភ្នាក់ងារពី traces របស់វា មុនពេលចេញផ្សាយលើកក្រោយ៖ [មេរៀនទី 9៖ Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- ដំណើរការការងារតាមកាលវិភាគលើភ្នាក់ងាររបស់អ្នក៖ [មេរៀនទី 10៖ routines](../lesson-10-routines/README.md).
- ផ្តល់ memory និង skills ដល់ភ្នាក់ងារ៖ [មេរៀនទី 14៖ memory និង skills](../lesson-14-memory-and-skills/README.md).
- ពិនិត្យមើលការដាក់ពង្រាយឡើងវិញ៖ [មេរៀនទី 4](../lesson-4-agentdeployment/README.md) និង [មេរៀនទី 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->