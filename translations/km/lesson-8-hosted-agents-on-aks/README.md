# មេរៀន ៨៖ Hosted Agents នៅលើចង្កោម AKS ផ្ទាល់ខ្លួន (ការមើលជាមុន)

នៅក្នុង [មេរៀន ៤](../lesson-4-agentdeployment/README.md) អ្នកបានដាក់ពង្រាយ hosted agent ហើយ Microsoft
Foundry បានដំណើរការវាជំនួសអ្នក។ នៅក្នុង [មេរៀន ៥](../lesson-5-hosted-agents-production/README.md) អ្នក
បានរៀនពីរបៀបគ្រប់គ្រងវា។ សម្រាប់ក្រុមជាច្រើន ការឈប់ត្រឹមនេះគឺសមស្របហើយ។

ស្ថាប័នមួយចំនួនមានតម្រូវការមួយទៀត៖ **បន្ទុកការងាររបស់ agent ត្រូវតែដំណើរការនៅក្នុង
ព្រំដែន Kubernetes ដែលពួកគេគ្រប់គ្រងស្រាប់**, ជាមួយបណ្តាញ គោលការណ៍ ការត្រួតពិនិត្យ និង
ការរៀបចំផែនការសមត្ថភាពផ្ទាល់ខ្លួន។ មុខងារ **hosted agent នៅលើចង្កោម AKS ផ្ទាល់ខ្លួន** ដែលហៅម្យ៉ាងទៀតថា
**bring your own AKS (BYO AKS)**, ត្រូវបានបង្កើតឡើងសម្រាប់ករណីនេះ។ Agent របស់អ្នកដំណើរការលើចង្កោម
Azure Kubernetes Service (AKS) ដែលអ្នកជាម្ចាស់ ហើយ **Foundry Agent Service នៅតែជាកន្លែងដែល
អ្នកដាក់ពង្រាយ កំណត់កំណែ និងហៅប្រើវា**.

