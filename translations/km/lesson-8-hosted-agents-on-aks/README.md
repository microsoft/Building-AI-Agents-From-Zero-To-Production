# មេរៀនទី 8៖ Hosted Agents នៅលើ AKS Cluster ផ្ទាល់ខ្លួន (មើលជាមុន)

នៅក្នុង [មេរៀនទី 4](../lesson-4-agentdeployment/README.md) អ្នកបានដាក់ពង្រាយ hosted agent ហើយ Microsoft
Foundry បានដំណើរការវាជំនួសអ្នក។ នៅក្នុង [មេរៀនទី 5](../lesson-5-hosted-agents-production/README.md) អ្នក
បានរៀនពីរបៀបគ្រប់គ្រងវា។ សម្រាប់ក្រុមជាច្រើន នោះគឺជាចំណុចសមស្របដែលត្រូវបញ្ឈប់។

អង្គការខ្លះមានតម្រូវការបន្ថែមមួយទៀត៖ **បន្ទុកការងាររបស់ agent ត្រូវដំណើរការនៅក្នុង
ព្រំដែន Kubernetes ដែលពួកគេគ្រប់គ្រងស្រាប់**, ដោយប្រើបណ្តាញ គោលការណ៍ ការត្រួតពិនិត្យ និង
ការធ្វើផែនការសមត្ថភាពផ្ទាល់ខ្លួន។ មុខងារ **hosted agent នៅលើ AKS cluster ផ្ទាល់ខ្លួន** របស់ Foundry ដែលហៅថា
**នាំយក AKS ផ្ទាល់ខ្លួនរបស់អ្នក (BYO AKS)**, ត្រូវបានបង្កើតឡើងសម្រាប់ករណីនេះ។ Agent របស់អ្នកដំណើរការលើ cluster
Azure Kubernetes Service (AKS) ដែលជាកម្មសិទ្ធិរបស់អ្នក ហើយ **Foundry Agent Service នៅតែជាកន្លែងដែលអ្នក
ដាក់ពង្រាយ កំណែ និងហៅប្រើវា**.

