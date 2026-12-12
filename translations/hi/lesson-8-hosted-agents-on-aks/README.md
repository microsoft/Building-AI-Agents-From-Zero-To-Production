# पाठ 8: अपने AKS क्लस्टर पर होस्ट किए गए एजेंट (पूर्वावलोकन)

पाठ [पाठ 4](../lesson-4-agentdeployment/README.md) में आपने होस्ट किया गया एजेंट परिनियोजित किया था और Microsoft
Foundry ने उसे आपके लिए चलाया था। [पाठ 5](../lesson-5-hosted-agents-production/README.md) में आपने
उसे नियंत्रित करना सीखा। कई टीमों के लिए वहीं रुकना सही होता है।

कुछ संगठनों की एक और आवश्यकता होती है: **एजेंट वर्कलोड उनके द्वारा पहले से संचालित
Kubernetes की सीमा के भीतर चलने चाहिए**, अपने नेटवर्किंग, नीतियों, निगरानी और
क्षमता नियोजन के साथ। Foundry का **अपने AKS क्लस्टर पर होस्ट किया गया एजेंट** फ़ीचर, जिसे
**अपना AKS लाएँ (BYO AKS)**, भी कहा जाता है, इसी स्थिति के लिए बनाया गया है। आपका एजेंट आपके स्वामित्व वाले Azure
Kubernetes Service (AKS) क्लस्टर पर चलता है, और **Foundry Agent Service ही वह स्थान बना रहता है जहाँ
आप इसे परिनियोजित, संस्करणित और आमंत्रित करते हैं**.