> **ការមើលជាមុន.** មុខងារ hosted agent នៅលើចង្កោម AKS ផ្ទាល់ខ្លួនស្ថិតក្នុង **ការមើលជាមុនជាសាធារណៈ**. លក្ខខណ្ឌ
> [លក្ខខណ្ឌប្រើប្រាស់បន្ថែមសម្រាប់ Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ត្រូវអនុវត្ត មុខងារអាចផ្លាស់ប្តូរ ហើយគំរូផ្ទាល់របស់ Microsoft ត្រូវបានពិពណ៌នាថា *មិនមែនជា* គំរូ
> ដែលត្រៀមរួចរាល់សម្រាប់ប្រើក្នុងផលិតកម្មទេ។ វាក៏ត្រូវការការជាវ និងតំបន់ដែលបានបើកឱ្យប្រើ
> ការមើលជាមុនផងដែរ។ ថ្នាំង AKS ការដាក់ពង្រាយម៉ូដែល បញ្ជីឈ្មោះកុងតឺន័រ ឧបករណ៍ផ្ទុក និងទិន្នន័យតេឡេម៉ែត្រ សុទ្ធតែ
> **មានការគិតថ្លៃ Azure**.

> **អ្វីដែលបានផ្ទៀងផ្ទាត់ក្នុងឃ្លាំងកូដនេះ.** ឧបករណ៍ preflight, agent គំរូ,
> manifest និងតេស្តក្នុងមេរៀននេះ ត្រូវបានគ្របដណ្តប់ដោយការត្រួតពិនិត្យ CI ក្រៅបណ្តាញ ដោយមិនចាំបាច់មានគណនី Azure។
> រូបភាពកុងតឺន័រត្រូវបានបង្កើតក្នុងមូលដ្ឋាន៖ `/readiness` បានត្រឡប់ HTTP 200 ហើយការត្រួតពិនិត្យសុខភាព Docker
> បានជោគជ័យ។ លំហូរការងារដែលបង្ហោះលើ GitHub មិនទាន់បានដំណើរការនៅឡើយទេ។ ជំហាន
> រៀបចំធនធាន ដាក់ពង្រាយ និងផ្ទៀងផ្ទាត់ចង្កោម ធ្វើតាម Microsoft Learn និង
> គំរូផ្លូវការ ប៉ុន្តែវគ្គសិក្សានេះមិនទាន់ **បានដំណើរការជំហានទាំងនោះពីដើមដល់ចប់ទេ**: ព្រោះវាត្រូវការការជាវដែលបានបើកការមើលជាមុន
> និងថ្នាំង AKS ដែលមានការគិតថ្លៃ។ ជាពិសេស ការដាក់ពង្រាយ `gpt-5.1` ដោយប្រើ
> `FoundryChatClient` គឺជាជម្រើសរបស់វគ្គសិក្សានេះ ចំណែកឯគំរូផ្លូវការប្រើ `gpt-oss-120b`។ សូមពិនិត្យ
> [អត្ថបទអំពីភាពអាចប្រើបាននៃមុខងារ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ដើម្បីដឹងពីស្ថានភាពបច្ចុប្បន្ន មុនពេលអ្នករៀបផែនការដោយផ្អែកលើមុខងារនេះ។

## គោលបំណងនៃការសិក្សា

នៅចុងបញ្ចប់នៃមេរៀននេះ អ្នកនឹងអាច៖

- សម្រេចចិត្តថាពេលណាគួរបង្ហោះ agent នៅលើ **ចង្កោម AKS ផ្ទាល់ខ្លួន** ជាជាងប្រើការបង្ហោះដែលគ្រប់គ្រងដោយ Foundry។
- ពន្យល់ **ថានរណាគ្រប់គ្រងអ្វីខ្លះ** (Foundry អ្នក និង Azure) និងអត្តសញ្ញាណ **អ្វីខ្លះ** ដែលពាក់ព័ន្ធ។
- រាយបញ្ជី **ដែនកំណត់នៃការមើលជាមុន** ដែលប៉ះពាល់ដល់ការរចនារបស់អ្នក មុនពេលអ្នកចាប់ផ្តើមបង្កើត។
- **ពិនិត្យចង្កោម AKS** តាមតម្រូវការដែលបានចងក្រងជាឯកសារ ដោយប្រើឧបករណ៍ preflight ដែលអាចដំណើរការបាន។
- អាន `azure.yaml` ដែលភ្ជាប់គម្រោង Foundry ទៅនឹងចង្កោម ហើយដាក់ពង្រាយ **កុងតឺន័រ**
  ដែលបង្ហោះ agent។
- ដាក់ពង្រាយ ហៅប្រើ និងត្រួតពិនិត្យ agent ហើយដឹងថាផ្នែកណាខ្លះដែលអ្នកត្រូវត្រួតពិនិត្យដោយខ្លួនឯង។

---

## តម្រូវការជាមុន

1. បានបញ្ចប់ [មេរៀន ៤](../lesson-4-agentdeployment/README.md) (អ្នកដឹងរួចហើយថា hosted agent ជាអ្វី)
   ហើយបានអាន [មេរៀន ៥](../lesson-5-hosted-agents-production/README.md).
2. ការជាវ Azure និងតំបន់ **ដែលបានបើកសម្រាប់ការមើលជាមុន BYO AKS**. ដើម្បីអនុញ្ញាតឱ្យ Foundry បង្កើត
   អត្តសញ្ញាណគាំទ្រ និងការផ្តល់តួនាទីរបស់វា គណនីរបស់អ្នកត្រូវមានសិទ្ធិ **Owner**, ឬ
   **Contributor** បូកនឹង **Role Based Access Control Administrator**, លើការជាវ។
   អ្នកគ្រប់គ្រងអាចរៀបចំធនធានទាំងនេះជាមុនដោយដៃបាន សូមមើល
   [ការរៀបចំធនធានដោយដៃ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. កូតាសម្រាប់ការដាក់ពង្រាយ `gpt-5.1` Global Standard និងសម្រាប់ថ្នាំងក្នុងក្រុមថ្នាំង AKS របស់ agent។
4. ឧបករណ៍ក្នុងមូលដ្ឋាន៖ Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ឬថ្មីជាងនេះ**, Python 3.13,
   `kubectl` និង Azure `kubelogin`.
5. ផ្នែកបន្ថែមដែលការមើលជាមុននេះប្រើ៖

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

សម្រាប់ផ្នែកក្រៅបណ្តាញនៃមេរៀននេះ (ឧបករណ៍ preflight និងតេស្ត) អ្នកត្រូវការតែ
ភាពអាស្រ័យរបស់វគ្គសិក្សាពីថត root នៃឃ្លាំងកូដប៉ុណ្ណោះ (`python -m pip install -r requirements.txt`).

---

## ១. ហេតុអ្វីត្រូវបង្ហោះ agent នៅលើចង្កោម AKS ផ្ទាល់ខ្លួន?

សូមគិតថាវាជាការជ្រើសរើស **ទីតាំងដែលការគណនាដំណើរការ**. កូដ agent ពិធីការ Responses និង
របៀបដែលអ្នកហៅប្រើ agent នៅដដែល។ មានតែអ្នកកាន់កាប់ម៉ាស៊ីននៅពីក្រោមប៉ុណ្ណោះដែលផ្លាស់ប្តូរ។

| ជ្រើសរើស... | នៅពេល |
|---|---|
| **ការបង្ហោះដែលគ្រប់គ្រងដោយ Foundry** (មេរៀន ៤ និង ៥) | អ្នកចង់កាត់បន្ថយការងារប្រតិបត្តិការឱ្យបានតិចបំផុត។ Microsoft ដំណើរការហេដ្ឋារចនាសម្ព័ន្ធបង្ហោះ។ នេះជាជម្រើសលំនាំដើម និងមានមុខងារច្រើនបំផុត។ |
| **ចង្កោម AKS ផ្ទាល់ខ្លួនរបស់អ្នក** (មេរៀននេះ) | គោលការណ៍តម្រូវឱ្យបន្ទុកការងារដំណើរការនៅក្នុងព្រំដែន Kubernetes របស់អ្នក; អ្នកមានការគ្រប់គ្រង AKS បណ្តាញ ការត្រួតពិនិត្យ និងការរៀបចំសមត្ថភាពរួចហើយ; ឬអ្នកត្រូវការបណ្តាញ អត្តសញ្ញាណ ឧបករណ៍ផ្ទុក និងបញ្ជីឈ្មោះដែលគ្រប់គ្រងដោយអតិថិជនសម្រាប់ការគណនារបស់ agent។ |

ការទទួលខុសត្រូវត្រូវបាន **ចែករំលែក**:

| Microsoft គ្រប់គ្រង | អ្នកគ្រប់គ្រង |
|---|---|
| Foundry Agent Service និង API របស់វា | ចង្កោម AKS ក្រុមថ្នាំង កំណែ Kubernetes និងរូបភាពថ្នាំង |
| ការដាក់ពង្រាយ និងធ្វើបច្ចុប្បន្នភាពសមាសភាគ Foundry ដែលបានដំឡើងក្នុងចង្កោមរបស់អ្នក | បណ្តាញនិម្មិត DNS ផ្លូវ Firewall និង private endpoints |
| ការរៀបចំលំដាប់ការងាររបស់ agent និងការនាំផ្លូវការហៅប្រើដែលបានផ្ទៀងផ្ទាត់អត្តសញ្ញាណ | អត្តសញ្ញាណដែលគ្រប់គ្រង អ្នកផ្តល់តួនាទី ឧបករណ៍ផ្ទុក និង Azure Container Registry |
| សុខភាពសេវាកម្ម Foundry | កូដ agent រូបភាពកុងតឺន័រ សមត្ថភាពចង្កោម និងការត្រួតពិនិត្យផ្ទាល់ខ្លួនរបស់អ្នក |

> **ចំណុចសំខាន់:** BYO AKS ផ្ទេរ **ការងារប្រតិបត្តិការ** មកឱ្យអ្នក។ ប្រសិនបើគ្មាននរណាម្នាក់ក្នុងក្រុមអ្នកចង់ជួសជុលបច្ចុប្បន្នភាព
> រូបភាព និងកែទំហំក្រុមថ្នាំងទេ សូមបន្តប្រើការបង្ហោះដែលគ្រប់គ្រងដោយ Foundry។

---

## ២. របៀបដំណើរការ

Foundry នៅតែជា **ចំណុចចូលសេវាកម្ម**. Agent ដំណើរការជាបន្ទុកការងារ Kubernetes នៅក្នុង
ក្រុមថ្នាំងដាច់ដោយឡែកដែលមាន sandbox ក្នុងចង្កោមរបស់អ្នក។ សមាសភាគដែល Foundry ដំឡើង (ផ្នែកបន្ថែម AKS)
បម្លែងការដាក់ពង្រាយ agent ទៅជាធនធាន Kubernetes ហើយនាំផ្លូវសំណើទៅកាន់ពួកវា។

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

អត្តសញ្ញាណប្រាំប្រភេទបំបែកការទទួលខុសត្រូវពីគ្នា។ ការដឹងថាមួយណាជាអ្វី នឹងជួយសន្សំពេលវេលាជាច្រើនក្នុងការ
ដោះស្រាយកំហុស៖

| អត្តសញ្ញាណ | គោលបំណង |
|---|---|
| **អ្នក (ជាអ្នកគ្រប់គ្រង)** | បង្កើតការកំណត់រចនាសម្ព័ន្ធបង្ហោះ និងដាក់ពង្រាយ agent។ មិនត្រូវបានប្រើដោយ agent ដែលកំពុងដំណើរការទេ។ |
| **អត្តសញ្ញាណដែលគ្រប់គ្រងសម្រាប់ការបង្ហោះ** | Foundry ប្រើវាដើម្បីដំឡើង និងគ្រប់គ្រងសមាសភាគ Foundry ក្នុងចង្កោមរបស់អ្នក។ |
| **អត្តសញ្ញាណដែលគ្រប់គ្រងសម្រាប់បន្ទុកការងារ** | បន្ទុកការងាររបស់ agent ប្រើវាដើម្បីចូលប្រើឧបករណ៍ផ្ទុករូបថតស្ថានភាព session។ |
| **អត្តសញ្ញាណ kubelet របស់ AKS** | ផ្ទៀងផ្ទាត់អត្តសញ្ញាណរបស់ថ្នាំង នៅពេលវាទាញយករូបភាព agent របស់អ្នកពី Azure Container Registry។ កុងតឺន័រ agent មិនទាញយករូបភាពផ្ទាល់ខ្លួនទេ។ |
| **អត្តសញ្ញាណ instance របស់ agent** | អត្តសញ្ញាណរបស់ agent ដែលបានដាក់ពង្រាយ។ វាត្រូវការសិទ្ធិចូលប្រើ **ម៉ូដែលរបស់អ្នក**. |

Session របស់ agent ត្រូវបានផ្អាក និងបន្តឡើងវិញ ដោយរក្សាទុកថត home របស់ session នីមួយៗទៅក្នុង
គណនីឧបករណ៍ផ្ទុក **ដែលអ្នកជាម្ចាស់**. Microsoft គ្រប់គ្រងមាតិកានៅក្នុងនោះ ដែលអាចផ្លាស់ប្តូរ ឬត្រូវបានលុប
ដោយមិនជូនដំណឹង។ ចាត់ទុកវាជាស្ថានភាពរបស់វេទិកា មិនមែនជាកន្លែងសម្រាប់ទិន្នន័យផ្ទាល់ខ្លួនរបស់អ្នកទេ។

សូមអាន [អត្ថបទស្ថាបត្យកម្មពេញលេញ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
អំពីលំហូរបណ្តាញ TLS ខាងក្នុង និងការគ្រប់គ្រងវិញ្ញាបនបត្រ។

---

## ៣. ពិនិត្យដែនកំណត់មុនពេលអ្នកចាប់ផ្តើមបង្កើត

មុខងារ hosted agent ជាច្រើនដំណើរការដូចគ្នាលើជម្រើសបង្ហោះទាំងពីរ ប៉ុន្តែមិនមែនទាំងអស់ទេ។ រៀបផែនការ
ដោយគិតពីភាពខុសគ្នាទាំងនេះ (ស្ថានភាពគិតត្រឹមការមើលជាមុនខែធ្នូ ឆ្នាំ ២០២៦; សូមពិនិត្យម្តងទៀតជានិច្ចនៅក្នុង
[អត្ថបទអំពីភាពអាចប្រើបាននៃមុខងារ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**មិនគាំទ្រក្នុងការមើលជាមុន:**

- **ដាក់ពង្រាយពីកូដប្រភព.** មេរៀន ៤ ប្រើ `azure.yaml` ប្រើ `codeConfiguration`។ នៅលើ AKS អ្នក
  ត្រូវផ្តល់ **រូបភាពកុងតឺន័រ** ជំនួសវិញ ដែលជាមូលហេតុដែលមេរៀននេះមាន
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- ការបោះផ្សាយផ្ទាល់ទៅ Microsoft 365 Copilot និង Teams។
- ពាក្យបញ្ជាគណនាសម្រាប់ session និងច្រក session ដែលបើកឱ្យប្រើ។
- ការគ្រប់គ្រង Azure Policy សម្រាប់ចរាចរណ៍ចេញ រូបថតស្ថានភាពអង្គចងចាំនៅពេលចាប់ផ្ដើម និងកាតាឡុកជំនាញឯកជន។
- ឧបករណ៍ **Microsoft Copilot harness**. វាជាបរិស្ថានពេលដំណើរការសម្រាប់ prompt agents (សូមមើល
  [មេរៀន ៥](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ដូច្នេះវាមិនអនុវត្តនៅទីនេះទេ។

**មានឱ្យប្រើ ប៉ុន្តែមានភាពខុសគ្នា:**

- ចំនួន session ដែលដំណើរការរួមគ្នា អាស្រ័យលើ **សមត្ថភាពក្រុមថ្នាំងរបស់អ្នក**, មិនមែនលើដែនកំណត់ថេររបស់វេទិកាទេ។
- មានគោលការណ៍ចរាចរណ៍ចេញតាមបណ្តាញ លើកលែងតែ header ដែលពឹងផ្អែកលើ secret។
- Terraform អាចប្រើជា **ឯករាជ្យ** Terraform ប៉ុន្តែមិនអាចប្រើតាមរយៈ `azd`.
- បញ្ជីឈ្មោះភាគីទីបី (JFrog, Harbor) ដំណើរការតាមរយៈអ្នកផ្តល់ព័ត៌មានសម្ងាត់ Kubernetes ដែលអ្នក
  ដំឡើងលើថ្នាំង។

**បញ្ហាដែលគេស្គាល់:** នៅ Japan West, Poland Central, Switzerland West, UK West និង West Central US,
ចរាចរណ៍ពី Foundry ទៅកាន់ចង្កោមរបស់អ្នកប្រើ **បណ្តាញសាធារណៈ** ទោះបីប្រើបណ្តាញនិម្មិត
ផ្ទាល់ខ្លួនក៏ដោយ។

---

## ៤. ជំហានទី ១៖ ពិនិត្យចង្កោមរបស់អ្នក

ចង្កោមដែលស្ទើរតែត្រឹមត្រូវ អាចបរាជ័យយឺត និងចំណាយពេលដោះស្រាយយូរ។ ការមើលជាមុននេះតម្រូវឱ្យមានការកំណត់ជាក់លាក់ ដូច្នេះ
សូមពិនិត្យពួកវាជាមុន។ មេរៀននេះមាន [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)ជាមួយឧបករណ៍តូចមួយដែល
អានលទ្ធផលរបស់ `az aks show` ហើយរាយការណ៍តម្រូវការដែលបានចងក្រងជាឯកសារនីមួយៗជា **PASS**, **FAIL**
ឬ **WARN**.

| ផ្នែក | តម្រូវការ |
|---|---|
| ចង្កោម | AKS **Standard** (មិនមែន Automatic), Kubernetes **1.31 ឬថ្មីជាងនេះ**, អត្តសញ្ញាណដែលគ្រប់គ្រង (មិនមែន service principal) |
| បណ្តាញ | **Azure CNI Overlay** ឬ **Azure CNI Pod Subnet**, ដែលមាន **គោលការណ៍បណ្តាញ** បានបើក (kubenet និង Azure CNI Node Subnet បរាជ័យ) |
| អត្តសញ្ញាណ | **អ្នកចេញ OIDC** និង **Workload Identity** បានបើក |
| ក្រុមថ្នាំងរបស់ agent | ក្រុម **User** ដាច់ដោយឡែកលើ **Azure Linux** ដែលមាន **`KataVmIsolation`**, យ៉ាងហោចណាស់មួយថ្នាំង និងរូបភាពថ្នាំង `AKSAzureLinux-V3katagen2-202608.14.0` ឬថ្មីជាងនេះ ព្រមទាំងស្លាក `agents.ai.azure.com/sandbox-node=true` |
| ស្ថានភាព | ចង្កោម **និង** ក្រុមថ្នាំងរបស់ agent ទាំងពីររាយការណ៍ថា `Succeeded` |
| តំបន់ | ចង្កោមស្ថិតនៅក្នុង **តំបន់ដូចគ្នា** នឹងគណនី Foundry ក្នុងការជាវដូចគ្នា |

ដំណើរការវាលើចង្កោមរបស់អ្នក (ក្នុងរបៀបអានតែប៉ុណ្ណោះ វាហៅប្រើតែ `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

ឬដំណើរការវាលើលទ្ធផលដែលបានរក្សាទុក ដោយមិនចាំបាច់ចូលប្រើ Azure ទាល់តែសោះ៖

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

នេះជាឧទាហរណ៍នៃចង្កោមដែលមានកំហុសខ្លះៗ (នេះជាឧទាហរណ៍សិប្បនិម្មិត):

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

កូដចាកចេញគឺ `0` នៅពេលគ្មានអ្វីបរាជ័យ, `1` នៅពេលតម្រូវការមួយបរាជ័យ និង `2` នៅពេលចង្កោម
មិនអាចអានបាន ដូច្នេះអ្នកអាចប្រើវាក្នុង pipeline។ វាមិនបង្ហាញលេខសម្គាល់ការជាវ ឬធនធានឡើយ។

> **លទ្ធផលដែលឆ្លងតេស្តគឺចាំបាច់ ប៉ុន្តែមិនគ្រប់គ្រាន់ទេ.** ឧបករណ៍នេះមិនពិនិត្យបណ្តាញ និង
> ច្បាប់ Firewall សិទ្ធិ កូតា ឬការបើកប្រើការមើលជាមុនទេ។

មិនមានចង្កោមដែលត្រូវគ្នាមែនទេ? ឃ្លាំងកូដគំរូផ្លូវការ
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
មាន `provision_aks` ស្គ្រីបដែលបង្កើតចង្កោមមួយ (Azure CNI Overlay, OIDC, Workload Identity
និងក្រុមថ្នាំង sandbox Kata)។ ដំណើរការវាម្តងដោយមិនប្រើ `-Apply` ដើម្បីពិនិត្យផែនការជាមុន បន្ទាប់មកដំណើរការ
preflight លើលទ្ធផល។

---

## ៥. ជំហានទី ២៖ រៀបផែនការបណ្តាញ និងសិទ្ធិ

Foundry ត្រូវតែអាចចូលទៅកាន់ចង្កោមរបស់អ្នក ហើយ agent របស់អ្នកត្រូវតែអាចចូលទៅកាន់ភាពអាស្រ័យរបស់វា។ សូមពិនិត្យ
[ច្បាប់បណ្តាញ និង Firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**មុនពេល** អ្នករៀបចំធនធាន។ ចំណុចដែលសំខាន់ជាញឹកញាប់បំផុត៖

- **ចរាចរណ៍ចូល.** Foundry ចូលទៅកាន់ `foundry-router` សេវាកម្មក្នុងចង្កោម។ ប្រសិនបើប្រើបណ្តាញឯកជន
  អនុញ្ញាត TCP 443 ពី subnet ដែលបានប្រគល់សម្រាប់ Foundry (ដែលមានទំហំ `/27` ឬធំជាងនេះ
  ប្រគល់ឱ្យ `Microsoft.App/environments`) load balancer ខាងក្នុងរបស់វា។ ប្រសិនបើគណនី Foundry របស់អ្នក
  មិនប្រើការបញ្ចូលបណ្តាញនិម្មិតឯកជន (និងនៅក្នុងតំបន់ដែលមានបញ្ហាដែលគេស្គាល់ខាងក្រោម),
  Foundry ប្រើ load balancer **សាធារណៈ** ជំនួសវិញ៖ អនុញ្ញាត TCP 443 ទៅកាន់ IP របស់វាពី
  `AzureMachineLearning` service tag (`AzureCloud` នៅ East US 2 និង Sweden Central)ហើយកុំ
  ដាក់ប្រូកស៊ី ឬ Web Application Firewall ដែលបញ្ចប់ TLS នៅពីមុខវា។
- **ចរាចរណ៍ចេញ.** អនុញ្ញាត AKS extension, Microsoft Container Registry, Microsoft Entra ID,
  បញ្ជីឈ្មោះរបស់អ្នក ឧបករណ៍ផ្ទុករូបថតស្ថានភាព session ទិន្នន័យតេឡេម៉ែត្រ និង endpoint របស់ Foundry។ កុំអនុវត្ត
  ការត្រួតពិនិត្យ TLS លើ control plane របស់ AKS, Microsoft Container Registry ឬការចូល Entra។
- **ការរារាំង endpoint ទាំងនេះអាចធ្វើឱ្យការរៀបចំធនធាន ឬការធ្វើបច្ចុប្បន្នភាព extension អស់ពេល**, ដូច្នេះ
  ស្ថិតគាំង `azd provision` ជាញឹកញាប់ជាបញ្ហា Firewall។

---

## ៦. ជំហានទី ៣៖ អាន agent និង manifest

គំរូនេះត្រូវបានធ្វើឱ្យតូចដោយចេតនា ដើម្បីឱ្យ **ការបង្ហោះ** ជាខ្លឹមសារមេរៀន មិនមែន agent ទេ។

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** គឺជា agent Microsoft Agent Framework ធម្មតា ដែលបម្រើតាមរយៈ
`ResponsesHostServer`ដូចគ្នាបេះបិទនឹងមេរៀន ៤។ ការបន្ថែមតែមួយគត់គឺឧបករណ៍មួយ
`describe_runtime`ដែលរាយការណ៍ព័ត៌មានអំពីដំណើរការដែលកំពុងឆ្លើយតប ដូចជា (ឈ្មោះម៉ាស៊ីន កំណែ Python
និងថាតើមានអថេរសេវាកម្ម Kubernetes ឬអត់)។ សេចក្ដីណែនាំប្រាប់ម៉ូដែលឱ្យរាយការណ៍
តែអ្វីដែលឧបករណ៍ត្រឡប់មកវិញ ដូច្នេះ agent មិនដែល *អះអាង* ថាដំណើរការលើ AKS ដោយគ្មានភស្តុតាង។

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** បង្កើត image។ រូបភាពរបស់ hosted-agent ត្រូវស្តាប់
នៅលើច្រក **8088** និងឆ្លើយតប `/readiness`ដូចដែល Lesson 4 ធ្វើ។

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** គឺជាកន្លែងដែល BYO AKS លេចឡើង។ មានបីផ្នែកសំខាន់៖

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

- `agentHosting.clusterResourceId` ប្រាប់ `azd` ថាតើ cluster ណាដែលត្រូវភ្ជាប់គម្រោង Foundry ទៅ។
  បើគ្មានវា `azd` មិនបង្កើតការភ្ជាប់នោះទេ។ (ប្រសិនបើអ្នកបង្កើតធនធាន Foundry ក្នុង
  វិបផតថល Azure ហើយជ្រើស **Connected AKS cluster**, វិបផតថលនឹងបង្កើតការភ្ជាប់ ហើយអ្នក
  លុបប្លុកនេះចេញ។)
- `docker` ជាមួយ `remoteBuild: true` ដាក់ពង្រាយ **កុងតឺន័រ**. មិនមាន `codeConfiguration`,
  ទេ ព្រោះការដាក់ពង្រាយពីកូដប្រភពមិនត្រូវបានគាំទ្រនៅលើ AKS។
- ការដាក់ពង្រាយម៉ូដែលគឺ `gpt-5.1`ដែលជាស្តង់ដាររបស់វគ្គសិក្សា។ គំរូផ្លូវការរបស់ Microsoft ប្រើ
  `gpt-oss-120b` ហើយប្តូរបណ្ណាល័យ client សម្រាប់វា; គំរូនេះរក្សា
  `FoundryChatClient` ដូចគ្នានឹងផ្នែកផ្សេងទៀតនៃវគ្គសិក្សា។

> **ចំណាំ.** គណនី Foundry និង cluster AKS ត្រូវតែស្ថិតនៅក្នុង **តំបន់ដូចគ្នា** និង
> subscription ដូចគ្នា។ កំណត់ `AZURE_LOCATION` ទៅជាតំបន់របស់ cluster។

---

## 7. ជំហានទី 4៖ រៀបចំ និងដាក់ពង្រាយ

ដំណើរការពាក្យបញ្ជាទាំងនេះពី `lesson-8-hosted-agents-on-aks`។ វាបង្កើតធនធានដែលមានការគិតថ្លៃ។ ជំនួស
កន្លែងដាក់តម្លៃដោយតម្លៃផ្ទាល់ខ្លួនរបស់អ្នក ហើយ **កុំដាក់ពួកវាចូលក្នុង commit ជាដាច់ខាត**; `azd` រក្សាទុកតម្លៃបរិស្ថាននៅក្នុង
ថតដែល git មិនតាមដាន `.azure/` ។

**1. បើកការមើលជាមុននៅក្នុង shell ដែលដំណើរការ `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. បង្កើតបរិស្ថានមួយ ហើយភ្ជាប់វាទៅ cluster របស់អ្នក:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. រៀបចំ Foundry (គណនី គម្រោង ម៉ូដែល និងការភ្ជាប់ AKS)បន្ទាប់មកដាក់ពង្រាយ agent:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

បន្តនៅពេល JSON មាន `instance_identity.principal_id`។ នោះគឺជា **អត្តសញ្ញាណ
instance របស់ agent** ពីជំហានទី 2។

**4. ផ្តល់សិទ្ធិឱ្យ agent ចូលប្រើម៉ូដែល.** extension មិនផ្តល់តួនាទីនេះឱ្យអ្នកទេ។ ប្រើ
អត្តសញ្ញាណ **របស់ instance របស់ agent** principal មិនមែន hosting ឬ workload identity ទេ ហើយកំណត់ scope ទៅកាន់
គណនី Foundry ដែលផ្ទុកការដាក់ពង្រាយម៉ូដែល៖

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. ពិនិត្យភាពរួចរាល់ និងនិយាយជាមួយ agent:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

ចម្លើយទីពីរគួរតែមាន `ORCHID`ដែលបង្ហាញថា session របស់ Foundry បានរក្សាទុក
ការសន្ទនា។ `azd ai agent doctor` មិនសាកល្បងការហៅម៉ូដែលទេ ដូច្នេះការហៅ invoke គឺជាការសាកល្បងពិតប្រាកដ។
ការផ្តល់តួនាទីអាចចំណាយពេលពីរបីនាទីដើម្បីមានប្រសិទ្ធភាព។ ប្រសិនបើការហៅដំបូងបរាជ័យដោយមាន
កំហុសសិទ្ធិអនុញ្ញាត សូមរង់ចាំ ហើយសាកល្បងម្តងទៀត។

---

## 8. ជំហានទី 5៖ ផ្ទៀងផ្ទាត់ និងប្រតិបត្តិការ

ប្រើ **ពាក្យបញ្ជាសម្រាប់តែអានប៉ុណ្ណោះ** ដើម្បីមើលពីរបៀបដែល Foundry បានដាក់ agent របស់អ្នក។ Foundry គ្រប់គ្រង
ធនធានទាំងនេះ ដូច្នេះគ្រាន់តែមើល កុំកែប្រែវា។

ឧបករណ៍ Kubernetes ទាំងបី (`az aks get-credentials`, `kubelogin` និង `kubectl`) ត្រូវតែប្រើ
ដូចគ្នា **ឯកសារ kubeconfig**. មេរៀននេះប្រើឯកសារដាច់ដោយឡែក ដើម្បីកុំឱ្យពាក្យបញ្ជាអាចផ្លាស់ប្តូរ
បរិបទ cluster ផ្សេងទៀតរបស់អ្នក ហើយកំណត់ `KUBECONFIG` ដើម្បីឱ្យឧបករណ៍ទាំងអស់រកឃើញវា។ អថេរបរិស្ថាន
មានសុពលភាពតែក្នុង shell បច្ចុប្បន្នប៉ុណ្ណោះ ដូច្នេះដំណើរការពាក្យបញ្ជាទាំងអស់នេះក្នុង session តែមួយ។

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

នៅក្នុងបញ្ជី namespace សូមស្វែងរក `foundry-system` និង namespace របស់គម្រោងអ្នក។
`foundry-router` service គួរតែមាន IP របស់ load balancer (មិនមែន `<pending>`) ទេ ហើយ pod របស់វាគួរតែ
ស្ថិតក្នុងស្ថានភាព `Ready`។ `.azure/` ថតនេះត្រូវបាន git មិនតាមដាន ដូច្នេះ kubeconfig នឹងមិនចូលទៅក្នុង commit ឡើយ។

អានកំណត់ហេតុផ្ទាល់របស់ agent តាមរយៈ Foundry ដោយប្រើ session ID ដែលបានបង្ហាញដោយ `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

នៅលើ AKS ការត្រួតពិនិត្យមានពីរស្រទាប់។ Foundry កត់ត្រា **ដានការហៅនៅផ្នែកសេវាកម្ម** ទៅកាន់ធនធាន
Application Insights ដែលបានភ្ជាប់ទៅគម្រោងរបស់អ្នក។ **អ្នក** ទទួលខុសត្រូវលើសុខភាពរបស់ node,
Kubernetes បណ្តាញ registry និង storage ព្រមទាំង OpenTelemetry collector ណាមួយដែលអ្នកដំណើរការ។

**ការដោះស្រាយបញ្ហា**

| រោគសញ្ញា | អ្វីដែលត្រូវពិនិត្យ |
|---|---|
| `azd provision` ឬការដំឡើង extension អស់ពេល | ច្បាប់ចេញក្រៅសម្រាប់ extension AKS និង endpoint របស់ Microsoft Container Registry |
| `azd provision` បរាជ័យដោយសារកំហុសសិទ្ធិ | អ្នកត្រូវការ Owner ឬ Contributor បូកនឹង Role Based Access Control Administrator។ បើមិនដូច្នោះទេ សូមឱ្យអ្នកគ្រប់គ្រង [រៀបចំធនធានដោយដៃ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| ការហៅ invoke បរាជ័យដោយសារកំហុសសិទ្ធិប្រើម៉ូដែល | តួនាទីត្រូវកំណត់លើ **instance របស់ agent** principal ហើយ scope ត្រូវកំណត់ទៅលើ **គណនីដែលផ្ទុកម៉ូដែល**; រង់ចាំឱ្យការកំណត់មានប្រសិទ្ធភាព |
| មិនទាន់មាន `instance_identity.principal_id` នៅឡើយទេ | ការដាក់ពង្រាយមិនទាន់បញ្ចប់ទេ។ រង់ចាំ រួចដំណើរការឡើងវិញ `azd ai agent show --output json` និង `azd ai agent doctor` |
| Foundry មិនអាចទៅដល់ cluster បាន | `foundry-router` មាន IP របស់ load balancer ច្បាប់ចូលត្រូវគ្នានឹងវា ហើយតំបន់នោះមិនមានក្នុងបញ្ជីបញ្ហាដែលគេដឹងទេ |
| ការកំណត់ AKS មិនត្រូវបាន `azd` | ស្គាល់ដោយ `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` ទេ។ អ្នកបានកំណត់ **នៅក្នុង** shell នោះ ហើយ `microsoft.foundry` extension របស់អ្នកគាំទ្រ BYO AKS ((កំណត់សម្គាល់ក្នុងគំរូផ្លូវការថា bundle ស្តង់ដារអាចមិនទាន់រួមបញ្ចូលសមត្ថភាពមើលជាមុននេះទេ)) |
| `kubectl` បង្ហាញ cluster ខុស ឬស្នើឱ្យអ្នកចូលគណនី | `KUBECONFIG` ចង្អុលទៅឯកសាររបស់មេរៀន **ក្នុង shell នេះ**. ដំណើរការ `kubectl config current-context`បន្ទាប់មកដំណើរការ `kubelogin convert-kubeconfig -l azurecli` ម្តងទៀត |

សូមមើល
[មគ្គុទ្ទេសក៍ដោះស្រាយបញ្ហាផ្លូវការ](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
សម្រាប់ការវិនិច្ឆ័យស៊ីជម្រៅ។

សម្រាប់ច្រកវាយតម្លៃ pull request ការសាកល្បង smoke test និងការដំឡើងកំណែ agent ជាដំណាក់កាល សូមមើល
[មេរៀនទី 13៖ CI/CD សម្រាប់ Agents](../lesson-13-agent-cicd/README.md).

សម្រាប់ច្រកវាយតម្លៃ pull request ការសាកល្បង smoke test និងការដំឡើងកំណែ agent ជាដំណាក់កាល សូមមើល
[មេរៀនទី 13៖ CI/CD សម្រាប់ Agents](../lesson-13-agent-cicd/README.md).

---

## 9. សម្អាត

ថ្នាំង AKS, registry, storage និងការដាក់ពង្រាយម៉ូដែលនឹងបន្តមានការចំណាយ រហូតដល់អ្នកលុប
ពួកវា។ នៅពេលបញ្ចប់ សូមអនុវត្តតាមដំណើរការដែលអង្គការរបស់អ្នកបានអនុម័ត ឧទាហរណ៍ លុប
resource group ដែលផ្ទុកធនធាន Foundry៖

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

លុប cluster AKS ដាច់ដោយឡែក ប្រសិនបើអ្នកបានបង្កើតវាសម្រាប់មេរៀននេះ ហើយលុប
kubeconfig មូលដ្ឋាន ដើម្បីកុំឱ្យនៅសល់ព័ត៌មានសម្ងាត់ចូល cluster។ កុំលុបធនធានដែលមិនមែនជាកម្មសិទ្ធិរបស់អ្នក។

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## សាកល្បងផ្នែកដែលដំណើរការដោយគ្មានអ៊ីនធឺណិត

ពី root របស់ repository៖

```bash
python -m unittest -v tests.test_aks_hosting
```

តេស្តពិនិត្យលក្ខខណ្ឌតម្រូវមុនដំណើរការទាំងអស់ (និងថាលក្ខខណ្ឌនីមួយៗអាចបរាជ័យបាន)ទាំង Azure CLI និង
របៀបសរសេរលក្ខណៈសម្បត្តិ ARM REST ការធានាថារបាយការណ៍មិនបង្ហាញ resource ID និងលក្ខខណ្ឌថេររបស់ manifest
(ភ្ជាប់ AKS ដាក់ពង្រាយកុងតឺន័រ គ្មាន `codeConfiguration`)ទេ ហើយ agent ចាប់ផ្តើម និងឆ្លើយតប
`/readiness` ក្នុងដំណើរការតែមួយ។ CI ក៏ដំណើរការ `azd ai agent doctor --local-only` លើ manifest ផងដែរ។

---

## លំហាត់អនុវត្តផ្ទាល់

1. **ស្វែងរកកំហុស.** រក្សាទុកលទ្ធផលរបស់ `az aks show` សម្រាប់ cluster សាកល្បង ហើយដំណើរការ preflight។
   កែសម្រួលការត្រួតពិនិត្យដែលបរាជ័យនីមួយៗ ឬពន្យល់ថាហេតុអ្វីបានជាអ្នកមិនអាចផ្លាស់ប្តូរវានៅលើ cluster ដែលមានស្រាប់។
2. **ជ្រើសរើសទីតាំងដំណើរការ.** សម្រាប់ (ក) ការបង្ហាញ hackathon (ខ) ធនាគារដែលគោលការណ៍តម្រូវឱ្យការគណនាទាំងអស់ស្ថិតនៅក្នុង
   Kubernetes នៃ subscription ផ្ទាល់ខ្លួនរបស់ខ្លួន និង (គ) ក្រុមដែលគ្មានជំនាញ Kubernetes សូមសម្រេចថាតើគួរជ្រើសរើស
   hosting ដែលគ្រប់គ្រងដោយ Foundry ឬ cluster AKS ផ្ទាល់ខ្លួនរបស់អ្នក ហើយផ្តល់ហេតុផល។
3. **អាន manifest.** នៅក្នុង `azure.yaml`ស្វែងរកបន្ទាត់ដែលកំណត់ថា agent ដំណើរការនៅទីណា។ តើមានអ្វី
   កើតឡើងចំពោះ `azure.yaml` ដូចគ្នា ប្រសិនបើអ្នកលុបវា?
4. **ផ្គូផ្គងអត្តសញ្ញាណ.** សម្រាប់ជំហាននីមួយៗ (ការទាញយក image, snapshot session, ការហៅម៉ូដែល និងការដំឡើង
   extension របស់ Foundry)សូមបញ្ជាក់អត្តសញ្ញាណដែលអនុវត្តវា។
5. **បម្លែង agent របស់ Lesson 4.** តើអ្នកត្រូវផ្លាស់ប្តូរអ្វីខ្លះនៅក្នុង `azure.yaml` របស់ Lesson 4 ដើម្បីដាក់ពង្រាយ
   agent របស់វានៅលើ AKS ហើយតើអ្នកនឹងបាត់បង់មុខងារអ្វីខ្លះរបស់ Lesson 4?

---

## ធនធាន

- [Hosted agent នៅលើ cluster AKS ផ្ទាល់ខ្លួន (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [ការណែនាំរហ័ស៖ ដាក់ពង្រាយ hosted agent ទៅ AKS (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [លក្ខខណ្ឌតម្រូវជាមុន និងតម្រូវការ AKS (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [ស្ថាបត្យកម្ម និងធនធាន (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [ភាពអាចប្រើបាន និងដែនកំណត់នៃមុខងារ (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [កំណត់រចនាសម្ព័ន្ធបណ្តាញ និងច្បាប់ firewall សម្រាប់ BYO-AKS (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [រៀបចំធនធានដោយដៃសម្រាប់ hosted agents នៅលើ cluster AKS ផ្ទាល់ខ្លួន](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [ដោះស្រាយបញ្ហា hosted agents នៅលើ cluster AKS ផ្ទាល់ខ្លួន](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [គំរូផ្លូវការ៖ foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hosted agents នៅក្នុង Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [ឯកសារ Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->