> **មើលជាមុន.** មុខងារ Hosted agent នៅលើ AKS cluster ផ្ទាល់ខ្លួនស្ថិតក្នុង **ការមើលជាសាធារណៈ**. លក្ខខណ្ឌ
> [លក្ខខណ្ឌប្រើប្រាស់បន្ថែមសម្រាប់ការមើលជាមុនរបស់ Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ត្រូវអនុវត្ត ហើយសំណុំមុខងារអាចផ្លាស់ប្តូរ។ គំរូផ្ទាល់របស់ Microsoft ត្រូវបានពិពណ៌នាថា *មិនមែនជា* គំរូ
> ដែលត្រៀមរួចសម្រាប់ផលិតកម្មទេ។ វាក៏ត្រូវការការជាវ និងតំបន់ដែលបានបើកសម្រាប់
> ការមើលជាមុនផងដែរ។ ថ្នាំង AKS ការដាក់ពង្រាយម៉ូដែល បញ្ជីឈ្មោះកុងតឺន័រ កន្លែងផ្ទុក និងទិន្នន័យតេឡេម៉ែត្រ សុទ្ធតែ
> **មានការគិតថ្លៃ Azure**.

> **អ្វីដែលបានផ្ទៀងផ្ទាត់នៅក្នុងឃ្លាំងកូដនេះ.** ឧបករណ៍ preflight, agent គំរូ,
> manifest និងតេស្តនៅក្នុងមេរៀននេះ ត្រូវបានគ្របដណ្ដប់ដោយការត្រួតពិនិត្យ CI ក្រៅបណ្ដាញ ដោយមិនត្រូវការគណនី Azure ទេ។
> រូបភាពកុងតឺន័រត្រូវបានបង្កើតនៅមូលដ្ឋាន៖ `/readiness` បានត្រឡប់ HTTP 200 ហើយការត្រួតពិនិត្យសុខភាព Docker
> បានជោគជ័យ។ លំហូរការងារដែលបង្ហោះលើ GitHub មិនទាន់បានដំណើរការនៅឡើយទេ។ ជំហាន
> ផ្ដល់ធនធាន ដាក់ពង្រាយ និងផ្ទៀងផ្ទាត់ cluster អនុវត្តតាម Microsoft Learn និង
> គំរូផ្លូវការ ប៉ុន្តែវគ្គសិក្សានេះមិនទាន់ **បានដំណើរការវាទាំងស្រុងពីដើមដល់ចប់ទេ**: ពួកវាត្រូវការការជាវដែលបានបើកការមើលជាមុន និង
> ថ្នាំង AKS ដែលមានការគិតថ្លៃ។ ជាពិសេស ការដាក់ពង្រាយ `gpt-5.1` ដោយប្រើ
> `FoundryChatClient` គឺជាជម្រើសរបស់វគ្គសិក្សានេះ។ គំរូផ្លូវការប្រើ `gpt-oss-120b`។ សូមពិនិត្យ
> [អត្ថបទអំពីភាពអាចប្រើបាននៃមុខងារ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ដើម្បីដឹងពីស្ថានភាពបច្ចុប្បន្ន មុនពេលរៀបចំផែនការដោយផ្អែកលើមុខងារណាមួយ។

## គោលបំណងសិក្សា

នៅចុងបញ្ចប់នៃមេរៀននេះ អ្នកនឹងអាច៖

- សម្រេចថាតើពេលណាគួរបង្ហោះ agent នៅលើ **AKS cluster ផ្ទាល់ខ្លួនរបស់អ្នក** ជាជាងប្រើការបង្ហោះដែលគ្រប់គ្រងដោយ Foundry។
- ពន្យល់ **ថានរណាគ្រប់គ្រងអ្វីខ្លះ** (Foundry អ្នក និង Azure) និងថា **អត្តសញ្ញាណ** ណាខ្លះដែលពាក់ព័ន្ធ។
- រាយបញ្ជីដែនកំណត់នៃការមើលជាមុន **ដែល** ប៉ះពាល់ដល់ការរចនារបស់អ្នក មុនពេលចាប់ផ្ដើមបង្កើត។
- **ពិនិត្យ AKS cluster** ធៀបនឹងតម្រូវការដែលបានចងក្រងឯកសារ ដោយប្រើឧបករណ៍ preflight ដែលអាចដំណើរការបាន។
- អាន `azure.yaml` ដែលភ្ជាប់គម្រោង Foundry ទៅ cluster និងដាក់ពង្រាយ **កុងតឺន័រ**
  សម្រាប់ hosted agent។
- ដាក់ពង្រាយ ហៅប្រើ និងត្រួតពិនិត្យ agent ហើយដឹងថាផ្នែកណាខ្លះដែលអ្នកត្រូវត្រួតពិនិត្យដោយខ្លួនឯង។

---

## តម្រូវការជាមុន

1. បានបញ្ចប់ [មេរៀនទី 4](../lesson-4-agentdeployment/README.md) (អ្នកដឹងថា hosted agent ជាអ្វី)
   ហើយបានអាន [មេរៀនទី 5](../lesson-5-hosted-agents-production/README.md).
2. ការជាវ និងតំបន់ Azure **ដែលបានបើកសម្រាប់ការមើលជាមុន BYO AKS**. ដើម្បីអនុញ្ញាតឱ្យ Foundry បង្កើត
   អត្តសញ្ញាណគាំទ្រ និងការផ្ដល់តួនាទី គណនីរបស់អ្នកត្រូវមានសិទ្ធិ **Owner**, ឬ
   **Contributor** បូកនឹង **Role Based Access Control Administrator**, នៅលើការជាវ។
   អ្នកគ្រប់គ្រងអាចរៀបចំធនធានទាំងនេះជាមុនបានផងដែរ។ សូមមើល
   [ការរៀបចំធនធានដោយដៃ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. កូតាសម្រាប់ការដាក់ពង្រាយ `gpt-5.1` Global Standard និងសម្រាប់ node pool របស់ agent នៅលើ AKS។
4. ឧបករណ៍មូលដ្ឋាន៖ Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ឬថ្មីជាងនេះ**, Python 3.13,
   `kubectl` និង Azure `kubelogin`.
5. ផ្នែកបន្ថែមដែលការមើលជាមុនប្រើ៖

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

សម្រាប់ផ្នែកក្រៅបណ្ដាញនៃមេរៀននេះ (ឧបករណ៍ preflight និងតេស្ត) អ្នកត្រូវការតែ
ភាពអាស្រ័យពីឃ្លាំងកូដប៉ុណ្ណោះ ដែលអាចប្រើពីថត root របស់ឃ្លាំង (`python -m pip install -r requirements.txt`).

---

## 1. ហេតុអ្វីត្រូវបង្ហោះ agent នៅលើ AKS cluster ផ្ទាល់ខ្លួន?

គិតថាវាជាការជ្រើសរើស **ទីតាំងដែលធនធានគណនាស្ថិតនៅ**. កូដ agent ពិធីការ Responses និង
របៀបដែលអ្នកហៅប្រើ agent នៅដដែល។ មានតែម៉ាស៊ីននៅពីក្រោមប៉ុណ្ណោះដែលប្ដូរម្ចាស់។

| ជ្រើសរើស... | នៅពេល |
|---|---|
| **ការបង្ហោះដែលគ្រប់គ្រងដោយ Foundry** (មេរៀនទី 4 និងទី 5) | អ្នកចង់កាត់បន្ថយការងារប្រតិបត្តិការឱ្យតិចបំផុត។ Microsoft ដំណើរការហេដ្ឋារចនាសម្ព័ន្ធបង្ហោះ។ នេះជាជម្រើសលំនាំដើម និងមានមុខងារច្រើនបំផុត។ |
| **AKS cluster ផ្ទាល់ខ្លួនរបស់អ្នក** (មេរៀននេះ) | គោលការណ៍តម្រូវឱ្យបន្ទុកការងារដំណើរការក្នុងព្រំដែន Kubernetes របស់អ្នក។ អ្នកមានការគ្រប់គ្រង AKS បណ្តាញ ការត្រួតពិនិត្យ និងការអនុវត្តផ្នែកសមត្ថភាពរួចហើយ ឬអ្នកត្រូវការបណ្តាញ អត្តសញ្ញាណ កន្លែងផ្ទុក និងបញ្ជីឈ្មោះដែលគ្រប់គ្រងដោយអតិថិជន សម្រាប់ធនធានគណនារបស់ agent។ |

ការទទួលខុសត្រូវត្រូវបាន **ចែករំលែក**:

| Microsoft គ្រប់គ្រង | អ្នកគ្រប់គ្រង |
|---|---|
| Foundry Agent Service និង API របស់វា | AKS cluster, node pool, កំណែ Kubernetes និងរូបភាព node |
| ការដាក់ពង្រាយ និងធ្វើបច្ចុប្បន្នភាពសមាសភាគ Foundry ដែលបានដំឡើងក្នុង cluster របស់អ្នក | បណ្ដាញនិម្មិត, DNS, ផ្លូវបណ្ដាញ, ជញ្ជាំងភ្លើង និងចំណុចបញ្ចប់ឯកជន |
| ការរៀបចំដំណើរការ agent និងការបញ្ជូនការហៅប្រើដែលបានផ្ទៀងផ្ទាត់អត្តសញ្ញាណ | អត្តសញ្ញាណដែលគ្រប់គ្រង, ការផ្ដល់តួនាទី, កន្លែងផ្ទុក និង Azure Container Registry |
| សុខភាពសេវាកម្ម Foundry | កូដ agent, រូបភាពកុងតឺន័រ, សមត្ថភាព cluster និងការត្រួតពិនិត្យផ្ទាល់ខ្លួនរបស់អ្នក |

> **ចំណុចសំខាន់:** BYO AKS ផ្ទេរ **ការងារប្រតិបត្តិការ** មកឱ្យអ្នក។ ប្រសិនបើគ្មាននរណាម្នាក់ក្នុងក្រុមរបស់អ្នកចង់ធ្វើបច្ចុប្បន្នភាពរូបភាព
> node និងកំណត់ទំហំ node pool ទេ សូមបន្តប្រើការបង្ហោះដែលគ្រប់គ្រងដោយ Foundry។

---

## 2. របៀបដំណើរការ

Foundry នៅតែជា **ចំណុចចូលសេវាកម្ម**. Agent ដំណើរការជាបន្ទុកការងារ Kubernetes នៅក្នុង
node pool ដាច់ដោយឡែក និងដាក់ក្នុង sandbox នៅក្នុង cluster របស់អ្នក។ សមាសភាគដែលដំឡើងដោយ Foundry (ជាផ្នែកបន្ថែម AKS)
បម្លែងការដាក់ពង្រាយ agent ទៅជាធនធាន Kubernetes និងបញ្ជូនសំណើទៅកាន់ពួកវា។

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

អត្តសញ្ញាណប្រាំប្រភេទជួយបែងចែកការទទួលខុសត្រូវឱ្យដាច់ពីគ្នា។ ការដឹងថាអត្តសញ្ញាណនីមួយៗជាអ្វី ជួយសន្សំម៉ោងក្នុងការធ្វើ
បំបាត់កំហុស៖

| អត្តសញ្ញាណ | គោលបំណង |
|---|---|
| **អ្នក (អ្នកប្រតិបត្តិការ)** | បង្កើតការកំណត់រចនាសម្ព័ន្ធការបង្ហោះ និងដាក់ពង្រាយ agent។ មិនត្រូវបានប្រើដោយ agent ដែលកំពុងដំណើរការទេ។ |
| **អត្តសញ្ញាណដែលគ្រប់គ្រងសម្រាប់ការបង្ហោះ** | Foundry ប្រើវាដើម្បីដំឡើង និងគ្រប់គ្រងសមាសភាគ Foundry នៅក្នុង cluster របស់អ្នក។ |
| **អត្តសញ្ញាណដែលគ្រប់គ្រងសម្រាប់បន្ទុកការងារ** | បន្ទុកការងាររបស់ agent ប្រើវាដើម្បីចូលប្រើកន្លែងផ្ទុក snapshot នៃ session។ |
| **អត្តសញ្ញាណ kubelet របស់ AKS** | ផ្ទៀងផ្ទាត់អត្តសញ្ញាណ node នៅពេលវាទាញយករូបភាព agent របស់អ្នកពី Azure Container Registry។ កុងតឺន័រ agent មិនទាញយករូបភាពដោយខ្លួនឯងទេ។ |
| **អត្តសញ្ញាណ instance របស់ agent** | អត្តសញ្ញាណរបស់ agent ដែលបានដាក់ពង្រាយ។ វាត្រូវការសិទ្ធិចូលប្រើ **ម៉ូដែល**. |

Session របស់ agent ត្រូវបានផ្អាក និងបន្តឡើងវិញ ដោយទុកក្នុងប័ណ្ណសារថត home របស់ session នីមួយៗទៅក្នុង
គណនីផ្ទុកទិន្នន័យ **ដែលជាកម្មសិទ្ធិរបស់អ្នក**. Microsoft គ្រប់គ្រងមាតិកាក្នុងនោះ ដែលអាចផ្លាស់ប្ដូរ ឬត្រូវបានលុប
ដោយគ្មានការជូនដំណឹង។ ចាត់ទុកវាជាស្ថានភាពរបស់វេទិកា មិនមែនជាកន្លែងផ្ទុកទិន្នន័យផ្ទាល់ខ្លួនរបស់អ្នកទេ។

អានអត្ថបទ [ស្ថាបត្យកម្មពេញលេញ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
ដើម្បីស្វែងយល់អំពីលំហូរបណ្ដាញ TLS ខាងក្នុង និងការគ្រប់គ្រងវិញ្ញាបនបត្រ។

---

## 3. ពិនិត្យដែនកំណត់មុនពេលចាប់ផ្ដើមបង្កើត

មុខងារជាច្រើនរបស់ hosted agent ដំណើរការដូចគ្នាលើជម្រើសបង្ហោះទាំងពីរ ប៉ុន្តែមិនមែនទាំងអស់ទេ។ រៀបចំផែនការ
ដោយគិតពីភាពខុសគ្នាទាំងនេះ (ស្ថានភាពគិតត្រឹមការមើលជាមុនខែធ្នូ ឆ្នាំ 2026។ ត្រូវពិនិត្យឡើងវិញជានិច្ចនូវ
[អត្ថបទអំពីភាពអាចប្រើបាននៃមុខងារ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**មិនគាំទ្រក្នុងការមើលជាមុន:**

- **ដាក់ពង្រាយពីកូដប្រភព.** មេរៀនទី 4 ប្រើ `azure.yaml` ដែលប្រើ `codeConfiguration`។ នៅលើ AKS អ្នក
  ត្រូវផ្ដល់ **រូបភាពកុងតឺន័រ** ជំនួសវិញ ដែលជាមូលហេតុដែលមេរៀននេះមាន
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- ការបោះផ្សាយផ្ទាល់ទៅ Microsoft 365 Copilot និង Teams។
- ពាក្យបញ្ជាគណនារបស់ session និងច្រក session ដែលបើកឱ្យប្រើ។
- ការគ្រប់គ្រង Azure Policy សម្រាប់ចរាចរណ៍ចេញ, snapshot អង្គចងចាំពេលចាប់ផ្ដើម និងកាតាឡុកជំនាញឯកជន។
- កម្មវិធី **Microsoft Copilot harness**. វាជា runtime សម្រាប់ prompt agent (សូមមើល
  [មេរៀនទី 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ដូច្នេះវាមិនអនុវត្តនៅទីនេះទេ។

**មានប្រើ ប៉ុន្តែមានភាពខុសគ្នា:**

- ចំនួន session ដែលដំណើរការក្នុងពេលតែមួយ អាស្រ័យលើ **សមត្ថភាព node pool របស់អ្នក**, មិនមែនជាដែនកំណត់ថេររបស់វេទិកាទេ។
- មានគោលការណ៍គ្រប់គ្រងចរាចរណ៍ចេញ ប៉ុន្តែមិនរាប់បញ្ចូល header ដែលផ្អែកលើ secret ទេ។
- Terraform ដំណើរការជា **Terraform ឯករាជ្យ** ប៉ុន្តែមិនមែនតាមរយៈ `azd`.
- បញ្ជីឈ្មោះភាគីទីបី (JFrog, Harbor) ដំណើរការតាមរយៈអ្នកផ្ដល់ព័ត៌មានសម្ងាត់ Kubernetes ដែលអ្នក
  ដំឡើងនៅលើ node។

**បញ្ហាដែលដឹងរួច:** នៅក្នុង Japan West, Poland Central, Switzerland West, UK West និង West Central US,
ចរាចរណ៍ពី Foundry ទៅកាន់ cluster របស់អ្នកប្រើ **បណ្ដាញសាធារណៈ** ទោះបីប្រើបណ្ដាញនិម្មិត
ផ្ទាល់ខ្លួនក៏ដោយ។

---

## 4. ជំហានទី 1៖ ពិនិត្យ cluster របស់អ្នក

Cluster ដែលស្ទើរតែត្រឹមត្រូវ នឹងបរាជ័យនៅដំណាក់កាលក្រោយ និងបណ្ដាលឱ្យខាតពេល។ ការមើលជាមុនត្រូវការការកំណត់ជាក់លាក់ ដូច្នេះ
សូមពិនិត្យវាជាមុន។ មេរៀននេះរួមបញ្ចូល [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)ដែលជាឧបករណ៍តូចមួយ
អានលទ្ធផលពី `az aks show` ហើយរាយការណ៍តម្រូវការដែលបានចងក្រងឯកសារនីមួយៗថាជា **PASS**, **FAIL**
ឬ **WARN**.

| ផ្នែក | តម្រូវការ |
|---|---|
| Cluster | AKS **Standard** (មិនមែន Automatic)Kubernetes **1.31 ឬថ្មីជាងនេះ**, អត្តសញ្ញាណដែលគ្រប់គ្រង (មិនមែន service principal) |
| បណ្ដាញ | **Azure CNI Overlay** ឬ **Azure CNI Pod Subnet**, ដែលមាន **គោលការណ៍បណ្ដាញ** បានបើក (kubenet និង Azure CNI Node Subnet មិនដំណើរការទេ) |
| អត្តសញ្ញាណ | **អ្នកចេញ OIDC** និង **Workload Identity** បានបើក |
| Node pool របស់ agent | User pool **User** ដាច់ដោយឡែកនៅលើ **Azure Linux** ដែលមាន **`KataVmIsolation`**, យ៉ាងហោចណាស់មួយ node, រូបភាព node `AKSAzureLinux-V3katagen2-202608.14.0` ឬថ្មីជាងនេះ និងស្លាក `agents.ai.azure.com/sandbox-node=true` |
| ស្ថានភាព | ទាំង cluster **និង** node pool របស់ agent បង្ហាញស្ថានភាព `Succeeded` |
| តំបន់ | Cluster ស្ថិតនៅក្នុង **តំបន់ដូចគ្នា** នឹងគណនី Foundry និងស្ថិតក្នុងការជាវដូចគ្នា |

ដំណើរការវាលើ cluster របស់អ្នក (ជារបៀបអានតែប៉ុណ្ណោះ វាហៅប្រើតែ `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

ឬដំណើរការវាលើលទ្ធផលដែលបានរក្សាទុក ដោយមិនចាំបាច់ចូលប្រើ Azure ទាល់តែសោះ៖

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

នេះជាឧទាហរណ៍រូបរាង cluster ដែលមានកំហុសមួយចំនួន (នេះជាឧទាហរណ៍សំយោគ):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

កូដចេញគឺ `0` នៅពេលគ្មានអ្វីបរាជ័យ `1` នៅពេលតម្រូវការណាមួយបរាជ័យ និង `2` នៅពេលមិនអាចអាន cluster បាន
ដូច្នេះអ្នកអាចប្រើវានៅក្នុង pipeline បាន។ វាមិនបង្ហាញ ID ការជាវ ឬ ID ធនធានទេ។

> **លទ្ធផលថាឆ្លងកាត់គឺចាំបាច់ ប៉ុន្តែមិនគ្រប់គ្រាន់ទេ.** ឧបករណ៍នេះមិនពិនិត្យបណ្ដាញ និង
> ច្បាប់ជញ្ជាំងភ្លើង សិទ្ធិ កូតា ឬការបើកប្រើមុខងារមើលជាមុនទេ។

មិនមាន cluster ដែលត្រូវគ្នាទេឬ? ឃ្លាំងគំរូផ្លូវការ
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
រួមបញ្ចូល `provision_aks` ស្គ្រីបដែលបង្កើត cluster មួយ (Azure CNI Overlay, OIDC, Workload Identity
និង Kata sandbox pool)។ ដំណើរការវាម្ដងដោយមិនប្រើ `-Apply` ដើម្បីពិនិត្យផែនការជាមុន រួចហើយដំណើរការ
preflight លើលទ្ធផល។

---

## 5. ជំហានទី 2៖ រៀបចំផែនការបណ្ដាញ និងសិទ្ធិ

Foundry ត្រូវតែអាចចូលដល់ cluster របស់អ្នក ហើយ agent របស់អ្នកត្រូវតែអាចចូលដល់ភាពអាស្រ័យរបស់វា។ សូមពិនិត្យ
[ច្បាប់បណ្ដាញ និងជញ្ជាំងភ្លើង](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**មុនពេល** អ្នកផ្ដល់ធនធាន។ ចំណុចដែលសំខាន់ជាងគេជាញឹកញាប់មាន៖

- **ចរាចរណ៍ចូល.** Foundry ចូលដល់ `foundry-router` សេវាកម្មនៅក្នុង cluster។ ប្រសិនបើប្រើបណ្ដាញឯកជន
  អនុញ្ញាត TCP 443 ពី subnet ដែលបានប្រគល់ឱ្យ Foundry (ដែលមាន `/27` ឬ subnet ធំជាងនេះ
  ប្រគល់ឱ្យ `Microsoft.App/environments`) load balancer ខាងក្នុងរបស់វា។ ប្រសិនបើគណនី Foundry របស់អ្នក
  មិនប្រើការបញ្ចូលបណ្ដាញនិម្មិតឯកជន (និងស្ថិតនៅក្នុងតំបន់ដែលមានបញ្ហាដែលដឹងរួចខាងក្រោម),
  Foundry ប្រើ load balancer **សាធារណៈ** ជំនួសវិញ៖ អនុញ្ញាត TCP 443 ទៅកាន់ IP របស់វាពី
  `AzureMachineLearning` ស្លាកសេវាកម្ម (`AzureCloud` នៅក្នុង East US 2 និង Sweden Central)ហើយកុំ
  ដាក់ proxy ឬ web application firewall ដែលបញ្ចប់ TLS នៅពីមុខវា។
- **ចរាចរណ៍ចេញ.** អនុញ្ញាត AKS extension, Microsoft Container Registry, Microsoft Entra ID,
  បញ្ជីឈ្មោះរបស់អ្នក កន្លែងផ្ទុក snapshot នៃ session ទិន្នន័យតេឡេម៉ែត្រ និង endpoint របស់ Foundry។ កុំអនុវត្ត
  ការត្រួតពិនិត្យ TLS លើ control plane របស់ AKS, Microsoft Container Registry ឬការចូល Entra។
- **ការទប់ស្កាត់ endpoint ទាំងនេះអាចធ្វើឱ្យការផ្ដល់ធនធាន ឬការធ្វើបច្ចុប្បន្នភាព extension អស់ពេល**, ដូច្នេះ
  ដែលជាប់គាំង `azd provision` ជារឿយៗបណ្ដាលមកពីបញ្ហាជញ្ជាំងភ្លើង។

---

## 6. ជំហានទី 3៖ អាន agent និង manifest

គំរូនេះត្រូវបានធ្វើឱ្យតូចដោយចេតនា ដើម្បីឱ្យ **ការបង្ហោះ** ជាចំណុចសំខាន់នៃមេរៀន មិនមែន agent ទេ។

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ជា agent Microsoft Agent Framework ធម្មតាដែលបម្រើដោយ
`ResponsesHostServer`ដូចគ្នាទាំងស្រុងនឹងមេរៀនទី 4។ ការបន្ថែមតែមួយគត់គឺឧបករណ៍មួយ
`describe_runtime`ដែលរាយការណ៍ព័ត៌មានអំពីដំណើរការដែលឆ្លើយតប (ឈ្មោះ host, កំណែ Python
និងថាតើមានអថេរសេវាកម្ម Kubernetes ដែរឬទេ)។ សេចក្ដីណែនាំប្រាប់ម៉ូដែលឱ្យរាយការណ៍អំពីវា
តែអ្វីដែលឧបករណ៍ត្រឡប់មកវិញប៉ុណ្ណោះ ដូច្នេះ agent មិនដែល *អះអាង* ថាវាដំណើរការលើ AKS ដោយគ្មានភស្តុតាងទេ។

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** បង្កើតរូបភាព។ រូបភាពរបស់ hosted-agent ត្រូវស្តាប់
នៅលើច្រក **8088** ហើយឆ្លើយតប `/readiness`ដូចដែលមេរៀនទី 4 ធ្វើ។

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** ជាកន្លែងដែល BYO AKS បង្ហាញខ្លួន។ មានផ្នែកសំខាន់បី៖

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` ប្រាប់ `azd` ថាត្រូវភ្ជាប់គម្រោង Foundry ទៅកាន់ cluster មួយណា។
  បើគ្មានវា `azd` មិនបង្កើតការតភ្ជាប់នោះទេ។ (ប្រសិនបើអ្នកបង្កើតធនធាន Foundry នៅក្នុង
  វិបផតថល Azure ហើយជ្រើសរើស **Connected AKS cluster**, វិបផតថលនឹងបង្កើតការតភ្ជាប់ ហើយអ្នក
  ដកប្លុកនេះចេញ។)
- `docker` ដែលមាន `remoteBuild: true` ដាក់ពង្រាយ **កុងតឺន័រ**. មិនមាន `codeConfiguration`,
  ទេ ព្រោះការដាក់ពង្រាយពីប្រភពមិនត្រូវបានគាំទ្រនៅលើ AKS។
- ការដាក់ពង្រាយម៉ូដែលគឺជា `gpt-5.1`ដែលជាស្តង់ដាររបស់វគ្គសិក្សា។ គំរូផ្លូវការរបស់ Microsoft ប្រើ
  `gpt-oss-120b` ហើយប្ដូរបណ្ណាល័យ client សម្រាប់វា; គំរូនេះរក្សា
  `FoundryChatClient` ដូចគ្នានឹងផ្នែកផ្សេងទៀតនៃវគ្គសិក្សា។

> **ចំណាំ.** គណនី Foundry និង AKS cluster ត្រូវស្ថិតនៅក្នុង **តំបន់ដូចគ្នា** និង
> ការជាវដូចគ្នា។ កំណត់ `AZURE_LOCATION` ទៅតាមតំបន់របស់ cluster។

---

## 7. ជំហានទី 4៖ រៀបចំ និងដាក់ពង្រាយ

ដំណើរការពាក្យបញ្ជាទាំងនេះពី `lesson-8-hosted-agents-on-aks`។ វាបង្កើតធនធានដែលមានថ្លៃសេវា។ ជំនួស
អក្សរជំនួសដោយតម្លៃផ្ទាល់ខ្លួនរបស់អ្នក ហើយ **កុំបញ្ចូលពួកវាទៅក្នុង commit ជាដាច់ខាត**; `azd` រក្សាទុកតម្លៃបរិស្ថាននៅក្នុង
ថតដែល Git មិនតាមដាន `.azure/` ។

**1. បើកមុខងារមើលជាមុននៅក្នុង shell ដែលដំណើរការ `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. បង្កើតបរិស្ថាន ហើយភ្ជាប់វាទៅ cluster របស់អ្នក:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. រៀបចំ Foundry (គណនី គម្រោង ម៉ូដែល និងការតភ្ជាប់ AKS)រួចដាក់ពង្រាយ agent:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

បន្តនៅពេល JSON មាន `instance_identity.principal_id`។ នោះគឺជា **instance របស់ agent
អត្តសញ្ញាណ** ពីជំហានទី 2។

**4. ផ្ដល់សិទ្ធិឱ្យ agent ចូលប្រើម៉ូដែល.** ផ្នែកបន្ថែមមិនកំណត់តួនាទីនេះឱ្យអ្នកទេ។ ប្រើ
អត្តសញ្ញាណ **principal របស់ instance របស់ agent** មិនមែនអត្តសញ្ញាណរបស់ hosting ឬ workload ទេ ហើយកំណត់វិសាលភាពទៅលើ
គណនី Foundry ដែលបង្ហោះការដាក់ពង្រាយម៉ូដែល៖

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. ពិនិត្យភាពរួចរាល់ និងជជែកជាមួយ agent:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

ចម្លើយទីពីរគួរតែមាន `ORCHID`ដែលបង្ហាញថា session របស់ Foundry បានរក្សាទុក
ការសន្ទនា។ `azd ai agent doctor` មិនសាកល្បងការហៅម៉ូដែលទេ ដូច្នេះការហៅ invoke គឺជាការសាកល្បងពិតប្រាកដ។
ការកំណត់តួនាទីអាចចំណាយពេលពីរបីនាទីដើម្បីដំណើរការ; ប្រសិនបើការហៅដំបូងបរាជ័យដោយមានកំហុស
ការអនុញ្ញាត សូមរង់ចាំ រួចសាកល្បងម្ដងទៀត។

---

## 8. ជំហានទី 5៖ ផ្ទៀងផ្ទាត់ និងប្រតិបត្តិការ

ប្រើ **តែអានប៉ុណ្ណោះ** ដើម្បីមើលរបៀបដែល Foundry បានដាក់ agent របស់អ្នក។ Foundry គ្រប់គ្រង
ធនធានទាំងនេះ ដូច្នេះមើលបាន តែកុំកែប្រែ។

ឧបករណ៍ Kubernetes ទាំងបី (`az aks get-credentials`, `kubelogin` និង `kubectl`) ត្រូវប្រើ
ឯកសារ **kubeconfig ដូចគ្នា**. មេរៀននេះប្រើឯកសារដាច់ដោយឡែក ដើម្បីកុំឱ្យពាក្យបញ្ជាអាចផ្លាស់ប្ដូរ
បរិបទ cluster ផ្សេងទៀតរបស់អ្នក ហើយកំណត់ `KUBECONFIG` ដើម្បីឱ្យឧបករណ៍ទាំងអស់អាចស្វែងរកវាបាន។ អថេរបរិស្ថាន
មានសុពលភាពតែសម្រាប់ shell បច្ចុប្បន្នប៉ុណ្ណោះ ដូច្នេះដំណើរការពាក្យបញ្ជាទាំងអស់នេះក្នុង session តែមួយ។

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

នៅក្នុងបញ្ជី namespace សូមរកមើល `foundry-system` និង namespace របស់គម្រោងអ្នក។
`foundry-router` សេវាកម្មគួរតែមាន IP របស់ load balancer (មិនមែន `<pending>`) ទេ ហើយ pod របស់វាគួរតែ
ស្ថិតនៅ `Ready`។ `.azure/` ថតនេះមិនត្រូវបាន Git តាមដានទេ ដូច្នេះ kubeconfig នឹងមិនចូលទៅក្នុង commit ឡើយ។

អានកំណត់ហេតុផ្ទាល់របស់ agent តាមរយៈ Foundry ដោយប្រើ session ID ដែលបង្ហាញដោយ `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

នៅលើ AKS ការត្រួតពិនិត្យមានពីរស្រទាប់។ Foundry កត់ត្រា **ដាននៃការហៅប្រើប្រាស់នៅផ្នែកសេវាកម្ម** ទៅកាន់
ធនធាន Application Insights ដែលភ្ជាប់ទៅគម្រោងរបស់អ្នក។ **អ្នក** ទទួលខុសត្រូវលើសុខភាពរបស់ node,
Kubernetes, បណ្ដាញ, registry និង storage ព្រមទាំង collector OpenTelemetry ណាមួយដែលអ្នកដំណើរការ។

**ការដោះស្រាយបញ្ហា**

| រោគសញ្ញា | ត្រូវពិនិត្យ |
|---|---|
| `azd provision` ឬការដំឡើងផ្នែកបន្ថែមអស់ពេល | ច្បាប់ចេញក្រៅសម្រាប់ផ្នែកបន្ថែម AKS និង endpoint របស់ Microsoft Container Registry |
| `azd provision` បរាជ័យដោយសារកំហុសសិទ្ធិ | អ្នកត្រូវការ Owner ឬ Contributor បូកនឹង Role Based Access Control Administrator។ បើមិនដូច្នោះទេ សូមឱ្យអ្នកគ្រប់គ្រង [រៀបចំធនធានដោយដៃ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| ការហៅ invoke បរាជ័យដោយសារកំហុសការអនុញ្ញាតម៉ូដែល | តួនាទីនេះត្រូវបានកំណត់ទៅលើ **principal របស់** instance របស់ agent ហើយកំណត់វិសាលភាពទៅលើ **គណនីដែលបង្ហោះម៉ូដែល**; រង់ចាំឱ្យការកំណត់ដំណើរការ |
| មិនទាន់មាន `instance_identity.principal_id` នៅឡើយទេ | ការដាក់ពង្រាយមិនទាន់បញ្ចប់ទេ។ សូមរង់ចាំ រួចដំណើរការម្ដងទៀត `azd ai agent show --output json` ហើយ `azd ai agent doctor` |
| Foundry មិនអាចភ្ជាប់ទៅ cluster បានទេ | `foundry-router` មាន IP របស់ load balancer ច្បាប់ចូលត្រូវនឹងវា ហើយតំបន់នោះមិនមានក្នុងបញ្ជីបញ្ហាដែលគេដឹងទេ |
| ការកំណត់ AKS មិនត្រូវបានស្គាល់ដោយ `azd` | អ្នកបានកំណត់ `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` នៅក្នុង **shell នោះ ហើយ** ផ្នែកបន្ថែមរបស់អ្នក `microsoft.foundry` គាំទ្រ BYO AKS (កំណត់ចំណាំក្នុងគំរូផ្លូវការបញ្ជាក់ថា កញ្ចប់ស្តង់ដារប្រហែលជាមិនទាន់មានសមត្ថភាពមើលជាមុននេះទេ) |
| `kubectl` បង្ហាញ cluster ខុស ឬស្នើឱ្យអ្នកចូលគណនី | `KUBECONFIG` ចង្អុលទៅឯកសាររបស់មេរៀន **នៅក្នុង shell នេះ**. ដំណើរការ `kubectl config current-context`រួចដំណើរការ `kubelogin convert-kubeconfig -l azurecli` ម្ដងទៀត |

សូមមើល
[មគ្គុទ្ទេសក៍ដោះស្រាយបញ្ហា](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
ផ្លូវការសម្រាប់ការវិនិច្ឆ័យស៊ីជម្រៅ។

សម្រាប់ច្រកវាយតម្លៃ pull request ការសាកល្បង smoke test និងការផ្សព្វផ្សាយជាដំណាក់កាលនៃកំណែ agent សូមមើល
[មេរៀនទី 13៖ CI/CD សម្រាប់ Agent](../lesson-13-agent-cicd/README.md).

សម្រាប់ច្រកវាយតម្លៃ pull request ការសាកល្បង smoke test និងការផ្សព្វផ្សាយជាដំណាក់កាលនៃកំណែ agent សូមមើល
[មេរៀនទី 13៖ CI/CD សម្រាប់ Agent](../lesson-13-agent-cicd/README.md).

---

## 9. សម្អាតធនធាន

Node របស់ AKS, registry, storage និងការដាក់ពង្រាយម៉ូដែលនឹងបន្តមានថ្លៃសេវា រហូតដល់អ្នកលុប
ពួកវា។ ពេលបញ្ចប់ សូមអនុវត្តតាមនីតិវិធីដែលអង្គភាពរបស់អ្នកបានអនុម័ត ឧទាហរណ៍ លុប
ក្រុមធនធានដែលផ្ទុកធនធាន Foundry៖

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

លុប AKS cluster ដាច់ដោយឡែក ប្រសិនបើអ្នកបានបង្កើតវាសម្រាប់មេរៀននេះ ហើយលុប
kubeconfig មូលដ្ឋាន ដើម្បីកុំឱ្យនៅសល់ព័ត៌មានសម្ងាត់របស់ cluster។ កុំលុបធនធានដែលមិនមែនជារបស់អ្នក។

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## សាកល្បងផ្នែកក្រៅបណ្ដាញ

ពីថត root របស់ repository៖

```bash
python -m unittest -v tests.test_aks_hosting
```

ការសាកល្បងពិនិត្យគ្រប់លក្ខខណ្ឌតម្រូវមុនដំណើរការ (និងថាលក្ខខណ្ឌនីមួយៗអាចបរាជ័យបាន)ទាំងការសរសេរឈ្មោះលក្ខណៈសម្បត្តិរបស់ Azure CLI និង
ARM REST ត្រឹមត្រូវ ការធានាថារបាយការណ៍មិនបង្ហាញ resource ID និងលក្ខខណ្ឌមិនប្រែប្រួលរបស់ manifest
(ភ្ជាប់ AKS ដាក់ពង្រាយកុងតឺន័រ មិនមាន `codeConfiguration`)ហើយ agent ចាប់ផ្ដើម និងឆ្លើយតប
`/readiness` ក្នុងដំណើរការតែមួយ។ CI ក៏ដំណើរការ `azd ai agent doctor --local-only` លើ manifest ផងដែរ។

---

## លំហាត់អនុវត្ត

1. **រកកំហុស.** រក្សាទុកលទ្ធផលរបស់ `az aks show` សម្រាប់ test cluster ហើយដំណើរការការត្រួតពិនិត្យមុនដំណើរការ។
   កែតម្រូវការត្រួតពិនិត្យដែលបរាជ័យនីមួយៗ ឬពន្យល់ថាហេតុអ្វីបានជាអ្នកមិនអាចផ្លាស់ប្ដូរវានៅលើ cluster ដែលមានស្រាប់។
2. **ជ្រើសរើស host.** សម្រាប់ (ក) ការបង្ហាញ hackathon, (ខ) ធនាគារដែលគោលការណ៍របស់ខ្លួនតម្រូវឱ្យ compute ទាំងអស់ស្ថិតនៅក្នុង
   Kubernetes នៃការជាវផ្ទាល់ខ្លួនរបស់ខ្លួន និង (គ) ក្រុមដែលគ្មានជំនាញ Kubernetes សូមសម្រេចថាតើគួរជ្រើសរើស
   hosting ដែលគ្រប់គ្រងដោយ Foundry ឬ AKS cluster ផ្ទាល់ខ្លួន ហើយពន្យល់ហេតុផល។
3. **អាន manifest.** នៅក្នុង `azure.yaml`ស្វែងរកបន្ទាត់ដែលកំណត់ថា agent ដំណើរការនៅទីណា។ តើមានអ្វី
   កើតឡើងចំពោះ `azure.yaml` ដដែល ប្រសិនបើអ្នកលុបវា?
4. **កំណត់អត្តសញ្ញាណ.** សម្រាប់ជំហាននីមួយៗ (ការទាញរូបភាព snapshot នៃ session ការហៅម៉ូដែល ការដំឡើងផ្នែកបន្ថែម
   Foundry)សូមប្រាប់ថាអត្តសញ្ញាណណាជាអ្នកអនុវត្តវា។
5. **បម្លែង agent របស់មេរៀនទី 4.** តើអ្នកត្រូវផ្លាស់ប្ដូរអ្វីខ្លះនៅក្នុង `azure.yaml` របស់មេរៀនទី 4 ដើម្បីដាក់ពង្រាយ
   agent របស់វានៅលើ AKS ហើយតើអ្នកនឹងបាត់បង់មុខងារណាខ្លះរបស់មេរៀនទី 4?

---

## ធនធាន

- [Hosted agent នៅលើ AKS cluster ផ្ទាល់ខ្លួន (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [មគ្គុទ្ទេសក៍ចាប់ផ្ដើមរហ័ស៖ ដាក់ពង្រាយ hosted agent ទៅ AKS (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [តម្រូវការជាមុន និងតម្រូវការ AKS (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [ស្ថាបត្យកម្ម និងធនធាន (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [ភាពអាចរកបាន និងដែនកំណត់នៃមុខងារ (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [កំណត់រចនាសម្ព័ន្ធច្បាប់បណ្ដាញ និង firewall សម្រាប់ BYO-AKS (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [រៀបចំធនធានដោយដៃសម្រាប់ hosted agent នៅលើ AKS cluster ផ្ទាល់ខ្លួន](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [ដោះស្រាយបញ្ហា hosted agent នៅលើ AKS cluster ផ្ទាល់ខ្លួន](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [គំរូផ្លូវការ៖ foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hosted agent នៅក្នុង Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [ឯកសារ Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->