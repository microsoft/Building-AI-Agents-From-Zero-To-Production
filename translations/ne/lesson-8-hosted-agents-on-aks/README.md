# पाठ ८: आफ्नै AKS क्लस्टरमा होस्ट गरिएका एजेन्टहरू (पूर्वावलोकन)

मा [पाठ ४](../lesson-4-agentdeployment/README.md) तपाईंले होस्ट गरिएको एजेन्ट डिप्लोय गर्नुभयो र Microsoft
Foundry ले त्यसलाई तपाईंका लागि चलायो। [पाठ ५](../lesson-5-hosted-agents-production/README.md) मा तपाईंले
यसलाई कसरी व्यवस्थापन गर्ने भनेर सिक्नुभयो। धेरै टोलीहरूका लागि यहीँ रोकिनु उपयुक्त हुन्छ।

केही संस्थाहरूको अर्को आवश्यकता हुन्छ: **एजेन्टका कार्यभारहरू तिनले पहिल्यै सञ्चालन गरिरहेको
Kubernetes सीमाभित्रै चल्नुपर्छ**, आफ्नै नेटवर्किङ, नीतिहरू, अनुगमन र
क्षमता योजनासहित। Foundry को **आफ्नै AKS क्लस्टरमा होस्ट गरिएको एजेन्ट** सुविधा, जसलाई
**आफ्नो AKS ल्याउनुहोस् (BYO AKS)**, भनिन्छ, त्यही अवस्थाका लागि बनाइएको हो। तपाईंको एजेन्ट तपाईंको स्वामित्वको Azure
Kubernetes Service (AKS) क्लस्टरमा चल्छ र **Foundry Agent Service नै त्यो ठाउँ रहन्छ जहाँबाट
तपाईं यसलाई डिप्लोय, संस्करण व्यवस्थापन र आह्वान गर्नुहुन्छ**.

