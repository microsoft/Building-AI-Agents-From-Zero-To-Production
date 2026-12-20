# पाठ 8&#58; अपने AKS क्लस्टर पर होस्ट किए गए एजेंट (पूर्वावलोकन)

में [पाठ 4](../lesson-4-agentdeployment/README.md) आपने एक होस्ट किया गया एजेंट डिप्लॉय किया और Microsoft
Foundry ने उसे आपके लिए चलाया। [पाठ 5](../lesson-5-hosted-agents-production/README.md) में आपने
सीखा कि उसे कैसे नियंत्रित करना है। कई टीमों के लिए यहीं रुकना सही होता है।

कुछ संगठनों की एक और आवश्यकता होती है&#58; **एजेंट वर्कलोड उनके द्वारा पहले से संचालित
Kubernetes सीमा के भीतर चलने चाहिए**, अपने नेटवर्किंग, नीतियों, मॉनिटरिंग और
क्षमता नियोजन के साथ। Foundry का **अपने AKS क्लस्टर पर होस्ट किया गया एजेंट** फ़ीचर, जिसे
**अपना AKS लाएँ (BYO AKS)**, भी कहा जाता है, इसी स्थिति के लिए बनाया गया है। आपका एजेंट आपके स्वामित्व वाले Azure
Kubernetes Service (AKS) क्लस्टर पर चलता है, और **Foundry Agent Service ही वह स्थान बना रहता है जहाँ
आप इसे डिप्लॉय, संस्करणित और आह्वान करते हैं**.

