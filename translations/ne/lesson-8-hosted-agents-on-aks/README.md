# पाठ ८: आफ्नै AKS क्लस्टरमा होस्ट गरिएका एजेन्टहरू (पूर्वावलोकन)

मा [पाठ ४](../lesson-4-agentdeployment/README.md) तपाईंले होस्ट गरिएको एजेन्ट डिप्लोय गर्नुभयो र Microsoft
Foundry ले त्यसलाई तपाईंका लागि चलायो। [पाठ ५](../lesson-5-hosted-agents-production/README.md) मा तपाईंले
त्यसलाई कसरी नियमन गर्ने भनेर सिक्नुभयो। धेरै टोलीका लागि त्यहीँ रोकिनु उपयुक्त हुन्छ।

केही संस्थाहरूको अर्को आवश्यकता हुन्छ: **एजेन्टका वर्कलोडहरू तिनले पहिले नै सञ्चालन गरिरहेको
Kubernetes सीमाभित्रै चल्नुपर्छ**, आफ्नै नेटवर्किङ, नीतिहरू, अनुगमन र
क्षमता योजनासहित। Foundry को **तपाईंको आफ्नै AKS क्लस्टरमा होस्ट गरिएको एजेन्ट** सुविधा, जसलाई
**आफ्नो AKS आफैँ ल्याउनुहोस् (BYO AKS)**, पनि भनिन्छ, त्यही अवस्थाका लागि बनाइएको हो। तपाईंको एजेन्ट तपाईंको स्वामित्वमा रहेको Azure
Kubernetes सेवा (AKS) क्लस्टरमा चल्छ, र **Foundry Agent Service नै त्यस्तो ठाउँ रहन्छ जहाँ
तपाईंले त्यसलाई डिप्लोय, संस्करण व्यवस्थापन र आह्वान गर्नुहुन्छ**.

