# पाठ 5: प्रोडक्शन में होस्ट किए गए एजेंट — स्टोरेज, मेमोरी और गवर्नेंस

में [पाठ 4](../lesson-4-agentdeployment/README.md) आपने डेवलपर ऑनबोर्डिंग
एजेंट को **Microsoft Foundry होस्टेड एजेंट** के रूप में डिप्लॉय किया और उसके सामने ChatKit फ्रंटएंड रखा। उस
पाठ में इस सवाल का जवाब दिया गया था *"मैं एजेंट कैसे डिप्लॉय करूँ?"*. यह पाठ आगे आने वाले सवालों के जवाब देता है
किसी एंटरप्राइज़ में: **मेरे एजेंट का डेटा कहाँ स्टोर होता है? इसे कौन नियंत्रित करता है? मैं अनुपालन,
नेटवर्किंग और गवर्नेंस की ज़रूरतें कैसे पूरी करूँ?**

इस पाठ का सबसे महत्वपूर्ण विचार, **होस्टेड एजेंट** और
**कैपेबिलिटी होस्ट** के बीच का अंतर है — ये दो ऐसी अवधारणाएँ हैं जिन्हें आसानी से गड़बड़ाया जा सकता है, लेकिन ये बिल्कुल अलग
समस्याएँ हल करती हैं।

## सीखने के उद्देश्य

इस पाठ के अंत तक आप यह कर सकेंगे:

- समझा सकेंगे कि **होस्टेड एजेंट** आपको क्या देता है (Microsoft द्वारा प्रबंधित निष्पादन) और क्या **नहीं**.
- तय कर सकेंगे कि ऑर्केस्ट्रेशन का स्वामित्व किसके पास होगा: प्रॉम्प्ट एजेंट, Microsoft Copilot हार्नेस **(पूर्वावलोकन)** में
  Foundry, या आपका होस्टेड-एजेंट कोड।
- समझा सकेंगे कि **कैपेबिलिटी होस्ट** क्या है और आपको इसकी ठीक कब ज़रूरत पड़ती है।
- इनमें से चुन सकेंगे **बुनियादी एजेंट सेटअप** (Microsoft द्वारा प्रबंधित स्टोरेज) और **मानक एजेंट सेटअप**
  (अपने Azure संसाधन स्वयं लाएँ).
- समझ सकेंगे कि **बातचीत का इतिहास, फ़ाइल अपलोड और वेक्टर स्टोर** कैसे सुरक्षित रखे जाते हैं और उन्हें अपने Azure Cosmos DB, Azure Storage और Azure AI Search पर
  कैसे रीडायरेक्ट किया जाता है।
- गवर्नेंस नियंत्रण लागू कर सकेंगे: डेटा संप्रभुता, निजी नेटवर्किंग और **होस्टेड MCP टूल अनुमोदन**.

---

## पूर्वापेक्षाएँ

1. पूरा किया हुआ [पाठ 4](../lesson-4-agentdeployment/README.md) — आपने एक होस्टेड एजेंट डिप्लॉय कर लिया है।
2. एक **Microsoft Foundry** प्रोजेक्ट और संसाधन बनाने की अनुमति वाला Azure खाता
   (Cosmos DB, Storage, Azure AI Search) और सब्सक्रिप्शन में भूमिकाएँ असाइन करने की अनुमति/संसाधन समूह।
3. **Azure CLI** में प्रमाणित: `az login` (और `az account set --subscription <id>` यदि आपके पास
   एक से अधिक सब्सक्रिप्शन हों).
4. यदि आप वैकल्पिक प्रोविज़निंग प्रक्रिया अपनाते हैं, तो **Bicep के साथ Azure CLI** और
   चुने हुए मॉडल, SKU और क्षेत्र के लिए कोटा। इस पाठ के लिए Python पैकेज इंस्टॉल करने की ज़रूरत नहीं है।

> यह पाठ मुख्यतः अवधारणाओं और कंट्रोल प्लेन पर केंद्रित है। आप इसे शुरू से अंत तक पढ़ सकते हैं, बिना
> कुछ भी प्रोविज़न किए; फिर कॉन्फ़िगरेशन करने के लिए व्यावहारिक अभ्यास कर सकते हैं, जब आप
> मानक सेटअप के लिए तैयार हों।

---

## 1. होस्टेड एजेंट: Foundry आपके लिए क्या प्रबंधित करता है

एक **होस्टेड एजेंट** ऐसा एजेंट है जिसका *निष्पादन वातावरण* पूरी तरह Microsoft द्वारा प्रबंधित होता है
Foundry Agent Service द्वारा। जब आप कोई होस्टेड एजेंट डिप्लॉय करते हैं (जैसा कि आपने पाठ 4 में किया था), तो Foundry ये सुविधाएँ देता है:

- **कंप्यूट** — वह रनटाइम जो आपके एजेंट कोड और टूल चलाता है।
- **कंप्यूट का आकार** — Foundry सैंडबॉक्स का आवंटन प्रबंधित करता है; पाठ 4 के `azure.yaml` अनुरोध
  हर सैंडबॉक्स के लिए CPU और मेमोरी तय करते हैं।
- **पहचान** — एजेंट के लिए एक प्रबंधित पहचान, ताकि वह सीक्रेट के बिना Azure से प्रमाणित हो सके।
- **ऑब्ज़र्वेबिलिटी** — ट्रेसिंग और टेलीमेट्री (पाठ 3 का ऑब्ज़र्वेबिलिटी अनुभाग देखें).
- **सेशन प्रबंधन** — प्लेटफ़ॉर्म होस्टेड सेशन प्रबंधित करता है। कॉल करने वालों को अब भी यह बताना होगा कि
  बातचीत कौन-सी है, जवाबों की शृंखला बनाए रखनी होगी या अगले टर्न के लिए आवश्यक इतिहास भेजना होगा।

> **मुख्य बात:** आपको **नहीं** सिर्फ़ एक होस्टेड *एजेंट* चलाने के लिए कैपेबिलिटी होस्ट कॉन्फ़िगर करने की
> ज़रूरत नहीं है। होस्टेड एजेंट Microsoft द्वारा प्रबंधित इन्फ्रास्ट्रक्चर पर बिना अतिरिक्त सेटअप के काम करता है।

> **होस्टिंग विकल्प (पूर्वावलोकन).** डिफ़ॉल्ट रूप से Foundry कंप्यूट भी संचालित करता है। यदि आपके
> संगठन को एजेंट वर्कलोड अपने Kubernetes परिवेश के भीतर चलाने ज़रूरी हों, तो Foundry उसी
> कंटेनर एजेंट को आपके स्वामित्व वाले **AKS क्लस्टर पर होस्ट कर सकता है**. इससे क्लस्टर संचालन की ज़िम्मेदारी आपकी हो जाती है
> और सुविधाओं में अंतर होता है। देखें [पाठ 8](../lesson-8-hosted-agents-on-aks/README.md).

### डिप्लॉय किए गए होस्टेड एजेंट को संचालित करें

पाठ 4 की **इनिशियलाइज़ की गई डिप्लॉयमेंट डायरेक्टरी से** वर्शन और उसका कॉल करने योग्य
एंडपॉइंट जाँचें। `show` बताता है कि वर्शन सक्रिय है या नहीं; `endpoint show` बताता है कि क्लाइंट उससे कैसे
जुड़ सकते हैं। इनमें से कोई भी कमांड मॉडल अनुरोध नहीं भेजता।

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