> **पूर्वावलोकन.** अपने AKS क्लस्टर पर होस्ट किया गया एजेंट **सार्वजनिक पूर्वावलोकन**. में है।
> [Microsoft Azure के पूर्वावलोकनों के लिए पूरक उपयोग की शर्तें](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> लागू होती हैं, फ़ीचर सेट बदल सकता है, और Microsoft के अपने नमूने को *नहीं* बल्कि एक
> उत्पादन के लिए तैयार टेम्पलेट बताया गया है। इसके लिए पूर्वावलोकन हेतु सक्षम सदस्यता और क्षेत्र भी आवश्यक हैं। AKS नोड, मॉडल डिप्लॉयमेंट, कंटेनर रजिस्ट्री, स्टोरेज और टेलीमेट्री—सभी पर
> Azure शुल्क
> **लगते हैं**.

> **इस रिपॉज़िटरी में किसकी पुष्टि की गई है.** इस पाठ के प्रीफ़्लाइट टूल, नमूना एजेंट,
> मैनिफ़ेस्ट और परीक्षणों की जाँच Azure खाते के बिना, ऑफ़लाइन CI जाँचों से की जाती है।
> कंटेनर इमेज स्थानीय रूप से बनाई गई थी&#58; `/readiness` ने HTTP 200 लौटाया और Docker हेल्थ
> जाँच सफल रही। GitHub&#45;होस्ट किया गया वर्कफ़्लो अभी तक नहीं चला है।
> प्रावधान, डिप्लॉयमेंट और क्लस्टर&#45;सत्यापन के चरण Microsoft Learn और
> आधिकारिक नमूने का अनुसरण करते हैं, लेकिन इस पाठ में **इन्हें शुरू से अंत तक चलाया**: नहीं गया है; इनके लिए पूर्वावलोकन&#45;सक्षम
> सदस्यता और शुल्क&#45;योग्य AKS नोड आवश्यक हैं। विशेष रूप से, `gpt-5.1` के साथ डिप्लॉयमेंट
> `FoundryChatClient` इस पाठ का चुना हुआ तरीका है; आधिकारिक नमूना `gpt-oss-120b`का उपयोग करता है।
> [फ़ीचर उपलब्धता लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> देखें ताकि किसी फ़ीचर के आधार पर योजना बनाने से पहले उसकी मौजूदा स्थिति पता चल सके।

## सीखने के उद्देश्य

इस पाठ के अंत तक आप ये कर सकेंगे&#58;

- तय करना कि एजेंट को **अपने AKS क्लस्टर पर** होस्ट करना है या Foundry&#45;प्रबंधित होस्टिंग पर।
- समझाना कि **किसका संचालन कौन करता है** (—Foundry, आप और Azure—) और कौन&#45;सी **पहचानें** इसमें शामिल हैं।
- उन पूर्वावलोकन **सीमाओं** की सूची बनाना जो निर्माण शुरू करने से पहले आपके डिज़ाइन को प्रभावित करती हैं।
- **दस्तावेज़ीकृत आवश्यकताओं के अनुसार AKS क्लस्टर** की जाँच चलाए जा सकने वाले प्रीफ़्लाइट टूल से करना।
- ऐसा `azure.yaml` पढ़ना जो Foundry प्रोजेक्ट को क्लस्टर से जोड़ता है और **कंटेनर**
  होस्ट किया गया एजेंट डिप्लॉय करता है।
- एजेंट को डिप्लॉय, आह्वान और मॉनिटर करना, और यह जानना कि किन हिस्सों की मॉनिटरिंग आपको स्वयं करनी होगी।

---

## पूर्वापेक्षाएँ

1. पूरा किया हुआ [पाठ 4](../lesson-4-agentdeployment/README.md) (आप जानते हैं कि होस्ट किया गया एजेंट क्या होता है)
   और आपने पढ़ा है [पाठ 5](../lesson-5-hosted-agents-production/README.md).
2. BYO AKS पूर्वावलोकन के लिए सक्षम Azure सदस्यता और क्षेत्र **होना चाहिए**. Foundry को सहायक
   पहचानें और भूमिका असाइनमेंट बनाने देने के लिए आपके खाते को सदस्यता पर **Owner**, या
   **Contributor** के साथ **Role Based Access Control Administrator**, भूमिका की आवश्यकता है।
   कोई प्रशासक इन्हें पहले से प्रावधानित कर सकता है; देखें
   [संसाधनों को मैन्युअल रूप से तैयार करना](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. एक `gpt-5.1` Global Standard डिप्लॉयमेंट और AKS एजेंट नोड पूल के लिए कोटा।
4. स्थानीय टूल&#58; Azure CLI, **Azure Developer CLI (`azd`) 1&#46;27&#46;1 या बाद का संस्करण**, Python 3.13,
   `kubectl` और Azure `kubelogin`.
5. पूर्वावलोकन में उपयोग किए जाने वाले एक्सटेंशन&#58;

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

इस पाठ के ऑफ़लाइन हिस्सों के लिए (प्रीफ़्लाइट टूल और परीक्षणों) को आपको केवल पाठ की
रिपॉज़िटरी रूट से निर्भरताएँ चाहिए (`python -m pip install -r requirements.txt`).

---

## 1&#46; एजेंट को अपने AKS क्लस्टर पर क्यों होस्ट करें?

इसे चुनने के रूप में देखें कि **कंप्यूट कहाँ चलता है**. एजेंट कोड, Responses प्रोटोकॉल और
एजेंट को कॉल करने का तरीका वही रहता है। केवल इसके नीचे की मशीनों का स्वामी बदलता है।

| चुनें&#46;&#46;&#46; | कब |
|---|---|
| **Foundry&#45;प्रबंधित होस्टिंग** (पाठ 4 और 5) | आप सबसे कम संचालन संबंधी काम चाहते हैं। Microsoft होस्टिंग इन्फ़्रास्ट्रक्चर चलाता है। यह डिफ़ॉल्ट विकल्प है और इसमें सबसे अधिक फ़ीचर हैं। |
| **आपका अपना AKS क्लस्टर** (यह पाठ) | नीति के अनुसार वर्कलोड आपके Kubernetes दायरे में चलने चाहिए; आपके पास पहले से AKS शासन, नेटवर्किंग, मॉनिटरिंग और क्षमता संबंधी तरीके हैं; या एजेंट कंप्यूट के लिए आपको ग्राहक&#45;प्रबंधित नेटवर्किंग, पहचानें, स्टोरेज और रजिस्ट्री चाहिए। |

ज़िम्मेदारी **साझा**:

| Microsoft प्रबंधित करता है | आप प्रबंधित करते हैं |
|---|---|
| Foundry Agent Service और उसके API | AKS क्लस्टर, नोड पूल, Kubernetes संस्करण और नोड इमेज |
| आपके क्लस्टर में इंस्टॉल किए गए Foundry घटकों को डिप्लॉय और अपडेट करना | वर्चुअल नेटवर्क, DNS, रूट, फ़ायरवॉल और निजी एंडपॉइंट |
| एजेंट ऑर्केस्ट्रेशन और प्रमाणीकृत आह्वान रूटिंग | प्रबंधित पहचानें, भूमिका असाइनमेंट, स्टोरेज और Azure Container Registry |
| Foundry सेवा का स्वास्थ्य | एजेंट कोड, कंटेनर इमेज, क्लस्टर क्षमता और आपकी अपनी मॉनिटरिंग |

> **मुख्य बात:** BYO AKS **संचालन** की ज़िम्मेदारी आपको देता है। अगर आपकी टीम में कोई नोड
> इमेज पैच करने और नोड पूल का आकार तय करने के लिए तैयार नहीं है, तो Foundry&#45;प्रबंधित होस्टिंग चुनें।

---

## 2&#46; यह कैसे काम करता है

Foundry ही **सेवा का प्रवेश बिंदु**. बना रहता है। एजेंट आपके क्लस्टर में एक
समर्पित, सैंडबॉक्स किए गए नोड पूल में Kubernetes वर्कलोड के रूप में चलता है। Foundry द्वारा इंस्टॉल किए गए घटक (एक AKS एक्सटेंशन)
एजेंट डिप्लॉयमेंट को Kubernetes संसाधनों में बदलते हैं और अनुरोधों को उन तक रूट करते हैं।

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

पाँच पहचानें ज़िम्मेदारियों को अलग रखती हैं। कौन&#45;सी पहचान क्या करती है, यह जानने से
डिबग करने में घंटों बचते हैं&#58;

| पहचान | उद्देश्य |
|---|---|
| **आप (ऑपरेटर)** | होस्टिंग कॉन्फ़िगरेशन बनाते हैं और एजेंट डिप्लॉय करते हैं। चल रहे एजेंट द्वारा इसका उपयोग नहीं किया जाता। |
| **होस्टिंग की प्रबंधित पहचान** | Foundry इसका उपयोग आपके क्लस्टर में Foundry घटक इंस्टॉल और प्रबंधित करने के लिए करता है। |
| **वर्कलोड की प्रबंधित पहचान** | एजेंट वर्कलोड इसका उपयोग सत्र स्नैपशॉट स्टोरेज तक पहुँचने के लिए करते हैं। |
| **AKS kubelet पहचान** | Azure Container Registry से आपकी एजेंट इमेज खींचते समय नोड को प्रमाणीकृत करती है। एजेंट कंटेनर अपनी इमेज स्वयं नहीं खींचता। |
| **एजेंट इंस्टेंस पहचान** | डिप्लॉय किए गए एजेंट की अपनी पहचान। इसे आपके **मॉडल**. |

तक पहुँच चाहिए
स्टोरेज खाते **की**. होनी चाहिए। एजेंट सत्रों को निलंबित और फिर से शुरू करने के लिए हर सत्र की होम डायरेक्टरी को संग्रहित किया जाता है।
Microsoft इसकी सामग्री प्रबंधित करता है, जिसे बदला या हटाया जा सकता है

बिना सूचना के। इसे प्लेटफ़ॉर्म की स्थिति मानें, अपने डेटा के लिए जगह नहीं। [पूरा](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
आर्किटेक्चर लेख

---

## नेटवर्क फ़्लो, आंतरिक TLS और प्रमाणपत्र प्रबंधन के लिए पढ़ें।

3&#46; निर्माण से पहले सीमाएँ जाँचें
होस्ट किए गए एजेंट के कई फ़ीचर दोनों होस्टिंग विकल्पों में समान रूप से काम करते हैं, लेकिन सभी नहीं। इन अंतरों को ध्यान में रखते हुए योजना बनाएँ (दिसंबर 2026 के पूर्वावलोकन की स्थिति के अनुसार; हमेशा
[फ़ीचर उपलब्धता लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**दोबारा जाँचें:**

- **पूर्वावलोकन में समर्थित नहीं.** स्रोत कोड से डिप्लॉय करें `azure.yaml` पाठ 4 का `codeConfiguration`उपयोग करता है। AKS पर आपको
  स्वयं एक **कंटेनर इमेज** देनी होगी; इसी वजह से इस पाठ में अपना अलग
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot और Teams पर सीधे प्रकाशित करना।
- सत्र कंप्यूट कमांड और एक्सपोज़ किए गए सत्र पोर्ट।
- ईग्रेस के लिए Azure Policy शासन, स्टार्टअप मेमोरी स्नैपशॉट और निजी स्किल कैटलॉग।
- Microsoft Copilot हार्नेस **एक रनटाइम है**. प्रॉम्प्ट एजेंट के लिए (देखें
  [पाठ 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  इसलिए यह यहाँ लागू नहीं होता।

**उपलब्ध, लेकिन कुछ अंतर के साथ:**

- समवर्ती सत्रों की संख्या निर्भर करती है **आपके नोड पूल की क्षमता पर**, न कि किसी तय प्लेटफ़ॉर्म सीमा पर।
- नेटवर्क ईग्रेस नीति उपलब्ध है, लेकिन सीक्रेट&#45;आधारित हेडर समर्थित नहीं हैं।
- Terraform इस रूप में काम करता है **स्वतंत्र** Terraform, लेकिन इसके माध्यम से नहीं `azd`.
- तृतीय&#45;पक्ष रजिस्ट्रियाँ (JFrog, Harbor) Kubernetes क्रेडेंशियल प्रोवाइडर के ज़रिए काम करती हैं, जिसे आप
  नोड पर इंस्टॉल करते हैं।

**ज्ञात समस्या:** Japan West, Poland Central, Switzerland West, UK West और West Central US में
Foundry से आपके क्लस्टर तक का ट्रैफ़िक **सार्वजनिक** नेटवर्क का उपयोग करता है, भले ही कस्टम वर्चुअल
नेटवर्क हो।

---

## 4&#46; चरण 1&#58; अपना क्लस्टर जाँचें

लगभग सही क्लस्टर में भी समस्या देर से और धीरे&#45;धीरे सामने आती है। पूर्वावलोकन के लिए विशिष्ट सेटिंग चाहिए, इसलिए
पहले उन्हें जाँचें। इस पाठ में शामिल है [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), एक छोटा टूल जो
का आउटपुट पढ़ता है `az aks show` और हर दस्तावेज़ीकृत आवश्यकता की रिपोर्ट इस रूप में देता है&#58; **PASS**, **FAIL**
या **WARN**.

| क्षेत्र | आवश्यकता |
|---|---|
| क्लस्टर | AKS **Standard** (Automatic नहीं), Kubernetes **1&#46;31 या बाद का संस्करण**, प्रबंधित पहचान (सर्विस प्रिंसिपल नहीं) |
| नेटवर्किंग | **Azure CNI Overlay** या **Azure CNI Pod Subnet**, के साथ **नेटवर्क नीति** सक्षम होनी चाहिए (kubenet और Azure CNI Node Subnet विफल होते हैं) |
| पहचान | **OIDC issuer** और **Workload Identity** सक्षम होने चाहिए |
| एजेंट पूल | एक समर्पित **User** पूल, जो **Azure Linux** पर हो **`KataVmIsolation`**, कम&#45;से&#45;कम एक नोड, नोड इमेज `AKSAzureLinux-V3katagen2-202608.14.0` या बाद का संस्करण, और लेबल `agents.ai.azure.com/sandbox-node=true` |
| स्थिति | क्लस्टर **और** एजेंट पूल—दोनों इसकी सूचना दें `Succeeded` |
| क्षेत्र | क्लस्टर **उसी क्षेत्र** में हो जिसमें Foundry खाता है, और उसी सदस्यता में हो |

इसे अपने क्लस्टर पर चलाएँ (केवल&#45;पढ़ने के लिए; यह सिर्फ़ कॉल करता है `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

या Azure की पहुँच के बिना, सेव किए गए आउटपुट पर इसे चलाएँ&#58;

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

कुछ गलतियों वाले क्लस्टर का उदाहरण यहाँ है (यह एक कृत्रिम उदाहरण है):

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

एक्ज़िट कोड `0` तब होता है जब कोई जाँच विफल न हो, `1` जब कोई आवश्यकता विफल हो, और `2` जब क्लस्टर
पढ़ा न जा सके; इसलिए आप इसे पाइपलाइन में इस्तेमाल कर सकते हैं। यह सदस्यता या संसाधन ID कभी प्रिंट नहीं करता।

> **सफल परिणाम आवश्यक है, लेकिन पर्याप्त नहीं.** यह टूल नेटवर्किंग और
> फ़ायरवॉल नियमों, अनुमतियों, कोटा या पूर्वावलोकन सक्षम होने की जाँच नहीं करता।

संगत क्लस्टर नहीं है? आधिकारिक नमूना रिपॉज़िटरी में
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
एक `provision_aks` स्क्रिप्ट शामिल है जो क्लस्टर बनाती है (Azure CNI Overlay, OIDC, Workload Identity
और Kata सैंडबॉक्स पूल के साथ)योजना की समीक्षा करने के लिए पहले इसे `-Apply` के बिना चलाएँ, फिर चलाएँ
परिणाम पर प्रीफ़्लाइट।

---

## 5&#46; चरण 2&#58; नेटवर्किंग और अनुमतियों की योजना बनाएँ

Foundry को आपके क्लस्टर तक पहुँचना होगा और आपके एजेंटों को अपनी निर्भरताओं तक। इन पर काम करें
[नेटवर्क और फ़ायरवॉल नियमों](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**पर** प्रावधान करने से पहले। आम तौर पर सबसे ज़्यादा मायने रखने वाले बिंदु&#58;

- **इनबाउंड.** Foundry क्लस्टर में `foundry-router` सेवा तक पहुँचता है। निजी
  नेटवर्किंग के साथ, Foundry के डेलिगेटेड सबनेट से TCP 443 की अनुमति दें (एक `/27` या उससे बड़ा सबनेट
  जो डेलिगेटेड हो `Microsoft.App/environments`) इसके आंतरिक लोड बैलेंसर के लिए। यदि आपका Foundry
  खाता निजी वर्चुअल नेटवर्क इंजेक्शन का उपयोग नहीं करता (और नीचे दिए गए ज्ञात समस्या वाले क्षेत्रों में है),
  तो Foundry **सार्वजनिक** लोड बैलेंसर का उपयोग करता है&#58; उसके IP पर TCP 443 की अनुमति दें
  `AzureMachineLearning` सेवा टैग (`AzureCloud` से East US 2 और Sweden Central में)और उसके आगे TLS समाप्त करने वाला प्रॉक्सी या वेब एप्लिकेशन फ़ायरवॉल
  न रखें।
- **आउटबाउंड.** AKS एक्सटेंशन, Microsoft Container Registry, Microsoft Entra ID,
  अपनी रजिस्ट्री, सत्र स्नैपशॉट स्टोरेज, टेलीमेट्री और अपने Foundry एंडपॉइंट तक पहुँच की अनुमति दें।
  AKS कंट्रोल प्लेन, Microsoft Container Registry या Entra साइन&#45;इन पर TLS निरीक्षण लागू न करें।
- **इन एंडपॉइंट को ब्लॉक करने से प्रावधान या एक्सटेंशन अपडेट का समय समाप्त हो सकता है**, इसलिए कोई
  अटका हुआ `azd provision` अक्सर फ़ायरवॉल की समस्या होती है।

---

## 6&#46; चरण 3&#58; एजेंट और मैनिफ़ेस्ट पढ़ें

नमूना जानबूझकर छोटा रखा गया है, ताकि **होस्टिंग** इस पाठ का विषय हो, एजेंट नहीं।

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** एक सामान्य Microsoft Agent Framework एजेंट है, जिसे
`ResponsesHostServer`से दिया जाता है—बिल्कुल पाठ 4 की तरह। इसमें बस एक अतिरिक्त टूल है,
`describe_runtime`जो उस प्रक्रिया के बारे में तथ्य बताता है जो (होस्ट नाम, Python संस्करण
का जवाब देती है, और यह बताती है कि Kubernetes सेवा के वेरिएबल मौजूद हैं या नहीं)। निर्देश मॉडल से यह जानकारी बताने को कहते हैं
केवल टूल से मिलने वाली जानकारी पर भरोसा करता है, इसलिए एजेंट कभी *दावा करता है* कि वह प्रमाण के बिना AKS पर चल रहा है।

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** इमेज बनाता है। होस्टेड-एजेंट इमेज को सुनना चाहिए
पोर्ट **8088** और जवाब देना चाहिए `/readiness`जैसा Lesson 4 का एजेंट करता है।

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** वह जगह है जहाँ BYO AKS दिखाई देता है। तीन बातें महत्वपूर्ण हैं:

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

- `agentHosting.clusterResourceId` बताता है `azd` कि Foundry प्रोजेक्ट को किस क्लस्टर से जोड़ना है।
  इसके बिना, `azd` यह कनेक्शन नहीं बनाता। (यदि आप Foundry संसाधन
  Azure पोर्टल में बनाते हैं और चुनते हैं **Connected AKS cluster**, तो पोर्टल कनेक्शन बना देता है और आप
  इस ब्लॉक को हटा सकते हैं।)
- `docker` के साथ `remoteBuild: true` एक **कंटेनर**. नहीं है `codeConfiguration`,
  क्योंकि AKS पर स्रोत से डिप्लॉयमेंट समर्थित नहीं है।
- मॉडल डिप्लॉयमेंट `gpt-5.1`है, जो इस पाठ्यक्रम का मानक है। आधिकारिक Microsoft उदाहरण में
  `gpt-oss-120b` का उपयोग किया गया है और उसके लिए क्लाइंट लाइब्रेरी बदल दी गई हैं; इस उदाहरण में वही
  `FoundryChatClient` रखा गया है जो पाठ्यक्रम के बाकी हिस्सों में है।

> **ध्यान दें.** Foundry खाता और AKS क्लस्टर एक ही **क्षेत्र में** और एक ही
> सदस्यता में होने चाहिए। सेट करें `AZURE_LOCATION` को क्लस्टर के क्षेत्र पर।

---

## 7. चरण 4: संसाधन उपलब्ध कराएँ और डिप्लॉय करें

इन्हें यहाँ से चलाएँ `lesson-8-hosted-agents-on-aks`। इनसे बिल योग्य संसाधन बनते हैं। इन्हें बदलें
प्लेसहोल्डर को अपने मानों से बदलें और **उन्हें कभी कमिट न करें**; `azd` पर्यावरण मानों को इसमें रखता है
Git द्वारा अनदेखा किए गए `.azure/` फ़ोल्डर में।

**1. उस शेल में प्रीव्यू सक्षम करें जहाँ `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. एक एनवायरनमेंट बनाएँ और उसे अपने क्लस्टर से जोड़ें:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundry का प्रावधान करें (खाता, प्रोजेक्ट, मॉडल और AKS कनेक्शन)फिर एजेंट डिप्लॉय करें:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

तभी आगे बढ़ें जब JSON में `instance_identity.principal_id`शामिल हो। यह **एजेंट इंस्टेंस की
पहचान है** चरण 2 से।

**4. एजेंट को मॉडल तक पहुँच दें.** एक्सटेंशन यह भूमिका आपके लिए असाइन नहीं करता। इसका उपयोग करें
के **एजेंट इंस्टेंस** प्रिंसिपल का, होस्टिंग या वर्कलोड पहचान का नहीं, और इसका दायरा उस
Foundry खाते तक सीमित रखें जिसमें मॉडल डिप्लॉयमेंट होस्ट किया गया है:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. तैयार होने की स्थिति जाँचें और एजेंट से बात करें:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

दूसरे जवाब में `ORCHID`शामिल होना चाहिए, जिससे पता चलता है कि Foundry सत्र ने
बातचीत को बनाए रखा। `azd ai agent doctor` मॉडल कॉल का परीक्षण नहीं करता, इसलिए invoke ही असली परीक्षण है।
भूमिका असाइनमेंट लागू होने में कुछ मिनट लग सकते हैं; यदि पहली कॉल में
प्राधिकरण त्रुटि आए, तो प्रतीक्षा करें और फिर से प्रयास करें।

---

## 8. चरण 5: सत्यापित करें और संचालन करें

का उपयोग करें **केवल-पढ़ने वाले** कमांड से देखें कि Foundry ने आपका एजेंट कैसे रखा है। Foundry इन
संसाधनों का प्रबंधन करता है, इसलिए केवल देखें—उन्हें बदलें नहीं।

तीनों Kubernetes टूल (`az aks get-credentials`, `kubelogin` और `kubectl`) सभी को यह इस्तेमाल करना चाहिए
एक ही **kubeconfig फ़ाइल**. इस पाठ में एक समर्पित फ़ाइल का उपयोग किया गया है, ताकि कमांड आपके
अन्य क्लस्टर संदर्भों को न बदल सकें, और इसे सेट किया गया है `KUBECONFIG` ताकि हर टूल इसे ढूँढ़ सके। पर्यावरण चर
केवल मौजूदा शेल तक रहता है, इसलिए ये सभी कमांड एक ही सत्र में चलाएँ।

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

नेमस्पेस सूची में देखें कि `foundry-system` और आपके प्रोजेक्ट का नेमस्पेस मौजूद हैं।
`foundry-router` सेवा में लोड बैलेंसर IP होना चाहिए (न कि `<pending>`) और उसका पॉड
होना चाहिए `Ready`। `.azure/` फ़ोल्डर Git द्वारा अनदेखा किया जाता है, इसलिए kubeconfig कभी कमिट में शामिल नहीं होता।

एजेंट के अपने लॉग Foundry के माध्यम से पढ़ें; इसके लिए उस सेशन ID का उपयोग करें जिसे `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS पर ऑब्ज़र्वेबिलिटी की दो परतें होती हैं। Foundry रिकॉर्ड करता है **सेवा-पक्ष के इनवोकेशन ट्रेस** को उस
Application Insights संसाधन में जो आपके प्रोजेक्ट से जुड़ा है। **आप** नोड,
Kubernetes, नेटवर्क, रजिस्ट्री और स्टोरेज की स्थिति तथा आपके द्वारा चलाए जाने वाले किसी भी OpenTelemetry कलेक्टर के लिए ज़िम्मेदार हैं।

**समस्या निवारण**

| समस्या का लक्षण | जाँचें |
|---|---|
| `azd provision` या एक्सटेंशन इंस्टॉल करने में टाइमआउट होता है | AKS एक्सटेंशन और Microsoft Container Registry एंडपॉइंट के लिए आउटबाउंड नियम |
| `azd provision` अनुमति त्रुटि के साथ विफल होता है | आपको Owner की भूमिका चाहिए, या Contributor के साथ Role Based Access Control Administrator की। अन्यथा किसी व्यवस्थापक से कहें कि वह [संसाधनों को मैन्युअल रूप से तैयार करे](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| मॉडल प्राधिकरण त्रुटि के कारण Invoke विफल होता है | भूमिका इस पर असाइन की गई है **एजेंट इंस्टेंस** प्रिंसिपल और इसका दायरा **मॉडल होस्ट करने वाले खाते तक सीमित है**; लागू होने की प्रतीक्षा करें |
| अभी तक `instance_identity.principal_id` नहीं है | डिप्लॉयमेंट पूरा नहीं हुआ है। प्रतीक्षा करें, फिर दोबारा चलाएँ `azd ai agent show --output json` और `azd ai agent doctor` |
| Foundry क्लस्टर तक नहीं पहुँच सकता | `foundry-router` में लोड बैलेंसर IP है, इनबाउंड नियम उससे मेल खाता है, और क्षेत्र ज्ञात समस्याओं की सूची में नहीं है |
| AKS सेटिंग को `azd` | द्वारा पहचाना नहीं गया है `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` आपने सेट किया है **उस** शेल में, और आपका `microsoft.foundry` एक्सटेंशन BYO AKS का समर्थन करता है (आधिकारिक उदाहरण में बताया गया है कि मानक बंडल में अभी प्रीव्यू क्षमता शामिल न हो) |
| `kubectl` गलत क्लस्टर दिखाता है या आपसे साइन इन करने को कहता है | `KUBECONFIG` इस शेल में पाठ की फ़ाइल की ओर संकेत करता है **इस शेल में**. चलाएँ `kubectl config current-context`फिर चलाएँ `kubelogin convert-kubeconfig -l azurecli` दोबारा |

गहन निदान के लिए आधिकारिक
[समस्या निवारण मार्गदर्शिका](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
देखें।

पुल-अनुरोध मूल्यांकन गेट, स्मोक टेस्ट और एजेंट संस्करणों के चरणबद्ध प्रचार के लिए देखें
[पाठ 13: CI/एजेंट के लिए CD](../lesson-13-agent-cicd/README.md).

पुल-अनुरोध मूल्यांकन गेट, स्मोक टेस्ट और एजेंट संस्करणों के चरणबद्ध प्रचार के लिए देखें
[पाठ 13: CI/एजेंट के लिए CD](../lesson-13-agent-cicd/README.md).

---

## 9. सफ़ाई करें

AKS नोड, रजिस्ट्री, स्टोरेज और मॉडल डिप्लॉयमेंट तब तक पैसे खर्च करते रहेंगे जब तक आप
उन्हें हटा नहीं देते। काम पूरा होने पर अपने संगठन की स्वीकृत प्रक्रिया का पालन करें, उदाहरण के लिए, उस
संसाधन समूह को हटाकर जिसमें Foundry संसाधन हैं:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

यदि आपने इस पाठ के लिए AKS क्लस्टर बनाया था, तो उसे अलग से हटाएँ और स्थानीय
kubeconfig भी हटाएँ, ताकि क्लस्टर के कोई क्रेडेंशियल पीछे न छूटें। ऐसे संसाधन न हटाएँ जिनके आप मालिक नहीं हैं।

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## ऑफ़लाइन हिस्सों का परीक्षण करें

रिपॉज़िटरी के रूट से:

```bash
python -m unittest -v tests.test_aks_hosting
```

परीक्षण हर पूर्व-जाँच आवश्यकता की पुष्टि करते हैं (और यह भी कि हर जाँच विफल हो सकती है); Azure CLI और
ARM REST प्रॉपर्टी की वर्तनी, रिपोर्ट में संसाधन ID कभी न छपने, मैनिफ़ेस्ट की अनिवार्य शर्तें
(AKS से कनेक्ट होने, कंटेनर डिप्लॉय करने, किसी `codeConfiguration`)के बिना, और एजेंट के शुरू होकर जवाब देने की पुष्टि करते हैं
`/readiness` इन-प्रोसेस। CI मैनिफ़ेस्ट पर `azd ai agent doctor --local-only` भी चलाता है।

---

## व्यावहारिक अभ्यास

1. **गलती पहचानें.** का आउटपुट सहेजें `az aks show` किसी परीक्षण क्लस्टर के लिए और प्रीफ़्लाइट चलाएँ।
   हर विफल जाँच को ठीक करें, या समझाएँ कि मौजूदा क्लस्टर पर आप उसे क्यों नहीं बदल सकते।
2. **होस्ट चुनें.** के लिए (a) हैकाथॉन डेमो, (b) ऐसा बैंक जिसकी नीति के अनुसार सभी कंप्यूट
   उसकी अपनी सदस्यता के Kubernetes के भीतर होने चाहिए, और (c) ऐसी टीम जिसके पास Kubernetes विशेषज्ञता नहीं है, यह तय करें कि
   Foundry-प्रबंधित होस्टिंग चुननी है या अपना AKS क्लस्टर, और अपने चयन का तर्क दें।
3. **मैनिफ़ेस्ट पढ़ें.** में `azure.yaml`वह पंक्ति ढूँढ़ें जो तय करती है कि एजेंट कहाँ चलता है। यदि आप उसे हटा दें तो उसी
   का क्या `azure.yaml` होगा?
4. **पहचानों का मानचित्र बनाएँ.** हर चरण के लिए (इमेज पुल, सेशन स्नैपशॉट, मॉडल कॉल,
   Foundry एक्सटेंशन इंस्टॉल करना)—उस कार्य को करने वाली पहचान का नाम बताएँ।
5. **Lesson 4 के एजेंट को रूपांतरित करें.** Lesson 4 के `azure.yaml` में क्या बदलना होगा ताकि
   उसका एजेंट AKS पर डिप्लॉय हो, और Lesson 4 की कौन-सी सुविधाएँ खो जाएँगी?

---

## संसाधन

- [अपने AKS क्लस्टर पर होस्टेड एजेंट (प्रीव्यू)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [त्वरित शुरुआत: AKS पर होस्टेड एजेंट डिप्लॉय करें (प्रीव्यू)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [पूर्वापेक्षाएँ और AKS आवश्यकताएँ (प्रीव्यू)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [आर्किटेक्चर और संसाधन (प्रीव्यू)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [सुविधाओं की उपलब्धता और सीमाएँ (प्रीव्यू)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS के लिए नेटवर्क और फ़ायरवॉल नियम कॉन्फ़िगर करें (प्रीव्यू)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [अपने AKS क्लस्टर पर होस्टेड एजेंट के लिए संसाधन मैन्युअल रूप से तैयार करें](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [अपने AKS क्लस्टर पर होस्टेड एजेंट की समस्या निवारण करें](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [आधिकारिक उदाहरण: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service में होस्टेड एजेंट](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service दस्तावेज़](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->