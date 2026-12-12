# పాఠం 8: మీ స్వంత AKS క్లస్టర్‌లో హోస్ట్ చేసిన ఏజెంట్లు (ప్రివ్యూ)

లో [పాఠం 4](../lesson-4-agentdeployment/README.md) మీరు హోస్ట్ చేసిన ఏజెంట్‌ను అమలు చేశారు; Microsoft
Foundry దాన్ని మీ కోసం నడిపింది. [పాఠం 5](../lesson-5-hosted-agents-production/README.md) లో మీరు
దాన్ని ఎలా నియంత్రించాలో తెలుసుకున్నారు. చాలా బృందాలకు అక్కడితో ఆగడం సరైన నిర్ణయం.

కొన్ని సంస్థలకు మరో అవసరం ఉంటుంది: **ఏజెంట్ పనిభారాలు తాము ఇప్పటికే నిర్వహిస్తున్న
Kubernetes పరిధిలోనే నడవాలి**, తమ సొంత నెట్‌వర్కింగ్, విధానాలు, పర్యవేక్షణ మరియు
సామర్థ్య ప్రణాళికతో. Foundry యొక్క **మీ స్వంత AKS క్లస్టర్‌లో హోస్ట్ చేసిన ఏజెంట్** అని కూడా పిలిచే
**మీ స్వంత AKS‌ను తీసుకురండి (BYO AKS)**, లక్షణం ఈ అవసరాన్ని దృష్టిలో పెట్టుకుని రూపొందించబడింది. మీ ఏజెంట్ మీ సొంతమైన Azure
Kubernetes Service (AKS) క్లస్టర్‌లో నడుస్తుంది; **Foundry Agent Service మాత్రం దాన్ని
అమలు చేయడానికి, సంస్కరణలు నిర్వహించడానికి, పిలవడానికి మీరు ఉపయోగించే స్థలంగా ఉంటుంది**.

