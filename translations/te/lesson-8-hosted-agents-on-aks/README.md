# పాఠం 8: మీ స్వంత AKS క్లస్టర్‌లో హోస్ట్ చేసిన ఏజెంట్లు (ప్రివ్యూ)

లో [పాఠం 4](../lesson-4-agentdeployment/README.md) మీరు హోస్ట్ చేసిన ఏజెంట్‌ను అమలు చేశారు, Microsoft
Foundry దాన్ని మీ కోసం నడిపింది. లో [పాఠం 5](../lesson-5-hosted-agents-production/README.md) మీరు
దాన్ని ఎలా నిర్వహించాలో నేర్చుకున్నారు. చాలా బృందాలకు అక్కడితో ఆపడం సరైనది.

కొన్ని సంస్థలకు మరో అవసరం ఉంటుంది: **ఏజెంట్ పనిభారాలు
వారు ఇప్పటికే నిర్వహిస్తున్న Kubernetes సరిహద్దులోనే నడవాలి**, వారి స్వంత నెట్‌వర్కింగ్, విధానాలు, పర్యవేక్షణ మరియు
సామర్థ్య ప్రణాళికతో. Foundry యొక్క **మీ స్వంత AKS క్లస్టర్‌లో హోస్ట్ చేసిన ఏజెంట్** అని కూడా పిలువబడే ఈ సదుపాయం,
**మీ స్వంత AKS‌ను తీసుకురండి (BYO AKS)**, ఆ సందర్భం కోసం రూపొందించబడింది. మీ ఏజెంట్ మీ స్వంత Azure
Kubernetes Service (AKS) క్లస్టర్‌లో నడుస్తుంది, అలాగే **Foundry Agent Service మీరు దాన్ని అమలు చేసే, సంస్కరణలను నిర్వహించే మరియు పిలిచే ప్రదేశంగానే ఉంటుంది
.**.

