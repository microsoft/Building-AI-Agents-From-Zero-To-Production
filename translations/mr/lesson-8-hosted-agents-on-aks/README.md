# धडा 8: तुमच्या स्वतःच्या AKS क्लस्टरवर होस्ट केलेले एजंट (पूर्वावलोकन)

मध्ये [धडा 4](../lesson-4-agentdeployment/README.md) तुम्ही होस्ट केलेला एजंट तैनात केला आणि Microsoft
Foundry ने तो तुमच्यासाठी चालवला. मध्ये [धडा 5](../lesson-5-hosted-agents-production/README.md) तुम्ही
त्याचे प्रशासन कसे करायचे ते शिकलात. अनेक टीम्ससाठी इथेच थांबणे योग्य असते.

काही संस्थांची आणखी एक आवश्यकता असते: **एजंट वर्कलोड्स त्यांनी आधीपासून चालवत असलेल्या
Kubernetes सीमेमध्ये चालले पाहिजेत**, त्यांच्या स्वतःच्या नेटवर्किंग, धोरणे, मॉनिटरिंग आणि
क्षमता नियोजनासह. Foundry चे **तुमच्या स्वतःच्या AKS क्लस्टरवर होस्ट केलेला एजंट** या वैशिष्ट्याला असेही म्हणतात
**तुमचा स्वतःचा AKS वापरा (BYO AKS)**, हे या परिस्थितीसाठी बनवले आहे. तुमचा एजंट तुमच्या मालकीच्या Azure
Kubernetes Service (AKS) क्लस्टरवर चालतो आणि **Foundry Agent Service हेच ते ठिकाण राहते जिथे
तुम्ही एजंट तैनात करता, त्याच्या आवृत्त्या व्यवस्थापित करता आणि त्याला आवाहन करता**.