> **ప్రివ్యూ.** మీ స్వంత AKS క్లస్టర్‌లో హోస్ట్ చేసిన ఏజెంట్ ప్రస్తుతం **పబ్లిక్ ప్రివ్యూలో ఉంది**. దీనికి
> [Microsoft Azure ప్రివ్యూలకు సంబంధించిన అనుబంధ వినియోగ నిబంధనలు](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> వర్తిస్తాయి; ఫీచర్ల సమాహారం మారవచ్చు. Microsoft యొక్క స్వంత నమూనా కూడా *కాదు* ఒక
> ఉత్పత్తి వినియోగానికి సిద్ధంగా ఉన్న నమూనాగా పేర్కొనబడలేదు. ప్రివ్యూ కోసం ప్రారంభించబడిన సబ్‌స్క్రిప్షన్, ప్రాంతం కూడా అవసరం. AKS నోడ్‌లు, మోడల్ డిప్లాయ్‌మెంట్, కంటైనర్ రిజిస్ట్రీ, నిల్వ, టెలిమెట్రీ అన్నింటికీ
> Azure ఛార్జీలు
> **విధించబడతాయి**.

> **ఈ రిపాజిటరీలో ధృవీకరించినవి.** ఈ పాఠంలోని ప్రీఫ్లైట్ సాధనం, నమూనా ఏజెంట్,
> మానిఫెస్ట్, పరీక్షలు Azure ఖాతా అవసరం లేని ఆఫ్‌లైన్ CI తనిఖీలతో కవర్ చేయబడ్డాయి.
> కంటైనర్ ఇమేజ్ స్థానికంగా నిర్మించబడింది: `/readiness` HTTP 200ను తిరిగి ఇచ్చింది; Docker హెల్త్
> తనిఖీ విజయవంతమైంది. GitHub-హోస్ట్ చేసిన వర్క్‌ఫ్లో ఇంకా అమలు కాలేదు.
> ప్రొవిజనింగ్, డిప్లాయ్‌మెంట్, క్లస్టర్ ధృవీకరణ దశలు Microsoft Learn,
> అధికారిక నమూనాను అనుసరిస్తాయి; అయితే ఈ కోర్సు వాటిని **ప్రారంభం నుంచి చివరివరకు అమలు చేయలేదు**: వాటికి ప్రివ్యూ ప్రారంభించబడిన
> సబ్‌స్క్రిప్షన్, చార్జీలు విధించే AKS నోడ్‌లు అవసరం. ముఖ్యంగా, `gpt-5.1` తో చేసే డిప్లాయ్‌మెంట్
> `FoundryChatClient` ఈ కోర్సులో ఎంచుకున్న విధానం; అధికారిక నమూనా `gpt-oss-120b`ను ఉపయోగిస్తుంది. ఫీచర్‌ను ఆధారంగా చేసుకుని ప్రణాళికలు రూపొందించే ముందు, ప్రస్తుత స్థితి కోసం
> [ఫీచర్ లభ్యత కథనాన్ని](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> చూడండి.

## అభ్యసన లక్ష్యాలు

ఈ పాఠం ముగిసే సమయానికి మీరు చేయగలిగేవి:

- ఏజెంట్‌ను ఎప్పుడు మీ స్వంత **AKS క్లస్టర్‌లో హోస్ట్ చేయాలో** Foundry నిర్వహించే హోస్టింగ్‌కు బదులుగా నిర్ణయించండి.
- ఎవరు దేనిని నిర్వహిస్తారో **వివరించండి** (Foundry, మీరు, Azure) మరియు ఏ **ఐడెంటిటీలు** పాల్గొంటాయో తెలుసుకోండి.
- మీ రూపకల్పనను నిర్మించే ముందు దానిపై ప్రభావం చూపే ప్రివ్యూ **పరిమితులను** జాబితా చేయండి.
- **AKS క్లస్టర్‌ను** అమలు చేయగల ప్రీఫ్లైట్ సాధనంతో డాక్యుమెంట్ చేసిన అవసరాలకు సరిపోల్చండి.
- Foundry ప్రాజెక్ట్‌ను క్లస్టర్‌కు అనుసంధానించి, `azure.yaml` కంటైనర్‌ను **డిప్లాయ్ చేసే**
  ను చదవండి.
- ఏజెంట్‌ను డిప్లాయ్ చేయండి, పిలవండి, పర్యవేక్షించండి; ఏ భాగాలను మీరే పర్యవేక్షించాలో తెలుసుకోండి.

---

## ముందస్తు అవసరాలు

1. పూర్తి చేసిన [పాఠం 4](../lesson-4-agentdeployment/README.md) (లో హోస్ట్ చేసిన ఏజెంట్ అంటే ఏమిటో మీకు తెలుసు)
   మరియు [పాఠం 5](../lesson-5-hosted-agents-production/README.md).
2. BYO AKS ప్రివ్యూ కోసం ప్రారంభించబడిన Azure సబ్‌స్క్రిప్షన్, ప్రాంతం **అవసరం**. Foundry తనకు తోడ్పడే
   ఐడెంటిటీలు, పాత్ర కేటాయింపులను సృష్టించేందుకు మీ ఖాతాకు **Owner**, లేదా
   **Contributor** తో పాటు **Role Based Access Control Administrator**, సబ్‌స్క్రిప్షన్‌లో ఉండాలి.
   నిర్వాహకుడు వీటిని ముందుగానే ఏర్పాటు చేయవచ్చు; చూడండి:
   [వనరులను మాన్యువల్‌గా సిద్ధం చేయడం](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Global Standard డిప్లాయ్‌మెంట్, AKS ఏజెంట్ నోడ్ పూల్‌కు కోటా `gpt-5.1` అవసరం.
4. స్థానిక సాధనాలు: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 లేదా తదుపరిది**, Python 3.13,
   `kubectl` మరియు Azure `kubelogin`.
5. ప్రివ్యూ ఉపయోగించే ఎక్స్‌టెన్షన్‌లు:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

ఈ పాఠంలోని ఆఫ్‌లైన్ భాగాల కోసం (ప్రీఫ్లైట్ సాధనం, పరీక్షలు) మీకు కోర్సుకు సంబంధించిన
రిపాజిటరీ రూట్‌లోని డిపెండెన్సీలు మాత్రమే అవసరం (`python -m pip install -r requirements.txt`).

---

## 1. మీ స్వంత AKS క్లస్టర్‌లో ఏజెంట్లను ఎందుకు హోస్ట్ చేయాలి?

దీన్ని ఇలా భావించండి: **కంప్యూట్ ఎక్కడ ఉంటుందో ఎంచుకోవడం**. ఏజెంట్ కోడ్, Responses ప్రోటోకాల్,
ఏజెంట్‌ను పిలిచే విధానం మారవు. కింద ఉన్న యంత్రాల యాజమాన్యం మాత్రమే మారుతుంది.

| ఎంచుకోండి... | ఎప్పుడు |
|---|---|
| **Foundry నిర్వహించే హోస్టింగ్** (పాఠాలు 4, 5) | మీకు అత్యల్ప నిర్వహణ పని కావాలంటే. Microsoft హోస్టింగ్ మౌలిక సదుపాయాలను నడుపుతుంది. ఇదే డిఫాల్ట్ ఎంపిక; ఇందులో అత్యధిక ఫీచర్లు ఉన్నాయి. |
| **మీ స్వంత AKS క్లస్టర్** (ఈ పాఠం) | పనిభారాలు మీ Kubernetes పరిధిలోనే నడవాలని విధానం నిర్దేశించినప్పుడు; మీకు ఇప్పటికే AKS పాలన, నెట్‌వర్కింగ్, పర్యవేక్షణ, సామర్థ్య పద్ధతులు ఉన్నప్పుడు; లేదా ఏజెంట్ కంప్యూట్ కోసం కస్టమర్ నిర్వహించే నెట్‌వర్కింగ్, ఐడెంటిటీలు, నిల్వ, రిజిస్ట్రీ అవసరమైనప్పుడు. |

బాధ్యత **భాగస్వామ్యమైనది**:

| Microsoft నిర్వహించేవి | మీరు నిర్వహించేవి |
|---|---|
| Foundry Agent Service, దాని APIలు | AKS క్లస్టర్, నోడ్ పూల్‌లు, Kubernetes సంస్కరణలు, నోడ్ ఇమేజ్‌లు |
| మీ క్లస్టర్‌లో ఇన్‌స్టాల్ చేసిన Foundry భాగాలను డిప్లాయ్ చేయడం, నవీకరించడం | వర్చువల్ నెట్‌వర్క్‌లు, DNS, రూట్‌లు, ఫైర్‌వాల్‌లు, ప్రైవేట్ ఎండ్‌పాయింట్‌లు |
| ఏజెంట్ ఆర్కెస్ట్రేషన్, ధృవీకరించిన ఇన్‌వొకేషన్ రూటింగ్ | మేనేజ్‌డ్ ఐడెంటిటీలు, పాత్ర కేటాయింపులు, నిల్వ, Azure Container Registry |
| Foundry సేవ ఆరోగ్యం | ఏజెంట్ కోడ్, కంటైనర్ ఇమేజ్‌లు, క్లస్టర్ సామర్థ్యం, మీ స్వంత పర్యవేక్షణ |

> **ముఖ్యాంశం:** BYO AKS వల్ల **నిర్వహణ** మీపైకి వస్తుంది. మీ బృందంలో నోడ్
> ఇమేజ్‌లకు ప్యాచ్‌లు వేయడానికి, నోడ్ పూల్‌ల పరిమాణాన్ని నిర్ణయించడానికి ఎవరూ లేకపోతే, Foundry నిర్వహించే హోస్టింగ్‌నే ఉపయోగించండి.

---

## 2. ఇది ఎలా పనిచేస్తుంది

Foundryనే **సేవకు ప్రవేశ ద్వారం**. ఏజెంట్ మీ
క్లస్టర్‌లోని ప్రత్యేకమైన, శాండ్‌బాక్స్ చేసిన నోడ్ పూల్‌లో Kubernetes పనిభారంగా నడుస్తుంది. Foundry ఇన్‌స్టాల్ చేసిన భాగాలు (AKS ఎక్స్‌టెన్షన్)
ఏజెంట్ డిప్లాయ్‌మెంట్‌లను Kubernetes వనరులుగా మార్చి, అభ్యర్థనలను వాటికి మళ్లిస్తాయి.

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

బాధ్యతలను వేరుగా ఉంచేందుకు ఐదు ఐడెంటిటీలు ఉపయోగపడతాయి. ఏది ఏదో తెలుసుకుంటే
డీబగ్గింగ్‌లో గంటల సమయం ఆదా అవుతుంది:

| ఐడెంటిటీ | ఉద్దేశం |
|---|---|
| **మీరు (నిర్వాహకుడు)** | హోస్టింగ్ కాన్ఫిగరేషన్‌ను సృష్టించి, ఏజెంట్‌లను డిప్లాయ్ చేస్తారు. నడుస్తున్న ఏజెంట్ దీనిని ఉపయోగించదు. |
| **హోస్టింగ్ మేనేజ్‌డ్ ఐడెంటిటీ** | మీ క్లస్టర్‌లో Foundry భాగాలను ఇన్‌స్టాల్ చేసి నిర్వహించడానికి Foundry దీన్ని ఉపయోగిస్తుంది. |
| **పనిభార మేనేజ్‌డ్ ఐడెంటిటీ** | సెషన్ స్నాప్‌షాట్ నిల్వను చేరుకోవడానికి ఏజెంట్ పనిభారాలు దీన్ని ఉపయోగిస్తాయి. |
| **AKS kubelet ఐడెంటిటీ** | Azure Container Registry నుంచి మీ ఏజెంట్ ఇమేజ్‌ను పొందేటప్పుడు నోడ్‌ను ధృవీకరిస్తుంది. ఏజెంట్ కంటైనర్ తన ఇమేజ్‌ను తానే పొందదు. |
| **ఏజెంట్ ఇన్‌స్టెన్స్ ఐడెంటిటీ** | డిప్లాయ్ చేసిన ఏజెంట్‌కు చెందిన ఐడెంటిటీ. దీనికి మీ **మోడల్**. |

ప్రతి సెషన్ హోమ్ డైరెక్టరీని ఆర్కైవ్ చేయడం ద్వారా ఏజెంట్ సెషన్‌లు నిలిపివేయబడి, తిరిగి ప్రారంభించబడతాయి; అవి
నిల్వ ఖాతాకు **ఆర్కైవ్ చేయబడతాయి; ఆ ఖాతా మీ సొంతం**. దాని కంటెంట్‌ను Microsoft నిర్వహిస్తుంది; అవి మారవచ్చు లేదా తొలగించబడవచ్చు
ఎలాంటి ముందస్తు నోటీసు లేకుండా. దాన్ని మీ స్వంత డేటా నిల్వ చేసే చోటుగా కాకుండా, ప్లాట్‌ఫారమ్ స్థితిగా పరిగణించండి.

పూర్తి [ఆర్కిటెక్చర్ కథనాన్ని](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
చదివి నెట్‌వర్క్ ప్రవాహాలు, అంతర్గత TLS, సర్టిఫికెట్ నిర్వహణ గురించి తెలుసుకోండి.

---

## 3. నిర్మించే ముందు పరిమితులను తనిఖీ చేయండి

హోస్ట్ చేసిన ఏజెంట్ ఫీచర్లలో చాలా వరకు రెండు హోస్టింగ్ ఎంపికల్లో ఒకేలా పనిచేస్తాయి; కానీ అన్నీ కాదు. ఈ
తేడాలను దృష్టిలో పెట్టుకుని (ప్రణాళిక చేయండి. ఇవి డిసెంబర్ 2026 ప్రివ్యూ నాటి స్థితి; ఎల్లప్పుడూ మళ్లీ తనిఖీ చేయండి:
[ఫీచర్ లభ్యత కథనం](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**ప్రివ్యూలో మద్దతు లేనివి:**

- **సోర్స్ కోడ్ నుంచి డిప్లాయ్ చేయడం.** పాఠం 4లోని `azure.yaml` ను ఉపయోగిస్తుంది `codeConfiguration`. AKSలో మీరు
  కంటైనర్ ఇమేజ్‌ను **మీరే అందించాలి** అందుకే ఈ పాఠంలో దానికి ప్రత్యేకంగా ఒకటి ఉంది
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot, Teamsకు నేరుగా ప్రచురించడం.
- సెషన్ కంప్యూట్ ఆదేశాలు, బహిర్గతం చేసిన సెషన్ పోర్ట్‌లు.
- ఎగ్రెస్ కోసం Azure Policy పాలన, ప్రారంభ మెమరీ స్నాప్‌షాట్‌లు, ప్రైవేట్ స్కిల్ కేటలాగ్.
- ది **Microsoft Copilot హార్నెస్**. ఇది ప్రాంప్ట్ ఏజెంట్ల కోసం రన్‌టైమ్ (చూడండి
  [పాఠం 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  కాబట్టి ఇది ఇక్కడ వర్తించదు.

**తేడాలతో అందుబాటులో ఉన్నవి:**

- ఏకకాల సెషన్‌ల సంఖ్య **మీ నోడ్ పూల్ సామర్థ్యంపై ఆధారపడి ఉంటుంది**, ప్లాట్‌ఫారమ్ నిర్ణయించిన స్థిర పరిమితిపై కాదు.
- రహస్యాల ఆధారిత హెడర్‌లు మినహా, నెట్‌వర్క్ ఎగ్రెస్ విధానం అందుబాటులో ఉంది.
- Terraform ఇలా పనిచేస్తుంది: **స్వతంత్ర** Terraformగా; అయితే దీని ద్వారా కాదు `azd`.
- థర్డ్-పార్టీ రిజిస్ట్రీలు (JFrog, Harbor) మీరు ఇన్‌స్టాల్ చేసే Kubernetes credential provider ద్వారా పనిచేస్తాయి; దాన్ని
  నోడ్‌లలో ఇన్‌స్టాల్ చేయాలి.

**తెలిసిన సమస్య:** Japan West, Poland Central, Switzerland West, UK West, West Central US ప్రాంతాల్లో
Foundry నుంచి మీ క్లస్టర్‌కు వెళ్లే ట్రాఫిక్ **పబ్లిక్** నెట్‌వర్క్‌ను ఉపయోగిస్తుంది; కస్టమ్ వర్చువల్
నెట్‌వర్క్ ఉన్నప్పటికీ.

---

## 4. దశ 1: మీ క్లస్టర్‌ను తనిఖీ చేయండి

దాదాపు సరైన క్లస్టర్ కూడా చివరి దశలో నెమ్మదిగా విఫలమవుతుంది. ప్రివ్యూకు నిర్దిష్ట సెట్టింగ్‌లు అవసరం కాబట్టి,
ముందుగా వాటిని తనిఖీ చేయండి. ఈ పాఠంలో [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)ఉన్న ఒక చిన్న సాధనం
దీని అవుట్‌పుట్‌ను చదివి `az aks show` డాక్యుమెంట్ చేసిన ప్రతి అవసరాన్ని ఇలా నివేదిస్తుంది: **PASS**, **FAIL**
లేదా **WARN**.

| విభాగం | అవసరం |
|---|---|
| క్లస్టర్ | AKS **Standard** (Automatic కాదు), Kubernetes **1.31 లేదా తదుపరిది**, మేనేజ్‌డ్ ఐడెంటిటీ (సర్వీస్ ప్రిన్సిపల్ కాదు) |
| నెట్‌వర్కింగ్ | **Azure CNI Overlay** లేదా **Azure CNI Pod Subnet**, తో పాటు **నెట్‌వర్క్ విధానం** ప్రారంభించబడి ఉండాలి (kubenet, Azure CNI Node Subnet విఫలమవుతాయి) |
| ఐడెంటిటీ | **OIDC issuer** మరియు **Workload Identity** ప్రారంభించబడి ఉండాలి |
| ఏజెంట్ పూల్ | ప్రత్యేకమైన **User** పూల్, **Azure Linux** పై ఉండాలి; అందులో **`KataVmIsolation`**, కనీసం ఒక నోడ్, నోడ్ ఇమేజ్ `AKSAzureLinux-V3katagen2-202608.14.0` లేదా తదుపరిది, అలాగే లేబుల్ ఉండాలి `agents.ai.azure.com/sandbox-node=true` |
| స్థితి | క్లస్టర్ **మరియు** ఏజెంట్ పూల్ రెండూ ఈ స్థితిని చూపించాలి `Succeeded` |
| ప్రాంతం | క్లస్టర్ Foundry ఖాతా ఉన్న **అదే ప్రాంతంలో** అదే సబ్‌స్క్రిప్షన్‌లో ఉండాలి |

దీన్ని మీ క్లస్టర్‌పై అమలు చేయండి (ఇది చదవడానికి మాత్రమే; కేవలం `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

లేదా Azureకు ఎలాంటి యాక్సెస్ లేకుండా, సేవ్ చేసిన అవుట్‌పుట్‌పై అమలు చేయండి:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

కొన్ని తప్పులున్న క్లస్టర్ ఇలా కనిపిస్తుంది (ఇది కృత్రిమ ఉదాహరణ):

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

ఏదీ విఫలం కానప్పుడు ఎగ్జిట్ కోడ్ `0` గా ఉంటుంది, `1` అవసరం విఫలమైనప్పుడు `2` గా ఉంటుంది; క్లస్టర్
చదవలేనప్పుడు కూడా అలాగే ఉంటుంది. అందువల్ల దీన్ని పైప్‌లైన్‌లో ఉపయోగించవచ్చు. ఇది సబ్‌స్క్రిప్షన్ లేదా వనరుల IDలను ఎప్పుడూ ప్రింట్ చేయదు.

> **పరీక్షలో ఉత్తీర్ణత అవసరం, కానీ అది ఒక్కటే సరిపోదు.** ఈ సాధనం నెట్‌వర్కింగ్‌ను,
> ఫైర్‌వాల్ నియమాలు, అనుమతులు, కోటా లేదా ప్రివ్యూ ప్రారంభించబడిందో లేదో తనిఖీ చేయదు.

అనుకూలమైన క్లస్టర్ లేదా? అధికారిక నమూనా రిపాజిటరీలో
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
ఒక `provision_aks` క్లస్టర్‌ను సృష్టించే స్క్రిప్ట్ (Azure CNI Overlay, OIDC, Workload Identity
మరియు Kata శాండ్‌బాక్స్ పూల్ ఉన్నాయి). ముందుగా ప్రణాళికను సమీక్షించేందుకు `-Apply` లేకుండా ఒక్కసారి అమలు చేసి, ఆపై
ఫలితంపై ప్రీఫ్లైట్‌ను అమలు చేయండి.

---

## 5. దశ 2: నెట్‌వర్కింగ్, అనుమతుల ప్రణాళిక

Foundry మీ క్లస్టర్‌ను చేరుకోవాలి; మీ ఏజెంట్‌లు తమ డిపెండెన్సీలను చేరుకోవాలి. ఈ
[నెట్‌వర్క్, ఫైర్‌వాల్ నియమాలను](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**ప్రొవిజన్** చేయడానికి ముందు అనుసరించండి. ఎక్కువగా ప్రభావం చూపే అంశాలు:

- **ఇన్‌బౌండ్.** Foundry క్లస్టర్‌లోని `foundry-router` సేవను చేరుకుంటుంది. ప్రైవేట్
  నెట్‌వర్కింగ్‌లో, Foundryకి కేటాయించిన సబ్‌నెట్ నుంచి TCP 443ను అనుమతించండి; అది (ఒక `/27` లేదా అంతకంటే పెద్ద సబ్‌నెట్
  కు కేటాయించబడిన `Microsoft.App/environments`) దాని అంతర్గత లోడ్ బ్యాలెన్సర్‌కు చేరాలి. మీ Foundry
  ఖాతా ప్రైవేట్ వర్చువల్ నెట్‌వర్క్ ఇంజెక్షన్‌ను ఉపయోగించకపోతే, (మరియు కింద పేర్కొన్న తెలిసిన సమస్య ప్రాంతాల్లో ఉంటే,),
  Foundry **పబ్లిక్** లోడ్ బ్యాలెన్సర్‌ను ఉపయోగిస్తుంది. దాని IPకు TCP 443ను
  `AzureMachineLearning` సర్వీస్ ట్యాగ్ (`AzureCloud` నుంచి East US 2, Sweden Centralలో అనుమతించండి), అలాగే దాని ముందు TLSను ముగించే
  ప్రాక్సీ లేదా వెబ్ అప్లికేషన్ ఫైర్‌వాల్‌ను ఉంచవద్దు.
- **అవుట్‌బౌండ్.** AKS ఎక్స్‌టెన్షన్, Microsoft Container Registry, Microsoft Entra ID,
  మీ రిజిస్ట్రీ, సెషన్ స్నాప్‌షాట్ నిల్వ, టెలిమెట్రీ, మీ Foundry ఎండ్‌పాయింట్‌లకు అనుమతి ఇవ్వండి. వీటికి
  TLS తనిఖీని వర్తింపజేయవద్దు: AKS కంట్రోల్ ప్లేన్, Microsoft Container Registry, Entra సైన్-ఇన్.
- **ఈ ఎండ్‌పాయింట్‌లను నిరోధిస్తే ప్రొవిజనింగ్ లేదా ఎక్స్‌టెన్షన్ నవీకరణలు సమయం ముగిసిపోవచ్చు;**, కాబట్టి
  ఆగిపోయిన `azd provision` ది తరచుగా ఫైర్‌వాల్ సమస్య అయి ఉంటుంది.

---

## 6. దశ 3: ఏజెంట్, మానిఫెస్ట్‌ను చదవండి

నమూనాను ఉద్దేశపూర్వకంగా సరళంగా ఉంచాం, తద్వారా **హోస్టింగ్** ఈ పాఠంలో ప్రధానాంశంగా ఉంటుంది; ఏజెంట్ కాదు.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** సాధారణ Microsoft Agent Framework ఏజెంట్; దీన్ని
`ResponsesHostServer`ద్వారా అందిస్తారు. ఇది పాఠం 4లో ఉన్నట్లే. ఒకే అదనపు అంశం ఈ సాధనం:
`describe_runtime`, ఇది (హోస్ట్ పేరు, Python సంస్కరణ
మరియు Kubernetes సేవ వేరియబుల్‌లు ఉన్నాయో లేదో)సమాధానం ఇచ్చే ప్రక్రియ గురించి వాస్తవాలను నివేదించమని మోడల్‌కు సూచనలు ఇస్తుంది.
సాధనం తిరిగి ఇచ్చే సమాచారాన్నే మాత్రమే ఉపయోగిస్తుంది, కాబట్టి ఏజెంట్ ఎప్పుడూ *తాను నడుస్తున్నట్లు చెప్పదు* ఆధారం లేకుండా AKSపై.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** చిత్రాన్ని నిర్మిస్తుంది. హోస్ట్ చేసిన ఏజెంట్ చిత్రం తప్పనిసరిగా వినాలి
పోర్ట్ **8088** మరియు సమాధానం ఇవ్వాలి `/readiness`, Lesson 4లో ఉన్నట్లుగా.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** BYO AKS ఎక్కడ కనిపిస్తుందో అదే. మూడు అంశాలు ముఖ్యం:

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

- `agentHosting.clusterResourceId` చెబుతుంది `azd` Foundry ప్రాజెక్ట్‌ను ఏ క్లస్టర్‌కు అనుసంధానించాలో.
  అది లేకపోతే, `azd` ఆ అనుసంధానాన్ని సృష్టించదు. (మీరు Foundry వనరును
  Azure పోర్టల్‌లో సృష్టించి, **Connected AKS cluster**, ఎంచుకుంటే, పోర్టల్ అనుసంధానాన్ని చేస్తుంది; మీరు
  ఈ బ్లాక్‌ను తీసివేయండి.)
- `docker` తో `remoteBuild: true` ఒక **కంటైనర్‌ను**. అక్కడ లేదు `codeConfiguration`,
  ఎందుకంటే AKSలో సోర్స్ డిప్లాయ్‌మెంట్‌కు మద్దతు లేదు.
- మోడల్ డిప్లాయ్‌మెంట్ `gpt-5.1`; కోర్సులో అనుసరించే ప్రమాణం. అధికారిక Microsoft నమూనా
  `gpt-oss-120b` ను ఉపయోగించి, దాని కోసం క్లయింట్ లైబ్రరీలను మారుస్తుంది; ఈ నమూనా మిగతా కోర్సులో ఉన్నదే
  `FoundryChatClient` ఉంచుతుంది.

> **గమనిక.** Foundry ఖాతా మరియు AKS క్లస్టర్ తప్పనిసరిగా **ఒకే ప్రాంతంలో** మరియు ఒకే
> సబ్‌స్క్రిప్షన్‌లో ఉండాలి. దీన్ని సెట్ చేయండి `AZURE_LOCATION` క్లస్టర్ ప్రాంతానికి.

---

## 7. దశ 4: ప్రొవిజన్ చేసి డిప్లాయ్ చేయండి

వీటిని ఇక్కడి నుంచి అమలు చేయండి `lesson-8-hosted-agents-on-aks`. ఇవి బిల్ అయ్యే వనరులను సృష్టిస్తాయి. వీటిని మార్చండి
ప్లేస్‌హోల్డర్‌లను మీ స్వంత విలువలతో భర్తీ చేసి, **వాటిని ఎప్పుడూ కమిట్ చేయవద్దు**; `azd` పర్యావరణ విలువలను
git ద్వారా విస్మరించబడే `.azure/` ఫోల్డర్‌లో నిల్వ చేస్తుంది.

**1. అమలు చేసే షెల్‌లో ప్రివ్యూను ప్రారంభించండి `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. వాతావరణాన్ని సృష్టించి, దాన్ని మీ క్లస్టర్‌కు అనుసంధానించండి:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundryని ప్రొవిజన్ చేయండి (ఖాతా, ప్రాజెక్ట్, మోడల్ మరియు AKS కనెక్షన్)తర్వాత ఏజెంట్‌ను డిప్లాయ్ చేయండి:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSONలో ఇది ఉన్నప్పుడు కొనసాగించండి `instance_identity.principal_id`. అదే **ఏజెంట్ ఇన్‌స్టెన్స్
ఐడెంటిటీ** దశ 2 నుంచి.

**4. ఏజెంట్‌కు మోడల్‌కు యాక్సెస్ ఇవ్వండి.** ఎక్స్‌టెన్షన్ మీ తరఫున ఈ పాత్రను కేటాయించదు. దీన్ని ఉపయోగించండి
ను **ఏజెంట్ ఇన్‌స్టెన్స్** ప్రిన్సిపల్‌గా ఉపయోగించండి; హోస్టింగ్ లేదా వర్క్‌లోడ్ ఐడెంటిటీని కాదు. దాని పరిధిని
మోడల్ డిప్లాయ్‌మెంట్‌ను హోస్ట్ చేసే Foundry ఖాతాకు పరిమితం చేయండి:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. సిద్ధంగా ఉందో తనిఖీ చేసి, ఏజెంట్‌తో మాట్లాడండి:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

రెండో సమాధానంలో ఇది ఉండాలి `ORCHID`, దీని ద్వారా Foundry సెషన్
సంభాషణను `azd ai agent doctor` నిలుపుకుందని తెలుస్తుంది. ఇది మోడల్ కాల్‌లను పరీక్షించదు, కాబట్టి invoke చేయడమే నిజమైన పరీక్ష.
పాత్ర కేటాయింపులు అమల్లోకి రావడానికి కొన్ని నిమిషాలు పట్టవచ్చు; మొదటి కాల్‌లో
అనుమతి లోపం వస్తే, వేచి ఉండి మళ్లీ ప్రయత్నించండి.

---

## 8. దశ 5: ధృవీకరించి నిర్వహించండి

ఉపయోగించండి **చదవడానికి మాత్రమే అనుమతించే** కమాండ్‌లతో Foundry మీ ఏజెంట్‌ను ఎలా ఉంచిందో చూడండి. ఈ
వనరులను Foundry నిర్వహిస్తుంది, కాబట్టి చూడండి కానీ మార్చవద్దు.

మూడు Kubernetes టూల్స్ (`az aks get-credentials`, `kubelogin` మరియు `kubectl`) అన్నీ తప్పనిసరిగా ఉపయోగించాలి
అదే **kubeconfig ఫైల్‌ను**. ఈ పాఠం కోసం ప్రత్యేక ఫైల్‌ను ఉపయోగిస్తాం, తద్వారా కమాండ్‌లు మీ
ఇతర క్లస్టర్ సందర్భాలను మార్చలేవు; అలాగే సెట్ చేస్తాం `KUBECONFIG` ప్రతి టూల్ దాన్ని కనుగొనేలా. పర్యావరణ వేరియబుల్
ప్రస్తుత షెల్‌కు మాత్రమే వర్తిస్తుంది, కాబట్టి ఈ కమాండ్‌లన్నింటినీ ఒకే సెషన్‌లో అమలు చేయండి.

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

నేమ్‌స్పేస్‌ల జాబితాలో, వెతకండి `foundry-system` మరియు మీ ప్రాజెక్ట్ నేమ్‌స్పేస్‌ను. ఆ
`foundry-router` సర్వీస్‌కు లోడ్ బ్యాలెన్సర్ IP ఉండాలి (కాదు `<pending>`) దాని పాడ్
గా ఉండాలి `Ready`. ఆ `.azure/` ఫోల్డర్ git ద్వారా విస్మరించబడుతుంది, కాబట్టి kubeconfig ఎప్పటికీ కమిట్‌లోకి వెళ్లదు.

ఏజెంట్ స్వంత లాగ్‌లను Foundry ద్వారా చూడండి; ఇందుకు ముద్రించిన సెషన్ IDని ఉపయోగించండి `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKSలో, పరిశీలనకు రెండు పొరలు ఉంటాయి. Foundry నమోదు చేసేవి **సర్వీస్ వైపు ఇన్‌వొకేషన్ ట్రేస్‌లను** కు
మీ ప్రాజెక్ట్‌కు అనుసంధానించిన Application Insights వనరులో. **మీరు** నోడ్,
Kubernetes, నెట్‌వర్క్, రిజిస్ట్రీ, స్టోరేజ్ ఆరోగ్యానికి, అలాగే మీరు నడిపే ఏ OpenTelemetry కలెక్టర్‌కైనా బాధ్యత వహిస్తారు.

**ట్రబుల్‌షూటింగ్**

| లక్షణం | తనిఖీ చేయండి |
|---|---|
| `azd provision` లేదా ఎక్స్‌టెన్షన్ ఇన్‌స్టాల్ గడువు ముగుస్తుంది | AKS ఎక్స్‌టెన్షన్ మరియు Microsoft Container Registry ఎండ్‌పాయింట్‌ల కోసం అవుట్‌బౌండ్ నియమాలు |
| `azd provision` అనుమతి లోపంతో విఫలమవుతుంది | మీకు Owner, లేదా Role Based Access Control Administratorతో పాటు Contributor పాత్ర అవసరం. లేకపోతే నిర్వాహకుడిని [వనరులను మాన్యువల్‌గా సిద్ధం చేయమని అడగండి](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| మోడల్ అనుమతి లోపంతో Invoke విఫలమవుతుంది | పాత్రను **ఏజెంట్ ఇన్‌స్టెన్స్** ప్రిన్సిపల్‌కు కేటాయించి, పరిధిని **మోడల్‌ను హోస్ట్ చేసే ఖాతాకు పరిమితం చేయాలి**; అమల్లోకి రావడానికి వేచి ఉండండి |
| ఇంకా `instance_identity.principal_id` లేదు | డిప్లాయ్‌మెంట్ ఇంకా పూర్తికాలేదు. వేచి ఉండి, ఆపై మళ్లీ అమలు చేయండి `azd ai agent show --output json` మరియు `azd ai agent doctor` |
| Foundry క్లస్టర్‌ను చేరుకోలేకపోతోంది | `foundry-router` కు లోడ్ బ్యాలెన్సర్ IP ఉందని, ఇన్‌బౌండ్ నియమం దానికి సరిపోతుందని, ఆ ప్రాంతం తెలిసిన సమస్యల జాబితాలో లేదని నిర్ధారించండి |
| AKS సెట్టింగ్‌ను గుర్తించడం లేదు `azd` | మీరు సెట్ చేశారు `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` ను **ఆ** షెల్‌లో, అలాగే మీ `microsoft.foundry` ఎక్స్‌టెన్షన్ BYO AKSకు మద్దతు ఇస్తోంది (అధికారిక నమూనా ప్రకారం, ప్రామాణిక బండిల్‌లో ప్రివ్యూ సామర్థ్యం ఇంకా ఉండకపోవచ్చు) |
| `kubectl` తప్పు క్లస్టర్‌ను చూపుతోంది లేదా సైన్ ఇన్ చేయమని అడుగుతోంది | `KUBECONFIG` ఈ షెల్‌లో పాఠం ఫైల్‌ను సూచిస్తోంది **ఈ షెల్‌లో**. అమలు చేయండి `kubectl config current-context`, ఆపై అమలు చేయండి `kubelogin convert-kubeconfig -l azurecli` మళ్లీ |

మరింత లోతైన విశ్లేషణ కోసం అధికారిక
[ట్రబుల్‌షూటింగ్ గైడ్‌ను చూడండి](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

పుల్ రిక్వెస్ట్ మూల్యాంకన గేట్‌లు, స్మోక్ టెస్ట్‌లు, ఏజెంట్ వెర్షన్‌ల దశలవారీ ప్రమోషన్ కోసం చూడండి
[పాఠం 13: ఏజెంట్‌ల కోసం CI/CD](../lesson-13-agent-cicd/README.md).

పుల్ రిక్వెస్ట్ మూల్యాంకన గేట్‌లు, స్మోక్ టెస్ట్‌లు, ఏజెంట్ వెర్షన్‌ల దశలవారీ ప్రమోషన్ కోసం చూడండి
[పాఠం 13: ఏజెంట్‌ల కోసం CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. క్లీన్ అప్

మీరు తొలగించే వరకు AKS నోడ్‌లు, రిజిస్ట్రీ, స్టోరేజ్ మరియు మోడల్ డిప్లాయ్‌మెంట్‌కు ఖర్చులు వస్తూనే ఉంటాయి
వాటిని. పని పూర్తయ్యాక, ఉదాహరణకు
Foundry వనరులు ఉన్న రిసోర్స్ గ్రూప్‌ను తొలగించడం ద్వారా, మీ సంస్థ ఆమోదించిన విధానాన్ని అనుసరించండి:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

ఈ పాఠం కోసం సృష్టించినట్లయితే AKS క్లస్టర్‌ను విడిగా తొలగించండి; స్థానిక
kubeconfigనూ తొలగించి, క్లస్టర్ ఆధారాలు మిగలకుండా చూడండి. మీకు చెందినవి కాని వనరులను తొలగించవద్దు.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## ఆఫ్‌లైన్ భాగాలను పరీక్షించండి

రిపాజిటరీ రూట్ నుంచి:

```bash
python -m unittest -v tests.test_aks_hosting
```

పరీక్షలు ప్రతి ప్రీఫ్లైట్ అవసరాన్ని తనిఖీ చేస్తాయి (మరియు వాటిలో ప్రతి ఒక్కటీ విఫలమయ్యేలా చేస్తాయి), Azure CLI మరియు
ARM REST ప్రాపర్టీ స్పెల్లింగ్‌లు, నివేదిక ఎప్పుడూ రిసోర్స్ IDలను ముద్రించకపోవడం, మానిఫెస్ట్ నియమాలు
(AKSను అనుసంధానించడం, కంటైనర్‌ను డిప్లాయ్ చేయడం, ఏదీ `codeConfiguration`)కాదు, అలాగే ఏజెంట్ ప్రారంభమై సమాధానం ఇస్తుందో
`/readiness` ప్రాసెస్‌లోనే. CI కూడా అమలు చేస్తుంది `azd ai agent doctor --local-only` మానిఫెస్ట్‌పై.

---

## ప్రయోగాత్మక వ్యాయామాలు

1. **తప్పును గుర్తించండి.** దీని అవుట్‌పుట్‌ను సేవ్ చేయండి `az aks show` పరీక్ష క్లస్టర్ కోసం, ఆపై ప్రీఫ్లైట్‌ను అమలు చేయండి.
   విఫలమైన ప్రతి తనిఖీని సరిచేయండి లేదా ఇప్పటికే ఉన్న క్లస్టర్‌లో దాన్ని ఎందుకు మార్చలేరో వివరించండి.
2. **హోస్ట్‌ను ఎంచుకోండి.** కోసం (a) హ్యాకథాన్ డెమో కోసం, (b) అన్ని కంప్యూటింగ్ తమ
   సొంత సబ్‌స్క్రిప్షన్‌లోని Kubernetesలోనే ఉండాలని విధానం కోరే బ్యాంకు కోసం, మరియు (c) Kubernetes నైపుణ్యం లేని బృందం కోసం,
   Foundry నిర్వహించే హోస్టింగ్‌కూ మీ స్వంత AKS క్లస్టర్‌కూ మధ్య ఎంపిక చేసి, కారణం వివరించండి.
3. **మానిఫెస్ట్‌ను చదవండి.** లో `azure.yaml`, ఏజెంట్ ఎక్కడ నడుస్తుందో నిర్ణయించే లైన్‌ను కనుగొనండి. దాన్ని
   తొలగిస్తే అదే `azure.yaml` ఏమవుతుంది?
4. **ఐడెంటిటీలను గుర్తించండి.** ప్రతి దశకు (ఇమేజ్ పుల్, సెషన్ స్నాప్‌షాట్, మోడల్ కాల్,
   Foundry ఎక్స్‌టెన్షన్‌ను ఇన్‌స్టాల్ చేయడం)వంటి వాటిని చేసే ఐడెంటిటీని పేర్కొనండి.
5. **Lesson 4 ఏజెంట్‌ను మార్చండి.** Lesson 4లోని `azure.yaml` ను డిప్లాయ్ చేయడానికి మీరు ఏమి మార్చాలి
   దాని ఏజెంట్‌ను AKSలో, అలాగే Lesson 4లోని ఏ ఫీచర్‌లను కోల్పోతారు?

---

## వనరులు

- [మీ స్వంత AKS క్లస్టర్‌లో హోస్ట్ చేసిన ఏజెంట్ (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [త్వరిత ప్రారంభం: హోస్ట్ చేసిన ఏజెంట్‌ను AKSకు డిప్లాయ్ చేయండి (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [ముందస్తు అవసరాలు మరియు AKS అవసరాలు (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [ఆర్కిటెక్చర్ మరియు వనరులు (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [ఫీచర్ లభ్యత మరియు పరిమితులు (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS కోసం నెట్‌వర్క్ మరియు ఫైర్‌వాల్ నియమాలను కాన్ఫిగర్ చేయండి (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [మీ AKS క్లస్టర్‌లో హోస్ట్ చేసిన ఏజెంట్‌ల కోసం వనరులను మాన్యువల్‌గా సిద్ధం చేయండి](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [మీ స్వంత AKS క్లస్టర్‌లో హోస్ట్ చేసిన ఏజెంట్‌ల సమస్యలను పరిష్కరించండి](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [అధికారిక నమూనా: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Serviceలో హోస్ట్ చేసిన ఏజెంట్‌లు](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service డాక్యుమెంటేషన్](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->