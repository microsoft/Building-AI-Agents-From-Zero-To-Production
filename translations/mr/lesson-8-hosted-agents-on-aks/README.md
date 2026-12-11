# धडा 8: तुमच्या स्वतःच्या AKS क्लस्टरवर होस्ट केलेले एजंट (पूर्वावलोकन)

मध्ये [धडा 4](../lesson-4-agentdeployment/README.md) तुम्ही होस्ट केलेला एजंट तैनात केला आणि Microsoft
Foundry ने तो तुमच्यासाठी चालवला. मध्ये [धडा 5](../lesson-5-hosted-agents-production/README.md) तुम्ही
त्याचे प्रशासन कसे करायचे ते शिकलात. अनेक संघांसाठी तिथेच थांबणे योग्य असते.

काही संस्थांना आणखी एक आवश्यकता असते: **एजंट वर्कलोड्स त्यांच्या आधीपासून वापरत असलेल्या
Kubernetes सीमेमध्येच चालले पाहिजेत**, स्वतःचे नेटवर्किंग, धोरणे, मॉनिटरिंग आणि
क्षमता नियोजन यांसह. Foundry चे **तुमच्या स्वतःच्या AKS क्लस्टरवरील होस्ट केलेला एजंट** या वैशिष्ट्याला असेही म्हणतात
**तुमचे स्वतःचे AKS आणा (BYO AKS)**, हे अशा परिस्थितीसाठी बनवले आहे. तुमचा एजंट तुमच्या मालकीच्या Azure
Kubernetes Service (AKS) क्लस्टरवर चालतो आणि **Foundry Agent Service हेच ठिकाण राहते जिथे
तुम्ही तो तैनात करता, आवृत्ती व्यवस्थापित करता आणि चालवता**.