> **पूर्वावलोकन.** अपने AKS क्लस्टर पर होस्ट किया गया एजेंट **सार्वजनिक पूर्वावलोकन में है**. Microsoft Azure के पूर्वावलोकनों के लिए
> [पूरक उपयोग की शर्तें](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> लागू होती हैं, फ़ीचर सेट बदल सकता है, और Microsoft के अपने नमूने को *नहीं* एक
> उत्पादन के लिए तैयार टेम्पलेट बताया गया है। इसके लिए ऐसी सदस्यता और क्षेत्र भी चाहिए जो
> पूर्वावलोकन के लिए सक्षम हों। AKS नोड, मॉडल परिनियोजन, कंटेनर रजिस्ट्री, स्टोरेज और टेलीमेट्री—सभी पर
> **Azure शुल्क लगते हैं**.

> **इस रिपॉज़िटरी में क्या सत्यापित किया गया है.** इस पाठ के प्रीफ़्लाइट टूल, नमूना एजेंट,
> मैनिफ़ेस्ट और परीक्षणों की जाँच ऑफ़लाइन CI चेक से की जाती है, जिनके लिए Azure खाते की ज़रूरत नहीं होती।
> कंटेनर इमेज स्थानीय रूप से बनाई गई थी: `/readiness` ने HTTP 200 लौटाया और Docker हेल्थ
> चेक पास हुआ। GitHub-होस्ट किया गया वर्कफ़्लो अभी तक नहीं चला है।
> प्रावधान, परिनियोजन और क्लस्टर-सत्यापन के चरण Microsoft Learn और
> आधिकारिक नमूने का अनुसरण करते हैं, लेकिन इस पाठ में इन्हें **शुरू से अंत तक नहीं चलाया गया है**: इनके लिए पूर्वावलोकन-सक्षम
> सदस्यता और शुल्क वाले AKS नोड चाहिए। विशेष रूप से, `gpt-5.1` के साथ परिनियोजन
> `FoundryChatClient` इस पाठ का चयन है; आधिकारिक नमूने में `gpt-oss-120b`का उपयोग होता है।
> [फ़ीचर उपलब्धता लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> देखकर किसी फ़ीचर के आधार पर योजना बनाने से पहले उसकी मौजूदा स्थिति जाँचें।

## सीखने के उद्देश्य

इस पाठ के अंत तक आप ये काम कर सकेंगे:

- तय करना कि एजेंट को **अपने AKS क्लस्टर पर** होस्ट करना है या Foundry-प्रबंधित होस्टिंग पर।
- समझाना कि **कौन क्या संचालित करता है** (—Foundry, आप और Azure—) और कौन-सी **पहचानें** शामिल हैं।
- उन पूर्वावलोकन **सीमाओं की सूची बनाना** जो निर्माण से पहले आपके डिज़ाइन को प्रभावित करती हैं।
- **AKS क्लस्टर को** चलाए जा सकने वाले प्रीफ़्लाइट टूल से दस्तावेज़ीकृत आवश्यकताओं के विरुद्ध जाँचना।
- ऐसा `azure.yaml` पढ़ना जो Foundry प्रोजेक्ट को क्लस्टर से जोड़ता है और **कंटेनर**
  में होस्ट किए गए एजेंट को परिनियोजित करता है।
- एजेंट को परिनियोजित करना, आमंत्रित करना और उसकी निगरानी करना, और यह जानना कि किन हिस्सों की निगरानी आपको स्वयं करनी होगी।

---

## पूर्वापेक्षाएँ

1. पूरा किया हुआ [पाठ 4](../lesson-4-agentdeployment/README.md) (आप जानते हैं कि होस्ट किया गया एजेंट क्या होता है)
   और पढ़ चुके हैं [पाठ 5](../lesson-5-hosted-agents-production/README.md).
2. ऐसी Azure सदस्यता और क्षेत्र जो **BYO AKS पूर्वावलोकन के लिए सक्षम हों**. Foundry को
   सहायक पहचानें और भूमिका असाइनमेंट बनाने देने के लिए, आपके खाते को **Owner**, या
   **Contributor** के साथ **Role Based Access Control Administrator**, की सदस्यता-स्तरीय भूमिका चाहिए।
   कोई व्यवस्थापक इन्हें पहले से भी प्रावधानित कर सकता है; देखें
   [संसाधनों को मैन्युअल रूप से तैयार करना](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. एक `gpt-5.1` Global Standard परिनियोजन और AKS एजेंट नोड पूल के लिए कोटा।
4. स्थानीय टूल: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 या बाद का संस्करण**, Python 3.13,
   `kubectl` और Azure `kubelogin`.
5. वे एक्सटेंशन जिनका पूर्वावलोकन उपयोग करता है:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

इस पाठ के ऑफ़लाइन हिस्सों के लिए (प्रीफ़्लाइट टूल और परीक्षण) आपको केवल पाठ की
रिपॉज़िटरी रूट से निर्भरताएँ चाहिए (`python -m pip install -r requirements.txt`).

---

## 1. अपने AKS क्लस्टर पर एजेंट क्यों होस्ट करें?

इसे यह चुनने जैसा समझें कि **कम्प्यूट कहाँ चलता है**. एजेंट कोड, Responses प्रोटोकॉल और
एजेंट को कॉल करने का तरीका वही रहता है। केवल नीचे की मशीनों का मालिक बदलता है।

| चुनें... | कब |
|---|---|
| **Foundry-प्रबंधित होस्टिंग** (पाठ 4 और 5) | आप न्यूनतम परिचालन कार्य चाहते हैं। Microsoft होस्टिंग इन्फ़्रास्ट्रक्चर चलाता है। यह डिफ़ॉल्ट विकल्प है और इसमें सबसे अधिक फ़ीचर हैं। |
| **आपका अपना AKS क्लस्टर** (यह पाठ) | नीति के अनुसार वर्कलोड आपकी Kubernetes सीमा में चलने चाहिए; आपके पास पहले से AKS शासन, नेटवर्किंग, निगरानी और क्षमता संबंधी प्रक्रियाएँ हैं; या एजेंट कम्प्यूट के लिए आपको ग्राहक-प्रबंधित नेटवर्किंग, पहचानें, स्टोरेज और रजिस्ट्री चाहिए। |

ज़िम्मेदारी **साझा है**:

| Microsoft प्रबंधित करता है | आप प्रबंधित करते हैं |
|---|---|
| Foundry Agent Service और इसके API | AKS क्लस्टर, नोड पूल, Kubernetes संस्करण और नोड इमेज |
| आपके क्लस्टर में इंस्टॉल किए गए Foundry घटकों को परिनियोजित करना और अपडेट करना | वर्चुअल नेटवर्क, DNS, रूट, फ़ायरवॉल और निजी एंडपॉइंट |
| एजेंट ऑर्केस्ट्रेशन और प्रमाणीकृत आह्वान रूटिंग | प्रबंधित पहचानें, भूमिका असाइनमेंट, स्टोरेज और Azure Container Registry |
| Foundry सेवा की स्थिति | एजेंट कोड, कंटेनर इमेज, क्लस्टर क्षमता और आपकी अपनी निगरानी |

> **मुख्य बात:** BYO AKS **संचालन की ज़िम्मेदारियाँ** आपको सौंपता है। यदि आपकी टीम में कोई नोड
> इमेज पैच करने और नोड पूल का आकार तय करने को तैयार नहीं है, तो Foundry-प्रबंधित होस्टिंग चुनें।

---

## 2. यह कैसे काम करता है

Foundry ही **सेवा का प्रवेश-बिंदु बना रहता है**. एजेंट आपके क्लस्टर के एक
समर्पित, सैंडबॉक्स किए गए नोड पूल में Kubernetes वर्कलोड के रूप में चलता है। Foundry द्वारा इंस्टॉल किए गए घटक (एक AKS एक्सटेंशन)
एजेंट परिनियोजनों को Kubernetes संसाधनों में बदलते हैं और अनुरोधों को उन तक रूट करते हैं।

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

पाँच पहचानें ज़िम्मेदारियों को अलग रखती हैं। यह जानने से कि कौन-सी पहचान क्या है, घंटों की
डिबगिंग बच सकती है:

| पहचान | उद्देश्य |
|---|---|
| **आप (ऑपरेटर)** | होस्टिंग कॉन्फ़िगरेशन बनाते हैं और एजेंट परिनियोजित करते हैं। चल रहे एजेंट द्वारा इसका उपयोग नहीं किया जाता। |
| **होस्टिंग प्रबंधित पहचान** | Foundry इसका उपयोग आपके क्लस्टर में Foundry घटकों को इंस्टॉल और प्रबंधित करने के लिए करता है। |
| **वर्कलोड प्रबंधित पहचान** | एजेंट वर्कलोड द्वारा सेशन स्नैपशॉट स्टोरेज तक पहुँचने के लिए उपयोग की जाती है। |
| **AKS kubelet पहचान** | जब नोड Azure Container Registry से आपकी एजेंट इमेज खींचता है, तब यह उसे प्रमाणीकृत करती है। एजेंट कंटेनर अपनी इमेज स्वयं नहीं खींचता। |
| **एजेंट इंस्टेंस पहचान** | परिनियोजित एजेंट की पहचान। इसे आपके **मॉडल**. |

एजेंट सेशन को निलंबित और फिर से शुरू करने के लिए, हर सेशन की होम डायरेक्टरी को एक
स्टोरेज खाते **में संग्रहीत करके संग्रहित किया जाता है, जिसका स्वामित्व**. आपके पास होता है। Microsoft इसकी सामग्री प्रबंधित करता है; इसे बदला या हटाया जा सकता है
बिना सूचना के। इसे प्लेटफ़ॉर्म स्थिति मानें, अपना डेटा रखने की जगह नहीं।

पूरा [आर्किटेक्चर लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
नेटवर्क प्रवाह, आंतरिक TLS और प्रमाणपत्र प्रबंधन के लिए पढ़ें।

---

## 3. निर्माण से पहले सीमाएँ जाँचें

होस्ट किए गए एजेंट के कई फ़ीचर, दोनों होस्टिंग विकल्पों में एक जैसे काम करते हैं, लेकिन सभी नहीं। इन
अंतर को ध्यान में रखकर योजना बनाएँ (दिसंबर 2026 के पूर्वावलोकन की स्थिति के अनुसार; हमेशा
[फ़ीचर उपलब्धता लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**में स्थिति फिर से जाँचें।:**

- **पूर्वावलोकन में समर्थित नहीं.** पाठ 4 का `azure.yaml` उपयोग करता है `codeConfiguration`. AKS पर आपको
  इसके बजाय **कंटेनर इमेज** देनी होगी; इसी वजह से इस पाठ का अपना
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot और Teams पर सीधे प्रकाशित करना।
- सेशन कम्प्यूट कमांड और सामने लाए गए सेशन पोर्ट।
- एग्रेस के लिए Azure Policy शासन, स्टार्टअप मेमोरी स्नैपशॉट और निजी स्किल कैटलॉग।
- यह **Microsoft Copilot harness**. प्रॉम्प्ट एजेंटों के लिए रनटाइम है (देखें
  [पाठ 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  इसलिए यह यहाँ लागू नहीं होता।

**उपलब्ध, लेकिन कुछ अंतर के साथ:**

- समवर्ती सेशन निर्भर करते हैं **आपके नोड पूल की क्षमता पर**, न कि प्लेटफ़ॉर्म की किसी निश्चित सीमा पर।
- नेटवर्क एग्रेस नीति उपलब्ध है, लेकिन सीक्रेट-समर्थित हेडर शामिल नहीं हैं।
- Terraform, **स्टैंडअलोन** Terraform के रूप में काम करता है, लेकिन इसके ज़रिए नहीं `azd`.
- तृतीय-पक्ष रजिस्ट्रियाँ (JFrog, Harbor) Kubernetes क्रेडेंशियल प्रोवाइडर के ज़रिए काम करती हैं, जिसे आप
  नोड पर इंस्टॉल करते हैं।

**ज्ञात समस्या:** Japan West, Poland Central, Switzerland West, UK West और West Central US में,
Foundry से आपके क्लस्टर तक ट्रैफ़िक **सार्वजनिक** नेटवर्क का उपयोग करता है, भले ही कस्टम वर्चुअल
नेटवर्क हो।

---

## 4. चरण 1: अपना क्लस्टर जाँचें

लगभग सही क्लस्टर में विफलता का पता देर से और धीरे चलता है। पूर्वावलोकन में विशिष्ट सेटिंग्स चाहिए, इसलिए
पहले उन्हें जाँचें। इस पाठ में [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)शामिल है, एक छोटा टूल जो
के आउटपुट को पढ़ता है `az aks show` और हर दस्तावेज़ीकृत आवश्यकता को इनमें से किसी एक के रूप में बताता है: **पास**, **विफल**
या **चेतावनी**.

| क्षेत्र | आवश्यकता |
|---|---|
| क्लस्टर | AKS **Standard** (Automatic नहीं), Kubernetes **1.31 या बाद का संस्करण**, प्रबंधित पहचान (सर्विस प्रिंसिपल नहीं) |
| नेटवर्किंग | **Azure CNI Overlay** या **Azure CNI Pod Subnet**, के साथ **नेटवर्क नीति** सक्षम हो (kubenet और Azure CNI Node Subnet विफल होंगे) |
| पहचान | **OIDC issuer** और **Workload Identity** सक्षम हों |
| एजेंट पूल | Azure Linux पर एक समर्पित **User** पूल, जिसमें **हो** कम-से-कम एक नोड, नोड इमेज **`KataVmIsolation`**, या बाद का संस्करण, और लेबल `AKSAzureLinux-V3katagen2-202608.14.0` हो `agents.ai.azure.com/sandbox-node=true` |
| स्थिति | क्लस्टर **और** एजेंट पूल—दोनों की रिपोर्ट `Succeeded` |
| क्षेत्र | क्लस्टर उसी **क्षेत्र** में हो जिसमें Foundry खाता है, और उसी सदस्यता में हो |

इसे अपने क्लस्टर पर चलाएँ (केवल पढ़ने के लिए; यह सिर्फ़ कॉल करता है `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

या इसे सहेजे गए आउटपुट पर चलाएँ—Azure तक पहुँच के बिना:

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

जब कुछ भी विफल नहीं होता, तब निकास कोड `0` होता है, `1` जब कोई आवश्यकता विफल होती है, तब `2` और जब क्लस्टर
को पढ़ा नहीं जा सकता, तब—इसलिए आप इसे पाइपलाइन में इस्तेमाल कर सकते हैं। यह सदस्यता या संसाधन ID कभी प्रिंट नहीं करता।

> **सभी जाँचों में पास होना आवश्यक है, लेकिन पर्याप्त नहीं.** यह टूल नेटवर्किंग और
> फ़ायरवॉल नियमों, अनुमतियों, कोटा या पूर्वावलोकन सक्षम होने की जाँच नहीं करता।

क्या आपके पास संगत क्लस्टर नहीं है? आधिकारिक नमूना रिपॉज़िटरी में
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
एक `provision_aks` स्क्रिप्ट शामिल है जो क्लस्टर बनाती है (Azure CNI Overlay, OIDC, Workload Identity
और Kata सैंडबॉक्स पूल के साथ)पहले योजना की समीक्षा करने के लिए इसे `-Apply` के बिना एक बार चलाएँ, फिर
परिणाम पर प्रीफ़्लाइट चलाएँ।

---

## 5. चरण 2: नेटवर्किंग और अनुमतियों की योजना बनाएँ

Foundry को आपके क्लस्टर तक पहुँचना होगा और आपके एजेंटों को अपनी निर्भरताओं तक। इन
[नेटवर्क और फ़ायरवॉल नियमों](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**पर** प्रावधान करने से पहले काम करें। अक्सर सबसे अधिक मायने रखने वाले बिंदु:

- **इनबाउंड.** Foundry क्लस्टर में मौजूद `foundry-router` सेवा तक पहुँचता है। निजी
  नेटवर्किंग के साथ, Foundry के प्रत्यायोजित सबनेट से TCP 443 की अनुमति दें (के लिए `/27` या इससे बड़ा सबनेट
  प्रत्यायोजित किया गया हो `Microsoft.App/environments`) इसके आंतरिक लोड बैलेंसर तक। यदि आपका Foundry
  खाता निजी वर्चुअल नेटवर्क इंजेक्शन का उपयोग नहीं करता (और नीचे दिए गए ज्ञात समस्या वाले क्षेत्रों में है, तो),
  Foundry इसके बजाय **सार्वजनिक** लोड बैलेंसर का उपयोग करता है: उसके IP पर TCP 443 की अनुमति
  `AzureMachineLearning` सेवा टैग (`AzureCloud` East US 2 और Sweden Central में दें)और उसके सामने ऐसा प्रॉक्सी या वेब एप्लिकेशन फ़ायरवॉल
  न रखें जो TLS समाप्त करता हो।
- **आउटबाउंड.** AKS एक्सटेंशन, Microsoft Container Registry, Microsoft Entra ID,
  अपनी रजिस्ट्री, सेशन स्नैपशॉट स्टोरेज, टेलीमेट्री और अपने Foundry एंडपॉइंट तक पहुँच की अनुमति दें। इन पर
  TLS निरीक्षण लागू न करें: AKS कंट्रोल प्लेन, Microsoft Container Registry या Entra साइन-इन।
- **इन एंडपॉइंट को ब्लॉक करने से प्रावधान या एक्सटेंशन अपडेट का समय समाप्त हो सकता है**, इसलिए
  अटका हुआ `azd provision` अक्सर फ़ायरवॉल की समस्या होती है।

---

## 6. चरण 3: एजेंट और मैनिफ़ेस्ट पढ़ें

नमूना जानबूझकर छोटा रखा गया है, ताकि **होस्टिंग** इस पाठ का विषय हो, एजेंट नहीं।

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** एक सामान्य Microsoft Agent Framework एजेंट है, जिसे
`ResponsesHostServer`द्वारा सर्व किया जाता है—बिल्कुल पाठ 4 की तरह। इसमें केवल एक टूल जोड़ा गया है,
`describe_runtime`जो उस प्रक्रिया के बारे में तथ्य बताता है जो (होस्ट नाम, Python संस्करण
और यह कि Kubernetes सेवा वेरिएबल मौजूद हैं या नहीं—का उत्तर देती है।)निर्देश मॉडल को रिपोर्ट करने के लिए कहते हैं
केवल वही जो टूल लौटाता है, इसलिए एजेंट कभी *दावा नहीं करता* कि वह प्रमाण के बिना AKS पर चलता है।

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** इमेज बनाता है। होस्टेड-एजेंट इमेज को सुनना चाहिए
पोर्ट **8088** पर और जवाब देना चाहिए `/readiness`पर, जैसा Lesson 4 का एजेंट करता है।

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** वह जगह है जहाँ BYO AKS दिखाई देता है। तीन बातें मायने रखती हैं:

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

- `agentHosting.clusterResourceId` बताता है `azd` कि Foundry प्रोजेक्ट को किस क्लस्टर से जोड़ा जाए।
  इसके बिना, `azd` यह कनेक्शन नहीं बनाता। (यदि आप Foundry संसाधन
  Azure पोर्टल में बनाते हैं और चुनते हैं **Connected AKS cluster**, तो पोर्टल कनेक्शन बना देता है और आप
  इस ब्लॉक को हटा सकते हैं।)
- `docker` के साथ `remoteBuild: true` एक **कंटेनर**. को तैनात करता है। कोई `codeConfiguration`,
  नहीं है, क्योंकि AKS पर स्रोत से तैनाती समर्थित नहीं है।
- मॉडल परिनियोजन है `gpt-5.1`, जो इस कोर्स का मानक है। आधिकारिक Microsoft नमूना उपयोग करता है
  `gpt-oss-120b` और इसके लिए क्लाइंट लाइब्रेरी बदलता है; यह नमूना वही
  `FoundryChatClient` रखता है जो कोर्स के बाकी हिस्से में है।

> **ध्यान दें.** Foundry खाता और AKS क्लस्टर **एक ही क्षेत्र** और एक ही
> सदस्यता में होने चाहिए। इसे सेट करें `AZURE_LOCATION` क्लस्टर के क्षेत्र पर।

---

## 7. चरण 4: प्रावधान करें और तैनात करें

इन्हें यहाँ से चलाएँ `lesson-8-hosted-agents-on-aks`. इनसे बिल योग्य संसाधन बनते हैं। बदलें
प्लेसहोल्डर को अपने मानों से और **उन्हें कभी कमिट न करें**; `azd` पर्यावरण के मानों को
Git द्वारा अनदेखे `.azure/` फ़ोल्डर में रखता है।

**1. उस शेल में प्रीव्यू सक्षम करें जहाँ `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. एक वातावरण बनाएँ और उसे अपने क्लस्टर से जोड़ें:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundry का प्रावधान करें (खाता, प्रोजेक्ट, मॉडल और AKS कनेक्शन), फिर एजेंट तैनात करें:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

तब आगे बढ़ें जब JSON में यह शामिल हो `instance_identity.principal_id`. यह है **एजेंट इंस्टेंस की
पहचान** चरण 2 से।

**4. एजेंट को मॉडल तक पहुँच दें.** एक्सटेंशन आपके लिए यह भूमिका असाइन नहीं करता। उपयोग करें
का **एजेंट इंस्टेंस** प्रिंसिपल, होस्टिंग या वर्कलोड पहचान का नहीं, और इसका स्कोप उस
Foundry खाते तक सीमित रखें जिसमें मॉडल परिनियोजन होस्ट किया गया है:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. तत्परता जाँचें और एजेंट से बात करें:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

दूसरे जवाब में यह शामिल होना चाहिए `ORCHID`, जो दिखाता है कि Foundry सत्र ने
बातचीत को बनाए रखा। `azd ai agent doctor` मॉडल कॉल की जाँच नहीं करता, इसलिए invoke ही असली परीक्षण है।
भूमिका असाइनमेंट लागू होने में कुछ मिनट लग सकते हैं; यदि पहली कॉल
प्राधिकरण त्रुटि के साथ विफल हो, तो प्रतीक्षा करें और फिर प्रयास करें।

---

## 8. चरण 5: सत्यापित करें और संचालन करें

इस्तेमाल करें **केवल-पढ़ने वाले** कमांड, यह देखने के लिए कि Foundry ने आपके एजेंट को कैसे रखा है। Foundry इन
संसाधनों का प्रबंधन करता है, इसलिए बस देखें, उन्हें बदलें नहीं।

तीनों Kubernetes टूल (`az aks get-credentials`, `kubelogin` और `kubectl`) को एक ही का उपयोग करना चाहिए
एक ही **kubeconfig फ़ाइल**. इस पाठ में एक अलग फ़ाइल का उपयोग किया गया है, ताकि कमांड आपके
अन्य क्लस्टर संदर्भों को न बदल सकें, और इसे सेट किया गया है `KUBECONFIG` ताकि हर टूल इसे ढूँढ़ सके। एक पर्यावरण चर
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

नेमस्पेस सूची में देखें `foundry-system` और अपने प्रोजेक्ट का नेमस्पेस।
`foundry-router` सेवा में लोड बैलेंसर IP होना चाहिए (नहीं `<pending>`) और उसका पॉड
होना चाहिए `Ready`. `.azure/` फ़ोल्डर Git द्वारा अनदेखा किया जाता है, इसलिए kubeconfig कभी कमिट में शामिल नहीं होगा।

Foundry के ज़रिए एजेंट के अपने लॉग देखें, इसके लिए `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

द्वारा प्रिंट किया गया सत्र ID इस्तेमाल करें। AKS पर, ऑब्ज़र्वेबिलिटी की दो परतें होती हैं। Foundry रिकॉर्ड करता है **सेवा-पक्ष के इनवोकेशन ट्रेस** को
आपके प्रोजेक्ट से जुड़े Application Insights संसाधन में। **आप** नोड,
Kubernetes, नेटवर्क, रजिस्ट्री और स्टोरेज की स्थिति, तथा आपके द्वारा चलाए जाने वाले किसी भी OpenTelemetry कलेक्टर के लिए ज़िम्मेदार हैं।

**समस्या निवारण**

| लक्षण | जाँचें |
|---|---|
| `azd provision` या एक्सटेंशन इंस्टॉल होने में समय-सीमा समाप्त हो जाती है | AKS एक्सटेंशन और Microsoft Container Registry एंडपॉइंट के लिए आउटबाउंड नियम |
| `azd provision` अनुमति त्रुटि के साथ विफल होता है | आपको Owner, या Contributor के साथ Role Based Access Control Administrator की आवश्यकता है। अन्यथा किसी व्यवस्थापक से [संसाधनों को मैन्युअल रूप से तैयार करने के लिए कहें](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| मॉडल प्राधिकरण त्रुटि के साथ Invoke विफल होता है | भूमिका इस पर असाइन की गई है **एजेंट इंस्टेंस** प्रिंसिपल और इसका स्कोप **मॉडल होस्ट करने वाले खाते तक सीमित है**; लागू होने की प्रतीक्षा करें |
| अभी तक `instance_identity.principal_id` नहीं | परिनियोजन अभी पूरा नहीं हुआ है। प्रतीक्षा करें, फिर दोबारा चलाएँ `azd ai agent show --output json` और `azd ai agent doctor` |
| Foundry क्लस्टर तक नहीं पहुँच पा रहा है | `foundry-router` में लोड बैलेंसर IP है, इनबाउंड नियम उससे मेल खाता है, और क्षेत्र ज्ञात समस्याओं की सूची में नहीं है |
| AKS सेटिंग को पहचाना नहीं गया `azd` | आपने सेट किया है `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` में **उस** शेल में, और आपका `microsoft.foundry` एक्सटेंशन BYO AKS का समर्थन करता है (आधिकारिक नमूने में उल्लेख है कि मानक बंडल में अभी प्रीव्यू क्षमता शामिल न भी हो) |
| `kubectl` गलत क्लस्टर दिखाता है या आपसे साइन इन करने को कहता है | `KUBECONFIG` इस पाठ की फ़ाइल की ओर इंगित करता है **इस शेल में**. चलाएँ `kubectl config current-context`, फिर चलाएँ `kubelogin convert-kubeconfig -l azurecli` फिर से |

गहन निदान के लिए आधिकारिक
[समस्या निवारण मार्गदर्शिका](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
देखें।

पुल रिक्वेस्ट मूल्यांकन गेट, स्मोक टेस्ट और एजेंट संस्करणों के चरणबद्ध प्रमोशन के लिए देखें
[पाठ 13: एजेंटों के लिए CI/और CD](../lesson-13-agent-cicd/README.md).

पुल रिक्वेस्ट मूल्यांकन गेट, स्मोक टेस्ट और एजेंट संस्करणों के चरणबद्ध प्रमोशन के लिए देखें
[पाठ 13: एजेंटों के लिए CI/और CD](../lesson-13-agent-cicd/README.md).

---

## 9. सफ़ाई करें

AKS नोड, रजिस्ट्री, स्टोरेज और मॉडल परिनियोजन तब तक पैसे खर्च करते रहेंगे जब तक आप उन्हें
हटा नहीं देते। काम पूरा होने पर, अपने संगठन की स्वीकृत प्रक्रिया का पालन करें, उदाहरण के लिए Foundry संसाधनों वाले
रिसोर्स ग्रुप को हटाकर:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

यदि आपने इस पाठ के लिए AKS क्लस्टर अलग से बनाया है, तो उसे भी हटाएँ और स्थानीय
kubeconfig हटा दें, ताकि क्लस्टर क्रेडेंशियल पीछे न छूटें। ऐसे संसाधन न हटाएँ जिनके आप मालिक नहीं हैं।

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

परीक्षण हर पूर्व-जाँच आवश्यकता की जाँच करते हैं (और यह भी कि हर एक विफल हो सकती है); Azure CLI और
ARM REST प्रॉपर्टी की वर्तनी, रिपोर्ट में संसाधन ID कभी न छपने की जाँच, मेनिफ़ेस्ट के अपरिवर्तनीय नियमों की जाँच
(AKS को जोड़ता है, कंटेनर तैनात करता है, कोई `codeConfiguration`)नहीं, और यह जाँच कि एजेंट शुरू होकर जवाब देता है
`/readiness` प्रक्रिया के भीतर। CI यह भी चलाता है `azd ai agent doctor --local-only` मेनिफ़ेस्ट पर।

---

## व्यावहारिक अभ्यास

1. **गलती पहचानें.** का आउटपुट सहेजें `az aks show` किसी परीक्षण क्लस्टर के लिए और प्रीफ़्लाइट चलाएँ।
   हर विफल जाँच ठीक करें, या समझाएँ कि मौजूदा क्लस्टर पर उसे बदलना आपके लिए संभव क्यों नहीं है।
2. **होस्ट चुनें.** के लिए (a) हैकाथॉन डेमो, (b) ऐसा बैंक जिसकी नीति के अनुसार सारी कंप्यूटिंग
   उसकी अपनी सदस्यता के Kubernetes के भीतर होनी चाहिए, और (c) Kubernetes विशेषज्ञता के बिना किसी टीम के लिए, तय करें कि
   Foundry-प्रबंधित होस्टिंग और अपने AKS क्लस्टर में से क्या चुनेंगे, और उसका औचित्य बताएँ।
3. **मेनिफ़ेस्ट पढ़ें.** में `azure.yaml`, वह पंक्ति खोजें जो तय करती है कि एजेंट कहाँ चलता है। यदि आप उसे हटा दें, तो उसी
   का क्या `azure.yaml` होगा?
4. **पहचानों का मानचित्र बनाएँ.** हर चरण के लिए (इमेज पुल, सत्र स्नैपशॉट, मॉडल कॉल, Foundry एक्सटेंशन इंस्टॉल करना
   के लिए)बताएँ कि उसे कौन-सी पहचान निष्पादित करती है।
5. **Lesson 4 के एजेंट को रूपांतरित करें.** Lesson 4 के `azure.yaml` में आपको क्या बदलना होगा, ताकि
   उसका एजेंट AKS पर तैनात हो, और Lesson 4 की कौन-सी सुविधाएँ आप खो देंगे?

---

## संसाधन

- [अपने AKS क्लस्टर पर होस्टेड एजेंट (प्रीव्यू)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [त्वरित प्रारंभ: AKS पर होस्टेड एजेंट तैनात करें (प्रीव्यू)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [पूर्वापेक्षाएँ और AKS आवश्यकताएँ (प्रीव्यू)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [आर्किटेक्चर और संसाधन (प्रीव्यू)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [सुविधा उपलब्धता और सीमाएँ (प्रीव्यू)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS के लिए नेटवर्क और फ़ायरवॉल नियम कॉन्फ़िगर करें (प्रीव्यू)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [अपने AKS क्लस्टर पर होस्टेड एजेंटों के लिए संसाधन मैन्युअल रूप से तैयार करें](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [अपने AKS क्लस्टर पर होस्टेड एजेंटों की समस्या का निवारण करें](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [आधिकारिक नमूना: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service में होस्टेड एजेंट](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service दस्तावेज़](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->