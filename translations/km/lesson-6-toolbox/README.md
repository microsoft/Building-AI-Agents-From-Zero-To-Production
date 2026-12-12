# មេរៀនទី 6៖ ប្រអប់ឧបករណ៍ Microsoft — ឧបករណ៍ដែលមានការគ្រប់គ្រងសម្រាប់ភ្នាក់ងារ

ដោយ [មេរៀនទី 5](../lesson-5-hosted-agents-production/README.md) ភ្នាក់ងារដែលបង្ហោះរបស់អ្នកដំណើរការក្នុង
បរិស្ថានផលិតកម្ម ដោយមានការកំណត់រចនាសម្ព័ន្ធការផ្ទុក និងការគ្រប់គ្រងដែលស្ថាប័នរបស់អ្នកត្រូវការ។ ប៉ុន្តែ សូមក្រឡេកមើល
ភ្នាក់ងារក្នុងមេរៀនទី 4៖ ឧបករណ៍នីមួយៗត្រូវបាន **កំណត់ជាប់ក្នុងកូដ** ទៅក្នុង `main.py` — URL របស់ Microsoft Learn MCP, vector store សម្រាប់ស្វែងរកឯកសារ និងអ្វីៗផ្សេងទៀត។ វាដំណើរការបានសម្រាប់ភ្នាក់ងារមួយ។ ប៉ុន្តែវា
ឃ្លាំង vector សម្រាប់ស្វែងរកឯកសារ និងអ្វីៗផ្សេងទៀត។ វាដំណើរការបានសម្រាប់ភ្នាក់ងារមួយ។ ប៉ុន្តែវា **មិន** អាចពង្រីកទៅដល់
ស្ថាប័នមួយដែលមានភ្នាក់ងារ និងក្រុមរាប់សិបទេ។