> **पूर्वावलोकन.** तुमच्या स्वतःच्या AKS क्लस्टरवरील होस्ट केलेला एजंट **सार्वजनिक पूर्वावलोकनात**. आहे
> [Microsoft Azure पूर्वावलोकनांसाठी पूरक वापराच्या अटी](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> लागू होतात, वैशिष्ट्यांचा संच बदलू शकतो आणि Microsoft चे स्वतःचे नमुना उदाहरण *नसून* एक
> उत्पादनासाठी तयार टेम्पलेट नाही असे वर्णन केले आहे. यासाठी पूर्वावलोकनासाठी सक्षम केलेले
> पूर्वावलोकन देखील आवश्यक आहे. AKS नोड्स, मॉडेल डिप्लॉयमेंट, कंटेनर रेजिस्ट्री, स्टोरेज आणि टेलिमेट्री या सर्वांसाठी
> **Azure शुल्क आकारले जाते**.

> **या रिपॉझिटरीमध्ये काय पडताळले आहे.** या धड्यातील प्रीफ्लाइट टूल, नमुना एजंट,
> मॅनिफेस्ट आणि चाचण्या Azure खाते न वापरणाऱ्या ऑफलाइन CI तपासण्यांनी कव्हर केल्या आहेत.
> कंटेनर इमेज स्थानिक पातळीवर तयार केली: `/readiness` ने HTTP 200 परत केले आणि Docker हेल्थ
> तपासणी यशस्वी झाली. GitHub-होस्ट केलेला वर्कफ्लो अद्याप चालवलेला नाही. तर
> तरतूद, डिप्लॉयमेंट आणि क्लस्टर-पडताळणीच्या पायऱ्या Microsoft Learn आणि
> अधिकृत नमुन्याचे अनुसरण करतात, पण या अभ्यासक्रमाने त्या **सुरुवातीपासून शेवटपर्यंत चालवलेल्या नाहीत**: त्यांसाठी पूर्वावलोकन-सक्षम
> सबस्क्रिप्शन आणि शुल्क आकारले जाणारे AKS नोड्स आवश्यक आहेत. विशेषतः, `gpt-5.1` यासह डिप्लॉयमेंट
> `FoundryChatClient` ही या अभ्यासक्रमाची निवड आहे; अधिकृत नमुन्यात `gpt-oss-120b`वापरले आहे. वैशिष्ट्याभोवती नियोजन करण्यापूर्वी सध्याची स्थिती जाणून घेण्यासाठी
> [वैशिष्ट्य उपलब्धता लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> पहा.

## शिकण्याची उद्दिष्टे

हा धडा पूर्ण केल्यानंतर तुम्ही हे करू शकाल:

- एजंट होस्ट करण्यासाठी **तुमचा स्वतःचा AKS क्लस्टर** Foundry-व्यवस्थापित होस्टिंगऐवजी कधी निवडायचा ते ठरवणे.
- समजावून सांगणे की **कोण काय चालवते** (Foundry, तुम्ही आणि Azure) आणि कोणत्या **ओळखी** यांचा सहभाग आहे.
- तुमची रचना तयार करण्यापूर्वी तिच्यावर परिणाम करणाऱ्या पूर्वावलोकनातील **मर्यादा** यांची यादी करणे.
- **AKS क्लस्टर** चालवता येण्याजोग्या प्रीफ्लाइट टूलने दस्तऐवजीकृत आवश्यकता तपासणे.
- वाचणे `azure.yaml` जे Foundry प्रोजेक्टला क्लस्टरशी जोडते आणि **कंटेनर**
  होस्ट केलेला एजंट तैनात करते.
- एजंट तैनात करणे, चालवणे आणि मॉनिटर करणे; तसेच कोणत्या गोष्टींचे मॉनिटरिंग तुम्ही स्वतः करणे आवश्यक आहे हे जाणून घेणे.

---

## पूर्वतयारी

1. पूर्ण केलेला [धडा 4](../lesson-4-agentdeployment/README.md) (तुम्हाला होस्ट केलेला एजंट म्हणजे काय हे माहीत आहे)
   आणि वाचला आहे [धडा 5](../lesson-5-hosted-agents-production/README.md).
2. Azure सबस्क्रिप्शन आणि प्रदेश **BYO AKS पूर्वावलोकनासाठी सक्षम केलेला**. Foundry ला त्याच्या सहाय्यक
   ओळखी आणि भूमिका नियुक्त्या तयार करू देण्यासाठी, तुमच्या खात्याला सबस्क्रिप्शनवर **मालक**, किंवा
   **योगदानकर्ता** आणि **भूमिका-आधारित प्रवेश नियंत्रण प्रशासक**, असणे आवश्यक आहे.
   प्रशासक या गोष्टी आधीच तरतूद करून देऊ शकतो; पहा
   [संसाधने स्वहस्ते तयार करणे](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. एका `gpt-5.1` Global Standard डिप्लॉयमेंटसाठी आणि AKS एजंट नोड पूलसाठी कोटा.
4. स्थानिक साधने: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 किंवा नंतरची आवृत्ती**, Python 3.13,
   `kubectl` आणि Azure `kubelogin`.
5. पूर्वावलोकनात वापरले जाणारे एक्स्टेन्शन्स:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

या धड्यातील ऑफलाइन भागांसाठी (प्रीफ्लाइट टूल आणि चाचण्यांसाठी) तुम्हाला फक्त अभ्यासक्रमाच्या
रिपॉझिटरी रूटमधील अवलंबित्वांची गरज आहे (`python -m pip install -r requirements.txt`).

---

## 1. एजंट्स तुमच्या स्वतःच्या AKS क्लस्टरवर का होस्ट करावेत?

याकडे निवड म्हणून पाहा **कंप्यूट कुठे चालते**. एजंट कोड, Responses प्रोटोकॉल आणि
एजंटला कॉल करण्याची पद्धत तीच राहते. फक्त त्याखालील मशीनची मालकी बदलते.

| निवडा... | पर्याय |
|---|---|
| **Foundry-व्यवस्थापित होस्टिंग** (धडे 4 आणि 5) | तुम्हाला कमीत कमी ऑपरेशनल काम हवे आहे. Microsoft होस्टिंग इन्फ्रास्ट्रक्चर चालवते. हा डीफॉल्ट पर्याय असून यात सर्वाधिक वैशिष्ट्ये आहेत. |
| **तुमचा स्वतःचा AKS क्लस्टर** (हा धडा) | धोरणानुसार वर्कलोड्स तुमच्या Kubernetes सीमेमध्ये चालणे आवश्यक आहे; तुमच्याकडे आधीपासून AKS प्रशासन, नेटवर्किंग, मॉनिटरिंग आणि क्षमता व्यवस्थापनाच्या पद्धती आहेत; किंवा एजंट कंप्यूटसाठी ग्राहक-व्यवस्थापित नेटवर्किंग, ओळखी, स्टोरेज आणि रेजिस्ट्री आवश्यक आहेत. |

जबाबदारी **सामायिक असते**:

| Microsoft व्यवस्थापित करते | तुम्ही व्यवस्थापित करता |
|---|---|
| Foundry Agent Service आणि त्याचे API | AKS क्लस्टर, नोड पूल, Kubernetes आवृत्त्या आणि नोड इमेजेस |
| तुमच्या क्लस्टरमध्ये इंस्टॉल केलेले Foundry घटक तैनात करणे आणि अद्ययावत करणे | व्हर्च्युअल नेटवर्क्स, DNS, रूट्स, फायरवॉल्स आणि खासगी एंडपॉइंट्स |
| एजंट ऑर्केस्ट्रेशन आणि प्रमाणीकृत कॉल रूटिंग | व्यवस्थापित ओळखी, भूमिका नियुक्त्या, स्टोरेज आणि Azure Container Registry |
| Foundry सेवा आरोग्य | एजंट कोड, कंटेनर इमेजेस, क्लस्टर क्षमता आणि तुमचे स्वतःचे मॉनिटरिंग |

> **मुख्य मुद्दा:** BYO AKS मुळे **ऑपरेशन्सची जबाबदारी** तुमच्याकडे येते. तुमच्या संघातील कोणालाही नोड पॅच करायचे नसतील
> इमेजेस आणि नोड पूलचा आकार व्यवस्थापित करायचा नसेल, तर Foundry-व्यवस्थापित होस्टिंग वापरत राहा.

---

## 2. हे कसे कार्य करते

Foundry हेच राहते **सेवेचे प्रवेशद्वार**. एजंट तुमच्या क्लस्टरमधील Kubernetes वर्कलोड म्हणून चालतो
समर्पित, सँडबॉक्स केलेल्या नोड पूलमध्ये. Foundry ने इंस्टॉल केलेले घटक (AKS एक्स्टेन्शन)
एजंट डिप्लॉयमेंटचे Kubernetes संसाधनांमध्ये रूपांतर करतात आणि त्यांच्याकडे विनंत्या रूट करतात.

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

जबाबदाऱ्या वेगळ्या ठेवण्यासाठी पाच ओळखी वापरल्या जातात. कोणती ओळख कशासाठी आहे हे माहीत असल्यास
डीबगिंगचे तास वाचतात:

| ओळख | उद्देश |
|---|---|
| **तुम्ही (ऑपरेटर)** | होस्टिंग कॉन्फिगरेशन तयार करता आणि एजंट तैनात करता. चालू एजंटद्वारे ही ओळख वापरली जात नाही. |
| **होस्टिंग व्यवस्थापित ओळख** | Foundry तुमच्या क्लस्टरमध्ये Foundry घटक इंस्टॉल आणि व्यवस्थापित करण्यासाठी ती वापरते. |
| **वर्कलोड व्यवस्थापित ओळख** | एजंट वर्कलोड्सद्वारे सेशन स्नॅपशॉट स्टोरेजपर्यंत पोहोचण्यासाठी वापरली जाते. |
| **AKS kubelet ओळख** | Azure Container Registry मधून तुमची एजंट इमेज आणताना नोडचे प्रमाणीकरण करते. एजंट कंटेनर स्वतःची इमेज आणत नाही. |
| **एजंट इन्स्टन्स ओळख** | तैनात केलेल्या एजंटची स्वतःची ओळख. तिला तुमच्या **मॉडेलपर्यंत**. |

प्रवेश आवश्यक आहे. प्रत्येक सेशनची होम डिरेक्टरी संग्रहित करून
स्टोरेज खात्यात **सेशन संग्रहित केले जातात आणि पुन्हा सुरू केले जातात**. त्यातील मजकूर Microsoft व्यवस्थापित करते; तो बदलला किंवा हटवला जाऊ शकतो
सूचना न देता. त्याला प्लॅटफॉर्मची स्थिती समजा, तुमचा स्वतःचा डेटा ठेवण्याची जागा नव्हे.

संपूर्ण [आर्किटेक्चर लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
नेटवर्क प्रवाह, अंतर्गत TLS आणि प्रमाणपत्र हाताळणीसाठी वाचा.

---

## 3. तयार करण्यापूर्वी मर्यादा तपासा

होस्ट केलेल्या एजंटची अनेक वैशिष्ट्ये दोन्ही होस्टिंग पर्यायांवर सारखीच कार्य करतात, पण सर्वच नाहीत. या
फरकांनुसार नियोजन करा (डिसेंबर 2026 च्या पूर्वावलोकनानुसार स्थिती; नेहमी पुन्हा तपासा
[वैशिष्ट्य उपलब्धता लेख](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**पूर्वावलोकनात समर्थित नाही:**

- **सोर्स कोडमधून तैनात करणे.** धडा 4 मधील `azure.yaml` वापरते `codeConfiguration`. AKS वर तुम्ही
  स्वतः **कंटेनर इमेज** पुरवली पाहिजे; म्हणूनच या धड्यात स्वतंत्र
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot आणि Teams वर थेट प्रकाशन.
- सेशन कंप्यूट कमांड्स आणि उघडे सेशन पोर्ट्स.
- एक्झिटसाठी Azure Policy प्रशासन, स्टार्टअप मेमरी स्नॅपशॉट्स आणि खासगी स्किल कॅटलॉग.
- हा **Microsoft Copilot हार्नेस**. प्रॉम्प्ट एजंटसाठी रनटाइम आहे (पहा
  [धडा 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  म्हणून तो येथे लागू होत नाही.

**उपलब्ध, पण काही फरकांसह:**

- समांतर सेशन्सची संख्या अवलंबून असते **तुमच्या नोड-पूल क्षमतेवर**, प्लॅटफॉर्मच्या ठरावीक मर्यादेवर नाही.
- सीक्रेटवर आधारित हेडर्स वगळता नेटवर्क एक्झिट धोरण उपलब्ध आहे.
- Terraform हे **स्वतंत्र** Terraform म्हणून कार्य करते, पण याद्वारे नाही `azd`.
- तृतीय-पक्ष रेजिस्ट्रीज (JFrog, Harbor) Kubernetes क्रेडेन्शियल प्रोव्हायडरद्वारे कार्य करतात, जो तुम्ही
  नोड्सवर इंस्टॉल करता.

**ज्ञात समस्या:** Japan West, Poland Central, Switzerland West, UK West आणि West Central US मध्ये,
Foundry कडून तुमच्या क्लस्टरकडे जाणारी वाहतूक **सार्वजनिक** नेटवर्क वापरते; कस्टम व्हर्च्युअल
नेटवर्क असले तरीही.

---

## 4. पायरी 1: तुमचा क्लस्टर तपासा

जवळपास योग्य असलेला क्लस्टर उशिरा आणि हळूहळू अयशस्वी होतो. पूर्वावलोकनासाठी विशिष्ट सेटिंग्ज आवश्यक आहेत, म्हणून
प्रथम त्या तपासा. या धड्यात [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)समाविष्ट आहे; हे एक छोटे टूल आहे जे
याचे आउटपुट वाचते `az aks show` आणि प्रत्येक दस्तऐवजीकृत आवश्यकतेचा निकाल **PASS**, **FAIL**
किंवा **WARN**.

| क्षेत्र | आवश्यकता |
|---|---|
| क्लस्टर | AKS **Standard** (Automatic नाही), Kubernetes **1.31 किंवा नंतरची आवृत्ती**, व्यवस्थापित ओळख (सेवा प्रिन्सिपल नाही) |
| नेटवर्किंग | **Azure CNI Overlay** किंवा **Azure CNI Pod Subnet**, सह **नेटवर्क धोरण** सक्षम (kubenet आणि Azure CNI Node Subnet अयशस्वी ठरतात) |
| ओळख | **OIDC issuer** आणि **Workload Identity** सक्षम |
| एजंट पूल | समर्पित **User** Azure Linux वरील पूल **Azure Linux** सह **`KataVmIsolation`**, किमान एक नोड, नोड इमेज `AKSAzureLinux-V3katagen2-202608.14.0` किंवा त्यानंतरची आवृत्ती आणि लेबल `agents.ai.azure.com/sandbox-node=true` |
| स्थिती | क्लस्टर **आणि** एजंट पूल दोन्हीमध्ये ही स्थिती दिसते `Succeeded` |
| प्रदेश | क्लस्टर **त्याच प्रदेशात** Foundry खात्याप्रमाणे आणि त्याच सबस्क्रिप्शनमध्ये आहे |

तुमच्या क्लस्टरवर हे चालवा (हे फक्त-वाचनासाठी आहे; ते फक्त कॉल करते `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

किंवा जतन केलेल्या आउटपुटवर चालवा; Azure प्रवेशाची अजिबात गरज नाही:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

काही चुका असलेला क्लस्टर असा दिसतो (हे कृत्रिम उदाहरण आहे):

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

एक्झिट कोड `0` काहीही अयशस्वी न झाल्यास `1` एखादी आवश्यकता अपयशी ठरल्यास आणि `2` क्लस्टर
वाचता येत नसल्यास असतो; त्यामुळे तुम्ही हे पाइपलाइनमध्ये वापरू शकता. हे कधीही सबस्क्रिप्शन किंवा संसाधन ID छापत नाही.

> **यशस्वी निकाल आवश्यक आहे, पण पुरेसा नाही.** हे टूल नेटवर्किंग आणि
> फायरवॉल नियम, परवानग्या, कोटा किंवा पूर्वावलोकन-सक्षमता तपासत नाही.

तुमच्याकडे सुसंगत क्लस्टर नाही? अधिकृत नमुना रिपॉझिटरीमध्ये
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
एक `provision_aks` क्लस्टर तयार करणारी स्क्रिप्ट (Azure CNI Overlay, OIDC, Workload Identity
आणि Kata सँडबॉक्स पूल)समाविष्ट आहे. प्रथम योजना पाहण्यासाठी ती एकदा `-Apply` वापरल्याशिवाय चालवा आणि नंतर
निकालावर प्रीफ्लाइट चालवा.

---

## 5. पायरी 2: नेटवर्किंग आणि परवानग्यांचे नियोजन करा

Foundry ला तुमच्या क्लस्टरपर्यंत पोहोचता आले पाहिजे आणि तुमच्या एजंट्सना त्यांच्या अवलंबित्वांपर्यंत पोहोचता आले पाहिजे. या
[नेटवर्क आणि फायरवॉल नियमांवर](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**तरतूद करण्यापूर्वी** काम करा. बहुतेक वेळा महत्त्वाचे ठरणारे मुद्दे:

- **इनबाउंड.** Foundry क्लस्टरमधील `foundry-router` सेवेपर्यंत पोहोचते. खासगी
  नेटवर्किंगमध्ये Foundry delegated subnet कडून TCP 443 ला परवानगी द्या (एक `/27` किंवा त्यापेक्षा मोठा सबनेट
  याला delegated केलेला `Microsoft.App/environments`) अंतर्गत लोड बॅलन्सर. तुमचे Foundry
  खाते खासगी व्हर्च्युअल नेटवर्क इंजेक्शन वापरत नसेल (आणि खाली नमूद केलेल्या ज्ञात-समस्या प्रदेशांमध्ये),
  Foundry त्याऐवजी **सार्वजनिक** लोड बॅलन्सर वापरते: त्याच्या IP वर TCP 443 ला
  `AzureMachineLearning` सेवा टॅगकडून (`AzureCloud` East US 2 आणि Sweden Central मध्ये)परवानगी द्या; तसेच
  TLS समाप्त करणारा प्रॉक्सी किंवा वेब ॲप्लिकेशन फायरवॉल त्याच्या पुढे ठेवू नका.
- **आउटबाउंड.** AKS एक्स्टेन्शन, Microsoft Container Registry, Microsoft Entra ID,
  तुमची रेजिस्ट्री, सेशन स्नॅपशॉट स्टोरेज, टेलिमेट्री आणि तुमच्या Foundry एंडपॉइंट्सना परवानगी द्या. लागू करू नका
  AKS कंट्रोल प्लेन, Microsoft Container Registry किंवा Entra साइन-इनवर TLS तपासणी.
- **हे एंडपॉइंट्स ब्लॉक केल्यास तरतूद किंवा एक्स्टेन्शन अपडेट्सची वेळ संपून जाऊ शकते**, म्हणून
  अडकलेले `azd provision` हे अनेकदा फायरवॉलची समस्या असते.

---

## 6. पायरी 3: एजंट आणि मॅनिफेस्ट वाचा

नमुना जाणीवपूर्वक छोटा ठेवला आहे, जेणेकरून **होस्टिंग** हा धडा असेल, एजंट नव्हे.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** हा Microsoft Agent Framework चा नेहमीचा एजंट आहे, जो
`ResponsesHostServer`द्वारे दिला जातो; धडा 4 प्रमाणेच. फक्त एक टूल अधिक आहे,
`describe_runtime`जे प्रतिसाद देणाऱ्या प्रक्रियेबद्दल माहिती देते (होस्टचे नाव, Python आवृत्ती
आणि Kubernetes सेवा व्हेरिएबल्स उपलब्ध आहेत का)यांची नोंद करण्यास मॉडेलला सूचना देते
टूल जे परत करते तेवढेच, त्यामुळे एजंट कधीही *दावा करत नाही* पुराव्याशिवाय AKS वर चालत असल्याचा.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** इमेज तयार करते. होस्ट केलेल्या एजंटची इमेज ऐकत असली पाहिजे
पोर्ट **8088** आणि उत्तर दिले पाहिजे `/readiness`प्रमाणे, जसे Lesson 4 मध्ये आहे.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** इथे BYO AKS दिसते. तीन भाग महत्त्वाचे आहेत:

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

- `agentHosting.clusterResourceId` सांगते `azd` Foundry प्रोजेक्ट कोणत्या क्लस्टरशी जोडायचा.
  हे नसल्यास, `azd` ते कनेक्शन तयार करत नाही. (तुम्ही Foundry संसाधन
  Azure पोर्टलमध्ये तयार करून **Connected AKS cluster**, निवडल्यास, पोर्टल कनेक्शन तयार करते आणि तुम्ही
  हा ब्लॉक काढून टाकता.)
- `docker` सह `remoteBuild: true` एक **कंटेनर**. असे काही नाही `codeConfiguration`,
  कारण AKS वर सोर्स डिप्लॉयमेंट समर्थित नाही.
- मॉडेल डिप्लॉयमेंट आहे `gpt-5.1`, अभ्यासक्रमातील मानक. अधिकृत Microsoft नमुन्यात
  `gpt-oss-120b` वापरले आहे आणि त्यासाठी क्लायंट लायब्ररी बदलल्या आहेत; या नमुन्यात बाकी अभ्यासक्रमाप्रमाणेच
  `FoundryChatClient` ठेवले आहे.

> **टीप.** Foundry खाते आणि AKS क्लस्टर एकाच **प्रदेशात** आणि त्याच
> सदस्यत्वात असणे आवश्यक आहे. क्लस्टरचा प्रदेश `AZURE_LOCATION` मध्ये सेट करा.

---

## 7. पायरी 4: तरतूद करा आणि डिप्लॉय करा

या कमांड्स चालवा `lesson-8-hosted-agents-on-aks`पासून. यामुळे बिल आकारले जाणारी संसाधने तयार होतात. खालील
प्लेसहोल्डर तुमच्या स्वतःच्या मूल्यांनी बदला आणि **ती कधीही कमिट करू नका**; `azd` पर्यावरणातील मूल्ये येथे साठवते
git-ignored `.azure/` फोल्डरमध्ये.

**1. शेलमध्ये प्रिव्ह्यू सक्षम करा, ज्यात `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. वातावरण तयार करा आणि ते तुमच्या क्लस्टरकडे निर्देशित करा:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundry ची तरतूद करा (खाते, प्रोजेक्ट, मॉडेल आणि AKS कनेक्शन)तयार करा, मग एजंट डिप्लॉय करा:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON मध्ये `instance_identity.principal_id`असल्यावर पुढे जा. ही **एजंट इंस्टन्सची
ओळख आहे** पायरी 2 मधील.

**4. एजंटला मॉडेलचा प्रवेश द्या.** एक्स्टेंशन तुमच्यासाठी ही भूमिका नियुक्त करत नाही. वापरा
या **एजंट इंस्टन्सच्या** प्रिन्सिपलचा, होस्टिंग किंवा वर्कलोड ओळखीचा नाही, आणि त्याला मॉडेल डिप्लॉयमेंट होस्ट करणाऱ्या
Foundry खात्यापुरते मर्यादित ठेवा:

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

दुसऱ्या उत्तरात `ORCHID`असले पाहिजे; यावरून Foundry सत्राने
संवाद जतन केला हे दिसते. `azd ai agent doctor` मॉडेल कॉल्सची चाचणी घेत नाही, त्यामुळे invoke हाच खरा कस आहे.
भूमिका नियुक्त्या लागू होण्यासाठी काही मिनिटे लागू शकतात; पहिला कॉल
प्राधिकरण त्रुटीसह अयशस्वी झाल्यास, थांबा आणि पुन्हा प्रयत्न करा.

---

## 8. पायरी 5: पडताळणी करा आणि व्यवस्थापन करा

तुमचा एजंट Foundry ने कसा ठेवला आहे हे पाहण्यासाठी **फक्त-वाचनाच्या** कमांड्स वापरा. ही संसाधने Foundry व्यवस्थापित करते, त्यामुळे ती पाहा; बदल करू नका.
संसाधने

तीन Kubernetes टूल्स (`az aks get-credentials`, `kubelogin` आणि `kubectl`) सर्वांनी वापरले पाहिजेत
तेच **kubeconfig फाइल**. या धड्यात खास फाइल वापरली आहे, जेणेकरून कमांड्स तुमचे
इतर क्लस्टर संदर्भ बदलू शकणार नाहीत; तसेच `KUBECONFIG` सेट केले आहे, जेणेकरून प्रत्येक टूलला ती सापडेल. पर्यावरण चल
फक्त सध्याच्या शेलसाठी टिकते, म्हणून या सर्व कमांड्स एकाच सत्रात चालवा.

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

नेमस्पेसच्या यादीत `foundry-system` आणि तुमच्या प्रोजेक्टचा नेमस्पेस शोधा. त्या
`foundry-router` सर्व्हिसला लोड बॅलन्सरचा IP पत्ता असला पाहिजे (नसून `<pending>`) आणि तिचा पॉड
असला पाहिजे `Ready`. `.azure/` फोल्डर git-ignored आहे, त्यामुळे kubeconfig कधीही कमिटमध्ये जाणार नाही.

द्वारे छापलेल्या सत्र ID चा वापर करून Foundry मधून एजंटचे स्वतःचे लॉग वाचा `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS वर निरीक्षणक्षमता दोन स्तरांची असते. Foundry नोंदवते **सेवा-बाजूचे invocation traces** या
तुमच्या प्रोजेक्टशी जोडलेल्या Application Insights संसाधनात. **तुम्ही** नोड,
Kubernetes, नेटवर्क, रजिस्ट्री आणि स्टोरेजची स्थिती तसेच तुम्ही चालवत असलेल्या कोणत्याही OpenTelemetry कलेक्टरची जबाबदारी घेता.

**समस्यानिवारण**

| लक्षण | तपासा |
|---|---|
| `azd provision` किंवा एक्स्टेंशनची स्थापना वेळ संपल्यामुळे अयशस्वी होते | AKS एक्स्टेंशन आणि Microsoft Container Registry एंडपॉइंट्ससाठीचे आउटबाउंड नियम |
| `azd provision` परवानगी त्रुटीसह अयशस्वी होते | तुमच्याकडे Owner किंवा Contributor सोबत Role Based Access Control Administrator असणे आवश्यक आहे. अन्यथा प्रशासकाला [संसाधने हाताने तयार करण्यास सांगा](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| मॉडेल प्राधिकरण त्रुटीमुळे Invoke अयशस्वी होते | भूमिका **एजंट इंस्टन्सच्या** प्रिन्सिपलला आणि **मॉडेल होस्ट करणाऱ्या खात्यापुरती**; लागू होण्यासाठी थांबा |
| अजून `instance_identity.principal_id` नाही | डिप्लॉयमेंट पूर्ण झालेली नाही. थांबा, मग पुन्हा चालवा `azd ai agent show --output json` आणि `azd ai agent doctor` |
| Foundry क्लस्टरपर्यंत पोहोचू शकत नाही | `foundry-router` ला लोड बॅलन्सरचा IP आहे, इनबाउंड नियम त्याच्याशी जुळतो आणि प्रदेश ज्ञात समस्यांच्या यादीत नाही याची खात्री करा |
| AKS सेटिंगला `azd` | ओळखत नाही `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` मध्ये **ते** शेल सेट केले आहे आणि तुमचे `microsoft.foundry` एक्स्टेंशन BYO AKS ला समर्थन देते (अधिकृत नमुन्यात नमूद आहे की मानक बंडलमध्ये प्रिव्ह्यू क्षमता अद्याप समाविष्ट नसेल) |
| `kubectl` चुकीचा क्लस्टर दाखवते किंवा साइन इन करण्यास सांगते | `KUBECONFIG` या धड्याच्या फाइलकडे निर्देश करते **या शेलमध्ये**. चालवा `kubectl config current-context`, मग चालवा `kubelogin convert-kubeconfig -l azurecli` पुन्हा |

अधिक सखोल निदानासाठी अधिकृत
[समस्यानिवारण मार्गदर्शक](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
पहा.

पुल-रिक्वेस्ट मूल्यमापन गेट्स, स्मोक टेस्ट्स आणि एजंट आवृत्त्यांच्या टप्प्याटप्प्याने प्रमोशनसाठी, पहा
[धडा 13: एजंट्ससाठी CI/CD](../lesson-13-agent-cicd/README.md).

पुल-रिक्वेस्ट मूल्यमापन गेट्स, स्मोक टेस्ट्स आणि एजंट आवृत्त्यांच्या टप्प्याटप्प्याने प्रमोशनसाठी, पहा
[धडा 13: एजंट्ससाठी CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. साफसफाई

तुम्ही ते हटवेपर्यंत AKS नोड्स, रजिस्ट्री, स्टोरेज आणि मॉडेल डिप्लॉयमेंटसाठी खर्च सुरूच राहतो.
काम पूर्ण झाल्यावर, तुमच्या संस्थेची मंजूर प्रक्रिया पाळा; उदाहरणार्थ,
Foundry संसाधने असलेला संसाधन गट हटवा:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

या धड्यासाठी तुम्ही AKS क्लस्टर तयार केला असल्यास तो स्वतंत्रपणे हटवा आणि स्थानिक
kubeconfig काढून टाका, जेणेकरून क्लस्टरची कोणतीही ओळखपत्रे शिल्लक राहणार नाहीत. तुमच्या मालकीची नसलेली संसाधने हटवू नका.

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

चाचण्या प्रत्येक पूर्वतपासणीची अट तपासतात (आणि प्रत्येक अट अयशस्वी होऊ शकते याची), Azure CLI आणि
ARM REST गुणधर्मांची स्पेलिंग, अहवालात संसाधन ID कधीही छापले जात नाहीत हे, मॅनिफेस्टमधील अपरिवर्तनीय अटी
(AKS शी जोडते, कंटेनर डिप्लॉय करते, `codeConfiguration`)नसते, आणि एजंट सुरू होऊन उत्तर देतो हे
`/readiness` प्रक्रियेअंतर्गत. CI देखील चालवते `azd ai agent doctor --local-only` मॅनिफेस्टवर.

---

## प्रत्यक्ष सराव

1. **चूक शोधा.** चे आउटपुट सेव्ह करा `az aks show` चाचणी क्लस्टरसाठी आणि पूर्वतपासणी चालवा.
   प्रत्येक अयशस्वी तपासणी दुरुस्त करा, किंवा अस्तित्वात असलेल्या क्लस्टरवर ती का बदलू शकत नाही हे स्पष्ट करा.
2. **होस्ट निवडा.** खालील परिस्थितींसाठी: (a) हॅकाथॉन डेमो, (b) ज्या बँकेच्या धोरणानुसार सर्व संगणकीय संसाधने
   तिच्या स्वतःच्या सदस्यत्वातील Kubernetes मध्येच असणे आवश्यक आहे, आणि (c) Kubernetes तज्ज्ञता नसलेला संघ,
   Foundry-व्यवस्थापित होस्टिंग आणि स्वतःचा AKS क्लस्टर यांपैकी निवड करा आणि कारण द्या.
3. **मॅनिफेस्ट वाचा.** मध्ये `azure.yaml`, एजंट कुठे चालेल हे ठरवणारी ओळ शोधा. ती
   हटवल्यास त्याच `azure.yaml` चे काय होते?
4. **ओळखींचा मागोवा घ्या.** प्रत्येक पायरीसाठी (इमेज पुल, सत्र स्नॅपशॉट, मॉडेल कॉल, Foundry एक्स्टेंशन स्थापित करणे
   यासाठी), ती कृती करणारी ओळख सांगा.
5. **Lesson 4 मधील एजंट रूपांतरित करा.** Lesson 4 मधील `azure.yaml` मध्ये काय बदलावे लागेल
   त्याचा एजंट AKS वर डिप्लॉय करण्यासाठी, आणि Lesson 4 मधील कोणती वैशिष्ट्ये गमवाल?

---

## संसाधने

- [तुमच्या स्वतःच्या AKS क्लस्टरवरील होस्ट केलेला एजंट (प्रिव्ह्यू)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [झटपट प्रारंभ: होस्ट केलेला एजंट AKS वर डिप्लॉय करा (प्रिव्ह्यू)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [पूर्वतयारी आणि AKS आवश्यकता (प्रिव्ह्यू)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [आर्किटेक्चर आणि संसाधने (प्रिव्ह्यू)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [वैशिष्ट्यांची उपलब्धता आणि मर्यादा (प्रिव्ह्यू)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS साठी नेटवर्क आणि फायरवॉल नियम कॉन्फिगर करा (प्रिव्ह्यू)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [तुमच्या AKS क्लस्टरवर होस्ट केलेल्या एजंट्ससाठी संसाधने हाताने तयार करा](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [तुमच्या स्वतःच्या AKS क्लस्टरवरील होस्ट केलेल्या एजंट्सचे समस्यानिवारण करा](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [अधिकृत नमुना: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service मधील होस्ट केलेले एजंट्स](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service दस्तऐवज](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->