> **पूर्वावलोकन.** तपाईंको आफ्नै AKS क्लस्टरमा होस्ट गरिएको एजेन्ट **सार्वजनिक पूर्वावलोकनमा**. छ।
> [Microsoft Azure पूर्वावलोकनका लागि पूरक प्रयोगका सर्तहरू](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> लागू हुन्छन्, सुविधाहरू परिवर्तन हुन सक्छन्, र Microsoft को आफ्नै नमुनालाई *होइन* भनी
> उत्पादनका लागि तयार टेम्प्लेट। यो सुविधाका लागि पूर्वावलोकन-सक्षम सदस्यता र क्षेत्र पनि चाहिन्छ। AKS नोडहरू, मोडेल डिप्लोयमेन्ट, कन्टेनर रजिस्ट्री, भण्डारण र टेलिमेट्री सबैमा
> लागत लाग्छन्
> **Azure शुल्क लाग्छ**.

> **यस रिपोजिटरीमा के प्रमाणित गरिएको छ.** पूर्वजाँच उपकरण, नमुना एजेन्ट,
> म्यानिफेस्ट र यस पाठका परीक्षणहरू Azure खाता नचाहिने अफलाइन CI जाँचहरूले समेटेका छन्।
> कन्टेनर इमेज स्थानीय रूपमा बनाइएको थियो: `/readiness` ले HTTP 200 फर्कायो र Docker को हेल्थ
> जाँच सफल भयो। GitHub-होस्ट गरिएको कार्यप्रवाह अझै चलाइएको छैन।
> प्रोभिजनिङ, डिप्लोयमेन्ट र क्लस्टर प्रमाणीकरणका चरणहरू Microsoft Learn र
> आधिकारिक नमुनाअनुसार छन्, तर यो पाठले तिनलाई **सुरुदेखि अन्त्यसम्म चलाएको छैन**: ती चरणका लागि पूर्वावलोकन-सक्षम
> सदस्यता र शुल्क लाग्ने AKS नोडहरू चाहिन्छ। विशेष गरी, `gpt-5.1` मार्फत डिप्लोयमेन्ट
> `FoundryChatClient` यो पाठले रोजेको विकल्प हो; आधिकारिक नमुनाले `gpt-oss-120b`प्रयोग गर्छ। योजना बनाउनु अघि हालको स्थिति जाँच्न
> [सुविधा उपलब्धता लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> हेर्नुहोस्।

## सिकाइका उद्देश्यहरू

यो पाठको अन्त्यसम्ममा तपाईंले यी काम गर्न सक्नुहुनेछ:

- एजेन्टलाई **आफ्नै AKS क्लस्टरमा** होस्ट गर्ने कि Foundry-व्यवस्थित होस्टिङमा राख्ने भनेर निर्णय गर्न।
- बुझाउन **कसले के सञ्चालन गर्छ** (Foundry, तपाईं र Azure ले) र कुन **पहिचानहरू** संलग्न छन्।
- पूर्वावलोकनका **सीमितताहरू** निर्माण सुरु गर्नुअघि आफ्नो डिजाइनमा असर पार्ने सीमितताहरू सूचीबद्ध गर्न।
- **AKS क्लस्टरलाई** चलाउन सकिने पूर्वजाँच उपकरणबाट दस्तावेजीकृत आवश्यकताअनुसार जाँच गर्न।
- पढ्न `azure.yaml` Foundry परियोजनालाई क्लस्टरसँग जोड्ने र **कन्टेनर**
  होस्ट गरिएको एजेन्ट डिप्लोय गर्ने।
- एजेन्ट डिप्लोय, आह्वान र अनुगमन गर्ने, साथै कुन भागहरू तपाईंले आफैँ अनुगमन गर्नुपर्छ भन्ने जान्ने।

---

## पूर्वापेक्षाहरू

1. पूरा गरेको [पाठ ४](../lesson-4-agentdeployment/README.md) (तपाईंलाई होस्ट गरिएको एजेन्ट के हो भन्ने थाहा छ)
   र पढ्नुभएको छ [पाठ ५](../lesson-5-hosted-agents-production/README.md).
2. Azure सदस्यता र क्षेत्र **BYO AKS पूर्वावलोकनका लागि सक्षम**. Foundry लाई सिर्जना गर्न दिनका लागि
   आवश्यक सहायक पहिचानहरू र भूमिका असाइनमेन्टहरू, तपाईंको खातामा **Owner**, वा
   **Contributor** साथै **Role Based Access Control Administrator**, सदस्यतामा आवश्यक हुन्छ।
   प्रशासकले यी स्रोतहरू पहिले नै प्रोभिजन गर्न सक्छन्; हेर्नुहोस्
   [स्रोतहरू म्यानुअल रूपमा तयार गर्ने](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. AKS एजेन्ट नोड पूल र `gpt-5.1` Global Standard डिप्लोयमेन्टका लागि कोटा।
4. स्थानीय उपकरणहरू: Azure CLI, **Azure Developer CLI (`azd`) १.२७.१ वा सोभन्दा पछिल्लो संस्करण**, Python 3.13,
   `kubectl` र Azure `kubelogin`.
5. पूर्वावलोकनले प्रयोग गर्ने एक्स्टेन्सनहरू:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

यस पाठका अफलाइन भागहरूका लागि (पूर्वजाँच उपकरण र परीक्षणहरू) तपाईंलाई पाठ्यक्रमका
रिपोजिटरीको मूल डाइरेक्टरीबाटका निर्भरताहरू मात्र चाहिन्छ (`python -m pip install -r requirements.txt`).

---

## १. आफ्नै AKS क्लस्टरमा एजेन्टहरू किन होस्ट गर्ने?

यसलाई छनोटका रूपमा सोच्नुहोस् **कम्प्युट कहाँ चल्छ**. एजेन्टको कोड, Responses प्रोटोकल र
एजेन्टलाई बोलाउने तरिका उस्तै रहन्छ। तलका मेसिनको स्वामित्व मात्र बदलिन्छ।

| छान्नुहोस्... | कहिले |
|---|---|
| **Foundry-व्यवस्थित होस्टिङ** (पाठ ४ र ५) | तपाईंलाई सञ्चालनसम्बन्धी कम्तीमा काम चाहिन्छ। Microsoft ले होस्टिङ पूर्वाधार चलाउँछ। यो पूर्वनिर्धारित विकल्प हो र यसमा सबैभन्दा धेरै सुविधाहरू छन्। |
| **तपाईंको आफ्नै AKS क्लस्टर** (यो पाठ) | नीतिले वर्कलोडहरू तपाईंको Kubernetes सीमाभित्र चल्नुपर्ने माग गर्छ; तपाईंको AKS प्रशासन, नेटवर्किङ, अनुगमन र क्षमता अभ्यासहरू पहिले नै छन्; वा एजेन्ट कम्प्युटका लागि ग्राहकद्वारा व्यवस्थापित नेटवर्किङ, पहिचान, भण्डारण र रजिस्ट्री चाहिन्छ। |

जिम्मेवारी **साझा हुन्छ**:

| Microsoft ले व्यवस्थापन गर्छ | तपाईंले व्यवस्थापन गर्नुहुन्छ |
|---|---|
| Foundry Agent Service र यसका API हरू | AKS क्लस्टर, नोड पूल, Kubernetes संस्करण र नोड इमेजहरू |
| तपाईंको क्लस्टरमा स्थापना गरिएका Foundry कम्पोनेन्टहरू डिप्लोय र अद्यावधिक गर्ने | भर्चुअल नेटवर्कहरू, DNS, रुटहरू, फायरवालहरू र निजी एन्डपोइन्टहरू |
| एजेन्टको अर्केस्ट्रेसन र प्रमाणीकृत आह्वान रुटिङ | व्यवस्थित पहिचानहरू, भूमिका असाइनमेन्टहरू, भण्डारण र Azure Container Registry |
| Foundry सेवाको स्वास्थ्य | एजेन्ट कोड, कन्टेनर इमेजहरू, क्लस्टर क्षमता र तपाईंको आफ्नै अनुगमन |

> **मुख्य कुरा:** BYO AKS ले **सञ्चालनको जिम्मेवारी** तपाईंतिर सार्छ। यदि तपाईंको टोलीमा नोड
> इमेजहरू प्याच गर्ने र नोड पूलको आकार मिलाउने कोही छैन भने, Foundry-व्यवस्थित होस्टिङमै रहनुहोस्।

---

## २. यो कसरी काम गर्छ

Foundry नै रहन्छ **सेवामा प्रवेश बिन्दु**. एजेन्ट तपाईंको क्लस्टरको
समर्पित, स्यान्डबक्स गरिएको नोड पूलमा Kubernetes वर्कलोडका रूपमा चल्छ। Foundry-स्थापित कम्पोनेन्टहरू (AKS एक्स्टेन्सनले)
एजेन्ट डिप्लोयमेन्टलाई Kubernetes स्रोतहरूमा रूपान्तरण गर्छन् र अनुरोधहरू तिनतर्फ पठाउँछन्।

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

पाँच पहिचानले जिम्मेवारीहरू अलग राख्छन्। कुन पहिचान कुन हो भन्ने बुझ्दा
डिबग गर्न लाग्ने धेरै समय बचत हुन्छ:

| पहिचान | प्रयोजन |
|---|---|
| **तपाईं (सञ्चालक)** | होस्टिङ कन्फिगरेसन सिर्जना गर्छ र एजेन्टहरू डिप्लोय गर्छ। चलिरहेको एजेन्टले यसको प्रयोग गर्दैन। |
| **होस्टिङको व्यवस्थित पहिचान** | Foundry ले तपाईंको क्लस्टरमा Foundry कम्पोनेन्टहरू स्थापना र व्यवस्थापन गर्न यसको प्रयोग गर्छ। |
| **वर्कलोडको व्यवस्थित पहिचान** | एजेन्ट वर्कलोडहरूले सेसन स्न्यापसट भण्डारणमा पहुँच गर्न यसको प्रयोग गर्छन्। |
| **AKS kubelet पहिचान** | Azure Container Registry बाट तपाईंको एजेन्ट इमेज तान्दा नोडलाई प्रमाणीकृत गर्छ। एजेन्ट कन्टेनरले आफ्नै इमेज तान्दैन। |
| **एजेन्ट इन्स्ट्यान्स पहिचान** | डिप्लोय गरिएको एजेन्ट आफैँको पहिचान। यसलाई तपाईंको **मोडेलमा**. |

एजेन्ट सेसनहरूलाई प्रत्येक सेसनको होम डाइरेक्टरीलाई
भण्डारण खातामा **अभिलेखित गरेर**. निलम्बन र पुनःसुरु गरिन्छ। यसको सामग्री Microsoft ले व्यवस्थापन गर्छ, जुन परिवर्तन वा मेटिन सक्छ
सूचना नदिई। यसलाई प्लेटफर्मको अवस्था मान्नुहोस्, आफ्नै डेटा राख्ने ठाउँ होइन।

पूरा [आर्किटेक्चर लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
पढेर नेटवर्क प्रवाह, आन्तरिक TLS र प्रमाणपत्र व्यवस्थापनबारे जान्नुहोस्।

---

## ३. निर्माण गर्नुअघि सीमितताहरू जाँच्नुहोस्

होस्ट गरिएका एजेन्टका धेरै सुविधाहरू दुवै होस्टिङ विकल्पमा उस्तै काम गर्छन्, तर सबै होइनन्। यी
भिन्नताहरूलाई ध्यानमा राखेर (डिजाइन गर्नुहोस्। यो डिसेम्बर २०२६ को पूर्वावलोकनअनुसारको स्थिति हो; सधैँ
[सुविधा उपलब्धता लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**पुनः जाँच गर्नुहोस्। पूर्वावलोकनमा समर्थित छैन:**

- **स्रोत कोडबाट डिप्लोय गर्ने.** पाठ ४ को `azure.yaml` ले `codeConfiguration`प्रयोग गर्छ। AKS मा तपाईंले
  आफैँ उपलब्ध गराउनुपर्छ **कन्टेनर इमेज** त्यसको सट्टा, त्यसैले यस पाठमा आफ्नै
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot र Teams मा सिधै प्रकाशन गर्ने।
- सेसन कम्प्युट आदेशहरू र खुला गरिएका सेसन पोर्टहरू।
- इग्रसका लागि Azure Policy प्रशासन, स्टार्टअप मेमोरी स्न्यापसट र निजी स्किल क्याटलग।
- यो **Microsoft Copilot हार्नेस**. प्रम्प्ट एजेन्टका लागि रनटाइम हो (हेर्नुहोस्
  [पाठ ५](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  त्यसैले यो यहाँ लागू हुँदैन।

**उपलब्ध, तर केही भिन्नतासहित:**

- एकै समयमा चल्ने सेसनहरू **तपाईंको नोड पूलको क्षमतामा**, निर्भर हुन्छन्, प्लेटफर्मको निश्चित सीमामा होइन।
- सञ्जालबाट बाहिर जाने ट्राफिकसम्बन्धी नीति उपलब्ध छ, तर गोप्य मानमा आधारित हेडरहरूका लागि होइन।
- Terraform यस रूपमा काम गर्छ **स्वतन्त्र** Terraform, तर `azd`.
- मार्फत होइन (तेस्रो-पक्ष रजिस्ट्रीहरू) Kubernetes क्रेडेन्सियल प्रोभाइडरमार्फत काम गर्छन्, जुन तपाईंले
  नोडहरूमा स्थापना गर्नुपर्छ।

**ज्ञात समस्या:** Japan West, Poland Central, Switzerland West, UK West र West Central US मा,
Foundry बाट तपाईंको क्लस्टरतर्फ जाने ट्राफिकले **सार्वजनिक** नेटवर्क प्रयोग गर्छ, अनुकूलित भर्चुअल
नेटवर्क भए पनि।

---

## ४. चरण १: आफ्नो क्लस्टर जाँच्नुहोस्

लगभग सही भएको क्लस्टरमा ढिलो गरी असफलता देखिन्छ। पूर्वावलोकनमा खास सेटिङहरू चाहिने भएकाले,
पहिले ती जाँच्नुहोस्। यो पाठमा [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)समावेश छ,
सानो उपकरण जसले `az aks show` को आउटपुट पढ्छ **PASS**, **FAIL**
वा **WARN**.

| क्षेत्र | आवश्यकता |
|---|---|
| क्लस्टर | AKS **Standard** (Automatic होइन), Kubernetes **१.३१ वा सोभन्दा पछिल्लो**, व्यवस्थित पहिचान (सर्भिस प्रिन्सिपल होइन) |
| नेटवर्किङ | **Azure CNI Overlay** वा **Azure CNI Pod Subnet**, सहित **नेटवर्क नीति** सक्षम (kubenet र Azure CNI Node Subnet असफल हुन्छन्) |
| पहिचान | **OIDC issuer** र **Workload Identity** सक्षम |
| एजेन्ट पूल | समर्पित **User** पूल, **Azure Linux** मा **`KataVmIsolation`**, कम्तीमा एउटा नोड, नोड इमेज `AKSAzureLinux-V3katagen2-202608.14.0` वा सोभन्दा पछिल्लो, र लेबल `agents.ai.azure.com/sandbox-node=true` |
| अवस्था | क्लस्टर **र** एजेन्ट पूल दुवैमा यो देखिनुपर्छ `Succeeded` |
| क्षेत्र | क्लस्टर **उही क्षेत्रमा** Foundry खातासँगै र उही सदस्यतामा हुनुपर्छ |

यसलाई आफ्नो क्लस्टरमा चलाउनुहोस् (पढ्ने-मात्र; यसले केवल `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

वा Azure पहुँचविनै सुरक्षित गरिएको आउटपुटमा चलाउनुहोस्:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

केही त्रुटि भएको क्लस्टर यस्तो देखिन्छ (यो कृत्रिम उदाहरण हो):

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

यदि कुनै कुरा असफल हुँदैन भने बाहिरिने कोड `0` हुन्छ, `1` आवश्यकता असफल हुँदा `2` हुन्छ, र क्लस्टर
पढ्न नसकिँदा हुन्छ, त्यसैले तपाईं यसलाई पाइपलाइनमा प्रयोग गर्न सक्नुहुन्छ। यसले सदस्यता वा स्रोत ID कहिल्यै छाप्दैन।

> **सबै जाँच पास हुनु आवश्यक छ, तर पर्याप्त छैन.** उपकरणले नेटवर्किङ र
> फायरवाल नियमहरू, अनुमतिहरू, कोटा वा पूर्वावलोकन सक्षम छ कि छैन भन्ने जाँच्दैन।

अनुकूल क्लस्टर छैन? आधिकारिक नमुना रिपोजिटरी,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
मा एउटा `provision_aks` क्लस्टर सिर्जना गर्ने स्क्रिप्ट (Azure CNI Overlay, OIDC, Workload Identity
र Kata स्यान्डबक्स पूल)समावेश छ। पहिले योजना समीक्षा गर्न यसलाई `-Apply` बिना एकपटक चलाउनुहोस्, त्यसपछि चलाउनुहोस्
नतिजामा पूर्वजाँच।

---

## ५. चरण २: नेटवर्किङ र अनुमतिहरूको योजना बनाउनुहोस्

Foundry ले तपाईंको क्लस्टरमा पहुँच गर्नुपर्छ र तपाईंका एजेन्टहरूले आफ्ना निर्भरतामा पहुँच गर्नुपर्छ। यी
[नेटवर्क र फायरवाल नियमहरू](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**प्रोभिजन** गर्नुअघि सबै जाँच गर्नुहोस्। प्रायः महत्त्व पर्ने बुँदाहरू:

- **आगमन.** Foundry ले क्लस्टरको `foundry-router` सेवामा पहुँच गर्छ। निजी
  नेटवर्किङमा, Foundry को तोकिएको सबनेटबाट TCP 443 अनुमति दिनुहोस् (एउटा `/27` वा त्योभन्दा ठूलो सबनेट
  लाई तोकिएको `Microsoft.App/environments`) यसको आन्तरिक लोड ब्यालेन्सरतर्फ। यदि तपाईंको Foundry
  खाताले निजी भर्चुअल नेटवर्क इन्जेक्सन प्रयोग गर्दैन (र तल उल्लेख गरिएका ज्ञात समस्या भएका क्षेत्रमा छ भने,),
  Foundry ले **सार्वजनिक** लोड ब्यालेन्सर प्रयोग गर्छ: यसको IP मा TCP 443 लाई
  `AzureMachineLearning` सर्भिस ट्याग (`AzureCloud` बाट East US 2 र Sweden Central मा अनुमति दिनुहोस्)र यसको अगाडि TLS समाप्त गर्ने
  प्रोक्सी वा वेब एप्लिकेसन फायरवाल नराख्नुहोस्।
- **बहिर्गमन.** AKS एक्स्टेन्सन, Microsoft Container Registry, Microsoft Entra ID,
  तपाईंको रजिस्ट्री, सेसन स्न्यापसट भण्डारण, टेलिमेट्री र Foundry एन्डपोइन्टहरूमा पहुँच अनुमति दिनुहोस्। AKS कन्ट्रोल प्लेन, Microsoft Container Registry वा Entra साइन-इनमा
  TLS निरीक्षण लागू नगर्नुहोस्।
- **यी एन्डपोइन्टहरू रोक्दा प्रोभिजनिङ वा एक्स्टेन्सन अद्यावधिकको समयसीमा सकिन सक्छ**, त्यसैले
  अड्किएको `azd provision` प्रायः फायरवालको समस्या हुन्छ।

---

## ६. चरण ३: एजेन्ट र म्यानिफेस्ट पढ्नुहोस्

नमुनालाई जानाजानी सानो राखिएको छ ताकि **होस्टिङ** नै पाठको विषय होस्, एजेन्ट होइन।

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** सामान्य Microsoft Agent Framework एजेन्ट हो, जसलाई
`ResponsesHostServer`ले उपलब्ध गराउँछ, ठीक पाठ ४ मा जस्तै। थपिएको एउटै कुरा एउटा उपकरण हो,
`describe_runtime`जसले जवाफ दिने प्रक्रियाबारे तथ्यहरू रिपोर्ट गर्छ (होस्ट नाम, Python संस्करण
र Kubernetes सेवा चरहरू उपलब्ध छन् कि छैनन्)भनी मोडेललाई रिपोर्ट गर्न निर्देशन दिन्छ
केवल टुलले फर्काएको कुरा, त्यसैले एजेन्टले कहिल्यै *दाबी गर्दैन* प्रमाणबिना AKS मा चल्ने।

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** image बनाउँछ। Hosted-agent image ले सुन्‍नुपर्छ
पोर्टमा **8088** र जवाफ दिनुपर्छ `/readiness`, Lesson 4 ले गरेजस्तै।

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** BYO AKS देखिने ठाउँ हो। तीन भाग महत्त्वपूर्ण छन्:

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

- `agentHosting.clusterResourceId` ले बताउँछ `azd` Foundry project कुन cluster मा जडान गर्ने।
  यो बिना, `azd` ले त्यो जडान सिर्जना गर्दैन। (यदि तपाईंले Foundry resource सिर्जना गर्नुभयो भने
  Azure portal मा र चयन गर्नुभयो **Connected AKS cluster**, portal ले जडान गर्छ र तपाईंले
  यो block हटाउनुहोस्।)
- `docker` सहित `remoteBuild: true` ले एउटा **container**. त्यहाँ छैन `codeConfiguration`,
  किनकि AKS मा source deployment समर्थित छैन।
- Model deployment `gpt-5.1`, पाठ्यक्रमको मानक हो। आधिकारिक Microsoft sample ले प्रयोग गर्छ
  `gpt-oss-120b` र त्यसका लागि client libraries बदल्छ; यो sample ले उही
  `FoundryChatClient` पाठ्यक्रमको बाँकी भागमा जस्तै राख्छ।

> **ध्यान दिनुहोस्.** Foundry account र AKS cluster एउटै **region** र एउटै
> subscription मा हुनुपर्छ। सेट गर्नुहोस् `AZURE_LOCATION` cluster को region मा।

---

## ७. चरण ४: Provision र deploy

यी चलाउनुहोस् `lesson-8-hosted-agents-on-aks`। यिनले बिल लाग्ने resources सिर्जना गर्छन्। बदल्नुहोस्
placeholders लाई आफ्नै मानले र **तिनलाई कहिल्यै commit नगर्नुहोस्**; `azd` ले environment का मानहरू
git-ignore गरिएको `.azure/` folder मा राख्छ।

**१. चलिरहेको shell मा preview सक्षम गर्नुहोस् `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**२. Environment सिर्जना गरी cluster मा point गर्नुहोस्:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**३. Foundry provision गर्नुहोस् (account, project, model र AKS connection), त्यसपछि agent deploy गर्नुहोस्:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON मा यो समावेश भएपछि अगाडि बढ्नुहोस् `instance_identity.principal_id`। त्यो **agent instance
identity** चरण २ बाट हो।

**४. Agent लाई model पहुँच दिनुहोस्.** Extension ले तपाईंका लागि यो role तोक्दैन। प्रयोग गर्नुहोस्
को **agent instance** principal, hosting वा workload identity होइन, र यसलाई scope गर्नुहोस्
model deployment होस्ट गर्ने Foundry account मा:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**५. Readiness जाँच्नुहोस् र agent सँग कुरा गर्नुहोस्:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

दोस्रो जवाफमा यो समावेश हुनुपर्छ `ORCHID`, जसले Foundry session ले
conversation कायम राखेको देखाउँछ। `azd ai agent doctor` ले model calls परीक्षण गर्दैन, त्यसैले invoke नै वास्तविक परीक्षण हो।
Role assignments propagate हुन केही मिनेट लाग्न सक्छ; पहिलो call मा
authorization error आएमा पर्खनुहोस् र फेरि प्रयास गर्नुहोस्।

---

## ८. चरण ५: Verify र operate

प्रयोग गर्नुहोस् **read-only** Foundry ले तपाईंको agent कसरी राख्यो हेर्न commands। Foundry ले यी
resources व्यवस्थापन गर्छ, त्यसैले हेर्नुहोस् तर परिवर्तन नगर्नुहोस्।

तीन Kubernetes tools (`az aks get-credentials`, `kubelogin` र `kubectl`) सबैले प्रयोग गर्नुपर्छ
उही **kubeconfig file**. यो पाठले dedicated file प्रयोग गर्छ ताकि commands ले तपाईंका
अन्य cluster contexts परिवर्तन गर्न नसकून्, र सेट गर्छ `KUBECONFIG` ताकि हरेक tool ले यो भेट्टाओस्। एउटा environment variable
हालको shell का लागि मात्र रहन्छ, त्यसैले यी सबै commands एउटै session मा चलाउनुहोस्।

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

namespace सूचीमा खोज्नुहोस् `foundry-system` र तपाईंको project को namespace। उक्त
`foundry-router` service मा load balancer IP हुनुपर्छ (होइन `<pending>`) र यसको pod
हुनुपर्छ `Ready`। यो `.azure/` folder git-ignore गरिएको छ, त्यसैले kubeconfig कहिल्यै commit मा पर्दैन।

ले छापेको session ID प्रयोग गरी Foundry मार्फत agent का आफ्नै logs पढ्नुहोस् `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS मा observability का दुई तह छन्। Foundry ले अभिलेख राख्छ **service-side invocation traces** लाई
तपाईंको project सँग जोडिएको Application Insights resource मा। **तपाईं** node,
Kubernetes, network, registry र storage को स्वास्थ्य, साथै तपाईंले चलाउने कुनै पनि OpenTelemetry collector का लागि जिम्मेवार हुनुहुन्छ।

**समस्या निवारण**

| लक्षण | जाँच |
|---|---|
| `azd provision` वा extension install timeout हुन्छ | AKS extension र Microsoft Container Registry endpoints का लागि outbound rules |
| `azd provision` permission error सहित असफल हुन्छ | तपाईंलाई Owner, वा Contributor सँग Role Based Access Control Administrator चाहिन्छ। अन्यथा administrator लाई [resources manually तयार गर्न भन्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke model authorization error सहित असफल हुन्छ | role **agent instance** principal मा छ र scope गरिएको छ **model-hosting account मा**; propagation हुन पर्खनुहोस् |
| अहिलेसम्म `instance_identity.principal_id` छैन | Deployment पूरा भएको छैन। पर्खनुहोस्, त्यसपछि फेरि चलाउनुहोस् `azd ai agent show --output json` र `azd ai agent doctor` |
| Foundry ले cluster सम्म पुग्न सक्दैन | `foundry-router` मा load balancer IP छ, inbound rule त्यससँग मिल्छ, र region ज्ञात समस्याहरूको सूचीमा छैन |
| AKS setting लाई `azd` | ले चिन्दैन `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` तपाईंले सेट गर्नुभयो **त्यही** shell मा, र तपाईंको `microsoft.foundry` extension ले BYO AKS समर्थन गर्छ (आधिकारिक sample ले भन्छ कि standard bundle मा अझै preview capability समावेश नहुन सक्छ) |
| `kubectl` ले गलत cluster देखाउँछ वा sign in गर्न भन्छ | `KUBECONFIG` ले lesson को file तर्फ संकेत गर्छ **यो shell मा**. चलाउनुहोस् `kubectl config current-context`, त्यसपछि चलाउनुहोस् `kubelogin convert-kubeconfig -l azurecli` फेरि |

आधिकारिक
[समस्या निवारण गाइड](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
मा थप गहिरो निदानका लागि हेर्नुहोस्।

Pull-request evaluation gates, smoke tests र agent versions को staged promotion का लागि हेर्नुहोस्
[पाठ १३: CI/Agents का लागि CD](../lesson-13-agent-cicd/README.md).

Pull-request evaluation gates, smoke tests र agent versions को staged promotion का लागि हेर्नुहोस्
[पाठ १३: CI/Agents का लागि CD](../lesson-13-agent-cicd/README.md).

---

## ९. सफाइ गर्नुहोस्

तपाईंले तिनलाई नमेटेसम्म AKS nodes, registry, storage र model deployment का लागि खर्च भइरहन्छ
तिनीहरू। सकिएपछि, उदाहरणका लागि Foundry resources रहेको
resource group मेटाएर, आफ्नो संस्थाले स्वीकृत गरेको प्रक्रिया अपनाउनुहोस्:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

यदि यस पाठका लागि AKS cluster सिर्जना गर्नुभएको हो भने त्यसलाई छुट्टै मेटाउनुहोस्, र स्थानीय
kubeconfig हटाउनुहोस् ताकि cluster credentials बाँकी नरहून्। आफ्नो स्वामित्वमा नभएका resources नहटाउनुहोस्।

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Offline भागहरू परीक्षण गर्नुहोस्

repository root बाट:

```bash
python -m unittest -v tests.test_aks_hosting
```

परीक्षणहरूले हरेक preflight आवश्यकता जाँच गर्छन् (र प्रत्येक जाँच असफल हुन सक्छ भन्ने पनि), Azure CLI र
ARM REST property spellings, report ले resource IDs कहिल्यै छाप्दैन भन्ने, तथा manifest invariants
(AKS जडान गर्छ, container deploy गर्छ, र कुनै `codeConfiguration`)छैन; साथै agent सुरु भएर जवाफ दिन्छ भन्ने
`/readiness` in-process। CI ले पनि चलाउँछ `azd ai agent doctor --local-only` manifest मा।

---

## हातैले गर्ने अभ्यासहरू

1. **गल्ती पत्ता लगाउनुहोस्.** को output सुरक्षित गर्नुहोस् `az aks show` परीक्षण cluster का लागि र preflight चलाउनुहोस्।
   प्रत्येक असफल जाँच सच्याउनुहोस्, वा विद्यमान cluster मा किन परिवर्तन गर्न नसक्नुहुन्छ भनेर व्याख्या गर्नुहोस्।
2. **Host छान्नुहोस्.** का लागि (a) hackathon demo, (b) सबै compute आफ्नै
   subscription को Kubernetes भित्रै हुनुपर्ने नीति भएको बैंक, र (c) Kubernetes विशेषज्ञता नभएको टोली, बीचमा निर्णय गर्नुहोस्
   Foundry-managed hosting र आफ्नै AKS cluster मध्ये, अनि आफ्नो छनोटको कारण दिनुहोस्।
3. **Manifest पढ्नुहोस्.** मा `azure.yaml`agent कहाँ चल्छ भन्ने निर्णय गर्ने line खोज्नुहोस्। यदि तपाईंले त्यो हटाउनुभयो भने
   त्यही `azure.yaml` लाई के हुन्छ?
4. **Identities पहिचान गर्नुहोस्.** प्रत्येक चरणका लागि (image pull, session snapshot, model call, र
   Foundry extension install गर्ने)identity को नाम बताउनुहोस्।
5. **Lesson 4 को agent रूपान्तरण गर्नुहोस्.** Lesson 4 को कुन कुरा परिवर्तन गर्नुपर्छ `azure.yaml` deploy गर्न
   यसको agent लाई AKS मा, र Lesson 4 का कुन features गुमाउनुहुन्छ?

---

## स्रोतहरू

- [आफ्नै AKS cluster मा hosted agent (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Quickstart: AKS मा hosted agent deploy गर्नुहोस् (preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [पूर्वापेक्षा र AKS आवश्यकताहरू (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architecture र resources (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Feature उपलब्धता र सीमाहरू (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS का लागि network र firewall rules कन्फिगर गर्नुहोस् (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [आफ्नै AKS cluster मा hosted agents का लागि resources manually तयार गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [आफ्नै AKS cluster मा hosted agents को समस्या निवारण गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [आधिकारिक sample: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service मा hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service को documentation](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->