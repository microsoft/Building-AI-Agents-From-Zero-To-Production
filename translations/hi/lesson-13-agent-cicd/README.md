# पाठ 13: CI/CD के साथ एजेंट डिप्लॉय करें/CD

पाठ 4 और 5 में आपने Developer Onboarding एजेंट को मैन्युअल रूप से डिप्लॉय किया था, इसके साथ `azd deploy`। यह पहली रिलीज़ के लिए ठीक है। दसवीं रिलीज़ के लिए नहीं: किसी को याद नहीं रहता कि कौन-सा संस्करण लाइव है, कोई जाँचें दोबारा नहीं चलाता, और खराब prompt बदलाव किसी के पढ़ने से पहले उपयोगकर्ताओं तक पहुँच जाता है।

इस पाठ में आप उसी एजेंट के चारों ओर एक पाइपलाइन बनाते हैं। हर pull request का मूल्यांकन होता है। हर merge को build, test, staging में deploy और smoke test किया जाता है, और किसी व्यक्ति की मंज़ूरी के बाद ही production में प्रमोट किया जाता है। आपको GitHub Actions के दो सीधे कॉपी करने योग्य workflows, एक smoke-test फ़ाइल जिसे आप अपने लैपटॉप पर दोबारा चला सकते हैं, एक छोटा evaluation और rollback runbook मिलता है।