មេរៀននេះណែនាំអំពី **Microsoft Toolbox**: វិធីដែល Foundry អនុញ្ញាតឱ្យអ្នកកំណត់សំណុំ
ឧបករណ៍ **ម្តង**, គ្រប់គ្រងពួកវា **ជាកណ្តាល**, និងបង្ហាញពួកវាដល់ភ្នាក់ងារណាមួយតាមរយៈចំណុចបញ្ចប់ **តែមួយ
ដែលមានការគ្រប់គ្រង**. សេវា [Toolbox មានជាទូទៅសម្រាប់ប្រើប្រាស់](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
ឧបករណ៍នីមួយៗ និងការរួមបញ្ចូលជាមួយម៉ាស៊ីនភ្ញៀវ អាចមានស្ថានភាពចេញផ្សាយខុសគ្នា។

## គោលបំណងសិក្សា

នៅចុងបញ្ចប់នៃមេរៀននេះ អ្នកនឹងអាច៖

- ពន្យល់ពីបញ្ហាឧបករណ៍រីករាលដាលដែល Toolbox ដោះស្រាយ។
- ពិពណ៌នាពីរបៀបបង្កើត ស្វែងរក ប្រើប្រាស់ និងគ្រប់គ្រងឧបករណ៍ក្នុង toolbox។
- **បង្កើត** កំណែ toolbox ដោយប្រើ Foundry SDK។
- **ប្រើប្រាស់** toolbox ពីភ្នាក់ងារ Microsoft Agent Framework មូលដ្ឋាន តាមរយៈចំណុចបញ្ចប់ MCP តែមួយ។
- ប្រើ **ការកំណត់កំណែ** ដើម្បីដាក់ឱ្យប្រើការផ្លាស់ប្តូរឧបករណ៍ ដោយមិនចាំបាច់ផ្លាស់ប្តូរកូដភ្នាក់ងារ ឬដាក់ឱ្យដំណើរការឡើងវិញ។
- អនុវត្ត **ការគ្រប់គ្រង**: RBAC ការបញ្ចូលព័ត៌មានសម្ងាត់ និងការកំណត់គោលការណ៍ការពារ (RAI) ។

---

## តម្រូវការជាមុន

1. បានបញ្ចប់ [មេរៀនទី 4](../lesson-4-agentdeployment/README.md) ហើយគួរតែបានបញ្ចប់
   [មេរៀនទី 5](../lesson-5-hosted-agents-production/README.md).
2. គម្រោង **Microsoft Foundry** ដែលមានសិទ្ធិបង្កើត និងគ្រប់គ្រងធនធាន toolbox។
3. **Azure CLI** បានផ្ទៀងផ្ទាត់អត្តសញ្ញាណ៖ `az login`. គំរូនេះស្នើសុំ token សម្រាប់
   `https://ai.azure.com/.default` ដោយប្រើអត្តសញ្ញាណអ្នកអភិវឌ្ឍន៍របស់អ្នក។
4. **Python 3.12+** ដោយបានដំឡើងភាពអាស្រ័យរបស់វគ្គសិក្សា (`python -m pip install -r requirements.txt`
   ពីថត root របស់ឃ្លាំង).
5. ការដាក់ពង្រាយម៉ូដែល (ឧទាហរណ៍ `gpt-5.1`)។ នៅក្នុងថត root `.env`កំណត់ `FOUNDRY_PROJECT_ENDPOINT`
   ទៅកាន់ចំណុចបញ្ចប់គម្រោងរបស់អ្នក និង `FOUNDRY_MODEL` ទៅកាន់ឈ្មោះ **នៃការដាក់ពង្រាយ**.

---

## 1. បញ្ហា៖ ឧបករណ៍រីករាលដាល

ភ្នាក់ងារមួយអាចពឹងផ្អែកលើឧបករណ៍ជាច្រើន — REST API ម៉ាស៊ីនមេ MCP ឧបករណ៍តភ្ជាប់ និងលំហូរ — ដែលនីមួយៗ
មានគំរូផ្ទៀងផ្ទាត់អត្តសញ្ញាណ និងក្រុមទទួលខុសត្រូវរៀងៗខ្លួន។ នៅពេលពង្រីកការប្រើប្រាស់ទូទាំងស្ថាប័ន៖

- ក្រុម **អនុវត្តឧបករណ៍ដដែលឡើងវិញ** ដោយឡែកពីគ្នា។
- **ព័ត៌មានសម្ងាត់ត្រូវបានស្ទួន** នៅទូទាំងភ្នាក់ងារ និងឃ្លាំងកូដ។
- **ការគ្រប់គ្រងមិនស្របគ្នា** — ភ្នាក់ងារនីមួយៗអនុវត្ត (ឬភ្លេច) គោលការណ៍ដោយខ្លួនឯង។
- មាន **ភាពមើលឃើញតិចតួច** អំពីឧបករណ៍ដែលមាន ឬអ្នកដែលកំពុងប្រើវា។

អ្នកអភិវឌ្ឍន៍ជាប់គាំង — មិនមែនដោយសារម៉ូដែលគ្មានសមត្ថភាពទេ ប៉ុន្តែដោយសារតែ **ការរួមបញ្ចូលឧបករណ៍ក្លាយជា
ចំណុចរាំងស្ទះ**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

សហគ្រាសមានហេដ្ឋារចនាសម្ព័ន្ធរួចហើយ — gateway ឃ្លាំងព័ត៌មានសម្ងាត់ គោលការណ៍ និងការសង្កេតតាមដាន។
អ្វីដែលខ្វះ គឺបទពិសោធន៍អ្នកអភិវឌ្ឍន៍ដែលវេចខ្ចប់វាទៅជាអ្វីមួយដែល **អាចប្រើឡើងវិញបាន
អាចស្វែងរកបាន និងមានការគ្រប់គ្រងតាមលំនាំដើម**. នោះហើយជា Toolbox។

---

## 2. អ្វីទៅជា Toolbox

ជា **Toolbox** គឺជា **ធនធាន Foundry ដែលគ្រប់គ្រង**. ។ អ្នកកំណត់សំណុំឧបករណ៍ដែលបានជ្រើសរើសម្តង ហើយគ្រប់គ្រង
វាជាកណ្តាលនៅក្នុង Foundry និងបង្ហាញវាតាមរយៈ **ចំណុចបញ្ចប់តែមួយដែលអនុលោមតាម MCP** ដែលភ្នាក់ងារណាមួយ
អាចប្រើប្រាស់បាន។ នៅពេលដំណើរការ វេទិកាគ្រប់គ្រង **ការបញ្ចូលព័ត៌មានសម្ងាត់ ការធ្វើឱ្យ token ស្រស់ឡើងវិញ និង
ការអនុវត្តគោលការណ៍សហគ្រាស**.

ដោយសារ toolbox ជាធនធានដែលគ្រប់គ្រង អ្នកអាចបន្ថែម ដកចេញ ឬកំណត់រចនាសម្ព័ន្ធឧបករណ៍ឡើងវិញ **ដោយមិន
ផ្លាស់ប្តូរកូដក្នុងភ្នាក់ងាររបស់អ្នក** — ភ្នាក់ងារតែងតែភ្ជាប់ទៅចំណុចបញ្ចប់ដដែល។

ទិដ្ឋភាពទូទៅរបស់ [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
ពិពណ៌នាអំពីវិធីធ្វើការជាមួយឧបករណ៍ចំនួនបួន៖

| សសរ | អ្វីដែលវាអនុញ្ញាតឱ្យធ្វើ |
|--------|-----------------|
| **បង្កើត** | ជ្រើសរើសឧបករណ៍ កំណត់រចនាសម្ព័ន្ធការតភ្ជាប់របស់វា និងបោះពុម្ពផ្សាយកំណែមួយ។ |
| **ស្វែងរក** | ប្រើការស្វែងរកឧបករណ៍ ដើម្បីរកឧបករណ៍ដែលពាក់ព័ន្ធ ដោយមិនចាំបាច់រាយនិយមន័យទាំងអស់ក្នុងសំណើនីមួយៗទៅកាន់ម៉ូដែល។ |
| **ប្រើប្រាស់** | ភ្ជាប់ភ្នាក់ងារទៅចំណុចបញ្ចប់តែមួយដែលអនុលោមតាម MCP ដើម្បីស្វែងរក និងហៅឧបករណ៍។ |
| **គ្រប់គ្រង** | គ្រប់គ្រងសិទ្ធិចូលប្រើ គោលការណ៍ និងការផ្សព្វផ្សាយកំណែជាកណ្តាល។ |

ផ្ទៃប្រើប្រាស់គឺ **បើកចំហ**: runtime ឬ client ដែលអនុលោមតាម MCP ណាមួយអាចប្រើ toolbox បាន —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ឬ
កូដផ្ទាល់ខ្លួន។

Toolbox អាចប្រើរួមគ្នាបានទូទាំងប្រភេទភ្នាក់ងារ មិនមែនសម្រាប់តែភ្នាក់ងារដែលបង្ហោះប៉ុណ្ណោះទេ។
ភ្នាក់ងារ prompt ដែលប្រើ Microsoft Copilot harness **(កំពុងស្ថិតក្នុងដំណាក់កាលមើលជាមុន)** អាចហៅ toolbox បាន ប៉ុន្តែ
អត្តសញ្ញាណ instance របស់វាត្រូវការតួនាទី **Foundry User** លើគម្រោង ដាច់ដោយឡែកពីតួនាទីអ្នកប្រើប្រាស់របស់អ្នក។
កំណត់តួនាទីនោះតែបន្ទាប់ពីភ្នាក់ងារមានរួចហើយប៉ុណ្ណោះ; សូមមើល
[តម្រូវការជាមុនសម្រាប់អត្តសញ្ញាណ harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### ប្រភេទឧបករណ៍ដែល toolbox អាចមាន

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · ឯកសារយោងជំនាញ (មើលជាមុន)បូករួមទាំង
**គោលការណ៍ការពារ (RAI) ដែល** អនុវត្តនៅកម្រិត toolbox។

> **គន្លឹះ:** ប្រើឈ្មោះដាច់ដោយឡែក និងការពិពណ៌នាច្បាស់លាស់ ដើម្បីឱ្យម៉ូដែលអាចបែងចែកឧបករណ៍ដែលស្រដៀងគ្នាបាន។
> ពិនិត្យមើល [មគ្គុទ្ទេសក៍ toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> សម្រាប់ព័ត៌មានអំពីការគាំទ្រតាមឧបករណ៍ តំបន់ ម៉ូដែល និង client។

---

## 3. បង្កើត toolbox

ជាមួយ `azure-ai-projects` កញ្ចប់របស់វគ្គសិក្សា សូមប្រើ `project.toolboxes.create_version` និងថ្នាក់ឧបករណ៍ជាក់លាក់សម្រាប់
toolbox។ ឧទាហរណ៍ខាងក្រោមបោះពុម្ពផ្សាយកំណែមួយដែលមានការស្វែងរកឯកសារ
Microsoft Learn ដែលអាចអានបានតែប៉ុណ្ណោះ។ **ការដំណើរការវានឹងសរសេរទៅក្នុងគម្រោង Foundry របស់អ្នក**. ប្រសិនបើអ្នកមាន
toolbox រួចហើយ សូមរំលងជំហាននេះ ហើយប្រើចំណុចបញ្ចប់សម្រាប់អ្នកប្រើប្រាស់របស់វា។

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

ម៉ាស៊ីនមេ Learn MCP សាធារណៈមិនត្រូវការព័ត៌មានសម្ងាត់ទៅកាន់សេវាខាងក្រោមទេ។ សម្រាប់ម៉ាស៊ីនមេដែលការពារ
សូមកំណត់រចនាសម្ព័ន្ធ **ការតភ្ជាប់** របស់ Foundry ហើយយោងទៅលើ `project_connection_id`វា; កុំដាក់ API
key នៅក្នុងភ្នាក់ងាររបស់អ្នក។ អ្នកក៏អាចគ្រប់គ្រង toolbox ដោយប្រើ REST API `azd`ឬ Foundry Toolkit ផងដែរ។

---

## 4. ប្រើ toolbox ពីភ្នាក់ងាររបស់អ្នក

Toolbox បង្ហាញ **ចំណុចបញ្ចប់ MCP**. ។ មានលំនាំពីរយ៉ាង៖

| តួនាទី | ចំណុចបញ្ចប់ | ពេលណាគួរប្រើ |
|------|----------|-------------|
| **អ្នកប្រើប្រាស់ Toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | ភ្ជាប់ភ្នាក់ងារ។ តែងតែបម្រើ **កំណែលំនាំដើម**. |
| **អ្នកអភិវឌ្ឍន៍ Toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | សាកល្បងកំណែជាក់លាក់មួយ មុនពេលផ្សព្វផ្សាយវា។ |

> **ភ្ជាប់ភ្នាក់ងារទៅចំណុចបញ្ចប់ *សម្រាប់អ្នកប្រើប្រាស់* ។.** ដោយសារវាតែងតែបម្រើកំណែលំនាំដើម អ្នក
> អាចផ្សព្វផ្សាយកំណែថ្មីៗ **ដោយមិនផ្លាស់ប្តូរកូដភ្នាក់ងារ ឬដាក់ឱ្យដំណើរការឡើងវិញ**.

### ភ្ជាប់ភ្នាក់ងារមូលដ្ឋាន

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) ដែលប្រើ `FoundryToolbox`ដែលផ្តល់ដោយកញ្ចប់
កំណែមុនចេញផ្សាយ `agent-framework-foundry-hosting` ។ មិនដូចឧបករណ៍ MCP ដែលបង្ហោះ ហើយត្រូវបានហៅដោយសេវាម៉ូដែលទេ
អាដាប់ទ័រនេះដំណើរការក្នុងដំណើរការរបស់ភ្នាក់ងារអ្នក។ វាផ្ទៀងផ្ទាត់អត្តសញ្ញាណទាំង **ទាំង** ការស្វែងរកឧបករណ៍ និងការហៅឧបករណ៍
ហើយផ្គូផ្គងការកំណត់អនុម័តតាមឧបករណ៍របស់ toolbox ទៅនឹងសំណើអនុម័តរបស់ Agent Framework។

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

កំណត់អថេរទាំងនេះនៅក្នុងថត root របស់អ្នក `.env`។ ប្រើចំណុចបញ្ចប់ HTTPS ដែលទុកចិត្តបាននៃ toolbox ផ្ទាល់ខ្លួនរបស់អ្នក៖
អាដាប់ទ័រផ្ញើ Foundry bearer token ទៅ URL នោះ។

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **ផ្ទៀងផ្ទាត់ជាមុន.** ប្រើ client MCP ដែលបានផ្ទៀងផ្ទាត់អត្តសញ្ញាណ ជាមួយចំណុចបញ្ចប់ **ជាក់លាក់តាមកំណែ** ហើយ
> `tools/list` ដើម្បីពិនិត្យឈ្មោះឧបករណ៍។ ការរាយបញ្ជីបញ្ជាក់តែការស្វែងរកប៉ុណ្ណោះ មិនមែនការចូលប្រើសេវាខាងក្រោមទេ៖ សាកល្បងការហៅឧបករណ៍
> ដែលអាចអានបានតែប៉ុណ្ណោះ មុនពេលផ្សព្វផ្សាយកំណែ។

### ដំណើរការគំរូប្រើប្រាស់

ពីថត root របស់ឃ្លាំង៖

```bash
python lesson-6-toolbox/toolbox_agent.py
```

បើក URL DevUI មូលដ្ឋានដែលបង្ហាញសម្រាប់ច្រក **8096**. ។ បើមានសំណើ សូមប្រើ token របស់ DevUI ដែលបង្ហាញក្នុង
ស្ថានីយរបស់អ្នក; វាប្រើបានតែសម្រាប់សម័យក្នុងតំបន់នេះប៉ុណ្ណោះ។ សម្រាប់ឧទាហរណ៍ខាងលើ សូមសួរថា “ស្វែងរកក្នុង Microsoft
Learn អំពីតម្រូវការជាមុនសម្រាប់ toolbox របស់ Foundry”។ ពិនិត្យឈ្មោះឧបករណ៍ និងអាគុយម៉ង់ មុនពេល
អនុម័តការស្វែងរក។ ប្រសិនបើការស្វែងរក ឬការហៅត្រឡប់ `401` ឬ `403`វិញ សូមពិនិត្យមើលថាអត្តសញ្ញាណណាដែល
ចូលប្រើ toolbox និងដាច់ដោយឡែកពីគ្នា ថាការតភ្ជាប់ណាដែលចូលប្រើសេវាខាងក្រោមរបស់វា។

ដើម្បីពិនិត្យការភ្ជាប់របស់គំរូ **ដោយមិនប្រើ Azure**, សូមដំណើរការ `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
។ វាប្រើម៉ាស៊ីនមេ MCP loopback និង token សំយោគ មិនមែនគម្រោង Foundry ទេ។

---

## 5. ការកំណត់កំណែ៖ ដាក់ឱ្យប្រើការផ្លាស់ប្តូរឧបករណ៍ដោយសុវត្ថិភាព

ការកំណត់កំណែរបស់ Toolbox ផ្តល់ការគ្រប់គ្រងច្បាស់លាស់លើពេលដែលការផ្លាស់ប្តូរមានប្រសិទ្ធភាព៖

1. **បង្កើត** កំណែ toolbox ថ្មីដែលមានសំណុំឧបករណ៍ដែលបានធ្វើបច្ចុប្បន្នភាព។
2. **សាកល្បង** វាជាមួយចំណុចបញ្ចប់ជាក់លាក់តាមកំណែ (អ្នកអភិវឌ្ឍន៍) ។
3. **ផ្សព្វផ្សាយ** វាទៅ `default_version` នៅពេលអ្នកត្រៀមរួច។

ភ្នាក់ងារទាំងអស់ដែលភ្ជាប់ទៅចំណុចបញ្ចប់ **សម្រាប់អ្នកប្រើប្រាស់** នឹងទទួលយកកំណែដែលបានផ្សព្វផ្សាយដោយស្វ័យប្រវត្តិ — **ដោយមិន
ផ្លាស់ប្តូរកូដ ឬដាក់ឱ្យដំណើរការឡើងវិញ**. (កំណែដំបូងដែលអ្នកបង្កើត នឹងត្រូវផ្សព្វផ្សាយជាកំណែលំនាំដើមដោយស្វ័យប្រវត្តិ។)

នេះគឺជាការដាក់ពង្រាយឧបករណ៍សមមូលនឹងរបៀប blue/green៖ អ្នកផ្ទៀងផ្ទាត់ការផ្លាស់ប្តូរដោយឡែកពីគ្នា
បន្ទាប់មកប្តូរកំណែលំនាំដើមសម្រាប់អ្នកប្រើប្រាស់ទាំងអស់ក្នុងពេលតែមួយ។

---

## 6. ការគ្រប់គ្រង៖ របៀបដែល Toolbox បង្កើនការត្រួតពិនិត្យ

Toolbox មាន **ការគ្រប់គ្រងតាមលំនាំដើម**. ។ ចំណុចគ្រប់គ្រងដែលអ្នកគួរដឹង៖

- **RBAC.** ផ្តល់តួនាទី **Foundry User** លើគម្រោងរបស់ toolbox ដល់ **អ្នកអភិវឌ្ឍន៍** ដែល
  គ្រប់គ្រងកំណែ និងសម្រាប់លំហូរ OAuth អ្នកប្រើប្រាស់ចុងក្រោយនីមួយៗ **អ្នកប្រើប្រាស់ចុងក្រោយ** ដែលអត្តសញ្ញាណរបស់ពួកគេត្រូវបានប្រើជំនួស។
  ភ្នាក់ងារ prompt ក៏ត្រូវការការកំណត់តួនាទីលើអត្តសញ្ញាណ instance ផ្ទាល់របស់ពួកវាផងដែរ។ ចំពោះភ្នាក់ងារដែលបង្ហោះ
  សូមផ្ទៀងផ្ទាត់តម្រូវការផ្ទៀងផ្ទាត់អត្តសញ្ញាណរបស់អត្តសញ្ញាណដែលហៅ និងការតភ្ជាប់ ជំនួសឱ្យការសន្មត់ថា
  សិទ្ធិអ្នកអភិវឌ្ឍន៍របស់អ្នកអាចប្រើបាននៅក្នុង runtime។
- **ព័ត៌មានសម្ងាត់កណ្តាល.** ព័ត៌មានសម្ងាត់ឧបករណ៍ស្ថិតនៅក្នុង **ការតភ្ជាប់**, របស់ Foundry មិនមែនក្នុងកូដភ្នាក់ងារ
  ឬ `.env` ឯកសារទេ។ វេទិកាបញ្ចូលព័ត៌មានសម្ងាត់ និងធ្វើឱ្យ token ស្រស់ឡើងវិញនៅពេលដំណើរការ។
- **គោលការណ៍ការពារ (គោលការណ៍ RAI).** ភ្ជាប់គោលការណ៍ AI ប្រកបដោយការទទួលខុសត្រូវដែលមានឈ្មោះ ទៅនឹងកំណែ toolbox តាមរយៈ
  `policies.rai_config.rai_policy_name`។ វាដំណើរការនៅ **កម្រិត toolbox**, ដោយឯករាជ្យពី
  តម្រងមាតិកាកម្រិតម៉ូដែល ដោយពិនិត្យធាតុបញ្ចូល និងលទ្ធផលរបស់ឧបករណ៍។
- **ការអនុម័ត MCP.** `tools/list` រាយការណ៍គោលការណ៍តាមឧបករណ៍។ ចំណុចបញ្ចប់ toolbox **មិន**
  រារាំង `tools/call` សម្រាប់ `require_approval="always"`ទេ៖ **runtime របស់ភ្នាក់ងារ** ត្រូវផ្អាក ហើយរង់ចាំ
  ការសម្រេចរបស់អ្នកប្រើប្រាស់មុនពេលហៅនីមួយៗ។ កុំជំនួសគោលការណ៍ metadata របស់អាដាប់ទ័រដោយជម្រើស “មិនត្រូវការអនុម័តទេ” ជាសកល។ សូមមើល
  ។ [អនុវត្តការអនុម័តឧបករណ៍](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **បណ្តាញឯកជន.** Toolbox គាំទ្រការកំណត់រចនាសម្ព័ន្ធបណ្តាញនិម្មិត សម្រាប់សហគ្រាសដែល
  ចង់ឱ្យចរាចរណ៍នៅក្នុងបណ្តាញរបស់ខ្លួន។
- **ភាពមើលឃើញ.** ដោយសារឧបករណ៍ត្រូវបានរៀបជាកាតាឡុកជាកណ្តាល ទីបំផុតអ្នកអាចទទួលបានបញ្ជីសារពើភណ្ឌនៃអ្វីដែល
  មាន និងអ្នកដែលប្រើប្រាស់វា។

---

## លំហាត់អនុវត្ត

1. **រៀបចំរចនាសម្ព័ន្ធមេរៀនទី 4 ឡើងវិញ.** ភ្នាក់ងារក្នុងមេរៀនទី 4 កំណត់ឧបករណ៍ Microsoft Learn MCP ជាប់ក្នុងកូដ។ សូមគូសបង្ហាញពីរបៀបដែលអ្នក
   នឹងផ្លាស់ប្តូរឧបករណ៍នោះទៅក្នុង `agent-tools` toolbox ហើយប្តូរទិស `main.py` ទៅចំណុចបញ្ចប់សម្រាប់អ្នកប្រើប្រាស់របស់ toolbox។ តើអ្វីផ្លាស់ប្តូរនៅក្នុង
   ? តើអ្វីលែងមាននៅទីនោះ? `main.py`? តើអ្វីលែងមាននៅទីនោះ?
2. **រៀបចំការដំឡើងកំណែ.** អ្នកត្រូវបន្ថែមឧបករណ៍ Web Search ទៅក្នុង toolbox ដែលកំពុងប្រើផ្ទាល់ និងត្រូវបានប្រើដោយភ្នាក់ងារចំនួនប្រាំ។
   ពិពណ៌នាលំដាប់បង្កើត → សាកល្បង → ផ្សព្វផ្សាយ ហើយពន្យល់ថាហេតុអ្វីបានជាភ្នាក់ងារទាំងប្រាំមិន
   ចាំបាច់ត្រូវដាក់ឱ្យដំណើរការឡើងវិញ។
3. **ជ្រើសរើសអត្តសញ្ញាណសម្រាប់ការផ្ទៀងផ្ទាត់.** សម្រាប់ភ្នាក់ងារដែលបង្ហោះ ហើយហៅឧបករណ៍ MCP ដែលផ្អែកលើ OAuth តាមរយៈ
   toolbox សូមរាយអត្តសញ្ញាណដែលត្រូវការ **តួនាទី Foundry User** និងមូលហេតុ។
4. **ទីតាំងដាក់គោលការណ៍ការពារ.** ពន្យល់ភាពខុសគ្នារវាងតម្រងមាតិកាកម្រិតម៉ូដែល និង
   គោលការណ៍ការពាររបស់ toolbox ហើយផ្តល់ឧទាហរណ៍មួយអំពីស្ថានការណ៍ដែលអ្នកត្រូវការគោលការណ៍ការពាររបស់ toolbox ជាក់លាក់។

---

## ពាក់ព័ន្ធ៖ ជំនាញ

Toolbox ចែករំលែក **ឧបករណ៍** (អ្វីៗដែលភ្នាក់ងារអាចហៅប្រើ)។ ចំណែក **ជំនាញ** ចែករំលែក **សេចក្តីណែនាំ** (កញ្ចប់ចំណេះដឹងមានកំណែ ដែលភ្នាក់ងារអនុវត្តតាម). [មេរៀនទី 14](../lesson-14-memory-and-skills/README.md) (មើលជាមុន) ប្រៀបធៀបរបស់ទាំងពីរ ហើយបង្ហាញពីរបៀបបង្កើត និងកំណត់កំណែជំនាញ។

---

## ធនធាន

- [បង្កើត សាកល្បង និងដាក់ឱ្យប្រើ toolbox ក្នុង Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [កាតាឡុកឧបករណ៍ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — អ្នកផ្តល់សេវា Microsoft Foundry (ឧបករណ៍)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [ទិដ្ឋភាពទូទៅនៃគោលការណ៍ការពារ](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [ចាប់ផ្តើមប្រើ Foundry ក្នុង VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [ទិដ្ឋភាពទូទៅនៃ Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [ភ្នាក់ងារ prompt ក្នុង Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ប្រើ Microsoft Copilot harness ជាមួយភ្នាក់ងារ prompt (មើលជាមុន)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [សេចក្តីប្រកាសអំពី Microsoft Copilot harness និងភាពធន់របស់ភ្នាក់ងារដែលបង្ហោះ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [ភ្នាក់ងារដែលដំណើរការដោយ Microsoft Copilot harness ក្នុង Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [ប្រៀបធៀបភ្នាក់ងារម៉ាស៊ីនប្រកាស និងភ្នាក់ងារម៉ាស៊ីនផ្ទាល់ខ្លួនសម្រាប់ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [ការរួមបញ្ចូល Microsoft Agent Framework ជាមួយ Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**មុន:** [មេរៀនទី 5 — ភ្នាក់ងារដែលបង្ហោះសម្រាប់ប្រើប្រាស់ក្នុងបរិយាកាសផលិតកម្ម](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **បន្ទាប់:** [មេរៀនទី 7 — ភ្នាក់ងារច្រើន និង A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->