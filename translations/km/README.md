# បង្កើត AI Agents ពីសូន្យរហូតដល់ដាក់ឱ្យប្រើប្រាស់ជាក់ស្តែង

![បង្កើត AI Agents ពីសូន្យរហូតដល់ដាក់ឱ្យប្រើប្រាស់ជាក់ស្តែង](../../translated_images/km/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 ការគាំទ្រច្រើនភាសា

#### ការបកប្រែដែលថែរក្សាដោយ [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[អារ៉ាប់](../ar/README.md) | [បង់ក្លាដែស](../bn/README.md) | [ប៊ុលហ្គារី](../bg/README.md) | [ភូមា (មីយ៉ាន់ម៉ា)](../my/README.md) | [ចិន (អក្សរសាមញ្ញ)](../zh-CN/README.md) | [ចិន (អក្សរបុរាណ ហុងកុង)](../zh-HK/README.md) | [ចិន (អក្សរបុរាណ ម៉ាកាវ)](../zh-MO/README.md) | [ចិន (អក្សរបុរាណ តៃវ៉ាន់)](../zh-TW/README.md) | [ក្រូអាត](../hr/README.md) | [ឆែក](../cs/README.md) | [ដាណឺម៉ាក](../da/README.md) | [ហូឡង់](../nl/README.md) | [អេស្តូនី](../et/README.md) | [ហ្វាំងឡង់](../fi/README.md) | [បារាំង](../fr/README.md) | [អាល្លឺម៉ង់](../de/README.md) | [ក្រិក](../el/README.md) | [ហេព្រើរ](../he/README.md) | [ហិណ្ឌូ](../hi/README.md) | [ហុងគ្រី](../hu/README.md) | [ឥណ្ឌូណេស៊ី](../id/README.md) | [អ៊ីតាលី](../it/README.md) | [ជប៉ុន](../ja/README.md) | [កណ្ណដា](../kn/README.md) | [ខ្មែរ](./README.md) | [កូរ៉េ](../ko/README.md) | [លីទុយអានី](../lt/README.md) | [ម៉ាឡេ](../ms/README.md) | [ម៉ាឡាយ៉ាឡាម](../ml/README.md) | [ម៉ារ៉ាធី](../mr/README.md) | [នេប៉ាល់](../ne/README.md) | [ភីជីន នីហ្សេរីយ៉ា](../pcm/README.md) | [ន័រវេស](../no/README.md) | [ពែរ្ស (ហ្វាស៊ី)](../fa/README.md) | [ប៉ូឡូញ](../pl/README.md) | [ព័រទុយហ្គាល់ (ប្រេស៊ីល)](../pt-BR/README.md) | [ព័រទុយហ្គាល់ (ព័រទុយហ្គាល់)](../pt-PT/README.md) | [ពុនចាប៊ី (គួរមុខី)](../pa/README.md) | [រូម៉ានី](../ro/README.md) | [រុស្ស៊ី](../ru/README.md) | [ស៊ែប៊ី (ស៊ីរីលីក)](../sr/README.md) | [ស្លូវ៉ាគី](../sk/README.md) | [ស្លូវេនី](../sl/README.md) | [អេស្ប៉ាញ](../es/README.md) | [ស្វាហ៊ីលី](../sw/README.md) | [ស៊ុយអែត](../sv/README.md) | [តាហ្គាឡុក (ហ្វីលីពីន)](../tl/README.md) | [តាមីល](../ta/README.md) | [តេលូហ្គូ](../te/README.md) | [ថៃ](../th/README.md) | [ទួរគី](../tr/README.md) | [អ៊ុយក្រែន](../uk/README.md) | [អ៊ូឌូ](../ur/README.md) | [វៀតណាម](../vi/README.md)

> **ចង់ Clone ទៅកាន់ម៉ាស៊ីនក្នុងតំបន់ឬ??**
>
> ឃ្លាំងកូដនេះមានការបកប្រែជាង 50 ភាសា ដែលធ្វើឱ្យទំហំទាញយកកើនឡើងយ៉ាងខ្លាំង។ ដើម្បី Clone ដោយមិនយកការបកប្រែ សូមប្រើ sparse checkout៖
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> វិធីនេះផ្ដល់ឱ្យអ្នកនូវអ្វីៗគ្រប់យ៉ាងដែលត្រូវការដើម្បីបញ្ចប់វគ្គសិក្សា ដោយទាញយកបានលឿនជាងមុន។
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## វគ្គសិក្សាដែលបង្រៀនមូលដ្ឋានគ្រឹះនៃវដ្តជីវិតអភិវឌ្ឍន៍ AI Agent

[![អាជ្ញាបណ្ណ GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![អ្នករួមចំណែក GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![បញ្ហា GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![សំណើទាញយក GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![សូមស្វាគមន៍សំណើទាញយក](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 ចាប់ផ្ដើម

វគ្គសិក្សានេះមានមេរៀនដែលគ្របដណ្ដប់លើមូលដ្ឋានគ្រឹះនៃការបង្កើត និងដាក់ឱ្យប្រើប្រាស់ AI Agents។

មេរៀននីមួយៗបន្តពីមេរៀនមុន ដូច្នេះយើងសូមណែនាំឱ្យចាប់ផ្ដើមពីដំបូង ហើយរៀនរហូតដល់ចប់។

ប្រសិនបើអ្នកចង់ស្វែងយល់បន្ថែមអំពីប្រធានបទ AI Agent អ្នកអាចមើល [វគ្គសិក្សា AI Agents សម្រាប់អ្នកចាប់ផ្ដើម](https://aka.ms/ai-agents-beginners).

### ជួបអ្នកសិក្សាផ្សេងៗ និងទទួលចម្លើយចំពោះសំណួររបស់អ្នក

ប្រសិនបើអ្នកជួបបញ្ហា ឬមានសំណួរអំពីការបង្កើត AI Agents សូមចូលរួមឆានែល Discord ពិសេសរបស់យើងនៅក្នុង [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### អ្វីដែលអ្នកត្រូវការ

មេរៀនទី 1 និងទី 5 ផ្ដោតលើការសម្រេចចិត្តផ្នែករចនា និងការដាក់ឱ្យប្រើប្រាស់ជាក់ស្តែង។ មេរៀនផ្សេងទៀតមានឧទាហរណ៍ដែលអាចដំណើរការបាន។ អ្នកអាច [បង្កើត fork នៃឃ្លាំងកូដនេះ](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) ដើម្បីបង្កើតច្បាប់ចម្លងផ្ទាល់ខ្លួន។

បច្ចុប្បន្ន វគ្គសិក្សានេះប្រើ៖

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — គម្រោងដែលមានការដាក់ពង្រាយ **ស៊េរី GPT-5** ម៉ូដែល (ឧទាហរណ៍ `gpt-5.1`). សូម **កុំ** ប្រើម៉ូដែល GPT-4o ដែលបានលែងប្រើ / និង GPT-4.1។
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — ចូលគណនីដោយប្រើ `az login` មុនពេលដំណើរការឧទាហរណ៍ណាមួយ
- **Python 3.12 ឬថ្មីជាងនេះ**

សូមប្រាកដថាអ្នកអាចចូលប្រើសេវាកម្មទាំងនេះបាន មុនពេលចាប់ផ្ដើម។

**វដ្តជីវិតម៉ូដែល:** ម៉ូដែល Foundry ត្រូវបានលែងប្រើតាមកាលវិភាគដែលបានផ្សព្វផ្សាយ។ គិតត្រឹមថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 Microsoft Learn បង្ហាញថា `gpt-5-codex` (ម៉ូដែលរបស់ coding agent) នឹងត្រូវលែងប្រើនៅថ្ងៃទី **17 ខែមីនា ឆ្នាំ 2027** ហើយ `gpt-5.1` ម៉ូដែលមួយទៀតនៅថ្ងៃទី **13 ខែកក្កដា ឆ្នាំ 2027**; ម៉ូដែល GPT-5 និង GPT-6 ជំនាន់ថ្មីមានជាទូទៅ។ ឧទាហរណ៍ text-agent ភាគច្រើនអានឈ្មោះការដាក់ពង្រាយពីអថេរបរិស្ថានដូចជា `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` ឬ `MODEL_DEPLOYMENT`; ឧទាហរណ៍ខ្លះតម្រូវឱ្យកំណត់វា ខណៈខ្លះទៀតមានតម្លៃលំនាំដើម។ ដើម្បីប្ដូរទៅប្រើម៉ូដែលថ្មីជាងនេះ សូមដាក់ពង្រាយវា ហើយប្ដូរអថេររបស់ឧទាហរណ៍ ឬការកំណត់ agent ដែលបានរក្សាទុក។ Manifest មួយចំនួនកំណត់ម៉ូដែលដោយផ្ទាល់ រួមទាំងរបស់មេរៀនទី 8 ដែលមាន `azure.yaml`។ សូមពិនិត្យមើល [កាលវិភាគលែងប្រើម៉ូដែល](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) មុនពេលចាប់ផ្ដើម។ ការត្រួតពិនិត្យ CI ប្រចាំសប្ដាហ៍នឹងជូនដំណឹង នៅពេលម៉ូដែលដែលមានឈ្មោះក្នុងវគ្គសិក្សានេះជិតដល់ពេលលែងប្រើ។

### អភិវឌ្ឍនៅក្នុង Container

ការកំណត់រចនាសម្ព័ន្ធ [devcontainer](../../.devcontainer/devcontainer.json) ផ្ដល់ Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI និងផ្នែកបន្ថែម Python និង Bicep
សម្រាប់ VS Code។ វាក៏ដំណើរការជាមួយ GitHub Codespaces ផងដែរ។

1. សម្រាប់ការអភិវឌ្ឍក្នុងតំបន់ សូមដំឡើង Docker Desktop (ឬ runtime ផ្សេងទៀតដែលអាចប្រើជាមួយ Docker) និងផ្នែកបន្ថែម **Dev Containers** សម្រាប់ VS Code បន្ទាប់មកចាប់ផ្ដើម Docker។
2. បើកឃ្លាំងកូដនេះក្នុង VS Code ហើយដំណើរការ **Dev Containers: Reopen in Container** ពី Command Palette ឬបង្កើត Codespace សម្រាប់ឃ្លាំងកូដនេះ។
3. រង់ចាំការដំឡើងបញ្ចប់ការដំឡើងតម្រូវការ Python នៅថត root ទៅក្នុង `/home/vscode/.venvs/course`, ដែលត្រូវបានជ្រើសរើសដោយស្វ័យប្រវត្តិសម្រាប់ Python និង terminal ថ្មី។ កុំបើកដំណើរការបរិស្ថាននិម្មិតដែលបានបង្កើតនៅក្នុងប្រព័ន្ធប្រតិបត្តិការម៉ាស៊ីនរបស់អ្នក។
4. បង្កើតឯកសារ root `.env` ពី [`.env.example`](../../.env.example), ដោយរក្សាតម្លៃដែលមានស្រាប់ ហើយបំពេញការកំណត់គម្រោង និងម៉ូដែល Microsoft Foundry របស់អ្នក។
5. នៅក្នុង terminal របស់ container សូមចូលគណនីដោយប្រើ `az login --use-device-code`។ សម្រាប់មេរៀនដាក់ពង្រាយ សូមដំណើរការ `azd auth login --use-device-code`.

ធ្វើតាមការណែនាំក្នុងមេរៀន ដើម្បីដំណើរការឧទាហរណ៍។ ច្រក DevUI **8090-8096**, ច្រក A2A
របស់ server **9000**, និងច្រក ChatKit **3000** និង **8001** ត្រូវបានបញ្ជូនបន្តដោយស្វ័យប្រវត្តិ។
មិនមាន agent ណាមួយត្រូវបានចាប់ផ្ដើម ហើយក៏មិនមានធនធាន Azure ត្រូវបានផ្ដល់ឱ្យក្នុងអំឡុងពេលដំឡើង container ដែរ។

មេរៀនទី 4 មានតម្រូវការបន្ថែមសម្រាប់ backend, hosted-agent និង frontend។ សូមធ្វើតាម
[ការណែនាំដំឡើង](./lesson-4-agentdeployment/README.md)របស់វា ដោយប្រើ
បរិស្ថាននិម្មិតដាច់ដោយឡែកសម្រាប់សមាសភាគ Python នីមួយៗ ដើម្បីឱ្យសមាសភាគនីមួយៗប្រើតម្រូវការផ្ទាល់ខ្លួន។
ដំឡើងកញ្ចប់ frontend ដោយប្រើ `npm ci`
ពីថត frontend របស់វា។

Python 3.12 ក្នុង dev container អាចដំណើរការឧទាហរណ៍វគ្គសិក្សា និង ChatKit បាន។ ចំពោះ
runtime ដែលបាន host ផ្ទាល់ សូមប្រើ Dockerfile Python 3.13 របស់វា ឬ `azd` ប្រភពកូដ
សម្រាប់ការដាក់ពង្រាយមេរៀន។ ទាំងពីរជ្រើសរើស runtime ដោយឯករាជ្យពី dev container។

នៅពេលប្រើ GitHub Codespaces តាមរយៈ browser សូមចាប់ផ្ដើម frontend ពីថតនោះ
ដោយអនុញ្ញាត hostname ដែលបានបញ្ជូនបន្តរបស់វាយ៉ាងច្បាស់ តាមរយៈការដំណើរការ
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

container អាចចូលប្រើ Docker daemon របស់ម៉ាស៊ីន ដើម្បីបង្កើតរូបភាពមេរៀនទី 4។ សូមបើកតែ
ឃ្លាំងកូដដែលទុកចិត្តបានប៉ុណ្ណោះ ព្រោះការចូលប្រើ Docker ផ្ដល់សិទ្ធិគ្រប់គ្រងលើ daemon របស់ម៉ាស៊ីន។
ព័ត៌មានសម្គាល់ Azure មិនត្រូវបានភ្ជាប់ពីម៉ាស៊ីនរបស់អ្នកទេ។ សូមចូលគណនីម្ដងទៀតនៅក្នុង container
បន្ទាប់ពីបង្កើតវាឡើងវិញ។ ឯកសារ `.env` ដែលមានស្រាប់នឹងមិនត្រូវបានសរសេរជាន់ឡើយក្នុងអំឡុងពេលដំឡើង container។

> **💰 ថ្លៃចំណាយ និងការសម្អាត.** មេរៀនអនុវត្តនឹងបង្កើតធនធាន Azure ពិតប្រាកដ — គម្រោង Microsoft Foundry,
> ការដាក់ពង្រាយម៉ូដែល, vector store និង (នៅក្នុងមេរៀនទី 4–6 មាន) hosted agent និង toolbox។
> ធនធានទាំងនេះអាចបង្កើតការចំណាយនៅពេលនៅមាន។ នៅពេលបញ្ចប់មេរៀន — ឬវគ្គសិក្សា — សូមលុប
> ធនធានដែលអ្នកលែងត្រូវការ។ វិធីសាមញ្ញបំផុតគឺដាក់អ្វីៗទាំងអស់ក្នុង resource group ដាច់ដោយឡែក
> ហើយលុប group ទាំងមូលនៅពេលរួចរាល់៖
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> អ្នកក៏អាចលុប agent, vector store និង toolbox នីមួយៗពីវិបផតថល Foundry បានដែរ។

> **ចំណាំអំពីម៉ូដែល.** វគ្គសិក្សានេះបម្រើម៉ូដែលទាំងអស់តាមរយៈ **Microsoft Foundry**. វា **មិន**
> ប្រើ *GitHub Models*, ដែលត្រូវបានលែងប្រើនៅថ្ងៃទី **30 ខែកក្កដា ឆ្នាំ 2026** ទេ — Microsoft Foundry គឺជា
> ផ្លូវផ្លាស់ប្ដូរផ្លូវការហើយ។ ប្រសិនបើអ្នកមានកូដចាស់ដែលហៅទៅ GitHub Models សូមប្ដូរឱ្យវាប្រើការដាក់ពង្រាយម៉ូដែល Foundry
> ជំនួសវិញ។

ចាប់ផ្ដើមដោយ [ការជ្រើសរើសប្រភេទ agent](./lesson-1-agent-design/README.md#choosing-an-agent-type)
ដើម្បីប្រៀបធៀប prompt agent និង hosted agent របស់ Foundry, Microsoft Copilot harness **(ជាកំណែមើលសាកល្បង)** នៅក្នុង
Foundry និង Microsoft 365 Copilot agent។ វគ្គសិក្សានេះរក្សា
តក្កវិជ្ជារបស់ Developer Onboarding Agent នៅក្នុងកូដរបស់អ្នក ខណៈ Foundry គ្រប់គ្រងការបង្ហោះសម្រាប់ប្រើប្រាស់ជាក់ស្តែង។

ដើម្បីមើលភាពខុសគ្នានៅក្នុងកូដ សូមដំណើរការ [មន្ទីរពិសោធន៍ saved prompt agent និង managed harness](./lesson-2-agent-development/saved-agents/README.md). Prompt agent លំនាំដើមផ្ដល់បញ្ជីត្រួតពិនិត្យសម្រាប់ការចាប់ផ្ដើមការងារ។ ឧទាហរណ៍ harness រក្សាទុកវាទៅក្នុង workspace សន្ទនា ហើយអានវាត្រឡប់មកវិញនៅជុំបន្ទាប់។ ប្រើ [មេរៀនទី 4](./lesson-4-agentdeployment/README.md) វិញ នៅពេលអ្នកត្រូវការឱ្យ Foundry ដំណើរការដំណើរការ Python ផ្ទាល់ខ្លួនរបស់អ្នក។ សូមពិនិត្យ [តារាងភាពមានរបស់ Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) មុនពេលជ្រើសរើសម៉ូដែល ឧបករណ៍ ឬ runtime កំណែមើលសាកល្បង។

## 🗃️ មេរៀន

| **មេរៀន**         | **ការពិពណ៌នា**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [ការរចនា Agent](./lesson-1-agent-design/README.md)       | ការណែនាំអំពីករណីប្រើប្រាស់ Agent «Developer Onboarding» របស់យើង និងរបៀបរចនា agent ដែលមានប្រសិទ្ធភាព  |
| [ការអភិវឌ្ឍ Agent](./lesson-2-agent-development/README.md)  | ដោយប្រើ Microsoft Agent Framework (MAF), បង្កើត agent ឯកទេសមួយក្រុមដើម្បីជួយអ្នកអភិវឌ្ឍថ្មីក្នុងការចាប់ផ្ដើមការងារ។       |
| [ការវាយតម្លៃ Agent](./lesson-3-agent-evals/README.md)  | ប្រើ Microsoft Foundry ដើម្បីស្វែងយល់ថា AI Agent របស់យើងដំណើរការបានល្អកម្រិតណា និងរបៀបធ្វើឱ្យប្រសើរឡើង។ |
| [ការដាក់ពង្រាយ Agent](./lesson-4-agentdeployment/README.md)   | ប្រើ hosted agent របស់ Microsoft Foundry និង OpenAI ChatKit ដើម្បីមើលរបៀបដាក់ AI Agent ឱ្យប្រើប្រាស់ជាក់ស្តែង។       |
| [Hosted Agent សម្រាប់ការប្រើប្រាស់ជាក់ស្តែង](./lesson-5-hosted-agents-production/README.md)   | នាំ hosted agent ទៅកាន់ការប្រើប្រាស់កម្រិតសហគ្រាស៖ Hosted Agent ទល់នឹង Capability Host, ការប្រើ storage ផ្ទាល់ខ្លួន, memory និងអភិបាលកិច្ច។       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | កំណត់ឧបករណ៍ម្ដង និងគ្រប់គ្រងវាជាកណ្ដាល៖ បង្កើត toolbox ប្រើវាពី agent តាមរយៈចំណុចបញ្ចប់ MCP តែមួយ ហើយគ្រប់គ្រងកំណែឧបករណ៍ដោយសុវត្ថិភាព។       |
| [ពហុភ្នាក់ងារ និង A2A](./lesson-7-multi-agent-a2a/README.md)   | រៀបចំភ្នាក់ងារជាសេវាកម្មដែលភ្ជាប់បណ្តាញ៖ បង្ហាញភ្នាក់ងារតាមរយៈពិធីការ Agent-to-Agent បើកចំហ (A2A) ហើយប្រើប្រាស់ភ្នាក់ងារពីចម្ងាយជាដៃគូ។       |
| [ភ្នាក់ងារដែលបង្ហោះលើ AKS ផ្ទាល់ខ្លួន (មើលជាមុន)](./lesson-8-hosted-agents-on-aks/README.md)   | ដំណើរការភ្នាក់ងារដែលបង្ហោះលើក្លัส្ទ័រ Kubernetes ដែលអ្នកគ្រប់គ្រង៖ ប្រើ AKS ផ្ទាល់ខ្លួន គំរូប្រតិបត្តិការរួម ការត្រួតពិនិត្យក្លัส្ទ័រជាមុន និងការណែនាំអំពីការដាក់ឱ្យប្រើប្រាស់។       |
| [កម្មវិធីបង្កើនប្រសិទ្ធភាពភ្នាក់ងារ (មើលជាមុន)](./lesson-9-agent-optimizer/README.md)   | ធ្វើឱ្យភ្នាក់ងារប្រសើរឡើងដោយប្រើដំណើរការវាយតម្លៃជាបន្តបន្ទាប់៖ វាយពិន្ទុមូលដ្ឋាន ឱ្យ Agent Optimizer ស្នើជម្រើស ហើយពិនិត្យ និងអនុវត្តជម្រើសដែលល្អបំផុត។       |
| [ទម្លាប់ (មើលជាមុន)](./lesson-10-routines/README.md)   | ដំណើរការភ្នាក់ងារតាមកាលវិភាគ ឬឆ្លើយតបនឹងព្រឹត្តិការណ៍ មើលប្រវត្តិដំណើរការ និងលុបទម្លាប់ដើម្បីបញ្ឈប់ការប្រើប្រាស់ tokens។       |
| [ភ្នាក់ងារសំឡេង](./lesson-11-voice-agents/README.md)   | ផ្តល់សំឡេងឱ្យភ្នាក់ងារ៖ បង្កើតភ្នាក់ងារសំឡេងដែលគ្រប់គ្រងដោយសេវាកម្ម និយាយជាមួយវាពី Python ដោយមិនប្រើមីក្រូហ្វូន និងស្វែងយល់ពីលំហូរព្រឹត្តិការណ៍ ភាពយឺតយ៉ាវ និងសុវត្ថិភាព។       |
| [ការត្រួតពិនិត្យប្រព័ន្ធផលិតកម្ម](./lesson-12-production-monitoring/README.md)   | គ្រប់គ្រងភ្នាក់ងារបន្ទាប់ពីដាក់ឱ្យប្រើប្រាស់៖ ផ្ញើ traces ទៅ Application Insights សួរទិន្នន័យដោយប្រើ KQL និងវាយពិន្ទុចរាចរណ៍ផ្ទាល់ដោយការវាយតម្លៃជាបន្តបន្ទាប់ (មើលជាមុន).       |
| [CI/CD សម្រាប់ភ្នាក់ងារ](./lesson-13-agent-cicd/README.md)   | ការពារភ្នាក់ងារកុំឱ្យដំណើរការថយចុះ៖ ដំណើរការការវាយតម្លៃ និងតេស្ត smoke នៅក្នុង GitHub Actions ហើយដំឡើងកំណែដែលបានសាកល្បងទៅប្រព័ន្ធផលិតកម្ម។       |
| [អង្គចងចាំ និងជំនាញ (មើលជាមុន)](./lesson-14-memory-and-skills/README.md)   | ផ្តល់អង្គចងចាំរយៈពេលវែងដល់ភ្នាក់ងារឆ្លងកាត់ការសន្ទនា ហើយរៀបចំជំនាញដែលអាចប្រើឡើងវិញ និងមានកំណែ ដែលអ្នកភ្ជាប់ទៅភ្នាក់ងារ។       |


## ផ្ទៀងផ្ទាត់គំរូ

លំហូរការងារ [សម្រាប់ការផ្ទៀងផ្ទាត់វគ្គសិក្សា](../../.github/workflows/smoke-test-hosted-agent.yml) ដំណើរការលើ pull request ការរុញកូដទៅ `main`និងរៀងរាល់សប្តាហ៍។ ការដំណើរការប្រចាំសប្តាហ៍ចាប់បានការផ្លាស់ប្តូរនៅក្រៅឃ្លាំងនេះ រួមទាំងភាពអាស្រ័យ ការចេញផ្សាយ azd ឬផ្នែកបន្ថែម Foundry ថ្មី និងឯកសារដែលបានផ្លាស់ទី។ ការងារទាំងនេះត្រូវការការចូលប្រើបណ្តាញដើម្បីដំឡើងកញ្ចប់ ប៉ុន្តែ **មិនត្រូវការ Azure account ការដាក់ពង្រាយម៉ូដែល PAT ឬអ្វីពិតប្រាកដ `.env`**.

| ការត្រួតពិនិត្យ | ធ្វើឡើងវិញនៅមូលដ្ឋាន |
| --- | --- |
| ឥរិយាបថគំរូ Python និងភាពឆបគ្នារបស់ SDK | ប្រើ **បរិស្ថាននិម្មិតដាច់ដោយឡែក** នៅថតឫសរបស់ឃ្លាំង (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13 ដោយផ្គូផ្គងនឹង runtime របស់វា)និង `lesson-4-agentdeployment/chatkit-server` (3.12)។ ក្នុងបរិស្ថាននីមួយៗ ដំណើរការ `python -m pip install -r requirements.txt`, `python -m pip check`បន្ទាប់មក `python -m unittest discover -v -s tests`. |
| កិច្ចសន្យារបស់ឃ្លាំង | ជាផ្នែកមួយនៃឈុតតេស្តឫស (`tests/test_repository_contracts.py`)។ វាបរាជ័យនៅពេលនិយមន័យ azd ចង្អុលទៅ entry point, Dockerfile ឬថតគម្រោងដែលបាត់ អានអថេរដែលមិនមានក្នុងឯកសារ ឬមានឈុតតេស្តដែល CI មិនដំណើរការ។ វាក៏ស្កេនកូដប្រភពរកម៉ូដែលដែលលែងប្រើ client ចាស់ៗ និងលេខសម្គាល់ ឬសម្ងាត់ដែលកំពុងប្រើប្រាស់ផងដែរ។ |
| ផ្នែកខាងមុខ ChatKit | ពី `lesson-4-agentdeployment/chatkit-server/frontend`ដំណើរការ `npm ci` និង `npm run build` ដោយប្រើ Node.js 22។ |
| ការវេចខ្ចប់សម្រាប់ដាក់ពង្រាយ | CI ចងក្រង Bicep របស់ registry ដែលជាជម្រើស បង្កើត Docker images របស់ភ្នាក់ងារ Lesson 4 hosted និង Lesson 8 AKS ពី requirements ដែលបានកំណត់កំណែជាក់លាក់ ហើយសាកល្បង `/readiness` លើនីមួយៗ។ វាដំណើរការ `azd ai agent doctor --local-only` ដោយប្រើ test endpoint ដែលមិនអាចបញ្ជូនតាមបណ្តាញបាន នៅលើរាល់ `azure.yaml` នៅក្នុងវគ្គសិក្សា (harness ដែលបង្ហោះ និងគ្រប់គ្រងដោយសេវាកម្ម និង [ដែលបង្ហោះលើ AKS](./lesson-8-hosted-agents-on-aks/README.md) បច្ចុប្បន្ន)។ Pull request ប្រើកំណែ azd និងផ្នែកបន្ថែមដែលបានកំណត់ជាក់លាក់ (`.github/azd-extensions.txt`); ការដំណើរការប្រចាំសប្តាហ៍ក៏ដំឡើងកំណែថ្មីបំផុតដោយប្រើ `azd ext install microsoft.foundry`។ វាមិនដាក់ឱ្យប្រើប្រាស់ភ្នាក់ងារទេ។ |
| វាក្យសម្ពន្ធលំហូរការងារ | CI ដំណើរការ actionlint លើលំហូរការងារវគ្គសិក្សា និងគំរូដាក់ពង្រាយ និងវាយតម្លៃរបស់ Lesson 13។ នៅមូលដ្ឋាន ដំណើរការ `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| ពាក្យបញ្ជា azd ដែលមានក្នុងឯកសារ | `python .github/scripts/check_azd_docs.py` ពិនិត្យឧទាហរណ៍ Markdown និងប្លុក GitHub Actions `run:` ដោយបរាជ័យនៅពេល `azd` ពាក្យបញ្ជា command រង ឬ flag មិនមាននៅក្នុង CLI ដែលបានដំឡើង។ ដំណើរការវាបន្ទាប់ពីដំឡើងផ្នែកបន្ថែមដែលមានរាយក្នុង `.github/azd-extensions.txt`; មិនចាំបាច់ចូលគណនីទេ។ |
| វដ្តជីវិតម៉ូដែល | នៅពេលដំណើរការប្រចាំសប្តាហ៍ `python .github/scripts/check_model_lifecycle.py` ប្រៀបធៀបម៉ូដែលទាំងអស់ដែលមានឈ្មោះក្នុងប្រភព ជាមួយ [កាលវិភាគបញ្ឈប់ការប្រើប្រាស់របស់ Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)។ វាព្រមាន 180 ថ្ងៃមុនថ្ងៃបញ្ឈប់ ហើយបរាជ័យ 60 ថ្ងៃមុន។ |
| ឯកសារ និងវាក្យសម្ពន្ធ | CI ចងក្រងឯកសារ Python ដែលបានតាមដាន និងពិនិត្យផ្លូវក្នុងម៉ាស៊ីន តំណភ្ជាប់ទៅចំណងជើង និងតំណសាធារណៈនៅក្នុង Markdown ប្រភព។ មិនកែប្រែការបកប្រែដែលបានបង្កើតទេ។ |

**អ្វីខ្លះដែលតម្រូវឱ្យមាន Azure:** ការត្រួតពិនិត្យនៅមូលដ្ឋានមិនអាចបញ្ជាក់ថាម៉ូដែលមាននៅក្នុងតំបន់របស់អ្នក អត្តសញ្ញាណអាចអានទិន្នន័យរបស់អ្នក ឬភ្នាក់ងារផ្តល់ចម្លើយមានប្រយោជន៍បានទេ។ ដើម្បីសាកល្បង smoke លើការដាក់ឱ្យប្រើប្រាស់ **ដែលមានស្រាប់** ដំណើរការ **ការផ្ទៀងផ្ទាត់វគ្គសិក្សា Foundry → ដំណើរការលំហូរការងារ** នៅលើ `main`ជ្រើសរើស `hosted`, `prompt`ឬ `harness` ហើយផ្តល់ឈ្មោះភ្នាក់ងារដែលត្រូវគ្នា។ prompt/ការត្រួតពិនិត្យ harness ផ្ទៀងផ្ទាត់ runtime ដែលបានរក្សាទុក ផ្ញើ prompt តាម endpoint Responses ដែលកំណត់វិសាលភាពតាមភ្នាក់ងារ តម្រូវឱ្យមានអត្ថបទដែលបានបញ្ចប់ និងមិនទទេ ហើយសម្អាតការសន្ទនារបស់វា។ ការត្រួតពិនិត្យ hosted ប្រើ [ករណីសាកល្បង smoke របស់ Lesson 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)។ ការងារទាំងពីរមិនដាក់ឱ្យប្រើប្រាស់ភ្នាក់ងារទេ។

កំណត់ repository variable `FOUNDRY_PROJECT_ENDPOINT`និង secrets `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` និង `AZURE_SUBSCRIPTION_ID` សម្រាប់ [អត្តសញ្ញាណ GitHub ដែលភ្ជាប់សហព័ន្ធតាម OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) ដែលមាន **សិទ្ធិ Foundry User** ក្នុងគម្រោងសាកល្បង។ ការហៅម៉ូដែល និងឧបករណ៍អាចមានការគិតថ្លៃ។ ប្រើ [Lesson 3](./lesson-3-agent-evals/README.md) សម្រាប់ការវាយតម្លៃគុណភាព; ការធ្វើតេស្ត smoke ជោគជ័យមិនមែនជាពិន្ទុគុណភាពទេ។

## 🎒 វគ្គសិក្សាផ្សេងទៀត

ក្រុមរបស់យើងបង្កើតវគ្គសិក្សាផ្សេងទៀត! សូមមើល៖

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j សម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js សម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain សម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / ភ្នាក់ងារ
[![AZD សម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI សម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP សម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![ភ្នាក់ងារ AI សម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### ស៊េរី Generative AI
[![Generative AI សម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generative AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generative AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generative AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### ការរៀនស្នូល
[![ML សម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![វិទ្យាសាស្ត្រទិន្នន័យសម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI សម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![សន្តិសុខតាមអ៊ីនធឺណិតសម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![ការអភិវឌ្ឍ Web សម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT សម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![ការអភិវឌ្ឍ XR សម្រាប់អ្នកចាប់ផ្តើម](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### ស៊េរី Copilot
[![Copilot សម្រាប់ការសរសេរកម្មវិធីជាគូជាមួយ AI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot សម្រាប់ C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![ដំណើរផ្សងព្រេង Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## ការរួមចំណែក

គម្រោងនេះស្វាគមន៍ការរួមចំណែក និងសំណើផ្សេងៗ។ ការរួមចំណែកភាគច្រើនតម្រូវឱ្យអ្នកយល់ព្រមលើ
កិច្ចព្រមព្រៀងអាជ្ញាបណ្ណអ្នករួមចំណែក (CLA) ដែលបញ្ជាក់ថាអ្នកមានសិទ្ធិ និងពិតជាផ្តល់ឱ្យយើងនូវ
សិទ្ធិក្នុងការប្រើប្រាស់ការរួមចំណែករបស់អ្នក។ សម្រាប់ព័ត៌មានលម្អិត សូមចូលទៅកាន់ <https://cla.opensource.microsoft.com>.

នៅពេលអ្នកដាក់ស្នើ pull request បូត CLA នឹងកំណត់ដោយស្វ័យប្រវត្តិថាតើអ្នកត្រូវផ្តល់
CLA ដែរឬទេ ហើយបង្ហាញស្ថានភាព PR ឱ្យសមស្រប (ឧ. ការត្រួតពិនិត្យស្ថានភាព មតិយោបល់)។ គ្រាន់តែធ្វើតាមសេចក្តីណែនាំ
ដែលបូតបានផ្តល់ឱ្យ។ អ្នកត្រូវធ្វើបែបនេះតែម្តងគត់សម្រាប់ឃ្លាំងទាំងអស់ដែលប្រើ CLA របស់យើង។

គម្រោងនេះបានអនុវត្ត [ក្រមប្រតិបត្តិ Open Source របស់ Microsoft](https://opensource.microsoft.com/codeofconduct/).
សម្រាប់ព័ត៌មានបន្ថែម សូមមើល [សំណួរដែលសួរញឹកញាប់អំពីក្រមប្រតិបត្តិ](https://opensource.microsoft.com/codeofconduct/faq/) ឬ
ទាក់ទង [opencode@microsoft.com](mailto:opencode@microsoft.com) ប្រសិនបើមានសំណួរ ឬមតិយោបល់បន្ថែម។

## ពាណិជ្ជសញ្ញា

គម្រោងនេះអាចមានពាណិជ្ជសញ្ញា ឬឡូហ្គោសម្រាប់គម្រោង ផលិតផល ឬសេវាកម្ម។ ការប្រើប្រាស់ពាណិជ្ជសញ្ញា
ឬឡូហ្គោរបស់ Microsoft ដែលមានការអនុញ្ញាត ត្រូវស្ថិតក្រោម និងត្រូវអនុវត្តតាម
[គោលការណ៍ពាណិជ្ជសញ្ញា និងម៉ាកយីហោរបស់ Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
ការប្រើប្រាស់ពាណិជ្ជសញ្ញា ឬឡូហ្គោរបស់ Microsoft នៅក្នុងកំណែដែលបានកែប្រែរបស់គម្រោងនេះ មិនត្រូវបង្កឱ្យមានការភាន់ច្រឡំ ឬបញ្ជាក់ថា Microsoft ឧបត្ថម្ភឡើយ។
ការប្រើប្រាស់ពាណិជ្ជសញ្ញា ឬឡូហ្គោរបស់ភាគីទីបី ត្រូវស្ថិតក្រោមគោលការណ៍របស់ភាគីទីបីទាំងនោះ។

## ស្វែងរកជំនួយ

ប្រសិនបើអ្នកជួបបញ្ហា ឬមានសំណួរអំពីការបង្កើតកម្មវិធី AI សូមចូលរួម៖

[Discord របស់ Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

ប្រសិនបើអ្នកមានមតិយោបល់អំពីផលិតផល ឬជួបកំហុសពេលបង្កើត សូមចូលទៅកាន់៖

[![វេទិកាអ្នកអភិវឌ្ឍន៍ Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->