नीचे Bash के लिए `agent_session_id` से प्राप्त `create` का उपयोग करें `SESSION_ID` नीचे (Bash)। यह सेशन
VM से पृथक सैंडबॉक्स है, **न कि** ट्रांसक्रिप्ट। आम तौर पर पहली बार उपयोग करने पर यह अपने आप बन जाता है;
पहले अनुरोध से पहले फ़ाइल रखने की ज़रूरत हो, तो इसे स्पष्ट रूप से बनाएँ।

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` चल रहे कंप्यूट को रिलीज़ करता है और सामान्य सेशन की फ़ाइलें सुरक्षित रखता है; `delete` स्थायी रूप से
सेशन और उसकी फ़ाइलें हटाता है। इनमें से कोई भी Responses बातचीत को हटाने का विकल्प नहीं है।
Foundry स्केल करता है **प्रति सेशन**, न कि प्रति रेप्लिका: पाठ 4 में तय CPU और RAM का बिल
हर सक्रिय सैंडबॉक्स के लिए आता है, जिसमें निलंबित होने तक का निष्क्रिय समय भी शामिल है। चुनने से पहले [होस्टेड एजेंट की क्षेत्रीय
उपलब्धता और मूल्य निर्धारण](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
जाँचें। इस अभ्यास के लिए किसी पूर्वावलोकन स्विच की ज़रूरत नहीं है।
एजेंट को टाइमर या इवेंट के आधार पर अपने आप चलाने के लिए देखें [पाठ 10: रूटीन](../lesson-10-routines/README.md) (पूर्वावलोकन).
पुल रिक्वेस्ट मूल्यांकन गेट, स्मोक टेस्ट, चरणबद्ध डिप्लॉयमेंट और प्रमोशन के लिए देखें
[पाठ 13: एजेंटों के लिए CI/और CD](../lesson-13-agent-cicd/README.md).

---

## 2. होस्टेड एजेंट, प्रॉम्प्ट एजेंट या Copilot हार्नेस?

में [पाठ 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)आपने डिप्लॉयमेंट के विवरण चुनने से पहले एजेंट का प्रकार चुना था। एक
होस्टेड एजेंट **का संबंध इस बात से है कि** आपका एजेंट कहाँ चलता है *लेकिन*, एजेंट का प्रकार और रनटाइम चुनने से यह भी तय होता है कि
ऑर्केस्ट्रेशन का स्वामित्व किसके पास होगा **Foundry पर होस्ट करने का**. यह अर्थ नहीं है कि आपके कंट्रोल फ़्लो को Foundry परिभाषित करता है।
Foundry में विकल्प

| ऑर्केस्ट्रेशन का स्वामित्व किसके पास है? | आप क्या बनाए रखते हैं | इसे कब चुनें | प्रॉम्प्ट एजेंट |
|---|---|---|---|
| **Foundry कॉन्फ़िगर किए गए मॉडल और समर्थित टूल का समन्वय करता है** | वर्शन किया हुआ विवरण: मॉडल, निर्देश और टूल | कॉन्फ़िगरेशन कार्य के लिए पर्याप्त है | Microsoft Copilot हार्नेस के साथ प्रॉम्प्ट एजेंट |
| **पूर्वावलोकन (Microsoft प्रबंधित लूप, टूल, स्किल, सैंडबॉक्स वर्कस्पेस और अंतर्निहित सबएजेंट डेलिगेशन संचालित करता है)** | प्रॉम्प्ट-एजेंट की परिभाषा और जाँचे-परखे टूल व स्किल | आपको रनटाइम संचालित किए बिना कई चरणों वाले टूल, स्किल, फ़ाइल या कमांड के काम की ज़रूरत है | होस्टेड एजेंट |
| **आप फ़्रेमवर्क और एप्लिकेशन कंट्रोल फ़्लो के मालिक हैं; Foundry होस्टिंग प्रबंधित करता है** | कोड, कंटेनर, डिपेंडेंसी, मिडलवेयर और रिकवरी व्यवहार | आपको कस्टम स्थिति, ब्रांचिंग, मानव अनुमोदन, हैंडऑफ़ या मल्टी-एजेंट ऑर्केस्ट्रेशन की ज़रूरत है | हार्नेस, प्रॉम्प्ट एजेंट के लिए एक |

रनटाइम विकल्प है **कोई दूसरा एजेंट प्रकार नहीं। प्रॉम्प्ट एजेंट**, हार्नेस के साथ या उसके बिना, Responses API के ज़रिए चलाए जाते हैं। होस्टेड एजेंट चुनें, यदि
आपको प्रबंधित लूप को कॉन्फ़िगर करने के बजाय फ़्रेमवर्क, डिपेंडेंसी या प्रोसेस मॉडल बदलना हो।
होस्टेड एजेंटों के लिए लंबे समय तक चलने वाली रेज़िलिएंस 28 अक्टूबर 2026 को
सामान्य रूप से उपलब्ध हुई
**आपके एप्लिकेशन को अब भी चेकपॉइंट और डुप्लिकेट कार्रवाई से सुरक्षा चाहिए।**; सिर्फ़ बातचीत बनाए रखने से यह सुविधा सक्षम नहीं होती।
मुख्य बात

> **Foundry में Microsoft Copilot हार्नेस:** पूर्वावलोकन **(इसे केवल एजेंट)**. बनाते समय चुनें; मौजूदा एजेंट पर स्विच करना समर्थित नहीं है। अपना मॉडल लाना
> समर्थित नहीं है, और Microsoft प्रोडक्शन वर्कलोड के लिए इस पूर्वावलोकन रनटाइम की अनुशंसा नहीं करता।
> डेटा से जुड़ा निर्णय अलग रखें।

कैपेबिलिटी होस्ट **अब भी तय करते हैं कि समर्थित Agent Service** डेटा कहाँ रहता है
— आपके चुने हुए एजेंट प्रकार से इसका फ़र्क नहीं पड़ता; वे ऑर्केस्ट्रेशन इंजन नहीं चुनते।
हार्नेस का बातचीत वर्कस्पेस स्थायी आउटपुट स्टोरेज का विकल्प नहीं है, और
कैपेबिलिटी होस्ट हर सैंडबॉक्स फ़ाइल या बाहरी टूल के डेटा को रीडायरेक्ट करने का स्विच नहीं है।
हर कनेक्ट की गई सेवा के स्टोरेज और अनुमोदन की सीमाओं की समीक्षा करें।

Copilot Studio अपने मानक हार्नेस के साथ Microsoft Copilot हार्नेस भी देता है।
इसमें प्राकृतिक भाषा से ऑथरिंग **(पूर्वावलोकन)**, स्किल, हुक, नेटिव Code Interpreter और मेमोरी
**(पूर्वावलोकन)** के लिए अलग सहायता और उपयोग-आधारित Copilot Credits बिलिंग है।
Studio का अपग्रेड **(पूर्वावलोकन)** मौजूदा एजेंट को वहीं बदलने के बजाय मानक एजेंट से नया हार्नेस एजेंट
बनाता है।
Foundry के पूर्वावलोकन संबंधी प्रतिबंध या बिलिंग की धारणाएँ किसी दूसरे प्लेटफ़ॉर्म पर लागू न करें।

---

## 3. होस्टेड एजेंट बनाम कैपेबिलिटी होस्ट

**होस्टेड एजेंट और कैपेबिलिटी होस्ट अलग-अलग समस्याएँ हल करते हैं.**

**होस्टेड एजेंट** Microsoft द्वारा प्रबंधित निष्पादन वातावरण देते हैं, जिसमें कंप्यूट, स्केलिंग,
पहचान, ऑब्ज़र्वेबिलिटी और सेशन प्रबंधन शामिल हैं। केवल **होस्टेड एजेंट चलाने के लिए आपको** कैपेबिलिटी होस्ट की
ज़रूरत नहीं है।

**कैपेबिलिटी होस्ट** की ज़रूरत तभी होती है, जब आप चाहते हैं कि Agent Service **ग्राहक के स्वामित्व वाले
संसाधनों का उपयोग करे** Microsoft द्वारा प्रबंधित स्टोरेज के बजाय। यदि आप डिफ़ॉल्ट
Microsoft द्वारा प्रबंधित स्टोरेज, वेक्टर सर्च और बातचीत को सुरक्षित रखने की व्यवस्था से संतुष्ट हैं, तो **कैपेबिलिटी होस्ट
कॉन्फ़िगर करने की ज़रूरत नहीं है.**

यदि आपके संगठन को **डेटा संप्रभुता, अनुपालन नियंत्रण या अपने
Azure Cosmos DB, Azure Storage Account और Azure AI Search संसाधनों में स्टोरेज की ज़रूरत है,**, तो
Agent Service को उन संसाधनों से जोड़ने के लिए कैपेबिलिटी होस्ट कॉन्फ़िगर करें।
नेटवर्किंग का चुनाव अलग से करें: निजी नेटवर्किंग बुनियादी और मानक, दोनों सेटअप में समर्थित है,
बशर्ते [नेटवर्किंग की ज़रूरतें पूरी हों](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

एक वाक्य में:

> एक **होस्टेड एजेंट** का संबंध इस बात से है कि *आपका एजेंट कहाँ चलता है*. एक **कैपेबिलिटी होस्ट** का संबंध इस बात से है कि *आपके एजेंट का
> डेटा कहाँ रहता है*.

| विषय | होस्टेड एजेंट | कैपेबिलिटी होस्ट |
|---------|--------------|-----------------|
| कंप्यूट / स्केलिंग / पहचान | ✅ उपलब्ध कराई जाती है | — |
| ऑब्ज़र्वेबिलिटी / ट्रेसिंग | ✅ उपलब्ध कराई जाती है | — |
| बातचीत और थ्रेड सेशन प्रबंधन | ✅ उपलब्ध कराया जाता है | रीडायरेक्ट करता है *जहाँ यह स्टोर होता है* |
| बातचीत का इतिहास कहाँ स्टोर होता है | डिफ़ॉल्ट रूप से Microsoft द्वारा प्रबंधित | आपका Azure Cosmos DB |
| अपलोड की गई फ़ाइलें कहाँ स्टोर होती हैं | डिफ़ॉल्ट रूप से Microsoft द्वारा प्रबंधित | आपका Azure Storage Account |
| वेक्टर एम्बेडिंग कहाँ स्टोर होते हैं | डिफ़ॉल्ट रूप से Microsoft द्वारा प्रबंधित | आपका Azure AI Search |
| एजेंट चलाने के लिए ज़रूरी? | केवल तभी, जब आप होस्टेड-एजेंट प्रकार चुनें | ❌ नहीं — वैकल्पिक |
| डेटा संप्रभुता के लिए ज़रूरी / अपना स्टोरेज लाएँ? | ❌ अकेले पर्याप्त नहीं | ✅ हाँ |

---

## 4. बुनियादी बनाम मानक एजेंट सेटअप

Foundry डेटा के इन दो कॉन्फ़िगरेशन को **बुनियादी** और **मानक** एजेंट सेटअप कहता है।

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### बुनियादी सेटअप कब बनाए रखें (कोई कैपेबिलिटी होस्ट नहीं)

- डेवलपमेंट, प्रोटोटाइप बनाना और टेस्टिंग।
- आंतरिक टूल, जहाँ Microsoft द्वारा प्रबंधित स्टोरेज आपकी डेटा-हैंडलिंग नीति के अनुरूप हो।
- आप कम-से-कम इन्फ्रास्ट्रक्चर के साथ काम करने वाला एजेंट पाने का सबसे तेज़ तरीका चाहते हैं।

### मानक सेटअप की ज़रूरत कब होती है (कैपेबिलिटी होस्ट)

- **डेटा संप्रभुता** — Agent Service का समर्थित डेटा आपकी Azure सब्सक्रिप्शन के/क्षेत्र में ही रहना चाहिए।
- **सुरक्षा नियंत्रण** — आपको अपने स्टोरेज अकाउंट, डेटाबेस और सर्च सेवाओं का उपयोग करना होगा।
- **अनुपालन** — डेटा कहाँ रहता है, इस बारे में आपके पास नियामक या संगठनात्मक ज़रूरतें हैं।

केवल निजी नेटवर्किंग के लिए मानक सेटअप ज़रूरी नहीं है। बुनियादी और मानक, दोनों सेटअप
BYO वर्चुअल नेटवर्क का समर्थन करते हैं; मानक सेटअप इसके अलावा समर्थित एजेंट डेटा को आपके संसाधनों में रखता है।

> **Microsoft की अनुशंसा:** उपयोग करें *अलग-अलग* Foundry खातों और/प्रोजेक्ट का, मानक बनाम
> बुनियादी सेटअप के लिए। स्टोरेज बदलने पर मौजूदा एजेंट परिभाषाएँ, फ़ाइलें, बातचीत और वेक्टर स्टोर **नहीं
> माइग्रेट होते** हैं। अपने काम कर रहे पाठ 4 के प्रोजेक्ट पर प्रयोग न करें।

---

## 5. कैपेबिलिटी होस्ट कैसे काम करते हैं

एक **कैपेबिलिटी होस्ट** एक सब-रिसोर्स है, जिसे आप **दो स्कोप पर**: Foundry **खाते**
और Foundry **प्रोजेक्ट में कॉन्फ़िगर करते हैं।**. यह Agent Service को बताता है कि एजेंट का डेटा कहाँ स्टोर और प्रोसेस करना है:
बातचीत का इतिहास, फ़ाइल अपलोड और वेक्टर स्टोर।

दो नियम सबसे ज़्यादा मायने रखते हैं:

1. **पहले खाता, फिर प्रोजेक्ट.** आप प्रोजेक्ट-स्तरीय कैपेबिलिटी होस्ट नहीं बना सकते, जब तक कि
   खाता-स्तरीय कैपेबिलिटी होस्ट पहले से मौजूद न हो।
2. **कॉन्फ़िगरेशन इनहेरिट नहीं होता.** Agent Service वास्तव में जिस **प्रोजेक्ट** कैपेबिलिटी होस्ट को पढ़ता है, वही तय करता है कि वह किन स्टोरेज,
   बातचीत और/वेक्टर संसाधनों का उपयोग करे। खाता-स्तरीय/कनेक्शन
   अपने आप *नहीं* किसी प्रोजेक्ट द्वारा उपयोग किए जाते — प्रोजेक्ट कैपेबिलिटी होस्ट को उन्हें स्पष्ट रूप से
   संदर्भित करना होगा।

### मानक सेटअप के लिए आवश्यक कनेक्शन

कैपेबिलिटी होस्ट उन **कनेक्शनों** (का संदर्भ देते हैं, जो आपके Foundry खाते/या प्रोजेक्ट में बनाए गए हों) और आपके Azure संसाधनों की ओर
इशारा करते हों:

| कैपेबिलिटी होस्ट प्रॉपर्टी | स्टोर करता है | आपका Azure संसाधन |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | एजेंट परिभाषाएँ और बातचीत का इतिहास | Azure Cosmos DB |
| `storageConnections` | फ़ाइल अपलोड / ब्लॉब स्टोरेज | Azure Storage Account |
| `vectorStoreConnections` | पुनर्प्राप्ति के लिए वेक्टर एम्बेडिंग/सर्च | Azure AI Search |
| `aiServicesConnections` *(वैकल्पिक)* | आपकी अपनी मॉडल डिप्लॉयमेंट | Azure OpenAI |

हर कनेक्शन में ये भरे होने चाहिए: `authType`, `category`, `target` (सेवा का **एंडपॉइंट URL**, न कि
संसाधन ID), और `metadata.ResourceId` (पूरा Azure संसाधन ID) अन्यथा Agent Service
रनटाइम पर संसाधन का पता नहीं लगा पाएगा।

### कैपेबिलिटी होस्ट कॉन्फ़िगर करना (कंट्रोल प्लेन)

नया टेस्ट वातावरण बनाने के लिए Microsoft का [मानक सेटअप Bicep टेम्पलेट](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
उपयोग करें। यह स्टोरेज सेवाओं को प्रोविज़न या कनेक्ट करता है, कनेक्शन और भूमिका असाइनमेंट कॉन्फ़िगर करता है,
और आवश्यक क्रम में कैपेबिलिटी होस्ट बनाता है। डिप्लॉय करने **से**
पहले टेम्पलेट के पैरामीटर पढ़ें: अपने क्षेत्र के लिए समर्थित `gpt-5.1` मॉडल वर्शन और क्षमता चुनें, किसी डिफ़ॉल्ट मॉडल को स्वीकार करने के बजाय
और वैकल्पिक टेलीमेट्री संसाधनों की समीक्षा करें। इससे शुल्क लग सकता है,
भले ही कोई एजेंट का उपयोग न करे। ज़रूरत पड़ने पर सार्वजनिक नेटवर्क टेम्पलेट के बजाय [निजी नेटवर्क सेटअप](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
का उपयोग करें।

निम्नलिखित **Azure Resource Manager** अनुरोध केवल दो capability-host
संसाधन; वे **नहीं** बनाते; वे backing services, permissions या connections नहीं बनाते। पहले
बनाएँ **account** capability host और सफल provisioning की प्रतीक्षा करें:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

फिर ऐसा **project** capability host बनाएँ जो आपके connections का संदर्भ देता हो:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **याद रखने योग्य सीमाएँ:**
> - **प्रत्येक scope में केवल एक capability host.** उसी scope में दूसरा बनाने पर यह लौटता है `409 Conflict`.
> - **कोई अपडेट नहीं.** कॉन्फ़िगरेशन बदलने के लिए आपको **हटाकर फिर से बनाना होगा** capability host को।
> - **हटाना विनाशकारी है.** capability host हटाने से agents की उन files तक पहुँच समाप्त हो जाती है,
>   जिन conversations और vector stores की ओर उसका संकेत था।

### सत्यापित करें कि यह काम करता है

कॉन्फ़िगरेशन के बाद, एक परीक्षण conversation चलाएँ और पुष्टि करें कि:

- conversations यहाँ दिखाई देती हैं: **आपका Azure Cosmos DB**.
- अपलोड की गई files यहाँ दिखाई देती हैं: **आपका Azure Storage account**.
- vector data यहाँ दिखाई देता है: **आपका Azure AI Search index**.

---

## 6. मेमोरी और संदर्भ प्रबंधन

"Session management" (एक Hosted Agent सुविधा) और "threads कहाँ संग्रहीत होते हैं" (एक Capability Host से जुड़ी चिंता
मिलकर आपके agent को) मेमोरी **देते हैं:**:

- एक Foundry **conversation** क्रमबद्ध chat items रखती है। वैकल्पिक रूप से Responses API
  कॉल को chain कर सकती है `previous_response_id`, जैसा कि Lesson 4 के smoke tests में है। यह
  मनमानी process state संग्रहीत करने या पिछली सभी chats याद रखने जैसा नहीं है।
- पर **बुनियादी सेटअप**, thread की/conversation state, Microsoft-प्रबंधित storage में रहती है।
- मानक सेटअप **में**, यही state यहाँ स्थायी रूप से संग्रहीत होती है: **आपका Azure Cosmos DB** के ज़रिए
  `threadStorageConnections` — जिससे आपको टिकाऊ, query की जा सकने वाली और आपके नियंत्रण में conversation history मिलती है।

Lesson 4 का **ChatKit thread** backend के SQLite database में एक अलग रिकॉर्ड है। इसके
हाल के items अगली request पर फिर चलाए जाते हैं। Capability Host **नहीं** उस
database, traces, MCP traffic या बाहरी tool data को Cosmos DB में ले जाता। retention, access और deletion policies बनाते समय उन प्रतियों का
अलग से हिसाब रखें।

**दीर्घकालिक मेमोरी (पूर्वावलोकन).** एक conversation में एक chat याद रहती है। अलग-अलग conversations में उपयोगकर्ता के तथ्यों को
याद रखने के लिए Foundry memory store का उपयोग करें, जिसकी चर्चा
[Lesson 14 में है](../lesson-14-memory-and-skills/README.md).

---

## 7. शासन और सुरक्षा जाँच-सूची

hosted agent को prototype से production में ले जाते समय इस जाँच-सूची का उपयोग करें:

- [ ] **agent के प्रकार और runtime के चुनाव का दस्तावेज़ बनाएँ;** Foundry में
      Microsoft Copilot harness **(पूर्वावलोकन)** जैसे preview runtimes को production में न डालें।
- [ ] **बुनियादी और मानक सेटअप में से चुनें** §4 के प्रश्नों के आधार पर — इस निर्णय का दस्तावेज़ बनाएँ।
- [ ] **डेटा संप्रभुता:** यदि आवश्यक हो, तो conversation history के लिए Capability Hosts कॉन्फ़िगर करें
      (Cosmos DB), files के लिए (Storage)और vectors के लिए (AI Search) आपके subscription/क्षेत्र में ही रहें।
- [ ] **निजी नेटवर्किंग:** बुनियादी या मानक सेटअप के लिए समर्थित BYO virtual-network कॉन्फ़िगरेशन चुनें,
      और यह मानने के बजाय कि सारा tool traffic आपके नेटवर्क के
      भीतर ही रहता है, बाहर जाने वाली निर्भरताओं की समीक्षा करें।
- [ ] **RBAC:** न्यूनतम आवश्यक विशेषाधिकार दें। capability hosts बनाने के लिए **Contributor** की भूमिका
      Foundry account पर चाहिए; आपके Azure संसाधनों तक पहुँच देने के लिए **User Access Administrator**
      या **Owner**.
- [ ] **Hosted MCP tool का शासन:** उन सभी MCP servers की समीक्षा करें जिन्हें आपका agent कॉल कर सकता है और एक
      **अनुमोदन मोड** (देखें §8)तय करें। किसी बिना-समीक्षा किए बाहरी tool को production agent के सामने कभी उपलब्ध न कराएँ।
- [ ] **अवलोकनीयता:** पुष्टि करें कि tracing/telemetry चालू है (Lesson 3 में) ताकि आप tool calls का ऑडिट कर सकें।
- [ ] **लागत:** BYO संसाधन (Cosmos DB, AI Search, Storage) का बिल *आपके* subscription पर आता है —
      इनका आकार तय करें और निगरानी करें। बुनियादी सेटअप में storage, प्रबंधित सेवा में शामिल होता है।

---

## 8. Hosted MCP tools और अनुमोदन कार्यप्रवाह

Lesson 4 का Developer Onboarding Agent पहले से ही एक **Hosted MCP tool** — यानी
[Microsoft Learn MCP server](https://learn.microsoft.com/en-us/training/support/mcp) — उपयोग करता है, जिसे इस तरह जोड़ा गया है:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

यह **Model Context Protocol ((MCP))** एक खुला मानक है, जो agent को एक समान interface के ज़रिए
बाहरी tools खोजने और कॉल करने देता है। **Hosted MCP tools** Foundry को agent की ओर से
MCP server कॉल करने देते हैं। Production में शासन के दो उपाय महत्वपूर्ण हैं:

- **`approval_mode`** — यह नियंत्रित करता है कि कोई मानव/कॉलर हर tool invocation को मंज़ूरी दे या नहीं।
  - `never_require` Microsoft Learn जैसे विश्वसनीय, केवल-पढ़ने वाले server के लिए सुविधाजनक है।
  - ऐसे servers के लिए जो **लिख सकते हैं** या संवेदनशील प्रणालियों तक पहुँच सकते हैं, अनुमोदन अनिवार्य करें ताकि कॉल
    चलने से पहले उसकी समीक्षा हो। यही आपका **अनुमोदन कार्यप्रवाह**.
- **Server की अनुमति-सूची** — केवल उन्हीं MCP servers से जुड़ें जिनकी आपने समीक्षा की है और जिन पर भरोसा करते हैं। MCP
  URL को किसी भी अन्य production निर्भरता की तरह समझें।

> **डिज़ाइन अभ्यास:** कागज़ पर policy बदलकर इसे `always_require`करें। आप कहाँ
> tool का नाम और arguments दिखाएँगे, समीक्षक को authenticate करेंगे और उसका अनुमोदन या अस्वीकृति
> agent को वापस भेजेंगे? Lesson 4 का केवल-पाठ वाला ChatKit adapter **नहीं** उस round trip को लागू करता;
> केवल flag बदलने से पुष्टि करने वाला UI नहीं बन जाएगा।

---

## क्या सत्यापित किया गया

10 दिसंबर 2026 को जाँचा गया, `azd` 1.40.2 और `azure.ai.agents` 1.3.1 को एक अस्थायी
Microsoft Foundry project पर, Lesson 4 के agent का उपयोग करके।

- **लाइव चलाया गया:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` और `delete --force`.
- **CLI के बजाय SDK के ज़रिए लाइव चलाएँ:** — session बनाना, सूचीबद्ध करना और दिखाना। परीक्षण मशीन पर sign-in में देरी के कारण, समकक्ष
  और `azd ai agent sessions create`, `list` calls `show` कभी-कभी विफल हुए, इसलिए
  इन तीन subcommands के लिए [तैनात hosted agent का संचालन](#operate-a-deployed-hosted-agent) वास्तविक परिवेश में
  सत्यापित नहीं किया गया (हालाँकि वे CLI help में मौजूद हैं).
- **नहीं चलाया गया:** Capability Hosts वाला मानक सेटअप (अनुभाग 3 से 5), अपना storage लाना और
  शासन जाँच-सूची। इन अनुभागों को डिज़ाइन मार्गदर्शन मानें और अपने परिवेश में कोई command चलाने से पहले लिंक किए गए
  Learn पृष्ठ पर उसकी जाँच करें।

---

## व्यावहारिक अभ्यास

1. **परिदृश्य का वर्गीकरण करें.** इनमें से प्रत्येक के लिए तय करें कि *बुनियादी* या *मानक* सेटअप उपयुक्त है और कारण बताएँ:
   (a) हैकाथॉन डेमो, (b) PII संभालने वाला स्वास्थ्य सेवा onboarding assistant, (c) एक आंतरिक
   FAQ bot, (d) ऐसा बैंक agent जिसे सारा डेटा क्षेत्र के भीतर रखना हो।
2. **storage का नक्शा बनाएँ.** Lesson 4 के agent के लिए बताएँ कि कौन-सी capability-host property इन चीज़ों को संग्रहीत करेगी:
   उसका (a) chat history, (b) अपलोड की गई कर्मचारी files, (c) vector embeddings।
3. **अनुमोदन कार्यप्रवाह डिज़ाइन करें.** agent में एक काल्पनिक "create Jira ticket" MCP tool जोड़ें।
   आप `approval_mode` किसका उपयोग करेंगे और क्यों?
4. **लागत का समझौता.** अधिक ट्रैफ़िक वाले agent के लिए बुनियादी
   से मानक सेटअप पर जाने की लागत संबंधी प्रभावों पर दो या तीन वाक्य लिखें।
5. **परिदृश्य का वर्गीकरण करें: prompt agent, prompt agent + Copilot harness, या hosted agent.**
   इनके लिए चुनें: (a) समर्थित search tools का उपयोग करने वाला FAQ, (b) केवल preview में उपलब्ध ऐसा प्रयोग जो skills और shell commands का उपयोग करके
   files पर शोध करता है, और (c) custom
   middleware, approvals और विशेषज्ञों को सौंपने की सुविधा वाला production onboarding workflow। बताएँ कि orchestration की ज़िम्मेदारी किसकी है और
   Microsoft Copilot harness **(पूर्वावलोकन)** को Foundry में production के लिए क्यों नहीं चुनना चाहिए।

---

## संसाधन

- [मानक सेटअप का Bicep template और पूर्वापेक्षाएँ](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [मानक agent सेटअप (अंतर्निहित enterprise readiness)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [अपने संसाधनों का उपयोग करें](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [अपने agent का परिवेश सेट करें (बुनियादी बनाम मानक)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Foundry Agent Service के लिए निजी नेटवर्किंग सेट करें](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [अपने project में connection जोड़ें](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service का अवलोकन](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service में prompt agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [prompt agents के साथ Microsoft Copilot harness का उपयोग करें (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness की घोषणा और hosted-agent की resilience](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio में Microsoft Copilot harness द्वारा संचालित agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot के लिए declarative और custom engine agents की तुलना करें](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service के साथ Microsoft Agent Framework का एकीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [लंबे समय तक चलने वाले hosted agents की resilience](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service के लिए networking विकल्प](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [अपने AKS cluster पर hosted agent (पूर्वावलोकन)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — देखें [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio में Harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Copilot Studio में Microsoft Copilot harness पर अपग्रेड करें (पूर्वावलोकन)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**सफ़ाई:** यदि आपने एक समर्पित lab उपलब्ध कराया था, तो उसके संसाधनों की समीक्षा करें और lab
पूरा होने पर resource group हटाएँ। केवल agent हटाने से उसके BYO
search, database, storage या monitoring संसाधनों का बिल आना बंद नहीं होता। साझा संसाधनों को न हटाएँ।

**पिछला:** [Lesson 4 — Agent Deployment](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **अगला:** [Lesson 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->