> **पूर्वावलोकन.** आफ्नै AKS क्लस्टरमा होस्ट गरिएको एजेन्ट **सार्वजनिक पूर्वावलोकनमा**. छ।
> [Microsoft Azure पूर्वावलोकनका लागि पूरक प्रयोग सर्तहरू](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> लागू हुन्छन्, सुविधा-सङ्ग्रह परिवर्तन हुन सक्छ, र Microsoft को आफ्नै नमुनालाई *होइन* भनी
> उत्पादनका लागि तयार टेम्प्लेट। यसका लागि पूर्वावलोकनका लागि सक्षम पारिएको सदस्यता र क्षेत्र पनि चाहिन्छ। AKS नोडहरू, मोडेल डिप्लोयमेन्ट, कन्टेनर रजिस्ट्री, भण्डारण र टेलिमेट्री सबैमा
> Azure शुल्क लाग्छ
> **।**.

> **यस रिपोजिटरीमा प्रमाणित गरिएको कुरा.** यस पाठका पूर्वजाँच उपकरण, नमुना एजेन्ट,
> म्यानिफेस्ट र परीक्षणहरू Azure खाता नचाहिने अफलाइन CI जाँचहरूद्वारा समेटिएका छन्।
> कन्टेनर इमेज स्थानीय रूपमा बनाइएको थियो: `/readiness` ले HTTP 200 फर्कायो र Docker को स्वास्थ्य
> जाँच सफल भयो। GitHub-होस्ट गरिएको वर्कफ्लो अझै चलेको छैन।
> प्रोभिजनिङ, डिप्लोयमेन्ट र क्लस्टर प्रमाणीकरणका चरणहरू Microsoft Learn र
> आधिकारिक नमुनाअनुसार छन्, तर यो पाठले तिनलाई **सुरुदेखि अन्त्यसम्म चलाएको छैन**: किनभने तिनका लागि पूर्वावलोकन-सक्षम
> सदस्यता र शुल्क लाग्ने AKS नोडहरू चाहिन्छ। विशेष गरी, `gpt-5.1` मार्फतको डिप्लोयमेन्ट
> `FoundryChatClient` यस पाठले रोजेको तरिका हो; आधिकारिक नमुनाले `gpt-oss-120b`प्रयोग गर्छ। सुविधा वरिपरि योजना बनाउनुअघि हालको अवस्था जाँच्न
> [सुविधा उपलब्धताको लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> हेर्नुहोस्।

## सिकाइका उद्देश्यहरू

यो पाठको अन्त्यसम्ममा तपाईं सक्षम हुनुहुनेछ:

- एजेन्टलाई **आफ्नै AKS क्लस्टरमा** होस्ट गर्ने वा Foundry-व्यवस्थापित होस्टिङ प्रयोग गर्ने निर्णय गर्न।
- बुझाउन **कसले के सञ्चालन गर्छ** (Foundry, तपाईं र Azure ले) र कुन **पहिचानहरू** संलग्न छन्।
- पूर्वावलोकनका **सीमितताहरू** सूचीबद्ध गर्न, जसले निर्माण गर्नुअघि तपाईंको डिजाइनलाई असर गर्छन्।
- **AKS क्लस्टरलाई** चलाउन मिल्ने पूर्वजाँच उपकरणमार्फत दस्तावेजीकृत आवश्यकतासँग जाँच्न।
- पढ्न `azure.yaml` जसले Foundry परियोजनालाई क्लस्टरसँग जोड्छ र **कन्टेनर**
  होस्ट गरिएको एजेन्ट डिप्लोय गर्छ।
- एजेन्ट डिप्लोय, आह्वान र अनुगमन गर्न, र कुन भागहरू तपाईंले आफैँ अनुगमन गर्नुपर्छ भनेर जान्न।

---

## पूर्वापेक्षाहरू

1. पूरा गरेको [पाठ ४](../lesson-4-agentdeployment/README.md) (पछि तपाईंलाई होस्ट गरिएको एजेन्ट के हो भन्ने थाहा छ)
   र [पाठ ५](../lesson-5-hosted-agents-production/README.md).
2. BYO AKS पूर्वावलोकनका लागि सक्षम पारिएको Azure सदस्यता र क्षेत्र **चाहिन्छ**. Foundry लाई आफ्ना
   सहायक पहिचान र भूमिका असाइनमेन्टहरू सिर्जना गर्न दिन, तपाईंको खातामा सदस्यतामा **Owner**, वा
   **Contributor** सँगै **Role Based Access Control Administrator**, भूमिका आवश्यक पर्छ।
   प्रशासकले यी स्रोतहरू पहिले नै उपलब्ध गराउन सक्छन्; हेर्नुहोस्
   [स्रोतहरू म्यानुअल रूपमा तयार गर्ने](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Global Standard डिप्लोयमेन्ट र AKS एजेन्ट नोड पूलका लागि कोटा। `gpt-5.1` चाहिन्छ।
4. स्थानीय उपकरणहरू: Azure CLI, **Azure Developer CLI (`azd`) १.२७.१ वा सोभन्दा पछिल्लो संस्करण**, Python 3.13,
   `kubectl` र Azure `kubelogin`.
5. पूर्वावलोकनले प्रयोग गर्ने एक्स्टेन्सनहरू:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

यस पाठका अफलाइन भागहरूका लागि (पूर्वजाँच उपकरण र परीक्षणहरू) तपाईंलाई रिपोजिटरीको मूल डाइरेक्टरीबाट पाठका
निर्भरताहरू मात्र चाहिन्छ (`python -m pip install -r requirements.txt`).

---

## १. आफ्नै AKS क्लस्टरमा एजेन्टहरू किन होस्ट गर्ने?

यसलाई छनोट गर्ने रूपमा सोच्नुहोस् **कम्प्युट कहाँ रहन्छ भन्ने**. एजेन्ट कोड, Responses प्रोटोकल र
एजेन्टलाई कल गर्ने तरिका उस्तै रहन्छ। तलका मेसिनहरूको स्वामित्व मात्र परिवर्तन हुन्छ।

| छनोट गर्नुहोस्... | कहिले |
|---|---|
| **Foundry-व्यवस्थापित होस्टिङ** (पाठ ४ र ५) | तपाईंलाई न्यूनतम सञ्चालन कार्य चाहिन्छ। Microsoft ले होस्टिङ पूर्वाधार चलाउँछ। यो पूर्वनिर्धारित विकल्प हो र यसमा सबैभन्दा धेरै सुविधाहरू छन्। |
| **तपाईंको आफ्नै AKS क्लस्टर** (यो पाठ) | नीतिले कार्यभारहरू तपाईंको Kubernetes सीमाभित्र चल्नुपर्ने माग गर्छ; तपाईंसँग पहिल्यै AKS शासन, नेटवर्किङ, अनुगमन र क्षमता व्यवस्थापनका अभ्यासहरू छन्; वा एजेन्ट कम्प्युटका लागि ग्राहकद्वारा व्यवस्थापन गरिने नेटवर्किङ, पहिचान, भण्डारण र रजिस्ट्री चाहिन्छ। |

जिम्मेवारी **साझा हुन्छ**:

| Microsoft ले व्यवस्थापन गर्छ | तपाईंले व्यवस्थापन गर्नुहुन्छ |
|---|---|
| Foundry Agent Service र यसका API हरू | AKS क्लस्टर, नोड पूलहरू, Kubernetes संस्करणहरू र नोड इमेजहरू |
| तपाईंको क्लस्टरमा इन्स्टल गरिएका Foundry कम्पोनेन्टहरू डिप्लोय र अद्यावधिक गर्ने | भर्चुअल नेटवर्कहरू, DNS, रुटहरू, फायरवालहरू र निजी एन्डपोइन्टहरू |
| एजेन्ट संयोजन र प्रमाणीकरण गरिएको आह्वान राउटिङ | व्यवस्थापित पहिचानहरू, भूमिका असाइनमेन्टहरू, भण्डारण र Azure Container Registry |
| Foundry सेवाको स्वास्थ्य | एजेन्ट कोड, कन्टेनर इमेजहरू, क्लस्टर क्षमता र तपाईंको आफ्नै अनुगमन |

> **मुख्य कुरा:** BYO AKS ले **सञ्चालन** तपाईंतिर सार्छ। यदि तपाईंको टोलीमा नोड
> इमेजहरू प्याच गर्ने र नोड पूलहरूको आकार मिलाउने चाहना कसैलाई छैन भने, Foundry-व्यवस्थापित होस्टिङमै रहनुहोस्।

---

## २. यसले कसरी काम गर्छ

Foundry नै **सेवाको प्रवेश बिन्दु रहन्छ**. एजेन्ट तपाईंको क्लस्टरको
समर्पित, स्यान्डबक्स गरिएको नोड पूलमा Kubernetes कार्यभारका रूपमा चल्छ। Foundry ले इन्स्टल गर्ने कम्पोनेन्टहरू (AKS एक्स्टेन्सन)
ले एजेन्ट डिप्लोयमेन्टहरूलाई Kubernetes स्रोतहरूमा रूपान्तरण गर्छ र तिनमा अनुरोधहरू रुट गर्छ।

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

पाँचवटा पहिचानले जिम्मेवारीहरू छुट्याउँछन्। कुन कुन हो भनेर जान्दा
डिबग गर्न लाग्ने घण्टौँ बच्न सक्छ:

| पहिचान | प्रयोजन |
|---|---|
| **तपाईं (सञ्चालक)** | होस्टिङ कन्फिगरेसन सिर्जना गर्छ र एजेन्टहरू डिप्लोय गर्छ। चलिरहेको एजेन्टले यसको प्रयोग गर्दैन। |
| **होस्टिङ व्यवस्थापित पहिचान** | Foundry ले यसलाई तपाईंको क्लस्टरमा Foundry कम्पोनेन्टहरू इन्स्टल र व्यवस्थापन गर्न प्रयोग गर्छ। |
| **कार्यभार व्यवस्थापित पहिचान** | एजेन्ट कार्यभारहरूले सत्र स्न्यापसट भण्डारणमा पहुँच गर्न प्रयोग गर्छन्। |
| **AKS kubelet पहिचान** | एजेन्ट इमेजलाई Azure Container Registry बाट तान्दा नोडको प्रमाणीकरण गर्छ। एजेन्ट कन्टेनरले आफ्नै इमेज तान्दैन। |
| **एजेन्ट इन्स्टेन्स पहिचान** | डिप्लोय गरिएको एजेन्टको आफ्नै पहिचान। यसलाई तपाईंको **मोडेलमा**. |

पहुँच चाहिन्छ। एजेन्टका सत्रहरूलाई प्रत्येक सत्रको होम डाइरेक्टरीलाई
भण्डारण खातामा **अभिलेख गरेर निलम्बन र पुनःसुरु गरिन्छ, जुन तपाईंको स्वामित्वमा हुन्छ।**. Microsoft ले यसको सामग्री व्यवस्थापन गर्छ, जुन परिवर्तन वा मेटिन सक्छ
कुनै सूचना नदिई। यसलाई प्लेटफर्मको अवस्था मान्नुहोस्, आफ्नै डाटा राख्ने ठाउँ होइन।

पूरा [आर्किटेक्चर लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
हेर्नुहोस्; त्यहाँ नेटवर्क प्रवाह, आन्तरिक TLS र प्रमाणपत्र व्यवस्थापनबारे छ।

---

## ३. निर्माण गर्नुअघि सीमितताहरू जाँच्नुहोस्

होस्ट गरिएको एजेन्टका धेरै सुविधाहरू दुवै होस्टिङ विकल्पमा उस्तै काम गर्छन्, तर सबै होइनन्। यी
भिन्नताहरूलाई ध्यानमा राखेर योजना बनाउनुहोस् (डिसेम्बर २०२६ को पूर्वावलोकनअनुसारको अवस्था; सधैँ
[सुविधा उपलब्धताको लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**फेरि जाँच्नुहोस्। पूर्वावलोकनमा समर्थित छैन:**

- **स्रोत कोडबाट डिप्लोय गर्ने.** पाठ ४ को `azure.yaml` ले `codeConfiguration`प्रयोग गर्छ। AKS मा तपाईंले
  आफैँ **कन्टेनर इमेज** उपलब्ध गराउनुपर्छ; त्यसैले यो पाठमा छुट्टै
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot र Teams मा सिधै प्रकाशन गर्ने सुविधा।
- सत्र कम्प्युट आदेशहरू र खुला सत्र पोर्टहरू।
- निकासका लागि Azure Policy शासन, स्टार्टअप मेमोरी स्न्यापसट र निजी स्किल क्याटलग।
- यो **Microsoft Copilot हर्नेस**. प्रम्प्ट एजेन्टका लागि रनटाइम हो (हेर्नुहोस्
  [पाठ ५](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  त्यसैले यहाँ लागू हुँदैन।

**उपलब्ध, तर केही भिन्नतासहित:**

- एकैसाथ चल्ने सत्रहरू निर्भर हुन्छन् **तपाईंको नोड-पूल क्षमतामा**, प्लेटफर्मको निश्चित सीमामा होइन।
- नेटवर्क निकास नीति उपलब्ध छ, तर गोप्य मानमा आधारित हेडरहरूका लागि होइन।
- Terraform निम्न रूपमा चल्छ **स्वतन्त्र** Terraform, तर `azd`.
- मार्फत होइन। तेस्रो-पक्ष रजिस्ट्रीहरू (JFrog, Harbor) Kubernetes क्रेडेन्सियल प्रोभाइडरमार्फत काम गर्छन्, जुन तपाईंले
  नोडहरूमा इन्स्टल गर्नुपर्छ।

**ज्ञात समस्या:** Japan West, Poland Central, Switzerland West, UK West र West Central US मा,
Foundry बाट तपाईंको क्लस्टरतर्फको ट्राफिकले **सार्वजनिक** नेटवर्क प्रयोग गर्छ, आफूले बनाएको भर्चुअल
नेटवर्क भए पनि।

---

## ४. चरण १: आफ्नो क्लस्टर जाँच्नुहोस्

लगभग सही भएको क्लस्टरमा समस्या ढिलो र विस्तारै देखिन्छ। पूर्वावलोकनका लागि खास सेटिङहरू चाहिने भएकाले,
पहिले तिनलाई जाँच्नुहोस्। यस पाठमा [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)समावेश छ, एउटा सानो उपकरण जसले
को आउटपुट पढ्छ `az aks show` र दस्तावेजीकृत प्रत्येक आवश्यकतालाई यीमध्ये एउटाका रूपमा देखाउँछ: **PASS**, **FAIL**
वा **WARN**.

| क्षेत्र | आवश्यकता |
|---|---|
| क्लस्टर | AKS **Standard** (Automatic होइन), Kubernetes **१.३१ वा पछिल्लो संस्करण**, व्यवस्थापित पहिचान (सेवा प्रिन्सिपल होइन) |
| नेटवर्किङ | **Azure CNI Overlay** वा **Azure CNI Pod Subnet**, सहित **नेटवर्क नीति** सक्षम गरिएको (kubenet र Azure CNI Node Subnet असफल हुन्छन्) |
| पहिचान | **OIDC issuer** र **Workload Identity** सक्षम गरिएको |
| एजेन्ट पूल | समर्पित **User** पूल, **Azure Linux** मा चल्ने, र **`KataVmIsolation`**, कम्तीमा एउटा नोड, नोड इमेज `AKSAzureLinux-V3katagen2-202608.14.0` वा पछिल्लो संस्करण, र लेबल `agents.ai.azure.com/sandbox-node=true` |
| अवस्था | क्लस्टर **र** एजेन्ट पूल दुवैले यो अवस्था देखाउँछन् `Succeeded` |
| क्षेत्र | क्लस्टर **उही क्षेत्रमा** र उही सदस्यताभित्र Foundry खातासँग छ |

आफ्नो क्लस्टरमा चलाउनुहोस् (यो पढ्ने-मात्र हो, यसले केवल `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

वा Azure मा पहुँच नगरी सुरक्षित गरिएको आउटपुटमा चलाउनुहोस्:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

यहाँ केही गल्ती भएको क्लस्टर कस्तो देखिन्छ भन्ने उदाहरण छ (यो कृत्रिम उदाहरण हो):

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

एक्जिट कोड `0` केही पनि असफल नभएमा `1` आवश्यकता असफल भएमा `2` र क्लस्टर
पढ्न नसकिएमा फर्काइन्छ, त्यसैले तपाईं यसलाई पाइपलाइनमा प्रयोग गर्न सक्नुहुन्छ। यसले सदस्यता वा स्रोत ID कहिल्यै देखाउँदैन।

> **जाँच सफल हुनु आवश्यक छ, पर्याप्त भने होइन.** यो उपकरणले नेटवर्किङ र
> फायरवालका नियमहरू, अनुमतिहरू, कोटा वा पूर्वावलोकन सक्षम पारिएको छ कि छैन भन्ने जाँच गर्दैन।

मिल्दो क्लस्टर छैन? आधिकारिक नमुना रिपोजिटरी
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
मा `provision_aks` क्लस्टर सिर्जना गर्ने एउटा (Azure CNI Overlay, OIDC, Workload Identity
र Kata स्यान्डबक्स पूलसहितको)समावेश छ। पहिले योजना समीक्षा गर्न यसलाई `-Apply` बिना एकपटक चलाउनुहोस्, त्यसपछि
नतिजामा पूर्वजाँच चलाउनुहोस्।

---

## ५. चरण २: नेटवर्किङ र अनुमतिहरूको योजना बनाउनुहोस्

Foundry ले तपाईंको क्लस्टरमा पहुँच गर्नुपर्छ र तपाईंका एजेन्टहरूले आफ्ना निर्भरताहरूमा पहुँच गर्नुपर्छ।
[नेटवर्क र फायरवालका नियमहरू](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**मार्फत जानुहोस्** स्रोतहरू उपलब्ध गराउनुअघि। प्रायः महत्त्वपूर्ण हुने बुँदाहरू:

- **आगमन.** Foundry ले क्लस्टरभित्रको `foundry-router` सेवामा पहुँच गर्छ। निजी
  नेटवर्किङमा, Foundry को तोकिएको सबनेटबाट TCP 443 अनुमति दिनुहोस् (— `/27` वा त्योभन्दा ठूलो सबनेटलाई
  सुम्पिएको `Microsoft.App/environments`) आन्तरिक लोड ब्यालेन्सरमा। यदि तपाईंको Foundry
  खाताले निजी भर्चुअल नेटवर्क इन्जेक्सन प्रयोग गर्दैन (र तलका ज्ञात-समस्या भएका क्षेत्रहरूमा छ भने,),
  Foundry ले **सार्वजनिक** लोड ब्यालेन्सर प्रयोग गर्छ; त्यसको IP मा TCP 443 लाई
  `AzureMachineLearning` सेवा ट्याग (`AzureCloud` मार्फत East US 2 र Sweden Central मा अनुमति दिनुहोस्), र त्यसको अगाडि TLS समाप्त गर्ने प्रोक्सी वा वेब एप्लिकेसन फायरवाल
  नराख्नुहोस्।
- **बहिर्गमन.** AKS एक्स्टेन्सन, Microsoft Container Registry, Microsoft Entra ID,
  तपाईंको रजिस्ट्री, सत्र स्न्यापसट भण्डारण, टेलिमेट्री र Foundry एन्डपोइन्टहरूलाई अनुमति दिनुहोस्।
  AKS कन्ट्रोल प्लेन, Microsoft Container Registry वा Entra साइन-इनमा TLS निरीक्षण नगर्नुहोस्।
- **यी एन्डपोइन्टहरू रोक्दा प्रोभिजनिङ वा एक्स्टेन्सन अद्यावधिकको समयसीमा समाप्त हुन सक्छ**, त्यसैले
  अड्किएको `azd provision` अक्सर फायरवालको समस्या हुन्छ।

---

## ६. चरण ३: एजेन्ट र म्यानिफेस्ट पढ्नुहोस्

नमुना जानाजानी सानो राखिएको छ, ताकि **होस्टिङ** नै पाठको विषय होस्, एजेन्ट होइन।

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** एउटा सामान्य Microsoft Agent Framework एजेन्ट हो, जसलाई
`ResponsesHostServer`मार्फत सेवा दिइन्छ, ठ्याक्कै पाठ ४ जस्तै। थपिएको एक मात्र कुरा एउटा उपकरण हो,
`describe_runtime`जसले (होस्ट नाम, Python संस्करण
र Kubernetes सेवा चरहरू उपलब्ध छन् कि छैनन् भन्ने)प्रक्रियाबारे तथ्यहरू बताउँछ। निर्देशनहरूले मोडेललाई रिपोर्ट गर्न भन्छन्
औजारले फर्काएको कुरा मात्र, त्यसैले एजेन्टले कहिल्यै *दाबी गर्छ* प्रमाणबिना AKS मा चल्ने।

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** इमेज बनाउँछ। होस्टेड-एजेन्ट इमेजले सुन्नुपर्ने
पोर्ट **8088** मा र जवाफ दिनुपर्छ `/readiness`जस्तै Lesson 4 को इमेजले गर्छ।

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** BYO AKS देखिने ठाउँ हो। तीनवटा कुरा महत्त्वपूर्ण छन्:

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

- `agentHosting.clusterResourceId` ले `azd` Foundry परियोजनालाई कुन क्लस्टरमा जडान गर्ने भनेर बताउँछ।
  यो नभए `azd` ले त्यो जडान सिर्जना गर्दैन। (यदि तपाईंले Foundry स्रोत
  Azure पोर्टलमा सिर्जना गरेर **Connected AKS cluster**, छान्नुभयो भने, पोर्टलले जडान गर्छ र तपाईंले
  यो खण्ड हटाउनुहोस्।)
- `docker` को साथ `remoteBuild: true` ले एउटा **कन्टेनर**. हुँदैन। `codeConfiguration`,
  किनभने AKS मा स्रोतबाट डिप्लोय गर्ने सुविधा समर्थित छैन।
- मोडेल डिप्लोयमेन्ट `gpt-5.1`हो, पाठ्यक्रमको मानक। आधिकारिक Microsoft नमुनाले
  `gpt-oss-120b` प्रयोग गर्छ र त्यसका लागि क्लाइन्ट लाइब्रेरीहरू बदल्छ; यो नमुनाले बाँकी पाठ्यक्रममा जस्तै
  `FoundryChatClient` नै प्रयोग गर्छ।

> **ध्यान दिनुहोस्.** Foundry खाता र AKS क्लस्टर **एउटै क्षेत्र** र एउटै
> सदस्यतामा हुनुपर्छ। `AZURE_LOCATION` लाई क्लस्टरको क्षेत्रमा सेट गर्नुहोस्।

---

## ७. चरण ४: प्रावधान गर्नुहोस् र डिप्लोय गर्नुहोस्

यी आदेशहरू `lesson-8-hosted-agents-on-aks`बाट चलाउनुहोस्। यिनले शुल्क लाग्ने स्रोतहरू सिर्जना गर्छन्।
प्लेसहोल्डरहरूलाई आफ्नै मानले बदल्नुहोस् र **तिनलाई कहिल्यै कमिट नगर्नुहोस्**; `azd` ले वातावरणका मानहरू
Git ले बेवास्ता गर्ने `.azure/` फोल्डरमा राख्छ।

**१. चलिरहेको शेलमा पूर्वावलोकन सुविधा सक्षम गर्नुहोस् `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**२. वातावरण सिर्जना गरेर त्यसलाई आफ्नो क्लस्टरतर्फ निर्देशित गर्नुहोस्:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**३. Foundry को प्रावधान गर्नुहोस् (खाता, परियोजना, मोडेल र AKS जडान)गर्नुहोस्, त्यसपछि एजेन्ट डिप्लोय गर्नुहोस्:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON मा `instance_identity.principal_id`भएको देखिएपछि जारी राख्नुहोस्। यो **एजेन्ट इन्स्ट्यान्सको
पहिचान हो** चरण २ बाट।

**४. एजेन्टलाई मोडेलमा पहुँच दिनुहोस्.** एक्सटेन्सनले तपाईंका लागि यो भूमिका तोक्दैन। प्रयोग गर्नुहोस्
को **एजेन्ट इन्स्ट्यान्सको** प्रिन्सिपल, होस्टिङ वा वर्कलोड पहिचान होइन, र यसको दायरा मोडेल डिप्लोयमेन्ट होस्ट गर्ने
Foundry खातासम्म सीमित गर्नुहोस्:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**५. तयारी जाँच्नुहोस् र एजेन्टसँग कुरा गर्नुहोस्:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

दोस्रो जवाफमा `ORCHID`हुनुपर्छ, जसले Foundry सत्रले
कुराकानी कायम राखेको देखाउँछ। `azd ai agent doctor` ले मोडेल कलहरूको परीक्षण गर्दैन, त्यसैले invoke नै वास्तविक परीक्षण हो।
भूमिका तोकेपछि लागू हुन केही मिनेट लाग्न सक्छ; पहिलो कलमा
प्राधिकरण त्रुटि आएमा केही बेर पर्खेर फेरि प्रयास गर्नुहोस्।

---

## ८. चरण ५: प्रमाणीकरण र सञ्चालन

प्रयोग गर्नुहोस् **पढ्ने-मात्र** आदेशहरू प्रयोग गरी Foundry ले तपाईंको एजेन्ट कसरी राखेको छ हेर्नुहोस्। यी
स्रोतहरू Foundry ले व्यवस्थापन गर्छ, त्यसैले हेर्नुहोस् तर परिवर्तन नगर्नुहोस्।

तीनवटा Kubernetes औजार (`az aks get-credentials`, `kubelogin` र `kubectl`) सबैले एउटै
लाई प्रयोग गर्नुपर्छ **kubeconfig फाइल**. यो पाठले समर्पित फाइल प्रयोग गर्छ, ताकि आदेशहरूले तपाईंको
अन्य क्लस्टर कन्टेक्स्टहरू परिवर्तन गर्न नसकून्, र सेट गर्छ `KUBECONFIG` ताकि प्रत्येक औजारले यसलाई भेट्टाओस्। वातावरणीय चल
हालको शेलसम्म मात्र कायम रहन्छ, त्यसैले यी सबै आदेश एउटै सत्रमा चलाउनुहोस्।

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

नेमस्पेस सूचीमा `foundry-system` र तपाईंको परियोजनाको नेमस्पेस खोज्नुहोस्।
`foundry-router` सेवामा लोड ब्यालेन्सर IP हुनुपर्छ (होइन `<pending>`) र त्यसको पोड
हुनुपर्छ `Ready`. `.azure/` फोल्डरलाई Git ले बेवास्ता गर्छ, त्यसैले kubeconfig कमिटमा पर्दैन।

ले छापेको सत्र ID प्रयोग गरी Foundry मार्फत एजेन्टका आफ्नै लगहरू पढ्नुहोस् `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS मा अवलोकनीयताका दुई तह हुन्छन्। Foundry ले अभिलेख गर्छ **सेवा-पक्षका invoke ट्रेसहरू** लाई
तपाईंको परियोजनासँग जोडिएको Application Insights स्रोतमा। **तपाईं** नोड,
Kubernetes, नेटवर्क, रजिस्ट्री र भण्डारणको स्वास्थ्यका साथै तपाईंले चलाउने कुनै पनि OpenTelemetry सङ्कलकका लागि जिम्मेवार हुनुहुन्छ।

**समस्या निवारण**

| लक्षण | जाँच |
|---|---|
| `azd provision` वा एक्सटेन्सन स्थापना गर्दा समयसीमा सकिन्छ | AKS एक्सटेन्सन र Microsoft Container Registry एन्डपोइन्टहरूका लागि बाहिर जाने नियमहरू |
| `azd provision` अनुमति त्रुटिसहित असफल हुन्छ | तपाईंलाई Owner, वा Contributor सँगै Role Based Access Control Administrator चाहिन्छ। अन्यथा प्रशासकलाई [स्रोतहरू म्यानुअल रूपमा तयार गर्न लगाउनुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| मोडेल प्राधिकरण त्रुटिका कारण invoke असफल हुन्छ | भूमिका निम्नमा तोकिएको छ **एजेन्ट इन्स्ट्यान्सको** प्रिन्सिपल र यसको दायरा **मोडेल होस्ट गर्ने खातामा सीमित छ**; लागू हुन केही बेर पर्खनुहोस् |
| अझै `instance_identity.principal_id` छैन | डिप्लोयमेन्ट पूरा भएको छैन। पर्खनुहोस्, त्यसपछि फेरि चलाउनुहोस् `azd ai agent show --output json` र `azd ai agent doctor` |
| Foundry ले क्लस्टरमा पहुँच गर्न सक्दैन | `foundry-router` मा लोड ब्यालेन्सर IP छ, इनबाउन्ड नियम त्यससँग मेल खान्छ, र क्षेत्र ज्ञात समस्याहरूको सूचीमा छैन भन्ने जाँच्नुहोस् |
| AKS सेटिङलाई `azd` | ले चिन्दैन `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` तपाईंले **त्यो** शेलमा सेट गर्नुभएको छ र तपाईंको `microsoft.foundry` एक्सटेन्सनले BYO AKS समर्थन गर्छ भन्ने जाँच्नुहोस् (आधिकारिक नमुनाको टिप्पणीअनुसार मानक बन्डलमा पूर्वावलोकन क्षमता अझै समावेश नहुन सक्छ) |
| `kubectl` गलत क्लस्टर देखाउँछ वा साइन इन गर्न भन्छ | `KUBECONFIG` यस शेलमा पाठको फाइललाई लक्षित गर्छ **यस शेलमा**. चलाउनुहोस् `kubectl config current-context`, त्यसपछि चलाउनुहोस् `kubelogin convert-kubeconfig -l azurecli` फेरि |

गहिरो निदानका लागि आधिकारिक
[समस्या निवारण मार्गदर्शिका](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
हेर्नुहोस्।

पुल-रिक्वेस्ट मूल्याङ्कन गेट, स्मोक परीक्षण र एजेन्ट संस्करणहरूको चरणबद्ध प्रवर्द्धनका लागि हेर्नुहोस्
[पाठ १३: एजेन्टहरूका लागि CI/CD](../lesson-13-agent-cicd/README.md).

पुल-रिक्वेस्ट मूल्याङ्कन गेट, स्मोक परीक्षण र एजेन्ट संस्करणहरूको चरणबद्ध प्रवर्द्धनका लागि हेर्नुहोस्
[पाठ १३: एजेन्टहरूका लागि CI/CD](../lesson-13-agent-cicd/README.md).

---

## ९. सफा गर्नुहोस्

तपाईंले मेटाएसम्म AKS नोड, रजिस्ट्री, भण्डारण र मोडेल डिप्लोयमेन्टको शुल्क लागिरहन्छ
तिनलाई। काम सकिएपछि आफ्नो संस्थाको स्वीकृत प्रक्रिया अपनाउनुहोस्, उदाहरणका लागि
Foundry स्रोतहरू राख्ने स्रोत समूह मेटाउनुहोस्:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

यो पाठका लागि सिर्जना गर्नुभएको भए AKS क्लस्टर छुट्टै मेटाउनुहोस्, र स्थानीय
kubeconfig हटाउनुहोस् ताकि क्लस्टरका कुनै प्रमाणपत्र बाँकी नरहून्। आफ्नो स्वामित्वमा नभएका स्रोत नमेट्नुहोस्।

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## अफलाइन भागहरूको परीक्षण गर्नुहोस्

रिपोजिटरीको मूल डाइरेक्टरीबाट:

```bash
python -m unittest -v tests.test_aks_hosting
```

परीक्षणहरूले पूर्व-जाँचका प्रत्येक आवश्यकता (र प्रत्येक जाँच असफल हुन सक्ने कुरा)जाँच गर्छन्; साथै Azure CLI र
ARM REST का गुणनाम, प्रतिवेदनले स्रोत ID कहिल्यै नछाप्ने कुरा, मेनिफेस्टका अपरिवर्तनीय सर्तहरू
(AKS जडान गर्छ, कन्टेनर डिप्लोय गर्छ, `codeConfiguration`)छैन, र एजेन्ट सुरु भएर जवाफ दिने कुरा
`/readiness` प्रक्रियाभित्र जाँच गर्छ। CI ले मेनिफेस्टमा `azd ai agent doctor --local-only` पनि चलाउँछ।

---

## हातैले गर्ने अभ्यासहरू

1. **गल्ती पत्ता लगाउनुहोस्.** परीक्षण क्लस्टरका लागि `az aks show` को आउटपुट सुरक्षित गरेर पूर्व-जाँच चलाउनुहोस्।
   प्रत्येक असफल जाँच सच्याउनुहोस्, वा पहिले नै रहेको क्लस्टरमा किन परिवर्तन गर्न सक्नुहुन्न भन्ने व्याख्या गर्नुहोस्।
2. **होस्ट छान्नुहोस्.** का लागि (क) ह्याकाथन प्रदर्शनका लागि, (ख) कम्प्युटका सबै काम
   आफ्नै सदस्यताको Kubernetes भित्रै हुनुपर्ने नीति भएको बैंक, र (ग) Kubernetes विशेषज्ञता नभएको टोलीका लागि,
   Foundry-व्यवस्थापित होस्टिङ र आफ्नै AKS क्लस्टरमध्ये एउटा छानेर कारण दिनुहोस्।
3. **मेनिफेस्ट पढ्नुहोस्.** मा `azure.yaml`एजेन्ट कहाँ चल्ने भन्ने निर्णय गर्ने पङ्क्ति खोज्नुहोस्। यदि तपाईंले त्यो
   उही `azure.yaml` मेटाउनुभयो भने के हुन्छ?
4. **पहिचानहरू पहिल्याउनुहोस्.** प्रत्येक चरणका लागि (इमेज पुल, सत्र स्न्यापसट, मोडेल कल, र
   Foundry एक्सटेन्सन स्थापना)गर्ने पहिचानको नाम बताउनुहोस्।
5. **Lesson 4 को एजेन्ट रूपान्तरण गर्नुहोस्.** Lesson 4 को `azure.yaml` लाई AKS मा डिप्लोय गर्न के परिवर्तन गर्नुपर्छ
   र Lesson 4 का कुन सुविधाहरू गुमाउनुहुन्छ?

---

## स्रोतहरू

- [आफ्नै AKS क्लस्टरमा होस्टेड एजेन्ट (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [छिटो सुरुवात: AKS मा होस्टेड एजेन्ट डिप्लोय गर्नुहोस् (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [पूर्वापेक्षा र AKS आवश्यकताहरू (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [वास्तुकला र स्रोतहरू (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [सुविधाहरूको उपलब्धता र सीमितताहरू (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS का लागि नेटवर्क र फायरवाल नियमहरू कन्फिगर गर्नुहोस् (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [आफ्नो AKS क्लस्टरमा होस्टेड एजेन्टका लागि स्रोतहरू म्यानुअल रूपमा तयार गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [आफ्नै AKS क्लस्टरमा होस्टेड एजेन्टहरूको समस्या निवारण गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [आधिकारिक नमुना: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service मा होस्टेड एजेन्टहरू](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service कागजात](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->