> **स्थिति:** 10 दिसंबर 2026 को जाँचा गया। `azd ai eval` कमांड (एक्सटेंशन `azure.ai.evaluations` 1.0.0-beta.2) और `microsoft/ai-agent-evals` GitHub Action **बीटा**, और Learn CI/CD मार्गदर्शन के कुछ हिस्सों को **(पूर्वावलोकन)**. के रूप में चिह्नित किया गया है। कमांड और आउटपुट बदल सकते हैं। Learn पेज यहाँ सूचीबद्ध हैं: [स्रोत](#sources).

> **क्या सत्यापित किया गया है:** में मौजूद ऑफ़लाइन परीक्षण `tests/test_agent_cicd.py` और `actionlint` दोनों workflow टेम्पलेट जाँचते हैं। Workflows द्वारा चलाए गए कमांड को azd 1.40.2 और `azure.ai.agents` 1.3.1. **के साथ एक अस्थायी Microsoft Foundry प्रोजेक्ट पर मैन्युअल रूप से दोबारा चलाया गया। GitHub-hosted workflow रन नहीं किया गया, और `azd pipeline config` नहीं चलाया गया.** पूरी सूची यहाँ है: [क्या सत्यापित किया गया है](#what-is-validated).

## सीखने के उद्देश्य

इस पाठ के बाद आप यह कर सकेंगे:

- समझा सकेंगे कि किसी एजेंट को डिलीवर करना, किसी सामान्य ऐप को डिलीवर करने से कैसे अलग है।
- पासवर्ड के बिना GitHub से Azure साइन-इन (OIDC)सेटअप कर सकेंगे और ठीक-ठीक जान सकेंगे कि यह क्या `azd pipeline config` बनाता है।
- पास रेट के मूल्यांकन में सफल होने पर pull requests को `azd ai eval`.
- के ज़रिए रोक सकेंगे। बिना जाँचे गए संस्करण पर ट्रैफ़िक भेजे बिना staging में डिप्लॉय, smoke test और मंज़ूरी के पीछे production में प्रमोट कर सकेंगे।
- endpoint को किसी ज्ञात, ठीक संस्करण पर इंगित करके rollback कर सकेंगे।
- पाइपलाइन को सस्ता, fork pull requests के लिए सुरक्षित और supply-chain हमलों से मज़बूत रख सकेंगे।

## पूर्वापेक्षाएँ

| आपको चाहिए | क्यों |
| --- | --- |
| पाठ 4 का hosted एजेंट, कम-से-कम एक बार डिप्लॉय किया हुआ | पाइपलाइन `lesson-4-agentdeployment/hosted-agent`. |
| [पाठ 3](../lesson-3-agent-evals/README.md) (मूल्यांकन) | गेट में judge द्वारा अंक दिए जाने वाले evaluators का विचार फिर से इस्तेमाल होता है। |
| एक ऐसा GitHub repository जिसे आप प्रशासित कर सकें, और जिसमें environments हों | Environments में मंज़ूरियाँ और हर चरण के variables रखे जाते हैं। GitHub Free plan पर environments केवल public repositories के लिए उपलब्ध हैं। |
| Azure Developer CLI (`azd`) 1.40.2 या उसके बाद का संस्करण | टेम्पलेट 1.40.2 पर पिन करते हैं। |
| यह `azure.ai.agents` एक्सटेंशन (1.3.1) | इसे इस कमांड से इंस्टॉल करें `azd extension install azure.ai.agents --version 1.3.1`. |
| यह `azure.ai.evaluations` एक्सटेंशन (**बीटा**, 1.0.0-beta.2) | इसे इस कमांड से इंस्टॉल करें `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`। यह `microsoft.foundry` एक्सटेंशन पैकेज में शामिल नहीं है, इसलिए इसे स्पष्ट रूप से इंस्टॉल करें। |
| Python 3.13 | पाठ 4 के एजेंट के परीक्षण CI में 3.13 पर चलते हैं। |
| GitHub CLI (`gh`) | Variables सेट करता है और action pins की पुष्टि करता है। |
| `jq` और `yq` (वैकल्पिक) | अपने कंप्यूटर पर workflow के चरणों को दोबारा चलाएँ। टेम्पलेट GitHub-hosted runners पर पहले से मौजूद प्रतियों का उपयोग करते हैं। |
| Microsoft Entra app registration बनाने और Foundry प्रोजेक्ट पर roles असाइन करने की अनुमति | OIDC को पाइपलाइन के लिए एक पहचान की ज़रूरत होती है। यदि आप ऐसा नहीं कर सकते, तो किसी व्यवस्थापक से पूछें। |

टेम्पलेट model deployment का नाम यहाँ से पढ़ते हैं: `MODEL_DEPLOYMENT` variable, और पाठ chat के लिए और मूल्यांकन judge के लिए `gpt-5.1` का उपयोग करता है। मॉडल प्रकाशित शेड्यूल के अनुसार रिटायर होते हैं, इसलिए [मॉडल रिटायरमेंट शेड्यूल](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) देखें, इससे पहले कि आप ऐसी पाइपलाइन के लिए deployment चुनें जो महीनों तक चलेगी।

## एजेंट डिलीवरी, ऐप डिलीवरी से कैसे अलग है

एजेंट पाइपलाइन के चरण भी किसी अन्य पाइपलाइन जैसे ही होते हैं: build, test, deploy, release। अंतर यह है कि हर चरण क्या आश्वासन दे सकता है।

| चिंता | सामान्य ऐप पाइपलाइन | एजेंट पाइपलाइन |
| --- | --- | --- |
| सफल परीक्षण का अर्थ | एक जैसा इनपुट, एक जैसा आउटपुट। आप समानता की पुष्टि करते हैं। | एक ही prompt से हर बार अलग शब्दावली मिलती है। **Smoke cases** यह साबित करने के लिए कि एजेंट चालू है और अपनी भूमिका के दायरे में है, ढीले, बड़े-छोटे अक्षरों से अप्रभावित अंशों की पुष्टि करते हैं। एक **मूल्यांकन** गुणवत्ता को अंक देता है: एक judge मॉडल डेटासेट पर उत्तरों को रेट करता है, और गेट सभी परीक्षणों के हरा होने पर नहीं, बल्कि पास रेट पर आधारित होता है। |
| बिना commit के क्या बदलता है | लगभग कुछ नहीं: dependencies लॉक होती हैं। | मॉडल deployment (के संस्करण रिटायर होते हैं, quota बदलता है), tool endpoints और vector store की सामग्री भी बदलती है। एक ही commit अगले हफ़्ते अलग व्यवहार कर सकता है, इसलिए शेड्यूल पर भी जाँचें चलाएँ ([पाठ 12](../lesson-12-production-monitoring/README.md)). |
| डिप्लॉय बनाम रिलीज़ | डिप्लॉय ही रिलीज़ है। | `azd deploy` एक नया, अपरिवर्तनीय एजेंट **संस्करण**. बनाता है। जब तक आप किसी संस्करण को पिन नहीं करते, एजेंट का endpoint नवीनतम संस्करण उपलब्ध कराता है। रिलीज़ करना routing में बदलाव है, इसलिए पहले production को पिन करें। |
| Rollback | पुराने build को फिर से डिप्लॉय करें। | endpoint को किसी पुराने संस्करण पर इंगित करें। संस्करण तब तक बने रहते हैं, जब तक आप उन्हें मिटा न दें, और संस्करण संख्याओं का दोबारा उपयोग कभी नहीं होता। |
| पहचानें | एक deployment पहचान। | पाइपलाइन की पहचान डिप्लॉय करती है। हर एजेंट की अपनी पहचान रनटाइम पर मॉडल और tools को कॉल करती है। हर पहचान को केवल ज़रूरी roles दें। |
| Environments | अक्सर कई slots वाला एक ऐप। | Learn हर environment के लिए एक Foundry प्रोजेक्ट की सिफ़ारिश करता है। |
| एक test run की लागत | CPU मिनट। | मॉडल tokens भी। इस पाठ के replay में पाँच-पंक्ति वाले evaluation में लगभग 10 से 12 हज़ार judge tokens लगे और करीब एक मिनट लगा। |

## इस पाठ में क्या है

| पथ | यह क्या है |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | यहाँ push करें: `main`: build और test, staging में deploy, smoke test, फिर मंज़ूरी के बाद production में promote करें। |
| `workflows/evaluate-agent.yml` | Pull request gate: सभी के लिए offline जाँचें, उसी repository की pull requests के लिए live evaluation। |
| `smoke-cases.json` | पाठ के smoke workflow के अनुरूप पाँच ऐसे smoke cases जिन्हें दोबारा चलाया जा सकता है। |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Evaluation की परिभाषा और इसका पाँच-पंक्ति वाला dataset। |
| `evals/evidence.jq` | Allowlist से साक्ष्य artifact बनाता है, ताकि एजेंट के उत्तर कभी भी रन से बाहर न जाएँ। |
| `rollback.md` | Rollback runbook। |

Workflows इस फ़ोल्डर में हैं, `.github/workflows/`में नहीं, इसलिए वे पाठ के repository में कभी नहीं चलते। इन्हें इस्तेमाल करने के लिए अपने repository में कॉपी करें ([चरण 5](#step-5-copy-and-adapt-the-templates)).

## एक नज़र में पाइपलाइन

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| गेट | कहाँ | पाइपलाइन को कब रोकता है |
| --- | --- | --- |
| यूनिट परीक्षण | `build-test`, `offline-checks` | एजेंट का कोई भी परीक्षण विफल हो या एजेंट के पास कोई परीक्षण न हो। |
| `azd ai agent doctor --local-only` | `build-test` | प्रोजेक्ट की परिभाषा या पैकेजिंग फ़ाइलें खराब हों। Azure में साइन-इन नहीं। |
| Smoke cases | `deploy-staging`, `promote-production` | डिप्लॉय किया गया संस्करण जवाब न दे या अपनी भूमिका के दायरे से बाहर चला जाए। |
| Evaluation पास रेट | `live-eval` | 80 प्रतिशत से कम पंक्तियाँ पास हों। |
| Environment की मंज़ूरी | `evaluation`, `production` | ज़रूरी reviewer ने मंज़ूरी न दी हो। |
| सेवा दिए गए संस्करण की जाँच | `promote-production` | Endpoint उस संस्करण को सेवा न दे रहा हो जिसे आपने अभी promote किया है। |

## चरण 1: अपने कंप्यूटर पर जाँचें चलाएँ

वही चलाएँ जो `build-test` job चलाता है, ताकि लाल पाइपलाइन कभी आपको चौंकाए नहीं।

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

इसके बाद offline project जाँच चलाएँ। इसके लिए साइन-इन की ज़रूरत नहीं है: Foundry प्रोजेक्ट की जगह placeholder मान इस्तेमाल किए जाते हैं।

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

कमांड तब 0 के साथ समाप्त होता है जब कम-से-कम एक जाँच पास हो और कोई भी विफल न हो, 1 के साथ जब कोई जाँच विफल हो, और 2 के साथ जब हर जाँच छोड़ दी गई हो। `azd env new` नया environment डिफ़ॉल्ट बना देता है, इसलिए काम पूरा होने पर `.azure/offline` फ़ोल्डर मिटाएँ और चलाएँ `azd env select <your-environment>` ताकि अपने वाले पर वापस जा सकें।

## चरण 2: Smoke cases दोबारा चलाएँ

`smoke-cases.json` का ढाँचा वही है जो पाठ के smoke workflow में इस्तेमाल की गई फ़ाइल का है। हर case एजेंट के Responses endpoint पर एक prompt भेजता है और जवाब की जाँच करता है:

| Assertion | अर्थ |
| --- | --- |
| `status` | HTTP status का मेल खाना ज़रूरी है। |
| `contains_any` | कम-से-कम एक शब्द मौजूद होना चाहिए। |
| `contains_all` | हर शब्द मौजूद होना चाहिए। |
| `contains_none` | कोई भी शब्द मौजूद नहीं होना चाहिए। |

मिलान में बड़े-छोटे अक्षरों का अंतर नहीं माना जाता, इसलिए एजेंट के जवाब को नए शब्दों में कहने पर भी यह सफल रहता है। `save_response_id_as` और `use_previous_response_id` दो turns की शृंखला बनाते हैं, जिससे `threading-turn-2` जाँचता है कि एजेंट को आपकी कही बात याद है।

Smoke cases कम और सस्ते रखें। वे साबित करते हैं कि एजेंट चालू है और अपनी भूमिका के दायरे में है। Evaluation गुणवत्ता का आकलन करता है।

पाइपलाइन इन cases को इस `JFolberth/ai-smoketest` action से चलाती है। आप अपने लैपटॉप से, उसी commit पर pin की गई runner script भी चला सकते हैं। पहले एजेंट डिप्लॉय करें और उसके द्वारा बनाया गया संस्करण पढ़ें:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

इस `show` आउटपुट में ids शामिल होते हैं, इसलिए केवल ज़रूरी fields पढ़ें: `name`, `version` और `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

को बदलकर `--agent-version 1` रिपोर्ट किया गया संस्करण `show` करें। Endpoint द्वारा उपलब्ध कराए जा रहे संस्करण का परीक्षण करने के लिए flag को शामिल न करें। `FOUNDRY_PROJECT_ENDPOINT` को इस पर सेट करें `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`। `smoke-tests.py` काम पूरा होने पर मिटा दें। यह डाउनलोड की गई प्रति है, पाठ का हिस्सा नहीं।

## चरण 3: GitHub को बिना secret के Azure में साइन-इन करने दें

OpenID Connect (OIDC) किसी workflow को थोड़े समय के लिए मान्य GitHub token के बदले Azure token लेने देता है। आप कोई password संग्रहित नहीं करते। Azure एक **संघीय क्रेडेंशियल** पर भरोसा करता है, जो कहता है: इस repository से, इस subject के साथ आए tokens इस app के रूप में काम कर सकते हैं। `azure/login` action यह अदला-बदली करता है। `azd config set auth.useAzCliAuth true` इसके बाद azd को उसी Azure CLI session का फिर से उपयोग करने देता है।

पहचान बनाने के आपके पास दो तरीके हैं:

| | `azd pipeline config` | मैन्युअल (portal या `az`) |
| --- | --- | --- |
| प्रयास | एक इंटरैक्टिव कमांड। | ज़्यादा चरण। |
| Roles | डिफ़ॉल्ट रूप से Contributor और User Access Administrator देता है। `--principal-role` roles बदलता है। | आप Learn में सूचीबद्ध roles देते हैं: **Foundry User** और **Contributor** Foundry प्रोजेक्ट पर। |
| Federated credentials | केवल branch और pull request subjects। | आपके इस्तेमाल किए जाने वाले हर subject के लिए एक credential, environments समेत। |
| Variables | Repository variables लिखता है। | आप उन्हें लिखते हैं। |
| यह किसके लिए अच्छा है | Sandbox subscription में सीखना। | साझा और production subscriptions। |

### क्या `azd pipeline config` करता है

`azd pipeline config` इंटरैक्टिव है। इसे `--no-prompt`के साथ नहीं चलाया जा सकता, भले ही CI में azd अपने आप no-prompt mode चालू कर दे। चूँकि इससे आपका tenant बदलता है, इस पाठ ने **नहीं** चलाया। नीचे दिया गया विवरण कमांड help और azd 1.40.2 के source से लिया गया है।

```bash
azd pipeline config
```

कमांड:

1. बनाता है, या फिर से इस्तेमाल करता है, (`--principal-id`, `--principal-name`)एक Microsoft Entra app registration और service principal।
2. उसे roles असाइन करता है। डिफ़ॉल्ट रूप से यह आपकी subscription पर Contributor और User Access Administrator देता है, जो deployment pipeline की ज़रूरत से कहीं अधिक है।
3. issuer `https://token.actions.githubusercontent.com` और audience `api://AzureADTokenExchange`के साथ federated credentials जोड़ता है। Subjects हैं `repo:<owner>/<repo>:pull_request`, आपकी मौजूदा branch, और `main`.
4. Repository **variables**, सेट करता है, secrets नहीं: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` और `AZURE_CLIENT_ID`। ये ids credentials नहीं हैं। Secrets केवल यहाँ से आते हैं: `pipeline.secrets` में `azure.yaml`.
5. एक शुरुआती `.github/workflows/azure-dev.yml` जोड़ता है, यदि आपके repository में कोई मौजूद न हो। यह pin नहीं किया गया है और इसके शीर्ष स्तर पर `id-token: write`है, इसलिए इसके बजाय इस पाठ के टेम्पलेट इस्तेमाल करें।

यह **नहीं** GitHub environments के लिए federated credentials बनाता। यदि आपने पुराने azd का उपयोग किया था और आपके Bicep या Terraform parameters में quotes, backslashes या newlines हैं, तो azd 1.40.2 पर upgrade करने के बाद इसे फिर से चलाएँ, क्योंकि इस release ने उन values को store करने का तरीका बदल दिया (release notes देखें [स्रोत](#sources)).

उपयोग न करें `--auth-type client-credentials` इस pipeline के लिए। यह एक लंबे समय तक चलने वाला secret बनाता है, जिससे बचने के लिए ही OIDC है।

### environment credentials जोड़ें

जिस job में `environment:` OIDC subject प्राप्त होता है `repo:<owner>/<repo>:environment:<name>`। templates के तीनों environments में से हर एक के लिए अपना federated credential होना चाहिए:

| Job | Environment | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

इसे इस नाम से सहेजें `credential-production.json`, फिर बाकी दोनों के लिए उनके अपने नाम और subject के साथ दोहराएँ। इस lesson के लिए यह चरण नहीं चलाया गया था:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

फिर identity को code deployment के लिए Learn में बताए गए roles दें, **Foundry User** और **Contributor**, target Foundry project पर। assignment का scope project तक रखें, subscription तक नहीं। Container deployments के लिए अतिरिक्त Azure Container Registry roles चाहिए। Production के लिए अलग Foundry project और बेहतर होगा कि अलग identity का उपयोग करें।

## चरण 4: Environments और variables बनाएँ

में environments बनाएँ **Settings** > **Environments**:

| Environment | किसके द्वारा उपयोग किया गया | सुरक्षा नियंत्रण |
| --- | --- | --- |
| `evaluation` | Pull request का live evaluation | आवश्यक reviewers। उसी repository का pull request workflow file में बदलाव कर सकता है, इसलिए यह approval वह नियंत्रण है जो बिना review किए गए code को Azure तक पहुँचने से रोकता है। |
| `staging` | Staging पर deploy करें | Deployment branches: `main` केवल। |
| `production` | Production में promote करें | आवश्यक reviewers (अधिकतम छह), **स्वयं की समीक्षा रोकें**, deployment branches: `main` केवल। |

किसी job का `environment:` तय करता है कि वह किस environment के variables और secrets पढ़ेगा, और environment secrets किसी job तक तभी पहुँचते हैं जब उसके approvals पास हो जाएँ। इसीलिए templates हर environment से Foundry values पढ़ते हैं। एक अपवाद है `AGENT_EVAL_ENABLED`: `live-eval` job का `if:` उसके environment का पता चलने से पहले evaluate होता है, इसलिए वह switch एक **repository** variable होना चाहिए।

इन variables को जोड़ें **हर** environment में, उस environment की अपनी values के साथ। उपयोग करें `gh variable set` या settings page:

| नाम | Value |
| --- | --- |
| `AZURE_CLIENT_ID` | App registration का application (client) id। |
| `AZURE_TENANT_ID` | आपका Entra tenant id। |
| `AZURE_SUBSCRIPTION_ID` | वह subscription जिसमें Foundry project है। |
| `AZURE_LOCATION` | Project का region, उदाहरण के लिए `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Project का Azure resource id, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | उस project में model deployment का नाम, उदाहरण के लिए `gpt-5.1`. |
| `VECTOR_STORE_ID` | वह vector store जिसे Lesson 4 का agent खोजता है। |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

फिर live evaluation चालू करें। जब तक आप यह repository variable सेट नहीं करते, यह बंद रहता है:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secrets या variables?

| Value | इसे इस रूप में रखें | क्यों |
| --- | --- | --- |
| Client, tenant और subscription ids | Variable (या environment secret, यदि आपका organization ऐसा पसंद करता हो) | ये identity की पहचान करते हैं। ये credentials नहीं हैं: federated credential का subject तय करता है कि कौन sign in कर सकता है। templates पढ़ते हैं `secrets.X || vars.X`, इसलिए दोनों में से कोई भी ठीक है। |
| Foundry endpoint, project id, model name | Variable | Configuration। |
| Passwords, keys, client secrets | कहीं नहीं। | OIDC इन्हें हटा देता है। यदि आप इनमें से कोई जोड़ते हैं, तो उसे environment secret के रूप में रखें और कभी print न करें। |

## चरण 5: Templates कॉपी और अनुकूलित करें

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

Push करने से पहले इनमें बदलाव करें:

| स्थान | क्या |
| --- | --- |
| `env:` हर file के शीर्ष पर | `AGENT_DIR`, `SERVICE` (में service name `azure.yaml`), `SMOKE_CASES`, और pin किए गए versions। |
| `paths:` filters | Filters पढ़ नहीं सकते `env`, इसलिए literal paths भी बदलें। |
| `PASS_RATE`, `MAX_ROWS` | Gate threshold और dataset size cap `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` और अपना dataset। |

Templates में हर action को trailing comment में version के साथ एक पूर्ण commit SHA पर pin किया गया है। हर pin को स्वयं जाँचें। यह command वह commit दिखाता है जिस पर tag संकेत करता है:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

के लिए `actions/checkout` पर `v7.0.1` यह print करता है `3d3c42e5aac5ba805825da76410c181273ba90b1`, templates में मौजूद value।

## Deploy workflow कैसे काम करता है

`deploy-hosted-agent.yml` push पर चलता है `main` जो agent, smoke cases या workflow में बदलाव करता है, और on demand भी। इसके top-level `permissions` खाली हैं। हर job केवल उतनी ही permissions माँगता है जितनी उसे चाहिए, और केवल दोनों deploy jobs को `id-token: write`.

### Build और test

`build-test` को Azure access नहीं है। यह agent की dependencies install करता है, उसके unit tests चलाता है (और कोई test न होने पर विफल होता है, क्योंकि बिना tests वाली pipeline कुछ भी gate नहीं करती), validate करता है `smoke-cases.json` के साथ `jq`, फिर चलाता है `azd ai agent doctor --local-only` placeholder values के साथ।

### Staging पर deploy करें

`deploy-staging` में चलता है `staging` environment, एक समय में एक (`cancel-in-progress: false`, इसलिए नया run deployment को बीच में रोकने के बजाय इंतज़ार करता है)। यह OIDC से sign in करता है, फिर:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` एक नए runner पर चलता है, इसलिए workflow agent के सभी `azure.yaml` के लिए values सेट करता है: tenant, project endpoint और id, model deployment और vector store। Workflow `show` output को इस path के अंतर्गत एक file में लिखता है `$RUNNER_TEMP` और केवल version तथा status print करता है। Status होना चाहिए `active`। फिर smoke cases ठीक उसी version के विरुद्ध चलते हैं।

Deploy करने से पहले workflow सुनिश्चित करता है कि `azure.yaml` agent के `.agentignore`में सूचीबद्ध है। azd packages `azure.yaml` code के साथ, जब तक आप इसे exclude न करें, और production job बदलाव करता है `azure.yaml` runner के workspace में। Exclusion के बिना, routing में बदलाव package को बदल देगा और एक नया version बना देगा।

### Production में promote करें

`promote-production` reviewer की प्रतीक्षा करता है। Reviewer push के कई घंटे बाद approve कर सकता है, इसलिए job एक guard के साथ शुरू होता है: यदि `main` में उस commit से नया commit है जिसे इस run ने build किया था, तो यह रुक जाता है। इसके बजाय नए run को approve करें। फिर:

1. **वह version ढूँढें जिसे अभी production serve कर रहा है.** एक नए runner में agent के लिए azd state नहीं होती, इसलिए job Foundry REST API से पूछता है कि endpoint कौन-सा version serve कर रहा है। 404 का अर्थ है कि यह पहली release है।
2. **Production को उस version पर pin करें.** जब तक कोई version selector कुछ और न बताए, endpoint सबसे नए version को follow करता है, और `azd deploy` selector लागू करता है `azure.yaml`। इसलिए job मौजूदा version के लिए 100 percent rule लिखता है `azure.yaml`, फिर चलाता है `azd ai agent endpoint update "$SERVICE" --force --no-prompt` और परिणाम की जाँच करता है `azd ai agent endpoint show "$SERVICE" -o json`। कोई नया version नहीं बनाया जाता।
3. **Candidate deploy करें.** `azd deploy --no-prompt` नया version बनाता है। Production अब भी pinned version serve करता है।
4. **Candidate का smoke test करें** version-pinned session के ज़रिए। Pinned session तब तक candidate पर रहता है जब तक उसका compute चलता है। Idle timeout के बाद (डिफ़ॉल्ट रूप से 15 मिनट) यह endpoint के version पर फिर शुरू होता है।
5. **Promote करें.** Candidate के लिए 100 percent rule लिखें और चलाएँ `endpoint update` फिर से।
6. **सत्यापित करें.** बिना session का नया request promoted version से वापस आना चाहिए। Response इसे यहाँ बताता है `agent_reference.version`.
7. **फिर से smoke test करें, जैसा clients देखते हैं**, version के बिना।
8. **विफलता पर वापस करें.** यदि promotion के बाद कोई भी चरण विफल होता है, तो job फिर से पिछले version को pin करता है। यह candidate को कभी delete नहीं करता। देखें [rollback.md](rollback.md).

तीन बातें महत्वपूर्ण हैं, और इस lesson के replay में इन सभी की पुष्टि हुई:

- Selector एक literal है। azd विस्तार नहीं करता `${VAR}` के भीतर `agentEndpoint`, इसलिए job runner के workspace में file बदलता है। यह बदलाव कभी commit नहीं किया जाता।
- Selector 100 percent पर एक rule स्वीकार करता है। दो-rule split को HTTP 400 के साथ अस्वीकार कर दिया गया, इसलिए templates सारा traffic एक version पर route करते हैं।
- पहली release को gate नहीं किया जा सकता। Pin करने के लिए कुछ नहीं होता और default selector सबसे नया version serve करता है। फिर भी approval और staging smoke test इसकी सुरक्षा करते हैं।

## चरण 6: Evaluation के आधार पर pull requests को gate करें

`evaluate-agent.yml` में दो jobs हैं।

**`offline-checks`** हर pull request के लिए चलता है, forks सहित। यह agent के tests चलाता है, smoke cases validate करता है, जाँचता है कि evaluation definition में एक agent target और कम-से-कम एक evaluator है, और विफल होता है यदि dataset खाली हो, उसमें ऐसी row हो जिसमें `query`न हो, या उसमें `MAX_ROWS` से अधिक rows हों। यह कोई tokens खर्च नहीं करता।

**`live-eval`** केवल तभी चलता है जब ये सभी शर्तें सही हों: repository variable `AGENT_EVAL_ENABLED` हो `true`, pull request उसी repository से आया हो, वह draft न हो और लेखक Dependabot न हो। Fork और Dependabot pull requests को कोई secrets या OIDC token नहीं मिलता, इसलिए वे इस job तक कभी नहीं पहुँचते। यह job:

1. Pull request के code को एक **अस्थायी agent** के नाम से deploy करता है `<agent>-pr<number>-<run id>`, runner पर मौजूद `azure.yaml`की copy में service को नया नाम देकर। हर pull request अपने code का test करता है और असली agent को कभी नहीं छूता।
2. अस्थायी agent का smoke test करता है। पाँच कम-खर्चीले requests यह साबित करते हैं कि evaluation द्वारा judge tokens खर्च करने से पहले deployment काम करता है।
3. Run के लिए अद्वितीय नाम से evaluation register करता है, उसे शुरू करता है और प्रतीक्षा करता है:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. एक **साक्ष्य** artifact बनाता है `evals/evidence.jq`, job में summary table लिखता है और gate विफल होने पर check को विफल करता है।
5. हमेशा, विफलता या cancellation पर भी, evaluation और अस्थायी agent को delete करता है:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Pass rate कैसे काम करता है

`--fail-on "pass-rate=0.8"` पास हुई rows को कुल rows से भाग देता है। विफल, error वाली और छोड़ी गई rows—सभी run के विरुद्ध गिनी जाती हैं, इसलिए एक टूटी हुई row का pass rate पर उतना ही असर होता है जितना एक गलत उत्तर का।

में दी गई definition `evals/azure.eval.yaml` अंतर्निर्मित `builtin.relevance` evaluator का उपयोग करती है, जो हर उत्तर को 1 से 5 तक score देता है। Row पास होती है जब उसका score evaluator की threshold तक पहुँचता है, जो तब तक 3 है जब तक आप सेट न करें `initializationParameters.threshold`। Replay ने पुष्टि की कि प्रति-evaluator threshold लागू होती है। Judge model यहाँ से आता है `MODEL_DEPLOYMENT`, इसलिए run को किसी अन्य deployment की ज़रूरत नहीं है।

Replay में दो बातों ने समय लिया:

- **Response को map करें `{{sample.output_text}}`.** Default mapping भेजता है `sample.output_items`, जिससे उन rows में error आता है जहाँ agent ने hosted MCP tool को call किया। Error वाली rows pass rate के विरुद्ध गिनी जाती हैं।
- **पहले run के लिए evaluation का नाम उपयोग करें, उसकी id नहीं.** `azd ai eval run start` को चाहिए `--eval <name>` और `--path`। नए runner का `create` हमेशा एक नया evaluation group बनाता है, इसीलिए हर run को अपना नाम मिलता है और उसे delete किया जाता है।

### Exit codes

Learn के अनुसार quality breach और operational failure, दोनों के लिए command 1 के साथ exit करता है। Replay में, azd 1.40.2 और `azure.ai.evaluations` 1.0.0-beta.2 ने exit किया **2** quality breach के लिए और **1** operational error के लिए। Workflow किसी भी non-zero exit code को failure मानता है, इसलिए यह इस अंतर पर निर्भर नहीं करता। आपकी अपनी scripts को भी ऐसा ही करना चाहिए।

### Evidence में क्या शामिल है

कच्चे एक्सपोर्ट में एजेंट के पूरे उत्तर, रिपोर्ट लिंक और उपयोगकर्ता नाम होते हैं, इसलिए वर्कफ़्लो इसे कभी अपलोड नहीं करता। `evals/evidence.jq` यह केवल अनुमति-सूची की प्रतिलिपि बनाता है: गेट सेटिंग, रन की स्थिति और गणना, टोकन उपयोग, और प्रत्येक पंक्ति के लिए क्वेरी, एजेंट संस्करण, मूल्यांकनकर्ता, स्कोर, थ्रेशोल्ड, लेबल और 300 वर्णों तक सीमित जज का कारण। कारण में उत्तर के कुछ शब्द उद्धृत हो सकते हैं, इसलिए इस आर्टिफ़ैक्ट को संवेदनशील मानें। इसे 14 दिनों तक रखा जाता है। सफ़ाई चरण में कच्ची फ़ाइलें हटा दी जाती हैं।

### गेट स्वयं चलाएँ

CI पर भरोसा करने से पहले, अपने परिनियोजित एजेंट पर गेट चलाएँ। `evals/azure.eval.yaml` लक्ष्यों `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

से लें `<run-id>` के `run start` गेट का एग्ज़िट कोड पास करें `--arg gate_exit`. `export.json` में पूरे उत्तर और रिपोर्ट लिंक हैं, इसलिए इसे git-ignored रखा गया है। काम पूरा होने पर इसे हटा दें। PowerShell पर, इसकी जगह `"$FOUNDRY_PROJECT_ENDPOINT"` का उपयोग करें `$env:FOUNDRY_PROJECT_ENDPOINT` और `cd lesson-13-agent-cicd\evals`.

### विकल्प (बीटा)

Learn में यह भी बताया गया है कि `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)एजेंट आईडी लेता है `name:version`यह **बीटा**, एक बदलता हुआ टैग है, और इस पाठ में इसे चलाया नहीं गया। यदि आप इसे अपनाते हैं, तो यहाँ की हर दूसरी ऐक्शन की तरह इसे भी समीक्षा किए गए कमिट पर पिन करें।

### Evals API पर एक टिप्पणी

OpenAI Python SDK एक सूचना दिखाता है कि OpenAI प्लेटफ़ॉर्म का Evals API पुराना घोषित किया गया है और 30 नवंबर 2026 को बंद हो जाएगा। इस पाठ के मूल्यांकन रन 10 दिसंबर 2026 को अब भी सफल रहे, और उस दिन जाँचे गए `azd ai eval` और GitHub Action के Learn पृष्ठों में इस अवमूल्यन का उल्लेख नहीं था। यह पाठ `azd ai eval`का उपयोग करता है, जो पाइपलाइनों के लिए Learn में दिया गया तरीका है। इस पर आधारित कुछ बनाने से [स्रोत](#sources) पहले Learn पृष्ठ दोबारा पढ़ें और बदलावों पर नज़र रखें।

## ब्रांच सुरक्षा

सुरक्षित करें `main` में **सेटिंग्स** > **ब्रांच** (या किसी नियम-समुच्चय में):

- मर्ज करने से पहले पुल अनुरोध आवश्यक करें, और Code Owners से अनुमोदन भी आवश्यक करें। एक `CODEOWNERS` के लिए प्रविष्टि जोड़ें `.github/workflows/` ताकि वर्कफ़्लो में बदलावों की समीक्षा पाइपलाइन के स्वामियों से आवश्यक हो।
- स्थिति जाँचें आवश्यक करें **ऑफ़लाइन जाँचें** और **पुल अनुरोध के एजेंट का मूल्यांकन करें**.
- मर्ज करने से पहले ब्रांचों को नवीनतम स्थिति में होना आवश्यक करें।
- फ़ोर्स पुश और हटाने पर रोक लगाएँ।

एक आवश्यक जॉब जो **छोड़ा गया** रिपोर्ट करता है `Success` और मर्ज को नहीं रोकता। इसी तरह फ़ोर्क पुल अनुरोध, ड्राफ़्ट पुल अनुरोध और अनसेट `AGENT_EVAL_ENABLED` लाइव गेट से निकल जाते हैं। फ़ोर्क योगदानों के लिए, बदलाव की समीक्षा करें, फिर ब्रांच को अपनी रिपॉज़िटरी में पुश करें ताकि पुल अनुरोध उसी रिपॉज़िटरी से आए और गेट चले। अनुपस्थित `AGENT_EVAL_ENABLED` को बंद गेट मानें, न कि पास हुआ गेट।

## लागत नियंत्रण

| उपाय | टेम्पलेट इसका उपयोग कैसे करते हैं |
| --- | --- |
| पाथ फ़िल्टर | दोनों वर्कफ़्लो तभी चलते हैं जब एजेंट, मूल्यांकन, स्मोक केस या वर्कफ़्लो फ़ाइल में बदलाव हो। |
| कन्करेंसी | मूल्यांकन उसी पुल अनुरोध के पुराने रन को रद्द करता है। इसके बजाय डिप्लॉय जॉब कतार में लगते हैं, इसलिए डिप्लॉयमेंट कभी बीच में नहीं रुकता। |
| स्किप नियम | ड्राफ़्ट पुल अनुरोध, फ़ोर्क पुल अनुरोध और Dependabot पुल अनुरोध लाइव जॉब कभी शुरू नहीं करते। |
| एक स्विच | लाइव जॉब तब तक बंद रहता है जब तक `AGENT_EVAL_ENABLED` न हो `true`. |
| पंक्ति सीमा | `MAX_ROWS` (25) कोई टोकन खर्च होने से पहले ऑफ़लाइन जॉब को विफल कर देती है। |
| छोटे डेटासेट | पाँच पंक्तियों वाले मूल्यांकन में जज के लगभग 10 से 12 हज़ार टोकन लगे और इसमें 50 से 75 सेकंड लगे। |

जज कॉल डिप्लॉयमेंट के प्रति-मिनट टोकन कोटे में गिनी जाती हैं, इसलिए एक साथ मूल्यांकन करने वाले दो पुल अनुरोध छोटे डिप्लॉयमेंट पर HTTP 429 पा सकते हैं। ऐसा होने पर CI के लिए अलग डिप्लॉयमेंट इस्तेमाल करें। यदि सफ़ाई चरण से पहले रनर बंद हो जाए, तो अस्थायी एजेंट और मूल्यांकन वहीं रह जाते हैं। समय-समय पर बची हुई चीज़ों को हटाएँ: एजेंट के नाम `<agent>-pr<number>-<run id>`होते हैं, मूल्यांकन के नाम `pr<number>-<run id>-<attempt>`होते हैं। किसी मूल्यांकन को हटाने से वह डेटासेट नहीं हटता जिससे उसने डेटा पढ़ा था: इस पाठ के कमांड दोबारा चलाने के बाद, ऐसे नाम वाले डेटासेट `eval-data-<timestamp>` जिनकी पंक्तियाँ मेल खाती थीं `evals/dataset.jsonl` प्रोजेक्ट में अब भी मौजूद थे, इसलिए उन्हें भी हटाएँ (देखें [सफ़ाई](#clean-up))भी। पुल अनुरोध गेट को शेड्यूल पर दोबारा न चलाएँ। प्रोडक्शन का निरंतर मूल्यांकन है [पाठ 12](../lesson-12-production-monitoring/README.md).

## रोलबैक

`rollback.md` रनबुक है। संक्षेप में: रोलबैक रूटिंग में बदलाव है, दोबारा डिप्लॉय करना नहीं। एंडपॉइंट को अंतिम सही संस्करण पर पिन करें `azd ai agent endpoint update`और फिर जाँचें कि कौन-सा संस्करण उत्तर दे रहा है। जल्दबाज़ी में ख़राब संस्करण न हटाएँ। Learn स्पष्ट कहता है कि हटाना रोलबैक नहीं है।

## पाइपलाइन को अधिक सुरक्षित बनाएँ

| अभ्यास | क्यों |
| --- | --- |
| हर ऐक्शन को पूरे कमिट SHA पर पिन करें और अंत में टिप्पणी में संस्करण लिखें | टैग बदलते रहते हैं। किसी समझौता किए गए टैग से आपकी अनुमतियों के साथ आपकी पाइपलाइन चल सकती है। |
| Dependabot से पिन अपडेट करवाएँ | नीचे दिया स्निपेट देखें। यह SHA और टिप्पणी, दोनों को साथ-साथ अपडेट करता है। |
| रिपॉज़िटरी नीति चालू करें, जो ऐक्शन के लिए पूरी लंबाई वाले कमिट SHA अनिवार्य करती है | इसके बाद प्लेटफ़ॉर्म समीक्षा पर निर्भर रहने के बजाय बिना पिन की गई ऐक्शन को अस्वीकार कर देता है। |
| `permissions: {}` सबसे ऊपर, फिर हर जॉब के लिए | किसी जॉब को वही मिलता है जिसकी उसने माँग की हो। `id-token: write` केवल उन जॉब में दिखाई देता है जो Azure में साइन इन करते हैं। |
| `persist-credentials: false` चेकआउट पर | जॉब का टोकन चेकआउट की गई रिपॉज़िटरी में नहीं छोड़ा जाता। |
| कभी उपयोग न करें `pull_request_target` पुल अनुरोध के कोड के साथ | यह सीक्रेट के साथ चलता है। ये टेम्पलेट उपयोग करते हैं `pull_request`. |
| कभी न डालें `${{ github.event.* }}` टेक्स्ट को `run:` | अविश्वसनीय शीर्षक और ब्रांच नाम शेल कोड बन सकते हैं। इन्हें इसके ज़रिए पास करें `env:`. |
| प्रिंट न करें `azd env get-values` या कच्चा `azd ai agent show` आउटपुट | इनमें आईडी और एंडपॉइंट शामिल होते हैं। केवल वे दो फ़ील्ड प्रिंट करें जिनकी आपको ज़रूरत है। |
| स्टेप आईडी को उन `env:` ब्लॉक से बाहर रखें जिन्हें आप छिपा नहीं सकते | GitHub किसी स्टेप के `env:` मानों को उसके लॉग के शीर्ष पर प्रिंट करता है, इसलिए टेम्पलेट रन आईडी को `$RUNNER_TEMP`. |
| में फ़ाइलों के ज़रिए पास करते हैं `.github/workflows/` में बदलावों की समीक्षा | Code Owners से करवाएँ `evaluation` उसी रिपॉज़िटरी का पुल अनुरोध Azure एक्सेस पाने वाले वर्कफ़्लो को संपादित कर सकता है। |

एनवायरनमेंट की मंज़ूरी दूसरा नियंत्रण है। `.github/workflows/`Dependabot केवल `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## के अंतर्गत आने वाले वर्कफ़्लो पढ़ता है, इसलिए पहले टेम्पलेट कॉपी करें। इसे इस रूप में सहेजें

| समस्या निवारण | लक्षण | कारण |
| --- | --- | --- |
| `azure/login` समाधान `AADSTS70021`विफल होता है | के साथ, कोई मेल खाता फ़ेडरेटेड आइडेंटिटी रिकॉर्ड नहीं `environment:` जॉब के OIDC सब्जेक्ट के लिए कोई फ़ेडरेटेड क्रेडेंशियल नहीं है। जिन जॉब में `azd pipeline config` उपयोग होता है, वे एनवायरनमेंट सब्जेक्ट का उपयोग करते हैं, और | ऐसे क्रेडेंशियल नहीं बनाता। `repo:<owner>/<repo>:environment:<name>` ([के लिए क्रेडेंशियल जोड़ें](#add-the-environment-credentials)). |
| `azure/login` चरण 3 | ID टोकन नहीं पा सकता `id-token: write`. | जॉब में |
| `azd deploy` अनुमति नहीं है `azd ai agent delete` वह अनुमति केवल उस जॉब में जोड़ें। (या) | प्राधिकरण त्रुटि के साथ विफल होता है | आम तौर पर HTTP 403 |
| `azd ai agent show` आइडेंटिटी के पास प्रोजेक्ट पर Foundry User या Contributor भूमिका नहीं है। | `show` प्रोजेक्ट के दायरे में दोनों भूमिकाएँ दें। `azd deploy` नए azd एनवायरनमेंट पर विफल होता है | उन मानों को पढ़ता है जिन्हें `show` azd एनवायरनमेंट में लिखता है, और नए रनर में वे अभी मौजूद नहीं होते। `azd deploy` चलाएँ `azd ai agent endpoint show` के बाद |
| `azd ai agent doctor` (उसी जॉब में। `--local-only`) नए एनवायरनमेंट पर काम करता है। **बिना** | होस्ट किए गए एजेंट सक्रिय हैं | एजेंट को अभी उस प्रोजेक्ट पर डिप्लॉय नहीं किया गया है। `azd deploy`चलाएँ `--local-only` । पाइपलाइन डिप्लॉय करने से पहले केवल |
| का उपयोग करती है | "यदि कोई नया कमिट आ गया हो तो रोकें" | आपने पुराने रन को मंज़ूरी दी या उसे फिर से चलाया। ([नएतम रन को मंज़ूरी दें। रोलबैक फिर से पिन करना है, रन को दोबारा चलाना नहीं](rollback.md)). |
| rollback.md `contains_any` | एक स्मोक केस विफल होता है | या तो वास्तविक रिग्रेशन है या शब्दावली बदल गई है। ([जॉब लॉग में उत्तर पढ़ें, अपने लैपटॉप से वही केस चलाएँ](#step-2-replay-the-smoke-cases))चरण 2 |
| फिर निर्देश ठीक करें या मेल खाने वाले शब्दों का दायरा बढ़ाएँ। `errored` मूल्यांकन में | पंक्तियाँ हैं | डिफ़ॉल्ट प्रतिक्रिया मैपिंग टूल-कॉल पंक्तियों पर त्रुटि देती है। `response` को मैप करें `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` को | विफल होता है `--path`. | पहले रन में मूल्यांकन का नाम और |
| आवश्यक है | नाम पास करें, जैसा वर्कफ़्लो करता है। (गेट स्टेप 2 के साथ बाहर निकलता है [गुणवत्ता में कमी](#exit-codes)). | देखें |
| `azd ai eval` एग्ज़िट कोड | `delete` जॉब समरी तालिका पढ़ें, फिर एजेंट या थ्रेशोल्ड ठीक करें। | चेतावनी देता है कि एक्सटेंशन की स्थिति पढ़ी नहीं जा सकी |
| azd प्रोजेक्ट के बाहर चला। यह चेतावनी हानिरहित है। | इसे अनदेखा करें। जाँचें कि मूल्यांकन हट गया है। | मूल्यांकन को HTTP 429 मिलता है |
| जज डिप्लॉयमेंट का कोटा समाप्त हो गया है।/प्रतीक्षा करके फिर चलाएँ, कोटा बढ़ाएँ या CI के लिए अलग डिप्लॉयमेंट उपयोग करें।_*."कोई टेस्ट नहीं | टेस्ट | py" त्रुटि |
| एजेंट के कोई यूनिट टेस्ट नहीं हैं। `<agent>-pr<number>-<run id>` | टेस्ट जोड़ें। बिना टेस्ट वाली पाइपलाइन कुछ भी गेट नहीं करती। | बचे हुए एजेंटों के नाम |

## सफ़ाई चरण नहीं चला।

Foundry पोर्टल में उन्हें हटाएँ।

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

सफ़ाई `dev-onboarding` यदि अभ्यास के लिए आपने वास्तविक पाइपलाइन बनाई है, तो बनाई गई चीज़ें हटा दें: `azure.yaml` पहला कमांड उस एजेंट को हटाता है जिसका `azure.yaml`सेवा `--version <number>` में वर्णन है, और उसके सभी संस्करणों को भी। इसे एजेंट फ़ोल्डर में चलाएँ: azd सेवा का नाम `azd ai eval delete` में खोजता है, इसलिए सेवा के नाम से अलग एजेंट नाम अस्वीकार कर दिया जाता है। एक संस्करण हटाने के लिए `eval-data-<timestamp>` जोड़ें। `evals/dataset.jsonl` मूल्यांकन और उसके रन हटाता है, न कि वह डेटासेट जिससे उसने डेटा पढ़ा था। ऐसे नाम वाले डेटासेट `azure.ai.dataset` जिनकी पंक्तियाँ आपके [से मेल खाती हैं](../lesson-9-agent-optimizer/README.md#clean-up) प्रोजेक्ट में बने रहते हैं, इसलिए उन्हें भी सूचीबद्ध करके हटाएँ। डेटासेट कमांड अलग Beta **एक्सटेंशन से आते हैं, और** > **पाठ 9** बताता है कि इसे कैसे इंस्टॉल करें, कमांड क्या हैं, और प्रीफ़िक्स के आधार पर हटाने से पहले डेटासेट की पंक्तियाँ जाँचना क्यों ज़रूरी है। फिर `AGENT_EVAL_ENABLED` से एनवायरनमेंट हटाएँ

## सेटिंग्स

एनवायरनमेंट `azure.ai.agents` और `azure.ai.evaluations` वैरिएबल, तथा कॉपी किए गए वर्कफ़्लो हटाएँ। ऐप रजिस्ट्रेशन हटाने से उसके फ़ेडरेटेड क्रेडेंशियल भी हट जाते हैं। (**क्या सत्यापित किया गया**).

**10 दिसंबर 2026 को azd 1.40.2 के साथ जाँचा गया,** 1.3.1 और

- 1.0.0-beta.2 `azure.yaml` बीटा `azd ai agent init --template`लाइव चलाएँ `azd deploy --no-prompt`.
- एक अस्थायी Microsoft Foundry प्रोजेक्ट पर, वर्कफ़्लो के कमांड हाथ से डेवलपर आइडेंटिटी के साथ चलाकर: (पाठ 4)को स्क्रैच फ़ोल्डर में अपनाना और [के साथ, फिर](#step-2-replay-the-smoke-cases) पाँच स्मोक केस [`rollback.md`](rollback.md)रनर स्क्रिप्ट के ज़रिए
- चरण 2 `agent_reference.version`में सामान्य अनुरोध के रूप में भी, bash और PowerShell दोनों में, सभी 5 में से 5 पास हुए। `azd ai agent delete --version`.
- एंडपॉइंट को किसी संस्करण पर पिन करना, नया संस्करण डिप्लॉय करना, उसे प्रमोट करना, परोसे जा रहे संस्करण की जाँच करना `.agentignore` के ज़रिए, रोलबैक करना, और `.agentignore`, `azd package` संस्करण `azure.yaml` बदलाव: पाठ 4 के अपने `azure.yaml` ने कोड पैकेज में `azd deploy --no-prompt` डाला।
- को बाहर रखने पर, संस्करण चयनकर्ता बदलने और `create`, `run start`, `run show --wait --fail-on`, `run output export`को फिर चलाने से कोई नया संस्करण नहीं बना। `delete`मूल्यांकन गेट:
- और
- `azd ai agent doctor --local-only` (साक्ष्य फ़िल्टर, प्रति-मूल्यांकनकर्ता थ्रेशोल्ड और एग्ज़िट कोड सहित। पुल अनुरोध के अनुसार अस्थायी एजेंट वाला प्रवाह, सफ़ाई सहित। 7 पास, 0 विफल, 8 छोड़े गए).

**ऑफ़लाइन जाँच की गई:** `tests/test_agent_cicd.py` दोनों वर्कफ़्लो को पार्स करता है और पिन, अनुमतियों, ट्रिगर, स्मोक टेस्ट मामलों, मूल्यांकन फ़ाइलों, साक्ष्य फ़िल्टर, और इस README में दिए गए कमांड तथा फ़्लैग की जाँच करता है। `actionlint` ShellCheck के साथ 1.7.12 ने दोनों टेम्पलेट के लिए कोई समस्या रिपोर्ट नहीं की।

**नहीं चलाया गया:**

- GitHub-होस्टेड वर्कफ़्लो रन, इसलिए पर्यावरण अनुमोदन, रनर से OIDC साइन-इन, किसी जॉब के अनुमोदन की प्रतीक्षा करते समय समवर्ती व्यवहार, और आर्टिफ़ैक्ट अपलोड का परीक्षण नहीं हुआ।
- `azd pipeline config` और `az ad app federated-credential create`। उनके विवरण सहायता टेक्स्ट और azd स्रोत से लिए गए हैं।
- यह `microsoft/ai-agent-evals` एक्शन।
- Azure भूमिकाओं का न्यूनतम सेट। रीप्ले में डेवलपर की पहचान का उपयोग किया गया।
- क्या किसी एजेंट को हटाने से उसकी Entra एजेंट पहचान भी हट जाती है।
- अलग-अलग स्टेजिंग और प्रोडक्शन प्रोजेक्ट। रीप्ले में दोनों चरणों के लिए एक ही प्रोजेक्ट का उपयोग किया गया।

## स्रोत

- [CI सेट अप करें/Azure Developer CLI के साथ होस्टेड एजेंटों के लिए CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (पूर्वावलोकन)
- [CI सेट अप करें/होस्टेड एजेंट के लिए CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action में मूल्यांकन कैसे चलाएँ](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (पूर्वावलोकन)
- [azd CLI के साथ एजेंट मूल्यांकन चलाएँ](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (पूर्वावलोकन)
- [Microsoft Foundry मूल्यांकन एक्सटेंशन का अवलोकन](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI के साथ होस्टेड एजेंटों को प्रोडक्शन में प्रमोट करें](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [होस्टेड एजेंट प्रबंधित करें](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry में एजेंट डेवलपमेंट जीवनचक्र](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service में होस्टेड एजेंट](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [मॉडल रिटायरमेंट शेड्यूल](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect द्वारा GitHub Actions से Azure में प्रमाणित करें](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI पाइपलाइन के लिए Azure Developer CLI का समर्थन देखें/CD पाइपलाइन](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 रिलीज़ नोट्स](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect के साथ सुरक्षा सुदृढ़ीकरण के बारे में](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [डिप्लॉयमेंट के लिए वातावरण प्रबंधित करना](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [सुरक्षित उपयोग संदर्भ](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot के साथ अपने एक्शन को अद्यतन रखना](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [जॉब निष्पादन नियंत्रित करने के लिए शर्तों का उपयोग करना](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) और [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## अगले चरण

- रिलीज़ के बाद एजेंट पर नज़र रखें: [पाठ 12: प्रोडक्शन मॉनिटरिंग](../lesson-12-production-monitoring/README.md).
- अगली रिलीज़ से पहले एजेंट के ट्रेस से उसे बेहतर बनाएँ: [पाठ 9: एजेंट ऑप्टिमाइज़र](../lesson-9-agent-optimizer/README.md).
- अपने एजेंट पर निर्धारित कार्य चलाएँ: [पाठ 10: रूटीन](../lesson-10-routines/README.md).
- एजेंट को मेमोरी और कौशल दें: [पाठ 14: मेमोरी और कौशल](../lesson-14-memory-and-skills/README.md).
- डिप्लॉयमेंट की फिर से समीक्षा करें: [पाठ 4](../lesson-4-agentdeployment/README.md) और [पाठ 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->