> **पूर्वावलोकन.** तुमच्या स्वतःच्या AKS क्लस्टरवर होस्ट केलेला एजंट सध्या **सार्वजनिक पूर्वावलोकनात**. आहे. त्यासाठी
> [Microsoft Azure पूर्वावलोकनांसाठी पूरक वापराच्या अटी](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> लागू होतात, वैशिष्ट्यांचा संच बदलू शकतो आणि Microsoft च्या स्वतःच्या नमुन्याचे वर्णन *नसलेले* एक
> उत्पादनासाठी तयार टेम्पलेट असे केले आहे. यासाठी पूर्वावलोकनासाठी सक्षम केलेली
> सदस्यता आणि प्रदेशही आवश्यक आहेत. AKS नोड्स, मॉडेल तैनाती, कंटेनर रजिस्ट्री, स्टोरेज आणि टेलिमेट्री यांवर
> **Azure शुल्क आकारले जाते**.

> **या रिपॉझिटरीमध्ये काय पडताळले आहे.** या धड्यातील प्रीफ्लाइट टूल, नमुना एजंट,
> मॅनिफेस्ट आणि चाचण्यांचा Azure खाते नसलेल्या ऑफलाइन CI तपासण्यांमध्ये समावेश आहे.
> कंटेनर इमेज स्थानिकरीत्या तयार केली: `/readiness` ने HTTP 200 परत केले आणि Docker हेल्थ
> तपासणी यशस्वी झाली. GitHub-होस्ट केलेला वर्कफ्लो अद्याप चालवलेला नाही. पुढील
> तरतूद, तैनाती आणि क्लस्टर-पडताळणीच्या पायऱ्या Microsoft Learn आणि
> अधिकृत नमुन्यानुसार आहेत, पण या कोर्सने त्या सुरुवातीपासून शेवटपर्यंत **चालवलेल्या नाहीत**: त्यांसाठी पूर्वावलोकन-सक्षम
> सदस्यता आणि शुल्क आकारले जाणारे AKS नोड्स आवश्यक आहेत. विशेषतः, `gpt-5.1` यासह तैनाती
> `FoundryChatClient` ही या कोर्सची निवड आहे; अधिकृत नमुन्यात `gpt-oss-120b`वापरले आहे. एखाद्या वैशिष्ट्यावर अवलंबून योजना करण्यापूर्वी सध्याची स्थिती जाणून घेण्यासाठी
> [वैशिष्ट्य उपलब्धता लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> तपासा.

## अध्ययन उद्दिष्टे

हा धडा पूर्ण केल्यानंतर तुम्ही पुढील गोष्टी करू शकाल:

- एजंट होस्ट करण्यासाठी **तुमचा स्वतःचा AKS क्लस्टर** Foundry-व्यवस्थापित होस्टिंगऐवजी कधी निवडायचा ते ठरवणे.
- काय **कोण चालवतो** (Foundry, तुम्ही आणि Azure) आणि कोणत्या **ओळखी** यांचा सहभाग असतो हे स्पष्ट करणे.
- तुमच्या डिझाइनवर परिणाम करणाऱ्या पूर्वावलोकनातील **मर्यादांची** बांधणी सुरू करण्यापूर्वी यादी करणे.
- **AKS क्लस्टर** चालवता येणाऱ्या प्रीफ्लाइट टूलच्या मदतीने दस्तऐवजीकृत आवश्यकतांनुसार तपासणे.
- एक `azure.yaml` Foundry प्रोजेक्टला क्लस्टरशी जोडणारा आणि **कंटेनर**
  होस्ट केलेला एजंट तैनात करणारा वाचणे.
- एजंट तैनात करणे, त्याला आवाहन करणे आणि त्याचे मॉनिटरिंग करणे; तसेच कोणत्या भागांचे मॉनिटरिंग तुम्हाला स्वतः करावे लागेल हे जाणून घेणे.

---

## पूर्वतयारी

1. पूर्ण केलेला [धडा 4](../lesson-4-agentdeployment/README.md) (तुम्हाला होस्ट केलेला एजंट काय असतो हे माहीत आहे)
   आणि [धडा 5](../lesson-5-hosted-agents-production/README.md).
2. BYO AKS पूर्वावलोकनासाठी सक्षम केलेली Azure सदस्यता आणि प्रदेश **BYO AKS पूर्वावलोकनासाठी सक्षम**. Foundry ला त्याच्या सहाय्यक
   ओळखी आणि भूमिका असाइनमेंट तयार करू देण्यासाठी, तुमच्या खात्याला **Owner**, किंवा
   **Contributor** आणि **Role Based Access Control Administrator**, या भूमिका सदस्यत्वावर आवश्यक आहेत.
   प्रशासक या गोष्टी आधीच तरतूद करून देऊ शकतो; पहा
   [संसाधने स्वहस्ते तयार करणे](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. एका `gpt-5.1` Global Standard तैनातीसाठी आणि AKS एजंट नोड पूलसाठी कोटा.
4. स्थानिक साधने: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 किंवा त्यानंतरची आवृत्ती**, Python 3.13,
   `kubectl` आणि Azure `kubelogin`.
5. पूर्वावलोकनात वापरली जाणारी विस्तार-साधने:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

या धड्यातील ऑफलाइन भागांसाठी (प्रीफ्लाइट टूल आणि चाचण्या) तुम्हाला फक्त कोर्सची
रिपॉझिटरीच्या रूटमधील अवलंबने आवश्यक आहेत (`python -m pip install -r requirements.txt`).

---

## 1. एजंट तुमच्या स्वतःच्या AKS क्लस्टरवर का होस्ट करायचे?

याकडे निवड म्हणून पाहा: **कंप्यूट कुठे राहते**. एजंटचा कोड, Responses प्रोटोकॉल आणि
एजंटला कॉल करण्याची पद्धत तशीच राहते. फक्त अंतर्गत मशीन्सची मालकी बदलते.

| निवडा... | केव्हा |
|---|---|
| **Foundry-व्यवस्थापित होस्टिंग** (धडे 4 आणि 5) | तुम्हाला शक्य तितके कमी परिचालन काम हवे आहे. Microsoft होस्टिंग इन्फ्रास्ट्रक्चर चालवते. हा डीफॉल्ट पर्याय असून यात सर्वाधिक वैशिष्ट्ये आहेत. |
| **तुमचा स्वतःचा AKS क्लस्टर** (हा धडा) | धोरणानुसार वर्कलोड्स तुमच्या Kubernetes सीमेमध्ये चालणे आवश्यक आहे; तुमच्याकडे आधीपासून AKS प्रशासन, नेटवर्किंग, मॉनिटरिंग आणि क्षमता व्यवस्थापनाच्या पद्धती आहेत; किंवा एजंट कंप्युटसाठी ग्राहक-व्यवस्थापित नेटवर्किंग, ओळखी, स्टोरेज आणि रजिस्ट्री आवश्यक आहेत. |

जबाबदारी **सामायिक**:

| Microsoft व्यवस्थापित करते | तुम्ही व्यवस्थापित करता |
|---|---|
| Foundry Agent Service आणि त्याचे API | AKS क्लस्टर, नोड पूल, Kubernetes आवृत्त्या आणि नोड इमेजेस |
| तुमच्या क्लस्टरमध्ये स्थापित केलेले Foundry घटक तैनात करणे आणि अपडेट करणे | व्हर्च्युअल नेटवर्क्स, DNS, रूट्स, फायरवॉल्स आणि प्रायव्हेट एंडपॉइंट्स |
| एजंट ऑर्केस्ट्रेशन आणि प्रमाणीकरण केलेले आवाहन रूटिंग | व्यवस्थापित ओळखी, भूमिका असाइनमेंट, स्टोरेज आणि Azure Container Registry |
| Foundry सेवेचे आरोग्य | एजंट कोड, कंटेनर इमेजेस, क्लस्टर क्षमता आणि तुमचे स्वतःचे मॉनिटरिंग |

> **महत्त्वाचा मुद्दा:** BYO AKS मुळे **परिचालनाची जबाबदारी** तुमच्याकडे येते. तुमच्या टीममधील कोणालाही नोड
> इमेजेसचे पॅचिंग आणि नोड पूलचा आकार ठरवायचा नसेल, तर Foundry-व्यवस्थापित होस्टिंगच वापरा.

---

## 2. हे कसे कार्य करते

Foundry हेच **सेवेचे प्रवेशद्वार राहते**. एजंट तुमच्या क्लस्टरमधील
समर्पित, सँडबॉक्स केलेल्या नोड पूलमध्ये Kubernetes वर्कलोड म्हणून चालतो. Foundry-स्थापित घटक (AKS विस्तार)
एजंट तैनातींचे Kubernetes संसाधनांमध्ये रूपांतर करतात आणि त्यांच्याकडे विनंत्या पाठवतात.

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

जबाबदाऱ्या वेगळ्या ठेवण्यासाठी पाच ओळखी वापरल्या जातात. कोणती ओळख काय करते हे माहीत असल्यास
समस्यानिवारणाचे तास वाचतात:

| ओळख | उद्देश |
|---|---|
| **तुम्ही (ऑपरेटर)** | होस्टिंग कॉन्फिगरेशन तयार करता आणि एजंट तैनात करता. चालू असलेला एजंट ही ओळख वापरत नाही. |
| **होस्टिंग व्यवस्थापित ओळख** | तुमच्या क्लस्टरमधील Foundry घटक स्थापित करण्यासाठी आणि त्यांचे व्यवस्थापन करण्यासाठी Foundry ही ओळख वापरते. |
| **वर्कलोड व्यवस्थापित ओळख** | एजंट वर्कलोड्स सत्र स्नॅपशॉट स्टोरेजपर्यंत पोहोचण्यासाठी वापरतात. |
| **AKS kubelet ओळख** | Azure Container Registry मधून तुमची एजंट इमेज आणताना नोडचे प्रमाणीकरण करते. एजंट कंटेनर स्वतःची इमेज आणत नाही. |
| **एजंट इन्स्टन्स ओळख** | तैनात केलेल्या एजंटची स्वतःची ओळख. तिला तुमच्या **मॉडेलपर्यंत**. |

प्रवेश आवश्यक आहे. प्रत्येक सत्राची होम डिरेक्टरी संग्रहित करून
स्टोरेज खात्यात **ठेवली जाते, जे तुमच्या मालकीचे असते.**. Microsoft त्यातील मजकूर व्यवस्थापित करते; तो बदलू किंवा हटवला जाऊ शकतो
सूचना न देता. त्याला प्लॅटफॉर्मची स्थिती माना, स्वतःचा डेटा ठेवण्याचे ठिकाण नव्हे.

संपूर्ण [आर्किटेक्चर लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
वाचा; त्यात नेटवर्क प्रवाह, अंतर्गत TLS आणि प्रमाणपत्र हाताळणीची माहिती आहे.

---

## 3. बांधणीपूर्वी मर्यादा तपासा

अनेक होस्टेड-एजंट वैशिष्ट्ये दोन्ही होस्टिंग पर्यायांत सारखीच काम करतात, पण सर्वच नाहीत. या
फरकांचा विचार करून (योजना करा. डिसेंबर 2026 मधील पूर्वावलोकनानुसार स्थिती; नेहमी
[वैशिष्ट्य उपलब्धता लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**पुन्हा तपासा.:**

- **पूर्वावलोकनात समर्थित नाही.** धडा 4 मधील `azure.yaml` वापरते `codeConfiguration`. AKS वर तुम्ही
  त्याऐवजी **कंटेनर इमेज** पुरवणे आवश्यक आहे; म्हणूनच या धड्यात स्वतंत्र
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- एजंट आहे. Microsoft 365 Copilot आणि Teams वर थेट प्रकाशन.
- सत्रातील कंप्यूट आदेश आणि उघडे केलेले सत्र पोर्ट्स.
- इग्रेससाठी Azure Policy प्रशासन, स्टार्टअप मेमरी स्नॅपशॉट्स आणि खाजगी स्किल कॅटलॉग.
- द **Microsoft Copilot हार्नेस**. हा प्रॉम्प्ट एजंटसाठी रनटाइम आहे (पहा
  [धडा 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  म्हणून तो येथे लागू होत नाही.

**उपलब्ध, परंतु काही फरकांसह:**

- एकाच वेळी चालणारी सत्रे **तुमच्या नोड-पूल क्षमतेवर**, अवलंबून असतात; प्लॅटफॉर्मची निश्चित मर्यादा नसते.
- गुपितांवर आधारित हेडर्स वगळता नेटवर्क इग्रेस धोरण उपलब्ध आहे.
- Terraform हे **स्वतंत्र** Terraform म्हणून कार्य करते, पण याद्वारे नाही `azd`.
- तृतीय-पक्ष रजिस्ट्रीज (JFrog, Harbor) नोड्सवर तुम्ही
  स्थापित केलेल्या Kubernetes क्रेडेन्शियल प्रोव्हायडरद्वारे कार्य करतात.

**ज्ञात समस्या:** Japan West, Poland Central, Switzerland West, UK West आणि West Central US मध्ये
Foundry कडून तुमच्या क्लस्टरकडे जाणारी वाहतूक **सार्वजनिक** नेटवर्क वापरते; सानुकूल व्हर्च्युअल
नेटवर्क असले तरीही.

---

## 4. पायरी 1: तुमचा क्लस्टर तपासा

जवळजवळ योग्य असलेला क्लस्टर उशिरा आणि हळूहळू अयशस्वी होतो. पूर्वावलोकनासाठी विशिष्ट सेटिंग्ज आवश्यक आहेत, म्हणून
त्या आधी तपासा. या धड्यात [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)समाविष्ट आहे, हे एक छोटे टूल
जे याचे आउटपुट वाचते `az aks show` आणि प्रत्येक दस्तऐवजीकृत आवश्यकता पुढीलप्रमाणे नोंदवते: **PASS**, **FAIL**
किंवा **WARN**.

| विभाग | आवश्यकता |
|---|---|
| क्लस्टर | AKS **Standard** (Automatic नव्हे), Kubernetes **1.31 किंवा त्यानंतरची आवृत्ती**, व्यवस्थापित ओळख (सेवा प्रिन्सिपल नव्हे) |
| नेटवर्किंग | **Azure CNI Overlay** किंवा **Azure CNI Pod Subnet**, यासह **नेटवर्क धोरण** सक्षम (kubenet आणि Azure CNI Node Subnet अयशस्वी ठरतात) |
| ओळख | **OIDC issuer** आणि **Workload Identity** सक्षम |
| एजंट पूल | एक समर्पित **User** पूल, जो **Azure Linux** वर चालतो; त्यात **`KataVmIsolation`**, किमान एक नोड आणि नोड इमेज आवृत्ती `AKSAzureLinux-V3katagen2-202608.14.0` किंवा त्यानंतरची आवृत्ती, तसेच लेबल असणे आवश्यक आहे `agents.ai.azure.com/sandbox-node=true` |
| स्थिती | क्लस्टर **आणि** एजंट पूल दोन्ही याची नोंद करतात `Succeeded` |
| प्रदेश | क्लस्टर **त्याच प्रदेशात** आणि त्याच सदस्यत्वातील Foundry खात्यात असतो |

तुमच्या क्लस्टरवर हे चालवा (फक्त-वाचन; हे केवळ कॉल करते `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

किंवा जतन केलेल्या आउटपुटवर चालवा; Azure प्रवेशाची अजिबात गरज नाही:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

काही चुका असलेला क्लस्टर कसा दिसतो ते येथे आहे (हे कृत्रिम उदाहरण आहे):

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

एकही त्रुटी नसल्यास एक्झिट कोड `0` असतो, `1` एखादी आवश्यकता अपूर्ण असल्यास `2` आणि क्लस्टर
वाचता येत नसल्यास. त्यामुळे तुम्ही हे पाइपलाइनमध्ये वापरू शकता. हे सदस्यत्व किंवा संसाधन आयडी कधीही छापत नाही.

> **यशस्वी निकाल आवश्यक आहे, पण पुरेसा नाही.** हे टूल नेटवर्किंग आणि
> फायरवॉल नियम, परवानग्या, कोटा किंवा पूर्वावलोकन सक्षम आहे की नाही हे तपासत नाही.

तुमच्याकडे सुसंगत क्लस्टर नाही? अधिकृत नमुना रिपॉझिटरीमध्ये
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
एक `provision_aks` क्लस्टर तयार करणारी स्क्रिप्ट (Azure CNI Overlay, OIDC, Workload Identity
आणि Kata सँडबॉक्स पूल)आहे. आधी योजना तपासण्यासाठी ती `-Apply` शिवाय एकदा चालवा, आणि मग
निकालावर प्रीफ्लाइट चालवा.

---

## 5. पायरी 2: नेटवर्किंग आणि परवानग्यांचे नियोजन करा

Foundry ला तुमच्या क्लस्टरपर्यंत पोहोचता आले पाहिजे आणि तुमच्या एजंट्सना त्यांच्या अवलंबित सेवांपर्यंत पोहोचता आले पाहिजे. पुढील
[नेटवर्क आणि फायरवॉल नियम](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**तरतूद** करण्यापूर्वी तपासा. सहसा महत्त्वाचे ठरणारे मुद्दे:

- **इनबाउंड.** Foundry क्लस्टरमधील `foundry-router` सेवेपर्यंत पोहोचते. खाजगी
  नेटवर्किंगमध्ये, Foundry प्रतिनिधीकृत सबनेटमधून TCP 443 ला परवानगी द्या (एक `/27` किंवा त्याहून मोठे सबनेट
  यासाठी प्रतिनिधीकृत केलेले `Microsoft.App/environments`) त्याच्या अंतर्गत लोड बॅलन्सरपर्यंत. तुमचे Foundry
  खाते खाजगी व्हर्च्युअल नेटवर्क इंजेक्शन वापरत नसेल (आणि खाली नमूद केलेल्या ज्ञात-समस्या प्रदेशांत असेल, तर),
  Foundry **सार्वजनिक** लोड बॅलन्सर वापरते: त्याच्या IP पर्यंत TCP 443 ला
  `AzureMachineLearning` सेवा टॅगमधून (`AzureCloud` East US 2 आणि Sweden Central मध्ये परवानगी द्या), आणि त्यासमोर TLS समाप्त करणारा
  प्रॉक्सी किंवा वेब अॅप्लिकेशन फायरवॉल ठेवू नका.
- **आउटबाउंड.** AKS विस्तार, Microsoft Container Registry, Microsoft Entra ID,
  तुमची रजिस्ट्री, सत्र स्नॅपशॉट स्टोरेज, टेलिमेट्री आणि तुमचे Foundry एंडपॉइंट्स यांना परवानगी द्या. यांवर
  TLS तपासणी लागू करू नका: AKS कंट्रोल प्लेन, Microsoft Container Registry किंवा Entra साइन-इन.
- **हे एंडपॉइंट्स ब्लॉक केल्यास तरतूद किंवा विस्तार अपडेट्सची वेळ संपून जाऊ शकते,**, म्हणून
  अडकलेला `azd provision` बहुतेकदा फायरवॉलमधील समस्येमुळे असतो.

---

## 6. पायरी 3: एजंट आणि मॅनिफेस्ट वाचा

नमुना मुद्दाम लहान ठेवला आहे, जेणेकरून **होस्टिंग** हा धड्याचा विषय राहील, एजंट नव्हे.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** हा Microsoft Agent Framework चा नेहमीचा एजंट आहे; तो
`ResponsesHostServer`द्वारे सेवा देतो,
`describe_runtime`धडा 4 प्रमाणेच. फक्त एक टूल अधिक आहे, (जे प्रक्रियेबद्दल माहिती सांगते: होस्टचे नाव, Python आवृत्ती
आणि Kubernetes सेवा व्हेरिएबल्स उपलब्ध आहेत की नाहीत). सूचना मॉडेलला ही माहिती सांगण्यास सांगतात
फक्त साधन जे परत करते तेच, त्यामुळे एजंट कधीच *दावा करत नाही* पुराव्याशिवाय AKS वर चालण्याचा.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** इमेज तयार करते. होस्टेड-एजंट इमेजने ऐकले पाहिजे
पोर्टवर **8088** आणि उत्तर दिले पाहिजे `/readiness`, Lesson 4 प्रमाणे.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** येथेच BYO AKS दिसते. तीन भाग महत्त्वाचे आहेत:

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

- `agentHosting.clusterResourceId` सांगते `azd` Foundry प्रकल्प कोणत्या क्लस्टरशी जोडायचा ते.
  ते नसल्यास, `azd` ते कनेक्शन तयार करत नाही. (तुम्ही Foundry संसाधन
  Azure portal मध्ये तयार करून **Connected AKS cluster**, निवडल्यास, पोर्टल कनेक्शन तयार करते आणि तुम्ही
  हा ब्लॉक काढून टाकता.)
- `docker` सह `remoteBuild: true` एक **कंटेनर**. नाही `codeConfiguration`,
  कारण AKS वर स्रोत-आधारित डिप्लॉयमेंट समर्थित नाही.
- मॉडेल डिप्लॉयमेंट `gpt-5.1`आहे, अभ्यासक्रमातील प्रमाणित पद्धत. Microsoft च्या अधिकृत नमुन्यात
  `gpt-oss-120b` वापरले आहे आणि त्यासाठी क्लायंट लायब्ररी बदलल्या आहेत; या नमुन्यात अभ्यासक्रमाच्या उर्वरित भागाप्रमाणेच
  `FoundryChatClient` वापरले आहे.

> **टीप.** Foundry खाते आणि AKS क्लस्टर **एकाच प्रदेशात** आणि एकाच
> सदस्यतेत असणे आवश्यक आहे. सेट करा `AZURE_LOCATION` क्लस्टरच्या प्रदेशावर.

---

## 7. पायरी 4: तरतूद करा आणि डिप्लॉय करा

हे येथून चालवा `lesson-8-hosted-agents-on-aks`. यामुळे बिल आकारली जाणारी संसाधने तयार होतात. खालील
प्लेसहोल्डर तुमच्या स्वतःच्या मूल्यांनी बदला आणि **ती कधीही कमिट करू नका**; `azd` पर्यावरणातील मूल्ये येथे साठवते
git द्वारे दुर्लक्षित केलेल्या `.azure/` फोल्डरमध्ये.

**1. चालवणाऱ्या शेलमध्ये प्रिव्ह्यू सक्षम करा `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. पर्यावरण तयार करा आणि ते तुमच्या क्लस्टरकडे निर्देशित करा:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundry ची तरतूद करा (खाते, प्रकल्प, मॉडेल आणि AKS कनेक्शन), त्यानंतर एजंट डिप्लॉय करा:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON मध्ये `instance_identity.principal_id`दिसल्यावर पुढे जा. तो **एजंट इंस्टन्सची
ओळख** आहे, जी पायरी 2 मधून आली आहे.

**4. एजंटला मॉडेलचा प्रवेश द्या.** एक्स्टेंशन तुमच्यासाठी ही भूमिका नियुक्त करत नाही. वापरा
ची **एजंट इंस्टन्सची** प्रिन्सिपल, होस्टिंग किंवा वर्कलोडची ओळख नव्हे; आणि तिचा स्कोप मॉडेल डिप्लॉयमेंट होस्ट करणाऱ्या
Foundry खात्यापुरता ठेवा:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. सज्जता तपासा आणि एजंटशी संवाद साधा:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

दुसऱ्या उत्तरात `ORCHID`असावे; यावरून दिसते की Foundry सत्राने
संभाषण जतन केले. `azd ai agent doctor` मॉडेल कॉलची चाचणी घेत नाही, त्यामुळे invoke हीच खरी चाचणी आहे.
भूमिका नियुक्त्यांचा प्रसार होण्यासाठी काही मिनिटे लागू शकतात; पहिला कॉल
अधिकृतता त्रुटीने अयशस्वी झाल्यास, थांबा आणि पुन्हा प्रयत्न करा.

---

## 8. पायरी 5: पडताळणी करा आणि संचालन करा

वापरा **फक्त-वाचनीय** Foundry ने तुमचा एजंट कसा ठेवला आहे हे पाहण्यासाठी आज्ञा. Foundry ही
संसाधने व्यवस्थापित करते, त्यामुळे फक्त पहा; त्यात बदल करू नका.

तीन Kubernetes साधनांनी (`az aks get-credentials`, `kubelogin` आणि `kubectl`) सर्वांनी वापरलेच पाहिजे
तीच **kubeconfig फाइल**. या धड्यात समर्पित फाइल वापरली आहे, त्यामुळे आज्ञा तुमच्या
इतर क्लस्टर संदर्भांमध्ये बदल करू शकत नाहीत; तसेच सेट केले आहे `KUBECONFIG` जेणेकरून प्रत्येक साधनाला ती सापडेल. पर्यावरण चल
फक्त सध्याच्या शेलपुरते असते, म्हणून या सर्व आज्ञा एकाच सत्रात चालवा.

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

नेमस्पेसच्या यादीत, शोधा `foundry-system` आणि तुमच्या प्रकल्पाचे नेमस्पेस.
`foundry-router` सेवेकडे लोड बॅलन्सर IP असावा (नसावा `<pending>`) आणि त्याचा पॉड
असावा `Ready`. `.azure/` फोल्डर git द्वारे दुर्लक्षित केलेले आहे, त्यामुळे kubeconfig कधीही कमिटमध्ये जाणार नाही.

येथे छापलेल्या सत्र ID चा वापर करून Foundry मधून एजंटचे स्वतःचे लॉग वाचा `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS वर निरीक्षणाचे दोन स्तर आहेत. Foundry नोंदवते **सेवा-स्तरावरील invocation ट्रेस** तुमच्या प्रकल्पाशी जोडलेल्या
Application Insights संसाधनात. **तुम्ही** नोड,
Kubernetes, नेटवर्क, रजिस्ट्री आणि स्टोरेजची स्थिती तसेच तुम्ही चालवत असलेल्या कोणत्याही OpenTelemetry कलेक्टरसाठी जबाबदार आहात.

**समस्यानिवारण**

| लक्षण | तपासा |
|---|---|
| `azd provision` किंवा एक्स्टेंशन इन्स्टॉल होण्यास वेळ लागतो | AKS एक्स्टेंशन आणि Microsoft Container Registry एंडपॉइंट्ससाठीचे आउटबाउंड नियम |
| `azd provision` परवानगी त्रुटीमुळे अयशस्वी होते | तुमच्याकडे Owner किंवा Role Based Access Control Administrator सह Contributor असणे आवश्यक आहे. अन्यथा प्रशासकाला [संसाधने स्वहस्ते तयार करण्यास सांगा](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| मॉडेल अधिकृतता त्रुटीमुळे Invoke अयशस्वी होते | भूमिका येथे असते **एजंट इंस्टन्सच्या** प्रिन्सिपलवर आणि **मॉडेल होस्ट करणाऱ्या खात्यापुरती मर्यादित असते**; प्रसार होण्याची प्रतीक्षा करा |
| अजून `instance_identity.principal_id` नाही | डिप्लॉयमेंट पूर्ण झालेले नाही. थांबा, त्यानंतर पुन्हा चालवा `azd ai agent show --output json` आणि `azd ai agent doctor` |
| Foundry क्लस्टरपर्यंत पोहोचू शकत नाही | `foundry-router` कडे लोड बॅलन्सर IP आहे, इनबाउंड नियम त्याच्याशी जुळतो आणि प्रदेश ज्ञात-समस्यांच्या यादीत नाही |
| AKS सेटिंगला `azd` | मान्यता मिळत नाही. तुम्ही सेट केले `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` मध्ये **तो** शेल आणि तुमचे `microsoft.foundry` एक्स्टेंशन BYO AKS ला समर्थन देते (अधिकृत नमुन्यात नमूद आहे की मानक बंडलमध्ये कदाचित अद्याप प्रिव्ह्यू क्षमता समाविष्ट नसेल) |
| `kubectl` चुकीचा क्लस्टर दाखवते किंवा तुम्हाला साइन इन करण्यास सांगते | `KUBECONFIG` या धड्याच्या फाइलकडे निर्देशित करते **या शेलमध्ये**. चालवा `kubectl config current-context`, त्यानंतर चालवा `kubelogin convert-kubeconfig -l azurecli` पुन्हा |

सखोल निदानासाठी अधिकृत
[समस्यानिवारण मार्गदर्शक](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
पहा.

पुल-रिक्वेस्ट मूल्यमापन गेट्स, स्मोक चाचण्या आणि एजंट आवृत्त्यांच्या टप्प्याटप्प्याने प्रमोशनसाठी, पहा
[धडा 13: एजंटसाठी/CI/CD](../lesson-13-agent-cicd/README.md).

पुल-रिक्वेस्ट मूल्यमापन गेट्स, स्मोक चाचण्या आणि एजंट आवृत्त्यांच्या टप्प्याटप्प्याने प्रमोशनसाठी, पहा
[धडा 13: एजंटसाठी/CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. साफसफाई करा

AKS नोड्स, रजिस्ट्री, स्टोरेज आणि मॉडेल डिप्लॉयमेंट हटवेपर्यंत खर्च होत राहतो
त्यांना. काम पूर्ण झाल्यावर, तुमच्या संस्थेच्या मंजूर प्रक्रियेचे पालन करा; उदाहरणार्थ, Foundry संसाधने असलेला
संसाधन गट हटवून:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

या धड्यासाठी AKS क्लस्टर तयार केला असल्यास तो स्वतंत्रपणे हटवा आणि स्थानिक
kubeconfig काढून टाका, जेणेकरून क्लस्टरची कोणतीही क्रेडेन्शियल्स शिल्लक राहणार नाहीत. तुमच्या मालकीची नसलेली संसाधने हटवू नका.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## ऑफलाइन भागांची चाचणी घ्या

रिपॉझिटरीच्या मूळ फोल्डरमधून:

```bash
python -m unittest -v tests.test_aks_hosting
```

चाचण्या प्रत्येक पूर्वतपासणी आवश्यकता तपासतात (आणि प्रत्येक तपासणी अयशस्वी होऊ शकते याचीही खात्री करतात), Azure CLI आणि
ARM REST गुणधर्मांची नावे, अहवालात संसाधन ID कधीही छापले जात नाहीत हे, तसेच मॅनिफेस्टमधील अटी
(AKS जोडते, कंटेनर डिप्लॉय करते, `codeConfiguration`)नाही; आणि एजंट सुरू होतो व उत्तरे देतो याची खात्री करते
`/readiness` इन-प्रोसेसमध्ये. CI मॅनिफेस्टवर `azd ai agent doctor --local-only` देखील चालवते.

---

## प्रात्यक्षिक सराव

1. **चूक शोधा.** याचे आउटपुट जतन करा `az aks show` चाचणी क्लस्टरसाठी आणि प्रीफ्लाइट चालवा.
   प्रत्येक अयशस्वी तपासणी दुरुस्त करा किंवा अस्तित्वात असलेल्या क्लस्टरवर ती का बदलू शकत नाही हे स्पष्ट करा.
2. **होस्ट निवडा.** साठी (एक) हॅकॅथॉन डेमोसाठी, (ब) ज्या बँकेच्या धोरणानुसार सर्व कम्प्युट
   तिच्या स्वतःच्या सदस्यतेतील Kubernetes मध्येच असणे आवश्यक आहे, आणि (क) Kubernetes तज्ज्ञता नसलेल्या टीमसाठी, ठरवा
   Foundry-व्यवस्थापित होस्टिंग निवडायचे की स्वतःचा AKS क्लस्टर, आणि त्याचे समर्थन करा.
3. **मॅनिफेस्ट वाचा.** मध्ये `azure.yaml`, एजंट कुठे चालेल हे ठरवणारी ओळ शोधा. तो
   तोच `azure.yaml` हटवल्यास काय होते?
4. **ओळखींचा मागोवा घ्या.** प्रत्येक टप्प्यासाठी (इमेज पुल, सत्र स्नॅपशॉट, मॉडेल कॉल, Foundry एक्स्टेंशन इन्स्टॉल करणे
   यांसाठी), ते काम करणारी ओळख सांगा.
5. **Lesson 4 मधील एजंटचे रूपांतर करा.** Lesson 4 मधील `azure.yaml` मध्ये काय बदलावे लागेल
   त्याचा एजंट AKS वर डिप्लॉय करण्यासाठी, आणि Lesson 4 मधील कोणती वैशिष्ट्ये गमवाल?

---

## संसाधने

- [तुमच्या स्वतःच्या AKS क्लस्टरवर होस्टेड एजंट (प्रिव्ह्यू)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [द्रुत प्रारंभ: होस्टेड एजंट AKS वर डिप्लॉय करा (प्रिव्ह्यू)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [पूर्वअटी आणि AKS आवश्यकता (प्रिव्ह्यू)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [आर्किटेक्चर आणि संसाधने (प्रिव्ह्यू)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [वैशिष्ट्यांची उपलब्धता आणि मर्यादा (प्रिव्ह्यू)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS साठी नेटवर्क आणि फायरवॉल नियम कॉन्फिगर करा (प्रिव्ह्यू)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [तुमच्या AKS क्लस्टरवर होस्टेड एजंटसाठी संसाधने स्वहस्ते तयार करा](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [तुमच्या स्वतःच्या AKS क्लस्टरवरील होस्टेड एजंटचे समस्यानिवारण करा](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [अधिकृत नमुना: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service मधील होस्टेड एजंट](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service दस्तऐवजीकरण](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->