# సున్నా నుంచి ప్రొడక్షన్ వరకు AI ఏజెంట్ల నిర్మాణం

![సున్నా నుంచి ప్రొడక్షన్ వరకు AI ఏజెంట్ల నిర్మాణం](../../translated_images/te/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 బహుళ భాషల మద్దతు

#### అనువాదాలను నిర్వహిస్తున్నది [కో-ఆప్ ట్రాన్స్‌లేటర్](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[అరబిక్](../ar/README.md) | [బెంగాలీ](../bn/README.md) | [బల్గేరియన్](../bg/README.md) | [బర్మీస్ (మయన్మార్)](../my/README.md) | [చైనీస్ (సరళీకృత)](../zh-CN/README.md) | [చైనీస్ (సాంప్రదాయ, హాంకాంగ్)](../zh-HK/README.md) | [చైనీస్ (సాంప్రదాయ, మకావు)](../zh-MO/README.md) | [చైనీస్ (సాంప్రదాయ, తైవాన్)](../zh-TW/README.md) | [క్రొయేషియన్](../hr/README.md) | [చెక్](../cs/README.md) | [డానిష్](../da/README.md) | [డచ్](../nl/README.md) | [ఎస్టోనియన్](../et/README.md) | [ఫిన్నిష్](../fi/README.md) | [ఫ్రెంచ్](../fr/README.md) | [జర్మన్](../de/README.md) | [గ్రీక్](../el/README.md) | [హీబ్రూ](../he/README.md) | [హిందీ](../hi/README.md) | [హంగేరియన్](../hu/README.md) | [ఇండోనేషియన్](../id/README.md) | [ఇటాలియన్](../it/README.md) | [జపనీస్](../ja/README.md) | [కన్నడ](../kn/README.md) | [ఖ్మేర్](../km/README.md) | [కొరియన్](../ko/README.md) | [లిథువేనియన్](../lt/README.md) | [మలయ్](../ms/README.md) | [మలయాళం](../ml/README.md) | [మరాఠీ](../mr/README.md) | [నేపాలీ](../ne/README.md) | [నైజీరియన్ పిడ్జిన్](../pcm/README.md) | [నార్వేజియన్](../no/README.md) | [పర్షియన్ (ఫార్సీ)](../fa/README.md) | [పోలిష్](../pl/README.md) | [పోర్చుగీస్ (బ్రెజిల్)](../pt-BR/README.md) | [పోర్చుగీస్ (పోర్చుగల్)](../pt-PT/README.md) | [పంజాబీ (గురుముఖి)](../pa/README.md) | [రొమేనియన్](../ro/README.md) | [రష్యన్](../ru/README.md) | [సెర్బియన్ (సిరిలిక్)](../sr/README.md) | [స్లోవాక్](../sk/README.md) | [స్లోవేనియన్](../sl/README.md) | [స్పానిష్](../es/README.md) | [స్వాహిలీ](../sw/README.md) | [స్వీడిష్](../sv/README.md) | [టగలాగ్ (ఫిలిపినో)](../tl/README.md) | [తమిళం](../ta/README.md) | [తెలుగు](./README.md) | [థాయ్](../th/README.md) | [టర్కిష్](../tr/README.md) | [ఉక్రేనియన్](../uk/README.md) | [ఉర్దూ](../ur/README.md) | [వియత్నామీస్](../vi/README.md)

> **స్థానికంగా క్లోన్ చేయాలనుకుంటున్నారా?**
>
> ఈ రిపాజిటరీలో 50కి పైగా భాషల అనువాదాలు ఉన్నాయి. దీనివల్ల డౌన్‌లోడ్ పరిమాణం గణనీయంగా పెరుగుతుంది. అనువాదాలు లేకుండా క్లోన్ చేయడానికి, స్పార్స్ చెక్‌అవుట్‌ను ఉపయోగించండి:
>
> **బాష్ / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> దీనివల్ల చాలా వేగంగా డౌన్‌లోడ్ చేసుకుని, కోర్సును పూర్తి చేయడానికి అవసరమైనవన్నీ మీకు లభిస్తాయి.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI ఏజెంట్ అభివృద్ధి జీవితచక్రం యొక్క ప్రాథమిక అంశాలను బోధించే కోర్సు

[![GitHub లైసెన్స్](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub సహకారులు](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub సమస్యలు](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub పుల్ రిక్వెస్ట్‌లు](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PRలను ఆహ్వానిస్తున్నాం](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 ప్రారంభించడం

ఈ కోర్సులో AI ఏజెంట్లను నిర్మించడం, డిప్లాయ్ చేయడం వంటి ప్రాథమిక అంశాలను వివరించే పాఠాలు ఉన్నాయి.

ప్రతి పాఠం మునుపటి పాఠంపై ఆధారపడి ఉంటుంది. కాబట్టి మొదటి నుంచి ప్రారంభించి చివరి వరకు క్రమంగా నేర్చుకోవాలని మేము సిఫార్సు చేస్తున్నాము.

AI ఏజెంట్ అంశాల గురించి మరింత తెలుసుకోవాలనుకుంటే, ఈ కోర్సును చూడవచ్చు: [ప్రారంభకుల కోసం AI ఏజెంట్ల కోర్సు](https://aka.ms/ai-agents-beginners).

### ఇతర అభ్యాసకులను కలవండి, మీ ప్రశ్నలకు సమాధానాలు పొందండి

మీరు ఎక్కడైనా చిక్కుకుపోయినా లేదా AI ఏజెంట్ల నిర్మాణం గురించి ఏవైనా ప్రశ్నలు ఉన్నా, ఈ ప్రత్యేక Discord ఛానెల్‌లో చేరండి: [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### మీకు కావాల్సినవి

1, 5 పాఠాలు డిజైన్, ప్రొడక్షన్ నిర్ణయాలపై దృష్టి పెడతాయి. మిగతా పాఠాల్లో అమలు చేయగల నమూనాలు ఉన్నాయి. మీరు [ఈ రిపోను ఫోర్క్ చేసి](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) మీ స్వంత కాపీని సృష్టించుకోవచ్చు.

ఈ కోర్సులో ప్రస్తుతం ఇవి ఉపయోగించబడుతున్నాయి:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — డిప్లాయ్ చేసిన **GPT-5 సిరీస్** మోడల్ ఉన్న ప్రాజెక్ట్ (ఉదాహరణకు `gpt-5.1`). **చేయవద్దు** నిలిపివేసిన GPT-4o / GPT-4.1 మోడళ్లను ఉపయోగించండి.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — నమూనాలను అమలు చేయడానికి ముందు `az login` ద్వారా సైన్ ఇన్ చేయండి
- **Python 3.12 లేదా తదుపరిది**

ప్రారంభించే ముందు ఈ సేవలను మీరు ఉపయోగించగలరని నిర్ధారించుకోండి.

**మోడల్ జీవితచక్రం:** Foundry మోడళ్లను ಪ್ರಕಟించిన షెడ్యూల్ ప్రకారం నిలిపివేస్తారు. 2026 డిసెంబర్ 10 నాటికి, Microsoft Learn‌లో `gpt-5-codex` (కోడింగ్ ఏజెంట్ మోడల్) నిలిపివేయబడే తేదీ **2027 మార్చి 17** మరియు `gpt-5.1` నిలిపివేయబడే తేదీ **2027 జూలై 13**; కొత్త GPT-5, GPT-6 మోడళ్లు సాధారణంగా అందుబాటులో ఉన్నాయి. చాలా టెక్స్ట్-ఏజెంట్ నమూనాలు డిప్లాయ్‌మెంట్ పేరును ఇలాంటి ఎన్విరాన్‌మెంట్ వేరియబుల్ నుంచి చదువుతాయి: `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` లేదా `MODEL_DEPLOYMENT`; కొన్ని నమూనాలకు ఇది తప్పనిసరి, మరికొన్నింటిలో డిఫాల్ట్ విలువ ఉంటుంది. కొత్త మోడల్‌కు మారడానికి దాన్ని డిప్లాయ్ చేసి, నమూనాలోని వేరియబుల్ లేదా సేవ్ చేసిన ఏజెంట్ కాన్ఫిగరేషన్‌ను మార్చండి. కొన్ని మానిఫెస్ట్‌లు మోడల్‌ను నేరుగా నిర్దేశిస్తాయి; అందులో పాఠం 8 లోనిది కూడా ఉంది: `azure.yaml`. ప్రారంభించే ముందు [మోడల్ నిలిపివేత షెడ్యూల్‌ను](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) చూడండి. ఈ కోర్సులో పేర్కొన్న మోడల్ నిలిపివేతకు దగ్గరైతే వారానికొకసారి జరిగే CI తనిఖీ హెచ్చరిస్తుంది.

### కంటైనర్‌లో అభివృద్ధి చేయండి

ఈ [devcontainer కాన్ఫిగరేషన్](../../.devcontainer/devcontainer.json) పబ్లిక్
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` ఇమేజ్‌ను ఉపయోగించి Python 3.12ను అందిస్తుంది;
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI, అలాగే Python, Bicep
కోసం VS Code ఎక్స్‌టెన్షన్‌లను అందిస్తుంది. ఇది GitHub Codespaces‌లో కూడా పనిచేస్తుంది. ఈ `3-` ప్రిఫిక్స్
ఇమేజ్ ప్రధాన వెర్షన్‌ను స్థిరపరుస్తుంది; `3.12` కోర్సు CIలో ఉపయోగించిన వెర్షన్‌కు Python‌ను స్థిరపరుస్తుంది.
కంటైనర్ సెటప్‌కు ప్రైవేట్ రిజిస్ట్రీ లేదా Azure సైన్-ఇన్ అవసరం లేదు.

1. స్థానికంగా అభివృద్ధి చేయడానికి, Docker Desktop‌ను (లేదా Docker‌కు అనుకూలమైన మరొక రన్‌టైమ్‌ను) మరియు VS Code **Dev Containers** ఎక్స్‌టెన్షన్‌ను ఇన్‌స్టాల్ చేసి, Docker‌ను ప్రారంభించండి.
2. ఈ రిపాజిటరీని VS Codeలో తెరిచి, **Dev Containers: Reopen in Container** ను Command Palette నుంచి అమలు చేయండి లేదా ఈ రిపాజిటరీ కోసం Codespace సృష్టించండి.
3. సెటప్ రూట్ Python అవసరమైన ప్యాకేజీలను ఇన్‌స్టాల్ చేసే వరకు వేచి ఉండండి; ఇవి `/home/vscode/.venvs/course`లో ఇన్‌స్టాల్ అవుతాయి. ఇది Python, కొత్త టెర్మినళ్లకు ఆటోమేటిక్‌గా ఎంపిక చేయబడుతుంది. మీ హోస్ట్ OSలో సృష్టించిన వర్చువల్ ఎన్విరాన్‌మెంట్‌ను యాక్టివేట్ చేయవద్దు.
4. రూట్‌లో ఒక `.env` ను [`.env.example`](../../.env.example)నుంచి సృష్టించి, ఇప్పటికే ఉన్న విలువలను అలాగే ఉంచి, మీ Microsoft Foundry ప్రాజెక్ట్, మోడల్ సెట్టింగ్‌లను పూరించండి.
5. కంటైనర్ టెర్మినల్‌లో `az login --use-device-code`ద్వారా సైన్ ఇన్ చేయండి. డిప్లాయ్‌మెంట్ పాఠాల కోసం, అదనంగా `azd auth login --use-device-code`.

ను అమలు చేయండి. నమూనాలను అమలు చేయడానికి పాఠంలోని సూచనలను అనుసరించండి. DevUI పోర్ట్‌లు **8090-8096**, A2A
సర్వర్ పోర్ట్ **9000**, మరియు ChatKit పోర్ట్‌లు **3000** మరియు **8001** ఆటోమేటిక్‌గా ఫార్వార్డ్ చేయబడతాయి.
కంటైనర్ సెటప్ సమయంలో ఏజెంట్లు ప్రారంభించబడవు, Azure వనరులు కూడా కేటాయించబడవు.

పాఠం 4కు అదనపు బ్యాకెండ్, హోస్ట్ చేసిన ఏజెంట్, ఫ్రంట్‌ఎండ్ డిపెండెన్సీలు అవసరం. దాని
[సెటప్ సూచనలను](./lesson-4-agentdeployment/README.md)అనుసరిస్తూ, దాని Python భాగాలకు వేర్వేరు
వర్చువల్ ఎన్విరాన్‌మెంట్‌లను ఉపయోగించండి; అప్పుడు ప్రతి భాగం తనకంటూ ఉన్న అవసరమైన ప్యాకేజీలను ఉపయోగిస్తుంది.
దాని ఫ్రంట్‌ఎండ్ డైరెక్టరీలోని `npm ci`
ద్వారా ఫ్రంట్‌ఎండ్ ప్యాకేజీలను ఇన్‌స్టాల్ చేయండి.

డెవ్ కంటైనర్‌లోని Python 3.12 కోర్సు నమూనాలు, ChatKit‌ను అమలు చేయగలదు. అయితే
హోస్ట్ చేసిన రన్‌టైమ్ కోసం, దాని Python 3.13 Dockerfile‌ను లేదా పాఠంలోని `azd` సోర్స్
డిప్లాయ్‌మెంట్‌ను ఉపయోగించండి; రెండూ డెవ్ కంటైనర్‌కు స్వతంత్రంగా రన్‌టైమ్‌ను ఎంచుకుంటాయి.

బ్రౌజర్ ఆధారిత GitHub Codespaces‌ను ఉపయోగిస్తున్నప్పుడు, ఆ డైరెక్టరీ నుంచి ఫ్రంట్‌ఎండ్‌ను ప్రారంభించండి
ఫార్వార్డ్ చేసిన హోస్ట్‌నేమ్‌ను స్పష్టంగా అనుమతిస్తూ, ఇలా అమలు చేయండి:
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

పాఠం 4 ఇమేజ్‌లను నిర్మించేందుకు కంటైనర్ హోస్ట్ Docker డీమన్‌ను యాక్సెస్ చేయగలదు. ఇందులో
నమ్మకమైన రిపాజిటరీలను మాత్రమే తెరవండి; Docker యాక్సెస్ హోస్ట్ డీమన్‌పై నియంత్రణను ఇస్తుంది.
మీ హోస్ట్‌లోని Azure క్రెడెన్షియల్‌లు కంటైనర్‌కు మౌంట్ చేయబడవు; కంటైనర్‌ను మళ్లీ
నిర్మించిన తర్వాత మళ్లీ సైన్ ఇన్ చేయండి. ఇప్పటికే ఉన్న `.env` ఫైల్‌లు కంటైనర్ సెటప్‌లో ఎప్పుడూ ఓవర్‌రైట్ చేయబడవు.

> **💰 ఖర్చు, శుభ్రపరచడం.** ప్రయోగాత్మక పాఠాలు నిజమైన Azure వనరులను సృష్టిస్తాయి — Microsoft Foundry
> ప్రాజెక్ట్, మోడల్ డిప్లాయ్‌మెంట్, వెక్టర్ స్టోర్, అలాగే (పాఠాలు 4–6లో) హోస్ట్ చేసిన ఏజెంట్లు, టూల్‌బాక్స్‌లు.
> ఈ వనరులు ఉన్నంతకాలం వాటికి ఖర్చు కావచ్చు. పాఠం లేదా కోర్సు పూర్తయినప్పుడు, ఇక అవసరం లేని
> వనరులను తొలగించండి. అన్నింటినీ ఒక ప్రత్యేక రిసోర్స్
> గ్రూప్‌లో ఉంచి, పని పూర్తయ్యాక ఆ గ్రూప్ మొత్తాన్ని తొలగించడం సులభమైన మార్గం:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Foundry పోర్టల్ నుంచి వ్యక్తిగత ఏజెంట్లు, వెక్టర్ స్టోర్‌లు, టూల్‌బాక్స్‌లను కూడా తొలగించవచ్చు.

> **మోడళ్ల గురించి గమనిక.** ఈ కోర్సులో అన్ని మోడళ్లను **Microsoft Foundry**. ద్వారా అందిస్తారు. ఇది **ఉపయోగించదు**
> దీనిని *GitHub Models*, నిలిపివేసిన తేదీ **2026 జూలై 30** — Microsoft Foundry అధికారిక మైగ్రేషన్ మార్గం. GitHub Models‌ను పిలిచే పాత కోడ్ ఉంటే, దాన్ని Foundry
> మోడల్ డిప్లాయ్‌మెంట్‌కు మళ్లించండి
> దానికి బదులుగా.

దీనితో ప్రారంభించండి: [ఏజెంట్ రకాన్ని ఎంచుకోవడం](./lesson-1-agent-design/README.md#choosing-an-agent-type)
Foundry ప్రాంప్ట్, హోస్ట్ చేసిన ఏజెంట్లను, Microsoft Copilot హార్నెస్ **(ప్రివ్యూను)** Foundryలో
మరియు Microsoft 365 Copilot ఏజెంట్లను పోల్చడానికి. ఈ కోర్సులో Developer Onboarding Agent యొక్క
లాజిక్ మీ కోడ్‌లోనే ఉంటుంది; దాని ప్రొడక్షన్ హోస్టింగ్‌ను Foundry నిర్వహిస్తుంది.

కోడ్‌లోని తేడాను చూడటానికి, ఈ ల్యాబ్‌ను అమలు చేయండి: [సేవ్ చేసిన ప్రాంప్ట్ ఏజెంట్, నిర్వహిత హార్నెస్](./lesson-2-agent-development/saved-agents/README.md). డిఫాల్ట్ ప్రాంప్ట్ ఏజెంట్ ఆన్‌బోర్డింగ్ చెక్‌లిస్ట్‌ను అందిస్తుంది. హార్నెస్ ఉదాహరణ దాన్ని సంభాషణ వర్క్‌స్పేస్‌లో సేవ్ చేసి, తర్వాతి టర్న్‌లో తిరిగి చదువుతుంది. Foundry మీ స్వంత Python ప్రాసెస్‌ను అమలు చేయాల్సి ఉంటే, బదులుగా [పాఠం 4](./lesson-4-agentdeployment/README.md) ను ఉపయోగించండి. మోడల్, టూల్ లేదా ప్రివ్యూ రన్‌టైమ్‌ను ఎంచుకునే ముందు [Foundry లభ్యత పట్టికను](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) చూడండి.

## 🗃️ పాఠాలు

| **పాఠం**         | **వివరణ**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [ఏజెంట్ డిజైన్](./lesson-1-agent-design/README.md)       | మా “డెవలపర్ ఆన్‌బోర్డింగ్” ఏజెంట్ వినియోగ సందర్భం, సమర్థవంతమైన ఏజెంట్లను ఎలా రూపొందించాలో పరిచయం  |
| [ఏజెంట్ అభివృద్ధి](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework‌ను ఉపయోగించి (MAF)ద్వారా, కొత్త డెవలపర్‌ల ఆన్‌బోర్డింగ్‌లో సహాయపడే ప్రత్యేక ఏజెంట్‌ల సమూహాన్ని నిర్మించండి.       |
| [ఏజెంట్ మూల్యాంకనాలు](./lesson-3-agent-evals/README.md)  | Microsoft Foundryని ఉపయోగించి, మా AI ఏజెంట్లు ఎంత బాగా పనిచేస్తున్నాయో, వాటిని ఎలా మెరుగుపరచాలో తెలుసుకోండి. |
| [ఏజెంట్ డిప్లాయ్‌మెంట్](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry హోస్ట్ చేసిన ఏజెంట్లు, OpenAI ChatKit‌ను ఉపయోగించి, AI ఏజెంట్‌ను ప్రొడక్షన్‌లోకి ఎలా డిప్లాయ్ చేయాలో చూడండి.       |
| [ప్రొడక్షన్‌లో హోస్ట్ చేసిన ఏజెంట్లు](./lesson-5-hosted-agents-production/README.md)   | హోస్ట్ చేసిన ఏజెంట్‌ను ఎంటర్‌ప్రైజ్ ప్రొడక్షన్‌కు తీసుకెళ్లండి: హోస్ట్ చేసిన ఏజెంట్లు వర్సెస్ కెపాబిలిటీ హోస్ట్‌లు, మీ స్వంత స్టోరేజ్, మెమరీ, గవర్నెన్స్.       |
| [Microsoft టూల్‌బాక్స్](./lesson-6-toolbox/README.md)   | టూల్స్‌ను ఒక్కసారి నిర్వచించి, వాటిని కేంద్రీకృతంగా నిర్వహించండి: టూల్‌బాక్స్‌ను రూపొందించి, ఒక MCP ఎండ్‌పాయింట్ ద్వారా ఏజెంట్‌ నుంచి ఉపయోగించండి, అలాగే టూల్స్‌కు సురక్షితంగా వెర్షన్‌లను నిర్వహించండి.       |
| [బహుళ ఏజెంట్లు & A2A](./lesson-7-multi-agent-a2a/README.md)   | ఏజెంట్లను నెట్‌వర్క్‌డ్ సేవలుగా సమన్వయించండి: ఓపెన్ Agent-to-Agent ద్వారా ఏజెంట్‌ను అందుబాటులో ఉంచి (A2A) ప్రోటోకాల్‌ను ఉపయోగించి, రిమోట్ ఏజెంట్‌ను సహచర ఏజెంట్‌గా వినియోగించండి.       |
| [మీ స్వంత AKSలో హోస్ట్ చేసిన ఏజెంట్లు (ప్రివ్యూ)](./lesson-8-hosted-agents-on-aks/README.md)   | మీరు నిర్వహించే Kubernetes క్లస్టర్‌లో హోస్ట్ చేసిన ఏజెంట్‌ను అమలు చేయండి: మీ స్వంత AKSను ఉపయోగించడం, భాగస్వామ్య నిర్వహణ నమూనా, క్లస్టర్ ప్రీ-ఫ్లైట్ తనిఖీ, మరియు డిప్లాయ్‌మెంట్ మార్గదర్శకం.       |
| [ఏజెంట్ ఆప్టిమైజర్ (ప్రివ్యూ)](./lesson-9-agent-optimizer/README.md)   | మూల్యాంకన-ఆధారిత చక్రంతో ఏజెంట్‌ను మెరుగుపరచండి: ప్రారంభ స్థితికి స్కోర్ ఇవ్వండి, Agent Optimizer అభ్యర్థులను సూచించేలా చేయండి, ఆపై ఉత్తమదాన్ని సమీక్షించి వర్తింపజేయండి.       |
| [రొటీన్‌లు (ప్రివ్యూ)](./lesson-10-routines/README.md)   | షెడ్యూల్ ప్రకారం లేదా ఈవెంట్‌కు ప్రతిస్పందనగా ఏజెంట్‌ను అమలు చేయండి, అమలు చరిత్రను చదవండి, టోకెన్ల ఖర్చు ఆగేలా రొటీన్‌లను తొలగించండి.       |
| [వాయిస్ ఏజెంట్లు](./lesson-11-voice-agents/README.md)   | ఏజెంట్‌కు స్వరాన్ని అందించండి: నిర్వహిత వాయిస్ ఏజెంట్‌ను సృష్టించండి, మైక్రోఫోన్ లేకుండా Python నుంచి దానితో మాట్లాడండి, అలాగే ఈవెంట్ ప్రవాహం, లేటెన్సీ, భద్రతను కవర్ చేయండి.       |
| [ప్రొడక్షన్ పర్యవేక్షణ](./lesson-12-production-monitoring/README.md)   | ప్రారంభించిన తర్వాత ఏజెంట్‌ను నిర్వహించండి: ట్రేస్‌లను Application Insights‌కు పంపండి, వాటిని KQLతో ప్రశ్నించండి, నిరంతర మూల్యాంకనంతో ప్రత్యక్ష ట్రాఫిక్‌కు స్కోర్ ఇవ్వండి (ప్రివ్యూ).       |
| [ఏజెంట్ల కోసం CI/CD](./lesson-13-agent-cicd/README.md)   | ఏజెంట్లు పనితీరులో వెనక్కి తగ్గకుండా చూసుకోండి: GitHub Actionsలో మూల్యాంకనాలు, స్మోక్ టెస్ట్‌లు నిర్వహించి, పరీక్షించిన వెర్షన్‌ను ప్రొడక్షన్‌కు ప్రమోట్ చేయండి.       |
| [మెమరీ మరియు నైపుణ్యాలు (ప్రివ్యూ)](./lesson-14-memory-and-skills/README.md)   | సంభాషణల మధ్య కూడా ఏజెంట్‌కు దీర్ఘకాలిక మెమరీని అందించండి, అలాగే ఏజెంట్లకు జోడించే పునర్వినియోగయోగ్యమైన, వెర్షన్‌లతో కూడిన నైపుణ్యాలను ప్యాకేజ్ చేయండి.       |


## నమూనాలను ధృవీకరించండి

ఈ [కోర్సు ధృవీకరణ వర్క్‌ఫ్లో](../../.github/workflows/smoke-test-hosted-agent.yml) పుల్ రిక్వెస్ట్‌లు, పుష్‌లు, `main`మరియు ప్రతి వారం అమలవుతుంది. ఈ వారపు అమలు ఈ రిపోజిటరీ వెలుపలి మార్పులను కూడా గుర్తిస్తుంది; వీటిలో డిపెండెన్సీలు, కొత్త azd లేదా Foundry ఎక్స్‌టెన్షన్ విడుదలలు, అలాగే మారిన డాక్యుమెంటేషన్ ఉన్నాయి. ప్యాకేజీలను ఇన్‌స్టాల్ చేయడానికి ఈ జాబ్‌లకు నెట్‌వర్క్ యాక్సెస్ అవసరం, కానీ **Azure ఖాతా, మోడల్ డిప్లాయ్‌మెంట్, PAT లేదా నిజమైన `.env`**.

| తనిఖీ | స్థానికంగా పునరుత్పత్తి చేయండి |
| --- | --- |
| Python నమూనా ప్రవర్తన మరియు SDK అనుకూలత | ఒక **ప్రత్యేక వర్చువల్ ఎన్విరాన్‌మెంట్‌ను** రిపోజిటరీ రూట్‌లో (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (దాని రన్‌టైమ్‌కు సరిపోయే 3.13)మరియు `lesson-4-agentdeployment/chatkit-server` (3.12)వాటిలో ప్రతిదానిలో, అమలు చేయండి `python -m pip install -r requirements.txt`, `python -m pip check`ఆపై `python -m unittest discover -v -s tests`. |
| డెవ్ కంటైనర్ | CI మొత్తం `.devcontainer` కాన్ఫిగరేషన్‌ను, దాని ఫీచర్‌లు మరియు `postCreateCommand`తో సహా, బిల్డ్ చేసి, ఆపై అమలు చేస్తుంది `python -m pip check` మరియు రూట్ టెస్ట్ సూట్‌ను `vscode` కోర్సు వర్చువల్ ఎన్విరాన్‌మెంట్‌లో. పునరుత్పత్తి చేయడానికి, VS Code లేదా Codespacesలో డెవ్ కంటైనర్‌ను మళ్లీ బిల్డ్ చేసి, దాని టెర్మినల్‌లో ఆ తనిఖీలను అమలు చేయండి. రిపోజిటరీ కాంట్రాక్ట్ టెస్ట్‌లకు కూడా దాని Python వెర్షన్ కోర్సు CI మ్యాట్రిక్స్‌తో సరిపోలాలి. |
| రిపోజిటరీ కాంట్రాక్ట్‌లు | రూట్ సూట్‌లో భాగం (`tests/test_repository_contracts.py`). azd నిర్వచనం లేని ఎంట్రీ పాయింట్, Dockerfile లేదా ప్రాజెక్ట్ ఫోల్డర్‌ను సూచించినా, డాక్యుమెంట్ చేయని వేరియబుల్‌ను చదివినా, లేదా CI అమలు చేయని టెస్ట్ సూట్ ఉన్నా ఇది విఫలమవుతుంది. అలాగే, రిటైర్ చేసిన మోడల్‌లు, లెగసీ క్లయింట్లు, ప్రత్యక్ష ఐడెంటిఫైయర్‌లు లేదా సీక్రెట్‌ల కోసం సోర్స్‌లను స్కాన్ చేస్తుంది. |
| ChatKit ఫ్రంట్‌ఎండ్ | నుంచి `lesson-4-agentdeployment/chatkit-server/frontend`అమలు చేయండి `npm ci` మరియు `npm run build` Node.js 22తో. |
| డిప్లాయ్‌మెంట్ ప్యాకేజింగ్ | CI ఐచ్ఛిక రిజిస్ట్రీ Bicep‌ను కంపైల్ చేస్తుంది, Lesson 4 హోస్ట్ చేసిన మరియు Lesson 8 AKS ఏజెంట్ Docker ఇమేజ్‌లను వాటి పిన్ చేసిన అవసరాల నుంచి బిల్డ్ చేస్తుంది, అలాగే `/readiness` ను ప్రతి దానిపై పరీక్షిస్తుంది. ఇది అమలు చేస్తుంది `azd ai agent doctor --local-only` ప్రతి `azure.yaml` కోర్సులోని (హోస్ట్ చేసిన, నిర్వహిత హార్నెస్ మరియు [AKSలో హోస్ట్ చేసిన](./lesson-8-hosted-agents-on-aks/README.md) ప్రస్తుతం)పుల్ రిక్వెస్ట్‌లు పిన్ చేసిన azd మరియు ఎక్స్‌టెన్షన్ వెర్షన్‌లను ఉపయోగిస్తాయి (`.github/azd-extensions.txt`); వారపు అమలు తాజా వెర్షన్‌లను కూడా ఇన్‌స్టాల్ చేస్తుంది `azd ext install microsoft.foundry`. ఇది ఏజెంట్‌ను డిప్లాయ్ చేయదు. |
| వర్క్‌ఫ్లో సింటాక్స్ | CI కోర్సు వర్క్‌ఫ్లోపై, అలాగే Lesson 13లోని డిప్లాయ్‌మెంట్ మరియు మూల్యాంకన టెంప్లేట్‌లపై actionlintను అమలు చేస్తుంది. స్థానికంగా, అమలు చేయండి `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| డాక్యుమెంట్ చేసిన azd ఆదేశాలు | `python .github/scripts/check_azd_docs.py` Markdown ఉదాహరణలు మరియు GitHub Actions `run:` బ్లాక్‌లను తనిఖీ చేస్తుంది; ఇన్‌స్టాల్ చేసిన CLIలో లేని `azd` ఆదేశం, సబ్‌కమాండ్ లేదా ఫ్లాగ్ ఉన్నప్పుడు విఫలమవుతుంది. లో జాబితా చేసిన ఎక్స్‌టెన్షన్‌లను ఇన్‌స్టాల్ చేసిన తర్వాత దీన్ని అమలు చేయండి `.github/azd-extensions.txt`; సైన్ ఇన్ అవసరం లేదు. |
| మోడల్ జీవితచక్రం | వారపు అమలులో, `python .github/scripts/check_model_lifecycle.py` సోర్స్‌లలో పేర్కొన్న ప్రతి మోడల్‌ను [Learn రిటైర్‌మెంట్ షెడ్యూల్‌తో](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)పోలుస్తుంది. రిటైర్‌మెంట్‌కు 180 రోజుల ముందు హెచ్చరిస్తుంది, 60 రోజుల ముందు విఫలమవుతుంది. |
| డాక్యుమెంటేషన్ మరియు సింటాక్స్ | CI ట్రాక్ చేసిన Python ఫైళ్లను కంపైల్ చేసి, సోర్స్ Markdownలోని స్థానిక పాత్‌లు, యాంకర్‌లు, పబ్లిక్ లింక్‌లను తనిఖీ చేస్తుంది. రూపొందించిన అనువాదాలను సవరించదు. |

**Azure అవసరమయ్యే అంశాలు:** స్థానిక తనిఖీలతో మీ ప్రాంతంలో మోడల్ అందుబాటులో ఉందో లేదో, ఐడెంటిటీ మీ డేటాను చదవగలదో లేదో, లేదా ఏజెంట్ ఉపయోగకరమైన సమాధానం ఇస్తుందో లేదో నిర్ధారించలేం. ఇప్పటికే ఉన్న **ప్రస్తుత** డిప్లాయ్‌మెంట్‌ను స్మోక్-టెస్ట్ చేయడానికి, అమలు చేయండి **Foundry కోర్సు ధృవీకరణ → వర్క్‌ఫ్లోను అమలు చేయండి** లో `main`ఎంచుకోండి `hosted`, `prompt`లేదా `harness` మరియు సంబంధిత ఏజెంట్ పేరును అందించండి. ప్రాంప్ట్/హార్నెస్ తనిఖీ సేవ్ చేసిన రన్‌టైమ్‌ను ధృవీకరిస్తుంది, దాని ఏజెంట్-స్కోప్డ్ Responses ఎండ్‌పాయింట్ ద్వారా ప్రాంప్ట్‌ను పంపుతుంది, పూర్తయిన మరియు ఖాళీ కాని టెక్స్ట్‌ను తప్పనిసరి చేస్తుంది, అలాగే సంభాషణను శుభ్రపరుస్తుంది. హోస్ట్ చేసిన తనిఖీ [Lesson 4 స్మోక్ కేస్‌లను](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)ఉపయోగిస్తుంది. ఈ రెండు జాబ్‌లలో ఏదీ ఏజెంట్‌ను డిప్లాయ్ చేయదు.

రిపోజిటరీ వేరియబుల్‌ను కాన్ఫిగర్ చేయండి `FOUNDRY_PROJECT_ENDPOINT`మరియు సీక్రెట్‌లు `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` మరియు `AZURE_SUBSCRIPTION_ID` కోసం [OIDC-ఫెడరేటెడ్ GitHub ఐడెంటిటీని](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) తో **Foundry User** టెస్ట్ ప్రాజెక్ట్‌కు యాక్సెస్ కలిగి ఉండేలా చేయండి. మోడల్ మరియు టూల్ కాల్‌లకు ఛార్జీలు పడవచ్చు. నాణ్యత మూల్యాంకనం కోసం [Lesson 3ను](./lesson-3-agent-evals/README.md) ఉపయోగించండి; స్మోక్ టెస్ట్ విజయవంతమైనంత మాత్రాన అది నాణ్యత స్కోర్ కాదు.

## 🎒 ఇతర కోర్సులు

మా బృందం ఇతర కోర్సులను రూపొందిస్తుంది! ఇవీ చూడండి:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![ప్రారంభకుల కోసం LangChain4j](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![ప్రారంభకుల కోసం LangChain.js](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![ప్రారంభకుల కోసం LangChain](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / ఏజెంట్లు
[![ప్రారంభకుల కోసం AZD](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![ప్రారంభకుల కోసం Edge AI](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![ప్రారంభకుల కోసం MCP](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![ప్రారంభకుల కోసం AI ఏజెంట్లు](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### జనరేటివ్ AI సిరీస్
[![ప్రారంభకుల కోసం జనరేటివ్ AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![జనరేటివ్ AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![జనరేటివ్ AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![జనరేటివ్ AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### ప్రాథమిక అభ్యాసం
[![ప్రారంభకుల కోసం ML](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![ప్రారంభకుల కోసం డేటా సైన్స్](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![ప్రారంభకుల కోసం AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![ప్రారంభకుల కోసం సైబర్ భద్రత](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![ప్రారంభకుల కోసం వెబ్ డెవలప్‌మెంట్](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![ప్రారంభకుల కోసం IoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![ప్రారంభకుల కోసం XR అభివృద్ధి](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot సిరీస్
[![AIతో జోడీగా ప్రోగ్రామింగ్ చేయడానికి Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C కోసం Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot అడ్వెంచర్](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## సహకారం

ఈ ప్రాజెక్ట్ సహకారాలు మరియు సూచనలను స్వాగతిస్తుంది. చాలా సహకారాల కోసం మీరు ఒక
సహకారదారు లైసెన్స్ ఒప్పందం (CLA) పై అంగీకరించాలి. ఆ ఒప్పందం ప్రకారం, మీకు హక్కు ఉందని, అలాగే మీరు నిజంగా మాకు
మీ సహకారాన్ని ఉపయోగించే హక్కులను మంజూరు చేస్తున్నారని ప్రకటిస్తారు. వివరాలకు, సందర్శించండి <https://cla.opensource.microsoft.com>.

మీరు పుల్ రిక్వెస్ట్ సమర్పించినప్పుడు, మీకు అందించాల్సిన అవసరం ఉందో లేదో CLA బాట్ స్వయంచాలకంగా నిర్ణయిస్తుంది
ఒక CLAను, అలాగే PRను తగిన విధంగా గుర్తిస్తుంది (ఉదాహరణకు, స్టేటస్ చెక్ లేదా వ్యాఖ్య). బాట్ అందించే సూచనలను
అనుసరించండి. మా CLAను ఉపయోగించే అన్ని రిపోలలో మీరు దీన్ని ఒక్కసారి మాత్రమే చేయాలి.

ఈ ప్రాజెక్ట్ [Microsoft ఓపెన్ సోర్స్ ప్రవర్తనా నియమావళిని](https://opensource.microsoft.com/codeofconduct/).
స్వీకరించింది. మరింత సమాచారం కోసం చూడండి [ప్రవర్తనా నియమావళి FAQను](https://opensource.microsoft.com/codeofconduct/faq/) లేదా
సంప్రదించండి [opencode@microsoft.comను](mailto:opencode@microsoft.com) అదనపు ప్రశ్నలు లేదా వ్యాఖ్యలతో.

## ట్రేడ్‌మార్క్‌లు

ఈ ప్రాజెక్ట్‌లో ప్రాజెక్ట్‌లు, ఉత్పత్తులు లేదా సేవలకు సంబంధించిన ట్రేడ్‌మార్క్‌లు లేదా లోగోలు ఉండవచ్చు. Microsoft
ట్రేడ్‌మార్క్‌లు లేదా లోగోలను అనుమతితో ఉపయోగించాలి, అలాగే అవి
[Microsoft ట్రేడ్‌మార్క్ మరియు బ్రాండ్ మార్గదర్శకాలను](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
అనుసరించాలి. ఈ ప్రాజెక్ట్‌లో మార్పులు చేసిన సంస్కరణల్లో Microsoft ట్రేడ్‌మార్క్‌లు లేదా లోగోలను ఉపయోగించడం వల్ల గందరగోళం కలగకూడదు లేదా Microsoft స్పాన్సర్‌షిప్ ఉందనే భావన కలగకూడదు.
మూడవ పక్షాల ట్రేడ్‌మార్క్‌లు లేదా లోగోల వినియోగం ఆయా మూడవ పక్షాల విధానాలకు లోబడి ఉంటుంది.

## సహాయం పొందండి

మీరు ఎక్కడైనా ఇరుక్కుపోయినా లేదా AI యాప్‌లను రూపొందించడం గురించి ప్రశ్నలు ఉన్నా, ఇందులో చేరండి:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

ఉత్పత్తిపై అభిప్రాయం తెలియజేయాలన్నా లేదా రూపొందించేటప్పుడు లోపాలు ఎదురైనా, ఇక్కడ సందర్శించండి:

[![Microsoft Foundry డెవలపర్ ఫోరమ్](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->