> **ప్రివ్యూ.** మీ స్వంత AKS క్లస్టర్‌లో హోస్ట్ చేసిన ఏజెంట్ ప్రస్తుతం **పబ్లిక్ ప్రివ్యూలో ఉంది**. ఈ
> [Microsoft Azure ప్రివ్యూలకు అనుబంధ ఉపయోగ నిబంధనలు](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> వర్తిస్తాయి; సదుపాయాల సముదాయం మారవచ్చు; Microsoft యొక్క స్వంత నమూనా కూడా *కాదు* ఒక
> ఉత్పత్తి వినియోగానికి సిద్ధమైన టెంప్లేట్‌గా వర్ణించబడింది. ప్రివ్యూకు ప్రారంభించబడిన సబ్‌స్క్రిప్షన్ మరియు ప్రాంతం కూడా అవసరం.
> AKS నోడ్‌లు, మోడల్ డిప్లాయ్‌మెంట్, కంటైనర్ రిజిస్ట్రీ, నిల్వ మరియు టెలిమెట్రీ అన్నింటికీ
> **Azure ఛార్జీలు వర్తిస్తాయి**.

> **ఈ రిపోజిటరీలో ధృవీకరించబడినవి.** ఈ పాఠంలోని ప్రీఫ్లైట్ సాధనం, నమూనా ఏజెంట్,
> మానిఫెస్ట్ మరియు పరీక్షలు Azure ఖాతా అవసరం లేని ఆఫ్‌లైన్ CI తనిఖీలతో కవర్ చేయబడ్డాయి.
> కంటైనర్ ఇమేజ్ స్థానికంగా నిర్మించబడింది: `/readiness` HTTP 200ను తిరిగి ఇచ్చింది మరియు Docker హెల్త్
> తనిఖీ విజయవంతమైంది. GitHub-హోస్ట్ చేసిన వర్క్‌ఫ్లో ఇంకా అమలు కాలేదు. ఈ
> ప్రొవిజనింగ్, డిప్లాయ్‌మెంట్ మరియు క్లస్టర్ ధృవీకరణ దశలు Microsoft Learn మరియు
> అధికారిక నమూనాను అనుసరిస్తాయి, అయితే ఈ కోర్సు వాటిని **ప్రారంభం నుంచి ముగింపు వరకు అమలు చేయలేదు**: వాటికి ప్రివ్యూకు ప్రారంభించబడిన
> సబ్‌స్క్రిప్షన్ మరియు ఛార్జీలు వర్తించే AKS నోడ్‌లు అవసరం. ముఖ్యంగా, `gpt-5.1` తో డిప్లాయ్‌మెంట్
> `FoundryChatClient` ఈ కోర్సు ఎంపిక; అధికారిక నమూనా `gpt-oss-120b`ను ఉపయోగిస్తుంది. ప్రణాళిక చేసేముందు ప్రస్తుత స్థితి కోసం
> [సదుపాయ లభ్యత కథనాన్ని](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> చూడండి.

## అభ్యాస లక్ష్యాలు

ఈ పాఠం చివరికి మీరు చేయగలిగేవి:

- ఏజెంట్‌ను ఎప్పుడు హోస్ట్ చేయాలో నిర్ణయించడం **మీ స్వంత AKS క్లస్టర్‌లో** Foundry నిర్వహించే హోస్టింగ్‌లో కాకుండా.
- వివరించడం **ఎవరు దేనిని నిర్వహిస్తారు** (Foundry, మీరు మరియు Azure) మరియు ఏ **గుర్తింపులు** పాల్గొంటాయో.
- ప్రివ్యూ **పరిమితులను** నిర్మాణం ప్రారంభించే ముందు మీ రూపకల్పనపై ప్రభావం చూపే వాటిని జాబితా చేయడం.
- **AKS క్లస్టర్‌ను** అమలు చేయగల ప్రీఫ్లైట్ సాధనంతో, డాక్యుమెంట్ చేసిన అవసరాలకు అనుగుణంగా ఉందో లేదో తనిఖీ చేయడం.
- చదవడం `azure.yaml` ఇది Foundry ప్రాజెక్ట్‌ను క్లస్టర్‌కు అనుసంధానించి, ఒక **కంటైనర్‌ను**
  హోస్ట్ చేసిన ఏజెంట్‌గా డిప్లాయ్ చేస్తుంది.
- ఏజెంట్‌ను డిప్లాయ్ చేయడం, పిలవడం మరియు పర్యవేక్షించడం, అలాగే ఏ భాగాలను మీరే పర్యవేక్షించాలో తెలుసుకోవడం.

---

## ముందస్తు అవసరాలు

1. పూర్తి చేసిన [పాఠం 4](../lesson-4-agentdeployment/README.md) (లో హోస్ట్ చేసిన ఏజెంట్ అంటే ఏమిటో మీకు తెలుసు)
   మరియు చదివారు [పాఠం 5](../lesson-5-hosted-agents-production/README.md).
2. BYO AKS ప్రివ్యూకు **ప్రారంభించబడిన Azure సబ్‌స్క్రిప్షన్ మరియు ప్రాంతం**. Foundry తన
   మద్దతు గుర్తింపులు మరియు పాత్ర కేటాయింపులను సృష్టించేందుకు, మీ ఖాతాకు **Owner**, లేదా
   **Contributor** తో పాటు **Role Based Access Control Administrator**, పాత్ర సబ్‌స్క్రిప్షన్‌లో అవసరం.
   బదులుగా నిర్వాహకుడు వీటిని ముందుగానే ప్రొవిజన్ చేయవచ్చు; చూడండి
   [వనరులను మాన్యువల్‌గా సిద్ధం చేయడం](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. ఒక `gpt-5.1` Global Standard డిప్లాయ్‌మెంట్‌కు మరియు AKS ఏజెంట్ నోడ్ పూల్‌కు కోటా.
4. స్థానిక సాధనాలు: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 లేదా తదుపరి సంస్కరణ**, Python 3.13,
   `kubectl` మరియు Azure `kubelogin`.
5. ప్రివ్యూ ఉపయోగించే ఎక్స్‌టెన్షన్‌లు:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

ఈ పాఠంలోని ఆఫ్‌లైన్ భాగాల కోసం (ప్రీఫ్లైట్ సాధనం మరియు పరీక్షలు) మీకు కోర్సు
రిపోజిటరీ రూట్‌లోని డిపెండెన్సీలు మాత్రమే అవసరం (`python -m pip install -r requirements.txt`).

---

## 1. మీ స్వంత AKS క్లస్టర్‌లో ఏజెంట్‌లను ఎందుకు హోస్ట్ చేయాలి?

దీన్ని ఇలా భావించండి: **కంప్యూట్ ఎక్కడ ఉంటుందో ఎంచుకోవడం**. ఏజెంట్ కోడ్, Responses ప్రోటోకాల్ మరియు
ఏజెంట్‌ను పిలిచే విధానం అలాగే ఉంటాయి. కిందనున్న యంత్రాల యజమాని మాత్రమే మారతారు.

| ఎంచుకోండి... | ఎప్పుడు |
|---|---|
| **Foundry నిర్వహించే హోస్టింగ్** (పాఠాలు 4 మరియు 5) | మీకు కనిష్ఠ నిర్వహణ పనిభారం కావాలి. Microsoft హోస్టింగ్ మౌలిక సదుపాయాలను నిర్వహిస్తుంది. ఇది డిఫాల్ట్ ఎంపిక, అలాగే ఇందులో అత్యధిక సదుపాయాలు ఉంటాయి. |
| **మీ స్వంత AKS క్లస్టర్** (ఈ పాఠం) | పనిభారాలు మీ Kubernetes సరిహద్దులోనే నడవాలని విధానం కోరినప్పుడు; మీకు ఇప్పటికే AKS గవర్నెన్స్, నెట్‌వర్కింగ్, పర్యవేక్షణ మరియు సామర్థ్య నిర్వహణ పద్ధతులు ఉన్నప్పుడు; లేదా ఏజెంట్ కంప్యూట్ కోసం కస్టమర్ నిర్వహించే నెట్‌వర్కింగ్, గుర్తింపులు, నిల్వ మరియు రిజిస్ట్రీ అవసరమైనప్పుడు. |

బాధ్యత **భాగస్వామ్యం చేయబడుతుంది**:

| Microsoft నిర్వహించేవి | మీరు నిర్వహించేవి |
|---|---|
| Foundry Agent Service మరియు దాని APIలు | AKS క్లస్టర్, నోడ్ పూల్‌లు, Kubernetes సంస్కరణలు మరియు నోడ్ ఇమేజ్‌లు |
| మీ క్లస్టర్‌లో ఇన్‌స్టాల్ చేసిన Foundry భాగాలను డిప్లాయ్ చేయడం మరియు నవీకరించడం | వర్చువల్ నెట్‌వర్క్‌లు, DNS, రూట్‌లు, ఫైర్‌వాల్‌లు మరియు ప్రైవేట్ ఎండ్‌పాయింట్‌లు |
| ఏజెంట్ ఆర్కెస్ట్రేషన్ మరియు ధృవీకరించిన ఇన్‌వొకేషన్ రూటింగ్ | నిర్వహిత గుర్తింపులు, పాత్ర కేటాయింపులు, నిల్వ మరియు Azure Container Registry |
| Foundry సేవ ఆరోగ్యం | ఏజెంట్ కోడ్, కంటైనర్ ఇమేజ్‌లు, క్లస్టర్ సామర్థ్యం మరియు మీ స్వంత పర్యవేక్షణ |

> **ముఖ్యాంశం:** BYO AKS **నిర్వహణ బాధ్యతలను** మీకు అప్పగిస్తుంది. మీ బృందంలో నోడ్
> ఇమేజ్‌లను ప్యాచ్ చేయడానికి, నోడ్ పూల్‌ల పరిమాణాన్ని నిర్ణయించడానికి ఎవరూ సిద్ధంగా లేకపోతే, Foundry నిర్వహించే హోస్టింగ్‌నే ఉపయోగించండి.

---

## 2. ఇది ఎలా పనిచేస్తుంది

Foundryనే **సేవా ప్రవేశ బిందువుగా ఉంటుంది**. ఏజెంట్ మీ క్లస్టర్‌లోని
ప్రత్యేకమైన, శాండ్‌బాక్స్ చేసిన నోడ్ పూల్‌లో Kubernetes పనిభారంగా నడుస్తుంది. Foundry ఇన్‌స్టాల్ చేసిన భాగాలు (ఒక AKS ఎక్స్‌టెన్షన్)
ఏజెంట్ డిప్లాయ్‌మెంట్‌లను Kubernetes వనరులుగా మార్చి, వాటికి అభ్యర్థనలను రూట్ చేస్తాయి.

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

ఐదు గుర్తింపులు బాధ్యతలను వేరు చేస్తాయి. ఏది ఏదో తెలుసుకుంటే
డీబగ్గింగ్‌లో గంటల సమయం ఆదా అవుతుంది:

| గుర్తింపు | ఉద్దేశం |
|---|---|
| **మీరు (నిర్వాహకుడు)** | హోస్టింగ్ కాన్ఫిగరేషన్‌ను సృష్టించి, ఏజెంట్‌లను డిప్లాయ్ చేస్తారు. నడుస్తున్న ఏజెంట్ దీనిని ఉపయోగించదు. |
| **హోస్టింగ్ నిర్వహిత గుర్తింపు** | మీ క్లస్టర్‌లో Foundry భాగాలను ఇన్‌స్టాల్ చేసి నిర్వహించడానికి Foundry దీన్ని ఉపయోగిస్తుంది. |
| **పనిభార నిర్వహిత గుర్తింపు** | సెషన్ స్నాప్‌షాట్ నిల్వను చేరుకోవడానికి ఏజెంట్ పనిభారాలు దీన్ని ఉపయోగిస్తాయి. |
| **AKS kubelet గుర్తింపు** | Azure Container Registry నుంచి మీ ఏజెంట్ ఇమేజ్‌ను పొందేటప్పుడు నోడ్ ధృవీకరణ కోసం ఉపయోగిస్తారు. ఏజెంట్ కంటైనర్ స్వయంగా తన ఇమేజ్‌ను పొందదు. |
| **ఏజెంట్ ఇన్‌స్టెన్స్ గుర్తింపు** | డిప్లాయ్ చేసిన ఏజెంట్‌కు చెందిన గుర్తింపు. దీనికి మీ **మోడల్‌కు**. |

ప్రతి సెషన్ హోమ్ డైరెక్టరీని ఆర్కైవ్ చేయడం ద్వారా ఏజెంట్ సెషన్‌లు నిలిపివేయబడతాయి, తిరిగి ప్రారంభించబడతాయి; అవి
నిల్వ ఖాతాలో **మీ సొంతమైన**. నిల్వ చేయబడతాయి. Microsoft దాని విషయాలను నిర్వహిస్తుంది; అవి మారవచ్చు లేదా తొలగించబడవచ్చు
ముందస్తు నోటీసు లేకుండానే. దాన్ని ప్లాట్‌ఫారమ్ స్థితిగా పరిగణించండి; మీ స్వంత డేటా నిల్వ చేసే ప్రదేశంగా కాదు.

పూర్తి [ఆర్కిటెక్చర్ కథనాన్ని](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
నెట్‌వర్క్ ప్రవాహాలు, అంతర్గత TLS మరియు సర్టిఫికేట్ నిర్వహణ కోసం చదవండి.

---

## 3. నిర్మాణానికి ముందు పరిమితులను తనిఖీ చేయండి

హోస్ట్ చేసిన ఏజెంట్ సదుపాయాల్లో చాలా వరకు రెండు హోస్టింగ్ ఎంపికల్లోనూ ఒకేలా పనిచేస్తాయి, కానీ అన్నీ కాదు. ఈ
తేడాలను దృష్టిలో ఉంచుకుని (ప్రణాళిక చేయండి. ఇది డిసెంబర్ 2026 నాటి ప్రివ్యూ స్థితి; ఎల్లప్పుడూ మళ్లీ తనిఖీ చేయండి
[సదుపాయ లభ్యత కథనాన్ని](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**ప్రివ్యూలో మద్దతు లేనివి::**

- **సోర్స్ కోడ్ నుంచి డిప్లాయ్ చేయడం.** పాఠం 4లోని `azure.yaml` ఉపయోగిస్తుంది `codeConfiguration`. AKSలో మీరు
  తప్పనిసరిగా **కంటైనర్ ఇమేజ్‌ను** అందించాలి; అందుకే ఈ పాఠానికి ప్రత్యేకమైనది ఉంది
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot మరియు Teamsకు నేరుగా ప్రచురించడం.
- సెషన్ కంప్యూట్ ఆదేశాలు మరియు సెషన్ పోర్ట్‌లను బయటపెట్టడం.
- ఎగ్రెస్ కోసం Azure Policy గవర్నెన్స్, ప్రారంభ మెమరీ స్నాప్‌షాట్‌లు మరియు ప్రైవేట్ స్కిల్ కేటలాగ్.
- ది **Microsoft Copilot హార్నెస్**. ఇది ప్రాంప్ట్ ఏజెంట్‌ల కోసం రన్‌టైమ్ (చూడండి
  [పాఠం 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  కాబట్టి ఇది ఇక్కడ వర్తించదు.

**తేడాలతో అందుబాటులో ఉన్నవి:**

- ఏకకాల సెషన్‌ల సంఖ్య ఆధారపడి ఉంటుంది **మీ నోడ్ పూల్ సామర్థ్యంపై**, స్థిరమైన ప్లాట్‌ఫారమ్ పరిమితిపై కాదు.
- సీక్రెట్ ఆధారిత హెడర్‌లు మినహా, నెట్‌వర్క్ ఎగ్రెస్ విధానం అందుబాటులో ఉంది.
- Terraform పనిచేస్తుంది **స్టాండ్‌అలోన్** Terraformగా, కానీ దీని ద్వారా కాదు `azd`.
- థర్డ్-పార్టీ రిజిస్ట్రీలు (JFrog, Harbor) Kubernetes క్రెడెన్షియల్ ప్రొవైడర్ ద్వారా పనిచేస్తాయి; దాన్ని మీరు
  నోడ్‌లలో ఇన్‌స్టాల్ చేయాలి.

**తెలిసిన సమస్య:** Japan West, Poland Central, Switzerland West, UK West మరియు West Central USలో,
Foundry నుంచి మీ క్లస్టర్‌కు వెళ్లే ట్రాఫిక్ **పబ్లిక్** నెట్‌వర్క్‌ను ఉపయోగిస్తుంది; కస్టమ్ వర్చువల్
నెట్‌వర్క్ ఉన్నప్పటికీ.

---

## 4. దశ 1: మీ క్లస్టర్‌ను తనిఖీ చేయండి

దాదాపు సరైన క్లస్టర్ కూడా చివరి దశలో నెమ్మదిగా విఫలమవుతుంది. ప్రివ్యూకు నిర్దిష్ట సెట్టింగ్‌లు అవసరం, కాబట్టి
ముందుగా వాటిని తనిఖీ చేయండి. ఈ పాఠంలో [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)ఉంది; ఇది ఒక చిన్న సాధనం, ఇది
దీని అవుట్‌పుట్‌ను చదివి `az aks show` డాక్యుమెంట్ చేసిన ప్రతి అవసరాన్ని ఇలా నివేదిస్తుంది: **PASS**, **FAIL**
లేదా **WARN**.

| విభాగం | అవసరం |
|---|---|
| క్లస్టర్ | AKS **Standard** (Automatic కాదు), Kubernetes **1.31 లేదా తదుపరి సంస్కరణ**, నిర్వహిత గుర్తింపు (సర్వీస్ ప్రిన్సిపల్ కాదు) |
| నెట్‌వర్కింగ్ | **Azure CNI Overlay** లేదా **Azure CNI Pod Subnet**, తో **నెట్‌వర్క్ విధానం** ప్రారంభించబడి ఉండాలి (kubenet మరియు Azure CNI Node Subnet విఫలమవుతాయి) |
| గుర్తింపు | **OIDC ఇష్యూయర్** మరియు **Workload Identity** ప్రారంభించబడి ఉండాలి |
| ఏజెంట్ పూల్ | ప్రత్యేకమైన **User** పూల్, **Azure Linux** పై ఉండాలి; దానిలో **`KataVmIsolation`**, కనీసం ఒక నోడ్, ఈ సంస్కరణ లేదా తదుపరి నోడ్ ఇమేజ్ ఉండాలి, అలాగే లేబుల్ `AKSAzureLinux-V3katagen2-202608.14.0` లేదా తదుపరి సంస్కరణ, మరియు లేబుల్ `agents.ai.azure.com/sandbox-node=true` |
| స్థితి | క్లస్టర్ **మరియు** ఏజెంట్ పూల్ రెండూ ఇలా నివేదించాలి `Succeeded` |
| ప్రాంతం | క్లస్టర్ **అదే ప్రాంతంలో** ఉండాలి; అదే సబ్‌స్క్రిప్షన్‌లోని Foundry ఖాతా ఉన్న ప్రాంతంలో |

మీ క్లస్టర్‌పై దీన్ని అమలు చేయండి (ఇది చదవడానికి మాత్రమే; కేవలం `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

లేదా Azureకు ఎలాంటి ప్రాప్యత లేకుండా, సేవ్ చేసిన అవుట్‌పుట్‌పై దీన్ని అమలు చేయండి:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

కొన్ని పొరపాట్లున్న క్లస్టర్ ఇలా కనిపిస్తుంది (ఇది ఒక కల్పిత ఉదాహరణ):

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

ఎగ్జిట్ కోడ్ `0` ఏదీ విఫలం కానప్పుడు `1` అవసరం విఫలమైనప్పుడు, మరియు `2` క్లస్టర్‌ను
చదవలేనప్పుడు ఉంటుంది; అందువల్ల దీన్ని పైప్‌లైన్‌లో ఉపయోగించవచ్చు. ఇది సబ్‌స్క్రిప్షన్ లేదా వనరుల IDలను ఎప్పుడూ ముద్రించదు.

> **విజయవంతమైన ఫలితం అవసరం, కానీ సరిపోదు.** ఈ సాధనం నెట్‌వర్కింగ్ మరియు
> ఫైర్‌వాల్ నియమాలు, అనుమతులు, కోటా లేదా ప్రివ్యూ ప్రారంభించబడిందో లేదో తనిఖీ చేయదు.

అనుకూలమైన క్లస్టర్ లేదా? అధికారిక నమూనా రిపోజిటరీలో
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
ఒక `provision_aks` దాన్ని సృష్టించే స్క్రిప్ట్ (Azure CNI Overlay, OIDC, Workload Identity
మరియు Kata శాండ్‌బాక్స్ పూల్)ఉంది. ముందుగా ప్రణాళికను సమీక్షించడానికి `-Apply` లేకుండా ఒకసారి అమలు చేసి, ఆ తర్వాత
ఫలితంపై ప్రీఫ్లైట్‌ను అమలు చేయండి.

---

## 5. దశ 2: నెట్‌వర్కింగ్ మరియు అనుమతులను ప్రణాళిక చేయండి

Foundry మీ క్లస్టర్‌ను చేరుకోవాలి, అలాగే మీ ఏజెంట్‌లు వాటి డిపెండెన్సీలను చేరుకోవాలి. ఈ
[నెట్‌వర్క్ మరియు ఫైర్‌వాల్ నియమాలను](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**ప్రొవిజన్ చేయడానికి** ముందు పరిశీలించండి. తరచుగా ముఖ్యమయ్యే అంశాలు:

- **ఇన్‌బౌండ్.** Foundry క్లస్టర్‌లోని `foundry-router` సేవను చేరుకుంటుంది. ప్రైవేట్
  నెట్‌వర్కింగ్‌లో, Foundry డెలిగేట్ చేసిన సబ్‌నెట్ నుంచి TCP 443ను అనుమతించండి (ఒక `/27` లేదా అంతకంటే పెద్ద సబ్‌నెట్‌ను
  దీనికి డెలిగేట్ చేసి `Microsoft.App/environments`) దాని అంతర్గత లోడ్ బ్యాలెన్సర్‌కు. మీ Foundry
  ఖాతా ప్రైవేట్ వర్చువల్ నెట్‌వర్క్ ఇంజెక్షన్‌ను ఉపయోగించకపోతే (మరియు దిగువ పేర్కొన్న తెలిసిన సమస్య ఉన్న ప్రాంతాల్లో),
  Foundry బదులుగా ఒక **పబ్లిక్** లోడ్ బ్యాలెన్సర్‌ను ఉపయోగిస్తుంది: దాని IPకు TCP 443ను
  `AzureMachineLearning` సర్వీస్ ట్యాగ్ నుంచి (`AzureCloud` East US 2 మరియు Sweden Centralలో)అనుమతించండి; అలాగే
  TLSను ముగించే ప్రాక్సీ లేదా వెబ్ అప్లికేషన్ ఫైర్‌వాల్‌ను దాని ముందు ఉంచవద్దు.
- **అవుట్‌బౌండ్.** AKS ఎక్స్‌టెన్షన్, Microsoft Container Registry, Microsoft Entra ID,
  మీ రిజిస్ట్రీ, సెషన్ స్నాప్‌షాట్ నిల్వ, టెలిమెట్రీ మరియు మీ Foundry ఎండ్‌పాయింట్‌లకు అనుమతి ఇవ్వండి. వీటిపై
  TLS తనిఖీని అమలు చేయవద్దు: AKS కంట్రోల్ ప్లేన్, Microsoft Container Registry లేదా Entra సైన్-ఇన్.
- **ఈ ఎండ్‌పాయింట్‌లను నిరోధిస్తే ప్రొవిజనింగ్ లేదా ఎక్స్‌టెన్షన్ నవీకరణలు సమయం ముగిసిపోవచ్చు**, కాబట్టి ఒక
  నిలిచిపోయిన `azd provision` సందర్భం తరచుగా ఫైర్‌వాల్ సమస్యగా ఉంటుంది.

---

## 6. దశ 3: ఏజెంట్ మరియు మానిఫెస్ట్‌ను చదవండి

నమూనాను ఉద్దేశపూర్వకంగా చిన్నదిగా ఉంచారు, తద్వారా **హోస్టింగ్** ఈ పాఠం అవుతుంది; ఏజెంట్ కాదు.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ఒక సాధారణ Microsoft Agent Framework ఏజెంట్; ఇది
`ResponsesHostServer`ద్వారా అందించబడుతుంది, పాఠం 4లాగే. ఇందులో ఉన్న ఏకైక అదనం ఒక సాధనం,
`describe_runtime`ఇది (హోస్ట్ పేరు, Python సంస్కరణ
మరియు Kubernetes సర్వీస్ వేరియబుల్స్ ఉన్నాయో లేదో)కు సమాధానం ఇస్తున్న ప్రాసెస్ గురించి వాస్తవాలను నివేదిస్తుంది అని మోడల్‌కు సూచనలు చెబుతాయి.
టూల్ తిరిగి ఇచ్చే దానినే మాత్రమే *నడుస్తున్నట్లు చెప్పదు* సాక్ష్యం లేకుండా AKSపై.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** ఇమేజ్‌ను బిల్డ్ చేస్తుంది. Hosted-agent ఇమేజ్ తప్పనిసరిగా వినాలి
పోర్ట్ **8088** మరియు స్పందించాలి `/readiness`; Lesson 4లో ఉన్నట్లుగా.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** BYO AKS కనిపించే చోటు. మూడు అంశాలు ముఖ్యం:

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

- `agentHosting.clusterResourceId` ఇది `azd` Foundry ప్రాజెక్ట్‌ను ఏ క్లస్టర్‌కు కనెక్ట్ చేయాలో తెలియజేస్తుంది.
  ఇది లేకపోతే, `azd` ఆ కనెక్షన్‌ను సృష్టించదు. (మీరు Foundry వనరును
  Azure portalలో సృష్టించి, **Connected AKS cluster**, ఎంచుకుంటే, పోర్టల్ కనెక్షన్‌ను ఏర్పరుస్తుంది; మీరు
  ఈ బ్లాక్‌ను తీసివేయవచ్చు.)
- `docker` తో `remoteBuild: true` ఒక **కంటైనర్‌ను**. విస్తరిస్తుంది. దీనికి `codeConfiguration`,
  అవసరం లేదు, ఎందుకంటే AKSలో source deployment‌కు మద్దతు లేదు.
- మోడల్ డిప్లాయ్‌మెంట్ `gpt-5.1`కోర్సులోని ప్రామాణిక ఎంపిక. అధికారిక Microsoft నమూనా
  `gpt-oss-120b` ను ఉపయోగించి, దాని కోసం client librariesను మారుస్తుంది; ఈ నమూనా కోర్సులోని మిగతా భాగాల మాదిరిగానే
  `FoundryChatClient` ఉంచుతుంది.

> **గమనిక.** Foundry ఖాతా మరియు AKS క్లస్టర్ తప్పనిసరిగా **ఒకే ప్రాంతంలో** మరియు ఒకే
> సబ్‌స్క్రిప్షన్‌లో ఉండాలి. దీన్ని `AZURE_LOCATION` క్లస్టర్ ప్రాంతానికి సెట్ చేయండి.

---

## 7. దశ 4: కేటాయించి డిప్లాయ్ చేయండి

వీటిని `lesson-8-hosted-agents-on-aks`నుండి అమలు చేయండి. ఇవి బిల్లు చేయబడే వనరులను సృష్టిస్తాయి. వీటిని
మీ స్వంత విలువలతో భర్తీ చేసి, వాటిని **ఎప్పుడూ కమిట్ చేయకండి**; `azd` పర్యావరణ విలువలను
Gitలో ట్రాక్ చేయని `.azure/` ఫోల్డర్‌లో నిల్వ చేస్తుంది.

**1. అమలు చేస్తున్న షెల్‌లో ప్రివ్యూను ప్రారంభించండి `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. పర్యావరణాన్ని సృష్టించి, దాన్ని మీ క్లస్టర్‌కు అనుసంధానించండి:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundryని కేటాయించండి (ఖాతా, ప్రాజెక్ట్, మోడల్ మరియు AKS కనెక్షన్)ను సృష్టించి, ఆపై ఏజెంట్‌ను డిప్లాయ్ చేయండి:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSONలో `instance_identity.principal_id`ఉన్నప్పుడు కొనసాగించండి. అదే **ఏజెంట్ ఇన్‌స్టెన్స్
ఐడెంటిటీ** దశ 2లోనిది.

**4. మోడల్‌కు ఏజెంట్‌కు యాక్సెస్ ఇవ్వండి.** ఎక్స్‌టెన్షన్ మీ తరఫున ఈ పాత్రను కేటాయించదు. దీనికి
ను ఉపయోగించండి **ఏజెంట్ ఇన్‌స్టెన్స్** ప్రిన్సిపల్‌ను, హోస్టింగ్ లేదా వర్క్‌లోడ్ ఐడెంటిటీని కాదు; మోడల్ డిప్లాయ్‌మెంట్‌ను హోస్ట్ చేసే
Foundry ఖాతాకు దీని పరిధిని పరిమితం చేయండి:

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

రెండో సమాధానంలో `ORCHID`ఉండాలి; ఇది Foundry సెషన్
సంభాషణను కొనసాగించిందని చూపిస్తుంది. `azd ai agent doctor` మోడల్ కాల్‌లను పరీక్షించదు కాబట్టి, invoke చేయడమే నిజమైన పరీక్ష.
పాత్ర కేటాయింపులు అమల్లోకి రావడానికి కొన్ని నిమిషాలు పట్టవచ్చు; మొదటి కాల్‌లో
అనుమతి లోపం వస్తే, వేచి ఉండి మళ్లీ ప్రయత్నించండి.

---

## 8. దశ 5: ధృవీకరించి నిర్వహించండి

ను ఉపయోగించి **చదవడానికి మాత్రమే అనుమతించే** ఆదేశాలతో Foundry మీ ఏజెంట్‌ను ఎలా అమర్చిందో చూడండి. ఈ
వనరులను Foundry నిర్వహిస్తుంది, కాబట్టి చూడండి కానీ మార్చవద్దు.

మూడు Kubernetes సాధనాలూ (`az aks get-credentials`, `kubelogin` మరియు `kubectl`) తప్పనిసరిగా
ఒకే **kubeconfig ఫైల్‌ను ఉపయోగించాలి**. ఈ పాఠం కోసం ప్రత్యేక ఫైల్‌ను ఉపయోగించడం వల్ల, ఆదేశాలు మీ
ఇతర క్లస్టర్ సందర్భాలను మార్చలేవు; అలాగే `KUBECONFIG` ను సెట్ చేయండి
దాంతో ప్రతి సాధనం దాన్ని కనుగొంటుంది. పర్యావరణ వేరియబుల్ ప్రస్తుత షెల్‌లో మాత్రమే ఉంటుంది, కాబట్టి ఈ ఆదేశాలన్నింటినీ ఒకే సెషన్‌లో అమలు చేయండి.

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

నేమ్‌స్పేస్‌ల జాబితాలో `foundry-system` మరియు మీ ప్రాజెక్ట్ నేమ్‌స్పేస్‌ను చూడండి. ఆ
`foundry-router` సర్వీస్‌కు లోడ్ బాలెన్సర్ IP ఉండాలి (కాదు `<pending>`) దాని పాడ్
గా `Ready`ఉండాలి. ఆ `.azure/` ఫోల్డర్ Gitలో ట్రాక్ చేయబడదు, కాబట్టి kubeconfig ఎప్పటికీ కమిట్‌లో చేరదు.

లో ముద్రించిన సెషన్ IDని ఉపయోగించి, Foundry ద్వారా ఏజెంట్ లాగ్‌లను చదవండి `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKSలో, పరిశీలనకు రెండు స్థాయిలు ఉంటాయి. Foundry నమోదు చేసేది **సర్వీస్ వైపు ఇన్‌వొకేషన్ ట్రేస్‌లను** మీ ప్రాజెక్ట్‌కు అనుసంధానించిన
Application Insights వనరులో. **మీరు** నోడ్,
Kubernetes, నెట్‌వర్క్, రిజిస్ట్రీ, స్టోరేజ్ ఆరోగ్యానికి, అలాగే మీరు నడిపే OpenTelemetry కలెక్టర్‌కు బాధ్యత వహిస్తారు.

**సమస్య పరిష్కారం**

| లక్షణం | తనిఖీ చేయండి |
|---|---|
| `azd provision` లేదా ఎక్స్‌టెన్షన్ ఇన్‌స్టాల్ గడువు ముగుస్తుంది | AKS ఎక్స్‌టెన్షన్ మరియు Microsoft Container Registry ఎండ్‌పాయింట్‌ల కోసం అవుట్‌బౌండ్ నియమాలు |
| `azd provision` అనుమతి లోపంతో విఫలమవుతుంది | మీకు Owner, లేదా Contributorతో పాటు Role Based Access Control Administrator పాత్ర అవసరం. లేకపోతే, నిర్వాహకుడిని [వనరులను మాన్యువల్‌గా సిద్ధం చేయమని అడగండి](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| మోడల్ అనుమతి లోపంతో Invoke విఫలమవుతుంది | పాత్రను **ఏజెంట్ ఇన్‌స్టెన్స్** ప్రిన్సిపల్‌కు కేటాయించి, దాని పరిధిని **మోడల్‌ను హోస్ట్ చేసే ఖాతాకు**; పరిమితం చేసి, అమల్లోకి రావడానికి వేచి ఉండండి |
| ఇంకా `instance_identity.principal_id` లేదు | డిప్లాయ్‌మెంట్ పూర్తికాలేదు. వేచి ఉండి, మళ్లీ అమలు చేయండి `azd ai agent show --output json` మరియు `azd ai agent doctor` |
| Foundryకి క్లస్టర్‌ను చేరుకోలేకపోతోంది | `foundry-router` లోడ్ బాలెన్సర్‌కు IP ఉందని, ఇన్‌బౌండ్ నియమం దానికి సరిపోతుందని, అలాగే ప్రాంతం తెలిసిన సమస్యల జాబితాలో లేదని నిర్ధారించండి |
| దీనికి AKS సెట్టింగ్ గుర్తించబడలేదు `azd` | మీరు `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` ను **ఆ** షెల్‌లో సెట్ చేశారని, మీ `microsoft.foundry` ఎక్స్‌టెన్షన్ BYO AKSకు మద్దతిస్తుందని నిర్ధారించండి (అధికారిక నమూనాలో, ప్రామాణిక బండిల్‌లో ప్రివ్యూ సామర్థ్యం ఇంకా ఉండకపోవచ్చని పేర్కొన్నారు) |
| `kubectl` తప్పు క్లస్టర్‌ను చూపిస్తుంది లేదా సైన్ ఇన్ చేయమని అడుగుతుంది | `KUBECONFIG` ఈ షెల్‌లో **పాఠం కోసం ఉన్న ఫైల్‌ను సూచిస్తుందని నిర్ధారించండి**. అమలు చేసి, ఆపై `kubectl config current-context`ను అమలు చేయండి `kubelogin convert-kubeconfig -l azurecli` మళ్లీ |

మరింత లోతైన నిర్ధారణల కోసం అధికారిక
[సమస్య పరిష్కార మార్గదర్శిని](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
చూడండి.

పుల్ రిక్వెస్ట్ మూల్యాంకన గేట్లు, స్మోక్ టెస్ట్‌లు మరియు ఏజెంట్ వెర్షన్‌ల దశలవారీ ప్రమోషన్ కోసం చూడండి
[పాఠం 13: ఏజెంట్‌ల కోసం CI/CD](../lesson-13-agent-cicd/README.md).

పుల్ రిక్వెస్ట్ మూల్యాంకన గేట్లు, స్మోక్ టెస్ట్‌లు మరియు ఏజెంట్ వెర్షన్‌ల దశలవారీ ప్రమోషన్ కోసం చూడండి
[పాఠం 13: ఏజెంట్‌ల కోసం CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. వనరులను తొలగించండి

మీరు వాటిని తొలగించే వరకు AKS నోడ్‌లు, రిజిస్ట్రీ, స్టోరేజ్ మరియు మోడల్ డిప్లాయ్‌మెంట్‌కు ఖర్చు అవుతూనే ఉంటుంది.
పని పూర్తయ్యాక, మీ సంస్థ ఆమోదించిన విధానాన్ని అనుసరించండి. ఉదాహరణకు, Foundry వనరులను కలిగి ఉన్న
రిసోర్స్ గ్రూప్‌ను తొలగించండి:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

ఈ పాఠం కోసం AKS క్లస్టర్‌ను మీరే సృష్టించి ఉంటే దాన్ని విడిగా తొలగించండి; స్థానిక
kubeconfigను కూడా తీసివేయండి, తద్వారా క్లస్టర్ ఆధారాలు మిగలవు. మీకు స్వంతం కాని వనరులను తొలగించవద్దు.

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

ప్రీఫ్లైట్ అవసరాలన్నింటినీ పరీక్షిస్తుంది (మరియు ప్రతి అవసరం విఫలమయ్యేలా చేయగలదో లేదో కూడా తనిఖీ చేస్తుంది); Azure CLI మరియు
ARM REST ప్రాపర్టీ పేర్ల సరైన రూపాలు, నివేదికలో రిసోర్స్ IDలు ఎప్పుడూ ముద్రించబడకపోవడం, మానిఫెస్ట్ నియమాలు
(AKSను కనెక్ట్ చేయడం, కంటైనర్‌ను డిప్లాయ్ చేయడం, `codeConfiguration`)లేకపోవడం, అలాగే ఏజెంట్ ప్రారంభమై సమాధానం ఇవ్వడం వంటివి
`/readiness` ప్రాసెస్‌లోనే. CI కూడా `azd ai agent doctor --local-only` మానిఫెస్ట్‌పై అమలు చేస్తుంది.

---

## ప్రయోగాత్మక వ్యాయామాలు

1. **తప్పును గుర్తించండి.** యాక్సెస్ చేయడం ద్వారా వచ్చిన అవుట్‌పుట్‌ను `az aks show` పరీక్ష క్లస్టర్ కోసం సేవ్ చేసి, ప్రీఫ్లైట్‌ను అమలు చేయండి.
   విఫలమైన ప్రతి తనిఖీని సరిచేయండి లేదా ఇప్పటికే ఉన్న క్లస్టర్‌లో దాన్ని ఎందుకు మార్చలేరో వివరించండి.
2. **హోస్టింగ్ ఎంపికను ఎంచుకోండి.** కోసం (a) హ్యాకథాన్ డెమో కోసం, (b) తన విధానం ప్రకారం అన్ని కంప్యూట్ వనరులూ
   తన సొంత సబ్‌స్క్రిప్షన్‌లోని Kubernetesలో ఉండాలని కోరుకునే బ్యాంకు కోసం, మరియు (c) Kubernetes నైపుణ్యం లేని బృందం కోసం,
   Foundry నిర్వహించే హోస్టింగ్‌నూ మీ స్వంత AKS క్లస్టర్‌నూ పోల్చి, ఒకదాన్ని ఎంచుకుని కారణం వివరించండి.
3. **మానిఫెస్ట్‌ను చదవండి.** లో `azure.yaml`, ఏజెంట్ ఎక్కడ నడుస్తుందో నిర్ణయించే పంక్తిని కనుగొనండి. அதை
   అదే `azure.yaml` తొలగిస్తే ఏమవుతుంది?
4. **ఐడెంటిటీలను గుర్తించండి.** ప్రతి దశకూ (ఇమేజ్‌ను పుల్ చేయడం, సెషన్ స్నాప్‌షాట్, మోడల్ కాల్,
   Foundry ఎక్స్‌టెన్షన్‌ను ఇన్‌స్టాల్ చేయడం)వంటి పనులను ఏ ఐడెంటిటీ నిర్వహిస్తుందో పేర్కొనండి.
5. **Lesson 4 ఏజెంట్‌ను మార్చండి.** Lesson 4లోని `azure.yaml` ను డిప్లాయ్ చేయడానికి ఏమి మార్చాలి
   దాని ఏజెంట్‌ను AKSలో, అలాగే Lesson 4లోని ఏ ఫీచర్‌లను కోల్పోతారు?

---

## వనరులు

- [మీ స్వంత AKS క్లస్టర్‌లో హోస్ట్ చేసిన ఏజెంట్ (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [త్వరిత ప్రారంభం: హోస్ట్ చేసిన ఏజెంట్‌ను AKSకు డిప్లాయ్ చేయండి (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [ముందస్తు అవసరాలు మరియు AKS అవసరాలు (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [ఆర్కిటెక్చర్ మరియు వనరులు (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [ఫీచర్ అందుబాటు మరియు పరిమితులు (ప్రివ్యూ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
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